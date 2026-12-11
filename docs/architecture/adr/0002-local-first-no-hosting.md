# 2. Local-first: every owner runs PV Monitor on their own computer

Date: 2026-12-11

## Status

Accepted (decided 2026-10-21, confirmed 2026-12-08)

## Context

Owners need their history kept for years, while Deye keeps 5-minute data for about 90 days. A hosted
service would mean holding other people's Deye access and energy data, GDPR duties, uptime and cost.

## Decision

PV Monitor runs where the owner's data lives: a desktop app (macOS, Windows) or Docker Compose on an
always-on host. Nobody hosts data for anyone else. One installation serves one Deye station.
Remote viewing is optional and goes through the owner's own Tailscale Funnel or Cloudflare Tunnel.

## Consequences

- Zero running cost for the maintainer; no personal data of users ever reaches the maintainer.
- Installation, updates and backups are the owner's job, so they must be simple and documented.
- No accounts, no telemetry.
