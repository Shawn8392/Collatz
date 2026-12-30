#!/bin/sh
# build the independent M_3 engine, the brute force, into /home/user/audit3_build/
set -e
SRC=$(cd "$(dirname "$0")" && pwd)
OUT=/home/user/audit3_build
mkdir -p "$OUT"
gcc -O2 -march=native -Wall -Wextra -o "$OUT/indepM3" "$SRC/indepM3.c"
clang -O2 -Wall -o "$OUT/indepM3_clang" "$SRC/indepM3.c"
gcc -O2 -Wall -o "$OUT/bf3" "$SRC/bf3.c" -lpthread
sha256sum "$SRC/indepM3.c" "$SRC/bf3.c"
# variants for the robustness test (variant_test.sh): all-exact windows, frequent exact paths, other hash widths
V="$OUT/variants"; mkdir -p "$V"
gcc -O2 -DGB=1 -o "$V/gb1" "$SRC/indepM3.c"
gcc -O2 -DGB=3 -o "$V/gb3" "$SRC/indepM3.c"
gcc -O2 -DKEYBITS=8 -DHB=8 -o "$V/k8" "$SRC/indepM3.c"
gcc -O2 -DKEYBITS=32 -DHB=16 -o "$V/k32" "$SRC/indepM3.c"
gcc -O2 -DNO_PREPASS -o "$V/nopre" "$SRC/indepM3.c"
