(* ::Package:: *)

(* ========================================================================================================
   axisym_precision_estimate.wl

   HOW MUCH NUMERICAL PRECISION DOES AN AXISYMMETRIC VACUUM CRITICAL-COLLAPSE RUN NEED?

   Written 2026-12-12 for Aninda Sinha by Claude (an AI model) in the AIFS Slack.
   Plain Wolfram Language; no packages; no graphics.  Run with
        wolframscript -file axisym_precision_estimate.wl        (or Get["axisym_precision_estimate.wl"])
   It prints tables A to J.  Tables A to I are closed formulas (instant).  Table J is a small
   numerical experiment (a model with one unstable mode, evolved at fixed working precision) that
   shows the round-off floor of a bisection search directly; it takes seconds in Mathematica.

   STATUS OF EXECUTION (see README.md next to this file):
   this file was NOT run by a Wolfram kernel when it was written (none was available).  It was run
   by the open-source interpreter Mathics3 10.0.1, and every number of tables A to I was recomputed
   by an independent Python script (crosscheck.py) and compared digit by digit; table J was repeated
   in Python with mpmath.  To stay inside what Mathics3 runs, the file avoids SetPrecision,
   ScientificForm, StringPadRight and TableForm, and formats its own tables.

   LABELS used in the comments:
     [LIT]  number read from the text of a paper (arXiv id given; ids confirmed by title and authors)
     [MEAS] measured in this work (spherical scalar-field collapse code rebuilt in four
            floating-point types, and an axisymmetric BSSN code; see calibration/ and README.md)
     [ASSUMED] a choice made here; change it and rerun
     [EST]  follows from the formulas below
   ======================================================================================================== *)


(* ========================================================================================================
   1. INPUTS
   ======================================================================================================== *)

(* ---- 1.1 Families of initial data: {name, gamma, Delta, source} -------------------------------------
   gamma: exponent of the curvature scaling,  (max Kretschmann scalar)^(-1/4)  ~  eps^gamma,
          eps = |A - A*| / A*  (A = amplitude of the initial data, A* = threshold value).
   Delta: echoing period of the GEOMETRY in the logarithmic time T = -Log[tau* - tau]
          (tau = proper time at the accumulation point): the curvature pattern repeats, shrunk by
          Exp[-Delta], each time T advances by Delta.
          CONVENTION WARNING.  For the spherical massless scalar field the usual Delta = 3.4454 is the
          period of the FIELD; the field changes sign after half a period, so the geometry repeats with
          period 3.4454/2 = 1.7227.  The vacuum papers quote the period of the geometry.  This file uses
          the period of the geometry throughout, hence 1.7227 in the scalar-field row.
   All vacuum values are approximate and family dependent: "no universal critical solution at the
   current level of fine-tuning" [LIT 2305.17171, 2607.10843].  They also depend on the range of eps
   fitted: for the time-asymmetric family 2607.10843 finds gamma = 0.26 far from the threshold and 0.51
   near it, so the two rows for that family bracket what further tuning might show. *)
families = {
  {"Teukolsky, Abrahams-Evans 1993",    37/100, 6/10,  "[LIT] PRL 70, 2980 abstract: 0.37; Delta 0.5-0.6 as quoted in 2305.17171"},
  {"time-asymmetric (TA+), 2021",       35/100, 1,     "[LIT] 2102.09579: gamma 0.35(3); Delta 0.68,0.98,1.02,1.2"},
  {"Brill A<0 centred, 2021/2023",      19/100, 6/10,  "[LIT] 2102.09579: gamma 0.19(3); 2305.17171: Delta ~ 0.6"},
  {"Brill A<0 centred, 2026 fit",       23/100, 71/100,"[LIT] 2607.10843 table of fits: gamma 0.22-0.23, Delta 0.67-0.71"},
  {"time-asymmetric near thr., 2026",   51/100, 132/100,"[LIT] 2607.10843 table of fits, eps < ~3e-5: gamma 0.51(2), Delta 1.1-1.32"},
  {"quadrupole Teukolsky, 2023",        25/100, 53/100,"[LIT] 2303.05530: gamma ~ 0.25, Delta ~ 0.53 (0.42 to 0.75)"},
  {"hexadecapole Teukolsky, 2023",      25/100, 1/10,  "[LIT] 2303.05530: Delta ~ 0.1; gamma NOT measured there, 0.25 [ASSUMED]"},
  {"spherical scalar field (reference)",374/1000, 17227/10000, "[LIT]/[MEAS] gamma 0.374; geometry period 3.4454/2"}
};

(* ---- 1.2 Targets ------------------------------------------------------------------------------------- *)
epsTargets  = {10^-2, 10^-4, 10^-6, 10^-8, 10^-10, 10^-12};   (* fine-tuning eps to be reached [task] *)
echoTargets = {2, 3, 4, 5, 6, 7, 8};                           (* number of echoes to be resolved [task] *)

(* ---- 1.3 Echoes lost to the approach to the threshold solution ---------------------------------------
   A run does not start on the threshold solution; it takes a while to shed the family-specific part.
   n0 = (echoes predicted by the bare formula of 3.3) - (echoes reported).  From the papers:
     TA+ 2102.09579:      eps 3e-7,   gamma 0.35, Delta 1.0   -> bare 5.3, reported 5        -> n0 ~ 0
     Brill A<0 2102.09579: eps 2.3e-5, gamma 0.19, Delta 0.55 -> bare 3.7, reported 4        -> n0 ~ 0
     quadrupole 2303.05530: eps 6e-6,  gamma 0.25, Delta 0.53 -> bare 5.7, reported "2 or 3" -> n0 ~ 3
   Table B recomputes these.  The estimate is given for both ends of the range. *)
