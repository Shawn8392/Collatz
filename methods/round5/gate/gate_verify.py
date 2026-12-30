# gate_verify.py (agent "gate", round 5, 28 Dec 2026): exact re-computation of gate_mitm candidates.
# Independent code (Python big integers): for every candidate (Delta, w1, w2) it rebuilds the block word, computes the
# least nonnegative x of its class mod 2^(3M J) exactly, checks it by direct simulation (block level always; letter
# level phi(x) = (9x+s)/8 for the Thue-Morse system), measures how many blocks x really follows, and reports
#   m_J = least x following J blocks, Z_J = m_J 2^J / 2^(3MJ) (random model: Exp(1)),
#   the order statistics u_k = x_(k) 2^J / 2^(3MJ) (random model: Poisson process of rate 1).
# usage: python3 gate_verify.py <mitm output> [tm]      ("tm": also check letters against T_3 / Tbar_3)
import sys, math, json

def tm(n): return bin(n).count("1") & 1

def parse(path):
    P, cands = None, []
    for line in open(path):
        f = line.split()
        if not f: continue
        if f[0] == "params":
            P = {f[i]: f[i + 1] for i in range(1, len(f) - 1, 2)}
        elif f[0] == "cand":
            cands.append((int(f[1]), int(f[2]), int(f[3])))
    return P, cands

def exact_x(blocks, M, c):
    BITS = 3 * M; MUL = 9 ** M; mod = 1 << BITS
    inv = pow(MUL, -1, mod)
    rho = [(-c[b] * inv) % mod for b in (0, 1)]
    x, Y = 0, 0
    for j, b in enumerate(blocks):
        T = ((rho[b] - Y) * pow(inv, j, mod)) % mod
        x += T << (BITS * j)
        Y += MUL ** j * T
        num = MUL * Y + c[b]
        assert num % mod == 0
        Y = num // mod
    return x

def blocks_followed(x, M, c, cap):
    BITS = 3 * M; MUL = 9 ** M; mod = 1 << BITS
    word, y = [], x
    while len(word) < cap:
        nxt = None
        for b in (0, 1):
            if (MUL * y + c[b]) % mod == 0:
                nxt = b; break
        if nxt is None: break
        word.append(nxt); y = (MUL * y + c[nxt]) // mod
    return word

def letters(x, n):
    out = []
    for _ in range(n):
        m = x % 8
        if m == 0: s = 0
        elif m == 7: s = 1
        else: break
        out.append(s); x = (9 * x + s) // 8
    return out

def main():
    path = sys.argv[1]; check_tm = len(sys.argv) > 2 and sys.argv[2] == "tm"
    P, cands = parse(path)
    M, J, J1, J2 = int(P["M"]), int(P["J"]), int(P["J1"]), int(P["J2"])
    c = [int(P["c0"]), int(P["c1"])]
    BITS = 3 * M
    T = [tm(i) for i in range(M)]; Tb = [1 - t for t in T]
    rows = []
    for d, w1, w2 in cands:
        blocks = [(w1 >> j) & 1 for j in range(J1)] + [(w2 >> j) & 1 for j in range(J2)]
        x = exact_x(blocks, M, c)
        word = blocks_followed(x, M, c, J + 200)
        assert word[:J] == blocks, "block check failed"
        if check_tm:
            L = letters(x, M * J)
            exp = sum((Tb if b else T for b in blocks), [])
            assert L == exp, "letter check failed"
        rows.append((x, d, blocks, len(word)))
    rows.sort()
    # ordering check: exact order vs Delta order (Delta is exact up to +-1 key unit)
    ds = [r[1] for r in rows]
    inv_pairs = sum(1 for i in range(len(ds) - 1) if ds[i] > ds[i + 1] + 2)
    keep = len(rows) // 2
    den = 1 << (BITS * J)
    u = [(r[0] << J) / den for r in rows[:keep]]
    x0 = rows[0][0]
    out = {
        "M": M, "J": J, "J1": J1, "J2": J2, "c": c, "n_cand": len(rows), "kept": keep,
        "order_violations": inv_pairs,
        "m_J": str(x0), "log2_m_J": math.log2(x0) if x0 > 0 else None, "Z_J": (x0 << J) / den,
        "record_word": "".join(map(str, rows[0][2])), "record_total_blocks": rows[0][3],
        "u_first10": [round(v, 4) for v in u[:10]], "u_kept_last": round(u[-1], 3) if u else None,
        "max_total_blocks_among_kept": max(r[3] for r in rows[:keep]),
    }
    # exact counts N(B, J) = #{w : r(w) < 2^B} for B up to log2 of the last kept value
    lim = math.log2(rows[keep - 1][0]) if keep and rows[keep - 1][0] > 0 else 0
    cnt = {}
    for B in range(int(math.floor(math.log2(x0))) if x0 > 0 else 0, int(lim) + 1):
        cnt[B] = sum(1 for r in rows[:keep] if r[0] < 2 ** B)
    out["counts_by_B"] = cnt
    out["model_counts_by_B"] = {B: round((1 << (J + B)) / den, 2) for B in cnt}
    print(json.dumps(out))

if __name__ == "__main__":
    main()
