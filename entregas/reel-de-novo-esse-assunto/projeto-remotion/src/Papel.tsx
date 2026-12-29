import React, {useMemo} from "react";
import {AbsoluteFill, Img, interpolate, random, staticFile, useCurrentFrame, Easing} from "remotion";
import {RASGO} from "./dados";

export type Tex = "creme" | "verde" | "vermelho" | "mostarda";
export const tex = (t: string) => staticFile(`tex/${t}.jpg`);

// Relógio do stop motion: 12 quadros por segundo.
export const passo = (f: number) => Math.floor((f * 12) / 30);
export const usePasso = () => passo(useCurrentFrame());
const tremor = (semente: string, st: number, amp: number) => (random(`${semente}-${st % 5}`) - 0.5) * 2 * amp;

// Ruído suave em várias escalas para borda de papel rasgado.
const ruido = (semente: string, x: number) => {
  const oit = (esc: number, k: string) => {
    const i = Math.floor(x / esc);
    const t = x / esc - i;
    const u = t * t * (3 - 2 * t);
    return (random(`${semente}${k}${i}`) * (1 - u) + random(`${semente}${k}${i + 1}`) * u) * 2 - 1;
  };
  return oit(70, "a") * 0.5 + oit(24, "b") * 0.3 + oit(9, "c") * 0.24;
};

export const caminhoRasgado = (w: number, h: number, sem: string, topo: number, lado: number, sobra = 0) => {
  const p: string[] = [];
  const add = (x: number, y: number) => p.push(`${x.toFixed(1)},${y.toFixed(1)}`);
  const a = -sobra;
  for (let x = 0; x <= w; x += 6) add(x, a + ruido(sem + "t", x) * topo);
  for (let y = 0; y <= h; y += 6) add(w - a + ruido(sem + "d", y) * lado, y);
  for (let x = w; x >= 0; x -= 6) add(x, h - a + ruido(sem + "b", x) * topo);
  for (let y = h; y >= 0; y -= 6) add(a + ruido(sem + "e", y) * lado, y);
  return `M${p.join("L")}Z`;
};

// Tira de papel rasgado. Entra em três passos secos e fica tremendo de leve.
export const Tira: React.FC<{
  x: number; y: number; w: number; h: number; cor: Tex; miolo?: string; rot?: number;
  entra: number; id: string; rasga?: boolean; children?: React.ReactNode;
}> = ({x, y, w, h, cor, miolo = "#FBF7EC", rot = 0, entra, id, rasga, children}) => {
  const f = useCurrentFrame();
  const st = usePasso();
  const d = f - entra;
  const v = st % 3;
  const [papel, borda] = useMemo(
    () => [caminhoRasgado(w, h, `${id}${v}`, 5, 13), caminhoRasgado(w, h, `${id}m${v}`, 6, 15, 7)],
    [w, h, id, v],
  );
  if (d < 0) return null;
  const k = Math.min(3, Math.floor(d / 2)); // 0, 1, 2, assentada
  const giro = [rot + 3.6, rot - 1.6, rot + 0.7, rot][k] + tremor(id + "r", st, 0.28);
  const esc = rasga ? 1 : [1.02, 0.975, 1.008, 1][k];
  const dy = rasga ? 0 : [46, -7, 3, 0][k];
  // rasga: a tira aparece como papel sendo puxado da esquerda para a direita
  const pr = rasga ? interpolate(d, [0, 7], [0.12, 1.06], {extrapolateRight: "clamp", easing: Easing.out(Easing.quad)}) : 2;
  const corte = rasga && pr < 1.05
    ? `polygon(-5% -20%, ${Array.from({length: 13}, (_, i) => `${(pr * 100 + ruido(id + "c" + st, i * 24) * 5).toFixed(1)}% ${(-20 + (i * 140) / 12).toFixed(1)}%`).join(",")}, -5% 120%)`
    : undefined;
  return (
    <div
      style={{
        position: "absolute", left: x, top: y, width: w, height: h,
        transform: `translate(${tremor(id + "x", st, 1.1)}px, ${dy + tremor(id + "y", st, 1.1)}px) rotate(${giro}deg) scale(${esc})`,
        filter: "drop-shadow(0 3px 2px rgba(0,0,0,.35)) drop-shadow(0 14px 16px rgba(0,0,0,.34))",
      }}
    >
      <div style={{position: "absolute", inset: 0, clipPath: corte}}>
        <svg width={w} height={h} style={{position: "absolute", inset: 0, overflow: "visible"}}>
          <defs>
            <clipPath id={`c-${id}`}><path d={papel} /></clipPath>
            <clipPath id={`m-${id}`}><path d={borda} /></clipPath>
          </defs>
          <path d={borda} fill={miolo} />
          <image href={tex("creme")} x={-60} y={-200} width={1200} height={2040} clipPath={`url(#m-${id})`} opacity={0.35} />
          <image href={tex(cor)} x={-90 - random(id) * 120} y={-random(id + "q") * Math.max(0, 2030 - h)} width={1200} height={2040} clipPath={`url(#c-${id})`} />
        </svg>
        <div style={{position: "absolute", inset: 0}}>{children}</div>
      </div>
    </div>
  );
};

