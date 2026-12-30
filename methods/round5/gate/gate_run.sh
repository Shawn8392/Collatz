#!/bin/bash
# gate_run.sh (agent gate): run gate_mitm + gate_verify.py for a range of J (A_3 unless constants are given).
# usage: gate_run.sh Jfrom Jto [c0 c1 tag]   (outputs in /tmp/gate/out/<tag>_J.txt and .json)
J0=$1; J9=$2; C0=${3:-13113800}; C1=${4:-13155705}; TAG=${5:-A3}
mkdir -p /tmp/gate/out
CHK=""; if [ "$TAG" = "A3" ]; then CHK=tm; fi
for J in $(seq $J0 $J9); do
  J2=$((J / 2)); if [ $J2 -gt 27 ]; then J2=27; fi
  J1=$((J - J2))
  s=$(date +%s)
  /tmp/gate/gate_mitm 8 $C0 $C1 $J $J1 256 2 > /tmp/gate/out/${TAG}_$J.txt
  e=$(date +%s)
  python3 /mnt/project-files/collatz/methods/round5/gate/gate_verify.py /tmp/gate/out/${TAG}_$J.txt $CHK > /tmp/gate/out/${TAG}_$J.json
  echo "J=$J J1=$J1 J2=$J2 wall=$((e - s))s $(python3 -c "import json;d=json.load(open('/tmp/gate/out/${TAG}_$J.json'));print('log2m=%.2f Z=%.3f tot=%d viol=%d word=%s'%(d['log2_m_J'],d['Z_J'],d['record_total_blocks'],d['order_violations'],d['record_word']))")"
done
