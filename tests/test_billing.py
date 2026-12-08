import unittest
from datetime import date, timedelta
from types import SimpleNamespace

from web import billing


def model(first: str, last: str, imp_day=1.0, imp_night=4.0, price_day=0.15, price_night=0.09, today_frac=0.5):
    days, d = {}, date.fromisoformat(first)
    while d <= date.fromisoformat(last):
        k = d.isoformat()
        days[k] = {"imp_day": imp_day, "imp_night": imp_night, "day_frac": 1.0, "pv": 10.0, "exp_pvgis_now": 20.0,
                   "cost_with_deye": imp_day * price_day + imp_night * price_night}
        d += timedelta(days=1)
    days[last]["day_frac"] = today_frac
    order = sorted(days)
    return SimpleNamespace(days=days, order=order, invoices=[], bench={},
                           range=lambda s, e: [days[x] for x in order if s <= x <= e])


def invoice(no, f, t, issued, day_kwh, night_kwh, total):
    return {"invoice_no": no, "period_from": f, "period_to": t, "issued": issued,
            "day_kwh": day_kwh, "night_kwh": night_kwh, "total_ccy": total}


class BillingTests(unittest.TestCase):
    def test_cycles_projection_and_calibration(self):
        m = model("2026-09-06", "2026-12-07")
        # Deye sees 5 kWh a day; the meter 10% more
        m.invoices = [invoice("1", "2026-09-06", "2026-10-06", "2026-10-15", 34.1, 136.4, 10.0),
                      invoice("2", "2026-10-07", "2026-11-06", "2026-11-14", 34.1, 136.4, 10.0)]
        b = billing.compute(m, today="2026-12-07")
        self.assertEqual(b["reading_day"], 6)
        self.assertEqual(b["issue_lag_days"], 8)
        self.assertAlmostEqual(b["calibration"]["factor"], 1.1, places=3)
        per_day = 1.0 * 0.15 + 4.0 * 0.09
        self.assertAlmostEqual(b["cycles"][0]["estimate_ccy"], 31 * per_day)
        nxt, cur = b["next"], b["running"]
        self.assertEqual((nxt["from"], nxt["to"], nxt["days"]), ("2026-11-07", "2026-12-06", 30))
        self.assertEqual(nxt["expected_issue"], "2026-12-14")
        self.assertAlmostEqual(nxt["estimate_cal_ccy"], 30 * per_day * 1.1)
        self.assertEqual((cur["from"], cur["to"], cur["days_elapsed"], cur["days_left"]), ("2026-12-07", "2027-01-06", 1, 30))
        # half of today done: the other half plus 30 days at the 14-day pace
        self.assertAlmostEqual(cur["accumulated_ccy"], per_day)
        self.assertAlmostEqual(cur["estimate_ccy"], per_day + per_day * 30.5)

    def test_missing_days_are_filled_at_pace(self):
        m = model("2026-10-07", "2026-12-07")
        del m.days["2026-11-20"]
        m.order.remove("2026-11-20")
        m.invoices = [invoice("1", "2026-09-06", "2026-10-06", "2026-10-15", 13, 7, 2.65)]
        b = billing.compute(m, today="2026-12-07")
        first = b["projected"][0]
        self.assertEqual(first["status"], "awaiting_invoice")
        nov = b["projected"][1]
        self.assertEqual(nov["missing_days"], 1)
        self.assertAlmostEqual(nov["estimate_ccy"], 30 * 0.51)
        # pre-PV invoice: no estimate, no calibration
        self.assertIsNone(b["cycles"][0]["estimate_ccy"])
        self.assertEqual(b["calibration"]["factor"], 1.0)

    def test_reading_day_month_end(self):
        self.assertEqual(billing._add_month(date(2026, 1, 7), 6), date(2026, 2, 6))
        self.assertEqual(billing._add_month(date(2026, 3, 10), 6), date(2026, 4, 6))
        self.assertEqual(billing._add_month(date(2026, 12, 7), 6), date(2027, 1, 6))


    def test_without_invoices_calendar_months_or_setting(self):
        self.assertEqual(billing._add_month(date(2026, 10, 19), 0), date(2026, 10, 31))
        self.assertEqual(billing._add_month(date(2026, 12, 1), 0), date(2026, 12, 31))
        m = model("2026-10-19", "2026-12-07")
        b = billing.compute(m, today="2026-12-07")
        self.assertEqual(b["reading_day"], 0)
        self.assertEqual([(c["from"], c["to"]) for c in b["projected"]],
                         [("2026-10-19", "2026-10-31"), ("2026-11-01", "2026-11-30"), ("2026-12-01", "2026-12-31")])
        self.assertEqual(b["calibration"]["factor"], 1.0)
        m.settings = {"billing_reading_day": "15"}
        b = billing.compute(m, today="2026-12-07")
        self.assertEqual(b["reading_day"], 15)
        self.assertEqual(b["running"]["to"], "2026-12-15")


class RemainingTests(unittest.TestCase):
    def test_solar_model_and_last_year(self):
        # 30 recent days: cost falls 0.05 € per kWh of PV
        m = model("2026-11-01", "2026-12-07")
        for i, k in enumerate(m.order):
            m.days[k]["pv"] = float(i % 10)
            m.days[k]["cost_with_deye"] = 2.0 - 0.05 * (i % 10)
        # forecast says 0 kWh PV for the next days; PVGIS 300 kWh in December, recent PV is 4.5 / 20 of it
        m.bench = {"outlook": {"2026-12-08": 0.0, "2026-12-09": 0.0}, "pvgis_now_month": {12: 310.0, 1: 310.0}}
        # invoices one and two years back: the year before was pre-PV (data start 2026-11-01), both regimes
        # are equal only two years back, when the coming days used 1.5× the last 30
        m.invoices = [invoice("a", "2024-11-01", "2024-12-07", None, 300, 0, 0),
                      invoice("b", "2024-12-08", "2025-01-10", None, 510, 0, 0)]
        future = ["2026-12-08", "2026-12-09", "2026-12-10"]
        r = billing._remaining(m, m.invoices, "2026-12-07", future, 0.0, 1.0, "2026-11-01")
        self.assertAlmostEqual(r["solar_fit"]["b_per_kwh"], -0.05)
        self.assertEqual(r["pv_days"], {"forecast": 2, "pvgis": 1})
        self.assertAlmostEqual(r["last_year"]["factor"], (510 / 34) / (300 / 37), places=4)
        self.assertEqual(r["last_year"]["year"], 2024)
        self.assertAlmostEqual(sum(r["weights"].values()), 1.0)
        # two days without sun cost the most seen (2.0), the PVGIS day 10 × 0.225 = 2.25 kWh
        self.assertAlmostEqual(r["parts"]["solar"], 2.0 + 2.0 + (2.0 - 0.05 * 2.25))
