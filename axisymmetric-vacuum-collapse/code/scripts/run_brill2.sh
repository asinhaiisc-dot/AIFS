#!/bin/bash
# usage: [VAR=brill|brillf] [KO=0.3] [THREADS=4] [LAPSE1=0|1] [CFL=0.5] [DIAG=0.25] run_brill2.sh <A> <M_scale> <ah_search_radius> <conv_factor> <t_final> <eta> <tag>
S=/tmp/claude-0/-workspace/8da1cf70-0e38-52cb-bc5e-0ec3784acb72/scratchpad/sizing
A=$1; M=$2; RS=$3; CF=$4; TF=$5; ETA=$6; TAG=$7
VAR=${VAR:-brill}; KO=${KO:-0.3}; THREADS=${THREADS:-4}; LAPSE1=${LAPSE1:-0}; CFL=${CFL:-0.5}; DIAG=${DIAG:-0.25}
D=$S/proto/gen/project/$VAR
W=$S/proto/runs/A${A}_cf${CF}_${TAG}; mkdir -p $W; cd $W; rm -f lapse_monitor.txt
sed -e "s/^t_final.*/t_final = $TF/" -e "s/^convergence_factor.*/convergence_factor = $CF/" -e "s/^eta .*/eta = $ETA/" \
    -e "s/^output_progress_every.*/output_progress_every = 200/" -e "s/^CFL_FACTOR.*/CFL_FACTOR = $CFL/" \
    -e "s/^diagnostics_output_every.*/diagnostics_output_every = $DIAG/" \
    -e "s/^KreissOliger_strength_gauge.*/KreissOliger_strength_gauge = $KO/" -e "s/^KreissOliger_strength_nongauge.*/KreissOliger_strength_nongauge = $KO/" \
    -e "s/^bah_max_num_horizons.*/bah_max_num_horizons = 1/" -e "s/^bah_enable_BBH_mode.*/bah_enable_BBH_mode = 0/" \
    -e "s/^bah_initial_grid_z_center.*/bah_initial_grid_z_center[3] = { 0.0, 0.0, 0.0 }/" \
    -e "s/^bah_M_scale.*/bah_M_scale[3] = { $M, $M, $M }/" \
    -e "s/^bah_max_search_radius.*/bah_max_search_radius[3] = { $RS, $RS, $RS }/" \
    -e "s/^bah_verbosity_level.*/bah_verbosity_level = 1/" $D/$VAR.par > run.par
echo "# VAR=$VAR KO=$KO THREADS=$THREADS LAPSE1=$LAPSE1 CFL=$CFL A=$A cf=$CF t_final=$TF eta=$ETA start $(date -u) load $(cut -d' ' -f1-3 /proc/loadavg)" > timing.txt
T0=$(date +%s.%N)
BRILL_LAPSE=$LAPSE1 BRILL_TABLE=$S/proto/tables/brill_A$A.bin OMP_NUM_THREADS=$THREADS $D/$VAR run.par > out.txt 2> err.txt
RC=$?
T1=$(date +%s.%N)
echo "rc=$RC wall_s=$(python3 -c "print(round($T1-$T0,2))") last_t=$(tail -1 lapse_monitor.txt | cut -d' ' -f1) end $(date -u)" >> timing.txt
tail -1 timing.txt
