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
| Backup | daily copy by the guard; a copy before each migration | no restore in the app; moving is a manual copy of the data folder, with no guided export / import; no limit on the raw-payload archive, which grows for years |
| Compatibility | tested on one inverter (3-phase hybrid, 2 MPPT) | history points hard-coded for PV1/PV2 and L1-L3; station = first one of the account unless `DEYE_STATION_ID`; one inverter only |
| Security | read-only allowlist with test; the secrets file keeps only the SHA-256 of the Deye password; same-origin writes | `WRITE_PASSWORD` optional even when the dashboard listens on the network; `.env` may still hold `DEYE_PASSWORD` in plain text (README and `.env.example` offer it); no dependency or code scanning; no SECURITY.md |
| Support | README, AGENT_SETUP.md, llms.txt | no diagnostics a user can send, no issue templates, no troubleshooting page, no CHANGELOG |
| Quality | 85 unit tests, CI on every push, C4 model checked against the code | no browser test of the pages; no test for missing translation keys across all pages |
| Licensing | AGPL-3.0, ECharts bundled | no third-party notices in the app bundle |
| Architecture | C4 model + ADRs (docs/architecture) | keep current (CI) |
| Invoices in the desktop app | PDF import works in Docker | the desktop bundle has no `pdftotext`, so PDF upload fails there |
| Privacy | location rounded for the LLM | exact coordinates go to PVGIS and Open-Meteo (needed for the yield model); not documented |

## Milestones

Each milestone is one release; the maintainer merges and clicks *Publish*. Estimates are Claude's working time
plus the maintainer's review (medium confidence).

### 0.4.0 · Safe to keep (data you never lose)

1. **Upgrade test**: a fixture installation (database + secrets file + a `.env`, stored as `env` because git ignores `.env`) for every release that
   changed the schema or the secrets format (today 0.1.5 and 0.2.2; 0.3.0 has the schema and secrets format of 0.2.2, so the 0.2.2 fixture covers it; each such release adds one), built with demo data, is opened by the current code in CI; KPIs before and
   after match, and an 0.1.x secrets file with a plain password becomes the hash.
2. **Export / import**: *Settings → Data → Export* writes one `.zip` (database + settings, **without** secrets);
   *Import* on a new computer restores it. Round-trip test.
3. **Restore from a backup** in the same place (pick a daily copy).
4. **Raw-payload retention**: keep the raw Deye answers for a set time (default 1 year), with the database size and the raw
   archive in *Settings → Data* (next to export and import).
5. **Packaged-app smoke test** in the release workflow: start the built app / image, `GET /healthz`, start demo,
   every page answers 200, on macOS, Windows and Docker.

Exit: installations from 0.1.5 and 0.2.2 (and so 0.3.0) survive the upgrade in CI; export on one machine + import on another shows the same numbers.

### 0.5.0 · Works on other Deye systems

1. **Station and inverter choice** in setup step 2 when the account has several (today: the first one).
2. **Data points discovered, not hard-coded**: PV inputs 1-4 (or more), single-phase and three-phase, missing points
   shown as "not provided by your inverter" instead of zeros.
3. **Compatibility report** (which points the inverter gives) on the *Data quality* page (the 0.6 diagnostics will include it); a "Tested models" table in the README
   filled from user reports.
4. **Invoices without a parser**: CSV import (period, kWh day/night, amount) next to the manual form; the desktop app
   says clearly that PDF import needs Docker (or bundles a PDF reader if that is small and free).

Exit: the demo generator can produce a single-phase 1-MPPT system and a 3-phase 4-MPPT system and all pages work for both.

### 0.6.0 · Safe to share (security and support)

1. **Fail closed on the network**: when the dashboard listens beyond this computer (`PVMON_HOST=0.0.0.0`, Docker,
   Funnel/Tunnel), changes need `WRITE_PASSWORD`; setup asks for it. Reading stays open by design (non-goal: accounts
   or a read password); the docs say so.
2. **No plain password anywhere**: `.env.example` and the README offer only `DEYE_PASSWORD_SHA256`; a plain
   `DEYE_PASSWORD` still works but the app warns and shows the line to replace it with.
3. **GitHub security features, all free for public repos**: Dependabot (pip, GitHub Actions, Docker), CodeQL,
   private vulnerability reporting, `SECURITY.md`.
4. **Diagnostics**: *System → Copy diagnostics* (version, OS, data freshness, last errors, compatibility report;
   no credentials, no location, no invoices) + GitHub issue templates (bug, compatibility report, question);
   Discussions turned on for questions.
5. **Third-party notices** in the app bundle and the image.

Exit: a test proves diagnostics contain no value from the secrets file; CodeQL has no open high alert.

### 0.9.0 · Release candidate

1. **Browser tests in CI** (Playwright, demo mode): every page in BG, EN and DE, no console error, no missing key.
2. **Docs**: user guide with screenshots (install, first run, update, backup / restore, move to a new computer),
   troubleshooting page, a privacy page (what goes to Deye, PVGIS, Open-Meteo, GitHub and the owner's LLM), `CHANGELOG.md` from 0.1.0, `CONTRIBUTING.md` with the C4 rules.
3. **Feature freeze**: only fixes until 1.0.0.
4. **Dogfooding**: the maintainer runs 0.9.x for 14 days on his own computer next to his personal dashboard.

### 1.0.0

Published when every release criterion below is met. Version number and semver promise in the README.

## Release criteria for 1.0.0

| # | Criterion | Checked by |
|---|---|---|
| 1 | Fresh install works on macOS arm64, macOS x64, Windows x64, Docker amd64 + arm64 | release workflow smoke test (enough on its own, decided 2026-12-11) |
| 2 | Upgrade from every released schema (0.1.x onwards) keeps all data, settings and the same KPIs | CI upgrade test, one fixture per release that changed the schema or secrets format |
| 3 | Export → import on another computer gives the same KPIs; restore from a daily copy works | CI round-trip test |
| 4 | Read-only towards Deye; no password, key or token in the database, logs, export or diagnostics; no plain Deye password in shipped examples | CI tests |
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
