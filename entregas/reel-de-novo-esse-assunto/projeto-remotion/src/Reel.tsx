import React, {useEffect, useState} from "react";
import {AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, continueRender, delayRender, interpolate, random, staticFile, useCurrentFrame} from "remotion";
import {fitText, measureText} from "@remotion/layout-utils";
import {BROLLS, COR, ENFASE, LEGENDA, RASGO, TEXTO_GRANDE, Broll} from "./dados";
import {FundoPapel, MarcaTexto, PaginaRasgada, Reticula, Tex, Tira, passo} from "./Papel";

const GRANDE = "Archivo Black Reel";
const PEQUENA = "Poppins Reel";
const useFontes = () => {
  const [ok, setOk] = useState(false);
  const [h] = useState(() => delayRender("fontes"));
  useEffect(() => {
    Promise.all([
      new FontFace(GRANDE, `url(${staticFile("fontes/ArchivoBlack.woff2")})`).load(),
      new FontFace(PEQUENA, `url(${staticFile("fontes/Poppins600.woff2")})`, {weight: "600"}).load(),
    ]).then((fs) => {
      fs.forEach((f) => (document.fonts as unknown as {add: (x: FontFace) => void}).add(f));
      setOk(true);
      continueRender(h);
    });
  }, [h]);
  return ok;
};

const largura = (t: string, px: number) => measureText({text: t, fontFamily: GRANDE, fontSize: px, letterSpacing: "-0.015em"}).width;
const cabe = (t: string, w: number) => fitText({text: t, fontFamily: GRANDE, withinWidth: w, letterSpacing: "-0.015em"}).fontSize;

// Uma linha de texto grande, com cada palavra batendo no momento em que é dita.
const Linha: React.FC<{palavras: [string, number][]; px: number; cor: string; y: number; w: number}> = ({palavras, px, cor, y, w}) => {
  const f = useCurrentFrame();
  return (
    <div style={{position: "absolute", top: y, left: 0, width: w, textAlign: "center", whiteSpace: "nowrap", fontFamily: GRANDE, fontSize: px, lineHeight: 1, letterSpacing: "-0.015em", color: cor}}>
      {palavras.map(([t, q], i) => {
        const d = f - q;
        const e = d < 2 ? 1.14 : d < 4 ? 0.98 : 1;
        return (
          <React.Fragment key={i}>
            <span style={{display: "inline-block", opacity: d >= 0 ? 1 : 0, transform: `scale(${e})`}}>{t}</span>
            {i < palavras.length - 1 ? " " : ""}
          </React.Fragment>
        );
      })}
    </div>
  );
};

const Rosto: React.FC = () => {
  const f = useCurrentFrame();
  const z = ENFASE.some(([a, b]) => f >= a && f < b) ? 1.06 : 1;
  return (
    <AbsoluteFill style={{transform: `scale(${z})`, transformOrigin: "50% 38%"}}>
      <OffthreadVideo src={staticFile("rosto.mp4")} muted />
    </AbsoluteFill>
  );
};

// Eu recortado em papel, sobre a mesa de colagem.
const Recorte: React.FC<{arquivo: string; primeiro: number; entra: number; desce: number}> = ({arquivo, primeiro, entra, desce}) => {
  const f = useCurrentFrame();
  const k = Math.min(3, Math.floor((f - entra) / 2));
  const st = passo(f);
  const e = [1.1, 1.025, 1.045, 1.035][k]; // sempre um pouco acima de 1: a borda do recorte nunca aparece
  const g = [1.2, -0.4, 0.2, 0][k] + (random(`rec${st % 4}`) - 0.5) * 0.22;
  return (
    <AbsoluteFill style={{transform: `translateY(${desce}px) rotate(${g}deg) scale(${e})`, transformOrigin: "50% 100%"}}>
      <Sequence from={primeiro}>
        <OffthreadVideo src={staticFile(arquivo)} transparent muted style={{width: 1080, height: 1920}} />
      </Sequence>
    </AbsoluteFill>
  );
};

