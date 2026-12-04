import React, { createContext, useContext, useEffect } from "react";
import { N } from "./narracao";
import {
  AbsoluteFill,
  Audio,
  Easing,
  Img,
  Sequence,
  continueRender,
  delayRender,
  interpolate,
  random,
  staticFile,
  useCurrentFrame,
} from "remotion";

// Versão narrada (voz feminina dele, VeniceAI) do Reel Parou de explodir.
// Cada palavra entra na tela quando é dita.
// 1080x1920, 30 qps. Texto igual ao carrossel publicado.
// Papel creme, tinta preta, faixa vermelha, como os slides.

export const FPS = 30;
const W = 1080;
const H = 1920;

const CREME = "#EEE5D5";
const TINTA = "#121212";
const VERMELHO = "#A3271F";
const CREME_FAIXA = "#F4EADB";
const CINZA = "#B9B1A3";

// Área segura: 5% à esquerda (54 px), 12% à direita (texto até 950 px),
// nada de texto nos 20% de baixo (abaixo de 1536 px).
const ESQ = 60;
const LARG = 880; // 60 a 940

const SemTexto = createContext(false);
const useOculta = (): React.CSSProperties => (useContext(SemTexto) ? { visibility: "hidden" } : {});

const DISPLAY = "AntonPE";
const CORPO = "BarlowPE";

const clamp = {
  extrapolateLeft: "clamp",
  extrapolateRight: "clamp",
} as const;

const io = (
  f: number,
  a: number,
  b: number,
  from: number,
  to: number,
  ease: (t: number) => number = Easing.out(Easing.cubic),
) => interpolate(f, [a, b], [from, to], { ...clamp, easing: ease });

const src = (p: string) => staticFile(`parou-de-explodir/${p}`);

// ---------- fontes ----------
let fontesOk = false;
const useFontes = () => {
  useEffect(() => {
    if (fontesOk) return;
    const h = delayRender("fontes");
    const a = new FontFace(
      DISPLAY,
      `url('${staticFile("fonts/anton.woff2")}') format('woff2')`,
    );
    const b = new FontFace(
      CORPO,
      `url('${staticFile("fonts/barlow-condensed-600.woff2")}') format('woff2')`,
      { weight: "600" },
    );
    Promise.all([a.load(), b.load()]).then(([fa, fb]) => {
      document.fonts.add(fa);
      document.fonts.add(fb);
      fontesOk = true;
      continueRender(h);
    });
  }, []);
};

// ---------- papel ----------
const Grao: React.FC<{ opacity?: number }> = ({ opacity = 0.18 }) => (
  <AbsoluteFill
    style={{
      opacity,
      mixBlendMode: "multiply",
      backgroundImage: `url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='300' height='300'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='3' stitchTiles='stitch'/><feColorMatrix values='0 0 0 0 0.45  0 0 0 0 0.4  0 0 0 0 0.33  0 0 0 0.55 0'/></filter><rect width='300' height='300' filter='url(%23n)'/></svg>")`,
      pointerEvents: "none",
    }}
  />
);

const Papel: React.FC<{ children?: React.ReactNode }> = ({ children }) => (
  <AbsoluteFill style={{ backgroundColor: CREME }}>
    {children}
    <Grao />
  </AbsoluteFill>
);

// ---------- tremor de impacto ----------
const tremor = (f: number, at: number, força = 10, dur = 9) => {
  const t = f - at;
  if (t < 0 || t > dur) return { x: 0, y: 0 };
  const k = (1 - t / dur) * força;
  return {
    x: (random(`tx${at}-${t}`) - 0.5) * 2 * k,
    y: (random(`ty${at}-${t}`) - 0.5) * 2 * k,
  };
};

// ---------- palavras que sobem ----------
type Peca = { t: string; cor?: string };

const parse = (texto: string, cor?: string): Peca[] =>
  texto.split(" ").map((t) => ({ t, cor }));

const Palavras: React.FC<{
  pecas: Peca[];
  inicio: number;
  passo?: number;
  saida?: number;
  style?: React.CSSProperties;
  dur?: number;
  tempos?: number[];
}> = ({ pecas, inicio, passo = 1.6, saida, style, dur = 8, tempos }) => {
  const f = useCurrentFrame();
  const oc = useOculta();
  const fora =
    saida !== undefined ? io(f, saida, saida + 7, 0, 1, Easing.in(Easing.cubic)) : 0;
  return (
    <div
      style={{
        ...style,
        ...oc,
        opacity: 1 - fora,
        transform: `translateY(${-40 * fora}px)`,
      }}
    >
      {pecas.map((p, i) => {
        const s = tempos ? tempos[i] - 2 : inicio + i * passo;
        const o = io(f, s, s + dur, 0, 1);
        const y = io(f, s, s + dur, 46, 0, Easing.out(Easing.back(1.4)));
        const b = io(f, s, s + dur * 0.7, 10, 0);
        return (
          <span
            key={i}
            style={{
              display: "inline-block",
              opacity: o,
              transform: `translateY(${y}px)`,
              filter: b > 0.2 ? `blur(${b}px)` : undefined,
              color: p.cor,
              marginRight: "0.22em",
              whiteSpace: "pre",
            }}
          >
            {p.t}
          </span>
        );
      })}
    </div>
  );
};

