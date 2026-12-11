#!/usr/bin/env python3
"""
Cost model for a critical-collapse bisection with a BSSN code in spherical polar coordinates on a sinh radial grid
with radial regridding (the strategy of the sphGR code), evaluated with the throughput measured on this machine.

Everything here is arithmetic on stated inputs; the inputs are listed at the top and justified in estimate.md.
Usage: estimate.py [X_fd8] [X_fd4]     (throughputs in 3-D grid-point RHS evaluations per second on 4 threads)
"""
import math
import sys

X8 = float(sys.argv[1]) if len(sys.argv) > 1 else 3.6e6  # measured, 8th order, zero shift, 4 threads
X4 = float(sys.argv[2]) if len(sys.argv) > 2 else 5.0e6  # measured, 4th order, zero shift, 4 threads

S = 4.0  # sinh grid parameter s (sphGR value)
C = 0.4  # Courant factor of arXiv:1211.6632 (nrpy default is 0.5)
RK = 4  # RHS evaluations per step (RK4)


def dt0(Nr, Nth_hemi, rmax, s=S, courant=C):
    """Time step  C * (dr0/2) * dtheta  with dr0 the innermost cell of r = rmax sinh(s x)/sinh(s)."""
    dr0 = rmax * s / (math.sinh(s) * Nr)
    dth = (math.pi / 2) / Nth_hemi
    return courant * 0.5 * dr0 * dth, dr0


def zoom_needed(delta, gamma, delta_anchor=2e-6, zoom_anchor=10.0):
    """Smallest scale ~ delta^gamma, anchored on sphGR: ten-fold regridding sufficed for delta ~ 2e-6 ... 6e-6."""
    return max(1.0, zoom_anchor * (delta_anchor / delta) ** gamma)


def steps(Nr, Nth, rmax_init, zoom, T_early, T_c, mode):
    """Number of time steps of one run.
    mode 'late' : regridding follows the self-similar shrinking; d(steps) = dtau * zoom(tau)/dt0 with zoom ~ 1/(tau*-tau)
                  => (T_c/dt0) * (ln zoom + n_tail), n_tail = 2 for the final dispersal at full zoom.
    mode 'early': the whole critical phase (duration T_crit = 1.5*T_c) is run at the final zoom."""
    d0, _ = dt0(Nr, Nth, rmax_init)
    if mode == "late":
        return T_early / d0 + (T_c / d0) * (math.log(zoom) + 2.0)
    return T_early / d0 + 1.5 * T_c * zoom / d0


def run_seconds(Nr, Nth, nsteps, X, layout):
    """layout 'stock': the nrpy-generated code as it is (2 points in phi, both hemispheres) = 4x the points.
    layout '2d'   : a code holding one phi point and one hemisphere, assumed to have the same per-point cost."""
    pts = Nr * Nth * (4 if layout == "stock" else 1)
    return RK * nsteps * pts / X, pts


def fmt(sec):
    if sec < 90:
        return f"{sec:.0f} s"
    if sec < 5400:
        return f"{sec/60:.0f} min"
    if sec < 48 * 3600:
        return f"{sec/3600:.1f} h"
    return f"{sec/86400:.1f} d"


tiers = {  # name: (Nr, Ntheta per hemisphere, r_max initial, FD order, throughput)
    "R1 128x24, 4th order": (128, 24, 32.0, X4),
    "R2 256x48, 4th order": (256, 48, 32.0, X4),
    "R3 384x96, 8th order (sphGR 2023)": (384, 96, 64.0, X8),
    "R4 640x96, 8th order (sphGR 2026)": (640, 96, 60.0, X8),
}
# Time base in units of the initial wavelength. Anchored on the prototype runs of this session (prototype.md): runs at
# |A-A*|/A* = 0.06-0.3 needed coordinate time 12-20 to be classified, i.e. T_early + 2*T_c = 15 at zoom 1.
# (Central proper time of the accumulation point in the sphGR papers: tau* = 4.3-7.4, with lapse well below 1.)
T_early, T_c = 5.0, 5.0

