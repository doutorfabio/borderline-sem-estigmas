import React, { useEffect, useState } from "react";
import {
  AbsoluteFill,
  continueRender,
  delayRender,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { z } from "zod";

// Cartão de palavra em lettering de gibi antigo.
// Cada quadro é função pura do frame: sem transição CSS, sem timers.

export const cartaoSchema = z.object({
  palavra: z.string(),
  fundo: z.string(),
  tinta: z.string(),
  fundoEscuro: z.string(),
  sub: z.string().optional(),
  larguraMax: z.number().optional(),
  semAchatar: z.boolean().optional(),
});

type Props = z.infer<typeof cartaoSchema>;

const FONTE = "BowlbyOneCartao";
const LARGURA = 1080;
const ALTURA = 1920;
const LARGURA_MAX = LARGURA * 0.7;
const TAMANHO_MAX = 300;
const ASSENTAR = 8; // quadros para cada letra assentar
const INTERVALO = 1; // quadros entre letras
const ROT_MAX = 14;
const DESLOC_MAX = 60;
const ESCALA_INI = 1.25;

let fontePromise: Promise<void> | null = null;
const carregarFonte = () => {
  if (!fontePromise) {
    const f = new FontFace(
      FONTE,
      `url('${staticFile("fonts/BowlbyOne.ttf")}') format('truetype')`,
    );
    const m = new FontFace(
      "MontserratCartao",
      `url('${staticFile("fonts/Montserrat-ExtraBold.ttf")}') format('truetype')`,
    );
    fontePromise = Promise.all([f.load(), m.load()]).then(([ff, mm]) => {
      document.fonts.add(ff);
      document.fonts.add(mm);
    });
  }
  return fontePromise;
};

// Mola amortecida em fórmula fechada (zeta < 1), presa em 1 a partir de ASSENTAR.
const mola = (t: number) => {
  if (t <= 0) return 0;
  if (t >= ASSENTAR) return 1;
  const zeta = 0.72;
  const w = 5.2 / (zeta * ASSENTAR);
  const wd = w * Math.sqrt(1 - zeta * zeta);
  return (
    1 -
    Math.exp(-zeta * w * t) *
      (Math.cos(wd * t) + ((zeta * w) / wd) * Math.sin(wd * t))
  );
};

// Número pseudoaleatório determinístico em [-1, 1].
const hash = (n: number) => {
  const x = Math.sin(n * 127.1 + 311.7) * 43758.5453;
  return (x - Math.floor(x)) * 2 - 1;
};

const medirTamanho = (palavra: string, largMax: number) => {
  const c = document.createElement("canvas").getContext("2d")!;
  c.font = `100px ${FONTE}`;
  const w = c.measureText(palavra).width + palavra.length * 100 * 0.02;
  return Math.min(TAMANHO_MAX, (largMax / w) * 100);
};

export const CartaoPalavra: React.FC<Props> = ({
  palavra,
  fundo,
  tinta,
  fundoEscuro,
  sub,
  larguraMax,
  semAchatar,
}) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const [handle] = useState(() => delayRender("fonte"));
  const [tamanho, setTamanho] = useState<number | null>(null);

  useEffect(() => {
    carregarFonte().then(() => {
      setTamanho(medirTamanho(palavra, larguraMax ? LARGURA * larguraMax : LARGURA_MAX));
      continueRender(handle);
    });
  }, [handle, palavra, larguraMax]);

  const letras = Array.from(palavra);
  const n = letras.length;
  const impacto = (n - 1) * INTERVALO + ASSENTAR; // última letra assenta
  const tremendo = frame >= impacto;
  const semente = Math.floor(frame / 3); // contorno redesenhado a cada 3 quadros
  const registroFora = frame >= impacto && frame < impacto + 2;

  // Achatamento nos 3 últimos quadros.
  const restam = durationInFrames - 1 - frame;
  const achata = !semAchatar && restam < 3 ? 1 - 0.08 * ((3 - restam) / 3) : 1;

  const linha = (cor: string, comFiltro: boolean) => (
    <div
      style={{
        display: "flex",
        alignItems: "baseline",
        justifyContent: "center",
        fontFamily: FONTE,
        fontSize: tamanho ?? 100,
        lineHeight: 1,
        color: cor,
        letterSpacing: "0.02em",
        filter: comFiltro && tremendo ? "url(#tremor)" : undefined,
      }}
    >
      {letras.map((l, i) => {
        const t = frame - i * INTERVALO;
        if (t < 0) {
          return (
            <span key={i} style={{ visibility: "hidden", whiteSpace: "pre" }}>
              {l}
            </span>
          );
        }
        const p = mola(t);
        const rot0 = (hash(i + 1) >= 0 ? 1 : -1) * (8 + Math.abs(hash(i + 7)) * (ROT_MAX - 8));
        const y0 = hash(i + 13) * DESLOC_MAX;
        const rot = rot0 * (1 - p);
        const y = y0 * (1 - p);
        const s = ESCALA_INI + (1 - ESCALA_INI) * p;
        return (
          <span
            key={i}
            style={{
              display: "inline-block",
              transform: `translateY(${y}px) rotate(${rot}deg) scale(${s})`,
              transformOrigin: "50% 60%",
              whiteSpace: "pre",
            }}
          >
            {l}
          </span>
        );
      })}
    </div>
  );

  return (
    <AbsoluteFill style={{ backgroundColor: fundo, overflow: "hidden" }}>
      <svg width="0" height="0" style={{ position: "absolute" }}>
        <defs>
          <filter id="tremor" x="-5%" y="-20%" width="110%" height="140%">
            <feTurbulence
              type="fractalNoise"
              baseFrequency="0.035"
              numOctaves={2}
              seed={semente}
              result="ruido"
            />
            <feDisplacementMap
              in="SourceGraphic"
              in2="ruido"
              scale={4}
              xChannelSelector="R"
              yChannelSelector="G"
            />
          </filter>
          <filter id="grao" x="0" y="0" width="100%" height="100%">
            <feTurbulence
              type="fractalNoise"
              baseFrequency="0.9"
              numOctaves={2}
              seed={semente + 101}
            />
            <feColorMatrix type="saturate" values="0" />
          </filter>
          <pattern
            id="reticula"
            width="9"
            height="9"
            patternUnits="userSpaceOnUse"
            patternTransform="rotate(45)"
          >
            <circle cx="4.5" cy="4.5" r="1.9" fill={tinta} />
          </pattern>
        </defs>
      </svg>

      <AbsoluteFill
        style={{
          justifyContent: "center",
          alignItems: "center",
          transform: `scaleY(${achata})`,
          transformOrigin: "50% 50%",
        }}
      >
        {registroFora ? (
          <AbsoluteFill
            style={{
              justifyContent: "center",
              alignItems: "center",
              transform: "translate(3px, 3px)",
              opacity: 0.4,
            }}
          >
            {linha(fundoEscuro, false)}
          </AbsoluteFill>
        ) : null}
        <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
          {linha(tinta, true)}
        </AbsoluteFill>
      </AbsoluteFill>

      {sub && tamanho && frame >= impacto + 2 ? (
        <div
          style={{
            position: "absolute",
            left: 0,
            width: LARGURA,
            top: ALTURA / 2 + tamanho * 0.5 + 44,
            textAlign: "center",
            fontFamily: "MontserratCartao",
            fontSize: 44,
            lineHeight: 1,
            color: tinta,
            transform: `translateY(${18 * (1 - mola(frame - impacto - 2))}px)`,
            opacity: Math.min(1, (frame - impacto - 1) / 4),
          }}
        >
          {sub}
        </div>
      ) : null}

      {/* Textura de papel: grão e retícula, 8% */}
      <svg
        width={LARGURA}
        height={ALTURA}
        style={{ position: "absolute", inset: 0, mixBlendMode: "multiply", opacity: 0.08 }}
      >
        <rect width="100%" height="100%" filter="url(#grao)" />
      </svg>
      <svg
        width={LARGURA}
        height={ALTURA}
        style={{ position: "absolute", inset: 0, opacity: 0.08 }}
      >
        <rect width="100%" height="100%" fill="url(#reticula)" />
      </svg>
    </AbsoluteFill>
  );
};
