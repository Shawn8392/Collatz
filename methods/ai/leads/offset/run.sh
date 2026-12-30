#!/bin/bash
# run.sh lang c m D tmax nsplit outfile [PA PB] : runs surv in nsplit processes (4 at a time) and concatenates outputs
lang=$1; c=$2; m=$3; D=$4; tmax=$5; ns=$6; out=$7; pa=${8:-}; pb=${9:-}
sd=12
for ((i=0;i<ns;i++)); do ./surv $lang $c $m $D $tmax $sd $i $ns $pa $pb > ${out}.part$i &
  if (( (i+1) % 4 == 0 )); then wait; fi; done; wait
cat ${out}.part* > $out; rm -f ${out}.part*
