#!/usr/bin/env python3
"""Fit the scaling law and the echoing period from data/*.csv and draw the two figures.

Writes figures/fig_scalar.pdf (computed here), figures/fig_fluid.pdf (redrawn from
published tables) and review/numbers.tex (the fitted numbers, as LaTeX macros).
Run from anywhere: paths are relative to this file.  Output is deterministic.
"""
import math
import os
from pathlib import Path

import matplotlib
matplotlib.use("pdf")
import matplotlib.pyplot as plt
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.optimize import minimize_scalar

ROOT = Path(__file__).resolve().parent.parent
DATA, FIG, REVIEW = ROOT / "data", ROOT / "figures", ROOT / "review"
BLUE, ORANGE, INK, MUTED, GRID = "#257de0", "#f47230", "#191919", "#6b6b6b", "#e7e7e7"

plt.rcParams.update({
    "font.family": "STIXGeneral", "mathtext.fontset": "stix", "font.size": 8,
    "axes.linewidth": 0.5, "axes.edgecolor": "#8a8a8a", "axes.labelcolor": INK,
    "xtick.color": INK, "ytick.color": INK, "xtick.major.width": 0.5, "ytick.major.width": 0.5,
    "xtick.major.size": 2.5, "ytick.major.size": 2.5, "axes.spines.top": False, "axes.spines.right": False,
    "pdf.fonttype": 42, "svg.hashsalt": "choptuik", "axes.titlesize": 8, "axes.titlepad": 4,
})
META = {"CreationDate": None, "ModDate": None, "Producer": "matplotlib", "Creator": "make_figures.py"}


def read_csv(name):
    rows = [l.strip().split(",") for l in open(DATA / name) if l.strip() and not l.startswith("#")]
    return rows[0], rows[1:]


# ---------------------------------------------------------------- scaling law
FIT_LO, FIT_HI, NHARM = -28.0, -10.0, 8          # fit window in x = ln((p*-p)/p*), number of Fourier harmonics
PSTAR_ULPS = 3.0     # by how many last-bit units the threshold of the scaling law may differ from the outcome threshold


def fit_scaling(x, y, lo=FIT_LO, hi=FIT_HI, nharm=NHARM):
    """Least squares for y = a - 2 gamma x + F(x), F a Fourier series of free period.
    Nothing is taken from the literature: the period is searched over the whole range 2..12."""
    m = (x >= lo) & (x <= hi)
    xs, ys = x[m], y[m]

    def linear(period):
        cols = [np.ones_like(xs), xs]
        for k in range(1, nharm + 1):
            cols += [np.cos(2 * np.pi * k * xs / period), np.sin(2 * np.pi * k * xs / period)]
        mat = np.vstack(cols).T
        coef = np.linalg.lstsq(mat, ys, rcond=None)[0]
        return coef, ys - mat @ coef

    def sse(period):
        return float(np.sum(linear(period)[1] ** 2))
    grid = np.arange(2.0, 12.0001, 0.02)
    best = grid[int(np.argmin([sse(q) for q in grid]))]
    res = minimize_scalar(sse, bounds=(best - 0.03, best + 0.03), method="bounded", options={"xatol": 1e-10})
    coef, resid = linear(res.x)
    return {"gamma": -coef[1] / 2, "period": res.x, "delta": -coef[1] * res.x, "coef": coef,
            "rms": float(np.sqrt(np.mean(resid ** 2)))}


