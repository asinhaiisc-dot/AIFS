#!/usr/bin/env python3
"""Subcritical scan: evolve amplitudes p = p* (1 - exp(-x)) on a fixed mesh and record
the maximum over time of |c1| = 2 |dphi/dT| at the centre (central Ricci scalar R = -2 pi c1^2).

usage: ladder.py OUT.csv VSTAR DELTA VMAX N P_LO P_HI X_MIN X_MAX DX [JOBS] [CFL] [R0 SIGMA FAMILY]
P_LO, P_HI: the final bracket of the threshold on this same mesh; p* is taken as its midpoint.
"""
import sys
from concurrent.futures import ThreadPoolExecutor

from tune import run


def main():
    out, vstar, delta, vmax = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
    n, lo, hi = int(sys.argv[5]), float(sys.argv[6]), float(sys.argv[7])
    x0, x1, dx = float(sys.argv[8]), float(sys.argv[9]), float(sys.argv[10])
    jobs = int(sys.argv[11]) if len(sys.argv) > 11 else 4
    cfl = float(sys.argv[12]) if len(sys.argv) > 12 else 0.5
    extra = sys.argv[13:16]
    import math
    pstar = 0.5 * (lo + hi)
    xs = [x0 + k * dx for k in range(int(round((x1 - x0) / dx)) + 1)]
    ps = [pstar * (1.0 - math.exp(-x)) for x in xs]
    with ThreadPoolExecutor(jobs) as pool:
        res = list(pool.map(lambda q: run(q, vstar, delta, vmax, n, cfl, extra=extra), ps))
    with open(out, "w") as f:
        f.write("# subcritical scan; mesh vstar=%r delta=%r vmax=%r N=%d cfl=%r; p_lo=%r p_hi=%r\n"
                % (vstar, delta, vmax, n, cfl, lo, hi))
        f.write("x_nominal,p,ln_pstar_minus_p,max_abs_c1,u_at_max,v_at_max,max_2m_over_r,outcome,n_extrema\n")
        for x, d in zip(xs, res):
            f.write("%.4f,%r,%.12f,%.12g,%.15g,%.12g,%.6g,%s,%d\n" % (
                x, d["p"], math.log(pstar - d["p"]), d["maxc1"], d["u_maxc1"], d["v_maxc1"],
                d["max2m_hist"], d["outcome"], len(d["zc1"])))


if __name__ == "__main__":
    main()
