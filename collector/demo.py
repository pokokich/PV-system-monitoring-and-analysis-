"""Example data for the demo mode: one made-up year of a 10 kWp system with a 10 kWh battery.

Other shapes of system (SHAPES) test that every page works whatever the inverter looks like:
"1p1m" is a single-phase inverter with one PV input, "3p4m" a three-phase one with four.

Nothing here comes from a real installation. The numbers follow a simple model (sun height by
date and hour, random cloudy days, a household load profile, a battery that charges from surplus
and discharges at night), good enough to show every page of the dashboard before the owner has
connected their own Deye system.

    python -m collector.demo build data/demo/pv.sqlite [shape]
"""
from __future__ import annotations

import json
import math
import random
import sys
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from . import energy, store
from .db import connect
from .tariffs import PRESETS

TZ_NAME = "Europe/Vienna"
LAT, LON = 48.2, 16.4
BATT_KWH, SOC_MIN = 10.24, 10.0
DAYS = 400
INVERTER_DAYS = 90  # Deye keeps inverter points about 90 days; the demo does the same
SN = "DEMO000001"
# (name, panels, panel Wp, azimuth °, tilt °) per MPPT input, and the phases of the inverter
SHAPES = {
    "default": {"phases": 3, "rated_w": 10000, "arrays": [("South roof", 12, 450, 180, 30), ("West roof", 10, 460, 260, 30)]},
    "1p1m": {"phases": 1, "rated_w": 6000, "arrays": [("Roof", 14, 430, 180, 35)]},
    "3p4m": {"phases": 3, "rated_w": 15000, "arrays": [("South roof", 12, 450, 180, 30), ("West roof", 8, 450, 260, 30),
                                     ("East roof", 8, 450, 100, 30), ("Carport", 6, 430, 180, 10)]},
}
# PVGIS-like kWh/kWp per month (south 30°; the west array gets a bit less)
PVGIS_SOUTH = [38, 58, 92, 118, 136, 140, 146, 132, 100, 72, 40, 30]

SEED_SQL = """
INSERT INTO battery_config (valid_from, valid_to, modules, kwh_per_module, soc_min_normal, soc_min_emergency, status)
VALUES (:start, NULL, 2, 5.12, 10, 5, 'confirmed');
INSERT INTO capex_item (date, description, amount_ccy, vat_included, status)
VALUES (:start, 'PV system with battery (example)', 14500.00, 1, 'invoiced');
INSERT INTO tariff (valid_from, valid_to, zone, price_per_kwh, vat_included, note)
VALUES (:start, NULL, 'day', 0.30, 1, 'example'),
       (:start, NULL, 'night', 0.22, 1, 'example');
"""


def _sun(day: date, hour: float) -> float:
    """Clear-sky output per kWp (0..1) from a rough sun height."""
    decl = 23.44 * math.sin(math.radians(360 / 365 * (day.timetuple().tm_yday - 81)))
    ha = (hour - 12.5) * 15
    lat, d = math.radians(LAT), math.radians(decl)
    alt = math.asin(math.sin(lat) * math.sin(d) + math.cos(lat) * math.cos(d) * math.cos(math.radians(ha)))
    return max(math.sin(alt), 0.0) ** 1.2 * 0.85


def _load(day: date, hour: float, rnd: random.Random) -> float:
    """Household load in W: base, breakfast, evening peak, more in winter."""
    winter = 1 + 0.35 * math.cos(math.radians(360 / 365 * (day.timetuple().tm_yday - 15)))
    w = 350 + 900 * math.exp(-((hour - 7.5) / 1.0) ** 2) + 1600 * math.exp(-((hour - 19.5) / 1.8) ** 2)
    if rnd.random() < 0.03:  # washing machine, oven...
        w += 2000
    return w * winter


def _kwp(shape: dict) -> float:
    return sum(n * wp for _, n, wp, _, _ in shape["arrays"]) / 1000


def _inverter_frame(db, metrics, ts: int, day: date, hour: float, pv: float, batt: float, load: float,
                    shape: dict) -> None:
    """Power, voltage and current per PV input, grid voltage and load per phase and temperatures,
    as the inverter would report them."""
    # an array facing west (azimuth > 180) peaks later, east earlier: 15° of azimuth ≈ 20 minutes
    shares = [n * wp * _sun(day, hour - (az - 180) / 45) for _, n, wp, az, _ in shape["arrays"]]
    total = sum(shares)
    season = math.cos(math.radians(360 / 365 * (day.timetuple().tm_yday - 200)))  # 1 in mid-July
    points = [{"key": "Temperature- Battery", "unit": "℃", "value": round(21 + 6 * season + abs(batt) / 1000, 1)},
              {"key": "AC Temperature", "unit": "℃", "value": round(24 + 8 * season + pv / 800, 1)},
              {"key": "GridFrequency", "unit": "Hz", "value": round(50 + 0.02 * math.sin(ts / 997), 2)},
              {"key": "RatedPower", "unit": "W", "value": shape["rated_w"]},
              {"key": "TotalInverterOutputPower", "unit": "W", "value": round(min(max(pv + batt, 0), shape["rated_w"]))}]
    phases = shape["phases"]
    for ph in (1, 2, 3):        # like Deye: a single-phase inverter still lists L2 and L3, at 0
        on = ph <= phases
        points += [{"key": f"GridVoltageL{ph}", "unit": "V", "value": round(231 + 3 * math.sin(ts / 3100 + ph), 1) if on else 0.0},
                   {"key": f"LoadPowerL{ph}", "unit": "W", "value": round(load / phases) if on else 0}]
    for ch, (_, n, _, _, _) in enumerate(shape["arrays"], start=1):
        p = pv * (shares[ch - 1] / total if total > 0 else 1 / len(shares))
        v = 37.5 * n * (1 - 0.06 * season) if p > 5 else 0.0
        points += [{"key": f"DCPowerPV{ch}", "unit": "W", "value": round(p)},
                   {"key": f"DCVoltagePV{ch}", "unit": "V", "value": round(v, 1)},
                   {"key": f"DCCurrentPV{ch}", "unit": "A", "value": round(p / v, 2) if v else 0.0}]
    store.store_device_frame(db, metrics, SN, ts, points, "demo")


