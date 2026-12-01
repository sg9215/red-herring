#!/usr/bin/env bash
# Regenerate the committed example artifacts straight from the engine.
#
#   bash examples/make-examples.sh && git diff --exit-code -- examples/
#
# If the engine and the scenario are unchanged, the regenerated artifacts
# are byte-identical to the committed ones and git reports no diff.
set -euo pipefail
cd "$(dirname "$0")/.."

SCENARIO=examples/cinema-midnight/scenario.json
KIT=examples/cinema-midnight/kit
OUT=examples/cinema-midnight/check-output.txt

# 1. The committed solvability report is real engine output.
python3 redherring.py check "$SCENARIO" --explain > "$OUT"

# 2. Re-render the committed 8-player kit from scratch.
rm -rf "$KIT"
python3 redherring.py render "$SCENARIO" --out "$KIT" --players 8

# 3. Every other legal roster size must render clean too (not committed).
SCRATCH=$(mktemp -d)
trap 'rm -rf "$SCRATCH"' EXIT
for n in 6 7; do
    python3 redherring.py render "$SCENARIO" \
        --out "$SCRATCH/kit-$n" --players "$n"
done

echo "examples regenerated; with an unchanged engine, git shows no diff."