def periodic_part(fit, x):
    c, p = fit["coef"], fit["period"]
    out = np.zeros_like(x)
    for k in range(1, (len(c) - 2) // 2 + 1):
        out += c[2 * k] * np.cos(2 * np.pi * k * x / p) + c[2 * k + 1] * np.sin(2 * np.pi * k * x / p)
    return out


def shift_estimate(x, y, lo=FIT_LO, hi=FIT_HI):
    """Model-free check: the shift P of x that maps the curve onto itself up to a constant.
    y(x - P) - y(x) = const = 2 gamma P for the exact law; P minimises the scatter of that difference."""
    o = np.argsort(x)
    f = PchipInterpolator(x[o], y[o])
    xs = x[(x >= lo) & (x <= hi)]

    def diff(p):
        pts = xs[xs - p >= lo]
        return f(pts - p) - f(pts)

    def scatter(p):
        return float(np.std(diff(p)))
    grid = np.arange(2.0, 8.0001, 0.01)
    best = grid[int(np.argmin([scatter(q) for q in grid]))]
    res = minimize_scalar(scatter, bounds=(best - 0.02, best + 0.02), method="bounded", options={"xatol": 1e-9})
    d = float(np.mean(diff(res.x)))
    return {"period": res.x, "delta": d, "gamma": d / (2 * res.x), "scatter": scatter(res.x)}


def scaling_numbers(x, y, ulp_rel):
    """Central fit and the changes under (i) other fit windows, (ii) p* moved by PSTAR_ULPS last-bit units."""
    central = fit_scaling(x, y)
    third = (FIT_HI - FIT_LO) / 3
    windows = {"drop the third nearest the threshold": (FIT_LO + third, FIT_HI),
               "drop the third farthest from it": (FIT_LO, FIT_HI - third)}
    for lo in (-29, -28, -26):
        for hi in (-12, -10, -8):
            windows["window %d..%d" % (lo, hi)] = (lo, hi)
    variants = {k: fit_scaling(x, y, lo, hi) for k, (lo, hi) in windows.items()}
    for k in (6, 10):
        variants["%d harmonics" % k] = fit_scaling(x, y, nharm=k)
    # the outcome threshold is known to one last-bit unit, but comparing runs shows that the threshold the
    # scaling law extrapolates to can differ from it by up to about 3 such units (see README): move p* by that
    shifted = [fit_scaling(np.log(np.exp(x) + s * PSTAR_ULPS * ulp_rel), y) for s in (+1, -1)]
    out = {"central": central, "variants": variants, "shift": shift_estimate(x, y)}
    for key in ("gamma", "period", "delta"):
        out[key] = central[key]
        out[key + "_window"] = max(abs(v[key] - central[key]) for v in variants.values())
        out[key + "_pstar"] = max(abs(v[key] - central[key]) for v in shifted)
    return out


# ---------------------------------------------------------------- echoing period
def echo_deltas(times):
    """Successive extrema of the central field are half a period apart in ln(T* - T), so the ratio
    of successive gaps in T is exp(-Delta/2); T* is not needed."""
    return {n: -2 * math.log((times[n] - times[n - 1]) / (times[n - 1] - times[n - 2])) for n in range(2, len(times))}


def plateau(d_sub, d_sup):
    """Indices n whose ratio is clean: the two runs that bracket the threshold still agree (the unstable
    mode has not grown), and the value has stopped drifting (the non-universal start has decayed)."""
    ns = [n for n in sorted(d_sub) if n in d_sup and abs(d_sub[n] - d_sup[n]) < 3e-4]
    while len(ns) > 1 and abs(d_sub[ns[0]] - d_sub[ns[1]]) > 1e-3:
        ns = ns[1:]
    return ns


def echo_numbers(sub, sup):
    d_sub, d_sup = echo_deltas(sub), echo_deltas(sup)
    ns = plateau(d_sub, d_sup)
    vals = [d_sub[n] for n in ns] + [d_sup[n] for n in ns]
    mean = sum(vals) / len(vals)
    return {"delta": mean, "spread": max(abs(v - mean) for v in vals), "used": ns, "sub": d_sub, "super": d_sup,
            "n_extrema": len(sub)}


def rounded(value, err):
    """value(err) with the error rounded up to one significant digit."""
    digits = -int(math.floor(math.log10(err)))
    e = math.ceil(err * 10 ** digits - 1e-9)
    if e == 10:
        digits, e = digits - 1, 1
    return "%.*f(%d)" % (digits, value, e)


def load_all():
    """Everything the figures and the quoted numbers need, from data/*.csv."""
    head = open(DATA / "scan.csv").readline()
    lo, hi = [float(t) for t in head.split("p* between")[1].replace("and", " ").split()]
    _, rows = read_csv("scan.csv")
    arr = np.array(rows, dtype=float)
    x, y = arr[:, 0], arr[:, 1]
    num = scaling_numbers(x, y, (hi - lo) / lo)
    ext = read_csv("extrema.csv")[1]
    echo = echo_numbers([float(r[2]) for r in ext if r[0] == "sub"], [float(r[2]) for r in ext if r[0] == "super"])
    # comparison between runs (other resolutions, halved time step, second family): written by code/checks.py
    hdr, crows = read_csv("checks.csv")
    checks = [dict(zip(hdr, r)) for r in crows]
    main = next(c for c in checks if c["role"] == "main")
    same = [c for c in checks if c["family"] == main["family"] and c["role"] != "main"]
    second = next(c for c in checks if c["role"] == "second family")
    # Quoted uncertainty: the separate changes added linearly (they are systematic, not independent noise),
    # then rounded up to one digit.  Differences read from checks.csv are known only to the rounding of that
    # table, so each counts as at least one unit of its last digit: a bar is never tighter than its inputs.
    unit = {"gamma": 1e-5, "period": 1e-4, "delta": 1e-4, "delta_echo": 1e-5}
    for key in ("gamma", "period", "delta"):
        num[key + "_resolution"] = max(unit[key], max(abs(float(c[key]) - float(main[key])) for c in same))
        num[key + "_family"] = max(unit[key], abs(float(second[key]) - float(main[key])))
        num[key + "_err"] = num[key + "_window"] + num[key + "_pstar"] + num[key + "_resolution"] + num[key + "_family"]
    echo["resolution"] = max(unit["delta_echo"], max(abs(float(c["delta_echo"]) - float(main["delta_echo"])) for c in same))
    echo["family"] = max(unit["delta_echo"], abs(float(second["delta_echo"]) - float(main["delta_echo"])))
    echo["err"] = echo["spread"] + echo["resolution"] + echo["family"]
    return x, y, num, echo, checks, main, (lo, hi)


# ---------------------------------------------------------------- figure 1 (computed here)
def figure_scalar(x, y, num, echo):
    fit = num["central"]
    _, erows = read_csv("echo.csv")
    e = np.array(erows, dtype=float)

    fig, axs = plt.subplots(1, 3, figsize=(7.0, 2.2), gridspec_kw={"width_ratios": [1.0, 1.15, 1.25]})
    a0, a1 = fit["coef"][0], fit["coef"][1]

    ax = axs[0]
    xx = np.array([-31.0, -1.5])
    ax.plot(xx, a0 + a1 * xx, color=MUTED, lw=0.8, dashes=(4, 2.5), zorder=1)
    ax.plot(x, y, ls="none", marker="o", ms=1.9, mfc=BLUE, mec="none", zorder=2)
    ax.set_xlabel(r"$\ln[(p_*-p)/p_*]$")
    ax.set_ylabel(r"$\ln R_{\max}$")
    ax.set_xlim(-32, -1)
    ax.set_xticks([-30, -20, -10])
    ax.text(-18.5, a0 + a1 * -18.5 + 3.2, "straight line:\nslope $-2\\gamma$,\n$\\gamma = %s$" % rounded(num["gamma"], num["gamma_err"]),
            color=INK, ha="left", va="bottom", fontsize=7.5, linespacing=1.15)
    ax.set_title("(a) curvature scaling", loc="left")

    ax = axs[1]
    xf = np.linspace(FIT_LO, FIT_HI, 1500)
    ax.axhline(0, color=GRID, lw=0.6, zorder=0)
    ax.plot(xf, periodic_part(fit, xf), color=MUTED, lw=0.8, zorder=1)
    ax.plot(x, y - (a0 + a1 * x), ls="none", marker="o", ms=1.9, mfc=BLUE, mec="none", zorder=2)
    ax.axvspan(FIT_LO, FIT_HI, ymin=0, ymax=0.03, color=MUTED, lw=0)       # the fit window
    ax.text(0.5 * (FIT_LO + FIT_HI), -0.555, "fit window", fontsize=6.5, color=MUTED, ha="center", va="bottom")
    ax.set_xlim(-32, -1)
    ax.set_ylim(-0.62, 0.62)
    ax.set_xticks([-30, -20, -10])
    ax.set_xlabel(r"$\ln[(p_*-p)/p_*]$")
    ax.set_ylabel(r"$\ln R_{\max}$ minus straight line")
    # one period, between two successive maxima of the fitted periodic function
    xm = xf[np.argmax(np.where((xf > -22) & (xf < -16), periodic_part(fit, xf), -9))]
    ax.annotate("", xy=(xm - fit["period"], 0.47), xytext=(xm, 0.47),
                arrowprops=dict(arrowstyle="<->", color=INK, lw=0.6, shrinkA=0, shrinkB=0))
    ax.text(xm - fit["period"] / 2, 0.50, "period $%s$" % rounded(num["period"], num["period_err"]),
            ha="center", va="bottom", color=INK, fontsize=7.5)
    ax.set_title("(b) fine structure", loc="left")

    ax = axs[2]
    ax.axhline(0, color=GRID, lw=0.6, zorder=0)
    ax.plot(e[:, 0], e[:, 1], color=BLUE, lw=1.0)
    ax.set_xlim(-1.2, 13.8)
    ax.set_ylim(-1.2, 1.45)
    ax.set_xticks([0, 4, 8, 12])
    ax.set_xlabel(r"$\tau=-\ln(T_*-T)$")
    ax.set_ylabel(r"$(T_*-T)\,\partial_T\phi$ at $r=0$")
    # one echoing period between two successive maxima
    msk = (e[:, 0] > 3.5) & (e[:, 0] < 4.5)
    t0 = e[msk, 0][np.argmax(e[msk, 1])]
    ax.annotate("", xy=(t0, 1.12), xytext=(t0 + echo["delta"], 1.12),
                arrowprops=dict(arrowstyle="<->", color=INK, lw=0.6, shrinkA=0, shrinkB=0))
    ax.text(t0 + echo["delta"] / 2, 1.16, r"$\Delta = %s$" % rounded(echo["delta"], echo["err"]),
            ha="center", va="bottom", color=INK, fontsize=7.5)
    ax.set_title("(c) echoing of the best-tuned run", loc="left")

    fig.subplots_adjust(left=0.065, right=0.995, bottom=0.2, top=0.9, wspace=0.42)
    fig.savefig(FIG / "fig_scalar.pdf", metadata=META)
    plt.close(fig)


# ---------------------------------------------------------------- figure 2 (literature)
def figure_fluid():
    _, rows = read_csv("fluid_gamma.csv")
    km = np.array([[float(r[1]), float(r[3])] for r in rows if r[0] == "maison"])
    kn = np.array([[float(r[1]), float(r[3])] for r in rows if r[0] == "neilsen_choptuik"])
    fig, ax = plt.subplots(figsize=(3.4, 2.35))
    # stability of the spherical critical solution against non-spherical modes (Gundlach 2002)
    for lo, hi, shade in ((0, 1 / 9, "#f1f1f1"), (0.49, 1.0, "#f1f1f1")):
        ax.axvspan(lo, hi, color=shade, lw=0, zorder=0)
    ax.plot(km[:, 0], km[:, 1], color=BLUE, lw=1.0, marker="o", ms=2.8, mfc=BLUE, mec="white", mew=0.4, zorder=3,
            label="perturbation theory (Maison 1996)")
    ax.plot(kn[:, 0], kn[:, 1], ls="none", marker="s", ms=3.6, mfc="none", mec=ORANGE, mew=0.9, zorder=2,
            label="time evolutions (Neilsen & Choptuik 2000)")
    ax.set_xlim(0, 1.03)
    ax.set_ylim(0, 1.08)
    ax.set_xlabel(r"equation of state parameter $k$  ($P=k\rho$)")
    ax.set_ylabel(r"critical exponent $\gamma$")
    ax.annotate("radiation fluid: $k=1/3$, $\\gamma=0.3558$", xy=(1 / 3, 0.3558), xytext=(0.41, 0.265),
                fontsize=7, color=INK, ha="left", va="center",
                arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.5, shrinkA=1, shrinkB=2.5))
    ax.text(0.055, 1.045, "one\n$\\ell=1$\nmode\ngrows", fontsize=6.3, color=MUTED, ha="center", va="top", linespacing=1.0)
    ax.text(0.30, 1.045, "non-spherical modes decay", fontsize=6.3, color=MUTED, ha="center", va="top")
    ax.text(0.745, 1.045, "several non-spherical\nmodes grow", fontsize=6.3, color=MUTED, ha="center", va="top", linespacing=1.0)
    ax.legend(loc="lower right", frameon=False, fontsize=6.8, handlelength=1.6, borderaxespad=0.2, labelspacing=0.3)
    fig.subplots_adjust(left=0.125, right=0.99, bottom=0.165, top=0.985)
    fig.savefig(FIG / "fig_fluid.pdf", metadata=META)
    plt.close(fig)


