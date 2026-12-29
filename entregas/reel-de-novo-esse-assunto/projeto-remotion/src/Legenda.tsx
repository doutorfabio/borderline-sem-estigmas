import React, {useMemo} from "react";
import {interpolate, useCurrentFrame, Easing} from "remotion";
import {COR, LEGENDA, Bloco, Estilo} from "./dados";
import {caminhoRasgado, tex, passo} from "./Papel";
import {GRANDE, FORTE, larg} from "./fontes";

// Letra que chega esticada e assenta, uma depois da outra.
export const Estica: React.FC<{t: string; f0: number; px: number; cor: string; alto?: number; atraso?: number; contorno?: boolean; estilo?: React.CSSProperties}> = ({t, f0, px, cor, alto = 1, atraso = 0.7, contorno, estilo}) => {
  const d = useCurrentFrame() - f0;
  return (
    <span style={{display: "inline-block", whiteSpace: "pre", fontFamily: GRANDE, fontSize: px, lineHeight: 1, letterSpacing: "-0.015em", color: cor, ...estilo}}>
      {t.split("").map((c, i) => {
        const e = d - i * atraso;
        const v = interpolate(e, [0, 2, 4, 6], [alto * 1.5, alto * 0.88, alto * 1.05, alto], {extrapolateLeft: "clamp", extrapolateRight: "clamp"});
        return <span key={i} style={{display: "inline-block", transformOrigin: "50% 86%", transform: `scaleY(${v})`, opacity: e < 0 ? 0 : 1, ...(contorno ? CONT(px) : {})}}>{c}</span>;
      })}
    </span>
  );
};
const CONT = (px: number): React.CSSProperties => ({
  WebkitTextStroke: `${Math.max(7, px * 0.085)}px #131d17`, paintOrder: "stroke fill",
  textShadow: "0 5px 0 rgba(12,18,15,.75), 0 10px 26px rgba(0,0,0,.55)",
});

const Tarja: React.FC<{p: {t: string; f: number}[]; cor: "vermelho" | "mostarda"; px: number}> = ({p, cor, px}) => {
  const f = useCurrentFrame();
  const t = p.map((x) => x.t).join(" ");
  const w = larg(t, px) + 64, h = px * 1.24, v = passo(f) % 3;
  const [a, b] = useMemo(() => [caminhoRasgado(w, h, `${t}${v}`, 4, 10), caminhoRasgado(w, h, `${t}m${v}`, 5, 12, 6)], [t, w, h, v]);
  const d = f - p[0].f;
  const r = interpolate(d, [-1, 3], [0, 104], {extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.quad)});
  const giro = [-4.2, -0.6, -2.2, -1.7][Math.max(0, Math.min(3, d >> 1))];
  return (
    <div style={{position: "relative", width: w, height: h, transform: `rotate(${giro}deg)`, opacity: r <= 0 ? 0 : 1, filter: "drop-shadow(0 8px 10px rgba(0,0,0,.45))"}}>
      <svg width={w} height={h} style={{position: "absolute", inset: 0, overflow: "visible", clipPath: `inset(-20px ${100 - r}% -20px -20px)`}}>
        <defs><clipPath id={`tj${t.replace(/\W/g, "")}`}><path d={a} /></clipPath></defs>
        <path d={b} fill="#FBF7EC" />
        <image href={tex(cor)} x={-120} y={-300} width={1200} height={2040} clipPath={`url(#tj${t.replace(/\W/g, "")})`} />
      </svg>
      <div style={{position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center", gap: px * 0.27, fontFamily: GRANDE, fontSize: px, lineHeight: 1, letterSpacing: "-0.015em", color: cor === "vermelho" ? "#FBF7EC" : COR.verde}}>
        {p.map((x, i) => {
          const e = f - x.f;
          return <span key={i} style={{opacity: e < 0 ? 0 : 1, transform: `scale(${e < 1 ? 1.24 : e < 2 ? 0.94 : e < 3 ? 1.03 : 1})`}}>{x.t}</span>;
        })}
      </div>
    </div>
  );
};

const Normal: React.FC<{p: {t: string; f: number}[]; modo: number}> = ({p, modo}) => {
  const f = useCurrentFrame();
  return (
    <div style={{display: "flex", gap: 17, whiteSpace: "nowrap", fontFamily: FORTE, fontWeight: 800, fontSize: 68, lineHeight: 1.08, color: COR.creme}}>
      {p.map((x, i) => {
        const d = f - x.f, k = Math.min(3, d);
        const tr = modo === 0 ? `scale(${[0.72, 1.12, 0.98, 1][k]})` : modo === 1 ? `translateY(${[40, 12, -4, 0][k]}px)` : `translateX(${[-44, -14, 4, 0][k]}px) skewX(${[14, 6, -2, 0][k]}deg)`;
        return <span key={i} style={{display: "inline-block", opacity: d < 0 ? 0 : 1, transform: d < 0 ? undefined : tr, WebkitTextStroke: "8px #131d17", paintOrder: "stroke fill", textShadow: "0 4px 0 rgba(12,18,15,.7), 0 8px 20px rgba(0,0,0,.5)"}}>{x.t}</span>;
      })}
    </div>
  );
};

const Linha: React.FC<{e: Estilo; p: {t: string; f: number}[]; modo: number}> = ({e, p, modo}) => {
  const t = p.map((x) => x.t).join(" ");
  if (e === "n") return <Normal p={p} modo={modo} />;
  if (e === "t" || e === "m") return <Tarja p={p} cor={e === "t" ? "vermelho" : "mostarda"} px={Math.min(118, (118 * 780) / (larg(t, 118) + 1))} />;
  const px = Math.min(176, (176 * 850) / larg(t, 176));
  return (
    <div style={{display: "flex", gap: px * 0.26, height: px * 0.98}}>
      {p.map((x, i) => <Estica key={i} t={x.t} f0={x.f} px={px} cor={e === "g" ? COR.creme : "#EDB43A"} contorno />)}
    </div>
  );
};

export const Legenda: React.FC = () => {
  const f = useCurrentFrame();
  const b: Bloco | undefined = LEGENDA.find((x) => f >= x.de && f < x.ate);
  if (!b) return null;
  const falta = b.ate - f; // sai encolhendo em 2 quadros
  return (
    <div style={{position: "absolute", left: 90, width: 900, bottom: 1920 - 1488, display: "flex", flexDirection: "column", alignItems: "center", gap: 14, transform: `scale(${falta === 1 ? 0.9 : falta === 2 ? 0.97 : 1})`, transformOrigin: "50% 70%", opacity: falta === 1 ? 0.55 : 1}}>
      {b.linhas.map((l, i) => <Linha key={i} e={l.e} p={l.p} modo={b.modo} />)}
    </div>
  );
};
