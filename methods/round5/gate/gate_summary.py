# gate_summary.py (agent "gate"): summarise the verified A_3 runs (/tmp/gate/out/A3_J.json) against the random model.
import json, glob, math, re, sys
rows = []
for p in glob.glob("/tmp/gate/out/A3_*.json"):
    try: d = json.load(open(p))
    except Exception: continue
    if d.get("log2_m_J") is None: continue
    rows.append(d)
rows.sort(key=lambda d: d["J"])
print("J  log2(m_J)  Z_J    ratio J/log2m  total_blocks  ones/J  longest_run  u_128")
for d in rows:
    w = d["record_word"]; runs = max(len(m.group(0)) for m in re.finditer(r"0+|1+", w))
    print(f"{d['J']:2d} {d['log2_m_J']:9.2f} {d['Z_J']:7.3f} {d['J']/d['log2_m_J']:.5f} {d['record_total_blocks']:4d} "
          f"{w.count('1')/len(w):.2f} {runs:3d} {d['u_kept_last']}")
Z = [d["Z_J"] for d in rows if d["J"] >= 6]
n = len(Z); Zs = sorted(Z)
ks = max(max(abs((i + 1) / n - (1 - math.exp(-z))), abs(i / n - (1 - math.exp(-z)))) for i, z in enumerate(Zs))
print(f"\nZ_J, J=6..{rows[-1]['J']}: n={n} mean={sum(Z)/n:.3f} (Exp(1): 1) median={Zs[n//2]:.3f} (0.693) "
      f"min={Zs[0]:.4f} KS D={ks:.3f} (5% critical ~ {1.36/math.sqrt(n):.3f})")
print("expected #(Z<0.01) =", round(n * (1 - math.exp(-0.01)), 2), " observed =", sum(z < 0.01 for z in Z))
gaps = []
for d in rows:
    u = d["u_first10"]; gaps += [u[i + 1] - u[i] for i in range(len(u) - 1)]
print(f"pooled order-statistic gaps (first 10 per J): n={len(gaps)} mean={sum(gaps)/len(gaps):.3f} (model 1)")
u128 = [d["u_kept_last"] for d in rows if d["J"] >= 10]
print(f"u_(128): mean={sum(u128)/len(u128):.1f} (model 128, sd 11.3)")
best = max(rows, key=lambda d: d["J"] / d["log2_m_J"])
print(f"luck budget: max J/log2(m_J) = {best['J']/best['log2_m_J']:.5f} at J={best['J']} (1/23 = {1/23:.5f}, 1/24 = {1/24:.5f})")
top = rows[-1]
print(f"bound: every integer |x| < 2^{math.floor(top['log2_m_J'])} follows at most {top['J']-1} aligned blocks "
      f"({8*(top['J']-1)} letters, {24*(top['J']-1)} T-steps)")
