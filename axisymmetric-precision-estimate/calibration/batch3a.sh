#!/bin/sh
# 128-bit runs again, after the fix of the amplitude strings (see exact_decimal in floor_scan.py)
cd "$(dirname "$0")"
python3 -I floor_scan.py 128 25 6.9382 0.002 results/p128_ne25_M1.json 16 33 results/p80_ne25_M1.json > logs/p128_ne25_M1.log 2>&1; tail -1 logs/p128_ne25_M1.log
python3 -I scatter_fixed.py results/p128_ne25_M1.json -40 33 >> results_scatter128.jsonl 2>> logs/scatter_fixed.err; echo "scatter p128_ne25 done"
echo BATCH3A-DONE
