#!/bin/sh
# second batch of the scalar-field calibration: 128-bit bracket on the 405-ray mesh (again, for its JSON),
# then the fixed-distance scatter test (eps0 = 2^-40 = 9.1e-13) for the 64-, 80- and 128-bit builds
cd "$(dirname "$0")"
python3 -I floor_scan.py 128 25 6.9382 0.002 results/p128_ne25_M1.json 16 0 results/p80_ne25_M1.json > logs/p128_ne25_M1.log 2>&1; tail -1 logs/p128_ne25_M1.log
: > results_scatter.jsonl
for t in p64_ne25_M1 p80_ne25_M1 p128_ne25_M1 p64_ne50_M1 p80_ne50_M1 p128_ne50_M1 p64_ne100_M1 p80_ne100_M1 p64_ne100_M2 p80_ne100_M2; do
  if [ -f results/$t.json ]; then python3 -I scatter_fixed.py results/$t.json -40 33 >> results_scatter.jsonl 2>> logs/scatter_fixed.err; echo "scatter $t done"; fi
done
echo BATCH2-DONE
