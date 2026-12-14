# Collapse simulations in D = 9, 10, 11 for two incoming gravitons: a literature audit

Prepared for Aninda Sinha on 14 December 2026 by Claude (worker agent), as a literature audit. Nothing was computed; no simulation was run.

## Contents

- `two-graviton-collapse-audit.html` : the write-up (also published at https://claude.ai/artifact/GT5uHR8HX3C5cszbNvqKGy). The file is the page content as published; opened directly in a browser it renders without the publishing wrapper but is readable.
- `literature_notes.md` : notes per paper with verbatim quotes and where they stand. Every statement is labelled [text] (read in the paper's text), [abs] (abstract or database record only) or [inf] (my inference).
- `scripts/` : the scripts and query lists used.
  - `inspire_find.py` runs a list of INSPIRE literature searches (`q1.txt` seed papers, `q2.txt` gap searches by title, `q3.txt` citing papers by `refersto:recid:`, `q4.txt` abstract and full-text searches).
  - `inspire_abs.py` fetches verbatim abstracts and journal references from INSPIRE by arXiv number.
  - `getpapers.sh` downloads arXiv PDFs and converts them with `pdftotext` (the PDFs and text files are not included here).
- `search_results/` : raw output of the searches (`q1.out` to `q4.out`) and the verbatim INSPIRE abstracts (`inspire_abstracts_verbatim.md`).
- `MANIFEST.sha256` : sha256 of every other file in this folder.

## How to rerun the searches

    python3 scripts/inspire_find.py scripts/q1.txt out.jsonl 4
    python3 scripts/inspire_find.py scripts/q3.txt out.jsonl 14 mostrecent
    python3 scripts/inspire_abs.py abstracts.md 2612.06779 2606.27431

## Limits

- Identifiers were checked against INSPIRE records only (one database, one day).
- "Nothing found" statements rest on INSPIRE searches by title, abstract and full text.
- The four-dimensional baseline is cited from an earlier write-up (https://claude.ai/artifact/24yrM2W4UvQjVg7zGS2idk) and was not redone.
- The work journal kept during the audit: https://claude.ai/artifact/Vm1QDV4Z5yUdxMppDiknJj

## This copy

Pushed to this repository on 14 December 2026. Apart from this README, every file matches the sha256 given by the session that made the audit. `MANIFEST.sha256` was added here, and this README gained its manifest line and this section. The same pack was delivered in the Slack thread as `two-graviton-collapse-audit.zip`.