// Marca-texto riscado à mão, com pontas falhadas.
export const MarcaTexto: React.FC<{x: number; y: number; w: number; h: number; entra: number; dur?: number; id: string; cor?: string; op?: number}> = ({
  x, y, w, h, entra, dur = 8, id, cor = "#D9A02B", op = 1,
}) => {
  const f = useCurrentFrame();
  const st = usePasso();
  if (f < entra) return null;
  const p = interpolate(f, [entra, entra + dur], [0.12, 1], {extrapolateRight: "clamp", easing: Easing.out(Easing.cubic)});
  const n = 9;
  const faixas = Array.from({length: n}, (_, i) => {
    const y0 = (i / n) * h;
    const ini = -random(id + "i" + i) * 26;
    const fim = w * p + (random(id + "f" + i) - 0.35) * 34;
    const ond = (q: number) => Math.sin(q * 3.1 + 0.6) * h * 0.035 + tremor(id + "w", st, 0.8);
    return (
      <path
        key={i}
        d={`M${ini},${y0 + ond(0)} Q${fim / 2},${y0 - h * 0.05 + ond(0.5)} ${fim},${y0 + ond(1)} L${fim - 4},${y0 + h / n + 2 + ond(1)} Q${fim / 2},${y0 + h / n + 2 - h * 0.05 + ond(0.5)} ${ini + 3},${y0 + h / n + 2 + ond(0)}Z`}
        fill={cor}
        opacity={op * (0.86 + random(id + "o" + i) * 0.14)}
      />
    );
  });
  return (
    <svg width={w} height={h} style={{position: "absolute", left: x, top: y, overflow: "visible", mixBlendMode: "multiply"}}>
      <g transform="rotate(-1.1)">{faixas}</g>
    </svg>
  );
};

// Retícula de jornal: pontos que crescem na direção de um foco.
export const Reticula: React.FC<{cor: string; fx: number; fy: number; raio: number; op?: number; passoPx?: number; id: string}> = ({
  cor, fx, fy, raio, op = 1, passoPx = 24, id,
}) => {
  const st = usePasso();
  const d = useMemo(() => {
    const o: string[] = [];
    const a = (18 * Math.PI) / 180;
    for (let i = -70; i < 90; i++)
      for (let j = -50; j < 110; j++) {
        const u = i * passoPx, v = j * passoPx + (i % 2 ? passoPx / 2 : 0);
        const x = 300 + u * Math.cos(a) - v * Math.sin(a), y = u * Math.sin(a) + v * Math.cos(a);
        if (x < -20 || x > 1100 || y < -20 || y > 1940) continue;
        const r = passoPx * 0.62 * Math.max(0, 1 - Math.hypot(x - fx, y - fy) / raio);
        if (r > 1.1) o.push(`M${(x - r).toFixed(1)},${y.toFixed(1)}a${r.toFixed(1)},${r.toFixed(1)} 0 1,0 ${(2 * r).toFixed(1)},0a${r.toFixed(1)},${r.toFixed(1)} 0 1,0 ${(-2 * r).toFixed(1)},0`);
      }
    return o.join("");
  }, [fx, fy, raio, passoPx]);
  return (
    <svg width={1080} height={1920} style={{position: "absolute", inset: 0, mixBlendMode: "multiply"}}>
      <path d={d} fill={cor} opacity={op} transform={`translate(${tremor(id + "x", st, 1.4)},${tremor(id + "y", st, 1.4)})`} />
    </svg>
  );
};

