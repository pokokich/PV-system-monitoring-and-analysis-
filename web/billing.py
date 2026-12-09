"""Billing cycles and the estimated amount of the next electricity bills.

A billing cycle is the period between two meter readings (often not a calendar month).
Invoiced cycles come from the entered invoices (grid_invoice, view billing_cycle). The cycles
after the last invoice are projected: the next one starts the day after the last reading and
ends on the usual reading day of the following month (the median of the invoices, else the
setting billing_reading_day, else calendar months).

Estimate of a cycle = Deye grid import per hour, split into day/night by the tariff zone,
× the dated price per kWh from Settings + VAT. Fixed monthly fees are not included. With
invoices, a calibration factor (meter kWh / Deye kWh over the last invoiced cycles) corrects
Deye's metering difference against the utility meter. Amounts are in the installation's currency.
"""
from __future__ import annotations

from datetime import date, timedelta
from statistics import median

CALIBRATION_CYCLES = 3      # last invoiced cycles with a Deye estimate used for the factor
CALIBRATION_LIMITS = (0.7, 1.5)
PACE_DAYS = 14              # complete days before today that give the daily pace of the running cycle
FIT_DAYS = 30               # complete days used to fit cost against PV and for the seasonal comparison
# Weights of the three ways to forecast the remaining days of the running cycle; a part without
# enough data drops out and the others share its weight
WEIGHTS = {"solar": 0.5, "pace": 0.25, "last_year": 0.25}


def _d(s: str) -> date:
    return date.fromisoformat(s)


def _add_month(start: date, reading_day: int) -> date:
    """End of the cycle that starts on `start`: the reading day about a month later (20-40 days).
    reading_day 0 = calendar months: the last day of the start's month."""
    if not reading_day:
        nxt = date(start.year + (start.month == 12), start.month % 12 + 1, 1)
        return nxt - timedelta(days=1)
    def at(y: int, mo: int) -> date:
        while mo > 12:
            y, mo = y + 1, mo - 12
        return date(y, mo, min(reading_day, 28))
    target = start + timedelta(days=30)
    end = at(target.year, target.month)
    if (end - start).days < 20:
        end = at(target.year, target.month + 1)
    elif (end - start).days > 40:
        end = at(target.year if target.month > 1 else target.year - 1, target.month - 1 or 12)
    return end


def _sum(m, start: str, end: str) -> dict:
    """Deye import and its cost (with VAT) over the days of the model between start and end."""
    days = m.range(start, end)
    return {
        "days_with_data": len(days),
        "kwh_day": sum(x["imp_day"] for x in days),
        "kwh_night": sum(x["imp_night"] for x in days),
        "ccy": sum(x["cost_with_deye"] for x in days),
    }


def _complete_days(m, today: str, n: int) -> list[dict]:
    start = (_d(today) - timedelta(days=n)).isoformat()
    end = (_d(today) - timedelta(days=1)).isoformat()
    return m.range(start, end)


def _solar_fit(days: list[dict]) -> dict | None:
    """Cost per day (Deye, currency) = a + b × PV kWh, least squares over recent days; b ≤ 0."""
    pts = [(x["pv"], x["cost_with_deye"]) for x in days]
    if len(pts) < 10:
        return None
    n = len(pts)
    mx, my = sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n
    sxx = sum((p[0] - mx) ** 2 for p in pts)
    b = sum((p[0] - mx) * (p[1] - my) for p in pts) / sxx if sxx > 0 else 0.0
    b = min(b, 0.0)
    a = my - b * mx
    lo, hi = min(p[1] for p in pts), max(p[1] for p in pts)
    return {"a": a, "b": b, "lo": lo, "hi": hi, "days": n}


def _expected_pv(m, day: str, ratio: float) -> tuple[float, str]:
    """Weather forecast when there is one for the day, else PVGIS for the month × recent actual/PVGIS."""
    outlook = (m.bench or {}).get("outlook") or {}
    if day in outlook:
        return outlook[day], "forecast"
    month = _d(day).month
    per_month = ((m.bench or {}).get("pvgis_now_month") or {}).get(month) or 0.0
    dim = (date(_d(day).year + (month == 12), month % 12 + 1, 1) - date(_d(day).year, month, 1)).days
    return per_month / dim * ratio, "pvgis"


