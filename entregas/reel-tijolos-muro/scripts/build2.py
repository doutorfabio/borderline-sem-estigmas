#!/usr/bin/env python3
"""Compositor v2 do Reel Tijolos e muro: cortes colados na fala e legenda cinética.
Uso: build2.py preview f1,f2,... | build2.py full saida.mp4"""
import subprocess, json, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = '/tmp/claude-0/s/761547875741/scratchpad/reel'
sys.path.insert(0, f'{ROOT}/scripts')
import timeline as TL

W, H, FPS = 1080, 1920, 30
NOUT = TL.NOUT
SAFE = dict(l=87, r=950, t=231, b=1536)      # 8% à esquerda, 12% à direita e no topo, 20% embaixo
F_BASE = f'{ROOT}/fonts/Poppins-ExtraBold.ttf'
F_BIG = f'{ROOT}/fonts/ArchivoBlack-Regular.ttf'
BASE, LH_BASE, HI, LH_HI, MAXW = 66, 86, 80, 118, 790
Y_FACE, Y_TITLE_CAP, Y_BRICK = 1345, 1478, 1468
RED = (204, 0, 0)

# ---------------------------------------------------------------- B-rolls
INS = [dict(name=n, a=a, b=b, src=s, ycap=y) for n, s, y in (
    ('arrasto', 'b_c695', Y_FACE), ('tijolo1', 'b_ee33', Y_BRICK), ('queda', 'b_1058', Y_BRICK),
    ('acumula', 'b_ee33', Y_BRICK), ('muro', 'b_5cfd', Y_BRICK)) for a, b in [TL.INS[n]]]
K_CHUTA = TL.fo(836) - TL.INS['queda'][0]                   # quadro do toque da mão dentro do trecho
def ins_src_frame(ins, k):
    n = ins['name']; N = ins['b'] - ins['a']
    if n == 'arrasto': return 3 + k
    if n == 'tijolo1': return k * 17 / 18 if k <= 18 else 17 + (k - 18)   # o tijolo assenta (quadro 17) na sílaba forte de assenta
    if n == 'queda':
        k0 = K_CHUTA - 15                                   # daqui em diante velocidade normal; toque no quadro 21
        return 6 + (k - k0) if k >= k0 else 5.99 * k / k0
    if n == 'acumula':                                      # segundo e terceiro tijolos assentam nos tempos 1 e 4 da subida da música
        return 82 + (k - 16) * 52 / 48 if k <= 64 else 134 + (k - 64) * 10 / 16
    if n == 'muro': return 144 * (1 - (1 - k / (N - 1)) ** 1.7)
def ins_at(i):
    for ins in INS:
        if ins['a'] <= i < ins['b']: return ins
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
def clip_frame(name, f):
    fr = load_clip(name); f = min(max(f, 0), len(fr) - 1)
    i0 = int(np.floor(f)); t = f - i0
    if t < 0.02 or i0 + 1 >= len(fr): return fr[i0]
    return cv2.addWeighted(fr[i0], 1 - t, fr[i0 + 1], t, 0)

def grade(img, bright=-6, contrast=1.05, sat=0.94):
    f = img.astype(np.float32)
    f = (f - 128) * contrast + 128 + bright
    g = f.mean(axis=2, keepdims=True)
    f = g + (f - g) * sat
    return np.clip(f, 0, 255).astype(np.uint8)
def cover(img, zoom=1.0, cx=0.5, cy=0.5):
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
    src = clip_frame(ins['src'], ins_src_frame(ins, k)); nm = ins['name']
    if nm == 'arrasto': img = sharpen(cover(src, zoom=1.24 + 0.08 * p, cx=0.41, cy=0.487), 0.25, 1.2)
    elif nm == 'muro': img = sharpen(cover(src, zoom=1.0), 0.45, 1.6)
    else: img = sharpen(cover(src, zoom=1.0 + 0.035 * p, cx=0.5, cy=0.55), 0.45, 1.6)
    return grade(img)

# ---------------------------------------------------------------- zoom na fala (um valor por tomada dele)
CUTS = TL.CUTS_SRC
ZOOMS = {1: (1.07, 1.07), 3: (1.05, 1.05), 4: (1.10, 1.10), 6: (1.00, 1.06), 7: (1.04, 1.04), 9: (1.02, 1.08),
         12: (1.05, 1.05), 14: (1.07, 1.07)}
ZO = (0.5, 0.40)
def take_of(sf):
    for k in range(len(CUTS) - 1):
        if CUTS[k] <= sf < CUTS[k + 1]: return k
    return len(CUTS) - 2
