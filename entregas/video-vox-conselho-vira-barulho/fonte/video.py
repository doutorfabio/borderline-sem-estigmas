# python3 video.py CLIPES SAIDA.mp4 INI FIM [quadro ...] : desenha os quadros INI..FIM (30 fps) e manda para o ffmpeg.
# Com quadros soltos no fim, salva SAIDA_<n>.png em vez de vídeo.
# CLIPES = pasta com encolhida.npz etc. (feitos por chave.py). Tempos em segundos; mude só CENAS e T para casar com a voz.
import sys, os, subprocess, numpy as np, skia
AQ = os.path.dirname(os.path.abspath(__file__)); W, H, FPS, DUR = 1080, 1920, 30, 33.6
ML, MR, YT, YB = 54, 950, 250, 1536; CX, CY = 502, 900
F = {k: skia.Typeface.MakeFromFile(f'{AQ}/fontes/{v}') for k, v in dict(an='Anton-Regular.ttf', po='Poppins-SemiBold.ttf').items()}
VERDE, OFF, ESC = (0xC9, 0xE7, 0xB0), (255, 255, 255), (15, 58, 58)
SO = skia.SamplingOptions(skia.CubicResampler.Mitchell())
C = lambda c, a=1: skia.Color(*c, max(0, min(255, round(255 * a))))
cl = lambda x: max(0., min(1., x))
out = lambda t, d=.45: 1 - (1 - cl(t / d)) ** 4          # entra rápido, freia no fim
def bez(x, a=.55, b=0., c=.08, d=1.):                    # travelling da câmera
    lo, hi = 0., 1.
    for _ in range(22):
        m = (lo + hi) / 2; v = 3*(1-m)**2*m*a + 3*(1-m)*m*m*c + m**3
        lo, hi = (m, hi) if v < x else (lo, m)
    return 3*(1-lo)**2*lo*b + 3*(1-lo)*lo*lo*d + lo**3
def tinta(s, f, t):
    ft = skia.Font(F[f], t); ft.setHinting(skia.FontHinting.kNone); ft.setSubpixel(True); p = skia.Path(); x = 0
    g = ft.textToGlyphs(s)
    for k, w in zip(g, ft.getWidths(g)):
        q = ft.getPath(k)
        if q: p.addPath(q, x, 0)
        x += w
    return p, p.computeTightBounds()
CACHE = {}
def tin(s, f, t):
    if (s, f, t) not in CACHE: CACHE[s, f, t] = tinta(s, f, t)
    return CACHE[s, f, t]

CL = {}
def quadro(n, t):
    if n not in CL: CL[n] = np.load(f'{sys.argv[1]}/{n}.npy', mmap_mode='r')
    a = CL[n]; i = int(round(t * FPS)); k = len(a) - 1; i = i % (2 * k); i = i if i <= k else 2 * k - i   # vai e volta se faltar clipe
    return skia.Image.fromarray(np.ascontiguousarray(a[i]), colorType=skia.kRGBA_8888_ColorType)
MED = {}   # topo, base e centro da pessoa no 1º quadro, para posicionar pelo corpo e não pela moldura
def medida(n):
    if n not in MED:
        quadro(n, 0); m = CL[n][0][..., 3] > 128; ys = np.where(m.any(1))[0]; xs = np.where(m.any(0))[0]
        MED[n] = (ys[0], ys[-1], (xs[0] + xs[-1]) / 2)
    return MED[n]

# ---------- camadas ----------
def gigante(s, topo, t0, larg=820, modo=''):
    p, b = tin(s, 'an', 100); tam = 100 * larg / b.width(); p, b = tin(s, 'an', tam)
    def d(c, t, al):
        k = out(t - t0, .5); a = cl((t - t0) / .12) * al
        if a <= 0: return
        e = {'cresce': .45 + .55 * out(t - t0, .9)}.get(modo, 1.28 - .28 * k)
        dx = dy = 0
        if modo == 'treme': q = 9 * np.exp(-2.2 * max(0, t - t0)) + 1.6; dx, dy = q * np.sin(t * 71), q * np.sin(t * 93 + 1)
        c.save(); c.translate(CX + dx, topo + b.height() / 2 + dy); c.scale(e, e); c.translate(-b.centerX(), -b.centerY())
        br = 1 + 1.1 * np.exp(-4 * max(0, t - t0))
        for sg, g in ((60, .26), (18, .24)): c.drawPath(p, skia.Paint(AntiAlias=True, Color=C(VERDE, a * min(.8, g * br)), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, sg)))
        c.drawPath(p, skia.Paint(AntiAlias=True, Color=C(VERDE, a))); c.restore()
    return 260, d, (CX - larg / 2, topo, CX + larg / 2, topo + b.height())
