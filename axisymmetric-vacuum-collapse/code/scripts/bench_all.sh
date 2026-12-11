#!/bin/bash
S=/tmp/claude-0/-workspace/8da1cf70-0e38-52cb-bc5e-0ec3784acb72/scratchpad/sizing
echo "# $(date -u) uptime: $(uptime)"
for V in b8f b4f b8g b4g; do for T in 1 4 2; do for N in 40 200; do $S/scripts/bench_run.sh $V $T $N 1.0; done; done; done
# memory / cache scaling at 2x resolution in r and theta (768 x 192 x 2)
for V in b8f; do for T in 4 1; do for N in 10 40; do $S/scripts/bench_run.sh $V $T $N 2.0; done; done; done
echo "# $(date -u) uptime: $(uptime)"
