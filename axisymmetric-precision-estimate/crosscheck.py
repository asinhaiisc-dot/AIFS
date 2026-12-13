#!/usr/bin/env python3
"""Independent Python implementation of every formula and table of axisym_precision_estimate.wl.

Written separately from the Mathematica file (same inputs, formulas re-typed from the derivations, evaluated
with mpmath at 50 digits) and printing its tables in the same layout, so that the two outputs can be
compared line by line:

    python3 crosscheck.py > python_out.txt
    diff <(tables A-I of the Mathematica/Mathics output) <(tables A-I of python_out.txt)

Table J (the one-unstable-mode model) is repeated here with Python floats for machine precision and with
mpmath at a fixed binary precision for 20 and 34 digits.  Machine precision is IEEE arithmetic in both
programs, so that row should agree exactly; the multi-precision rows use mpmath's rounding, which is the
arithmetic Mathics3 uses but not bit-for-bit that of Wolfram's kernel, so there only the level of the floor
(the order of magnitude of kappa) is expected to agree.

Needs: mpmath.
"""
import math
import sys

import mpmath as mp

mp.mp.dps = 50
F = mp.mpf


def Q(a, b=1):
    return F(a) / F(b)


# ---------------------------------------------------------------------------------------------- inputs
families = [
    ("Teukolsky, Abrahams-Evans 1993", Q(37, 100), Q(6, 10), "[LIT] PRL 70, 2980 abstract: 0.37; Delta 0.5-0.6 as quoted in 2305.17171"),
    ("time-asymmetric (TA+), 2021", Q(35, 100), Q(1), "[LIT] 2102.09579: gamma 0.35(3); Delta 0.68,0.98,1.02,1.2"),
    ("Brill A<0 centred, 2021/2023", Q(19, 100), Q(6, 10), "[LIT] 2102.09579: gamma 0.19(3); 2305.17171: Delta ~ 0.6"),
    ("Brill A<0 centred, 2026 fit", Q(23, 100), Q(71, 100), "[LIT] 2607.10843 table of fits: gamma 0.22-0.23, Delta 0.67-0.71"),
    ("time-asymmetric near thr., 2026", Q(51, 100), Q(132, 100), "[LIT] 2607.10843 table of fits, eps < ~3e-5: gamma 0.51(2), Delta 1.1-1.32"),
    ("quadrupole Teukolsky, 2023", Q(25, 100), Q(53, 100), "[LIT] 2303.05530: gamma ~ 0.25, Delta ~ 0.53 (0.42 to 0.75)"),
    ("hexadecapole Teukolsky, 2023", Q(25, 100), Q(1, 10), "[LIT] 2303.05530: Delta ~ 0.1; gamma NOT measured there, 0.25 [ASSUMED]"),
    ("spherical scalar field (reference)", Q(374, 1000), Q(17227, 10000), "[LIT]/[MEAS] gamma 0.374; geometry period 3.4454/2"),
]
eps_targets = [Q(1, 10 ** k) for k in (2, 4, 6, 8, 10, 12)]
echo_targets = [2, 3, 4, 5, 6, 7, 8]
n0_low, n0_high = 0, 3
fp_types = [("single (binary32)", 24), ("double (binary64)", 53), ("x87 extended (80-bit)", 64),
            ("double-double", 106), ("quadruple (binary128)", 113), ("octuple (binary256)", 237)]
kappa_cases = [("0.5 [MEAS scalar, null]", Q(1, 2)), ("1e2 [EST finite diff.]", F(100)),
               ("1e4 [EST pessimistic]", F(10 ** 4)), ("1e6 [LIT belief, spectral]", F(10 ** 6))]
safety = 10
fd_orders = [2, 4, 6, 8]
acc_targets = [Q(1, 100), Q(1, 1000), Q(1, 10000)]
harmonics = 8
spectral_rate = 1
domain_over_L = 16
box_in_features = 4
courant = Q(1, 2)
z0_over_L = Q(1, 10)
spacings_needed = 40


