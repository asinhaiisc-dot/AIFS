/*
 * collapse.c -- spherically symmetric collapse of a massless scalar field in Christodoulou's
 * null coordinates, evolved along ingoing null rays as in D. Garfinkle, Phys. Rev. D 51, 5558
 * (1995) [arXiv:gr-qc/9412008].
 *
 * Metric  ds^2 = -g gbar du^2 - 2 g du dr + r^2 dOmega^2,  u = proper time at r = 0.
 * Field   phi = hbar,  h = d(r phi)/dr,  hbar = (1/r) int_0^r h dr,
 *         g = exp(4 pi int_0^r (h - hbar)^2 / r dr),  gbar = (1/r) int_0^r g dr;
 *         along each ingoing ray:  dr/du = -gbar/2,  dh/du = (g - gbar)(h - hbar)/(2 r);
 *         2m/r = 1 - gbar/g  (a marginally trapped surface is approached as gbar/g -> 0).
 *
 * Unlike Garfinkle's scheme (and the earlier prototype this grew out of, see README) the rays
 * are not regridded: a fixed set of rays, labelled by v = r at u = 0, sits on the mesh
 *     v_i = vstar + delta sinh(xi_i),  xi_i uniform,
 * whose spacing is proportional to the distance from vstar (the ray that reaches the
 * accumulation point of the critical solution) down to a floor delta.  Every echo is then
 * resolved by the same number of rays and all runs of a scan share one discretisation.
 *
 * Numerics: RK4 in u; radial integrals with the 4-point (cubic) rule on the non-uniform mesh,
 * started from the exact cubic through the four innermost rays, h = c0 + c1 r + c2 r^2 + c3 r^3
 * (so phi(0) = c0, 2 dphi/du(0) = c1, central Ricci scalar R = -2 pi c1^2); rays are dropped
 * when they reach r <= 0.
 *
 * Usage: collapse p vstar delta vmax N [cfl eps_bh trace_file trace_stride r0 sigma family]
 *   family 0: phi = p r^2 exp(-((r-r0)/sigma)^2) at u = 0 (default r0 = 3, sigma = 1)
 *   family 1: phi = (p/2)(1 - tanh((r-r0)/sigma))
 * Prints one line of key=value pairs, then "zc1 u v" (zeros of c1: extrema of the central
 * field) and "zc0 u v" (zeros of c0).  Output is a pure function of the arguments.
 */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>

#define PI 3.14159265358979323846
#define NA 4            /* number of innermost rays treated with the cubic */

static double *W_hb, *W_q, *W_g, *W_gb, *W_w0, *W_w1, *W_w2, *W_w3;
typedef struct { double c0, c1, minratio; int imin; } Diag;

/* integral over [x1,x2] of the parabola through (x0,f0),(x1,f1),(x2,f2) */
static inline double pint(double x0, double x1, double x2, double f0, double f1, double f2)
{
    double d01 = (f1 - f0) / (x1 - x0), d12 = (f2 - f1) / (x2 - x1);
    double dd = (d12 - d01) / (x2 - x0), hh = x2 - x1;
    return hh * 0.5 * (f1 + f2) - dd * hh * hh * hh / 6.0;
}

/* monomial coefficients c[0..3] of the cubic through (x_k, f_k), k = 0..3 */
static void cubic_through(const double *x, const double *f, double *c)
{
    double s = x[3];                       /* scale to keep the system well conditioned */
    double A[4][5];
    for (int k = 0; k < 4; k++) {
        double t = x[k] / s;
        A[k][0] = 1; A[k][1] = t; A[k][2] = t * t; A[k][3] = t * t * t; A[k][4] = f[k];
    }
    for (int j = 0; j < 4; j++) {
        int piv = j;
        for (int k = j + 1; k < 4; k++) if (fabs(A[k][j]) > fabs(A[piv][j])) piv = k;
        if (piv != j) for (int m = 0; m < 5; m++) { double t = A[j][m]; A[j][m] = A[piv][m]; A[piv][m] = t; }
        for (int k = j + 1; k < 4; k++) {
            double fct = A[k][j] / A[j][j];
            for (int m = j; m < 5; m++) A[k][m] -= fct * A[j][m];
        }
    }
    for (int j = 3; j >= 0; j--) {
        double t = A[j][4];
        for (int m = j + 1; m < 4; m++) t -= A[j][m] * c[m];
        c[j] = t / A[j][j];
    }
    c[1] /= s; c[2] /= s * s; c[3] /= s * s * s;
}

