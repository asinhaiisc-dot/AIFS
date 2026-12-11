# Can a critical-collapse study of axisymmetric vacuum gravitational waves be run here, and how long would it take?

Assumption (the coordinator's reading, not confirmed by the requester): "the resources we have at present" means this
Claude session's own cloud container: 4 vCPU, 13.35 GiB, no GPU, commands capped at 2 hours, container not
guaranteed to persist (`machine.md`).

Labels used below: **[measured]** = run in this session, log path given; **[read]** = from a paper, quote in
`published_costs.md`; **[inferred]** = my arithmetic or extrapolation, reasoning given.

## Answer in brief

- A sub/supercritical bracket: **done in this session**. Dispersal at 6% below the published threshold, lapse
  collapse at 5% above, an apparent horizon found from 14% above (not at 5%); 2-5 minutes per run [measured,
  `prototype.md`].
- Tuning to |p - p*|/p* ~ 1e-2: **feasible**, 0.5-9 hours of computing per family with the code generator as it
  stands [inferred from measured throughput].
- ~ 1e-4: **feasible but slow**, about 1 day (256 x 48 grid) to 10 days (384 x 96 grid) per family with the generated
  code as it stands, 4 times less with a purpose-built 2-D layout; several pieces of code have to be written first.
- ~ 1e-6 (what the cheapest published code reached): **marginal**. 16-31 days of continuous 4-core computing per
  family with the generated code as it stands, 4-8 days with a purpose-built layout, at the published 384 x 96
  resolution; more than that with a resolution study. As a chain of 2-hour segments in a container that may be reset,
  I would not plan on it here.
- Beyond 1e-6, or the families whose collapse happens away from the centre, or the approach of the other two
  published codes: **out of reach** (10^4 CPU-hours per run and 10^6-10^7 core-hours per family [read]).

Computing time is the smaller part. Nothing in the published work is limited by memory, and little by raw time; it is
limited by gauge pathologies, by error at the coordinate origin, and by being unable to decide whether a
near-threshold run formed a horizon [read]. The prototype ran into all three within an hour [measured].

## Where the framing of the task needs correcting

1. **Grid size is not the cost driver; the time step is.** In spherical polar coordinates the time step is
   C (dr_0/2) dtheta [read, 1211.6632; measured, the generated code prints exactly this], so the cost of a run scales as
   (Nr Ntheta)^2 times the zoom factor. Memory per point is irrelevant (largest case about 1.3 GiB).
2. **The three modern codes are not three versions of the same expense.** The spherical-polar code uses 384 x 96 =
   3.7e4 points; the Cartesian fixed-mesh-refinement code about 11 levels of order 2048^2 points and "~10^4 CPU-hours
   per run"; the spectral-element code "approximately 10^6 core hours ... for a single family" [read]. Only the first
   fits on 4 cores, and it has known limits: it cannot follow collapse away from the centre and it stalls at about six
   digits because of error at the origin [read].
3. **Null coordinates are not an available cheaper route for vacuum.** The published null-coordinate code treats an
   axisymmetric scalar field and its authors state that "vacuum collapse will require a different choice of radial
   coordinate" [read, 2404.15839]; the later papers in that series that I could list do not do vacuum axisymmetry.
4. **Pretorius and East 2018 is not a vacuum collision and not a threshold study**: the plane-fronted waves are
   sourced by null dust and the data are chosen so that "a black hole forms promptly" [read]. It says nothing about
   scaling and quotes no cost.
5. **The stock gauge of the suggested code generator fails for this problem.** The `two_blackholes_collide` example
   uses 1+log slicing with a Gamma-driver shift. With that gauge the Brill-wave runs blew up for every amplitude tried
   except a strongly supercritical one; with zero shift they ran [measured]. The spherical-polar code's authors say
   the same [read, 1909.00850].
6. **Horizons are not how the cheap code classifies runs.** The spherical-polar papers classify by curvature and
   lapse and "do not search for apparent horizons" [read]; the codes that do search report that "failure to find a
   horizon is often the termination condition for the bisection" [read]. In the prototype a horizon was found at 14%
   and 42% above threshold but not at 5% above [measured].
7. Small points: Rinne 2008 is "...gravitational collapse of prolate Brill waves"; the recalled id 2010.09843 for
   Ledvinka and Khirnov is wrong (correct: 2102.09579); two 2026 papers were not on the list and matter here
   (2606.27431, 2607.10843).

## Inputs

### Measured here

| quantity | value | source |
|---|---|---|
| throughput, 8th-order BSSN, zero shift, 384 x 96 x 2, 4 threads | 3.0e6 grid-point right-hand sides per second (2.4e6-3.9e6 over repeats) | `benchmark.md`, `logs/bench_clean.log` |
| same, 4th order | 5.5e6 (5.1e6-6.3e6) | same |
| same, 1 thread | 9.6e5 (8th order), 1.7e6 (4th order); speed-up on 4 threads 3.1-3.4 | same |
| cylindrical (rho, z) layout, 256 x 2 x 512, 4th order, 4 threads | 3.6e6 (3.4e6-3.9e6); time step 0.5 dx | same |
| 8th order at 768 x 192 x 2 (4 times the points), 4 threads | 1.7e6, one measurement: per-point speed falls on larger grids | same |
| memory | 5.4 kB per interior point (8th order), 3.5 kB (4th order), in the generated layout | same |
| time step of the generated code | 1/10007.0 at 384 x 96, r_max 32, s = 4, CFL 0.5 = C (dr_0/2) dtheta exactly | `benchmark.md` |
| coordinate time needed to classify a run at 6-30% from threshold | 12-20 (units of the wave's width) | `prototype.md` |
| a complete real run | 29 650 steps of 128 x 32 x 2 with horizon finder: 265 s | `proto/runs/A-5_cf1.0/timing.txt` |

### Read in the literature

| quantity | value | source |
|---|---|---|
| grid of the spherical-polar code at its best tuning | Nr = 384, Ntheta = 96 per hemisphere, s = 4, outer boundary regridded 64 -> 6.4 (ten-fold), 8th order, RK4, serial; later 640 x 96, 60 -> 4, OpenMP | 2303.05530, 2606.27431 |
| tuning reached with that | bracket of relative width 6e-6; "about six digits" | same |
| Courant factor | 0.4 | 1211.6632 |
| how small the features get | curvature length ~ abs(p - p*)^gamma; gamma = 0.25 (sphGR Teukolsky and Nakamura data), 0.16-0.21 (prague), 0.36-0.385 (Abrahams-Evans, Sorkin, Hilditch 2017) | `published_costs.md`, last table |
| echoing period | Delta ~ 0.5-0.75 for quadrupolar and centred A < 0 Brill data, irregular; ~0.1 for hexadecapolar | same |
| scaling becomes visible at | "a*/a - 1 ~ 10^-3" | 1008.3319 |
| runs per family in practice | "nine simulations" per decimal digit | 2606.27431 |

### Assumed

- Exponent: I carry gamma = 0.25 and 0.37. Echoing period enters only in the statements about what would be seen:
  one echo shrinks lengths by e^Delta = 1.6-2.1 and costs e^(Delta/gamma) in tuning, i.e. about one decade of tuning
  per echo for gamma = 0.25, Delta = 0.55.
- **Zoom needed at depth delta**: zoom(delta) = 10 (2e-6/delta)^gamma, not less than 1. This is anchored on the one
  published data point, that a ten-fold regridding sufficed for the 6e-6 bracket (and 15-fold with 640 points for one
  more echo), and extended with the exponent. It gives zoom 1.0-1.2 at 1e-2, 2.4-3.8 at 1e-4, 12-13 at 1e-6.
- **Steps per run**: early part of duration T_early = 5 on the initial grid, then the critical phase with time to
  accumulation T_c = 5. Two bounds: regridding that tracks the shrinking solution ("late": T_c (ln zoom + 2) on the
  initial-grid step) and regridding done up front so that the whole critical phase runs at the final zoom ("early":
  1.5 T_c zoom). The published code terminates "before the center is affected by the outer boundaries" with a final
  boundary at 4-6.4, which suggests it is nearer the "early" bound. T_early + 2 T_c = 15 reproduces the duration of
  the prototype runs.
- **Number of runs**: bisection from a bracket of relative width 0.3: 5 runs to 1e-2, 12 to 1e-4, 19 to 1e-6; each
  run gets the zoom its own depth needs (early runs are cheaper); total multiplied by 1.5 for reruns. One resolution
  only: a convergence check at 1.5 times the resolution costs about 5 times a run and is not included.
- **Resolution needed at each depth** is the weakest input. I have no convergence data of my own beyond one
  128 x 32 against 192 x 48 comparison. The tiers are: R1 = 128 x 24 per hemisphere, 4th order (what the prototype
  used, roughly); R2 = 256 x 48, 4th order; R3 = 384 x 96, 8th order (published, 2023); R4 = 640 x 96, 8th order
  (published, 2026). R3 and R4 at 1e-6 are what the literature needed. Using R1 or R2 at 1e-4 and beyond is an
  untested hope and I flag it wherever it appears.
- **Layouts**: "stock nrpy" = the generated code as it is (2 points in phi, both hemispheres): 4 Nr Ntheta points per
  step. "2-D code" = one phi plane, one hemisphere, same cost per point: Nr Ntheta points per step. The second does
  not exist here; the factor 4 is arithmetic, not a measurement.

## The estimate

Produced by `scripts/estimate.py 3.0e6 5.5e6`; full output in `logs/estimate_model_output.txt`. Each cell is a range
"late .. early" in the sense above. The one-run table is for gamma = 0.25 (with gamma = 0.37 the 1e-4 entries are up to
30% lower and the others within 10%); the family table spans both exponents. Every number inherits +-25% from the
throughput scatter.

### One run at the depth of the final bisection step

| grid | depth | zoom | smallest dr | time steps | 2-D code | stock nrpy |
|---|---|---|---|---|---|---|
| R1 128 x 24 | 1e-2 | 1.2 | 3.1e-2 | 2.9e4-3.3e4 | 65-74 s | 4-5 min |
| R2 256 x 48 | 1e-2 | 1.2 | 1.5e-2 | 1.2e5-1.3e5 | 17-20 min | 69-79 min |
| R2 256 x 48 | 1e-4 | 3.8 | 4.9e-3 | 1.8e5-2.8e5 | 27-41 min | 1.8-2.7 h |
| R3 384 x 96 | 1e-4 | 3.8 | 6.5e-3 | 2.7e5-4.2e5 | 3.7-5.7 h | 15-23 h |
| R3 384 x 96 | 1e-6 | 12 | 2.1e-3 | 3.4e5-1.2e6 | 4.7-16 h | 19 h-2.7 d |
| R4 640 x 96 | 1e-6 | 12 | 1.2e-3 | 6.1e5-2.1e6 | 14-48 h | 2.3-7.9 d |
| R3 384 x 96 | 1e-8 (both exponents) | 38-71 | 3.4e-4-6.5e-4 | 4.1e5-6.7e6 | 5.7 h-3.8 d | 23 h-15 d |

Memory in all cases below 1.5 GiB.

### One family, bisected to the given depth (sum over runs, times 1.5)

| depth | runs | grid | 2-D code | stock nrpy | credible? |
|---|---|---|---|---|---|
| bracket to ~6% | 6 done | 128 x 32 full sphere | - | **21 min on 2 threads [measured]** | done |
| 1e-2 | 5 | R1 | 7-9 min | 30-35 min | plausible; the prototype resolution |
| 1e-2 | 5 | R2 | 2.0-2.4 h | 8-9.4 h | yes |
| 1e-4 | 12 | R2 | 5.5-7.3 h | 22-29 h | untested whether R2 resolves it |
| 1e-4 | 12 | R3 | 1.9-2.5 d | 7.5-10 d | yes (below the published depth at the published resolution) |
| 1e-6 | 19 | R3 | 3.9-7.7 d | 16-31 d | the published case; the published code stalled at about this depth |
| 1e-6 | 19 | R4 | 12-23 d | 46-91 d | the published 2026 case |

For "at least two families" double these. For the centred families studied in the literature the per-run time base is
similar; a family whose critical time is longer (the hexadecapolar one has tau* ~ 14 [read]) costs proportionally more.

### Other grid strategies

- **Uniform grid** (no zoom): only the 1e-2 rows. Reaching 1e-4 on a fixed sinh grid means running the whole
  evolution at the final resolution, which is the "early" end of each range or worse.
- **Sinh/logarithmic radial grid with regridding**: the rows above. Regridding is not in the generated code and has to
  be written.
- **Fixed or adaptive mesh refinement in (rho, z)**: no angular time-step penalty [measured: dt = 0.5 dx in the
  cylindrical variant]. Inferred cost if one had a Berger-Oliger code with boxes of N x N points that follow the
  shrinking solution: about 4 N^3 f / C point updates per refinement level with f ~ 2 box-crossing times and C ~ 0.25,
  i.e. 5e8 for N = 256, so of order 1e10 for 12-20 levels, of order an hour per run at the measured cylindrical
  throughput. That is 5-20 times fewer point updates than the spherical-polar R3 run at 1e-6 (5e10-1.8e11), with the
  advantage growing with depth because each further level costs the same; it is how Choptuik et al. 2003 reached
  1e-15 for the scalar field with a serial code [read]. It needs an adaptive axisymmetric code, which neither the
  generator nor this session provides; with fixed refinement and large boxes it becomes the 10^4-CPU-hour approach.
  No measured basis for the development effort.
- **Null coordinates**: not available for vacuum (see above).

## Cross-check against published costs

| published | scaled to 4 cores | my estimate for the same depth | ratio | why |
|---|---|---|---|---|
| prague: ~1e4 CPU-hours per run at ~3e-7 [read] | 2500 h = 104 d per run | 5 h-3 d per run (R3, 1e-6) | 30-500 | grid: about 11 levels of ~2048^2 = 4.6e7 points against 3.7e4. Per point the numbers agree: 1e4 CPU-h at my measured 1e6-1.7e6 point updates per core-second is 4-6e13 updates, which is 2048^2 x 4 x ~1e6 fine-level steps x 2-4, and 1e6 fine steps over t ~ 18 is a cell size of ~7e-5, i.e. 10 refinement levels below a coarse cell of 0.07. [inferred] |
| bamps 2017: 1e6-1e7 core-hours per family at 3e-6 [read] | 29-290 years | 4-31 d per family | 300-30000 | 1105-16200 spectral elements of 31^2 points, generalized-harmonic first-order system, no adaptivity; "3 time units per hour" on 1105 cores at the lowest resolution [read] |
| sphGR: no cost published | - | 14-51 single-core hours per run at the 2023 settings (same model, measured 1-thread throughput 9.6e5) | - | consistent with a serial code whose predecessors ran "on a laptop" [read], and with "our computational methods and resources limit us" [read]; this is an inference, not a published figure |

So the published costs and my estimate disagree by two to four orders of magnitude, and the reason is the grid
strategy, not the per-point speed. The estimate here is an estimate **for the spherical-polar strategy only**.

## What the 2-hour cap and container resets do to the plan

- Measured: a background command is killed at its time limit (the first benchmark pass was; `benchmark.md`). Maximum
  is 2 hours.
- Runs that fit in one command (under about 1.5 h): everything at R1; R2 up to 1e-4 in the 2-D layout. Everything
  else is a chain: R3 runs are 2-11 segments of 1.5 h in the 2-D layout and 6-45 in the stock layout.
- Chaining needs checkpoint and restart. The generator has `write_checkpoint` / `read_checkpoint` modules (present in
  the package, used by its `blackhole_spectroscopy` example); **not exercised here**.
- Each segment has to be started by a new command, so something has to wake the session every 2 hours for days to
  weeks. Bisection is sequential (the next amplitude depends on the last outcome), so the 4 cores cannot shorten it:
  with the measured 3.1-3.4 speed-up on 4 threads, one 4-thread run at a time is the efficient use.
- Checkpoints and results have to leave the container after every segment (a few hundred MB per checkpoint in the
  stock layout). No durable store is attached to this session that I can see; where they would go is **unresolved**.
- Running two jobs at once with more threads than cores is ruinous: a 4-thread run slowed by a factor of about 35
  when a 2-thread run shared the machine [measured, `prototype.md`].

## Why this is so much more expensive than spherical scalar-field (Choptuik) collapse

Spherically symmetric scalar-field collapse is a desktop problem even at very deep tuning ("Our spherically symmetric
evolutions were performed on a desktop machine. The aspherical runs were done using 768 CPU cores on SuperMUC-NG"
[read, 2402.06724]; I did not time it here). An estimate of minutes to an hour for the spherical problem does not
carry over to this one, for four reasons: (i) one more dimension, a few
10^4 points per step instead of a few 10^2-10^3; (ii) the polar time-step limit C (dr_0/2) dtheta, about 100 times
smaller than the radial limit at 96 angular points per hemisphere [measured form]; (iii) the null or double-null
formulations that give the spherical problem its automatic zoom are not available for vacuum axisymmetry [read];
(iv) the attainable depth itself is 1e-6, not 1e-15, because of gauge and origin problems rather than time [read].

## What changes with more machines

- Bisection parallelises as n-section: with 9 containers of this size, one decimal digit per round of 9 simultaneous
  runs (the published procedure). Six rounds to 1e-6 at R3, each lasting as long as one run at that depth (9-11 h at
  1e-2 rising to 19 h-2.7 d at 1e-6 in the stock layout), come to roughly 3-7 days per family instead of 16-31 days,
  and families run side by side. [inferred]
- One larger node helps less than it seems: the grid is 4e4-2e5 points, so I would not expect useful scaling much
  beyond 8-16 cores (not measured); many small nodes are the better shape.
- A 2-D purpose-built layout is worth a factor 4 on any hardware [inferred]. Removing the angular time-step limit
  (filtering near the origin, or a (rho, z) adaptive code) is worth far more, and is a code-development question.
- With 10^4-10^6 core-hours (a university cluster allocation) the Cartesian or spectral-element approaches become
  possible; those are existing codes belonging to other groups.

## What could be reproduced at each level of effort

| effort (computing only) | depth | what I would expect to see | what not |
|---|---|---|---|
| done: minutes per run | 6e-2 | dispersal against lapse collapse; apparent horizon when clearly supercritical; lapse oscillations growing in number towards threshold [measured] | any scaling |
| hours to a day | 1e-2 | threshold amplitude to 2 digits, to compare with the published A* = -3.509 (centred A < 0 Brill) | scaling: published work says it appears only at ~1e-3 |
| days to two weeks | 1e-3 to 1e-4 | curvature maximum against distance from threshold over 1-2 decades, hence a rough exponent (the published values scatter from 0.16 to 0.37 between families, so "rough" is all there is to compare with); possibly one echo | a period; universality; horizons near threshold |
| weeks to months, with a resolution study | 1e-5 to 1e-6 | what the spherical-polar papers show: 2-3 irregular echoes at the centre, exponent ~0.25, for centred families only | horizon masses near threshold; bifurcated horizons; anything off-centre; more than ~6 digits |
| not reachable here | < 1e-6; positive-amplitude Brill and hexadecapolar families; any family needing mesh refinement away from the origin | - | - |

"Does a horizon form" has a cheap answer far from threshold (yes, found here at A = -4 and -5) and no cheap answer
near it.

## The collision variant (two packets, head-on)

- Regridding about the origin does not help: before the collision the fine structure is in two packets on the axis
  away from the centre, which is exactly what the spherical-polar code is "less well suited" for [read]. The closest
  published vacuum data are the off-centre Brill families of the spectral-element code, which were "prohibitively
  expensive without AMR" [read].
- A uniform (rho, z) grid is affordable for a coarse answer [inferred from the measured cylindrical throughput]:
  cells of 0.02 over rho < 10, abs(z) < 10 are 5e5 points (1e6 in the stock layout, about 3.4 GiB), 2000 steps to
  t = 20, 8e9 point updates, about 35 minutes per run at the measured 3.6e6 per second, and up to twice that if the
  per-point speed falls on the larger grid as it did in the one large-grid measurement. That resolves features down to perhaps 0.1 and so supports a
  bracket at the 10% level and the question "does a horizon form for this pair of packets", not scaling.
- Not available and not sized: initial data for two boosted packets (momentum constraint as well as Hamiltonian;
  time-symmetric off-centre Brill packets are the easy special case), a scalar field coupled to the generated code
  (the generator has a stress-energy switch; I did not check for a scalar-field module), and mesh refinement.
- For the scalar case the published axisymmetric study used adaptive mesh refinement with up to 28 levels [read].

## Components that would have to be written and validated

Status key: have = exists and ran here; part = exists, not adequate; none = to be written.

| component | status | what has to be built | what usually goes wrong |
|---|---|---|---|
| Initial data, Brill waves | have | done for centred seeds (`proto/brill_id.py`), masses agree with published values to 3 digits [measured]; off-centre seeds need the angular projection generalised | conventions: two papers write the same family with e^q and e^{2q}; a quoted set of masses could not be matched (`prototype.md`) |
| Initial data, Teukolsky or Nakamura waves | none | linear wave solution "dressed" by solving the nonlinear Hamiltonian constraint (Nakamura form is conformally flat and easier) | non-uniqueness: the prague authors found two solution branches and could not reproduce the 1993 data exactly [read] |
| Initial data, colliding packets | none | coupled Hamiltonian and momentum constraints, with scalar source for the scalar case | superposition is not a solution; junk radiation |
| Evolution scheme | have | BSSN in spherical polar coordinates from the generator; runs here | time step limited by the innermost cell times dtheta |
| Gauge | part | zero shift with 1+log ran; the published choice is zero shift with shock-avoiding slicing, d_t alpha = -(alpha^2 + kappa) K, a change to the generated lapse equation, not made here | Gamma-driver shift blows up [measured, read]; 1+log forms coordinate singularities near threshold [read]; with zero shift the run dies soon after collapse [measured] |
| Axis and origin regularity | part | handled by the generator's rescaled variables and parity ghost zones | large constraint residual at the innermost points, converging only at about second order [measured]; "numerical error at the origin becomes increasingly noticeable" in the published code [read] |
| Radial regridding | none | interpolate all fields to a grid with a smaller outer boundary, on a trigger; stop before the boundary influences the centre | interpolation noise at high order; boundary too close |
| Curvature invariants and central proper time | none | Kretschmann/Weyl scalars from the BSSN variables, proper time at the centre, maxima tracking | they are the quantities that show the scaling; without them there is no result |
| Apparent-horizon finder | part | BHaHAHA from the generator found horizons for a black-hole collision and for A = -4, -5 [measured] | not found at A = -3.7 [measured]; near threshold horizons are deformed or come in pairs and published finders need "hand-holding" [read] |
| Classification and bisection driver | none | automatic sub/super decision, bookkeeping of the bracket, rewinding when resolution changes the threshold | misclassification by crashes that are not collapse [read] |
| Checkpoint chain and export | none | 2-hour segments, restart, copy-out | lost state on container reset |
| Validation | none | convergence series; reproduce a published threshold (A* = -3.509, or the Teukolsky 0.00495634 with identical data) | thresholds depend on resolution and gauge at the level being tuned |

Time for this development: the only measured basis is that the prototype chain (data solver checked against
published masses, hook into the generated code, monitor, 14 runs) was assembled and run within this session, about
an hour of machine time interleaved with the other work. I have no measured basis for the remaining components and
give no figure for them.

## Unverified or weak points of this estimate

- The resolution needed at each depth (the tiers) is extrapolated from two published settings.
- The zoom law rests on one published data point and a family-dependent exponent.
- The regridding schedule of the published code is not stated in the papers; hence the "late .. early" ranges.
- The factor 4 for a 2-D layout is arithmetic.
- Checkpointing, shock-avoiding slicing, regridding and curvature diagnostics were not run.
- Throughput scatter of +-25% on an otherwise idle machine is unexplained, and the one measurement on a grid 4 times
  larger was 1.8 times slower per point; the R4 rows in the stock layout may be optimistic by up to that factor.
- Abrahams and Evans's original papers were not obtained; their numbers are second-hand.
