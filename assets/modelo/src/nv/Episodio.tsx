import React from 'react';
import {AbsoluteFill, staticFile, useCurrentFrame} from 'remotion';
import {Audio} from '@remotion/media';
import './tema';
import {itens} from '../cenas';
import {desenhar} from './motor';
import {episodio} from './tempo';

export const Episodio: React.FC = () => (
  <AbsoluteFill>
    <div dangerouslySetInnerHTML={{__html: desenhar(useCurrentFrame(), itens)}} />
    {episodio.audio ? <Audio src={staticFile(episodio.audio)} /> : null}
  </AbsoluteFill>
);
