import React, { createContext, useContext, useEffect } from "react";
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

// Reel tipográfico do carrossel "Borderline parou de explodir" (8 slides).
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
}> = ({ pecas, inicio, passo = 1.6, saida, style, dur = 9 }) => {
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
        const s = inicio + i * passo;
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

// ============ CENA 1: capa ============
const PALAVRA_EXPLODE = "EXPLODIR.";
const Cena1: React.FC = () => {
  const f = useCurrentFrame();
  const IMPACTO = 50;
  const tr = tremor(f, IMPACTO, 12);
  const tConf = Math.min(f, IMPACTO + 2) + 40;
  const oc = useOculta();
  const fotoEsc = io(f, 0, 150, 1.0, 1.07, Easing.inOut(Easing.sin));
  const sat = io(f, IMPACTO, IMPACTO + 30, 1, 0.72);
  const top = 700;
  const fh = H - top;
  const foto = (arq: string, extra?: React.ReactNode) => (
    <Foto arq={arq} top={top} height={fh} escala={fotoEsc} pos="50% 22%" filtro={`saturate(${sat})`}>
      {extra}
    </Foto>
  );
  return (
    <Papel>
      <AbsoluteFill style={{ transform: `translate(${tr.x}px, ${tr.y}px)` }}>
        {/* fundo da festa */}
        {foto("festa-triste.png")}
        {/* confete atrás dela */}
        <div style={{ position: "absolute", left: 0, top, width: W, height: fh, overflow: "hidden" }}>
          <Confete n={40} seed="c1b" t={tConf * 0.8} area={{ top: -40, height: fh }} escala={0.7} blur={2.2} />
        </div>
        {/* moça recortada */}
        {foto("moca-triste.png")}
        {/* confete na frente */}
        <div style={{ position: "absolute", left: 0, top, width: W, height: fh, overflow: "hidden" }}>
          <Confete n={26} seed="c1f" t={tConf} area={{ top: -40, height: fh }} escala={1.35} blur={1} />
        </div>
        {/* título, já visível no quadro 0 */}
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
              // treme, estoura, é puxado de volta e fica comprimido
              const treme = io(f, 6, 22, 0, 1) * (1 - io(f, 22, 23, 0, 1));
              const jx = treme * (r("jx" + f) - 0.5) * 8;
              const jy = treme * (r("jy" + f) - 0.5) * 8;
              const out = io(f, 22, 32, 0, 1, Easing.out(Easing.exp)) * (1 - io(f, 32, 44, 0, 1, Easing.in(Easing.exp)));
              const ang = (r("a") - 0.5) * Math.PI * 1.4 - Math.PI / 2;
              const dist = 60 + r("d") * 130;
              const dx = Math.cos(ang) * dist * out + jx;
              const dy = Math.sin(ang) * dist * out + jy;
              const rot = (r("r") - 0.5) * 70 * out;
              const aperta = io(f, 40, 48, 0, 1, Easing.out(Easing.back(2)));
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
    a: 0,
    b: 92,
    p: [
      ...parse("Faz uns três meses que ela não"),
      ...parse("bate a porta", VERMELHO),
      ...parse("daquele jeito que assustava todo mundo,"),
    ],
  },
  { a: 92, b: 140, p: [...parse("e a família ficou"), ...parse("aliviada.", VERMELHO)] },
  {
    a: 140,
    b: 216,
    p: [
      ...parse("Em contrapartida, ela"),
      ...parse("não ri mais", VERMELHO),
      ...parse("das piadas do pai como ria antes."),
    ],
  },
  {
    a: 216,
    b: 268,
    p: [...parse("Parou de cantarolar", VERMELHO), ...parse("no banco de trás do carro")],
  },
  {
    a: 268,
    b: 360,
    p: [
      ...parse("e, quando alguém pergunta, diz que"),
      ...parse("está tudo bem,", VERMELHO),
      ...parse("que só quer ficar em casa."),
    ],
  },
];
export const DUR = { c1: 150, c2: 360, c3: 276, c4: 270, c5: 252, c6: 222, c7: 306, c8: 162 };

const Cena2: React.FC = () => {
  const f = useCurrentFrame();
  const entra = io(f, 0, 14, -1, 0, Easing.out(Easing.exp));
  // câmera: pais rindo -> ela
  const x = interpolate(f, [0, 92, 150, 220, 360], [-200, -230, 150, 190, 200], {
    ...clamp,
    easing: Easing.inOut(Easing.cubic),
  });
  const esc = interpolate(f, [0, 268, 360], [1.32, 1.36, 1.55], { ...clamp, easing: Easing.inOut(Easing.cubic) });
  const yEsc = interpolate(f, [268, 360], [0, 120], { ...clamp, easing: Easing.inOut(Easing.cubic) });
  const tr = tremor(f, 22, 7, 8);
  return (
    <Papel>
      <div style={{ position: "absolute", inset: 0, transform: `translate(${tr.x}px, ${tr.y + entra * 300}px)` }}>
        <Foto arq="carro.png" top={0} height={1010} escala={esc} x={x} y={yEsc} pos="50% 20%" />
      </div>
      {C2.map((c, i) => (
        <Palavras
          key={i}
          pecas={c.p}
          inicio={c.a + (i === 0 ? 6 : 2)}
          passo={1.5}
          saida={i < C2.length - 1 ? c.b - 6 : undefined}
          style={{
            position: "absolute",
            left: ESQ,
            top: 1066,
            width: LARG,
            fontFamily: DISPLAY,
            fontSize: 84,
            lineHeight: 1.08,
            color: TINTA,
            display: f >= c.a && f < c.b + 2 ? "block" : "none",
          }}
        />
      ))}
    </Papel>
  );
};

// ============ CENA 3: interruptor ============
const Cena3: React.FC = () => {
  const f = useCurrentFrame();
  const CLIQUE = 66;
  const luz = io(f, CLIQUE, CLIQUE + 5, 1, 0.3, Easing.out(Easing.quad));
  const aperto = 1 + 0.012 * Math.sin(Math.PI * io(f, CLIQUE - 3, CLIQUE + 4, 0, 1));
  const esc = io(f, 0, 276, 1.04, 1.12, Easing.inOut(Easing.sin)) * aperto;
  const cartao = io(f, CLIQUE + 10, CLIQUE + 26, 1, 0, Easing.out(Easing.exp));
  const B1 = CLIQUE + 22;
  const B2 = 176;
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
        passo={3}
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
      <Faixa linhas={["TROCOU UM SINTOMA", "POR OUTRO?"]} inicio={18} top={316} size={104} />
      {/* cartão creme com o texto */}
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
          inicio={B1}
          passo={1.4}
          saida={B2 - 8}
          style={{
            position: "absolute",
            left: ESQ - 36,
            top: 60,
            width: LARG,
            fontFamily: CORPO,
            fontWeight: 600,
            fontSize: 84,
            lineHeight: 1.06,
            color: TINTA,
          }}
        />
        <Palavras
          pecas={[
            ...parse("Tratar não é"),
            ...parse("entorpecer,", VERMELHO),
            ...parse("nem tirar da pessoa o direito de reagir quando a vida pede reação."),
          ]}
          inicio={B2}
          passo={1.4}
          style={{
            position: "absolute",
            left: ESQ - 36,
            top: 60,
            width: LARG,
            fontFamily: CORPO,
            fontWeight: 600,
            fontSize: 84,
            lineHeight: 1.06,
            color: TINTA,
            display: f >= B2 ? "block" : "none",
          }}
        />
      </div>
    </AbsoluteFill>
  );
};

