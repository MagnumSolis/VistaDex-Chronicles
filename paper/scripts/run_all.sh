#!/usr/bin/env bash
# Regenerate every number, table and figure of the paper from a Research Console export, then build both PDFs.
#   paper/scripts/run_all.sh <dir outside the repo>
# <dir>/data/ must hold events.json, comparisons.json, traces.json (GET /export?table=…&full=1&format=json)
# and snapshot.txt (the export time, ISO 8601). Participant data stays in <dir>; only aggregates are written
# to paper/generated/ and paper/figures/.  Figure 1 needs <dir>/shots/full-1024.png (scripts/capture_fig1.cjs).
set -euo pipefail
D="$(cd "$1" && pwd)"; P="$(cd "$(dirname "$0")/.." && pwd)"
mkdir -p "$D/analysis"
node "$P/../analysis/study_analysis.mjs" "$D/data/events.json" --out "$D/analysis" > "$D/analysis/stdout.md"
python3 "$P/scripts/deep_analysis.py" "$D" > "$D/analysis/deep.txt"
python3 "$P/scripts/stats.py" "$D"
node "$P/scripts/materials.mjs"
for w in 5.95 7.0; do python3 "$P/scripts/make_figures.py" "$D" --width "$w"; done
if [ -f "$D/shots/full-1024.png" ]; then python3 "$P/scripts/make_fig1.py" "$D/shots"; fi
"$P/build.sh" both