n0Low = 0;  n0High = 3;                                        (* [EST from LIT], see table B *)

(* ---- 1.4 Floating-point types: {name, bits in the significand} ---------------------------------------
   machine epsilon = 2^(1 - bits) = spacing of the numbers just above 1. *)
fpTypes = {
  {"single (binary32)",        24},
  {"double (binary64)",        53},
  {"x87 extended (80-bit)",    64},
  {"double-double",           106},
  {"quadruple (binary128)",   113},
  {"octuple (binary256)",     237}
};

(* ---- 1.5 kappa: round-off floor of the bisection in units of machine epsilon -------------------------
   eps_floor = kappa * machine epsilon.  Below eps_floor the outcome (collapse / dispersal) is no longer
   a monotone function of the amplitude, so bisection is meaningless.  Three anchors:
     kappa ~ 0.5   [MEAS] spherical scalar field, null coordinates, 4th-order Runge-Kutta: bisection
                   reaches neighbouring numbers in single, double, 80-bit and 128-bit arithmetic; the
                   round-off noise of the threshold is 0.4 to 1.1 last-bit units (calibration/).
     kappa ~ 1e2..1e4 [EST] finite-difference evolution in 2+1 dimensions, formula kappaFD below, with a
                   margin for the 1/r and 1/sin(theta) terms of spherical polar coordinates and for the
                   elliptic solves; see README.md for what the axisymmetric BSSN measurement gave.
                   [MEAS] the same scalar code in SINGLE precision on its finest mesh has kappa ~ 1e5:
                   kappa is not a constant of a code, it jumps when the grid outruns the number type
                   (section 3.4b).
     kappa ~ 1e6   [LIT, a belief stated by the authors, not a measurement] 2308.01812, pseudospectral
                   first-order generalized-harmonic code, spherical scalar field: thresholds "agree very
                   well to 9 digits ... our results will be affected by round-off, so to tune further we
                   would need to work with higher precision arithmetic".  A floor near 1e-10 in double
                   precision is kappa ~ 1e-10 / 2.2e-16 ~ 5e5. *)
kappaCases = {
  {"0.5 [MEAS scalar, null]", 1/2},
  {"1e2 [EST finite diff.]",  10^2},
  {"1e4 [EST pessimistic]",   10^4},
  {"1e6 [LIT belief, spectral]", 10^6}
};

(* ---- 1.6 Safety factor ---------------------------------------------------------------------------------
   The most fine-tuned runs should sit a factor S above the floor, so that the points of the scaling
   law nearest the threshold are not themselves noise.  [ASSUMED] *)
safety = 10;

(* ---- 1.7 Resolution model ------------------------------------------------------------------------------ *)
fdOrders        = {2, 4, 6, 8};            (* convergence orders asked for [task] *)
accTargets      = {10^-2, 10^-3, 10^-4};   (* wanted relative accuracy of gamma and Delta [ASSUMED] *)
harmonics       = 8;     (* Fourier harmonics needed to describe one echo; the smallest structure has
                            wavelength (echo size)/harmonics.  [ASSUMED]; yesterday's fit of the scalar
                            fine structure needed 8 harmonics [MEAS] *)
spectralRate    = 1;     (* a spectral method loses a factor Exp[-spectralRate] of error for every point
                            per wavelength beyond Pi (the sampling limit of a Chebyshev grid) [ASSUMED] *)
domainOverL     = 16;    (* outer boundary distance / initial size L of the wave [ASSUMED];
                            [LIT] 2303.05530 starts with the boundary at 64 and regrids to 6.4 *)
boxInFeatures   = 4;     (* width of each refinement box in units of the feature it resolves [ASSUMED] *)
courant         = 1/2;   (* time step / grid spacing [ASSUMED] *)
z0OverL         = 1/10;  (* distance of the collapse centres from the origin, in units of L [ASSUMED];
                            [LIT] 2102.09579 quotes z0 = 0.084 and 0.161 for two families *)
spacingsNeeded  = 40;    (* a grid spacing must be at least this many floating-point spacings of the
                            coordinate value it is added to.  [MEAS] the single-precision scalar code works
                            with 42 (1,620 rays) and breaks down completely with 21 (3,240 rays) *)


(* ========================================================================================================
   2. SMALL FORMATTING HELPERS (plain strings, so the output is the same in any interpreter)
   ======================================================================================================== *)

(* sci[x, d]: x in scientific notation with d decimals, e.g. sci[0.000123, 2] = "1.23e-4" *)
sci[x_, d_] := Module[{ax, e, m, frac},
  ax = Abs[N[x]];
  If[ax == 0, Return["0"]];
  e = Floor[Log[10, ax]];
  m = Round[If[d - e >= 0, ax*10^(d - e), ax/10^(e - d)]];
  If[m >= 10^(d + 1), m = Round[m/10]; e = e + 1];
  If[m < 10^d, m = m*10; e = e - 1];
  frac = IntegerString[Mod[m, 10^d]];
  frac = StringJoin[StringJoin[Table["0", {d - StringLength[frac]}]], frac];
  StringJoin[If[x < 0, "-", ""], IntegerString[Quotient[m, 10^d]], If[d > 0, ".", ""], If[d > 0, frac, ""],
             "e", If[e < 0, "-", "+"], IntegerString[Abs[e]]]];

