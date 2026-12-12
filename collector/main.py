"""Collector entry point.

    python3 -m collector.main backfill   # one-off: all history Deye still has
    python3 -m collector.main poll       # one polling round
    python3 -m collector.main run        # continuous mode (backfill if needed, then poll every 5-7 min)
    python3 -m collector.main check      # calculated energy vs Deye's daily totals and counters
    python3 -m collector.main external   # PVGIS and Open-Meteo benchmarks (also hourly inside `run`)

Read-only towards Deye: only the allowlisted endpoints in deye_client are used.
"""
from __future__ import annotations

import argparse
import json
import logging
import os
import random
import re
import threading
import time
from datetime import date, datetime, timedelta

from . import appconf, energy, external, portability, secrets, store
from .db import MetricCache, connect, get_state, log_ingest, save_raw, set_state
from .deye_client import DeyeApiError, DeyeClient, DeyeConfig, load_env

log = logging.getLogger("collector")

# /device/history (granularity 1) takes at most 5 points per call and Deye keeps it
# only ~90 days back, so these are the points worth keeping from it. /device/latest
# (live polling) stores all ~103 points regardless. The batches below are for a three-phase
# two-input inverter; history_points() narrows and widens them to what this inverter reports.
HISTORY_POINT_BATCHES = [
    ["DCPowerPV1", "DCPowerPV2", "DCVoltagePV1", "DCVoltagePV2", "TotalSolarPower"],
    ["DCCurrentPV1", "DCCurrentPV2", "TotalInverterOutputPower", "AC Temperature", "Temperature- Battery"],
    ["BatteryPower", "BatteryVoltage", "BatteryCurrent", "SOC", "BMSSOC"],
    ["TotalGridPower", "TotalConsumptionPower", "LoadPowerL1", "LoadPowerL2", "LoadPowerL3"],
    ["GridVoltageL1", "GridVoltageL2", "GridVoltageL3", "GridFrequency", "UPSLoadPower"],
    ["DailyActiveProduction", "DailyConsumption", "DailyEnergyPurchased", "DailyChargingEnergy",
     "DailyDischargingEnergy"],
    ["TotalActiveProduction", "TotalConsumption", "TotalEnergyBuy", "TotalChargeEnergy", "TotalDischargeEnergy"],
]
PV_POINT = re.compile(r"^DC(Power|Voltage|Current)PV(\d+)$")


def history_points(known: set[str], used_inputs: set[int] | None) -> list[list[str]]:
    """The /device/history batches for this inverter: the usual points it reports (a single-phase one has
    no L2/L3), and power, voltage and current of every PV input in use (1-4 or more; Deye lists PV3/PV4
    on two-input models too, at 0 V, so an input counts only once it had a voltage, inputs 1-2 always).
    used_inputs None = every input the inverter lists (the first backfill, when no voltage was seen yet)."""
    if not known:
        return HISTORY_POINT_BATCHES          # nothing seen yet: the defaults
    base = [k for batch in HISTORY_POINT_BATCHES for k in batch if not PV_POINT.match(k) and k in known]
    inputs = sorted({int(m.group(2)) for k in known if (m := PV_POINT.match(k))})
    pv = [f"DC{q}PV{n}" for n in inputs if n <= 2 or used_inputs is None or n in used_inputs for q in ("Power", "Voltage", "Current")
          if f"DC{q}PV{n}" in known]
    points = pv + base
    return [points[i:i + 5] for i in range(0, len(points), 5)]


DEVICE_HISTORY_DAYS = 92          # Deye answers empty lists further back
STATION_WINDOW_DAYS = 30          # /station/history/power window per call during backfill
LOGGER_STEP_S = 300
ALERT_WINDOW_S = 30 * 86400 - 60  # /device/alertList allows at most 30 days per call
ALERT_EVERY_S = 3600              # inverter alarms are read once an hour (~720 calls a month)
CHOICE_WAIT_S = 15                # several stations/inverters and no choice yet: look again this often
MERGE_WINDOW_S = 90               # history point within this of a stored frame = same frame


class NeedChoice(Exception):
    """The account has several stations or inverters and the owner has not picked one in the setup yet."""


class DataReplaced(Exception):
    """The owner imported data or restored a copy (Settings > Data): start again on the new data."""


