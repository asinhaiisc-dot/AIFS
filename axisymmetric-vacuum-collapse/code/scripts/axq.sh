#!/bin/bash
# usage: axq.sh <tag> <search_query> [max]
D=/tmp/claude-0/-workspace/8da1cf70-0e38-52cb-bc5e-0ec3784acb72/scratchpad/sizing/pdfs/api
for try in 1 2 3 4; do
  curl -sSL --max-time 90 "http://export.arxiv.org/api/query?search_query=$2&max_results=${3:-15}&sortBy=submittedDate&sortOrder=descending" -o $D/q_$1.xml
  if grep -q "<feed" $D/q_$1.xml; then break; fi
  echo "retry $try: $(head -c 80 $D/q_$1.xml | tr '\n' ' ')" >&2; sleep 8
done
python3 -I - "$D/q_$1.xml" <<'PY'
import re,sys
x=open(sys.argv[1]).read()
for e in re.findall(r'<entry>(.*?)</entry>',x,flags=re.S):
    i=re.search(r'<id>(.*?)</id>',e).group(1)
    t=' '.join(re.search(r'<title>(.*?)</title>',e,flags=re.S).group(1).split())
    a=re.findall(r'<name>(.*?)</name>',e)
    print(i.split('/abs/')[-1],'|',t,'|',', '.join(a[:6]))
PY
echo ----
