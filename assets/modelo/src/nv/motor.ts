// O padrão visual inteiro, em SVG: água, feed que rola, cometa, vidro, janela de site, terminal,
// moeda com a curva elíptica, legenda e encerramento. As cenas (src/cenas) só usam o `Kit`.
// O quadro tem 1080×1920; o painel de cada cena vai de x 78 a 934 e de y 220 a 1276 (centro x 506).
import {cores, marca} from '../marca';
import larguras from './larguras.json';
import {duracaoTotal, episodio, fimDaVoz, fimDe, normalizar, quando} from './tempo';

export type Quando = number | string; // segundos desde a chegada do item, ou as palavras da narração
export type Trecho = {
  texto: string; // palavra por palavra como está na fonte
  tamanho?: number; // letra (padrão 54)
  grifos: {trecho: string; em: Quando}[]; // parte do texto acima + quando acende
  rola?: Quando; // quando a página rola até aqui (padrão: 1,4 s antes do primeiro grifo)
};
export type Site = {endereco: string; titulo: string; data: string; fonte: string; trechos: Trecho[]};
export type Terminal = {caminho: string; comando: string[]; linhas: {rotulo?: string; texto: string; cor?: string}[]; fonte: string};
export type Moeda = {y: number; tamanho: number; x?: number; desenho?: number; chave?: number; cadeado?: number; hexagono?: number; risco?: number};
export type Item = {
  id: string;
  frase: string; // primeiras palavras da narração em que a tela chega ('' = começo)
  altura: number; // 1056 = painel cheio
  janela?: boolean; // true para site e terminal (a janela já é o painel)
  cena: (k: Kit) => void;
};

const {destaque: B, texto: W, suave: S, rotulo: L, ok: G, perigo: R, fundo: F0, fundoClaro: F1, vidro: V, painel: P} = cores;
export const TITULO = 'Oswald', MONO = 'JetBrains Mono', CORPO = 'Inter';
export const limita = (n: number) => Math.max(0, Math.min(n, 1));
export const suaviza = (x: number) => limita(x) ** 2 * (3 - 2 * limita(x));
const esc = (x: string) => x.replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('"', '&quot;');
/** Largura do texto para tamanho 1. */
export const largura = (x: string, fonte: string) =>
  [...x].reduce((a, v) => a + ((larguras[fonte as keyof typeof larguras] as Record<string, number>)[v] ?? 0.62), 0);

const PASSO = 1390; // distância entre telas do feed
const CENTRO = 506;

const defs = `<defs>
<linearGradient id="sea" x2="0" y2="1"><stop stop-color="${V}"/><stop offset=".32" stop-color="${F1}"/><stop offset=".83" stop-color="${F0}"/><stop offset="1" stop-color="${F1}"/></linearGradient>
<linearGradient id="wave" x2="0" y2="1"><stop stop-color="${B}" stop-opacity=".58"/><stop offset="1" stop-color="${B}" stop-opacity="0"/></linearGradient>
<linearGradient id="glass" x2=".8" y2="1"><stop stop-color="${V}"/><stop offset=".45" stop-color="${F1}"/><stop offset="1" stop-color="${P}"/></linearGradient>
<linearGradient id="rim" x2=".7" y2="1"><stop stop-color="${W}"/><stop offset=".24" stop-color="${B}"/><stop offset=".58" stop-color="${V}"/><stop offset=".87" stop-color="${B}"/><stop offset="1" stop-color="${S}"/></linearGradient>
<linearGradient id="traco" gradientUnits="userSpaceOnUse" x1="0" y1="-66" x2="0" y2="66"><stop stop-color="${S}"/><stop offset=".5" stop-color="#FFFFFF"/><stop offset="1" stop-color="${S}"/></linearGradient>
<radialGradient id="spot"><stop stop-color="${B}"/><stop offset="1" stop-color="${B}" stop-opacity="0"/></radialGradient>
<radialGradient id="spark"><stop stop-color="#fff"/><stop offset=".16" stop-color="${S}"/><stop offset=".4" stop-color="${B}" stop-opacity=".7"/><stop offset="1" stop-color="${B}" stop-opacity="0"/></radialGradient>
<clipPath id="inside"><rect x="78" y="220" width="856" height="1056" rx="60"/></clipPath>
<clipPath id="janela"><rect x="78" y="412" width="856" height="864" rx="34"/></clipPath>
<clipPath id="pagina"><rect x="80" y="512" width="852" height="694"/></clipPath>
<linearGradient id="fundo" x2="0" y2="1"><stop stop-color="${F0}" stop-opacity="0"/><stop offset=".35" stop-color="${F0}" stop-opacity=".9"/><stop offset="1" stop-color="${F0}"/></linearGradient>
<pattern id="varre" width="8" height="6" patternUnits="userSpaceOnUse"><rect width="8" height="2" fill="#fff" opacity=".045"/></pattern></defs>`;

