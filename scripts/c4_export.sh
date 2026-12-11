#!/usr/bin/env bash
# Regenerate docs/architecture/diagrams/ from docs/architecture/workspace.dsl (the C4 model).
#
#   scripts/c4_export.sh              # uses `structurizr` / `structurizr.sh` on PATH, or STRUCTURIZR_CLI
#   STRUCTURIZR_CLI=~/structurizr-cli/structurizr.sh scripts/c4_export.sh
#
# Needs Java 17+ and the Structurizr CLI (https://github.com/structurizr/cli/releases, free).
# CI runs the same script and fails when the committed diagrams differ from the model.
set -euo pipefail
cd "$(dirname "$0")/.."
CLI="${STRUCTURIZR_CLI:-$(command -v structurizr.sh || command -v structurizr || true)}"
[ -n "$CLI" ] || { echo "Structurizr CLI not found: set STRUCTURIZR_CLI" >&2; exit 2; }
DSL=docs/architecture/workspace.dsl
OUT=docs/architecture/diagrams
"$CLI" validate -workspace "$DSL"
rm -rf "$OUT" && mkdir -p "$OUT"
"$CLI" export -workspace "$DSL" -format mermaid -output "$OUT"
for f in "$OUT"/structurizr-*.mmd; do mv "$f" "$OUT/${f##*/structurizr-}"; done
python3 scripts/c4_markdown.py
