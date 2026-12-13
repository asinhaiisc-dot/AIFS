#!/usr/bin/env python3
"""Where does bisection on the amplitude stall?  One floating-point type, one mesh.

usage: floor_scan.py PREC NE VSTAR DELTA OUT.json [KSCAN] [NSCATTER] [SEED.json]

PREC  32 | 64 | 80 | 128: the real type of the evolution code (binary collapse_PREC next to this file)
NE    rays per e-fold of distance from the mesh centre VSTAR; DELTA is the floor of the sinh mesh
      (outer ray 8.5, bump family phi = p r^2 exp(-(r-3)^2), as in yesterday's study)

The amplitude p lies in [2^-8, 2^-7), so every representable p of a type with B significand bits is
    p = m / 2^(B+7)   with an integer m,
and the search is done on the integers m: exact, no rounding in the driver.  Steps:
 1. bisection (4 evolutions per round, 5 sub-intervals) until lo and hi are NEIGHBOURING numbers of the type;
    rounds in which the outcome is not monotone in p are counted;
 2. "last-bit scan": the outcome for KSCAN consecutive representable amplitudes on each side of the bracket.
    A single switch D -> B means the threshold is sharp to the last bit.  Otherwise the width of the band
    between the first B and the last D is the round-off floor, in last-bit units;
 3. "sub-last-bit scan" (not for PREC=128): the same with p varied in steps of 1/8 of a last-bit unit, the
    initial data being computed in 128-bit arithmetic and rounded to the type (idmode 1);
 4. "scatter test": ln(max |c1|) (c1 = slope of the central field; max c1^2 is the maximum central curvature)
    for NSCATTER consecutive amplitudes 256 last-bit units below the threshold.  It varies smoothly with p
    (cubic fitted) plus round-off noise; noise / |slope| = the round-off noise of the threshold in last-bit units.
"""
import json
import math
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal, getcontext
from pathlib import Path

getcontext().prec = 400
HERE = Path(__file__).resolve().parent
BITS = {32: 24, 64: 53, 80: 64, 128: 113}
prec, ne = int(sys.argv[1]), float(sys.argv[2])
vstar, delta, out = sys.argv[3], sys.argv[4], sys.argv[5]
kscan = int(sys.argv[6]) if len(sys.argv) > 6 else 32
nscat = int(sys.argv[7]) if len(sys.argv) > 7 else 33
seed = sys.argv[8] if len(sys.argv) > 8 else None
B = BITS[prec]
K = B + 7                                   # p = m / 2^K
VMAX = "8.5"
N = int(round(ne * (math.asinh(float(vstar) / float(delta)) + math.asinh((float(VMAX) - float(vstar)) / float(delta)))))
EXE = str(HERE / f"collapse_{prec}")
nruns = 0


def exact_decimal(m, k):
    """exact decimal string of m / 2^k (integer arithmetic only: m/2^k = m*5^k/10^k).
    NOTE: an earlier version used decimal.Decimal here; the precision of Decimal is set per thread, the
    evolutions are launched from worker threads, and there the default of 28 digits applied, which is
    too few for the 128-bit type (34 digits).  Results for 128 bits obtained with that version were discarded."""
    s = str(m * 5 ** k).rjust(k + 1, "0")
    return s[:-k] + "." + s[-k:]


def pstr(m, sub=0):
    """exact decimal string of m / 2^(K+sub)"""
    return exact_decimal(m, K + sub)


def run(m, sub=0, idmode=0):
    global nruns
    o = subprocess.run([EXE, pstr(m, sub), vstar, delta, VMAX, str(N), str(idmode)], capture_output=True, text=True, check=True).stdout
    d = dict(kv.split("=") for kv in o.split())
    nruns += 1
    return d


pool = ThreadPoolExecutor(4)


def many(ms, sub=0, idmode=0):
    return list(pool.map(lambda m: run(m, sub, idmode), ms))


def code(d):
    return "D" if d["outcome"] == "DISPERSE" else ("B" if d["outcome"] == "BH" else "?")


t0 = time.time()
res = {"prec": prec, "bits": B, "eps_mach": 2.0 ** (1 - B), "ne": ne, "N": N, "vstar": vstar, "delta": delta}
# ---- 1. bisection on the integers m ----
if seed:
    s = json.load(open(seed))
    sh = B - s["bits"]
    lo, hi = (s["m_lo"] - 4096) << sh, (s["m_hi"] + 4096) << sh
else:
    lo, hi = int(0.0060 * 2 ** K), int(0.0078 * 2 ** K)
