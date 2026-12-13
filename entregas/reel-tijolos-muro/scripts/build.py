#!/usr/bin/env python3
"""Compositor do Reel Tijolos e muro. Uso: build.py preview f1,f2,... | build.py full"""
import subprocess, json, sys, os, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = '/tmp/claude-0/s/761547875741/scratchpad/reel'
W, H, FPS = 1080, 1920, 30
CUT_A, CUT_B = 1032, 1042          # quadros da fonte removidos [34,400 s, 34,733 s)
END_SRC = 1380                      # fim em 46,0 s da fonte
DROP = CUT_B - CUT_A
NOUT = END_SRC - DROP               # 1370 quadros = 45,667 s
SAFE = dict(l=87, r=950, t=231, b=1536)   # 8% lados (12% à direita, regra da memória), 12% topo, 20% embaixo

F_CAP = f'{ROOT}/fonts/Poppins-SemiBold.ttf'
F_BIG = f'{ROOT}/fonts/ArchivoBlack-Regular.ttf'
CAP_SIZE, CAP_LH, CAP_MAXW = 52, 64, 790
Y_FACE, Y_BRICK = 1306, 1484
RED = (204, 0, 0)

def tout(ts):
    return ts if ts < CUT_A / FPS else ts - DROP / FPS
def fo(ts):
    return int(round(tout(ts) * FPS))
def src_of(i):
    return i if i < CUT_A else i + DROP

# ---------------------------------------------------------------- B-rolls
# (nome, quadro inicial de saída, quadro final exclusivo, fonte, posição da legenda)
INS = [
    dict(name='arrasto',  a=277,  b=352,  src='b_c695', ycap=Y_FACE),
    dict(name='tijolo1',  a=468,  b=514,  src='b_ee33', ycap=Y_BRICK),
    dict(name='queda',    a=790,  b=866,  src='b_1058', ycap=Y_BRICK),
    dict(name='acumula',  a=966,  b=1050, src='b_ee33', ycap=Y_BRICK),
    dict(name='muro',     a=1050, b=1131, src='b_5cfd', ycap=Y_BRICK),
]
def ins_src_frame(ins, k):
    n = ins['name']
    if n == 'arrasto': return 3 + k
    if n == 'tijolo1': return k
    if n == 'queda':   return (k * 6) // 27 if k < 27 else 6 + (k - 27)
    if n == 'acumula': return 58 + k
    if n == 'muro':    return 2 * k if k < 65 else min(144, 130 + (k - 65))
def ins_at(i):
    for ins in INS:
        if ins['a'] <= i < ins['b']:
            return ins
    return None

_cache = {}
def load_clip(name):
    if name in _cache: return _cache[name]
    cap = cv2.VideoCapture(f'{ROOT}/src/{name}.mp4'); fr = []
    while True:
        ok, f = cap.read()
        if not ok: break
        fr.append(cv2.cvtColor(f, cv2.COLOR_BGR2RGB))
        if name == 'b_c695' and len(fr) > 90: break
    _cache[name] = fr
    return fr

def grade(img, bright=-6, contrast=1.05, sat=0.94):
    f = img.astype(np.float32)
    f = (f - 128) * contrast + 128 + bright
    g = f.mean(axis=2, keepdims=True)
    f = g + (f - g) * sat
    return np.clip(f, 0, 255).astype(np.uint8)

def cover(img, zoom=1.0, cx=0.5, cy=0.5):
    """Escala e recorta para 1080x1920 sem barras; zoom extra em torno de (cx, cy) da imagem."""
    h, w = img.shape[:2]
    s = max(W / w, H / h) * zoom
    cw, ch = W / s, H / s
    x0 = min(max(cx * w - cw / 2, 0), w - cw); y0 = min(max(cy * h - ch / 2, 0), h - ch)
    M = np.array([[s, 0, -x0 * s], [0, s, -y0 * s]], dtype=np.float32)
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)

def sharpen(img, amt=0.35, sigma=1.3):
    bl = cv2.GaussianBlur(img, (0, 0), sigma)
    return cv2.addWeighted(img, 1 + amt, bl, -amt, 0)

