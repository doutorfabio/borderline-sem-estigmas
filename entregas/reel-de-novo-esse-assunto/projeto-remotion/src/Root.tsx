import {Composition, Still} from "remotion";
import {Reel} from "./Reel";
import {Capa} from "./Capa";
import {DURACAO, FPS} from "./dados";
export const Root = () => (
  <>
    <Composition id="Reel" component={Reel} durationInFrames={DURACAO} fps={FPS} width={1080} height={1920} />
    <Still id="Capa" component={Capa} width={1080} height={1920} />
  </>
);
