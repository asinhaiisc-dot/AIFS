#!/bin/sh
cd "$(dirname "$0")"
python3 -I floor_scan.py 128 50 6.9382 0.002 results/p128_ne50_M1.json 8 17 results/p80_ne50_M1.json > logs/p128_ne50_M1.log 2>&1; tail -1 logs/p128_ne50_M1.log
python3 -I scatter_fixed.py results/p128_ne50_M1.json -40 17 >> results_scatter128.jsonl 2>> logs/scatter_fixed.err; echo "scatter p128_ne50 done"
echo BATCH3B-DONE