def zoom_at(sf):
    k = take_of(sf)
    if k not in ZOOMS: return 1.0
    a, b = CUTS[k], CUTS[k + 1]; p = (sf - a) / max(1, b - a - 1); z0, z1 = ZOOMS[k]
    return z0 + (z1 - z0) * p
def face_frame(src_img, sf):
    z = zoom_at(sf); h, w = src_img.shape[:2]; s = (W / w) * z
    cw, ch = W / s, H / s
    x0 = ZO[0] * w - cw * ZO[0]; y0 = ZO[1] * h - ch * ZO[1]
    M = np.array([[s, 0, -x0 * s], [0, s, -y0 * s]], dtype=np.float32)
    return sharpen(cv2.warpAffine(src_img, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE), 0.30, 1.4)
def map_face_y(yfrac, sf): return (ZO[1] + (yfrac - ZO[1]) * zoom_at(sf)) * H

# ---------------------------------------------------------------- texto
def font(path, size): return ImageFont.truetype(path, int(round(size)))
def render_text(txt, fnt, fill=(255, 255, 255), stroke=3, shadow_blur=7, shadow_alpha=165, shadow_dy=4, pad=30):
    l, t, r, b = fnt.getbbox(txt, stroke_width=stroke)
    w, h = r - l + 2 * pad, b - t + 2 * pad
    base = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    sh = Image.new('L', (w, h), 0)
    ImageDraw.Draw(sh).text((pad - l, pad - t + shadow_dy), txt, font=fnt, fill=shadow_alpha, stroke_width=stroke, stroke_fill=shadow_alpha)
    sh = sh.filter(ImageFilter.GaussianBlur(shadow_blur))
    base.paste(Image.new('RGBA', (w, h), (0, 0, 0, 255)), (0, 0), sh)
    top = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(top).text((pad - l, pad - t), txt, font=fnt, fill=fill + (255,), stroke_width=stroke, stroke_fill=(0, 0, 0, 255))
    return np.array(Image.alpha_composite(base, top)), pad - l, pad - t
def render_band(txt, fnt, size):
    """Tarja vermelha de canto arredondado com texto branco. Devolve sprite e (largura, altura) da tarja."""
    l, t, r, b = fnt.getbbox(txt); hl, ht, hr, hb = fnt.getbbox('H')
    padx = int(size * 0.30); bh = int(size * 1.22); bw = int(r - l + 2 * padx); m = 26
    img = Image.new('RGBA', (bw + 2 * m, bh + 2 * m), (0, 0, 0, 0))
    sh = Image.new('L', img.size, 0)
    ImageDraw.Draw(sh).rounded_rectangle([m, m + 5, m + bw, m + bh + 5], radius=int(size * 0.14), fill=130)
    sh = sh.filter(ImageFilter.GaussianBlur(9)); img.paste(Image.new('RGBA', img.size, (0, 0, 0, 255)), (0, 0), sh)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([m, m, m + bw, m + bh], radius=int(size * 0.14), fill=RED + (255,))
    d.text((m + padx - l, m + bh / 2 - (ht + hb) / 2), txt, font=fnt, fill=(255, 255, 255, 255))
    return np.array(img), bw, bh, m
def blit(frame, spr, x, y, alpha=1.0, ink=None):
    x, y = int(round(x)), int(round(y)); h, w = spr.shape[:2]
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    if x1 <= x0 or y1 <= y0: return
    s = spr[y0 - y:y1 - y, x0 - x:x1 - x]
    a = (s[..., 3:4].astype(np.float32) / 255.0) * alpha
    roi = frame[y0:y1, x0:x1].astype(np.float32)
    frame[y0:y1, x0:x1] = (roi * (1 - a) + s[..., :3].astype(np.float32) * a).astype(np.uint8)
    if ink is not None and alpha > 0.5:
        m = (s[..., 3] > 200)
        if m.any():
            ys, xs = np.where(m)
            ink.append((x0 + xs.min(), y0 + ys.min(), x0 + xs.max(), y0 + ys.max()))
def scale_sprite(spr, sc):
    if abs(sc - 1) < 1e-3: return spr
    h, w = spr.shape[:2]
    return cv2.resize(spr, (max(1, int(round(w * sc))), max(1, int(round(h * sc)))), interpolation=cv2.INTER_LINEAR)
