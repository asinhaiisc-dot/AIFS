#!/usr/bin/env python3
"""Run a list of INSPIRE literature searches and print one compact line per hit.
usage: inspire_find.py queries.txt out.jsonl [size]
queries.txt: one query per line, optionally 'label<TAB>query'. Lines starting with # are skipped."""
import sys, json, time, urllib.parse, urllib.request
FIELDS = "titles.title,authors.full_name,arxiv_eprints.value,publication_info,citation_count,earliest_date,control_number,dois.value,collaborations.value"
def fetch(q, size=4, sort="mostcited"):
    url = "https://inspirehep.net/api/literature?" + urllib.parse.urlencode({"q": q, "size": size, "sort": sort, "fields": FIELDS})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "literature-audit-script"}), timeout=12) as r:
                return json.load(r)
        except Exception as e:
            err = str(e); time.sleep(1.5)
    return {"error": err}
def line(h):
    m = h.get("metadata", {})
    au = [a.get("full_name", "") for a in m.get("authors", [])]
    aus = "; ".join(au[:5]) + (" +%d" % (len(au) - 5) if len(au) > 5 else "")
    ax = ",".join(e.get("value", "") for e in m.get("arxiv_eprints", [])) or "-"
    pi = ""
    for p in m.get("publication_info", []):
        if p.get("journal_title"):
            pi = "%s %s (%s) %s" % (p.get("journal_title"), p.get("journal_volume", ""), p.get("year", ""), p.get("page_start", p.get("artid", "")))
            break
    t = (m.get("titles") or [{}])[0].get("title", "")
    return "recid %s | arXiv:%s | %s | cites %s | %s | %s | %s" % (m.get("control_number"), ax, (m.get("earliest_date") or "")[:4], m.get("citation_count"), aus, t, pi)
def main():
    qf, out = sys.argv[1], sys.argv[2]
    size = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    sort = sys.argv[4] if len(sys.argv) > 4 else "mostcited"
    with open(out, "w") as fo:
        for raw in open(qf):
            raw = raw.rstrip("\n")
            if not raw.strip() or raw.startswith("#"): continue
            label, _, q = raw.partition("\t") if "\t" in raw else ("", "", raw)
            if not q: q = label; label = ""
            d = fetch(q, size, sort)
            hits = d.get("hits", {}).get("hits", []) if "hits" in d else []
            total = d.get("hits", {}).get("total") if "hits" in d else None
            fo.write(json.dumps({"label": label, "q": q, "total": total, "error": d.get("error"), "lines": [line(h) for h in hits]}) + "\n"); fo.flush()
            print("## %s [%s] total=%s %s" % (label, q, total, d.get("error") or ""))
            for h in hits: print("   " + line(h))
            sys.stdout.flush(); time.sleep(0.4)
main()