def main():
    os.environ.setdefault("SOURCE_DATE_EPOCH", "0")
    x, y, num, echo, checks, main_run, (lo, hi) = load_all()
    figure_scalar(x, y, num, echo)
    figure_fluid()
    second = next(c for c in checks if c["role"] == "second family")
    coarse = [c for c in checks if c["family"] == main_run["family"] and c["role"] == "resolution"]
    macros = {
        "gammafit": rounded(num["gamma"], num["gamma_err"]),
        "periodfit": rounded(num["period"], num["period_err"]),
        "deltascaling": rounded(num["delta"], num["delta_err"]),
        "deltaecho": rounded(echo["delta"], echo["err"]),
        "nraysmain": "%d" % int(main_run["rays"]),
        "nraysmin": "%d" % min(int(c["rays"]) for c in coarse),
        "nraysmax": "%d" % max(int(c["rays"]) for c in coarse + [main_run]),
        "nextrema": "%d" % echo["n_extrema"],
        "gammasecond": "%.4f" % float(second["gamma"]),
        "deltasecond": "%.4f" % float(second["delta_echo"]),
    }
    with open(REVIEW / "numbers.tex", "w") as f:
        f.write("% written by figures/make_figures.py from data/*.csv -- do not edit\n")
        for k, v in macros.items():
            f.write("\\newcommand{\\%s}{%s}\n" % (k, v))
    print("p* between %r and %r (neighbouring doubles: %s)" % (lo, hi, math.nextafter(lo, 1.0) == hi))
    for key, name in (("gamma", "gamma"), ("period", "period of the fine structure"), ("delta", "2 gamma period")):
        print("%-28s = %.5f   windows %.1e  p* %.1e  resolution %.1e  second family %.1e  -> sum %.2e" % (
            name, num[key], num[key + "_window"], num[key + "_pstar"], num[key + "_resolution"], num[key + "_family"],
            num[key + "_err"]))
    for k, v in num["variants"].items():
        print("    %-38s gamma %.5f  period %.4f  rms %.4f" % (k, v["gamma"], v["period"], v["rms"]))
    sh = num["shift"]
    print("shift estimate (no fitted shape): period %.4f, Delta %.4f, gamma %.5f, scatter %.4f" % (
        sh["period"], sh["delta"], sh["gamma"], sh["scatter"]))
    print("Delta from echo ratios = %.5f (extrema %s), spread %.1e, resolution %.1e, second family %.1e -> sum %.2e" % (
        echo["delta"], echo["used"], echo["spread"], echo["resolution"], echo["family"], echo["err"]))
    print("   per extremum, last dispersing run:", " ".join("%d:%.4f" % kv for kv in echo["sub"].items()))
    print("   per extremum, first black-hole run:", " ".join("%d:%.4f" % kv for kv in echo["super"].items()))
    for k, v in macros.items():
        print("  \\%s = %s" % (k, v))


if __name__ == "__main__":
    main()