def build(path: str | Path, today: date | None = None, shape: str = "default") -> Path:
    form = SHAPES[shape]
    kwp = _kwp(form)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    for p in (path, Path(f"{path}-wal"), Path(f"{path}-shm")):
        p.unlink(missing_ok=True)
    tz = ZoneInfo(TZ_NAME)
    today = today or datetime.now(tz).date()
    start = today - timedelta(days=DAYS)
    db = connect(path)
    db.execute("BEGIN")
    for stmt in SEED_SQL.strip().split(";"):
        if stmt.strip():
            db.execute(stmt, {"start": start.isoformat()})
    for ch, (name, n, wp, az, tilt) in enumerate(form["arrays"], start=1):
        db.execute("INSERT INTO pv_array (name, mppt_channel, strings, panels, panel_wp, azimuth_deg, tilt_deg, valid_from, status) "
                   "VALUES (?, ?, 1, ?, ?, ?, ?, ?, 'confirmed')", (name, ch, n, wp, az, tilt, start.isoformat()))
    db.execute("INSERT INTO param (key, valid_from, value, unit) VALUES ('site_lat', '2000-01-01', ?, '°'), "
               "('site_lon', '2000-01-01', ?, '°')", (LAT, LON))
    start_ts = int(datetime.combine(start, datetime.min.time(), tz).timestamp())
    db.execute("INSERT INTO station (id, name, timezone, start_operating_ts, installed_kwp) VALUES (1, 'Demo', ?, ?, ?)",
               (TZ_NAME, start_ts, kwp))
    for k, v in (("timezone", TZ_NAME), ("currency", "EUR"), ("site_name", "Demo"), ("setup_done", "1"),
                 ("tariff_night_windows", json.dumps(PRESETS["night_22_06"]))):
        db.execute("INSERT INTO app_setting (key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value", (k, v))

    for array_id, (_, _, _, az, _) in enumerate(form["arrays"], start=1):
        aspect, share = az - 180, 1.0 - abs(az - 180) / 600
        db.executemany("INSERT INTO pvgis_monthly (array_id, month, kwh_per_kwp, tilt_deg, aspect_deg, loss_pct, radiation_db, fetched_at) "
                       "VALUES (?, ?, ?, 30, ?, 14, 'demo', 0)",
                       [(array_id, m + 1, round(v * share, 1), aspect) for m, v in enumerate(PVGIS_SOUTH)])
    store.upsert_device(db, {"deviceSn": SN, "deviceId": 1, "stationId": 1, "deviceType": "INVERTER", "productId": "demo"})
    metrics = store.MetricCache(db)

    rnd = random.Random(42)
    soc = 50.0
    items = []
    now = datetime.now(tz)
    day_end = int(datetime.combine(today, datetime.min.time(), tz).timestamp()) + 86400
    end_ts = min(int(now.timestamp()) // 300 * 300 + 300, day_end) if today == now.date() else day_end  # up to the last 5 minutes
    inv_from = end_ts - INVERTER_DAYS * 86400
    cloud = 1.0
    for ts in range(start_ts, end_ts, 300):
        local = datetime.fromtimestamp(ts, tz)
        day, hour = local.date(), local.hour + local.minute / 60
        if local.hour == 0 and local.minute == 0:
            cloud = rnd.choice([1.0, 1.0, 0.9, 0.75, 0.5, 0.25])
        pv = kwp * 1000 * _sun(day, hour) * cloud * (0.9 + 0.2 * rnd.random())
        load = _load(day, hour, rnd)
        surplus = pv - load
        batt = 0.0
        if surplus > 0 and soc < 100:
            batt = -min(surplus, 5000, (100 - soc) / 100 * BATT_KWH * 1000 * 12)
        elif surplus < 0 and soc > SOC_MIN:
            batt = min(-surplus, 5000, (soc - SOC_MIN) / 100 * BATT_KWH * 1000 * 12)
        soc = min(max(soc - batt / 12 / (BATT_KWH * 1000) * 100, SOC_MIN), 100.0)
        wire = load - pv - batt
        items.append({"timeStamp": ts, "generationPower": round(pv), "consumptionPower": round(load),
                      "wirePower": round(wire), "purchasePower": round(max(wire, 0)), "batteryPower": round(batt),
                      "batterySOC": round(soc, 1)})
        if ts >= inv_from:
            _inverter_frame(db, metrics, ts, day, hour, pv, batt, load, form)
    store.upsert_station_frames(db, 1, items, "demo")
    energy.rebuild(db, 1, start_ts, end_ts, tz)
    db.commit()
    db.close()
    return path


if __name__ == "__main__":
    if len(sys.argv) not in (3, 4) or sys.argv[1] != "build":
        sys.exit(__doc__)
    print(build(sys.argv[2], shape=sys.argv[3] if len(sys.argv) == 4 else "default"))
