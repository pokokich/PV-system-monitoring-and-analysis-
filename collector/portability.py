"""Moving the data: export to one file, import it on another computer, restore a daily copy, and
keep the archive of raw Deye answers from growing for ever (roadmap 0.4.0).

An export is a zip with a consistent copy of the database (VACUUM INTO, taken while everything runs)
and manifest.json. It never contains secrets.json or .env: the Deye access and AI keys stay on the
computer they were entered on, so a new computer needs the setup's Deye step once.

Import and restore replace the contents of the live database in place (SQLite's backup API, so the
file, its path and its permissions stay) after a plain copy of the current data is kept next to it
(pv.pre-import-<time>.sqlite, the last three). The collector notices the new data generation at its
next round and starts again with it.
"""
from __future__ import annotations

import gzip
import json
import os
import shutil
import sqlite3
import tempfile
import time
import zipfile
import zlib
from pathlib import Path

from . import backup
from .db import MIGRATIONS, connect, get_state, set_state
from .version import __version__

FORMAT = 1
MANIFEST = "manifest.json"
DB_NAME = "pv.sqlite"
GENERATION_KEY = "data_generation"
RAW_KEEP_DAYS_DEFAULT = 365
REQUIRED_TABLES = ("schema_version", "station", "station_frame", "energy_daily", "app_setting")
MAX_DB_BYTES = 16 * 1024 ** 3      # an unpacked database above this is refused (a zip bomb, not a PV history)


class TransferError(ValueError):
    """The file cannot be imported; the message says why (shown to the owner)."""


def latest_schema() -> int:
    return max(int(p.name[:3]) for p in MIGRATIONS.glob("[0-9][0-9][0-9]_*.sql"))


def _schema(conn: sqlite3.Connection) -> int:
    row = conn.execute("SELECT max(version) FROM schema_version").fetchone()
    return int(row[0] or 0)


