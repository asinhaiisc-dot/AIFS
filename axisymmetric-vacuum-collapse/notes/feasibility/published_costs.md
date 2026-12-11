# What the published axisymmetric studies needed

Sources: full text fetched as PDF from arxiv.org and converted with `pdftotext -layout`; the files are in
`sizing/pdfs/` (`<id>.pdf`, `<id>.txt`). Every arXiv id below was confirmed by title and authors with
`http://export.arxiv.org/api/query?id_list=...` (response saved in `pdfs/api/batch1.xml`, `q_khirnov.xml`,
`q_null2.xml`), except 2606.27431, 2607.10843, 2404.15105 and 2404.15839, whose title and authors were read from
the first page of the PDF itself (the API was rate-limited by then). Quotes are verbatim from the `.txt` files, with
line breaks and two-column interleaving removed; "10−5" in the extracted text means 10^-5, "106" means 10^6.

Tuning depth is written as delta = |p - p*| / p*. Where a paper gives a bracket I computed delta from it and say so.

## Summary table

| study (code) | arXiv | grid | zoom mechanism | best delta | cost stated | hardware stated |
|---|---|---|---|---|---|---|
| Abrahams & Evans 1993, 1994 | none (PRL 70, 2980; PRD 49, 3998) | original **not obtained** | not obtained | 1e-4 and 1e-5 (as summarised in the 2025 review 2507.07636); black holes down to 0.2 M_ADM | not obtained | not obtained |
| Garfinkle & Duncan 2001 | gr-qc/0006073 | 42 x 42, up to 162 x 42 (compactified r, z) | none | bracket only: a = 4 disperses, a = 6 collapses | none | DEC Alpha workstations, NCSA Origin 2000 |
| Choptuik, Hirschmann, Liebling, Pretorius 2003 (scalar field) | gr-qc/0305003 | base 65 x 129 in (rho, z) | Berger-Oliger AMR, up to 28 further 2:1 levels | 1e-15 (1e-12 for the most aspherical) | "practical limits (in terms of memory usage and runtime)" of a serial code | UBC vn cluster, MACI cluster (serial runs) |
| Rinne 2008 | 0802.3791 | Nr = Nz = 64, 128, 256 per level | fixed mesh refinement | no bisection | "single-processor implementation" | one processor |
| Sorkin 2011 | 1008.3319 | 200-400 points per compactified direction; or base h = 1/128 with 2 or 4 AMR levels | compactification; PAMR/AMRD | 1.6e-6 quoted (a* = 6.20021 +- 0.00001); threshold value disputed by later work (see quote) | none | Damiana cluster (AEI) |
| Hilditch et al. 2013 (BAM and spherical-polar BSSN, moving puncture) | 1309.5008 | not extracted | box-in-box / none | 10% bracket for Teukolsky waves (0.00148 < A* < 0.00164); codes fail closer | none | - |
| Hilditch, Weyhausen, Bruegmann 2017 (bamps, no AMR) | 1706.01829 | grids G0-G3: 1105 to 16200 spectral subpatches of 31^2 (19^2 for G3) points | hand-adjusted grids | 3.3e-6 (bracket [4.6966875, 4.696703125]) | "approximately 10^6 core hours ... for a single family" / "around 10 million core hours" (both statements are in 2205.04379); 3 time units per hour on 1105 cores at lowest resolution | SuperMUC |
| Khirnov & Ledvinka 2018, Ledvinka & Khirnov 2021 (prague) | 1908.06034, 2102.09579 | Cartesian (cartoon) fixed box-in-box; "around 11 levels of 2:1 refined grids"; 2048 x 2048 points per level in the 2018 validation test | fixed mesh refinement | 3e-7 (A* = 1.3008079 +- 4 in the last digit) | "~10^4 CPU-hours per run" | e-Infrastruktura CZ grid |
| Baumgarte, Gundlach, Hilditch 2019 (sphGR, electromagnetic waves) | 1909.00850 | Nr = 192, Ntheta = 18 | sinh radial grid plus radial regridding | 1e-11 | none | - |
| Suarez Fernandez et al. 2022 (bamps with AMR) | 2205.04379 | spectral elements, up to 19 refinement levels permitted | h-refinement (AMR) | "comparable" to 2017, six families | "with a similar allocation we were able to tune six families" (i.e. of order 10^6-10^7 core hours in total) | not extracted |
| Baumgarte, Gundlach, Hilditch 2023 (sphGR, Teukolsky waves) | 2303.05530 | **Nr = 384, Ntheta = 96** (one hemisphere), 8th-order FD, RK4 | sinh radial grid; regridding with "a maximum ten-fold increase of resolution" (outer boundary 64 -> 6.4) | 6e-6 (bracket 0.00495634 < A* < 0.00495637) | none ("our computational methods and resources limit us to a more modest fine-tuning") | not stated; code was serial at the time (see 2606.27431) |
| Baumgarte et al. 2023 (three codes, PRL) | 2305.17171 | as for each code | as for each code | centred A < 0 Brill waves: runs shown at A = -3.50909 (bamps) and -3.5090625 (prague) against adopted A* = -3.509091 and -3.509144, i.e. 3e-7 and 2e-5 (my arithmetic); sphGR A* = -3.5088 and "we do not include results from sphGR for initial data close to the black-hole threshold" | none | - |
| Gundlach, Baumgarte, Hilditch 2024 (null coordinates, scalar field) | 2404.15105, 2404.15839 | radial Delta x = 0.025-0.05, 9-17 angular points (l_max 8-16) | grid shrinks with the null cone | machine precision for small asphericity; fails for strong asphericity | none | - |
| Baumgarte, Gundlach, Hilditch 2026 (sphGR, Nakamura waves) | 2606.27431 | Nr = 640, Ntheta = 96, OpenMP | regridding in 20 steps, outer boundary 60 -> 4 | about 1e-6 to 2e-6 ("about six digits") | none | not stated |
| Adhikari et al. 2026 (three codes) | 2607.10843 | bamps: "up to 15 levels of h-refinement, though in practice arrive at most to 12"; prague: "around 11 levels of 2 : 1 refined grids" | AMR / FMR / regridding | 1.2e-7 (margin 1.525e-7 at A = 1.3008), bamps only | none | MPI, "several thousand cores" scaling |
| Pretorius & East 2018 (collision) | 1807.11562 | base 320 x 160 cells (my arithmetic from the quoted domain and cell width), up to 7 levels 2:1, 3.84e5 particles | AMR | not a threshold study | "computationally expensive" | - |

