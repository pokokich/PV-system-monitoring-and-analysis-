# PV Monitor C4 diagrams

Generated from [`../workspace.dsl`](../workspace.dsl) by `scripts/c4_export.sh`. Do not edit by hand.

## Level 1 · System context: who uses PV Monitor and what it talks to

```mermaid
graph LR
  linkStyle default fill:#ffffff

  subgraph diagram ["System Context View: PV Monitor"]
    style diagram fill:#ffffff,stroke:#ffffff

    1["<div style='font-weight: bold'>PV owner</div><div style='font-size: 70%; margin-top: 0px'>[Person]</div><div style='font-size: 80%; margin-top:10px'>Owns a Deye hybrid inverter<br />connected to Deye Cloud.<br />Installs PV Monitor on a<br />computer at home, enters<br />prices, costs and goals,<br />reads the dashboard.</div>"]
    style 1 fill:#0b5394,stroke:#073a67,color:#ffffff
    10["<div style='font-weight: bold'>PV Monitor</div><div style='font-size: 70%; margin-top: 0px'>[Software System]</div><div style='font-size: 80%; margin-top:10px'>Collects the owner's Deye<br />data, keeps it on the owner's<br />computer and turns it into<br />production, battery, grid,<br />economics, goals, health and<br />analysis pages. Reads only;<br />never changes a setting.</div>"]
    style 10 fill:#1168bd,stroke:#0b4884,color:#ffffff
    2["<div style='font-weight: bold'>Trusted viewer</div><div style='font-size: 70%; margin-top: 0px'>[Person]</div><div style='font-size: 80%; margin-top:10px'>Family member or installer<br />who gets the dashboard link<br />from the owner. Reads only.</div>"]
    style 2 fill:#0b5394,stroke:#073a67,color:#ffffff
    3["<div style='font-weight: bold'>Deye Cloud Open API</div><div style='font-size: 70%; margin-top: 0px'>[Software System]</div><div style='font-size: 80%; margin-top:10px'>Station and device data of<br />the owner's own system: live<br />values, 5-minute history (~90<br />days), daily totals, alarms.<br />eu1/us1 data centres.</div>"]
    style 3 fill:#999999,stroke:#6b6b6b,color:#ffffff
    4["<div style='font-weight: bold'>PVGIS (EU JRC)</div><div style='font-size: 70%; margin-top: 0px'>[Software System]</div><div style='font-size: 80%; margin-top:10px'>Expected monthly PV yield for<br />the location and each array.</div>"]
    style 4 fill:#999999,stroke:#6b6b6b,color:#ffffff
    5["<div style='font-weight: bold'>Open-Meteo</div><div style='font-size: 70%; margin-top: 0px'>[Software System]</div><div style='font-size: 80%; margin-top:10px'>Hourly irradiance and weather<br />for the location (history and<br />16-day forecast).</div>"]
    style 5 fill:#999999,stroke:#6b6b6b,color:#ffffff
    6["<div style='font-weight: bold'>GitHub</div><div style='font-size: 70%; margin-top: 0px'>[Software System]</div><div style='font-size: 80%; margin-top:10px'>Releases (desktop zips), GHCR<br />(Docker image), public API<br />for the latest version.</div>"]
    style 6 fill:#999999,stroke:#6b6b6b,color:#ffffff
    7["<div style='font-weight: bold'>Owner's language model</div><div style='font-size: 70%; margin-top: 0px'>[Software System]</div><div style='font-size: 80%; margin-top:10px'>Anthropic, any<br />OpenAI-compatible API, a<br />local Ollama / LM Studio, or<br />a CLI such as claude -p.<br />Chosen and paid by the owner.</div>"]
    style 7 fill:#999999,stroke:#6b6b6b,color:#ffffff
    8["<div style='font-weight: bold'>Alert channels</div><div style='font-size: 70%; margin-top: 0px'>[Software System]</div><div style='font-size: 80%; margin-top:10px'>Telegram, e-mail (SMTP) or<br />ntfy, configured by the<br />owner.</div>"]
    style 8 fill:#999999,stroke:#6b6b6b,color:#ffffff
    9["<div style='font-weight: bold'>Remote access service</div><div style='font-size: 70%; margin-top: 0px'>[Software System]</div><div style='font-size: 80%; margin-top:10px'>Tailscale Funnel or<br />Cloudflare Tunnel; outbound<br />only, no open router port.</div>"]
    style 9 fill:#999999,stroke:#6b6b6b,color:#ffffff

    1-. "<div>Sets up, reads, enters<br />prices, costs, goals</div><div style='font-size: 70%'></div>" .->10
    2-. "<div>Reads the dashboard via the<br />shared link</div><div style='font-size: 70%'></div>" .->10
    10-. "<div>Reads station and device<br />data, alarms</div><div style='font-size: 70%'>[HTTPS, JSON, read-only]</div>" .->3
    10-. "<div>Reads expected yield</div><div style='font-size: 70%'>[HTTPS]</div>" .->4
    10-. "<div>Reads irradiance and forecast</div><div style='font-size: 70%'>[HTTPS]</div>" .->5
    10-. "<div>Checks the latest version</div><div style='font-size: 70%'>[HTTPS]</div>" .->6
    10-. "<div>Sends a numbers-only summary<br />on request</div><div style='font-size: 70%'>[HTTPS or local process]</div>" .->7
    10-. "<div>Sends alerts</div><div style='font-size: 70%'>[HTTPS / SMTP]</div>" .->8
    9-. "<div>Forwards requests from<br />outside</div><div style='font-size: 70%'>[HTTPS]</div>" .->10
    1-. "<div>Downloads the app or image</div><div style='font-size: 70%'></div>" .->6
    2-. "<div>Opens the link</div><div style='font-size: 70%'>[HTTPS]</div>" .->9

  end
```

## Level 2 · Containers: the running parts and where the data lives