def blit_center(frame, spr, cx, cy, sc=1.0, alpha=1.0, ink=None, inkw=None):
    if inkw and sc > 1:                                     # a entrada ampliada não passa da área segura
        half = inkw / 2; sc = min(sc, max(1.0, min((cx - SAFE['l'] - 12) / half, (SAFE['r'] - 12 - cx) / half)))
    s = scale_sprite(spr, sc); h, w = s.shape[:2]
    blit(frame, s, cx - w / 2, cy - h / 2, alpha, ink)

# ---------------------------------------------------------------- palavras e blocos
words = json.load(open(f'{ROOT}/work/words_fix.json'))     # tempos conferidos contra a energia do áudio
def norm(s): return ''.join(c for c in s.lower() if c.isalnum())

# '|' quebra de linha; *palavra* vai em Archivo Black, caixa alta, sobre tarja vermelha
BLOCKS = [
    ("A crise vem", 'cap'), ("e às vezes", 'cap'), ("acaba com tudo", 'cap'), ("e você pensa que", 'cap'),
    ("tudo que você fez", 'cap'), ("não adiantou", 'cap'), ("de nada.", 'cap'),
    ("ADIANTOU", 'big'),
    ("só que você ainda", 'cap'), ("não consegue ver.", 'cap'),
    ("Então faz|uma coisa *hoje.*", 'cap'), ("Pega uma coisa|*pequena,*", 'cap'),
    ("talvez que você|nem precise", 'cap'), ("fazer com|tanta urgência.", 'cap'),
    ("E FAZ.", 'big'),
    ("Toda vez que|você aguenta", 'cap'), ("uma frustração|dessas,", 'cap'),
    ("você assenta", 'cap'), ("um *tijolo.*", 'cap'),
    ("Frustração que|é atravessada", 'cap'),
    ("VIRA|AUTOESTIMA", 'big'),
    ("e é daí que", 'cap'), ("quem tem|*borderline*", 'cap'), ("tem|*autonomia.*", 'cap'),
    ("O problema é que", 'cap'), ("um ou dois tijolos", 'cap'), ("parecem não|adiantar de nada,", 'cap'),
    ("porque a crise passa", 'cap'), ("e *chuta*", 'cap'), ("todos para o lado,", 'cap'),
    ("mas ela", 'cap'),
    ("NÃO LEVA|EMBORA", 'big'),
    ("o que você aprendeu|a *aguentar.*", 'cap'),
    ("E os tijolos", 'cap'), ("continuam", 'cap'), ("se acumulando,", 'cap'), ("até que", 'cap'),
    ("VIRAM|UM MURO", 'big'),
    ("Esse muro", 'cap'), ("não te separa", 'cap'), ("das pessoas.", 'cap'),
    ("Ele fica|entre você", 'cap'), ("e o *impulso,*", 'cap'),
    ("te dá tempo", 'cap'), ("entre pensar|e agir", 'cap'), ("e te mostra como", 'cap'), ("colocar *limites.*", 'cap'),
    ("Manda esse vídeo", 'cap'), ("pra quem acha que", 'cap'), ("já|*tentou de tudo.*", 'cap'),
]
BIG_SIZE = {"ADIANTOU": 118, "E FAZ.": 128, "VIRA|AUTOESTIMA": 96, "NÃO LEVA|EMBORA": 112, "VIRAM|UM MURO": 112}

blocks = []; wi = 0
for txt, kind in BLOCKS:
    lines = txt.split('|'); toks = [t for ln in lines for t in ln.replace('*', '').split()]
    ws = words[wi:wi + len(toks)]
    for tk, w in zip(toks, ws):
        assert norm(tk) == norm(w['t']), (tk, w)
    wi += len(toks)
    blocks.append(dict(txt=txt, kind=kind, lines=lines, ws=ws, t0=TL.tout(ws[0]['s']), t1=TL.tout(ws[-1]['e'])))
assert wi == len(words), (wi, len(words))

TITLE_A, TITLE_B = 0, TL.EV['layer']
ins_bounds = sorted({x for ins in INS for x in (ins['a'], ins['b'])})
cut_bounds = sorted({TL.fo(c) for c in CUTS[1:-1]})
def wframe(w): return int(round(TL.tout(w['s']) * FPS)) - 1
for b in blocks:
    b['fa'] = max(0, wframe(b['ws'][0]))
    if b['txt'] == 'ADIANTOU': b['fa'] = TL.EV['layer']
    if b['txt'] == 'VIRAM|UM MURO': b['fa'] = TL.INS['muro'][0]
