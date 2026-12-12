#!/bin/bash
# 8 段并行下载 WPP2024 简略生命表（1950-2023，144 MB）
set -e
cd "$(dirname "$0")"
URL="https://population.un.org/wpp/assets/Excel%20Files/1_Indicator%20(Standard)/CSV_FILES/WPP2024_Life_Table_Abridged_Medium_1950-2023.csv.gz"
TOTAL=144479958
N=8
CHUNK=$(( (TOTAL + N - 1) / N ))
pids=()
for i in $(seq 0 $((N-1))); do
  START=$((i * CHUNK))
  END=$(( (i+1) * CHUNK - 1 ))
  if [ $END -ge $TOTAL ]; then END=$((TOTAL-1)); fi
  if [ $START -gt $END ]; then break; fi
  curl -s -C - --retry 20 --retry-delay 5 --retry-all-errors \
    -r ${START}-${END} -o "wpp_part_$i" "$URL" &
  pids+=($!)
done
for p in "${pids[@]}"; do wait "$p"; done
SUM=$(stat -c %s wpp_part_* | awk '{s+=$1} END {print s}')
echo "sum=$SUM expect=$TOTAL"
if [ "$SUM" != "$TOTAL" ]; then echo "SIZE_MISMATCH"; exit 1; fi
cat wpp_part_* > lifetable.csv.gz
rm -f wpp_part_*
echo "MERGED_OK"
# MD5 校验（服务器给的 Content-MD5: q5skXQKAm6SuoiBSJurT5A==）
python -c "
import hashlib, base64
h = hashlib.md5(open('lifetable.csv.gz','rb').read()).digest()
got = base64.b64encode(h).decode()
print('md5:', got, 'expect: q5skXQKAm6SuoiBSJurT5A==', 'MATCH' if got=='q5skXQKAm6SuoiBSJurT5A==' else 'MISMATCH')
"