const Abertura: React.FC = () => {
  const p1 = 146, p2 = 83, folga = 52;
  const w = (t: string, px: number) => largura(t, px) + folga;
  const wDe = w("DE", p1), wNovo = w("NOVO", p1), wEsse = w("ESSE", p2), wAss = w("ASSUNTO?", p2);
  const g = 14;
  const x1 = 540 - (wDe + g + wNovo) / 2, x2 = 540 - (wEsse + g + wAss) / 2;
  const T = (t: string, px: number, larg: number, h: number) => (
    <div style={{position: "absolute", inset: 0, width: larg, height: h, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: GRANDE, fontSize: px, lineHeight: 1, letterSpacing: "-0.015em", color: COR.verde}}>{t}</div>
  );
  return (
    <>
      <Tira id="ab1" x={x1} y={1160} w={wDe} h={172} cor="creme" rot={-2.2} entra={-2}>{T("DE", p1, wDe, 172)}</Tira>
      <Tira id="ab2" x={x1 + wDe + g} y={1152} w={wNovo} h={172} cor="creme" rot={1.2} entra={3}>{T("NOVO", p1, wNovo, 172)}</Tira>
      <Tira id="ab3" x={x2} y={1342} w={wEsse} h={128} cor="creme" rot={1.4} entra={11}>{T("ESSE", p2, wEsse, 128)}</Tira>
      <Tira id="ab4" x={x2 + wEsse + g} y={1336} w={wAss} h={128} cor="creme" rot={-1.1} entra={16}>
        <MarcaTexto id="mab" x={18} y={30} w={wAss - 36} h={74} entra={24} dur={9} />
        {T("ASSUNTO?", p2, wAss, 128)}
      </Tira>
    </>
  );
};

const Funciona: React.FC = () => {
  const f = useCurrentFrame();
  const e0 = TEXTO_GRANDE.funciona[0];
  const px = cabe("FUNCIONA", 856);
  const k = Math.min(3, Math.floor((f - e0) / 2));
  const st = passo(f);
  const alt = px * 0.74;
  const y = 330;
  return (
    <AbsoluteFill>
      <FundoPapel cor="creme" id="fu" />
      <Reticula id="fur" cor={COR.mostarda} fx={940} fy={1500} raio={1150} op={0.75} />
      <Reticula id="fug" cor={COR.verde} fx={-40} fy={1980} raio={760} op={0.5} passoPx={20} />
      <MarcaTexto id="mfu" x={104} y={y - 34} w={872} h={alt + 62} entra={e0 + 4} dur={9} />
      <div style={{position: "absolute", top: y, left: 0, width: 1080, textAlign: "center", fontFamily: GRANDE, fontSize: px, lineHeight: `${alt}px`, letterSpacing: "-0.015em", color: COR.verde, transform: `rotate(${[-4, 0.8, -1.4, -1.1][k] + (random("fu" + (st % 5)) - 0.5) * 0.4}deg) scale(${[0.82, 1.03, 0.988, 1][k]})`}}>FUNCIONA</div>
      <Recorte arquivo="corte-a.webm" primeiro={156} entra={e0} desce={432} />
    </AbsoluteFill>
  );
};

