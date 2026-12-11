"""Export, import, restore and raw-data retention (collector/portability.py, web/transfer.py; roadmap 0.4.0)."""
import gzip
import io
import json
import os
import shutil
import sqlite3
import tempfile
import threading
import time
import unittest
import zipfile
from datetime import date
from pathlib import Path
from unittest import mock

from collector import backup, demo, portability
from collector.db import connect, save_raw

try:
    from fastapi.testclient import TestClient
except ImportError:
    TestClient = None

TODAY = date(2026, 12, 1)


def energy_sums(path) -> tuple:
    conn = sqlite3.connect(str(path))
    try:
        return conn.execute("SELECT count(*), round(sum(pv_kwh), 3), round(sum(load_kwh), 3) FROM energy_daily").fetchone()
    finally:
        conn.close()


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.shared = tempfile.TemporaryDirectory()
        cls.source = Path(cls.shared.name) / "source.sqlite"
        demo.build(cls.source, TODAY)

    @classmethod
    def tearDownClass(cls):
        cls.shared.cleanup()

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def empty_db(self, name="pv.sqlite") -> Path:
        path = self.dir / name
        conn = connect(path)
        conn.execute("INSERT INTO station (id, name) VALUES (7, 'other')")
        conn.commit()
        conn.close()
        return path


