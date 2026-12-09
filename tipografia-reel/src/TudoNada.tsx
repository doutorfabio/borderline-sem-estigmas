import React from 'react';
import {AbsoluteFill, Easing, interpolate, useCurrentFrame} from 'remotion';
import {ARCHIVO, compensateForGrain, HEIGHT, PaperGrain, SAFE, SAFE_CENTER_Y, WIDTH, useInkMetrics} from './shared';

// ===== Tempos de corte (frames, 30fps) =====
export const TUDO_START = 0;
export const CUT = 39; // TUDO some e NADA entra neste mesmo frame
export const END = 75;
export const ENTRY_FRAMES = 6; // duração da escala de entrada de TUDO
export const ENTRY_SCALE_FROM = 1.04;

// ===== Visual =====
const BG = '#0d0d0d';
const GRAIN_OPACITY = 0.08;
const BASE = compensateForGrain(BG, GRAIN_OPACITY);
const TUDO_COLOR = '#cc0000';
const NADA_COLOR = '#F5F5F5';
const TUDO_TRACKING = -0.02; // em
const TUDO_TARGET_WIDTH = WIDTH * 0.84;
// Na escala 1.04 da entrada, TUDO não pode passar da margem lateral de 8%.
const TUDO_REST_WIDTH = Math.min(TUDO_TARGET_WIDTH, (SAFE.right - SAFE.left) / ENTRY_SCALE_FROM);
const NADA_FONT_SIZE = 110;
const REF_SIZE = 200;

export const TudoNada: React.FC = () => {
  const frame = useCurrentFrame();
  const ref = useInkMetrics(['TUDO'], REF_SIZE, TUDO_TRACKING);
  const nada = useInkMetrics(['NADA'], NADA_FONT_SIZE, 0);

  if (!ref || !nada) {
    return <AbsoluteFill style={{backgroundColor: BASE}} />;
  }

  // TUDO: tamanho calculado pela largura real da tinta.
  const tudoSize = (TUDO_REST_WIDTH / ref[0].width) * REF_SIZE;
  const k = tudoSize / REF_SIZE;
  const t = {
    left: ref[0].left * k,
    right: ref[0].right * k,
    ascent: ref[0].ascent * k,
    descent: ref[0].descent * k,
  };
  const tudoX = WIDTH / 2 - (t.right - t.left) / 2;
  const tudoY = SAFE_CENTER_Y + (t.ascent - t.descent) / 2;
  const scale = interpolate(frame, [TUDO_START, TUDO_START + ENTRY_FRAMES], [ENTRY_SCALE_FROM, 1], {
    easing: Easing.out(Easing.cubic),
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  // NADA: centro exato do quadro, pela tinta.
  const n = nada[0];
  const nadaX = WIDTH / 2 - (n.right - n.left) / 2;
  const nadaY = HEIGHT / 2 + (n.ascent - n.descent) / 2;

  const showTudo = frame >= TUDO_START && frame < CUT;
  const showNada = frame >= CUT && frame < END;

  return (
    <AbsoluteFill style={{backgroundColor: BASE}}>
      <PaperGrain opacity={GRAIN_OPACITY} />
      <AbsoluteFill>
        <svg width={WIDTH} height={HEIGHT} viewBox={`0 0 ${WIDTH} ${HEIGHT}`}>
          {showTudo ? (
            <g
              transform={`translate(${WIDTH / 2} ${SAFE_CENTER_Y}) scale(${scale}) translate(${-WIDTH / 2} ${-SAFE_CENTER_Y})`}
            >
              <text
                x={tudoX}
                y={tudoY}
                fontFamily={ARCHIVO}
                fontSize={tudoSize}
                letterSpacing={TUDO_TRACKING * tudoSize}
                fill={TUDO_COLOR}
              >
                TUDO
              </text>
            </g>
          ) : null}
          {showNada ? (
            <text x={nadaX} y={nadaY} fontFamily={ARCHIVO} fontSize={NADA_FONT_SIZE} fill={NADA_COLOR}>
              NADA
            </text>
          ) : null}
        </svg>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
