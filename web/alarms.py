"""Inverter alarms (table alert, read by the collector from /device/alertList) with an explanation for each.

For every alarm code there is a short description, the likely causes, what to check and what can be done.
The texts follow Deye's fault list for hybrid inverters; the actions are advice for the owner or the installer,
the app itself never changes any setting. Each occurrence also gets what the data showed at that moment
(SOC, battery power, load, grid, temperatures), so the likely cause can be told apart.
"""
from __future__ import annotations

import json
import re
import sqlite3
from datetime import datetime
from zoneinfo import ZoneInfo

RECENT_DAYS = 30
NEAR_S = 600   # a frame within 10 minutes of the alarm counts as "at that moment"

# Explanations keyed by the usual Deye code; an alarm is matched by its NAME (see NAME_PATTERNS),
# because the numbers differ between models (on the SG01HP3 F42 is Parallel_Version_Fault, not AC_LineLow_Fault).
KNOWLEDGE: dict[str, dict] = {
    "F01": {
        "title": "Обърнат поляритет на панелите (DC)",
        "meaning": "Инверторът вижда обратна полярност на някой от входовете от панелите.",
        "causes": ["разменени + и − на стринг (обикновено след монтаж или ремонт)", "повреден конектор MC4"],
        "checks": ["дали алармата е само веднъж след монтаж или се повтаря", "напрежението на PV1 и PV2 в „Производство“"],
        "actions": ["ако се повтаря: инсталаторът да провери полярността на стринговете с изключен DC прекъсвач"],
    },
    "F07": {
        "title": "Неуспешен старт на DC шината",
        "meaning": "При пускане инверторът не успява да вдигне вътрешното DC напрежение (от батерията или панелите).",
        "causes": ["батерията е в защита или изключена при старта", "много ниско напрежение на батерията", "прекъсване в DC кабелите"],
        "checks": ["SOC и напрежението на батерията около алармата", "дали BMS е бил включен"],
        "actions": ["рестарт по реда от ръководството (батерия → DC → AC); ако се повтаря – инсталаторът"],
    },
    "F13": {
        "title": "Смяна на режима на работа",
        "meaning": "Информационно: режимът на работа на инвертора е сменен (ръчно, от приложението или от графика).",
        "causes": ["промяна на настройка в приложението или на дисплея", "превключване между мрежа и автономен режим"],
        "checks": ["дали има промяна в „Режим на работа“ в историята на настройките"],
        "actions": ["нищо, ако промяната е била нарочна"],
    },
    "F15": {
        "title": "Свръхток на изхода (софтуерна защита)",
        "meaning": "Токът на AC страната е надвишил границата за кратко.",
        "causes": ["рязко включване на голям товар (зарядно за кола, бойлер, помпа)", "кратко съединение в товар", "смущение от мрежата"],
        "checks": ["товара в момента на алармата", "дали съвпада с включване на голям уред (напр. зарядно за кола)"],
        "actions": ["разпредели големите товари във времето; ако се повтаря без голям товар – инсталаторът"],
    },
    "F16": {
        "title": "Ток на утечка (GFCI)",
        "meaning": "Инверторът е измерил ток на утечка към земя над допустимото.",
        "causes": ["влага в конектори или разклонителни кутии на панелите (след дъжд, роса)", "наранена изолация на DC кабел", "лошо заземяване"],
        "checks": ["дали алармата е сутрин или след дъжд", "дали е само на единия стринг (PV1 или PV2)"],
        "actions": ["ако се повтаря при влажно време – инсталаторът да измери изолацията на стринговете"],
    },
    "F18": {
        "title": "Свръхток на AC страната (хардуерна защита)",
        "meaning": "Хардуерната защита е изключила инвертора заради много висок AC ток.",
        "causes": ["кратко съединение в товар", "много голям пусков ток", "смущение от мрежата"],
        "checks": ["товара и напрежението на мрежата около алармата"],
        "actions": ["ако се повтаря – инсталаторът; при единичен случай само наблюдение"],
    },
    "F20": {
        "title": "Свръхток на DC страната (хардуерна защита)",
        "meaning": "Много висок ток от батерията или панелите.",
        "causes": ["рязък голям товар, захранван от батерията", "проблем в DC/DC частта"],
        "checks": ["мощността на батерията и товара в момента"],
        "actions": ["ако се повтаря – инсталаторът"],
    },
    "F22": {
        "title": "Аварийно спиране",
        "meaning": "Инверторът е спрян от аварийния бутон или вход.",
        "causes": ["натиснат авариен бутон", "сработила външна защита"],
        "checks": ["дали някой е изключвал системата"],
        "actions": ["нищо, ако е било нарочно"],
    },
    "F23": {
        "title": "Ток на утечка (хардуерна защита)",
        "meaning": "Като F16, но засечено от хардуерната защита: утечка към земя.",
        "causes": ["влага в DC конектори", "наранена изолация", "лошо заземяване"],
        "checks": ["време на алармата спрямо дъжд или роса"],
        "actions": ["ако се повтаря – измерване на изолацията от инсталатора"],
    },
    "F24": {
        "title": "Ниско съпротивление на изолацията (DC)",
        "meaning": "Изолацията на панелите или DC кабелите към земя е под допустимото.",
        "causes": ["влага (сутрин, след дъжд)", "наранен кабел", "повреден панел или конектор"],
        "checks": ["дали е сутрин и изчезва, като изсъхне", "кой стринг"],
        "actions": ["ако се повтаря – инсталаторът да измери изолацията на всеки стринг"],
    },
    "F26": {
        "title": "Небаланс на DC шината",
        "meaning": "Двете половини на вътрешната DC шина са с различно напрежение.",
        "causes": ["силно несиметричен товар по фазите", "вътрешен проблем"],
        "checks": ["товара по фази (L1, L2, L3) около алармата"],
        "actions": ["ако се повтаря – инсталаторът или сервизът на Deye"],
    },
    "F29": {
        "title": "Грешка в комуникацията между паралелни инвертори",
        "meaning": "Връзката между паралелно свързани инвертори е прекъснала.",
        "causes": ["кабел или настройка за паралелна работа"],
        "checks": ["при един инвертор тази аларма не би трябвало да се появява"],
        "actions": ["инсталаторът да провери настройката за паралелна работа"],
    },
    "F30": {
        "title": "Грешка на главния AC контактор",
        "meaning": "Контакторът (релето), който свързва инвертора с мрежата, не е превключил както трябва при проверката си.",
        "causes": ["нестабилна мрежа в момента на превключване (спад или скок на напрежението)",
                   "окабеляване на GRID и LOAD изводите (нула, заземяване) – типично около пускане в експлоатация",
                   "износено или залепнало реле"],
        "checks": ["дали алармите са само в първите дни след монтажа", "напрежението по фазите в момента",
                   "дали има прекъсване на мрежата по същото време"],
        "actions": ["ако са само около пускането – нищо, най-вероятно е от настройката при монтажа",
                    "ако се появи отново – инсталаторът да провери изводите и релето, и дали има по-нов фърмуер"],
    },
    "F31": {
        "title": "Неуспешен мек старт",
        "meaning": "Инверторът не е успял да зареди вътрешните кондензатори при старт.",
        "causes": ["ниско напрежение на батерията или панелите при старт", "вътрешен проблем"],
        "checks": ["SOC и напрежението на батерията при старта"],
        "actions": ["рестарт; ако се повтаря – инсталаторът"],
    },
    "F34": {
        "title": "Претоварване на изхода",
        "meaning": "Товарът е по-голям от това, което инверторът може да даде (особено на резервния изход).",
        "causes": ["много едновременни големи товари", "голям пусков ток"],
        "checks": ["товара в момента на алармата"],
        "actions": ["разпредели големите товари във времето"],
    },
    "F35": {
        "title": "Няма мрежа",
        "meaning": "Мрежовото напрежение е изчезнало – обикновено прекъсване на тока.",
        "causes": ["авария в мрежата", "изключен главен прекъсвач"],
        "checks": ["прекъсванията в „Здраве“ по същото време"],
        "actions": ["нищо, ако е било прекъсване на тока"],
    },
    "F41": {
        "title": "Спиране на паралелната система",
        "meaning": "Паралелната система е спряла заради грешка в друг инвертор.",
        "causes": ["грешка в другия инвертор"],
        "checks": ["при един инвертор не би трябвало да се появява"],
        "actions": ["инсталаторът"],
    },
    "F42": {
        "title": "Ниско напрежение на мрежата",
        "meaning": "Напрежението на мрежата е под допустимото и инверторът се е откачил.",
        "causes": ["претоварена мрежа в квартала (вечер, зима)", "лоша връзка на входа"],
        "checks": ["напрежението по фазите около алармата", "дали се повтаря в едни и същи часове"],
        "actions": ["при чести случаи – сигнал до мрежовия оператор с часовете от тук"],
    },
    "PARVER": {
        "title": "Несъвпадащи версии на софтуера",
        "meaning": "Частите на инвертора (или паралелните инвертори) са с различни версии на фърмуера.",
        "causes": ["обновяване на фърмуера по време на пускането или след него", "сменена платка"],
        "checks": ["дали алармите са само около пускането или обновяване", "версиите на фърмуера в приложението Deye"],
        "actions": ["ако са само около пускането – нищо", "ако се появи отново – инсталаторът да изравни версиите на фърмуера"],
    },
    "F47": {
        "title": "Висока честота на мрежата",
        "meaning": "Честотата на мрежата е над допустимото.",
        "causes": ["смущение в мрежата", "работа на генератор"],
        "checks": ["честотата около алармата"],
        "actions": ["нищо при единичен случай"],
    },
    "F48": {
        "title": "Ниска честота на мрежата",
        "meaning": "Честотата на мрежата е под допустимото.",
        "causes": ["смущение в мрежата"],
        "checks": ["честотата около алармата"],
        "actions": ["нищо при единичен случай"],
    },
    "F55": {
        "title": "Високо напрежение на DC шината / батерията",
        "meaning": "Напрежението на батерията или DC шината е над горната граница.",
        "causes": ["батерията е пълна и зареждането не е спряло навреме", "BMS е прекъснал рязко заряда", "много висока мощност от панелите"],
        "checks": ["SOC и мощността на батерията в момента (обикновено близо до 100%)"],
        "actions": ["ако се повтаря при пълна батерия – инсталаторът да провери настройките за заряд и комуникацията с BMS"],
    },
    "F56": {
        "title": "Ниско напрежение на батерията",
        "meaning": "Напрежението на батерията е паднало под долната граница и инверторът спира разряда за кратко "
                   "(товарът минава към мрежата).",
        "causes": ["батерията е на или близо до минималния SOC",
                   "студена батерия: LFP клетките под ~10 °C имат по-голямо вътрешно съпротивление и напрежението пада повече при товар",
                   "голям ток на разряд за размера на батерията",
                   "BMS ограничава разряда (студ, разбалансирани модули)"],
        "checks": ["SOC и мощността на батерията в момента (виж „Кога и какво показваха данните“)",
                   "външната температура и температурата на батерията",
                   "дали алармите са само през зимата и нощем",
                   "ако е при SOC над 30% – напрежението на отделните модули в приложението на BMS / при инсталатора"],
        "actions": ["през зимата вдигни минималния SOC с 5–10% в приложението Deye, за да има запас",
                    "намали максималния ток на разряд през зимата или не захранвай големи товари от батерията",
                    "ако се появява при висок SOC – инсталаторът да провери модулите и баланса им"],
    },
    "F58": {
        "title": "Няма връзка с BMS на батерията",
        "meaning": "Инверторът не получава данни от управлението на батерията.",
        "causes": ["разхлабен или повреден комуникационен кабел (CAN/RS485)", "BMS е заспал при дълбок разряд", "рестарт на батерията"],
        "checks": ["дали SOC липсва в данните около алармата", "колко дълго е траела"],
        "actions": ["ако се повтаря – инсталаторът да провери кабела и фърмуера на BMS"],
    },
    "F63": {
        "title": "Електрическа дъга (DC)",
        "meaning": "Засечена е дъга в DC веригата – това е опасно и не трябва да се пренебрегва.",
        "causes": ["хлабав или прегорял конектор", "наранен кабел"],
        "checks": ["кой стринг; дали има следи от прегряване по конекторите"],
        "actions": ["незабавно инсталаторът да прегледа DC окабеляването"],
    },
    "F64": {
        "title": "Прегряване на радиатора",
        "meaning": "Радиаторът на инвертора е твърде горещ и инверторът намалява мощността или спира.",
        "causes": ["висока температура в помещението", "запушена вентилация или прах", "продължителна работа на пълна мощност"],
        "checks": ["температурата на инвертора в „Здраве“ около алармата"],
        "actions": ["подобри вентилацията около инвертора, почисти прах; лятото – охлаждане на помещението"],
    },
}

