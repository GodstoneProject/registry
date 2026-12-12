#!/bin/bash
# 8 段并行下载 PAXRAW_D.zip（服务器已确认支持 Range: 206）
set -e
cd "$(dirname "$0")"
URL="https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2005/DataFiles/PAXRAW_D.zip"
TOTAL=470990068
N=8
CHUNK=$(( (TOTAL + N - 1) / N ))
echo "total=$TOTAL chunk=$CHUNK"
pids=()
for i in $(seq 0 $((N-1))); do
  START=$((i * CHUNK))
  END=$(( (i+1) * CHUNK - 1 ))
  if [ $END -ge $TOTAL ]; then END=$((TOTAL-1)); fi
  if [ $START -gt $END ]; then break; fi
  curl -s -C - --retry 20 --retry-delay 5 --retry-all-errors \
    -r ${START}-${END} -o "part_$i" "$URL" &
  pids+=($!)
done
for p in "${pids[@]}"; do wait "$p"; done
echo "all parts done, sizes:"
ls -la part_*
# 校验总字节数
SUM=$(stat -c %s part_* | awk '{s+=$1} END {print s}')
echo "sum=$SUM expect=$TOTAL"
if [ "$SUM" != "$TOTAL" ]; then echo "SIZE_MISMATCH"; exit 1; fi
cat part_* > PAXRAW_D.zip
rm -f part_*
echo "MERGED_OK"
ls -la PAXRAW_D.zip
