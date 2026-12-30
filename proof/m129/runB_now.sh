#!/bin/bash
# engine B on the m = 129 points now (the record run is done)
cd /home/user/m129
for N in "$@"; do
  [ -s runs/B_$N.txt ] && continue
  { date -u +"start %FT%TZ"; } > runs/B_$N.time
  /home/user/m128/val/fastM3_B -j ${THREADS:-4} -E 20 -s 2000 $N > runs/B_$N.tmp 2>> runs/B_$N.time
  { echo "rc $?"; date -u +"end %FT%TZ"; } >> runs/B_$N.time
  mv runs/B_$N.tmp runs/B_$N.txt
  cp runs/B_$N.txt runs/B_$N.time /mnt/project-files/collatz/runs/m129/
done
echo "B done: $*" >> runs/prod.done