// ---------- faixa vermelha (ou preta) que entra varrendo ----------
const Faixa: React.FC<{
  linhas: string[];
  inicio: number;
  top: number;
  size: number;
  cor?: string;
  corTexto?: string;
  left?: number;
  padX?: number;
}> = ({
  linhas,
  inicio,
  top,
  size,
  cor = VERMELHO,
  corTexto = CREME_FAIXA,
  left = 54,
  padX = 12,
}) => {
  const f = useCurrentFrame();
  const oc = useOculta();
  return (
    <div style={{ position: "absolute", left, top, ...oc }}>
      {linhas.map((l, i) => {
        const s = inicio + i * 4;
        const sx = io(f, s, s + 7, 0, 1, Easing.out(Easing.exp));
        const tx = io(f, s + 3, s + 12, -60, 0, Easing.out(Easing.cubic));
        const to = io(f, s + 3, s + 10, 0, 1);
        return (
          <div key={i} style={{ position: "relative", marginBottom: 6 }}>
            <div
              style={{
                position: "absolute",
                inset: 0,
                backgroundColor: cor,
                transform: `scaleX(${sx})`,
                transformOrigin: "left center",
              }}
            />
            <div
              style={{
                position: "relative",
                fontFamily: DISPLAY,
                fontSize: size,
                lineHeight: 1.12,
                color: corTexto,
                padding: `0 ${padX}px`,
                whiteSpace: "nowrap",
                opacity: to,
                transform: `translateX(${tx}px)`,
              }}
            >
              {l}
            </div>
          </div>
        );
      })}
    </div>
  );
};

// ---------- confete ----------
const CORES = ["#E94F8A", "#F2C14E", "#4FB0E9", "#9B5DE5", "#F25C3B", "#F7E3A1", "#E6E6E6"];

const Confete: React.FC<{
  n: number;
  seed: string;
  t: number; // tempo em quadros já congelado ou não
  area: { top: number; height: number };
  escala?: number;
  blur?: number;
  opacity?: number;
}> = ({ n, seed, t, area, escala = 1, blur = 0, opacity = 1 }) => {
  const itens = new Array(n).fill(0).map((_, i) => {
    const r = (k: string) => random(`${seed}-${i}-${k}`);
    const vel = (1.6 + r("v") * 2.4) * escala;
    const total = area.height + 160;
    const y = ((r("y") * total + vel * t) % total) - 80;
    const x = r("x") * W + Math.sin(t / (14 + r("s") * 20) + r("p") * 6) * 26 * escala;
    const rot = r("r") * 360 + t * (r("rv") - 0.5) * 14;
    const flip = Math.cos(t / (6 + r("f") * 8) + r("fp") * 6);
    const w = (10 + r("w") * 12) * escala;
    return (
      <div
        key={i}
        style={{
          position: "absolute",
          left: x,
          top: area.top + y,
          width: w,
          height: w * 0.62,
          backgroundColor: CORES[Math.floor(r("c") * CORES.length)],
          transform: `rotate(${rot}deg) scaleY(${flip})`,
          borderRadius: 2,
          opacity: 0.92,
        }}
      />
    );
  });
  return (
    <AbsoluteFill
      style={{
        filter: blur ? `blur(${blur}px)` : undefined,
        opacity,
        pointerEvents: "none",
      }}
    >
      {itens}
    </AbsoluteFill>
  );
};

// ---------- foto em painel ----------
const Foto: React.FC<{
  arq: string;
  top: number;
  height: number;
  escala: number;
  x?: number;
  y?: number;
  pos?: string;
  filtro?: string;
  children?: React.ReactNode;
}> = ({ arq, top, height, escala, x = 0, y = 0, pos = "50% 40%", filtro, children }) => (
  <div
    style={{
      position: "absolute",
      left: 0,
      top,
      width: W,
      height,
      overflow: "hidden",
    }}
  >
    <div
      style={{
        position: "absolute",
        inset: 0,
        transform: `translate(${x}px, ${y}px) scale(${escala})`,
        filter: filtro,
      }}
    >
      <Img
        src={src(arq)}
        style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: pos }}
      />
    </div>
    {children}
  </div>
);

// ============ tempos pela narração ============
// fr(i): quadro global em que a palavra i da narração começa.
const fr = (i: number) => Math.round(N[i] * FPS);
const seq = (a: number, b: number, pular: number[] = []) => {
  const o: number[] = [];
  for (let i = a; i <= b; i++) if (pular.indexOf(i) < 0) o.push(fr(i));
  return o;
};

export const INI = {
  c1: 0,
  c2: fr(9) - 8,
  c3: fr(67) - 9,
  c4: fr(106) - 10,
  c5: fr(158) - 10,
  c6: fr(181) - 10,
  c7: fr(201) - 10,
  c8: fr(273) - 10,
};
export const TOTAL = Math.round(103.25 * FPS) + 40;

