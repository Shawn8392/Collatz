#!/bin/bash
# one rerun job on the m = 128 tables: "part m p n" (verify_part.py) or "plain mmax" (the driver for m = 1..mmax)
cd /mnt/project-files/collatz
T="--extratable=two_rise_extra_m125.json --m3table=two_rise3_table_m128.json"
if [ "$1" = part ]; then
  python3 -I proof/m128/verify_part.py $2 $3 $4 $T > runs/m128/final128_m$2_$3of$4.log 2>&1
else
  python3 -I proof/verify_cycles3_fast.py $2 1 $T > runs/m128/final128_m1-$2.log 2>&1
fi
echo "$* rc $?" >> runs/m128/done.txt
