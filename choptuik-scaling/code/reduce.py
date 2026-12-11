#!/usr/bin/env python3
"""Reduce the raw outputs of campaign.py for one run to the small CSV files the figures are drawn from.

usage: reduce.py RUNDIR DATADIR MAIN_TAG
Writes scan.csv (maximum central curvature against distance from the threshold), echo.csv
(central field of the last dispersing run against logarithmic time) and extrema.csv (times
of the extrema of the central field).  checks.py writes the comparison between runs.
"""
import json
import math
import sys
from pathlib import Path


def scan(run, tag):
    """(mesh, [(x, lnR)]) with x = ln((p* - p)/p*), p* the midpoint of the threshold bracket."""
    mesh = json.load(open(run / f"mesh_{tag}.json"))
    lo, hi = mesh["p_lo"], mesh["p_hi"]
    rows = []
    for line in open(run / f"scan_{tag}.csv"):
        if line.startswith(("#", "x_nominal")):
            continue
        f = line.split(",")
        p, c1 = float(f[1]), float(f[3])
        dist = 0.5 * ((lo - p) + (hi - p))            # p* - p; each difference is exact in double precision
        rows.append((math.log(dist / lo), math.log(2 * math.pi * c1 * c1)))   # central Ricci scalar R = -2 pi c1^2
    return mesh, rows


def extrema(run, tag, which):
    """Times of the zeros of c1 = 2 dphi/dT at the centre, from the step-by-step trace.
    Each zero is located by a cubic through the four neighbouring steps (u as a function of c1)."""
    us, cs = [], []
    for line in open(run / f"trace_{tag}_{which}.txt"):
        s = line.split()
        us.append(float(s[0])); cs.append(float(s[2]))
    out = []
    for i in range(1, len(us) - 2):
        if cs[i] * cs[i + 1] < 0:
            x, y = cs[i - 1:i + 3], us[i - 1:i + 3]
            if (x[0] < x[1] < x[2] < x[3]) or (x[0] > x[1] > x[2] > x[3]):
                u0 = y[1]                                  # Lagrange form, evaluated at c1 = 0
                t = 0.0
                for a in range(4):
                    w = 1.0
                    for b in range(4):
                        if b != a:
                            w *= (0.0 - x[b]) / (x[a] - x[b])
                    t += w * (y[a] - u0)
                out.append(u0 + t)
            else:
                out.append(y[1] + (y[2] - y[1]) * x[1] / (x[1] - x[2]))
    return out


def main():
    run, data, main_tag = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
    data.mkdir(parents=True, exist_ok=True)
    m, rows = scan(run, main_tag)
    with open(data / "scan.csv", "w") as f:
        f.write("# x = ln((p*-p)/p*), lnR = ln(max over time of |Ricci scalar| at the centre); run %s: %d rays, "
                "p* between %r and %r\n" % (main_tag, m["N"], m["p_lo"], m["p_hi"]))
        f.write("x,lnR\n")
        for x, y in rows:
            if x > -30.56:      # closer to the threshold the abscissa is uncertain by more than 1% (see README)
                f.write("%.5f,%.5f\n" % (x, y))
    with open(data / "extrema.csv", "w") as f:
        f.write("# central proper time T of the n-th extremum of the central field (run %s); "
                "sub = last dispersing amplitude, super = first black-hole amplitude\n" % main_tag)
        f.write("run,n,T\n")
        for which in ("sub", "super"):
            for n, u in enumerate(extrema(run, main_tag, which)):
                f.write("%s,%d,%.15f\n" % (which, n, u))
    # echo: (T* - T) dphi/dT at the centre against tau = -ln(T* - T); a point is kept whenever
    # tau has advanced by 0.12 or the value has changed by 0.07 since the last point kept
    u = extrema(run, main_tag, "sub")
    rho = (u[7] - u[6]) / (u[6] - u[5])
    ustar = u[7] + (u[7] - u[6]) * rho / (1 - rho)
    with open(data / "echo.csv", "w") as f:
        f.write("# tau = -ln(T*-T), q = (T*-T) dphi/dT at the centre; T = central proper time, T* = %.12f "
                "(run %s, last dispersing amplitude)\n" % (ustar, main_tag))
        f.write("tau,q\n")
        last_tau, last_q = -9.0, 9.0
        for line in open(run / f"trace_{main_tag}_sub.txt"):
            s = line.split()
            uu, c1 = float(s[0]), float(s[2])
            if uu >= ustar:
                break
            tau, q = -math.log(ustar - uu), 0.5 * (ustar - uu) * c1
            if -1.0 <= tau <= 13.6 and (tau >= last_tau + 0.12 or abs(q - last_q) >= 0.07):
                f.write("%.3f,%.3f\n" % (tau, q))
                last_tau, last_q = tau, q


if __name__ == "__main__":
    main()