// converte quadros globais para o quadro local da cena
const loc = (arr: number[], cena: keyof typeof INI) => arr.map((v) => v - INI[cena]);
const L1 = (i: number, cena: keyof typeof INI) => fr(i) - INI[cena];

// ============ CENA 1: capa ============
const PALAVRA_EXPLODE = "EXPLODIR.";
const Cena1: React.FC = () => {
  const f = useCurrentFrame();
  const oc = useOculta();
  const EX = L1(4, "c1");
  const IMPACTO = L1(5, "c1") + 4;
  const tr = tremor(f, IMPACTO, 12);
  const tConf = Math.min(f, IMPACTO + 2) + 40;
  const fotoEsc = io(f, 0, INI.c2, 1.0, 1.05, Easing.inOut(Easing.sin));
  const sat = io(f, IMPACTO, IMPACTO + 30, 1, 0.72);
  const top = 700;
  const fh = H - top;
  const foto = (arq: string) => (
    <Foto arq={arq} top={top} height={fh} escala={fotoEsc} pos="50% 22%" filtro={`saturate(${sat})`} />
  );
  return (
    <Papel>
      <AbsoluteFill style={{ transform: `translate(${tr.x}px, ${tr.y}px)` }}>
        {foto("festa-triste.png")}
        <div style={{ position: "absolute", left: 0, top, width: W, height: fh, overflow: "hidden" }}>
          <Confete n={40} seed="c1b" t={tConf * 0.8} area={{ top: -40, height: fh }} escala={0.7} blur={2.2} />
        </div>
        {foto("moca-triste.png")}
        <div style={{ position: "absolute", left: 0, top, width: W, height: fh, overflow: "hidden" }}>
          <Confete n={26} seed="c1f" t={tConf} area={{ top: -40, height: fh }} escala={1.35} blur={1} />
        </div>
        <div
          style={{
            position: "absolute",
            left: ESQ,
            top: 150,
            width: LARG,
            ...oc,
            fontFamily: DISPLAY,
            fontSize: 126,
            lineHeight: 0.98,
            color: TINTA,
            letterSpacing: -1,
          }}
        >
          <div style={{ whiteSpace: "nowrap" }}>BORDERLINE PAROU</div>
          <div style={{ whiteSpace: "nowrap" }}>
            DE{" "}
            {PALAVRA_EXPLODE.split("").map((c, i) => {
              const r = (k: string) => random(`ex-${i}-${k}`);
              const treme = io(f, 6, EX, 0, 1) * (1 - io(f, EX, EX + 1, 0, 1));
              const jx = treme * (r("jx" + f) - 0.5) * 8;
              const jy = treme * (r("jy" + f) - 0.5) * 8;
              const out =
                io(f, EX, EX + 10, 0, 1, Easing.out(Easing.exp)) *
                (1 - io(f, EX + 10, EX + 22, 0, 1, Easing.in(Easing.exp)));
              const ang = (r("a") - 0.5) * Math.PI * 1.4 - Math.PI / 2;
              const dist = 60 + r("d") * 130;
              const dx = Math.cos(ang) * dist * out + jx;
              const dy = Math.sin(ang) * dist * out + jy;
              const rot = (r("r") - 0.5) * 70 * out;
              const aperta = io(f, EX + 18, EX + 26, 0, 1, Easing.out(Easing.back(2)));
              return (
                <span
                  key={i}
                  style={{
                    display: "inline-block",
                    transform: `translate(${dx}px, ${dy}px) rotate(${rot}deg) scaleY(${1 - 0.06 * aperta})`,
                    transformOrigin: "50% 100%",
                  }}
                >
                  {c}
                </span>
              );
            })}
          </div>
        </div>
        <Faixa linhas={["TAMBÉM PAROU DE RIR."]} inicio={IMPACTO - 6} top={440} size={100} />
      </AbsoluteFill>
    </Papel>
  );
};

// ============ CENA 2: carro ============
const C2 = [
  {
    i: 9,
    p: [
      ...parse("Faz uns três meses que ela não"),
      ...parse("bate a porta", VERMELHO),
      ...parse("daquele jeito que assustava todo mundo,"),
    ],
    t: () => seq(9, 24),
  },
  { i: 25, p: [...parse("e a família ficou"), ...parse("aliviada.", VERMELHO)], t: () => seq(25, 29) },
  {
    i: 30,
    p: [
      ...parse("Em contrapartida, ela"),
      ...parse("não ri mais", VERMELHO),
      ...parse("das piadas do pai como ria antes."),
    ],
    t: () => seq(30, 42),
  },
  {
    i: 43,
    p: [...parse("Parou de cantarolar", VERMELHO), ...parse("no banco de trás do carro")],
    t: () => seq(43, 51),
  },
  {
    i: 52,
    p: [
      ...parse("e, quando alguém pergunta, diz que"),
      ...parse("está tudo bem,", VERMELHO),
      ...parse("que só quer ficar em casa."),
    ],
    t: () => seq(52, 66),
  },
];

