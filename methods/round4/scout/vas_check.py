import sys
sys.path.insert(0, '/mnt/project-files/collatz/methods/ai/mine')
import entangle_check as E
print('# Vasilyev Thm 6.4 removal and the {11,15} variant, as avoidance statements (T-orbits; odd classes so T=C)')
E.analyse('avoid 9,15 mod 16 (Vasilyev Thm 6.4)', [(9, 16), (15, 16)], 4, 'T')
E.analyse('avoid 11,15 mod 16 (Vasilyev, pi=13/48)', [(11, 16), (15, 16)], 4, 'T')
print('# controls')
E.analyse('zero-entropy control: avoid 1,7,9 mod 16', [(1, 16), (7, 16), (9, 16)], 4, 'T')
E.analyse('positive-entropy toy: avoid 1,7,13 mod 16', [(1, 16), (7, 16), (13, 16)], 4, 'T')
