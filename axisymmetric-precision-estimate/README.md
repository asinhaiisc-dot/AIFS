# Precision needed for axisymmetric vacuum critical-collapse runs, and how to trust them

Made on 2026-12-12 for Aninda Sinha by Claude (an AI model) in the AIFS Slack.
Work journal (plan, each step, dead ends, corrections): https://claude.ai/artifact/EjScAj1nXS3gCqzQHVjQiM

The question: what numerical precision (floating-point digits, grid resolution and truncation error, digits
of the tuning parameter, tolerance of the initial-data solve) does a simulation of axisymmetric vacuum
gravitational-wave collapse need in order to reach a given fine-tuning eps = |A - A*|/A* and resolve a given
number of echoes, and how would one validate the result.

## What is here

| Path | Content |
|---|---|
| `axisym_precision_estimate.wl` | **the estimate, as a commented Mathematica file**: inputs with sources at the top, every formula with its derivation, tables A to I, and table J, a small numerical experiment that shows the round-off floor of a bisection search at three working precisions |
| `crosscheck.py` | the same formulas and the same experiment written independently in Python (mpmath) |
| `execution/mathics_output.txt` | output of the Mathematica file run by **Mathics3 10.0.1** (not Wolfram's kernel) |
| `execution/python_output.txt` | output of `crosscheck.py` |
| `execution/comparison.txt` | line-by-line comparison of the two outputs |
| `calibration/` | the measured floating-point calibration: `collapse_T.c` (yesterday's spherical scalar-field collapse code made generic in its real type), drivers `floor_scan.py`, `scatter_fixed.py`, `wide_scan.py`, batch scripts, `results/*.json`, `logs/`, and `results_invalid/` (the withdrawn 128-bit results, kept for the record) |
| `bssn/` | the axisymmetric BSSN sensitivity check: scripts, the monitor patch, run logs, `analysis.txt` |
| `literature_notes.md` | what each published axisymmetric vacuum study did, with quotes from the papers' sources |
| `MANIFEST.sha256` | checksums |

## What executed the Mathematica file

**No Wolfram kernel ran it.** None is installed on the machine (`wolframscript`, `wolfram`, `math`, `MathKernel`
all absent) and a licence could not be obtained in this session. Instead:

1. The file was run from top to bottom by the open-source interpreter **Mathics3 10.0.1** (PyPI; SymPy 1.14,
   mpmath 1.3): `mathics -q -f axisym_precision_estimate.wl`. See `execution/mathics_output.txt`.
2. Every formula was re-typed in Python (`crosscheck.py`, evaluated at 50 digits with mpmath) and the printed
   tables compared line by line with the Mathics output. See `execution/comparison.txt` for the result.
3. Table J (the model experiment) was repeated in Python: with IEEE floats for the machine-precision rows and with
   mpmath at fixed precision for the 20- and 34-digit rows.

**Result of the comparison** (`execution/comparison.txt`):

- Tables A to I: 240 lines, about 1,080 number fields; no line differs between the Mathics3 output and the
  Python output.
- Table J, machine precision (IEEE double in both): both rows identical in every field (threshold found,
  19 wrong outcomes of 104 probes, floor 1.6e-11, kappa 7.3e4 with the cancellation factor 1e6; floor at the
  number spacing without it).
- Table J, 20 and 34 digits: the two programs do not carry the same number of bits for the same nominal digits.
  The experiment measures the spacing of the working numbers itself: Mathics3 2^-64 and 2^-110, mpmath 2^-69 and
  2^-115. Without cancellation the floor is that spacing in both (kappa = 1). With the cancellation factor 1e6,
  kappa is 7e5 and 6e5 in Mathics3 against 3e4 and 7e4 in mpmath: the same conclusion (the floor sits 4.4 to
  5.9 digits above the number spacing at every precision, and moves down with the precision), one order of
  magnitude apart in size. The cause of that factor was not investigated (the estimator itself scatters by a
  factor of about 5 between neighbouring precisions). Mathematica's own arithmetic will give a third set of
  numbers of the same kind.
- The table of fitted exponents printed by the file was checked against the papers' text, not only against the
  Python copy (see `literature_notes.md`).

To stay inside what Mathics3 runs, the file avoids `SetPrecision`, `ScientificForm`, `StringPadRight` and
`TableForm` (Mathics3 does not implement the first three and lays out the fourth differently) and prints its
tables as plain strings. What Mathics3 cannot vouch for: (i) that Wolfram's parser accepts the file (the syntax
is plain, but this was not tested); (ii) the behaviour of `Block[{$MinPrecision = d, $MaxPrecision = d}, ...]`,
which in Wolfram Language fixes the working precision and which Mathics3 accepts but may not enforce (Mathics3
keeps the precision of `N[x, d]` numbers fixed anyway); (iii) the bit-level rounding of Wolfram's
arbitrary-precision arithmetic, so the multi-precision rows of table J should agree with Mathematica in the
level of the floor, not digit for digit; (iv) speed: table J takes minutes in Mathics3; in Mathematica it should
take seconds.

## Main results

Labels: **[LIT]** read from a paper's text; **[MEAS]** measured here; **[EST]** from the formulas in the
Mathematica file; **[ASSUMED]** a choice.

1. **Published state [LIT].** Best fine-tuning in axisymmetric vacuum collapse is about 1e-7 (2102.09579:
   3e-7; 2607.10843: 1.2e-7, "at best seven decimal places and only for certain families"). No paper says it was
   limited by floating-point round-off; the stated limits are resolution, coordinate singularities (gauge) and
   failure to find apparent horizons. Three codes agree on the threshold of one family only to 1.5e-5 and 1e-4.
2. **Round-off floor in a real collapse code [MEAS].** In the spherical scalar-field code, bisection reaches
   neighbouring floating-point numbers in 32-, 64-, 80- and 128-bit arithmetic (relative bracket widths 6.7e-8,
   1.25e-16, 6.1e-20, 1.1e-34); 14 of the 16 type-and-mesh combinations have every bisection round monotone and
   one switch among consecutive representable amplitudes (the two exceptions are in point 3). The round-off noise of the threshold, measured at a
   fixed relative distance 9e-13 from it, is 0.20 to 0.35 machine epsilons in 64-, 80- and 128-bit arithmetic on
   every mesh: eps_floor = kappa * eps_mach with kappa about 0.3 to 1 (`calibration/summary_table.txt`).
3. **kappa is not a constant of a code [MEAS].** The same code in single precision on its finest mesh (3,240 rays)
   has an erratic outcome up to the 1e-2 level (kappa about 1e5; `calibration/logs/wide_p32_ne200.log`): the grid
   spacing is then only 21 floating-point spacings of the coordinate; with 1,620 rays (42 spacings) it is clean.
   And in 128-bit arithmetic on the 405-ray mesh one bisection round at bracket width 3e-20 is not monotone, and
   the run no longer responds to the amplitude: there the limit is the mesh and a discrete decision of the code
   (it calls "all rays reached the centre" a dispersal), fourteen digits above the round-off floor.
4. **The estimate [EST]** (table below, from tables C, E, F, H of the Mathematica file).
5. **Axisymmetric BSSN code [MEAS]**: see `bssn/analysis.txt` and the section below.

| Target eps | Scales L/l_min, gamma 0.19 to 0.51 | Echoes gamma ln(1/eps)/Delta over the vacuum families (subtract 0 to 3) | Type needed, kappa = 0.5 / 1e2 / 1e4 / 1e6 | Digits of A | Refinement levels 2:1, gamma 0.19 / 0.37 / 0.51 |
|---|---|---|---|---|---|
| 1e-2 | 2.4 to 10 | 1.5 to 2.8 | single / single / double / double | 3 | 4 / 5 / 6 |
| 1e-4 | 5.8 to 110 | 2.9 to 5.7 | single / double / double / double | 5 | 5 / 7 / 9 |
| 1e-6 | 14 to 1,100 | 4.4 to 8.5 | single / double / double / double | 7 | 6 / 10 / 13 |
| 1e-8 | 33 to 12,000 | 5.8 to 11.4 | double / double / double / double | 9 | 8 / 12 / 16 |
| 1e-10 | 79 to 130,000 | 7.3 to 14.2 | double / double / double / 80-bit | 11 | 9 / 15 / 19 |
| 1e-12 | 190 to 1,300,000 | 8.7 to 17.0 | double / double / 80-bit / double-double or quadruple | 13 | 10 / 17 / 23 |

(Type needed includes a safety factor 10 above the floor. "single" in the first column is nominal: single
precision cannot represent the grid of a deep run, see point 3.)

## The axisymmetric BSSN check (`bssn/`)

Yesterday's axisymmetric BSSN code (nrpy 2.2026.10 generator `gen_axi.py`; spherical polar coordinates, 128 x 32
points, 4th-order differences, 1+log lapse, zero shift, Kreiss-Oliger dissipation, no horizon finder) was
regenerated (`chain.sh`), the lapse monitor inserted by hand (`monitor_block.c`), and centred Brill waves
evolved to t = 5 for A = -3.3 and A(1 + delta), delta = 1e-14 ... 1e-8 (`chain2.sh`), each with its own
initial-data solve (`brill_id.py`, 4000 radial points, 24 multipoles). `analyse.py` compares the runs;
its output is `analysis.txt`. All [MEAS]:

