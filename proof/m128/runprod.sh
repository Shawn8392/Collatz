#!/bin/bash
# production runs of the m = 128 points: engine A (fastM3) then engine B (fastM3B), 3 threads, totals > N + 20
cd /home/user/m128
for eng in A B; do
  bin=./val/fastM3_$eng
  for N in 13715 13946 21552; do
    [ -s runs/${eng}_$N.txt ] && continue
    { date -u +"start %FT%TZ"; } > runs/${eng}_$N.time
    $bin -j ${THREADS:-4} -E 20 -s 2000 $N > runs/${eng}_$N.tmp 2>> runs/${eng}_$N.time
    { echo "rc $?"; date -u +"end %FT%TZ"; } >> runs/${eng}_$N.time
    mv runs/${eng}_$N.tmp runs/${eng}_$N.txt
    cp runs/${eng}_$N.txt runs/${eng}_$N.time /mnt/project-files/collatz/runs/m128/
  done
done
echo ALLDONE >> runs/prod.done
