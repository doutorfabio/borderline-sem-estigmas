printf "file p0.mp4\nfile p1.mp4\nfile p2.mp4\nfile p3.mp4\n" > l.txt
ffmpeg -v error -y -f concat -safe 0 -i l.txt -i som.wav -c:v libx264 -preset fast -crf 19 -maxrate 4800k -bufsize 9600k -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart -shortest final.mp4