def _meter_kwh_per_day(invoices: list[dict], day: date) -> float | None:
    for inv in invoices:
        if inv["period_from"] <= day.isoformat() <= inv["period_to"] and inv.get("day_kwh") is not None:
            n = (_d(inv["period_to"]) - _d(inv["period_from"])).days + 1
            return ((inv["day_kwh"] or 0) + (inv["night_kwh"] or 0)) / n
    return None


def _seasonal_factor(invoices: list[dict], first_data: str | None, today: str, future: list[str]) -> dict | None:
    """How much more (or less) a day of the remaining period used than a day of the last 30 days, one year
    earlier, by the utility meter (the invoices are right also where Deye miscounted). Both windows must be
    in the same regime (both before or both with the PV system); otherwise the year before is used."""
    if not future:
        return None
    t = _d(today)
    for years in (1, 2, 3):
        def back(d: date) -> date:
            try:
                return d.replace(year=d.year - years)
            except ValueError:
                return d.replace(year=d.year - years, day=28)
        past = [back(t - timedelta(days=i)) for i in range(1, FIT_DAYS + 1)]
        fut = [back(_d(x)) for x in future]
        if first_data:
            regimes = {x.isoformat() >= first_data for x in past + fut}
            if len(regimes) > 1:
                continue
        pv = [_meter_kwh_per_day(invoices, x) for x in past]
        fv = [_meter_kwh_per_day(invoices, x) for x in fut]
        if None in pv or None in fv or not sum(pv):
            continue
        return {"factor": (sum(fv) / len(fv)) / (sum(pv) / len(pv)), "year": t.year - years}
    return None


def _remaining(m, invoices, today: str, future: list[str], extra_days: float, pace: float, first_data) -> dict:
    """Cost of the rest of the running cycle: weighted mix of the solar model, the recent pace and
    last year's seasonal change. `extra_days` (rest of today, days without data) go at the pace."""
    recent = _complete_days(m, today, FIT_DAYS)
    fit = _solar_fit(recent)
    exp_pv = sum(x["exp_pvgis_now"] for x in recent if x.get("exp_pvgis_now"))
    ratio = sum(x["pv"] for x in recent if x.get("exp_pvgis_now")) / exp_pv if exp_pv else 1.0
    pace30 = sum(x["cost_with_deye"] for x in recent) / len(recent) if recent else pace

    out = {"ccy": pace * extra_days, "weights": {}, "parts": {}, "pv_days": {"forecast": 0, "pvgis": 0},
           "pv_expected_kwh": 0.0, "pv_ratio_to_pvgis": ratio, "pace_ccy_per_day": pace}
    parts: dict[str, float] = {"pace": pace * len(future)}
    if fit:
        solar = 0.0
        for day in future:
            pv, src = _expected_pv(m, day, ratio)
            out["pv_days"][src] += 1
            out["pv_expected_kwh"] += pv
            solar += min(max(fit["a"] + fit["b"] * pv, fit["lo"]), fit["hi"])
        parts["solar"] = solar
        out["solar_fit"] = {"a": fit["a"], "b_per_kwh": fit["b"], "days": fit["days"]}
    season = _seasonal_factor(invoices, first_data, today, future)
    if season:
        parts["last_year"] = pace30 * season["factor"] * len(future)
        out["last_year"] = season
    w = {k: WEIGHTS[k] for k in parts}
    total_w = sum(w.values())
    w = {k: v / total_w for k, v in w.items()}
    out["weights"] = w
    out["parts"] = {k: v + pace * extra_days for k, v in parts.items()}
    out["ccy"] += sum(parts[k] * w[k] for k in parts)
    return out


