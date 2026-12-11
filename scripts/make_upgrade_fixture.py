"""Build an upgrade fixture: an installation as a released version left it (roadmap 0.4.0, criterion 2).

    python scripts/make_upgrade_fixture.py v0.1.5
    python scripts/make_upgrade_fixture.py v0.2.2

Writes tests/upgrade/<tag>/: pv.sqlite.gz (the schema of that release, filled with demo data), secrets.json
in that release's format, env (installed as .env) and expected.json (row counts and energy sums that the upgrade must keep).
The schema comes from the release itself: its migrations run in a git worktree of the tag. The data is the
current demo generator's (made-up, never a real installation), trimmed to keep the file small.
Add a fixture for every release that changes the schema (migrations/) or the secrets format.
"""
from __future__ import annotations

import gzip
import json
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from collector import demo  # noqa: E402

TODAY = date(2026, 12, 1)       # fixed, so the fixture is the same on every build
KEEP_DETAIL_DAYS = 21           # 5-minute and inverter data kept; daily totals keep the whole demo year
DETAIL = ("station_frame", "energy_5min", "energy_hourly", "measurement", "device_frame", "device_text", "raw_payload")
PLAIN_PASSWORD = "fixture-password"   # made up; the 0.1.x secrets file kept the password itself
SECRETS_V1 = {"DEYE_EMAIL": "owner@example.com", "DEYE_PASSWORD": PLAIN_PASSWORD, "DEYE_APP_ID": "fixture-app",
              "DEYE_APP_SECRET": "fixture-secret", "DEYE_BASE_URL": "https://eu1-developer.deyecloud.com/v1.0"}
INVOICE = ("FIX-0001", "2026-11-16", "2026-10-15", "2026-11-14", "M1", 210.0, 95.0, 30.1, 14.2, 44.3, 8.86, 53.16)


def old_schema(tag: str, db: Path) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        wt = Path(tmp) / "wt"
        subprocess.run(["git", "-C", str(ROOT), "worktree", "add", "--detach", str(wt), tag], check=True,
                       capture_output=True)
        try:
            subprocess.run([sys.executable, "-I", "-c",
                            "import sys; sys.path.insert(0, sys.argv[1]); from collector.db import connect; connect(sys.argv[2]).close()",
                            str(wt), str(db)], check=True)
        finally:
            subprocess.run(["git", "-C", str(ROOT), "worktree", "remove", "--force", str(wt)], check=True)


def copy_rows(src: Path, dst: Path) -> None:
    conn = sqlite3.connect(dst)
    conn.execute("PRAGMA foreign_keys=OFF")
    conn.execute("ATTACH ? AS d", (str(src),))
    tables = [r[0] for r in conn.execute("SELECT name FROM main.sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' AND name != 'schema_version'")]
    for t in tables:
        cols_old = [r[1] for r in conn.execute(f"PRAGMA main.table_info({t})")]
        cols_new = {r[1] for r in conn.execute(f"PRAGMA d.table_info({t})")}
        cols = [c for c in cols_old if c in cols_new]
        if not cols:
            continue
        conn.execute(f"DELETE FROM main.{t}")
        names = ", ".join(cols)
        conn.execute(f"INSERT INTO main.{t} ({names}) SELECT {names} FROM d.{t}")
    conn.execute("INSERT INTO grid_invoice (invoice_no, issued, period_from, period_to, meter_no, day_kwh, night_kwh, "
                 "energy_ccy, network_ccy, tax_base_ccy, vat_ccy, total_ccy) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", INVOICE)
    conn.commit()
    conn.execute("DETACH d")
    conn.execute("VACUUM")
    conn.close()


def expected(db: Path) -> dict:
    conn = sqlite3.connect(db)
    tables = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")]
    counts = {t: conn.execute(f"SELECT count(*) FROM {t}").fetchone()[0] for t in sorted(tables)}
    sums = dict(zip(("pv_kwh", "load_kwh", "import_kwh", "export_kwh", "charge_kwh", "discharge_kwh"),
                    conn.execute("SELECT round(sum(pv_kwh),3), round(sum(load_kwh),3), round(sum(import_kwh),3), "
                                 "round(sum(export_kwh),3), round(sum(charge_kwh),3), round(sum(discharge_kwh),3) "
                                 "FROM energy_daily").fetchone()))
    versions = [r[0] for r in conn.execute("SELECT version FROM schema_version ORDER BY version")]
    conn.close()
    return {"schema_versions": versions, "row_counts": counts, "energy_daily_sums": sums}


def main(tag: str) -> None:
    out = ROOT / "tests" / "upgrade" / tag
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        src = demo.build(Path(tmp) / "demo.sqlite", today=TODAY)
        conn = sqlite3.connect(src)
        cut = conn.execute("SELECT max(ts_start) FROM energy_5min").fetchone()[0] - KEEP_DETAIL_DAYS * 86400
        for t, col in (("station_frame", "ts"), ("energy_5min", "ts_start"), ("energy_hourly", "hour_ts"),
                       ("measurement", "ts"), ("device_frame", "ts")):
            conn.execute(f"DELETE FROM {t} WHERE {col} < ?", (cut,))
        conn.commit()
        conn.close()
        db = Path(tmp) / "pv.sqlite"
        old_schema(tag, db)
        copy_rows(src, db)
        (out / "expected.json").write_text(json.dumps(expected(db), indent=1) + "\n", encoding="utf-8")
        with open(db, "rb") as f, gzip.GzipFile(out / "pv.sqlite.gz", "wb", mtime=0) as g:
            shutil.copyfileobj(f, g)
    secrets = dict(SECRETS_V1)
    if tuple(int(x) for x in tag.lstrip("v").split(".")) >= (0, 2):
        from collector.secrets import sha256
        secrets["DEYE_PASSWORD_SHA256"] = sha256(secrets.pop("DEYE_PASSWORD"))
    (out / "secrets.json").write_text(json.dumps(secrets, indent=1) + "\n", encoding="utf-8")
    (out / "env").write_text("# made-up settings of the fixture installation\nSTALE_MINUTES=45\nBACKUP_HOUR=3\n",
                              encoding="utf-8")
    print(out, (out / "pv.sqlite.gz").stat().st_size, "bytes")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