- The unperturbed run repeated is bit-identical: the outcome is a well-defined function of the amplitude.
- The response of the initial data per unit delta falls from 2.09 (delta = 1e-8) to 0.77 (delta = 1e-14): the
  amplitude enters matrix entries of order one that are added to diagonal entries of order 1e6 to 1e8, so small
  changes are mostly rounded away.
- The irregular part of the response of the central lapse, as an equivalent relative change of the amplitude:
  30 machine epsilons for two amplitudes 1e-14 apart, 200 for 1e-13, about 1,100 for 1e-12; the same at t = 0
  and during the evolution within a factor of two. So at this resolution and this far from threshold the
  evolution adds no visible round-off noise; the initial-data solver sets kappa at 30 to 1,000.
- Limits: one amplitude 6% from threshold, coarse grid, two lapse oscillations, one output quantity.

## Code taken from nrpy

`bssn/gen_axi.py` is a modified copy of `nrpy/examples/two_blackholes_collide.py` from nrpy
(https://github.com/nrpy/nrpy, tag v2.2026.10), which is under the BSD 2-Clause License,
"Copyright (c) 2023, Zachariah Etienne". `bssn/LICENSE-nrpy.txt` is nrpy's `LICENSE` file at that tag,
unchanged. It also carries nrpy's notice for its TwoPunctures submodules (LGPLv2+), none of which is here.

## The calibration (`calibration/`)

`collapse_T.c` is `choptuik-scaling/code/collapse.c` of https://github.com/asinhaiisc-dot/AIFS (commit 0a222cb)
with every variable and constant of type `REAL`; build with
`gcc -O3 -march=native -DPREC=32|64|80|128 -o collapse_PREC collapse_T.c -lquadmath -lm`. The 64-bit build
reproduces the original binary to 11 digits on a test run.

- `floor_scan.py PREC NE VSTAR DELTA OUT.json`: bisection on the integers m of p = m/2^(bits+7) until neighbouring
  numbers; scan of consecutive amplitudes; scan in steps of 1/8 last-bit unit; scatter test.
- `scatter_fixed.py RESULT.json -40`: round-off noise of the threshold at the fixed relative distance 2^-40.
- `wide_scan.py RESULT.json`: outcome on ladders of amplitudes with steps 2^0 ... 2^16 last-bit units.
- `run_all.sh`, `batch2.sh`, `batch3a.sh`, `batch3b.sh`: the runs, in the order they were made.
- `table.py results` prints the summary table.

**A bug, found and fixed.** The first version of the drivers formatted amplitudes with `decimal.Decimal` inside
worker threads, where the precision is the default 28 digits. This is harmless for 32, 64 and 80 bits and wrong
for 128 bits. The 128-bit results obtained with it are in `calibration/results_invalid/` and are not used; the
drivers now use exact integer arithmetic (`exact_decimal`).

## Failures and dead ends

- Wolfram kernel: not available; the Mathematica file was not run by Mathematica.
- Mathics3: the first run was started in a mode that waits for keyboard input and had to be killed; the model
  experiment is slow in Mathics3 (minutes).
- arXiv metadata API: "Rate exceeded" on both attempts; identifiers were confirmed through INSPIRE and through
  the title and author fields of the downloaded sources instead.
- The finer mesh (floor 2e-5) cannot be used in single precision: rays coincide after rounding; that job looped
  and was killed.
- Three versions of the model experiment were discarded before the one in the file: with an exact quarter-turn
  rotation and a rounding step that was a monotone function of the state, the rounded map has a dead band (runs
  that never decide) instead of erratic outcomes. Erratic outcomes need a cancellation in which a rounded-up term
  is subtracted from a rounded-down one, as in a difference quotient; the final version has that.
- A queued job waited for ever because its wait command matched its own command line.
- The stored monitor patch of yesterday's BSSN prototype did not apply to the project generated without the
  horizon finder; the block was inserted by hand.
- The 128-bit calibration had to be redone (bug above).

## Changes made for the repository copy

This copy differs from the files delivered in the Slack thread in four places. The unmodified files are in the
archive attached there (`axisym_precision_deliverables.tar.gz`).

- `bssn/chain2.out`, line 2: the output of `ls -la ... | cut -c1-60` ended in the first 16 characters of an
  absolute path on the machine the runs were made on; those 16 characters were replaced by the placeholder
  `<SCRATCH>`. Nothing else in that file was changed.
- `bssn/LICENSE-nrpy.txt`: added on 2026-12-14 (see "Code taken from nrpy" above).
- `README.md`: this section was added, and on 2026-12-14 the section "Code taken from nrpy".
- `MANIFEST.sha256`: regenerated for this copy (sha256 of every file except the manifest itself).

No file was left out.