blocks[0]['fa'] = 0
for b in blocks:                                            # bloco que começaria poucos quadros antes de uma troca de imagem entra junto com ela
    for x in ins_bounds:
        if 0 < x - b['fa'] <= 8: b['fa'] = x
for n, b in enumerate(blocks):
    nxt = blocks[n + 1]['fa'] if n + 1 < len(blocks) else NOUT
    end = int(round(b['t1'] * FPS))
    b['fb'] = nxt if nxt - end <= 14 else end + 8
    if b['kind'] == 'big': b['fb'] = min(nxt, end + 4)
    for x in ins_bounds + (cut_bounds if b['kind'] == 'big' else []):
        if b['fa'] < x < b['fb']: b['fb'] = x
    ins = ins_at(b['fa'])
    b['ins'] = ins['name'] if ins else None
    b['y'] = ins['ycap'] if ins else (Y_TITLE_CAP if b['fa'] < TITLE_B else Y_FACE)
blocks[-1]['fb'] = NOUT

def layout_cap(b, n):
    for sc in (1.0, 0.94, 0.88, 0.82, 0.76, 0.70):
        fb_, fh_ = font(F_BASE, BASE * sc), font(F_BIG, HI * sc)
        sp = fb_.getlength(' ') * 1.05; gap_band = 20 * sc
        rows = []; ok = True; wsi = 0
        for ln in b['lines']:
            els = []; toks = ln.split(); j = 0
            while j < len(toks):
                if toks[j].startswith('*'):
                    grp = []
                    while True:
                        grp.append(toks[j].strip('*')); j += 1
                        if toks[j - 1].endswith('*'): break
                    label = ' '.join(grp).upper().rstrip('.,')
                    spr, bw, bh, m = render_band(label, fh_, HI * sc)
                    els.append(dict(kind='band', spr=spr, w=bw, h=bh, word=b['ws'][wsi])); wsi += len(grp)
                else:
                    t = toks[j]; spr, ox, oy = render_text(t, fb_)
                    els.append(dict(kind='word', spr=spr, w=fb_.getlength(t), ox=ox, oy=oy, word=b['ws'][wsi], size=BASE * sc)); wsi += 1; j += 1
            tot = 0
            for q, e in enumerate(els):
                if q: tot += gap_band if 'band' in (e['kind'], els[q - 1]['kind']) else sp
                e['x0'] = tot; tot += e['w']
            if tot > MAXW: ok = False; break
            rows.append(dict(els=els, w=tot, lh=(LH_HI if any(e['kind'] == 'band' for e in els) else LH_BASE) * sc))
        if ok: break
    assert ok, b['txt']
    toth = sum(r['lh'] for r in rows); y = b['y'] - toth / 2; items = []
    for r in rows:
        cy = y + r['lh'] / 2; x = W / 2 - r['w'] / 2
        for e in r['els']:
            e['cx'] = x + e['x0'] + e['w'] / 2; e['cy'] = cy
            e['wf'] = max(b['fa'], wframe(e['word']))
            items.append(e)
        y += r['lh']
    b['items'] = items; b['enter'] = 'pop' if n % 2 == 0 else 'rise'; b['scale'] = sc

def layout_big(b):
    size = BIG_SIZE[b['txt']]; f = font(F_BIG, size); lh = int(size * 1.04)
    lines = b['lines']
    ws = [f.getlength(t) for t in lines]; bw = int(max(ws)) + 80; bh = lh * len(lines) + 80
    assert max(ws) <= MAXW + 20, (b['txt'], max(ws))
    canvas = np.zeros((bh, bw, 4), np.uint8)
    for li, (t, wd) in enumerate(zip(lines, ws)):
        spr, ox, oy = render_text(t, f, stroke=3, shadow_blur=12, shadow_alpha=175, shadow_dy=5, pad=34)
        x = int(bw / 2 - wd / 2 - ox); y = int(40 + li * lh + size * 0.16 - oy)
        h, w = spr.shape[:2]
        x0, y0 = max(x, 0), max(y, 0); x1, y1 = min(x + w, bw), min(y + h, bh)
        s = spr[y0 - y:y1 - y, x0 - x:x1 - x].astype(np.float32); d = canvas[y0:y1, x0:x1].astype(np.float32)
        a = s[..., 3:4] / 255
        d[..., :3] = d[..., :3] * (1 - a) + s[..., :3] * a
        d[..., 3:4] = np.maximum(d[..., 3:4], s[..., 3:4])
        canvas[y0:y1, x0:x1] = d.astype(np.uint8)
    b['spr'] = canvas; b['yc'] = 1330 if b['ins'] else Y_FACE; b['inkw'] = max(ws) + 8

