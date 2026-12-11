#!/usr/bin/env python3
"""Shrink a threshold bracket to two neighbouring double-precision numbers.

usage: tighten.py MESH.json
Evolves every representable amplitude strictly inside [p_lo, p_hi], rewrites the file with
the last dispersing and the first black-hole amplitude, and redoes the two traced runs.
"""
import json
import math
import subprocess
import sys
from pathlib import Path

from campaign import FAMILIES, HERE
from tune import run

path = Path(sys.argv[1])
m = json.load(open(path))
extra = FAMILIES[m.get("family", "A")][0]
lo, hi = m["p_lo"], m["p_hi"]
p = math.nextafter(lo, 1.0)
while p < hi:
    out = run(p, m["vstar"], m["delta"], m["vmax"], m["N"], m["cfl"], extra=extra)["outcome"]
    if out == "DISPERSE":
        lo = p
    else:
        hi = p
        break
    p = math.nextafter(p, 1.0)
m["p_lo"], m["p_hi"] = lo, hi
json.dump(m, open(path, "w"), indent=1)
mesh = [repr(m["vstar"]), repr(m["delta"]), repr(m["vmax"]), str(m["N"])]
for name, p in (("sub", lo), ("super", hi)):
    base = path.parent / f"trace_{m['tag']}_{name}"
    subprocess.run([str(HERE / "collapse"), repr(p), *mesh, repr(m["cfl"]), "0.02", str(base) + ".txt", "1", *extra],
                   check=True, stdout=open(str(base) + ".out", "w"))
print(path, repr(lo), repr(hi), "width in ulp:", round((hi - lo) / math.ulp(lo)))