const DoisLados: React.FC = () => {
  const f = useCurrentFrame();
  const abre = f >= 678; // a tira desdobra em "resolveu"
  const W = 820, x = 118;
  const g1 = 78, g2 = cabe("RESOLVEU", W - 90), g3 = cabe("AINDA DÓI", W - 90);
  const vira = 705;
  const st = passo(f);
  const pr = interpolate(f, [vira, vira + 8], [0, 1], {extrapolateLeft: "clamp", extrapolateRight: "clamp"});
  return (
    <AbsoluteFill>
      <FundoPapel cor="creme" id="dl" />
      <Reticula id="dlg" cor={COR.verde} fx={-60} fy={1250} raio={980} op={0.8} />
      {f >= vira ? (
        <div style={{position: "absolute", inset: 0, transform: `translateX(${(1 - pr) * 620}px)`}}>
          <div style={{position: "absolute", left: 560, top: -80, width: 700, height: 2100, transform: `rotate(${4 + (random("pl" + (st % 5)) - 0.5) * 0.3}deg)`}}>
            <TiraFundo />
          </div>
        </div>
      ) : null}
      <Recorte arquivo="corte-b.webm" primeiro={636} entra={646} desce={536} />
      <Tira id="dl1" x={x} y={232} w={abre ? W : 560} h={abre ? 288 : 128} cor="verde" miolo={COR.creme} rot={f >= vira ? -2.4 : -1.3} entra={TEXTO_GRANDE.doisLados[0]}>
        <Linha palavras={[["PRA", 646], ["VOCÊ", 650]]} px={g1} cor={COR.creme} y={abre ? 26 : 25} w={abre ? W : 560} />
        {abre ? <Linha palavras={[["RESOLVEU", 678]]} px={g2} cor={COR.creme} y={108} w={W} /> : null}
      </Tira>
      <Tira id="dl2" x={x + 26} y={486} w={W} h={240} cor="vermelho" miolo={COR.creme} rot={1.5} entra={vira} rasga>
        <Linha palavras={[["PRA", 705], ["ELA", 707]]} px={g1} cor={COR.creme} y={20} w={W} />
        <Linha palavras={[["AINDA", 715], ["DÓI", 727]]} px={g3} cor={COR.creme} y={104} w={W} />
      </Tira>
    </AbsoluteFill>
  );
};
const TiraFundo: React.FC = () => <Tira id="painel" x={0} y={0} w={700} h={2080} cor="vermelho" miolo="#FBF7EC" entra={690} />;

const Frase: React.FC = () => {
  const W1 = 780, W2 = 880, W3 = 836;
  const a = cabe("EU TÔ CANSADO AGORA", W1 - 70);
  const b1 = cabe("EU SEI QUE ISSO AINDA", W2 - 90), b2 = cabe("TÁ DOENDO EM VOCÊ", W2 - 90);
  const c = cabe("AMANHÃ A GENTE CONVERSA", W3 - 70);
  const meio = (W2 - largura("TÁ DOENDO EM VOCÊ", b2)) / 2;
  const xDoendo = meio + largura("TÁ ", b2);
  return (
    <AbsoluteFill>
      <FundoPapel cor="verde" id="fr" />
      <Reticula id="frr" cor="#0C1A13" fx={1140} fy={300} raio={1500} op={0.55} />
      <Recorte arquivo="corte-c.webm" primeiro={1016} entra={1019} desce={514} />
      <Tira id="fr1" x={104} y={236} w={W1} h={122} cor="creme" rot={-1.5} entra={1019}>
        <Linha palavras={[["EU", 1019], ["TÔ", 1021], ["CANSADO", 1024], ["AGORA", 1036]]} px={a} cor={COR.verde} y={(122 - a) / 2} w={W1} />
      </Tira>
      <Tira id="fr2" x={100} y={350} w={W2} h={204} cor="creme" rot={1.0} entra={1050}>
        <Linha palavras={[["EU", 1050], ["SEI", 1055], ["QUE", 1062], ["ISSO", 1066], ["AINDA", 1071]]} px={b1} cor={COR.verde} y={28} w={W2} />
        <MarcaTexto id="mfr" x={xDoendo - 8} y={28 + b1 + 14} w={largura("DOENDO", b2) + 18} h={b2 * 0.92} entra={1091} dur={7} />
        <Linha palavras={[["TÁ", 1083], ["DOENDO", 1089], ["EM", 1101], ["VOCÊ", 1104]]} px={b2} cor={COR.verde} y={28 + b1 + 10} w={W2} />
      </Tira>
      <Tira id="fr3" x={118} y={548} w={W3} h={122} cor="mostarda" rot={-1.2} entra={1121}>
        <Linha palavras={[["AMANHÃ", 1121], ["A", 1127], ["GENTE", 1128], ["CONVERSA", 1132]]} px={c} cor={COR.verde} y={(122 - c) / 2} w={W3} />
      </Tira>
    </AbsoluteFill>
  );
};

