#!/usr/bin/env python3
"""Compare the output of the Mathematica file (as run by Mathics3) with the output of crosscheck.py.

usage: compare.py mathics_output.txt python_output.txt
Tables A to I must agree line for line (trailing blanks ignored).  Table J is compared field by field.
"""
import sys

a = [l.rstrip() for l in open(sys.argv[1])]
b = [l.rstrip() for l in open(sys.argv[2])]


def split(lines):
    k = next((i for i, l in enumerate(lines) if l.startswith("TABLE J.")), None)
    return (lines, []) if k is None else (lines[:k], lines[k:])


a1, aj = split(a)
b1, bj = split(b)
n = max(len(a1), len(b1))
diff = [(i + 1, a1[i] if i < len(a1) else "<missing>", b1[i] if i < len(b1) else "<missing>") for i in range(n)
        if (a1[i] if i < len(a1) else None) != (b1[i] if i < len(b1) else None)]
nums = sum(len([t for t in l.split() if any(c.isdigit() for c in t)]) for l in a1)
print(f"Tables A to I: {len(a1)} lines in the Mathics output, {len(b1)} in the Python output; about {nums} number fields.")
print(f"Lines that differ: {len(diff)}")
for i, x, y in diff[:40]:
    print(f"  line {i}:\n    mathics: {x}\n    python : {y}")
print()
if not aj:
    print("Table J: not present in the Mathics output (run not finished).")
else:
    ra = [l for l in aj[3:] if l.strip() and l.split()[0] in ("machine", "20", "34")]
    rb = [l for l in bj[3:] if l.strip() and l.split()[0] in ("machine", "20", "34")]
    print(f"Table J: {len(ra)} rows in the Mathics output, {len(rb)} in the Python output.")
    print(aj[1])
    for x, y in zip(ra, rb):
        print("  mathics: " + x)
        print("  python : " + y)
        print("  -> " + ("identical" if x == y else "differ"))
