# python3 chave.py clipe.mp4 saida.npy : 24->30 fps, 1,5x, tira o fundo magenta e o reflexo dele na borda
import sys,subprocess,numpy as np
from scipy.ndimage import minimum_filter
w,h=map(int,subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height','-of','csv=p=0:s=x',sys.argv[1]],text=True).strip().split('x')); w,h=w*3//2,h*3//2
r=subprocess.run(['ffmpeg','-loglevel','error','-i',sys.argv[1],'-vf',f'minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,scale={w}:{h}:flags=lanczos:in_color_matrix=bt709,unsharp=5:5:0.45:5:5:0,format=rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE,check=True).stdout
v=np.frombuffer(r,np.uint8).reshape(-1,h,w,3); n=len(v)
K=np.median(v[0,:30].reshape(-1,3),0).astype(np.float32); kk=min(K[0],K[2])-K[1]; res=[]
bb=[h,0,w,0]
for f in v:
    a=f.astype(np.float32); d=np.minimum(a[...,0],a[...,2])-a[...,1]
    m=1-np.clip((d-.10*kk)/(.72*kk),0,1); m=np.clip((m-.12)/.80,0,1)
    c=(a-(1-m[...,None])*K)/np.maximum(m[...,None],.3); c=np.clip(c,0,255)
    lim=c[...,1]+.22*np.maximum(0,c[...,0]-c[...,1])+6; c[...,2]=np.where((c[...,2]>lim)&(c[...,0]>c[...,1]),lim,c[...,2])     # azul do reflexo
    b=(minimum_filter(m,size=17)<.9)&(c[...,0]>c[...,1]); c[...,2]=np.where(b,np.minimum(c[...,2],c[...,1]*1.0+3),c[...,2])     # faixa da borda: sem roxo
    o=np.dstack([c,m*255]).round().astype(np.uint8); o[m<.01]=0; res.append(o)
    ys=np.where((m>.05).any(1))[0]; xs=np.where((m>.05).any(0))[0]; bb=[min(bb[0],ys[0]),max(bb[1],ys[-1]),min(bb[2],xs[0]),max(bb[3],xs[-1])]
y0,y1,x0,x1=max(0,bb[0]-4),min(h,bb[1]+5),max(0,bb[2]-4),min(w,bb[3]+5)
np.save(sys.argv[2],np.stack([o[y0:y1,x0:x1] for o in res])); print(sys.argv[1].split('/')[-1],n,(y1-y0,x1-x0),K)
