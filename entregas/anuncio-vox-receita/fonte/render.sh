for a in 0 1 2 3; do python3 film.py p$a.mp4 $((a*154)) $((a*154+154)) & done; wait
printf "file p%d.mp4\n" 0 1 2 3 > l.txt; ffmpeg -v error -y -f concat -safe 0 -i l.txt -c copy mudo.mp4