// ============ CENA 4: melhora x troca ============
const GLIFOS = "ABCDEFGHIJKLMNOPQRSTUVWXYZÁÉÍÓÚÃÕÇ";
const Letreiro: React.FC<{ texto: string; inicio: number; style: React.CSSProperties }> = ({
  texto,
  inicio,
  style,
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
            const fixa = inicio + 3 + k * 0.55;
            const visivel = f >= inicio + k * 0.25;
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
  { e: "Sente raiva e espera antes de agir.", d: "Não sente raiva, nem vontade de nada." },
  { e: "Briga menos e procura mais as pessoas.", d: "Briga menos e some de todo mundo." },
  { e: "A casa fica em paz e ela também.", d: "A casa fica em paz e ela some de si." },
];
export const ROW4 = [34, 112, 190];

const Cena4: React.FC = () => {
  const f = useCurrentFrame();
  const oc = useOculta();
  const colE = ESQ;
  const colD = 520;
  const larg = 412;
  const tile = (txt: string, cor: string, left: number, s: number, de: number) => {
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
          transform: `translateX(${p * de}px)`,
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
      {tile("MELHORA", TINTA, colE, 0, -700)}
      {tile("TROCA", VERMELHO, colD, 6, 700)}
      {LINHAS4.map((l, i) => {
        const s = ROW4[i];
        const top = 370 + i * 370;
        const linha = io(f, s - 8, s + 10, 0, 1, Easing.inOut(Easing.cubic));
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
                }}
              />
            ) : null}
            <Palavras pecas={parse(l.e)} inicio={s} passo={1.6} style={{ ...corpo, left: colE, top, color: TINTA }} />
            <Letreiro texto={l.d} inicio={s + 26} style={{ ...corpo, left: colD, top, color: VERMELHO }} />
          </React.Fragment>
        );
      })}
    </Papel>
  );
};

