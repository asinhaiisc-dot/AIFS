#!/usr/bin/env python3
"""Outcome (D disperse / B black hole) on coarse ladders of amplitudes around the bracket found by floor_scan.py.

usage: wide_scan.py RESULT.json [NPTS=41] [WORKERS=1]
For s = 0, 4, 8, 12, 16: NPTS amplitudes m_lo + k * 2^s last-bit units, k = -(NPTS//2) .. NPTS//2.
A ladder that reads DDD...DBBB...B (one switch) is beyond the round-off floor; a mixed one is inside it.
"""
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal, getcontext
from pathlib import Path

getcontext().prec = 400
HERE = Path(__file__).resolve().parent
r = json.load(open(sys.argv[1]))
npts = int(sys.argv[2]) if len(sys.argv) > 2 else 41
workers = int(sys.argv[3]) if len(sys.argv) > 3 else 1
K = r["bits"] + 7


def exact_decimal(m, k):
    """exact decimal string of m / 2^k (integer arithmetic only: m/2^k = m*5^k/10^k).
    NOTE: an earlier version used decimal.Decimal here; the precision of Decimal is set per thread, the
    evolutions are launched from worker threads, and there the default of 28 digits applied, which is
    too few for the 128-bit type (34 digits).  Results for 128 bits obtained with that version were discarded."""
    s = str(m * 5 ** k).rjust(k + 1, "0")
    return s[:-k] + "." + s[-k:]


def run(m):
    o = subprocess.run([str(HERE / f"collapse_{r['prec']}"), exact_decimal(m, K), r["vstar"], r["delta"], "8.5", str(r["N"]), "0"],
                       capture_output=True, text=True, check=True).stdout
    return "D" if "outcome=DISPERSE" in o else ("B" if "outcome=BH" in o else "?")


print(f"prec={r['prec']} N={r['N']} mesh floor={r['delta']}  one last-bit unit = {r['ulp_rel']:.3e} relative")
with ThreadPoolExecutor(workers) as pool:
    for s in (0, 4, 8, 12, 16):
        ms = [r["m_lo"] + k * 2 ** s for k in range(-(npts // 2), npts // 2 + 1)]
        row = "".join(pool.map(run, ms))
        sw = sum(row[i] != row[i + 1] for i in range(len(row) - 1))
        print(f"step 2^{s:<2d} units ({2 ** s * r['ulp_rel']:.1e} rel): {row}  switches {sw}", flush=True)