The three modern codes differ by five to six orders of magnitude in cost for a comparable depth: the spherical-polar
code uses a few 10^4 grid points in total, the Cartesian fixed-refinement code uses of order 4e6 points per level on
about 11 levels and quotes 10^4 CPU-hours per run, and the spectral-element code used 10^6-10^7 core hours per family
before it had adaptive refinement.

## Quotes

### sphGR (Baumgarte; BSSN, spherical polar, sinh radial grid, regridding)

2303.05530 (https://arxiv.org/abs/2303.05530), numerics:
> "our implementation adopts a reference-metric formulation ... together with a proper rescaling of all tensor
> components to handle the coordinate singularities at the origin and on the coordinate axis. ... more recent
> improvements include the replacement of the partially-implicit Runge-Kutta method with a fourth-order Runge-Kutta
> method of lines for the time evolution, the implementation of an asymptotically logarithmic radial grid, and the
> ability to regrid the radial grid in order to achieve higher resolution close to the origin later in the evolution.
> Our current implementation also uses eighth-order finite-difference stencils to evaluate all spatial derivatives."

> "All simulations shown in this section were performed with Nr = 384 (non-uniform) radial gridpoints that, initially,
> extend to the outer boundary at r_out^init = 64. We allow regridding during these evolutions with a maximum ten-fold
> increase of resolution, in which case r_out^final = 6.4. We also use Ntheta = 96 uniform, azimuthal angular grid
> points, covering one hemisphere."

> "we bracket the critical amplitude A* to approximately 0.00495634 < A* < 0.00495637. While our computational methods
> and resources limit us to a more modest fine-tuning than some other recent studies of critical collapse of
> gravitational waves ..."      [my arithmetic: 3e-8 / 4.956e-3 = 6e-6]

> "We can follow these repeated patterns for about two or three periods, after which neither our fine-tuning nor our
> grid resolution is sufficient to reliably model the threshold solution."

> (hexadecapolar waves) "reduce the number of radial grid points to Nr = 256 ... Ntheta = 128 angular grid points";
> bracket "4.251 x 10^-4 < A* < 4.252 x 10^-4"   [delta = 2e-4]; "While the regridding option in our code helps to
> zoom into center, is less effective for resolving features away from the center".

2606.27431 (https://arxiv.org/abs/2606.27431):
> "Our code adopts a cell-centered non-uniform radial grid with Nr gridpoints that is generated from a uniform grid in
> a variable x in (0, 1) using the function r = r_max sinh(sx)/sinh(s) ... Our code also allows for regridding, by which
> we reduce the value of r_max from an initial value of r_max^init to a final value of r_max^final in N_regrid = 20
> steps ... We impose Robin-type boundary conditions on the outer boundaries, but terminate any evolution before the
> center is affected by the outer boundaries."

> "our results for the Teukolsky waves were obtained with the parameters listed in [27], i.e. s = 4.0, Nr = 384,
> r_max^init = 32, r_max^final = 6.4 and Ntheta = 96. For the simulations of the Nakamura waves ... we used the same
> values of s = 4.0 and Ntheta = 96, but chose Nr = 640, r_max^init = 60, and r_max^final = 4."
(Note: 2303.05530 gives the initial outer boundary of the same Teukolsky runs as 64, not 32. The two papers disagree.)

> "The current version also employs openMP, which allowed us to adopt a higher radial grid resolution (see below) and
> to fine-tune the Nakamura waves ... to slightly better precision than for our simulations of Teukolsky waves"

> "Knowing the critical amplitude A* to n digits, say, we determine the next digit by performing nine simulations for
> its nine possible values. ... At late times, numerical error starts to dominate our diagnostics, which limits our
> ability to fine-tune to about six digits."     Table I: A* = 0.00495634, 4.90186, 0.776404.

> "We focus on subcritical evolutions and therefore do not search for apparent horizons."

1909.00850 (https://arxiv.org/abs/1909.00850), electromagnetic waves, same code:
> "we implement an asymptotically logarithmic grid ..., allowing the innermost radial grid-cell to be about 4 x 10^-3
> the size of the outermost grid-cell ... we allow for radial regridding during the evolution, and start with the outer
> boundary at r_out = 128. Unless noted otherwise we show results for Nr = 192 radial and Ntheta = 18 angular
> gridpoints." ... "For both families we fine-tune the parameter eta up to about |eta - eta*| ~ 10^-11"
> "we found that 'Gamma-freezing' shift conditions do not lead to stable evolutions in the vicinity of the black-hole
> threshold ... We instead choose zero shift."

1211.6632 (https://arxiv.org/abs/1211.6632), the time-step limit of this coordinate system:
> "This minimum distance is approximately Delta_min = min(Delta r, (Delta r/2) Delta theta, (Delta r/2) sin(Delta theta/2) Delta phi).
> We then set Delta t = C Delta_min, where we have chosen a Courant factor C = 0.4 ... It is a well-known disadvantage of
> spherical polar coordinates that the accumulation of gridpoints in the vicinity of the origin leads to a very severe
> limit on the timestep."
> "Despite the small time step, however, we have been able to complete all simulations presented in this paper even with
> a serial code - in fact, some of our simulations were performed on a laptop computer."

1807.10342 (https://arxiv.org/abs/1807.10342), same code, scalar field:
> "we use Ntheta = 12 uniformly allocated angular grid points for eps^2 = 0.01 and 0.5, and Ntheta = 14 for eps^2 = 0.75 ...
> each grid cell is larger than its inner neighbor by a factor of c = 1.025. For most simulations we use Nr = 312 grid
> points, and initially place the outer boundary at r_out^init = 64 ... We allow the code to regrid whenever the
> length-scale l = (phi_,rr)^(-1/2) becomes smaller than 25 Delta r ... We allow up to 20 regrids, shrinking the outer
> boundary by equal factors down to r_out^final = 0.32."   (tuning there: "about eta/eta* - 1 ~ 10^-12 or better")

### prague (Khirnov and Ledvinka; BSSN, Cartesian cartoon, fixed mesh refinement, quasi-maximal slicing)

2102.09579 (https://arxiv.org/abs/2102.09579):
> "The limiting factor in near-critical simulations is the sufficient resolution of the QMS solver ... Among several
> attempts, the initial data (3) appeared to be least demanding. We concentrated the available resources (~10^4
> CPU-hours per run) here and obtained five echoes and A*^TA+ = 1.3008079 +- 4 [in the last digit]."
> "The Brill initial data (1) defied our bisection attempts most, and we got an interval A*^Brill+ = 4.697 +- 1"
> "As A -> A* the numerical simulations become increasingly expensive."
> scaling: "mu_TA+ = -0.44 + 0.17 A +- 0.15, mu_TA- = 0.07 + 0.21 A +- 0.13, and mu_Brill- = -0.49 + 0.17 A +- 0.10 ...
> For ID (1) with A > 0 we get gamma ~ 0.16"

1908.06034 (https://arxiv.org/abs/1908.06034), validation run:
> "We use 6 levels of mesh refinement, with 2048 x 2048 grid points on each, the coarsest level using a spatial step
> size of Delta x = 1/4."

2607.10843 (https://arxiv.org/abs/2607.10843):
> "prague instead employs a nested fixed mesh approach, typically with around 11 levels of 2 : 1 refined grids, while
> sphGR periodically regrids its asymptotically logarithmic radial grid onto a smaller domain"

### bamps (Hilditch, Weyhausen, Bruegmann, Suarez Fernandez, Renkhoff, Cors; pseudospectral, generalized harmonic)

1706.01829 (https://arxiv.org/abs/1706.01829):
> "The parameters of our base grid (G0 in Tab. I) result in a total of 1105 subpatches in cartoon mode. Spreading this
> over the maximum number of cores possible on SuperMUC (i.e. one subpatch per core), the code computes at around 3
> time units per hour at the lowest resolution."
> "Grids G1, G2 and G3 consist of 2560, 4608 and 16200 subpatches, respectively."
> "Our current best bound for the critical point is that A* in [A_L, A_U] = [4.6966875, 4.696703125]"   [delta = 3.3e-6]

2205.04379 (https://arxiv.org/abs/2205.04379):
> "the best that could be managed in [30] was |p - p*| ~ 10^-5 ... the computational cost of the evolutions skyrocketed
> near the threshold of collapse as finer curvature features form and more resolution is needed. For example in [30]
> approximately 10^6 core hours were used for a single family. Besides that, it was found that near the threshold,
> spacetimes simply could not be classified as the evolution would fail before an AH could be found."
> "With an allocation of around 10 million core hours, in that study we were able to tune just a single family to the
> threshold of collapse. ... Presently, with a similar allocation we were able to tune six families to within a
> comparable distance to the threshold of collapse."
(The same paper gives both 10^6 and 10^7 core hours for the 2017 study; I carry both.)

2607.10843:
> "In our bamps runs, we allow for up to 15 levels of h-refinement, though in practice arrive at most to 12 in the case
> shown." ... "The code is parallelized with MPI and displays convincing strong scaling on at least several thousand cores."
> "Confidently classifying the above as our most tuned supercritical spacetime, and A = 1.3008077675 as the most tuned
> subcritical, constrains the critical threshold amplitude to within a margin of ~ 1.525 x 10^-7. We fail to classify
> the spacetimes within this range successfully, as the simulations blow up at a certain point, but we fail to locate
> horizons."
> "In practice, this step is subtle, and consequently failure to find a horizon is often the termination condition for
> the bisection."
> "when finding AHs neither of our two methods is efficient, or robust enough to be used without hand-holding"

2402.06724 (https://arxiv.org/abs/2402.06724), bamps, complex scalar field in axisymmetry:
> "Our spherically symmetric evolutions were performed on a desktop machine. The aspherical runs were done using 768 CPU
> cores on SuperMUC-NG."

### Older work

gr-qc/0006073 (Garfinkle and Duncan, https://arxiv.org/abs/gr-qc/0006073):
> "The code was run in double precision on Dec alpha workstations and on the NCSA Origin 2000. Unless otherwise stated,
> all simulations were run with 42 gridpoints in the r direction and 42 gridpoints in the z direction."
> "Somewhere between a = 4 and a = 6 is an amplitude that leads to critical collapse."

1008.3319 (Sorkin, https://arxiv.org/abs/1008.3319):
> "We use grids with similar mesh-sizes in both spatial dimensions h_r = h_z = h, and time-steps of h_t = 0.04 h and
> h_t = 0.05 h. Usually our fixed grids consist of 200, 250, 300 or 400 points, uniformly covering the compactified
> spatial directions. We also experiment with adaptive mesh refinement (AMR), provided by the PAMR/AMRD software.
> In this case we use two or four refinement levels, and the base mesh with the resolution of h = 1/128."
> "In most cases the scaling shows up at relatively large values of a*/a - 1 ~ 10^-3, for all resolutions better than
> h = 1/200."      "The computations were performed on the Damiana cluster of the AEI."
(1309.5008 on this result: "Sorkin also found a significantly larger value for the critical amplitude than in earlier
studies of the same data." 1706.01829 has a section "Comparison with Sorkin" and finds A* = 4.6967 for the centred
seed; I did not extract the details of that comparison.)

0802.3791 (Rinne, https://arxiv.org/abs/0802.3791; the title is "...gravitational collapse of prolate Brill waves"):
> "We run the simulation with three different resolutions, Nr = Nz in {64, 128, 256}."
> "Moving the outer boundary much further out by adding more coarse grids is not feasible for this evolution because
> of the computational cost involved in the current single-processor implementation of the code."

1309.5008 (Hilditch et al. 2013, https://arxiv.org/abs/1309.5008), moving-puncture gauge:
> "the critical value of the amplitude is between A = 0.00148 and A = 0.00164" (Teukolsky waves)
> "Unfortunately, our simulations still break down, even for Teukolsky waves, in the most interesting regime, namely
> close to the critical amplitude. ... We believe that this failure occurs because of the lack of sufficient spatial
> grid resolution."
> "We consistently find that positive amplitude Brill waves ... fail to produce long-term stable evolutions with the
> moving-puncture gauge, unless the initial amplitude is small."
> (negative amplitude, centred) "We evolved three sets of initial data with rho_0 = 0 and A < 0, namely A = -1, -2.5 and
> A = -5 ... we were able to follow the collapse of geometrically oblate Brill wave past black hole formation, and in
> contrast to positive-amplitude Brill waves we were also able to locate apparent horizons, at least in the spherical
> coordinate code"

Abrahams and Evans 1993 (Phys. Rev. Lett. 70, 2980) and 1994 (Phys. Rev. D 49, 3998): not on arXiv; full text not
obtained, so their grid and hardware are **not** in the table (the question "what did 1993 hardware manage" is
answered only through secondary sources). 2305.17171: "they reported a scaling exponent gamma ~ 0.36",
"Delta ~ 0.5 - 0.6, see their Table I". The 2025 review by Gundlach, Hilditch and Martin-Garcia, 2507.07636
(https://arxiv.org/abs/2507.07636), Sec. "Axisymmetric vacuum gravity":
> "Vacuum critical collapse was first studied numerically by Abrahams and Evans, who employed a partially constrained
> formulation of GR, together with maximal slicing and a quasi-isotropic spatial gauge in explicit axisymmetry. ...
> Limited numerical resolution allowed for tuning to find black holes with masses only down to 0.2 of the ADM mass.
> Even this far from the threshold, they found power-law scaling of the black hole mass, with exponent gamma ~ 0.36.
> ... They found tentative evidence for scale echoing in the time evolution, with Delta ~ 0.6, with about three echos
> seen. ... The bounds on p* of these two papers correspond to fine-tuning to |p - p*| ~ 10^-4 and 10^-5, respectively."
The same review on the later work: Ledvinka and Khirnov "obtained bounds with an interval of around |p - p*| ~ 10^-7 in
their best case"; Baumgarte et al. 2023 "With a modest bracketing down to three or four significant figures" (the paper
itself gives a bracket of relative width 6e-6); and "In summary, although there is room for improvement in the degree
of tuning, all the evidence presently suggests that power-law scaling (with a wiggle) is manifest for individual
families, but the critical exponent and echoing period are not universal across families."

### Scalar field in axisymmetry with AMR (the collision-variant lead)

gr-qc/0305003 (https://arxiv.org/abs/gr-qc/0305003):
> "The base level in the adaptive hierarchy used a resolution of 65 x 129 points, and up to 28 additional 2:1-refined
> levels were used in the most nearly critical case."
> "With double precision arithmetic, we are able to tune the initial amplitude of a given family to within a part in
> 10^15 of threshold, corresponding to about 3 full echoes of the spherically symmetric critical solution."
> "To do this with the current code will require that we parallelize it because we have already reached the practical
> limits (in terms of memory usage and runtime) imposed by the hardware to which we have access. Alternatively, one
> could write a code adapted to the spherical critical solution (for instance using spherical polar coordinates with a
> logarithmic radial coordinate). This would allow one to obtain greater resolution, with a given amount of resources"
> footnote: "Due to lack of computational resources (memory and time) we were only able to tune the eps^2 = 3/4 and
> eps^2 = 5/6 cases to within roughly a part in 10^12"

### Null coordinates

2404.15839 (https://arxiv.org/abs/2404.15839), abstract:
> "We present the first numerical simulations in null coordinates of the collapse of nonspherical regular initial data
> to a black hole. We restrict to twist-free axisymmetry, and re-investigate the critical collapse of a non-spherical
> massless scalar field. ... Future work with larger deviations from spherical symmetry, and in particular vacuum
> collapse, will require a different choice of radial coordinate that allows the null generators to reconverge locally."
> "Table I ... Delta x 0.025 / 0.05, N_y 9 / 17, l_max 8 / 16"
> "by the Courant condition applied to the upwinded shift terms, the time step becomes small"

2404.15105 (https://arxiv.org/abs/2404.15105), abstract:
> "We introduce a novel numerical scheme that in effect reduces the angular resolution at small radius, such that the
> time step Delta u for an explicit numerical scheme is limited by the radial resolution Delta x, rather than
> Delta x (Delta theta)^2."

So the null-coordinate route is the cheapest per run where it works (a few thousand grid points), but as published it
has not been made to work for vacuum collapse. An INSPIRE author listing for C. Gundlach after 2023 (saved in
`pdfs/api/inspire_gundlach.json`) shows parts III (2404.16720, hyperbolicity) and IV (2511.14874, "Evolving through the
event horizon, with an application to the spherical charged scalar field") of the null-coordinate series and no
axisymmetric vacuum application. Papers by other authors were not searched (the arXiv search API was rate-limited).

### Collision variant

1807.11562 (Pretorius and East, https://arxiv.org/abs/1807.11562), abstract:
> "introduce methods for numerically solving the Einstein equations coupled to distributions of collisionless massless
> or massive particles, and ... present a first result on the formation of black holes in the head-on collision of
> axisymmetric distributions of null particles. ... initial conditions are chosen so that a black hole forms promptly,
> with essentially no matter escaping the collision ... a black hole is formed containing most of the energy of the
> spacetime, with the remaining 15 +- 1% of the initial energy radiated away as gravitational waves."
> "the coarsest level of the AMR hierarchy covers the entire domain x in [-250M, 250M], y in [0, 250M] with cell widths
> of size 1.5625M, and has up to seven levels of 2:1 refinement, giving a minimum possible cell width of (1.5625/128)M
> ... We evolve until t = 175M ... We sample each matter distribution with n0 = 3.84 x 10^5 geodesics"

This paper is not a vacuum calculation and not a threshold study: the "plane-fronted gravitational waves" are sourced
by null dust, and the data are chosen far above threshold. It gives no cost in core-hours.

## Scaling exponents and echo periods used in `estimate.md`

| source | exponent gamma | period Delta |
|---|---|---|
| Abrahams & Evans, as cited in 2305.17171 | ~0.36 | 0.5-0.6 |
| Sorkin 1008.3319 | "beta = 0.385 +- 0.015" | - |
| Hilditch et al. 1706.01829 | "gamma ~ 0.37" | "Delta ~ 3" (not confirmed later) |
| Ledvinka & Khirnov 2102.09579 | 0.16-0.21 | irregular |
| Baumgarte et al. 2303.05530, quadrupolar Teukolsky | "reasonably well fitted by gamma = 0.25" | "Delta ~ 0.53" (0.42-0.75 by other measures) |
| Baumgarte et al. 2303.05530, hexadecapolar | - | "Delta ~ 0.1" |
| Baumgarte et al. 2606.27431 | "gamma ~ 0.25" | 0.5-0.88 |
| three-code PRL 2305.17171, centred A < 0 Brill | no clean power law | "we crudely estimate the period to be Delta ~ 0.6" |

The exponent is family-dependent and the echoes are not exactly periodic; that is one of the findings of this
literature, and it means the "length scale against tuning" law below is a rough guide only.
