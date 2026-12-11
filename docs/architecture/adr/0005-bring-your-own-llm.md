# 5. The Analysis page uses the owner's own language model

Date: 2026-12-11

## Status

Accepted (decided 2026-10-21)

## Context

An AI-written analysis is useful but costs money per use and sends data out of the house.

## Decision

The owner chooses the model: Anthropic, any OpenAI-compatible API, a local model (Ollama, LM Studio)
or a command such as `claude -p`. Without one the page stays empty and nothing else depends on AI.
Only a numbers summary is sent: no credentials, no invoice numbers, location rounded to about 10 km.
A CLI command can only be set in `.env`, never from the web page.

## Consequences

- Zero cost for the maintainer; the owner controls privacy and cost.
- Results depend on the model; each finding carries the numbers behind it so it can be checked.