NAME_PATTERNS = [
    ("F01", r"DC_?Invers"), ("F07", r"DC_?START"), ("F13", r"Working_?Mode"), ("F15", r"AC_?OverCurr_?SW"),
    ("F23", r"GFCI_?OverCurr"), ("F16", r"GFCI"), ("F18", r"Ac_?OverCurr"), ("F20", r"Dc_?OverCurr"),
    ("F22", r"EmergStop"), ("F24", r"Insulation"), ("F26", r"BusUnbalance"), ("PARVER", r"Parallel_?Version"),
    ("F29", r"Parallel_?CAN"), ("F30", r"MainContactor"), ("F31", r"Soft_?Start"), ("F34", r"Overload"),
    ("F35", r"NoUtility"), ("F41", r"Parallel_?system_?Stop"), ("F42", r"LineLow"), ("F47", r"OverFreq"),
    ("F48", r"Low(er)?Freq"), ("F55", r"VoltHigh"), ("F56", r"VoltLow"), ("F58", r"BMS_?Comm"), ("F63", r"ARC"),
    ("F64", r"HighTemp"),
]


def explain(message: str | None) -> dict | None:
    """The explanation whose name pattern matches Deye's alarm name, or None."""
    for key, pattern in NAME_PATTERNS:
        if message and re.search(pattern, message, re.I):
            return {"key": key, **KNOWLEDGE[key]}
    return None


