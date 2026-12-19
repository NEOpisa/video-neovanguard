import React from 'react';
import {Composition} from 'remotion';
import {Episodio} from './nv/Episodio';
import {quadro} from './nv/tema';
import {duracaoTotal} from './nv/tempo';

export const Root: React.FC = () => (
  <Composition id="Episodio" component={Episodio} width={quadro.largura} height={quadro.altura} fps={quadro.fps} durationInFrames={Math.ceil(duracaoTotal * quadro.fps)} />
);
