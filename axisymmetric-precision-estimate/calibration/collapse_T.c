/*
 * collapse_T.c -- the spherical scalar-field collapse code collapse.c (folder choptuik-scaling/code
 * of https://github.com/asinhaiisc-dot/AIFS, Garfinkle-type null-coordinate scheme on a fixed sinh
 * mesh of ingoing rays), made generic in its real-number type so that the round-off floor of the
 * amplitude bisection can be measured as a function of floating-point precision.
 *
 *   compile with  -DPREC=32   float        (24-bit significand,  machine epsilon 2^-23  = 1.19e-7)
 *                 -DPREC=64   double       (53-bit,              2^-52  = 2.22e-16)
 *                 -DPREC=80   long double  (x87, 64-bit,         2^-63  = 1.08e-19)
 *                 -DPREC=128  __float128   (113-bit, software,   2^-112 = 1.93e-34)
 *
 * The algorithm is unchanged from collapse.c (same mesh, same RK4, same 4-point quadrature, same
 * black-hole and dispersal tests).  Changes: every variable and every literal constant is of type
 * REAL (no hidden double arithmetic in the float build, no double-rounded constants in the wide
 * builds); the 5-point Gauss-Legendre rule is computed at start-up instead of typed in to 17 digits;
 * the trace file and the lists of zero crossings are dropped (only their count is kept).
 *
 * Usage: collapse_T p vstar delta vmax N [idmode cfl r0 sigma family]
 *   p is read as a decimal string in 128-bit precision.
 *   idmode 0: p is rounded to REAL and the initial data are computed in REAL
 *             (what a user of that precision actually runs);
 *   idmode 1: the initial data are computed in 128-bit arithmetic from the unrounded p on the REAL
 *             mesh and then rounded to REAL (lets p be varied in steps finer than REAL's last bit).
 * Prints one line of key=value pairs.  Output is a pure function of the arguments.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <quadmath.h>

#ifndef PREC
#define PREC 64
#endif
#if PREC == 32
typedef float REAL;
typedef long double UREAL;
#define F(name) name##f
#define EXPCAP 80
#define TINY 1e-30f
#elif PREC == 64
typedef double REAL;
typedef long double UREAL;
#define F(name) name
#define EXPCAP 600
#define TINY 1e-300
#elif PREC == 80
typedef long double REAL;
typedef long double UREAL;
#define F(name) name##l
#define EXPCAP 600
#define TINY 1e-300L
#elif PREC == 128
typedef __float128 REAL;
typedef __float128 UREAL;
#define F(name) name##q
#define EXPCAP 600
#define TINY 1e-300Q
#else
#error "PREC must be 32, 64, 80 or 128"
#endif
typedef __float128 QUAD;
#define C(x) ((REAL)(x))
#define PI ((REAL)3.14159265358979323846264338327950288419716939937510Q)
#define NA 4            /* number of innermost rays treated with the cubic */

static REAL *W_hb, *W_q, *W_g, *W_gb, *W_w0, *W_w1, *W_w2, *W_w3;
static REAL gx[5], gw[5];      /* 5-point Gauss-Legendre rule on [0,1] */
typedef struct { REAL c0, c1, minratio; int imin; } Diag;

/* integral over [x1,x2] of the parabola through (x0,f0),(x1,f1),(x2,f2) */
static inline REAL pint(REAL x0, REAL x1, REAL x2, REAL f0, REAL f1, REAL f2)
{
    REAL d01 = (f1 - f0) / (x1 - x0), d12 = (f2 - f1) / (x2 - x1);
    REAL dd = (d12 - d01) / (x2 - x0), hh = x2 - x1;
    return hh * C(0.5) * (f1 + f2) - dd * hh * hh * hh / C(6);
}