const enquadra: Record<string, (d: number) => React.CSSProperties> = {
  "festa.mp4": (d) => ({transform: `scale(${interpolate(d, [0, 86], [1.24, 1.3])})`, transformOrigin: "50% 9%"}),
  // o corte na direita deixa fora do quadro as marcas da parede que lembram letra
  "janela.mp4": (d) => ({transform: `scale(${interpolate(d, [0, 12, 24, 36, 48, 60, 72], [1.155, 1.145, 1.112, 1.093, 1.064, 1.03, 1.004], {extrapolateRight: "clamp"})})`, transformOrigin: "0% 8%"}),
  "homens.mp4": (d) => ({transform: `scale(${interpolate(d, [0, 90], [1.0, 1.07])})`, transformOrigin: "42% 32%"}),
};

const CenaBroll: React.FC<{b: Broll; id: string}> = ({b, id}) => {
  const f = useCurrentFrame();
  return (
    <PaginaRasgada id={id} entra={b.entra} sai={b.sai} angulo={b.angulo} faixa={b.faixa as Tex}>
      <AbsoluteFill style={{backgroundColor: "#000", overflow: "hidden"}}>
        <AbsoluteFill style={enquadra[b.arquivo](f - b.entra)}>
          <Sequence from={b.entra}>
            <OffthreadVideo src={staticFile(b.arquivo)} muted />
          </Sequence>
        </AbsoluteFill>
        <div style={{position: "absolute", left: 0, right: 0, top: 0, height: 420, background: "linear-gradient(rgba(0,0,0,.42), rgba(0,0,0,0))"}} />
        <div style={{position: "absolute", left: 90, top: 230, fontFamily: PEQUENA, fontWeight: 600, fontSize: 30, lineHeight: 1.2, color: COR.creme, opacity: 0.88, textShadow: "0 1px 5px rgba(0,0,0,.85)"}}>
          Cenas fictícias,<br />criadas com IA
        </div>
      </AbsoluteFill>
    </PaginaRasgada>
  );
};

const Legenda: React.FC = () => {
  const f = useCurrentFrame();
  const b = LEGENDA.find((q) => f >= q.de && f < q.ate);
  if (!b) return null;
  return (
    <div style={{position: "absolute", left: 90, width: 900, top: 1362, height: 76, display: "flex", isolation: "isolate", justifyContent: "center", alignItems: "center", gap: 15, whiteSpace: "nowrap", fontFamily: PEQUENA, fontWeight: 600, fontSize: 58, lineHeight: 1, color: COR.creme, textShadow: "0 0 3px rgba(0,0,0,.95), 0 2px 4px rgba(0,0,0,.95), 0 3px 12px rgba(0,0,0,.85), 0 0 26px rgba(0,0,0,.75), 0 0 48px rgba(0,0,0,.55)"}}>
      {b.palavras.map((p, i) => {
        const d = f - p.f;
        return <span key={i} style={{position: "relative", opacity: d < 0 ? 0 : 1, transform: `translateY(${d < 1 ? 10 : d < 2 ? 3 : 0}px)`}}>
            <span style={{position: "absolute", inset: "-30px -34px", zIndex: -1, background: "radial-gradient(closest-side, rgba(10,14,12,.42), rgba(10,14,12,.26) 55%, rgba(10,14,12,0))"}} />
            {p.t}
          </span>;
      })}
    </div>
  );
};

