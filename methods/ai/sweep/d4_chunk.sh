#!/usr/bin/env bash
# d4_chunk.sh (agent "sweep"): one <9-minute chunk of the dimension-4/5 study.
# Matched pair: TOY S={1,7,13} mod 16 (h+ 0.157) and CONTROL S={1,7,9} mod 16 (h+ 0; differs from the toy in one class),
# plus CONTROL S={1,7,11} (h+ 0, also one class away).  Usage: d4_chunk.sh A|B|P|F
W=/home/user/work; SW=/mnt/project-files/collatz/methods/ai/sweep
cd $W
python3 $SW/family.py srs 4 1,7,13 $W/srs/toy_1-7-13.srs
python3 $SW/family.py srs 4 1,7,9  $W/srs/ctl_1-7-9.srs
python3 $SW/family.py srs 4 1,7,11 $W/srs/ctl_1-7-11.srs
case "$1" in
  A) # stage-1 cube-and-conquer, d=4 rw=8: 6 cubes per system (forced strict rule), 2 in parallel per system, 160 s per cube
     python3 $SW/cubes.py $W/srs/toy_1-7-13.srs 4 8 kissat 160 2 --tag toyA > $W/d4/A_toy.txt 2>&1 &
     python3 $SW/cubes.py $W/srs/ctl_1-7-9.srs 4 8 kissat 160 2 --tag ctlA > $W/d4/A_ctl.txt 2>&1 &
     wait ;;
  B) # same at rw=12
     python3 $SW/cubes.py $W/srs/toy_1-7-13.srs 4 12 kissat 160 2 --tag toyB > $W/d4/B_toy.txt 2>&1 &
     python3 $SW/cubes.py $W/srs/ctl_1-7-9.srs 4 12 kissat 160 2 --tag ctlB > $W/d4/B_ctl.txt 2>&1 &
     wait ;;
  P) # persistent YAH -any runs at d=4 rw=8: toy 2 workers, each control 1 worker
     python3 $SW/persist.py 505 toy4:$W/srs/toy_1-7-13.srs:4:8:2 ctl4a:$W/srs/ctl_1-7-9.srs:4:8:1 ctl4b:$W/srs/ctl_1-7-11.srs:4:8:1 >> $W/d4/P.txt 2>&1 ;;
  F) # d=5 rw=8: toy 2 workers, control 2 workers
     python3 $SW/persist.py 505 toy5:$W/srs/toy_1-7-13.srs:5:8:2 ctl5a:$W/srs/ctl_1-7-9.srs:5:8:2 >> $W/d4/F.txt 2>&1 ;;
esac
