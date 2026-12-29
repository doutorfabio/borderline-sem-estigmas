import React from "react";
import {AbsoluteFill, Img, OffthreadVideo, Sequence, interpolate, random, staticFile, useCurrentFrame, Easing} from "remotion";
import {C, COR, q, s} from "./dados";
import {FundoPapel, MarcaTexto, Reticula, Tex, Tira, passo} from "./Papel";
import {Estica} from "./Legenda";
import {FORTE, GRANDE, cabe, larg} from "./fontes";

const seg = {extrapolateLeft: "clamp", extrapolateRight: "clamp"} as const;

export const Aviso: React.FC<{cor?: string; y?: number}> = ({cor = COR.creme, y = 230}) => (
  <div style={{position: "absolute", left: 90, top: y, fontFamily: FORTE, fontWeight: 600, fontSize: 28, lineHeight: 1.2, color: cor, opacity: 0.88, textShadow: cor === COR.creme ? "0 1px 5px rgba(0,0,0,.85)" : undefined}}>
    Cenas fictícias,<br />criadas com IA
  </div>
);

// Uma linha de texto grande, com cada palavra batendo no momento em que é dita.
const Linha: React.FC<{palavras: [string, number][]; px: number; cor: string; y: number; w: number}> = ({palavras, px, cor, y, w}) => {
  const f = useCurrentFrame();
  return (
    <div style={{position: "absolute", top: y, left: 0, width: w, textAlign: "center", whiteSpace: "nowrap", fontFamily: GRANDE, fontSize: px, lineHeight: 1, letterSpacing: "-0.015em", color: cor}}>
      {palavras.map(([t, x], i) => {
        const d = f - s(x);
        const e = d < 1 ? 1.24 : d < 2 ? 0.94 : d < 3 ? 1.03 : 1;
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

// Peça de papel que cai na mesa em passos secos.
const Peca: React.FC<{entra: number; x: number; y: number; w: number; h?: number; rot?: number; id: string; vem?: [number, number]; children: React.ReactNode}> = ({entra, x, y, w, h, rot = 0, id, vem = [0, 90], children}) => {
  const f = useCurrentFrame();
  const d = f - entra;
  if (d < 0) return null;
  const k = Math.min(3, Math.floor(d / 2)), st = passo(f);
  const j = [1, 0.12, -0.05, 0][k];
  return (
    <div style={{position: "absolute", left: x, top: y, width: w, height: h, transform: `translate(${vem[0] * j}px,${vem[1] * j}px) rotate(${rot + [5, -1.6, 0.6, 0][k] + (random(id + (st % 5)) - 0.5) * 0.5}deg)`, filter: "drop-shadow(0 4px 3px rgba(0,0,0,.3)) drop-shadow(0 18px 20px rgba(0,0,0,.35))"}}>
      {children}
    </div>
  );
};

export const Recorte: React.FC<{arquivo: string; entra: number; desce: number}> = ({arquivo, entra, desce}) => {
  const f = useCurrentFrame();
  const k = Math.min(3, Math.floor((f - entra) / 2)), st = passo(f);
  const e = [1.1, 1.025, 1.045, 1.035][k];
  const g = [1.2, -0.4, 0.2, 0][k] + (random(`rec${st % 4}`) - 0.5) * 0.22;
  return (
    <AbsoluteFill style={{transform: `translateY(${desce}px) rotate(${g}deg) scale(${e})`, transformOrigin: "50% 100%"}}>
      <Sequence from={entra}>
        <OffthreadVideo src={staticFile(arquivo)} transparent muted style={{width: 1080, height: 1920}} />
      </Sequence>
    </AbsoluteFill>
  );
};

// As duas tiras da frase, no mesmo lugar na abertura e no fim.
export const Pergunta: React.FC<{t: [number, number, number, number]; y?: number; marca?: boolean; id?: string}> = ({t, y = 1152, marca = true, id = "ab"}) => {
  const p1 = 150, p2 = 84, folga = 52, g = 14;
  const w = (x: string, px: number) => larg(x, px) + folga;
  const a = w("DE", p1), b = w("NOVO", p1), c = w("ESSE", p2), d = w("ASSUNTO?", p2);
  const x1 = 540 - (a + g + b) / 2, x2 = 540 - (c + g + d) / 2;
  const T = (x: string, px: number, W: number, h: number) => (
    <div style={{position: "absolute", inset: 0, width: W, height: h, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: GRANDE, fontSize: px, lineHeight: 1, letterSpacing: "-0.015em", color: COR.verde}}>{x}</div>
  );
  return (
    <>
      <Tira id={id + "1"} x={x1} y={y + 8} w={a} h={176} cor="creme" rot={-2.2} entra={t[0]}>{T("DE", p1, a, 176)}</Tira>
      <Tira id={id + "2"} x={x1 + a + g} y={y} w={b} h={176} cor="creme" rot={1.2} entra={t[1]}>{T("NOVO", p1, b, 176)}</Tira>
      <Tira id={id + "3"} x={x2} y={y + 192} w={c} h={130} cor="creme" rot={1.4} entra={t[2]}>{T("ESSE", p2, c, 130)}</Tira>
      <Tira id={id + "4"} x={x2 + c + g} y={y + 186} w={d} h={130} cor="creme" rot={-1.1} entra={t[3]}>
        {marca ? <MarcaTexto id={id + "m"} x={18} y={30} w={d - 36} h={76} entra={t[3] + 7} dur={7} /> : null}
        {T("ASSUNTO?", p2, d, 130)}
      </Tira>
    </>
  );
};

/* ---------- só tipografia ---------- */

export const Funciona: React.FC = () => {
  const f = useCurrentFrame();
  const bate = s(5.28);
  const px = cabe("FUNCIONA", 880), alto = 3.1;
  const z = interpolate(f, [bate, q(189)], [1, 1.035], seg);
  if (f < bate)
    return (
      <AbsoluteFill>
        <FundoPapel cor="vermelho" id="f1" />
        <div style={{position: "absolute", left: 90, top: 560}}><Estica t="PORQUE" f0={q(140)} px={cabe("PORQUE", 880)} cor={COR.creme} alto={1.2} /></div>
        <div style={{position: "absolute", left: 90, top: 850}}><Estica t="A FRASE" f0={s(4.86)} px={cabe("A FRASE", 880)} cor="#EDB43A" alto={1.2} /></div>
      </AbsoluteFill>
    );
  return (
    <AbsoluteFill>
      <FundoPapel cor="creme" id="f2" />
      <AbsoluteFill style={{transform: `scale(${z})`}}>
        <MarcaTexto id="mfu" x={60} y={655} w={960} h={530} entra={bate + 2} dur={7} />
        <div style={{position: "absolute", left: 0, width: 1080, textAlign: "center", top: 962}}><Estica t="FUNCIONA" f0={bate} px={px} cor={COR.verde} alto={alto} atraso={0.6} /></div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const Sozinha: React.FC = () => {
  const f = useCurrentFrame();
  const so = s(15.62);
  const resta = f >= so;
  return (
    <AbsoluteFill>
      <FundoPapel cor="verde" id="sz" />
      {!resta ? (
        <>
          <div style={{position: "absolute", left: 90, top: 500}}><Estica t="SÓ QUE" f0={q(456)} px={cabe("SÓ QUE", 880)} cor={COR.creme} alto={1.25} atraso={0.4} /></div>
          <div style={{position: "absolute", left: 90, top: 800}}><Estica t="AGORA" f0={s(15.42)} px={cabe("AGORA", 880)} cor={COR.creme} alto={1.25} atraso={0.4} /></div>
        </>
      ) : (
        <>
          <AbsoluteFill style={{background: "radial-gradient(circle at 50% 48%, rgba(6,12,9,0) 0, rgba(6,12,9,.55) 420px, rgba(6,12,9,.86) 900px)"}} />
          <div style={{position: "absolute", left: 0, width: 1080, textAlign: "center", top: 850}}>
            <span style={{fontFamily: GRANDE, fontSize: 128, lineHeight: 1, color: "#EDB43A", display: "inline-block", letterSpacing: `${interpolate(f, [so, so + 18], [-0.01, 0.07], {...seg, easing: Easing.out(Easing.quad)})}em`}}>SOZINHA</span>
          </div>
        </>
      )}
    </AbsoluteFill>
  );
};

export const Fim: React.FC = () => {
  const px = cabe("PRA QUEM", 860), a = cabe("JÁ TE DISSE", 860);
  return (
    <AbsoluteFill>
      <FundoPapel cor="vermelho" id="fm" />
      <Reticula id="fmr" cor="#4E0E0B" fx={1100} fy={1950} raio={1500} op={0.5} />
      <div style={{position: "absolute", left: 110, top: 470}}>
        <Estica t="PRA " f0={s(40.05)} px={px} cor={COR.creme} alto={1.25} atraso={0.3} /><Estica t="QUEM" f0={s(40.2)} px={px} cor={COR.creme} alto={1.25} atraso={0.3} />
      </div>
      <div style={{position: "absolute", left: 110, top: 740}}>
        <Estica t="JÁ " f0={s(40.32)} px={a} cor="#EDB43A" alto={1.25} atraso={0.3} /><Estica t="TE " f0={s(40.42)} px={a} cor="#EDB43A" alto={1.25} atraso={0.3} /><Estica t="DISSE" f0={s(40.5)} px={a} cor="#EDB43A" alto={1.25} atraso={0.3} />
      </div>
      <Pergunta id="fp" t={[s(40.72), s(40.72) + 2, s(40.92), s(40.92) + 2]} />
    </AbsoluteFill>
  );
};

/* ---------- colagem ---------- */

const Balao: React.FC<{rasga: number}> = ({rasga}) => {
  const f = useCurrentFrame(), st = passo(f);
  const d = Math.max(0, f - rasga);
  const forma = "M40,60 Q300,10 650,46 Q730,60 722,190 Q730,330 640,352 L330,366 L236,470 L232,366 L70,352 Q10,330 18,190 Q8,84 40,60Z";
  const linhas = [[96, 118, 540], [96, 178, 470], [96, 238, 560], [96, 298, 330]];
  const meia = (lado: number) => {
    const z = Array.from({length: 17}, (_, i) => `${(380 + (i % 2 ? 26 : -26) + (random("bz" + i) - 0.5) * 30).toFixed(0)}px ${i * 32 - 20}px`);
    const poli = lado < 0 ? `polygon(-40px -40px, ${z.join(",")}, -40px 520px)` : `polygon(800px -40px, ${z.join(",")}, 800px 520px)`;
    return (
      <div style={{position: "absolute", inset: 0, clipPath: d ? poli : lado < 0 ? undefined : "polygon(0 0,0 0,0 0)", transform: `translate(${lado * d * 40}px,${d * d * 1.6 - d * 8}px) rotate(${lado * d * 3.2}deg)`}}>
        <svg width={760} height={480} style={{overflow: "visible"}}>
          <defs><clipPath id={`bl${lado}`}><path d={forma} /></clipPath></defs>
          <path d={forma} fill="#FBF7EC" stroke="#FBF7EC" strokeWidth={18} strokeLinejoin="round" />
          <image href={staticFile("tex/verde.jpg")} width={1200} height={2040} clipPath={`url(#bl${lado})`} />
          {linhas.map(([x, y, w], i) => {
            const n = 11, p = interpolate(f, [q(189) - 6 + i * 2, q(189) + i * 2], [0.2, 1], seg);
            const pts = Array.from({length: n + 1}, (_, j) => `${x + (w * p * j) / n},${y + (j % 2 ? 15 : -15) + (random(`bl${i}${j}${st % 3}`) - 0.5) * 9}`);
            return <polyline key={i} points={pts.join(" ")} fill="none" stroke={i === 2 ? "#EDB43A" : COR.creme} strokeWidth={13} strokeLinecap="round" strokeLinejoin="round" />;
          })}
        </svg>
      </div>
    );
  };
  return <>{meia(-1)}{meia(1)}</>;
};

export const Calada: React.FC = () => {
  const e = q(189);
  return (
    <AbsoluteFill>
      <FundoPapel cor="creme" id="ca" />
      <Reticula id="car" cor={COR.vermelho} fx={1080} fy={1500} raio={1250} op={0.75} />
      <Peca id="cam" entra={e} x={130} y={470} w={860} vem={[0, 160]}><Img src={staticFile("mulher-a.png")} style={{width: 860}} /></Peca>
      <Peca id="cab" entra={e} x={96} y={232} w={760} rot={-2} vem={[-60, 0]}><Balao rasga={s(6.46)} /></Peca>
      <Tira id="cat" x={100} y={1210} w={880} h={250} cor="vermelho" miolo={COR.creme} rot={-2} entra={e} >
        <Linha palavras={[["A", 6.3], ["PESSOA", 6.32]]} px={78} cor={COR.creme} y={26} w={880} />
        <Linha palavras={[["PARA", 6.46], ["DE", 6.68], ["FALAR", 6.84]]} px={cabe("PARA DE FALAR", 800)} cor={COR.creme} y={116} w={880} />
      </Tira>
      <Aviso cor={COR.verde} y={1090} />
    </AbsoluteFill>
  );
};

export const Casa: React.FC = () => {
  const f = useCurrentFrame(), e = q(213), st = passo(f);
  const z = interpolate(f, [e, q(261)], [1, 1.05]);
  const jan: [number, number, number][] = [[0, 150, 330], [2, 470, 330], [3, 150, 730], [4, 470, 730]];
  return (
    <AbsoluteFill>
      <FundoPapel cor="verde" id="cs" />
      <Reticula id="csr" cor="#0C1A13" fx={0} fy={300} raio={1500} op={0.6} />
      <AbsoluteFill style={{transform: `scale(${z})`, transformOrigin: "50% 60%"}}>
        <Peca id="lua" entra={e + 1} x={770} y={250} w={190} vem={[60, -60]}>
          <svg width={190} height={190} style={{overflow: "visible"}}><circle cx={95} cy={95} r={92} fill="#FBF7EC" /><circle cx={95} cy={95} r={80} fill="#EDB43A" /></svg>
        </Peca>
        <Peca id="csa" entra={e} x={170} y={330} w={740} h={1590} vem={[0, 260]} rot={-0.6}>
          <svg width={740} height={1600} viewBox="0 0 860 1860" preserveAspectRatio="xMidYMin meet" style={{overflow: "visible"}}>
            <defs><clipPath id="cp"><path d="M60,300 L800,290 L812,1900 L48,1900Z" /></clipPath><clipPath id="ct"><path d="M-20,318 L425,8 L884,300 L858,352 L428,84 L14,366Z" /></clipPath></defs>
            <path d="M60,300 L430,40 L800,290 L812,1900 L48,1900Z" fill="#FBF7EC" stroke="#FBF7EC" strokeWidth={22} strokeLinejoin="round" />
            <image href={staticFile("tex/creme.jpg")} width={1200} height={2040} clipPath="url(#cp)" />
            <path d="M430,62 L770,290 L90,300Z" fill={COR.creme} />
            <path d="M-20,318 L425,8 L884,300 L858,352 L428,84 L14,366Z" fill="#FBF7EC" stroke="#FBF7EC" strokeWidth={16} strokeLinejoin="round" />
            <image href={staticFile("tex/vermelho.jpg")} width={1200} height={2040} clipPath="url(#ct)" />
            {jan.map(([i, x, y], n) => {
              const on = f >= e + 3 + n * 3;
              return (
                <g key={i} transform={`rotate(${(random("jr" + i) - 0.5) * 2.4} ${x + 120} ${y + 180})`}>
                  <rect x={x - 12} y={y - 12} width={264} height={370} fill={COR.verde} />
                  {on ? <image href={staticFile(`janela-${i}.jpg`)} x={x} y={y} width={240} height={346} preserveAspectRatio="xMidYMid slice" style={{filter: `brightness(${1 + (random("lz" + i + (st % 4)) - 0.5) * 0.08})`}} /> : <rect x={x} y={y} width={240} height={346} fill="#16261D" />}
                </g>
              );
            })}
          </svg>
        </Peca>
      </AbsoluteFill>
      <Tira id="cs1" x={90} y={1226} w={560} h={116} cor="creme" rot={-1.6} entra={s(7.1)}>
        <Linha palavras={[["E", 7.1], ["A", 7.34], ["CASA", 7.44], ["FICA", 7.68]]} px={cabe("E A CASA FICA", 490)} cor={COR.verde} y={(116 - cabe("E A CASA FICA", 490)) / 2} w={560} />
      </Tira>
      <Tira id="cs2" x={330} y={1322} w={640} h={166} cor="mostarda" rot={1.4} entra={s(8.14)}>
        <Linha palavras={[["EM", 8.14], ["PAZ", 8.28]]} px={132} cor={COR.verde} y={17} w={640} />
      </Tira>
      <Aviso />
    </AbsoluteFill>
  );
};

// Traço de pincel que se desenha.
const Traco: React.FC<{d: string; comp: number; de: number; ate: number; cor: string; larg?: number; id: string}> = ({d, comp, de, ate, cor, larg: w = 20, id}) => {
  const f = useCurrentFrame(), st = passo(f);
  const p = interpolate(f, [de, ate], [0, 1], {...seg, easing: Easing.inOut(Easing.quad)});
  if (f < de) return null;
  return (
    <g transform={`translate(${(random(id + (st % 4)) - 0.5) * 3},${(random(id + "y" + (st % 4)) - 0.5) * 3})`} fill="none" stroke={cor} strokeLinecap="round" strokeLinejoin="round">
      <path d={d} strokeWidth={w} strokeDasharray={comp} strokeDashoffset={comp * (1 - p)} />
    </g>
  );
};

export const Volta: React.FC = () => {
  const e = q(546);
  const pa = cabe("ASSUNTO,", 560), pd = cabe("DESCULPA?", 560), pt = cabe("POR QUE ELA VOLTAVA NO", 700);
  return (
    <AbsoluteFill>
      <FundoPapel cor="mostarda" id="vo" />
      <Reticula id="vor" cor={COR.verde} fx={-40} fy={1900} raio={1350} op={0.75} />
      <Peca id="vom" entra={e} x={120} y={600} w={860} vem={[0, 180]}><Img src={staticFile("mulher-b.png")} style={{width: 860}} /></Peca>
      <Tira id="vo1" x={100} y={232} w={770} h={116} cor="verde" miolo={COR.creme} rot={-1.3} entra={e}>
        <Linha palavras={[["POR", 18.14], ["QUE", 18.24], ["ELA", 18.36], ["VOLTAVA", 18.5], ["NO", 18.9]]} px={pt} cor={COR.creme} y={(116 - pt) / 2} w={770} />
      </Tira>
      <Tira id="vo2" x={120} y={344} w={640} h={164} cor="creme" rot={1.2} entra={s(18.98)}>
        <Linha palavras={[["ASSUNTO,", 18.98]]} px={pa} cor={COR.verde} y={(158 - pa) / 2} w={640} />
      </Tira>
      <Tira id="vo3" x={100} y={532} w={560} h={98} cor="creme" rot={-1.5} entra={s(19.26)}>
        <Linha palavras={[["SE", 19.26], ["JÁ", 19.42], ["TEVE", 19.54], ["ATÉ", 19.78]]} px={52} cor={COR.verde} y={23} w={560} />
      </Tira>
      <Tira id="vo4" x={120} y={622} w={650} h={264} cor="vermelho" miolo={COR.creme} rot={1} entra={s(19.98)}>
        <Linha palavras={[["PEDIDO", 19.98], ["DE", 20.38]]} px={84} cor={COR.creme} y={30} w={650} />
        <Linha palavras={[["DESCULPA?", 20.54]]} px={pd} cor={COR.creme} y={126} w={650} />
      </Tira>
      <svg width={1080} height={1920} style={{position: "absolute", inset: 0, filter: "drop-shadow(0 4px 3px rgba(0,0,0,.25))"}}>
        <Traco id="s1" d="M800,790 C1010,770 1020,440 812,424" comp={560} de={s(20.6)} ate={s(20.6) + 8} cor={COR.verde} larg={24} />
        <Traco id="s1" d="M868,372 L806,424 L872,478" comp={180} de={s(20.6) + 7} ate={s(20.6) + 11} cor={COR.verde} larg={24} />
      </svg>
      <Aviso cor={COR.verde} y={940} />
    </AbsoluteFill>
  );
};

export const DoisLados: React.FC = () => {
  const f = useCurrentFrame(), e = q(637), st = passo(f);
  const res = s(22.6), abre = f >= res, vira = s(23.51), W = 820, x = 118;
  const g1 = 80, g2 = cabe("RESOLVEU", W - 80), g3 = cabe("AINDA DÓI", W - 80);
  const pr = interpolate(f, [vira, vira + 5], [0, 1], {...seg, easing: Easing.out(Easing.quad)});
  return (
    <AbsoluteFill>
      <FundoPapel cor="creme" id="dl" />
      <Reticula id="dlg" cor={COR.verde} fx={-60} fy={1250} raio={980} op={0.8} />
      {f >= vira ? (
        <div style={{position: "absolute", inset: 0, transform: `translateX(${(1 - pr) * 620}px)`}}>
          <div style={{position: "absolute", left: 560, top: -80, width: 700, height: 2100, transform: `rotate(${4 + (random("pl" + (st % 5)) - 0.5) * 0.3}deg)`}}>
            <Tira id="painel" x={0} y={0} w={700} h={2080} cor="vermelho" miolo="#FBF7EC" entra={vira - 15} />
          </div>
        </div>
      ) : null}
      <Recorte arquivo="corte2-b.webm" entra={e} desce={536} />
      <Tira id="dl1" x={x} y={232} w={abre ? W : 560} h={abre ? 288 : 132} cor="verde" miolo={COR.creme} rot={f >= vira ? -2.4 : -1.3} entra={e}>
        <Linha palavras={[["PRA", 21.5], ["VOCÊ", 21.68]]} px={g1} cor={COR.creme} y={26} w={abre ? W : 560} />
        {abre ? <Linha palavras={[["RESOLVEU", 22.6]]} px={g2} cor={COR.creme} y={112} w={W} /> : null}
      </Tira>
      <Tira id="dl2" x={x + 26} y={486} w={W} h={244} cor="vermelho" miolo={COR.creme} rot={1.5} entra={vira} rasga>
        <Linha palavras={[["PRA", 23.51], ["ELA", 23.58]]} px={g1} cor={COR.creme} y={20} w={W} />
        <Linha palavras={[["AINDA", 23.85], ["DÓI", 24.25]]} px={g3} cor={COR.creme} y={106} w={W} />
      </Tira>
    </AbsoluteFill>
  );
};

export const Trocar: React.FC = () => {
  const f = useCurrentFrame(), e = q(954), risca = s(31.92), some = s(32.12), nova = s(32.32);
  const d = Math.max(0, f - some);
  return (
    <AbsoluteFill>
      <FundoPapel cor="verde" id="tr" />
      <Reticula id="trr" cor="#0C1A13" fx={1100} fy={1900} raio={1500} op={0.6} />
      <div style={{position: "absolute", left: 90, top: 470, whiteSpace: "nowrap"}}>
        <Estica t="É SÓ " f0={e} px={cabe("É SÓ TROCAR", 880)} cor={COR.creme} alto={1.3} atraso={0.3} /><Estica t="TROCAR" f0={risca} px={cabe("É SÓ TROCAR", 880)} cor="#EDB43A" alto={1.3} atraso={0.3} />
      </div>
      <div style={{position: "absolute", inset: 0, transform: `translate(${d * d * 5}px,${d * d * 3 - d * 14}px) rotate(${d * 2.2}deg)`}}>
        <Pergunta id="tq" t={[e - 9, e - 9, e - 9, e - 9]} y={840} marca={false} />
        <svg width={1080} height={1920} style={{position: "absolute", inset: 0}}>
          <Traco id="r1" d="M170,1110 C420,1010 700,960 930,880" comp={820} de={risca} ate={risca + 4} cor={COR.vermelho} larg={30} />
          <Traco id="r2" d="M190,900 C430,980 690,1040 910,1120" comp={800} de={risca + 2} ate={risca + 6} cor={COR.vermelho} larg={30} />
        </svg>
      </div>
      <Tira id="trn" x={110} y={860} w={860} h={250} cor="creme" rot={-1.8} entra={nova}>
        <Linha palavras={[["A", 32.32], ["FRASE", 32.4]]} px={cabe("A FRASE", 740)} cor={COR.verde} y={(250 - cabe("A FRASE", 740)) / 2} w={860} />
      </Tira>
    </AbsoluteFill>
  );
};

export const Frase: React.FC = () => {
  const W1 = 780, W2 = 880, W3 = 836, e = q(1012);
  const a = cabe("EU TÔ CANSADO AGORA", W1 - 70);
  const b1 = cabe("EU SEI QUE ISSO AINDA", W2 - 90), b2 = cabe("TÁ DOENDO EM VOCÊ", W2 - 90);
  const c = cabe("AMANHÃ A GENTE CONVERSA", W3 - 70);
  const xD = (W2 - larg("TÁ DOENDO EM VOCÊ", b2)) / 2 + larg("TÁ ", b2);
  return (
    <AbsoluteFill>
      <FundoPapel cor="verde" id="fr" />
      <Reticula id="frr" cor="#0C1A13" fx={1140} fy={300} raio={1500} op={0.55} />
      <Recorte arquivo="corte2-c.webm" entra={e} desce={514} />
      <Tira id="fr1" x={104} y={236} w={W1} h={122} cor="creme" rot={-1.5} entra={e}>
        <Linha palavras={[["EU", 33.97], ["TÔ", 34.03], ["CANSADO", 34.12], ["AGORA", 34.54]]} px={a} cor={COR.verde} y={(122 - a) / 2} w={W1} />
      </Tira>
      <Tira id="fr2" x={100} y={350} w={W2} h={204} cor="creme" rot={1.0} entra={s(35.0)}>
        <Linha palavras={[["EU", 35.0], ["SEI", 35.17], ["QUE", 35.4], ["ISSO", 35.53], ["AINDA", 35.7]]} px={b1} cor={COR.verde} y={28} w={W2} />
        <MarcaTexto id="mfr" x={xD - 8} y={28 + b1 + 14} w={larg("DOENDO", b2) + 18} h={b2 * 0.92} entra={s(36.37)} dur={6} />
        <Linha palavras={[["TÁ", 36.1], ["DOENDO", 36.3], ["EM", 36.7], ["VOCÊ", 36.8]]} px={b2} cor={COR.verde} y={28 + b1 + 10} w={W2} />
      </Tira>
      <Tira id="fr3" x={118} y={548} w={W3} h={122} cor="mostarda" rot={-1.2} entra={s(37.38)}>
        <Linha palavras={[["AMANHÃ", 37.38], ["A", 37.57], ["GENTE", 37.6], ["CONVERSA", 37.74]]} px={c} cor={COR.verde} y={(122 - c) / 2} w={W3} />
      </Tira>
    </AbsoluteFill>
  );
};

// Dez riscos de giz na parede, um por vez.
export const DezRiscos: React.FC = () => {
  const t = s(25.8);
  return (
    <svg width={1080} height={1920} style={{position: "absolute", inset: 0, filter: "drop-shadow(0 3px 5px rgba(0,0,0,.6))"}}>
      {Array.from({length: 10}, (_, i) => {
        const g = Math.floor(i / 5), j = i % 5, x = 112 + g * 240, y = 372;
        const r = (n: string) => (random(`dz${i}${n}`) - 0.5) * 14;
        const d = j < 4 ? `M${x + j * 42 + r("a")},${y + r("b")} L${x + j * 42 + r("c")},${y + 168 + r("d")}` : `M${x - 26},${y + 132 + r("e")} L${x + 156},${y + 30 + r("f")}`;
        return <Traco key={i} id={"dz" + i} d={d} comp={225} de={t + i * 2} ate={t + i * 2 + 2} cor={j === 4 ? "#EDB43A" : COR.creme} larg={16} />;
      })}
    </svg>
  );
};
export type {Tex};
void C;

// Frase fixa: inteira desde o quadro 0, no alto, escrita normal, até a primeira troca de cena.
export const FraseFixa: React.FC = () => {
  const f = useCurrentFrame();
  // cada palavra dá um pulso curto quando é dita
  const P = ({x, n, cor = "#FBF7EC"}: {x: string; n: number; cor?: string}) => (
    <span style={{display: "inline-block", color: cor, transform: `scale(${[1.09, 1.05, 0.985][f - n] ?? 1})`, WebkitTextStroke: "11px #131d17", paintOrder: "stroke fill", textShadow: "0 5px 0 rgba(12,18,15,.7), 0 10px 26px rgba(0,0,0,.55)"}}>{x}</span>
  );
  const linha = {display: "flex", justifyContent: "center", gap: 28, whiteSpace: "nowrap", fontFamily: FORTE, fontWeight: 800, fontSize: 116, lineHeight: "116px", letterSpacing: "-0.02em"} as const;
  return (
    <div style={{position: "absolute", left: 90, width: 900, top: 220}}>
      <div style={{display: "flex", justifyContent: "center", marginBottom: 6}}>
        <span style={{fontFamily: FORTE, fontWeight: 800, fontSize: 46, lineHeight: "62px", padding: "0 24px", color: "#FBF7EC", backgroundColor: COR.vermelho, borderRadius: 8}}>Borderline</span>
      </div>
      <div style={linha}><P x="De" n={1} /><P x="novo" n={3} /></div>
      <div style={linha}><P x="esse" n={11} /><P x="assunto?" n={16} cor="#EDB43A" /></div>
    </div>
  );
};