def pessoa(n, x, base, alt, t0, espelha=False, vem=(0, 160), z=0, desl=0, chao=True):
    def d(c, t, al):
        k = out(t - t0, .6); a = al * cl((t - t0) / .12)
        if a <= 0: return
        y0, y1, xc = medida(n); e = alt / (y1 - y0); im = quadro(n, max(0, t - t0) + desl)
        c.save(); c.translate(x + vem[0] * (1 - k), base + vem[1] * (1 - k))
        if chao:
            for rx, ry, cor, f in ((alt * .5, 60, VERDE, .10), (alt * .36, 16, (0, 0, 0), .9)):
                c.save(); c.scale(1, ry / rx); c.drawCircle(0, 0, rx, skia.Paint(Dither=True, Shader=skia.GradientShader.MakeRadial((0, 0), rx, [C(cor, f * a), C(cor, 0)]))); c.restore()
        if espelha: c.scale(-1, 1)
        c.scale(e, e); c.translate(-xc, -y1)
        c.drawImage(im, 0, 0, SO, skia.Paint(Alphaf=a, ImageFilter=skia.ImageFilters.DropShadow(0, 10, 22, 22, C((0, 0, 0), .8)))); c.restore()
    return z, d, None
def balao(s, x, y, ang, t0, t=60, z=-140, vem=(0, 90)):
    p, b = tin(s, 'po', t); w, h = b.width() + 76, t * 1.75; r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), 26, 26)
    def d(c, tt, al):
        k = out(tt - t0, .4); a = al * cl((tt - t0) / .1)
        if a <= 0: return
        c.save(); c.translate(x + vem[0] * (1 - k), y + vem[1] * (1 - k) + 5 * np.sin(tt * 1.7 + x)); c.rotate(ang + 10 * (1 - k)); e = .6 + .4 * k; c.scale(e, e)
        c.drawRRect(r, skia.Paint(AntiAlias=True, Color=C((0, 0, 0), .75 * a), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 22)))
        c.drawRRect(r, skia.Paint(AntiAlias=True, Color=C(OFF, a))); c.translate(-b.centerX(), t * .35); c.drawPath(p, skia.Paint(AntiAlias=True, Color=C(ESC, a))); c.restore()
    return z, d, (x - w / 2, y - h / 2, x + w / 2, y + h / 2)
def linha(s, y, t0, t=62):
    p, b = tin(s, 'po', t)
    def d(c, tt, al):
        k = out(tt - t0, .4) if t0 > 0 else 1; a = al * (cl((tt - t0) / .15) if t0 > 0 else 1)
        if a <= 0: return
        c.save(); c.translate(CX - b.centerX(), y + 46 * (1 - k))
        c.drawPath(p, skia.Paint(AntiAlias=True, Color=C((0, 0, 0), .8 * a), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 10)))
        c.drawPath(p, skia.Paint(AntiAlias=True, Color=C(OFF, a))); c.restore()
    return 'txt', d, (CX - b.width() / 2, y + b.top(), CX + b.width() / 2, y + b.bottom())
def veu(y0=1330, y1=1560):
    def d(c, t, al): c.drawRect(skia.Rect(-400, y0, W + 400, H + 600), skia.Paint(Dither=True, Shader=skia.GradientShader.MakeLinear([(0, y0), (0, y1)], [C((7, 7, 8), 0), C((7, 7, 8), al)])))
    return -1, d, None

