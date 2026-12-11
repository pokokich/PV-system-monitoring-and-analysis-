"""Smoke test of a running PV Monitor (the packaged desktop app, the Docker image or a dev server).

Waits for /healthz, checks the first-run pages, switches to the demo, checks every page and the main
APIs on its data, then leaves the demo. Standard library only, so it runs next to any build.

    python scripts/smoke.py http://127.0.0.1:8097 [--wait 120]

Exit code 0 when everything answered as expected; otherwise the failures are printed.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import urllib.request

PAGES = ["/", "/production", "/battery", "/grid", "/economics", "/quality", "/health", "/goals",
         "/analysis", "/settings", "/setup"]
APIS = ["/api/kpi", "/api/status", "/api/billing", "/api/quality", "/api/data/status", "/api/version"]


def call(base: str, path: str, method: str = "GET", body: dict | None = None, timeout: float = 120):
    data = json.dumps(body or {}).encode() if method != "GET" else None
    req = urllib.request.Request(base + path, data=data, method=method,
                                 headers={"Content-Type": "application/json"} if data else {})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read()
        return resp.status, raw, resp.headers.get("content-type", "")


def wait_ready(base: str, seconds: float) -> dict:
    end = time.time() + seconds
    last = None
    while time.time() < end:
        try:
            status, raw, _ = call(base, "/healthz", timeout=5)
            if status == 200:
                return json.loads(raw)
        except (urllib.error.URLError, ConnectionError, OSError) as exc:
            last = exc
        time.sleep(2)
    raise SystemExit(f"no answer from {base}/healthz within {seconds:.0f} s: {last}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("base", nargs="?", default="http://127.0.0.1:8088")
    ap.add_argument("--wait", type=float, default=120)
    args = ap.parse_args()
    base = args.base.rstrip("/")
    failures: list[str] = []

    def check(path: str, method: str = "GET", want_json: bool = False) -> bytes | None:
        try:
            status, raw, ctype = call(base, path, method)
        except urllib.error.HTTPError as exc:
            failures.append(f"{method} {path}: HTTP {exc.code} {exc.read()[:200]!r}")
            return None
        except Exception as exc:  # noqa: BLE001 - report every kind of failure
            failures.append(f"{method} {path}: {exc}")
            return None
        if status != 200:
            failures.append(f"{method} {path}: HTTP {status}")
        elif want_json and "json" not in ctype:
            failures.append(f"{method} {path}: not JSON ({ctype})")
        else:
            print(f"ok  {method} {path}")
        return raw

    health = wait_ready(base, args.wait)
    print(f"ok  /healthz {health}")
    check("/setup")                                     # a new installation opens the setup
    if check("/api/demo/start", "POST", want_json=True) is not None:
        try:
            for page in PAGES:
                raw = check(page)
                if raw is not None and b"PV Monitor" not in raw:
                    failures.append(f"GET {page}: the page does not look like PV Monitor")
            for api in APIS:
                check(api, want_json=True)
            raw = check("/api/kpi", want_json=True)
            if raw is not None:
                kpis = json.loads(raw).get("kpis", {})
                if len(kpis) < 20 or not any(isinstance(k.get("value"), (int, float)) and k["value"] for k in kpis.values()):
                    failures.append("/api/kpi: no KPI values on the demo data")
        finally:
            check("/api/demo/stop", "POST", want_json=True)
    if failures:
        print("\nFAILED:", *failures, sep="\n  ")
        return 1
    print("\nsmoke test passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
