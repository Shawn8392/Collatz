#!/bin/bash
# GP-only arm (no LLM proposals): same seeds, 16 random mutations per generation, 8 generations.
cd /home/user/evolve
for m in "$@"; do
  for g in 0 1 2 3 4 5 6 7 8; do
    timeout 300 python3 evo_run.py $m $g --arm gp --gp 16 > /dev/null 2>&1
  done
  grep -E "generation|elite" evo/${m}_gp_log.txt | tail -2
done
