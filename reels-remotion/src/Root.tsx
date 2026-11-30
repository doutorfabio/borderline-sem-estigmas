import { Composition, staticFile } from "remotion";
import {
  CaptionedVideo,
  calculateCaptionedVideoMetadata,
  captionedVideoSchema,
} from "./CaptionedVideo";
import {
  ComparacaoLadoALado,
  comparacaoSchema,
} from "./ComparacaoLadoALado";
import { MitoApego } from "./MitoApego";
import { MitoRindo } from "./MitoRindo";
import { CartaoPalavra, cartaoSchema } from "./CartaoPalavra";
import { LegendaInjustica } from "./LegendaInjustica";

// Each <Composition> is an entry in the sidebar!

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="CaptionedVideo"
        component={CaptionedVideo}
        calculateMetadata={calculateCaptionedVideoMetadata}
        schema={captionedVideoSchema}
        width={1080}
        height={1920}
        defaultProps={{
          src: staticFile("sample-video.mp4"),
        }}
      />
      <Composition
        id="ComparacaoLadoALado"
        component={ComparacaoLadoALado}
        schema={comparacaoSchema}
        durationInFrames={360}
        fps={30}
        width={1080}
        height={1920}
        defaultProps={{
          rotuloEsquerda: "Lado A",
          rotuloDireita: "Lado B",
          corDestaque: "#c83c1e",
        }}
      />
      <Composition
        id="MitoRindo"
        component={MitoRindo}
        durationInFrames={450}
        fps={30}
        width={1080}
        height={1920}
      />
      <Composition
        id="MitoApego"
        component={MitoApego}
        durationInFrames={450}
        fps={30}
        width={1080}
        height={1920}
      />
      <Composition
        id="CardInjustica"
        component={CartaoPalavra}
        schema={cartaoSchema}
        durationInFrames={36}
        fps={30}
        width={1080}
        height={1920}
        defaultProps={{ palavra: "INJUSTIÇA", fundo: "#D65D1A", tinta: "#0D070D", fundoEscuro: "#803810" }}
      />
      <Composition
        id="CardCulpa"
        component={CartaoPalavra}
        schema={cartaoSchema}
        durationInFrames={24}
        fps={30}
        width={1080}
        height={1920}
        defaultProps={{ palavra: "CULPA", fundo: "#031E2C", tinta: "#D5BFA4", fundoEscuro: "#02121A" }}
      />
      <Composition
        id="CardLimite"
        component={CartaoPalavra}
        schema={cartaoSchema}
        durationInFrames={27}
        fps={30}
        width={1080}
        height={1920}
        defaultProps={{ palavra: "LIMITE", fundo: "#D5A641", tinta: "#0D070D", fundoEscuro: "#806427" }}
      />
      <Composition
        id="LegendaInjustica"
        component={LegendaInjustica}
        durationInFrames={924}
        fps={30}
        width={1080}
        height={1920}
      />
      <Composition
        id="CardFinal"
        component={CartaoPalavra}
        schema={cartaoSchema}
        durationInFrames={66}
        fps={30}
        width={1080}
        height={1920}
        defaultProps={{ palavra: "DR. FABIO SCHMIDT", fundo: "#0D0D0D", tinta: "#F3EBDD", fundoEscuro: "#5A5A5A", sub: "Conheça as aulas para a família", larguraMax: 0.62, semAchatar: true }}
      />
    </>
  );
};
