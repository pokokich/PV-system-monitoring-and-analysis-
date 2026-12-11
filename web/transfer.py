"""Settings → Data: export the data to one file, import it, restore a daily copy (collector/portability.py).

The export holds more than the pages show (raw Deye answers, every invoice), so with WRITE_PASSWORD set it
needs the password like a change does; import and restore are POSTs behind the write guard (web/security.py).
None of them touches the secrets file. Export always takes the owner's data, also while the demo is shown;
import and restore refuse during the demo, so the owner's data is never replaced by accident.
The work runs in a worker thread, so the dashboard keeps answering meanwhile.
"""
from __future__ import annotations

import logging
import os
import sqlite3
import tempfile
import threading
from datetime import date
from pathlib import Path

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse
from starlette.background import BackgroundTask
from starlette.concurrency import run_in_threadpool

from collector import appconf, portability

from . import data, demo, security

router = APIRouter()
log = logging.getLogger("web.transfer")
MAX_IMPORT_BYTES = 4 * 1024 ** 3
_lock = threading.Lock()


def owner_db() -> str:
    """The owner's database, also while the demo is shown."""
    return demo._real or data.DB_PATH


def _writable_db() -> str:
    if demo.active():
        raise HTTPException(409, "Излез от демото, преди да внасяш или възстановяваш данни.")
    return data.DB_PATH


def _done(summary: dict) -> dict:
    data._model = None
    conn = data.connect()
    try:
        data.TZ.set(appconf.timezone(conn))     # the imported data may have another time zone
    finally:
        conn.close()
    return {"ok": True, **summary}


def _run(fn, *args):
    try:
        return fn(*args)
    except portability.TransferError as exc:
        raise HTTPException(400, str(exc)) from None
    except (sqlite3.Error, OSError):
        log.exception("import or restore failed")
        raise HTTPException(500, "Вносът не успя; текущите данни не са променени или са запазени до базата. "
                                 "Подробности има в лога.") from None


@router.get("/api/data/status")
def status():
    try:
        hour = int(float(os.environ.get("BACKUP_HOUR", "3")))
    except ValueError:
        hour = 3
    return {"storage": portability.storage(owner_db()), "backups": portability.backups()[:40],
            "demo": demo.active(), "backup_hour": hour}


@router.post("/api/data/unlock")
def unlock():
    """Nothing to do: reaching it means the write guard let the browser through (asks the password once)."""
    return {"ok": True}


@router.get("/api/data/export")
def export(request: Request):
    if not security.has_password(request):
        return JSONResponse({"detail": "Нужна е паролата за промени", "code": "password_required"}, status_code=401)
    tmp = tempfile.TemporaryDirectory()
    dest = Path(tmp.name) / f"pv-monitor-{date.today().isoformat()}.zip"
    try:
        portability.export_zip(owner_db(), dest)
    except (sqlite3.Error, OSError, RuntimeError):
        tmp.cleanup()
        log.exception("export failed")
        return JSONResponse({"detail": "Износът не успя (място на диска или повредена база). Подробности има в лога."},
                            status_code=500)
    return FileResponse(dest, media_type="application/zip", filename=dest.name, background=BackgroundTask(tmp.cleanup))


def _import_file(db: str, upload: Path, tmp: str) -> dict:
    work = Path(tmp) / "work"
    work.mkdir()
    return portability.replace_live(db, portability.unpack(upload, work))


@router.post("/api/data/import")
async def import_(request: Request):
    db = _writable_db()
    if not _lock.acquire(blocking=False):
        raise HTTPException(409, "Вече тече внос или възстановяване.")
    try:
        with tempfile.TemporaryDirectory() as tmp:
            upload = Path(tmp) / "upload"
            size = 0
            with open(upload, "wb") as f:
                async for chunk in request.stream():
                    size += len(chunk)
                    if size > MAX_IMPORT_BYTES:
                        raise HTTPException(413, "Файлът е над 4 GB.")
                    await run_in_threadpool(f.write, chunk)
            if size == 0:
                raise HTTPException(400, "Празен файл.")
            summary = await run_in_threadpool(_run, _import_file, db, upload, tmp)
            return await run_in_threadpool(_done, summary)
    finally:
        _lock.release()


@router.post("/api/data/restore")
async def restore(request: Request):
    db = _writable_db()
    body = await request.json()
    name = str(body.get("name") or "") if isinstance(body, dict) else ""
    if not _lock.acquire(blocking=False):
        raise HTTPException(409, "Вече тече внос или възстановяване.")
    try:
        summary = await run_in_threadpool(_run, portability.restore, db, name)
        return await run_in_threadpool(_done, summary)
    finally:
        _lock.release()
