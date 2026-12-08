"""Demo mode: the dashboard shows a made-up example system (collector/demo.py) instead of the owner's
database, so people can look around before they connect their own Deye system. The collector keeps
writing the real database; leaving the demo switches back. Changes made in the demo stay in the demo."""
from __future__ import annotations

import time
from pathlib import Path

from fastapi import APIRouter

from collector import appconf, demo

from . import data

router = APIRouter()

_real: str | None = None  # the owner's database while the demo is shown
REBUILD_AFTER_S = 3600  # an hour-old demo is rebuilt on start, so it looks live (about 3 s)


def demo_path() -> Path:
    return Path(_real or data.DB_PATH).resolve().parent / "demo" / "pv.sqlite"


def active() -> bool:
    return _real is not None


def _switch(path: str) -> None:
    data.DB_PATH = path
    data._model = None
    conn = data.connect()
    try:
        data.TZ.set(appconf.timezone(conn))
    finally:
        conn.close()


@router.get("/api/demo")
def demo_state():
    return {"active": active()}


@router.post("/api/demo/start")
def demo_start():
    global _real
    p = demo_path()
    if not p.exists() or time.time() - p.stat().st_mtime > REBUILD_AFTER_S:
        demo.build(p)
    if _real is None:
        _real = data.DB_PATH
    _switch(str(p))
    return {"active": True}


@router.post("/api/demo/stop")
def demo_stop():
    global _real
    if _real is not None:
        real, _real = _real, None
        _switch(real)
    return {"active": False}