```mermaid
graph LR
  linkStyle default fill:#ffffff

  subgraph diagram ["Container View: PV Monitor"]
    style diagram fill:#ffffff,stroke:#ffffff

    1["<div style='font-weight: bold'>PV owner</div><div style='font-size: 70%; margin-top: 0px'>[Person]</div><div style='font-size: 80%; margin-top:10px'>Owns a Deye hybrid inverter<br />connected to Deye Cloud.<br />Installs PV Monitor on a<br />computer at home, enters<br />prices, costs and goals,<br />reads the dashboard.</div>"]
    style 1 fill:#0b5394,stroke:#073a67,color:#ffffff
    3["<div style='font-weight: bold'>Deye Cloud Open API</div><div style='font-size: 70%; margin-top: 0px'>[Software System]</div><div style='font-size: 80%; margin-top:10px'>Station and device data of<br />the owner's own system: live<br />values, 5-minute history (~90<br />days), daily totals, alarms.<br />eu1/us1 data centres.</div>"]
    style 3 fill:#999999,stroke:#6b6b6b,color:#ffffff
    4["<div style='font-weight: bold'>PVGIS (EU JRC)</div><div style='font-size: 70%; margin-top: 0px'>[Software System]</div><div style='font-size: 80%; margin-top:10px'>Expected monthly PV yield for<br />the location and each array.</div>"]
    style 4 fill:#999999,stroke:#6b6b6b,color:#ffffff
    5["<div style='font-weight: bold'>Open-Meteo</div><div style='font-size: 70%; margin-top: 0px'>[Software System]</div><div style='font-size: 80%; margin-top:10px'>Hourly irradiance and weather<br />for the location (history and<br />16-day forecast).</div>"]
    style 5 fill:#999999,stroke:#6b6b6b,color:#ffffff
    6["<div style='font-weight: bold'>GitHub</div><div style='font-size: 70%; margin-top: 0px'>[Software System]</div><div style='font-size: 80%; margin-top:10px'>Releases (desktop zips), GHCR<br />(Docker image), public API<br />for the latest version.</div>"]
    style 6 fill:#999999,stroke:#6b6b6b,color:#ffffff
    7["<div style='font-weight: bold'>Owner's language model</div><div style='font-size: 70%; margin-top: 0px'>[Software System]</div><div style='font-size: 80%; margin-top:10px'>Anthropic, any<br />OpenAI-compatible API, a<br />local Ollama / LM Studio, or<br />a CLI such as claude -p.<br />Chosen and paid by the owner.</div>"]
    style 7 fill:#999999,stroke:#6b6b6b,color:#ffffff
    8["<div style='font-weight: bold'>Alert channels</div><div style='font-size: 70%; margin-top: 0px'>[Software System]</div><div style='font-size: 80%; margin-top:10px'>Telegram, e-mail (SMTP) or<br />ntfy, configured by the<br />owner.</div>"]
    style 8 fill:#999999,stroke:#6b6b6b,color:#ffffff
    9["<div style='font-weight: bold'>Remote access service</div><div style='font-size: 70%; margin-top: 0px'>[Software System]</div><div style='font-size: 80%; margin-top:10px'>Tailscale Funnel or<br />Cloudflare Tunnel; outbound<br />only, no open router port.</div>"]
    style 9 fill:#999999,stroke:#6b6b6b,color:#ffffff

    subgraph 10 ["PV Monitor"]
      style 10 fill:#ffffff,stroke:#0b4884,color:#0b4884

      11["<div style='font-weight: bold'>Dashboard UI</div><div style='font-size: 70%; margin-top: 0px'>[Container: HTML, JavaScript, ECharts, i18n dictionaries]</div><div style='font-size: 80%; margin-top:10px'>Pages in the owner's browser:<br />charts, KPI tiles with info,<br />setup wizard, settings forms.<br />BG / EN / DE.</div>"]
      style 11 fill:#438dd5,stroke:#2e6295,color:#ffffff
      15["<div style='font-weight: bold'>Dashboard web app</div><div style='font-size: 70%; margin-top: 0px'>[Container: Python 3.12, FastAPI, Uvicorn, Jinja2]</div><div style='font-size: 80%; margin-top:10px'>Serves the pages and a JSON<br />API over the database;<br />first-run setup; the only<br />writer of manual data<br />(settings, goals, invoices);<br />runs the AI analysis on<br />request.</div>"]
      style 15 fill:#438dd5,stroke:#2e6295,color:#ffffff
      33["<div style='font-weight: bold'>Collector</div><div style='font-size: 70%; margin-top: 0px'>[Container: Python 3.12, standard library (+ pdftotext for invoice PDFs)]</div><div style='font-size: 80%; margin-top:10px'>Signs in to Deye, backfills<br />station power for the whole<br />history and device points for<br />~90 days, polls every 5-7<br />minutes, reads alarms hourly,<br />integrates energy, fetches<br />benchmarks.</div>"]
      style 33 fill:#438dd5,stroke:#2e6295,color:#ffffff
      45["<div style='font-weight: bold'>Guard</div><div style='font-size: 70%; margin-top: 0px'>[Container: Python 3.12, standard library only]</div><div style='font-size: 80%; margin-top:10px'>Daily consistent backup of<br />the database with rotation<br />and pruning of old raw<br />answers; alerts when data<br />stops coming or the dashboard<br />is down.</div>"]
      style 45 fill:#438dd5,stroke:#2e6295,color:#ffffff
      50[("<div style='font-weight: bold'>Database</div><div style='font-size: 70%; margin-top: 0px'>[Container: SQLite (WAL)]</div><div style='font-size: 80%; margin-top:10px'>One file per installation:<br />raw payloads, 5-minute<br />frames, energy per 5 min /<br />hour / day, settings,<br />tariffs, costs, invoices,<br />goals, alarms, benchmarks,<br />analyses.</div>")]
      style 50 fill:#438dd5,stroke:#2e6295,color:#ffffff
      51["<div style='font-weight: bold'>Environment file (.env)</div><div style='font-size: 70%; margin-top: 0px'>[Container: dotenv file]</div><div style='font-size: 80%; margin-top:10px'>Optional settings for Docker<br />and the desktop app: Deye<br />access (DEYE_PASSWORD in<br />plain text or<br />DEYE_PASSWORD_SHA256),<br />WRITE_PASSWORD, LLM CLI<br />command, alert channels. Wins<br />over the secrets file.<br />Docker: the collector gets<br />the whole file, web and guard<br />only the variables listed in<br />docker-compose.yml; the<br />desktop app loads it for all<br />three.</div>"]
      style 51 fill:#438dd5,stroke:#2e6295,color:#ffffff
      52["<div style='font-weight: bold'>Secrets file</div><div style='font-size: 70%; margin-top: 0px'>[Container: JSON file, mode 0600]</div><div style='font-size: 80%; margin-top:10px'>Deye App ID/Secret, e-mail,<br />SHA-256 of the password, LLM<br />key. Readable by the owner's<br />user only; never in the<br />database or the logs.</div>"]
      style 52 fill:#438dd5,stroke:#2e6295,color:#ffffff
      53["<div style='font-weight: bold'>Backup folder</div><div style='font-size: 70%; margin-top: 0px'>[Container: Folder]</div><div style='font-size: 80%; margin-top:10px'>Daily copies of the database;<br />can be a synced folder or a<br />NAS share.</div>"]
      style 53 fill:#438dd5,stroke:#2e6295,color:#ffffff
      54["<div style='font-weight: bold'>Desktop shell</div><div style='font-size: 70%; margin-top: 0px'>[Container: Python, PyInstaller, pystray]</div><div style='font-size: 80%; margin-top:10px'>Mac/Windows app: runs the<br />collector, the guard and the<br />web app in one process, tray<br />icon, start at login, free<br />port 8088-8099, rotating log.</div>"]
      style 54 fill:#438dd5,stroke:#2e6295,color:#ffffff
    end

    1-. "<div>Downloads the app or image</div><div style='font-size: 70%'></div>" .->6
    1-. "<div>Uses</div><div style='font-size: 70%'>[HTTPS / HTTP on the LAN]</div>" .->11
    9-. "<div>Forwards</div><div style='font-size: 70%'>[HTTP]</div>" .->15
    11-. "<div>Loads pages, calls the JSON<br />API</div><div style='font-size: 70%'>[HTTP, JSON]</div>" .->15
    15-. "<div>Reads all; writes manual<br />data; replaces all data on<br />import or restore</div><div style='font-size: 70%'>[sqlite3]</div>" .->50
    15-. "<div>Writes Deye access and LLM<br />key from setup</div><div style='font-size: 70%'>[file]</div>" .->52
    15-. "<div>Tests the access entered in<br />setup</div><div style='font-size: 70%'>[HTTPS]</div>" .->3
    15-. "<div>Runs an analysis</div><div style='font-size: 70%'>[HTTPS / subprocess]</div>" .->7
    15-. "<div>Latest release</div><div style='font-size: 70%'>[HTTPS]</div>" .->6
    33-. "<div>Reads Deye access</div><div style='font-size: 70%'>[file]</div>" .->52
    33-. "<div>Polls and backfills</div><div style='font-size: 70%'>[HTTPS, read-only allowlist]</div>" .->3
    33-. "<div>Monthly yield per array</div><div style='font-size: 70%'>[HTTPS]</div>" .->4
    33-. "<div>Hourly irradiance</div><div style='font-size: 70%'>[HTTPS]</div>" .->5
    33-. "<div>Writes measurements and<br />energy</div><div style='font-size: 70%'>[sqlite3, upserts]</div>" .->50
    45-. "<div>Reads freshness, keeps its<br />status, backs up</div><div style='font-size: 70%'>[sqlite3]</div>" .->50
    45-. "<div>Checks that Deye access<br />exists</div><div style='font-size: 70%'>[file]</div>" .->52
    33-. "<div>Gets the whole file<br />(env_file)</div><div style='font-size: 70%'>[environment variables]</div>" .->51
    15-. "<div>Gets the variables listed in<br />docker-compose.yml (desktop:<br />whole file)</div><div style='font-size: 70%'>[environment variables]</div>" .->51
    45-. "<div>Gets the alert variables<br />listed in docker-compose.yml<br />(desktop: whole file)</div><div style='font-size: 70%'>[environment variables]</div>" .->51
    45-. "<div>Writes daily copies</div><div style='font-size: 70%'>[file]</div>" .->53
    15-. "<div>Reads daily copies to restore<br />one</div><div style='font-size: 70%'>[file, read-only in Docker]</div>" .->53
    45-. "<div>Checks /healthz</div><div style='font-size: 70%'>[HTTP]</div>" .->15
    45-. "<div>Sends alerts</div><div style='font-size: 70%'>[HTTPS / SMTP]</div>" .->8
    54-. "<div>Runs in a thread</div><div style='font-size: 70%'></div>" .->33
    54-. "<div>Runs in a thread</div><div style='font-size: 70%'></div>" .->45
    54-. "<div>Runs Uvicorn in a thread</div><div style='font-size: 70%'></div>" .->15

  end
```

## Level 3 · Components of the dashboard web app

