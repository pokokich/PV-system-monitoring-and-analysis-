# 6. The public product is developed and tested separately from the maintainer's personal dashboard

Date: 2026-12-11

## Status

Accepted (decided 2026-12-08)

## Context

PV Monitor started as a copy of the maintainer's personal dashboard, which keeps growing with features
for one specific house.

## Decision

The two code bases stay separate. A feature moves to PV Monitor only in a general form, with its own
tests, and only through a pull request in this repository.

## Consequences

- PV Monitor carries no personal data or one-house assumptions.
- Porting a feature is manual work.
