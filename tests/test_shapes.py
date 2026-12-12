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
        flat = [k for b in history_points(known, None) for k in b]    # first backfill: every listed input
        self.assertIn("DCPowerPV3", flat)
        self.assertIn("DCVoltagePV4", flat)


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
        sn = sqlite3.connect(self.db).execute("SELECT device_sn FROM device_frame LIMIT 1").fetchone()[0]
        other = self.client.put("/api/setup/deye/choice", json={"station_id": 1, "device_sn": "ABC123"})
        self.assertEqual(other.status_code, 409)                      # data of another inverter is here
        ok = self.client.put("/api/setup/deye/choice", json={"station_id": 1})
        self.assertEqual(ok.status_code, 200)
        conn = sqlite3.connect(self.db)
        self.assertEqual(dict(conn.execute("SELECT key, value FROM app_setting WHERE key LIKE 'deye_%'").fetchall()),
                         {"deye_station_id": "1", "deye_device_sn": sn})   # the inverter with data is kept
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

    def test_collector_waits_for_a_choice(self):
        from collector import main
        from collector.db import connect

        class Fake:
            def __init__(self, stations, inverters):
                self.stations, self.inverters = stations, inverters

            def station_list(self):
                return {"stationList": [{"id": i, "name": f"S{i}", "startOperatingTime": 1_700_000_000}
                                        for i in self.stations]}

            def station_devices(self, ids):
                return {"deviceListItems": [{"deviceSn": sn, "deviceType": "INVERTER", "stationId": ids[0]}
                                            for sn in self.inverters]}

        empty = Path(self.tmp.name) / "empty.sqlite"
        c = main.Collector.__new__(main.Collector)
        c.db = connect(empty)
        c.call = lambda job, ep, req, fn: fn()
        c.station_id = c.inverter_sn = None
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("DEYE_STATION_ID", None)
            os.environ.pop("DEYE_DEVICE_SN", None)
            c.client = Fake([7, 8], ["A"])
            with self.assertRaises(main.NeedChoice):
                c.discover()
            self.assertIsNone(c.db.execute("SELECT 1 FROM station").fetchone())     # nothing stored yet
            c.client = Fake([7], ["A", "B"])
            with self.assertRaises(main.NeedChoice):
                c.discover()
            c.db.execute("INSERT INTO app_setting (key, value) VALUES ('deye_device_sn', 'B')")
            c.discover()
            self.assertEqual((c.station_id, c.inverter_sn), (7, "B"))
            c.db.execute("DELETE FROM app_setting")
            c.client = Fake([7, 8], ["A"])
            c.db.execute("INSERT INTO app_setting (key, value) VALUES ('deye_station_id', '8')")
            c.discover()
            self.assertEqual((c.station_id, c.inverter_sn), (8, "A"))
        c.db.close()
        # an installation that already has data keeps its station and inverter without a choice
        c = main.Collector.__new__(main.Collector)
        c.db = connect(self.db)
        c.call = lambda job, ep, req, fn: fn()
        sn = c.db.execute("SELECT device_sn FROM device_frame LIMIT 1").fetchone()[0]
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("DEYE_STATION_ID", None)
            os.environ.pop("DEYE_DEVICE_SN", None)
            c.client = Fake([5, 1], [sn, "Z"])
            c.discover()
            self.assertEqual((c.station_id, c.inverter_sn), (1, sn))
        c.db.close()

    def test_csv_numbers(self):
        from web.admin import _csv_number, parse_invoice_csv
        cases = [("310.5", False, "310.5"), ("310,5", False, "310.5"), ("1.234,56", True, "1234.56"),
                 ("1,234.56", False, "1234.56"), ("1.234", True, "1234"), ("1.234", False, "1.234"),
                 ("1 234,5", True, "1234.5"), ("1\u00a0234,5", True, "1234.5")]
        for v, comma, want in cases:
            self.assertEqual(_csv_number(v, comma), want, v)
        semi = "sep=;\nот;до;Дневна (kWh);нощ;сума;номер\n2020-01-01;2020-01-31;310.5;120.25;98.40;N1\n"
        x = parse_invoice_csv(semi)[0]["invoice"]
        self.assertEqual((x["day_kwh"], x["night_kwh"], x["total_ccy"]), (310.5, 120.25, 98.4))   # dots in a ";" file
        quoted = 'from,to,day,night,total,number\n2020-01-01,2020-01-31,"310,5",120,"1.234,56",N1\n'
        x = parse_invoice_csv(quoted)[0]["invoice"]
        self.assertEqual((x["day_kwh"], x["total_ccy"]), (310.5, 1234.56))
        tab = "from\tto\tday\tnight\ttotal\tnumber\n2020-01-01\t2020-01-31\t310,5\t120\t99\tN1\n"
        self.assertEqual(parse_invoice_csv(tab)[0]["invoice"]["day_kwh"], 310.5)
        nan = "from,to,day,night,total,number\n2020-01-01,2020-01-31,nan,120,inf,N1\n"
        self.assertIsNone(parse_invoice_csv(nan)[0]["invoice"])

    def test_csv_duplicates_and_bad_text(self):
        text = ("от;до;ден;нощ;сума;номер\n"
                "01.09.2026;30.09.2026;310,5;120;98,40;A-1\n"
                "01.10.2026;31.10.2026;290;110;91,00;A-1\n")
        r = self.client.post("/api/settings/invoices/csv", json={"csv": text}).json()
        self.assertEqual([x["error"] for x in r["rows"]], [None, "Номерът се повтаря във файла"])
        self.client.post("/api/settings/invoices/csv?save=true", json={"csv": text})
        moved = text.replace("2026", "2027")
        r = self.client.post("/api/settings/invoices/csv", json={"csv": moved}).json()
        self.assertEqual(r["rows"][0]["error"], "Фактура „A-1“ вече е въведена")
        self.assertEqual(self.client.post("/api/settings/invoices/csv", content='{"csv": "from;to\\n\\ud800;x\\n"}',
                                          headers={"Content-Type": "application/json"}).status_code, 400)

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