```mermaid
graph LR
  linkStyle default fill:#ffffff

  subgraph diagram ["Component View: PV Monitor - Dashboard web app"]
    style diagram fill:#ffffff,stroke:#ffffff

    3["<div style='font-weight: bold'>Deye Cloud Open API</div><div style='font-size: 70%; margin-top: 0px'>[Software System]</div><div style='font-size: 80%; margin-top:10px'>Station and device data of<br />the owner's own system: live<br />values, 5-minute history (~90<br />days), daily totals, alarms.<br />eu1/us1 data centres.</div>"]
    style 3 fill:#999999,stroke:#6b6b6b,color:#ffffff
    6["<div style='font-weight: bold'>GitHub</div><div style='font-size: 70%; margin-top: 0px'>[Software System]</div><div style='font-size: 80%; margin-top:10px'>Releases (desktop zips), GHCR<br />(Docker image), public API<br />for the latest version.</div>"]
    style 6 fill:#999999,stroke:#6b6b6b,color:#ffffff
    7["<div style='font-weight: bold'>Owner's language model</div><div style='font-size: 70%; margin-top: 0px'>[Software System]</div><div style='font-size: 80%; margin-top:10px'>Anthropic, any<br />OpenAI-compatible API, a<br />local Ollama / LM Studio, or<br />a CLI such as claude -p.<br />Chosen and paid by the owner.</div>"]
    style 7 fill:#999999,stroke:#6b6b6b,color:#ffffff

    subgraph 10 ["PV Monitor"]
      style 10 fill:#ffffff,stroke:#0b4884,color:#0b4884

      subgraph 11 ["Dashboard UI"]
        style 11 fill:#ffffff,stroke:#2e6295,color:#2e6295

        14["<div style='font-weight: bold'>Page templates</div><div style='font-size: 70%; margin-top: 0px'>[Component: Jinja2 templates]</div><div style='font-size: 80%; margin-top:10px'>Overview, Production,<br />Battery, Grid, Economics,<br />Goals, Health, Quality,<br />Analysis, Settings, Setup.</div>"]
        style 14 fill:#85bbf0,stroke:#5d82a8,color:#000000
      end

      subgraph 15 ["Dashboard web app"]
        style 15 fill:#ffffff,stroke:#2e6295,color:#2e6295

        16["<div style='font-weight: bold'>Pages and JSON API</div><div style='font-size: 70%; margin-top: 0px'>[Component: FastAPI]</div><div style='font-size: 80%; margin-top:10px'>11 pages, /healthz and the<br />read API; setup, settings,<br />demo, update and<br />data-transfer routers are<br />mounted here (about 58 /api<br />routes in all). Opens the<br />database at start, which also<br />applies migrations.</div>"]
        style 16 fill:#85bbf0,stroke:#5d82a8,color:#000000
        17["<div style='font-weight: bold'>Write guard</div><div style='font-size: 70%; margin-top: 0px'>[Component: Python]</div><div style='font-size: 80%; margin-top:10px'>Every POST/PUT/PATCH/DELETE<br />from a browser page must come<br />from the dashboard's own<br />origin (requests without<br />Origin/Referer, e.g. curl on<br />the same machine, pass);<br />optional WRITE_PASSWORD.</div>"]
        style 17 fill:#85bbf0,stroke:#5d82a8,color:#000000
        18["<div style='font-weight: bold'>Setup wizard</div><div style='font-size: 70%; margin-top: 0px'>[Component: Python]</div><div style='font-size: 80%; margin-top:10px'>Seven steps: language and<br />currency, Deye access test<br />and the choice of station and<br />inverter (one station per<br />installation), installation,<br />costs, tariff, goals, AI<br />provider.</div>"]
        style 18 fill:#85bbf0,stroke:#5d82a8,color:#000000
        19["<div style='font-weight: bold'>Settings API</div><div style='font-size: 70%; margin-top: 0px'>[Component: Python]</div><div style='font-size: 80%; margin-top:10px'>Dated records of panels,<br />battery, tariffs, CAPEX/OPEX,<br />parameters; invoices (manual,<br />CSV file or Electrohold PDF).</div>"]
        style 19 fill:#85bbf0,stroke:#5d82a8,color:#000000
        20["<div style='font-weight: bold'>Settings writer</div><div style='font-size: 70%; margin-top: 0px'>[Component: Python, sqlite3 authorizer]</div><div style='font-size: 80%; margin-top:10px'>The only code that writes<br />from the web app; an SQLite<br />authorizer refuses every<br />table that is not manual<br />data.</div>"]
        style 20 fill:#85bbf0,stroke:#5d82a8,color:#000000
        21["<div style='font-weight: bold'>Data access and day model</div><div style='font-size: 70%; margin-top: 0px'>[Component: Python, sqlite3]</div><div style='font-size: 80%; margin-top:10px'>Read-only queries; builds the<br />per-day model every KPI is<br />computed from, with the MPPT<br />inputs in use (1-4), the grid<br />phases and the rated power<br />taken from what the inverter<br />reports.</div>"]
        style 21 fill:#85bbf0,stroke:#5d82a8,color:#000000
        22["<div style='font-weight: bold'>KPI registry</div><div style='font-size: 70%; margin-top: 0px'>[Component: Python]</div><div style='font-size: 80%; margin-top:10px'>KPI codes, period<br />aggregation.</div>"]
        style 22 fill:#85bbf0,stroke:#5d82a8,color:#000000
        23["<div style='font-weight: bold'>Benchmarks</div><div style='font-size: 70%; margin-top: 0px'>[Component: Python]</div><div style='font-size: 80%; margin-top:10px'>PVGIS expectation,<br />irradiance, performance<br />ratio, curtailment loss.</div>"]
        style 23 fill:#85bbf0,stroke:#5d82a8,color:#000000
        24["<div style='font-weight: bold'>Goals and payback</div><div style='font-size: 70%; margin-top: 0px'>[Component: Python]</div><div style='font-size: 80%; margin-top:10px'>Goal status over time and<br />three payback scenarios.</div>"]
        style 24 fill:#85bbf0,stroke:#5d82a8,color:#000000
        25["<div style='font-weight: bold'>Billing cycles</div><div style='font-size: 70%; margin-top: 0px'>[Component: Python]</div><div style='font-size: 80%; margin-top:10px'>Meter-reading cycles and the<br />forecast of the next bill.</div>"]
        style 25 fill:#85bbf0,stroke:#5d82a8,color:#000000
        26["<div style='font-weight: bold'>Health and wear</div><div style='font-size: 70%; margin-top: 0px'>[Component: Python]</div><div style='font-size: 80%; margin-top:10px'>Battery temperature and SOC<br />bands, stress, wear model,<br />cycles; inverter and grid<br />quality.</div>"]
        style 26 fill:#85bbf0,stroke:#5d82a8,color:#000000
        27["<div style='font-weight: bold'>Alarm explainer</div><div style='font-size: 70%; margin-top: 0px'>[Component: Python]</div><div style='font-size: 80%; margin-top:10px'>Inverter alarms with plain<br />explanation, likely causes<br />and what to check.</div>"]
        style 27 fill:#85bbf0,stroke:#5d82a8,color:#000000
        28["<div style='font-weight: bold'>AI analysis</div><div style='font-size: 70%; margin-top: 0px'>[Component: Python]</div><div style='font-size: 80%; margin-top:10px'>Builds a data summary without<br />personal data and stores the<br />model's findings.</div>"]
        style 28 fill:#85bbf0,stroke:#5d82a8,color:#000000
        29["<div style='font-weight: bold'>LLM adapter</div><div style='font-size: 70%; margin-top: 0px'>[Component: Python, urllib, subprocess]</div><div style='font-size: 80%; margin-top:10px'>Anthropic, OpenAI-compatible<br />or CLI command; key read from<br />the secrets file.</div>"]
        style 29 fill:#85bbf0,stroke:#5d82a8,color:#000000
        30["<div style='font-weight: bold'>Demo switch</div><div style='font-size: 70%; margin-top: 0px'>[Component: Python]</div><div style='font-size: 80%; margin-top:10px'>Points the dashboard at a<br />made-up example system and<br />back.</div>"]
        style 30 fill:#85bbf0,stroke:#5d82a8,color:#000000
        31["<div style='font-weight: bold'>Data transfer API</div><div style='font-size: 70%; margin-top: 0px'>[Component: FastAPI]</div><div style='font-size: 80%; margin-top:10px'>Settings > Data: download of<br />the export (needs<br />WRITE_PASSWORD when set;<br />always the owner's data),<br />upload for import (up to 4<br />GB), restore of a daily copy,<br />storage figures; import and<br />restore refused while the<br />demo is shown; work runs in a<br />worker thread.</div>"]
        style 31 fill:#85bbf0,stroke:#5d82a8,color:#000000
        32["<div style='font-weight: bold'>Update check</div><div style='font-size: 70%; margin-top: 0px'>[Component: Python, urllib]</div><div style='font-size: 80%; margin-top:10px'>One anonymous GET of the<br />latest release every 12<br />hours; off with<br />PVMON_UPDATE_CHECK=0.</div>"]
        style 32 fill:#85bbf0,stroke:#5d82a8,color:#000000
      end

      subgraph 33 ["Collector"]
        style 33 fill:#ffffff,stroke:#2e6295,color:#2e6295

        35["<div style='font-weight: bold'>Deye client</div><div style='font-size: 70%; margin-top: 0px'>[Component: Python, urllib]</div><div style='font-size: 80%; margin-top:10px'>Token, throttling, retries.<br />Allowlist of monitoring and<br />read-only config endpoints;<br />/order, /strategy,<br />/device/register,<br />/config/update refused before<br />any request.</div>"]
        style 35 fill:#85bbf0,stroke:#5d82a8,color:#000000
        39["<div style='font-weight: bold'>Database and migrations</div><div style='font-size: 70%; margin-top: 0px'>[Component: Python, sqlite3, SQL]</div><div style='font-size: 80%; margin-top:10px'>Opens SQLite in WAL mode,<br />applies migrations at start.</div>"]
        style 39 fill:#85bbf0,stroke:#5d82a8,color:#000000
        40["<div style='font-weight: bold'>Installation settings</div><div style='font-size: 70%; margin-top: 0px'>[Component: Python]</div><div style='font-size: 80%; margin-top:10px'>Time zone, currency, language<br />and other settings shared by<br />all containers.</div>"]
        style 40 fill:#85bbf0,stroke:#5d82a8,color:#000000
        41["<div style='font-weight: bold'>Secrets</div><div style='font-size: 70%; margin-top: 0px'>[Component: Python]</div><div style='font-size: 80%; margin-top:10px'>Reads and writes the secrets<br />file (owner-only); keeps only<br />the SHA-256 of the Deye<br />password.</div>"]
        style 41 fill:#85bbf0,stroke:#5d82a8,color:#000000
        43["<div style='font-weight: bold'>Invoice parser</div><div style='font-size: 70%; margin-top: 0px'>[Component: Python, pdftotext (poppler)]</div><div style='font-size: 80%; margin-top:10px'>Electrohold household invoice<br />PDFs to invoice rows.</div>"]
        style 43 fill:#85bbf0,stroke:#5d82a8,color:#000000
        44["<div style='font-weight: bold'>Demo generator</div><div style='font-size: 70%; margin-top: 0px'>[Component: Python]</div><div style='font-size: 80%; margin-top:10px'>One made-up year of a 10 kWp<br />system with a 10 kWh battery.</div>"]
        style 44 fill:#85bbf0,stroke:#5d82a8,color:#000000
      end

      subgraph 45 ["Guard"]
        style 45 fill:#ffffff,stroke:#2e6295,color:#2e6295

        46["<div style='font-weight: bold'>Guard loop</div><div style='font-size: 70%; margin-top: 0px'>[Component: Python]</div><div style='font-size: 80%; margin-top:10px'>Checks every 5 minutes,<br />backup once a day after<br />BACKUP_HOUR.</div>"]
        style 46 fill:#85bbf0,stroke:#5d82a8,color:#000000
        48["<div style='font-weight: bold'>Data portability</div><div style='font-size: 70%; margin-top: 0px'>[Component: Python, sqlite3 backup API, zipfile]</div><div style='font-size: 80%; margin-top:10px'>Export to a zip without<br />secrets; import and restore<br />replace the live data in<br />place (a copy of the old data<br />is kept) and mark a new data<br />generation; deletes raw Deye<br />answers older than<br />RAW_KEEP_DAYS.</div>"]
        style 48 fill:#85bbf0,stroke:#5d82a8,color:#000000
      end

      50[("<div style='font-weight: bold'>Database</div><div style='font-size: 70%; margin-top: 0px'>[Container: SQLite (WAL)]</div><div style='font-size: 80%; margin-top:10px'>One file per installation:<br />raw payloads, 5-minute<br />frames, energy per 5 min /<br />hour / day, settings,<br />tariffs, costs, invoices,<br />goals, alarms, benchmarks,<br />analyses.</div>")]
      style 50 fill:#438dd5,stroke:#2e6295,color:#ffffff
    end

    16-. "<div>Alarms</div><div style='font-size: 70%'></div>" .->27
    16-. "<div>Analysis</div><div style='font-size: 70%'></div>" .->28
    16-. "<div>Starts / stops demo</div><div style='font-size: 70%'></div>" .->30
    16-. "<div>Version line</div><div style='font-size: 70%'></div>" .->32
    16-. "<div>Export, import, restore</div><div style='font-size: 70%'></div>" .->31
    31-. "<div>Export, import, restore<br />(shared code)</div><div style='font-size: 70%'>[Python import]</div>" .->48
    19-. "<div>Writes records</div><div style='font-size: 70%'></div>" .->20
    19-. "<div>Parses invoice PDFs (shared<br />code)</div><div style='font-size: 70%'>[Python import]</div>" .->43
    18-. "<div>Saves settings</div><div style='font-size: 70%'></div>" .->20
    18-. "<div>Saves access (shared code)</div><div style='font-size: 70%'>[Python import]</div>" .->41
    18-. "<div>Tests access, lists stations<br />and inverters (shared code)</div><div style='font-size: 70%'>[Python import]</div>" .->35
    18-. "<div>Tests the model</div><div style='font-size: 70%'></div>" .->29
    22-. "<div>Day model</div><div style='font-size: 70%'></div>" .->21
    24-. "<div>Day model</div><div style='font-size: 70%'></div>" .->21
    21-. "<div>Benchmarks</div><div style='font-size: 70%'></div>" .->23
    21-. "<div>Health inputs</div><div style='font-size: 70%'></div>" .->26
    21-. "<div>Settings, tariff zones<br />(shared code)</div><div style='font-size: 70%'>[Python import]</div>" .->40
    28-. "<div>KPIs</div><div style='font-size: 70%'></div>" .->22
    28-. "<div>Payback</div><div style='font-size: 70%'></div>" .->24
    28-. "<div>Checks</div><div style='font-size: 70%'></div>" .->26
    28-. "<div>Prompt</div><div style='font-size: 70%'></div>" .->29
    29-. "<div>Reads the key (shared code)</div><div style='font-size: 70%'>[Python import]</div>" .->41
    29-. "<div>Calls</div><div style='font-size: 70%'>[HTTPS / subprocess]</div>" .->7
    30-. "<div>Builds the example database<br />(shared code)</div><div style='font-size: 70%'>[Python import]</div>" .->44
    16-. "<div>Opens the database, applies<br />migrations (shared code)</div><div style='font-size: 70%'>[Python import]</div>" .->39
    16-. "<div>Reads the monitoring status<br />(shared code)</div><div style='font-size: 70%'>[Python import]</div>" .->46
    28-. "<div>Stores the analysis</div><div style='font-size: 70%'></div>" .->20
    32-. "<div>GET latest release</div><div style='font-size: 70%'>[HTTPS]</div>" .->6
    20-. "<div>Manual data only</div><div style='font-size: 70%'>[sqlite3 + authorizer]</div>" .->50
    21-. "<div>Reads</div><div style='font-size: 70%'>[sqlite3]</div>" .->50
    25-. "<div>Reads cycles</div><div style='font-size: 70%'>[sqlite3]</div>" .->50
    27-. "<div>Reads alerts</div><div style='font-size: 70%'>[sqlite3]</div>" .->50
    18-. "<div>Signs in once, lists stations</div><div style='font-size: 70%'>[HTTPS]</div>" .->3
    35-. "<div>HTTPS, allowlist</div><div style='font-size: 70%'>[HTTPS]</div>" .->3
    39-. "<div>Migrations</div><div style='font-size: 70%'>[sqlite3]</div>" .->50
    46-. "<div>Deye access present? (shared<br />code)</div><div style='font-size: 70%'>[Python import]</div>" .->41
    46-. "<div>Freshness, status</div><div style='font-size: 70%'>[sqlite3]</div>" .->50
    46-. "<div>Prunes old raw answers after<br />the backup</div><div style='font-size: 70%'></div>" .->48
    48-. "<div>Copies out; replaces the data<br />in place</div><div style='font-size: 70%'>[sqlite3 VACUUM INTO, backup API]</div>" .->50
    48-. "<div>Migrates imported older data<br />(shared code)</div><div style='font-size: 70%'>[Python import]</div>" .->39
    14-. "<div>Fetches /api/*</div><div style='font-size: 70%'>[JSON]</div>" .->16
    16-. "<div>Checks every change</div><div style='font-size: 70%'></div>" .->17
    16-. "<div>Setup pages and API</div><div style='font-size: 70%'></div>" .->18
    16-. "<div>Settings API</div><div style='font-size: 70%'></div>" .->19
    16-. "<div>KPIs for a period</div><div style='font-size: 70%'></div>" .->22
    16-. "<div>Goals and payback</div><div style='font-size: 70%'></div>" .->24
    16-. "<div>Billing cycles</div><div style='font-size: 70%'></div>" .->25
    16-. "<div>Health</div><div style='font-size: 70%'></div>" .->26

  end
```

