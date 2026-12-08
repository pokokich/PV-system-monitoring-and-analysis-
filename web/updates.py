"""Tells the owner when a newer release exists on GitHub (no telemetry: one anonymous GET to the
public GitHub API at most every 12 hours, nothing about the installation is sent). Off with
PVMON_UPDATE_CHECK=0."""
from __future__ import annotations

import json
import os
import re
import threading
import time
import urllib.request

from fastapi import APIRouter

from collector.version import __version__

router = APIRouter()

REPO = "pokokich/PV-system-monitoring-and-analysis-"
RELEASES = f"https://github.com/{REPO}/releases/latest"
_TTL = 12 * 3600
_lock = threading.Lock()
_cache: dict = {"at": 0.0, "latest": None}


def _parse(v: str | None) -> tuple[int, ...] | None:
    m = re.fullmatch(r"v?(\d+)\.(\d+)\.(\d+)", (v or "").strip())
    return tuple(int(x) for x in m.groups()) if m else None


def newer(latest: str | None, current: str = __version__) -> bool:
    a, b = _parse(latest), _parse(current)
    return bool(a and b and a > b)


def _fetch() -> str | None:
    req = urllib.request.Request(f"https://api.github.com/repos/{REPO}/releases/latest",
                                 headers={"Accept": "application/vnd.github+json", "User-Agent": "PV-Monitor"})
    with urllib.request.urlopen(req, timeout=5) as r:
        return json.loads(r.read().decode()).get("tag_name")


def latest() -> str | None:
    if os.environ.get("PVMON_UPDATE_CHECK", "1").strip().lower() in ("0", "false", "no", "off"):
        return None
    with _lock:
        if time.time() - _cache["at"] < _TTL:
            return _cache["latest"]
        _cache["at"] = time.time()  # also after a failure: no retry storm when offline
    try:
        tag = _fetch()
    except Exception:  # offline, rate limit, GitHub down: just no banner
        tag = None
    with _lock:
        _cache["latest"] = tag
    return tag


@router.get("/api/version")
def version():
    tag = latest()
    return {"current": __version__, "latest": (tag or "").lstrip("v") or None, "newer": newer(tag), "url": RELEASES}
