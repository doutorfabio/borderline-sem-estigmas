# Gera hf/index.html (Reel de Natal, 50 nomes) e capa.html.
import json, sys
from PIL import ImageFont

P = "/tmp/claude-0/s/168890529034/scratchpad/natal"
NAMES = [
    "Acácia", "Adri", "Ana Priscila", "Andrei", "Argemira", "Bárbara", "Bia", "Bruna", "Caren", "Carol",
    "Carolina", "Cássia", "Cintia A.", "Cintia X.", "Claudia", "Danusa", "Débora C.", "Débora M.", "Dona Kimtae", "Edmara",
    "Eduarda", "Elise", "Émerson", "Fernanda M.", "Fernanda S.", "Gabriela", "Glau", "Hilnete", "Isa", "Izabela",
    "Jaque", "Jeane", "Karina M.", "Karina S.", "Kerol", "Layne", "Lesquim", "Leticia", "Lud", "Marcelo",
    "Marcos Vinicius", "Mathilde", "Meyre", "Milla", "Monica", "Patricia", "Ricardo", "Tatiana", "Valquiria", "Vanessa",
]
assert len(NAMES) == 50 and len(set(NAMES)) == 50
GL = NAMES.index("Glau")
assert GL == 26
E = 0.4
T = [round(7.2 + E * i, 3) for i in range(27)] + [round(18.8 + E * i, 3) for i in range(23)]
END = T[1:] + [28.0]
END[GL] = 18.8

font = ImageFont.truetype(f"{P}/hf/assets/fonts/Montserrat.ttf", 100)
font.set_variation_by_axes([800])
BASE, MAXW = 104, 760
rows, odo, mural = [], [], []
for i, n in enumerate(NAMES):
    up = n.upper()
    w100 = font.getlength(up)
    fs = min(BASE, int(BASE * MAXW / (w100 * BASE / 100)))
    rows.append(f'<div class="row" id="row{i}" style="top:{i*112}px"><div class="nm" id="nm{i}" style="font-size:{fs}px">{up}</div></div>')
    odo.append(f'<div class="odoN">{i+1}</div>')
    cls = "mn glau" if i == GL else "mn"
    mural.append(f'<div class="{cls}" id="mn{i}">{up}</div>')

html = open(f"{P}/template.html", encoding="utf-8").read()
html = (html.replace("__ROWS__", "\n".join(rows)).replace("__ODO__", "\n".join(odo))
        .replace("__MURAL__", "\n".join(mural)).replace("__T__", json.dumps(T)).replace("__END__", json.dumps(END)))
open(f"{P}/hf/index.html", "w", encoding="utf-8").write(html)
print("ok", len(html))
