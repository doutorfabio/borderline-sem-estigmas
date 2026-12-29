import React from "react";
import {AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, interpolate, random, staticFile, useCurrentFrame} from "remotion";
import {C, RASGO, SFX, SOM, ZOOM, dentro, q, s} from "./dados";
import {PaginaRasgada} from "./Papel";
import {Aviso, Calada, Casa, DezRiscos, DoisLados, Fim, Frase, FraseFixa, Funciona, Pergunta, Sozinha, Trocar, Volta} from "./Cenas";
import {Legenda} from "./Legenda";
import {useFontes} from "./fontes";

const Rosto: React.FC = () => {
  const f = useCurrentFrame();
  const z = ZOOM.find(([a, b]) => f >= q(a) && f < q(b))?.[2] ?? 1;
  return (
    <AbsoluteFill style={{transform: `scale(${z})`, transformOrigin: f < q(140) ? "50% 0%" : "50% 38%"}}>
      <OffthreadVideo src={staticFile("rosto2.mp4")} muted style={{width: 1080, height: 1920}} />
    </AbsoluteFill>
  );
};

const quadro: Record<string, (d: number) => React.CSSProperties> = {
  festa: (d) => ({transform: `scale(${interpolate(d, [0, 75], [1.24, 1.3])})`, transformOrigin: "50% 9%"}),
  // o corte na direita deixa fora do quadro as marcas da parede que lembram letra
  janela: (d) => ({transform: `scale(${interpolate(d, [0, 12, 24, 36, 48, 60, 72], [1.155, 1.145, 1.112, 1.093, 1.064, 1.03, 1.004], {extrapolateRight: "clamp"})})`, transformOrigin: "0% 8%"}),
  homens: (d) => ({transform: `scale(${interpolate(d, [0, 95], [1.0, 1.07])})`, transformOrigin: "42% 32%"}),
};
// O rasgo termina exatamente no corte; a saída é seca, em cima do próximo corte.
const Broll: React.FC<{id: "festa" | "janela" | "homens"; angulo: number; faixa: string}> = ({id, angulo, faixa}) => {
  const f = useCurrentFrame();
  const entra = q(C[id][0]) - RASGO + 1;
  // antes dos homens a TV falha (tv.py), então ali não há rasgo
  if (id === "homens" && f < q(C.homens[0])) return null;
  return (
    <PaginaRasgada id={id} entra={entra} sai={q(C[id][1])} angulo={angulo} faixa={faixa} seco>
      <AbsoluteFill style={{backgroundColor: "#000", overflow: "hidden"}}>
        <AbsoluteFill style={quadro[id](f - entra)}>
          <Sequence from={entra}><OffthreadVideo src={staticFile(`${id}.mp4`)} muted /></Sequence>
        </AbsoluteFill>
        <div style={{position: "absolute", left: 0, right: 0, top: 0, height: 420, background: "linear-gradient(rgba(0,0,0,.42), rgba(0,0,0,0))"}} />
        <Aviso />
        {id === "homens" ? <DezRiscos /> : null}
      </AbsoluteFill>
    </PaginaRasgada>
  );
};

const Grao: React.FC = () => {
  const i = Math.floor(useCurrentFrame() / 2);
  return (
    <AbsoluteFill style={{mixBlendMode: "overlay", opacity: 0.05}}>
      <Img src={staticFile(`tex/grao${Math.floor(random("g" + i) * 6)}.png`)} style={{width: 1080, height: 1920, transform: `scale(${random("a" + i) > 0.5 ? 1 : -1}, ${random("b" + i) > 0.5 ? 1 : -1})`}} />
    </AbsoluteFill>
  );
};

const Sons: React.FC = () => (
  <>
    {SOM.map(([arq, em, vol, vel = 1], i) => {
      const {pico, dur} = SFX[arq];
      const de = Math.round(s(em) - (pico * 30) / vel);
      return (
        <Sequence key={i} from={Math.max(0, de)} durationInFrames={Math.ceil((dur * 30) / vel) + 1}>
          <Audio src={staticFile(`sfx/${arq}.wav`)} volume={vol} playbackRate={vel} startFrom={Math.max(0, -de)} />
        </Sequence>
      );
    })}
  </>
);

export const Reel: React.FC = () => {
  const f = useCurrentFrame();
  const ok = useFontes();
  if (!ok) return null;
  const em = (Object.keys(C) as (keyof typeof C)[]).find((k) => dentro(f, C[k]));
  return (
    <AbsoluteFill style={{backgroundColor: "#000"}}>
      {!em ? <Rosto /> : null}
      {em === "funciona" ? <Funciona /> : null}
      {em === "calada" ? <Calada /> : null}
      {em === "casa" ? <Casa /> : null}
      {em === "sozinha" ? <Sozinha /> : null}
      {em === "volta" ? <Volta /> : null}
      {em === "lados" ? <DoisLados /> : null}
      {em === "trocar" ? <Trocar /> : null}
      {em === "frase" ? <Frase /> : null}
      {em === "fim" ? <Fim /> : null}
      {f < q(C.funciona[0]) ? <FraseFixa /> : null}
      <Broll id="festa" angulo={168} faixa="vermelho" />
      <Broll id="janela" angulo={78} faixa="vermelho" />
      <Broll id="homens" angulo={12} faixa="mostarda" />
      <Legenda />
      <Grao />
      <Audio src={staticFile("voz2.wav")} />
      <Sons />
    </AbsoluteFill>
  );
};
