#!/usr/bin/env python3
"""Tabulate results/*.json of floor_scan.py."""
import glob, json, math, sys
rows = [json.load(open(f)) | {"file": f.split("/")[-1][:-5]} for f in sorted(glob.glob(sys.argv[1] + "/*.json"))]
rows.sort(key=lambda r: (r["delta"], r["ne"], r["prec"]))
print("mesh(floor) rays  bits eps_mach   rel.width  rounds nonmono switches band(ulp) subband(ulp) noise(ulp) slope/(g/256) half-echoes steps  runs  sec")
for r in rows:
    sb = r.get("sub_band_ulps"); nz = r.get("scatter_noise_ulps"); sl = r.get("scatter_slope")
    print(f"{r['delta']:>9} {r['N']:5d} {r['bits']:5d} {r['eps_mach']:.2e} {r['ulp_rel']:.3e} {r['rounds']:5d} {r['nonmonotone_rounds']:6d} "
          f"{r['lastbit_switches']:8d} {r['lastbit_band']:8d} {('%.3f' % sb) if sb is not None else '   -  ':>11} "
          f"{('%.3f' % nz) if nz is not None else '-':>10} {('%.3f' % (sl / (0.374 / 256))) if sl else '-':>12} "
          f"{r['half_echoes_last_dispersing_run']:10d} {r['steps_last_dispersing_run']:6d} {r['runs']:5d} {r['seconds']:6.1f}")