def broll_frame(ins, i):
    k = i - ins['a']; n = ins['b'] - ins['a']; p = k / max(1, n - 1)
    src = load_clip(ins['src'])[ins_src_frame(ins, k)]
    nm = ins['name']
    if nm == 'arrasto':
        img = cover(src, zoom=1.24 + 0.08 * p, cx=0.41, cy=0.487)
        img = sharpen(img, 0.25, 1.2)
    elif nm == 'muro':
        img = sharpen(cover(src, zoom=1.0), 0.45, 1.6)
    else:
        img = sharpen(cover(src, zoom=1.0 + 0.035 * p, cx=0.5, cy=0.55), 0.45, 1.6)
    return grade(img)

# ---------------------------------------------------------------- zoom leve na fala
CUTS_SRC = [0, 125, 187, 235, 277, 383, 514, 681, 790, 866, 966, 1089, 1141, 1200, 1313, 1386]
ZOOMS = {6: (1.00, 1.05), 9: (1.00, 1.05)}       # tomada 7 (tese) e tomada 10 (não leva embora): aproximação lenta
ZO = (0.5, 0.40)
def take_of(sf):
    for k in range(len(CUTS_SRC) - 1):
        if CUTS_SRC[k] <= sf < CUTS_SRC[k + 1]: return k
    return len(CUTS_SRC) - 2
def zoom_at(sf):
    k = take_of(sf)
    if k not in ZOOMS: return 1.0
    a, b = CUTS_SRC[k], CUTS_SRC[k + 1]; p = (sf - a) / max(1, b - a - 1)
    z0, z1 = ZOOMS[k]
    return z0 + (z1 - z0) * p
