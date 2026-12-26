# Som sintetizado: python3 som.py saida.wav
import sys,wave,numpy as np
SR=48000; N=SR*20; t=np.arange(N)/SR; rng=np.random.default_rng(3); x=np.zeros((N,2))
def poe(s,t0,g):
    i=int(t0*SR); m=min(len(s),N-i); x[i:i+m]+=g*(s[:m] if s.ndim==2 else s[:m,None])
for k,t0 in enumerate([1.5,3,4.5,6,8]):
    u=np.arange(int(.6*SR))/SR; f=46+75*np.exp(-u/.035); ph=2*np.pi*np.cumsum(f)/SR
    s=np.sin(ph)*np.exp(-u/.13)+.35*np.sin(2*ph)*np.exp(-u/.08)+.2*np.sin(3*ph)*np.exp(-u/.05)
    r=np.convolve(rng.standard_normal(len(u)),np.ones(90)/90,'same'); s+=2.2*r*np.exp(-u/.03)
    s=np.tanh(1.5*s)*np.minimum(1,u/.002)*np.minimum(1,(.6-u)/.1); poe(s,t0,.62+.07*k)
def tom(fs):
    return np.stack([sum(a*np.sin(2*np.pi*f*(1+d*j)*t+j+i) for i,(f,a) in enumerate(fs) for j in (0,1)) for d in (.0021,-.0017)],1)/2
e=np.where(t<11,.02+.30*(t/11)**2.2,0)*np.minimum(1,np.clip(11-t,0,1)/.012)
x+=tom([(55,1),(82.4,.5),(110,.5),(165,.28),(220,.14)])*e[:,None]
e=np.clip((t-11.5)/.9,0,1)**2*np.clip((16.8-t)/4.6,0,1)**1.6*.11          # recuo: tom baixo que se apaga
x+=tom([(73.4,1),(146.8,.5),(220,.35)])*e[:,None]
u=np.arange(int(3*SR))/SR; f0=293.66; s=np.zeros((len(u),2))                 # nota de piano, ré
for h in range(1,11):
    f=f0*h*np.sqrt(1+.0004*h*h)
    for d,p in ((-.0004,.4),(.0003,.6)):
        w=np.sin(2*np.pi*f*(1+d)*u+h)*(.6*np.exp(-u*(1.6+.9*h))+.4*np.exp(-u*(.55+.35*h)))/h**1.75
        s+=w[:,None]*np.array([1-p,p])
s*=np.minimum(1,u/.004)[:,None]*np.minimum(1,(3-u)/.5)[:,None]
seco=s.copy()
for a,g in ((.031,.2),(.053,.16),(.089,.12),(.137,.08)): k=int(a*SR); s[k:]+=g*seco[:-k,::-1]
poe(s,17.0,.55)
x/=abs(x).max()/.8; w=wave.open(sys.argv[1],'wb'); w.setparams((2,2,SR,N,'NONE','')); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
