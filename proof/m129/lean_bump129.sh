#!/bin/bash
# Bump the Lean draft from "m <= 128 / at least 129" to "m <= 129 / at least 130" (run after the m = 129 PASS).
# m = 128 and 129 both use the ceiling Q = 10^32 (Lemma 5).
set -e
cd /home/user/leanwork/collatz
sed -i -e 's/129 ≤ c.numMinima/130 ≤ c.numMinima/' \
       -e 's/at most 128 local minima/at most 129 local minima/' \
       -e 's/for each `m ≤ 128`/for each `m ≤ 129`/' \
       -e 's/has at least 129 local minima/has at least 130 local minima/' \
       -e 's/`m`-cycle with `m ≤ 128`/`m`-cycle with `m ≤ 129`/' \
       -e 's/¬ c.numMinima ≤ 128/¬ c.numMinima ≤ 129/' Collatz/Main.lean
sed -i -e 's/for `m ≤ 128`, `K + L/for `m ≤ 129`, `K + L/' \
       -e 's/(hm : c.numMinima ≤ 128)/(hm : c.numMinima ≤ 129)/g' \
       -e 's|< 128 / 2^71 < 1|< 129 / 2^71 < 1|' \
       -e 's/Lemma 5(i): `K < 10^32` for `m ≤ 128`, from (L)/Lemma 5(i): `K < 10^32` for `m ≤ 129`, from (L)/' Collatz/Cycle.lean
sed -i -e '1s/at most 128/at most 129/' \
       -e 's/"Proof: at least 129 minima"/"Proof: at least 130 minima"/' \
       -e 's/`main : 129 ≤ c.numMinima`/`main : 130 ≤ c.numMinima`/' \
       -e 's/`Q = 10^32` for `m = 128`,/`Q = 10^32` for `m = 128` and `129`,/' \
       -e 's/evaluate it for `m ≤ 128`\./evaluate it for `m ≤ 129`./' \
       -e 's/`M3` up to `N = 21,552`/`M3` up to `N = 34,172`/' \
       -e 's/The 457 table points of `M3`/The 461 table points of `M3`/' README.md
grep -n "12[89]\|130\|10^32\|10 ^ 32\|34,172\|461" Collatz/Main.lean Collatz/Cycle.lean README.md | cut -c1-170
