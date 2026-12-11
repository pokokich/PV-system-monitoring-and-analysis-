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


def unpack(upload: Path, workdir: Path) -> Path:
    """The database inside an export zip, a daily copy (.sqlite.gz) or a plain .sqlite file."""
    with upload.open("rb") as f:
        head = f.read(16)
    out = workdir / DB_NAME
    if head.startswith(b"PK"):
        try:
            with zipfile.ZipFile(upload) as z:
                manifest = json.loads(z.read(MANIFEST))
                if manifest.get("format") != FORMAT:
                    raise TransferError("Непознат формат на файла за внос.")
                with z.open(DB_NAME) as src, open(out, "wb") as dst:
                    shutil.copyfileobj(src, dst, 1024 * 1024)
        except (KeyError, zipfile.BadZipFile, ValueError) as exc:
            if isinstance(exc, TransferError):
                raise
            raise TransferError("Файлът не е износ от PV Monitor.") from None
    elif head.startswith(b"\x1f\x8b"):
        with gzip.open(upload) as src, open(out, "wb") as dst:
            shutil.copyfileobj(src, dst, 1024 * 1024)
    elif head.startswith(b"SQLite format 3"):
        shutil.copy(upload, out)
    else:
        raise TransferError("Файлът не е износ от PV Monitor.")
    return out


def replace_live(db_path: str | Path, source: Path) -> dict:
    """Replace the data of the live database with the database file `source`; returns the summary."""
    summary = check_database(source)
    live = Path(db_path)
    keep = live.with_name(f"{live.stem}.pre-import-{int(time.time())}.sqlite")
    conn = sqlite3.connect(str(live), timeout=60)
    try:
        conn.execute("VACUUM INTO ?", (str(keep),))
        src = sqlite3.connect(str(source))
        try:
            if src.execute("PRAGMA page_size").fetchone()[0] != conn.execute("PRAGMA page_size").fetchone()[0]:
                src.execute(f"PRAGMA page_size = {conn.execute('PRAGMA page_size').fetchone()[0]}")
                src.execute("VACUUM")
            src.backup(conn)
        finally:
            src.close()
    finally:
        conn.close()
    for old in sorted(live.parent.glob(f"{live.stem}.pre-import-*.sqlite"))[:-3]:   # keep the last three
        old.unlink()
    conn = connect(live)            # migrations, when the data came from an older version
    try:
        set_state(conn, GENERATION_KEY, str(time.time_ns()))
        conn.commit()
    finally:
        conn.close()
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