// secp256k1, a curva do Bitcoin: y² = x³ + 7. Só a escala dos eixos muda, para caber na moeda.
const CX = (x: number) => (x - 0.28) * 22.5;
const CY = (y: number) => -y * 13;
const ponto = (x: number, lado: number) => [CX(x), lado * CY(Math.sqrt(Math.max(0, x ** 3 + 7)))];
const PONTOS = Array.from({length: 181}, (_, i) => {
  const y = 4.96 * (1 - i / 90); // passo em y: a ponta da esquerda fica redonda, sem quina
  return [CX(Math.cbrt(y * y - 7)), CY(y)];
});
const CURVA = 'M' + PONTOS.map((p) => p.map((v) => v.toFixed(2)).join(' ')).join('L');

/** Tudo que uma cena pode desenhar. `frame`: quadro do vídeo; `inicio`/`fim`: segundos em que a tela chega e sai. */
export class Kit {
  svg = '';
  readonly t: number; // segundo do vídeo
  readonly dt: number; // segundo desde a chegada desta tela
  constructor(readonly frame: number, readonly inicio: number, readonly fim: number) {
    this.t = frame / 30;
    this.dt = this.t - inicio;
  }

  // --- tempo ---
  /** Segundos desde a chegada do item até a frase ser dita (número passa direto). */
  em = (q: Quando) => (typeof q === 'number' ? q : quando(q, this.inicio - 0.05) - this.inicio);
  /** Segundos desde a chegada do item até a frase terminar. */
  fimDe = (frase: string) => fimDe(frase, this.inicio - 0.05) - this.inicio;
  /** 0→1 suave, começando em `q`. */
  vai = (q: Quando, dura = 0.45) => suaviza((this.dt - this.em(q)) / dura);

  // --- formas básicas ---
  bruto = (s: string) => void (this.svg += s);
  grupo = (transform = '', opacidade = 1) => this.bruto(`<g opacity="${limita(opacidade)}" transform="${transform}">`);
  fecha = () => this.bruto('</g>');
  oval = (x: number, y: number, rx: number, ry: number, cor = 'url(#spot)', op = 1) =>
    this.bruto(`<ellipse cx="${x}" cy="${y}" rx="${rx}" ry="${ry}" fill="${cor}" opacity="${limita(op)}"/>`);
  caixa = (x: number, y: number, w: number, h: number, raio: number, cor: string, borda = 'none', grossura = 2, op = 1) =>
    this.bruto(`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${raio}" fill="${cor}" fill-opacity="${op}" stroke="${borda}" stroke-width="${grossura}"/>`);
  /** Texto de uma linha; encolhe para caber em `max`. */
  texto = (v: string, y: number, tamanho: number, o: {cor?: string; x?: number; fonte?: string; max?: number; ancora?: 'start' | 'middle' | 'end'; op?: number; negrito?: boolean} = {}) => {
    const {cor = W, x = CENTRO, fonte = TITULO, max = 780, ancora = 'middle', op = 1, negrito = fonte === TITULO} = o;
    const z = Math.min(tamanho, max / Math.max(0.1, largura(v, fonte)));
    const s = fonte === MONO ? esc(v).replaceAll(' ', '\u00a0') : esc(v);
    this.bruto(`<text x="${x}" y="${y}" font-family="${fonte}" font-weight="${negrito ? 700 : 400}" font-size="${z}" opacity="${limita(op)}" fill="${cor}" text-anchor="${ancora}">${s}</text>`);
  };

