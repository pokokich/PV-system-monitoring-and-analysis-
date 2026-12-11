# 3. Read-only towards Deye

Date: 2026-12-11

## Status

Accepted (rule since 2026-10-20)

## Context

The Deye Open API also exposes control endpoints that change inverter and battery settings. A monitoring
tool that could change them would be a safety risk and would need trust it cannot earn.

## Decision

The Deye client allows only monitoring endpoints and the read-only config reads (`/config/battery`,
`/config/system`, `/config/tou`). `/order/*`, `/strategy/*`, `/device/register` and
`/config/update` are refused in code before any network request (`collector/deye_client.py`), with a
test. Owners are told to grant their Deye application monitoring permissions only. The Deye MCP server
and Deye "AI skills" are not used.

## Consequences

- PV Monitor can never change a setting; this is stated on the first page of the README.
- Features that would need control (e.g. charge scheduling) are out of scope.