## Level 3 · Components of the collector

```mermaid
graph LR
  linkStyle default fill:#ffffff

  subgraph diagram ["Component View: PV Monitor - Collector"]
    style diagram fill:#ffffff,stroke:#ffffff

    3["<div style='font-weight: bold'>Deye Cloud Open API</div><div style='font-size: 70%; margin-top: 0px'>[Software System]</div><div style='font-size: 80%; margin-top:10px'>Station and device data of<br />the owner's own system: live<br />values, 5-minute history (~90<br />days), daily totals, alarms.<br />eu1/us1 data centres.</div>"]
    style 3 fill:#999999,stroke:#6b6b6b,color:#ffffff
    4["<div style='font-weight: bold'>PVGIS (EU JRC)</div><div style='font-size: 70%; margin-top: 0px'>[Software System]</div><div style='font-size: 80%; margin-top:10px'>Expected monthly PV yield for<br />the location and each array.</div>"]
    style 4 fill:#999999,stroke:#6b6b6b,color:#ffffff
    5["<div style='font-weight: bold'>Open-Meteo</div><div style='font-size: 70%; margin-top: 0px'>[Software System]</div><div style='font-size: 80%; margin-top:10px'>Hourly irradiance and weather<br />for the location (history and<br />16-day forecast).</div>"]
    style 5 fill:#999999,stroke:#6b6b6b,color:#ffffff

    subgraph 10 ["PV Monitor"]
      style 10 fill:#ffffff,stroke:#0b4884,color:#0b4884

      subgraph 33 ["Collector"]
        style 33 fill:#ffffff,stroke:#2e6295,color:#2e6295

        34["<div style='font-weight: bold'>Collector loop</div><div style='font-size: 70%; margin-top: 0px'>[Component: Python]</div><div style='font-size: 80%; margin-top:10px'>Discovery of the station and<br />inverter chosen in setup,<br />backfill of gaps, polling<br />with jitter, hourly alarms<br />and benchmarks; asks Deye's<br />history only for the points<br />this inverter reports; CLI<br />commands (check,<br />import-invoices, external)<br />and the one-off probe.</div>"]
        style 34 fill:#85bbf0,stroke:#5d82a8,color:#000000
        35["<div style='font-weight: bold'>Deye client</div><div style='font-size: 70%; margin-top: 0px'>[Component: Python, urllib]</div><div style='font-size: 80%; margin-top:10px'>Token, throttling, retries.<br />Allowlist of monitoring and<br />read-only config endpoints;<br />/order, /strategy,<br />/device/register,<br />/config/update refused before<br />any request.</div>"]
        style 35 fill:#85bbf0,stroke:#5d82a8,color:#000000
        36["<div style='font-weight: bold'>Store</div><div style='font-size: 70%; margin-top: 0px'>[Component: Python]</div><div style='font-size: 80%; margin-top:10px'>Turns Deye responses into<br />rows; every write is an<br />upsert.</div>"]
        style 36 fill:#85bbf0,stroke:#5d82a8,color:#000000
        37["<div style='font-weight: bold'>Energy integrator</div><div style='font-size: 70%; margin-top: 0px'>[Component: Python]</div><div style='font-size: 80%; margin-top:10px'>5-minute energy from power<br />frames, rolled up to local<br />hours and days.</div>"]
        style 37 fill:#85bbf0,stroke:#5d82a8,color:#000000
        38["<div style='font-weight: bold'>Benchmark fetcher</div><div style='font-size: 70%; margin-top: 0px'>[Component: Python, urllib]</div><div style='font-size: 80%; margin-top:10px'>PVGIS monthly yield per<br />array, Open-Meteo hourly<br />irradiance.</div>"]
        style 38 fill:#85bbf0,stroke:#5d82a8,color:#000000
        39["<div style='font-weight: bold'>Database and migrations</div><div style='font-size: 70%; margin-top: 0px'>[Component: Python, sqlite3, SQL]</div><div style='font-size: 80%; margin-top:10px'>Opens SQLite in WAL mode,<br />applies migrations at start.</div>"]
        style 39 fill:#85bbf0,stroke:#5d82a8,color:#000000
        40["<div style='font-weight: bold'>Installation settings</div><div style='font-size: 70%; margin-top: 0px'>[Component: Python]</div><div style='font-size: 80%; margin-top:10px'>Time zone, currency, language<br />and other settings shared by<br />all containers.</div>"]
        style 40 fill:#85bbf0,stroke:#5d82a8,color:#000000
        41["<div style='font-weight: bold'>Secrets</div><div style='font-size: 70%; margin-top: 0px'>[Component: Python]</div><div style='font-size: 80%; margin-top:10px'>Reads and writes the secrets<br />file (owner-only); keeps only<br />the SHA-256 of the Deye<br />password.</div>"]
        style 41 fill:#85bbf0,stroke:#5d82a8,color:#000000
        42["<div style='font-weight: bold'>Consistency check</div><div style='font-size: 70%; margin-top: 0px'>[Component: Python]</div><div style='font-size: 80%; margin-top:10px'>Calculated energy against<br />Deye's daily totals and<br />counters.</div>"]
        style 42 fill:#85bbf0,stroke:#5d82a8,color:#000000
        43["<div style='font-weight: bold'>Invoice parser</div><div style='font-size: 70%; margin-top: 0px'>[Component: Python, pdftotext (poppler)]</div><div style='font-size: 80%; margin-top:10px'>Electrohold household invoice<br />PDFs to invoice rows.</div>"]
        style 43 fill:#85bbf0,stroke:#5d82a8,color:#000000
        44["<div style='font-weight: bold'>Demo generator</div><div style='font-size: 70%; margin-top: 0px'>[Component: Python]</div><div style='font-size: 80%; margin-top:10px'>One made-up year of a 10 kWp<br />system with a 10 kWh battery.</div>"]
        style 44 fill:#85bbf0,stroke:#5d82a8,color:#000000
      end

      subgraph 45 ["Guard"]
        style 45 fill:#ffffff,stroke:#2e6295,color:#2e6295

        47["<div style='font-weight: bold'>Backup</div><div style='font-size: 70%; margin-top: 0px'>[Component: Python, sqlite3]</div><div style='font-size: 80%; margin-top:10px'>SQLite online backup into the<br />backup folder, rotation.</div>"]
        style 47 fill:#85bbf0,stroke:#5d82a8,color:#000000
        48["<div style='font-weight: bold'>Data portability</div><div style='font-size: 70%; margin-top: 0px'>[Component: Python, sqlite3 backup API, zipfile]</div><div style='font-size: 80%; margin-top:10px'>Export to a zip without<br />secrets; import and restore<br />replace the live data in<br />place (a copy of the old data<br />is kept) and mark a new data<br />generation; deletes raw Deye<br />answers older than<br />RAW_KEEP_DAYS.</div>"]
        style 48 fill:#85bbf0,stroke:#5d82a8,color:#000000
      end

      50[("<div style='font-weight: bold'>Database</div><div style='font-size: 70%; margin-top: 0px'>[Container: SQLite (WAL)]</div><div style='font-size: 80%; margin-top:10px'>One file per installation:<br />raw payloads, 5-minute<br />frames, energy per 5 min /<br />hour / day, settings,<br />tariffs, costs, invoices,<br />goals, alarms, benchmarks,<br />analyses.</div>")]
      style 50 fill:#438dd5,stroke:#2e6295,color:#ffffff
      52["<div style='font-weight: bold'>Secrets file</div><div style='font-size: 70%; margin-top: 0px'>[Container: JSON file, mode 0600]</div><div style='font-size: 80%; margin-top:10px'>Deye App ID/Secret, e-mail,<br />SHA-256 of the password, LLM<br />key. Readable by the owner's<br />user only; never in the<br />database or the logs.</div>"]
      style 52 fill:#438dd5,stroke:#2e6295,color:#ffffff
    end

    34-. "<div>Calls monitoring endpoints</div><div style='font-size: 70%'></div>" .->35
    34-. "<div>Saves responses</div><div style='font-size: 70%'></div>" .->36
    34-. "<div>Integrates energy</div><div style='font-size: 70%'></div>" .->37
    34-. "<div>Hourly benchmarks</div><div style='font-size: 70%'></div>" .->38
    34-. "<div>Reads access</div><div style='font-size: 70%'></div>" .->41
    34-. "<div>Time zone</div><div style='font-size: 70%'></div>" .->40
    34-. "<div>Opens the database</div><div style='font-size: 70%'></div>" .->39
    35-. "<div>HTTPS, allowlist</div><div style='font-size: 70%'>[HTTPS]</div>" .->3
    38-. "<div>Monthly yield</div><div style='font-size: 70%'>[HTTPS]</div>" .->4
    38-. "<div>Irradiance</div><div style='font-size: 70%'>[HTTPS]</div>" .->5
    36-. "<div>Upserts</div><div style='font-size: 70%'>[sqlite3]</div>" .->50
    37-. "<div>Energy tables</div><div style='font-size: 70%'>[sqlite3]</div>" .->50
    39-. "<div>Migrations</div><div style='font-size: 70%'>[sqlite3]</div>" .->50
    41-. "<div>Reads / writes</div><div style='font-size: 70%'>[file]</div>" .->52
    42-. "<div>Compares totals</div><div style='font-size: 70%'>[sqlite3]</div>" .->50
    44-. "<div>Rolls up demo energy</div><div style='font-size: 70%'></div>" .->37
    34-. "<div>CLI: check</div><div style='font-size: 70%'></div>" .->42
    34-. "<div>CLI: import-invoices</div><div style='font-size: 70%'></div>" .->43
    39-. "<div>Copy before a migration<br />(shared code)</div><div style='font-size: 70%'>[Python import]</div>" .->47
    47-. "<div>Online backup</div><div style='font-size: 70%'>[sqlite3]</div>" .->50
    48-. "<div>Copies out; replaces the data<br />in place</div><div style='font-size: 70%'>[sqlite3 VACUUM INTO, backup API]</div>" .->50
    48-. "<div>Migrates imported older data<br />(shared code)</div><div style='font-size: 70%'>[Python import]</div>" .->39
    34-. "<div>Data generation: starts again<br />after an import (shared code)</div><div style='font-size: 70%'>[Python import]</div>" .->48

  end
```