def export_zip(db_path: str | Path, dest: Path) -> dict:
    """Write the export of the database at db_path to dest (a .zip); returns the manifest."""
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp) / DB_NAME
        conn = sqlite3.connect(str(db_path), timeout=30)
        try:
            conn.execute("VACUUM INTO ?", (str(copy),))
        finally:
            conn.close()
        check = sqlite3.connect(str(copy))
        try:
            if check.execute("PRAGMA quick_check").fetchone()[0] != "ok":
                raise RuntimeError("the copy failed quick_check")
            station = check.execute("SELECT name FROM station ORDER BY updated_at DESC LIMIT 1").fetchone()
            first, last = check.execute("SELECT min(day), max(day) FROM energy_daily").fetchone()
            manifest = {"format": FORMAT, "app": "PV Monitor", "app_version": __version__,
                        "schema_version": _schema(check), "created_at": int(time.time()),
                        "station": station[0] if station else None, "first_day": first, "last_day": last,
                        "contains_secrets": False}
        finally:
            check.close()
        part = dest.with_name(dest.name + ".part")
        with zipfile.ZipFile(part, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
            z.writestr(MANIFEST, json.dumps(manifest, indent=1))
            z.write(copy, DB_NAME)
        os.replace(part, dest)
    return manifest


def check_database(path: Path) -> dict:
    """Is this a PV Monitor database this version can open? Returns a short summary or raises TransferError."""
    try:
        conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
        try:
            if conn.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                raise TransferError("Базата във файла е повредена.")
            names = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type IN ('table', 'view')")}
            missing = [t for t in REQUIRED_TABLES if t not in names]
            if missing:
                raise TransferError("Файлът не е база на PV Monitor.")
            schema = _schema(conn)
            days = conn.execute("SELECT count(*), min(day), max(day) FROM energy_daily").fetchone()
            station = conn.execute("SELECT name FROM station ORDER BY updated_at DESC LIMIT 1").fetchone()
        finally:
            conn.close()
    except sqlite3.DatabaseError:
        raise TransferError("Файлът не е база на PV Monitor.") from None
    if schema > latest_schema():
        raise TransferError("Данните са от по-нова версия на PV Monitor. Първо обнови приложението.")
    return {"schema_version": schema, "days": days[0], "first_day": days[1], "last_day": days[2],
            "station": station[0] if station else None}


def _copy_capped(src, dst) -> None:
    total = 0
    while True:
        chunk = src.read(1024 * 1024)
        if not chunk:
            return
        total += len(chunk)
        if total > MAX_DB_BYTES:
            raise TransferError("Файлът е твърде голям за база на PV Monitor.")
        dst.write(chunk)


def _need_space(folder: Path, size: int) -> None:
    if shutil.disk_usage(folder).free < size + 256 * 1024 ** 2:
        raise TransferError("Няма достатъчно свободно място на диска.")


def unpack(upload: Path, workdir: Path) -> Path:
    """The database inside an export zip, a daily copy (.sqlite.gz) or a plain .sqlite file."""
    with upload.open("rb") as f:
        head = f.read(16)
    out = workdir / DB_NAME
    if head.startswith(b"PK"):
        try:
            with zipfile.ZipFile(upload) as z:
                manifest = json.loads(z.read(MANIFEST))
                if not isinstance(manifest, dict) or manifest.get("format") != FORMAT:
                    raise TransferError("Непознат формат на файла за внос.")
                _need_space(workdir, z.getinfo(DB_NAME).file_size)
                with z.open(DB_NAME) as src, open(out, "wb") as dst:
                    _copy_capped(src, dst)
        except (KeyError, zipfile.BadZipFile, ValueError) as exc:
            if isinstance(exc, TransferError):
                raise
            raise TransferError("Файлът не е износ от PV Monitor.") from None
        except (zlib.error, EOFError, NotImplementedError, RuntimeError):   # damaged, other compression, encrypted
            raise TransferError("Файлът е повреден.") from None
    elif head.startswith(b"\x1f\x8b"):
        _need_space(workdir, upload.stat().st_size * 4)   # the database packs about 4:1
        try:
            with gzip.open(upload) as src, open(out, "wb") as dst:
                _copy_capped(src, dst)
        except (gzip.BadGzipFile, EOFError, zlib.error):
            raise TransferError("Файлът е повреден.") from None
    elif head.startswith(b"SQLite format 3"):
        _need_space(workdir, upload.stat().st_size)
        shutil.copy(upload, out)
    else:
        raise TransferError("Файлът не е износ от PV Monitor.")
    return out


def _prepare(source: Path, page_size: int) -> None:
    """Bring the incoming database to this version (migrations) and mark a new data generation, in its
    temporary place, so the live database changes in one step and only to data that is complete."""
    src = sqlite3.connect(str(source))
    try:
        src.execute("PRAGMA journal_mode = DELETE")     # a copied WAL database cannot change its page size
        if src.execute("PRAGMA page_size").fetchone()[0] != page_size:
            src.execute(f"PRAGMA page_size = {int(page_size)}")
            src.execute("VACUUM")
    finally:
        src.close()
    conn = connect(source)
    try:
        set_state(conn, GENERATION_KEY, str(time.time_ns()))
        conn.commit()
        conn.execute("PRAGMA wal_checkpoint(TRUNCATE)")
    finally:
        conn.close()


def _keep_current(live: Path) -> Path:
    """A copy of the data about to be replaced. A damaged database cannot be VACUUMed; then a plain
    copy of its files is kept, so a restore still works exactly when it is needed most."""
    keep = live.with_name(f"{live.stem}.pre-import-{time.time_ns()}.sqlite")
    try:
        conn = sqlite3.connect(str(live), timeout=60)
        try:
            conn.execute("VACUUM INTO ?", (str(keep),))
        finally:
            conn.close()
    except sqlite3.DatabaseError:
        keep.unlink(missing_ok=True)
        shutil.copy2(live, keep)
        if Path(f"{live}-wal").exists():
            shutil.copy2(f"{live}-wal", f"{keep}-wal")
    return keep


def _copy_into(source: Path, live: Path) -> None:
    conn = sqlite3.connect(str(live), timeout=60)
    try:
        src = sqlite3.connect(str(source))
        try:
            src.backup(conn)        # one step: readers see the old data or the new, never a mix
        finally:
            src.close()
    finally:
        conn.close()


def replace_live(db_path: str | Path, source: Path) -> dict:
    """Replace the data of the live database with the database file `source` (a temporary file that is
    changed here); returns the summary."""
    summary = check_database(source)
    live = Path(db_path)
    _need_space(live.parent, source.stat().st_size + live.stat().st_size)
    conn = sqlite3.connect(str(live), timeout=60)
    try:
        page_size = conn.execute("PRAGMA page_size").fetchone()[0]
    except sqlite3.DatabaseError:
        page_size = 4096
    finally:
        conn.close()
    _prepare(source, page_size)
    keep = _keep_current(live)
    try:
        _copy_into(source, live)
    except sqlite3.DatabaseError as exc:
        if getattr(exc, "sqlite_errorcode", None) not in (sqlite3.SQLITE_NOTADB, sqlite3.SQLITE_CORRUPT):
            raise                   # disk full, I/O error...: never empty a healthy database
        # the live file is not a database any more (its first page is gone); its copy is kept above,
        # so empty it in place (same path and permissions) and copy again
        with open(live, "wb"):
            pass
        for suffix in ("-wal", "-shm"):
            Path(f"{live}{suffix}").unlink(missing_ok=True)
        _copy_into(source, live)
    for old in sorted(live.parent.glob(f"{live.stem}.pre-import-*.sqlite"))[:-3]:   # keep the last three
        old.unlink()
        Path(f"{old}-wal").unlink(missing_ok=True)
    summary["kept_copy"] = keep.name
    return summary


def generation(conn: sqlite3.Connection) -> str | None:
    return get_state(conn, GENERATION_KEY)


def backups(dest_dir: Path | None = None) -> list[dict]:
    d = dest_dir or backup.backup_dir()
    out = []
    for p in sorted(d.glob("pv-*.sqlite.gz"), reverse=True):
        m = backup.NAME.match(p.name)
        if m:
            out.append({"name": p.name, "day": m.group(1), "bytes": p.stat().st_size})
    return out


def restore(db_path: str | Path, name: str, dest_dir: Path | None = None) -> dict:
    d = dest_dir or backup.backup_dir()
    if not backup.NAME.match(name) or not (d / name).is_file():
        raise TransferError("Няма такова копие.")
    with tempfile.TemporaryDirectory() as tmp:
        return replace_live(db_path, unpack(d / name, Path(tmp)))


def raw_keep_days() -> int:
    try:
        return int(os.environ.get("RAW_KEEP_DAYS", RAW_KEEP_DAYS_DEFAULT))
    except ValueError:
        return RAW_KEEP_DAYS_DEFAULT


def prune_raw(conn: sqlite3.Connection, keep_days: int | None = None, now: float | None = None) -> int:
    """Delete raw Deye answers older than keep_days (0 keeps all); the parsed data stays. Returns rows deleted."""
    days = raw_keep_days() if keep_days is None else keep_days
    if days <= 0:
        return 0
    cut = int((now or time.time()) - days * 86400)
    n = conn.execute("DELETE FROM raw_payload WHERE fetched_at < ?", (cut,)).rowcount
    conn.commit()
    return n


def storage(db_path: str | Path) -> dict:
    p = Path(db_path)
    size = sum((Path(f"{p}{s}").stat().st_size for s in ("", "-wal") if Path(f"{p}{s}").exists()), 0)
    conn = sqlite3.connect(f"file:{p}?mode=ro", uri=True)
    try:
        rows, oldest = conn.execute("SELECT count(*), min(fetched_at) FROM raw_payload").fetchone()
    finally:
        conn.close()
    return {"db_bytes": size, "raw_rows": rows, "raw_oldest": oldest, "raw_keep_days": raw_keep_days()}
