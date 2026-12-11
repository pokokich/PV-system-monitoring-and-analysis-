"""Settings → Data: export the data to one file, import it, restore a daily copy (collector/portability.py).

Export is a GET (the dashboard already shows all of this data to whoever can open it); import and restore
are POSTs, so the write guard (web/security.py, WRITE_PASSWORD) protects them. Neither touches the
secrets file. While the demo is shown they refuse, so the owner's data is never replaced by accident.
"""
from __future__ import annotations

import tempfile
import threading
from datetime import date
from pathlib import Path

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import FileResponse
from starlette.background import BackgroundTask

from collector import portability

from . import data, demo

router = APIRouter()
MAX_IMPORT_BYTES = 4 * 1024 ** 3
_lock = threading.Lock()


def _owner_db() -> str:
    if demo.active():
        raise HTTPException(409, "Излез от демото, преди да внасяш или възстановяваш данни.")
    return data.DB_PATH


def _done(summary: dict) -> dict:
    data._model = None
    return {"ok": True, **summary}


@router.get("/api/data/status")
def status():
    return {"storage": portability.storage(data.DB_PATH), "backups": portability.backups()[:40],
            "demo": demo.active()}


@router.get("/api/data/export")
def export():
    tmp = tempfile.TemporaryDirectory()
    dest = Path(tmp.name) / f"pv-monitor-{date.today().isoformat()}.zip"
    try:
        portability.export_zip(data.DB_PATH, dest)
    except Exception:
        tmp.cleanup()
        raise
    return FileResponse(dest, media_type="application/zip", filename=dest.name, background=BackgroundTask(tmp.cleanup))


@router.post("/api/data/import")
async def import_(request: Request):
    db = _owner_db()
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
                    f.write(chunk)
            if size == 0:
                raise HTTPException(400, "Празен файл.")
            try:
                work = Path(tmp) / "work"
                work.mkdir()
                return _done(portability.replace_live(db, portability.unpack(upload, work)))
            except portability.TransferError as exc:
                raise HTTPException(400, str(exc)) from None
    finally:
        _lock.release()


@router.post("/api/data/restore")
async def restore(request: Request):
    db = _owner_db()
    body = await request.json()
    if not _lock.acquire(blocking=False):
        raise HTTPException(409, "Вече тече внос или възстановяване.")
    try:
        return _done(portability.restore(db, str(body.get("name") or "")))
    except portability.TransferError as exc:
        raise HTTPException(400, str(exc)) from None
    finally:
        _lock.release()