const Cena2: React.FC = () => {
  const f = useCurrentFrame();
  const fim = INI.c3 - INI.c2;
  const k = C2.map((c) => L1(c.i, "c2"));
  const entra = io(f, 0, 14, -1, 0, Easing.out(Easing.exp));
  const x = interpolate(f, [0, k[1], k[2], k[2] + 50, fim], [-200, -230, 150, 190, 200], {
    ...clamp,
    easing: Easing.inOut(Easing.cubic),
  });
  const esc = interpolate(f, [0, k[4], fim], [1.32, 1.36, 1.55], { ...clamp, easing: Easing.inOut(Easing.cubic) });
  const yEsc = interpolate(f, [k[4], fim], [0, 120], { ...clamp, easing: Easing.inOut(Easing.cubic) });
  const tr = tremor(f, L1(16, "c2") + 2, 7, 8);
  return (
    <Papel>
      <div style={{ position: "absolute", inset: 0, transform: `translate(${tr.x}px, ${tr.y + entra * 300}px)` }}>
        <Foto arq="carro.png" top={0} height={1010} escala={esc} x={x} y={yEsc} pos="50% 20%" />
      </div>
      {C2.map((c, i) => {
        const a = k[i] - 4;
        const b = i < C2.length - 1 ? k[i + 1] - 4 : fim + 10;
        return (
          <Palavras
            key={i}
            pecas={c.p}
            inicio={0}
            tempos={loc(c.t(), "c2")}
            saida={i < C2.length - 1 ? b - 6 : undefined}
            style={{
              position: "absolute",
              left: ESQ,
              top: 1066,
              width: LARG,
              fontFamily: DISPLAY,
              fontSize: 84,
              lineHeight: 1.08,
              color: TINTA,
              display: f >= a && f < b + 2 ? "block" : "none",
            }}
          />
        );
      })}
    </Papel>
  );
};

// ============ CENA 3: interruptor ============
const Cena3: React.FC = () => {
  const f = useCurrentFrame();
  const fim = INI.c4 - INI.c3;
  const CLIQUE = L1(74, "c3") + 12;
  const luz = io(f, CLIQUE, CLIQUE + 5, 1, 0.3, Easing.out(Easing.quad));
  const aperto = 1 + 0.012 * Math.sin(Math.PI * io(f, CLIQUE - 3, CLIQUE + 4, 0, 1));
  const esc = io(f, 0, fim, 1.04, 1.12, Easing.inOut(Easing.sin)) * aperto;
  const cartao = io(f, CLIQUE + 2, CLIQUE + 14, 1, 0, Easing.out(Easing.exp));
  const B2 = L1(89, "c3");
  const corpo: React.CSSProperties = {
    position: "absolute",
    left: ESQ - 36,
    top: 60,
    width: LARG,
    fontFamily: CORPO,
    fontWeight: 600,
    fontSize: 84,
    lineHeight: 1.06,
    color: TINTA,
  };
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      <Foto arq="interruptor.png" top={0} height={H} escala={esc} pos="50% 50%" filtro={`brightness(${luz})`} />
      <AbsoluteFill
        style={{
          background: "linear-gradient(180deg, rgba(0,0,0,0.62) 0%, rgba(0,0,0,0.25) 32%, rgba(0,0,0,0) 45%)",
        }}
      />
      <Palavras
        pecas={parse("ELA MELHOROU OU")}
        inicio={0}
        tempos={loc(seq(67, 69), "c3")}
        style={{
          position: "absolute",
          left: ESQ,
          top: 170,
          width: LARG,
          fontFamily: DISPLAY,
          fontSize: 128,
          lineHeight: 1,
          color: CREME_FAIXA,
          textShadow: "0 4px 18px rgba(0,0,0,0.45)",
          whiteSpace: "nowrap",
        }}
      />
      <Faixa linhas={["TROCOU UM SINTOMA"]} inicio={L1(70, "c3") - 3} top={316} size={104} />
      <Faixa linhas={["POR OUTRO?"]} inicio={L1(73, "c3") - 3} top={316 + 116 + 6} size={104} />
      <div
        style={{
          position: "absolute",
          left: 36,
          top: 980,
          width: 1008,
          height: 470,
          backgroundColor: CREME,
          transform: `translateY(${cartao * 1100}px)`,
          boxShadow: "0 20px 60px rgba(0,0,0,0.45)",
          overflow: "hidden",
        }}
      >
        <Grao />
        <Palavras
          pecas={parse("Se eu fosse contar quantas vezes ouço essa pergunta no consultório, perderia a conta.")}
          inicio={0}
          tempos={loc(seq(75, 88), "c3")}
          saida={B2 - 9}
          style={corpo}
        />
        <Palavras
          pecas={[
            ...parse("Tratar não é"),
            ...parse("entorpecer,", VERMELHO),
            ...parse("nem tirar da pessoa o direito de reagir quando a vida pede reação."),
          ]}
          inicio={0}
          tempos={loc(seq(89, 105), "c3")}
          style={{ ...corpo, display: f >= B2 - 3 ? "block" : "none" }}
        />
      </div>
    </AbsoluteFill>
  );
};

