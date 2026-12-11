# 1. Record the architecture with the C4 model and ADRs

Date: 2026-12-11

## Status

Accepted

## Context

PV Monitor is maintained by one person with about an hour a day, with an AI assistant doing most of the
coding. Without a shared, current picture of the system, every change starts by re-reading the code, and
the picture in people's heads drifts from the code.

## Decision

The architecture is described with the C4 model (Context, Containers, Components, Code where useful)
in `docs/architecture/workspace.dsl` (Structurizr DSL). It is the single source; the Mermaid diagrams in
`docs/architecture/diagrams/` are generated from it. Decisions that shape the architecture are recorded
as ADRs in this folder.

A pull request that adds, removes or rewires a container, a component or an external system changes
`workspace.dsl` and regenerates the diagrams in the same pull request. `tests/test_architecture.py`
fails when a component points at code that does not exist, or when a Python module of `collector/`,
`web/` or `desktop/` is not part of any component.

## Consequences

- The diagrams stay true to the code, checked on every push.
- New contributors (people or AI agents) get the system in four pictures.
- Small extra work per structural change; none for changes inside a component.
