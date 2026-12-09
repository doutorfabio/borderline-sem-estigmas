import React from 'react';
import {AbsoluteFill, random, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {ARCHIVO, compensateForGrain, HEIGHT, PaperGrain, SAFE, SAFE_CENTER_Y, WIDTH, useInkMetrics} from './shared';

// ===== Tempos de corte (frames, 30fps) =====
export const SNAP = 48; // as camadas começam a encaixar no registro
export const SETTLE_FRAMES = 6; // duração do spring; a partir de SNAP + SETTLE_FRAMES tudo fica parado
export const END = 75;
export const JITTER_STEP = 2; // o fora de registro é recalculado a cada N frames

// ===== Fora de registro =====
const OFFSET_MIN = 4; // px, por eixo
const OFFSET_MAX = 8; // px, por eixo
const ROT_MAX = 0.3; // graus
const OVERSHOOT_PX = 1.2; // amplitude do passo extra; o excesso líquido além do registro fica em torno de 1px
const SEED = 'nao-e-culpa-sua';

// ===== Visual =====
const LINES = ['NÃO É', 'CULPA', 'SUA'];
const PAPER = '#EDE4D3';
const GRAIN_OPACITY = 0.12;
const BASE = compensateForGrain(PAPER, GRAIN_OPACITY);
const RED = '#A62B24';
const DARK = '#1A1A1A';
const LINE_HEIGHT = 0.95;
const TARGET_WIDTH = WIDTH * 0.84;
const ROUGH_PX = 2; // irregularidade máxima da borda da tinta
const REF_SIZE = 200;
const EDGE_SEED = 3; // mesma borda irregular nas duas camadas: no registro elas coincidem

type LayerId = 'red' | 'dark';

const jitter = (layer: LayerId, step: number) => {
  const axis = (a: string) => {
    const mag = OFFSET_MIN + (OFFSET_MAX - OFFSET_MIN) * random(`${SEED}-${layer}-${a}-mag-${step}`);
    // As camadas sempre saem para lados opostos, para o fora de registro aparecer.
    const darkSign = random(`${SEED}-${a}-sign-${step}`) < 0.5 ? -1 : 1;
    const sign = layer === 'dark' ? darkSign : -darkSign;
    return mag * sign;
  };
  return {
    x: axis('x'),
    y: axis('y'),
    r: (random(`${SEED}-${layer}-r-${step}`) * 2 - 1) * ROT_MAX,
  };
};

// Pequeno passo além do zero e volta, entre o 2º e o 6º frame do spring.
const overshootBump = (t: number) => {
  const a = 2;
  const b = SETTLE_FRAMES;
  if (t <= a || t >= b) return 0;
  return Math.sin((Math.PI * (t - a)) / (b - a));
};

export const layerOffset = (layer: LayerId, frame: number, fps: number) => {
  if (frame < SNAP) {
    return jitter(layer, Math.floor(frame / JITTER_STEP));
  }
  if (frame >= SNAP + SETTLE_FRAMES) {
    return {x: 0, y: 0, r: 0};
  }
  const start = jitter(layer, Math.floor((SNAP - 1) / JITTER_STEP));
  const t = frame - SNAP;
  const p = spring({frame: t, fps, config: {damping: 200}, durationInFrames: SETTLE_FRAMES});
  const bump = overshootBump(t);
  return {
    x: start.x * (1 - p) - Math.sign(start.x) * OVERSHOOT_PX * bump,
    y: start.y * (1 - p) - Math.sign(start.y) * OVERSHOOT_PX * bump,
    r: start.r * (1 - p),
  };
};

const InkDefs: React.FC<{id: string; angle: number; seed: number}> = ({id, angle, seed}) => (
  <defs>
    {/* Meio-tom fino: furos de papel numa trama girada, como uma chapa de riso. */}
    <pattern
      id={`${id}-dots`}
      width={5}
      height={5}
      patternUnits="userSpaceOnUse"
      patternTransform={`rotate(${angle})`}
    >
      <rect width={5} height={5} fill="white" />
      <circle cx={2.5} cy={2.5} r={0.95} fill="black" />
    </pattern>
    <mask id={`${id}-mask`} maskUnits="userSpaceOnUse" x={0} y={0} width={WIDTH} height={HEIGHT}>
      <rect width={WIDTH} height={HEIGHT} fill={`url(#${id}-dots)`} />
    </mask>
    {/* Borda irregular e pequenas falhas de tinta. Sem desfoque. */}
    <filter
      id={`${id}-rough`}
      filterUnits="userSpaceOnUse"
      x={0}
      y={0}
      width={WIDTH}
      height={HEIGHT}
      colorInterpolationFilters="sRGB"
    >
      <feTurbulence type="fractalNoise" baseFrequency={0.045} numOctaves={2} seed={EDGE_SEED} result="warp" />
      <feDisplacementMap
        in="SourceGraphic"
        in2="warp"
        scale={ROUGH_PX * 2}
        xChannelSelector="R"
        yChannelSelector="G"
        result="edged"
      />
      <feTurbulence type="fractalNoise" baseFrequency={0.6} numOctaves={2} seed={seed + 7} result="speck" />
      <feColorMatrix
        in="speck"
        type="matrix"
        values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  14 0 0 0 -4.6"
        result="voids"
      />
      <feComposite in="edged" in2="voids" operator="in" />
    </filter>
  </defs>
);

export const NaoECulpaSua: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const ref = useInkMetrics(LINES, REF_SIZE, 0);

  if (!ref) {
    return <AbsoluteFill style={{backgroundColor: BASE}} />;
  }

  // Largura máxima do bloco: 84%, reduzida para que o deslocamento máximo
  // (offset + overshoot + borda + rotação) nunca saia da margem de 8%.
  const refWidth = Math.max(...ref.map((m) => m.width));
  const refBlockH = ref[0].ascent + LINE_HEIGHT * REF_SIZE * (LINES.length - 1) + ref[LINES.length - 1].descent;
  const rotReach = (refBlockH / 2) * Math.sin((ROT_MAX * Math.PI) / 180); // aproximação, refinada abaixo
  const excursion = OFFSET_MAX + OVERSHOOT_PX + ROUGH_PX + rotReach * (TARGET_WIDTH / refWidth) + 1;
  const blockWidth = Math.min(TARGET_WIDTH, SAFE.right - SAFE.left - 2 * excursion);
  const fontSize = (blockWidth / refWidth) * REF_SIZE;
  const k = fontSize / REF_SIZE;
  const lines = ref.map((m) => ({
    left: m.left * k,
    right: m.right * k,
    ascent: m.ascent * k,
    descent: m.descent * k,
  }));
  const lh = LINE_HEIGHT * fontSize;
  const blockTopFromBase0 = lines[0].ascent;
  const blockH = lines[0].ascent + lh * (LINES.length - 1) + lines[LINES.length - 1].descent;
  const baseline0 = SAFE_CENTER_Y - blockH / 2 + blockTopFromBase0;

  const Layer: React.FC<{layer: LayerId; color: string; angle: number; seed: number}> = ({
    layer,
    color,
    angle,
    seed,
  }) => {
    const o = layerOffset(layer, frame, fps);
    const id = `ink-${layer}`;
    return (
      <AbsoluteFill style={{mixBlendMode: 'multiply'}}>
        <svg width={WIDTH} height={HEIGHT} viewBox={`0 0 ${WIDTH} ${HEIGHT}`}>
          <InkDefs id={id} angle={angle} seed={seed} />
          <g transform={`translate(${o.x} ${o.y}) rotate(${o.r} ${WIDTH / 2} ${SAFE_CENTER_Y})`}>
            <g mask={`url(#${id}-mask)`}>
              <g filter={`url(#${id}-rough)`}>
                {LINES.map((line, i) => (
                  <text
                    key={line}
                    x={WIDTH / 2 - (lines[i].right - lines[i].left) / 2}
                    y={baseline0 + lh * i}
                    fontFamily={ARCHIVO}
                    fontSize={fontSize}
                    fill={color}
                  >
                    {line}
                  </text>
                ))}
              </g>
            </g>
          </g>
        </svg>
      </AbsoluteFill>
    );
  };

  return (
    <AbsoluteFill style={{backgroundColor: BASE}}>
      <PaperTone />
      <PaperGrain opacity={GRAIN_OPACITY} />
      <Layer layer="red" color={RED} angle={15} seed={11} />
      <Layer layer="dark" color={DARK} angle={45} seed={23} />
    </AbsoluteFill>
  );
};

// Variação lenta de tom, como papel de impressão. Fixa: o papel não muda, só o grão.
const PaperTone: React.FC = () => (
  <AbsoluteFill style={{opacity: 0.14, mixBlendMode: 'multiply'}}>
    <svg width={WIDTH} height={HEIGHT} viewBox={`0 0 ${WIDTH} ${HEIGHT}`}>
      <filter id="paper-tone" filterUnits="userSpaceOnUse" x={0} y={0} width={WIDTH} height={HEIGHT}>
        <feTurbulence type="fractalNoise" baseFrequency="0.0035 0.006" numOctaves={4} seed={5} result="n" />
        <feColorMatrix
          in="n"
          type="matrix"
          values="0 0 0 0 0.62  0 0 0 0 0.52  0 0 0 0 0.38  1.6 0 0 0 -0.35"
        />
      </filter>
      <rect width={WIDTH} height={HEIGHT} filter="url(#paper-tone)" />
    </svg>
  </AbsoluteFill>
);
