import React, {useEffect, useState} from 'react';
import {AbsoluteFill, cancelRender, continueRender, delayRender, Img, staticFile, useCurrentFrame} from 'remotion';
import {Audio} from '@remotion/media';
import './tema';
import {itens} from '../cenas';
import {desenhar, fundo, planosNoQuadro, TEXTURAS} from './motor';
import {episodio} from './tempo';

// As texturas do jornal precisam estar decodificadas antes do primeiro quadro.
const Texturas: React.FC = () => {
  const [espera] = useState(() => delayRender('texturas do jornal'));
  useEffect(() => {
    Promise.all(TEXTURAS.map((t) => Object.assign(new Image(), {src: staticFile(t)}).decode()))
      .then(() => continueRender(espera))
      .catch(cancelRender);
  }, [espera]);
  return <>{TEXTURAS.map((t) => <img key={t} src={staticFile(t)} style={{position: 'absolute', width: 1, height: 1, opacity: 0.01}} />)}</>;
};

export const Episodio: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{backgroundColor: '#000', overflow: 'hidden'}}>
      <Texturas />
      <div style={{position: 'absolute'}} dangerouslySetInnerHTML={{__html: fundo(frame, itens)}} />
      {planosNoQuadro(frame, itens).map((p) => (
        <Img key={p.id} src={staticFile(p.arquivo)} style={{position: 'absolute', width: 1080, height: 1920, top: p.y, opacity: p.opacidade}} />
      ))}
      <div style={{position: 'absolute'}} dangerouslySetInnerHTML={{__html: desenhar(frame, itens, staticFile)}} />
      {episodio.audio ? <Audio src={staticFile(episodio.audio)} /> : null}
    </AbsoluteFill>
  );
};