static void rhs(int n, const double *r, const double *h, double *dr, double *dh, Diag *D)
{
    /* ---- innermost NA rays: exact cubic h = c0 + c1 r + c2 r^2 + c3 r^3 ---- */
    double c[4];
    cubic_through(r, h, c);
    double w0 = 0.5 * c[1], w1 = 2.0 / 3.0 * c[2], w2 = 0.75 * c[3];   /* (h - hbar)/r = w0 + w1 r + w2 r^2 */
    double a0 = w0 * w0, a1 = 2 * w0 * w1, a2 = w1 * w1 + 2 * w0 * w2, a3 = 2 * w1 * w2, a4 = w2 * w2;
    static const double gx[5] = { 0.04691007703066800, 0.23076534494715845, 0.5, 0.76923465505284155, 0.95308992296933200 };
    static const double gw[5] = { 0.11846344252809454, 0.23931433524968324, 0.28444444444444444, 0.23931433524968324, 0.11846344252809454 };
    double Ih = 0, Iq = 0, Ig = 0;
    for (int i = 0; i < NA; i++) {
        double x = r[i];
        double w = w0 + x * (w1 + x * w2);
        Ih = x * (c[0] + x * (c[1] / 2 + x * (c[2] / 3 + x * c[3] / 4)));
        Iq = x * x * (a0 / 2 + x * (a1 / 3 + x * (a2 / 4 + x * (a3 / 5 + x * a4 / 6))));
        double g = exp(4 * PI * Iq), gb = 0;
        for (int k = 0; k < 5; k++) {
            double y = x * gx[k];
            gb += gw[k] * exp(4 * PI * y * y * (a0 / 2 + y * (a1 / 3 + y * (a2 / 4 + y * (a3 / 5 + y * a4 / 6)))));
        }
        Ig = gb * x;
        W_hb[i] = c[0] + x * (c[1] / 2 + x * (c[2] / 3 + x * c[3] / 4));
        W_q[i] = x * w * w;
        W_g[i] = g;
        W_gb[i] = gb;
        dr[i] = -0.5 * gb;
        dh[i] = 0.5 * (g - gb) * w;
    }
    /* ---- weights of the 4-point rule for each interval [r_{i-1}, r_i] ---- */
    for (int i = NA; i < n - 1; i++) {
        double h0 = r[i - 1] - r[i - 2], h1 = r[i] - r[i - 1], h2 = r[i + 1] - r[i];
        double H = h0 + h1 + h2, h13 = h1 * h1 * h1;
        double A = -h13 / 6.0, B = -h13 * (h1 / 12.0 + h0 / 6.0);
        double al = (A - B / H) / (h0 + h1), be = (B / H) / (h1 + h2);
        W_w0[i] = al / h0;
        W_w1[i] = 0.5 * h1 - (al - be) / h1 - al / h0;
        W_w2[i] = 0.5 * h1 + (al - be) / h1 - be / h2;
        W_w3[i] = be / h2;
    }
    int last = n - 1;
    /* ---- pass 1: hbar and q ---- */
    for (int i = NA; i < last; i++) {
        Ih += W_w0[i] * h[i - 2] + W_w1[i] * h[i - 1] + W_w2[i] * h[i] + W_w3[i] * h[i + 1];
        double hb = Ih / r[i], d = h[i] - hb;
        W_hb[i] = hb; W_q[i] = d * d / r[i];
    }
    Ih += pint(r[last - 2], r[last - 1], r[last], h[last - 2], h[last - 1], h[last]);
    { double hb = Ih / r[last], d = h[last] - hb; W_hb[last] = hb; W_q[last] = d * d / r[last]; }
    /* ---- pass 2: g ---- */
    for (int i = NA; i < last; i++) {
        Iq += W_w0[i] * W_q[i - 2] + W_w1[i] * W_q[i - 1] + W_w2[i] * W_q[i] + W_w3[i] * W_q[i + 1];
        double e = 4 * PI * Iq; if (e > 600) e = 600;
        W_g[i] = exp(e);
    }
    Iq += pint(r[last - 2], r[last - 1], r[last], W_q[last - 2], W_q[last - 1], W_q[last]);
    { double e = 4 * PI * Iq; if (e > 600) e = 600; W_g[last] = exp(e); }
    /* ---- pass 3: gbar and the right-hand sides ---- */
    double minratio = 1; int imin = 0;
    for (int i = NA; i < n; i++) {
        if (i < last) Ig += W_w0[i] * W_g[i - 2] + W_w1[i] * W_g[i - 1] + W_w2[i] * W_g[i] + W_w3[i] * W_g[i + 1];
        else Ig += pint(r[i - 2], r[i - 1], r[i], W_g[i - 2], W_g[i - 1], W_g[i]);
        double gb = Ig / r[i], g = W_g[i];
        W_gb[i] = gb;
        dr[i] = -0.5 * gb;
        dh[i] = 0.5 * (g - gb) * (h[i] - W_hb[i]) / r[i];
        double ratio = gb / g;
        if (ratio < minratio) { minratio = ratio; imin = i; }
    }
    D->c0 = c[0]; D->c1 = c[1]; D->minratio = minratio; D->imin = imin;
}

