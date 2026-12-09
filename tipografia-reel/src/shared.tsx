import React, {useEffect, useState} from 'react';
import {AbsoluteFill, continueRender, delayRender, useCurrentFrame} from 'remotion';
import {loadFont} from '@remotion/google-fonts/ArchivoBlack';

export const WIDTH = 1080;
export const HEIGHT = 1920;
export const FPS = 30;

// Área segura: nada nos 10% de cima, nos 20% de baixo, e 8% de margem lateral.
export const SAFE = {
  top: HEIGHT * 0.1,
  bottom: HEIGHT * 0.8,
  left: WIDTH * 0.08,
  right: WIDTH * 0.92,
};
export const SAFE_CENTER_Y = (SAFE.top + SAFE.bottom) / 2;

// latin cobre Ã e É.
export const {fontFamily: ARCHIVO, waitUntilDone} = loadFont('normal', {
  weights: ['400'],
  subsets: ['latin'],
});

export type Ink = {
  // Distâncias da tinta a partir do ponto de origem do texto (início da linha de base).
  left: number; // quanto a tinta vai para a esquerda da origem (positivo = à esquerda)
  right: number;
  ascent: number;
  descent: number;
  width: number;
  height: number;
};

// Mede a tinta real (não a caixa de avanço) de cada linha, com o tracking aplicado.
export const useInkMetrics = (
  lines: string[],
  fontSize: number,
  trackingEm: number,
): Ink[] | null => {
  const [handle] = useState(() => delayRender('medindo Archivo Black'));
  const [metrics, setMetrics] = useState<Ink[] | null>(null);
  const key = lines.join('|');

  useEffect(() => {
    let cancelled = false;
    (async () => {
      await waitUntilDone();
      await document.fonts.load(`400 ${fontSize}px "${ARCHIVO}"`, key);
      const canvas = document.createElement('canvas');
      const ctx = canvas.getContext('2d')!;
      ctx.font = `400 ${fontSize}px "${ARCHIVO}"`;
      (ctx as unknown as {letterSpacing: string}).letterSpacing = `${trackingEm * fontSize}px`;
      ctx.textAlign = 'left';
      ctx.textBaseline = 'alphabetic';
      const result = key.split('|').map((line) => {
        const m = ctx.measureText(line);
        return {
          left: m.actualBoundingBoxLeft,
          right: m.actualBoundingBoxRight,
          ascent: m.actualBoundingBoxAscent,
          descent: m.actualBoundingBoxDescent,
          width: m.actualBoundingBoxLeft + m.actualBoundingBoxRight,
          height: m.actualBoundingBoxAscent + m.actualBoundingBoxDescent,
        };
      });
      if (!cancelled) {
        setMetrics(result);
        continueRender(handle);
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [handle, key, fontSize, trackingEm]);

  return metrics;
};

// O grão é cinza médio em mistura normal. Para a cor média do fundo continuar
// sendo a cor pedida, a base é compensada pela opacidade do grão.
export const compensateForGrain = (hex: string, opacity: number) => {
  const n = parseInt(hex.slice(1), 16);
  const ch = [(n >> 16) & 255, (n >> 8) & 255, n & 255].map((c) =>
    Math.round(Math.min(255, Math.max(0, (c - opacity * 127.5) / (1 - opacity)))),
  );
  return `rgb(${ch.join(',')})`;
};

// Grão de papel em feTurbulence. A semente muda a cada GRAIN_STEP frames.
export const PaperGrain: React.FC<{
  opacity: number;
  step?: number;
  baseFrequency?: number;
}> = ({opacity, step = 2, baseFrequency = 0.85}) => {
  const frame = useCurrentFrame();
  const seed = Math.floor(frame / step) + 1;
  const id = `grain-${seed}`;
  return (
    <AbsoluteFill style={{opacity}}>
      <svg width={WIDTH} height={HEIGHT} viewBox={`0 0 ${WIDTH} ${HEIGHT}`}>
        <filter id={id} x="0" y="0" width="100%" height="100%" filterUnits="userSpaceOnUse">
          <feTurbulence
            type="fractalNoise"
            baseFrequency={baseFrequency}
            numOctaves={3}
            seed={seed}
            stitchTiles="stitch"
            result="noise"
          />
          <feColorMatrix
            in="noise"
            type="saturate"
            values="0"
            result="gray"
          />
          <feComponentTransfer in="gray">
            <feFuncR type="linear" slope="2.2" intercept="-0.6" />
            <feFuncG type="linear" slope="2.2" intercept="-0.6" />
            <feFuncB type="linear" slope="2.2" intercept="-0.6" />
            <feFuncA type="linear" slope="0" intercept="1" />
          </feComponentTransfer>
        </filter>
        <rect width={WIDTH} height={HEIGHT} filter={`url(#${id})`} />
      </svg>
    </AbsoluteFill>
  );
};
