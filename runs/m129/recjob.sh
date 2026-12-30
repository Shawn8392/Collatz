#!/bin/bash
# one part of the m = 129 record run: recjob.sh PART NPART
cd /mnt/project-files/collatz
python3 -I /home/user/m129/verify_part.py 129 $1 $2 --extratable=two_rise_extra_m125.json --m3table=two_rise3_table_m129.json > /home/user/m129/rec/rec129_p$1of$2.log 2>&1
echo "part $1 of $2 rc $?" >> /home/user/m129/rec/done.txt
