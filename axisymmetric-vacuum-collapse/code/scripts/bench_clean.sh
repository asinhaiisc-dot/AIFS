#!/bin/bash
# Clean repeat of the key throughput measurements: nothing else of ours running. 3 repeats of each.
S=/tmp/claude-0/-workspace/8da1cf70-0e38-52cb-bc5e-0ec3784acb72/scratchpad/sizing
echo "# $(date -u) uptime: $(uptime)"
echo "# top CPU users at start:"; ps aux --sort=-%cpu | head -4 | cut -c1-120 | sed 's/^/# /'
for rep in 1 2 3; do
  for V in b8f b4f; do for T in 4 1; do for N in 40 200; do $S/scripts/bench_run.sh $V $T $N 1.0; done; done; done
done
# cylindrical (rho,z) layout, 256 x 2 x 512, 4th order, zero shift
for rep in 1 2; do for T in 4 1; do for N in 40 200; do $S/scripts/bench_run.sh c4f $T $N 1.0; done; done; done
# memory at 2x resolution (768 x 192 x 2), short
$S/scripts/bench_run.sh b8f 4 10 2.0
$S/scripts/bench_run.sh b8f 4 30 2.0
echo "# $(date -u) uptime: $(uptime)"
