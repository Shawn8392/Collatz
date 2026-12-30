#!/usr/bin/env python3
"""Print the abstract block of saved arXiv abs pages. Usage: python3 -I abstract_of.py FILE [FILE...]"""
import sys, re, html
for fn in sys.argv[1:]:
    h = open(fn, encoding='utf-8', errors='replace').read()
    m = re.search(r'(?s)<blockquote class="abstract[^"]*">(.*?)</blockquote>', h)
    t = m.group(1) if m else ''
    t = html.unescape(re.sub(r'<[^>]+>', ' ', t))
    print('==', fn.split('/')[-1]); print(re.sub(r'\s+', ' ', t).strip()[:2500]); print()
