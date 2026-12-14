#!/bin/sh
# usage: getpapers.sh <outdir> <id> [<id> ...]   fetches arXiv PDFs and converts them to text
out="$1"; shift
for id in "$@"; do
  f=$(echo "$id" | tr '/' '_')
  if [ ! -s "$out/$f.txt" ]; then
    curl -sS -L --max-time 60 -A "literature-audit-script" -o "$out/$f.pdf" "https://arxiv.org/pdf/$id" || echo "FAIL curl $id"
    if head -c 5 "$out/$f.pdf" | grep -q '%PDF'; then pdftotext -layout "$out/$f.pdf" "$out/$f.txt" 2>/dev/null; echo "ok $id $(wc -c < "$out/$f.txt")"; else echo "NOTPDF $id $(head -c 200 "$out/$f.pdf" | tr '\n' ' ')"; fi
    sleep 3
  fi
done
echo DONE