GENERIC = {
    "title": "Аларма на инвертора",
    "meaning": "Кодът не е в нашия списък; Deye го описва както е показано.",
    "causes": ["виж описанието на Deye и ръководството на инвертора"],
    "checks": ["кога се появява и колко често", "какво показват данните в този момент"],
    "actions": ["ако се повтаря – покажи кода на инсталатора"],
}

CONTEXT_POINTS = {"BatteryVoltage": "battery_v", "Temperature- Battery": "battery_temp_c", "AC Temperature": "inverter_temp_c",
                  "GridVoltageL1": "grid_v_l1", "GridVoltageL2": "grid_v_l2", "GridVoltageL3": "grid_v_l3"}


def _fmt(ts: int | None, tz: ZoneInfo) -> str | None:
    return datetime.fromtimestamp(ts, tz).strftime("%d.%m.%Y %H:%M") if ts else None


def _context(conn: sqlite3.Connection, ts: int) -> dict:
    """What the data showed at the start of the alarm (the nearest frame within 10 minutes)."""
    out: dict = {}
    row = conn.execute(
        "SELECT soc, battery_w, consumption_w, generation_w, purchase_w FROM station_frame "
        "WHERE ts BETWEEN ? AND ? ORDER BY abs(ts - ?) LIMIT 1", (ts - NEAR_S, ts + NEAR_S, ts)).fetchone()
    if row and any(v for v in row):
        out.update({"soc": row[0], "battery_w": row[1], "load_w": row[2], "pv_w": row[3], "grid_w": row[4]})
        # SOC before: did it just reach the floor?
        low = conn.execute("SELECT min(soc) FROM station_frame WHERE ts BETWEEN ? AND ?", (ts - 6 * 3600, ts)).fetchone()[0]
        out["soc_min_6h"] = low
        # the inverter stops discharging during the alarm, so the discharge that led to it is the one just before
        out["discharge_before_w"] = conn.execute(
            "SELECT max(battery_w) FROM station_frame WHERE ts BETWEEN ? AND ?", (ts - 900, ts)).fetchone()[0]
    for key, name in CONTEXT_POINTS.items():
        v = conn.execute(
            "SELECT m.value FROM measurement m JOIN metric k ON k.id = m.metric_id WHERE k.key = ? "
            "AND m.ts BETWEEN ? AND ? ORDER BY abs(m.ts - ?) LIMIT 1", (key, ts - NEAR_S, ts + NEAR_S, ts)).fetchone()
        if v and v[0] is not None:
            out[name] = v[0]
    w = conn.execute("SELECT temp_c FROM weather_hourly WHERE hour_ts BETWEEN ? AND ? ORDER BY abs(hour_ts - ?) LIMIT 1",
                     (ts - 3600, ts + 3600, ts)).fetchone()
    if w and w[0] is not None:
        out["outdoor_c"] = w[0]
    soc_min = conn.execute("SELECT soc_min_normal FROM battery_config WHERE valid_from <= date(?, 'unixepoch') "
                           "ORDER BY valid_from DESC LIMIT 1", (ts,)).fetchone()
    if soc_min and soc_min[0] is not None:
        out["soc_min_setting"] = soc_min[0]
    return out


