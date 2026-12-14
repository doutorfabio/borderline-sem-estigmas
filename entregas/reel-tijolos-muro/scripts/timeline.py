"""Linha do tempo v2 do Reel Tijolos e muro: quadros da fonte removidos e mapeamento para a saída."""
FPS = 30
END_SRC = 1380
REMOVE = [(122, 125), (231, 235), (353, 361), (379, 385), (475, 479), (675, 681), (784, 790),
          (1031, 1041), (1197, 1200)]
KEEP = []
_p = 0
for a, b in REMOVE:
    KEEP.append((_p, a)); _p = b
KEEP.append((_p, END_SRC))
SRC = [f for a, b in KEEP for f in range(a, b)]          # quadro da fonte para cada quadro de saída
NOUT = len(SRC)
def out_frame(sf):
    """quadro de saída (fracionário) de um quadro/tempo da fonte; dentro de um trecho removido, cola no corte"""
    o = 0.0
    for a, b in KEEP:
        if sf < a: return o
        if sf < b: return o + (sf - a)
        o += b - a
    return o
def tout(ts): return out_frame(ts * FPS) / FPS
def fo(sf): return int(round(out_frame(sf)))
CUTS_SRC = [0, 125, 187, 235, 277, 383, 514, 681, 790, 866, 966, 1089, 1141, 1200, 1313, 1386]
# B-rolls: trecho da fonte coberto (início, fim exclusivo)
INS_SRC = dict(arrasto=(277, 353), tijolo1=(465, 514), queda=(790, 864), acumula=(966, 1056), muro=(1056, 1141))
INS = {k: (fo(a), fo(b)) for k, (a, b) in INS_SRC.items()}
EV = dict(layer=fo(125), drums=fo(385), brk=fo(790), rise=fo(966), full=fo(1056), chord=fo(1313), end=NOUT)
if __name__ == '__main__':
    print('NOUT', NOUT, 'dur %.3f' % (NOUT / FPS)); print('INS', INS, {k: b - a for k, (a, b) in INS.items()})
    print('EV', {k: (v, round(v / FPS, 3)) for k, v in EV.items()})
    tot = sum(b - a for a, b in INS.values()); print('B-roll %d quadros = %.2f s = %.1f%%' % (tot, tot / FPS, 100 * tot / NOUT))
