# Monta o Reel em estilo Vox (sem texto na tela). uso: montar_vox.py PASTA_MATERIAL prep | bloco A B SAIDA | quadro T1,T2..
import sys, os, math, subprocess as sp, numpy as np, cv2
cv2.setNumThreads(1)
M = sys.argv[1]; W, H = 1080, 1920; FPS = 12; FIM = 72.024
YEL, RED, NAVY, CREAM, TEAL = (43,190,250), (28,36,212), (66,38,24), (218,230,238), (120,118,62)
T = [("01",0,0,4.0),("02",3.16,0,4.44),("03",7.60,0,4.32),("04",11.92,0,1.38),("05",13.30,0,2.5),
("06",15.06,0,3.5),("07",18.26,.3,4.8),("08",19.70,.5,4.5),("09",20.56,0,0),("10",23.86,0,3.14),
("11",27.00,0,5),("12",30.68,0,0),("13",34.48,0,4.35),("14",38.83,0,5),("15",43.10,0,5),
("16",48.34,0,4.5),("17",52.20,0,1.16),("18",53.36,.3,5),("19",56.38,0,2.3),("20",60.70,0,3.88),
("19b",64.58,2.3,4.3),("21",69.10,2,4.9)]
ST = [round(t[1]*FPS) for t in T] + [round(FIM*FPS)]
HARD = {1:0,4:1,6:1,7:1,8:1,16:1,17:1}   # cortes secos
CARD = {"03":RED,"05":YEL,"10":NAVY,"14":TEAL,"17":RED,"20":YEL,"08":NAVY}
ease = lambda x: 1-(1-min(max(x,0),1))**3
sm = lambda x: (lambda y: y*y*(3-2*y))(min(max(x,0),1))
def noise(h, w, s, seed):
    r = np.random.default_rng(seed); n = r.random((max(2,h//s+2), max(2,w//s+2))).astype(np.float32)
    return cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC)
GR = []
for k in range(3):
    r = np.random.default_rng(k); g = r.normal(0, 1, (H, W)).astype(np.float32)
    g = cv2.GaussianBlur(g, (0,0), .8); g /= g.std()
    GR.append((1 + .022*g + .05*(noise(H,W,6,k+9)-.5) + .05*(noise(H,W,240,5)-.5))[..., None])
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - .16*np.clip(((xx-W/2)/(W*.75))**2 + ((yy-H/2)/(H*.75))**2, 0, 1))[..., None]
DRY = noise(H, W, 3, 77)
def paper(c, dots=True, ph=0):
    b = np.ones((H, W, 3), np.float32)*np.array(c, np.float32)
    b *= (1 + .10*(noise(H,W,90,3)-.5) + .06*(noise(H,W,4,4)-.5))[..., None]
    if dots:
        a = math.radians(22); s = 26; u = xx*math.cos(a)+yy*math.sin(a); v = -xx*math.sin(a)+yy*math.cos(a)
        d = np.hypot((u % s)-s/2, (v % s)-s/2); rad = 9*np.clip(1-yy/H*1.1, 0, 1) + 9*np.clip(yy/H*1.4-.75, 0, 1)
        m = np.clip(rad-d, 0, 1)[..., None]*.22
        b = b*(1-m) + m*(np.array((20,20,30)) if sum(c) > 260 else np.array((235,240,245)))
    return b
def over(dst, src, m, sh=(10,16), blur=16, op=.45):
    if op:
        s = cv2.GaussianBlur(np.roll(m, sh[::-1], (0,1)), (0,0), blur)[..., None]*op
        dst = dst*(1-s)
    return dst*(1-m[..., None]) + src*m[..., None]
def tornline(n, seed, amp=22):
    r = np.random.default_rng(seed); x = np.arange(n); y = np.zeros(n)
    for f, a in ((3,1),(9,.6),(31,.35),(110,.18),(320,.08)): y += a*np.interp(x, np.linspace(0,n,f+2), r.uniform(-1,1,f+2))
    return (y*amp).astype(np.float32)
def tornrect(x0, y0, x1, y1, seed, amp=9):
    a, b = tornline(H, seed, amp), tornline(H, seed+1, amp); c, d = tornline(W, seed+2, amp), tornline(W, seed+3, amp)
    return np.clip(np.minimum.reduce([xx-x0-a[:,None], x1+b[:,None]-xx, yy-y0-c[None], y1+d[None]-yy]), 0, 1)
def warp(img, z=1, cx=W/2, cy=H/2, rot=0, dx=0, dy=0, border=cv2.BORDER_REFLECT):
    A = cv2.getRotationMatrix2D((cx, cy), rot, z); A[0,2] += W/2-cx+dx; A[1,2] += H/2-cy+dy
    return cv2.warpAffine(img, A, (W, H), flags=cv2.INTER_LINEAR, borderMode=border)
def clampc(z, cx, cy): return (min(max(cx, W/2/z), W-W/2/z), min(max(cy, H/2/z), H-H/2/z))
# ---- caneta ----
def spline(p, n=90):
    p = np.array(p, np.float32); t = np.linspace(0, 1, len(p)); from scipy.interpolate import CubicSpline
    return CubicSpline(t, p)(np.linspace(0,1,n)) if len(p) > 2 else p[0]+(p[-1]-p[0])*np.linspace(0,1,n)[:,None]
def ring(cx, cy, rx, ry, turns=1.9, seed=1):
    r = np.random.default_rng(seed); a = np.linspace(-2.2, -2.2+2*math.pi*turns, 150); k = np.linspace(.97, 1.08, 150)
    w = 1+.025*np.sin(a*1.7+r.uniform(0,6))
    return np.stack([cx+rx*k*w*np.cos(a), cy+ry*k*w*np.sin(a)], 1)
def scribble(cx, cy, rx, ry, seed=3):
    a = np.linspace(0, 2*math.pi*7, 260); return np.stack([cx+rx*np.cos(a)*(.5+.5*np.sin(a*.37+seed)), cy+ry*np.sin(a*1.13+.4)*(.55+.45*np.cos(a*.23))], 1)
def stroke(img, pts, col, w, prog, step, dash=0):
    if prog <= 0: return img
    pts = np.asarray(pts, np.float32); n = max(2, int(len(pts)*min(prog,1))); boil = np.random.default_rng(step//2 % 3)
    j = cv2.GaussianBlur(boil.normal(0, 7, (len(pts),2)).astype(np.float32), (1,0), 0) if False else boil.normal(0, .7, (len(pts),2))
    p = pts[:n]+j[:n]; m = np.zeros((H, W), np.uint8); L = 0
    for i in range(1, n):
        L += float(np.hypot(*(pts[i]-pts[i-1])))
        if dash and (L % (dash*1.8)) > dash: continue
        ww = max(3, int(w*(.82+.25*math.sin(i*.11))))
        cv2.line(m, tuple(int(v*16) for v in p[i-1]), tuple(int(v*16) for v in p[i]), 255, ww, cv2.LINE_AA, 4)
    m = m.astype(np.float32)/255*np.clip((DRY-.10)*6, .55, 1)
    return over(img, np.array(col, np.float32), m, (3,5), 5, .28)
def arrow(img, pts, col, w, prog, step, dash=0, head=64):
    pts = np.asarray(pts, np.float32); img = stroke(img, pts, col, w, prog/.75, step, dash)
    if prog > .75:
        e = pts[-1]; d = e-pts[-9]; a = math.atan2(d[1], d[0])
        for s in (-1, 1):
            q = e-head*np.array([math.cos(a+s*.62), math.sin(a+s*.62)]); img = stroke(img, np.linspace(e, q, 12), col, w, (prog-.75)*4, step)
    return img
def ticks(img, cx, cy, r0, r1, col, w, prog, step, n=9, a0=-math.pi, a1=0):
    for a in np.linspace(a0, a1, n):
        u = np.array([math.cos(a), math.sin(a)]); img = stroke(img, np.linspace((cx,cy)+u*r0, (cx,cy)+u*(r0+(r1-r0)), 10), col, w, prog, step)
    return img
# ---- recortes ----
_c = {}
def cut(name, rect, ow=11):
    k = (name, rect)
    if k not in _c: _c[k] = np.load(f"{M}/cut_{name}.npz"); _c[k] = (_c[k]['i'].astype(np.float32), _c[k]['m'].astype(np.float32)/255)
    return _c[k]
def place(dst, im, m, x, y, s, rot, op=.4):
    h, w = m.shape; A = cv2.getRotationMatrix2D((w/2, h/2), rot, s); A[0,2] += x-w/2; A[1,2] += y-h/2
    a = cv2.warpAffine(im, A, (W,H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE); b = cv2.warpAffine(m, A, (W,H))
    return over(dst, a, b, (8,12), 10, op)
def shards(img, t, seed, n=34, c=(540,900), cols=(RED,RED,RED,(225,232,236),(150,160,165)), sp0=1500, g=260, smin=22, smax=95):
    r = np.random.default_rng(seed)
    for i in range(n):
        a = r.uniform(0, 2*math.pi); v = r.uniform(.35, 1)*sp0; s = r.uniform(smin, smax)*(1.5 if i % 9 == 0 else 1); dec = 1-math.exp(-2.6*t)
        x = c[0]+math.cos(a)*v*dec/1.6; y = c[1]+math.sin(a)*v*dec/1.6+g*t*t*.35+22*t; ro = r.uniform(0,6)+r.uniform(-1.6,1.6)*(dec*2+t*.25)
        k = r.integers(3, 6); an = np.sort(r.uniform(0, 2*math.pi, k))+ro; rr = r.uniform(.6,1,k)*s; sq = r.uniform(.5,1)
        col = np.array(cols[r.integers(len(cols))], np.float32)*r.uniform(.82, 1.05)
        q = np.stack([x+rr*np.cos(an), y+rr*np.sin(an)*sq], 1)
        if q[:,0].max() < 0 or q[:,0].min() > W or q[:,1].max() < 0 or q[:,1].min() > H: continue
        x0, y0 = np.floor(q.min(0)).astype(int)-34; x1, y1 = np.ceil(q.max(0)).astype(int)+40
        x0, y0, x1, y1 = max(x0,0), max(y0,0), min(x1,W), min(y1,H); R = img[y0:y1, x0:x1]; m = np.zeros(R.shape[:2], np.uint8); m2 = m.copy()
        o = np.array([x0,y0]); cv2.fillPoly(m, [((q-o)*16).astype(np.int32)], 255, cv2.LINE_AA, 4)
        q2 = q+np.array([3.5,4.5])*(1 if s > 30 else .6); cv2.fillPoly(m2, [((q2-o)*16).astype(np.int32)], 255, cv2.LINE_AA, 4)
        m, m2 = m/255., m2/255.; s_ = cv2.GaussianBlur(np.roll(m2,(10,7),(0,1)), (0,0), 7)[...,None]*.4
        R = R*(1-s_); R = R*(1-m2[...,None])+np.array((232,238,242))*m2[...,None]; R = R*(1-m[...,None])+col*m[...,None]*(.92+.16*DRY[y0:y1,x0:x1,None])
        img[y0:y1, x0:x1] = R
    return img
# ---- cenas ----
def src(i, st):
    n, _, a, b = T[i]; N = ST[i+1]-ST[i]; u = min(max(st/N, 0), .999)
    if n == "18": u = .999-u
    f = int((a+(b-a)*u)*24); im = cv2.imread(f"{M}/fr/{n[:2]}/{min(f,120)+1:03d}.jpg")
    if n == "08": h, w = im.shape[:2]; im = im[int(h*.05):int(h*.95), int(w*.05):int(w*.95)]
    im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
    return np.clip(im*1.28-cv2.GaussianBlur(im, (0,0), 2.2)*.28, 0, 255)
_bg = {}
def bg(c):
    if c not in _bg: _bg[c] = paper(c)
    return _bg[c].copy()
def crash(st):
    t = st/FPS; b = bg(RED); a = np.arctan2(yy-900, xx-560); R = np.hypot(xx-560, yy-900)
    pop = 1.3-.3*ease(t/.25); g = np.random.default_rng(12)
    for c, r0, r1, n, sd in ((NAVY, 640, 1330, 17, 3), (CREAM, 520, 1010, 15, 8)):
        g = np.random.default_rng(sd); an = np.linspace(0, 2*math.pi, 2*n, endpoint=False)+g.uniform(-.06,.06,2*n)
        rr = np.where(np.arange(2*n) % 2, r0*g.uniform(.9,1.08,2*n), r1*g.uniform(.78,1.12,2*n))*pop
        mk = np.zeros((H,W), np.uint8); cv2.fillPoly(mk, [np.stack([560+rr*np.cos(an), 900+rr*np.sin(an)],1).astype(np.int32)], 255, cv2.LINE_AA)
        b = over(b, np.array(c, np.float32)*(.95+.10*DRY[...,None]), mk.astype(np.float32)/255, (12,18), 20, .5)
    im, m = cut("carro", 0); hit = 1+.16*(1-ease(t/.3)); b = place(b, im, m, 548, 905, hit*(1+.012*t), -2.2+.4*math.sin(t*1.3), .6)
    return shards(b, t*.8+.16, 21, 70, (600,900), sp0=2000, g=160, smin=26, smax=120)
def wave(st):
    t = st/FPS; N = ST[12]-ST[11]; u = st/N; b = bg(CREAM); im, m = cut("menino", 0)
    b = place(b, im, m, 540, 1270+6*math.sin(t*3), .60, 1.2*math.sin(t*2.1))
    lo, lm = cut("lamp", 0); hitb = max(0, t-2.45)
    b = place(b, lo, lm, 540+520*hitb+8*math.sin(t*4), 400+10*math.sin(t*2.3)-260*hitb+700*hitb**2, 1.05, -190*hitb+5*math.sin(t*2.6), .35)
    if t < 2.45: b = ticks(b, 540, 375, 185, 245, YEL, 13, ease((t-.5)/.4), st, 7, -math.pi*.95, -math.pi*.05)
    tex = _bg.get('agua')
    if tex is None:
        a = cv2.imread(f"{M}/img/6571.png")[0:310]; a = np.vstack([a, a[::-1,::-1], a[:,::-1], a[::-1]]); tex = _bg['agua'] = cv2.resize(a, (1500, 2300)).astype(np.float32)
    for k in range(5):     # ondas de papel que sobem e quebram sobre ele
        p = (.16*ease(t/.6)+.34*sm((t-1.0)/.9)+.5*sm((t-1.95)/.75))*(1-.05*k) if k < 4 else sm((t-2.55)/1.0)
        base = H+120-(H*(1.12-.20*k)+(1150 if k == 4 else 0))*p; d = 1 if k % 2 else -1; ph = t*(1.5+.25*k)*d+k*1.7
        x = np.arange(W, dtype=np.float32); L = (820,640,760,560,900)[k]; s = (x/L*2*math.pi+ph)
        s = (s/(2*math.pi)) % 1; pk = np.where(s < .72, (s/.72)**2.3, ((1-s)/.28)**1.5); crest = base-(300-34*k)*(.45+.6*p)*pk+22*np.sin(x/97+k)+tornline(W, 40+k, 14)
        mk = np.clip(yy-crest[None], 0, 1); mk2 = np.clip(yy-crest[None]+(12+26*pk)[None]+tornline(W, 60+k, 9)[None], 0, 1)
        b = over(b, np.array((236,240,244), np.float32), mk2, (0,-14), 18, .42)
        ox = int(200+180*math.sin(ph*.5)); oy = (k*170+int(30*math.sin(ph))) % 300; tx = tex[oy:oy+H, ox % 400:ox % 400+W]
        f = (.80,1.04,.66,1.0,.92)[k]; c = tx*f if k != 2 else tx*.35+np.array(NAVY, np.float32)*.75
        b = b*(1-mk[...,None])+c*mk[...,None]
    return shards(b, max(0, t-2.5), 5, 16, (640,520), ((236,240,244),RED,(236,240,244)), 1100, 500, 10, 34) if t > 2.5 else b
def marks(n, im, st, t):   # t = segundo absoluto; p() = traço começando na palavra
    p = lambda a, d=.45: ease((t-a)/d)
    if n == "01": im = stroke(im, ring(548, 905, 505, 505, 1.85), YEL, 24, sm((t-.45)/.9), st)
    if n == "02":
        w = (im.min(2) > 243).astype(np.uint8); w = cv2.morphologyEx(w, cv2.MORPH_OPEN, np.ones((9,9))); _, _, q, c = cv2.connectedComponentsWithStats(w)
        bal = sorted([(c[k][0], c[k][1], q[k][2], q[k][3]) for k in range(1, len(q)) if 9000 < q[k][4] < 60000 and c[k][1] < 1000 and 1.1 < q[k][2]/q[k][3] < 2.4])
        for k, a in enumerate((4.64, 5.60, 6.50)):   # um rabisco por acusação, dentro dos balões
            if k < len(bal) and t >= a: im = stroke(im, scribble(bal[k][0], bal[k][1]-4, bal[k][2]*.32, bal[k][3]*.27, 3+k), RED, 9, p(a,.5), st)
    if n == "03":
        z = 1.0; im = arrow(im, spline([(960,330),(880,250),(720,250),(610,390)]), YEL, 22, p(10.06,.6), st)
    if n == "04": im = ticks(im, 545, 880, 330, 420, YEL, 20, p(12.26,.3), st, 9, -math.pi*.98, -math.pi*.02)
    if n == "05":
        im = stroke(im, ring(537, 1530, 330, 330, 1.7), NAVY, 18, sm((t-13.5)/.45), st)
        im = arrow(im, spline([(205,1270),(110,960),(170,560),(400,330)]), RED, 22, p(14.10,.6), st)
    if n == "06": im = arrow(im, spline([(560,170),(640,420),(800,640),(985,770)]), RED, 22, p(17.0,.8), st, 46, 80)
    if n == "10": im = stroke(im, scribble(225, 625, 95, 52), NAVY, 9, sm((t-24.35)/1.1), st)
    if n == "11":
        im = stroke(im, spline([(190,1020),(520,1300),(900,1640)]), RED, 40, p(29.10,.22), st); im = stroke(im, spline([(900,1040),(560,1310),(170,1620)]), RED, 40, p(29.36,.22), st)
    if n == "13": im = stroke(im, ring(880, 890, 175, 175, 1.9), YEL, 20, sm((t-37.75)/.6), st)
    if n == "14": im = arrow(im, spline([(420,190),(620,120),(800,130),(985,185)]), RED, 24, p(41.35,.55), st, 48, 78)
    if n == "15": im = arrow(im, spline([(690,330),(930,560),(950,1000),(760,1330)]), YEL, 20, p(46.20,.8), st, 44, 74)
    if n == "16":
        e = 480+500*sm((t-49.3)/2.0); im = arrow(im, np.linspace((300,1660),(e,1660),60), RED, 20, p(49.2,.3), st, 0, 60) if t > 49.2 else im
        im = stroke(im, np.linspace((300,1615),(300,1705),12), RED, 20, p(49.1,.2), st)
    if n == "19":
        im = arrow(im, spline([(800,820),(860,930),(850,1020),(815,1110)]), RED, 20, p(57.5,.5), st, 0, 60)
        im = arrow(im, spline([(420,1040),(330,960),(210,950),(90,1010)]), NAVY, 20, p(59.45,.5), st, 40, 60)
    if n == "19b": im = arrow(im, spline([(440,1060),(330,990),(210,985),(95,1040)]), RED, 15, p(66.95,.5), st, 34, 46)
    return im
def cam(n, u, t):   # zoom, centro x, centro y, giro
    c = {"01":(1.0+.10*u,540,900,0),"03":(1+.05*u,540,900,-.5+u),"04":(1.04+.14*u,540,900,0),"05":(1+.04*u,540,1000,.6-u),
         "06":(1.02+.12*u,540+90*u,900+110*u,0),"07":(1+.30*u*u,540,620,0),"08":(1.02+.10*u,540,1000,-1),"09":(1.03+.05*u,540,900,0),
         "10":(1+.05*u,540,900,.5-u),"11":(1.05+.05*u,540,980,-.6+u),"12":(1.02+.05*u,540,960,0),"13":(1.0+.12*u,560,930,0),"14":(1+.04*u,540,960,.5-u*.8),
         "15":(1.12-.11*u,540,900,0),"16":(1.16-.13*u,520,1010,0),"17":(1.04+.12*u,540,800,.8),"18":(1.02+.10*u,520,800,0),"19":(1.05+.05*u,500,1250,0),
         "20":(1+.05*u,540,900,-.6+u),"21":(1.02+.09*u,540,860,0)}
    if n == "02": z = 1.0+.10*ease((t-4.64)/.2)+.11*ease((t-5.60)/.2)+.13*ease((t-6.50)/.2)+.015*u; return z,545,960,0
    if n == "19b": q = sm((t-66.05)/.45); return 1.62+.05*u, 790-560*q, 1330, 0
    return c[n]
def scene(i, st):
    if T[i][0] == "21": return mural(max(st,0))
    n = T[i][0]; N = ST[i+1]-ST[i]; u = min(max(st/N,0),1); t = ST[i]/FPS+max(st,0)/FPS; r = np.random.default_rng(1000*i+st)
    im = crash(max(st,0)) if n == "09" else wave(max(st,0)) if n == "12" else marks(n, src(i, st), st, t)
    if n in ("18",): im = shards(im, .15+(t-54.0)*.8, 31, 26, (300,820), ((222,228,232),(205,214,222),(160,165,170)), 900, -60, 9, 34) if t > 54.0 else im
    z, cx, cy, ro = cam(n, u, t)
    if n in CARD:
        b = bg(CARD[n]); im = warp(im, 1+(z-1)*.6, *clampc(1+(z-1)*.6, cx, cy)); ro2 = ro*1.3; hh = 1540; k = (hh+60)/H; k = max(k, .885)
        A = lambda x: warp(x, .905, W/2, H/2, ro2, border=cv2.BORDER_CONSTANT); kk = f"c{n}"
        if kk not in _bg: _bg[kk] = (tornrect(26,26,W-26,H-26,7*i,7), tornrect(4,4,W-4,H-4,7*i+3,6))
        mi, mo = _bg[kk]; ww = np.ones((H,W,3), np.float32)*np.array((234,240,244), np.float32)*(.97+.05*DRY[...,None])
        b = over(b, ww, A(mo), (14,22), 22, .55); b = over(b, A(im), A(mi), op=0); im = b; z, cx, cy, ro = 1.0+.035*u, 540, 960, 0
    sh = 1.2
    if n == "07": sh = 3+16*u
    if n == "09": sh = 1.2+40*max(0, 1-st/6)
    if n in ("02",): sh = 1.2+max(9*max(0,1-abs(t-a)/.17) if t >= a else 0 for a in (4.64,5.6,6.5))
    if n in ("04","17"): sh = 2
    dx, dy = r.uniform(-sh, sh, 2); z = max(z, 1+2.4*sh/W); cx, cy = clampc(z/(1+2.2*sh/W), cx, cy)
    return warp(im, z, cx, cy, ro if n not in CARD else 0, dx, dy)
def wipe(a, b, p, k):   # folha de papel rasgado cobrindo a cena anterior
    d = k % 4; q = ease(p)*1.06; tl = tornline(H if d < 2 else W, 300+k, 30); t2 = tornline(H if d < 2 else W, 600+k, 14)
    if d == 0: s = q*(W+90)-45; e = s+tl[:,None]-xx; e2 = e+34+t2[:,None]; off = (int(-(1-min(q,1))*W*.35),0)
    elif d == 1: s = W-(q*(W+90)-45); e = xx-s-tl[:,None]; e2 = e+34+t2[:,None]; off = (int((1-min(q,1))*W*.35),0)
    elif d == 2: s = H-(q*(H+90)-45); e = yy-s-tl[None]; e2 = e+34+t2[None]; off = (0,int((1-min(q,1))*H*.3))
    else: s = q*(H+90)-45; e = s+tl[None]-yy; e2 = e+34+t2[None]; off = (0,int(-(1-min(q,1))*H*.3))
    b = cv2.warpAffine(b, np.float32([[1,0,off[0]],[0,1,off[1]]]), (W,H), borderMode=cv2.BORDER_REFLECT)
    a = over(a, np.array((236,241,245), np.float32)*(.95+.08*DRY[...,None]), np.clip(e2,0,1).astype(np.float32), (0,0), 26, .6)
    m = np.clip(e,0,1)[...,None]; o = a*(1-m)+b*m
    n = H if d < 2 else W; v = np.linspace(-20, n+20, 160); lead = {0:1,1:-1,2:-1,3:1}[d]   # fio vermelho puxando o papel
    c = s+lead*(70+38*np.sin(v/150+k)+20*np.sin(v/61+2*k)); loop = np.exp(-((v-n*.55)/70)**2); an = (v-n*.55)/70*math.pi
    pts = np.stack([c+lead*70*loop*np.cos(an), v-62*loop*np.sin(an)], 1); pts = pts if d < 2 else pts[:, ::-1]
    return thread(o, pts, 9)
def thread(img, pts, w=8, prog=1):
    n = max(2, int(len(pts)*min(prog,1))); m = np.zeros((H,W), np.uint8)
    cv2.polylines(m, [(np.asarray(pts[:n])*16).astype(np.int32)], False, 255, w, cv2.LINE_AA, 4)
    return over(img, np.array((34,30,205), np.float32), m.astype(np.float32)/255, (6,10), 6, .5)
SL = [(c,r_) for r_ in range(6) for c in (range(4) if r_ % 2 == 0 else range(3,-1,-1)) if not (r_ in (2,3) and c in (1,2))]
TH = [1.9,7.3,10.9,12.8,14.95,17.9,19.2,20.2,21.2,26,30,32.5,37.9,42.4,47.6,50.6,52.9,55.6,59.9,62.5]
def mural(st):   # as 21 cenas presas na parede, ligadas pelo fio
    t = st/FPS; q = sm((t-.75)/1.0); z = 3.176**(1-q)*(1+.0*q); 
    if 'th' not in _bg:
        g = []
        for x in TH:
            k = max(j for j in range(len(T)) if ST[j] <= int(x*FPS)); g.append(cv2.resize(np.clip(scene(k, int(x*FPS)-ST[k]),0,255), (432,768), interpolation=cv2.INTER_AREA))
        _bg['th'] = g
    b = warp(bg(CREAM), max(1, 1+(z-1)*.5)); live = np.clip(marks("21", src(len(T)-1, st), st, 0), 0, 255); c0 = np.array((540, 940.))
    P_ = lambda x, y: (np.array((x, y), float)-c0)*z+np.array((W/2, H/2+(940-960)*q))
    def photo(b, im, cx, cy, ww, rot, bd):
        X, Y = P_(cx, cy); hh = ww*16/9; k = ww*z/im.shape[1]
        if X+ww*z < 0 or X-ww*z > W or Y+hh*z*.7 < 0 or Y-hh*z*.7 > H: return b
        for e, col, op in ((bd, 1, .5), (0, 0, 0)):
            box = cv2.boxPoints(((X, Y), ((ww+2*e)*z, (hh+2*e)*z), rot)); m = np.zeros((H,W), np.uint8); cv2.fillPoly(m, [(box*16).astype(np.int32)], 255, cv2.LINE_AA, 4); m = m.astype(np.float32)/255
            if col: b = over(b, np.array((236,242,246), np.float32), m, (6,10), 9, op)
            else:
                A = cv2.getRotationMatrix2D((im.shape[1]/2, im.shape[0]/2), -rot, k); A[0,2] += X-im.shape[1]/2; A[1,2] += Y-im.shape[0]/2
                b = over(b, cv2.warpAffine(im, A, (W,H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE), m, op=0)
        return b
    g = np.random.default_rng(6); pos = [(135+270*c+g.uniform(-14,14), 160+318*r_+g.uniform(-10,10), g.uniform(-5,5)) for c, r_ in SL]
    pins = [(x, y-132) for x, y, _ in pos]+[(540, 648)]; pw = sm((t-.95)/.95)*20
    def wire(b, front):
        for k in range(20):
            a_, e_ = np.array(pins[k]), np.array(pins[k+1]); fr = abs(a_[1]-e_[1]) < 60
            if pw <= k or fr != front: continue
            v = np.linspace(0, 1, 20)[:,None]; w_ = a_*(1-v)+e_*v; w_[:,1:] += 26*np.sin(v*math.pi)
            b = thread(b, np.array([P_(*p) for p in w_]), 7, pw-k)
        return b
    b = wire(b, False)
    for (x, y, ro), im in zip(pos, _bg['th']): b = photo(b, im, x, y, 158, ro, 7)
    b = photo(wire(b, True), live, 540, 940, 340, 0, 11*q)
    if q > .3:
        for p in pins: X, Y = P_(*p); m = np.zeros((H,W), np.uint8); cv2.circle(m, (int(X),int(Y)), int(11*max(1,z*.8)), 255, -1, cv2.LINE_AA); b = over(b, np.array(YEL, np.float32), m.astype(np.float32)/255, (4,6), 4, .5)
    pb = (t-2.08)/.25   # comenta aqui: balão em branco, esperando a resposta
    if pb > 0:
        k = ease(pb)*(1+.10*math.sin(min(pb,2)*math.pi/2*1.0)*(1 if pb < 2 else 0)); a_ = np.linspace(.2*math.pi, 2.12*math.pi, 90)
        el = np.stack([300*np.cos(a_+.25*math.pi*0), 165*np.sin(a_)], 1); el = np.vstack([el[(a_ > 1.42*math.pi)|(a_ < 1.28*math.pi)]]) if False else el
        body = np.stack([310*np.cos(np.linspace(-1.35, 2*math.pi-1.75, 100)), 170*np.sin(np.linspace(-1.35, 2*math.pi-1.75, 100))], 1); tail = np.array([(-18,-262.)]); o = np.vstack([body, tail, body[:1]])*k+np.array((540,1400.))
        m = np.zeros((H,W), np.uint8); cv2.fillPoly(m, [(o*16).astype(np.int32)], 255, cv2.LINE_AA, 4); b = over(b, np.array((250,252,253), np.float32), m.astype(np.float32)/255, (10,16), 18, .6); b = thread(b, o, 11)
        for j in range(3):
            if not os.environ.get('LEGENDA') and t > 2.36+.13*j: m = np.zeros((H,W), np.uint8); cv2.circle(m, (440+100*j, 1400), int(27*ease((t-2.28-.13*j)/.2)), 255, -1, cv2.LINE_AA); b = over(b, np.array(NAVY, np.float32), m.astype(np.float32)/255, op=0)
    return b
def frame(s):
    i = max(k for k in range(len(T)) if ST[k] <= s); st = s-ST[i]; out = None
    nx = i+1
    if nx < len(T) and not HARD.get(nx) and ST[nx]-s <= 2: out = wipe(scene(i, st), scene(nx, 0), (3-(ST[nx]-s))/5, nx)
    elif i and not HARD.get(i) and st <= 1: out = wipe(scene(i-1, ST[i]-ST[i-1]-1), scene(i, st), (st+3)/5, i)
    else: out = scene(i, st)
    if T[i][0] == "09" and st == 0: out = out*.35+np.array((235,242,250))*.65
    return np.clip(out*GR[(s//2) % 3]*VIG, 0, 255).astype(np.uint8)
if sys.argv[2] == "prep":
    for n in sorted({t[0][:2] for t in T}-{"09","12"}):
        os.makedirs(f"{M}/fr/{n}", exist_ok=True); sp.run(["ffmpeg","-v","error","-y","-i",f"{M}/clipes/{n}.mp4","-map","0:v:0","-q:v","1","-frames:v","121",f"{M}/fr/{n}/%03d.jpg"], check=True)
    def gc(f, box, name, s, grow=9):
        im = cv2.imread(f"{M}/img/{f}.png"); x0,y0,x1,y1 = box; im = im[y0-60:y1+60, x0-60:x1+60]; im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
        m = np.zeros(im.shape[:2], np.uint8); q = int(60*s); cv2.grabCut(im, m, (q,q,im.shape[1]-2*q,im.shape[0]-2*q), np.zeros((1,65)), np.zeros((1,65)), 6, cv2.GC_INIT_WITH_RECT)
        m = ((m==1)|(m==3)).astype(np.uint8)*255; m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((9,9))); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((25,25)))
        c,_ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); m[:] = 0; cv2.drawContours(m, [max(c, key=cv2.contourArea)], -1, 255, -1)
        o = cv2.GaussianBlur(cv2.dilate(m, cv2.getStructuringElement(2,(2*grow+1,)*2)), (0,0), 3); o = np.clip((o.astype(int)-110)*8, 0, 255).astype(np.uint8)
        a = cv2.GaussianBlur(m, (0,0), 1.2)[...,None]/255.; im = im*a+np.array((238,242,246))*(1-a); np.savez(f"{M}/cut_{name}.npz", i=im.astype(np.uint8), m=o)
    gc("6563", (400,110,1150,2720), "menino", .75, 10); gc("6574", (650,270,930,720), "lamp", 1.0, 11)
    im = cv2.imread(f"{M}/img/6573.png")[0:935, 600:1584]; im = cv2.resize(im, None, fx=1.12, fy=1.12, interpolation=cv2.INTER_CUBIC); h, w = im.shape[:2]
    Y, X = np.mgrid[0:h,0:w]; f = lambda n, s, a: tornline(n, s, a)
    e = np.minimum.reduce([X-26-f(h,1,12)[:,None], w-26+f(h,2,12)[:,None]-X, Y-26-f(w,3,12)[None], h-26+f(w,4,12)[None]-Y]); e2 = np.minimum.reduce([X-8-f(h,5,6)[:,None], w-8+f(h,6,6)[:,None]-X, Y-8-f(w,7,6)[None], h-8+f(w,8,6)[None]-Y])
    a = np.clip(e,0,1)[...,None]; np.savez(f"{M}/cut_carro.npz", i=(im*a+np.array((238,242,246))*(1-a)).astype(np.uint8), m=(np.clip(np.maximum(e,e2),0,1)*255).astype(np.uint8))
elif sys.argv[2] == "quadro":
    for x in sys.argv[3].split(","): cv2.imwrite(f"{M}/q/{float(x):05.2f}.jpg", cv2.resize(frame(int(float(x)*FPS)), (360,640), interpolation=cv2.INTER_AREA))
else:
    a, b, out = int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    p = sp.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r","12","-i","-","-r","24","-c:v","libx264","-preset","medium","-crf","18","-pix_fmt","yuv420p","-threads","1",out], stdin=sp.PIPE)
    for s in range(a, b): p.stdin.write(frame(s).tobytes())
    p.stdin.close(); assert p.wait() == 0
