# What the published axisymmetric vacuum critical-collapse codes did

Read on 2026-12-12 from the LaTeX sources downloaded from arXiv (`https://arxiv.org/e-print/<id>`), searched and
read in the methods, bisection and limitation sections. Not read cover to cover. Each identifier was confirmed
by title and authors from the source file itself and from the INSPIRE record
(`https://inspirehep.net/api/arxiv/<id>`); the arXiv metadata service answered "Rate exceeded" twice.
Abrahams and Evans 1993 has no arXiv version: only its abstract (INSPIRE record 362163) was read.

`eps` below is the relative width of the final bracket, computed here from the bracket each paper prints.

| id | title | authors | journal (INSPIRE) |
|---|---|---|---|
| INSPIRE 362163 | Critical behavior and scaling in vacuum axisymmetric gravitational collapse | Abrahams, Evans | Phys. Rev. Lett. 70 (1993) 2980 |
| 1309.5008 | Collapse of Nonlinear Gravitational Waves in Moving-Puncture Coordinates | Hilditch, Baumgarte, Weyhausen, Dietrich, Brügmann, Montero, Müller | Phys. Rev. D 88 (2013) 103009 |
| 1504.04732 | A Pseudospectral Method for Gravitational Wave Collapse | Hilditch, Weyhausen, Brügmann | Phys. Rev. D 93 (2016) 063006 |
| 1706.01829 | Evolutions of centered Brill waves with a pseudospectral method | Hilditch, Weyhausen, Brügmann | Phys. Rev. D 96 (2017) 104051 |
| 2102.09579 | Universality of curvature invariants in critical vacuum gravitational collapse | Ledvinka, Khirnov | Phys. Rev. Lett. 127 (2021) 011104 |
| 2205.04379 | Evolution of Brill waves with an adaptive pseudospectral method | Suárez Fernández, Renkhoff, Cors Agulló, Brügmann, Hilditch | Phys. Rev. D 106 (2022) 024036 |
| 2303.05530 | Critical phenomena in the collapse of quadrupolar and hexadecapolar gravitational waves | Baumgarte, Gundlach, Hilditch | Phys. Rev. D 107 (2023) 084012 |
| 2305.17171 | Critical phenomena in the collapse of gravitational waves | Baumgarte, Brügmann, Cors, Gundlach, Hilditch, Khirnov, Ledvinka, Renkhoff, Suárez Fernández | Phys. Rev. Lett. 131 (2023) 181401 |
| 2308.01812 | Formulation Improvements for Critical Collapse Simulations | Cors, Renkhoff, Rüter, Hilditch, Brügmann | Phys. Rev. D 108 (2023) 124021 |
| 2606.27431 | Critical collapse of vacuum spacetimes: Nakamura wave initial data | Baumgarte, Gundlach, Hilditch | Phys. Rev. D 114 (2026) 044064 |
| 2607.10843 | Comparing twist-free axisymmetric gravitational waves near the black hole threshold | Adhikari, Ledvinka, Cors, Baumgarte, Khirnov, Brügmann, Hilditch | Phys. Rev. D 114 (2026) 044095 |

## Per study

**Abrahams, Evans 1993** (abstract only). "A black hole first appears along the sequence at a critical parameter
value p*. ... The critical exponent is β≃0.37 ... Near-critical evolutions produce echoes from the strong-field
region which appear to exhibit scaling." Gauge per Table I of 2607.10843: maximal slicing, quasi-isotropic.
Fine-tuning, resolution, convergence, constraints: not in the abstract; not read.

