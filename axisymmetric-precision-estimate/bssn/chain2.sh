#!/bin/bash
# continuation of chain.sh after the monitor block was inserted by hand (the stored patch did not apply to
# the project generated without the horizon finder): build, initial data, runs.
W="$(cd "$(dirname "$0")" && pwd)"; PY="$W/../venv/bin/python"; D="$W/project/brillz"
cd "$W"
grep -q "BRILL_TABLE" "$D/BrillLindquist.c" || cp BrillWave_ID.c "$D/BrillLindquist.c"
( cd "$D" && make -j3 > "$W/make.log" 2>&1 ) || { echo "MAKE FAILED"; tail -8 make.log; exit 1; }
echo "build done $(date +%T)"; ls -la "$D/brillz" | cut -c1-60
mkdir -p tables runs
A0=-3.3
for d in 0 1e-14 1e-13 1e-12 1e-11 1e-10 1e-8; do
  A=$("$PY" -c "print(repr($A0*(1+$d)))")
  "$PY" brill_id.py $A tables/brill_d$d.bin 4000 24 > tables/brill_d$d.log 2>&1 || { echo "ID FAILED d=$d"; tail -3 tables/brill_d$d.log; exit 1; }
done
echo "tables done $(date +%T)"
run() { # tag table
  R="$W/runs/$1"; mkdir -p "$R"; cd "$R"; rm -f lapse_monitor.txt
  sed -e "s/^t_final.*/t_final = 5/" -e "s/^diagnostics_output_every.*/diagnostics_output_every = 0.25/" "$D/brillz.par" > run.par
  T0=$(date +%s.%N)
  BRILL_TABLE="$W/tables/$2" OMP_NUM_THREADS=3 "$D/brillz" run.par > out.txt 2> err.txt; RC=$?
  echo "$1 rc=$RC wall=$(echo "$(date +%s.%N) - $T0" | bc) rows=$(wc -l < lapse_monitor.txt)"
  cd "$W"
}
run d0 brill_d0.bin
run d0_repeat brill_d0.bin
for d in 1e-14 1e-13 1e-12 1e-11 1e-10 1e-8; do run d$d brill_d$d.bin; done
echo CHAIN-DONE