// ============ CENA 4: melhora x troca ============
const GLIFOS = "ABCDEFGHIJKLMNOPQRSTUVWXYZÁÉÍÓÚÃÕÇ";
const Letreiro: React.FC<{ texto: string; inicio: number; style: React.CSSProperties; vel: number }> = ({
  texto,
  inicio,
  style,
  vel,
}) => {
  const f = useCurrentFrame();
  const oc = useOculta();
  if (f < inicio) return <div style={{ ...style, opacity: 0 }}>{texto}</div>;
  let idx = 0;
  return (
    <div style={{ ...style, ...oc }}>
      {texto.split(" ").map((w, wi) => (
        <span key={wi} style={{ display: "inline-block", marginRight: "0.22em", whiteSpace: "pre" }}>
          {w.split("").map((c) => {
            const k = idx++;
            const fixa = inicio + 3 + k * vel;
            const visivel = f >= inicio + k * vel * 0.45;
            const ch =
              f >= fixa || c === "," || c === "."
                ? c
                : GLIFOS[Math.floor(random(`g${k}-${f}`) * GLIFOS.length)];
            const caiu = io(f, fixa, fixa + 4, -10, 0);
            return (
              <span
                key={k}
                style={{
                  display: "inline-block",
                  opacity: visivel ? 1 : 0,
                  transform: `translateY(${f >= fixa ? caiu : 0}px)`,
                  minWidth: f >= fixa ? undefined : "0.42em",
                }}
              >
                {f >= fixa ? c : c === c.toLowerCase() ? ch.toLowerCase() : ch}
              </span>
            );
          })}
        </span>
      ))}
    </div>
  );
};

const LINHAS4 = [
  { e: "Sente raiva e espera antes de agir.", d: "Não sente raiva, nem vontade de nada.", m: 106, ea: 107, eb: 113, t: 114, da: 115, db: 121 },
  { e: "Briga menos e procura mais as pessoas.", d: "Briga menos e some de todo mundo.", m: 122, ea: 123, eb: 129, t: 130, da: 131, db: 137 },
  { e: "A casa fica em paz e ela também.", d: "A casa fica em paz e ela some de si.", m: 138, ea: 139, eb: 146, t: 147, da: 148, db: 157 },
];

const Cena4: React.FC = () => {
  const f = useCurrentFrame();
  const oc = useOculta();
  const colE = ESQ;
  const colD = 520;
  const larg = 412;
  const pulso = (idx: number[]) =>
    idx.reduce((acc, i) => {
      const s = L1(i, "c4");
      return acc + 0.08 * Math.sin(Math.PI * io(f, s - 2, s + 8, 0, 1));
    }, 0);
  const tile = (txt: string, cor: string, left: number, s: number, de: number, esc: number) => {
    const p = io(f, s, s + 12, 1, 0, Easing.out(Easing.exp));
    return (
      <div
        style={{
          position: "absolute",
          left,
          top: 190,
          width: larg,
          height: 132,
          backgroundColor: cor,
          color: CREME_FAIXA,
          fontFamily: DISPLAY,
          fontSize: 104,
          lineHeight: "132px",
          textAlign: "center",
          transform: `translateX(${p * de}px) scale(${1 + esc})`,
          opacity: 1 - p * 0.6,
          ...oc,
        }}
      >
        {txt}
      </div>
    );
  };
  const corpo: React.CSSProperties = {
    position: "absolute",
    width: larg,
    fontFamily: DISPLAY,
    fontSize: 70,
    lineHeight: 1.06,
  };
  return (
    <Papel>
      {tile("MELHORA", TINTA, colE, 0, -700, pulso(LINHAS4.map((l) => l.m)))}
      {tile("TROCA", VERMELHO, colD, 6, 700, pulso(LINHAS4.map((l) => l.t)))}
      {LINHAS4.map((l, i) => {
        const s = L1(l.m, "c4");
        const top = 370 + i * 370;
        const linha = io(f, s - 8, s + 10, 0, 1, Easing.inOut(Easing.cubic));
        const ds = L1(l.da, "c4");
        const de = L1(l.db, "c4") + 10;
        return (
          <React.Fragment key={i}>
            {i > 0 ? (
              <div
                style={{
                  position: "absolute",
                  left: ESQ,
                  top: top - 34,
                  width: 880 * linha,
                  height: 5,
                  backgroundColor: TINTA,
                  ...oc,
                }}
              />
            ) : null}
            <Palavras
              pecas={parse(l.e)}
              inicio={0}
              tempos={loc(seq(l.ea, l.eb), "c4")}
              style={{ ...corpo, left: colE, top, color: TINTA }}
            />
            <Letreiro
              texto={l.d}
              inicio={ds - 3}
              vel={Math.max(0.5, (de - ds) / l.d.length)}
              style={{ ...corpo, left: colD, top, color: VERMELHO }}
            />
          </React.Fragment>
        );
      })}
    </Papel>
  );
};