**Hilditch et al. 2013 (1309.5008).** Two codes: BAM (Cartesian, "explicit 4th-order Runge-Kutta method and
4th-order finite differences", "nested Cartesian grids and Berger-Oliger time stepping") and a BSSN code in
spherical polar coordinates (4th-order differences, partially implicit Runge-Kutta). Gauge: 1+log lapse and
Gamma-driver shift. Teukolsky waves: "the critical value of the amplitude is between A=0.00148 and A=0.00164";
these "are respectively the highest subcritical and lowest supercritical data we tried which did not fail"
(eps about 0.1). Collapse decided by apparent horizon ("detect the formation of apparent horizons"). Limit:
"For amplitudes close to the critical amplitude our codes fail. We believe that this is caused by the lack of
sufficient resolution". Cross-code: "The codes produce consistent results" (lapse profile at t ≈ 3); a
convergence test is shown for a Brill wave with A = 5.

**Hilditch, Weyhausen, Brügmann 2017 (1706.01829).** Pseudospectral, first-order generalized harmonic, no mesh
refinement. "Our current best bound for the critical point is that A* ∈ [A_L, A_U] = [4.6966875, 4.696703125],
an interval of width ∼1.6×10^-5" (eps = 3.3e-6). Search: three sweeps of ten amplitudes, then bisection; "At each
level, once the critical amplitude is bracketed we increase resolution on the bracketing amplitudes to check
convergence and be sure that we truly have bracketed A*". Grids of 1105 to 16200 subpatches. "Our main tool for
classifying spacetimes as supercritical is the axisymmetric apparent horizon" finder. Limits: "A main issue
preventing us from going further economically is the lack of mesh-refinement"; "our initial data solver can
only solve the Hamiltonian constraint down to around the 10^-10 level, which is presumably caused by the use of
irregular coordinates, the Chebyschev-Fourier-Fourier discretization and simply machine precision ... but this
level of error is certainly not the leading order in our present simulations"; "we believe that in the present
simulations the main issue preventing us from going further in the fine-tuning of A* is related to gauge
choice". Also: "the fine-tuning error in A* for a given resolution can be much smaller than the drift towards
convergence when increasing the resolution". Scaling: gradient ∼0.37 "plus a function of period ∼8 ... since we
see only one full period ... we do not consider the result conclusive". Cost per 2205.04379: "approximately
10^6 core hours were used for a single family".

**Ledvinka, Khirnov 2021 (2102.09579).** BSSN in the Einstein Toolkit "modified to analytically assume axial
symmetry", "Berger-Oliger mesh refinement", quasi-maximal slicing solved by a multigrid method, zero shift.
"We concentrated the available resources (∼10^4 CPU-hours per run) here and obtained five echoes and
A*^{TA+} ≐ 1.3008079^{±4}" (eps = 3e-7). Brill A>0: "defied our bisection attempts most, and we got an interval
A* ≐ 4.697^{±1}". Exponents: "γ_TA+ = 0.35^{±3}, γ_TA− = 0.37^{±8}, and γ_Brill− = 0.19^{±3}"; first echo
excluded from the fits. Echo ratios: Δ_TA+ = {0.68, 0.98, 1.02, 1.2}, Δ_Brill− = {0.38, 0.68, 0.5},
Δ_TA− = {0.55, 0.96} "for five, four, and three echoes seen". "We categorize the ID as supercritical if we find
an apparent horizon (AH)." Limit: "The limiting factor in near-critical simulations is the sufficient
resolution of the QMS solver, without which the coordinate singularities known from Ref. [Hilditch 2013]
appear."

**Suárez Fernández et al. 2022 (2205.04379).** Pseudospectral with h-refinement; "an estimate of the truncation
error of the spectral series ... was used as the refinement indicator, ensuring a grid-local relative truncation
error on the order of no more than 10^-9 throughout the domain, at least up to the maximum number of refinement
levels permitted (19 in this work)". Brackets (their Table): centred A>0 [4.69667, 4.69680], centred A<0
[-3.50930, -3.50909] (eps 3e-5, 6e-5). "Only when we reliably find horizons do we classify the data as
supercritical." Ten sub-intervals per stage, "adds one decimal place per stage". Context: "in spherical symmetry
... it is often possible to tune to machine precision |p−p*| ∼ 10^-15. In axisymmetric matter evolutions, values
like |p−p*| ∼ 10^-9 are often possible, whereas the best that could be managed in [2017] was |p−p*| ∼ 10^-5."
Limits: "we cannot preclude the formation of coordinate singularities, which no amount of AMR could cure";
"Usually the constraint violation stays in a range of about 10^-8 to 10^-6 for small initial data. However, when
the Kretschmann scalar grows this violation might reach up to 10^-3"; horizon shapes "change drastically the
closer we get to the threshold".

**Baumgarte, Gundlach, Hilditch 2023 (2303.05530).** BSSN in spherical polar coordinates, reference-metric
formulation, "eighth-order finite-difference stencils", fourth-order Runge-Kutta, "asymptotically logarithmic
radial grid", regridding, shock-avoiding slicing, zero shift. Quadrupole: "N_r = 384 ... N_θ = 96 ... covering
one hemisphere", "a maximum ten-fold increase of resolution"; "we bracket the critical amplitude A* to
approximately 0.00495634 < A* < 0.00495637" (eps = 6e-6). "We can follow these repeated patterns for about two
or three periods, after which neither our fine-tuning nor our grid resolution is sufficient to reliably model
the threshold solution." γ ≃ 0.25, Δ ≃ 0.53 (0.42 to 0.75 by other measures); wiggle period P ≃ 3 in ln eps.
Hexadecapole: N_r = 256, N_θ = 128, bracket 4.251e-4 < A* < 4.252e-4, Δ ≃ 0.1, γ not estimated. Classification
from curvature invariants and the lapse. "the innermost grid points ... are the ones that are most strongly
affected by numerical error". Round-off appears once, about evaluating the initial data near r = 0: "If the
functions were implemented as written, round-off error would lead to imperfect cancellation between the
individual terms".

**Baumgarte et al. 2023 (2305.17171), three codes.** "we adopt A* = −3.509144 for the prague code, A* = −3.509091
for bamps, and A* = −3.5088 for sphGR ... and find very good agreement"; A>0: "A* = 4.696695 for all three
codes". Near-critical runs compared: bamps A = −3.50909, prague A = −3.5090625, in the Kretschmann scalar on the
axis re-expressed in similarity-adapted null coordinates: "The results from the two codes now agree very well."
"we crudely estimate the period to be Δ ≃ 0.6". "While prague and bamps use mesh refinement ..., sphGR is less
well suited for attaining the necessary resolution away from the center." "The fact that our three codes agree
quantitatively on the deviations from exact DSS ... suggests that these are real, rather than numerical
artifacts."

**Cors et al. 2023 (2308.01812)** (spherical scalar field evolved with the 3D pseudospectral code; the only
place where round-off is named as the limit). "In the limit where the lapse tends to zero, constraint violations
are no longer damped and can start to grow due to numerical round-off." "the two HDWG-variants considered and
the DSS-compatible gauge agree very well to 9 digits ... With this level of tuning our results will be affected
by round-off, so to tune further we would need to work with higher precision arithmetic." "We believe the
bottleneck in tuning now to be the effect of round-off error." Thresholds from two gauges "differ in their 10th
digit but none is in principle more real."

**Baumgarte, Gundlach, Hilditch 2026 (2606.27431).** Same spherical polar code, N_r = 640, N_θ = 96. Digit-by-digit
search ("nine simulations for its nine possible values"). "We distinguish subcritical from supercritical data
both from the behavior of the curvature invariants and the lapse function at late times ... At late times,
numerical error starts to dominate our diagnostics, which limits our ability to fine-tune to about six digits."
"Constraint violations remain small during the early part of the evolution, but grow during the latter part, in
particular at the innermost grid point".

**Adhikari et al. 2026 (2607.10843), three codes.** "many spherical studies regularly arrive at a tuning within a
one parameter family to double-precision accuracy, whereas here, even with the present state-of-the-art, we
achieve at best seven decimal places and only for certain families." Classification: subcritical "if, after a
sufficiently long evolution, the Kretschmann scalar has dropped off to a value that is orders of magnitude
smaller than its absolute maximum ... and continues to decrease"; "crashes obviously do not necessarily imply
black hole formation ... We therefore confidently classify spacetimes as supercritical when we can search and
find apparent horizons ... failure to find a horizon is often the termination condition for the bisection."
"numerically, the exact critical amplitude will depend on these changes [of constraint damping, gauge,
resolution], and thus we may have to rerun very tuned simulations (in order to rewind the bisection)."
Refinement: "In our bamps runs, we allow for up to 15 levels of h-refinement, though in practice arrive at most
to 12 ... prague instead employs a nested fixed mesh approach, typically with around 11 levels of 2:1 refined
grids, while sphGR periodically regrids". Most tuned pair: "A = 1.300807615" supercritical and
"A = 1.3008077675 as the most tuned subcritical, constrains the critical threshold amplitude to within a margin
of ∼ 1.525 × 10^-7". "the very real challenge of providing rigorous convergence testing with adaptive meshes
when solutions depend sensitively on the continuum data". Horizon masses differ between codes "up to a factor of
a few ... because of the well-known foliation dependence of the apparent horizon".

## Not found in any of these texts

- A statement of the floating-point type used. (All appear to be standard double-precision codes; none says
  otherwise. This is an inference, not a quote.)
- A repeat of the most fine-tuned bracket in higher precision, or a test of whether the outcome is a monotone
  function of the amplitude inside the last bracket.
- A convergence study of the threshold amplitude itself with resolution, with an order of convergence.
