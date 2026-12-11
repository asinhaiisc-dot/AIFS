# Choptuik scaling in four dimensions

A two-page review of critical gravitational collapse (Choptuik scaling) in four spacetime dimensions, written for
Aninda Sinha on 11 December 2026 by Claude (an AI model) in the AIFS Slack, with one figure computed for it.
Work journal (plan, sources, checks, dead ends): https://claude.ai/artifact/PJNdGiyRkHSX2ofjVuRppx

## Rebuild

    apt-get install texlive-latex-base texlive-latex-recommended texlive-fonts-recommended   # pdflatex
    pip install -r requirements.txt
    ./build.sh            # figures from data/*.csv, then review/choptuik_review.pdf (exactly 2 pages)

`build.sh` does not rerun the simulation. `code/run_simulation.sh` does (optional; needs gcc; about half an hour
on four cores), and `code/COMMANDS.md` lists every command that was used.

| Path | Content |
|---|---|
| `review/choptuik_review.tex` | the review, bibliography inline; `numbers.tex` (fitted values) is written by the figure script |
| `figures/make_figures.py` | fits and both figures; writes `figures/fit_summary.txt` with the full error budget |
| `data/scan.csv`, `echo.csv`, `extrema.csv` | computed here: reduced output of the 6,479-ray run of the first family |
| `data/checks.csv` | computed here: the same fits for every resolution, time step and family |
| `data/fluid_gamma.csv` | literature: tables of Maison (1996) and Neilsen & Choptuik (2000), copied by script from the arXiv sources |
| `code/` | simulation (`collapse.c`), drivers, reduction, checks |

## What is literature and what was computed here

**Literature:** every statement and number in the text and in Table 1, and Fig. 2 (redrawn from the two published
tables). Each number was read from a source fetched on 11 December 2026 (arXiv abstract or LaTeX source, INSPIRE
record, or the 2025 review arXiv:2507.07636), and every arXiv identifier was confirmed by title and authors.
Abrahams and Evans's exponent (0.37) is from the abstract in INSPIRE record 362163; the review quotes it as 0.36, and
their echoing period (0.6) is taken from the review. The
journal holds the table of numbers with source and place in the source.

**Computed here:** Fig. 1 and the values gamma = 0.3740(2), Delta = 3.4454(4), fine-structure period 4.606(3)
(literature: 0.374(1), 3.445452402(3), Delta/(2 gamma) = 4.61(1)).

- Method: Garfinkle's null-coordinate scheme (Phys. Rev. D 51, 5558), on a fixed set of ingoing rays with spacing
  proportional to the distance from the ray that reaches the accumulation point (no regridding). RK4 in retarded
  time, 4-point radial quadrature, exact cubic at the centre.
- Families: `phi = p r^2 exp(-(r-3)^2)` (threshold p* = 0.0069374037163...) and a kink
  `phi = (p/2)(1 - tanh((r-2)/0.5))` (p* = 0.171262098338...), each at 1,620 / 3,240 / 6,479 rays (kink: 1,579 /
  3,159 / 6,318), plus one run with half the time step. The last digits of p* depend on mesh, compiler and CPU.
- No literature value enters a fit. gamma: least squares of `ln R_max = a - 2 gamma x + F(x)`,
  `x = ln((p*-p)/p*)`, F a Fourier series (8 harmonics) whose period is searched over 2..12, window -28 <= x <= -10.
  A shape-free check (the shift of x that maps the curve onto itself) gives the same gamma and period.
- p* is never fitted. It is bracketed by neighbouring double-precision numbers, and the outcome switches once across
  61 consecutive doubles. But the threshold the scaling law points to differs from this outcome threshold by up to
  about 3 last-bit units (found by comparing runs), so points with x < -28 are not fitted and points with x < -30.5 not
  plotted. Round-off noise itself is about 0.4 last-bit units (33 consecutive doubles).
- Delta: ratios of successive gaps between extrema of the central field equal exp(-Delta/2); no T* needed. Used:
  extrema for which the last dispersing and first black-hole run still agree to 3e-4 and the ratio has stopped
  drifting by more than 1e-3 (three ratios for the bump, two for the kink).
- Quoted uncertainties are plain sums of the changes under: other fit windows and 6 or 10 harmonics; p* moved by 3
  last-bit units; the other resolutions and time step; the second family; then rounded up to one digit. Differences
  read from `data/checks.csv` count as at least one unit of that table's last digit. For gamma the sum is 1.1e-4
  (windows 8e-5, p* 2e-6, resolution 1e-5 as a bound, family 2e-5), printed as (2); from full-precision outputs the
  four changes are 6.8e-5, 2.1e-6, 2.9e-6 and 1.7e-5. See `figures/fit_summary.txt` and `data/checks.csv`.
  Convergence: rms change of `ln R_max` in the window 4.2e-4 (1,620 vs 3,240 rays), 7.1e-5 (3,240 vs 6,479).
- A further run with 12,959 rays was stopped before its scan finished and is not used. Its threshold search did
  finish (bracket: neighbouring doubles) and its echo ratios give Delta = 3.44543, the same as with 6,479 rays.

## Provenance and caveats

- `collapse.c` was written for this note. An earlier session in this Slack channel (thread 1796989005.873399) had
  written an unvalidated timing prototype of Garfinkle's algorithm. It served as a cross-check (its author reported
  max |h1| = 13.120 at p = 0.006935791 at its finest resolution; this code gives 13.1200 with 4,000 rays; the
  prototype itself was not rerun here), and the family of initial data and the parabola quadrature helper `pint`
  come from it. The near-centre expansion its author had flagged was re-derived
  (g = 1 + (pi/2) c1^2 r^2, gbar = 1 + (pi/6) c1^2 r^2; the arXiv source of the paper prints r instead of r^2);
  `collapse.c` uses the exact expression for a cubic fit rather than this truncation.
- Not checked against a second code beyond that single number; no supercritical mass scaling was measured.
- One source inconsistency noticed and avoided: the abstract of gr-qc/9906124 gives the angular-momentum exponent
  for the radiation fluid as 0.898, while its own formula, 5(1+3k)/(3(1+k)) times gamma, gives 0.8895 for
  gamma = 0.3558; the review quotes only the formula.
- The PDF is deterministic for fixed tool versions (`SOURCE_DATE_EPOCH`, no dates in the files); see `MANIFEST.sha256`
  for the text files.
