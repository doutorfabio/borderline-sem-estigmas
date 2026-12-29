import React from "react";
import {AbsoluteFill} from "remotion";
import {COR} from "./dados";
import {FundoPapel, Reticula, Tira} from "./Papel";
import {Recorte} from "./Cenas";
import {FORTE, GRANDE, cabe, useFontes} from "./fontes";

// Capa: quadro real da gravação. Tudo dentro do recorte 3:4 da grade (y 240 a 1680).
export const Capa: React.FC = () => {
  const ok = useFontes();
  if (!ok) return null;
  const px = cabe("BORDERLINE", 876);
  const P = ({x, cor = "#FBF7EC"}: {x: string; cor?: string}) => <span style={{color: cor, WebkitTextStroke: "14px #131d17", paintOrder: "stroke fill", textShadow: "0 6px 0 rgba(12,18,15,.7), 0 12px 28px rgba(0,0,0,.5)"}}>{x}</span>;
  const linha = {display: "flex", justifyContent: "center", gap: 30, whiteSpace: "nowrap", fontFamily: FORTE, fontWeight: 800, fontSize: 126, lineHeight: "128px", letterSpacing: "-0.02em"} as const;
  return (
    <AbsoluteFill>
      <FundoPapel cor="mostarda" id="cp" />
      <Reticula id="cpr" cor={COR.verde} fx={-40} fy={1700} raio={1500} op={0.8} />
      <AbsoluteFill style={{transform: "translate(-14px, 80px)"}}><Recorte arquivo="corte2-b.webm" entra={0} desce={0} /></AbsoluteFill>
      <Tira id="cpt" x={72} y={1176} w={936} h={196} cor="vermelho" miolo={COR.creme} rot={-1.6} entra={-20}>
        <div style={{position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: GRANDE, fontSize: px, lineHeight: 1, letterSpacing: "-0.015em", color: "#FBF7EC"}}>BORDERLINE</div>
      </Tira>
      <div style={{position: "absolute", left: 60, width: 960, top: 1384}}>
        <div style={linha}><P x="De" /><P x="novo" /></div>
        <div style={linha}><P x="esse" /><P x="assunto?" cor="#EDB43A" /></div>
      </div>
    </AbsoluteFill>
  );
};
