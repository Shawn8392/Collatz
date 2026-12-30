#!/bin/bash
# survival tables at depths >= m for {101,100}, 3x+1, several m; plus random languages and the planted control at m = 72
for mm in 48 54 60 66; do ./surv b 1 $mm 250 1000 12 0 1 > sw/b1_m$mm.txt & done; wait
for mm in 72 78; do ./surv b 1 $mm 250 1000 12 0 1 > sw/b1_m$mm.txt & done
./surv p 1 72 250 1000 12 0 1 > ctl/p_c1_m72.txt & ./surv e 1 72 250 1000 12 0 1 > ctl/e_c1_m72.txt & wait
for sd in 1 2 3 4 5 6 7 8; do ./surv r 1 72 250 1000 12 0 1 $sd 0 > ctl/r${sd}_c1_m72.txt & if (( sd % 4 == 0 )); then wait; fi; done; wait
