#!/bin/bash
# runpart.sh N PART NPART: one part of the split mr3_fast run; output /home/user/m127/m3p_<N>_<PART>of<NPART>.txt
n=$1; p=$2; np=$3; out=/home/user/m127/m3p_${n}_${p}of${np}.txt
t0=$(date +%s); echo "start $(date -u +%H:%M:%S)" > $out.time
NPART=$np PART=$p /home/user/m127/part_build/mr3_fast_part $n > $out.tmp 2> $out.err; rc=$?
mv $out.tmp $out; echo "end $(date -u +%H:%M:%S) rc $rc seconds $(( $(date +%s) - t0 ))" >> $out.time