// ============ CENA 5: quase metade ============
export const C5 = { icones: 58, pretos: 84, metade: 118, apagado: 138, fonte: 150 };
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
const Cena5: React.FC = () => {
  const f = useCurrentFrame();
  const tr = tremor(f, C5.metade + 4, 9);
  const m = io(f, C5.metade, C5.metade + 8, 1.6, 1, Easing.out(Easing.back(1.6)));
  const mo = io(f, C5.metade, C5.metade + 4, 0, 1);
  const apaga = io(f, C5.apagado + 26, C5.apagado + 70, 0, 1, Easing.inOut(Easing.quad));
  const corApagado = interpolateCor(TINTA, CINZA, apaga);
  const oc = useOculta();
  return (
    <Papel>
      <AbsoluteFill style={{ transform: `translate(${tr.x}px, ${tr.y}px)` }}>
        <Palavras
          pecas={parse("Engoliu tudo para não explodir e engoliu o resto junto. Ou uma depressão chegou quieta.")}
          inicio={4}
          passo={1.6}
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
            const s = io(f, C5.icones + i * 2, C5.icones + i * 2 + 8, 0, 1, Easing.out(Easing.back(2)));
            const preto = i < 5 && f >= C5.pretos + i * 5;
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
          inicio={C5.apagado}
          passo={2}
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
            opacity: io(f, C5.fonte, C5.fonte + 12, 0, 1),
          }}
        >
          Em 669 pessoas em tratamento para depressão. Goodwin e col., J Affect Disord, 2017.
        </div>
      </AbsoluteFill>
    </Papel>
  );
};

function interpolateCor(a: string, b: string, t: number) {
  const pa = [1, 3, 5].map((i) => parseInt(a.slice(i, i + 2), 16));
  const pb = [1, 3, 5].map((i) => parseInt(b.slice(i, i + 2), 16));
  const c = pa.map((v, i) => Math.round(v + (pb[i] - v) * t));
  return `rgb(${c.join(",")})`;
}

