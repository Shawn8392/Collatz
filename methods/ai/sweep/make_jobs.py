# make_jobs.py (agent "sweep"): the statement family and the main job list (dimensions 1-3, natural matrices).
# Per (statement, d): d=1 one run (rw 16, 60 s); d=2 and d=3 two runs of 150 s each (rw 8,16 / 12,16) = 5 min per (statement, d).
import json, sys
sys.path.insert(0, '/mnt/project-files/collatz/methods/ai/sweep')
from family import hp_T

FAMILY = [  # (id, k, S, role, note)
    ('m8_3', 3, [3], 'control', 'YAH T-3mod8 (proved by YAH, d=3 rw=11)'),
    ('m8_1-5', 3, [1, 5], 'control', 'YAH T-1or5mod8 (proved by YAH)'),
    ('m8_1-7', 3, [1, 7], 'control', 'YAH T-1or7mod8 (proved by YAH); no expanding cycle at all'),
    ('m8_1-3', 3, [1, 3], 'control', ''),
    ('m8_3-5', 3, [3, 5], 'control', ''),
    ('m8_1-3-5', 3, [1, 3, 5], 'control', ''),
    ('m16_3-11', 4, [3, 11], 'control', 'mod-16 encoding of T-3mod8'),
    ('m16_1-5-9-13', 4, [1, 5, 9, 13], 'control', 'mod-16 encoding of T-1mod4'),
    ('m16_7-9', 4, [7, 9], 'control', 'genuinely mod 16'),
    ('m16_7-11', 4, [7, 11], 'control', 'genuinely mod 16'),
    ('m16_1-3-7', 4, [1, 3, 7], 'control', 'genuinely mod 16; deep/ranking control'),
    ('m16_1-7-9', 4, [1, 7, 9], 'control', 'genuinely mod 16'),
    ('m16_1-7-11', 4, [1, 7, 11], 'control', 'genuinely mod 16'),
    ('m16_3-5-11', 4, [3, 5, 11], 'control', 'contains the lift {3,11} of T-3mod8'),
    ('m16_5-7-9', 4, [5, 7, 9], 'control', 'genuinely mod 16'),
    ('m16_5-7-11', 4, [5, 7, 11], 'control', 'genuinely mod 16'),
    ('m8_5-7', 3, [5, 7], 'positive', 'YAH Conjecture 4.14'),
    ('m8_7', 3, [7], 'positive', 'YAH Conjecture 4.13 (T-version = C-version, odd class)'),
    ('m8_2-7', 3, [2, 7], 'positive', 'even class'),
    ('m8_0-2-7', 3, [0, 2, 7], 'positive', 'even classes'),
    ('m16_2-3-7-13', 4, [2, 3, 7, 13], 'positive', 'smallest h+ among |S|<=4 mod 16 (T-convention)'),
    ('m16_1-4-7-13', 4, [1, 4, 7, 13], 'positive', '= C-trajectory avoiding {4,7,13} mod 16 (test problem (a))'),
    ('m16_1-7-13', 4, [1, 7, 13], 'positive', 'the SAT toy of deep/ranking'),
    ('m16_1-5-7', 4, [1, 5, 7], 'positive', ''),
    ('m16_1-7', 4, [1, 7], 'positive', ''),
    ('m16_1-7-15', 4, [1, 7, 15], 'positive', ''),
    ('m16_1-3-15', 4, [1, 3, 15], 'positive', ''),
    ('m16_5-7-13', 4, [5, 7, 13], 'positive', ''),
    ('m16_3-7-13', 4, [3, 7, 13], 'positive', ''),
    ('m16_4-7-13', 4, [4, 7, 13], 'positive', 'T-convention {4,7,13} (not test problem (a))'),
    ('m16_7-13', 4, [7, 13], 'positive', ''),
    ('m16_3-7', 4, [3, 7], 'positive', ''),
]

if __name__ == '__main__':
    rows = []
    for sid, k, S, role, note in FAMILY:
        hp, hard, growing, res = hp_T(S, k)
        ok = (role == 'positive') == (hp is not None and hp > 1e-9)
        rows.append(dict(stmt=sid, k=k, S=S, role=role, note=note, hplus=hp, growing=growing, consistent=ok))
        print('%-14s k=%d S=%-14s %-8s h+=%-7s growing=%-5s ok=%s  %s' % (sid, k, S, role, 'none' if hp is None else '%.4f' % hp, growing, ok, note))
    assert all(r['consistent'] for r in rows)
    json.dump(rows, open('/mnt/project-files/collatz/methods/ai/sweep/family.json', 'w'), indent=1)
    jobs = []
    # long jobs first (d=3, then d=2), positives and controls interleaved
    for d, rws, lim in ((3, (12, 16), 150), (2, (8, 16), 150), (1, (16,), 60)):
        for rw in rws:
            for sid, k, S, role, note in FAMILY:
                jobs.append(dict(id='%s_nat_d%d_rw%d' % (sid, d, rw), stmt=sid, k=k, S=S, interp='natural', d=d, rw=rw, limit=lim))
    open('/home/user/work/main_jobs.jsonl', 'w').write('\n'.join(json.dumps(j) for j in jobs) + '\n')
    print(len(jobs), 'jobs')
