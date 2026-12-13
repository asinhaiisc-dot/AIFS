#!/usr/bin/env python3
"""Sensitivity of the axisymmetric BSSN evolution and of its initial-data solver to a relative change delta
of the Brill-wave amplitude, and the level at which rounding noise hides it.

usage: analyse.py DIR      (DIR holds tables/brill_d<delta>.bin and runs/d<delta>/lapse_monitor.txt)

Idea.  If the code were exact, the change of any output Q under A -> A(1 + delta) would be delta * dQ/dlnA,
proportional to delta.  Rounding adds a change that does not shrink with delta.  The delta at which the two
are equal is the size of the amplitude change that rounding noise is equivalent to; divided by machine
epsilon (2.2e-16) it is the factor kappa for this code and this output.
"""
import math
import struct
import sys
from pathlib import Path

D = Path(sys.argv[1])
deltas = ["1e-14", "1e-13", "1e-12", "1e-11", "1e-10", "1e-8"]
EPS = 2.0 ** -52


def table(tag):
    b = (D / "tables" / f"brill_d{tag}.bin").read_bytes()
    n = len(b) // 8
    return struct.unpack(f"<{n}d", b)


def monitor(tag):
    rows = []
    for line in open(D / "runs" / f"d{tag}" / "lapse_monitor.txt"):
        v = line.split()
        rows.append([float(x) for x in v[:6]])
    return rows


print("== initial-data solver (psi - 1 on the solver's grid; header skipped) ==")
u0 = table("0")[5:]
norm = max(abs(x) for x in u0)
ref = None
print("delta      max|u(A(1+delta)) - u(A)| / max|u|     divided by delta")
rowsid = []
for d in deltas:
    u = table(d)[5:]
    diff = max(abs(a - b) for a, b in zip(u, u0)) / norm
    rowsid.append((float(d), diff))
    print(f"{d:8s}   {diff:.3e}                              {diff / float(d):.4f}")
lin = rowsid[-1][1] / rowsid[-1][0]                     # response per unit delta, from the largest delta
print(f"linear response (from delta = 1e-8): {lin:.4f} per unit delta")
for dv, diff in rowsid:
    print(f"  delta {dv:.0e}: deviation from linear response = {abs(diff - lin * dv) / norm if False else abs(diff - lin * dv):.3e}"
          f"  -> equivalent amplitude noise {abs(diff - lin * dv) / lin:.2e} = {abs(diff - lin * dv) / lin / EPS:.1f} machine epsilons")

print()
print("== evolution: central lapse (column 2 of the monitor), difference from the unperturbed run ==")
m0 = monitor("0")
rep = monitor("0_repeat")
same = all(a == b for ra, rb in zip(m0, rep) for a, b in zip(ra, rb)) and len(m0) == len(rep)
print(f"repeat of the unperturbed run is bit-identical in all monitored columns: {same}")
mons = {d: monitor(d) for d in deltas}
print("t      " + "".join(f"delta={d:<10s}" for d in deltas) + " kappa(1e-14)  kappa(1e-13)  kappa(1e-12)")
out = []
for i, r0 in enumerate(m0):
    t = r0[0]
    if i % 2:            # every 0.5
        continue
    diffs = []
    for d in deltas:
        if i < len(mons[d]):
            diffs.append(abs(mons[d][i][1] - r0[1]))
        else:
            diffs.append(float("nan"))
    lin = diffs[-1] / 1e-8          # |d alpha / d ln A| estimated from delta = 1e-8
    ks = []
    for j in (0, 1, 2):
        dv = float(deltas[j])
        noise = abs(diffs[j] - lin * dv)
        ks.append(noise / lin / EPS if lin > 0 else float("nan"))
    print(f"{t:5.2f}  " + "".join(f"{x:<16.3e}" for x in diffs) + "".join(f"{k:<14.1f}" for k in ks))
    out.append((t, diffs, ks))
print()
print("kappa(delta) = |difference - linear response * delta| / (linear response) / machine epsilon:")
print("the rounding noise of the central lapse expressed as an equivalent relative change of the amplitude.")
