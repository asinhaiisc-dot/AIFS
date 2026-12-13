#!/bin/sh
# All calibration runs, one after another (each uses 4 processes).  Logs: logs/*.log, results: results/*.json
cd "$(dirname "$0")"; mkdir -p logs results
go() { # prec ne meshname vstar delta kscan nscat [seed]
  tag="p$1_ne$2_$3"
  python3 -I floor_scan.py $1 $2 $4 $5 results/$tag.json $6 $7 $8 > logs/$tag.log 2>&1
  tail -1 logs/$tag.log
}
# mesh M1: yesterday's mesh (centre 6.9382, floor 0.002)
for ne in 25 50 100; do for P in 32 64 80; do go $P $ne M1 6.9382 0.002 32 33; done; done
go 128 25 M1 6.9382 0.002 16 33 results/p80_ne25_M1.json
# mesh M2: finer floor around a better centre (centre 6.9380, floor 2e-5)
for P in 32 64 80; do go $P 100 M2 6.9380 0.00002 32 33; done
for P in 32 64 80; do go $P 200 M1 6.9382 0.002 32 33; done
go 128 50 M1 6.9382 0.002 8 17 results/p80_ne50_M1.json
echo ALL-DONE
