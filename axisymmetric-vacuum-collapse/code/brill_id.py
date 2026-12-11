#!/usr/bin/env python3
"""
Brill-wave initial data (time-symmetric, twist-free axisymmetric vacuum).

Metric  gamma = psi^4 [ e^{2q} (d rho^2 + dz^2) + rho^2 dphi^2 ],  K_ij = 0,
seed    q = A rho^2 exp(-(rho^2+z^2))        (sigma = 1, rho0 = 0; Holz et al / Hilditch et al convention)
Hamiltonian constraint:  Lap_flat psi = -(1/4) (q_rhorho + q_zz) psi.

Method: psi = 1 + u,  u(r,theta) = sum_{l even} u_l(r) P_l(cos theta).
  (1/4)(q_rhorho + q_zz) = a(r) + b(r) sin^2(theta),  a = (A/2) e^{-r^2},  b = A e^{-r^2} (r^4 - 3 r^2).
  Radial operator: conservative 2nd-order finite differences on a cell-centred grid uniform in x,
  r = R sinh(s x)/sinh(s).  Outer boundary: u_l ~ r^-(l+1).  Block-tridiagonal solve (block = l-space).

Output: binary table  [A, R, s, Nr, Nl] (5 doubles) + u_l(r_i) as Nr x Nl doubles (row = radius).
Usage: brill_id.py A out.bin [Nr=4000] [Nl=20] [R=80] [s=5]
"""
import sys
import numpy as np


def legendre_even(mu, nl):
    """P_l(mu) for l = 0,2,...,2(nl-1); returns array (nl, len(mu))."""
    lmax = 2 * (nl - 1)
    P = np.zeros((lmax + 1, len(mu)))
    P[0] = 1.0
    if lmax >= 1:
        P[1] = mu
    for l in range(1, lmax):
        P[l + 1] = ((2 * l + 1) * mu * P[l] - l * P[l - 1]) / (l + 1)
    return P[0::2]


def solve(A, Nr=4000, Nl=20, R=80.0, s=5.0):
    # angular coupling matrix S_{l l'} = (2l+1)/2 * int_{-1}^{1} P_l (1-mu^2) P_l' dmu
    mu, w = np.polynomial.legendre.leggauss(4 * Nl + 8)
    P = legendre_even(mu, Nl)
    ls = 2 * np.arange(Nl)
    S = ((2 * ls + 1) / 2.0)[:, None] * np.einsum("iq,q,jq->ij", P, w * (1 - mu**2), P)
    # radial grid
    dx = 1.0 / Nr
    xc = (np.arange(Nr) + 0.5) * dx
    rmap = lambda x: R * np.sinh(s * x) / np.sinh(s)
    r = rmap(xc)
    rf = rmap(np.arange(Nr + 1) * dx)  # faces, rf[0] = 0
    rgh = rmap(xc[-1] + dx)  # ghost centre beyond outer boundary
    rnext = np.append(r[1:], rgh)
    vol = r**2 * (rf[1:] - rf[:-1])
    cp = rf[1:] ** 2 / ((rnext - r) * vol)
    cm = np.zeros(Nr)
    cm[1:] = rf[1:-1] ** 2 / ((r[1:] - r[:-1]) * vol[1:])
    a = 0.5 * A * np.exp(-r**2)
    b = A * np.exp(-r**2) * (r**4 - 3 * r**2)
    e0 = np.zeros(Nl)
    e0[0] = 1.0
    Se0 = S @ e0
    I = np.eye(Nl)
    # block Thomas
    Bp = np.zeros((Nr, Nl, Nl))  # modified diagonal blocks (LU'ed via solve)
    Fp = np.zeros((Nr, Nl))
    Cp = np.zeros((Nr, Nl))  # super-diagonal blocks are diagonal: cp[i] * I
    for i in range(Nr):
        Bi = np.diag(-(cp[i] + cm[i]) - ls * (ls + 1) / r[i] ** 2) + a[i] * I + b[i] * S
        Fi = -(a[i] * e0 + b[i] * Se0)
        if i == Nr - 1:
            Bi = Bi + np.diag(cp[i] * (r[i] / rgh) ** (ls + 1))
        if i > 0:
            # eliminate sub-diagonal cm[i]*I using previous row: U_{i-1} = Fp[i-1] - Gp[i-1] U_i
            Bi = Bi - cm[i] * Gprev
            Fi = Fi - cm[i] * Fprev
        if i < Nr - 1:
            Gprev = np.linalg.solve(Bi, cp[i] * I)
        Fprev = np.linalg.solve(Bi, Fi)
        if i < Nr - 1:
            Bp[i] = Gprev
        Fp[i] = Fprev
    U = np.zeros((Nr, Nl))
    U[-1] = Fp[-1]
    for i in range(Nr - 2, -1, -1):
        U[i] = Fp[i] - Bp[i] @ U[i + 1]
    return r, U, dict(A=A, R=R, s=s, Nr=Nr, Nl=Nl)


def adm_mass(r, U):
    # psi ~ 1 + M/(2r): M = 2 r u_0 at large r (evaluate at a few radii to show flatness)
    return [(float(r[i]), float(2 * r[i] * U[i, 0])) for i in (int(0.8 * len(r)), int(0.9 * len(r)), len(r) - 1)]


if __name__ == "__main__":
    A = float(sys.argv[1])
    out = sys.argv[2]
    Nr = int(sys.argv[3]) if len(sys.argv) > 3 else 4000
    Nl = int(sys.argv[4]) if len(sys.argv) > 4 else 20
    R = float(sys.argv[5]) if len(sys.argv) > 5 else 80.0
    s = float(sys.argv[6]) if len(sys.argv) > 6 else 5.0
    r, U, meta = solve(A, Nr, Nl, R, s)
    print(f"A={A} Nr={Nr} Nl={Nl} R={R} s={s}")
    print("  M_ADM estimates (r, 2 r u_0):", adm_mass(r, U))
    print("  psi(0) =", 1 + U[0].sum(), " max|u_l| by l:", " ".join(f"{np.abs(U[:, k]).max():.2e}" for k in range(Nl)))
    if out != "-":
        with open(out, "wb") as f:
            np.array([A, R, s, Nr, Nl], dtype=np.float64).tofile(f)
            U.astype(np.float64).tofile(f)
        print("  wrote", out)
