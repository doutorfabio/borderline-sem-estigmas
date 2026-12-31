from comp import *
g=GR['a1'][0]; CR=np.float32([212,224,232])
def flip(O,N,p,R=120,ang=11.):
    """virada de pagina: O sai para a esquerda, N aparece. p de 0 a 1"""
    if p>.9: return N
    a=np.radians(ang);nx,ny=np.cos(a),np.sin(a)
    X,Y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
    u=X*nx+Y*ny; umax=W*nx+H*ny; umin=-(R*1.2)
    c=umax+(umin-umax)*p   # borda direita do rolo
    s0=c-R; out=N.astype(np.float32).copy()
    sh=np.exp(-np.clip(u-c,0,None)/38.)*.42*(u>=c); out*=(1-sh)[...,None]
    fl=u<s0; out[fl]=O[fl]
    cyl=(u>=s0)&(u<c); th=np.arcsin(np.clip((u-s0)/R,0,1))
    def samp(s): 
        px=X+(s-u)*nx;py=Y+(s-u)*ny;return px,py,(px>=0)&(px<=W-1)&(py>=0)&(py<=H-1)
    px,py,ok=samp(s0+R*th);k=cyl&ok
    f=cv2.remap(O,px.astype(np.float32),py.astype(np.float32),cv2.INTER_LINEAR);out[k]=(f*(1-.35*(np.clip((u-s0)/R,0,1)**2)[...,None]))[k]
    s=np.where(cyl,s0+R*(np.pi-th),s0+np.pi*R+(s0-u));px,py,ok=samp(s);k=(u<c)&ok
    # sombra da aba sobre a pagina antiga
    m=cv2.GaussianBlur(k.astype(np.float32),(0,0),16);out*=np.where(k,1,1-.35*m*(u<c))[...,None]
    t=np.clip((u-s0)/R,0,1);sd=1-.30*t**2.2-.05*np.clip((s0-u)/420,0,1)+.035*np.sin(np.clip((s0-u)/170,0,3))*(u<s0)
    gx=np.clip(px,0,W-1).astype(np.float32);gy=np.clip(py,0,H-1).astype(np.float32)
    b=(CR+cv2.remap(g,gx,gy,cv2.INTER_LINEAR)*1.1)*sd[...,None]
    kk=cv2.GaussianBlur(k.astype(np.float32),(0,0),.8)[...,None];kk=np.where((u<c)[...,None],kk,0)
    return np.clip(out*(1-kk)+b*kk,0,255).astype(np.uint8)
