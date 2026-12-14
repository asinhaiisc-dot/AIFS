# Axisymmetric vacuum collapse in 4D: review material (2026-12-11)

Material behind a review, made on 2026-12-11 for Aninda Sinha, of axisymmetric vacuum gravitational-wave
collapse in 4D: literature notes with verbatim quotes and sources, a feasibility estimate, and a
low-resolution Brill-wave prototype run on a 4-core machine.

The prototype is a demonstration and not a critical-collapse study. As `notes/feasibility/prototype.md`
puts it: the bracket obtained is about 6% wide on each side of the published threshold, there is no scaling
or echo measurement, and the resolution is far below what the published work uses.

- Write-up page: https://claude.ai/artifact/24yrM2W4UvQjVg7zGS2idk
- Work journal: https://claude.ai/artifact/GmT8uKPefpJ4gGFzEmBVcm

## What each folder holds

- `review.html` - the write-up as published at the link above, a single self-contained file to open in a
  browser (it starts at `<title>` without an `<html>` wrapper; a browser opens it as it is).
- `notes/literature/` - `review_notes.md` (the notes: status, critical scaling, horizons, link to 2->2
  scattering, computational facts, open questions, gaps; tags [R] read in full text, [A] abstract only,
  [Rev] via the 2025 review, [I] inference of the note-writer), `sources.md` (every paper with arXiv id or
  INSPIRE record, journal reference, URL, how it was confirmed and how much was read) and `quotes.md`
  (verbatim quotes, numbered Q1 to Q65).
- `notes/feasibility/` - `machine.md` (the machine as measured), `benchmark.md` (measured throughput of the
  generated evolution code), `published_costs.md` (what the published studies needed, with quotes),
  `prototype.md` (the Brill-wave runs, what worked and what failed) and `estimate.md` (the time estimate,
  its assumptions and weak points).
- `code/` - `gen_axi.py` (a parametrised copy of the generator of nrpy's `two_blackholes_collide` example;
  it reads its settings from environment variables `BX_*`), `brill_id.py` (Brill-wave initial-data solver,
  numpy only; usage `brill_id.py A out.bin [Nr=4000] [Nl=20] [R=80] [s=5]`), `BrillWave_ID.c` (initial-data
  hook that reads the table named by the environment variable `BRILL_TABLE`) and `diagnostics.patch` (a
  unified diff from the generated `diagnostics/diagnostics.c` to the version with the hand-added lapse
  monitor; it applies with `patch -p1` inside a generated project).
- `code/scripts/` - run scripts (`run_brill.sh`, `run_brill2.sh`), benchmark scripts (`bench_run.sh`,
  `bench_all.sh`, `bench_clean.sh`, `bench_table.py`, `timeit.py`), the model behind the estimate tables
  (`estimate.py`, run as `python3 estimate.py 3.0e6 5.5e6`) and a helper for arXiv queries (`axq.sh`).
- `runs/<run>/` - the zero-shift runs. Per run: `lapse_monitor.txt`, `timing.txt`, `run.par` and, where the
  finder located a horizon, `BHaHAHA_diagnostics.ah1.gp` (the finder's time series; its header names the
  columns). Run names are `A<amplitude>_cf<resolution factor>_zs`; `_zs_ah2` repeats A = -3.7 with other
  horizon-finder settings.
  Columns of `lapse_monitor.txt`: 1 coordinate time; 2 lapse at the innermost radial point on the
  equatorial plane (the "central lapse"); 3 minimum lapse on the grid; 4 maximum lapse; 5 maximum of
  |tr K|; 6 minimum of the conformal factor variable; 7 number of non-finite grid points. A row with a
  non-zero last column carries placeholder values (1e300) in columns 3 to 6 and is where the run aborted.
- `MANIFEST.sha256` - sha256 of every other file.

File names inside the notes follow the working folder, not this repository: `lit/` is `notes/literature/`,
`sizing/*.md` is `notes/feasibility/`, `proto/brill_id.py`, `proto/BrillWave_ID.c` and `bench/gen_axi.py`
are in `code/`, `scripts/` is `code/scripts/`, and `proto/runs/<run>/` is `runs/<run>/`. Absolute paths of
the form `/tmp/.../scratchpad/...` (the scripts set one at the top) refer to the machine the work was done
on, which is not kept; edit them before running a script elsewhere.

## Code taken from nrpy

`code/gen_axi.py` is a modified copy of `nrpy/examples/two_blackholes_collide.py` from nrpy
(https://github.com/nrpy/nrpy, tag v2.2026.10), which is under the BSD 2-Clause License,
"Copyright (c) 2023, Zachariah Etienne". `code/LICENSE-nrpy.txt` is nrpy's `LICENSE` file at that tag,
unchanged. It also carries nrpy's notice for its TwoPunctures submodules (LGPLv2+), none of which is here.

## How the prototype was run

1. Environment: Python 3.13, gcc 13, `pip install nrpy` (version 2.2026.10) in a virtual environment.
2. Code generation: `python gen_axi.py` with `BX_NAME=brill` (1+log lapse, Gamma-driver shift, the default
   of `BX_SHIFT`) and `BX_NAME=brillf` (1+log lapse, zero shift), `BX_COORD=SinhSpherical`, `BX_NR=128`,
   `BX_NTH=32`, `BX_RMAX=24`, 4th-order differences (`BX_FD=4`), Kreiss-Oliger dissipation and the horizon
   finder switched on (`BX_KO=1`, `BX_AH=1`). The exact command lines were not logged; in particular the
   value given to `BX_SHIFT` for the zero-shift variant is not recorded.
3. In each generated project, `BrillLindquist.c` was replaced by `BrillWave_ID.c` and the monitor block was
   added to `diagnostics/diagnostics.c` (the change in `diagnostics.patch`); then `make`.
4. Initial data: `python3 proto/brill_id.py <A> proto/tables/brill_A<A>.bin 4000 24` for each amplitude.
5. Runs: `VAR=brillf THREADS=2 scripts/run_brill2.sh <A> <M_scale> <ah_search_radius> <conv_factor>
   <t_final> <eta> <tag>` (zero shift), and `scripts/run_brill.sh` with the same arguments for the first
   Gamma-driver runs. Each script writes `run.par` from the project's default parameter file, sets
   `BRILL_TABLE` and `OMP_NUM_THREADS`, runs the binary and appends the wall time to `timing.txt`.
6. The figure on the page is drawn from column 2 of `lapse_monitor.txt` of the runs `A-3_cf1.0_zs`,
   `A-3.3_cf1.0_zs`, `A-3.7_cf1.0_zs` and `A-4_cf1.0_zs`, up to the last row with finite data.

Grid of every run unless stated in `prototype.md`: Nr x Ntheta x Nphi = 128 x 32 x 2, r = 24
sinh(4x)/sinh(4), time step 1/1482.5. Outcomes, checks and failures are in `notes/feasibility/prototype.md`.

## Not in this repository

In the tar.gz attached in the Slack thread of 2026-12-11: the horizon shape files `h.t<iteration>.ah1.gp`,
the 0-D constraint diagnostics `out0d-*.txt`, each run's `err.txt` (progress lines and horizon-finder
messages, with terminal control characters), the run directories of the Gamma-driver ("moving puncture")
runs and of the short test runs, and the logs (code generation, build, benchmark and run logs, the
initial-data validation and the output of the estimate model).

Not kept at all: the 1-D, 2-D and 3-D field dumps of each run, the benchmark run directories, the generated
C projects and compiled binaries, the binary initial-data tables, the Python virtual environment, and the
downloaded PDFs.
