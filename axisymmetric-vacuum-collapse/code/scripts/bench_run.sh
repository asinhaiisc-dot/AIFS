#!/bin/bash
# usage: bench_run.sh <variant> <threads> <nsteps> [convergence_factor]
# Runs the nrpy-generated BSSN code for a fixed number of RK4 steps with diagnostics off, prints wall time and max RSS.
S=/tmp/claude-0/-workspace/8da1cf70-0e38-52cb-bc5e-0ec3784acb72/scratchpad/sizing
V=$1; T=$2; N=$3; CF=${4:-1.0}
D=$S/bench/gen/project/$V
W=$S/bench/runs/${V}_t${T}_n${N}_cf${CF}; mkdir -p $W; cd $W
# dt at this resolution: probe
sed -e 's/^t_final.*/t_final = 1e-12/' -e 's/^diagnostics_output_every.*/diagnostics_output_every = 1e9/' -e "s/^convergence_factor.*/convergence_factor = $CF/" $D/$V.par > probe.par
INVDT=$(OMP_NUM_THREADS=$T $D/$V probe.par 2>&1 | tr '\r' '\n' | grep -o 'dt=1/[0-9.]*' | tail -1 | cut -d/ -f2)
TF=$(python3 -c "print(($N-0.5)/$INVDT)")
sed -e "s/^t_final.*/t_final = $TF/" -e 's/^diagnostics_output_every.*/diagnostics_output_every = 1e9/' -e "s/^convergence_factor.*/convergence_factor = $CF/" $D/$V.par > run.par
R=$(OMP_NUM_THREADS=$T OMP_PROC_BIND=true python3 $S/scripts/timeit.py $D/$V run.par)
LAST=$(cat out.txt err.txt | tr '\r' '\n' | grep -o 'It: [0-9]*' | tail -1)
echo "variant=$V threads=$T nsteps_req=$N cf=$CF invdt=$INVDT last_progress='$LAST' $R load1=$(cut -d' ' -f1 /proc/loadavg)"