while True:
    a, b = many([lo, hi])
    if code(a) == "D" and code(b) == "B":
        break
    w = hi - lo
    if code(a) != "D":
        lo -= 4 * w
    if code(b) != "B":
        hi += 4 * w
    print("widened bracket", flush=True)
rounds, nonmono = 0, 0
while hi - lo > 1:
    ms = sorted(set(lo + (hi - lo) * k // 5 for k in range(1, 5)) - {lo, hi})
    outs = "".join(code(d) for d in many(ms))
    k = outs.count("D")
    mono = outs == "D" * k + "B" * (len(outs) - k)
    nonmono += not mono
    first_b = next((i for i, o in enumerate(outs) if o != "D"), len(ms))
    if first_b > 0:
        lo = ms[first_b - 1]
    if first_b < len(ms):
        hi = ms[first_b]
    rounds += 1
    print(f"round {rounds:3d} width {hi - lo:.3e} last-bit units  rel {(hi - lo) / hi:.3e}  {outs}{'' if mono else '  NOT MONOTONE'}", flush=True)
res.update(m_lo=lo, m_hi=hi, p_lo=pstr(lo), p_hi=pstr(hi), ulp_rel=1.0 / hi, rounds=rounds, nonmonotone_rounds=nonmono)
dlo = run(lo)
res.update(half_echoes_last_dispersing_run=int(dlo["nz1"]), steps_last_dispersing_run=int(dlo["steps"]),
           maxc1_last_dispersing_run=float(dlo["maxc1"]))
print(f"bracket: neighbouring numbers, relative width {1.0 / hi:.3e}; last dispersing run: {dlo['nz1']} extrema of the central field, "
      f"{dlo['steps']} steps, max|c1| = {float(dlo['maxc1']):.4g}", flush=True)
# ---- 2. last-bit scan ----
ms = list(range(lo - kscan + 1, hi + kscan))
s = "".join(code(d) for d in many(ms))
fb, ld = s.find("B"), s.rfind("D")
band = max(0, ld - fb + 1)          # number of amplitudes between the first B and the last D, inclusive; 0 if sharp
res.update(lastbit_scan=s, lastbit_band=band, lastbit_switches=sum(s[i] != s[i + 1] for i in range(len(s) - 1)))
print(f"last-bit scan ({len(s)} consecutive amplitudes): {s}\n  switches: {res['lastbit_switches']}, mixed band: {band} last-bit units", flush=True)
# ---- 3. sub-last-bit scan ----
if prec != 128:
    sub = 3
    ms = list(range((lo - 6) << sub, ((hi + 6) << sub) + 1))
    s = "".join(code(d) for d in many(ms, sub, 1))
    fb, ld = s.find("B"), s.rfind("D")
    band = max(0, ld - fb + 1) / 2 ** sub
    res.update(sub_scan=s, sub_band_ulps=band, sub_switches=sum(s[i] != s[i + 1] for i in range(len(s) - 1)),
               sub_threshold_minus_lo_ulps=(fb / 2 ** sub - 6) if fb >= 0 else None)
    print(f"sub-last-bit scan (step 1/8 unit, {len(s)} amplitudes): {s}\n  switches: {res['sub_switches']}, mixed band: {band} last-bit units", flush=True)
# ---- 4. scatter test ----
if nscat > 4:
    ms = [lo - 256 - nscat // 2 + i for i in range(nscat)]
    ds = many(ms)
    ys = [math.log(float(d["maxc1"])) for d in ds]
    xs = [float(m - ms[nscat // 2]) for m in ms]
    # least-squares cubic through (xs, ys) by normal equations (tiny, well scaled after dividing x by its range)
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
    rms = math.sqrt(sum(r * r for r in resid) / (nscat - 4))
    slope = c[1] / sc                       # d ln maxc1 / d(last-bit unit) at the middle amplitude
    res.update(scatter_rms=rms, scatter_slope=slope, scatter_noise_ulps=rms / abs(slope) if slope else None,
               scatter_all_disperse=all(code(d) == "D" for d in ds), scatter_expected_slope_gamma_over_256=0.374 / 256)
    noise_txt = f"{rms / abs(slope):.3f} last-bit units" if slope else "not measurable (max|c1| does not vary: mesh exhausted)"
    print(f"scatter test: rms residual of ln max|c1| = {rms:.3e}, slope = {slope:.4e} per last-bit unit "
          f"(expected about gamma/256 = {0.374 / 256:.4e}) -> round-off noise of the threshold = {noise_txt}", flush=True)
res.update(runs=nruns, seconds=round(time.time() - t0, 1))
json.dump(res, open(out, "w"), indent=1)
print(f"done prec={prec} ne={ne} N={N}: {nruns} evolutions, {res['seconds']} s", flush=True)
