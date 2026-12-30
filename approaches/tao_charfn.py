# Characteristic function of Tao's Syracuse random variable Syrac(Z/3^n Z) via
# phi_{n+1}(xi) = sum_{a>=1} 2^{-a} e(xi*u_a/3^{n+1}) phi_n(xi*u_a mod 3^n),  u_a = 2^{-a} mod 3^{n+1}, e(t)=exp(-2 pi i t)
# (from X_{n+1} = (3 X_n + 1) 2^{-a}, a ~ Geom(2), Tao 2019 Lemma 1.12). Truncate at a <= A (error <= 2^-A).
import numpy as np, sys, time
A = 64
nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 12
phi = np.ones(1, dtype=np.complex128)   # n = 0: Z/1
for n in range(0, nmax):
    N = 3**(n+1); Nprev = 3**n
    t0 = time.time()
    xi = np.arange(N, dtype=np.int64)
    E = np.exp(-2j*np.pi*np.arange(N)/N)
    new = np.zeros(N, dtype=np.complex128)
    for a in range(1, A+1):
        u = pow(2, -a, N)
        idx = (xi * u) % N
        new += (0.5**a) * E[idx] * phi[idx % Nprev]
    phi = new
    m = n+1
    unit = (np.arange(N) % 3) != 0
    absphi = np.abs(phi)
    mx = absphi[unit].max(); arg = int(np.arange(N)[unit][absphi[unit].argmax()])
    # is the argmax (up to sign) a power of 2 mod 3^m?  2 generates (Z/3^m)^*
    k = next(k for k in range(2*N) if pow(2, k, N) == arg % N)
    kneg = next(k for k in range(2*N) if pow(2, k, N) == (-arg) % N)
    # distribution check at n=2 against Tao's listed probabilities
    print(f"n={m:2d}  max_(3 not| xi)|phi| = {mx:.6f}  -log(max)/n = {-np.log(mx)/m:.4f}  argmax xi={arg} = 2^{k} (and -xi = 2^{kneg}) mod 3^{m}; 3^n/2^k ~ {3**m/2**min(k,kneg):.3g}  [{time.time()-t0:.1f}s]")
    if m == 2:
        probs = np.real(np.fft.fft(phi.conj()) / N)  # invert: P(x) = (1/N) sum_xi phi(xi) e(-xi x)... check
        p2 = np.real(np.fft.ifft(phi.conj()))  # placeholder
        # direct inversion: P(x) = (1/N) sum_xi phi(xi) exp(+2 pi i xi x / N)
        P = np.array([np.real(np.sum(phi*np.exp(2j*np.pi*np.arange(N)*x/N)))/N for x in range(N)])
        print("   P(Syrac mod 9) * 63 =", np.round(P*63, 6))
