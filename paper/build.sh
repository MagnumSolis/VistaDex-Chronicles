#!/usr/bin/env bash
# Build the paper.  ./build.sh [submission|preview|both]   (default: both)
#   submission -> main-submission.pdf  acmart manuscript,review,anonymous (CHI Posters: <= 4 pages before references)
#   preview    -> main-preview.pdf     acmart sigconf, two columns (publication look; course final report)
# To refresh the numbers and figures first: scripts/run_all.sh <data dir outside the repo>
set -euo pipefail
cd "$(dirname "$0")"
build() {
  latexmk -pdf -interaction=nonstopmode -halt-on-error -jobname="main-$1" \
    -usepretex="\\def\\buildmode{$1}" main.tex
}
case "${1:-both}" in
  submission|preview) build "$1" ;;
  both) build submission; build preview ;;
  *) echo "usage: $0 [submission|preview|both]"; exit 2 ;;
esac