# ---------------------------------------------------------------------------------------------- formatting
def sci(x, d):
    x = F(x)
    ax = abs(x)
    if ax == 0:
        return "0"
    e = int(mp.floor(mp.log10(ax)))
    m = int(mp.nint(ax * F(10) ** (d - e)))
    if m >= 10 ** (d + 1):
        m = int(mp.nint(F(m) / 10))
        e += 1
    if m < 10 ** d:
        m *= 10
        e -= 1
    frac = str(m % 10 ** d).rjust(d, "0")
    return ("-" if x < 0 else "") + str(m // 10 ** d) + ("." + frac if d > 0 else "") + "e" + ("-" if e < 0 else "+") + str(abs(e))


def fix(x, d):
    x = F(x)
    m = int(mp.nint(abs(x) * 10 ** d))
    frac = str(m % 10 ** d).rjust(d, "0")
    return ("-" if x < 0 else "") + str(m // 10 ** d) + ("." + frac if d > 0 else "")


def pad(s, w):
    return s + " " * max(1, w - len(s))


def print_table(title, widths, header, rows):
    print("")
    print(title)
    print("".join(pad(h, w) for h, w in zip(header, widths)))
    print("-" * sum(widths))
    for r in rows:
        print("".join(pad(c, w) for c, w in zip(r, widths)))


# ---------------------------------------------------------------------------------------------- formulas
def scale_ratio(eps, g):            # L / l_min = eps^-gamma
    return mp.exp(g * mp.log(1 / eps))


def scale_decades(eps, g):
    return g * mp.log10(1 / eps)


def curvature_growth(eps, g):       # Kretschmann ~ length^-4
    return mp.exp(4 * g * mp.log(1 / eps))


def echoes_bare(eps, g, dl):
    return g * mp.log(1 / eps) / dl


def echoes(eps, g, dl, n0):
    return max(F(0), echoes_bare(eps, g, dl) - n0)


def eps_for_echoes(n, g, dl, n0):
    return mp.exp(-(n + n0) * dl / g)


def machine_eps(bits):
    return F(2) ** (1 - bits)


def eps_floor(kappa, bits):
    return kappa * machine_eps(bits)


def bits_needed(eps, kappa, s):
    return int(mp.ceil(1 + mp.log(s * kappa / eps, 2)))


def digits_of(bits):
    return (bits - 1) * mp.log10(2)


def smallest_type(eps, kappa, s):
    b = bits_needed(eps, kappa, s)
    for name, bits in fp_types:
        if bits >= b:
            return name
    return "more than octuple"


def kappa_fd(n, dim, m, c, g):
    step = F(1) if m == 0 else 1 + c * F(n) ** (m - 1)
    return step * mp.sqrt(n * g / (2 * c)) * F(n) ** (-F(dim) / 2)


def coordinate_ratio(npf, eps, g):       # x / dx at the collapse centre
    return z0_over_L * npf * scale_ratio(eps, g)


def bits_for_grid(npf, eps, g):
    return int(mp.ceil(1 + mp.log(spacings_needed * coordinate_ratio(npf, eps, g), 2)))


def smallest_type_for_bits(b):
    for name, bits in fp_types:
        if bits >= b:
            return name
    return "more than octuple"


def digits_of_amplitude(eps):
    return int(mp.ceil(mp.log10(1 / eps))) + 1


def id_noise_worst(n, bits):
    return (2 * n / mp.pi) ** 2 * machine_eps(bits)


def id_noise_typical(n, dim, bits):
    return F(n) ** (2 - F(dim) / 2) * machine_eps(bits)


def c_fd(p):
    return F(math.factorial(p // 2)) ** 2 / math.factorial(p + 1)


def ppw_fd(p, a):
    return 2 * mp.pi * (c_fd(p) / a) ** (F(1) / p)


def ppw_spectral(a):
    return mp.pi + mp.log(1 / a) / spectral_rate


def points_per_feature(npw):
    return harmonics * npw


def uniform_points_per_dim(npf, eps, g):
    return npf * domain_over_L * scale_ratio(eps, g)


def amr_levels(eps, g):
    return int(mp.ceil(mp.log(scale_ratio(eps, g), 2))) + int(mp.ceil(mp.log(F(domain_over_L) / box_in_features, 2)))


def amr_points(npf, eps, g, dim):
    return (amr_levels(eps, g) + 1) * (box_in_features * npf) ** dim


def angular_points(npf, z0_over_L, eps, g):
    return (mp.pi / 2) * z0_over_L * npf * scale_ratio(eps, g)


# ---------------------------------------------------------------------------------------------- tables A-I
def tables():
    print("axisym_precision_estimate.wl   (tables A to I: formulas; table J: numerical experiment)")
    print_table("TABLE A. Families used (gamma, period Delta of the geometry, period Delta/gamma of the wiggle in ln eps)",
                [38, 8, 9, 10, 60], ["family", "gamma", "Delta", "wiggle", "source"],
                [[n, fix(g, 3), fix(dl, 4), fix(dl / g, 2), src] for n, g, dl, src in families])
    reported = [("TA+ 2102.09579", Q(3, 10 ** 7), Q(35, 100), Q(1), "5"),
                ("Brill A<0 2102.09579", Q(23, 10 ** 6), Q(19, 100), Q(55, 100), "4"),
                ("quadrupole 2303.05530", Q(6, 10 ** 6), Q(25, 100), Q(53, 100), "2 or 3"),
                ("scalar, double [MEAS]", Q(125, 10 ** 18), Q(374, 1000), Q(17227, 10000), "9 or 10 field extrema")]
    print_table("TABLE B. Echo formula against reported echo counts  (bare = gamma ln(1/eps)/Delta)",
                [26, 11, 8, 8, 8, 24], ["case", "eps", "gamma", "Delta", "bare", "reported"],
                [[n, sci(e, 2), fix(g, 3), fix(dl, 3), fix(echoes_bare(e, g, dl), 1), rep] for n, e, g, dl, rep in reported])
    for n, g, dl, _ in families:
        print_table("TABLE C. Fine-tuning eps -> scales and echoes.   Family: " + n + "  (gamma = " + fix(g, 3) + ", Delta = " + fix(dl, 3) + ")",
                    [9, 12, 12, 14, 12, 12], ["eps", "decades", "L/l_min", "curv. growth", "echoes n0=0", "echoes n0=3"],
                    [[sci(e, 0), fix(scale_decades(e, g), 2), sci(scale_ratio(e, g), 2), sci(curvature_growth(e, g), 1),
                      fix(echoes(e, g, dl, n0_low), 1), fix(echoes(e, g, dl, n0_high), 1)] for e in eps_targets])
    for n0 in (n0_low, n0_high):
        print_table("TABLE D. eps needed to see N echoes, n0 = " + str(n0) + " echoes lost to the approach",
                    [38] + [10] * len(echo_targets), ["family"] + ["N=" + str(k) for k in echo_targets],
                    [[n] + [sci(eps_for_echoes(k, g, dl, n0), 1) for k in echo_targets] for n, g, dl, _ in families])
    print_table("TABLE E1. Round-off floor eps_floor = kappa * machine epsilon, per type",
                [26, 6, 9, 11] + [28] * len(kappa_cases),
                ["type", "bits", "digits", "mach. eps"] + ["floor, kappa=" + k for k, _ in kappa_cases],
                [[t, str(b), fix(digits_of(b), 1), sci(machine_eps(b), 2)] + [sci(eps_floor(kv, b), 1) for _, kv in kappa_cases] for t, b in fp_types])
    print_table("TABLE E2. Smallest floating-point type for a target eps (safety factor " + str(safety) + "): bits needed, type",
                [9] + [32] * len(kappa_cases), ["eps"] + ["kappa=" + k for k, _ in kappa_cases],
                [[sci(e, 0)] + [str(bits_needed(e, kv, safety)) + " bits: " + smallest_type(e, kv, safety) for _, kv in kappa_cases] for e in eps_targets])
    g37 = Q(37, 100)
    print_table("TABLE E3. The kappa model of section 3.4 (order of magnitude), Courant factor 1/2, gamma = 0.37",
                [40, 10, 10, 10], ["scheme", "n=100", "n=300", "n=1000"],
                [["null scalar code: dim 1, m 0"] + [fix(kappa_fd(n, 1, 0, courant, g37), 2) for n in (100, 300, 1000)],
                 ["first-order system: dim 2, m 1"] + [fix(kappa_fd(n, 2, 1, courant, g37), 2) for n in (100, 300, 1000)],
                 ["BSSN-like: dim 2, m 2"] + [fix(kappa_fd(n, 2, 2, courant, g37), 2) for n in (100, 300, 1000)],
                 ["BSSN-like in 1 dim: dim 1, m 2"] + [fix(kappa_fd(n, 1, 2, courant, g37), 1) for n in (100, 300, 1000)]])
    npf4 = points_per_feature(ppw_fd(4, Q(1, 100)))
    print_table("TABLE E4. Is the finest grid representable?  x/dx for collapse centres at z0 = " + fix(z0_over_L, 2) + " L, " + fix(npf4, 0) +
                " points per smallest echo; bits needed (" + str(spacings_needed) + " number spacings per grid spacing)",
                [9, 44, 44, 44], ["eps", "gamma = 0.19", "gamma = 0.37", "gamma = 0.51"],
                [[sci(e, 0)] + [sci(coordinate_ratio(npf4, e, g), 1) + ", " + str(bits_for_grid(npf4, e, g)) + " bits: " +
                                smallest_type_for_bits(bits_for_grid(npf4, e, g)) for g in (Q(19, 100), Q(37, 100), Q(51, 100))] for e in eps_targets])
    print_table("TABLE F1. Digits of the amplitude and tolerance of the irregular part of the initial-data error (safety " + str(safety) + ")",
                [9, 22, 26], ["eps", "digits of A needed", "irregular ID error <="],
                [[sci(e, 0), str(digits_of_amplitude(e)), sci(e / safety, 0)] for e in eps_targets])
    print_table("TABLE F2. Rounding noise of a 2D elliptic initial-data solve on n points per dimension (relative)",
                [8, 20, 20, 20, 20], ["n", "double, typical", "double, worst", "quad, typical", "quad, worst"],
                [[str(n), sci(id_noise_typical(n, 2, 53), 1), sci(id_noise_worst(n, 53), 1),
                  sci(id_noise_typical(n, 2, 113), 1), sci(id_noise_worst(n, 113), 1)] for n in (100, 300, 1000, 3000)])
    print_table("TABLE G. Grid points per shortest wavelength (and per smallest echo = " + str(harmonics) +
                " wavelengths) for a relative accuracy a of gamma and Delta",
                [9, 22, 22, 22, 22, 22], ["a"] + ["order " + str(p) for p in fd_orders] + ["spectral"],
                [[sci(a, 0)] + [fix(ppw_fd(p, a), 1) + " (" + fix(points_per_feature(ppw_fd(p, a)), 0) + ")" for p in fd_orders] +
                 [fix(ppw_spectral(a), 1) + " (" + fix(points_per_feature(ppw_spectral(a)), 0) + ")"] for a in acc_targets])
    for g in (Q(19, 100), Q(25, 100), Q(37, 100), Q(51, 100)):
        npf = points_per_feature(ppw_fd(4, Q(1, 100)))
        print_table("TABLE H. Grids for 4th-order differences, a = 1e-2 (" + fix(npf, 0) + " points per smallest echo), gamma = " + fix(g, 2) +
                    "; 2 space dimensions (axisymmetry)",
                    [9, 12, 18, 18, 10, 18, 22],
                    ["eps", "L/l_min", "uniform: pts/dim", "uniform: points", "levels", "adaptive: points", "N_theta if z0=0.1 L"],
                    [[sci(e, 0), sci(scale_ratio(e, g), 1), sci(uniform_points_per_dim(npf, e, g), 1), sci(uniform_points_per_dim(npf, e, g) ** 2, 1),
                      str(amr_levels(e, g)), sci(amr_points(npf, e, g, 2), 1), sci(angular_points(npf, Q(1, 10), e, g), 1)] for e in eps_targets])
    print_table("TABLE I. Truncation error per scale (and normalised constraint violation) allowed for a relative accuracy a of gamma, Delta",
                [9, 34, 46], ["a", "truncation error per feature <=", "points per wavelength: order 2 / 4 / 6 / 8 / spectral"],
                [[sci(a, 0), sci(a, 0), " / ".join([fix(ppw_fd(p, a), 0) for p in fd_orders] + [fix(ppw_spectral(a), 0)])] for a in acc_targets])
    print("")
    print("Threshold amplitude of ONE family from three codes [LIT 2305.17171]: -3.509144, -3.509091, -3.5088.")
    print("  relative spread between the two refined codes: " + sci(Q(3509144 - 3509091, 3509091), 1) +
          ";  to the third: " + sci(Q(3509144 - 3508800, 3509091), 1) +
          ";  best fine-tuning within one code: " + sci(Q(1525, 10 ** 10) / 13008077 * 10 ** 7, 1) + " [LIT 2607.10843]")
    print("  => eps quoted in a paper is relative to that code's own threshold at that resolution.")


# ---------------------------------------------------------------------------------------------- table J
def toy_run(p, c, s, g2, kk, nmax, one, quarter, four):
    """one evolution of the model; all arithmetic in the number type of p"""
    x, y = p, p / 2
    n, out = 0, 0
    while n < nmax and out == 0:
        a = ((x + kk) * (x + kk) - kk * kk) - 2 * kk * x
        b = ((y + kk) * (y + kk) - kk * kk) - 2 * kk * y
        r2 = a + b
        if r2 > four:
            out = 1
        if r2 < quarter:
            out = -1
        f = one + g2 * (r2 - one)
        xn = (c * x - s * y) * f
        y = (s * x + c * y) * f
        x = xn
        n += 1
    return out, n


def toy_experiment(digits, kk, prec_bits=None):
    """digits = 0: Python floats (IEEE double).  Otherwise mpmath at the binary precision mpmath assigns
    to that many decimal digits (or prec_bits if given)."""
    toy_g, toy_h = Q(2), Q(13, 50)
    toy_gamma, toy_delta = toy_h / mp.log(toy_g), 2 * mp.pi * toy_h / mp.atan(Q(4, 3))
    if digits == 0:
        bits_p = 53

        def num(a, b=1):
            return a / b                 # correctly rounded quotient of two integers
    else:
        bits_p = int(mp.ceil(digits * mp.log(10, 2)))
        ctx = mp.mp.clone()
        ctx.prec = prec_bits if prec_bits else mp.libmp.dps_to_prec(digits)

        def num(a, b=1):
            return ctx.mpf(a) / ctx.mpf(b)
    bb = bits_p + 3
    c, s, g2 = num(3, 5), num(4, 5), num(1, 2)
    one, quarter, four = num(1), num(1, 4), num(4)
    e, nb = num(1), 0                    # measured spacing of the working numbers just above 1: 2^-nb
    while nb < 400 and abs((1 + e / 2) - 1) > e / 4:
        e, nb = e / 2, nb + 1
    nmax = int(mp.ceil((bits_p * mp.log(2) + 12) / mp.log(toy_g))) + 40

    def run(m):
        return toy_run(num(m, 2 ** bb), c, s, g2, kk, nmax, one, quarter, four)
    mlo, mhi = (8 * 2 ** bb) // 10, (95 * 2 ** bb) // 100
    while mhi - mlo > 1:
        mm = (mlo + mhi) // 2
        if run(mm)[0] == 1:
            mhi = mm
        else:
            mlo = mm
    jc = int(mp.ceil(mp.log(max(kk * kk, 1), 2))) + (bb - 3) - (nb + 1)
    jlo, jhi = max(0, jc - 6), min(bb - 12, jc + 6)
    dmax = nviol = tests = 0
    low_runs = []
    for j in range(jlo, jhi + 1):
        for k in (0, 2, 4, 6):
            if (2 ** j * (8 + k)) % 8:
                continue                 # not an integer number of grid steps
            d = 2 ** j * (8 + k) // 8
            tests += 2
            rlo, rhi = run(mlo - d), run(mhi + d)
            if rlo[0] == 1:
                nviol += 1
                dmax = max(dmax, d)
            if rhi[0] == -1:
                nviol += 1
                dmax = max(dmax, d)
            if rlo[0] == -1:
                low_runs.append((d, rlo[1]))
    cand = [r for r in low_runs if r[0] >= dmax]
    nlo = cand[0][1] if cand else 0
    pstar = 2 / mp.sqrt(5)
    eps_type = F(2) ** -nb
    floor_eps = max(F(dmax + 1) / 2 ** bb / pstar, eps_type)
    return ["machine (15.95)" if digits == 0 else str(digits), sci(kk * kk, 0), "2^-" + str(nb), sci(Q(mlo, 2 ** bb), 12),
            str(nviol), str(tests), sci(floor_eps, 1), sci(floor_eps / eps_type, 1),
            fix(nlo * toy_h / toy_delta, 1), fix(toy_gamma * mp.log(1 / floor_eps) / toy_delta, 1)]


def table_j():
    rows = [toy_experiment(d, kk) for d in (0, 20, 34) for kk in (0, 1000)]
    print_table("TABLE J. Round-off floor of bisection in the one-unstable-mode model (gamma = 0.375, Delta = 1.762)",
                [18, 8, 12, 24, 8, 8, 12, 12, 10, 18],
                ["digits", "K^2", "eps measured", "threshold found", "wrong", "tests", "eps_floor", "kappa", "echoes", "gamma ln(1/floor)/Delta"], rows)


if __name__ == "__main__":
    tables()
    if "--no-toy" not in sys.argv:
        table_j()