// ============ CENA 5: quase metade ============
const Pessoa: React.FC<{ cor: string; s: number }> = ({ cor, s }) => (
  <div style={{ width: 80, height: 96, position: "relative", transform: `scale(${s})`, transformOrigin: "50% 100%" }}>
    <div style={{ position: "absolute", left: 22, top: 0, width: 36, height: 36, borderRadius: 18, backgroundColor: cor }} />
    <div
      style={{
        position: "absolute",
        left: 6,
        top: 42,
        width: 68,
        height: 54,
        borderRadius: "34px 34px 6px 6px",
        backgroundColor: cor,
      }}
    />
  </div>
);
function interpolateCor(a: string, b: string, t: number) {
  const pa = [1, 3, 5].map((i) => parseInt(a.slice(i, i + 2), 16));
  const pb = [1, 3, 5].map((i) => parseInt(b.slice(i, i + 2), 16));
  const c = pa.map((v, i) => Math.round(v + (pb[i] - v) * t));
  return `rgb(${c.join(",")})`;
}
const Cena5: React.FC = () => {
  const f = useCurrentFrame();
  const oc = useOculta();
  const QUASE = L1(173, "c5");
  const icones = QUASE - 16;
  const pretos = QUASE;
  const tr = tremor(f, QUASE + 4, 9);
  const m = io(f, QUASE, QUASE + 8, 1.6, 1, Easing.out(Easing.back(1.6)));
  const mo = io(f, QUASE, QUASE + 4, 0, 1);
  const AP = L1(180, "c5");
  const apaga = io(f, AP + 10, AP + 50, 0, 1, Easing.inOut(Easing.quad));
  const corApagado = interpolateCor(TINTA, CINZA, apaga);
  return (
    <Papel>
      <AbsoluteFill style={{ transform: `translate(${tr.x}px, ${tr.y}px)` }}>
        <Palavras
          pecas={parse("Engoliu tudo para não explodir e engoliu o resto junto. Ou uma depressão chegou quieta.")}
          inicio={0}
          tempos={loc(seq(158, 172), "c5")}
          style={{
            position: "absolute",
            left: ESQ,
            top: 170,
            width: LARG,
            fontFamily: DISPLAY,
            fontSize: 80,
            lineHeight: 1.06,
            color: TINTA,
          }}
        />
        <div style={{ position: "absolute", left: ESQ, top: 660, width: 880, display: "flex", gap: 8, ...oc }}>
          {new Array(10).fill(0).map((_, i) => {
            const s = io(f, icones + i * 1.5, icones + i * 1.5 + 8, 0, 1, Easing.out(Easing.back(2)));
            const preto = i < 5 && f >= pretos + i * 3;
            return <Pessoa key={i} cor={preto ? TINTA : "#A9A49B"} s={s} />;
          })}
        </div>
        <div
          style={{
            position: "absolute",
            left: ESQ - 6,
            top: 800,
            fontFamily: DISPLAY,
            fontSize: 156,
            lineHeight: 1.05,
            color: VERMELHO,
            whiteSpace: "nowrap",
            ...oc,
            opacity: mo,
            transform: `scale(${m})`,
            transformOrigin: "0% 50%",
          }}
        >
          QUASE METADE
        </div>
        <Palavras
          pecas={[...parse("passou a sentir tudo"), { t: "mais" }, { t: "apagado.", cor: corApagado }]}
          inicio={0}
          tempos={loc(seq(175, 180), "c5")}
          style={{
            position: "absolute",
            left: ESQ,
            top: 1030,
            width: 820,
            fontFamily: DISPLAY,
            fontSize: 112,
            lineHeight: 1.02,
            color: TINTA,
          }}
        />
        <div
          style={{
            position: "absolute",
            left: ESQ,
            top: 1440,
            width: LARG,
            fontFamily: CORPO,
            fontWeight: 600,
            fontSize: 32,
            color: "#4a463f",
            ...oc,
            opacity: io(f, AP, AP + 12, 0, 1),
          }}
        >
          Em 669 pessoas em tratamento para depressão. Goodwin e col., J Affect Disord, 2017.
        </div>
      </AbsoluteFill>
    </Papel>
  );
};

