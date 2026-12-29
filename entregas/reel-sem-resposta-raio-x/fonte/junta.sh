v=$1; n=$2
I=$(ffmpeg -nostdin -i s$v.wav -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | tail -12); g(){ echo "$I" | grep "\"$1\"" | grep -oE '[-0-9.]+' | tail -1; }
ffmpeg -v error -y -framerate 30 -i f$v/%04d.jpg -i s$v.wav -frames:v $n -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):linear=true,alimiter=limit=0.8:level=false,aresample=48000" -c:v libx264 -crf 23 -preset fast -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart v$v.mp4
ffprobe -v error -show_entries format=duration,size -of csv=p=0 v$v.mp4
ffmpeg -nostdin -i v$v.mp4 -af ebur128=peak=true -vf blackdetect=d=0.03:pic_th=0.98 -f null - 2>&1 | grep -E "^    (I|Peak):|black_start"