def compute(m, today: str | None = None) -> dict:
    invoices = sorted((i for i in m.invoices if i.get("period_from") and i.get("period_to")), key=lambda i: i["period_from"])
    today = today or (m.order[-1] if m.order else date.today().isoformat())
    first_data = m.order[0] if m.order else None

    cycles = []
    for inv in invoices:
        n_days = (_d(inv["period_to"]) - _d(inv["period_from"])).days + 1
        c = {"from": inv["period_from"], "to": inv["period_to"], "days": n_days, "status": "invoiced",
             "invoice_no": inv["invoice_no"], "issued": inv.get("issued"),
             "meter_kwh_day": inv.get("day_kwh"), "meter_kwh_night": inv.get("night_kwh"),
             "invoice_ccy": inv.get("total_ccy"), "estimate_ccy": None, "deviation_pct": None}
        if first_data and inv["period_from"] >= first_data:
            s = _sum(m, inv["period_from"], inv["period_to"])
            if s["days_with_data"] >= n_days - 1:   # a missing day or two is filled at the cycle's own pace
                est = s["ccy"] * n_days / max(s["days_with_data"], 1)
                c.update(estimate_ccy=est, deye_kwh_day=s["kwh_day"], deye_kwh_night=s["kwh_night"])
                if est > 0 and c["invoice_ccy"] is not None:
                    c["deviation_pct"] = (est - c["invoice_ccy"]) / c["invoice_ccy"] * 100
        cycles.append(c)

    # Calibration: meter kWh / Deye kWh over the last few invoiced cycles (weighted by energy, so
    # that tiny summer bills with whole-kWh meter rounding do not dominate)
    with_est = [c for c in cycles if c["estimate_ccy"] is not None and c["meter_kwh_day"] is not None]
    with_est = with_est[-CALIBRATION_CYCLES:]
    factor = 1.0
    deye_kwh = sum(c["deye_kwh_day"] + c["deye_kwh_night"] for c in with_est)
    if deye_kwh > 0:
        meter_kwh = sum((c["meter_kwh_day"] or 0) + (c["meter_kwh_night"] or 0) for c in with_est)
        factor = min(max(meter_kwh / deye_kwh, CALIBRATION_LIMITS[0]), CALIBRATION_LIMITS[1])

    recent = invoices[-12:]
    try:
        setting_day = min(max(int((getattr(m, "settings", None) or {}).get("billing_reading_day") or 0), 0), 28)
    except ValueError:
        setting_day = 0
    reading_day = int(median(_d(i["period_to"]).day for i in recent)) if recent else setting_day
    lags = [(_d(i["issued"]) - _d(i["period_to"])).days for i in recent if i.get("issued")]
    issue_lag = int(median(lags)) if lags else 7

    # Daily pace: Deye cost of the last complete days before today
    pace_from = (_d(today) - timedelta(days=PACE_DAYS)).isoformat()
    pace_to = (_d(today) - timedelta(days=1)).isoformat()
    ps = _sum(m, pace_from, pace_to)
    pace = ps["ccy"] / ps["days_with_data"] if ps["days_with_data"] else 0.0

    # Projected cycles from the last reading until the one that contains today
    projected = []
    if invoices:
        start = _d(invoices[-1]["period_to"]) + timedelta(days=1)
    elif first_data:
        start = _d(first_data)
    else:
        start = None
    t = _d(today)
    while start is not None and start <= t:
        end = _add_month(start, reading_day)
        n_days = (end - start).days + 1
        s = _sum(m, start.isoformat(), min(end, t).isoformat())
        running = end >= t
        c = {"from": start.isoformat(), "to": end.isoformat(), "days": n_days,
             "status": "running" if running else "awaiting_invoice",
             "expected_issue": (end + timedelta(days=issue_lag)).isoformat(),
             "deye_kwh_day": s["kwh_day"], "deye_kwh_night": s["kwh_night"],
             "accumulated_ccy": s["ccy"], "accumulated_cal_ccy": s["ccy"] * factor}
        if running:
            missing = max((t - start).days + 1 - s["days_with_data"], 0)
            today_left = 1 - min(m.days[today]["day_frac"], 1.0) if today in m.days else 0.0
            future = [(t + timedelta(days=i)).isoformat() for i in range(1, (end - t).days + 1)]
            parts = _remaining(m, invoices, today, future, today_left + missing, pace, first_data)
            est = s["ccy"] + parts["ccy"]
            c.update(days_elapsed=(t - start).days + 1, days_left=(end - t).days, missing_days=missing,
                     method={k: v for k, v in parts.items() if k != "ccy"})
        else:
            missing = max(n_days - s["days_with_data"], 0)
            own_pace = s["ccy"] / s["days_with_data"] if s["days_with_data"] else pace
            est = s["ccy"] + own_pace * missing
            c["missing_days"] = missing
        c.update(estimate_ccy=est, estimate_cal_ccy=est * factor)
        projected.append(c)
        start = end + timedelta(days=1)

    return {
        "today": today, "reading_day": reading_day, "issue_lag_days": issue_lag,
        "calibration": {"factor": factor, "cycles": [c["from"] for c in with_est]},
        "pace_ccy_per_day": pace, "pace_cal_ccy_per_day": pace * factor,
        "cycles": cycles, "projected": projected,
        "next": next((c for c in projected if c["status"] == "awaiting_invoice"), None),
        "running": next((c for c in projected if c["status"] == "running"), None),
    }
