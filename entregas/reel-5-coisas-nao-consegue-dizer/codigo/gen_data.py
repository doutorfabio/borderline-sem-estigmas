import json
S='/tmp/claude-0/s/795019369007/scratchpad/work'
d=json.load(open(S+'/words.json')); words=[x for s in d for x in s['words']]
CUT0=1244/30; CUTN=8/30
def sh(t): return t-CUTN if t>=CUT0+CUTN-1e-6 else min(t,CUT0)
W=[{'t':w['w'].strip(),'s':round(sh(w['s']),3),'e':round(sh(w['e']),3)} for w in words]
fa=json.load(open(S+'/faces.json')); CUT=set(range(1244,1252))
REPL={1075:1078,1076:1078,1077:1078,1149:1152,1150:1152,1151:1152}
src=[f for f in range(1321) if f not in CUT]
F=[]
for f in src:
    b=fa[REPL.get(f,f)]['face']
    F.append(None if b is None else [round(v*1.5,1) for v in b[:4]])
open('/tmp/claude-0/s/795019369007/scratchpad/code/comp/data.js','w').write('const W='+json.dumps(W,ensure_ascii=False)+';\nconst FACES='+json.dumps(F)+';\nconst NF='+str(len(src))+';\n')
print(len(W),len(F)); print(W[139:])
