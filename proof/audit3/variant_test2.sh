#!/bin/sh
# the MAIN hash path at large N: without the pre-pass the main search must find the maximum itself (same M)
B=/home/user/audit3_build; V=$B/variants
for N in 1000 1500 2000 2196 3172; do
  a=$($B/indepM3 $N); b=$($V/nopre $N)
  ma=$(echo "$a" | sed -E 's/.* M=([0-9]+) .*/\1/'); mb=$(echo "$b" | sed -E 's/.* M=([0-9]+) .*/\1/')
  ca=$(echo "$b" | sed -E 's/.* cand=([0-9]+) .*/\1/'); t0=$(echo "$b" | sed -E 's/.* T0=([0-9]+) .*/\1/')
  [ "$ma" = "$mb" ] && echo "N=$N nopre: M=$mb identical (main-path candidates simulated: $ca; T after P0 = $t0)" || echo "N=$N nopre DIFFERS: $ma vs $mb"
done