const Grao: React.FC = () => {
  const f = useCurrentFrame();
  const i = Math.floor(f / 2);
  const g = Math.floor(random("g" + i) * 6);
  return (
    <AbsoluteFill style={{mixBlendMode: "overlay", opacity: 0.15}}>
      <Img src={staticFile(`tex/grao${g}.png`)} style={{width: 1080, height: 1920, transform: `scale(${random("a" + i) > 0.5 ? 1 : -1}, ${random("b" + i) > 0.5 ? 1 : -1})`}} />
    </AbsoluteFill>
  );
};

// Sons de papel, sempre bem abaixo da voz. "pico" é o instante mais forte do arquivo.
const Som: React.FC<{arq: string; em: number; pico: number; vol: number; vel?: number}> = ({arq, em, pico, vol, vel = 1}) => {
  const de = Math.round(em - (pico * 30) / vel);
  return (
    <Sequence from={Math.max(0, de)} durationInFrames={40}>
      <Audio src={staticFile(`sfx/${arq}.wav`)} volume={vol} playbackRate={vel} startFrom={Math.max(0, -de)} />
    </Sequence>
  );
};

const Sons: React.FC = () => {
  const t = 0.075, c = 0.045;
  return (
    <>
      <Som arq="tear2" em={BROLLS.festa.entra + 4} pico={0.18} vol={t} />
      <Som arq="tear1" em={BROLLS.festa.sai - 4} pico={0.15} vol={t} />
      <Som arq="tear1" em={BROLLS.janela.entra + 4} pico={0.15} vol={t} vel={0.93} />
      <Som arq="tear2" em={BROLLS.janela.sai - 4} pico={0.18} vol={t} vel={1.06} />
      <Som arq="tear2" em={BROLLS.homens.entra + 4} pico={0.18} vol={t} vel={0.95} />
      <Som arq="tear1" em={BROLLS.homens.sai - 4} pico={0.15} vol={t} vel={1.05} />
      <Som arq="card" em={4} pico={0.11} vol={c} />
      <Som arq="card" em={17} pico={0.11} vol={c} vel={1.08} />
      <Som arq="card" em={159} pico={0.11} vol={c} vel={0.92} />
      <Som arq="card" em={647} pico={0.11} vol={c} />
      <Som arq="card" em={679} pico={0.11} vol={c} vel={1.06} />
      <Som arq="tear2" em={708} pico={0.18} vol={t} vel={1.1} />
      <Som arq="card" em={1020} pico={0.11} vol={c} />
      <Som arq="card" em={1051} pico={0.11} vol={c} vel={1.05} />
      <Som arq="card" em={1122} pico={0.11} vol={c} vel={0.95} />
    </>
  );
};

const dentro = (f: number, [a, b]: readonly [number, number] | readonly number[]) => f >= a && f < b;

export const Reel: React.FC = () => {
  const f = useCurrentFrame();
  const ok = useFontes();
  if (!ok) return null;
  const cheio = Object.values(BROLLS).some((b) => f >= b.entra + RASGO && f < b.sai - RASGO);
  const mundo = dentro(f, [158, 189]) ? "f" : dentro(f, [646, 748]) ? "d" : dentro(f, [1019, 1154]) ? "e" : "";
  return (
    <AbsoluteFill style={{backgroundColor: "#000"}}>
      {!mundo && !cheio ? <Rosto /> : null}
      {mundo === "f" ? <Funciona /> : null}
      {mundo === "d" ? <DoisLados /> : null}
      {mundo === "e" ? <Frase /> : null}
      {dentro(f, TEXTO_GRANDE.abertura) ? <Abertura /> : null}
      <CenaBroll b={BROLLS.festa} id="festa" />
      <CenaBroll b={BROLLS.janela} id="janela" />
      <CenaBroll b={BROLLS.homens} id="homens" />
      <Legenda />
      <Grao />
      <Audio src={staticFile("voz.wav")} />
      <Sons />
    </AbsoluteFill>
  );
};
