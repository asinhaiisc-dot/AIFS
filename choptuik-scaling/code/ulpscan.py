#!/usr/bin/env python3
"""Outcome of the evolution for every double-precision amplitude within K steps of the threshold bracket.

usage: ulpscan.py MESH.json K [R0 SIGMA FAMILY]
Prints one character per representable amplitude, in increasing order: D (disperses) or B (black hole).
A single switch from D to B means the numerical threshold is sharp at the level of the last bit.
"""
import json
import math
import sys
from concurrent.futures import ThreadPoolExecutor

from tune import run

m = json.load(open(sys.argv[1]))
k = int(sys.argv[2])
extra = sys.argv[3:6]
p = m["p_lo"]
for _ in range(k):
    p = math.nextafter(p, 0.0)
ps = []
while len(ps) < 2 * k + 1 + round((m["p_hi"] - m["p_lo"]) / math.ulp(m["p_lo"])):
    ps.append(p)
    p = math.nextafter(p, 1.0)
with ThreadPoolExecutor(4) as pool:
    res = list(pool.map(lambda q: run(q, m["vstar"], m["delta"], m["vmax"], m["N"], m["cfl"], extra=extra), ps))
print("ulp = %.3e, relative %.3e; bracket = %d ulp" % (math.ulp(m["p_lo"]), math.ulp(m["p_lo"]) / m["p_lo"],
                                                   round((m["p_hi"] - m["p_lo"]) / math.ulp(m["p_lo"]))))
print("".join("D" if r["outcome"] == "DISPERSE" else "B" for r in res))
print("p_lo is entry %d, p_hi is entry %d (counting from 0)" % (ps.index(m["p_lo"]), ps.index(m["p_hi"])))
