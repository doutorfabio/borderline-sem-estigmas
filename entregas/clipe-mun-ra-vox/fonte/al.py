import torch,json,re,unicodedata,numpy as np,soundfile as sf,sys
from transformers import Wav2Vec2ForCTC,Wav2Vec2Processor
mid='jonatasgrosman/wav2vec2-large-xlsr-53-portuguese'
import os
p=Wav2Vec2Processor.from_pretrained(mid);m=None
a,_=sf.read('w/vox16.wav',dtype='float32');off=0
R={'RJ':'errejota','BH':'beagá','Brooklyn':'bruklin','Mun-Rá':'munrá','Jow':'jou','Sabotage':'sabotagem','pitbull':'pitbul'}
V=p.tokenizer.get_vocab();bl=p.tokenizer.pad_token_id;bar=V['|']
L=[l.split() for l in open('letra.txt').read().strip().split('\n')]
W=[(i,w) for i,l in enumerate(L) for w in l]
tok=[];own=[]
for k,(i,w) in enumerate(W):
    c=w.strip(',.');c=R.get(c,c).lower()
    if k: tok.append(bar);own.append(-1)
    for ch in c:
        if ch not in V: print('sem',ch,w);continue
        tok.append(V[ch]);own.append(k)
def logits(x):
    # janelas de 20 s com 4 s de contexto
    sr=16000;out=[]
    st=12*sr;cx=4*sr
    for s in range(0,len(x),st):
        i0=max(0,s-cx);i1=min(len(x),s+st+cx);v=p(x[i0:i1],sampling_rate=sr,return_tensors='pt').input_values
        with torch.no_grad(): o=m(v).logits[0].log_softmax(-1)
        f0=(s-i0)//320;n=min(st,len(x)-s)//320;out.append(o[f0:f0+n])
        if len(out[-1])<n: out.append(o[-1:].repeat(n-len(out[-1]),1))
    return torch.cat(out).numpy()
E_=np.load("w/em.npy");T=len(E_);print(T,T*.02)
ext=[bl]
for t in tok: ext+=[t,bl]
S=len(ext);D=np.full((T,S),-1e9);B=np.zeros((T,S),np.int8);D[0,0]=E_[0,bl];D[0,1]=E_[0,ext[1]]
ex=np.array(ext);nb=np.array([s>=2 and ex[s]!=bl and ex[s]!=ex[s-2] for s in range(S)])
for t in range(1,T):
    q=D[t-1];c0=q;c1=np.r_[-1e9,q[:-1]];c2=np.where(nb,np.r_[-1e9,-1e9,q[:-2]],-1e9)
    c=np.stack([c0,c1,c2]);B[t]=c.argmax(0);D[t]=c.max(0)+E_[t,ex]
s=S-1 if D[-1,-1]>D[-1,-2] else S-2;path=[]
for t in range(T-1,-1,-1): path.append(s);s-=int(B[t,s])
path=path[::-1];sp={}
for t,s in enumerate(path):
    if s%2:
        k=own[s//2]
        if k>=0: sp.setdefault(k,[t,t,[]]);sp[k][1]=t+1;sp[k][2].append(E_[t,ex[s]])
R_=[dict(l=i,w=w,a=round(sp[k][0]*.02,2),b=round(sp[k][1]*.02,2),p=round(float(np.exp(np.mean(sp[k][2]))),2)) for k,(i,w) in enumerate(W)]
json.dump(R_,open('w/al.json','w'),ensure_ascii=False)
wh=json.load(open('w/words.json'))
import difflib
n=lambda s:re.sub('[^a-z]','',unicodedata.normalize('NFD',s.lower()))
sm=difflib.SequenceMatcher(None,[n(r['w']) for r in R_],[n(x[2]) for x in wh],autojunk=False);mt={}
for b in sm.get_matching_blocks():
    for j in range(b.size): mt[b.a+j]=wh[b.b+j]
for k,r in enumerate(R_): print(r['l']+1,r['w'],r['a'],r['b'],r['p'],'| wh %.2f d=%+.2f'%(mt[k][0],mt[k][0]-r['a']) if k in mt else '| --')