class ChoiceChanged(DataReplaced):
    """Another station or inverter was picked in the setup during the backfill: start again."""


class Collector:
    def __init__(self):
        load_env()
        self.db = connect(os.environ.get("DB_PATH", "./data/pv.sqlite"))
        self.gen = portability.generation(self.db)   # read before any id (station, metrics) is cached
        self.tz = appconf.timezone(self.db)
        self.client = DeyeClient(self._config())
        self.metrics = MetricCache(self.db)
        self.station_id: int | None = None
        self.inverter_sn: str | None = None

    @staticmethod
    def _config() -> DeyeConfig:
        cfg = DeyeConfig.from_env()
        alt = os.environ.get("DEYE_PASSWORD_ALT")
        if alt:
            try:
                DeyeClient(cfg)._get_token()
            except DeyeApiError:
                log.warning("login with DEYE_PASSWORD failed, trying DEYE_PASSWORD_ALT")
                cfg.password_sha256 = secrets.sha256(alt)
        return cfg

    # ------------------------------------------------------------ helpers
    def call(self, job: str, endpoint: str, request: dict, fn):
        t0 = time.monotonic()
        try:
            resp = fn()
        except Exception as exc:  # logged and re-raised; the loop decides what to do
            log_ingest(self.db, job, endpoint, "error", duration_ms=int((time.monotonic() - t0) * 1000),
                       error=str(exc)[:500])
            self.db.commit()
            raise
        self.check_generation()            # never store an answer into data that replaced ours meanwhile
        save_raw(self.db, endpoint, request, resp)
        log_ingest(self.db, job, endpoint, "ok", duration_ms=int((time.monotonic() - t0) * 1000))
        return resp

    def check_generation(self) -> None:
        if portability.generation(self.db) != self.gen:
            self.db.rollback()
            raise DataReplaced()

    def today(self) -> date:
        return datetime.now(self.tz).date()

    def local_date(self, ts: float) -> date:
        return datetime.fromtimestamp(ts, self.tz).date()

    # ------------------------------------------------------------ discovery
    def discover(self) -> None:
        stations = self.call("discover", "/station/list", {}, self.client.all_stations)["stationList"]
        wanted = self.chosen()[0]
        if not wanted:
            # no choice made: the station whose data is already here, else the only one; with several, wait
            row = self.db.execute("SELECT station_id FROM station_frame LIMIT 1").fetchone()
            if row:
                wanted = str(row[0])
            elif len(stations) > 1:
                self._need_choice()
                raise NeedChoice(f"{len(stations)} stations in this Deye account")
        st = next((s for s in stations if not wanted or str(s["id"]) == wanted), None)
        if st is None:
            raise RuntimeError(f"station {wanted or '(any)'} not found in this Deye account")
        devices = self.call("discover", "/station/device", {"stationIds": [int(st["id"])]},
                            lambda: self.client.all_station_devices([int(st["id"])]))
        inverters = [d["deviceSn"] for d in devices.get("deviceListItems", []) if d.get("deviceType") == "INVERTER"]
        wanted_sn = self.chosen()[1]
        if wanted_sn and inverters and wanted_sn not in inverters:
            # replaced or mistyped: shown on the dashboard, waits for a new pick in the setup
            self._need_choice()
            raise NeedChoice(f"inverter {wanted_sn} is not in station {st['id']} (it has {', '.join(inverters)})")
        if not wanted_sn:
            row = self.db.execute("SELECT device_sn FROM device_frame ORDER BY ts DESC LIMIT 1").fetchone()
            if row and (row[0] in inverters or not inverters):
                wanted_sn = row[0]
            elif len(inverters) > 1:
                self._need_choice()
                raise NeedChoice(f"{len(inverters)} inverters in station {st['id']}")
            elif row:
                log.warning("inverter %s is no longer in the station; collecting %s now", row[0], inverters[0])
        self.station_id = int(st["id"])
        self.db.execute(
            "INSERT INTO station (id, name, timezone, start_operating_ts, installed_kwp, meta_json, updated_at) "
            "VALUES (?, ?, ?, ?, ?, ?, ?) ON CONFLICT(id) DO UPDATE SET name = excluded.name, "
            "timezone = excluded.timezone, start_operating_ts = excluded.start_operating_ts, "
            "installed_kwp = excluded.installed_kwp, meta_json = excluded.meta_json, updated_at = excluded.updated_at",
            (self.station_id, st.get("name"), st.get("regionTimezone"), int(st.get("startOperatingTime") or 0),
             st.get("installedCapacity"), json.dumps(st, ensure_ascii=False), int(time.time())),
        )
        set_state(self.db, "need_choice", "")
        self._seed_site(st)
        for d in devices.get("deviceListItems", []):
            store.upsert_device(self.db, d)
        self.inverter_sn = wanted_sn or (inverters[0] if inverters else None)
        self.db.commit()
        log.info("station %s, inverter %s", self.station_id, self.inverter_sn)

    def _need_choice(self) -> None:
        """Shown on the dashboard (guard checks) until the owner picks in the setup."""
        set_state(self.db, "need_choice", json.dumps(self.chosen()))     # shown until the choice changes
        self.db.commit()

    def chosen(self) -> tuple[str | None, str | None]:
        """The station and inverter the owner picked in the setup (DEYE_STATION_ID / DEYE_DEVICE_SN win);
        None = the first of the account."""
        return appconf.deye_choice(self.db)

    def choice_changed(self) -> bool:
        st, sn = self.chosen()
        return bool((st and str(self.station_id) != st) or (sn and self.inverter_sn != sn))

    def _seed_site(self, st: dict) -> None:
        """Coordinates and name from Deye, only where the owner has not set them."""
        for key, value in (("site_lat", st.get("locationLat")), ("site_lon", st.get("locationLng"))):
            if value in (None, "", 0):
                continue
            if self.db.execute("SELECT 1 FROM param WHERE key = ?", (key,)).fetchone() is None:
                self.db.execute("INSERT INTO param (key, valid_from, value, unit, note) VALUES (?, '2000-01-01', ?, '°', ?)",
                                (key, float(value), "координати на станцията в Deye"))
        if st.get("installedCapacity") and self.db.execute("SELECT 1 FROM pv_array").fetchone() is None:
            log.info("no PV arrays entered yet: Deye reports %s kWp; enter the arrays on /setup", st["installedCapacity"])

    def start_date(self) -> date:
        row = self.db.execute("SELECT start_operating_ts FROM station WHERE id = ?", (self.station_id,)).fetchone()
        return self.local_date(row[0])

    # ------------------------------------------------------------ station data
    def fetch_station_frames(self, start_ts: int, end_ts: int, job: str) -> int:
        req = {"stationId": self.station_id, "startTimestamp": start_ts, "endTimestamp": end_ts}
        resp = self.call(job, "/station/history/power", req,
                         lambda: self.client.station_history_power(self.station_id, start_ts, end_ts))
        n = store.upsert_station_frames(self.db, self.station_id, resp.get("stationDataItems") or [], "power")
        energy.rebuild(self.db, self.station_id, start_ts, end_ts, self.tz)
        self.db.commit()
        return n

    def fetch_daily_totals(self, first: date, last: date, job: str) -> None:
        """Deye's daily totals (station and inverter), max 31 days per call."""
        d = first
        while d <= last:
            end = min(last, d + timedelta(days=30))
            req = {"stationId": self.station_id, "granularity": 2, "startAt": d.isoformat(), "endAt": end.isoformat()}
            resp = self.call(job, "/station/history", req,
                             lambda: self.client.station_history(self.station_id, 2, d.isoformat(), end.isoformat()))
            store.upsert_deye_daily(self.db, self.station_id, resp.get("stationDataItems") or [])
            if self.inverter_sn:
                req = {"deviceSn": self.inverter_sn, "granularity": 2, "startAt": d.isoformat(), "endAt": end.isoformat()}
                try:
                    resp = self.call(job, "/device/history", req, lambda: self.client.device_history(
                        self.inverter_sn, 2, d.isoformat(), end.isoformat()))
                    store.upsert_inverter_daily(self.db, self.station_id, resp.get("dataList") or [])
                except DeyeApiError as exc:
                    log.warning("inverter daily totals %s..%s: %s", d, end, exc)
            self.db.commit()
            d = end + timedelta(days=1)

    def fetch_monthly_totals(self, first: date, last: date, job: str) -> None:
        start, end = first.strftime("%Y-%m"), last.strftime("%Y-%m")
        req = {"stationId": self.station_id, "granularity": 3, "startAt": start, "endAt": end}
        resp = self.call(job, "/station/history", req,
                         lambda: self.client.station_history(self.station_id, 3, start, end))
        store.upsert_deye_monthly(self.db, self.station_id, resp.get("stationDataItems") or [])
        self.db.commit()

    # ------------------------------------------------------------ inverter data
    def fetch_device_history_day(self, day: date, job: str, between: tuple[int, int] | None = None,
                                 every_input: bool = False) -> int:
        """All history batches for one day; `between` limits which frames are kept."""
        frames: dict[int, list[dict]] = {}
        for points in self.history_batches(every_input):
            req = {"deviceSn": self.inverter_sn, "granularity": 1, "startAt": day.isoformat(),
                   "endAt": day.isoformat(), "measurePoints": points}
            resp = self.call(job, "/device/history", req, lambda: self.client.device_history(
                self.inverter_sn, 1, day.isoformat(), day.isoformat(), points))
            for entry in resp.get("dataList") or []:
                ts = int(entry["time"])
                if between and not between[0] < ts < between[1]:
                    continue
                frames.setdefault(ts, []).extend(entry.get("itemList") or [])
        new = 0
        for ts, items in sorted(frames.items()):
            new += store.store_device_frame(self.db, self.metrics, self.inverter_sn, ts, items, "history",
                                            merge_window=MERGE_WINDOW_S)
        self.db.commit()
        return new

    def fetch_settings(self, job: str) -> None:
        """Read-only snapshot of battery, work-mode and TOU settings (stored on change)."""
        for kind in ("battery", "system", "tou"):
            try:
                resp = self.call(job, f"/config/{kind}", {"deviceSn": self.inverter_sn},
                                 lambda: self.client.device_config(kind, self.inverter_sn))
            except DeyeApiError as exc:
                log.warning("settings %s not readable: %s", kind, exc)
                continue
            if store.store_device_settings(self.db, self.inverter_sn, kind, resp):
                log.info("settings %s changed", kind)
        self.db.commit()

    def fetch_alerts(self, start_ts: int, end_ts: int, job: str) -> int:
        """Inverter alarms that started in [start_ts, end_ts], in 30-day windows. Returns the number of new ones."""
        new = 0
        cursor = start_ts
        while cursor < end_ts:
            end = min(end_ts, cursor + ALERT_WINDOW_S)
            page = 1
            while True:
                req = {"deviceSn": self.inverter_sn, "startTimestamp": cursor, "endTimestamp": end, "page": page, "size": 100}
                resp = self.call(job, "/device/alertList", req, lambda: self.client.device_alerts(
                    self.inverter_sn, cursor, end, page, 100))
                items = resp.get("alertList") or []
                new += store.upsert_alerts(self.db, self.inverter_sn, items)
                if len(items) < 100 or page * 100 >= int(resp.get("total") or 0):
                    break
                page += 1
            self.db.commit()
            cursor = end
        return new

    def alerts_job(self) -> None:
        """Hourly: alarms of the last 3 days (an open alarm gets its end time later); the whole history once."""
        if not self.inverter_sn:
            return
        now = int(time.time())
        last = get_state(self.db, "alerts_checked_ts")
        if last and now - float(last) < ALERT_EVERY_S:
            return
        try:
            if get_state(self.db, "alerts_backfill_done"):
                new = self.fetch_alerts(now - 3 * 86400, now, "alerts")
            else:
                start = int(datetime.combine(self.start_date(), datetime.min.time(), self.tz).timestamp())
                new = self.fetch_alerts(start, now, "backfill")
                set_state(self.db, "alerts_backfill_done", str(now))
        except DeyeApiError as exc:
            log.warning("inverter alarms not readable: %s", exc)
            new = 0
        set_state(self.db, "alerts_checked_ts", str(now))
        self.db.commit()
        if new:
            log.info("%d new inverter alarm(s)", new)

    def history_batches(self, every_input: bool = False) -> list[list[str]]:
        """every_input: the first backfill (set up at night, inputs 3/4 show 0 V yet), so ask for all."""
        known = {r[0] for r in self.db.execute("SELECT key FROM metric")}
        if every_input:
            return history_points(known, None)
        cached = getattr(self, "_used_inputs", None)
        if cached is None or time.monotonic() - cached[0] > 3600:      # max() scans: once an hour is enough
            used = set()
            for key, mid in self.db.execute("SELECT key, id FROM metric WHERE key LIKE 'DCVoltagePV%'"):
                m = PV_POINT.match(key)
                if m and (self.db.execute("SELECT max(value) FROM measurement WHERE metric_id = ?",
                                          (mid,)).fetchone()[0] or 0) > 50:
                    used.add(int(m.group(2)))
            cached = self._used_inputs = (time.monotonic(), used)
        return history_points(known, cached[1])

    def poll_latest(self) -> int | None:
        req = {"deviceList": [self.inverter_sn]}
        resp = self.call("poll", "/device/latest", req, lambda: self.client.device_latest([self.inverter_sn]))
        for item in resp.get("deviceDataList") or []:
            if item.get("deviceSn") != self.inverter_sn or not item.get("collectionTime"):
                continue
            ts = int(item["collectionTime"])
            prev = self.db.execute("SELECT max(ts) FROM device_frame WHERE device_sn = ?",
                                   (self.inverter_sn,)).fetchone()[0]
            new = store.store_device_frame(self.db, self.metrics, self.inverter_sn, ts,
                                           item.get("dataList") or [], "latest")
            self.db.commit()
            log.info("inverter frame %s %s", datetime.fromtimestamp(ts, self.tz).isoformat(), "new" if new else "seen")
            if new and prev and ts - prev > 1.5 * LOGGER_STEP_S + 60:
                self.fill_device_gap(prev, ts)
            return ts
        return None

    def fill_device_gap(self, after: int, before: int) -> None:
        oldest = self.today() - timedelta(days=DEVICE_HISTORY_DAYS - 2)
        day = max(self.local_date(after), oldest)
        log.info("filling inverter gap %s .. %s", datetime.fromtimestamp(after, self.tz),
                 datetime.fromtimestamp(before, self.tz))
        while day <= self.local_date(before):
            self.fetch_device_history_day(day, "gap_fill", between=(after, before))
            day += timedelta(days=1)

    # ------------------------------------------------------------ jobs
    def backfill(self) -> None:
        today = self.today()
        start = self.start_date()
        log.info("backfill from %s", start)
        if self.inverter_sn:
            self.fetch_settings("backfill")

        # station frames: whole history, 30-day windows
        cursor = int(get_state(self.db, "backfill_station_ts") or
                     datetime.combine(start, datetime.min.time(), self.tz).timestamp())
        now = int(time.time())
        while cursor < now:
            if self.choice_changed():
                raise ChoiceChanged()
            end = min(now, cursor + STATION_WINDOW_DAYS * 86400)
            n = self.fetch_station_frames(cursor, end, "backfill")
            log.info("station frames %s .. %s: %d", self.local_date(cursor), self.local_date(end), n)
            cursor = end
            set_state(self.db, "backfill_station_ts", str(cursor))
            self.db.commit()

        # Deye's own totals
        self.fetch_daily_totals(start, today, "backfill")
        self.fetch_monthly_totals(start, today, "backfill")
        log.info("daily and monthly totals stored")

        # inverter points: only what Deye still keeps (~90 days), oldest first since it expires;
        # one live frame first tells which points this inverter has (history_batches)
        if self.inverter_sn and not self.db.execute("SELECT 1 FROM metric LIMIT 1").fetchone():
            try:
                self.poll_latest()
            except DeyeApiError as exc:
                log.warning("latest inverter frame before the backfill: %s", exc)
        if self.inverter_sn and not self.db.execute("SELECT 1 FROM metric LIMIT 1").fetchone():
            # the logger is offline (night, no battery): without one frame the points of this inverter are
            # unknown, so the inverter history waits for the first live frame (poll) instead of asking blind
            log.warning("no live inverter frame yet; the inverter history follows once one arrives")
            set_state(self.db, "backfill_device_pending", "1")
        elif self.inverter_sn:
            self.backfill_device(today)
        set_state(self.db, "backfill_done", str(int(time.time())))
        self.db.commit()
        log.info("backfill finished")

    def backfill_device(self, today: date) -> None:
        """The inverter's 5-minute history Deye still keeps, every PV input it lists."""
        day = max(self.start_date(), today - timedelta(days=DEVICE_HISTORY_DAYS))
        done = set(json.loads(get_state(self.db, "backfill_device_days", "[]")))
        while day < today:
            if self.choice_changed():
                raise ChoiceChanged()               # another station/inverter picked meanwhile: start again
            if day.isoformat() not in done:
                new = self.fetch_device_history_day(day, "backfill", every_input=True)
                log.info("inverter history %s: %d frames", day, new)
                done.add(day.isoformat())
                set_state(self.db, "backfill_device_days", json.dumps(sorted(done)))
                self.db.commit()
            day += timedelta(days=1)
        set_state(self.db, "backfill_device_pending", "")
        self.db.commit()

    def poll(self) -> None:
        self.poll_latest()
        if get_state(self.db, "backfill_device_pending") and \
                self.db.execute("SELECT 1 FROM metric LIMIT 1").fetchone():
            self.backfill_device(self.today())
        last = self.db.execute("SELECT max(ts) FROM station_frame WHERE station_id = ?",
                               (self.station_id,)).fetchone()[0]
        now = int(time.time())
        start = (last - 3600) if last else now - 86400
        self.fetch_station_frames(start, now, "poll")
        self.alerts_job()
        self.daily_job()
        self.external_job()

    def external_job(self) -> None:
        """PVGIS and Open-Meteo (not Deye); a failure never stops the polling."""
        try:
            external.run(self.db, self.tz, self.start_date())
        except Exception:
            log.exception("external benchmarks failed; retrying next round")

    def daily_job(self) -> None:
        """Once a day after 01:00 local: Deye's totals for the last days (they settle late)."""
        local_now = datetime.now(self.tz)
        today = local_now.date()
        if local_now.hour < 1 or get_state(self.db, "daily_job_day") == today.isoformat():
            return
        # from the last stored day when the computer was off for a while, at least the last 3 days
        row = self.db.execute("SELECT max(day) FROM deye_daily WHERE station_id = ?", (self.station_id,)).fetchone()
        first = today - timedelta(days=3)
        if row and row[0]:
            first = max(min(first, date.fromisoformat(row[0])), today - timedelta(days=DEVICE_HISTORY_DAYS))
        self.fetch_daily_totals(first, today - timedelta(days=1), "daily")
        self.fetch_monthly_totals(today.replace(day=1) - timedelta(days=1), today, "daily")
        if self.inverter_sn:
            self.fetch_settings("daily")
        set_state(self.db, "daily_job_day", today.isoformat())
        self.db.commit()

    def _secrets_stamp(self) -> float:
        try:
            return secrets.path().stat().st_mtime
        except OSError:
            return 0.0

    def run(self, stop: threading.Event | None = None) -> None:
        """Poll until stopped. A change of the Deye access in data/secrets.json (setup or Settings
        page) is picked up at the next round; a computer that was off catches up through backfill."""
        stop = stop or threading.Event()
        stamp = self._secrets_stamp()
        try:
            self.check_generation()
            if not get_state(self.db, "backfill_done"):
                self.backfill()
        except DataReplaced:
            log.info("database replaced (import or restore); starting the collector again")
            return
        base = int(os.environ.get("POLL_INTERVAL_SECONDS", "360"))
        while not stop.is_set():
            try:
                # the owner imported data or restored a copy: start again on the new data
                # (station, metric ids and backfill state all come from the database)
                self.check_generation()
                if self.choice_changed():
                    log.info("another station or inverter was chosen in the setup; starting the collector again")
                    return
                if self._secrets_stamp() != stamp:
                    stamp = self._secrets_stamp()
                    if not secrets.deye_ready():
                        log.info("Deye access removed (setup reset); waiting for a new one")
                        return
                    log.info("Deye access changed; starting the collector again")
                    return
                self.tz = appconf.timezone(self.db)
                self.poll()
            except DataReplaced:
                log.info("database replaced (import or restore); starting the collector again")
                return
            except Exception:
                log.exception("poll failed; retrying next round")
            # 5-7 minutes with a little jitter so polls don't lock onto the logger's phase
            stop.wait(max(300, base + random.randint(-30, 60)))


