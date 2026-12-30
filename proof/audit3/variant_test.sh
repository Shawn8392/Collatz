#!/bin/sh
# robustness test: the result line (M and witness) must not depend on guard width, hash widths or compiler.
B=/home/user/audit3_build; V=$B/variants
run() { "$@" | sed -E 's/ sec=.*//'; }
for N in 200 400 700; do
  a=$(run $B/indepM3 $N); b=$(run $V/gb1 $N)
  [ "$a" = "$b" ] && echo "N=$N gb1 (all windows recomputed exactly) identical" || { echo "N=$N gb1 DIFFERS"; echo "$a" | cut -c1-90; echo "$b" | cut -c1-90; }
done
for N in 1000 1500 2000; do
  a=$(run $B/indepM3 $N)
  for v in $V/gb3 $V/k8 $V/k32 $B/indepM3_clang; do
    b=$(run $v $N)
    [ "$a" = "$b" ] && echo "N=$N $(basename $v) identical" || { echo "N=$N $(basename $v) DIFFERS"; echo "$a" | cut -c1-90; echo "$b" | cut -c1-90; }
  done
done
