import json
S='/tmp/claude-0/s/795019369007/scratchpad'
q=json.load(open(S+'/work/qa.json')); bf=json.load(open(S+'/work/brfaces.json'))
bad=[(e['f'],r['id'],[round(r[k]) for k in ('x0','y0','x1','y1')]) for e in q for r in e['r'] if r['x0']<54 or r['x1']>950 or r['y1']>1536]
print('fora',len(bad),bad[:20])
BR={'img':dict(a=310,b=364,z0=1.05,z1=1.13,ox=448,oy=770),'br2':dict(a=977,b=1075,z0=1.02,z1=1.065,ox=690,oy=820)}
def brface(id,f):
    if id not in BR: return []
    b=BR[id]; k=(f-b['a'])/(b['b']-b['a']-1); z=b['z0']+(b['z1']-b['z0'])*k
    fs=[[v*1080/1296 for v in bf['img1'][0]]] if id=='img' else (bf['br2'][f-b['a']] or [])
    return [[b['ox']+(x-b['ox'])*z, b['oy']+(y-b['oy'])*z, w*z, h*z] for x,y,w,h in fs]
ov=0; mg=9999; mn=[9999,9999,0,0]
for e in q:
    faces=[e['face']] if e['face'] else (brface(e['broll'],e['f']) if e['broll'] else [])
    for r in e['r']:
        mn=[min(mn[0],r['x0']),min(mn[1],r['y0']),max(mn[2],r['x1']),max(mn[3],r['y1'])]
        for fx,fy,fw,fh in faces:
            ix=min(r['x1'],fx+fw)-max(r['x0'],fx); iy=min(r['y1'],fy+fh)-max(r['y0'],fy)
            if ix>0 and iy>0: ov+=1
            else: mg=min(mg,max(-ix,-iy))
print('sobre rosto',ov,'folga minima',round(mg),'extremos',[round(v) for v in mn])
