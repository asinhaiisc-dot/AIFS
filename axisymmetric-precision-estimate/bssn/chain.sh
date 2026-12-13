#!/bin/bash
# Axisymmetric BSSN sensitivity check: regenerate yesterday's spherical-polar BSSN code (zero shift, 1+log lapse,
# 128 x 32 grid, 4th-order differences, Kreiss-Oliger dissipation), then evolve centred Brill waves whose
# amplitudes differ by a relative delta, and record the central lapse to 17 digits.
W="$(cd "$(dirname "$0")" && pwd)"; PY="$W/../venv/bin/python"
cd "$W"
echo "gen start $(date +%T)"
BX_NAME=brillz BX_COORD=SinhSpherical BX_NR=128 BX_NTH=32 BX_RMAX=24 BX_FD=4 BX_KO=1 BX_AH=0 BX_SHIFT=Frozen BX_LAPSE=OnePlusLog \
  timeout 1200 "$PY" gen_axi.py > gen.log 2>&1 || { echo "GEN FAILED rc=$?"; tail -5 gen.log; exit 1; }
echo "gen done $(date +%T)"
D="$W/project/brillz"
cp BrillWave_ID.c "$D/BrillLindquist.c" 2>/dev/null || { f=$(find "$D" -name BrillLindquist.c | head -1); echo "ID file at: $f"; cp BrillWave_ID.c "$f"; }
( cd "$D" && patch -p1 < "$W/diagnostics.patch" > "$W/patch.log" 2>&1 ) || { echo "PATCH FAILED"; cat patch.log; exit 1; }
sed -i 's/"%.6f %.9e %.9e %.9e %.9e %.9e %ld\\n"/"%.6f %.17e %.17e %.17e %.17e %.17e %ld\\n"/' "$D/diagnostics/diagnostics.c"
grep -c '%.17e' "$D/diagnostics/diagnostics.c"
( cd "$D" && make -j4 > "$W/make.log" 2>&1 ) || { echo "MAKE FAILED"; tail -5 make.log; exit 1; }
echo "build done $(date +%T)"; ls -la "$D/brillz" | cut -c1-80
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
  BRILL_TABLE="$W/tables/$2" OMP_NUM_THREADS=4 "$D/brillz" run.par > out.txt 2> err.txt; RC=$?
  echo "$1 rc=$RC wall=$(echo "$(date +%s.%N) - $T0" | bc) rows=$(wc -l < lapse_monitor.txt)"
  cd "$W"
}
run d0 brill_d0.bin
run d0_repeat brill_d0.bin
for d in 1e-14 1e-13 1e-12 1e-11 1e-10 1e-8; do run d$d brill_d$d.bin; done
echo CHAIN-DONE
