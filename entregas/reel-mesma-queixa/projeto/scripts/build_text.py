# Gera as camadas de texto (PNG transparente 1080x1920), confere a área segura por código e escreve os .srt
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, json
W="/tmp/claude-0/-workspace-borderline-sem-estigmas/862dc1af-388f-517b-9cad-56c1c8a3efa8/scratchpad/work/out/"
FONT="/workspace/borderline-sem-estigmas/.claude/skills/onetake/looks/fonts/Archivo.ttf"
Wd,Ht=1080,1920
def fonte(tam,peso,larg):
    f=ImageFont.truetype(FONT,tam); f.set_variation_by_axes([peso,larg]); return f
def camada(linhas,f,yc,esp,nome,sombras):
    """linhas centradas em x; yc = centro vertical do bloco (fração da altura)"""
    txt=Image.new("L",(Wd,Ht),0); d=ImageDraw.Draw(txt)
    asc,desc=f.getmetrics(); lh=int(f.size*esp); tot=lh*(len(linhas)-1)+asc+desc; y=int(yc*Ht-tot/2)
    for ln in linhas:
        w=d.textlength(ln,font=f); d.text(((Wd-w)/2,y),ln,font=f,fill=255); y+=lh
    out=Image.new("RGBA",(Wd,Ht),(0,0,0,0))
    for dy,blur,alfa in sombras:                      # sombra suave em duas passadas
        sh=Image.new("L",(Wd,Ht),0); sh.paste(txt,(0,dy)); sh=sh.filter(ImageFilter.GaussianBlur(blur))
        sh=sh.point(lambda v:int(min(255,v*alfa)))
        out=Image.alpha_composite(out,Image.merge("RGBA",[Image.new("L",(Wd,Ht),0)]*3+[sh]))
    out=Image.alpha_composite(out,Image.merge("RGBA",[Image.new("L",(Wd,Ht),255)]*3+[txt]))
    out.save(W+"textos/"+nome+".png")
    a=np.array(txt); ys,xs=np.nonzero(a>40)
    m=dict(esq=xs.min()/Wd,dir=1-(xs.max()+1)/Wd,topo=ys.min()/Ht,base=1-(ys.max()+1)/Ht)
    ok=m["esq"]>=0.08 and m["dir"]>=0.12 and m["topo"]>=0.08 and m["base"]>=0.20
    print("%-22s margens: esq %.1f%%  dir %.1f%%  topo %.1f%%  base %.1f%%  %s"%(nome,100*m["esq"],100*m["dir"],100*m["topo"],100*m["base"],"OK" if ok else "FORA"))
    assert ok,nome
    return m
import os; os.makedirs(W+"textos",exist_ok=True)
SG=[(4,4,0.85),(6,16,0.60)]; SP=[(3,3,0.90),(4,10,0.70)]
def cabe(linhas,peso,larg,teto,maxw=0.755*Wd):
    """maior tamanho em que a linha mais larga cabe em 75,5% da largura (12% livres de cada lado)"""
    for tam in range(teto,30,-1):
        f=fonte(tam,peso,larg)
        if max(f.getlength(l) for l in linhas)<=maxw: return f
G1=cabe(["Três consultas","com a mesma queixa."],750,84,96); G2=cabe(["Ela parou de reclamar.","O motivo continua em casa."],750,84,90); LEG=fonte(44,650,96)
print("tamanhos: texto grande 1 = %d px, texto final = %d px, legenda = %d px"%(G1.size,G2.size,LEG.size))
c=lambda f:f/30
ev=[]  # (arquivo, inicio, fim, texto, tipo)
camada(["Três consultas","com a mesma queixa."],G1,0.575,1.12,"grande_1",SG); ev.append(("grande_1",0.0,2.30,"Três consultas com a mesma queixa.","grande"))
camada(["Ela parou de reclamar."],G2,0.520,1.0,"grande_2_linha1",SG); ev.append(("grande_2_linha1",c(409),c(556),"Ela parou de reclamar.","grande"))
camada(["O motivo continua em casa."],G2,0.585,1.0,"grande_2_linha2",SG); ev.append(("grande_2_linha2",c(433),c(556),"O motivo continua em casa.","grande"))
YV=0.462; YM=0.478   # logo abaixo do queixo: visitas (queixo ~39,5%) e mãe (~41,5%)
legs=[("leg_v1b",2.30,3.08,"Toma isso aqui.",YV),
      ("leg_v2a",4.12,5.38,"Você é muito sensível.",YV),("leg_v2b",5.44,6.12,"Toma isso aqui.",YV),
      ("leg_v3a",7.12,8.22,"Você é muito sensível.",YV),("leg_v3b",8.22,9.10,"Toma isso aqui.",YV),
      ("leg_m1",9.70,11.04,"Doutora, parabéns.",YM),("leg_m2",11.72,13.50,"Agora sim, ela está ótima.",YM)]
for n,a,b,t,y in legs:
    camada([t],LEG,y,1.0,n,SP); ev.append((n,a,b,t,"legenda"))
json.dump(ev,open(W+"textos/eventos.json","w"),ensure_ascii=False,indent=1)
def ts(t):
    ms=int(round(t*1000)); return "%02d:%02d:%02d,%03d"%(ms//3600000,ms//60000%60,ms//1000%60,ms%1000)
# legendas.srt: tudo o que é dito (inclui a primeira frase da visita 1, que no vídeo final fica escondida pelo texto grande)
fal=[(1.12,2.24,"Você é muito sensível."),(2.26,3.08,"Toma isso aqui.")]+[(a,b,t) for n,a,b,t,y in legs[1:]]
open(W+"legendas.srt","w",encoding="utf-8").write("".join("%d\n%s --> %s\n%s\n\n"%(i,ts(a),ts(b),t) for i,(a,b,t) in enumerate(fal,1)))
gr=[(a,b,t) for n,a,b,t,k in ev if k=="grande"]
open(W+"textos_grandes.srt","w",encoding="utf-8").write("".join("%d\n%s --> %s\n%s\n\n"%(i,ts(a),ts(b),t) for i,(a,b,t) in enumerate(gr,1)))
