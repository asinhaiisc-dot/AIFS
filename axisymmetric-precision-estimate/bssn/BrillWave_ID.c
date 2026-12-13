#include "BHaH_defines.h"
#include "BHaH_function_prototypes.h"
#include <math.h>
#include <stdio.h>
#include <stdlib.h>

/*
 * Brill-wave initial data, replacing the body of the nrpy-generated BrillLindquist() so that the rest of the
 * generated code (ADM->BSSN conversion in the chosen curvilinear basis, boundary conditions, ...) is unchanged.
 *
 *   gamma = psi^4 [ e^{2q} (d rho^2 + dz^2) + rho^2 dphi^2 ],   K_ij = 0,   q = A rho^2 exp(-(rho^2+z^2)).
 *
 * psi = 1 + u is read from a table written by brill_id.py:  header [A, R, s, Nr, Nl], then u_l(r_i) (Nr x Nl),
 * with r_i = R sinh(s x_i)/sinh(s), x_i = (i+1/2)/Nr, and u = sum_k u_{2k}(r) P_{2k}(cos theta).
 * The table file name is taken from the environment variable BRILL_TABLE (default "brill_table.bin").
 * Initial lapse alpha = psi^-2 (BRILL_LAPSE=1 selects alpha = 1), zero shift.
 */
static double brill_A, brill_R, brill_s;
static int brill_Nr = 0, brill_Nl = 0, brill_unit_lapse = 0;
static double *brill_U = NULL;

__attribute__((constructor)) static void brill_load(void) {
  const char *fn = getenv("BRILL_TABLE");
  if (!fn)
    fn = "brill_table.bin";
  FILE *f = fopen(fn, "rb");
  if (!f) {
    fprintf(stderr, "BrillWave_ID: cannot open table %s\n", fn);
    exit(1);
  }
  double h[5];
  if (fread(h, sizeof(double), 5, f) != 5) {
    fprintf(stderr, "BrillWave_ID: bad header\n");
    exit(1);
  }
  brill_A = h[0];
  brill_R = h[1];
  brill_s = h[2];
  brill_Nr = (int)h[3];
  brill_Nl = (int)h[4];
  brill_U = (double *)malloc(sizeof(double) * (size_t)brill_Nr * brill_Nl);
  if (fread(brill_U, sizeof(double), (size_t)brill_Nr * brill_Nl, f) != (size_t)brill_Nr * brill_Nl) {
    fprintf(stderr, "BrillWave_ID: short table\n");
    exit(1);
  }
  fclose(f);
  const char *ul = getenv("BRILL_LAPSE");
  brill_unit_lapse = (ul && ul[0] == '1');
  fprintf(stderr, "BrillWave_ID: loaded %s: A=%g R=%g s=%g Nr=%d Nl=%d unit_lapse=%d\n", fn, brill_A, brill_R, brill_s, brill_Nr, brill_Nl,
          brill_unit_lapse);
}

static double brill_u(const double r, const double mu) {
  const int Nr = brill_Nr, Nl = brill_Nl;
  const double sh = sinh(brill_s);
  double coef[64];
  const double rlast = brill_R * sinh(brill_s * (Nr - 0.5) / Nr) / sh;
  if (r >= rlast) {
    for (int k = 0; k < Nl; k++)
      coef[k] = brill_U[(size_t)(Nr - 1) * Nl + k] * pow(rlast / r, 2 * k + 1);
  } else {
    const double x = asinh(r * sh / brill_R) / brill_s;
    const double fi = x * Nr - 0.5;
    int i1 = (int)floor(fi);
    if (i1 > Nr - 3)
      i1 = Nr - 3;
    const double t = fi - i1;
    const double w[4] = {-t * (t - 1) * (t - 2) / 6.0, (t + 1) * (t - 1) * (t - 2) / 2.0, -(t + 1) * t * (t - 2) / 2.0, (t + 1) * t * (t - 1) / 6.0};
    int idx[4] = {i1 - 1, i1, i1 + 1, i1 + 2};
    for (int m = 0; m < 4; m++)
      if (idx[m] < 0)
        idx[m] = -idx[m] - 1; // even reflection about r = 0 on the cell-centred grid (even l only)
    for (int k = 0; k < Nl; k++)
      coef[k] = w[0] * brill_U[(size_t)idx[0] * Nl + k] + w[1] * brill_U[(size_t)idx[1] * Nl + k] + w[2] * brill_U[(size_t)idx[2] * Nl + k] +
                w[3] * brill_U[(size_t)idx[3] * Nl + k];
  }
  double sum = coef[0];
  double Plm1 = 1.0, Pl = mu; // P_0, P_1
  for (int l = 1; l < 2 * (Nl - 1); l++) {
    const double Pn = ((2 * l + 1) * mu * Pl - l * Plm1) / (l + 1);
    Plm1 = Pl;
    Pl = Pn;
    if (((l + 1) % 2) == 0)
      sum += coef[(l + 1) / 2] * Pl;
  }
  return sum;
}

void BrillLindquist(const commondata_struct *restrict commondata, const params_struct *restrict params, const REAL xCart[3],
                    const ID_persist_struct *restrict ID_persist, initial_data_struct *restrict initial_data) {
  const double x = xCart[0], y = xCart[1], z = xCart[2];
  const double rho2 = x * x + y * y;
  const double r2 = rho2 + z * z;
  const double r = sqrt(r2);
  const double psi = 1.0 + brill_u(r, r > 0 ? z / r : 1.0);
  const double eA = brill_A * exp(-r2);
  const double q2 = 2.0 * eA * rho2;                                               // 2q
  const double f = (fabs(q2) > 1e-6 ? expm1(q2) / q2 : 1.0 + 0.5 * q2) * 2.0 * eA; // (e^{2q}-1)/rho^2
  const double psi4 = psi * psi * psi * psi;
  initial_data->BSphorCartU0 = 0;
  initial_data->BSphorCartU1 = 0;
  initial_data->BSphorCartU2 = 0;
  initial_data->KSphorCartDD00 = 0;
  initial_data->KSphorCartDD01 = 0;
  initial_data->KSphorCartDD02 = 0;
  initial_data->KSphorCartDD11 = 0;
  initial_data->KSphorCartDD12 = 0;
  initial_data->KSphorCartDD22 = 0;
  initial_data->alpha = brill_unit_lapse ? 1.0 : 1.0 / (psi * psi);
  initial_data->betaSphorCartU0 = 0;
  initial_data->betaSphorCartU1 = 0;
  initial_data->betaSphorCartU2 = 0;
  initial_data->gammaSphorCartDD00 = psi4 * (1.0 + f * x * x);
  initial_data->gammaSphorCartDD01 = psi4 * f * x * y;
  initial_data->gammaSphorCartDD02 = 0;
  initial_data->gammaSphorCartDD11 = psi4 * (1.0 + f * y * y);
  initial_data->gammaSphorCartDD12 = 0;
  initial_data->gammaSphorCartDD22 = psi4 * exp(q2);
} // END FUNCTION: BrillLindquist (Brill-wave replacement)
