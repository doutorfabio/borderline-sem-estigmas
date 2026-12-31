import sys,subprocess
from flip import *
cv2.setNumThreads(1)
k,N=int(sys.argv[1]),int(sys.argv[2]);import os;os.makedirs('out',exist_ok=True)
sc=list(SC.items());cache={}
def frame(n):
    for c,v in sc:
        if v[0]<=n<=v[1]: return compose(c,n)
    for (c,v),(d,w) in zip(sc,sc[1:]):
        if v[1]<n<w[0]:
            if c not in cache: cache.clear();cache[c]=(compose(c,v[1]),compose(d,w[0]))
            p=(n-v[1])/(w[0]-v[1]);return flip(*cache[c],p**.9)
sel=[n for n in range(1,722) if n%N==k] if len(sys.argv)<4 else [int(x) for x in sys.argv[3].split(',')]
if N==4 and len(sys.argv)<4: # blocos contiguos: melhor para a memoria de deslocamento
    q=np.array_split(np.arange(1,722),4)[k];sel=[int(x) for x in q]
for n in sel: cv2.imwrite(f'out/{n:04d}.png',frame(n),[cv2.IMWRITE_PNG_COMPRESSION,1])
