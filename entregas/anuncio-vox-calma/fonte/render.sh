#!/bin/bash
# bash render.sh PASTA_TEMP SAIDA.mp4 (pip: skia-python numpy pillow scipy)
set -e; cd "$(dirname "$0")"; T=$1; mkdir -p $T; [ -s $T/mix.wav ] || python3 som.py $T/mix.wav; pids=
python3 trilha.py $T/mix.wav $T/mixt.wav
i=0; for r in "0 165" "165 380" "380 600" "600 900"; do python3 video.py $T/p$i.mp4 $r 2>$T/e$i & pids="$pids $!"; i=$((i+1)); done
for p in $pids; do wait $p; done; for i in 0 1 2 3; do echo "file '$T/p$i.mp4'"; done > $T/l.txt
ffmpeg -y -v error -f concat -safe 0 -i $T/l.txt -i $T/mixt.wav -c:v copy -c:a aac -b:a 256k -t 30 -movflags +faststart "$2"
