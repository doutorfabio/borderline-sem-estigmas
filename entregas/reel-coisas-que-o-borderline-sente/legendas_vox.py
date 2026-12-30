# Legendas em estilo Vox por cima do video montado. uso: legendas_vox.py VIDEO FONTES bloco A B SAIDA | quadro T1,T2
import sys, math, subprocess as sp, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
cv2.setNumThreads(1); V, FD = sys.argv[1:3]; W, H = 1080, 1920
NAVY, RED, WHITE, CREAM, YEL = (24,34,66), (204,0,0), (255,255,255), (250,246,238), (250,196,48)
def font(k, n):
    if k == 'A': return ImageFont.truetype(f"{FD}/Anton.ttf", n)
    f = ImageFont.truetype(f"{FD}/Mo.ttf", n); f.set_variation_by_axes([800]); return f
ST = {'p':('M',CREAM,NAVY), 'n':('M',NAVY,CREAM), 'r':('A',RED,WHITE), 'y':('A',YEL,NAVY), 'w':('A',CREAM,NAVY)}
# inicio, fim, centro x, centro y, texto, estilo, tamanho, giro, entrada
L = [
(-1,3.10,500,215,"Coisas que o",'p',58,-1.5,'fix'),(-1,3.10,500,345,"BORDERLINE",'r',170,-1.5,'fix'),(.98,3.10,770,480,"sente",'p',58,2,'cima'),
(1.48,3.10,310,1385,"que muita gente",'p',58,-1.5,'esq'),(2.12,3.10,560,1500,"NEM IMAGINA",'y',118,1,'carimbo'),
(3.30,4.62,315,200,"Já ouviu alguém\ndizer que",'p',50,-2,'revela'),(4.18,4.62,290,325,"BORDERLINE",'r',84,-1,'cima'),
(4.64,7.44,235,195,"EXAGERA",'r',104,-3,'carimbo'),(5.66,7.44,280,325,"FAZ DRAMA",'y',104,2,'carimbo'),(6.34,7.44,190,1245,"ou que é",'p',50,-2,'esq'),(6.56,7.44,335,1390,"IMPOSSÍVEL",'r',114,-2,'carimbo'),(7.06,7.44,420,1515,"de lidar?",'p',56,1,'cima'),
(7.68,8.10,500,1430,"POIS É.",'y',150,-2,'carimbo'),(8.14,9.52,430,1330,"Mas será que\nquem fala isso",'p',62,-1.5,'revela'),
(9.54,10.50,500,1410,"SABE REALMENTE",'r',122,1.5,'carimbo'),(10.52,11.80,400,1330,"o que acontece",'p',60,-1,'esq'),(11.10,11.80,530,1455,"NA MENTE DELE?",'y',118,1,'carimbo'),
(12.02,13.26,360,205,"Ele não consegue",'p',58,-2,'revela'),(12.66,13.26,600,330,"TE FALAR",'r',150,1.5,'carimbo'),
(13.36,14.02,300,570,"mas ele",'p',56,-1,'esq'),(13.62,14.02,650,565,"SENTE",'r',150,2,'carimbo'),(14.02,15.02,320,555,"ANTES",'r',120,-2,'carimbo'),(14.36,15.02,705,575,"de pensar",'p',64,1.5,'dir'),
(15.12,16.08,370,205,"Imagina que\nsua mente é",'p',60,-1.5,'revela'),(16.08,17.06,300,1270,"um carro",'p',60,-3,'esq'),(16.42,17.06,430,1415,"SEM FREIO",'r',168,-3,'carimbo'),
(17.10,18.22,205,1130,"descendo",'p',58,14,'escorre'),(17.52,18.22,335,1250,"numa",'p',54,14,'escorre'),(17.72,18.22,540,1405,"LADEIRA",'y',150,10,'escorre'),
(18.30,19.66,330,330,"Você vê",'p',58,-2,'esq'),(18.74,19.66,500,470,"O MURO",'r',170,1,'carimbo'),(19.06,19.66,500,660,"CHEGANDO",'w',160,-1,'cresce'),
(19.72,20.54,480,1440,"mas quando percebe,",'p',62,-1.5,'revela'),
(20.60,21.26,500,265,"JÁ BATEU",'y',220,-4,'carimbo'),(21.34,22.40,300,1420,"O impulso,",'p',68,-2,'esq'),(21.80,22.40,640,1505,"pra ser justo,",'n',50,1.5,'dir'),
(22.46,23.80,290,1400,"vem",'p',60,-2,'esq'),(22.70,23.80,590,1385,"ANTES",'r',160,2,'carimbo'),(23.10,23.80,500,1515,"da reflexão",'p',58,-1,'cima'),
(23.92,25.36,330,195,"Eu sei que eu",'p',52,-2,'revela'),(24.44,25.36,365,305,"PASSEI DO LIMITE",'r',92,1,'carimbo'),(25.44,26.92,330,195,"mas na hora",'p',52,1.5,'esq'),(25.96,26.92,350,310,"NÃO TINHA OPÇÃO",'y',92,-1.5,'carimbo'),
(26.90,29.06,300,1090,"Sabe aquilo\nque falam de",'p',56,-2,'revela'),(27.98,29.06,230,1250,"DRAMA",'r',130,-3,'carimbo'),(28.48,29.06,330,1420,"JOGUINHO",'y',130,2,'carimbo'),
(29.10,30.62,500,240,"NÃO.",'r',210,-3,'carimbo'),(29.50,30.62,500,400,"Borderline não é isso.",'p',62,1,'revela'),
(30.78,32.42,215,620,"É que quando\nos sentimentos",'p',38,-2,'revela'),(31.90,32.42,205,760,"CHEGAM",'r',104,3,'cima'),
(32.50,33.26,500,1270,"ELES DOMINAM",'y',150,-2,'carimbo'),(33.30,34.42,490,820,"ATROPELANDO",'w',160,-5,'atropela'),(33.94,34.42,560,1045,"A RAZÃO",'r',150,3,'carimbo'),
(34.56,35.92,250,215,"Não tem um",'p',54,-2,'revela'),(35.20,37.20,500,1420,"SERÁ QUE VALE A PENA",'y',98,-1,'carimbo'),(35.98,37.20,500,1520,"gastar essa energia?",'p',54,1,'cima'),
(37.30,38.36,400,205,"Não, só tem aquele",'p',58,-1.5,'revela'),(38.38,39.50,500,1440,"AGORA",'r',230,-2,'carimbo'),
(39.00,39.76,330,240,"aquele momento",'n',54,-1.5,'esq'),(39.86,41.00,290,195,"Ele não consegue",'p',52,-1.5,'revela'),(40.38,41.00,290,315,"FALAR",'r',136,2,'carimbo'),
(41.06,42.20,275,255,"mas quando\nalguém",'p',54,-1.5,'revela'),(41.54,42.20,650,1130,"VAI EMBORA",'r',124,2,'some_dir'),(42.20,42.92,610,1040,"ele se",'p',56,-2,'esq'),(42.46,43.02,610,1170,"DESFAZ",'w',170,1,'desfaz'),
(43.24,44.56,390,600,"Sua identidade",'p',58,-2,'revela'),(43.86,44.56,520,765,"NÃO É FIRME",'r',126,2,'balanca'),
(44.66,45.52,235,640,"ele se",'p',58,-2,'esq'),(44.90,45.52,570,650,"MOLDA",'y',140,2,'carimbo'),(45.20,46.24,600,800,"no outro",'p',60,-1,'cima'),(45.56,46.24,470,650,"sem perceber",'n',58,1,'revela'),
(46.30,47.24,330,640,"como um",'p',56,-1.5,'esq'),(46.66,48.26,480,765,"REFLEXO",'w',150,0,'espelho'),(47.26,48.26,490,1090,"que se forma na água",'p',52,-1.5,'revela'),
(48.44,50.10,690,235,"Por isso que\nquando alguém",'p',54,1.5,'revela'),(49.38,50.10,690,410,"SE AFASTA",'r',124,-2,'some_dir'),(50.22,52.14,690,220,"ou a iminência",'n',54,-1.5,'revela'),(51.10,52.14,655,345,"DISSO ACONTECER",'y',88,1.5,'carimbo'),
(52.28,53.32,330,1400,"não é só",'p',58,-2,'esq'),(52.70,53.32,560,1505,"UMA PERDA",'r',130,1.5,'carimbo'),
(53.50,54.90,330,1160,"é como se",'p',56,-2,'esq'),(53.92,54.90,440,1310,"UM PEDAÇO",'y',134,1.5,'carimbo'),(54.58,54.90,650,1430,"de si",'p',60,-1,'cima'),(54.96,56.34,490,1310,"DESAPARECESSE",'w',136,-1.5,'apaga'),(55.88,56.34,640,1430,"junto",'p',60,1,'cima'),
(56.46,57.26,480,330,"E a última é:",'n',70,-1.5,'revela'),(57.32,58.56,700,440,"eu preciso\nque você",'p',58,1.5,'revela'),(58.12,60.68,735,620,"FIQUE",'r',170,2,'carimbo'),
(58.66,60.68,290,440,"mas às vezes\neu quero",'p',58,-1.5,'revela'),(60.02,60.68,280,620,"SUMIR",'w',160,-2,'carimbo'),
(60.82,62.40,260,690,"MEDO",'r',150,-2,'carimbo'),(61.04,62.40,330,850,"DE ABANDONO",'y',100,1.5,'cima'),(61.80,63.20,300,980,"e a necessidade",'p',50,-1.5,'revela'),(62.62,63.20,345,1105,"DE SE PROTEGER",'r',88,1,'carimbo'),
(63.26,64.18,300,760,"estão sempre",'p',56,-1.5,'esq'),(63.90,64.42,330,900,"BRIGANDO",'r',140,3,'balanca'),
(64.70,66.00,400,300,"Uma parte",'p',60,-1.5,'esq'),(65.12,66.00,500,440,"IMPLORANDO",'r',156,1.5,'carimbo'),(65.58,66.00,640,580,"por amor",'y',90,-1.5,'cima'),
(66.10,67.50,235,205,"e outra",'p',60,-1.5,'esq'),(66.66,67.50,590,212,"querendo",'n',58,1,'dir'),(67.04,67.50,660,690,"FUGIR",'y',170,-3,'some_esq'),(67.52,68.90,560,220,"antes que doa",'p',62,1.5,'revela'),(68.44,68.90,560,650,"DEMAIS",'r',190,-2,'carimbo'),
(69.20,69.92,480,1430,"Fala pra mim",'p',72,-1.5,'revela'),
(69.94,71.14,500,1370,"se é assim que",'p',60,-1.5,'revela'),(70.54,71.14,500,1490,"FUNCIONA",'r',150,1.5,'carimbo'),
(71.24,73,540,1335,"Comenta",'t',76,0,'pop'),(71.52,73,540,1440,"AQUI",'T',150,0,'carimbo'),
]
def tline(n, r, a): return np.interp(np.arange(n), np.linspace(0,n,max(3,n//11)), r.uniform(-a,a,max(3,n//11)))+np.interp(np.arange(n), np.linspace(0,n,max(3,n//90+2)), r.uniform(-a,a,max(3,n//90+2)))
_s = {}
def sprite(i, letra=None):
    k = (i, letra)
    if k in _s: return _s[k]
    txt, st, size = L[i][4:7]; bare = st in 'tT'; fk, bg, fg = ('M' if st == 't' else 'A', None, NAVY if st == 't' else RED) if bare else ST[st]
    f = font(fk, size); ls = txt.split("\n"); lh = int(size*(1.22 if fk == 'M' else 1.0)); wd = max(int(f.getlength(l)) for l in ls)
    if fk == 'A': b = f.getbbox("ÉHÇ" if any(c in txt for c in "ÁÉÍÓÚÃÕÇ") else "H"); top, th = b[1], b[3]-b[1]
    else: b = f.getbbox("Hgq"); top, th = b[1], b[3]-b[1]+lh*(len(ls)-1)
    px, py = (int(size*.34), int(size*.26)) if fk == 'M' else (int(size*.17+8), int(size*.11+8)); w, h = wd+2*px, th+2*py; m = 26
    im = Image.new("RGBA", (w+2*m, h+2*m), (0,0,0,0)); r = np.random.default_rng(i)
    if bg:
        yy, xx = np.mgrid[0:h+2*m, 0:w+2*m]; a, b_, c, d = tline(h+2*m,r,3.2)[:,None], tline(h+2*m,r,3.2)[:,None], tline(w+2*m,r,3.2)[None], tline(w+2*m,r,3.2)[None]
        e = np.minimum.reduce([xx-m-a, w+m+b_-xx, yy-m-c, h+m+d-yy]); body = np.clip(e-(4 if bg == RED or bg == NAVY or bg == YEL else 0)-tline(w+2*m,r,1.2)[None], 0, 1); out = np.clip(e+1, 0, 1)
        g = 1+.045*cv2.GaussianBlur(r.normal(0,1,e.shape).astype(np.float32),(0,0),1)*2; col = np.array(CREAM)*(1-body[...,None])+np.array(bg)*body[...,None]
        im = Image.fromarray(np.dstack([np.clip(col*g[...,None],0,255), out*255]).astype(np.uint8), "RGBA")
    d = ImageDraw.Draw(im); y = m+py-top
    for l in ls:
        x = m+px+(wd-f.getlength(l))/2 if len(ls) == 1 else m+px
        if letra is None: d.text((x, y), l, font=f, fill=fg)
        else:
            for j, ch in enumerate(l):
                if letra[j]: d.text((x+f.getlength(l[:j]), y), ch, font=f, fill=fg)
        y += lh
    _s[k] = np.array(im).astype(np.float32); return _s[k]
def blit(F, S, cx, cy, s=1, rot=0, al=1, sx=1, clipw=1, flip=False, sh=.5):
    if al <= 0 or s <= 0: return
    if flip: S = S[::-1]
    h, w = S.shape[:2]; A = cv2.getRotationMatrix2D((w/2, h/2), rot, s); A[0,2] += cx-w/2; A[1,2] += cy-h/2
    S2 = S.copy() if clipw < 1 else S
    if clipw < 1: S2[:, int(w*clipw):, 3] = 0
    R = math.hypot(w, h)/2*s+30; x0, y0, x1, y1 = max(0,int(cx-R)), max(0,int(cy-R)), min(W,int(cx+R)), min(H,int(cy+R))
    if x1 <= x0 or y1 <= y0: return
    A[0,2] -= x0; A[1,2] -= y0; P = S2.copy(); P[...,:3] *= P[...,3:]/255; P = cv2.warpAffine(P, A, (x1-x0, y1-y0), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
    P = np.clip(P, 0, 255); a = P[...,3:]/255*al; G = F[y0:y1, x0:x1]
    if sh: G *= 1-cv2.GaussianBlur(np.roll(a[...,0], (9,6), (0,1)), (0,0), 7)[...,None]*sh
    G *= 1-a; G += P[...,2::-1]*al
ease = lambda x: 1-(1-min(max(x,0),1))**3
def draw(F, t):
    for i, (t0, t1, cx, cy, txt, st, size, rot, an) in enumerate(L):
        if not (t0-.02 <= t < t1): continue
        u = t-t0; p = ease((u+.04)/.17); s = 1; al = 1; x, y, r = cx, cy, rot; cw = 1; n = len(txt); let = None; q = np.random.default_rng(i*97+int(t*12)); r += q.uniform(-.35,.35) if an != 'fix' else 0
        if an in ('carimbo','balanca','some_dir','some_esq','desfaz','apaga','espelho'): s = 1+.38*(1-p); al = min(1, (u+.05)/.08)
        elif an == 'pop': s = .6+.4*p
        elif an == 'esq': x -= 150*(1-p); al = p
        elif an == 'dir': x += 150*(1-p); al = p
        elif an == 'cima': y += 90*(1-p); al = p
        elif an == 'revela': cw = .12+.88*ease((u+.04)/.38)
        elif an == 'escorre': x -= 170*(1-p); y -= 80*(1-p); al = p; k = max(0,u-.2); x += 26*k; y += 12*k
        elif an == 'cresce': s = .72+.42*min(1,(u+.02)/.6)**2
        elif an == 'atropela': x -= 700*(1-ease((u+.04)/.22)); r += 1.5*math.sin(u*30)*max(0,1-u*2)
        if an == 'balanca': r += 3.2*math.sin(u*17)
        if an in ('some_dir','some_esq') and u > .30: k = ((u-.30)/.36)**2; x += (1 if an == 'some_dir' else -1)*620*k; al *= max(0,1-k*.55)
        if an == 'apaga' and u > .32: k = int((u-.32)/max(.1,(t1-t0-.42))*n); o = np.random.default_rng(5).permutation(n); let = tuple(bool(o[j] >= k*.8) for j in range(n))
        if an == 'desfaz' and u > .27:
            f = font('A', size); tot = f.getlength(txt); k = u-.27
            for j, ch in enumerate(txt):
                key = ('L',i,j)
                if key not in _s: L.append((9e9,9e9,0,0,ch,st,size,0,'')); _s[key] = sprite(len(L)-1)
                g = np.random.default_rng(j+3); lx = cx-tot/2+f.getlength(txt[:j])+f.getlength(ch)/2+(j-(n-1)/2)*(34+90*k); blit(F, _s[key], lx+g.uniform(-60,60)*k*2.2, cy+(g.uniform(-40,150)*k+420*k*k), 1, rot+g.uniform(-60,60)*k*2, 1)
            continue
        S = sprite(i, let)
        if an == 'espelho': h = S.shape[0]; blit(F, S, x+5*math.sin(t*7), y+h*.80, s, 0, al*.36, flip=True, sh=0)
        blit(F, S, x, y, s, r, al, clipw=cw, sh=0 if st in 'tT' else .5)
def rd(t0): return sp.Popen(["ffmpeg","-v","error","-ss",f"{t0:.4f}","-i",V,"-f","rawvideo","-pix_fmt","bgr24","-"], stdout=sp.PIPE)
def get(p): b = p.stdout.read(W*H*3); return np.frombuffer(b, np.uint8).reshape(H,W,3).astype(np.float32) if len(b) == W*H*3 else None
if sys.argv[3] == "quadro":
    for x in sys.argv[4].split(","):
        p = rd(float(x)); F = get(p); p.kill(); draw(F, float(x)); cv2.imwrite(f"{sys.argv[5]}/{float(x):05.2f}.jpg", cv2.resize(np.clip(F,0,255).astype(np.uint8), (324,576), interpolation=cv2.INTER_AREA))
elif sys.argv[3] == "bloco":
    a, b = int(sys.argv[4]), int(sys.argv[5]); p = rd(max(0,(a-.25)/24)); last = None
    o = sp.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r","24","-i","-","-c:v","libx264","-preset","veryfast","-crf","14","-pix_fmt","yuv420p","-threads","1",sys.argv[6]], stdin=sp.PIPE)
    for k in range(a, b): F = get(p); F = last.copy() if F is None else F; last = F.copy(); draw(F, k/24); o.stdin.write(np.clip(F,0,255).astype(np.uint8).tobytes())
    o.stdin.close(); assert o.wait() == 0
