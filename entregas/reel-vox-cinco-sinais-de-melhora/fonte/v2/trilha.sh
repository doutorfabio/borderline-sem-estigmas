# trilha contínua, sem emenda; abre espaço na faixa da fala e abaixa devagar quando há voz
INI=${1:-0.8}; VOL=${2:--12}
ffmpeg -v error -y -ss $INI -t 45 -i mus.m4a -af "aresample=48000,highpass=f=60,equalizer=f=2200:t=q:w=0.8:g=-5,acompressor=threshold=0.1:ratio=2.5:attack=40:release=500,volume=${VOL}dB,afade=t=in:d=0.4,afade=t=out:st=44.3:d=0.7" -ac 2 m0.wav
ffmpeg -v error -y -i m0.wav -i som.wav -filter_complex "[0][1]sidechaincompress=threshold=0.03:ratio=2:attack=60:release=900:knee=6[m]" -map "[m]" m1.wav
ffmpeg -v error -y -i som.wav -i m1.wav -filter_complex "amix=2:normalize=0:duration=first,alimiter=limit=0.84:attack=3:release=60:level=false" -ar 48000 som-trilha.wav
for f in m1 som som-trilha; do echo $f $(ffmpeg -i $f.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "^ +(I|Peak):" | tr -d '\n'); done
