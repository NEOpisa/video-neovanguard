// Tempo da narração. Tudo no vídeo se prende às palavras ditas, nunca a segundos chutados.
import dados from '../../public/dados/episodio.json';

export type Palavra = {t: string; i: number; f: number};
export type Episodio = {
  titulo: string;
  idioma?: 'en' | 'pt';
  audio: string;
  duracao: number;
  palavras: Palavra[];
  cenas: {id: string; inicio: number; fim: number; ref: string}[];
  legendas: {inicio: number; fim: number; texto: string}[];
  destaques: string[];
  semLegenda?: string[];
};
export const episodio = dados as Episodio;

export const normalizar = (s: string) =>
  s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[^a-z0-9]+/g, '');

const procurar = (trecho: string, depoisDe: number) => {
  const alvo = trecho.split(/\s+/).filter(Boolean).map(normalizar);
  const ps = episodio.palavras;
  const k = ps.findIndex((p, i) => p.i >= depoisDe && alvo.every((w, j) => ps[i + j] && normalizar(ps[i + j].t) === w));
  // erro ao montar é melhor que animação fora de sincronia
  if (k < 0) throw new Error(`Trecho não encontrado na narração depois de ${depoisDe.toFixed(1)}s: "${trecho}"`);
  return {i: ps[k].i, f: ps[k + alvo.length - 1].f};
};
/** Segundo do vídeo em que a frase começa. */
export const quando = (trecho: string, depoisDe = 0) => procurar(trecho, depoisDe).i;
/** Segundo do vídeo em que a frase termina. */
export const fimDe = (trecho: string, depoisDe = 0) => procurar(trecho, depoisDe).f;

export const duracaoTotal = Math.max(episodio.duracao + 1.5, ...episodio.cenas.map((c) => c.fim));
export const fimDaVoz = episodio.palavras.length ? episodio.palavras[episodio.palavras.length - 1].f : episodio.duracao;