/* monomial coefficients c[0..3] of the cubic through (x_k, f_k), k = 0..3 */
static void cubic_through(const REAL *x, const REAL *f, REAL *c)
{
    REAL s = x[3];                       /* scale to keep the system well conditioned */
    REAL A[4][5];
    for (int k = 0; k < 4; k++) {
        REAL t = x[k] / s;
        A[k][0] = 1; A[k][1] = t; A[k][2] = t * t; A[k][3] = t * t * t; A[k][4] = f[k];
    }
    for (int j = 0; j < 4; j++) {
        int piv = j;
        for (int k = j + 1; k < 4; k++) if (F(fabs)(A[k][j]) > F(fabs)(A[piv][j])) piv = k;
        if (piv != j) for (int m = 0; m < 5; m++) { REAL t = A[j][m]; A[j][m] = A[piv][m]; A[piv][m] = t; }
        for (int k = j + 1; k < 4; k++) {
            REAL fct = A[k][j] / A[j][j];
            for (int m = j; m < 5; m++) A[k][m] -= fct * A[j][m];
        }
    }
    for (int j = 3; j >= 0; j--) {
        REAL t = A[j][4];
        for (int m = j + 1; m < 4; m++) t -= A[j][m] * c[m];
        c[j] = t / A[j][j];
    }
    c[1] /= s; c[2] /= s * s; c[3] /= s * s * s;
}

static void rhs(int n, const REAL *r, const REAL *h, REAL *dr, REAL *dh, Diag *D)
{
    /* ---- innermost NA rays: exact cubic h = c0 + c1 r + c2 r^2 + c3 r^3 ---- */
    REAL c[4];
    cubic_through(r, h, c);
    REAL w0 = C(0.5) * c[1], w1 = C(2) / C(3) * c[2], w2 = C(0.75) * c[3];   /* (h - hbar)/r = w0 + w1 r + w2 r^2 */
    REAL a0 = w0 * w0, a1 = 2 * w0 * w1, a2 = w1 * w1 + 2 * w0 * w2, a3 = 2 * w1 * w2, a4 = w2 * w2;
    REAL Ih = 0, Iq = 0, Ig = 0;
    for (int i = 0; i < NA; i++) {
        REAL x = r[i];
        REAL w = w0 + x * (w1 + x * w2);
        Ih = x * (c[0] + x * (c[1] / 2 + x * (c[2] / 3 + x * c[3] / 4)));
        Iq = x * x * (a0 / 2 + x * (a1 / 3 + x * (a2 / 4 + x * (a3 / 5 + x * a4 / 6))));
        REAL g = F(exp)(4 * PI * Iq), gb = 0;
        for (int k = 0; k < 5; k++) {
            REAL y = x * gx[k];
            gb += gw[k] * F(exp)(4 * PI * y * y * (a0 / 2 + y * (a1 / 3 + y * (a2 / 4 + y * (a3 / 5 + y * a4 / 6)))));
        }
        Ig = gb * x;
        W_hb[i] = c[0] + x * (c[1] / 2 + x * (c[2] / 3 + x * c[3] / 4));
        W_q[i] = x * w * w;
        W_g[i] = g;
        W_gb[i] = gb;
        dr[i] = -C(0.5) * gb;
        dh[i] = C(0.5) * (g - gb) * w;
    }
    /* ---- weights of the 4-point rule for each interval [r_{i-1}, r_i] ---- */
    for (int i = NA; i < n - 1; i++) {
        REAL h0 = r[i - 1] - r[i - 2], h1 = r[i] - r[i - 1], h2 = r[i + 1] - r[i];
        REAL H = h0 + h1 + h2, h13 = h1 * h1 * h1;
        REAL A = -h13 / C(6), B = -h13 * (h1 / C(12) + h0 / C(6));
        REAL al = (A - B / H) / (h0 + h1), be = (B / H) / (h1 + h2);
        W_w0[i] = al / h0;
        W_w1[i] = C(0.5) * h1 - (al - be) / h1 - al / h0;
        W_w2[i] = C(0.5) * h1 + (al - be) / h1 - be / h2;
        W_w3[i] = be / h2;
    }
    int last = n - 1;
    /* ---- pass 1: hbar and q ---- */
    for (int i = NA; i < last; i++) {
        Ih += W_w0[i] * h[i - 2] + W_w1[i] * h[i - 1] + W_w2[i] * h[i] + W_w3[i] * h[i + 1];
        REAL hb = Ih / r[i], d = h[i] - hb;
        W_hb[i] = hb; W_q[i] = d * d / r[i];
    }
    Ih += pint(r[last - 2], r[last - 1], r[last], h[last - 2], h[last - 1], h[last]);
    { REAL hb = Ih / r[last], d = h[last] - hb; W_hb[last] = hb; W_q[last] = d * d / r[last]; }
    /* ---- pass 2: g ---- */
    for (int i = NA; i < last; i++) {
        Iq += W_w0[i] * W_q[i - 2] + W_w1[i] * W_q[i - 1] + W_w2[i] * W_q[i] + W_w3[i] * W_q[i + 1];
        REAL e = 4 * PI * Iq; if (e > EXPCAP) e = EXPCAP;
        W_g[i] = F(exp)(e);
    }
    Iq += pint(r[last - 2], r[last - 1], r[last], W_q[last - 2], W_q[last - 1], W_q[last]);
    { REAL e = 4 * PI * Iq; if (e > EXPCAP) e = EXPCAP; W_g[last] = F(exp)(e); }
    /* ---- pass 3: gbar and the right-hand sides ---- */
    REAL minratio = 1; int imin = 0;
    for (int i = NA; i < n; i++) {
        if (i < last) Ig += W_w0[i] * W_g[i - 2] + W_w1[i] * W_g[i - 1] + W_w2[i] * W_g[i] + W_w3[i] * W_g[i + 1];
        else Ig += pint(r[i - 2], r[i - 1], r[i], W_g[i - 2], W_g[i - 1], W_g[i]);
        REAL gb = Ig / r[i], g = W_g[i];
        W_gb[i] = gb;
        dr[i] = -C(0.5) * gb;
        dh[i] = C(0.5) * (g - gb) * (h[i] - W_hb[i]) / r[i];
        REAL ratio = gb / g;
        if (ratio < minratio) { minratio = ratio; imin = i; }
    }
    D->c0 = c[0]; D->c1 = c[1]; D->minratio = minratio; D->imin = imin;
}