// ============ CENA 6: o sorriso ============
const Cena6: React.FC = () => {
  const f = useCurrentFrame();
  const fim = INI.c7 - INI.c6;
  const top = 760;
  const fh = H - top;
  const LUZ = L1(189, "c6") - 6;
  const troca = io(f, LUZ, LUZ + 14, 0, 1, Easing.inOut(Easing.quad));
  const flash = io(f, LUZ - 2, LUZ + 2, 0, 0.55) * (1 - io(f, LUZ + 2, LUZ + 14, 0, 1));
  const esc = io(f, 0, fim, 1.08, 1.0, Easing.out(Easing.sin));
  const tConf = f < LUZ ? 92 : 92 + (f - LUZ);
  const entra = io(f, 0, 12, 1, 0, Easing.out(Easing.exp));
  return (
    <Papel>
      <div style={{ position: "absolute", inset: 0, transform: `translateY(${entra * 500}px)` }}>
        <Foto arq="festa-triste.png" top={top} height={fh} escala={esc} pos="50% 22%" filtro="saturate(0.72)" />
        <div style={{ opacity: troca }}>
          <Foto arq="festa-sorriso.png" top={top} height={fh} escala={esc} pos="50% 22%" />
        </div>
        <div style={{ position: "absolute", left: 0, top, width: W, height: fh, overflow: "hidden" }}>
          <Confete n={34} seed="c6" t={tConf} area={{ top: -40, height: fh }} escala={1.2} blur={1} />
          <AbsoluteFill style={{ backgroundColor: "#FFF3D6", opacity: flash }} />
        </div>
      </div>
      <div
        style={{
          position: "absolute",
          left: ESQ,
          top: 140,
          width: LARG,
          fontFamily: DISPLAY,
          fontSize: 118,
          lineHeight: 0.98,
          color: TINTA,
        }}
      >
        <Palavras pecas={parse("TRATAMENTO NÃO É")} inicio={0} tempos={loc(seq(181, 183), "c6")} style={{ whiteSpace: "nowrap" }} />
        <Palavras pecas={parse("ESCOLHER ENTRE")} inicio={0} tempos={loc(seq(184, 185), "c6")} style={{ whiteSpace: "nowrap" }} />
        <Palavras pecas={parse("EXPLODIR E APAGAR.")} inicio={0} tempos={loc(seq(186, 188), "c6")} style={{ whiteSpace: "nowrap" }} />
      </div>
      <Faixa linhas={["É SENTIR INTEIRO E DECIDIR"]} inicio={L1(189, "c6") - 3} top={520} size={74} />
      <Faixa linhas={["O QUE FAZER COM O QUE SENTE."]} inicio={L1(194, "c6") - 3} top={520 + 83 + 6} size={74} />
    </Papel>
  );
};

// ============ CENA 7: o que fazer ============
const Cena7: React.FC = () => {
  const corpo: React.CSSProperties = {
    position: "absolute",
    left: ESQ,
    width: LARG,
    fontFamily: DISPLAY,
    fontSize: 74,
    lineHeight: 1.08,
    color: TINTA,
  };
  return (
    <Papel>
      <Faixa linhas={["SE É VOCÊ"]} inicio={L1(201, "c7") - 3} top={150} size={84} />
      <Palavras
        pecas={[
          ...parse("Leve esta frase para a próxima consulta:"),
          ...parse("parei de explodir, mas também parei de sentir coisa boa.", VERMELHO),
          ...parse("Não mude nem pare o remédio por conta própria."),
        ]}
        inicio={0}
        tempos={loc(seq(204, 229), "c7")}
        style={{ ...corpo, top: 270 }}
      />
      <Faixa linhas={["SE VOCÊ MORA COM ELA"]} inicio={L1(230, "c7") - 3} top={810} size={84} cor={TINTA} />
      <Palavras
        pecas={parse("Não comemore só o silêncio. Pergunte do que ela sentiu falta esta semana.")}
        inicio={0}
        tempos={loc(seq(246, 258), "c7")}
        style={{ ...corpo, top: 930 }}
      />
      <Palavras
        pecas={parse("Se o vazio vier junto com vontade de sumir,")}
        inicio={0}
        tempos={loc(seq(259, 267), "c7")}
        style={{ ...corpo, top: 1250 }}
      />
      <Palavras
        pecas={parse("ligue 188, o CVV.")}
        inicio={0}
        tempos={loc([fr(268), fr(269), fr(271), fr(272)], "c7")}
        style={{ ...corpo, top: 1250 + 160 }}
      />
    </Papel>
  );
};

// ============ CENA 8: chamada ============
const Cena8: React.FC = () => {
  const f = useCurrentFrame();
  const oc = useOculta();
  const fim = TOTAL - INI.c8;
  const top = 560;
  const esc = io(f, 0, fim, 1.0, 1.12, Easing.inOut(Easing.sin));
  const tConf = 30 + f * 0.5;
  const preto = io(f, fim - 4, fim - 1, 0, 1);
  const PQ = L1(277, "c8");
  return (
    <Papel>
      <Foto arq="chao.png" top={top} height={H - top} escala={esc} x={-40} pos="50% 70%">
        <Confete n={10} seed="c8" t={tConf} area={{ top: -60, height: 500 }} escala={0.9} blur={1.5} opacity={0.8} />
        <AbsoluteFill
          style={{
            background: "linear-gradient(180deg, rgba(0,0,0,0) 62%, rgba(0,0,0,0.42) 100%)",
          }}
        />
      </Foto>
      <div
        style={{
          position: "absolute",
          left: ESQ,
          top: 140,
          width: LARG,
          fontFamily: DISPLAY,
          fontSize: 130,
          lineHeight: 0.98,
          color: TINTA,
        }}
      >
        <Palavras pecas={parse("MANDA PRA QUEM")} inicio={0} tempos={loc(seq(273, 275), "c8")} style={{ whiteSpace: "nowrap" }} />
        <Palavras pecas={parse("COMEMOROU")} inicio={0} tempos={loc([fr(276)], "c8")} style={{ whiteSpace: "nowrap" }} />
      </div>
      <Faixa linhas={["PORQUE VOCÊ PAROU DE BRIGAR."]} inicio={PQ - 3} top={418} size={68} />
      <div
        style={{
          position: "absolute",
          left: ESQ,
          top: 1462,
          width: LARG,
          fontFamily: CORPO,
          fontWeight: 600,
          fontSize: 32,
          color: "#fff",
          textShadow: "0 2px 8px rgba(0,0,0,0.6)",
          ...oc,
          opacity: io(f, PQ + 10, PQ + 22, 0, 1),
        }}
      >
        Dr. Fabio Schmidt, médico, CRM-SP 183549. Conteúdo educativo.
      </div>
      <AbsoluteFill style={{ backgroundColor: "#000", opacity: preto }} />
    </Papel>
  );
};

