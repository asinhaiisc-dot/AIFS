# Measured throughput of an axisymmetric Einstein evolution on this machine

## What was timed

A real code, not a stand-in: the BSSN evolution code that the PyPI package `nrpy` (version 2.2026.10) generates for
its BlackHoles@Home example `two_blackholes_collide` (BSSN with a reference metric in curvilinear coordinates,
cell-centred grid, RK4, OpenMP, SIMD intrinsics, axisymmetry imposed by keeping 2 points in phi). I used a
parametrised copy of the example's generator, `bench/gen_axi.py` (the only changes are that coordinate system, grid
size, finite-difference order, shift condition, dissipation and horizon finder are read from environment variables,
and that cylindrical grid sizes were added).

| variant | coordinates and grid | FD order | gauge | directory |
|---|---|---|---|---|
| `b8f` | SinhSpherical, r = 32 sinh(4x)/sinh(4), Nr x Ntheta x Nphi = 384 x 96 x 2 (theta over [0, pi]) | 8 | 1+log lapse, zero shift, Kreiss-Oliger on | `bench/gen/project/b8f` |
| `b4f` | same | 4 | same | `bench/gen/project/b4f` |
| `b8g`, `b4g` | same | 8, 4 | 1+log, Gamma-driver shift | `bench/gen/project/b8g`, `b4g` |
| `c4f` | Cylindrical, Nrho x Nphi x Nz = 256 x 2 x 512, rho < 10, abs(z) < 10 | 4 | 1+log, zero shift | `bench/gen/project/c4f` |

`b8f` is the closest match to the published spherical-polar code (8th-order differences, RK4, zero shift, s = 4,
384 radial points). Initial data for the timing are the example's two Brill-Lindquist black holes; the cost per step
does not depend on the data.

The stock example itself (Spherical 72 x 12 x 2, moving-puncture gauge, horizon finder on) was also generated, built
and run to completion first: head-on collision of two black holes to t = 7.5 in 96 s on 4 threads, common apparent
horizon found with irreducible mass 1.00067 (`logs/nrpy_gen_stock.log`, `logs/nrpy_build_stock.log`,
`logs/nrpy_run_stock_default.log`). Code generation takes 7-32 s and compilation 5-6 s (`logs/gen_*.log`,
`logs/build_*.log`).

## Method

`scripts/bench_run.sh <variant> <threads> <nsteps> [conv_factor]` runs the binary for a fixed number of RK4 steps with
diagnostics switched off and `OMP_PROC_BIND=true`, and reports wall time (monotonic clock), CPU time and peak resident
memory of the child process (`scripts/timeit.py`; `/usr/bin/time` does not exist here). The time per step is the
difference between a 200-step and a 40-step run divided by 160, which removes start-up. One "grid-point right-hand
side" is one evaluation of the full BSSN right-hand side (Ricci tensor, right-hand sides, boundary conditions,
algebraic-constraint enforcement and the RK update, i.e. everything a step does) at one interior grid point; a step
costs 4 of them per point. `scripts/bench_table.py` turns the logs into the tables below.

Two passes:
- `logs/bench_all.log` (first pass, 13:10-13:20 UTC). **Not clean**: I ran code generation, compilation and the
  initial-data solver while it was running, and it was cut off by the 10-minute background limit I had set, before
  the last three runs. Kept for the record; table in `logs/bench_all_table.txt`.
- `logs/bench_clean.log` (13:51 UTC onward). Nothing else of mine running; before it started the only process using
  CPU was the agent harness at about 2%. Three repeats of each configuration, so each entry below is the median over
  the 9 pairings of a 40-step with a 200-step run, with the minimum and maximum in brackets.

## Results (clean pass)

Grid 384 x 96 x 2 = 73 728 interior points; "per (r, theta) point" divides by the 2 points in phi that the generated
code carries.

| variant | threads | seconds per step | grid-point RHS per second (3-D points) | per (r, theta) point | speed-up | peak memory |
|---|---|---|---|---|---|---|
| `b8f` (8th order) | 1 | 0.307 [0.264-0.365] | 9.6e5 | 4.8e5 | 1 | 382 MiB |
| `b8f` (8th order) | 4 | 0.099 [0.076-0.125] | **3.0e6** [2.4e6-3.9e6] | 1.5e6 | 3.1 | 382 MiB |
| `b4f` (4th order) | 1 | 0.177 [0.170-0.216] | 1.7e6 | 8.3e5 | 1 | 244 MiB |
| `b4f` (4th order) | 4 | 0.053 [0.047-0.058] | **5.6e6** [5.1e6-6.3e6] | 2.8e6 | 3.4 | 244 MiB |
| `c4f` (cylindrical, 4th order, 262 144 points) | 1 | 0.841 [0.759-0.842] (4 pairings) | 1.2e6 | 6.2e5 per (rho, z) point | 1 | 838 MiB |
| `c4f` (cylindrical, 4th order, 262 144 points) | 4 | 0.293 [0.272-0.304] (4 pairings) | **3.6e6** | 1.8e6 per (rho, z) point | 2.9 | 838 MiB |
| `b8f` at twice the resolution, 768 x 192 x 2 = 294 912 points | 4 | 0.700 (one pairing: 30-step minus 10-step run) | 1.7e6 | 8.4e5 | - | 1428 MiB |

