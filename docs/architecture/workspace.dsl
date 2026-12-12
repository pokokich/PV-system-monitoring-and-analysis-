/*
 * PV Monitor: the C4 model (https://c4model.com) of this repository, as code.
 *
 * This file is the single source of truth for the architecture. The Mermaid diagrams in
 * docs/architecture/diagrams/ are generated from it (scripts/c4_export.sh) and
 * tests/test_architecture.py checks that every component below points at real code.
 * Rule: a pull request that adds, removes or rewires a container, a component or an
 * external system updates this file in the same pull request (see docs/architecture/README.md).
 *
 * Component relationships across containers are shared-code calls, not network calls, so implied
 * relationships are off: container views show only the relationships written at container level.
 *
 * View it: paste into https://structurizr.com/dsl, or run Structurizr Lite locally
 * (docker run -it --rm -p 8080:8080 -v "$PWD/docs/architecture:/usr/local/structurizr" structurizr/lite).
 */
workspace "PV Monitor" "Local-first monitoring and analysis for Deye solar systems." {

    !identifiers hierarchical
    !impliedRelationships false
    !adrs adr

    model {
        properties {
            "structurizr.groupSeparator" "/"
        }

        owner = person "PV owner" "Owns a Deye hybrid inverter connected to Deye Cloud. Installs PV Monitor on a computer at home, enters prices, costs and goals, reads the dashboard."
        viewer = person "Trusted viewer" "Family member or installer who gets the dashboard link from the owner. Reads only." "Optional"

        deye = softwareSystem "Deye Cloud Open API" "Station and device data of the owner's own system: live values, 5-minute history (~90 days), daily totals, alarms. eu1/us1 data centres." "External"
        pvgis = softwareSystem "PVGIS (EU JRC)" "Expected monthly PV yield for the location and each array." "External"
        meteo = softwareSystem "Open-Meteo" "Hourly irradiance and weather for the location (history and 16-day forecast)." "External"
        github = softwareSystem "GitHub" "Releases (desktop zips), GHCR (Docker image), public API for the latest version." "External"
        llm = softwareSystem "Owner's language model" "Anthropic, any OpenAI-compatible API, a local Ollama / LM Studio, or a CLI such as claude -p. Chosen and paid by the owner." "External,Optional"
        alerts = softwareSystem "Alert channels" "Telegram, e-mail (SMTP) or ntfy, configured by the owner." "External,Optional"
        remote = softwareSystem "Remote access service" "Tailscale Funnel or Cloudflare Tunnel; outbound only, no open router port." "External,Optional"

        pvmon = softwareSystem "PV Monitor" "Collects the owner's Deye data, keeps it on the owner's computer and turns it into production, battery, grid, economics, goals, health and analysis pages. Reads only; never changes a setting." {

            browser = container "Dashboard UI" "Pages in the owner's browser: charts, KPI tiles with info, setup wizard, settings forms. BG / EN / DE." "HTML, JavaScript, ECharts, i18n dictionaries" "Browser" {
                ui_shell = component "Page shell and navigation" "Side menu, language switch, monitoring indicator, update line, demo banner." "Jinja2 base template, app.js" {
                    properties {
                        "code" "web/templates/base.html,web/static/app.js"
                    }
                }
                ui_i18n = component "Translations" "English keys with German and Bulgarian dictionaries; a missing key falls back to English." "JavaScript" {
                    properties {
                        "code" "web/static/i18n.js,web/static/i18n-en.js,web/static/i18n-de.js,web/static/kpi-info.js"
                    }
                }
                ui_pages = component "Page templates" "Overview, Production, Battery, Grid, Economics, Goals, Health, Quality, Analysis, Settings, Setup." "Jinja2 templates" {
                    properties {
                        "code" "web/templates"
                    }
                }
            }

            web = container "Dashboard web app" "Serves the pages and a JSON API over the database; first-run setup; the only writer of manual data (settings, goals, invoices); runs the AI analysis on request." "Python 3.12, FastAPI, Uvicorn, Jinja2" {
                routes = component "Pages and JSON API" "11 pages, /healthz and the read API; setup, settings, demo, update and data-transfer routers are mounted here (about 58 /api routes in all). Opens the database at start, which also applies migrations." "FastAPI" {
                    properties {
                        "code" "web/app.py"
                    }
                }
                writeguard = component "Write guard" "Every POST/PUT/PATCH/DELETE from a browser page must come from the dashboard's own origin (requests without Origin/Referer, e.g. curl on the same machine, pass); optional WRITE_PASSWORD." "Python" {
                    properties {
                        "code" "web/security.py"
                    }
                }
                setup = component "Setup wizard" "Seven steps: language and currency, Deye access test and the choice of station and inverter (one station per installation), installation, costs, tariff, goals, AI provider." "Python" {
                    properties {
                        "code" "web/setup.py"
                    }
                }
                admin = component "Settings API" "Dated records of panels, battery, tariffs, CAPEX/OPEX, parameters; invoices (manual, CSV file or Electrohold PDF)." "Python" {
                    properties {
                        "code" "web/admin.py"
                    }
                }
                settingswriter = component "Settings writer" "The only code that writes from the web app; an SQLite authorizer refuses every table that is not manual data." "Python, sqlite3 authorizer" {
                    properties {
                        "code" "web/settings.py"
                    }
                }
                datamodel = component "Data access and day model" "Read-only queries; builds the per-day model every KPI is computed from, with the MPPT inputs in use (1-4), the grid phases and the rated power taken from what the inverter reports." "Python, sqlite3" {
                    properties {
                        "code" "web/data.py"
                    }
                }
                kpi = component "KPI registry" "KPI codes, period aggregation." "Python" {
                    properties {
                        "code" "web/kpi.py"
                    }
                }
                bench = component "Benchmarks" "PVGIS expectation, irradiance, performance ratio, curtailment loss." "Python" {
                    properties {
                        "code" "web/bench.py"
                    }
                }
                goals = component "Goals and payback" "Goal status over time and three payback scenarios." "Python" {
                    properties {
                        "code" "web/goals.py"
                    }
                }
                billing = component "Billing cycles" "Meter-reading cycles and the forecast of the next bill." "Python" {
                    properties {
                        "code" "web/billing.py"
                    }
                }
                health = component "Health and wear" "Battery temperature and SOC bands, stress, wear model, cycles; inverter and grid quality." "Python" {
                    properties {
                        "code" "web/health.py"
                    }
                }
                alarms = component "Alarm explainer" "Inverter alarms with plain explanation, likely causes and what to check." "Python" {
                    properties {
                        "code" "web/alarms.py"
                    }
                }
                analysis = component "AI analysis" "Builds a data summary without personal data and stores the model's findings." "Python" {
                    properties {
                        "code" "web/analysis.py"
                    }
                }
                llmadapter = component "LLM adapter" "Anthropic, OpenAI-compatible or CLI command; key read from the secrets file." "Python, urllib, subprocess" {
                    properties {
                        "code" "web/llm.py"
                    }
                }
                demo = component "Demo switch" "Points the dashboard at a made-up example system and back." "Python" {
                    properties {
                        "code" "web/demo.py"
                    }
                }
                transfer = component "Data transfer API" "Settings > Data: download of the export (needs WRITE_PASSWORD when set; always the owner's data), upload for import (up to 4 GB), restore of a daily copy, storage figures; import and restore refused while the demo is shown; work runs in a worker thread." "FastAPI" {
                    properties {
                        "code" "web/transfer.py"
                    }
                }
                updates = component "Update check" "One anonymous GET of the latest release every 12 hours; off with PVMON_UPDATE_CHECK=0." "Python, urllib" {
                    properties {
                        "code" "web/updates.py"
                    }
                }
            }

            collector = container "Collector" "Signs in to Deye, backfills station power for the whole history and device points for ~90 days, polls every 5-7 minutes, reads alarms hourly, integrates energy, fetches benchmarks." "Python 3.12, standard library (+ pdftotext for invoice PDFs)" {
                loop = component "Collector loop" "Discovery of the station and inverter chosen in setup, backfill of gaps, polling with jitter, hourly alarms and benchmarks; asks Deye's history only for the points this inverter reports; CLI commands (check, import-invoices, external) and the one-off probe." "Python" {
                    properties {
                        "code" "collector/main.py,collector/probe.py"
                    }
                }
                deyeclient = component "Deye client" "Token, throttling, retries. Allowlist of monitoring and read-only config endpoints; /order, /strategy, /device/register, /config/update refused before any request." "Python, urllib" {
                    properties {
                        "code" "collector/deye_client.py"
                    }
                }
                store = component "Store" "Turns Deye responses into rows; every write is an upsert." "Python" {
                    properties {
                        "code" "collector/store.py"
                    }
                }
                energy = component "Energy integrator" "5-minute energy from power frames, rolled up to local hours and days." "Python" {
                    properties {
                        "code" "collector/energy.py"
                    }
                }
                external = component "Benchmark fetcher" "PVGIS monthly yield per array, Open-Meteo hourly irradiance." "Python, urllib" {
                    properties {
                        "code" "collector/external.py"
                    }
                }
                dbmod = component "Database and migrations" "Opens SQLite in WAL mode, applies migrations at start." "Python, sqlite3, SQL" {
                    properties {
                        "code" "collector/db.py,migrations"
                    }
                }
                appconf = component "Installation settings" "Time zone, currency, language and other settings shared by all containers." "Python" {
                    properties {
                        "code" "collector/appconf.py,collector/tariffs.py"
                    }
                }
                secretsmod = component "Secrets" "Reads and writes the secrets file (owner-only); keeps only the SHA-256 of the Deye password." "Python" {
                    properties {
                        "code" "collector/secrets.py"
                    }
                }
                check = component "Consistency check" "Calculated energy against Deye's daily totals and counters." "Python" {
                    properties {
                        "code" "collector/check.py"
                    }
                }
                invoices = component "Invoice parser" "Electrohold household invoice PDFs to invoice rows." "Python, pdftotext (poppler)" {
                    properties {
                        "code" "collector/invoices.py"
                    }
                }
                demogen = component "Demo generator" "One made-up year of a 10 kWp system with a 10 kWh battery." "Python" {
                    properties {
                        "code" "collector/demo.py"
                    }
                }
            }

            guard = container "Guard" "Daily consistent backup of the database with rotation and pruning of old raw answers; alerts when data stops coming or the dashboard is down." "Python 3.12, standard library only" {
                guardloop = component "Guard loop" "Checks every 5 minutes, backup once a day after BACKUP_HOUR." "Python" {
                    properties {
                        "code" "collector/guard.py"
                    }
                }
                backup = component "Backup" "SQLite online backup into the backup folder, rotation." "Python, sqlite3" {
                    properties {
                        "code" "collector/backup.py"
                    }
                }
                portability = component "Data portability" "Export to a zip without secrets; import and restore replace the live data in place (a copy of the old data is kept) and mark a new data generation; deletes raw Deye answers older than RAW_KEEP_DAYS." "Python, sqlite3 backup API, zipfile" {
                    properties {
                        "code" "collector/portability.py"
                    }
                }
                notify = component "Notifier" "Sends alerts to the channels that are configured." "Python, urllib, smtplib" {
                    properties {
                        "code" "collector/notify.py"
                    }
                }
            }

            db = container "Database" "One file per installation: raw payloads, 5-minute frames, energy per 5 min / hour / day, settings, tariffs, costs, invoices, goals, alarms, benchmarks, analyses." "SQLite (WAL)" "Database"
            envfile = container "Environment file (.env)" "Optional settings for Docker and the desktop app: Deye access (DEYE_PASSWORD in plain text or DEYE_PASSWORD_SHA256), WRITE_PASSWORD, LLM CLI command, alert channels. Wins over the secrets file. Docker: the collector gets the whole file, web and guard only the variables listed in docker-compose.yml; the desktop app loads it for all three." "dotenv file" "File"
            secretsfile = container "Secrets file" "Deye App ID/Secret, e-mail, SHA-256 of the password, LLM key. Readable by the owner's user only; never in the database or the logs." "JSON file, mode 0600" "File"
            backups = container "Backup folder" "Daily copies of the database; can be a synced folder or a NAS share." "Folder" "File"
            shell = container "Desktop shell" "Mac/Windows app: runs the collector, the guard and the web app in one process, tray icon, start at login, free port 8088-8099, rotating log." "Python, PyInstaller, pystray" {
                properties {
                    "code" "desktop/app.py,desktop/launch.py,desktop/pvmon.spec"
                }
            }
        }

        # Context
        owner -> pvmon "Sets up, reads, enters prices, costs, goals"
        viewer -> pvmon "Reads the dashboard via the shared link"
        pvmon -> deye "Reads station and device data, alarms" "HTTPS, JSON, read-only"
        pvmon -> pvgis "Reads expected yield" "HTTPS"
        pvmon -> meteo "Reads irradiance and forecast" "HTTPS"
        pvmon -> github "Checks the latest version" "HTTPS"
        pvmon -> llm "Sends a numbers-only summary on request" "HTTPS or local process"
        pvmon -> alerts "Sends alerts" "HTTPS / SMTP"
        remote -> pvmon "Forwards requests from outside" "HTTPS"
        owner -> github "Downloads the app or image"

        # Containers
        owner -> pvmon.browser "Uses" "HTTPS / HTTP on the LAN"
        viewer -> remote "Opens the link" "HTTPS"
        remote -> pvmon.web "Forwards" "HTTP"
        pvmon.browser -> pvmon.web "Loads pages, calls the JSON API" "HTTP, JSON"
        pvmon.web -> pvmon.db "Reads all; writes manual data; replaces all data on import or restore" "sqlite3"
        pvmon.web -> pvmon.secretsfile "Writes Deye access and LLM key from setup" "file"
        pvmon.web -> deye "Tests the access entered in setup" "HTTPS"
        pvmon.web -> llm "Runs an analysis" "HTTPS / subprocess"
        pvmon.web -> github "Latest release" "HTTPS"
        pvmon.collector -> pvmon.secretsfile "Reads Deye access" "file"
        pvmon.collector -> deye "Polls and backfills" "HTTPS, read-only allowlist"
        pvmon.collector -> pvgis "Monthly yield per array" "HTTPS"
        pvmon.collector -> meteo "Hourly irradiance" "HTTPS"
        pvmon.collector -> pvmon.db "Writes measurements and energy" "sqlite3, upserts"
        pvmon.guard -> pvmon.db "Reads freshness, keeps its status, backs up" "sqlite3"
        pvmon.guard -> pvmon.secretsfile "Checks that Deye access exists" "file"
        pvmon.collector -> pvmon.envfile "Gets the whole file (env_file)" "environment variables"
        pvmon.web -> pvmon.envfile "Gets the variables listed in docker-compose.yml (desktop: whole file)" "environment variables"
        pvmon.guard -> pvmon.envfile "Gets the alert variables listed in docker-compose.yml (desktop: whole file)" "environment variables"
        pvmon.guard -> pvmon.backups "Writes daily copies" "file"
        pvmon.web -> pvmon.backups "Reads daily copies to restore one" "file, read-only in Docker"
        pvmon.guard -> pvmon.web "Checks /healthz" "HTTP"
        pvmon.guard -> alerts "Sends alerts" "HTTPS / SMTP"
        pvmon.shell -> pvmon.collector "Runs in a thread"
        pvmon.shell -> pvmon.guard "Runs in a thread"
        pvmon.shell -> pvmon.web "Runs Uvicorn in a thread"

        # Components: dashboard UI
        pvmon.browser.ui_pages -> pvmon.web.routes "Fetches /api/*" "JSON"
        pvmon.browser.ui_shell -> pvmon.browser.ui_i18n "Translates labels"

        # Components: web app
        pvmon.web.routes -> pvmon.web.writeguard "Checks every change"
        pvmon.web.routes -> pvmon.web.setup "Setup pages and API"
        pvmon.web.routes -> pvmon.web.admin "Settings API"
        pvmon.web.routes -> pvmon.web.kpi "KPIs for a period"
        pvmon.web.routes -> pvmon.web.goals "Goals and payback"
        pvmon.web.routes -> pvmon.web.billing "Billing cycles"
        pvmon.web.routes -> pvmon.web.health "Health"
        pvmon.web.routes -> pvmon.web.alarms "Alarms"
        pvmon.web.routes -> pvmon.web.analysis "Analysis"
        pvmon.web.routes -> pvmon.web.demo "Starts / stops demo"
        pvmon.web.routes -> pvmon.web.updates "Version line"
        pvmon.web.routes -> pvmon.web.transfer "Export, import, restore"
        pvmon.web.transfer -> pvmon.guard.portability "Export, import, restore (shared code)" "Python import"
        pvmon.web.admin -> pvmon.web.settingswriter "Writes records"
        pvmon.web.admin -> pvmon.collector.invoices "Parses invoice PDFs (shared code)" "Python import"
        pvmon.web.setup -> pvmon.web.settingswriter "Saves settings"
        pvmon.web.setup -> pvmon.collector.secretsmod "Saves access (shared code)" "Python import"
        pvmon.web.setup -> pvmon.collector.deyeclient "Tests access, lists stations and inverters (shared code)" "Python import"
        pvmon.web.setup -> pvmon.web.llmadapter "Tests the model"
        pvmon.web.kpi -> pvmon.web.datamodel "Day model"
        pvmon.web.goals -> pvmon.web.datamodel "Day model"
        pvmon.web.datamodel -> pvmon.web.bench "Benchmarks"
        pvmon.web.datamodel -> pvmon.web.health "Health inputs"
        pvmon.web.datamodel -> pvmon.collector.appconf "Settings, tariff zones (shared code)" "Python import"
        pvmon.web.analysis -> pvmon.web.kpi "KPIs"
        pvmon.web.analysis -> pvmon.web.goals "Payback"
        pvmon.web.analysis -> pvmon.web.health "Checks"
        pvmon.web.analysis -> pvmon.web.llmadapter "Prompt"
        pvmon.web.llmadapter -> pvmon.collector.secretsmod "Reads the key (shared code)" "Python import"
        pvmon.web.llmadapter -> llm "Calls" "HTTPS / subprocess"
        pvmon.web.demo -> pvmon.collector.demogen "Builds the example database (shared code)" "Python import"
        pvmon.web.routes -> pvmon.collector.dbmod "Opens the database, applies migrations (shared code)" "Python import"
        pvmon.web.routes -> pvmon.guard.guardloop "Reads the monitoring status (shared code)" "Python import"
        pvmon.web.analysis -> pvmon.web.settingswriter "Stores the analysis"
        pvmon.web.updates -> github "GET latest release" "HTTPS"
        pvmon.web.settingswriter -> pvmon.db "Manual data only" "sqlite3 + authorizer"
        pvmon.web.datamodel -> pvmon.db "Reads" "sqlite3"
        pvmon.web.billing -> pvmon.db "Reads cycles" "sqlite3"
        pvmon.web.alarms -> pvmon.db "Reads alerts" "sqlite3"
        pvmon.web.setup -> deye "Signs in once, lists stations" "HTTPS"

        # Components: collector
        pvmon.collector.loop -> pvmon.collector.deyeclient "Calls monitoring endpoints"
        pvmon.collector.loop -> pvmon.collector.store "Saves responses"
        pvmon.collector.loop -> pvmon.collector.energy "Integrates energy"
        pvmon.collector.loop -> pvmon.collector.external "Hourly benchmarks"
        pvmon.collector.loop -> pvmon.collector.secretsmod "Reads access"
        pvmon.collector.loop -> pvmon.collector.appconf "Time zone"
        pvmon.collector.loop -> pvmon.collector.dbmod "Opens the database"
        pvmon.collector.deyeclient -> deye "HTTPS, allowlist" "HTTPS"
        pvmon.collector.external -> pvgis "Monthly yield" "HTTPS"
        pvmon.collector.external -> meteo "Irradiance" "HTTPS"
        pvmon.collector.store -> pvmon.db "Upserts" "sqlite3"
        pvmon.collector.energy -> pvmon.db "Energy tables" "sqlite3"
        pvmon.collector.dbmod -> pvmon.db "Migrations" "sqlite3"
        pvmon.collector.secretsmod -> pvmon.secretsfile "Reads / writes" "file"
        pvmon.collector.check -> pvmon.db "Compares totals" "sqlite3"
        pvmon.collector.demogen -> pvmon.collector.energy "Rolls up demo energy"
        pvmon.collector.loop -> pvmon.collector.check "CLI: check"
        pvmon.collector.loop -> pvmon.collector.invoices "CLI: import-invoices"
        pvmon.collector.dbmod -> pvmon.guard.backup "Copy before a migration (shared code)" "Python import"

        # Components: guard
        pvmon.guard.guardloop -> pvmon.guard.backup "Daily"
        pvmon.guard.guardloop -> pvmon.guard.notify "On problems"
        pvmon.guard.guardloop -> pvmon.web "GET /healthz" "HTTP"
        pvmon.guard.guardloop -> pvmon.collector.secretsmod "Deye access present? (shared code)" "Python import"
        pvmon.guard.guardloop -> pvmon.db "Freshness, status" "sqlite3"
        pvmon.guard.backup -> pvmon.db "Online backup" "sqlite3"
        pvmon.guard.backup -> pvmon.backups "Writes copies" "file"
        pvmon.guard.guardloop -> pvmon.guard.portability "Prunes old raw answers after the backup"
        pvmon.guard.portability -> pvmon.db "Copies out; replaces the data in place" "sqlite3 VACUUM INTO, backup API"
        pvmon.guard.portability -> pvmon.backups "Reads a daily copy to restore" "file"
        pvmon.guard.portability -> pvmon.collector.dbmod "Migrates imported older data (shared code)" "Python import"
        pvmon.collector.loop -> pvmon.guard.portability "Data generation: starts again after an import (shared code)" "Python import"
        pvmon.guard.notify -> alerts "Sends" "HTTPS / SMTP"

        # Deployment
        desktopEnv = deploymentEnvironment "Desktop" {
            deploymentNode "Owner's computer" "" "macOS 12+ or Windows 10/11" {
                deploymentNode "PV Monitor app" "" "PyInstaller bundle, one process" {
                    containerInstance pvmon.shell
                    containerInstance pvmon.collector
                    containerInstance pvmon.guard
                    containerInstance pvmon.web
                }
                deploymentNode "Data folder" "" "~/Library/Application Support/PV Monitor or %APPDATA%\\PV Monitor" {
                    containerInstance pvmon.db
                    containerInstance pvmon.secretsfile
                    containerInstance pvmon.backups
                    containerInstance pvmon.envfile
                }
                deploymentNode "Web browser" "" "Any modern browser, 127.0.0.1 only by default" {
                    containerInstance pvmon.browser
                }
            }
        }

        dockerEnv = deploymentEnvironment "Docker" {
            deploymentNode "Always-on host" "" "Linux / NAS / Raspberry Pi 4-5 / Mac, Docker Compose v2" {
                deploymentNode "collector" "" "Docker container, built locally (pvmon) or PV_IMAGE=ghcr.io/pokokich/pvmon" {
                    containerInstance pvmon.collector
                }
                deploymentNode "web" "" "Docker container, port WEB_PORT (8088)" {
                    containerInstance pvmon.web
                }
                deploymentNode "guard" "" "Docker container" {
                    containerInstance pvmon.guard
                }
                deploymentNode "./data volume" "" "Bind mount" {
                    containerInstance pvmon.db
                    containerInstance pvmon.secretsfile
                }
                deploymentNode "Compose folder" "" "Host folder with docker-compose.yml" {
                    containerInstance pvmon.envfile
                }
                deploymentNode "BACKUP_DIR" "" "Bind mount, synced folder or NAS share" {
                    containerInstance pvmon.backups
                }
                deploymentNode "funnel or tunnel" "" "Optional container (COMPOSE_PROFILES)" {
                    softwareSystemInstance remote
                }
            }
            deploymentNode "Phone or laptop" "" "Browser on the LAN or via the remote link" {
                containerInstance pvmon.browser
            }
        }
    }

    views {
        systemContext pvmon "Context" "Level 1: who uses PV Monitor and what it talks to." {
            include *
            autoLayout lr
        }
        container pvmon "Containers" "Level 2: the running parts and where the data lives." {
            include *
            autoLayout lr
        }
        component pvmon.web "WebComponents" "Level 3: the dashboard web app." {
            include *
            include pvmon.browser.ui_pages pvmon.guard.portability pvmon.collector.invoices pvmon.collector.secretsmod pvmon.collector.deyeclient pvmon.collector.appconf pvmon.collector.demogen pvmon.collector.dbmod pvmon.guard.guardloop
            autoLayout lr
        }
        component pvmon.collector "CollectorComponents" "Level 3: the collector." {
            include *
            include pvmon.guard.backup pvmon.guard.portability
            autoLayout lr
        }
        component pvmon.guard "GuardComponents" "Level 3: the guard." {
            include *
            include pvmon.collector.secretsmod pvmon.collector.dbmod
            autoLayout lr
        }
        component pvmon.browser "UIComponents" "Level 3: the dashboard UI in the browser." {
            include *
            include pvmon.web.routes
            autoLayout lr
        }
        deployment pvmon "Desktop" "DesktopDeployment" "Option A: desktop app, everything in one process on the owner's computer." {
            include *
            autoLayout lr
        }
        deployment pvmon "Docker" "DockerDeployment" "Option B: Docker Compose on an always-on host." {
            include *
            autoLayout lr
        }

        styles {
            element "Person" {
                shape person
                background #0b5394
                color #ffffff
            }
            element "Software System" {
                background #1168bd
                color #ffffff
            }
            element "External" {
                background #999999
                color #ffffff
            }
            element "Optional" {
                border dashed
            }
            element "Container" {
                background #438dd5
                color #ffffff
            }
            element "Component" {
                background #85bbf0
                color #000000
            }
            element "Database" {
                shape cylinder
            }
            element "File" {
                shape folder
            }
            element "Browser" {
                shape webbrowser
            }
        }
    }
}