  // --- peças do padrão ---
  /** Título que sobe letra por letra. A palavra-chave: 120 a 236; o resto: 70 a 126. */
  titulo = (v: string, y: number, tamanho: number, q: Quando = 0, cor = B, x = CENTRO, max = 762) => {
    const z = Math.min(tamanho, max / largura(v, TITULO)), a = this.em(q);
    let left = x - (largura(v, TITULO) * z) / 2;
    const letras = [...v];
    letras.forEach((ch, j) => {
      const k = this.vai(a + (j * 0.31) / letras.length, 0.29), w = largura(ch, TITULO) * z;
      if (ch !== ' ') this.texto(ch, y + (1 - k) * z * 0.24, z, {cor, x: left + w / 2, max: 800, op: k});
      left += w;
    });
  };
  rotulo = (v: string, y: number, q: Quando = 0, cor = S) => {
    const k = this.vai(q);
    this.texto(v, y + 12 * (1 - k), 36, {cor, fonte: MONO, max: 752, op: k});
  };
  /** Mostra um grupo de `de` até `ate`; para trocar uma informação por outra no mesmo lugar. */
  mostra = (de: Quando, desenho: () => void, ate: Quando = 1e5) => {
    const k = this.vai(de, 0.35) * (1 - this.vai(this.em(ate) - 0.24, 0.24));
    if (!k) return;
    this.grupo(`translate(0 ${24 * (1 - k)})`, k);
    desenho();
    this.fecha();
  };
  /** Palavra grande acima de uma janela de site ou terminal. */
  topo = (v: string, de: Quando = 0, ate: Quando = 1e5, tamanho = 140, cor = B) =>
    this.mostra(de, () => this.titulo(v, 368, tamanho, de, cor, CENTRO, 850), ate);
  luz = (y: number) => this.oval(505 + 60 * Math.sin(this.t), y, 546, 465, 'url(#spot)', 0.35 + 0.04 * Math.cos(this.t * 2));
  certo = (x: number, y: number, q: Quando = 0, tamanho = 1) => {
    const k = this.vai(q, 0.3);
    if (!k) return;
    this.grupo(`translate(${x} ${y}) scale(${(0.8 + 0.2 * k) * tamanho})`, k);
    this.oval(0, 0, 51, 51, G);
    this.bruto(`<path d="M-23 0l15 16 32 -35" fill="none" stroke="${F1}" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>`);
    this.fecha();
  };
  /** Silhueta neutra. Pessoa real nunca ganha rosto. */
  pessoa = (x: number, y: number, tamanho = 1, op = 1) => {
    this.grupo(`translate(${x} ${y}) scale(${tamanho})`, op);
    this.oval(0, -42, 44, 47, 'url(#rim)');
    this.bruto(`<path d="M-86 83Q-85 -2 0 16Q85 -2 86 83Z" fill="url(#rim)" stroke="${S}" stroke-width="2"/>`);
    this.fecha();
  };
  /** Lista numerada: cada linha chega na sua hora (até 3). */
  lista = (linhas: {texto: string; em: Quando}[], y = 562) =>
    linhas.forEach(({texto, em}, j) =>
      this.mostra(em, () => {
        this.caixa(149, y + 202 * j, 714, 162, 29, 'url(#glass)', B);
        this.texto('0' + (j + 1), y + 108 + j * 202, 57, {cor: B, x: 240, fonte: MONO});
        this.texto(texto, y + 117 + j * 202, 90, {x: 353, max: 458, ancora: 'start'});
      }),
    );