(* fix[x, d]: x in fixed notation with d decimals, e.g. fix[3.14159, 2] = "3.14" *)
fix[x_, d_] := Module[{m, frac},
  m = Round[Abs[N[x]]*10^d];
  frac = IntegerString[Mod[m, 10^d]];
  frac = StringJoin[StringJoin[Table["0", {d - StringLength[frac]}]], frac];
  StringJoin[If[x < 0, "-", ""], IntegerString[Quotient[m, 10^d]], If[d > 0, ".", ""], If[d > 0, frac, ""]]];

pad[s_, w_] := StringJoin[s, StringJoin[Table[" ", {Max[1, w - StringLength[s]]}]]];

(* printTable[title, widths, header, rows]: rows are lists of strings *)
printTable[title_, widths_, header_, rows_] := Module[{line},
  line[r_] := StringJoin[Table[pad[r[[i]], widths[[i]]], {i, Length[r]}]];
  Print[""]; Print[title];
  Print[line[header]];
  Print[StringJoin[Table["-", {Total[widths]}]]];
  Do[Print[line[rows[[k]]]], {k, Length[rows]}]];


(* ========================================================================================================
   3. THE FORMULAS, each with its derivation
   ======================================================================================================== *)

(* ---- 3.1 Range of scales ----------------------------------------------------------------------------
   Near the threshold the solution is a (roughly) self-similar threshold solution plus ONE growing
   perturbation.  In the logarithmic time T = -Log[(tau* - tau)/L] the perturbation grows like
   eps*Exp[T/gamma] (this DEFINES gamma: 1/gamma is the growth rate).  The run leaves the threshold
   solution when eps*Exp[T/gamma] ~ 1, i.e. at T_exit = gamma*Log[1/eps].  All lengths shrink like
   Exp[-T], so the smallest scale reached is  l_min = L*Exp[-T_exit] = L*eps^gamma. *)
scaleRatio[eps_, gamma_] := eps^(-gamma);              (* L / l_min *)
scaleDecades[eps_, gamma_] := gamma*Log[10, 1/eps];

(* ---- 3.2 Curvature ------------------------------------------------------------------------------------
   The Kretschmann scalar has dimension length^-4, so its maximum grows like l_min^-4 = eps^(-4 gamma). *)
curvatureGrowth[eps_, gamma_] := eps^(-4*gamma);

(* ---- 3.3 Echoes ----------------------------------------------------------------------------------------
   One echo takes Delta of logarithmic time; the run spends T_exit = gamma*Log[1/eps] on the threshold
   solution, less the n0 echoes it takes to get there. *)
echoesBare[eps_, gamma_, delta_] := gamma*Log[1/eps]/delta;
echoes[eps_, gamma_, delta_, n0_] := Max[0, echoesBare[eps, gamma, delta] - n0];
(* inverse: fine-tuning needed for n echoes *)
epsForEchoes[n_, gamma_, delta_, n0_] := Exp[-(n + n0)*delta/gamma];
(* period of the "wiggle" of the scaling law in Log[eps]: one more echo fits in when T_exit grows by
   Delta, i.e. when Log[1/eps] grows by Delta/gamma.  [LIT] 2303.05530 measures ~3 for quadrupole waves;
   for the scalar field it is 1.7227/0.374 = 4.61, the familiar Delta_field/(2 gamma). *)
wigglePeriod[gamma_, delta_] := delta/gamma;

