#!/usr/bin/env python3
"""Turn bench logs (lines of key=value) into a throughput table using the difference of two step counts."""
import sys, re, collections
rows = collections.defaultdict(dict)
for fn in sys.argv[1:]:
    for line in open(fn):
        if not line.startswith("variant="): continue
        d = dict(re.findall(r"(\w+)=('[^']*'|\S+)", line))
        key = (d["variant"], int(d["threads"]), float(d["cf"]))
        rows[key].setdefault(int(d["nsteps_req"]), []).append((float(d["wall_s"]), float(d["user_s"]), int(d["maxrss_kB"]), float(d["load1"])))
NR, NTH, NPH = 384, 96, 2
print("variant thr cf  | s/step | 3-D pt-RHS/s | (r,theta) pt-RHS/s | speedup vs 1 thr | maxRSS MiB | bytes per 3-D interior pt | n pairs")
base = {}
for key in sorted(rows):
    v, t, cf = key
    ns = sorted(rows[key])
    if len(ns) < 2: 
        print(f"{v} {t} {cf}: only n={ns}, rss={rows[key][ns[0]][0][2]/1024:.0f} MiB"); continue
    n1, n2 = ns[0], ns[-1]
    vals = []
    for a in rows[key][n1]:
        for b in rows[key][n2]:
            vals.append((b[0]-a[0])/(n2-n1))
    sps = sorted(vals)
    med = sps[len(sps)//2]
    pts = int(NR*cf)*int(NTH*cf)*NPH if not v.startswith('c') else int(256*cf)*2*int(512*cf)
    thr = 4*pts/med
    rss = max(x[2] for x in rows[key][n2])
    if t == 1: base[(v, cf)] = thr
    sp = thr/base[(v, cf)] if (v, cf) in base else float('nan')
    print(f"{v:4s} {t} {cf:3.1f} | {med:.4f} [{sps[0]:.4f}-{sps[-1]:.4f}] | {thr:.3g} | {thr/NPH:.3g} | {sp:.2f} | {rss/1024:.0f} | {rss*1024/pts:.0f} | {len(vals)}")