  /** A moeda com a curva. `chave`, `cadeado` e `hexagono` (0→1) transformam o contorno; `desenho` traça a curva. */
  moeda = ({y, tamanho, x = CENTRO, desenho = 1, chave = 0, cadeado = 0, hexagono = 0, risco = 0}: Moeda) => {
    const t = this.t, k = tamanho * (1 + 0.024 * Math.sin(t * 1.45));
    this.grupo(`translate(${x} ${y + 9 * Math.sin(t * 1.9)}) scale(${k * (0.98 + 0.02 * Math.cos(2 * t))} ${k}) rotate(${3 * Math.sin(t * 1.2)})`);
    this.oval(0, 0, 184, 169);
    this.oval(0, 127, 115, 11, 'url(#spot)', 0.65);
    if (chave > 0.001) {
      this.grupo('', chave);
      this.caixa(80, -14, 260 * chave, 30, 8, 'url(#rim)', S, 2);
      for (let j = 0; j < 3; j++) this.caixa(80 + (226 - j * 38) * chave, 5, 21, 32 + (j % 2) * 16, 5, B, S, 2);
      this.fecha();
    }
    if (cadeado > 0.001) {
      this.grupo('', cadeado);
      this.bruto('<path d="M-65 -32V-109a65 65 0 0 1 130 0v77" stroke="url(#rim)" fill="none" stroke-width="25"/>');
      this.fecha();
    }
    const contorno = Array.from({length: 96}, (_, i) => {
      const a = (i * Math.PI) / 48, b = (((i % 16) - 8) * Math.PI) / 48;
      const r = 110 * (1 - hexagono + (hexagono * Math.cos(Math.PI / 6)) / Math.cos(b));
      const f = r * (1 - cadeado) + (cadeado * 99) / Math.pow(Math.cos(a) ** 8 + Math.sin(a) ** 8, 1 / 8);
      return `${f * Math.sin(a)},${-f * Math.cos(a) * (1 - cadeado * 0.24)}`;
    }).join(' ');
    const p = `<polygon points="${contorno}"`;
    this.bruto(`${p} transform="translate(0 6)" fill="${V}" stroke="${B}"/>${p} fill="url(#glass)" stroke="url(#rim)" stroke-width="5"/>${p} transform="scale(.925)" fill="none" stroke="${B}"/>`);
    if (risco > 0) this.bruto(`${p} opacity="${limita(risco)}" fill="none" stroke="${R}" stroke-width="4"/>`);
    this.grupo(`rotate(${t * 11})`, (1 - hexagono) * (1 - cadeado));
    for (let j = 0; j < 60; j++) this.bruto(`<path transform="rotate(${j * 6})" d="M0 -96v${j % 5 ? 4 : 10}" stroke="${S}" opacity=".75" stroke-width="1.5"/>`);
    this.fecha();
    if (hexagono) this.bruto(`${p} transform="rotate(${30 * hexagono}) scale(.83)" opacity="${0.3 * hexagono}" fill="none" stroke="${B}" stroke-width="2"/>`);
    this.curva(tamanho, desenho, 1 - 0.1 * hexagono - 0.06 * cadeado);
    this.fecha();
  };
  // A curva; nas moedas grandes, também a soma de pontos P + Q = R, com as contas reais.
  private curva = (tamanho: number, desenho: number, escala: number) => {
    const t = this.t, grande = limita((tamanho - 1.1) / 0.4), o = grande * limita((desenho - 0.75) / 0.25);
    this.grupo(`scale(${escala})`);
    if (grande) {
      this.bruto(`<path d="M-76 0H76M${CX(0)} -74V74" stroke="${S}" stroke-width="1" opacity="${0.2 * grande * desenho}"/>`);
      const a = ponto(-1.6, 1), c = ponto(1.6746, 1), r = ponto(1.6746, -1);
      const ex = (c[0] - a[0]) * 0.12, ey = (c[1] - a[1]) * 0.12;
      this.bruto(`<path d="M${a[0] - ex} ${a[1] - ey}L${c[0] + ex} ${c[1] + ey}M${c[0]} ${c[1]}V${r[1]}" fill="none" stroke="${S}" stroke-width="1.6" stroke-dasharray="4 4" opacity="${0.6 * o}"/>`);
    }
    for (const [w, a] of [[20, 0.1], [13, 0.18], [8.5, 0.45], [4.6, 1]])
      this.bruto(`<path d="${CURVA}" pathLength="1" stroke-linecap="round" stroke-linejoin="round" fill="none" stroke="${w === 4.6 ? 'url(#traco)' : B}" stroke-width="${w}" opacity="${a * limita(desenho * 8)}" stroke-dasharray="${desenho} 2"/>`);
    if (grande) {
      for (const [x, lado, final] of [[-1.6, 1, 0], [0.2, 1, 0], [1.6746, 1, 0], [1.6746, -1, 1]]) {
        const [px, py] = ponto(x, lado), z = 1 + 0.14 * Math.sin(t * 3 + x);
        this.oval(px, py, 13 * z, 13 * z, 'url(#spot)', 0.8 * o);
        this.oval(px, py, final ? 5.6 : 4.2, final ? 5.6 : 4.2, W, o);
        if (final) this.bruto(`<circle cx="${px}" cy="${py}" r="${9 * z}" fill="none" stroke="${W}" stroke-width="1.6" opacity="${0.8 * o}"/>`);
      }
      const k = (t * 0.22) % 1, p = PONTOS[Math.floor(k * (PONTOS.length - 1))]; // luz que percorre a curva
      this.oval(p[0], p[1], 15, 15, 'url(#spark)', 0.9 * o * Math.sin(k * Math.PI));
    }
    this.fecha();
  };

