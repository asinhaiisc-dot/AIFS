#!/bin/sh
# Rebuild the figures from data/*.csv and then the two-page PDF.
# Needs: python3 with the packages in requirements.txt, and pdflatex
# (Debian/Ubuntu: texlive-latex-base texlive-latex-recommended texlive-fonts-recommended).
# The simulation itself is NOT rerun here; see code/COMMANDS.md and code/run_simulation.sh.
set -eu
cd "$(dirname "$0")"
PYTHON="${PYTHON:-python3}"
export SOURCE_DATE_EPOCH=1796947200 FORCE_SOURCE_DATE=1 TZ=UTC LC_ALL=C MPLBACKEND=pdf
"$PYTHON" figures/make_figures.py > figures/fit_summary.txt
cd review
pdflatex -interaction=nonstopmode -halt-on-error choptuik_review.tex > /dev/null
pdflatex -interaction=nonstopmode -halt-on-error choptuik_review.tex > /dev/null
rm -f choptuik_review.aux choptuik_review.log choptuik_review.out
echo "built review/choptuik_review.pdf ($(pdfinfo choptuik_review.pdf 2>/dev/null | sed -n 's/^Pages: *//p') pages)"
