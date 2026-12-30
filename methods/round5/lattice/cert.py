# one certified run: prints JSON with the outcome of the exhaustive search for (J, ell)
import sys, math, json
sys.path.insert(0, '/tmp/latt')
from a3lat import setup, search, log2_expected_points
J, ell = int(sys.argv[1]), int(sys.argv[2])
P = setup(J, ell)
res = search(P, bkz_block=20, nmax=2_000_000)
print(json.dumps(dict(J=J, ell=ell, log2E=log2_expected_points(P), points=res['points'], complete=res['complete'],
                      pm1=res['pm1'], hits=[[str(h[0]), h[2]] for h in res['hits']], nodes=res['nodes'],
                      t_red=res['t_red'], t_enum=res['t_enum'])))