  // --- janelas de evidência ---
  private bolinhas = (y: number) => [R, S, G].forEach((c, j) => this.oval(122 + j * 34, y, 10, 10, c, 0.75));
  private rodape = (fonte: string) => {
    this.bruto(`<path d="M80 1206H932" stroke="${B}" stroke-opacity=".35" stroke-width="2"/>`);
    this.texto(`${episodio.idioma === 'pt' ? 'FONTE' : 'SOURCE'} · ${fonte}`, 1252, 27, {cor: L, x: 118, fonte: MONO, max: 776, ancora: 'start'});
  };

  /** Página de navegador: o endereço se digita, a página rola até o trecho, a lupa passa e o grifo acende na fala. */
  site = ({endereco, titulo, data, fonte, trechos}: Site) => {
    const {t, dt} = this;
    this.oval(CENTRO, 850, 560, 540, 'url(#spot)', 0.3 + 0.05 * Math.sin(t * 1.6));
    this.caixa(78, 412, 856, 864, 34, P, B, 3);
    this.bruto('<g clip-path="url(#janela)">');
    this.caixa(78, 412, 856, 100, 0, '#060918');
    this.bolinhas(462);
    this.caixa(232, 434, 664, 56, 28, V, B, 1);
    this.bruto(`<path d="M259 459v-6a7 7 0 0 1 14 0v6" fill="none" stroke="${S}" stroke-width="3"/>`);
    this.caixa(255, 459, 22, 16, 3, S);
    const cabe = 36, url = endereco.length > cabe ? endereco.slice(0, cabe - 1) + '…' : endereco;
    const dig = Math.ceil(url.length * limita((dt + 0.25) / 0.75));
    if (dig) this.texto(url.slice(0, dig), 472, 27, {x: 292, fonte: MONO, max: 590, ancora: 'start'});
    if (dig < url.length) this.caixa(294 + dig * 16.2, 446, 3, 32, 1, W);
    const carga = limita((dt + 0.2) / 0.9);
    if (carga < 1) this.caixa(78, 507, 856 * carga, 5, 0, B);
    this.fecha();

    // a página inteira, em coordenadas próprias
    const linhasTitulo = quebra(titulo, 50, 756, 1.07);
    let y = 70 + linhasTitulo.length * 63 + 58;
    const barras: number[] = [];
    const pilha = (n: number) => {
      for (let j = 0; j < n; j++, y += 42) barras.push(y);
    };
    pilha(7);
    y += 34;
    const blocos = trechos.map((q) => {
      if (!q.grifos.length) throw new Error(`O trecho "${q.texto.slice(0, 40)}…" precisa de pelo menos um grifo`);
      const z = q.tamanho ?? 54, linhas = quebra(q.texto, z, 748), topo = y, alt = linhas.length * 1.38 * z;
      const grifos = q.grifos.map((g) => {
        const de = linhas.join(' ').indexOf(g.trecho);
        if (de < 0) throw new Error(`O grifo "${g.trecho}" não está no texto da fonte`);
        return {de, ate: de + g.trecho.length, em: this.em(g.em)};
      });
      const primeiro = Math.min(...grifos.map((g) => g.em));
      y += alt + 30;
      pilha(6);
      y += 34;
      return {z, linhas, topo, alt, grifos, primeiro, rola: q.rola === undefined ? primeiro - 1.4 : this.em(q.rola)};
    });
    let rolagem = 0;
    for (const b of blocos) rolagem += (Math.max(0, b.topo - (694 - b.alt) / 2) - rolagem) * suaviza((dt - b.rola) / 0.85);

    this.bruto('<g clip-path="url(#pagina)">');
    this.grupo(`translate(0 ${512 - rolagem})`);
    linhasTitulo.forEach((v, j) => this.texto(v, 70 + j * 63, 50, {x: 118, fonte: CORPO, max: 800, ancora: 'start', negrito: true}));
    this.texto(data, 76 + linhasTitulo.length * 63, 31, {cor: L, x: 118, fonte: CORPO, max: 756, ancora: 'start'});
    barras.forEach((b, j) => this.caixa(118, b, 756 * [1, 0.94, 0.97, 0.88, 1, 0.91, 0.6][j % 7], 16, 8, L, 'none', 0, 0.14));
    for (const b of blocos) {
      const atual = b.grifos.filter((g) => g.em <= dt).sort((x, z) => z.em - x.em)[0];
      let pos = 0;
      b.linhas.forEach((v, j) => {
        const by = b.topo + b.z + j * 1.38 * b.z;
        for (const g of b.grifos) {
          const de = Math.max(g.de, pos), ate = Math.min(g.ate, pos + v.length);
          if (ate <= de) continue;
          // corre de linha em linha, no ritmo da leitura
          const k = suaviza((dt - g.em - (de - g.de) * 0.022) / (0.1 + (ate - de) * 0.022));
          if (!k) continue;
          const x0 = 118 + largura(v.slice(0, de - pos), CORPO) * b.z, w = largura(v.slice(de - pos, ate - pos), CORPO) * b.z;
          this.caixa(x0 - 10, by - b.z * 0.98, (w + 20) * k, b.z * 1.28, 9, B, 'none', 0, g === atual ? 0.95 : 0.42);
        }
        this.texto(v, by, b.z, {x: 118, fonte: CORPO, max: 775, ancora: 'start'});
        pos += v.length + 1;
      });
    }
    this.fecha();
    const lp = blocos.length ? (dt - blocos[0].primeiro + 0.75) / 0.95 : 0;
    if (lp > 0 && lp < 1) {
      const lx = 190 + 560 * suaviza(lp), ly = 860 + 70 * Math.sin(lp * 5);
      this.grupo('', Math.sin(lp * Math.PI));
      this.bruto(`<circle cx="${lx}" cy="${ly}" r="74" fill="${B}" fill-opacity=".16" stroke="${W}" stroke-width="7"/><path d="M${lx + 54} ${ly + 54}l62 62" stroke="${W}" stroke-width="17" stroke-linecap="round"/>`);
      this.fecha();
    }
    const barra = (694 * 694) / Math.max(y, 700);
    this.caixa(915, 520 + (678 - barra) * limita(rolagem / Math.max(1, y - 694)), 8, barra, 4, S, 'none', 0, 0.45);
    this.fecha();
    this.rodape(fonte);
  };

