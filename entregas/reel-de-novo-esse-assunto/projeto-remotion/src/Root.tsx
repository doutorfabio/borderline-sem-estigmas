import {Composition} from "remotion";
import {Reel} from "./Reel";
import {DURACAO, FPS} from "./dados";
export const Root = () => (
  <Composition id="Reel" component={Reel} durationInFrames={DURACAO} fps={FPS} width={1080} height={1920} />
);
