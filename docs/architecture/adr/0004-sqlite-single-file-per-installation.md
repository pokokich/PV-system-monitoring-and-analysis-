# 4. One SQLite file per installation

Date: 2026-12-11

## Status

Accepted

## Context

The data is small (under 1 GB per year), written by one collector and read by one dashboard, on
computers without a database server.

## Decision

All data lives in one SQLite file in WAL mode. Migrations in `migrations/` run at start (`collector/db.py`).
The web app writes only manual data, enforced by an SQLite authorizer (`web/settings.py`). Credentials are
not in the database but in a separate owner-only secrets file, where only the SHA-256 of the Deye password is kept.
An optional `.env` can override them; it is the owner's file and may hold plain values (see the roadmap, 0.6.0).

## Consequences

- Backup is a file copy (SQLite online backup API), and a copy is made before each migration. Moving to another
  computer works today by copying the data folder by hand; a guided export / import is planned for 0.4.0.
- From 1.0.0 on, every schema change needs a forward migration and an upgrade test from each released schema.
