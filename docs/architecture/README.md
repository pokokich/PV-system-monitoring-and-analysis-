# PV Monitor architecture (C4)

PV Monitor is described with the [C4 model](https://c4model.com): four zoom levels of one model.
The model is code, in [`workspace.dsl`](workspace.dsl) (Structurizr DSL); the pictures are generated from it.

| Level | Question it answers | Where |
|---|---|---|
| 1 · Context | Who uses PV Monitor, what does it talk to? | [diagrams](diagrams/README.md#level-1--system-context-who-uses-pv-monitor-and-what-it-talks-to) |
| 2 · Containers | Which programs and data stores run, how do they talk? | [diagrams](diagrams/README.md#level-2--containers-the-running-parts-and-where-the-data-lives) |
| 3 · Components | What is inside each container, which module does what? | [web](diagrams/README.md#level-3--components-of-the-dashboard-web-app) · [collector](diagrams/README.md#level-3--components-of-the-collector) · [guard](diagrams/README.md#level-3--components-of-the-guard) · [UI](diagrams/README.md#level-3--components-of-the-dashboard-ui) |
| 4 · Code | How are the data and the main flows shaped? | below: data model, polling cycle, first-run setup |
| Deployment | Where does each container run? | [desktop app](diagrams/README.md#deployment--option-a-desktop-app) · [Docker](diagrams/README.md#deployment--option-b-docker-compose) |

Decisions behind the shape are in [`adr/`](adr) (Architecture Decision Records).
The road from the current version to 1.0.0 is in [`../roadmap-1.0.md`](../roadmap-1.0.md).

## The system in five sentences

1. One installation serves one owner and one Deye station, on the owner's own computer ([ADR 2](adr/0002-local-first-no-hosting.md)).
2. The **collector** reads the Deye Cloud Open API through an allowlist of monitoring endpoints ([ADR 3](adr/0003-read-only-towards-deye.md)), backfills station power for the whole history and device details for the ~90 days Deye keeps them, then polls every 5–7 minutes.
3. Everything is stored in **one SQLite file**; credentials are in a separate owner-only secrets file ([ADR 4](adr/0004-sqlite-single-file-per-installation.md)).
4. The **dashboard web app** (FastAPI) computes KPIs, goals, payback, billing, health and alarms from a per-day model and serves pages in BG / EN / DE; it writes only manual data, except that an import or a restore (Settings → Data) replaces the whole database after keeping a copy of the old one.
5. The **guard** backs the database up daily and raises alerts; the **desktop shell** runs all three in one process, Docker runs them as three containers.

## Working with C4 (rules for every change)

1. **A structural change updates the model in the same pull request.** Adding, removing or rewiring a container,
   a component or an external system means editing `workspace.dsl` and running `scripts/c4_export.sh`.
2. **Every Python module belongs to exactly one component** (`"code"` property). `tests/test_architecture.py` fails
   otherwise, and CI (job `architecture`) fails when the DSL is invalid or the diagrams were not regenerated.
3. **A decision that is hard to reverse gets an ADR** (`adr/NNNN-title.md`, next free number, status *Accepted*).
   A changed decision gets a new ADR that supersedes the old one; old ADRs are not rewritten.
4. **New features are designed on the model first**: the pull request description names the containers and
   components it touches (and new ones, if any).
5. **Shared code is not a network call.** The guard and the web app import some collector modules (secrets, database,
   invoice parser, demo generator). Those edges are labelled *(shared code)* / *Python import* in the component views;
   implied relationships are off, so container views show only real runtime connections.
6. **Level 4 is drawn only where it helps** (data model, flows that cross containers); the code itself is the rest of level 4.

View and edit the model:

- Paste `workspace.dsl` into <https://structurizr.com/dsl> (free, nothing to install), or
- `docker run -it --rm -p 8080:8080 -v "$PWD/docs/architecture:/usr/local/structurizr" structurizr/lite` and open
  <http://localhost:8080> (Structurizr Lite, free; it shows the ADRs too), or
- read the generated Mermaid pages on GitHub: [`diagrams/`](diagrams/README.md).

Regenerate after a change: `STRUCTURIZR_CLI=/path/to/structurizr.sh scripts/c4_export.sh` (Java 17+,
[Structurizr CLI](https://github.com/structurizr/cli/releases)).

## Level 4 · Data model (main tables)

Every table has a migration in [`../../migrations`](../../migrations). Settings that change over time
(arrays, battery, tariffs, parameters, costs) are **dated records**, so an expansion of the system never rewrites history.

```mermaid
erDiagram
    station ||--o{ device : has
    station ||--o{ station_frame : "5-min power"
    station ||--o{ energy_5min : "integrated"
    energy_5min }o--|| energy_hourly : "rolled up"
    energy_hourly }o--|| energy_daily : "rolled up"
    station ||--o{ deye_daily : "Deye's own totals"
    device ||--o{ device_frame : "5-min frame"
    device ||--o{ measurement : "value per metric"
    metric ||--o{ measurement : defines
    device ||--o{ alert : "inverter alarms"
    pv_array ||--o{ pvgis_monthly : "expected yield"
    pv_array ||--o{ poa_hourly : "irradiance on plane"
    goal ||--o{ goal_status : "status over time"
    benchmark |o--o{ goal : "target from"
    grid_invoice ||--o{ grid_invoice_line : lines
    grid_invoice ||--o{ grid_invoice_reading : "meter readings"

    station { int id PK
              text name
              text timezone
              real installed_kwp }
    energy_5min { int station_id
                  int ts_start
                  real pv_kwh
                  real load_kwh
                  real import_kwh
                  real export_kwh
                  real charge_kwh
                  real discharge_kwh }
    pv_array { int id PK
               int mppt_channel
               int panels
               real panel_wp
               real tilt_deg
               real azimuth_deg
               text valid_from }
    battery_config { int id PK
                     text valid_from
                     int modules
                     real kwh_per_module
                     real soc_min_normal }
    tariff { int id PK
             text valid_from
             text zone
             real price_per_kwh
             text window_json }
    capex_item { int id PK
                 text date
                 real amount_ccy }
    goal { int id PK
           text kpi_id
           text period_type
           real target }
    alert { int id PK
            int ts_start
            text code
            text severity }
```

Not drawn: `raw_payload` (every Deye answer, gzipped, for re-processing), `ingest_log` / `collector_state`
(the collector's bookkeeping), `app_setting` / `param` / `threshold` / `scenario` / `feed_in_price` / `opex_item`
(manual settings), `weather_hourly`, `kpi_value`, `event_log`, `ai_analysis`, `device_settings`, `device_text`, `deye_monthly`.

## Level 4 · Polling cycle (collector)

```mermaid
sequenceDiagram
    autonumber
    participant L as Collector loop
    participant C as Deye client
    participant D as Deye Cloud Open API
    participant S as Store / Energy
    participant DB as SQLite
    L->>C: station list, devices (once at start)
    C->>C: endpoint on the allowlist? (else refuse, no request)
    C->>D: POST /station/list, /station/device
    L->>DB: last stored frame
    alt gap since the last frame (first run, computer was off)
        loop station power in 30-day windows (whole history), device points 5 at a time (~90 days back)
            L->>C: history request
            C->>D: /station/history/power, /device/history
            L->>S: upsert frames
        end
    end
    loop every 5-7 minutes (with jitter)
        L->>C: latest device data, station power since the last frame
        C->>D: /device/latest, /station/history/power
        L->>S: upsert frame, integrate 5-min energy, roll up hour and day
        S->>DB: write
    end
    Note over L,D: Every hour: /device/alertList (alarms) and PVGIS / Open-Meteo benchmarks
```

## Level 4 · First-run setup (web app)

```mermaid
sequenceDiagram
    autonumber
    actor O as Owner
    participant B as Browser
    participant W as Web app (setup)
    participant D as Deye Cloud Open API
    participant F as Secrets file
    participant DB as SQLite
    O->>B: opens /setup
    B->>W: step 1 language, currency, time zone
    W->>DB: app_setting
    O->>B: step 2 e-mail, password, App ID, App Secret, data centre
    B->>W: POST (same origin only)
    W->>W: SHA-256 of the password, the password itself is dropped
    W->>D: sign in, list stations
    D-->>W: token, stations
    W->>F: save access (owner-only file)
    W->>DB: station coordinates (unless the owner entered them)
    Note over W,DB: the collector sees the access within a minute, stores the station and starts the backfill
    O->>B: steps 3-7 installation, costs, tariff, goals, AI (each can be skipped)
    B->>W: POST each step
    W->>DB: dated records via the settings writer (authorizer: manual tables only)
```
