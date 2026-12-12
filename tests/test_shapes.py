"""Other Deye systems (roadmap 0.5.0): a single-phase inverter with one PV input and a three-phase one with
four; every page works for both, the pages show the inputs and phases the inverter has, and the collector
asks Deye only for the points the inverter reports. Also: station choice and invoices from CSV."""
import os
import shutil
import sqlite3
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest import mock

from collector import demo
from collector.main import HISTORY_POINT_BATCHES, history_points

try:
    from fastapi.testclient import TestClient
except ImportError:
    TestClient = None

TODAY = date(2026, 12, 1)
PAGES = ["/", "/production", "/battery", "/grid", "/economics", "/quality", "/health", "/goals", "/analysis",
         "/settings", "/setup"]
APIS = ["/api/kpi", "/api/series", "/api/inverter", "/api/billing", "/api/quality", "/api/status", "/api/compat",
        "/api/goals", "/api/health"]


class HistoryPoints(unittest.TestCase):
    ALL = {k for b in HISTORY_POINT_BATCHES for k in b}

    def test_nothing_known_gives_the_defaults(self):
        self.assertEqual(history_points(set(), set()), HISTORY_POINT_BATCHES)

    def test_unused_inputs_and_missing_phases_are_left_out(self):
        known = {k for k in self.ALL if "L2" not in k and "L3" not in k} | {
            f"DC{q}PV{n}" for q in ("Power", "Voltage", "Current") for n in (3, 4)}
        flat = [k for b in history_points(known, set()) for k in b]
        self.assertTrue(all(len(b) <= 5 for b in history_points(known, set())))
        self.assertNotIn("DCPowerPV3", flat)              # reported at 0 V: not in use
        self.assertNotIn("GridVoltageL2", flat)
        self.assertIn("GridVoltageL1", flat)
        flat = [k for b in history_points(known, {3, 4}) for k in b]
        self.assertIn("DCCurrentPV4", flat)
        self.assertEqual(len(flat), len(set(flat)))


@unittest.skipIf(TestClient is None, "fastapi is not installed")
class Shapes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.dbs = {}
        for shape in ("1p1m", "3p4m"):
            cls.dbs[shape] = demo.build(Path(cls.tmp.name) / shape / "pv.sqlite", TODAY, shape)
        from web import data
        cls.data = data
        cls.real = data.DB_PATH
        from web.app import app
        cls.client = TestClient(app)

    @classmethod
    def tearDownClass(cls):
        cls.data.DB_PATH = cls.real
        cls.data._model = None
        cls.tmp.cleanup()

    def use(self, shape):
        self.data.DB_PATH = str(self.dbs[shape])
        self.data._model = None

    def test_every_page_works(self):
        for shape in self.dbs:
            self.use(shape)
            for path in PAGES + APIS:
                with self.subTest(shape=shape, path=path):
                    self.assertEqual(self.client.get(path).status_code, 200)

    def test_inputs_and_phases(self):
        for shape, inputs, phases, rated in (("1p1m", 1, 1, 6.0), ("3p4m", 4, 3, 15.0)):
            with self.subTest(shape):
                self.use(shape)
                k = self.client.get("/api/kpi", params={"from": "2026-11-01", "to": "2026-11-30"}).json()
                self.assertEqual([x["ch"] for x in k["mppts"]], list(range(1, inputs + 1)))
                self.assertTrue(all(x["specific"] and x["specific"] > 0 for x in k["mppts"]))
                c = self.client.get("/api/compat").json()["inverter"]
                self.assertEqual((c["phases"], c["rated_kw"], len(c["mppts"])), (phases, rated, inputs))
                page = self.client.get("/production").text
                self.assertIn(f"PV{inputs} = ", page)
                self.assertNotIn(f"PV{inputs + 1} = ", page)
                inv = self.client.get("/api/inverter", params={"day": "2026-11-20"}).json()
                self.assertTrue(inv["series"][f"DCPowerPV{inputs}"])

    def test_single_phase_is_not_an_outage(self):
        self.use("1p1m")
        months = self.client.get("/api/health").json()["months"]   # L2 and L3 are reported at 0 V
        self.assertEqual(sum(x["outages"] or 0 for x in months), 0)


@unittest.skipIf(TestClient is None, "fastapi is not installed")
class StationChoiceAndCsv(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = Path(self.tmp.name) / "pv.sqlite"
        demo.build(self.db, TODAY, "1p1m")
        from web import data
        self.data = data
        self.real = data.DB_PATH
        data.DB_PATH = str(self.db)
        data._model = None
        from web.app import app
        self.client = TestClient(app)

    def tearDown(self):
        self.data.DB_PATH = self.real
        self.data._model = None
        self.tmp.cleanup()

    def test_station_choice(self):
        bad = self.client.put("/api/setup/deye/choice", json={"station_id": 99})
        self.assertEqual(bad.status_code, 409)                        # the demo data belongs to station 1
        ok = self.client.put("/api/setup/deye/choice", json={"station_id": 1, "device_sn": "ABC123"})
        self.assertEqual(ok.status_code, 200)
        conn = sqlite3.connect(self.db)
        self.assertEqual(dict(conn.execute("SELECT key, value FROM app_setting WHERE key LIKE 'deye_%'").fetchall()),
                         {"deye_station_id": "1", "deye_device_sn": "ABC123"})
        conn.close()
        self.assertEqual(self.client.put("/api/setup/deye/choice", json={"station_id": 1, "device_sn": "a b"}).status_code, 422)

    def test_collector_follows_the_choice(self):
        from collector import main
        from collector.db import connect
        c = main.Collector.__new__(main.Collector)
        c.db = connect(self.db)
        c.station_id, c.inverter_sn = 1, "DEMO000001"
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("DEYE_STATION_ID", None)
            os.environ.pop("DEYE_DEVICE_SN", None)
            self.assertFalse(c.choice_changed())
            c.db.execute("INSERT INTO app_setting (key, value) VALUES ('deye_station_id', '2')")
            self.assertTrue(c.choice_changed())
        c.db.close()

    def test_invoices_from_csv(self):
        text = ("от;до;ден;нощ;сума;номер\n"
                "01.09.2026;30.09.2026;310,5;120;98,40;A-1\n"
                "01.10.2026;31.10.2026;290;110;91,00;A-2\n"
                "15.10.2026;20.10.2026;1;1;1;A-3\n"
                "01.11.2026;30.11.2026;abc;1;1;A-4\n")
        r = self.client.post("/api/settings/invoices/csv", json={"csv": text}).json()
        self.assertEqual(r["valid"], 2)
        self.assertEqual([x["error"] is None for x in r["rows"]], [True, True, False, False])
        r = self.client.post("/api/settings/invoices/csv?save=true", json={"csv": text}).json()
        self.assertEqual(r["saved"], 2)
        conn = sqlite3.connect(self.db)
        self.assertEqual(conn.execute("SELECT invoice_no, day_kwh, total_ccy FROM grid_invoice WHERE invoice_no = 'A-1'").fetchone(),
                         ("A-1", 310.5, 98.4))
        conn.close()
        again = self.client.post("/api/settings/invoices/csv", json={"csv": text}).json()
        self.assertEqual(again["valid"], 0)                            # all overlap now
        self.assertEqual(self.client.post("/api/settings/invoices/csv", json={"csv": "a,b\n1,2\n"}).status_code, 400)
        self.assertIn("pdftotext", self.client.get("/api/settings/invoices/pdf-support").json())


if __name__ == "__main__":
    unittest.main()
