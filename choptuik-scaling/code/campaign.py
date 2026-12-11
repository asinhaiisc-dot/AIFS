#!/usr/bin/env python3
"""One resolution of the study: threshold search, subcritical scan and a traced near-critical run.

usage: campaign.py OUTDIR TAG RAYS_PER_EFOLD [CFL] [DX] [FAMILY]
The mesh is the sinh mesh of collapse.c with centre VSTAR, floor DELTA and outer ray VMAX
(fixed below for each family of initial data); the number of rays is
RAYS_PER_EFOLD * (asinh(VSTAR/DELTA) + asinh((VMAX-VSTAR)/DELTA)).
"""
import json
import math
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
# family tag: (collapse arguments r0, sigma, family), mesh centre, floor, outer ray, first guess of the threshold
FAMILIES = {
    "A": (("3.0", "1.0", "0"), 6.9382, 0.002, 8.5, 0.0069374037883),     # phi = p r^2 exp(-(r-3)^2)
    "B": (("2.0", "0.5", "1"), 4.3282, 0.002, 6.0, 0.171262099294715),       # phi = (p/2)(1 - tanh((r-2)/0.5))
}


def main():
    out, tag, ne = Path(sys.argv[1]), sys.argv[2], float(sys.argv[3])
    cfl = float(sys.argv[4]) if len(sys.argv) > 4 else 0.5
    dx = sys.argv[5] if len(sys.argv) > 5 else "0.125"
    fam = sys.argv[6] if len(sys.argv) > 6 else "A"
    extra, vstar, delta, vmax, p_guess = FAMILIES[fam]
    out.mkdir(parents=True, exist_ok=True)
    n = int(round(ne * (math.asinh(vstar / delta) + math.asinh((vmax - vstar) / delta))))
    mesh = [repr(vstar), repr(delta), repr(vmax), str(n)]
    log = out / f"search_{tag}.jsonl"
    lo, hi = p_guess * (1 - 1e-8), p_guess * (1 + 1e-8)
    subprocess.run([sys.executable, str(HERE / "tune.py"), str(log), *mesh, repr(lo), repr(hi), "1e-17", "4", repr(cfl), *extra],
                   check=True, stdout=open(out / f"search_{tag}.txt", "w"))
    runs = [json.loads(l) for l in open(log)]
    p_lo = max(r["p"] for r in runs if r["outcome"] == "DISPERSE")
    p_hi = min(r["p"] for r in runs if r["outcome"] == "BH")
    subprocess.run([sys.executable, str(HERE / "ladder.py"), str(out / f"scan_{tag}.csv"), *mesh,
                    repr(p_lo), repr(p_hi), "2", "33", dx, "4", repr(cfl), *extra], check=True)
    # trace of the central field for the two runs that bracket the threshold
    for name, p in (("sub", p_lo), ("super", p_hi)):
        subprocess.run([str(HERE / "collapse"), repr(p), *mesh, repr(cfl), "0.02", str(out / f"trace_{tag}_{name}.txt"), "1", *extra],
                       check=True, stdout=open(out / f"trace_{tag}_{name}.out", "w"))
    json.dump({"tag": tag, "family": fam, "rays_per_efold": ne, "N": n, "cfl": cfl, "vstar": vstar, "delta": delta, "vmax": vmax,
               "p_lo": p_lo, "p_hi": p_hi}, open(out / f"mesh_{tag}.json", "w"), indent=1)
    print("done", tag, n, repr(p_lo), repr(p_hi), flush=True)


if __name__ == "__main__":
    main()