class Portability(Base):
    def test_export_then_import_gives_the_same_data(self):
        dest = self.dir / "export.zip"
        manifest = portability.export_zip(self.source, dest)
        self.assertEqual(manifest["schema_version"], portability.latest_schema())
        self.assertFalse(manifest["contains_secrets"])
        self.assertEqual(manifest["station"], "Demo")
        with zipfile.ZipFile(dest) as z:
            self.assertEqual(sorted(z.namelist()), ["manifest.json", "pv.sqlite"])

        live = self.empty_db()
        work = self.dir / "work"
        work.mkdir()
        summary = portability.replace_live(live, portability.unpack(dest, work))
        self.assertEqual(energy_sums(live), energy_sums(self.source))
        self.assertGreater(summary["days"], 300)
        kept = self.dir / summary["kept_copy"]
        self.assertTrue(kept.exists())
        conn = sqlite3.connect(str(kept))
        self.assertEqual(conn.execute("SELECT name FROM station").fetchone()[0], "other")   # the old data is kept
        conn.close()
        conn = connect(live)
        self.assertIsNotNone(portability.generation(conn))
        conn.close()

    def test_export_has_no_secrets(self):
        (self.dir / "secrets.json").write_text('{"DEYE_PASSWORD_SHA256": "abc"}')
        (self.dir / ".env").write_text("DEYE_PASSWORD=plain\n")
        live = self.dir / "pv.sqlite"
        shutil.copy(self.source, live)
        dest = self.dir / "export.zip"
        portability.export_zip(live, dest)
        with zipfile.ZipFile(dest) as z:
            blob = b"".join(z.read(n) for n in z.namelist())
        self.assertNotIn(b"DEYE_PASSWORD", blob)
        self.assertNotIn(b"DEYE_PASSWORD=plain", blob)

    def test_restore_a_daily_copy(self):
        backups = self.dir / "backups"
        src = sqlite3.connect(str(self.source))
        backup.make_backup(src, backups, date(2026, 11, 30))
        src.close()
        self.assertEqual([b["name"] for b in portability.backups(backups)], ["pv-2026-11-30.sqlite.gz"])
        live = self.empty_db()
        portability.restore(live, "pv-2026-11-30.sqlite.gz", backups)
        self.assertEqual(energy_sums(live), energy_sums(self.source))
        for bad in ("../pv.sqlite", "pv-2026-11-29.sqlite.gz", ""):
            with self.assertRaises(portability.TransferError):
                portability.restore(live, bad, backups)

    def test_only_the_last_three_copies_are_kept(self):
        live = self.empty_db()
        plain = self.dir / "in.sqlite"
        shutil.copy(self.source, plain)
        for i in range(5):
            portability.replace_live(live, plain)     # several in the same second: names must not collide
        self.assertEqual(len(list(self.dir.glob("pv.pre-import-*.sqlite"))), 3)

    def test_refuses_other_files(self):
        work = self.dir / "work"
        work.mkdir()
        txt = self.dir / "a.txt"
        txt.write_text("hello")
        with self.assertRaises(portability.TransferError):
            portability.unpack(txt, work)
        other = self.dir / "other.sqlite"
        sqlite3.connect(str(other)).execute("CREATE TABLE x (a)").connection.close()
        with self.assertRaises(portability.TransferError):
            portability.check_database(other)
        bad_zip = self.dir / "bad.zip"
        with zipfile.ZipFile(bad_zip, "w") as z:
            z.writestr("manifest.json", json.dumps({"format": 99}))
        with self.assertRaises(portability.TransferError):
            portability.unpack(bad_zip, work)

    def test_refuses_data_from_a_newer_version(self):
        newer = self.dir / "newer.sqlite"
        shutil.copy(self.source, newer)
        conn = sqlite3.connect(str(newer))
        conn.execute("INSERT INTO schema_version (version) VALUES (?)", (portability.latest_schema() + 1,))
        conn.commit()
        conn.close()
        with self.assertRaises(portability.TransferError) as ctx:
            portability.check_database(newer)
        self.assertIn("по-нова версия", str(ctx.exception))

    def test_imports_an_older_schema_and_migrates_it(self):
        fixture = Path(__file__).resolve().parent / "upgrade" / "v0.1.5" / "pv.sqlite.gz"
        live = self.empty_db()
        work = self.dir / "work"
        work.mkdir()
        portability.replace_live(live, portability.unpack(fixture, work))
        conn = sqlite3.connect(str(live))
        self.assertEqual(conn.execute("SELECT max(version) FROM schema_version").fetchone()[0], portability.latest_schema())
        conn.close()

    def test_restore_over_a_damaged_database(self):
        live = self.dir / "pv.sqlite"
        shutil.copy(self.source, live)
        with open(live, "r+b") as f:          # wreck the middle of the file
            f.seek(live.stat().st_size // 2)
            f.write(b"\xff" * 200_000)
        plain = self.dir / "in.sqlite"
        shutil.copy(self.source, plain)
        summary = portability.replace_live(live, plain)
        self.assertTrue((self.dir / summary["kept_copy"]).exists())
        conn = sqlite3.connect(str(live))
        self.assertEqual(conn.execute("PRAGMA integrity_check").fetchone()[0], "ok")
        conn.close()
        self.assertEqual(energy_sums(live), energy_sums(self.source))

    def test_damaged_uploads_are_refused_with_a_message(self):
        work = self.dir / "work"
        work.mkdir()
        gz = self.dir / "copy.sqlite.gz"
        with open(self.source, "rb") as src, gzip.open(gz, "wb") as dst:
            shutil.copyfileobj(src, dst)
        data = bytearray(gz.read_bytes())
        data[len(data) // 2:len(data) // 2 + 5000] = os.urandom(5000)
        gz.write_bytes(bytes(data))
        with self.assertRaises(portability.TransferError):
            portability.unpack(gz, work)
        zp = self.dir / "bad.zip"
        with zipfile.ZipFile(zp, "w") as z:
            z.writestr("manifest.json", "[1]")
        with self.assertRaises(portability.TransferError):
            portability.unpack(zp, work)

    def test_restore_over_a_destroyed_database(self):
        live = self.dir / "pv.sqlite"
        live.write_bytes(os.urandom(100_000))
        plain = self.dir / "in.sqlite"
        shutil.copy(self.source, plain)
        summary = portability.replace_live(live, plain)
        self.assertTrue((self.dir / summary["kept_copy"]).exists())
        self.assertEqual(energy_sums(live), energy_sums(self.source))

    def test_imports_a_wal_database_with_another_page_size(self):
        other = self.dir / "other.sqlite"
        src = sqlite3.connect(str(self.source))
        src.execute("VACUUM INTO ?", (str(other),))
        src.close()
        conn = sqlite3.connect(str(other))
        conn.execute("PRAGMA page_size = 8192")
        conn.execute("VACUUM")
        conn.execute("PRAGMA journal_mode = WAL")
        conn.close()
        live = self.empty_db()
        portability.replace_live(live, other)
        self.assertEqual(energy_sums(live), energy_sums(self.source))

    def test_prune_raw(self):
        conn = connect(self.dir / "pv.sqlite")
        now = time.time()
        for age_days in (400, 366, 10):
            with mock.patch("time.time", return_value=now - age_days * 86400):
                save_raw(conn, "/x", {}, {"a": 1})
        conn.commit()
        self.assertEqual(portability.prune_raw(conn, 0, now), 0)
        self.assertEqual(portability.prune_raw(conn, 365, now), 2)
        self.assertEqual(conn.execute("SELECT count(*) FROM raw_payload").fetchone()[0], 1)
        with mock.patch.dict(os.environ, {"RAW_KEEP_DAYS": "nonsense"}):
            self.assertEqual(portability.raw_keep_days(), 365)
        conn.close()


class CollectorRestartsOnNewData(Base):
    def test_run_returns_when_the_generation_changes(self):
        from collector import main
        live = self.empty_db()
        c = main.Collector.__new__(main.Collector)
        c.db = connect(live)
        c.gen = portability.generation(c.db)
        c._secrets_stamp = lambda: 1
        calls = []

        def poll():
            calls.append(1)
            if len(calls) > 3:
                stop.set()     # run() did not notice: stop the loop so the test fails instead of hanging
            other = connect(live)
            portability.set_state(other, portability.GENERATION_KEY, "new")
            other.commit()
            other.close()
        c.poll = poll

        class FastStop(threading.Event):
            def wait(self, timeout=None):
                return self.is_set()
        stop = FastStop()
        portability.set_state(c.db, "backfill_done", "1")
        c.db.commit()
        with mock.patch.dict(os.environ, {"POLL_INTERVAL_SECONDS": "0"}):
            c.run(stop)
        c.db.close()
        self.assertFalse(stop.is_set())
        self.assertEqual(len(calls), 1)


@unittest.skipIf(TestClient is None, "fastapi is not installed")
class TransferApi(Base):
    def setUp(self):
        super().setUp()
        from web import data
        self.data = data
        self.real = data.DB_PATH
        self.live = self.dir / "pv.sqlite"
        shutil.copy(self.source, self.live)
        data.DB_PATH = str(self.live)
        data._model = None
        self.env = mock.patch.dict(os.environ, {"BACKUP_PATH": str(self.dir / "backups")})
        self.env.start()
        from web.app import app
        self.client = TestClient(app)

    def tearDown(self):
        self.env.stop()
        self.data.DB_PATH = self.real
        self.data._model = None
        super().tearDown()

    def kpis(self):
        out = self.client.get("/api/kpi").json()["kpis"]
        out.pop("D03")    # data latency: changes with the clock
        return out

    def test_export_import_round_trip(self):
        kpi = self.kpis()
        res = self.client.get("/api/data/export")
        self.assertEqual(res.status_code, 200)
        self.assertIn("attachment", res.headers["content-disposition"])
        blob = res.content
        # replace the live data with something else, then import the export back
        conn = sqlite3.connect(str(self.live))
        conn.execute("DELETE FROM energy_daily")
        conn.commit()
        conn.close()
        res = self.client.post("/api/data/import", content=blob, headers={"content-type": "application/zip"})
        self.assertEqual(res.status_code, 200, res.text)
        self.assertTrue(res.json()["ok"])
        self.assertEqual(self.kpis(), kpi)

    def test_status_and_bad_upload(self):
        st = self.client.get("/api/data/status").json()
        self.assertGreater(st["storage"]["db_bytes"], 0)
        self.assertEqual(st["backups"], [])
        res = self.client.post("/api/data/import", content=b"not a database")
        self.assertEqual(res.status_code, 400)
        self.assertIn("PV Monitor", res.json()["detail"])
        self.assertEqual(self.client.post("/api/data/import", content=b"").status_code, 400)
        self.assertEqual(self.client.post("/api/data/restore", json={"name": "x"}).status_code, 400)

    def test_export_in_demo_gives_the_owners_data(self):
        with mock.patch("web.demo._real", str(self.live)), mock.patch.object(self.data, "DB_PATH", str(self.dir / "nothing.sqlite")):
            res = self.client.get("/api/data/export")
        self.assertEqual(res.status_code, 200)
        with zipfile.ZipFile(io.BytesIO(res.content)) as z:
            self.assertEqual(json.loads(z.read("manifest.json"))["station"], "Demo")

    def test_export_needs_the_write_password(self):
        with mock.patch.dict(os.environ, {"WRITE_PASSWORD": "pw"}):
            res = self.client.get("/api/data/export")
            self.assertEqual(res.status_code, 401)
            self.assertEqual(res.json()["code"], "password_required")
            self.assertEqual(self.client.get("/api/data/export", headers={"x-write-password": "pw"}).status_code, 200)

    def test_refused_in_demo(self):
        with mock.patch("web.demo.active", return_value=True):
            self.assertEqual(self.client.post("/api/data/import", content=b"x").status_code, 409)
            self.assertEqual(self.client.post("/api/data/restore", json={"name": "x"}).status_code, 409)


if __name__ == "__main__":
    unittest.main()
