#!/usr/bin/env python3
"""Compare runs: the same fits for every resolution, time step and family of initial data.

usage: checks.py RUNDIR DATADIR TAG=ROLE [TAG=ROLE ...]
ROLE is one of: main | resolution | time step | second family | second family (resolution).
Writes DATADIR/checks.csv (one row per run) and prints the pointwise differences between runs.
The fits are those of figures/make_figures.py, applied to each run separately.
"""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "figures"))
from make_figures import FIT_HI, FIT_LO, echo_numbers, fit_scaling, shift_estimate  # noqa: E402
from reduce import extrema, scan  # noqa: E402


def main():
    run, data = Path(sys.argv[1]), Path(sys.argv[2])
    rows, curves = [], {}
    for arg in sys.argv[3:]:
        tag, role = arg.split("=")
        m, pts = scan(run, tag)
        x, y = np.array(pts).T
        curves[tag] = (x, y)
        fit, sh = fit_scaling(x, y), shift_estimate(x, y)
        e = echo_numbers(extrema(run, tag, "sub"), extrema(run, tag, "super"))
        rows.append([tag, role, m.get("family", "A"), "%d" % m["N"], "%g" % m["cfl"], repr(m["p_lo"]), repr(m["p_hi"]),
                     "%d" % round((m["p_hi"] - m["p_lo"]) / math.ulp(m["p_lo"])),
                     "%.5f" % fit["gamma"], "%.4f" % fit["period"], "%.4f" % fit["delta"], "%.4f" % fit["rms"],
                     "%.5f" % e["delta"], "%.5f" % e["spread"], "-".join(str(n) for n in e["used"]),
                     "%.4f" % sh["period"], "%.4f" % sh["delta"], "%.5f" % sh["gamma"]])
    head = ["tag", "role", "family", "rays", "cfl", "p_lo", "p_hi", "bracket_ulp", "gamma", "period", "delta", "rms",
            "delta_echo", "delta_echo_spread", "extrema_used", "shift_period", "shift_delta", "shift_gamma"]
    with open(data / "checks.csv", "w") as f:
        f.write("# one row per run; gamma, period, delta = 2*gamma*period: fit of the scaling law in the window "
                "%g..%g; delta_echo: from ratios of gaps between extrema of the central field; shift_*: shape-free estimate\n"
                % (FIT_LO, FIT_HI))
        f.write(",".join(head) + "\n")
        for r in rows:
            f.write(",".join(r) + "\n")
    w = [max(len(h), max(len(r[i]) for r in rows)) for i, h in enumerate(head)]
    for r in [head] + rows:
        print("  ".join(c.ljust(w[i]) for i, c in enumerate(r) if head[i] not in ("p_lo", "p_hi")))
    # pointwise change of ln R_max between runs of the same family, inside the fit window
    tags = [a.split("=")[0] for a in sys.argv[3:]]
    print("\nlargest |difference of ln R_max| in the fit window, at the same nominal amplitude ratio:")
    for a, b in zip(tags, tags[1:]):
        (xa, ya), (xb, yb) = curves[a], curves[b]
        if len(xa) == len(xb):
            m = (xa >= FIT_LO) & (xa <= FIT_HI)
            # compare at equal x: correct for the small difference in abscissa with the mean slope
            print("  %-12s vs %-12s  max %.2e   rms %.2e" % (a, b, np.max(np.abs((ya - yb) + 0.748 * (xa - xb))[m]),
                                                            np.sqrt(np.mean(((ya - yb) + 0.748 * (xa - xb))[m] ** 2))))


if __name__ == "__main__":
    main()