def _hint(key: str | None, ctx: dict) -> str | None:
    """One sentence reading the moment, where the data allows it."""
    soc, floor = ctx.get("soc"), ctx.get("soc_min_setting")
    if key == "F56" and soc is not None:
        cold = ctx.get("outdoor_c") is not None and ctx["outdoor_c"] < 5
        if soc <= (floor or 25) + 3:
            return "Батерията е била на минимума – напрежението е паднало в края на разряда" + (" при студ." if cold else ".")
        if max(ctx.get("discharge_before_w") or 0, ctx.get("battery_w") or 0) > 3000 or (ctx.get("load_w") or 0) > 5000:
            return "Висок SOC, но голям товар – вероятно спад на напрежението при голям ток" + (" и студ." if cold else ".")
        return ("SOC е бил далеч от минимума без голям товар – струва си проверка на модулите и баланса им"
                + (" (и студът е фактор)." if cold else "."))
    if key == "F30" and ctx.get("grid_v_l1") is not None:
        vs = [ctx.get(k) for k in ("grid_v_l1", "grid_v_l2", "grid_v_l3") if ctx.get(k) is not None]
        if vs and (min(vs) < 207 or max(vs) > 253):
            return "Напрежението на мрежата е било извън 207–253 V – вероятно смущение в мрежата."
    return None


