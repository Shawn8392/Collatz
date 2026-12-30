#!/bin/bash
# all 28 pairs of 3-bit blocks (3x+1), random languages, 3x+c for {101,100}, window languages, planted control; m = 72
jobs=()
for A in 0 1 2 3 4 5 6 7; do for B in 0 1 2 3 4 5 6 7; do if (( A < B )); then jobs+=("P 1 $A $B ctl/P${A}${B}_c1_m72.txt"); fi; done; done
for sd in 1 2 3 4 5 6 7 8; do jobs+=("r 1 $sd 0 ctl/r${sd}_c1_m72.txt"); done
for c in 1 5 7 11 13 17 19 23 25 29 31 35 37; do jobs+=("b $c 0 0 ctl/b_c${c}_m72.txt"); done
jobs+=("c 1 0 0 ctl/c_c1_m72.txt" "a 1 0 0 ctl/a_c1_m72.txt" "y 1 0 0 ctl/y_c1_m72.txt" "p 1 0 0 ctl/p_c1_m72.txt" "e 1 0 0 ctl/e_c1_m72.txt")
i=0
for j in "${jobs[@]}"; do set -- $j
  ./surv $1 $2 72 250 1000 12 0 1 $3 $4 > $5 &
  i=$((i+1)); if (( i % 4 == 0 )); then wait; fi
done; wait
