import subprocess, sys
W='work/'
A=W+'A_higgs.mp4'; B=W+'B_copy.mp4'
# (src, start_frame, end_frame, zoom, cx, cy)  all on 24 fps grid
V=[('A',0,31,1.0,0,0),('A',31,77,1.06,374,250),('A',77,109,1.12,374,250),('A',109,143,1.0,0,0),
   ('B',187,229,1.0,0,0),('A',216,282,1.0,0,0),('B',317,376,1.0,0,0),
   ('A',361,437,1.0,0,0),('A',497,570,1.0,0,0),('B',571,617,1.0,0,0),
   ('B',617,687,1.06,340,400),('B',687,720,1.12,340,400)]
AU=[('A',0,5.4583),('B',7.2917,9.5417),('A',9.0,11.75),('B',13.2083,15.6667),
    ('A',15.0417,18.2083),('A',20.7083,23.75),('B',23.7917,30.0)]
GA={'A':0.0,'B':-3.5}
f=[]
nA=sum(1 for v in V if v[0]=='A'); nB=len(V)-nA
f.append(f"[0:v]split={nA}"+''.join(f"[a{i}]" for i in range(nA)))
f.append(f"[1:v]fps=24,split={nB}"+''.join(f"[b{i}]" for i in range(nB)))
ia=ib=0; outs=[]
for k,(s,a,b,z,cx,cy) in enumerate(V):
    if s=='A': lab=f"a{ia}"; ia+=1
    else: lab=f"b{ib}"; ib+=1
    ch=f"[{lab}]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS"
    if z!=1.0:
        w=720/z; h=1280/z; x0=cx*(1-1/z); y0=cy*(1-1/z)
        ch+=f",crop={w:.2f}:{h:.2f}:{x0:.2f}:{y0:.2f}"
    ch+=f",scale=1080:1920:flags=lanczos,setsar=1,unsharp=5:5:0.55:5:5:0.0,format=yuv420p[v{k}]"
    f.append(ch); outs.append(f"[v{k}]")
f.append(''.join(outs)+f"concat=n={len(V)}:v=1:a=0,tpad=stop_mode=clone:stop_duration=0.375,fade=t=out:st=25.588:d=0.12[vout]")
ao=[]
for k,(s,a,b) in enumerate(AU):
    idx=0 if s=='A' else 1
    d=b-a
    f.append(f"[{idx}:a]atrim=start={a}:end={b},asetpts=PTS-STARTPTS,aresample=48000,volume={GA[s]}dB,afade=t=in:st=0:d=0.012,afade=t=out:st={d-0.015:.4f}:d=0.015[s{k}]")
    ao.append(f"[s{k}]")
f.append(''.join(ao)+f"concat=n={len(AU)}:v=0:a=1,apad=pad_dur=0.375[aout]")
cmd=['ffmpeg','-v','error','-y','-i',A,'-i',B,'-filter_complex',';'.join(f),'-map','[vout]','-map','[aout]',
     '-r','24','-c:v','libx264','-preset','medium','-crf','14','-pix_fmt','yuv420p','-c:a','pcm_s16le',W+'base3.mov']
subprocess.run(cmd,check=True)