// ============ CENA 6: o sorriso ============
export const C6 = { luz: 40, faixa: 64 };
const Cena6: React.FC = () => {
  const f = useCurrentFrame();
  const top = 760;
  const fh = H - top;
  const troca = io(f, C6.luz, C6.luz + 14, 0, 1, Easing.inOut(Easing.quad));
  const flash = io(f, C6.luz - 2, C6.luz + 2, 0, 0.55) * (1 - io(f, C6.luz + 2, C6.luz + 14, 0, 1));
  const esc = io(f, 0, 222, 1.08, 1.0, Easing.out(Easing.sin));
  const tConf = f < C6.luz ? 92 : 92 + (f - C6.luz);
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
        <Palavras pecas={parse("TRATAMENTO NÃO É")} inicio={4} passo={2.4} style={{ whiteSpace: "nowrap" }} />
        <Palavras pecas={parse("ESCOLHER ENTRE")} inicio={11} passo={2.4} style={{ whiteSpace: "nowrap" }} />
        <Palavras pecas={parse("EXPLODIR E APAGAR.")} inicio={17} passo={2.4} style={{ whiteSpace: "nowrap" }} />
      </div>
      <Faixa linhas={["É SENTIR INTEIRO E DECIDIR", "O QUE FAZER COM O QUE SENTE."]} inicio={C6.faixa} top={520} size={74} />
    </Papel>
  );
};

// ============ CENA 7: o que fazer ============
export const C7 = { tag1: 0, tag2: 108, cvv: 196 };
const Etiqueta: React.FC<{ txt: string; cor: string; top: number; inicio: number }> = ({ txt, cor, top, inicio }) => (
  <Faixa linhas={[txt]} inicio={inicio} top={top} size={84} cor={cor} />
);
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
      <Etiqueta txt="SE É VOCÊ" cor={VERMELHO} top={150} inicio={C7.tag1} />
      <Palavras
        pecas={[
          ...parse("Leve esta frase para a próxima consulta:"),
          ...parse("parei de explodir, mas também parei de sentir coisa boa.", VERMELHO),
          ...parse("Não mude nem pare o remédio por conta própria."),
        ]}
        inicio={C7.tag1 + 10}
        passo={1.5}
        style={{ ...corpo, top: 270 }}
      />
      <Etiqueta txt="SE VOCÊ MORA COM ELA" cor={TINTA} top={810} inicio={C7.tag2} />
      <Palavras
        pecas={parse("Não comemore só o silêncio. Pergunte do que ela sentiu falta esta semana.")}
        inicio={C7.tag2 + 10}
        passo={1.5}
        style={{ ...corpo, top: 930 }}
      />
      <Palavras
        pecas={parse("Se o vazio vier junto com vontade de sumir,")}
        inicio={C7.cvv}
        passo={1.5}
        style={{ ...corpo, top: 1250 }}
      />
      <Palavras
        pecas={parse("ligue 188, o CVV.")}
        inicio={C7.cvv + 13}
        passo={1.5}
        style={{ ...corpo, top: 1250 + 160 }}
      />
    </Papel>
  );
};

// ============ CENA 8: chamada ============
export const C8 = { faixa: 24 };
const Cena8: React.FC = () => {
  const f = useCurrentFrame();
  const top = 560;
  const esc = io(f, 0, 162, 1.0, 1.12, Easing.inOut(Easing.sin));
  const tConf = 30 + f * 0.5;
  const preto = io(f, 158, 161, 0, 1);
  const oc = useOculta();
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
        <Palavras pecas={parse("MANDA PRA QUEM")} inicio={0} passo={2.4} style={{ whiteSpace: "nowrap" }} />
        <Palavras pecas={parse("COMEMOROU")} inicio={8} passo={2.4} style={{ whiteSpace: "nowrap" }} />
      </div>
      <Faixa linhas={["PORQUE VOCÊ PAROU DE BRIGAR."]} inicio={C8.faixa} top={418} size={68} />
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
          opacity: io(f, 40, 52, 0, 1),
        }}
      >
        Dr. Fabio Schmidt, médico, CRM-SP 183549. Conteúdo educativo.
      </div>
      <AbsoluteFill style={{ backgroundColor: "#000", opacity: preto }} />
    </Papel>
  );
};

