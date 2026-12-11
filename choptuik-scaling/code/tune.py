#!/usr/bin/env python3
"""Find the black-hole threshold p* of the scalar-field family by parallel section search.

Each round runs `jobs` evolutions at amplitudes that split the current
bracket [p_lo (disperses), p_hi (black hole)] into jobs+1 equal parts, and
keeps the sub-interval across which the outcome changes.  Every evolution is
appended to a log (one JSON object per line), so a stopped search can be
continued and nothing has to be rerun.

usage: tune.py LOG VSTAR DELTA VMAX N P_LO P_HI REL_TOL [JOBS] [CFL] [R0 SIGMA FAMILY]
"""
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

EXE = str(Path(__file__).resolve().parent / "collapse")


def run(p, vstar, delta, vmax, n, cfl=0.5, trace=None, stride=1, extra=()):
    """Run one evolution; return its key=value line as a dict plus the zero crossings.
    extra: optional (r0, sigma, family) passed on to collapse."""
    cmd = [EXE, repr(p), repr(vstar), repr(delta), repr(vmax), str(n), repr(cfl), "0.02",
           trace or "-", str(stride), *extra]
    out = subprocess.run(cmd, capture_output=True, text=True, check=True).stdout.splitlines()
    d = {}
    for kv in out[0].split():
        k, v = kv.split("=")
        d[k] = v if k == "outcome" else float(v)
    d["p"] = p                      # keep the exact double that was passed
    d["zc1"] = [[float(x) for x in l.split()[1:]] for l in out[1:] if l.startswith("zc1")]
    d["zc0"] = [[float(x) for x in l.split()[1:]] for l in out[1:] if l.startswith("zc0")]
    return d


def main():
    log, vstar, delta, vmax = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
    n, lo, hi, tol = int(sys.argv[5]), float(sys.argv[6]), float(sys.argv[7]), float(sys.argv[8])
    jobs = int(sys.argv[9]) if len(sys.argv) > 9 else 4
    cfl = float(sys.argv[10]) if len(sys.argv) > 10 else 0.5
    extra = sys.argv[11:14]
    with open(log, "a") as f, ThreadPoolExecutor(jobs) as pool:
        def many(ps):
            res = list(pool.map(lambda q: run(q, vstar, delta, vmax, n, cfl, extra=extra), ps))
            for d in res:
                f.write(json.dumps(d) + "\n")
            f.flush()
            return res
        # make sure the end points really bracket the threshold on this mesh
        while True:
            a, b = many([lo, hi])
            if a["outcome"] == "DISPERSE" and b["outcome"] == "BH":
                break
            w = hi - lo
            if a["outcome"] != "DISPERSE":
                lo -= 4 * w
            if b["outcome"] != "BH":
                hi += 4 * w
            print("widened bracket to", repr(lo), repr(hi), flush=True)
        rnd = 0
        while (hi - lo) > tol * hi:
            ps = [lo + (hi - lo) * (k + 1) / (jobs + 1) for k in range(jobs)]
            ps = sorted(set(q for q in ps if lo < q < hi))
            if not ps:
                break                               # bracket is down to neighbouring doubles
            res = many(ps)
            outs = [d["outcome"] for d in res]
            # the outcome must switch once, from DISPERSE to BH, along increasing p
            k = sum(o == "DISPERSE" for o in outs)
            mono = all(o == "DISPERSE" for o in outs[:k]) and all(o == "BH" for o in outs[k:])
            # keep the first switch from DISPERSE to BH (the only one if monotone)
            first_bh = next((i for i, o in enumerate(outs) if o != "DISPERSE"), len(ps))
            if first_bh > 0:
                lo = ps[first_bh - 1]
            if first_bh < len(ps):
                hi = ps[first_bh]
            rnd += 1
            print(f"round {rnd:2d}  lo={lo!r} hi={hi!r}  rel.width={(hi - lo) / hi:.3e}  "
                  f"outcomes={''.join('D' if o == 'DISPERSE' else 'B' for o in outs)}{'' if mono else '  NOT MONOTONE'}",
                  flush=True)
        print("final", repr(lo), repr(hi), f"{(hi - lo) / hi:.3e}", flush=True)
        # Where is the accumulation point?  The extrema of the central field of the last dispersing run
        # accumulate geometrically; three successive ones give the limit (Aitken).  Used to place the mesh.
        z = run(lo, vstar, delta, vmax, n, cfl, extra=extra)["zc1"]
        for i in range(2, len(z)):
            est = []
            for k in (0, 1):          # k = 0: central proper time u;  k = 1: ray label v
                rho = (z[i][k] - z[i - 1][k]) / (z[i - 1][k] - z[i - 2][k])
                est += [rho, z[i][k] + (z[i][k] - z[i - 1][k]) * rho / (1 - rho)]
            print("extremum %d: u ratio %.5f -> u* %.9f ; v ratio %.4f -> v* %.5f" % (i, *est), flush=True)


if __name__ == "__main__":
    main()
