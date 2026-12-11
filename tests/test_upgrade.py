"""Upgrade from every released schema keeps the data (roadmap 0.4.0, release criterion 2).

Each folder in tests/upgrade/ is an installation as a release left it (scripts/make_upgrade_fixture.py):
its database schema, its secrets file format and a .env. The current code opens it; nothing may be lost.
"""
import gzip
import json
import os
import shutil
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from collector import secrets
from collector.db import MIGRATIONS, connect

try:
    from fastapi.testclient import TestClient
except ImportError:
    TestClient = None

FIXTURES = Path(__file__).resolve().parent / "upgrade"
LATEST = max(int(p.name[:3]) for p in MIGRATIONS.glob("[0-9][0-9][0-9]_*.sql"))


def install(fixture: Path, tmp: Path) -> Path:
    db = tmp / "pv.sqlite"
    with gzip.open(fixture / "pv.sqlite.gz") as src, open(db, "wb") as dst:
        shutil.copyfileobj(src, dst)
    shutil.copy(fixture / "secrets.json", tmp / "secrets.json")
    shutil.copy(fixture / "env", tmp / ".env")   # stored as "env": .gitignore keeps every .env out of git
    return db


class Upgrade(unittest.TestCase):
    def fixtures(self):
        found = sorted(p for p in FIXTURES.iterdir() if (p / "pv.sqlite.gz").exists())
        self.assertGreaterEqual(len(found), 2)
        return found

    def test_schema_and_rows_survive(self):
        for fx in self.fixtures():
            with self.subTest(fx.name), tempfile.TemporaryDirectory() as tmp:
                exp = json.loads((fx / "expected.json").read_text(encoding="utf-8"))
                db = install(fx, Path(tmp))
                conn = connect(db)
                versions = [r[0] for r in conn.execute("SELECT version FROM schema_version ORDER BY version")]
                self.assertEqual(versions, list(range(1, LATEST + 1)))
                self.assertEqual(conn.execute("PRAGMA integrity_check").fetchone()[0], "ok")
                for table, count in exp["row_counts"].items():
                    if table == "schema_version":
                        continue
                    self.assertEqual(conn.execute(f"SELECT count(*) FROM {table}").fetchone()[0], count, table)
                sums = conn.execute("SELECT round(sum(pv_kwh),3), round(sum(load_kwh),3), round(sum(import_kwh),3), "
                                    "round(sum(export_kwh),3), round(sum(charge_kwh),3), round(sum(discharge_kwh),3) "
                                    "FROM energy_daily").fetchone()
                self.assertEqual(list(sums), list(exp["energy_daily_sums"].values()))
                conn.close()
                if exp["schema_versions"][-1] < LATEST:   # an older schema gets a copy before migrating
                    self.assertTrue(list(Path(tmp).glob("pv.pre-*.sqlite")))

    def test_secrets_file_keeps_access_and_drops_a_plain_password(self):
        for fx in self.fixtures():
            with self.subTest(fx.name), tempfile.TemporaryDirectory() as tmp:
                install(fx, Path(tmp))
                env = {k: v for k, v in os.environ.items() if not k.startswith("DEYE_")}
                env["SECRETS_PATH"] = str(Path(tmp) / "secrets.json")
                with mock.patch.dict(os.environ, env, clear=True):
                    self.assertEqual(secrets.deye_password_sha256(), secrets.sha256("fixture-password"))
                    self.assertTrue(secrets.deye_ready())
                    stored = json.loads((Path(tmp) / "secrets.json").read_text(encoding="utf-8"))
                    self.assertNotIn("DEYE_PASSWORD", stored)

    @unittest.skipIf(TestClient is None, "fastapi is not installed")
    def test_dashboard_reads_the_upgraded_data(self):
        from web import data
        from web.app import app
        client = TestClient(app)
        saved = data.DB_PATH
        try:
            for fx in self.fixtures():
                with self.subTest(fx.name), tempfile.TemporaryDirectory() as tmp:
                    exp = json.loads((fx / "expected.json").read_text(encoding="utf-8"))
                    db = install(fx, Path(tmp))
                    connect(db).close()
                    data.DB_PATH, data._model = str(db), None
                    r = client.get("/api/kpi", params={"from": "2020-01-01", "to": "2030-12-31"})
                    self.assertEqual(r.status_code, 200)
                    self.assertAlmostEqual(r.json()["kpis"]["E01"]["value"], exp["energy_daily_sums"]["pv_kwh"], delta=0.05)
                    for path in ("/", "/economics", "/health", "/settings", "/api/billing", "/api/quality"):
                        self.assertEqual(client.get(path).status_code, 200, path)
        finally:
            data.DB_PATH, data._model = saved, None


if __name__ == "__main__":
    unittest.main()