  /** Segundos desde a chegada do item em que o terminal termina de escrever. */
  fimTerminal = (o: Terminal) => 0.65 + o.comando.join('').length / 62 + o.linhas.length * 0.5;
  /** Terminal: liga como tela antiga, digita o comando e cada linha surge com falha digital. */
  terminal = (o: Terminal) => {
    const {dt, frame} = this, {comando, linhas} = o;
    const linha = (v: string, y: number, z: number, cor: string, x = 118, op = 1) => this.texto(v, y, z, {cor, x, fonte: MONO, max: 896 - x, ancora: 'start', op});
    this.oval(CENTRO, 850, 560, 540, 'url(#spot)', 0.3);
    this.caixa(78, 412, 856, 864, 24, '#02030A', B, 3);
    this.bruto('<g clip-path="url(#janela)">');
    this.caixa(78, 412, 856, 84, 0, '#060918');
    this.bolinhas(454);
    this.texto(`${marca.terminal}: ${o.caminho}`, 464, 28, {cor: S, fonte: MONO, max: 560});
    let n = Math.max(0, (dt - 0.3) * 62);
    if (dt > 0.3) linha('$', 572, 36, B);
    comando.forEach((v, j) => {
      const p = v.slice(0, Math.max(0, Math.floor(n)));
      n -= v.length;
      if (p) linha(p, 572 + j * 56, 36, W, 162);
    });
    const y = 616 + comando.length * 56, t0 = 0.45 + comando.join('').length / 62;
    // mesma letra em todas as linhas, na medida da mais longa
    const z = Math.min(45, 776 / (0.6 * Math.max(...linhas.map((l) => (l.rotulo ?? '').length + l.texto.length))));
    linhas.forEach(({rotulo = '', texto, cor = W}, j) => {
      const d = dt - t0 - j * 0.5;
      if (d <= 0) return;
      const k = d < 0.24 ? 1 - d / 0.24 : 0, x = 118 + 20 * k * Math.sin(frame * 9.7 + j), yy = y + j * 78;
      const p = (rotulo + texto).slice(0, Math.ceil(d * 55));
      if (k) {
        linha(p, yy, z, R, x - 7 * k, 0.7);
        linha(p, yy, z, '#4DD2FF', x + 7 * k, 0.7);
      }
      if (rotulo) linha(p.slice(0, rotulo.length), yy, z, L, x);
      if (p.length > rotulo.length) this.texto(p.slice(rotulo.length), yy, z, {cor, x: x + rotulo.length * z * 0.6, fonte: MONO, max: 900, ancora: 'start'});
    });
    if (dt > this.fimTerminal(o)) {
      linha('$', y + linhas.length * 78 + 26, 45, B);
      if (Math.floor(frame / 15) % 2) this.caixa(160, y + linhas.length * 78 - 12, 24, 46, 0, B);
    }
    this.caixa(78, 412, 856, 864, 0, 'url(#varre)');
    const l = limita((dt + 0.12) / 0.42);
    if (l > 0 && l < 1) {
      for (const yy of [412, 844 + 432 * l]) this.caixa(78, yy, 856, 432 * (1 - l), 0, '#02030A');
      for (const yy of [841 - 432 * l, 841 + 432 * l]) this.caixa(78, yy, 856, 6, 0, W);
    }
    this.fecha();
    this.rodape(o.fonte);
  };
}

