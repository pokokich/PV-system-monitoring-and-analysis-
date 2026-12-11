# Road to PV Monitor 1.0.0

Status: **accepted by the maintainer on 2026-12-11.** Work starts with 0.4.0.
Architecture: [`architecture/`](architecture/README.md) (C4). Constraints that hold for every step:
local-first, no hosting of anyone's data, 0 € running cost, read-only towards Deye, no stored passwords,
AGPL-3.0, no sales or user targets, about one hour of maintainer time per evening.

## What 1.0.0 means

**1.0.0 = a stranger with a Deye system can install PV Monitor, keep it running for years and move it to a
new computer, without asking the maintainer.** From 1.0.0 on the project follows semantic versioning:
the database, `.env` variables, the secrets file and the export format change only with an automatic
migration; anything that breaks that is 2.0.0.

1.0.0 is **not** about more pages. The dashboard already covers production, battery, grid, economics,
billing, goals, health, alarms, analysis, setup and demo in three languages. What is missing is the
safety net around it.

## Where 0.3.0 stands

| Area | 0.3.0 | Gap to 1.0.0 |
|---|---|---|
| Features | 11 pages, 7-step setup, demo, alarms, billing forecast, BG/EN/DE | none required |
| Install | macOS arm64 + x64 zip, Windows zip, Docker image amd64 + arm64 | packaged apps are built but never started in CI |
| Upgrade | migrations at start; update line in the menu | no test that a database from an older release opens and keeps its numbers |
| Backup | daily copy by the guard | no restore, no export / import to move to a new computer |
| Compatibility | tested on one inverter (3-phase hybrid, 2 MPPT) | history points hard-coded for PV1/PV2 and L1-L3; station = first one of the account unless `DEYE_STATION_ID`; one inverter only |
| Security | read-only allowlist with test; password kept only as SHA-256; same-origin writes | `WRITE_PASSWORD` optional even when the dashboard listens on the network; no dependency or code scanning; no SECURITY.md |
| Support | README, AGENT_SETUP.md, llms.txt | no diagnostics a user can send, no issue templates, no troubleshooting page, no CHANGELOG |
| Quality | 81 unit tests, CI on every push | no browser test of the pages; no test for missing translation keys across all pages |
| Licensing | AGPL-3.0, ECharts bundled | no third-party notices in the app bundle |
| Architecture | code only | C4 model + ADRs (this pull request) |

## Milestones

Each milestone is one release; the maintainer merges and clicks *Publish*. Estimates are Claude's working time
plus the maintainer's review (medium confidence).

### 0.4.0 · Safe to keep (data you never lose)

1. **Upgrade test**: fixture databases from 0.1.5, 0.2.2 and 0.3.0 (demo data) are opened by the current code in CI;
   KPIs before and after match.
2. **Export / import**: *Settings → Data → Export* writes one `.zip` (database + settings, **without** secrets);
   *Import* on a new computer restores it. Round-trip test.
3. **Restore from a backup** in the same place (pick a daily copy).
4. **Packaged-app smoke test** in the release workflow: start the built app / image, `GET /healthz`, start demo,
   every page answers 200, on macOS, Windows and Docker.

Exit: a 0.3.0 database survives the upgrade in CI; export on one machine + import on another shows the same numbers.

### 0.5.0 · Works on other Deye systems

1. **Station and inverter choice** in setup step 2 when the account has several (today: the first one).
2. **Data points discovered, not hard-coded**: PV inputs 1-4 (or more), single-phase and three-phase, missing points
   shown as "not provided by your inverter" instead of zeros.
3. **Compatibility report** (which points the inverter gives) in the diagnostics; a "Tested models" table in the README
   filled from user reports.
4. **Invoices without a parser**: CSV import (period, kWh day/night, amount) next to the manual form.

Exit: the demo generator can produce a single-phase 1-MPPT system and a 3-phase 4-MPPT system and all pages work for both.

### 0.6.0 · Safe to share (security and support)

1. **Fail closed on the network**: when the dashboard listens beyond this computer (`PVMON_HOST=0.0.0.0`, Docker,
   Funnel/Tunnel), changes need `WRITE_PASSWORD`; setup asks for it.
2. **GitHub security features, all free for public repos**: Dependabot (pip, GitHub Actions, Docker), CodeQL,
   private vulnerability reporting, `SECURITY.md`.
3. **Diagnostics**: *System → Copy diagnostics* (version, OS, data freshness, last errors, compatibility report;
   no credentials, no location, no invoices) + GitHub issue templates (bug, compatibility report, question);
   Discussions turned on for questions.
4. **Third-party notices** in the app bundle and the image.

Exit: a test proves diagnostics contain no value from the secrets file; CodeQL has no open high alert.

### 0.9.0 · Release candidate

1. **Browser tests in CI** (Playwright, demo mode): every page in BG, EN and DE, no console error, no missing key.
2. **Docs**: user guide with screenshots (install, first run, update, backup / restore, move to a new computer),
   troubleshooting page, `CHANGELOG.md` from 0.1.0, `CONTRIBUTING.md` with the C4 rules.
3. **Feature freeze**: only fixes until 1.0.0.
4. **Dogfooding**: the maintainer runs 0.9.x for 14 days on his own computer next to his personal dashboard.

### 1.0.0

Published when every release criterion below is met. Version number and semver promise in the README.

## Release criteria for 1.0.0

| # | Criterion | Checked by |
|---|---|---|
| 1 | Fresh install works on macOS arm64, macOS x64, Windows x64, Docker amd64 + arm64 | release workflow smoke test (enough on its own, decided 2026-12-11) |
| 2 | Upgrade from every release since 0.1.5 keeps all data and the same KPIs | CI upgrade test |
| 3 | Export → import on another computer gives the same KPIs; restore from a daily copy works | CI round-trip test |
| 4 | Read-only towards Deye; no password, key or token in the database, logs, export or diagnostics | CI tests |
| 5 | All pages work in BG, EN and DE with no missing key and no console error | CI browser test |
| 6 | Works with at least 2 inverter shapes (single- and three-phase) and 1-4 PV inputs | demo-based tests |
| 7 | No open bug labelled `blocker`; CodeQL and Dependabot without open high alerts | GitHub |
| 8 | Docs complete: install, update, backup / restore, move, troubleshooting, architecture current | review + CI `architecture` job |
| 9 | 14 days of 0.9.x on the maintainer's computer without a blocker | maintainer |

## Not in 1.0.0 (later, only if people ask)

Home Assistant add-on · live grid and outage detection through the local logger · several stations in one
installation · invoice PDFs read by the owner's LLM · other inverter brands · signed apps (Apple 99 $/year) ·
automatic in-place updates · phone app · the chat agent of the personal dashboard · GitHub Pages site.

## Decisions (2026-12-11)

1. The definition of 1.0.0 and the "not in 1.0.0" list are accepted, including one station per installation.
2. The automated smoke test of the packaged apps on GitHub's runners is enough; no manual test on a real Windows PC
   is required for 1.0.0.