INI = [0, 3.1, 8.45, 10.2, 13.1, 18.05, 23.85, 29.5, DUR]     # começo de cada cena, casado com a voz (fonte/voz.py)
CENAS = [
 [gigante('BARULHO', 456, 2.2, modo='treme'), pessoa('encolhida', 490, 1490, 820, -1), linha('Na crise do borderline,', 318, 0), linha('o conselho vira', 396, 1.4)],
 [gigante('CERTO', 374, 7.5), pessoa('conselho', 560, 1900, 1210, 2.8, vem=(0, 260), chao=False), veu(), balao('Respira.', 226, 1010, -5, 3.25), balao('Isso passa.', 262, 1190, 4, 4.28), balao('Amanhã você vê.', 372, 1400, -3, 5.52, 56), linha('Você pode até falar tudo', 318, 6.7)],
 [gigante('CRESCE', 374, 8.9, modo='cresce'), pessoa('crise', 502, 1960, 1370, 8.15, chao=False, vem=(0, 260)), veu(), balao('Respira.', 226, 1190, -5, 8.45), balao('Isso passa.', 722, 1300, 4, 8.55), balao('Amanhã você vê.', 400, 1445, -3, 8.65, 56), linha('e a crise', 318, 8.4)],
 [gigante('SOLUÇÃO', 456, 12.12), pessoa('encolhida', 600, 1500, 700, 9.9, desl=2.2), balao('Respira.', 206, 1010, -7, 10.6, 50), balao('Isso passa.', 236, 1150, 4, 11.0, 50), balao('Amanhã você vê.', 308, 1290, -4, 11.4, 48), linha('Nessa hora, a cabeça', 318, 10.25), linha('não tem espaço para a', 396, 10.95)],
 [gigante('PERTO', 374, 14.39), pessoa('encolhida', 735, 1376, 600, 12.8, espelha=True, desl=1), pessoa('perto', 272, 1376, 680, 13.2, vem=(-520, 0), z=-30), linha('Então, só senta ali', 318, 13.15), linha('Fala pouco e devagar.', 1452, 15.25, 56), linha('Estou aqui.', 1518, 17.15, 56)],
 [gigante('DEPOIS', 374, 19.47), pessoa('depois', 502, 1352, 684, 17.75, vem=(0, 200)), linha('O conselho tem hora:', 318, 18.2), linha('Com a respiração de volta,', 1452, 20.68, 52), linha('a mesma frase chega diferente.', 1520, 22.1, 52)],
 [gigante('SAIA', 374, 25.28, 540), gigante('192', 1000, 28.38, 540), linha('Se houver agressão,', 318, 23.95), linha('e se proteja.', 800, 25.68), linha('Risco de vida: SAMU', 950, 26.8), linha('Para conversar: CVV 188', 1500, 27.2, 56)],
 [gigante('LADO', 456, 32.02), pessoa('encolhida', 735, 1500, 590, 29.2, espelha=True, desl=3), pessoa('perto', 272, 1500, 670, 29.2, desl=3, z=-30), linha('Se a crise é sua, manda', 318, 29.7), linha('pra quem senta do seu', 396, 31.2)],
]
D, FO, TR = 1700., 1000., .80                            # distância entre cenas, lente, duração da passagem
def camera(t):
    i = 0
    while i < len(CENAS) - 1 and t >= INI[i + 1] - .22 + TR: i += 1
    z = i * D
    if i < len(CENAS) - 1: z += D * bez(cl((t - INI[i + 1] + .22) / TR))
    return z
def deriva(i, t): return 42 * cl((t - INI[i]) / (INI[i + 1] - INI[i]))    # aproximação lenta e contínua
PONTOS = [(x, y) for y in range(-20, H + 60, 40) for x in range(-20, W + 60, 40)]
def cena(c, t):
    c.clear(C((7, 7, 8))); z = camera(t)
    c.drawPaint(skia.Paint(Dither=True, Shader=skia.GradientShader.MakeRadial((CX, CY), 950, [C((170, 215, 140), .085), C((170, 215, 140), 0)])))
    f = (z / D * .5) % 1; e = 1 + f * .0 + .03 * np.sin(z / D * np.pi) ** 2      # pontinhos respiram na passagem
    c.save(); c.translate(CX, CY); c.scale(e, e); c.translate(-CX, -CY)
    c.drawPoints(skia.Canvas.kPoints_PointMode, [skia.Point(*p) for p in PONTOS], skia.Paint(AntiAlias=True, Color=C(OFF, .12), StrokeWidth=3.4, StrokeCap=skia.Paint.kRound_Cap)); c.restore()
    for i in reversed(range(len(CENAS))):
        if abs(i * D - z) > D * 1.05: continue
        for zl, des, _ in CENAS[i]:
            txt = zl == 'txt'; zz = -40 if txt else zl
            # escala 1 no repouso; a deriva e o travelling afastam as camadas umas das outras
            dist = FO + zz + i * D - z - (0 if txt else deriva(i, t)); ref = FO + zz
            if dist < 150: continue
            al = cl((dist - 200) / 260) * cl((2640 - dist) / 480)
            if al <= .003: continue
            s = ref / dist; c.save(); c.translate(CX, CY); c.scale(s, s); c.translate(-CX, -CY); des(c, t, al); c.restore()
def render(t):
    s = skia.Surface(W, H); d = 1 / FPS
    v = abs(camera(t + d / 2) - camera(t - d / 2)); n = 14 if v > 60 else 6 if v > 12 else 1    # borrão de movimento só na passagem
    ac = None
    for k in range(n):
        s2 = s; cena(s2.getCanvas(), t + (k / n) * d * .6 if n > 1 else t); a = s2.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3]
        if n == 1: return a
        ac = a.astype(np.uint16) if ac is None else ac + a
    return (ac // n).astype(np.uint8)
if __name__ == '__main__':
    for i, cn in enumerate(CENAS):
        for _, _, r in cn:
            if r and (r[0] < ML or r[2] > MR or r[1] < YT or r[3] > YB): print('fora da área, cena', i, [round(v) for v in r])
    saida = sys.argv[2]; a, b = int(sys.argv[3]), int(sys.argv[4])
    if len(sys.argv) > 5:
        from PIL import Image
        for q in sys.argv[5:]: Image.fromarray(render(float(q))).save(f'{saida}_{float(q):05.2f}.png')
    else:
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'fast', '-crf', '14', '-threads', '1', '-pix_fmt', 'yuv420p', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', saida], stdin=subprocess.PIPE)
        for q in range(a, b): p.stdin.write(render(q / FPS).tobytes())
        p.stdin.close(); p.wait()
