#!/bin/bash
# m = 129 points with engine A (fastM3), 4 threads, totals > N + 20; args: the N values in order
cd /home/user/m129
for N in "$@"; do
  [ -s runs/A_$N.txt ] && continue
  { date -u +"start %FT%TZ"; } > runs/A_$N.time
  /home/user/m128/val/fastM3_A -j ${THREADS:-4} -E 20 -s 2000 $N > runs/A_$N.tmp 2>> runs/A_$N.time
  { echo "rc $?"; date -u +"end %FT%TZ"; } >> runs/A_$N.time
  mv runs/A_$N.tmp runs/A_$N.txt
  cp runs/A_$N.txt runs/A_$N.time /mnt/project-files/collatz/runs/m129/
done
echo "A done: $*" >> runs/prod.done
