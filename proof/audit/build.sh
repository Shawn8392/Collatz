#!/bin/sh
# audit: build the brute force (bf) and the independent residue engine (indepM) into /home/user/audit_build/
set -e
SRC=$(cd "$(dirname "$0")" && pwd)
OUT=${1:-/home/user/audit_build}
mkdir -p "$OUT"
gcc -O3 -march=native -Wall -Wextra -o "$OUT/bf" "$SRC/bf.c"
gcc -O2 -march=native -Wall -Wextra -o "$OUT/indepM" "$SRC/indepM.c"
echo "built $OUT/bf and $OUT/indepM"
