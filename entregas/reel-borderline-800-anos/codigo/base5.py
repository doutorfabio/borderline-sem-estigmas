import subprocess
W='work/'
SRC={'A':W+'A_higgs.mp4','B':W+'B_copy.mp4','C':W+'C_cena.mp4','D':W+'D_senhora.mp4'}
ORD=['A','B','C','D']
# (src, start_frame, end_frame, zoom, cx, cy)  grade de 24 qps
V=[('A',0,31,1.0,0,0),('A',31,77,1.06,374,250),('A',77,109,1.12,374,250),('A',109,143,1.0,0,0),
   ('B',187,229,1.0,0,0),('A',216,282,1.0,0,0),('B',317,376,1.0,0,0),
   ('D',4,240,1.0,0,0),
   ('A',361,437,1.0,0,0),
   ('C',228,360,1.0,0,0),
   ('A',497,570,1.0,0,0),('B',571,617,1.0,0,0),('B',617,687,1.06,340,400),('B',687,720,1.12,340,400)]
AU=[('A',0,5.4583),('B',7.2917,9.5417),('A',9.0,11.75),('B',13.2083,15.6667),('D',4/24,10.0),
    ('A',15.0417,18.2083),('C',9.5,15.0),('A',20.7083,23.75),('B',23.7917,30.0)]
NF=sum(b-a for _,a,b,_,_,_ in V); TAIL=9/24; TOT=NF/24+TAIL
f=[]; cnt={k:sum(1 for v in V if v[0]==k) for k in ORD}
for i,k in enumerate(ORD):
    f.append(f"[{i}:v]fps=24,split={cnt[k]}"+''.join(f"[{k.lower()}{j}]" for j in range(cnt[k])))
idx={k:0 for k in ORD}; outs=[]
for n,(s,a,b,z,cx,cy) in enumerate(V):
    lab=f"{s.lower()}{idx[s]}"; idx[s]+=1
    ch=f"[{lab}]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS"
    if z!=1.0:
        w=720/z; h=1280/z; x0=cx*(1-1/z); y0=cy*(1-1/z)
        ch+=f",crop={w:.2f}:{h:.2f}:{x0:.2f}:{y0:.2f}"
    ch+=f",scale=1080:1920:flags=lanczos,setsar=1,unsharp=5:5:0.55:5:5:0.0,format=yuv420p[v{n}]"
    f.append(ch); outs.append(f"[v{n}]")
f.append(''.join(outs)+f"concat=n={len(V)}:v=1:a=0,tpad=stop_mode=clone:stop_duration={TAIL},fade=t=out:st={TOT-0.12:.4f}:d=0.12[vout]")
cmd=['ffmpeg','-v','error','-y']
for k in ORD: cmd+=['-i',SRC[k]]
cmd+=['-filter_complex',';'.join(f),'-map','[vout]','-an','-r','24','-c:v','libx264','-preset','medium','-crf','14','-pix_fmt','yuv420p',W+'base5.mov']
subprocess.run(cmd,check=True); print('quadros',NF,'total s',round(TOT,4))