int main(int argc, char **argv)
{
    if (argc < 6) {
        fprintf(stderr, "usage: %s p vstar delta vmax N [idmode cfl r0 sigma family]\n", argv[0]);
        return 2;
    }
    QUAD pq = strtoflt128(argv[1], NULL);
    REAL p = (REAL)pq, vstar = (REAL)strtoflt128(argv[2], NULL), delta = (REAL)strtoflt128(argv[3], NULL);
    REAL vmax = (REAL)strtoflt128(argv[4], NULL);
    int N = atoi(argv[5]);
    int idmode = argc > 6 ? atoi(argv[6]) : 0;
    REAL cfl = argc > 7 ? (REAL)strtoflt128(argv[7], NULL) : C(0.5);
    REAL r0 = argc > 8 ? (REAL)strtoflt128(argv[8], NULL) : C(3);
    REAL sig = argc > 9 ? (REAL)strtoflt128(argv[9], NULL) : C(1);
    int family = argc > 10 ? atoi(argv[10]) : 0;
    const REAL eps_bh = C(0.02);        /* black hole: min over rays of gbar/g fell below this */
    const REAL eps_g = C(0.25);         /* step limit from the redshift: dt <= eps_g * 2 r/(g - gbar) */
    const REAL disp_frac = C(0.02);     /* dispersal: max 2m/r fell below this fraction of its running maximum */

    /* 5-point Gauss-Legendre rule on [0,1], exact expressions */
    {
        REAL s107 = F(sqrt)(C(10) / C(7)), s70 = F(sqrt)(C(70));
        REAL t1 = F(sqrt)(5 - 2 * s107) / 3, t2 = F(sqrt)(5 + 2 * s107) / 3;
        REAL wa = (322 + 13 * s70) / 900, wb = (322 - 13 * s70) / 900, wc = C(128) / C(225);
        gx[0] = (1 - t2) / 2; gx[1] = (1 - t1) / 2; gx[2] = C(0.5); gx[3] = (1 + t1) / 2; gx[4] = (1 + t2) / 2;
        gw[0] = wb / 2; gw[1] = wa / 2; gw[2] = wc / 2; gw[3] = wa / 2; gw[4] = wb / 2;
    }

    size_t sz = (size_t)(N + 8) * sizeof(REAL);
    REAL *R = malloc(sz), *Hh = malloc(sz), *V = malloc(sz), *rt = malloc(sz), *ht = malloc(sz);
    REAL *k1r = malloc(sz), *k1h = malloc(sz), *k2r = malloc(sz), *k2h = malloc(sz);
    REAL *k3r = malloc(sz), *k3h = malloc(sz), *k4r = malloc(sz), *k4h = malloc(sz);
    W_hb = malloc(sz); W_q = malloc(sz); W_g = malloc(sz); W_gb = malloc(sz);
    W_w0 = malloc(sz); W_w1 = malloc(sz); W_w2 = malloc(sz); W_w3 = malloc(sz);

    /* sinh mesh in the ray label v, from v > 0 to vmax */
    REAL xlo = F(asinh)((0 - vstar) / delta), xhi = F(asinh)((vmax - vstar) / delta);
    for (int i = 0; i < N; i++) {
        REAL xi = xlo + (xhi - xlo) * (i + 1) / N;
        REAL x = vstar + delta * F(sinh)(xi);
        R[i] = V[i] = x;
        if (idmode == 0) {
            REAL y = (x - r0) / sig;
            if (family == 0)    /* phi = p r^2 exp(-((r-r0)/sigma)^2) on the cone u = 0;  h = d(r phi)/dr */
                Hh[i] = p * F(exp)(-y * y) * (3 * x * x - 2 * x * x * x * y / sig);
            else {              /* phi = (p/2) (1 - tanh((r-r0)/sigma)): a kink instead of a bump */
                REAL th = F(tanh)(y);
                Hh[i] = C(0.5) * p * (1 - th) - C(0.5) * p * x * (1 - th * th) / sig;
            }
        } else {                /* same formulas in 128-bit arithmetic from the unrounded p, then rounded */
            QUAD xq = x, yq = (xq - (QUAD)r0) / (QUAD)sig;
            if (family == 0)
                Hh[i] = (REAL)(pq * expq(-yq * yq) * (3 * xq * xq - 2 * xq * xq * xq * yq / (QUAD)sig));
            else {
                QUAD th = tanhq(yq);
                Hh[i] = (REAL)(0.5Q * pq * (1 - th) - 0.5Q * pq * xq * (1 - th * th) / (QUAD)sig);
            }
        }
    }
    REAL *r = R, *h = Hh, *v = V;
    int n = N;
    UREAL u = 0;
    long steps = 0;
    REAL max2m_hist = 0, M = 0;
    /* running maximum of |c1| with parabolic refinement through three samples */
    REAL maxc1 = 0;
    REAL pa[3] = {0, 0, 0}; UREAL pu[3] = {0, 0, 0};
    REAL prev_c1 = 0;
    int nz1 = 0;
    const char *outcome = "UNDECIDED";
    Diag D, Dd;

    for (;;) {
        rhs(n, r, h, k1r, k1h, &D);
        REAL max2m = 1 - D.minratio;
        if (max2m > max2m_hist) max2m_hist = max2m;
        REAL ac1 = F(fabs)(D.c1);
        pa[0] = pa[1]; pa[1] = pa[2]; pa[2] = ac1; pu[0] = pu[1]; pu[1] = pu[2]; pu[2] = u;
        if (ac1 > maxc1) maxc1 = ac1;
        if (steps >= 2 && pa[1] >= pa[0] && pa[1] >= pa[2]) {      /* local maximum at the middle sample */
            REAL x0 = (REAL)(pu[0] - pu[1]), x2 = (REAL)(pu[2] - pu[1]);
            REAL d0 = (pa[0] - pa[1]) / x0, d2 = (pa[2] - pa[1]) / x2;
            REAL cc = (d2 - d0) / (x2 - x0), bb = d0 - cc * x0;
            if (cc < 0) {
                REAL xm = -bb / (2 * cc), pk = pa[1] + bb * xm + cc * xm * xm;
                if (pk > maxc1 && xm > x0 && xm < x2) maxc1 = pk;
            }
        }
        if (steps > 0 && prev_c1 * D.c1 < 0) nz1++;      /* an extremum of the central field: half an echo */
        prev_c1 = D.c1;

        if (!(D.minratio == D.minratio) || D.minratio < eps_bh) { outcome = "BH"; M = C(0.5) * r[D.imin]; break; }
        if (max2m < disp_frac * max2m_hist && ac1 < disp_frac * maxc1) { outcome = "DISPERSE"; break; }
        if (n < NA + 6) { outcome = "DISPERSE"; break; }             /* all rays reached the centre */
        if (steps > 400000000L) { outcome = "ABORT"; break; }

        REAL dt = cfl * 2 * (r[1] - r[0]);
        REAL dt2 = cfl * 2 * (r[2] - r[1]); if (dt2 < dt) dt = dt2;
        for (int i = NA; i < n; i++) {
            REAL lim = eps_g * 2 * r[i] / (W_g[i] - W_gb[i] + TINY);
            if (lim < dt) dt = lim;
        }
        if (!(dt > 0)) { outcome = "BH"; M = C(0.5) * r[D.imin]; break; }

        for (int i = 0; i < n; i++) { rt[i] = r[i] + C(0.5) * dt * k1r[i]; ht[i] = h[i] + C(0.5) * dt * k1h[i]; }
        rhs(n, rt, ht, k2r, k2h, &Dd);
        for (int i = 0; i < n; i++) { rt[i] = r[i] + C(0.5) * dt * k2r[i]; ht[i] = h[i] + C(0.5) * dt * k2h[i]; }
        rhs(n, rt, ht, k3r, k3h, &Dd);
        for (int i = 0; i < n; i++) { rt[i] = r[i] + dt * k3r[i]; ht[i] = h[i] + dt * k3h[i]; }
        rhs(n, rt, ht, k4r, k4h, &Dd);
        for (int i = 0; i < n; i++) {
            r[i] += dt / 6 * (k1r[i] + 2 * k2r[i] + 2 * k3r[i] + k4r[i]);
            h[i] += dt / 6 * (k1h[i] + 2 * k2h[i] + 2 * k3h[i] + k4h[i]);
        }
        u += dt; steps++;
        while (n > 0 && r[0] <= 0) { r++; h++; v++; n--; }          /* rays that reached the centre */
    }
    char bp[64], bm[64], bu[64], bM[64], b2[64];
    quadmath_snprintf(bp, sizeof bp, "%.36Qe", idmode ? pq : (QUAD)p);
    quadmath_snprintf(bm, sizeof bm, "%.33Qe", (QUAD)maxc1);
    quadmath_snprintf(bu, sizeof bu, "%.20Qe", (QUAD)u);
    quadmath_snprintf(bM, sizeof bM, "%.9Qe", (QUAD)M);
    quadmath_snprintf(b2, sizeof b2, "%.6Qe", (QUAD)max2m_hist);
    printf("outcome=%s prec=%d idmode=%d p=%s N=%d M=%s maxc1=%s u_end=%s n_end=%d max2m_hist=%s steps=%ld nz1=%d\n",
           outcome, PREC, idmode, bp, N, bM, bm, bu, n, b2, steps, nz1);
    return 0;
}
