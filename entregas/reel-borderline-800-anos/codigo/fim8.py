import subprocess
W='/tmp/claude-0/s/786006584486/scratchpad/work/'; SRC={'A':W+'A_higgs.mp4','E1':W+'E1.mp4','E2':W+'E2.mp4'}; O=['A','E1','E2']
V=[('A',570,616,1.0),('A',616,648,1.05),('E1',102,151,1.10),('E1',151,189,1.15),('E2',176,214,1.0)]; CX,CY=340,400
NF=sum(b-a for _,a,b,_ in V); f=[]; c={k:sum(v[0]==k for v in V) for k in O}; n={k:0 for k in O}; o=''
for i,k in enumerate(O): f.append(f"[{i}:v]fps=24,split={c[k]}"+''.join(f"[{k.lower()}_{j}]" for j in range(c[k])))
for i,(s,a,b,z) in enumerate(V):
    l=f"{s.lower()}_{n[s]}"; n[s]+=1; h=f"[{l}]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS"
    if z!=1: h+=f",crop={720/z:.2f}:{1280/z:.2f}:{CX*(1-1/z):.2f}:{CY*(1-1/z):.2f}"
    f.append(h+f",scale=1080:1920:flags=lanczos,setsar=1,unsharp=5:5:0.55:5:5:0.0,format=yuv420p[v{i}]"); o+=f"[v{i}]"
f.append(o+f"concat=n={len(V)}:v=1:a=0,fade=t=out:st={NF/24-0.12:.4f}:d=0.12[v]")
subprocess.run(['ffmpeg','-v','error','-y']+sum((['-i',SRC[k]] for k in O),[])+['-filter_complex',';'.join(f),'-map','[v]','-an','-r','24','-c:v','libx264','-preset','veryfast','-crf','13','-pix_fmt','yuv420p',W+'fim8.mov'],check=True); print('quadros do fim',NF)
