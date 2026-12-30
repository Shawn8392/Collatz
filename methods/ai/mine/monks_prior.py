#!/usr/bin/env python3
"""Which 2021-2026 residue theorems were already implied by Monks et al. 2013 (arXiv 1204.3904) Tables 1-2?
A set S' mod d' that is sufficient implies sufficiency of any S mod d with S' (as a set of integers) contained in S.
Table 1 = strongly sufficient (divergent orbits AND nontrivial cycles): implies the full YAH-type statement.
Table 2 = forward sufficient (divergent orbits only): implies only the divergent half.
T-orbit statements imply the C-trajectory versions (a C-trajectory contains the T-orbit).
Usage: python3 -I monks_prior.py monks_sets.json"""
import sys, json
from math import lcm
sets = json.load(open(sys.argv[1]))
def contained(Sp, dp, S, d):
    L = lcm(dp, d); Sset = set(S)
    return all((r + dp * j) % d in Sset for r in Sp for j in range(L // dp))
targets = [('YAH Thm 4.9', [0], 4), ('YAH Thm 4.9', [1], 4), ('YAH Thm 4.9', [2], 4), ('YAH Thm 4.9', [3], 4),
           ('YAH Thm 4.10', [2], 8), ('YAH Thm 4.10', [3], 8), ('YAH Thm 4.10', [4], 8), ('YAH Thm 4.10', [6], 8),
           ('YAH', [1, 5], 8), ('YAH', [1, 7], 8),
           ('Perdume', [6], 16), ('Perdume', [12], 16), ('Perdume', [0, 1], 8)]
for a, b in [(2,3),(2,7),(2,8),(2,14),(2,15),(7,9),(7,11),(8,9),(8,11),(9,10),(9,14),(9,15),(10,11),(11,14),(11,15)]:
    targets.append(('Perdume pair mod 16', [a, b], 16))
for a, b in [(12,14),(14,18),(14,22),(14,25),(14,27),(15,18),(15,22),(18,24),(18,28),(18,30),(22,23),(22,28),(22,30),(25,28),(27,28)]:
    targets.append(('Perdume pair mod 32', [a, b], 32))
targets += [('fourier_wren rS32', [9, 15], 16), ('fourier_wren rS32', [11, 15], 16), ('fourier_wren rS32', [27, 28], 32),
            ('Nashida 411a', [1, 15], 64 // 1 if False else 64), ]
# Nashida II Thm 8.2 classes written mod 2^k
nash = [('Nashida 411a', [r for r in range(64) if r % 8 == 1] + [15], 64), ('Nashida 411b', [r for r in range(64) if r % 8 == 1] + [60], 64),
        ('Nashida 412a', [5, 13, 9], 16), ('Nashida 412b', [5, 13, 11], 16),
        ('Nashida 413', [r for r in range(4096) if r % 8 == 7] + [4089], 4096),
        ('Nashida 414a', [r for r in range(2**14) if r % 8 in (5, 7)] + [4089], 2**14),
        ('Nashida 414b', [r for r in range(2**14) if r % 8 in (5, 7)] + [10913], 2**14)]
targets = [t for t in targets if not t[0].startswith('Nashida')] + nash
for name, S, d in targets:
    full = [f'{Sp} mod {dp}' for Sp, dp in sets['table1_strongly_sufficient'] if contained(Sp, dp, S, d)]
    div = [f'{Sp} mod {dp}' for Sp, dp in sets['table2_forward_sufficient'] if contained(Sp, dp, S, d)]
    Sshow = S if len(S) <= 4 else f'{len(S)} classes'
    print(f'{name:22s} {str(Sshow):18s} mod {d:<6d} | Table 1 (full): {full[:3] if full else "-"} | Table 2 (divergent half): {div[:3] if div else "-"}')
