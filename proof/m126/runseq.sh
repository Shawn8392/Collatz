#!/bin/bash
# runseq.sh TAG CMD... : runs each "BIN N" pair in sequence; output of each to /home/user/m126/<bin>_<N>.txt
for spec in "$@"; do
  bin=${spec%%:*}; n=${spec##*:}
  case $bin in m3) B=/tmp/m3t_bin/mr3_fast;; i3) B=/home/user/audit3_build/indepM3;; esac
  out=/home/user/m126/${bin}_${n}.txt
  t0=$(date +%s); echo "start $(date -u +%H:%M:%S)" > $out.time
  $B $n > $out.tmp 2> /home/user/m126/${bin}_${n}.err; rc=$?
  mv $out.tmp $out; echo "end $(date -u +%H:%M:%S) rc $rc seconds $(( $(date +%s) - t0 ))" >> $out.time
done
