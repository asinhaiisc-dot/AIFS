#!/usr/bin/env python3
"""Round-off noise of the threshold at a FIXED distance from it, the same for every floating-point type.

usage: scatter_fixed.py RESULT.json [LOG2EPS0=-40] [NPTS=33]

RESULT.json is the output of floor_scan.py for one type and mesh (it holds the threshold bracket).
The evolution is run for NPTS consecutive representable amplitudes centred a relative distance
eps0 = 2^LOG2EPS0 below the threshold.  There ln(max|c1|) is a smooth function of the amplitude p with slope
    d ln(max|c1|) / d ln(p* - p) = -gamma       (curvature scaling, max c1^2 ~ central curvature ~ eps^(-2 gamma)),
so one last-bit step of p changes it by gamma * ulp/(eps0 p*), and round-off noise equivalent to a random
change of the threshold by kappa last-bit units shows up as scatter kappa times that.  Hence
    kappa [last-bit units] = (rms scatter about a smooth fit) / |slope per last-bit unit|.
max|c1| is read with 34 digits and differences are formed in 50-digit decimal arithmetic.
"""
import json
import math
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal, getcontext
from pathlib import Path

getcontext().prec = 400
HERE = Path(__file__).resolve().parent
r = json.load(open(sys.argv[1]))
l2 = int(sys.argv[2]) if len(sys.argv) > 2 else -40
npts = int(sys.argv[3]) if len(sys.argv) > 3 else 33
prec, B, N = r["prec"], r["bits"], r["N"]
K = B + 7
dist = int(r["m_lo"] * 2.0 ** l2)                  # distance from the threshold in last-bit units
ms = [r["m_lo"] - dist - npts // 2 + i for i in range(npts)]


def exact_decimal(m, k):
    """exact decimal string of m / 2^k (integer arithmetic only: m/2^k = m*5^k/10^k).
    NOTE: an earlier version used decimal.Decimal here; the precision of Decimal is set per thread, the
    evolutions are launched from worker threads, and there the default of 28 digits applied, which is
    too few for the 128-bit type (34 digits).  Results for 128 bits obtained with that version were discarded."""
    s = str(m * 5 ** k).rjust(k + 1, "0")
    return s[:-k] + "." + s[-k:]


def run(m):
    o = subprocess.run([str(HERE / f"collapse_{prec}"), exact_decimal(m, K), r["vstar"], r["delta"], "8.5", str(N), "0"],
                       capture_output=True, text=True, check=True).stdout
    return dict(kv.split("=") for kv in o.split())


with ThreadPoolExecutor(4) as pool:
    ds = list(pool.map(run, ms))
getcontext().prec = 60
lg = [Decimal(d["maxc1"]).ln() for d in ds]
ys = [float(v - lg[npts // 2]) for v in lg]
xs = [float(i - npts // 2) for i in range(npts)]
sc = max(abs(x) for x in xs)
A = [[(x / sc) ** j for j in range(4)] for x in xs]
M = [[sum(a[i] * a[j] for a in A) for j in range(4)] + [sum(a[i] * y for a, y in zip(A, ys))] for i in range(4)]
for j in range(4):
    pv = max(range(j, 4), key=lambda k: abs(M[k][j])); M[j], M[pv] = M[pv], M[j]
    for k in range(j + 1, 4):
        f = M[k][j] / M[j][j]
        M[k] = [a - f * b for a, b in zip(M[k], M[j])]
c = [0.0] * 4
for j in range(3, -1, -1):
    c[j] = (M[j][4] - sum(M[j][k] * c[k] for k in range(j + 1, 4))) / M[j][j]
resid = [y - sum(c[j] * a[j] for j in range(4)) for a, y in zip(A, ys)]
rms = math.sqrt(sum(v * v for v in resid) / (npts - 4))
slope = c[1] / sc
expect = 0.374 / dist
out = {"prec": prec, "bits": B, "N": N, "delta": r["delta"], "eps0": 2.0 ** l2, "dist_ulps": dist, "npts": npts,
       "all_disperse": all(d["outcome"] == "DISPERSE" for d in ds), "half_echoes": int(ds[npts // 2]["nz1"]),
       "maxc1": float(ds[npts // 2]["maxc1"]), "slope_per_ulp": slope, "slope_over_expected": slope / expect,
       "rms": rms, "kappa_ulps": rms / abs(slope) if slope else None,
       "kappa_eps_mach": (rms / abs(slope)) * r["ulp_rel"] / r["eps_mach"] if slope else None}
print(json.dumps(out))
