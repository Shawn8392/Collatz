#!/bin/bash
# Bump the Lean draft from "m <= 127 / at least 128" to "m <= 128 / at least 129" (run after the m = 128 PASS).
# m = 128 needs the ceiling Q = 10^32 (Lemma 5); m <= 127 keeps 10^31.
set -e
cd /home/user/leanwork/collatz
sed -i -e 's/128 ≤ c.numMinima/129 ≤ c.numMinima/' \
       -e 's/at most 127 local minima/at most 128 local minima/' \
       -e 's/for each `m ≤ 127`/for each `m ≤ 128`/' \
       -e 's/has at least 128 local minima/has at least 129 local minima/' \
       -e 's/`m`-cycle with `m ≤ 127`/`m`-cycle with `m ≤ 128`/' \
       -e 's/¬ c.numMinima ≤ 127/¬ c.numMinima ≤ 128/' Collatz/Main.lean
sed -i -e 's/for `m ≤ 127`, `K + L/for `m ≤ 128`, `K + L/' \
       -e 's/(hm : c.numMinima ≤ 127)/(hm : c.numMinima ≤ 128)/g' \
       -e 's|< 127 / 2^71 < 1|< 128 / 2^71 < 1|' \
       -e 's/Lemma 5(i): `K < 10^31` for `m ≤ 127`, from (L) (the notes also give `K < 10^30` for `m ≤ 122`)/Lemma 5(i): `K < 10^32` for `m ≤ 128`, from (L) (the notes give `K < 10^30` for `m ≤ 122` and `K < 10^31` for `m ≤ 127`)/' \
       -e 's/    c.K < 10 ^ 31 := by/    c.K < 10 ^ 32 := by/' \
       -e 's/fails for `K ≥ 10^31`, see the notes/fails for `K ≥ 10^32`, see the notes/' Collatz/Cycle.lean
sed -i -e '1s/at most 127/at most 128/' \
       -e 's/"Proof: at least 128 minima"/"Proof: at least 129 minima"/' \
       -e 's/`main : 128 ≤ c.numMinima`/`main : 129 ≤ c.numMinima`/' \
       -e 's/`Q = 10^31` for `m = 123` to `127`/`Q = 10^31` for `m = 123` to `127` and `Q = 10^32` for `m = 128`/' \
       -e 's/^   `m ≤ 127`\.$/   `m ≤ 128`./' \
       -e 's/`M3` up to `N = 13,589`/`M3` up to `N = 21,552`/' README.md
grep -n "12[4-9]\|10^3[12]\|10 ^ 3" Collatz/Main.lean Collatz/Cycle.lean README.md | cut -c1-170