def _pattern(times: list[int], start_ts: int | None, tz: ZoneInfo) -> str | None:
    """When the alarms of one code happen: only around commissioning, only in winter, mostly at night."""
    if start_ts and all(t < start_ts + 3 * 86400 for t in times):
        return "Всички са в първите дни след пускането в експлоатация – най-вероятно от настройката при монтажа."
    if len(times) < 2:
        return None
    local = [datetime.fromtimestamp(t, tz) for t in times]
    parts = []
    if all(d.month in (11, 12, 1, 2) for d in local):
        parts.append("само през зимата (ноември–февруари)")
    night = sum(1 for d in local if d.hour >= 21 or d.hour < 7)
    if night / len(local) >= 0.6:
        parts.append(f"{night} от {len(local)} са вечер или нощем")
    return ("Появяват се " + ", ".join(parts) + ".") if parts else None


def build(conn: sqlite3.Connection, tz: ZoneInfo, now: float) -> dict:
    """All alarms grouped by code, newest first, each with its explanation and the data at the moment."""
    rows = conn.execute("SELECT ts_start, ts_end, device_sn, code, message, severity, raw_json FROM alert "
                        "ORDER BY ts_start DESC").fetchall()
    groups: dict[str, dict] = {}
    for ts, end, sn, code, message, severity, raw in rows:
        info = explain(message)
        g = groups.get(code)
        if g is None:
            k = info or GENERIC
            deye = {}
            try:
                r = json.loads(raw or "{}")
                deye = {f: r.get(f) for f in ("description", "reason", "solution") if r.get(f)}
            except ValueError:
                pass
            g = groups[code] = {"code": code, "name": message, "known": info is not None, **k, "deye": deye,
                                "count": 0, "recent": 0, "active": False, "occurrences": []}
        ctx = _context(conn, ts)
        g["count"] += 1
        g["recent"] += ts >= now - RECENT_DAYS * 86400
        g["active"] = g["active"] or not end
        g["occurrences"].append({"start": _fmt(ts, tz), "end": _fmt(end, tz), "ts": ts,
                                 "minutes": round((end - ts) / 60, 1) if end else None, "level": severity,
                                 "context": ctx, "hint": _hint(info and info["key"], ctx)})
    out = sorted(groups.values(), key=lambda g: -g["occurrences"][0]["ts"])
    start = conn.execute("SELECT min(start_operating_ts) FROM station").fetchone()[0]
    for g in out:
        g["pattern"] = _pattern([o["ts"] for o in g["occurrences"]], start, tz)
    checked = conn.execute("SELECT value FROM collector_state WHERE key = 'alerts_checked_ts'").fetchone()
    return {"groups": out, "total": len(rows), "recent": sum(g["recent"] for g in out),
            "active": sum(1 for g in out if g["active"]), "recent_days": RECENT_DAYS,
            "checked": _fmt(int(float(checked[0])), tz) if checked else None}