First pass, for comparison: `b8f` 0.083 s per step on 4 threads (3.6e6 per second), 0.380 on 1 thread; `b4f` 0.064 and
0.079 on 4 threads in two separate measurements, 0.235 on 1 thread; with the Gamma-driver shift (`b8g`, `b4g`) the
1-thread cost was within 10% of the zero-shift cost (0.342 and 0.260 s per step), and the 4-thread numbers of those
two variants are contaminated by my concurrent jobs and should be ignored.

Grid-size dependence: at 768 x 192 x 2 the 8th-order code managed 1.7e6 per second, against 3.0e6 at 384 x 96 x 2
(one pairing only, so within the scatter below this is a factor 1.2-2.3). The larger working set (1.4 GiB) is the
likely reason; not investigated. `estimate.md` uses the 384 x 96 figure throughout, so its entries for the largest
grid in the generated layout (640 x 192 x 2) may be optimistic by up to that factor.

Scatter: repeated measurements of the same configuration differ by up to +-25% (8th order, 4 threads: 0.076 to
0.125 s per step) although the machine was otherwise idle. `/proc/stat` shows about 1.4% steal time since boot, so
this is mostly not the hypervisor taking the CPU away; I did not find the cause. The numbers used in `estimate.md`
are the clean-pass medians, 3.0e6 (8th order) and 5.5e6 (4th order) grid-point right-hand sides per second on 4
threads, and every time derived from them carries at least that +-25%.

Cross-check against real runs (from `prototype.md`, 128 x 32 x 2 grid, 4th order, horizon finder and diagnostics on,
4 threads, machine otherwise idle): 8.9 ms per step = 3.7e6 per second (moving-puncture gauge, 29 650 steps), and
6.3 ms per step = 5.2e6 per second (zero shift, 20 940 steps).

## Memory

| grid | peak resident memory | per interior 3-D point | per (r, theta) point |
|---|---|---|---|
| 384 x 96 x 2, 4th order (3 ghost zones) | 244 MiB | 3.5 kB | 6.9 kB |
| 384 x 96 x 2, 8th order (5 ghost zones) | 382 MiB | 5.4 kB | 10.9 kB |
| 768 x 192 x 2, 8th order | 1428 MiB (both passes) | 5.1 kB | 10.2 kB |
| 256 x 2 x 512 cylindrical, 4th order | 838 MiB | 3.4 kB | 6.7 kB |

Most of this is ghost-zone overhead of the phi direction: 2 interior points carry 6 (4th order) or 10 (8th order)
ghost planes, so only 1/4 to 1/6 of the stored points are interior. A code holding a single phi plane would need
several times less. Either way memory is irrelevant on a 13.35 GiB machine: the largest grid in `estimate.md`
(640 x 192 x 2, 8th order) would take about 1.3 GiB.

## Time step

The generated code printed `dt=1/10007.0` for the 384 x 96 x 2 grid with r_max = 32, s = 4 and CFL factor 0.5, and
`dt=1/40028.0` when both resolutions were doubled. The formula dt = C (dr_0/2) dtheta, with dr_0 = r_max s/(Nr sinh s)
the innermost cell and dtheta = pi/96, gives 1/10007.0. This is the Courant limit quoted for the published
spherical-polar code (arXiv:1211.6632, Eq. 32-33), and it means the step count grows like Nr x Ntheta and the cost of
a run like (Nr x Ntheta)^2. The cylindrical variant printed `dt=1/51.2` for cell size 0.0391, i.e. dt = 0.5 dx, with
no angular penalty.

## Overheads of the generated code relative to a purpose-built axisymmetric code

Measured facts about the generated code: it carries 2 points in phi (plus ghost planes), and the example has no
equatorial-symmetry option, so equatorially symmetric data are evolved on both hemispheres. Inference, not measured:
a code with one phi plane and one hemisphere would do the same physics with 4 times fewer point updates per step at
the same time step. `estimate.md` quotes both ("stock nrpy" and "2-D code").

## Failures and things not measured

- First benchmark pass cut off by the background time limit (`Background command ... was stopped after reaching its
  background time limit`); its 768 x 192 timing pair is incomplete (one 10-step run only).
- First generation attempt with zero shift failed: `ValueError: Cannot adjust "eta" default value, as it does not
  appear in glb_code_params_dict` (the example sets the Gamma-driver damping unconditionally); fixed in
  `bench/gen_axi.py` by guarding that line.
- Not measured: scaling beyond 4 threads, a GPU build (the generator has a `--cuda` option; there is no GPU here), the
  cost of the Kreiss-Oliger and horizon-finder parts separately, and any code with mesh refinement.
