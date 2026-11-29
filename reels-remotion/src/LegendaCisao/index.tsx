import { fitText } from "@remotion/layout-utils";
import React, { useEffect, useState } from "react";
import {
  AbsoluteFill,
  continueRender,
  delayRender,
  Easing,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

// Legenda em duas camadas para vídeo já montado (Reel cisão x descarte).
// Renderiza só a sobreposição, com fundo transparente; o vídeo original entra no ffmpeg.

type Word = { w: string; s: number; e: number };
type Page = { lines: number[][]; start: number; end: number };
type BLine = {
  text: string;
  kind: "apoio" | "principal" | "fechoBlack" | "fechoSerif";
  red?: boolean;
  spaced?: boolean;
  at: number;
};
type Block = { start: number; end: number; lines: BLine[] };
export type LegendaData = {
  words: Word[];
  pages: Page[];
  blocks: Block[];
  duration: number;
  title?: { end: number };
};

const RED = "#CC0000";
// Área útil: 8% de margem à esquerda, faixa dos botões do Instagram à direita.
const SAFE_L = 86;
const SAFE_R = 918;
const SAFE_W = SAFE_R - SAFE_L;
const BASE_TOP = 1030; // logo abaixo do queixo
const BLOCK_CY = 1250; // altura do peito
const MAIN_W = 720; // ~67% da largura; com o 115% da entrada não passa da área útil
const T_IN = 0.12;
const T_OUT = 0.12;

const POPPINS = "Poppins SemiBold";
const SERIF = "Instrument Serif";
const BLACK = "Archivo Black";

const fonts: [string, string, FontFaceDescriptors][] = [
  [POPPINS, "fonts/Poppins-SemiBold.ttf", { weight: "600" }],
  [SERIF, "fonts/InstrumentSerif-Italic.ttf", { style: "italic" }],
  [BLACK, "fonts/ArchivoBlack-Regular.ttf", {}],
];

const useFonts = () => {
  const [ready, setReady] = useState(false);
  const [handle] = useState(() => delayRender("fonts"));
  useEffect(() => {
    Promise.all(
      fonts.map(([fam, file, desc]) => {
        const f = new FontFace(fam, `url('${staticFile(file)}')`, desc);
        return f.load().then((ff) => document.fonts.add(ff));
      }),
    ).then(() => {
      setReady(true);
      continueRender(handle);
    });
  }, [handle]);
  return ready;
};

const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
const easeOut = Easing.out(Easing.cubic);

const SHADOW_BASE =
  "0 1px 2px rgba(0,0,0,0.7), 0 2px 10px rgba(0,0,0,0.6), 0 0 26px rgba(0,0,0,0.45)";
const SHADOW_DIM =
  "0 1px 2px rgba(0,0,0,0.5), 0 0 16px rgba(0,0,0,0.4)";
const SHADOW_BIG =
  "0 2px 4px rgba(0,0,0,0.45), 0 6px 22px rgba(0,0,0,0.55), 0 0 60px rgba(0,0,0,0.35)";

const BaseLayer: React.FC<{ data: LegendaData; t: number }> = ({ data, t }) => {
  const page = data.pages.find((p) => t >= p.start && t < p.end + T_OUT);
  if (!page) return null;
  const pin = easeOut(clamp01((t - page.start) / T_IN));
  const pout = easeOut(clamp01((t - page.end) / T_OUT));
  return (
    <div
      style={{
        position: "absolute",
        left: SAFE_L,
        width: SAFE_W,
        top: BASE_TOP,
        textAlign: "center",
        fontFamily: POPPINS,
        fontWeight: 600,
        fontSize: 56,
        lineHeight: 1.32,
        color: "white",
        opacity: 1 - pout,
        filter: pout > 0 ? `blur(${6 * pout}px)` : undefined,
      }}
    >
      {page.lines.map((ln, li) => (
        <div key={li} style={{ whiteSpace: "nowrap" }}>
          {ln.map((wi, k) => {
            const w = data.words[wi];
            const p = easeOut(clamp01((t - w.s) / T_IN));
            const spoken = t >= w.s;
            const alpha = spoken ? 0.35 + 0.65 * p : 0.35;
            const op = spoken ? 1 : pin;
            const sc = spoken ? 0.85 + 0.15 * p : 1;
            const bl = spoken ? 6 * (1 - p) : 6 * (1 - pin);
            return (
              <span
                key={wi}
                style={{
                  display: "inline-block",
                  marginLeft: k === 0 ? 0 : "0.26em",
                  opacity: op,
                  color: `rgba(255,255,255,${alpha})`,
                  transform: `scale(${sc})`,
                  filter: bl > 0.05 ? `blur(${bl}px)` : undefined,
                  textShadow: alpha < 1 ? SHADOW_DIM : SHADOW_BASE,
                }}
              >
                {w.w}
              </span>
            );
          })}
        </div>
      ))}
    </div>
  );
};

const BlockLine: React.FC<{
  ln: BLine;
  t: number;
  frame: number;
  fps: number;
}> = ({ ln, t, frame, fps }) => {
  if (t < ln.at) {
    return <div style={{ visibility: "hidden" }}>{lineContent(ln, 0, 1)}</div>;
  }
  const dt = t - ln.at;
  let style: React.CSSProperties = {};
  let spacing = 0;
  if (ln.kind === "principal" && ln.spaced) {
    const p = easeOut(clamp01(dt / 0.5));
    spacing = 1 - p;
    style = {
      opacity: clamp01(dt / 0.15),
      filter: p < 1 ? `blur(${5 * (1 - p)}px)` : undefined,
    };
  } else if (ln.kind === "principal") {
    const s = spring({
      frame: frame - Math.round(ln.at * fps),
      fps,
      config: { damping: 11, stiffness: 190, mass: 0.6 },
    });
    const sc = interpolate(s, [0, 1], [1.15, 1]);
    style = {
      opacity: clamp01(dt / 0.1),
      transform: `scale(${sc})`,
      filter: dt < 0.1 ? `blur(${6 * (1 - dt / 0.1)}px)` : undefined,
    };
  } else if (ln.kind === "apoio") {
    const p = easeOut(clamp01(dt / 0.18));
    style = {
      opacity: p,
      transform: `translateY(${8 * (1 - p)}px)`,
      filter: p < 1 ? `blur(${6 * (1 - p)}px)` : undefined,
    };
  } else {
    const p = easeOut(clamp01(dt / 0.26));
    style = {
      opacity: p,
      transform: `translateY(${20 * (1 - p)}px)`,
      filter: p < 1 ? `blur(${4 * (1 - p)}px)` : undefined,
    };
  }
  return <div style={style}>{lineContent(ln, spacing, 1)}</div>;
};

// Tamanhos medidos uma vez, depois que as fontes carregam.
const sizeCache: Record<string, number> = {};
const mainSize = (text: string, spaced?: boolean) => {
  const key = text + (spaced ? "*" : "");
  if (!sizeCache[key]) {
    const { fontSize } = fitText({
      text,
      withinWidth: spaced ? 640 : MAIN_W,
      fontFamily: BLACK,
    });
    sizeCache[key] = Math.min(fontSize, 270);
  }
  return sizeCache[key];
};

const lineContent = (ln: BLine, spacing: number, _k: number) => {
  const color = ln.red ? RED : "white";
  if (ln.kind === "apoio") {
    return (
      <div
        style={{
          fontFamily: SERIF,
          fontStyle: "italic",
          fontSize: 74,
          lineHeight: 1.0,
          color,
          textShadow: SHADOW_BIG,
          whiteSpace: "nowrap",
          marginBottom: 6,
        }}
      >
        {ln.text}
      </div>
    );
  }
  if (ln.kind === "principal") {
    const fs = mainSize(ln.text, ln.spaced);
    // espaçamento extra que leva a palavra de 640 px até a largura da área útil
    const n = ln.text.length;
    const ls = ln.spaced ? (spacing * (SAFE_W - 8 - 640)) / Math.max(1, n - 1) : 0;
    return (
      <div
        style={{
          fontFamily: BLACK,
          fontSize: fs,
          lineHeight: 0.98,
          color,
          letterSpacing: ls,
          marginRight: -ls,
          textShadow: SHADOW_BIG,
          whiteSpace: "nowrap",
        }}
      >
        {ln.text}
      </div>
    );
  }
  if (ln.kind === "fechoBlack") {
    return (
      <div
        style={{
          fontFamily: BLACK,
          fontSize: 132,
          lineHeight: 1.05,
          color,
          textShadow: SHADOW_BIG,
          whiteSpace: "nowrap",
          marginTop: 10,
        }}
      >
        {ln.text}
      </div>
    );
  }
  return (
    <div
      style={{
        fontFamily: SERIF,
        fontStyle: "italic",
        fontSize: 168,
        lineHeight: 0.95,
        color,
        textShadow: SHADOW_BIG,
        whiteSpace: "nowrap",
        marginTop: 4,
      }}
    >
      {ln.text}
    </div>
  );
};

const EmphasisLayer: React.FC<{ data: LegendaData; t: number }> = ({
  data,
  t,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const b = data.blocks.find((x) => t >= x.start && t < x.end + T_OUT);
  if (!b) return null;
  const pout = easeOut(clamp01((t - b.end) / T_OUT));
  return (
    <div
      style={{
        position: "absolute",
        left: SAFE_L,
        width: SAFE_W,
        top: BLOCK_CY,
        transform: "translateY(-50%)",
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        textAlign: "center",
        opacity: 1 - pout,
        filter: pout > 0 ? `blur(${8 * pout}px)` : undefined,
      }}
    >
      {b.lines.map((ln, i) => (
        <BlockLine key={i} ln={ln} t={t} frame={frame} fps={fps} />
      ))}
    </div>
  );
};

// Título de abertura: já inteiro no quadro 0, no terço superior, sai no primeiro corte.
const TITLE_TOP = 150;
const TitleLayer: React.FC<{ end: number; t: number }> = ({ end, t }) => {
  if (t >= end + T_OUT) return null;
  const pout = easeOut(clamp01((t - end) / T_OUT));
  const push = 1 + 0.025 * clamp01(t / end);
  const bandSize = 92;
  return (
    <div
      style={{
        position: "absolute",
        left: SAFE_L,
        width: SAFE_W,
        top: TITLE_TOP,
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        textAlign: "center",
        transformOrigin: "50% 0%",
        transform: `scale(${push})`,
        opacity: 1 - pout,
        filter: pout > 0 ? `blur(${8 * pout}px)` : undefined,
      }}
    >
      <div
        style={{
          fontFamily: BLACK,
          fontSize: bandSize,
          lineHeight: 1,
          color: "white",
          background: RED,
          padding: "12px 22px 8px",
          boxShadow: "0 6px 24px rgba(0,0,0,0.35)",
          whiteSpace: "nowrap",
        }}
      >
        BORDERLINE
      </div>
      <div
        style={{
          fontFamily: BLACK,
          fontSize: 112,
          lineHeight: 1,
          color: "white",
          textShadow: SHADOW_BIG,
          whiteSpace: "nowrap",
          marginTop: 14,
        }}
      >
        DESCARTA?
      </div>
    </div>
  );
};

export const LegendaCisao: React.FC<{ data: LegendaData }> = ({ data }) => {
  const ready = useFonts();
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (!ready) return null;
  const t = frame / fps;
  const blockOn = data.blocks.some((x) => t >= x.start && t < x.end + T_OUT);
  return (
    <AbsoluteFill style={{ backgroundColor: "transparent" }}>
      {!blockOn && <BaseLayer data={data} t={t} />}
      <EmphasisLayer data={data} t={t} />
      {data.title && <TitleLayer end={data.title.end} t={t} />}
    </AbsoluteFill>
  );
};
