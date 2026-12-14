"""Capa do Reel Tijolos e muro: quadro real da fala (890) com texto composto por código."""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = '/tmp/claude-0/s/761547875741/scratchpad/reel'
FONT = f'{R}/fonts/ArchivoBlack-Regular.ttf'
W, H = 1080, 1920
LINES = sys.argv[2:] or ['A CRISE NÃO LEVA', 'O QUE VOCÊ APRENDEU']
img = Image.open(f'{R}/out/thumb_base_f890.png').convert('RGB'); assert img.size == (W, H)
d = ImageDraw.Draw(img)
# tarja BORDERLINE: a maior palavra da capa
fb = ImageFont.truetype(FONT, 104); bb = d.textbbox((0, 0), 'BORDERLINE', font=fb)
tw, th = bb[2] - bb[0], bb[3] - bb[1]; padx, pady = 44, 26
bx0 = (W - tw) // 2 - padx; by0 = 1258; bx1 = bx0 + tw + 2 * padx; by1 = by0 + th + 2 * pady
sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
ds.rounded_rectangle((bx0, by0 + 8, bx1, by1 + 8), 18, fill=(0, 0, 0, 150)); sh = sh.filter(ImageFilter.GaussianBlur(10))
img.paste(sh, (0, 0), sh); d = ImageDraw.Draw(img)
d.rounded_rectangle((bx0, by0, bx1, by1), 18, fill=(204, 0, 0))
d.text(((W - tw) // 2 - bb[0], by0 + pady - bb[1]), 'BORDERLINE', font=fb, fill=(255, 255, 255))
# frase: mesma fonte, menor que BORDERLINE, cabendo em 850 px
size = 92
while True:
    f = ImageFont.truetype(FONT, size)
    if max(d.textlength(l, font=f) for l in LINES) <= 880: break
    size -= 1
y = by1 + 40; lh = int(size * 1.16); ink = [bx0, by0, bx1, by1]
for l in LINES:
    w = d.textlength(l, font=f); x = (W - w) / 2
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
    dl.text((x, y + 5), l, font=f, fill=(0, 0, 0, 190), stroke_width=7, stroke_fill=(0, 0, 0, 190)); lay = lay.filter(ImageFilter.GaussianBlur(7))
    img.paste(lay, (0, 0), lay); d = ImageDraw.Draw(img)
    d.text((x, y), l, font=f, fill=(255, 255, 255), stroke_width=5, stroke_fill=(0, 0, 0))
    b = d.textbbox((x, y), l, font=f, stroke_width=5); ink = [min(ink[0], b[0]), min(ink[1], b[1]), max(ink[2], b[2]), max(ink[3], b[3])]
    y += lh
img.save(sys.argv[1])
print('fonte da frase', size, 'tinta', ink, 'altura %.1f%% a %.1f%%' % (100 * ink[1] / H, 100 * ink[3] / H), 'margens %.1f%% %.1f%%' % (100 * ink[0] / W, 100 * (W - ink[2]) / W))
