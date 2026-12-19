// Exemplo curto que usa todas as peças do padrão. Serve de referência para escrever um episódio.
// Cada cena recebe o kit `k` (src/nv/motor.ts) e prende tudo às palavras da narração.
import {cores} from '../marca';
import type {Item, Kit, Terminal} from '../nv/motor';

const abertura = (k: Kit) => {
  k.moeda({y: 950, tamanho: 2.1, desenho: k.vai(0, 1.2)});
  k.titulo('THE MATH', 346, 82, 0, cores.texto);
  k.titulo('BEHIND', 556, 236, 0.2);
  k.titulo('BITCOIN', 685, 126, 'math', cores.texto);
};

const chave = (k: Kit) => {
  const vira = k.vai('secret key', 0.9), tranca = k.vai('protects', 0.8), haste = vira - tranca;
  k.mostra(0, () => k.titulo('ONE CURVE', 470, 150), 'secret key');
  k.mostra('secret key', () => k.titulo('SECRET KEY', 437, 146, 'secret key'), 'protects');
  k.mostra('protects', () => k.titulo('PROTECTED', 437, 146, 'protects', cores.texto));
  k.moeda({y: 878, tamanho: 2.7 - 1.2 * vira + 0.1 * tranca, x: 506 - 168 * haste, chave: haste, cadeado: tranca});
  k.certo(662, 1008, 'your coins');
};

const whitepaper = (k: Kit) => {
  k.topo('PEER-TO-PEER');
  k.site({
    endereco: 'bitcoin.org/bitcoin.pdf',
    titulo: 'Bitcoin: A Peer-to-Peer Electronic Cash System',
    data: 'Satoshi Nakamoto',
    fonte: 'Bitcoin whitepaper · 2008',
    trechos: [
      {
        texto: '“A purely peer-to-peer version of electronic cash would allow online payments to be sent directly from one party to another without going through a financial institution.”',
        grifos: [
          {trecho: 'sent directly from one party to another', em: 'sent directly'},
          {trecho: 'without going through a financial institution.', em: 'without a bank'},
        ],
      },
    ],
  });
};

const BIP: Terminal = {
  caminho: '~/bips',
  comando: ['grep -E "^  (BIP|Title|Status):"', 'bip-0340.mediawiki'],
  linhas: [
    {rotulo: 'BIP: ', texto: '340'},
    {rotulo: 'Title: ', texto: 'Schnorr Signatures for secp256k1'},
    {rotulo: 'Status: ', texto: 'Deployed', cor: cores.ok},
  ],
  fonte: 'github.com/bitcoin/bips · BIP 340',
};
const bip340 = (k: Kit) => {
  k.topo('BIP 340');
  k.terminal(BIP);
  k.certo(840, 1080, k.fimTerminal(BIP));
};

const passos = (k: Kit) => {
  k.titulo('MIGRATION', 459, 140);
  k.lista([
    {texto: 'REVIEW', em: 'review'},
    {texto: 'ADOPTION', em: 'adoption'},
    {texto: 'TIME', em: 'time'},
  ]);
};

const fecho = (k: Kit) => {
  k.moeda({y: 570, tamanho: 2.5, hexagono: k.vai('change', 1)});
  k.mostra(0, () => {
    k.titulo('CRYPTOGRAPHY', 1010, 95, 0, cores.texto);
    k.titulo('CAN CHANGE.', 1172, 129, 'can change');
  }, 'The principle');
  k.mostra('The principle', () => {
    k.titulo('THE PRINCIPLE', 1010, 96, 'The principle', cores.texto);
    k.titulo('REMAINS.', 1195, 185, 'remains');
  });
};

export const itens: Item[] = [
  {id: 'abertura', frase: '', altura: 1056, cena: abertura},
  {id: 'chave', frase: 'One curve', altura: 1056, cena: chave},
  {id: 'whitepaper', frase: 'The original paper', altura: 1056, janela: true, cena: whitepaper},
  {id: 'bip340', frase: 'Later a public', altura: 1056, janela: true, cena: bip340},
  {id: 'passos', frase: 'Any new upgrade', altura: 1056, cena: passos},
  {id: 'fecho', frase: 'Cryptography can change', altura: 1056, cena: fecho},
];