print(f"throughput used: fd8 {X8:.3g}, fd4 {X4:.3g} 3-D point RHS evaluations / s on 4 threads")
print()
print("== one run: time steps and wall time ==")
print(f"{'tier':36s} {'delta':>7s} {'gamma':>5s} {'zoom':>5s} {'dr_min':>8s} {'steps late..early':>20s} {'2-D code':>18s} {'stock nrpy':>18s}")
table = {}
for name, (Nr, Nth, rmax, X) in tiers.items():
    for delta in (1e-2, 1e-4, 1e-6, 1e-8):
        for gamma in (0.25, 0.37):
            z = zoom_needed(delta, gamma)
            nl = steps(Nr, Nth, rmax, z, T_early, T_c, "late")
            ne = steps(Nr, Nth, rmax, z, T_early, T_c, "early")
            t2l, _ = run_seconds(Nr, Nth, nl, X, "2d")
            t2e, _ = run_seconds(Nr, Nth, ne, X, "2d")
            tsl, _ = run_seconds(Nr, Nth, nl, X, "stock")
            tse, _ = run_seconds(Nr, Nth, ne, X, "stock")
            _, dr0 = dt0(Nr, Nth, rmax)
            table[(name, delta, gamma)] = (z, nl, ne, t2l, t2e, tsl, tse)
            print(f"{name:36s} {delta:7.0e} {gamma:5.2f} {z:5.1f} {dr0/z:8.1e} {nl:9.2e}..{ne:8.2e} {fmt(t2l):>8s}..{fmt(t2e):<8s} {fmt(tsl):>8s}..{fmt(tse):<8s}")
print()
print("== bisection of one family: number of runs and total wall time ==")
print("   bisection from a bracket of relative width 0.3; run k is at depth 0.3/2^k and is given the zoom that depth needs;")
print("   total = sum over runs, times 1.5 for reruns (failed classification, changed resolution).")
print(f"{'tier':36s} {'delta':>7s} {'gamma':>5s} {'runs':>5s} {'2-D code':>20s} {'stock nrpy':>20s}")
for name, (Nr, Nth, rmax, X) in tiers.items():
    for delta in (1e-2, 1e-4, 1e-6):
        for gamma in (0.25, 0.37):
            nruns = math.ceil(math.log2(0.3 / delta))
            tot = {"2l": 0.0, "2e": 0.0, "sl": 0.0, "se": 0.0}
            for k in range(1, nruns + 1):
                dk = 0.3 / 2**k
                z = zoom_needed(dk, gamma)
                nl = steps(Nr, Nth, rmax, z, T_early, T_c, "late")
                ne = steps(Nr, Nth, rmax, z, T_early, T_c, "early")
                tot["2l"] += run_seconds(Nr, Nth, nl, X, "2d")[0]
                tot["2e"] += run_seconds(Nr, Nth, ne, X, "2d")[0]
                tot["sl"] += run_seconds(Nr, Nth, nl, X, "stock")[0]
                tot["se"] += run_seconds(Nr, Nth, ne, X, "stock")[0]
            f = 1.5
            print(f"{name:36s} {delta:7.0e} {gamma:5.2f} {nruns:5d} {fmt(f*tot['2l']):>9s}..{fmt(f*tot['2e']):<9s} {fmt(f*tot['sl']):>9s}..{fmt(f*tot['se']):<9s}")
print()
print("== cross-checks ==")
d, dr = dt0(384, 96, 32.0, 4.0, 0.5)
print(f"time-step formula check: Nr=384, 96 theta points over [0,pi], r_max=32, s=4, CFL=0.5 -> dt = 1/{1/(0.5*0.5*dr*math.pi/96):.1f}; the generated code printed dt=1/10007.0")
for label, cpuh in (("prague, 1e4 CPU-hours per run", 1e4), ("bamps 2017, 1e6 core-hours per family", 1e6), ("bamps 2017, 1e7 core-hours per family", 1e7)):
    print(f"{label}: on 4 cores = {cpuh/4:.3g} hours = {cpuh/4/24:.3g} days = {cpuh/4/24/365:.2g} years")