def face_frame(src_img, sf):
    z = zoom_at(sf); h, w = src_img.shape[:2]
    s = (W / w) * z
    cw, ch = W / s, H / s
    x0 = ZO[0] * w - cw * ZO[0]; y0 = ZO[1] * h - ch * ZO[1]
    M = np.array([[s, 0, -x0 * s], [0, s, -y0 * s]], dtype=np.float32)
    img = cv2.warpAffine(src_img, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
    return sharpen(img, 0.30, 1.4)
def map_face_y(yfrac, sf):
    z = zoom_at(sf)
    return (ZO[1] + (yfrac - ZO[1]) * z) * H

# ---------------------------------------------------------------- texto
def font(path, size): return ImageFont.truetype(path, size)
def render_text(txt, fnt, fill=(255, 255, 255), stroke=2, shadow_blur=6, shadow_alpha=150, shadow_dy=3, pad=28):
    """Devolve sprite RGBA e o deslocamento (ox, oy) do ponto de origem do texto dentro do sprite."""
    l, t, r, b = fnt.getbbox(txt, stroke_width=stroke)
    w, h = r - l + 2 * pad, b - t + 2 * pad
    base = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    sh = Image.new('L', (w, h), 0)
    ImageDraw.Draw(sh).text((pad - l, pad - t + shadow_dy), txt, font=fnt, fill=shadow_alpha, stroke_width=stroke, stroke_fill=shadow_alpha)
    sh = sh.filter(ImageFilter.GaussianBlur(shadow_blur))
    base.paste(Image.new('RGBA', (w, h), (0, 0, 0, 255)), (0, 0), sh)
    top = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(top).text((pad - l, pad - t), txt, font=fnt, fill=fill + (255,), stroke_width=stroke, stroke_fill=(0, 0, 0, 255))
    base = Image.alpha_composite(base, top)
    return np.array(base), pad - l, pad - t

def blit(frame, spr, x, y, alpha=1.0, ink=None):
    """Compoe sprite RGBA em frame RGB (x, y = canto superior esquerdo). Registra a tinta para medir a área segura."""
    x, y = int(round(x)), int(round(y)); h, w = spr.shape[:2]
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    if x1 <= x0 or y1 <= y0: return
    s = spr[y0 - y:y1 - y, x0 - x:x1 - x]
    a = (s[..., 3:4].astype(np.float32) / 255.0) * alpha
    roi = frame[y0:y1, x0:x1].astype(np.float32)
    frame[y0:y1, x0:x1] = (roi * (1 - a) + s[..., :3].astype(np.float32) * a).astype(np.uint8)
    if ink is not None:
        # tinta = letra e contorno (sombra difusa fica fora da medida): cor não preta ou alfa cheio
        m = (s[..., 3] > 200) & (alpha > 0.5)
        if m.any():
            ys, xs = np.where(m)
            ink.append((x0 + xs.min(), y0 + ys.min(), x0 + xs.max(), y0 + ys.max()))

def scale_sprite(spr, sc):
    if abs(sc - 1) < 1e-3: return spr
    h, w = spr.shape[:2]
    return cv2.resize(spr, (max(1, int(round(w * sc))), max(1, int(round(h * sc)))), interpolation=cv2.INTER_LINEAR)

# ---------------------------------------------------------------- palavras e blocos
words = [w for s in json.load(open(f'{ROOT}/work/words_medium.json')) for w in s['words']]
def norm(s): return ''.join(c for c in s.lower() if c.isalnum())
# correções de transcrição conferidas no segundo modelo e por trecho
fixed = []
for w in words:
    t = w['w'].strip()
    if abs(w['s'] - 2.70) < 0.01 and norm(t) == 'o': continue            # tudo que você fez
    if abs(w['s'] - 39.36) < 0.01 and norm(t) == 'um': t = 'o'            # e o impulso
    if abs(w['s'] - 44.32) < 0.01 and norm(t) == 'para': t = 'pra'        # pra quem acha
    fixed.append(dict(t=t, s=w['s'], e=w['e']))
words = fixed

BLOCKS = [
    ("A crise vem", 'cap'), ("e às vezes|acaba com tudo", 'cap'), ("e você pensa que", 'cap'),
    ("tudo que você fez", 'cap'), ("não adiantou de nada.", 'cap'),
    ("ADIANTOU", 'big'),
    ("só que você ainda", 'cap'), ("não consegue ver.", 'cap'),
    ("Então faz uma coisa hoje.", 'cap'), ("Pega uma coisa pequena,", 'cap'),
    ("talvez que você nem precise", 'cap'), ("fazer com tanta urgência.", 'cap'), ("E faz.", 'cap'),
    ("Toda vez que você aguenta", 'cap'), ("uma frustração dessas,", 'cap'), ("você assenta um tijolo.", 'cap'),
    ("Frustração que|é atravessada", 'cap'),
    ("VIRA|AUTOESTIMA", 'big'),
    ("e é daí que", 'cap'), ("quem tem borderline", 'cap'), ("tem autonomia.", 'cap'),
    ("O problema é que", 'cap'), ("um ou dois tijolos", 'cap'), ("parecem não adiantar|de nada,", 'cap'),
    ("porque a crise passa", 'cap'), ("e chuta todos para o lado,", 'cap'),
    ("mas ela", 'cap'),
    ("NÃO LEVA|EMBORA", 'big'),
    ("o que você|aprendeu a aguentar.", 'cap'),
    ("E os tijolos continuam", 'cap'), ("se acumulando, até que", 'cap'),
    ("VIRAM|UM MURO", 'big'),
    ("Esse muro", 'cap'), ("não te separa das pessoas.", 'cap'),
    ("Ele fica entre você", 'cap'), ("e o impulso,", 'cap'),
    ("te dá tempo", 'cap'), ("entre pensar e agir", 'cap'), ("e te mostra como", 'cap'), ("colocar limites.", 'cap'),
    ("Manda esse vídeo", 'cap'), ("pra quem acha que", 'cap'), ("já tentou de tudo.", 'cap'),
]
BIG_SIZE = {"ADIANTOU": 118, "VIRA|AUTOESTIMA": 96, "NÃO LEVA|EMBORA": 112, "VIRAM|UM MURO": 112}

fc, fb = font(F_CAP, CAP_SIZE), None
blocks = []; wi = 0
for txt, kind in BLOCKS:
    lines = txt.split('|'); toks = [t for ln in lines for t in ln.split()]
    ws = words[wi:wi + len(toks)]
    for tk, w in zip(toks, ws):
        assert norm(tk) == norm(w['t']), (tk, w)
    wi += len(toks)
    blocks.append(dict(txt=txt, kind=kind, lines=[ln.split() for ln in lines], ws=ws,
                       t0=tout(ws[0]['s']), t1=tout(ws[-1]['e'])))
assert wi == len(words), (wi, len(words))

# tempos de exibição (em quadros de saída)
bounds = sorted({x for ins in INS for x in (ins['a'], ins['b'])})
for n, b in enumerate(blocks):
    b['fa'] = max(0, int(round(b['t0'] * FPS)) - 1)
    if b['kind'] == 'big' and b['txt'] == 'ADIANTOU': b['fa'] = 125          # entra no corte dele, 2 quadros antes da fala
    if b['txt'] == 'VIRAM|UM MURO': b['fa'] = 1050                            # entra junto com a imagem do muro
blocks[0]['fa'] = 0
for n, b in enumerate(blocks):
    nxt = blocks[n + 1]['fa'] if n + 1 < len(blocks) else NOUT
    end = int(round(b['t1'] * FPS))
    b['fb'] = nxt if nxt - end <= 14 else end + 8
    if b['kind'] == 'big': b['fb'] = min(nxt, end + 3)
    for x in bounds:                                    # bloco não atravessa troca de imagem
        if b['fa'] < x < b['fb']: b['fb'] = x
    ins = ins_at(b['fa'])
    b['ins'] = ins['name'] if ins else None
    b['y'] = ins['ycap'] if ins else Y_FACE
blocks[-1]['fb'] = NOUT

TITLE_A, TITLE_B = 0, 125       # título fixo do quadro 0 até o primeiro corte dele (4,17 s)
Y_T1_CAP = 1418                 # legenda durante o título

def layout_cap(b):
    """Sprites por palavra, já na posição final (linha centralizada)."""
    items = []; nl = len(b['lines']); yc = b['y']
    if b['fa'] < TITLE_B and b['ins'] is None: yc = Y_T1_CAP
    sp = fc.getlength(' ')
    wsi = 0
    for li, ln in enumerate(b['lines']):
        widths = [fc.getlength(t) for t in ln]
        tot = sum(widths) + sp * (len(ln) - 1)
        assert tot <= CAP_MAXW + 1, (b['txt'], tot)
        x = W / 2 - tot / 2
        ybase = yc + (li - (nl - 1) / 2) * CAP_LH
        for t, wd in zip(ln, widths):
            spr, ox, oy = render_text(t, fc)
            asc = fc.getbbox('Hg')
            items.append(dict(spr=spr, x=x - ox, y=ybase - CAP_SIZE * 0.62 - oy + 0, w=b['ws'][wsi]))
            x += wd + sp; wsi += 1
    b['items'] = items
    b['linew'] = max(sum(fc.getlength(t) for t in ln) + sp * (len(ln) - 1) for ln in b['lines'])

def layout_big(b):
    size = BIG_SIZE[b['txt']]; f = font(F_BIG, size); lh = int(size * 1.04)
    lines = [' '.join(ln) for ln in b['lines']]
    ws = [f.getlength(t) for t in lines]; bw = int(max(ws)) + 80; bh = lh * len(lines) + 80
    canvas = np.zeros((bh, bw, 4), np.uint8)
    for li, (t, wd) in enumerate(zip(lines, ws)):
        spr, ox, oy = render_text(t, f, stroke=3, shadow_blur=12, shadow_alpha=170, shadow_dy=5, pad=34)
        x = int(bw / 2 - wd / 2 - ox); y = int(40 + li * lh + size * 0.16 - oy)
        h, w = spr.shape[:2]
        x0, y0 = max(x, 0), max(y, 0); x1, y1 = min(x + w, bw), min(y + h, bh)
        s = spr[y0 - y:y1 - y, x0 - x:x1 - x].astype(np.float32); d = canvas[y0:y1, x0:x1].astype(np.float32)
        a = s[..., 3:4] / 255
        d[..., :3] = d[..., :3] * (1 - a) + s[..., :3] * a
        d[..., 3:4] = np.maximum(d[..., 3:4], s[..., 3:4])
        canvas[y0:y1, x0:x1] = d.astype(np.uint8)
    b['spr'] = canvas; b['maxw'] = max(ws)
    b['yc'] = 1330

for b in blocks:
    (layout_cap if b['kind'] == 'cap' else layout_big)(b)

# título fixo: etiqueta BORDERLINE (branco sobre vermelho) + DEPOIS DA CRISE
def make_title():
    f1, f2 = font(F_BIG, 50), font(F_BIG, 74)
    t1, t2 = "BORDERLINE", "DEPOIS DA CRISE"
    w1, w2 = f1.getlength(t1), f2.getlength(t2)
    padx, bandh = 26, 78
    bw = int(max(w1 + 2 * padx, w2)) + 80; bh = 60 + bandh + 16 + 96 + 40
    img = Image.new('RGBA', (bw, bh), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    # sombra suave da faixa
    sh = Image.new('L', (bw, bh), 0); ds = ImageDraw.Draw(sh)
    bx0 = bw / 2 - (w1 + 2 * padx) / 2; by0 = 40
    ds.rounded_rectangle([bx0, by0 + 4, bx0 + w1 + 2 * padx, by0 + bandh + 4], radius=10, fill=120)
    sh = sh.filter(ImageFilter.GaussianBlur(10)); img.paste(Image.new('RGBA', (bw, bh), (0, 0, 0, 255)), (0, 0), sh)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([bx0, by0, bx0 + w1 + 2 * padx, by0 + bandh], radius=10, fill=RED + (255,))
    l, t, r, b_ = f1.getbbox(t1)
    d.text((bw / 2 - w1 / 2, by0 + bandh / 2 - (t + b_) / 2), t1, font=f1, fill=(255, 255, 255, 255))
    arr = np.array(img)
    spr, ox, oy = render_text(t2, f2, stroke=3, shadow_blur=12, shadow_alpha=170, shadow_dy=5, pad=34)
    x = int(bw / 2 - w2 / 2 - ox); y = int(by0 + bandh + 14 + 74 * 0.16 - oy)
    h, w = spr.shape[:2]
    x0, y0 = max(x, 0), max(y, 0); x1, y1 = min(x + w, bw), min(y + h, bh)
    s = spr[y0 - y:y1 - y, x0 - x:x1 - x].astype(np.float32); dd = arr[y0:y1, x0:x1].astype(np.float32)
    a = s[..., 3:4] / 255
    dd[..., :3] = dd[..., :3] * (1 - a) + s[..., :3] * a; dd[..., 3:4] = np.maximum(dd[..., 3:4], s[..., 3:4])
    arr[y0:y1, x0:x1] = dd.astype(np.uint8)
    return arr
TITLE = make_title(); TITLE_YC = 1262

def ease_out(p): return 1 - (1 - p) ** 3

def draw_overlays(frame, i, ink):
    # título
    if TITLE_A <= i < TITLE_B:
        left = TITLE_B - i
        a = 1.0 if left > 4 else left / 5.0
        sc = 1.0 if left > 4 else 0.96 + 0.04 * (left / 5.0)
        spr = scale_sprite(TITLE, sc); h, w = spr.shape[:2]
        blit(frame, spr, W / 2 - w / 2, TITLE_YC - h / 2, a, ink)
    for b in blocks:
        if not (b['fa'] <= i < b['fb']): continue
        if b['kind'] == 'big':
            k = i - b['fa']; left = b['fb'] - i
            p = min(1, (k + 1) / 5); sc = 1.10 - 0.10 * ease_out(p); a = min(1, (k + 1) / 3)
            if left <= 2: a *= left / 3.0 + 0.33; sc *= 0.985
            spr = scale_sprite(b['spr'], sc); h, w = spr.shape[:2]
            blit(frame, spr, W / 2 - w / 2, b['yc'] - h / 2, a, ink)
        else:
            for it in b['items']:
                wf = max(b['fa'], int(round(tout(it['w']['s']) * FPS)) - 1)
                if b is blocks[0]: wf = 0
                if i < wf: continue
                k = i - wf; p = min(1, (k + 1) / 3)
                blit(frame, it['spr'], it['x'], it['y'] + 10 * (1 - ease_out(p)), 0.35 + 0.65 * p, ink)

# ---------------------------------------------------------------- render
def a_roll_reader():
    cmd = ['ffmpeg', '-v', 'error', '-i', f'{ROOT}/src/fala.mp4', '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    return subprocess.Popen(cmd, stdout=subprocess.PIPE, bufsize=10 ** 8)

def compose(i, src_img):
    ins = ins_at(i)
    frame = broll_frame(ins, i) if ins else face_frame(src_img, src_of(i))
    ink = []
    draw_overlays(frame, i, ink)
    if i >= NOUT - 3:                                   # fade curto para preto no fim
        frame = (frame.astype(np.float32) * ((NOUT - 1 - i) / 3.0)).astype(np.uint8)
    return frame, ink

def main():
    mode = sys.argv[1]
    want = None
    if mode == 'preview':
        want = sorted(int(x) for x in sys.argv[2].split(','))
    face = json.load(open(f'{ROOT}/work/face.json'))
    rd = a_roll_reader(); fsz = 720 * 1280 * 3
    enc = None
    if mode == 'full':
        out = sys.argv[2]
        enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                                '-i', f'{ROOT}/work/mix.wav',
                                '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
                                '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                                '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    report = dict(viol=[], minl=W, maxr=0, mint=H, maxb=0, mouth=[], chin=[])
    sf = -1
    for i in range(NOUT):
        need = src_of(i)
        img = None
        while sf < need:
            buf = rd.stdout.read(fsz); sf += 1
        img = np.frombuffer(buf, np.uint8).reshape(1280, 720, 3)
        if want is not None and i not in want:
            if i > want[-1]: break
            continue
        frame, ink = compose(i, img)
        if ink:
            l = min(k[0] for k in ink); t = min(k[1] for k in ink); r = max(k[2] for k in ink); b = max(k[3] for k in ink)
            report['minl'] = min(report['minl'], l); report['maxr'] = max(report['maxr'], r)
            report['mint'] = min(report['mint'], t); report['maxb'] = max(report['maxb'], b)
            if l < SAFE['l'] or r > SAFE['r'] or t < SAFE['t'] or b > SAFE['b']:
                report['viol'].append((i, int(l), int(t), int(r), int(b)))
            if ins_at(i) is None:
                fr = face[src_of(i)]
                if 'chin' in fr:
                    lip = map_face_y(fr['lower_lip'][1], src_of(i)); chin = map_face_y(fr['chin'][1], src_of(i))
                    if t < lip + 30: report['mouth'].append((i, int(t), int(lip)))
                    if t < chin: report['chin'].append((i, int(t), int(chin)))
        if enc: enc.stdin.write(frame.tobytes())
        if want is not None:
            Image.fromarray(frame).save(f'{ROOT}/frames/pv_{i:04d}.png')
    rd.kill()
    if enc:
        enc.stdin.close(); enc.wait()
    print('quadros', NOUT, 'duracao', NOUT / FPS)
    print('tinta: esquerda min', report['minl'], 'direita max', report['maxr'], 'topo min', report['mint'], 'base max', report['maxb'])
    print('fora da area segura:', len(report['viol']), report['viol'][:8])
    print('texto a menos de 30 px da boca:', len(report['mouth']), report['mouth'][:8])
    print('texto acima do queixo (ponto do queixo):', len(report['chin']), report['chin'][:12])
    json.dump([dict(txt=b['txt'], kind=b['kind'], fa=b['fa'], fb=b['fb'], ins=b['ins']) for b in blocks], open(f'{ROOT}/work/blocks.json', 'w'), ensure_ascii=False, indent=1)

if __name__ == '__main__':
    main()