// Polígono do lado já revelado por uma frente de rasgo que avança em "angulo".
const frente = (p: number, angulo: number, sem: string, desloc: number, amp: number, inverso = false) => {
  const a = (angulo * Math.PI) / 180;
  const dx = Math.cos(a), dy = Math.sin(a), nx = -dy, ny = dx;
  const meio = Math.abs(dx) * 540 + Math.abs(dy) * 960;
  const alcance = meio + 190;
  const pos = -alcance + 2 * alcance * p + desloc;
  const pts: string[] = [];
  for (let q = -1200; q <= 1200; q += 9) {
    const r = pos + ruido(sem, q + 5000) * amp;
    pts.push(`${(540 + dx * r + nx * q).toFixed(1)},${(960 + dy * r + ny * q).toFixed(1)}`);
  }
  const L = inverso ? 3200 : -3200;
  const fecha = [1200, -1200].map((q) => `${(540 + dx * L + nx * q).toFixed(1)},${(960 + dy * L + ny * q).toFixed(1)}`);
  return `M${pts.join("L")}L${fecha.join("L")}Z`;
};

// Conteúdo que entra e sai com a página sendo rasgada.
export const PaginaRasgada: React.FC<{entra: number; sai: number; angulo: number; faixa: string; id: string; seco?: boolean; children: React.ReactNode}> = ({
  entra, sai, angulo, faixa, id, seco, children,
}) => {
  const f = useCurrentFrame();
  const st = usePasso();
  if (f < entra || f >= sai) return null;
  const entrando = f < entra + RASGO;
  const saindo = !seco && f >= sai - RASGO; // seco: sai em corte, em cima do corte da gravação
  if (!entrando && !saindo) return <AbsoluteFill>{children}</AbsoluteFill>;
  const t = entrando ? (f - entra + 1) / (RASGO + 1) : (f - (sai - RASGO) + 1) / (RASGO + 1);
  const p = interpolate(t, [0, 1], [0, 1], {easing: Easing.bezier(0.45, 0.05, 0.4, 1)});
  const s1 = `${id}${entrando ? "e" : "s"}${st % 3}`;
  // entrando: conteúdo atrás da frente. saindo: conteúdo ainda à frente dela.
  const sinal = entrando ? 1 : -1;
  const cid = `rasgo-${id}`;
  const conteudo = frente(p, angulo, s1 + "1", 0, 26, saindo);
  const creme = frente(p, angulo, s1 + "2", sinal * 64, 34, saindo);
  const cor = frente(p, angulo, s1 + "3", sinal * 118, 40, saindo);
  return (
    <AbsoluteFill>
      <svg width={1080} height={1920} style={{position: "absolute", inset: 0, overflow: "hidden", filter: "drop-shadow(0 0 22px rgba(0,0,0,.6))"}}>
        <defs>
          <clipPath id={`${cid}a`}><path d={cor} /></clipPath>
          <clipPath id={`${cid}b`}><path d={creme} /></clipPath>
        </defs>
        <image href={tex(faixa)} width={1200} height={2040} clipPath={`url(#${cid}a)`} />
      </svg>
      <svg width={1080} height={1920} style={{position: "absolute", inset: 0, filter: "drop-shadow(0 0 9px rgba(0,0,0,.45))"}}>
        <image href={tex("creme")} width={1200} height={2040} clipPath={`url(#${cid}b)`} />
      </svg>
      <AbsoluteFill style={{clipPath: `path("${conteudo}")`}}>{children}</AbsoluteFill>
    </AbsoluteFill>
  );
};

export const FundoPapel: React.FC<{cor: Tex; id: string}> = ({cor, id}) => {
  const st = usePasso();
  return (
    <Img src={tex(cor)} style={{position: "absolute", left: -60, top: -60, width: 1200, height: 2040, transform: `translate(${tremor(id + "x", st, 2)}px,${tremor(id + "y", st, 2)}px)`}} />
  );
};
