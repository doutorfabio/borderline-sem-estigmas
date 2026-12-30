import sys,json,math,subprocess,numpy as np,skia
from cues import C,LN,OFF
W,H,CX,Y0,Z=1080,1920,502,400,1.5
AMB=(255,184,28);BLK=(8,6,5);OFFW=(250,247,240)
SRC=np.memmap('w/src.raw',np.uint8,'r').reshape(-1,720,720,3);MAT=np.load('w/mate.npy',mmap_mode='r')
anton=skia.Typeface.MakeFromFile('fonts/Anton-Regular.ttf');pop=skia.Typeface.MakeFromFile('fonts/Poppins-SemiBold.ttf')
col=lambda c,a=1:skia.Color(*c,int(255*max(0,min(1,a))))
P=lambda c,a=1,**k:skia.Paint(AntiAlias=True,Color=col(c,a),**k)
cl=lambda x:max(0.,min(1.,x));out=lambda x:1-(1-cl(x))**3
SO=skia.SamplingOptions(skia.CubicResampler.CatmullRom())
def F(tf,s): f=skia.Font(tf,s);f.setSubpixel(True);return f
def fit(tf,s,mx,larg): 
    f=F(tf,mx);w=f.measureText(s);return F(tf,mx*min(1,larg/w))
w_=lambda l,k:LN[l][k-1]['a']+OFF
# palavra gigante: partes [(texto,tempo)], fim, nota, modo B=preto C=ambar
G=[([('MUN-RÁ',-1)],1.99,'A rap by Sabotage, São Paulo','B'),
([('CANÃO',w_(3,2))],4.73,"Sabotage's favela in São Paulo",'B'),
([('SABOTAGE',w_(5,1))],7.51,'The MC who wrote this song','C'),
([('UNIDO',w_(7,6))],10.65,'united','B'),
([('PAZ',w_(10,4))],16.73,'peace','B'),
([('BROOKLYN',w_(12,5))],23.03,'Brooklin, a district in São Paulo','B'),
([('MUN-RÁ',w_(13,3))],24.17,'Mumm-Ra, the ThunderCats villain','C'),
([('PITBULL',w_(13,8))],25.3,'pit bull','C'),
([('LIBERDADE',w_(14,5))],27.76,'freedom','B'),
([('GAVIÃO',w_(18,2)),('FIEL',w_(18,3))],38.43,'Gaviões da Fiel, Corinthians supporters','B'),
([('FOGO',w_(19,8)),('FOGO',w_(19,10))],41.98,'fire against fire','C'),
([('FAMÍLIA',w_(20,4))],44.22,'family','B'),
([('MEDO',w_(21,1))],45.84,'fear','B'),
([('SEM',w_(22,6)),('PAZ',w_(22,7))],50.1,'no peace','B'),
([('ZÉ',w_(23,6)),('POVINHO',w_(23,7))],52.18,'The gossips and the haters','B'),
([('BRASIL',w_(24,10))],55.6,'Brazil','C'),
([('QUEM',w_(26,1)),('RIMA',w_(26,2))],60.66,'Whoever rhymes','C'),
([('LIBERDADE',w_(28,1))],65.7,'freedom','B'),
([('MORRO',w_(30,5))],69.2,'The hill, the favela','B'),
([('SOCORRO',w_(32,6))],71.7,'help','B')]
HT={}
def topo(i):
    if i not in HT:
        r=(MAT[i][:,120:640:4]>128).sum(1); q=np.nonzero(r>4)[0]; HT[i]=int(q[0]) if len(q) else 0
    return HT[i]
GG=[]
for pa,fim,nota,m in G:
    a=max(0,pa[0][1]);tx=' '.join(x for x,_ in pa)
    f=fit(anton,tx,330,860);cap=f.getSize()*.73*1.0
    b=skia.Rect();f.measureText('H',skia.TextEncoding.kUTF8,b);cap=-b.top()
    hs=[topo(i) for i in range(int(a*30),min(2150,int(fim*30)+1),2)]
    ht=Y0+Z*np.percentile(hs,20); ac=any(ch in tx for ch in 'ÁÃÉÍÕ');sob=128+(88 if ac else 40)
    mxc=(ht-sob)/.84
    if cap>mxc: f=F(anton,f.getSize()*mxc/cap);cap=mxc
    base=min(ht+cap*.16,640); lim=(base-ht)/cap
    GG.append(dict(pa=pa,a=a,fim=fim,nota=nota,m=m,f=f,cap=cap,base=base,cob=lim,tx=tx))