ncap = 0
for b in blocks:
    if b['kind'] == 'cap': layout_cap(b, ncap); ncap += 1
    else: layout_big(b)

TITLE_LINES = ["ISSO NÃO", "ADIANTA!"]                      # frase escolhida por ele; o ADIANTOU do primeiro corte responde
def make_title():
    f1, f2 = font(F_BIG, 56), font(F_BIG, 80)
    t1 = "BORDERLINE"; w1 = f1.getlength(t1); ws = [f2.getlength(t) for t in TITLE_LINES]
    padx, bandh, lh = 28, 84, 84
    bw = int(max(w1 + 2 * padx, max(ws))) + 80; bh = 40 + bandh + 14 + lh * len(TITLE_LINES) + 50
    img = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
    sh = Image.new('L', (bw, bh), 0); ds = ImageDraw.Draw(sh)
    bx0 = bw / 2 - (w1 + 2 * padx) / 2; by0 = 40
    ds.rounded_rectangle([bx0, by0 + 4, bx0 + w1 + 2 * padx, by0 + bandh + 4], radius=11, fill=120)
    sh = sh.filter(ImageFilter.GaussianBlur(10)); img.paste(Image.new('RGBA', (bw, bh), (0, 0, 0, 255)), (0, 0), sh)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([bx0, by0, bx0 + w1 + 2 * padx, by0 + bandh], radius=11, fill=RED + (255,))
    l, t, r, b_ = f1.getbbox(t1)
    d.text((bw / 2 - w1 / 2, by0 + bandh / 2 - (t + b_) / 2), t1, font=f1, fill=(255, 255, 255, 255))
    arr = np.array(img)
    for li, (t2, w2) in enumerate(zip(TITLE_LINES, ws)):
        spr, ox, oy = render_text(t2, f2, stroke=3, shadow_blur=12, shadow_alpha=170, shadow_dy=5, pad=34)
        x = int(bw / 2 - w2 / 2 - ox); y = int(by0 + bandh + 14 + li * lh + 80 * 0.16 - oy)
        h, w = spr.shape[:2]
        x0, y0 = max(x, 0), max(y, 0); x1, y1 = min(x + w, bw), min(y + h, bh)
        s = spr[y0 - y:y1 - y, x0 - x:x1 - x].astype(np.float32); dd = arr[y0:y1, x0:x1].astype(np.float32)
        a = s[..., 3:4] / 255
        dd[..., :3] = dd[..., :3] * (1 - a) + s[..., :3] * a; dd[..., 3:4] = np.maximum(dd[..., 3:4], s[..., 3:4])
        arr[y0:y1, x0:x1] = dd.astype(np.uint8)
    return arr
TITLE = make_title(); TITLE_YC = 1160 - 40 + TITLE.shape[0] / 2   # topo da tarja em 1160, como antes

def ease_out(p): return 1 - (1 - p) ** 3
POP = [(0.72, 0.6), (0.98, 1), (1.07, 1), (1.02, 1)]
SLAM = [(1.32, 0.7), (1.10, 1), (0.96, 1), (1.01, 1)]
BIGIN = [(1.28, 0.6), (1.09, 1), (0.97, 1), (1.01, 1)]

def draw_overlays(frame, i, ink):
    if TITLE_A <= i < TITLE_B:
        left = TITLE_B - i
        a = 1.0 if left > 4 else left / 5.0
        sc = 1.0 if left > 4 else 0.96 + 0.04 * (left / 5.0)
        blit_center(frame, TITLE, W / 2, TITLE_YC, sc, a, ink)
    for b in blocks:
        if not (b['fa'] <= i < b['fb']): continue
        left = b['fb'] - i
        xs, xa = (1.0, 1.0)
        if b is not blocks[-1] and left <= 2: xs, xa = ((0.94, 0.7) if left == 2 else (0.86, 0.35))
        if b['kind'] == 'big':
            k = i - b['fa']; sc, a = BIGIN[k] if k < len(BIGIN) else (1.0, 1.0)
            blit_center(frame, b['spr'], W / 2, b['yc'], sc * xs, a * xa, ink, b['inkw'])
            continue
        for e in b['items']:
            wf = 0 if b is blocks[0] else e['wf']
            if i < wf: continue
            k = 99 if b is blocks[0] else i - wf; sc, a, dy = 1.0, 1.0, 0.0     # a primeira frase já está parada no quadro 0
            if e['kind'] == 'band':
                if k < len(SLAM): sc, a = SLAM[k]
            elif b['enter'] == 'pop':
                if k < len(POP): sc, a = POP[k]
            else:
                p = min(1, (k + 1) / 5); dy = 24 * (1 - ease_out(p)); a = min(1, (k + 1) / 3)
            # escala do bloco na saída em torno do centro do bloco
            cx = W / 2 + (e['cx'] - W / 2) * xs; cy = b['y'] + (e['cy'] - b['y']) * xs + dy
            if e['kind'] == 'band':
                blit_center(frame, e['spr'], cx, cy, sc * xs, a * xa, ink, e['w'])
            else:
                s = scale_sprite(e['spr'], sc * xs); z = sc * xs
                # origem do texto: esquerda da palavra, topo da linha
                x = cx - e['w'] / 2 * z - e['ox'] * z
                y = cy - e['size'] * 0.74 * z - e['oy'] * z + e['size'] * 0.12 * z
                blit(frame, s, x, y, a * xa, ink)

