import React, { useEffect, useState } from "react";
import {
  AbsoluteFill,
  continueRender,
  delayRender,
  staticFile,
  useCurrentFrame,
} from "remotion";
import dados from "./dados.json";

// Legenda cinética do Reel injustiça. Fundo transparente.
// Cada quadro é função pura do frame.

type Palavra = { t: string; f: number };
type Bloco = { tipo: string; ini: number; fim: number; palavras: Palavra[] };

const CORPO = "MontserratLeg";
const DESTAQUE = "BowlbyLeg";
const BASE_Y = 1420; // base da legenda (ancorada por baixo)
const LARG_MAX = 760;
const TAM_CORPO = 70;
const TAM_DEST = 124;
const COR_DEST = "#F6B92B";
const TINTA = "#141210";

let fontes: Promise<void> | null = null;
const carregar = () => {
  if (!fontes) {
    const a = new FontFace(CORPO, `url('${staticFile("fonts/Montserrat-ExtraBold.ttf")}')`);
    const b = new FontFace(DESTAQUE, `url('${staticFile("fonts/BowlbyOne.ttf")}')`);
    fontes = Promise.all([a.load(), b.load()]).then(([x, y]) => {
      document.fonts.add(x);
      document.fonts.add(y);
    });
  }
  return fontes;
};

const medir = (txt: string, fam: string, tam: number) => {
  const c = document.createElement("canvas").getContext("2d")!;
  c.font = `${tam}px ${fam}`;
  return c.measureText(txt).width;
};

// back.out em fórmula fechada
const backOut = (x: number, s: number) => {
  const t = Math.min(1, Math.max(0, x)) - 1;
  return t * t * ((s + 1) * t + s) + 1;
};
const cubicOut = (x: number) => 1 - Math.pow(1 - Math.min(1, Math.max(0, x)), 3);


const FIM_TITULO = 71; // some quando entra o card INJUSTIÇA
const Titulo: React.FC<{ frame: number }> = ({ frame }) => {
  if (frame >= FIM_TITULO) return null;
  const restam = FIM_TITULO - 1 - frame;
  const sai = restam < 2 ? (2 - restam) / 2 : 0;
  let tam2 = 92;
  const l2 = medir("BRIGA POR JUSTIÇA", DESTAQUE, tam2);
  if (l2 > 780) tam2 = (tam2 * 780) / l2;
  return (
    <div
      style={{
        position: "absolute",
        left: 0,
        width: 1080,
        top: 150,
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        gap: 18,
        fontFamily: DESTAQUE,
        lineHeight: 1,
        transform: `scale(${1 - 0.05 * sai})`,
        transformOrigin: "50% 0%",
        opacity: 1 - 0.75 * sai,
      }}
    >
      <div
        style={{
          backgroundColor: "#D62B1F",
          color: "#FFFFFF",
          fontSize: 104,
          padding: "14px 34px 18px",
          transform: "rotate(-2deg)",
          boxShadow: "0 8px 0 rgba(0,0,0,0.45)",
        }}
      >
        BORDERLINE
      </div>
      <div
        style={{
          color: "#FFFFFF",
          fontSize: tam2,
          WebkitTextStroke: `11px ${TINTA}`,
          paintOrder: "stroke fill",
          textShadow: "0 6px 0 rgba(0,0,0,0.55)",
          whiteSpace: "nowrap",
        }}
      >
        BRIGA POR JUSTIÇA
      </div>
    </div>
  );
};

export const LegendaInjustica: React.FC = () => {
  const frame = useCurrentFrame();
  const [h] = useState(() => delayRender("fontes"));
  const [pronto, setPronto] = useState(false);
  useEffect(() => {
    carregar().then(() => {
      setPronto(true);
      continueRender(h);
    });
  }, [h]);

  const blocos = dados as Bloco[];
  const idx = blocos.findIndex((b) => frame >= b.ini && frame < b.fim);
  if (!pronto) return <AbsoluteFill />;
  if (idx < 0)
    return (
      <AbsoluteFill>
        <Titulo frame={frame} />
      </AbsoluteFill>
    );
  const b = blocos[idx];
  const destaque = b.tipo === "h";
    const fam = destaque ? DESTAQUE : CORPO;
  let tam = destaque ? TAM_DEST : TAM_CORPO;
  const GAP = destaque ? 0.44 : 0.36; // em
  const largura = (t0: number) =>
    b.palavras.reduce((acc, p) => acc + medir(p.t, fam, t0), 0) +
    GAP * t0 * (b.palavras.length - 1) +
    (destaque ? 12 : 8);
  const larg = largura(tam);
  if (larg > LARG_MAX) tam = (tam * LARG_MAX) / larg;
  const largFinal = Math.min(larg, LARG_MAX);
  const s0 = Math.max(1.05, Math.min(1.6, 800 / largFinal)); // pancada sem estourar a margem

  // saída do bloco: 2 últimos quadros encolhem e somem
  const restam = b.fim - 1 - frame;
  const sai = restam < 2 ? (2 - restam) / 2 : 0;
  const escalaBloco = 1 - 0.05 * sai;
  const opBloco = 1 - 0.75 * sai;
  const modo = idx % 2; // alterna a entrada das palavras comuns

  return (
    <AbsoluteFill>
      <Titulo frame={frame} />
      <div
        style={{
          position: "absolute",
          left: 0,
          width: 1080,
          bottom: 1920 - BASE_Y,
          display: "flex",
          justifyContent: "center",
          alignItems: "flex-end",
          gap: `${tam * GAP}px`,
          fontFamily: fam,
          fontSize: tam,
          lineHeight: 1,
          whiteSpace: "nowrap",
          transform: `scale(${escalaBloco})`,
          transformOrigin: "50% 100%",
          opacity: opBloco,
        }}
      >
        {b.palavras.map((p, i) => {
          const t = b.ini === 0 ? 99 : frame - p.f; // primeiro bloco já inteiro no quadro 0
          if (t < 0) return <span key={i} style={{ visibility: "hidden" }}>{p.t}</span>;
          let tr = "";
          let op = 1;
          if (destaque) {
            const e = backOut(t / 5, 2.2);
            const s = s0 + (1 - s0) * e;
            const r = -3 * (1 - cubicOut(t / 5));
            const yy = -26 * (1 - cubicOut(t / 4));
            tr = `translateY(${yy}px) scale(${s}) rotate(${r}deg)`;
          } else if (modo === 0) {
            const e = backOut(t / 5, 1.7);
            const p0 = largFinal > 620 ? 1.08 : 1.22;
            tr = `scale(${p0 + (1 - p0) * e})`;
          } else {
            const e = cubicOut(t / 5);
            tr = `translateY(${22 * (1 - e)}px)`;
            op = 0.2 + 0.8 * e;
          }
          return (
            <span
              key={i}
              style={{
                display: "inline-block",
                transform: tr,
                transformOrigin: "50% 80%",
                opacity: op,
                color: destaque ? COR_DEST : "#FFFFFF",
                WebkitTextStroke: `${destaque ? 12 : 8}px ${TINTA}`,
                paintOrder: "stroke fill",
                textShadow: `0 ${destaque ? 7 : 4}px 0 rgba(0,0,0,0.55)`,
              }}
            >
              {p.t}
            </span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
