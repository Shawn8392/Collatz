#!/bin/bash
# Bump the Lean draft from "m <= 126 / at least 127" to "m <= 127 / at least 128" (run after the m = 127 PASS).
set -e
cd /home/user/leanwork/collatz
sed -i -e 's/127 ≤ c.numMinima/128 ≤ c.numMinima/' \
       -e 's/at most 126 local minima/at most 127 local minima/' \
       -e 's/for each `m ≤ 126`/for each `m ≤ 127`/' \
       -e 's/has at least 127 local minima/has at least 128 local minima/' \
       -e 's/`m`-cycle with `m ≤ 126`/`m`-cycle with `m ≤ 127`/' \
       -e 's/¬ c.numMinima ≤ 126/¬ c.numMinima ≤ 127/' Collatz/Main.lean
sed -i -e 's/for `m ≤ 126`, `K + L/for `m ≤ 127`, `K + L/' \
       -e 's/(hm : c.numMinima ≤ 126)/(hm : c.numMinima ≤ 127)/g' \
       -e 's|< 126 / 2^71 < 1|< 127 / 2^71 < 1|' \
       -e 's/`K < 10^31` for `m ≤ 126`/`K < 10^31` for `m ≤ 127`/' Collatz/Cycle.lean
sed -i -e '1s/at most 126/at most 127/' \
       -e 's/"Proof: at least 127 minima"/"Proof: at least 128 minima"/' \
       -e 's/`main : 127 ≤ c.numMinima`/`main : 128 ≤ c.numMinima`/' \
       -e 's/`Q = 10^31` for `m = 123` to `126`/`Q = 10^31` for `m = 123` to `127`/' \
       -e 's/^   `m ≤ 126`\.$/   `m ≤ 127`./' \
       -e 's/`M3` up to `N = 8,570`/`M3` up to `N = 13,589`/' \
       -e 's/`proof\/audit3\/indepM3.c`, up to about 1.5 hours per point)/`proof\/audit3\/indepM3.c`; at N = 13,589 about 6 and 3 hours of CPU)/' README.md
grep -n "12[4-8]" Collatz/Main.lean Collatz/Cycle.lean README.md | cut -c1-150