## Level 3 · Components of the guard

```mermaid
graph LR
  linkStyle default fill:#ffffff

  subgraph diagram ["Component View: PV Monitor - Guard"]
    style diagram fill:#ffffff,stroke:#ffffff

    8["<div style='font-weight: bold'>Alert channels</div><div style='font-size: 70%; margin-top: 0px'>[Software System]</div><div style='font-size: 80%; margin-top:10px'>Telegram, e-mail (SMTP) or<br />ntfy, configured by the<br />owner.</div>"]
    style 8 fill:#999999,stroke:#6b6b6b,color:#ffffff

    subgraph 10 ["PV Monitor"]
      style 10 fill:#ffffff,stroke:#0b4884,color:#0b4884

      subgraph 33 ["Collector"]
        style 33 fill:#ffffff,stroke:#2e6295,color:#2e6295

        39["<div style='font-weight: bold'>Database and migrations</div><div style='font-size: 70%; margin-top: 0px'>[Component: Python, sqlite3, SQL]</div><div style='font-size: 80%; margin-top:10px'>Opens SQLite in WAL mode,<br />applies migrations at start.</div>"]
        style 39 fill:#85bbf0,stroke:#5d82a8,color:#000000
        41["<div style='font-weight: bold'>Secrets</div><div style='font-size: 70%; margin-top: 0px'>[Component: Python]</div><div style='font-size: 80%; margin-top:10px'>Reads and writes the secrets<br />file (owner-only); keeps only<br />the SHA-256 of the Deye<br />password.</div>"]
        style 41 fill:#85bbf0,stroke:#5d82a8,color:#000000
      end

      subgraph 45 ["Guard"]
        style 45 fill:#ffffff,stroke:#2e6295,color:#2e6295

        46["<div style='font-weight: bold'>Guard loop</div><div style='font-size: 70%; margin-top: 0px'>[Component: Python]</div><div style='font-size: 80%; margin-top:10px'>Checks every 5 minutes,<br />backup once a day after<br />BACKUP_HOUR.</div>"]
        style 46 fill:#85bbf0,stroke:#5d82a8,color:#000000
        47["<div style='font-weight: bold'>Backup</div><div style='font-size: 70%; margin-top: 0px'>[Component: Python, sqlite3]</div><div style='font-size: 80%; margin-top:10px'>SQLite online backup into the<br />backup folder, rotation.</div>"]
        style 47 fill:#85bbf0,stroke:#5d82a8,color:#000000
        48["<div style='font-weight: bold'>Data portability</div><div style='font-size: 70%; margin-top: 0px'>[Component: Python, sqlite3 backup API, zipfile]</div><div style='font-size: 80%; margin-top:10px'>Export to a zip without<br />secrets; import and restore<br />replace the live data in<br />place (a copy of the old data<br />is kept) and mark a new data<br />generation; deletes raw Deye<br />answers older than<br />RAW_KEEP_DAYS.</div>"]
        style 48 fill:#85bbf0,stroke:#5d82a8,color:#000000
        49["<div style='font-weight: bold'>Notifier</div><div style='font-size: 70%; margin-top: 0px'>[Component: Python, urllib, smtplib]</div><div style='font-size: 80%; margin-top:10px'>Sends alerts to the channels<br />that are configured.</div>"]
        style 49 fill:#85bbf0,stroke:#5d82a8,color:#000000
      end

      15["<div style='font-weight: bold'>Dashboard web app</div><div style='font-size: 70%; margin-top: 0px'>[Container: Python 3.12, FastAPI, Uvicorn, Jinja2]</div><div style='font-size: 80%; margin-top:10px'>Serves the pages and a JSON<br />API over the database;<br />first-run setup; the only<br />writer of manual data<br />(settings, goals, invoices);<br />runs the AI analysis on<br />request.</div>"]
      style 15 fill:#438dd5,stroke:#2e6295,color:#ffffff
      50[("<div style='font-weight: bold'>Database</div><div style='font-size: 70%; margin-top: 0px'>[Container: SQLite (WAL)]</div><div style='font-size: 80%; margin-top:10px'>One file per installation:<br />raw payloads, 5-minute<br />frames, energy per 5 min /<br />hour / day, settings,<br />tariffs, costs, invoices,<br />goals, alarms, benchmarks,<br />analyses.</div>")]
      style 50 fill:#438dd5,stroke:#2e6295,color:#ffffff
      53["<div style='font-weight: bold'>Backup folder</div><div style='font-size: 70%; margin-top: 0px'>[Container: Folder]</div><div style='font-size: 80%; margin-top:10px'>Daily copies of the database;<br />can be a synced folder or a<br />NAS share.</div>"]
      style 53 fill:#438dd5,stroke:#2e6295,color:#ffffff
    end

    39-. "<div>Migrations</div><div style='font-size: 70%'>[sqlite3]</div>" .->50
    39-. "<div>Copy before a migration<br />(shared code)</div><div style='font-size: 70%'>[Python import]</div>" .->47
    46-. "<div>Daily</div><div style='font-size: 70%'></div>" .->47
    46-. "<div>On problems</div><div style='font-size: 70%'></div>" .->49
    46-. "<div>GET /healthz</div><div style='font-size: 70%'>[HTTP]</div>" .->15
    46-. "<div>Deye access present? (shared<br />code)</div><div style='font-size: 70%'>[Python import]</div>" .->41
    46-. "<div>Freshness, status</div><div style='font-size: 70%'>[sqlite3]</div>" .->50
    47-. "<div>Online backup</div><div style='font-size: 70%'>[sqlite3]</div>" .->50
    47-. "<div>Writes copies</div><div style='font-size: 70%'>[file]</div>" .->53
    46-. "<div>Prunes old raw answers after<br />the backup</div><div style='font-size: 70%'></div>" .->48
    48-. "<div>Copies out; replaces the data<br />in place</div><div style='font-size: 70%'>[sqlite3 VACUUM INTO, backup API]</div>" .->50
    48-. "<div>Reads a daily copy to restore</div><div style='font-size: 70%'>[file]</div>" .->53
    48-. "<div>Migrates imported older data<br />(shared code)</div><div style='font-size: 70%'>[Python import]</div>" .->39
    49-. "<div>Sends</div><div style='font-size: 70%'>[HTTPS / SMTP]</div>" .->8
    15-. "<div>Reads all; writes manual<br />data; replaces all data on<br />import or restore</div><div style='font-size: 70%'>[sqlite3]</div>" .->50
    15-. "<div>Reads daily copies to restore<br />one</div><div style='font-size: 70%'>[file, read-only in Docker]</div>" .->53

  end
```