def wait_for_choice(c: "Collector", stop: threading.Event, max_s: int = 6 * 3600) -> None:
    """Until the owner picks in the setup (the database only, no Deye calls), at most a few hours
    (a station added to the account meanwhile is seen then)."""
    before, waited = c.chosen(), 0
    while waited < max_s and c.chosen() == before and secrets.deye_ready():
        if stop.wait(CHOICE_WAIT_S):
            return
        waited += CHOICE_WAIT_S


def wait_for_access(stop: threading.Event | None = None) -> bool:
    """Block until the Deye access is set (environment, .env or the dashboard's setup)."""
    stop = stop or threading.Event()
    told = False
    while not secrets.deye_ready():
        if not told:
            log.warning("no Deye access yet: open the dashboard's setup (/setup) or fill in .env; waiting")
            told = True
        if stop.wait(30):
            return False
    return True


def run_forever(stop: threading.Event | None = None) -> None:
    """The collector's main loop with restarts, for `run` and the desktop app."""
    stop = stop or threading.Event()
    connect(os.environ.get("DB_PATH", "./data/pv.sqlite")).close()   # the dashboard's setup needs the tables
    told_choice = False
    while not stop.is_set():
        if not wait_for_access(stop):
            return
        c = None
        try:
            c = Collector()
            c.discover()
            c.run(stop)
        except DataReplaced:
            log.info("database replaced (import or restore); starting the collector again")
        except NeedChoice as exc:
            if not told_choice:
                log.warning("%s: pick the station and inverter in the dashboard's setup (/setup); waiting", exc)
                told_choice = True
            wait_for_choice(c, stop)
        except Exception:
            log.exception("collector stopped; starting again in 5 minutes")
            stop.wait(300)
        finally:
            if c is not None:
                c.db.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="Read-only Deye collector")
    parser.add_argument("command", choices=["migrate", "backfill", "poll", "run", "check", "rebuild",
                                            "import-invoices", "external"])
    parser.add_argument("paths", nargs="*", help="import-invoices: PDF files or folders")
    parser.add_argument("--days", type=int, default=0, help="check: only the last N days")
    parser.add_argument("--force", action="store_true", help="external: refetch PVGIS and all weather")
    args = parser.parse_args()
    logging.basicConfig(level=os.environ.get("LOG_LEVEL", "INFO"),
                        format="%(asctime)s %(levelname)s %(message)s")

    if args.command == "check":
        from .check import main as check_main
        check_main(args.days)
        return
    if args.command == "import-invoices":
        from .invoices import derive_tariffs, import_paths
        load_env()
        conn = connect(os.environ.get("DB_PATH", "./data/pv.sqlite"))
        import_paths(conn, args.paths)
        print(f"tariff periods: {derive_tariffs(conn)}")
        return
    if args.command == "external":
        load_env()
        conn = connect(os.environ.get("DB_PATH", "./data/pv.sqlite"))
        tz = appconf.timezone(conn)
        row = conn.execute("SELECT min(start_operating_ts) FROM station").fetchone()
        first = datetime.fromtimestamp(row[0], tz).date() if row and row[0] else date.today() - timedelta(days=365)
        external.run(conn, tz, first, force=args.force)
        return
    if args.command == "migrate":
        load_env()
        connect(os.environ.get("DB_PATH", "./data/pv.sqlite"))
        return

    if args.command == "run":
        load_env()
        run_forever()
        return
    c = Collector()
    if args.command == "rebuild":
        for (sid,) in c.db.execute("SELECT id FROM station").fetchall():
            lo, hi = c.db.execute("SELECT min(ts), max(ts) FROM station_frame WHERE station_id = ?", (sid,)).fetchone()
            if lo:
                energy.rebuild(c.db, sid, lo, hi + 1, c.tz)
        c.db.commit()
        return
    c.discover()
    if args.command == "backfill":
        c.backfill()
    elif args.command == "poll":
        c.poll()


if __name__ == "__main__":
    main()