(* ---- 3.4 Floating-point floor ---------------------------------------------------------------------------
   A rounding error of relative size eta made at logarithmic time T' is indistinguishable from a change
   of the initial amplitude by eta*Exp[-T'/gamma] (run the growing perturbation backwards).  So errors
   made EARLY count in full and later ones are discounted: the floor is set in the first e-folding of
   the run and is proportional to machine epsilon:  eps_floor = kappa * 2^(1-bits).
   Requirement for a target eps with safety factor S:   S * kappa * 2^(1-bits) <= eps. *)
machineEps[bits_] := 2^(1 - bits);
epsFloor[kappa_, bits_] := kappa*machineEps[bits];
bitsNeeded[eps_, kappa_, s_] := Ceiling[1 + Log[2, s*kappa/eps]];
digitsOf[bits_] := (bits - 1)*Log[10, 2];
smallestType[eps_, kappa_, s_] := Module[{b = bitsNeeded[eps, kappa, s], k = 1},
  While[k < Length[fpTypes] && fpTypes[[k, 2]] < b, k++];
  If[fpTypes[[k, 2]] >= b, fpTypes[[k, 1]], "more than octuple"]];

(* an order-of-magnitude MODEL for kappa of a finite-difference evolution (used only for the middle
   anchor of 1.5; it reproduces the measured 0.5 for the null scalar code):
     n      grid points across the initial feature,  dim  number of space dimensions of the grid,
     m      order of the highest space derivative in the equations (2 for BSSN, 1 for first-order
            systems, 0 for a scheme that only integrates, like the null scalar code),
     c      Courant factor.
   (i)   one step: the difference quotient of order m is in error by eps_mach*u/dx^m; multiplied by
         dt = c*dx this is a relative error c*n^(m-1)*eps_mach of the evolved field, plus eps_mach from
         rounding the field itself:  rho = (1 + c*n^(m-1)) eps_mach   (m >= 1;  rho = eps_mach for m = 0);
   (ii)  the errors of successive steps are random; a step at log-time T' is discounted by
         Exp[-T'/gamma]; with n/c steps per unit of T the sum of squares is rho^2 (n/c)(gamma/2);
   (iii) errors at different grid points are uncorrelated; their overlap with the smooth growing
         perturbation is reduced by n^(-dim/2). *)
kappaFD[n_, dim_, m_, c_, gamma_] :=
  If[m == 0, 1, 1 + c*n^(m - 1)]*Sqrt[n*gamma/(2*c)]*n^(-dim/2);

(* ---- 3.4b Can the grid itself be represented? -------------------------------------------------------
   Grid coordinates are stored as numbers of size x (the distance of the collapse centre from the
   coordinate origin) and neighbouring points differ by dx.  If dx is not many floating-point spacings
   of x, differences of neighbouring coordinates (and of the field values there) are mostly rounding
   error.  [MEAS] this is what destroyed the single-precision run with 3,240 rays: bisection became
   erratic at the 1e-2 level, kappa ~ 1e5, although the same mesh is harmless in double precision.
   Condition:  dx >= spacingsNeeded * x * 2^(1-bits),  with  x/dx = (z0/L) * (points per feature) * L/l_min. *)
coordinateRatio[npf_, eps_, gamma_] := z0OverL*npf*scaleRatio[eps, gamma];          (* x / dx *)
bitsForGrid[npf_, eps_, gamma_] := Ceiling[1 + Log[2, spacingsNeeded*coordinateRatio[npf, eps, gamma]]];
smallestTypeForBits[b_] := Module[{k = 1},
  While[k < Length[fpTypes] && fpTypes[[k, 2]] < b, k++];
  If[fpTypes[[k, 2]] >= b, fpTypes[[k, 1]], "more than octuple"]];

(* ---- 3.5 Digits of the tuning parameter and the initial-data solve -------------------------------------
   (a) The amplitude must be given, stored and reproduced to better than eps: at least
       Log10[1/eps] + 1 significant digits (so 1e-12 cannot even be typed in single precision).
   (b) An error of the initial-data solve that is a SMOOTH function of A only moves A* (harmless for
       the bisection, but it is part of why A* differs between codes).  The part that changes
       irregularly with A (rounding of the elliptic solve, an iteration count that jumps, a tolerance
       met at a different sweep) acts like a random change of A and must stay below eps/S.
   (c) Rounding noise of an elliptic solve on n points per dimension in dim dimensions:
       worst case  cond * eps_mach  with cond ~ (2n/Pi)^2 for a second-order Laplacian;
       typical (random errors of size eps_mach*u/dx^2 at every point, projected on a smooth mode):
       n^(2 - dim/2) * eps_mach.
       [LIT] 1706.01829: "our initial data solver can only solve the Hamiltonian constraint down to
       around the 1e-10 level ... and simply machine precision". *)
digitsOfAmplitude[eps_] := Ceiling[Log[10, 1/eps]] + 1;
idTolerance[eps_, s_] := eps/s;
idNoiseWorst[n_, bits_] := (2*n/Pi)^2*machineEps[bits];
idNoiseTypical[n_, dim_, bits_] := n^(2 - dim/2)*machineEps[bits];

(* ---- 3.6 Grid points per wavelength ---------------------------------------------------------------------
   A centred difference of order p applied to Exp[I k x] gives the derivative with relative error
   cp*(k dx)^p, with cp = ((p/2)!)^2/(p+1)!  = 1/6, 1/30, 1/140, 1/630 for p = 2, 4, 6, 8
   (expand Sin[k dx]/(k dx) etc.).  With n points per wavelength, k dx = 2 Pi/n.  Asking for a relative
   error "a" gives  n = 2 Pi (cp/a)^(1/p).
   Why "a" is the accuracy of gamma and Delta: both are rates per unit logarithmic time of the discrete
   evolution operator; a relative error a of that operator, the same on every scale (refinement keeps
   n fixed), changes the growth rate 1/gamma and the period Delta by a relative amount of order a.
   Spectral: Pi points per wavelength is the sampling limit; beyond it the error falls exponentially. *)
cFD[p_] := ((p/2)!)^2/(p + 1)!;
pointsPerWavelengthFD[p_, a_] := 2*Pi*(cFD[p]/a)^(1/p);
pointsPerWavelengthSpectral[a_] := Pi + Log[1/a]/spectralRate;
pointsPerFeature[npw_] := harmonics*npw;     (* across the smallest echo, see 1.7 *)

(* ---- 3.7 Grids ---------------------------------------------------------------------------------------------
   Uniform grid: the spacing must resolve l_min everywhere, the grid must reach the outer boundary:
       points per dimension = (points per feature) * (domain/L) * (L/l_min).
   Adaptive (nested boxes, ratio 2): one more level for each halving of the scale,
       levels = Ceiling[Log2[L/l_min]] for the echoes, plus Ceiling[Log2[(domain/L)/box]] to reach the
       boundary; every level holds (box * points per feature)^dim points.
   [LIT] check: 2102.09579 reached eps = 3e-7 with gamma = 0.35, i.e. L/l_min = 190 = 2^7.6; with the
   boundary levels this gives 10 here, against "around 11 levels of 2:1 refined grids" (2607.10843). *)
uniformPointsPerDim[npf_, eps_, gamma_] := npf*domainOverL*scaleRatio[eps, gamma];
amrLevels[eps_, gamma_] := Ceiling[Log[2, scaleRatio[eps, gamma]]] + Ceiling[Log[2, domainOverL/boxInFeatures]];
amrPoints[npf_, eps_, gamma_, dim_] := (amrLevels[eps, gamma] + 1)*(boxInFeatures*npf)^dim;

(* ---- 3.8 Spherical polar grid and collapse off the centre ----------------------------------------------
   If curvature peaks sit on the axis at distance z0 from the origin, the grid spacing there is
   z0*dtheta, so resolving l_min with npf points needs  (Pi/2)*z0*npf/l_min  angular points per
   hemisphere, however fine the radial grid is.  [LIT] 2305.17171: the spherical polar code "is less well
   suited for attaining the necessary resolution away from the center". *)
angularPointsPerHemisphere[npf_, z0OverL_, eps_, gamma_] := (Pi/2)*z0OverL*npf*scaleRatio[eps, gamma];


(* ========================================================================================================
   4. TABLES A TO I
   ======================================================================================================== *)

Print["axisym_precision_estimate.wl   (tables A to I: formulas; table J: numerical experiment)"];

(* ---- Table A: the families ---- *)
printTable["TABLE A. Families used (gamma, period Delta of the geometry, period Delta/gamma of the wiggle in ln eps)",
  {38, 8, 9, 10, 60}, {"family", "gamma", "Delta", "wiggle", "source"},
  Table[{f[[1]], fix[f[[2]], 3], fix[f[[3]], 4], fix[wigglePeriod[f[[2]], f[[3]]], 2], f[[4]]}, {f, families}]];

(* ---- Table B: does the echo formula reproduce what the papers report? ---- *)
reported = {
  {"TA+ 2102.09579",        3*10^-7,   35/100, 1,      "5"},
  {"Brill A<0 2102.09579",  23*10^-6,  19/100, 55/100, "4"},
  {"quadrupole 2303.05530", 6*10^-6,   25/100, 53/100, "2 or 3"},
  {"scalar, double [MEAS]", 125*10^-18, 374/1000, 17227/10000, "9 or 10 field extrema"}
};
printTable["TABLE B. Echo formula against reported echo counts  (bare = gamma ln(1/eps)/Delta)",
  {26, 11, 8, 8, 8, 24}, {"case", "eps", "gamma", "Delta", "bare", "reported"},
  Table[{r[[1]], sci[r[[2]], 2], fix[r[[3]], 3], fix[r[[4]], 3], fix[echoesBare[r[[2]], r[[3]], r[[4]]], 1], r[[5]]}, {r, reported}]];

(* ---- Table C: what a given fine-tuning buys, per family ---- *)
Do[
  printTable[StringJoin["TABLE C. Fine-tuning eps -> scales and echoes.   Family: ", f[[1]],
      "  (gamma = ", fix[f[[2]], 3], ", Delta = ", fix[f[[3]], 3], ")"],
    {9, 12, 12, 14, 12, 12}, {"eps", "decades", "L/l_min", "curv. growth", "echoes n0=0", "echoes n0=3"},
    Table[{sci[e, 0], fix[scaleDecades[e, f[[2]]], 2], sci[scaleRatio[e, f[[2]]], 2], sci[curvatureGrowth[e, f[[2]]], 1],
           fix[echoes[e, f[[2]], f[[3]], n0Low], 1], fix[echoes[e, f[[2]], f[[3]], n0High], 1]}, {e, epsTargets}]],
  {f, families}];

(* ---- Table D: fine-tuning needed for N echoes ---- *)
Do[
  printTable[StringJoin["TABLE D. eps needed to see N echoes, n0 = ", IntegerString[n0], " echoes lost to the approach"],
    Join[{38}, Table[10, {Length[echoTargets]}]],
    Join[{"family"}, Table[StringJoin["N=", IntegerString[n]], {n, echoTargets}]],
    Table[Join[{f[[1]]}, Table[sci[epsForEchoes[n, f[[2]], f[[3]], n0], 1], {n, echoTargets}]], {f, families}]],
  {n0, {n0Low, n0High}}];

(* ---- Table E: floating-point type ---- *)
printTable["TABLE E1. Round-off floor eps_floor = kappa * machine epsilon, per type",
  Join[{26, 6, 9, 11}, Table[28, {Length[kappaCases]}]],
  Join[{"type", "bits", "digits", "mach. eps"}, Table[StringJoin["floor, kappa=", k[[1]]], {k, kappaCases}]],
  Table[Join[{t[[1]], IntegerString[t[[2]]], fix[digitsOf[t[[2]]], 1], sci[machineEps[t[[2]]], 2]},
             Table[sci[epsFloor[k[[2]], t[[2]]], 1], {k, kappaCases}]], {t, fpTypes}]];
printTable[StringJoin["TABLE E2. Smallest floating-point type for a target eps (safety factor ", IntegerString[safety],
    "): bits needed, type"],
  Join[{9}, Table[32, {Length[kappaCases]}]],
  Join[{"eps"}, Table[StringJoin["kappa=", k[[1]]], {k, kappaCases}]],
  Table[Join[{sci[e, 0]}, Table[StringJoin[IntegerString[bitsNeeded[e, k[[2]], safety]], " bits: ",
                                            smallestType[e, k[[2]], safety]], {k, kappaCases}]], {e, epsTargets}]];
printTable["TABLE E3. The kappa model of section 3.4 (order of magnitude), Courant factor 1/2, gamma = 0.37",
  {40, 10, 10, 10}, {"scheme", "n=100", "n=300", "n=1000"},
  {{"null scalar code: dim 1, m 0", fix[kappaFD[100, 1, 0, courant, 37/100], 2], fix[kappaFD[300, 1, 0, courant, 37/100], 2], fix[kappaFD[1000, 1, 0, courant, 37/100], 2]},
   {"first-order system: dim 2, m 1", fix[kappaFD[100, 2, 1, courant, 37/100], 2], fix[kappaFD[300, 2, 1, courant, 37/100], 2], fix[kappaFD[1000, 2, 1, courant, 37/100], 2]},
   {"BSSN-like: dim 2, m 2", fix[kappaFD[100, 2, 2, courant, 37/100], 2], fix[kappaFD[300, 2, 2, courant, 37/100], 2], fix[kappaFD[1000, 2, 2, courant, 37/100], 2]},
   {"BSSN-like in 1 dim: dim 1, m 2", fix[kappaFD[100, 1, 2, courant, 37/100], 1], fix[kappaFD[300, 1, 2, courant, 37/100], 1], fix[kappaFD[1000, 1, 2, courant, 37/100], 1]}}];

Module[{npf = pointsPerFeature[pointsPerWavelengthFD[4, 10^-2]]},
  printTable[StringJoin["TABLE E4. Is the finest grid representable?  x/dx for collapse centres at z0 = ", fix[z0OverL, 2],
      " L, ", fix[npf, 0], " points per smallest echo; bits needed (", IntegerString[spacingsNeeded], " number spacings per grid spacing)"],
    {9, 44, 44, 44}, {"eps", "gamma = 0.19", "gamma = 0.37", "gamma = 0.51"},
    Table[Join[{sci[e, 0]},
               Table[StringJoin[sci[coordinateRatio[npf, e, g], 1], ", ", IntegerString[bitsForGrid[npf, e, g]], " bits: ",
                                smallestTypeForBits[bitsForGrid[npf, e, g]]], {g, {19/100, 37/100, 51/100}}]], {e, epsTargets}]]];

(* ---- Table F: tuning parameter and initial data ---- *)
printTable[StringJoin["TABLE F1. Digits of the amplitude and tolerance of the irregular part of the initial-data error (safety ",
    IntegerString[safety], ")"],
  {9, 22, 26}, {"eps", "digits of A needed", "irregular ID error <="},
  Table[{sci[e, 0], IntegerString[digitsOfAmplitude[e]], sci[idTolerance[e, safety], 0]}, {e, epsTargets}]];
printTable["TABLE F2. Rounding noise of a 2D elliptic initial-data solve on n points per dimension (relative)",
  {8, 20, 20, 20, 20}, {"n", "double, typical", "double, worst", "quad, typical", "quad, worst"},
  Table[{IntegerString[n], sci[idNoiseTypical[n, 2, 53], 1], sci[idNoiseWorst[n, 53], 1],
         sci[idNoiseTypical[n, 2, 113], 1], sci[idNoiseWorst[n, 113], 1]}, {n, {100, 300, 1000, 3000}}]];

(* ---- Table G: points per wavelength and per feature ---- *)
printTable[StringJoin["TABLE G. Grid points per shortest wavelength (and per smallest echo = ", IntegerString[harmonics],
    " wavelengths) for a relative accuracy a of gamma and Delta"],
  {9, 22, 22, 22, 22, 22},
  Join[{"a"}, Table[StringJoin["order ", IntegerString[p]], {p, fdOrders}], {"spectral"}],
  Table[Join[{sci[a, 0]},
             Table[StringJoin[fix[pointsPerWavelengthFD[p, a], 1], " (", fix[pointsPerFeature[pointsPerWavelengthFD[p, a]], 0], ")"], {p, fdOrders}],
             {StringJoin[fix[pointsPerWavelengthSpectral[a], 1], " (", fix[pointsPerFeature[pointsPerWavelengthSpectral[a]], 0], ")"]}],
        {a, accTargets}]];

(* ---- Table H: grids, uniform against adaptive ---- *)
gammasForGrid = {19/100, 25/100, 37/100, 51/100};
Do[
  Module[{npf = pointsPerFeature[pointsPerWavelengthFD[4, 10^-2]]},
    printTable[StringJoin["TABLE H. Grids for 4th-order differences, a = 1e-2 (", fix[npf, 0],
        " points per smallest echo), gamma = ", fix[g, 2], "; 2 space dimensions (axisymmetry)"],
      {9, 12, 18, 18, 10, 18, 22},
      {"eps", "L/l_min", "uniform: pts/dim", "uniform: points", "levels", "adaptive: points", "N_theta if z0=0.1 L"},
      Table[{sci[e, 0], sci[scaleRatio[e, g], 1], sci[uniformPointsPerDim[npf, e, g], 1], sci[uniformPointsPerDim[npf, e, g]^2, 1],
             IntegerString[amrLevels[e, g]], sci[amrPoints[npf, e, g, 2], 1],
             sci[angularPointsPerHemisphere[npf, 1/10, e, g], 1]}, {e, epsTargets}]]],
  {g, gammasForGrid}];

(* ---- Table I: truncation error, constraints, and the threshold itself ---- *)
printTable["TABLE I. Truncation error per scale (and normalised constraint violation) allowed for a relative accuracy a of gamma, Delta",
  {9, 34, 46}, {"a", "truncation error per feature <=", "points per wavelength: order 2 / 4 / 6 / 8 / spectral"},
  Table[{sci[a, 0], sci[a, 0],
         StringJoin[fix[pointsPerWavelengthFD[2, a], 0], " / ", fix[pointsPerWavelengthFD[4, a], 0], " / ", fix[pointsPerWavelengthFD[6, a], 0],
                    " / ", fix[pointsPerWavelengthFD[8, a], 0], " / ", fix[pointsPerWavelengthSpectral[a], 0]]}, {a, accTargets}]];
Print[""];
Print["Threshold amplitude of ONE family from three codes [LIT 2305.17171]: -3.509144, -3.509091, -3.5088."];
Print["  relative spread between the two refined codes: ", sci[(3509144 - 3509091)/3509091, 1],
      ";  to the third: ", sci[(3509144 - 3508800)/3509091, 1],
      ";  best fine-tuning within one code: ", sci[1525/10^10/13008077*10^7, 1], " [LIT 2607.10843]"];
Print["  => eps quoted in a paper is relative to that code's own threshold at that resolution."];


(* ========================================================================================================
   5. TABLE J: A NUMERICAL EXPERIMENT THAT SHOWS THE ROUND-OFF FLOOR
   ========================================================================================================
   The smallest model with the three ingredients of critical collapse:
     * a "threshold solution" of order one that repeats periodically in logarithmic time
       (a point going round the unit circle by the angle ArcTan[4/3] = 53.13 degrees per step),
     * exactly one growing perturbation (the radius: r - 1 grows by the factor G = 2 per step),
     * two end states: r -> infinity ("collapse") and r -> 0 ("dispersal").
   One step (x, y) -> (x', y'):
         a  = ((x + K)^2 - K^2) - 2 K x      (= x^2, computed through a cancellation; see below)
         b  = ((y + K)^2 - K^2) - 2 K y      (= y^2)
         f  = 1 + ((a + b) - 1)/2        ((G - 1)/2 = 1/2)
         x' = (3/5 x - 4/5 y) f,   y' = (4/5 x + 3/5 y) f
   so that r' = r f and, for r = 1 + d,  d' = 2 d to first order.
   If one step is h = 13/50 of logarithmic time, then gamma = h/Log[2] = 0.375 and
   Delta = 2 Pi h/ArcTan[4/3] = 1.762: close to the spherical scalar field (0.374, 1.72).
   All constants are small rationals, so every interpreter starts from identical numbers.
   The initial data are (x, y) = (p, p/2): "amplitude" p, threshold p* = 2/Sqrt[5] = 0.8944...
   The state is of order one and the perturbation lives in its trailing digits, exactly as in a
   collapse code; nothing random is added: the only noise is the rounding of the arithmetic itself.
   K sets a "cancellation factor" K^2: ((x + K)^2 - K^2) - 2 K x equals x^2 exactly, but it is
   computed as a difference of numbers of size K^2, so its rounding error is K^2 times larger than
   that of x*x, it changes from step to step because x does, and it is not a monotone function of x
   (a rounded-up term is subtracted from a rounded-down one).  This is the structure of a difference
   quotient (u(x+dx) - 2u(x) + u(x-dx))/dx^2, of the 1/r^2 terms near the origin of polar coordinates,
   and of spectral differentiation matrices.
   K = 0 is a clean code; K = 1000 a code that loses six digits to cancellation (K^2 = 10^6).

   The experiment, for each working precision:
     1. bisect on p (on a grid of amplitudes 8 times finer than the last bit of the precision) until
        the bracket is one grid step;
     2. then probe amplitudes below and above the bracket, 4 distances per octave over 13 octaves of
        distance around K^2 number spacings (7 octaves from 1 grid step if K = 0).  Below the bracket no run
        should collapse and above it no run should disperse.  The largest distance at which this FAILS
        is the half-width of the band in which the outcome is erratic: that is the round-off floor.
   Expected: the floor is the last digit of the type for K = 0 and a fixed large factor (a fraction
   of K^2 = 10^6) higher for K = 1000, whatever the precision.

   Fixed working precision: numbers are created with N[..., digits] and the whole computation runs
   inside Block[{$MinPrecision = digits, $MaxPrecision = digits}, ...], which switches off Mathematica's
   precision tracking, so that every operation rounds to exactly that many digits, like hardware
   arithmetic.  digits = 0 means machine numbers (IEEE double, 15.95 digits). *)

toyG = 2;  toyH = 13/50;  toyC = 3/5;  toyS = 4/5;                  (* [ASSUMED] *)
toyGamma = toyH/Log[toyG];  toyDelta = 2*Pi*toyH/ArcTan[toyS/toyC];   (* = 0.3751, 1.7617 *)

(* one evolution: returns {outcome, steps}; outcome +1 collapse, -1 dispersal, 0 undecided *)
toyRun[p_, c_, s_, g2_, kk_, nmax_] := Module[{x = p, y = p/2, a, b, r2, f, xn, n = 0, out = 0},
  While[n < nmax && out == 0,
    a = ((x + kk)*(x + kk) - kk*kk) - 2*kk*x;
    b = ((y + kk)*(y + kk) - kk*kk) - 2*kk*y;
    r2 = a + b;
    If[r2 > 4, out = 1];
    If[r2 < 1/4, out = -1];
    f = 1 + g2*(r2 - 1);
    xn = (c*x - s*y)*f;
    y = (s*x + c*y)*f;
    x = xn;
    n++];
  {out, n}];

(* bisection and probes at one working precision.  Everything that enters and leaves is an exact integer;
   only the evolutions inside use approximate numbers.  Returns {mlo, wrong, tests, dmax, nlo, nb}, where
   2^-nb is the spacing of the working numbers just above 1, MEASURED by halving e until 1 + e/2 rounds to 1
   (the nominal 10^-digits is not what an interpreter necessarily delivers: Mathics3 was measured to carry
   about 63 and 108 bits for 20 and 34 digits, mpmath 70 and 116). *)
toyCore[digits_, kk_, bb_, nmax_, jcK_] := Module[
  {num, c, s, g2, amp, mlo, mhi, mm, res, dmax = 0, nviol = 0, d, tests = 0, rlo, rhi, lowRuns = {}, cand,
   e, nb = 0, jc, jlo, jhi},
  num[q_] := If[digits == 0, N[q], N[q, digits]];        (* an exact number -> working precision *)
  e = num[1];
  While[nb < 400 && Abs[(1 + e/2) - 1] > e/4, e = e/2; nb++];
  jc = jcK + (bb - 3) - (nb + 1);                        (* octave of K^2 number spacings, in grid steps *)
  jlo = Max[0, jc - 6];  jhi = Min[bb - 12, jc + 6];
  c = num[toyC];  s = num[toyS];  g2 = num[(toyG - 1)/2];
  amp[m_] := num[m/2^bb];
  mlo = Quotient[8*2^bb, 10];  mhi = Quotient[95*2^bb, 100];      (* p = 0.80 disperses, p = 0.95 collapses *)
  While[mhi - mlo > 1,
    mm = Quotient[mlo + mhi, 2];
    res = toyRun[amp[mm], c, s, g2, kk, nmax];
    If[res[[1]] == 1, mhi = mm, mlo = mm]];
  Do[
    Do[
      d = 2^j*(8 + k)/8;
      If[IntegerQ[d],
        tests = tests + 2;
        rlo = toyRun[amp[mlo - d], c, s, g2, kk, nmax];
        rhi = toyRun[amp[mhi + d], c, s, g2, kk, nmax];
        If[rlo[[1]] == 1, nviol++; dmax = Max[dmax, d]];
        If[rhi[[1]] == -1, nviol++; dmax = Max[dmax, d]];
        If[rlo[[1]] == -1, AppendTo[lowRuns, {d, rlo[[2]]}]]],
      {k, 0, 6, 2}],
    {j, jlo, jhi}];
  (* steps of the dispersing run nearest to the edge of the erratic band (the probes are in increasing d) *)
  cand = Select[lowRuns, #[[1]] >= dmax &];
  {mlo, nviol, tests, dmax, If[Length[cand] > 0, cand[[1, 2]], 0], nb}];

(* set-up (exact), the experiment at fixed precision, and the formatting (machine numbers) kept apart *)
toyExperiment[digits_, kk_] := Module[{bitsP, bb, nmax, jcK, raw, mlo, nviol, tests, dmax, nlo, nb, epsType, floorEps},
  bitsP = If[digits == 0, 53, Ceiling[digits*Log[2, 10]]];
  bb = bitsP + 3;                                       (* amplitude grid: p = m/2^bb, 8 steps per last bit *)
  nmax = Ceiling[(bitsP*Log[2] + 12)/Log[toyG]] + 40;
  jcK = Ceiling[Log[2, Max[kk^2, 1]]];
  raw = If[digits == 0, toyCore[0, kk, bb, nmax, jcK],
           Block[{$MinPrecision = digits, $MaxPrecision = digits}, toyCore[digits, kk, bb, nmax, jcK]]];
  {mlo, nviol, tests, dmax, nlo, nb} = raw;
  epsType = 2^-nb;                                       (* measured spacing of the working numbers *)
  floorEps = Max[(dmax + 1)/2^bb/(2/Sqrt[5]), epsType];
  {If[digits == 0, "machine (15.95)", IntegerString[digits]], sci[kk^2, 0], StringJoin["2^-", IntegerString[nb]], sci[mlo/2^bb, 12],
   IntegerString[nviol], IntegerString[tests], sci[floorEps, 1], sci[floorEps/epsType, 1],
   fix[nlo*toyH/toyDelta, 1], fix[toyGamma*Log[1/floorEps]/toyDelta, 1]}];

toyRows = {};
Do[
  Do[AppendTo[toyRows, toyExperiment[digits, kk]], {kk, {0, 1000}}],
  {digits, {0, 20, 34}}];
printTable["TABLE J. Round-off floor of bisection in the one-unstable-mode model (gamma = 0.375, Delta = 1.762)",
  {18, 8, 12, 24, 8, 8, 12, 12, 10, 18},
  {"digits", "K^2", "eps measured", "threshold found", "wrong", "tests", "eps_floor", "kappa", "echoes", "gamma ln(1/floor)/Delta"},
  toyRows];
Print[""];
Print["Reading table J: 'wrong' = runs on the wrong side of the bracket out of 'tests' probes;"];
Print["eps_floor = half-width of the band in which wrong outcomes occur (never less than the measured number spacing);"];
Print["kappa = eps_floor / (eps measured).  'echoes' = turns completed by the dispersing run at the edge of that band;"];
Print["the last column is the echo formula of section 3.3 evaluated at the floor (they should agree up to a constant)."];
Print["With K = 0 the floor is the last digit of the type; with K^2 = 10^6 it is four to five digits higher;"];
Print["going from 16 to 20 to 34 digits moves the floor down by the same number of digits.  More bisection steps do not help; more digits do."];
