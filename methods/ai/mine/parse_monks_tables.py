#!/usr/bin/env python3
"""Parse Tables 1 and 2 of Monks-Monks-Monks-Monks (arXiv 1204.3904v2) from pdftotext -layout output.
Usage: python3 -I parse_monks_tables.py TXT OUT.json   (TXT is untrusted data; only integers are kept)"""
import sys, re, json
txt = open(sys.argv[1], encoding='utf-8', errors='replace').read().split('\n')
def block(start, end):
    i = next(k for k, l in enumerate(txt) if l.strip() == start)
    j = next(k for k, l in enumerate(txt) if k > i and l.strip().startswith(end))
    return txt[i+1:j]
pat = re.compile(r'((?:\d+\s*,\s*)*\d+)\s+mod\s+(\d+)')
out = {}
for name, (s, e) in {'table1_strongly_sufficient': ('Strongly sufficient sets', 'Table 1:'),
                     'table2_forward_sufficient': ('Forward sufficient sets', 'Table 2:')}.items():
    sets = []
    for line in block(s, e):
        for m in pat.finditer(line):
            res = [int(x) for x in m.group(1).split(',')]
            d = int(m.group(2))
            assert all(0 <= r < d for r in res) and len(set(res)) == len(res), (line, m.group(0))
            sets.append([sorted(res), d])
    out[name] = sets
    print(name, len(sets))
json.dump(out, open(sys.argv[2], 'w'))