def dots(c,esc,a):
    p=P((0,0,0) if esc else (255,255,255),a)
    for y in range(20,H,40):
        for x in range(20,W,40): c.drawCircle(x,y,1.6,p)
def grad(c,y0,y1,a=1): c.drawRect(skia.Rect(0,y0,W,H),skia.Paint(Dither=True,Shader=skia.GradientShader.MakeLinear([(0,y0),(0,y1)],[col(BLK,0),col(BLK,a)])))
def img(i,al):
    f=SRC[i];A=MAT[i] if al else np.full((720,720),255,np.uint8)
    A=A.astype(np.float32); r=np.ones(720,np.float32);n=26 if al else 150;r[:n]=np.linspace(0,1,n)**1.3; A=(A*r[:,None]).astype(np.uint8)
    return skia.Image.fromarray(np.ascontiguousarray(np.dstack([f,A])),colorType=skia.kRGBA_8888_ColorType,alphaType=skia.kUnpremul_AlphaType)
def nota(c,s,x,y,esc,al,t):
    f=fit(pop,s,40,860);wd=f.measureText(s)
    c.drawString(s,x-wd/2,y,f,P(BLK if esc else OFFW,al))
def pessoa(c,i,al,a=1):
    c.save();c.translate(0,Y0);c.scale(Z,Z);c.drawImage(img(i,al),0,0,SO,skia.Paint(Alphaf=a));c.restore()
def gigante(c,g,t,al):
    esc=g['m']=='C';f=g['f'];x=CX-f.measureText(g['tx'])/2
    for s,ta in g['pa']:
        k=1 if ta<0 else cl((t-ta)/.10)
        if k>0:
            if not esc: c.drawString(s,x,g['base'],f,P(AMB,.38*k*al,MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,26)))
            c.drawString(s,x,g['base'],f,P(BLK if esc else AMB,k*al))
        x+=f.measureText(s+' ')
    ac=any(ch in g['tx'] for ch in 'ÁÃÉÍÕ')
    nota(c,g['nota'],CX,g['base']-g['cap']-(82 if ac else 34),esc,al*(1 if g['pa'][0][1]<0 else cl((t-g['a']-.08)/.15)),t)
BR=json.load(open('w/br.json'))
MX=lambda lo:560+(lo+46.6)*58;MY=lambda la:760-(la+23.55)*63
PIN=[('SAMPA',-46.63,-23.55,w_(17,5),'d'),('RJ',-43.2,-22.9,w_(17,6),'e'),('BH',-43.94,-19.92,w_(17,7),'c'),('BAIXADA',-46.33,-23.96,w_(17,8),'b'),('PORTO',-51.2,-30.03,w_(17,9),'e')]
MAPA=(w_(17,4),w_(18,1))
def mapa(c,t):
    c.drawRect(skia.Rect(0,0,W,H),P(BLK));p=skia.Path()
    for r in BR:
        p.moveTo(MX(r[0][0]),MY(r[0][1]));[p.lineTo(MX(x),MY(y)) for x,y in r[1:]];p.close()
    c.drawPath(p,P((38,31,20)));c.drawPath(p,P(AMB,.75,Style=skia.Paint.kStroke_Style,StrokeWidth=3));dots(c,False,.10)
    at=max([j for j,q in enumerate(PIN) if t>=q[3]] or [-1])
    for j in range(1,at+1):
        a,b=PIN[j-1],PIN[j];k=out((t-b[3])/.18);x0,y0,x1,y1=MX(a[1]),MY(a[2]),MX(b[1]),MY(b[2])
        c.drawLine(x0,y0,x0+(x1-x0)*k,y0+(y1-y0)*k,P(AMB,.9,Style=skia.Paint.kStroke_Style,StrokeWidth=5))
    for j,(s,lo,la,ta,l) in enumerate(PIN):
        k=cl((t-ta)/.1)
        if k<=0: continue
        x,y=MX(lo),MY(la);f=F(anton,120);wd=f.measureText(s);cor=AMB if j==at else OFFW
        c.drawCircle(x,y,15,P(BLK,k));c.drawCircle(x,y,11,P(cor,k))
        px,py={'d':(x-34-wd,y+20),'e':(x+32,y+48),'c':(x-wd/2,y-36),'b':(x-10,y+165)}[l]
        c.drawString(s,px,py,f,P(BLK,.8*k,MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,10)));c.drawString(s,px,py,f,P(cor,k))