## Level 3 · Components of the dashboard UI

```mermaid
graph LR
  linkStyle default fill:#ffffff

  subgraph diagram ["Component View: PV Monitor - Dashboard UI"]
    style diagram fill:#ffffff,stroke:#ffffff

    subgraph 10 ["PV Monitor"]
      style 10 fill:#ffffff,stroke:#0b4884,color:#0b4884

      subgraph 11 ["Dashboard UI"]
        style 11 fill:#ffffff,stroke:#2e6295,color:#2e6295

        12["<div style='font-weight: bold'>Page shell and navigation</div><div style='font-size: 70%; margin-top: 0px'>[Component: Jinja2 base template, app.js]</div><div style='font-size: 80%; margin-top:10px'>Side menu, language switch,<br />monitoring indicator, update<br />line, demo banner.</div>"]
        style 12 fill:#85bbf0,stroke:#5d82a8,color:#000000
        13["<div style='font-weight: bold'>Translations</div><div style='font-size: 70%; margin-top: 0px'>[Component: JavaScript]</div><div style='font-size: 80%; margin-top:10px'>English keys with German and<br />Bulgarian dictionaries; a<br />missing key falls back to<br />English.</div>"]
        style 13 fill:#85bbf0,stroke:#5d82a8,color:#000000
        14["<div style='font-weight: bold'>Page templates</div><div style='font-size: 70%; margin-top: 0px'>[Component: Jinja2 templates]</div><div style='font-size: 80%; margin-top:10px'>Overview, Production,<br />Battery, Grid, Economics,<br />Goals, Health, Quality,<br />Analysis, Settings, Setup.</div>"]
        style 14 fill:#85bbf0,stroke:#5d82a8,color:#000000
      end

      subgraph 15 ["Dashboard web app"]
        style 15 fill:#ffffff,stroke:#2e6295,color:#2e6295

        16["<div style='font-weight: bold'>Pages and JSON API</div><div style='font-size: 70%; margin-top: 0px'>[Component: FastAPI]</div><div style='font-size: 80%; margin-top:10px'>11 pages, /healthz and the<br />read API; setup, settings,<br />demo, update and<br />data-transfer routers are<br />mounted here (about 58 /api<br />routes in all). Opens the<br />database at start, which also<br />applies migrations.</div>"]
        style 16 fill:#85bbf0,stroke:#5d82a8,color:#000000
      end

    end

    14-. "<div>Fetches /api/*</div><div style='font-size: 70%'>[JSON]</div>" .->16
    12-. "<div>Translates labels</div><div style='font-size: 70%'></div>" .->13

  end
```

