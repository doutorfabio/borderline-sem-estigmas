#!/bin/bash
# bash render.sh PASTA_TEMPORARIA SAIDA.mp4   (pip: skia-python uharfbuzz numpy)
set -e; cd "$(dirname "$0")"; T=$1; mkdir -p $T; pids=
python3 som.py $T/a.wav & pids="$pids $!"
for i in 0 1 2 3; do python3 video.py $T/p$i.mp4 $((i*150)) $((i*150+150)) 2>/dev/null & pids="$pids $!"; done
for p in $pids; do wait $p; done
for i in 0 1 2 3; do echo "file '$T/p$i.mp4'"; done > $T/l.txt
G=$(ffmpeg -hide_banner -i $T/a.wav -af ebur128 -f null - 2>&1 | awk '/I:/{v=$2} END{print -14-v}')
ffmpeg -y -v error -f concat -safe 0 -i $T/l.txt -i $T/a.wav -af "volume=${G}dB,alimiter=limit=0.8:level=false:attack=2:release=60" -c:v copy -c:a aac -b:a 256k -ar 48000 -t 20 -movflags +faststart "$2"