function quebra(v: string, z: number, max: number, peso = 1) {
  const out: string[] = [];
  let c = '';
  for (const w of v.split(' ')) {
    const n = c ? c + ' ' + w : w;
    if (c && largura(n, CORPO) * peso * z > max) {
      out.push(c);
      c = w;
    } else c = n;
  }
  return [...out, c];
}

let cache: {itens: Item[]; chegadas: number[]} | null = null;
/** Segundo do vídeo em que cada tela chega. */
export function chegadas(itens: Item[]) {
  if (cache?.itens !== itens) {
    let antes = 0;
    cache = {itens, chegadas: itens.map((it) => (antes = it.frase ? quando(it.frase, antes) : 0))};
  }
  return cache.chegadas;
}

/** O quadro inteiro, como SVG. */
export function desenhar(frame: number, itens: Item[]) {
  const tempos = chegadas(itens), g = new Kit(frame, 0, duracaoTotal), {t} = g;
  const u = (s: number, d: number) => suaviza((t - s) / d);
  // a rolagem termina quando a frase começa: a janela não passa por trás da legenda nova
  const rola = tempos.slice(1).reduce((a, v) => a + suaviza((t - v + 0.86) / 0.92), 0);
  const saida = fimDaVoz + 0.36;
  g.bruto(`<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">${defs}<rect width="1080" height="1920" fill="url(#sea)"/>`);
  g.grupo(`translate(0 ${-46 * Math.sin(Math.PI * (rola % 1))})`); // a água sente a rolagem
  for (let j = 0; j < 9; j++) {
    const y = 20 + j * 26, h = 36 * Math.sin(t * 0.8 + j * 0.9), p = Math.sin(t * 0.56 + 2 * j) * 140;
    g.bruto(`<path d="M0 ${y + h} Q${290 + p} ${y + 2 * h + 74} 550 ${y - h} T1080 ${y + h} V0 H0Z" fill="url(#wave)" opacity="${0.17 + j * 0.019}"/>`);
  }
  g.fecha();
  g.oval(490 + 160 * Math.sin(t * 0.54), 105, 810, 280, 'url(#spot)', 0.19);

  g.grupo('', 1 - u(saida, 0.6));
  itens.forEach((it, n) => {
    const fora = (n - rola) * PASSO;
    if (Math.abs(fora) > PASSO - 3) return;
    const k = new Kit(frame, tempos[n], tempos[n + 1] ?? saida);
    k.grupo(`translate(0 ${fora.toFixed(2)})`);
    if (it.janela) k.bruto('<g>');
    else {
      k.caixa(78, 220, 856, 1056, 60, 'url(#glass)', 'url(#rim)');
      k.bruto('<g clip-path="url(#inside)">');
      k.oval(230 + 590 * (0.5 + 0.5 * Math.sin(t * 0.75)), 219, 380, 180, 'url(#spot)', 0.22);
    }
    const zoom = it.janela ? 1 : 0.987 + 0.027 * suaviza(k.dt / (k.fim - k.inicio));
    k.grupo(`translate(506 748) scale(${zoom}) translate(-506 -748)`);
    it.cena(k);
    k.fecha(); k.fecha(); k.fecha();
    g.bruto(k.svg);
  });
  g.fecha();
  g.caixa(0, 1290, 1080, 630, 0, 'url(#fundo)'); // a próxima tela surge do escuro, sem brigar com a legenda

  // cometa: voa até a tela que chega
  for (const a of tempos.slice(1)) {
    const z = (t - a + 0.27) / 0.74;
    if (z <= 0 || z >= 1) continue;
    const p = suaviza(z / 0.65), x = 698 - 192 * p - 126 * Math.sin(p * Math.PI), y = 961 - 414 * p;
    g.grupo(`translate(${x} ${y}) rotate(${(Math.atan2(-414, -192 - 126 * Math.PI * Math.cos(p * Math.PI)) * 180) / Math.PI})`, Math.sin(z * Math.PI));
    g.oval(-38, 0, 91, 18, 'url(#spark)', 1 - p ** 4);
    g.oval(0, 0, 68 + 64 * p, 68 + 64 * p, 'url(#spark)');
    if (z > 0.6) g.bruto(`<circle r="${(z - 0.6) * 332}" fill="none" stroke="${W}" opacity="${(1 - z) * 0.95}" stroke-width="3"/>`);
    g.fecha();
  }
  legenda(g);

  const total = duracaoTotal;
  const aparece = u(saida + 0.53, 0.6) * (1 - u(total - 0.91, 0.88));
  if (aparece) {
    g.grupo('', aparece);
    g.texto(marca.nome, 885, 105, {max: 835});
    marca.slogan.forEach((v, j) => g.texto(v, 996 + 53 * j, 36, {cor: S, fonte: MONO}));
    g.fecha();
  }
  if (t > total - 0.91) g.bruto(`<rect width="1080" height="1920" fill="#000" opacity="${u(total - 0.91, 0.88)}"/>`);
  return g.svg + '</svg>';
}

function legenda(g: Kit) {
  const {t} = g, sub = episodio.legendas.find((l) => t >= l.inicio && t < l.fim);
  const cena = episodio.cenas.find((c) => t >= c.inicio && t < c.fim);
  if (!sub || (cena && episodio.semLegenda?.includes(cena.id))) return;
  const ditas = episodio.palavras.filter((v) => v.i >= sub.inicio - 0.01 && v.i < sub.fim - 0.001);
  const fortes = new Set(episodio.destaques.map(normalizar));
  const linhas = sub.texto.toUpperCase().split('\n');
  const z = Math.min(58, ...linhas.map((l) => 829 / largura(l, TITULO)));
  let j = 0;
  linhas.forEach((l, i) => {
    let x = CENTRO - (largura(l, TITULO) * z) / 2;
    for (const w of l.split(' ')) {
      const p = ditas[j++], dita = p && t >= p.i;
      g.texto(w, (linhas.length === 1 ? 1440 : 1406) + i * 68, z, {cor: dita ? (fortes.has(normalizar(w)) ? B : W) : L, x, max: 850, ancora: 'start', op: dita ? 1 : 0.7});
      x += largura(w + ' ', TITULO) * z;
    }
  });
}
