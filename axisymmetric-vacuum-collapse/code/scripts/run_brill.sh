#!/bin/bash
# usage: run_brill.sh <A> <M_scale> <ah_search_radius> <conv_factor> <t_final> <eta> [tag]
S=/tmp/claude-0/-workspace/8da1cf70-0e38-52cb-bc5e-0ec3784acb72/scratchpad/sizing
A=$1; M=$2; RS=$3; CF=$4; TF=$5; ETA=$6; TAG=${7:-}
D=$S/proto/gen/project/brill
W=$S/proto/runs/A${A}_cf${CF}${TAG}; mkdir -p $W; cd $W; rm -f lapse_monitor.txt
sed -e "s/^t_final.*/t_final = $TF/" -e "s/^convergence_factor.*/convergence_factor = $CF/" -e "s/^eta .*/eta = $ETA/" \
    -e "s/^output_progress_every.*/output_progress_every = 200/" \
    -e "s/^bah_max_num_horizons.*/bah_max_num_horizons = 1/" -e "s/^bah_enable_BBH_mode.*/bah_enable_BBH_mode = 0/" \
    -e "s/^bah_initial_grid_z_center.*/bah_initial_grid_z_center[3] = { 0.0, 0.0, 0.0 }/" \
    -e "s/^bah_M_scale.*/bah_M_scale[3] = { $M, $M, $M }/" \
    -e "s/^bah_max_search_radius.*/bah_max_search_radius[3] = { $RS, $RS, $RS }/" \
    -e "s/^bah_verbosity_level.*/bah_verbosity_level = 1/" $D/brill.par > run.par
echo "# start $(date -u) load $(cut -d' ' -f1-3 /proc/loadavg)" > timing.txt
T0=$(date +%s.%N)
BRILL_TABLE=$S/proto/tables/brill_A$A.bin OMP_NUM_THREADS=4 $D/brill run.par > out.txt 2> err.txt
RC=$?
T1=$(date +%s.%N)
echo "rc=$RC wall_s=$(python3 -c "print(round($T1-$T0,2))") end $(date -u)" >> timing.txt
cat timing.txt