// ============ som ============
const S = (arq: string) => src(`sfx/${arq}`);
type Som = { at: number; arq: string; vol: number; trim?: number; dur?: number };

export const inicioCenas = (() => {
  const o: Record<string, number> = {};
  let t = 0;
  (Object.keys(DUR) as (keyof typeof DUR)[]).forEach((k) => {
    o[k] = t;
    t += DUR[k];
  });
  o.total = t;
  return o;
})();

const sons = (): Som[] => {
  const c = inicioCenas;
  const W1 = { arq: "Whoosh_Swipe9.mp3", vol: 0.072 };
  const W2 = { arq: "Whoosh_Fino6.mp3", vol: 0.11 };
  const CLK = { arq: "Futurista_Click4.mp3", vol: 0.05 };
  const CAR = (at: number, batida: number) => ({
    at,
    arq: "carimbo-hp.wav",
    vol: 0.14,
    trim: Math.round([0.22, 1.42, 2.62, 4.77, 6.97][batida] * FPS),
    dur: 8,
  });
  return [
    // cena 1
    { at: c.c1 + 23, arq: "Whoosh_Reverso.mp3", vol: 0.05, trim: 10, dur: 22 },
    CAR(c.c1 + 50, 0),
    // cena 2
    { at: c.c2 - 4, ...W1 },
    ...C2.slice(1).map((x) => ({ at: c.c2 + x.a + 2, ...CLK })),
    // cena 3
    { at: c.c3 - 4, ...W2 },
    CAR(c.c3 + 18, 1),
    { at: c.c3 + 66, arq: "Futurista_Click7.mp3", vol: 0.07 },
    { at: c.c3 + 76, arq: "HUD_Pop-Up2.mp3", vol: 0.07 },
    // cena 4
    { at: c.c4 - 4, ...W1 },
    ...ROW4.map((r) => ({ at: c.c4 + r + 26, arq: "letreiro-curto.wav", vol: 0.12 })),
    // cena 5
    { at: c.c5 - 4, ...W2 },
    ...[0, 1, 2, 3, 4].map((i) => ({ at: c.c5 + C5.pretos + i * 5, ...CLK, vol: 0.035 })),
    CAR(c.c5 + C5.metade, 2),
    // cena 6
    { at: c.c6 - 4, ...W1 },
    { at: c.c6 + C6.luz - 27, arq: "Riser_Reverso.mp3", vol: 0.09 },
    CAR(c.c6 + C6.faixa + 4, 3),
    // cena 7
    { at: c.c7 - 4, ...W2 },
    { at: c.c7 + C7.tag1 + 2, arq: "HUD_Pop-Up2.mp3", vol: 0.07 },
    { at: c.c7 + C7.tag2 + 2, arq: "HUD_Pop-Up2.mp3", vol: 0.07 },
    // cena 8
    { at: c.c8 - 4, ...W1 },
    CAR(c.c8 + C8.faixa + 4, 4),
  ];
};

// ============ composição ============
export const ParouDeExplodir: React.FC<{ semTexto?: boolean }> = ({ semTexto = false }) => {
  useFontes();
  const c = inicioCenas;
  const cenas: [number, number, React.FC][] = [
    [c.c1, DUR.c1, Cena1],
    [c.c2, DUR.c2, Cena2],
    [c.c3, DUR.c3, Cena3],
    [c.c4, DUR.c4, Cena4],
    [c.c5, DUR.c5, Cena5],
    [c.c6, DUR.c6, Cena6],
    [c.c7, DUR.c7, Cena7],
    [c.c8, DUR.c8, Cena8],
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
    </AbsoluteFill>
    </SemTexto.Provider>
  );
};