## Deployment · Option A: desktop app

```mermaid
graph LR
  linkStyle default fill:#ffffff

  subgraph diagram ["Deployment View: PV Monitor - Desktop"]
    style diagram fill:#ffffff,stroke:#ffffff

    subgraph 165 ["Owner's computer"]
      style 165 fill:#ffffff,stroke:#444444,color:#444444

      subgraph 166 ["PV Monitor app"]
        style 166 fill:#ffffff,stroke:#444444,color:#444444

        167["<div style='font-weight: bold'>Desktop shell</div><div style='font-size: 70%; margin-top: 0px'>[Container: Python, PyInstaller, pystray]</div><div style='font-size: 80%; margin-top:10px'>Mac/Windows app: runs the<br />collector, the guard and the<br />web app in one process, tray<br />icon, start at login, free<br />port 8088-8099, rotating log.</div>"]
        style 167 fill:#438dd5,stroke:#2e6295,color:#ffffff
        168["<div style='font-weight: bold'>Collector</div><div style='font-size: 70%; margin-top: 0px'>[Container: Python 3.12, standard library (+ pdftotext for invoice PDFs)]</div><div style='font-size: 80%; margin-top:10px'>Signs in to Deye, backfills<br />station power for the whole<br />history and device points for<br />~90 days, polls every 5-7<br />minutes, reads alarms hourly,<br />integrates energy, fetches<br />benchmarks.</div>"]
        style 168 fill:#438dd5,stroke:#2e6295,color:#ffffff
        170["<div style='font-weight: bold'>Guard</div><div style='font-size: 70%; margin-top: 0px'>[Container: Python 3.12, standard library only]</div><div style='font-size: 80%; margin-top:10px'>Daily consistent backup of<br />the database with rotation<br />and pruning of old raw<br />answers; alerts when data<br />stops coming or the dashboard<br />is down.</div>"]
        style 170 fill:#438dd5,stroke:#2e6295,color:#ffffff
        172["<div style='font-weight: bold'>Dashboard web app</div><div style='font-size: 70%; margin-top: 0px'>[Container: Python 3.12, FastAPI, Uvicorn, Jinja2]</div><div style='font-size: 80%; margin-top:10px'>Serves the pages and a JSON<br />API over the database;<br />first-run setup; the only<br />writer of manual data<br />(settings, goals, invoices);<br />runs the AI analysis on<br />request.</div>"]
        style 172 fill:#438dd5,stroke:#2e6295,color:#ffffff
      end

      subgraph 175 ["Data folder"]
        style 175 fill:#ffffff,stroke:#444444,color:#444444

        176[("<div style='font-weight: bold'>Database</div><div style='font-size: 70%; margin-top: 0px'>[Container: SQLite (WAL)]</div><div style='font-size: 80%; margin-top:10px'>One file per installation:<br />raw payloads, 5-minute<br />frames, energy per 5 min /<br />hour / day, settings,<br />tariffs, costs, invoices,<br />goals, alarms, benchmarks,<br />analyses.</div>")]
        style 176 fill:#438dd5,stroke:#2e6295,color:#ffffff
        180["<div style='font-weight: bold'>Secrets file</div><div style='font-size: 70%; margin-top: 0px'>[Container: JSON file, mode 0600]</div><div style='font-size: 80%; margin-top:10px'>Deye App ID/Secret, e-mail,<br />SHA-256 of the password, LLM<br />key. Readable by the owner's<br />user only; never in the<br />database or the logs.</div>"]
        style 180 fill:#438dd5,stroke:#2e6295,color:#ffffff
        184["<div style='font-weight: bold'>Backup folder</div><div style='font-size: 70%; margin-top: 0px'>[Container: Folder]</div><div style='font-size: 80%; margin-top:10px'>Daily copies of the database;<br />can be a synced folder or a<br />NAS share.</div>"]
        style 184 fill:#438dd5,stroke:#2e6295,color:#ffffff
        187["<div style='font-weight: bold'>Environment file (.env)</div><div style='font-size: 70%; margin-top: 0px'>[Container: dotenv file]</div><div style='font-size: 80%; margin-top:10px'>Optional settings for Docker<br />and the desktop app: Deye<br />access (DEYE_PASSWORD in<br />plain text or<br />DEYE_PASSWORD_SHA256),<br />WRITE_PASSWORD, LLM CLI<br />command, alert channels. Wins<br />over the secrets file.<br />Docker: the collector gets<br />the whole file, web and guard<br />only the variables listed in<br />docker-compose.yml; the<br />desktop app loads it for all<br />three.</div>"]
        style 187 fill:#438dd5,stroke:#2e6295,color:#ffffff
      end

      subgraph 191 ["Web browser"]
        style 191 fill:#ffffff,stroke:#444444,color:#444444

        192["<div style='font-weight: bold'>Dashboard UI</div><div style='font-size: 70%; margin-top: 0px'>[Container: HTML, JavaScript, ECharts, i18n dictionaries]</div><div style='font-size: 80%; margin-top:10px'>Pages in the owner's browser:<br />charts, KPI tiles with info,<br />setup wizard, settings forms.<br />BG / EN / DE.</div>"]
        style 192 fill:#438dd5,stroke:#2e6295,color:#ffffff
      end

    end

    167-. "<div>Runs in a thread</div><div style='font-size: 70%'></div>" .->168
    167-. "<div>Runs in a thread</div><div style='font-size: 70%'></div>" .->170
    167-. "<div>Runs Uvicorn in a thread</div><div style='font-size: 70%'></div>" .->172
    170-. "<div>Checks /healthz</div><div style='font-size: 70%'>[HTTP]</div>" .->172
    168-. "<div>Writes measurements and<br />energy</div><div style='font-size: 70%'>[sqlite3, upserts]</div>" .->176
    170-. "<div>Reads freshness, keeps its<br />status, backs up</div><div style='font-size: 70%'>[sqlite3]</div>" .->176
    172-. "<div>Reads all; writes manual<br />data; replaces all data on<br />import or restore</div><div style='font-size: 70%'>[sqlite3]</div>" .->176
    168-. "<div>Reads Deye access</div><div style='font-size: 70%'>[file]</div>" .->180
    170-. "<div>Checks that Deye access<br />exists</div><div style='font-size: 70%'>[file]</div>" .->180
    172-. "<div>Writes Deye access and LLM<br />key from setup</div><div style='font-size: 70%'>[file]</div>" .->180
    170-. "<div>Writes daily copies</div><div style='font-size: 70%'>[file]</div>" .->184
    172-. "<div>Reads daily copies to restore<br />one</div><div style='font-size: 70%'>[file, read-only in Docker]</div>" .->184
    168-. "<div>Gets the whole file<br />(env_file)</div><div style='font-size: 70%'>[environment variables]</div>" .->187
    170-. "<div>Gets the alert variables<br />listed in docker-compose.yml<br />(desktop: whole file)</div><div style='font-size: 70%'>[environment variables]</div>" .->187
    172-. "<div>Gets the variables listed in<br />docker-compose.yml (desktop:<br />whole file)</div><div style='font-size: 70%'>[environment variables]</div>" .->187
    192-. "<div>Loads pages, calls the JSON<br />API</div><div style='font-size: 70%'>[HTTP, JSON]</div>" .->172

  end
```

