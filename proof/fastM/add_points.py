"""Compute M(N) with fastM at the given N, one point at a time, and merge each into two_rise_extra.json as soon as
it exists (same compute / merge / checks as auto_points.py: certified values only, atomic write with re-read,
the file stays a superset of two_rise_extra_m110.json; timings and engine hash go to points.json).

usage: python3 add_points.py N1 N2 ... [--threads=1]"""
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import auto_points as ap  # noqa: E402

Ns = sorted({int(a) for a in sys.argv[1:] if not a.startswith('--')})
threads = int(next((a.split('=')[1] for a in sys.argv[1:] if a.startswith('--threads=')), 1))
sha = hashlib.sha256(open(ap.SRC, 'rb').read()).hexdigest()[:16]
frozen = json.load(open(ap.FROZEN))
for N in Ns:
    extra = json.load(open(ap.EXTRA))
    if str(N) in extra:
        print(f"M({N}) already in the table: {extra[str(N)]}", flush=True)
        continue
    res, secs, log = ap.compute([N], threads)
    (M, E), = res.values()
    extra = json.load(open(ap.EXTRA))
    pts = json.load(open(ap.POINTS)) if os.path.exists(ap.POINTS) else {}
    extra[str(N)] = M
    pts[str(N)] = {"M": M, "excess": M - N, "seconds_pass": round(secs, 1), "points_in_pass": 1,
                   "threads": threads, "E_certified": E, "engine_sha256_16": sha}
    assert all(k in extra and extra[k] == val for k, val in frozen.items()), "extra must contain the m110 points"
    ap.write_json_atomic(ap.EXTRA, extra)
    ap.write_json_atomic(ap.POINTS, pts)
    print(f"computed M({N}) = {M} = N + {M - N} ({secs:.0f} s, {threads} thread(s)); merged", flush=True)
    sys.stderr.write(log)
