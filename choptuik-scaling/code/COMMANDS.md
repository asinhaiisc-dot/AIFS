# Commands used for the numbers in this folder

Run in `code/` on 11 December 2026 (gcc 13.3.0, Python 3.13, 4 cores). `N` is the number of rays.
Arguments of `tune.py`: log, mesh centre `vstar`, mesh floor `delta`, outer ray `vmax`, `N`, bracket, relative tolerance, jobs
[, time-step factor, `r0`, `sigma`, family].

    gcc -O3 -march=native -o collapse collapse.c -lm

Finding the accumulation ray of the first family (bump, `phi = p r^2 exp(-(r-3)^2)`): each search prints estimates
of `v*`, which set the mesh centre of the next one.

    python3 tune.py stage0.jsonl 5.7    0.5   7.5 1024 0.0060 0.0075 1e-5 4
    python3 tune.py stage1.jsonl 6.85   0.1   8.5 1569 0.0069370 0.0069378 1e-8 4
    python3 tune.py stage2.jsonl 6.93   0.03  8.5 2200 0.0069374030 0.0069374045 1e-11 4
    python3 tune.py stage3.jsonl 6.9375 0.003 8.5 3078 0.00693740378265 0.00693740378280 2e-15 4

Same for the second family (kink, `phi = (p/2)(1 - tanh((r-2)/0.5))`):

    python3 tune.py famB0.jsonl 4      0.5   9.0 1500 0.03 0.2 1e-5 4 0.5 2.0 0.5 1
    python3 tune.py famB1.jsonl 4.31   0.05  6.0 1873 0.171255 0.171270 1e-10 4 0.5 2.0 0.5 1
    python3 tune.py famB2.jsonl 4.3258 0.004 6.0 2882 0.17126209926 0.17126209929 1e-14 4 0.5 2.0 0.5 1

The study itself (meshes fixed in `campaign.py`: centre 6.9382 / 4.3282, floor 0.002, outer ray 8.5 / 6.0):
exactly the lines of `run_simulation.sh`. Each `campaign.py` call does a threshold search, a scan of 249 dispersing
amplitudes `p = p*(1 - exp(-x))`, `x = 2, 2.125, ..., 33`, and step-by-step traces of the two runs that bracket the
threshold. The first campaigns stopped with the threshold bracketed to 3 last-bit units; `python3 tighten.py
RUNDIR/mesh_TAG.json` then shrank each bracket to neighbouring doubles and redid the traces (the current
`campaign.py` goes to neighbouring doubles directly). Sharpness of the threshold:

    python3 ulpscan.py RUNDIR/mesh_ne100.json 30      # likewise ne200, ne400: one switch D -> B in 61 amplitudes

A run with 800 rays per e-fold (`campaign.py RUNDIR ne800 800`, 12,959 rays) was started as a further check. Its
threshold search finished; its scan was stopped unfinished and is not used (see README).
Two diagnostics quoted in the README were one-off scripts and are described there, not shipped: the scatter of
`ln R_max` over 33 consecutive doubles, and the shift of `p*` that makes the deepest points obey the periodic law.