## Deployment · Option B: Docker Compose

```mermaid
graph LR
  linkStyle default fill:#ffffff

  subgraph diagram ["Deployment View: PV Monitor - Docker"]
    style diagram fill:#ffffff,stroke:#ffffff

    subgraph 194 ["Always-on host"]
      style 194 fill:#ffffff,stroke:#444444,color:#444444

      subgraph 195 ["collector"]
        style 195 fill:#ffffff,stroke:#444444,color:#444444

        196["<div style='font-weight: bold'>Collector</div><div style='font-size: 70%; margin-top: 0px'>[Container: Python 3.12, standard library (+ pdftotext for invoice PDFs)]</div><div style='font-size: 80%; margin-top:10px'>Signs in to Deye, backfills<br />station power for the whole<br />history and device points for<br />~90 days, polls every 5-7<br />minutes, reads alarms hourly,<br />integrates energy, fetches<br />benchmarks.</div>"]
        style 196 fill:#438dd5,stroke:#2e6295,color:#ffffff
      end

      subgraph 197 ["web"]
        style 197 fill:#ffffff,stroke:#444444,color:#444444

        198["<div style='font-weight: bold'>Dashboard web app</div><div style='font-size: 70%; margin-top: 0px'>[Container: Python 3.12, FastAPI, Uvicorn, Jinja2]</div><div style='font-size: 80%; margin-top:10px'>Serves the pages and a JSON<br />API over the database;<br />first-run setup; the only<br />writer of manual data<br />(settings, goals, invoices);<br />runs the AI analysis on<br />request.</div>"]
        style 198 fill:#438dd5,stroke:#2e6295,color:#ffffff
      end

      subgraph 199 ["guard"]
        style 199 fill:#ffffff,stroke:#444444,color:#444444

        200["<div style='font-weight: bold'>Guard</div><div style='font-size: 70%; margin-top: 0px'>[Container: Python 3.12, standard library only]</div><div style='font-size: 80%; margin-top:10px'>Daily consistent backup of<br />the database with rotation<br />and pruning of old raw<br />answers; alerts when data<br />stops coming or the dashboard<br />is down.</div>"]
        style 200 fill:#438dd5,stroke:#2e6295,color:#ffffff
      end

      subgraph 202 ["./data volume"]
        style 202 fill:#ffffff,stroke:#444444,color:#444444

        203[("<div style='font-weight: bold'>Database</div><div style='font-size: 70%; margin-top: 0px'>[Container: SQLite (WAL)]</div><div style='font-size: 80%; margin-top:10px'>One file per installation:<br />raw payloads, 5-minute<br />frames, energy per 5 min /<br />hour / day, settings,<br />tariffs, costs, invoices,<br />goals, alarms, benchmarks,<br />analyses.</div>")]
        style 203 fill:#438dd5,stroke:#2e6295,color:#ffffff
        207["<div style='font-weight: bold'>Secrets file</div><div style='font-size: 70%; margin-top: 0px'>[Container: JSON file, mode 0600]</div><div style='font-size: 80%; margin-top:10px'>Deye App ID/Secret, e-mail,<br />SHA-256 of the password, LLM<br />key. Readable by the owner's<br />user only; never in the<br />database or the logs.</div>"]
        style 207 fill:#438dd5,stroke:#2e6295,color:#ffffff
      end

      subgraph 211 ["Compose folder"]
        style 211 fill:#ffffff,stroke:#444444,color:#444444

        212["<div style='font-weight: bold'>Environment file (.env)</div><div style='font-size: 70%; margin-top: 0px'>[Container: dotenv file]</div><div style='font-size: 80%; margin-top:10px'>Optional settings for Docker<br />and the desktop app: Deye<br />access (DEYE_PASSWORD in<br />plain text or<br />DEYE_PASSWORD_SHA256),<br />WRITE_PASSWORD, LLM CLI<br />command, alert channels. Wins<br />over the secrets file.<br />Docker: the collector gets<br />the whole file, web and guard<br />only the variables listed in<br />docker-compose.yml; the<br />desktop app loads it for all<br />three.</div>"]
        style 212 fill:#438dd5,stroke:#2e6295,color:#ffffff
      end

      subgraph 216 ["BACKUP_DIR"]
        style 216 fill:#ffffff,stroke:#444444,color:#444444

        217["<div style='font-weight: bold'>Backup folder</div><div style='font-size: 70%; margin-top: 0px'>[Container: Folder]</div><div style='font-size: 80%; margin-top:10px'>Daily copies of the database;<br />can be a synced folder or a<br />NAS share.</div>"]
        style 217 fill:#438dd5,stroke:#2e6295,color:#ffffff
      end

      subgraph 220 ["funnel or tunnel"]
        style 220 fill:#ffffff,stroke:#444444,color:#444444

        221["<div style='font-weight: bold'>Remote access service</div><div style='font-size: 70%; margin-top: 0px'>[Software System]</div><div style='font-size: 80%; margin-top:10px'>Tailscale Funnel or<br />Cloudflare Tunnel; outbound<br />only, no open router port.</div>"]
        style 221 fill:#999999,stroke:#6b6b6b,color:#ffffff
      end

    end

    subgraph 223 ["Phone or laptop"]
      style 223 fill:#ffffff,stroke:#444444,color:#444444

      224["<div style='font-weight: bold'>Dashboard UI</div><div style='font-size: 70%; margin-top: 0px'>[Container: HTML, JavaScript, ECharts, i18n dictionaries]</div><div style='font-size: 80%; margin-top:10px'>Pages in the owner's browser:<br />charts, KPI tiles with info,<br />setup wizard, settings forms.<br />BG / EN / DE.</div>"]
      style 224 fill:#438dd5,stroke:#2e6295,color:#ffffff
    end

    200-. "<div>Checks /healthz</div><div style='font-size: 70%'>[HTTP]</div>" .->198
    196-. "<div>Writes measurements and<br />energy</div><div style='font-size: 70%'>[sqlite3, upserts]</div>" .->203
    198-. "<div>Reads all; writes manual<br />data; replaces all data on<br />import or restore</div><div style='font-size: 70%'>[sqlite3]</div>" .->203
    200-. "<div>Reads freshness, keeps its<br />status, backs up</div><div style='font-size: 70%'>[sqlite3]</div>" .->203
    196-. "<div>Reads Deye access</div><div style='font-size: 70%'>[file]</div>" .->207
    198-. "<div>Writes Deye access and LLM<br />key from setup</div><div style='font-size: 70%'>[file]</div>" .->207
    200-. "<div>Checks that Deye access<br />exists</div><div style='font-size: 70%'>[file]</div>" .->207
    196-. "<div>Gets the whole file<br />(env_file)</div><div style='font-size: 70%'>[environment variables]</div>" .->212
    198-. "<div>Gets the variables listed in<br />docker-compose.yml (desktop:<br />whole file)</div><div style='font-size: 70%'>[environment variables]</div>" .->212
    200-. "<div>Gets the alert variables<br />listed in docker-compose.yml<br />(desktop: whole file)</div><div style='font-size: 70%'>[environment variables]</div>" .->212
    198-. "<div>Reads daily copies to restore<br />one</div><div style='font-size: 70%'>[file, read-only in Docker]</div>" .->217
    200-. "<div>Writes daily copies</div><div style='font-size: 70%'>[file]</div>" .->217
    221-. "<div>Forwards</div><div style='font-size: 70%'>[HTTP]</div>" .->198
    224-. "<div>Loads pages, calls the JSON<br />API</div><div style='font-size: 70%'>[HTTP, JSON]</div>" .->198

  end
```