int main(int argc, char **argv)
{
    if (argc < 6) {
        fprintf(stderr, "usage: %s p vstar delta vmax N [cfl eps_bh trace_file trace_stride r0 sigma family]\n", argv[0]);
        return 2;
    }
    double p = atof(argv[1]), vstar = atof(argv[2]), delta = atof(argv[3]), vmax = atof(argv[4]);
    int N = atoi(argv[5]);
    double cfl = argc > 6 ? atof(argv[6]) : 0.5;
    double eps_bh = argc > 7 ? atof(argv[7]) : 0.02;
    FILE *tr = (argc > 8 && strcmp(argv[8], "-") != 0) ? fopen(argv[8], "w") : NULL;
    int stride = argc > 9 ? atoi(argv[9]) : 1;
    double r0 = argc > 10 ? atof(argv[10]) : 3.0;
    double sig = argc > 11 ? atof(argv[11]) : 1.0;
    int family = argc > 12 ? atoi(argv[12]) : 0;
    const double eps_g = 0.25;         /* step limit from the redshift: dt <= eps_g * 2 r/(g - gbar) */
    const double disp_frac = 0.02;     /* dispersal: max 2m/r fell below this fraction of its running maximum */

    size_t sz = (size_t)(N + 8) * sizeof(double);
    double *R = malloc(sz), *Hh = malloc(sz), *V = malloc(sz), *rt = malloc(sz), *ht = malloc(sz);
    double *k1r = malloc(sz), *k1h = malloc(sz), *k2r = malloc(sz), *k2h = malloc(sz);
    double *k3r = malloc(sz), *k3h = malloc(sz), *k4r = malloc(sz), *k4h = malloc(sz);
    W_hb = malloc(sz); W_q = malloc(sz); W_g = malloc(sz); W_gb = malloc(sz);
    W_w0 = malloc(sz); W_w1 = malloc(sz); W_w2 = malloc(sz); W_w3 = malloc(sz);

    /* sinh mesh in the ray label v, from v > 0 to vmax */
    double xlo = asinh((0.0 - vstar) / delta), xhi = asinh((vmax - vstar) / delta);
    for (int i = 0; i < N; i++) {
        double xi = xlo + (xhi - xlo) * (i + 1) / N;
        double x = vstar + delta * sinh(xi), y = (x - r0) / sig;
        R[i] = V[i] = x;
        if (family == 0)    /* phi = p r^2 exp(-((r-r0)/sigma)^2) on the cone u = 0;  h = d(r phi)/dr */
            Hh[i] = p * exp(-y * y) * (3 * x * x - 2 * x * x * x * y / sig);
        else {              /* phi = (p/2) (1 - tanh((r-r0)/sigma)): a kink instead of a bump */
            double th = tanh(y);
            Hh[i] = 0.5 * p * (1 - th) - 0.5 * p * x * (1 - th * th) / sig;
        }
    }
    double *r = R, *h = Hh, *v = V;
    int n = N;
    long double u = 0;
    long steps = 0;
    double max2m_hist = 0, M = 0, v_ah = 0;
    /* running maximum of |c1| with parabolic refinement through three samples */
    double maxc1 = 0, u_maxc1 = 0, v_maxc1 = 0;
    double pa[3] = {0, 0, 0}; long double pu[3] = {0, 0, 0};
    double prev_c0 = 0, prev_c1 = 0, prev_vc = 0; long double prev_u = 0;
    int nz0 = 0, nz1 = 0;
    enum { MAXZ = 256 };
    static long double z0u[MAXZ], z1u[MAXZ]; static double z0v[MAXZ], z1v[MAXZ];
    const char *outcome = "UNDECIDED";
    Diag D, Dd;

    for (;;) {
        rhs(n, r, h, k1r, k1h, &D);
        double max2m = 1 - D.minratio;
        if (max2m > max2m_hist) max2m_hist = max2m;
        /* advanced-time label of the ray that is at the centre now */
        double vc = v[0] - r[0] * (v[1] - v[0]) / (r[1] - r[0]);
        double ac1 = fabs(D.c1);
        pa[0] = pa[1]; pa[1] = pa[2]; pa[2] = ac1; pu[0] = pu[1]; pu[1] = pu[2]; pu[2] = u;
        if (ac1 > maxc1) { maxc1 = ac1; u_maxc1 = (double)u; v_maxc1 = vc; }
        if (steps >= 2 && pa[1] >= pa[0] && pa[1] >= pa[2]) {      /* local maximum at the middle sample */
            double x0 = (double)(pu[0] - pu[1]), x2 = (double)(pu[2] - pu[1]);
            double d0 = (pa[0] - pa[1]) / x0, d2 = (pa[2] - pa[1]) / x2;
            double cc = (d2 - d0) / (x2 - x0), bb = d0 - cc * x0;
            if (cc < 0) {
                double xm = -bb / (2 * cc), pk = pa[1] + bb * xm + cc * xm * xm;
                if (pk > maxc1 && xm > x0 && xm < x2) { maxc1 = pk; u_maxc1 = (double)pu[1] + xm; }
            }
        }
        if (steps > 0) {
            if (prev_c0 * D.c0 < 0 && nz0 < MAXZ) {
                double f = prev_c0 / (prev_c0 - D.c0);
                z0u[nz0] = prev_u + (u - prev_u) * f; z0v[nz0] = prev_vc + (vc - prev_vc) * f; nz0++;
            }
            if (prev_c1 * D.c1 < 0 && nz1 < MAXZ) {
                double f = prev_c1 / (prev_c1 - D.c1);
                z1u[nz1] = prev_u + (u - prev_u) * f; z1v[nz1] = prev_vc + (vc - prev_vc) * f; nz1++;
            }
        }
        prev_c0 = D.c0; prev_c1 = D.c1; prev_u = u; prev_vc = vc;
        if (tr && steps % stride == 0)
            fprintf(tr, "%.18Lg %.12g %.12g %.15g %.8g %d\n", u, D.c0, D.c1, vc, max2m, n);

        if (!(D.minratio == D.minratio) || D.minratio < eps_bh) {
            outcome = "BH"; M = 0.5 * r[D.imin]; v_ah = v[D.imin]; break;
        }
        if (max2m < disp_frac * max2m_hist && ac1 < disp_frac * maxc1) { outcome = "DISPERSE"; break; }
        if (n < NA + 6) { outcome = "DISPERSE"; break; }             /* all rays reached the centre */
        if (steps > 400000000L) { outcome = "ABORT"; break; }

        double dt = cfl * 2 * (r[1] - r[0]);
        double dt2 = cfl * 2 * (r[2] - r[1]); if (dt2 < dt) dt = dt2;
        for (int i = NA; i < n; i++) {
            double lim = eps_g * 2 * r[i] / (W_g[i] - W_gb[i] + 1e-300);
            if (lim < dt) dt = lim;
        }
        if (!(dt > 0)) { outcome = "BH"; M = 0.5 * r[D.imin]; v_ah = v[D.imin]; break; }

        for (int i = 0; i < n; i++) { rt[i] = r[i] + 0.5 * dt * k1r[i]; ht[i] = h[i] + 0.5 * dt * k1h[i]; }
        rhs(n, rt, ht, k2r, k2h, &Dd);
        for (int i = 0; i < n; i++) { rt[i] = r[i] + 0.5 * dt * k2r[i]; ht[i] = h[i] + 0.5 * dt * k2h[i]; }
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
    printf("outcome=%s p=%.17g vstar=%.17g delta=%.6g vmax=%.6g N=%d cfl=%.3g M=%.9g v_ah=%.12g "
           "maxc1=%.12g u_maxc1=%.15g v_maxc1=%.15g u_end=%.15Lg n_end=%d max2m_hist=%.6g steps=%ld nz0=%d nz1=%d\n",
           outcome, p, vstar, delta, vmax, N, cfl, M, v_ah, maxc1, u_maxc1, v_maxc1, u, n, max2m_hist, steps, nz0, nz1);
    for (int i = 0; i < nz1; i++) printf("zc1 %.18Lg %.15g\n", z1u[i], z1v[i]);
    for (int i = 0; i < nz0; i++) printf("zc0 %.18Lg %.15g\n", z0u[i], z0v[i]);
    if (tr) fclose(tr);
    return 0;
}
