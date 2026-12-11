#!/bin/sh
# Optional: rerun the whole numerical study and regenerate data/*.csv (build.sh does not need this).
# Needs a C compiler and python3 with numpy and scipy; uses four cores; run-dependent, roughly half an hour.
# The last digits of the thresholds depend on compiler and CPU (-march=native); the fitted numbers should not.
set -eu
cd "$(dirname "$0")"
PYTHON="${PYTHON:-python3}"
OUT="${1:-../runs}"
gcc -O3 -march=native -o collapse collapse.c -lm
for ne in 100 200 400; do "$PYTHON" campaign.py "$OUT" ne$ne $ne; done            # first family, three resolutions
"$PYTHON" campaign.py "$OUT" ne200cfl025 200 0.25                                 # half the time step
for ne in 100 200 400; do "$PYTHON" campaign.py "$OUT" B_ne$ne $ne 0.5 0.125 B; done   # second family
"$PYTHON" reduce.py "$OUT" ../data ne400
"$PYTHON" checks.py "$OUT" ../data ne100=resolution ne200=resolution ne400=main "ne200cfl025=time step" \
    "B_ne100=second family (resolution)" "B_ne200=second family (resolution)" "B_ne400=second family"