CXT=[]
def legenda(c,t):
    q=next((q for q in C if q.get('a0',q['a'])<=t<q['fim']),None)
    if not q: return
    s=' '.join(x for x,_ in q['ws']);f=fit(pop,s,58,880);x=CX-f.measureText(s)/2;y=1368
    ant=max([j for j,(_,a) in enumerate(q['ws']) if t>=a] or [-1])
    for j,(w,a) in enumerate(q['ws']):
        cor,al=(AMB,1) if j==ant else (OFFW,1) if j<ant else (OFFW,.42)
        c.drawString(w,x,y,f,P(BLK,.9,MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,8)));c.drawString(w,x,y,f,P(cor,al));x+=f.measureText(w+' ')
    e=q['en'];f=fit(pop,e,46,840);wd=f.measureText(e);k=1 if q.get('a0')==0 else out((t-q['a'])/.16);x0=CX-wd/2-20
    c.save();c.clipRect(skia.Rect(x0,1390,x0+(wd+40)*k,1490));c.drawRect(skia.Rect(x0,1404,x0+wd+40,1474),P(AMB));c.drawString(e,CX-wd/2,1439+f.getSize()*.35,f,P(BLK));c.restore()
FIMV=71.7
def frame(t):
    sf=skia.Surface(W,H);c=sf.getCanvas();i=min(int(t*30+1e-6),2150)
    if t>=FIMV:
        k=cl((t-FIMV)/.3);c.drawRect(skia.Rect(0,0,W,H),P(BLK));dots(c,False,.13)
        f=fit(anton,'MUN-RÁ',330,860);x=CX+38-f.measureText('MUN-RÁ')/2
        c.drawString('MUN-RÁ',x,930,f,P(AMB,.38*k,MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,26)));c.drawString('MUN-RÁ',x,930,f,P(AMB,k))
        nota(c,'Original song by Sabotage (1973-2003)',540,1030,False,k,t);nota(c,'Performed by Fabio Schmidt, Brazil',540,1096,False,k,t)
    elif MAPA[0]<=t<MAPA[1]: mapa(c,t);grad(c,1180,1290);legenda(c,t)
    else:
        g=next((g for g in GG if g['a']<=t<g['fim']),None)
        esc=bool(g) and g['m']=='C';c.drawRect(skia.Rect(0,0,W,H),P(AMB if esc else BLK));dots(c,esc,.22 if esc else .13)
        if g and not esc: c.drawRect(skia.Rect(0,0,W,H),skia.Paint(Dither=True,Shader=skia.GradientShader.MakeRadial((560,860),640,[col((96,86,72)),col((52,46,38)),col(BLK,0)],[0,.45,1])))
        if g: gigante(c,g,t,1);pessoa(c,i,True)
        else: pessoa(c,i,False)
        ini=t<7
        grad(c,1080 if ini else 1130,1215 if ini else 1325)
        c.save();c.clipRect(skia.Rect(0,1325,W,H));dots(c,False,.13);c.restore();legenda(c,t)
    return sf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[...,:3]
if __name__=='__main__':
    if sys.argv[1]=='s':
        from PIL import Image
        ts=[float(x) for x in sys.argv[3:]];S=Image.new('RGB',(360*min(6,len(ts)),640*((len(ts)+5)//6)))
        for j,t in enumerate(ts): S.paste(Image.fromarray(np.ascontiguousarray(frame(t))).resize((360,640),Image.LANCZOS),(360*(j%6),640*(j//6)))
        S.save(sys.argv[2])
    elif sys.argv[1]=='f': 
        from PIL import Image;Image.fromarray(np.ascontiguousarray(frame(float(sys.argv[3])))).save(sys.argv[2])
    elif sys.argv[1]=='g':
        for g in GG: print(g['tx'],round(g['a'],2),g['fim'],'base',round(g['base']),'cap',round(g['cap']),'coberto %.2f'%g['cob'])
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3])
        p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','fast','-crf','19','-maxrate','3000k','-bufsize','6000k','-threads','1','-vf','scale=out_color_matrix=bt709:out_range=tv','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',sys.argv[1]],stdin=subprocess.PIPE)
        for q in range(a,b): p.stdin.write(np.ascontiguousarray(frame((q+.5)/30)).tobytes())
        p.stdin.close();p.wait()
