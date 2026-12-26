import subprocess
r=[tuple(map(int,l.split())) for l in open('faixas.txt') if l.strip()]; assert len(r)==5
f='';c='';n=0;p=0;S='settb=1/30,setpts=N,format=yuv420p'
partes=[]
for k,(a,b) in enumerate(r): partes+=[(0,p,a),(k+2,0,b-a)]; p=b
partes.append((0,p,1350)); m=[x for x in partes if x[0]==0]
f='[0:v]split=%d'%len(m)+''.join(f'[m{i}]' for i in range(len(m)))+';'; j=0
for i,(e,a,b) in enumerate(partes):
    src=f'[{e}:v]' if e else f'[m{j}]'; j+=e==0
    f+=f'{src}trim=start_frame={a}:end_frame={b},{S}[x{i}];'; c+=f'[x{i}]'
f+=c+f'concat=n={len(partes)}:v=1[v]'
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','l.txt','-i','som-trilha.wav']+sum([['-i',f'n{k}.mp4'] for k in range(5)],[])+['-filter_complex',f,'-map','[v]','-map','1:a','-r','30']+'-c:v libx264 -preset fast -crf 19 -maxrate 4800k -bufsize 9600k -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart -t 45 final.mp4'.split(),check=True)
