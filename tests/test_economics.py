"""Economics and payback on the demo system: the bill formulas, VAT, feed-in, maintenance and the payback scenarios.

The demo data (collector/demo.py) is a fixed, seeded year of a 10 kWp system, so the figures are stable.
"""
import shutil
import sqlite3
import tempfile
import unittest
from datetime import date
from pathlib import Path

from collector import demo

TODAY = date(2026, 6, 1)


def scenario(**kw) -> dict:
    base = {"name": "t", "label": "t", "price_escalation_pct": 0, "degradation_pct": 0, "discount_rate_pct": 0,
            "battery_replacement_year": None, "battery_replacement_ccy": None,
            "inverter_replacement_year": None, "inverter_replacement_ccy": None}
    return base | kw


class EconomicsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.base = Path(cls.tmp.name) / "base.sqlite"
        demo.build(cls.base, today=TODAY)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def model(self, *sql: tuple):
        """The model of a copy of the demo database with `sql` statements applied first."""
        from web import data
        path = Path(self.tmp.name) / f"{self.id().split('.')[-1]}.sqlite"
        shutil.copy(self.base, path)
        db = sqlite3.connect(path)
        for stmt in sql:
            db.execute(*stmt)
        db.commit()
        db.close()
        conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
        conn.row_factory = sqlite3.Row
        try:
            return data.build(conn)
        finally:
            conn.close()

    def test_daily_bill_formulas(self):
        m = self.model()
        self.assertGreater(len(m.order), 350)
        for day in m.order[:-1]:
            d = m.days[day]
            self.assertAlmostEqual(d["price_day"], 0.30)
            self.assertAlmostEqual(d["price_night"], 0.22)
            self.assertAlmostEqual(d["cost_without"], d["load_day"] * 0.30 + d["load_night"] * 0.22, places=6)
            self.assertAlmostEqual(d["cost_with"], d["imp_day"] * 0.30 + d["imp_night"] * 0.22, places=6)
            self.assertAlmostEqual(d["benefit"], d["cost_without"] - d["cost_with"] + d["revenue"] - d["opex"], places=6)
            self.assertGreaterEqual(d["cost_without"] + 1e-9, d["cost_with"])  # PV never makes the bill higher
            self.assertEqual(d["revenue"], 0.0)  # no feed-in price in the demo

    def test_vat_is_added_to_prices_entered_without_it(self):
        m = self.model(("UPDATE tariff SET vat_included = 0",),
                       ("INSERT INTO param (key, valid_from, value) VALUES ('vat_rate', '2000-01-02', 0.2)",))
        d = m.days[m.order[10]]
        self.assertAlmostEqual(d["price_day"], 0.36)
        self.assertAlmostEqual(d["price_night"], 0.264)

    def test_single_rate_tariff_prices_every_hour_the_same(self):
        m = self.model(("DELETE FROM tariff",),
                       ("INSERT INTO tariff (valid_from, zone, price_per_kwh, vat_included) VALUES ('2000-01-01', 'single', 0.25, 1)",))
        d = m.days[m.order[10]]
        self.assertAlmostEqual(d["cost_without"], (d["load_day"] + d["load_night"]) * 0.25, places=6)

    def test_feed_in_and_maintenance_change_the_benefit(self):
        base = self.model()
        day = base.order[150]
        m = self.model(("INSERT INTO feed_in_price (price_per_kwh, valid_from) VALUES (0.08, '2000-01-01')",),
                       ("INSERT INTO opex_item (date, description, amount_ccy) VALUES (?, 'service', 120)", (day,)))
        b0, b1 = base.days[day], m.days[day]
        self.assertGreater(b1["exp"], 0)
        self.assertAlmostEqual(b1["revenue"], b1["exp"] * 0.08, places=6)
        self.assertAlmostEqual(b1["benefit"], b0["benefit"] + b1["revenue"] - 120, places=6)

    def test_payback_forecast_is_consistent(self):
        from web import kpi
        m = self.model()
        as_of = m.order[-2]
        pb = kpi.payback(m, as_of)
        self.assertAlmostEqual(pb["capex_total"], 14500)
        self.assertEqual(sorted(pb["profile"]), list(range(1, 13)))
        self.assertTrue(all(v is not None for v in pb["profile"].values()))
        self.assertAlmostEqual(pb["years"], pb["capex_total"] / pb["annual"])
        self.assertTrue(5 < pb["years"] < 20, pb["years"])  # a plausible 10 kWp system at 0.30/0.22
        self.assertGreater(pb["date"], as_of)
        self.assertGreaterEqual(pb["forecast"][-1][1], pb["capex_total"])
        self.assertLess(pb["forecast"][-2][1], pb["capex_total"])
        self.assertAlmostEqual(pb["roi"], 100 * pb["cumulative"] / pb["capex"])  # in %
        self.assertAlmostEqual(pb["cumulative"], sum(m.days[d]["benefit"] for d in m.order if d <= as_of), places=6)

    def test_payback_scenarios_order_and_replacements(self):
        from web import goals
        m = self.model()
        as_of = m.order[-2]
        fc = goals.Forecaster(m, as_of)
        flat = goals.payback_scenario(m, fc, as_of, scenario())
        cheap = goals.payback_scenario(m, fc, as_of, scenario(price_escalation_pct=5))
        worn = goals.payback_scenario(m, fc, as_of, scenario(degradation_pct=1.0))
        repl = goals.payback_scenario(m, fc, as_of, scenario(battery_replacement_year=3, battery_replacement_ccy=4000))
        disc = goals.payback_scenario(m, fc, as_of, scenario(discount_rate_pct=4))
        for x in (flat, cheap, worn, repl, disc):
            self.assertIsNotNone(x["years"], x)
        self.assertLess(cheap["years"], flat["years"])    # rising prices pay back sooner
        self.assertGreater(worn["years"], flat["years"])  # degradation pays back later
        self.assertGreater(repl["years"], flat["years"])  # a replacement costs time
        self.assertGreater(disc["discounted_years"], disc["years"])
        self.assertAlmostEqual(flat["discounted_years"], flat["years"], places=6)

    def test_no_capex_or_no_prices_gives_no_payback(self):
        from web import kpi
        m = self.model(("DELETE FROM tariff",))
        pb = kpi.payback(m, m.order[-2])
        self.assertTrue(all(m.days[d]["benefit"] == 0 for d in m.order))
        self.assertIsNone(pb["years"])
        self.assertIsNone(pb["date"])


if __name__ == "__main__":
    unittest.main()
