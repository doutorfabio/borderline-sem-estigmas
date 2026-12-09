import React from 'react';
import {Composition} from 'remotion';
import {TudoNada} from './TudoNada';
import {NaoECulpaSua} from './NaoECulpaSua';
import {FPS, HEIGHT, WIDTH} from './shared';

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="TudoNada"
        component={TudoNada}
        durationInFrames={75}
        fps={FPS}
        width={WIDTH}
        height={HEIGHT}
      />
      <Composition
        id="NaoECulpaSua"
        component={NaoECulpaSua}
        durationInFrames={75}
        fps={FPS}
        width={WIDTH}
        height={HEIGHT}
      />
    </>
  );
};