# ---------------------------------------------------------------- render
def a_roll_reader():
    cmd = ['ffmpeg', '-v', 'error', '-i', f'{ROOT}/src/fala.mp4', '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    return subprocess.Popen(cmd, stdout=subprocess.PIPE, bufsize=10 ** 8)
def compose(i, src_img):
    ins = ins_at(i)
    frame = broll_frame(ins, i) if ins else face_frame(src_img, TL.SRC[i])
    ink = []
    draw_overlays(frame, i, ink)
    return frame, ink

def main():
    mode = sys.argv[1]; want = None
    if mode == 'preview': want = sorted(int(x) for x in sys.argv[2].split(','))
    face = json.load(open(f'{ROOT}/work/face.json'))
    rd = a_roll_reader(); fsz = 720 * 1280 * 3; enc = None
    if mode == 'full':
        enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                                '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
                                '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', sys.argv[2]], stdin=subprocess.PIPE)
    rep = dict(viol=[], minl=W, maxr=0, mint=H, maxb=0, mouth=[], chin=[])
    sf = -1; buf = None
    for i in range(NOUT):
        need = TL.SRC[i]
        while sf < need:
            buf = rd.stdout.read(fsz); sf += 1
        if want is not None and i not in want:
            if i > want[-1]: break
            continue
        img = np.frombuffer(buf, np.uint8).reshape(1280, 720, 3)
        frame, ink = compose(i, img)
        if ink:
            l = min(k[0] for k in ink); t = min(k[1] for k in ink); r = max(k[2] for k in ink); b = max(k[3] for k in ink)
            rep['minl'] = min(rep['minl'], l); rep['maxr'] = max(rep['maxr'], r); rep['mint'] = min(rep['mint'], t); rep['maxb'] = max(rep['maxb'], b)
            if l < SAFE['l'] or r > SAFE['r'] or t < SAFE['t'] or b > SAFE['b']: rep['viol'].append((i, int(l), int(t), int(r), int(b)))
            if ins_at(i) is None:
                fr = face[need]
                if 'chin' in fr:
                    lip = map_face_y(fr['lower_lip'][1], need); chin = map_face_y(fr['chin'][1], need)
                    if t < lip + 30: rep['mouth'].append((i, int(t), int(lip)))
                    if t < chin: rep['chin'].append((i, int(t), int(chin)))
        if enc: enc.stdin.write(frame.tobytes())
        if want is not None: Image.fromarray(frame).save(f'{ROOT}/frames/v2_{i:04d}.png')
    rd.kill()
    if enc: enc.stdin.close(); enc.wait()
    print('quadros', NOUT, 'duracao %.3f' % (NOUT / FPS))
    print('tinta: esquerda min', rep['minl'], 'direita max', rep['maxr'], 'topo min', rep['mint'], 'base max', rep['maxb'])
    print('fora da area segura:', len(rep['viol']), rep['viol'][:8])
    print('texto a menos de 30 px da boca:', len(rep['mouth']), rep['mouth'][:8])
    print('texto acima do queixo:', len(rep['chin']), rep['chin'][:12])
    json.dump([dict(txt=b['txt'], kind=b['kind'], fa=b['fa'], fb=b['fb'], ins=b['ins'], escala=b.get('scale', 1)) for b in blocks],
              open(f'{ROOT}/work/blocks2.json', 'w'), ensure_ascii=False, indent=1)

if __name__ == '__main__':
    main()