// ============ som (efeitos; a narração entra na mixagem final) ============
const S = (arq: string) => src(`sfx/${arq}`);
type Som = { at: number; arq: string; vol: number; trim?: number; dur?: number };

const sons = (): Som[] => {
  const W1 = { arq: "Whoosh_Swipe9.mp3", vol: 0.072 };
  const W2 = { arq: "Whoosh_Fino6.mp3", vol: 0.11 };
  const CLK = { arq: "Futurista_Click4.mp3", vol: 0.035 };
  const CAR = (at: number, batida: number) => ({
    at,
    arq: "carimbo-hp.wav",
    vol: 0.12,
    trim: Math.round([0.22, 1.42, 2.62, 4.77, 6.97][batida] * FPS),
    dur: 8,
  });
  const clique3 = fr(74) + 12;
  return [
    { at: fr(4) - 1, arq: "Whoosh_Reverso.mp3", vol: 0.045, trim: 10, dur: 22 },
    CAR(fr(5) + 4, 0),
    { at: INI.c2 - 4, ...W1 },
    ...[25, 30, 43, 52].map((i) => ({ at: fr(i) - 4, ...CLK })),
    { at: INI.c3 - 4, ...W2 },
    CAR(fr(70) + 4, 1),
    { at: clique3, arq: "Futurista_Click7.mp3", vol: 0.07 },
    { at: clique3 + 4, arq: "HUD_Pop-Up2.mp3", vol: 0.06 },
    { at: INI.c4 - 4, ...W1 },
    ...[115, 131, 148].map((i) => ({ at: fr(i) - 3, arq: "letreiro-curto.wav", vol: 0.07 })),
    { at: INI.c5 - 4, ...W2 },
    ...[0, 1, 2, 3, 4].map((i) => ({ at: fr(173) + i * 3, ...CLK, vol: 0.03 })),
    CAR(fr(173) + 4, 2),
    { at: INI.c6 - 4, ...W1 },
    { at: fr(189) - 6 - 27, arq: "Riser_Reverso.mp3", vol: 0.08 },
    CAR(fr(189) + 4, 3),
    { at: INI.c7 - 4, ...W2 },
    { at: fr(201) - 1, arq: "HUD_Pop-Up2.mp3", vol: 0.06 },
    { at: fr(230) - 1, arq: "HUD_Pop-Up2.mp3", vol: 0.06 },
    { at: INI.c8 - 4, ...W1 },
    CAR(fr(277) + 4, 4),
  ];
};

// ============ composição ============
export const ParouDeExplodirNarrado: React.FC<{ semTexto?: boolean; comVoz?: boolean }> = ({
  semTexto = false,
  comVoz = false,
}) => {
  useFontes();
  const c = INI;
  const cenas: [number, number, React.FC][] = [
    [c.c1, c.c2 - c.c1, Cena1],
    [c.c2, c.c3 - c.c2, Cena2],
    [c.c3, c.c4 - c.c3, Cena3],
    [c.c4, c.c5 - c.c4, Cena4],
    [c.c5, c.c6 - c.c5, Cena5],
    [c.c6, c.c7 - c.c6, Cena6],
    [c.c7, c.c8 - c.c7, Cena7],
    [c.c8, TOTAL - c.c8, Cena8],
  ];
  return (
    <SemTexto.Provider value={semTexto}>
      <AbsoluteFill style={{ backgroundColor: CREME }}>
        {cenas.map(([a, d, C], i) => (
          <Sequence key={i} from={a} durationInFrames={d} premountFor={30}>
            <C />
          </Sequence>
        ))}
        {sons().map((s, i) => (
          <Sequence key={`s${i}`} from={Math.max(0, s.at)} durationInFrames={s.dur ?? 150}>
            <Audio src={S(s.arq)} volume={s.vol} trimBefore={s.trim} />
          </Sequence>
        ))}
        {comVoz ? <Audio src={src("narracao-feminina.mp3")} /> : null}
      </AbsoluteFill>
    </SemTexto.Provider>
  );
};
