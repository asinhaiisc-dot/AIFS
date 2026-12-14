#!/usr/bin/env python3
"""Fetch INSPIRE records (verbatim abstract, journal ref, citation count) for a list of arXiv ids.
usage: inspire_abs.py out.md id1 id2 ..."""
import sys, json, time, urllib.request
out = sys.argv[1]
with open(out, "a") as fo:
    for aid in sys.argv[2:]:
        url = "https://inspirehep.net/api/arxiv/%s?fields=titles.title,authors.full_name,abstracts,publication_info,citation_count,control_number" % aid
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "literature-audit-script"}), timeout=12) as r:
                m = json.load(r).get("metadata", {})
        except Exception as e:
            fo.write("## arXiv:%s  FETCH FAILED: %s\n\n" % (aid, e)); continue
        au = [a.get("full_name", "") for a in m.get("authors", [])]
        pi = ""
        for p in m.get("publication_info", []):
            if p.get("journal_title"):
                pi = "%s %s (%s) %s" % (p.get("journal_title"), p.get("journal_volume", ""), p.get("year", ""), p.get("page_start", p.get("artid", ""))); break
        ab = ""
        for a in m.get("abstracts", []):
            if a.get("source", "").lower() == "arxiv": ab = a.get("value", "")
        if not ab and m.get("abstracts"): ab = m["abstracts"][0].get("value", "")
        fo.write("## arXiv:%s | recid %s | cites %s | %s\n%s\n*%s*\n\n%s\n\n" % (aid, m.get("control_number"), m.get("citation_count"), pi, "; ".join(au[:6]) + (" et al." if len(au) > 6 else ""), (m.get("titles") or [{}])[0].get("title", ""), " ".join(ab.split())))
        fo.flush(); time.sleep(0.35)
print("DONE")
