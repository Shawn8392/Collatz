#!/bin/bash
# Bump the Lean draft from "m <= 124 / at least 125" to "m <= 126 / at least 127" (run after the m = 126 PASS).
set -e
cd /home/user/leanwork/collatz
sed -i -e 's/at most 124 local minima/at most 126 local minima/' \
       -e 's/for each `m ≤ 124`/for each `m ≤ 126`/' \
       -e 's/has at least 125 local minima/has at least 127 local minima/' \
       -e 's/125 ≤ c.numMinima/127 ≤ c.numMinima/' \
       -e 's/`m`-cycle with `m ≤ 124`/`m`-cycle with `m ≤ 126`/' \
       -e 's/¬ c.numMinima ≤ 124/¬ c.numMinima ≤ 126/' Collatz/Main.lean
sed -i -e 's/for `m ≤ 124`, `K + L/for `m ≤ 126`, `K + L/' \
       -e 's/(hm : c.numMinima ≤ 124)/(hm : c.numMinima ≤ 126)/g' \
       -e 's|< 124 / 2^71 < 1|< 126 / 2^71 < 1|' \
       -e 's/`K < 10^31` for `m ≤ 124`/`K < 10^31` for `m ≤ 126`/' Collatz/Cycle.lean
sed -i -e '1s/at most 124/at most 126/' \
       -e 's/"Proof: at least 125 minima"/"Proof: at least 127 minima"/' \
       -e 's/`main : 125 ≤ c.numMinima`/`main : 127 ≤ c.numMinima`/' \
       -e 's/`Q = 10^31` for `m = 123, 124`/`Q = 10^31` for `m = 123` to `126`/' \
       -e 's/^   `m ≤ 124`\.$/   `m ≤ 126`./' \
       -e 's/`M` up to `N = 7,795,643`/`M` up to `N = 8,354,550`/' \
       -e 's/takes about 5 minutes per point there on 2 threads, the independent/takes about 6 minutes per point there on 2 threads, the independent/' \
       -e 's/`proof\/audit\/indepM.c` about 75 minutes) and `M3` up to `N = 3,490`/`proof\/audit\/indepM.c` about 95 minutes) and `M3` up to `N = 8,570`/' \
       -e 's/`proof\/audit3\/indepM3.c`, a few minutes per point)/`proof\/audit3\/indepM3.c`, up to about 1.5 hours per point)/' README.md
grep -n "124\|125\|126\|127" Collatz/Main.lean Collatz/Cycle.lean README.md | grep -v "Table" | cut -c1-160
