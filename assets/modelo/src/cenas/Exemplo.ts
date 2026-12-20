// Exemplo curto que usa todas as peças do padrão. Serve de referência para escrever um episódio.
// Cada cena recebe o kit `k` (src/nv/motor.ts) e prende tudo às palavras da narração.
// Os planos 3D de cada tela estão em public/dados/planos.json, pelo mesmo id.
import {cores} from '../marca';
import type {Item, Kit, Terminal} from '../nv/motor';

// --- planos 3D em tela cheia ---
const abertura = (k: Kit) => k.chamada('IS BITCOIN', 'DEAD?', {cor: cores.texto, tamanho: 220});

const empresa = (k: Kit) => {
  k.etiqueta('FEB 28, 2014');
  k.chamada('THE EXCHANGE', 'COLLAPSED', {em: 'collapsed'});
};
const sumiu = (k: Kit) => k.chamada('THE COINS WERE', 'GONE', {em: 'gone', cor: cores.texto, tamanho: 220});

const rede = (k: Kit) => {
  k.etiqueta('ILLUSTRATION');
  k.chamada('THE NETWORK', 'KEPT RUNNING', {em: 'kept running'});
};

const chave = (k: Kit) => {
  k.chamada('ONE CURVE', 'SECRET KEY', {em: 'secret key', ate: 'protects'});
  k.chamada('YOUR COINS', 'PROTECTED', {em: 'protects', cor: cores.texto});
};

// --- jornal, site e terminal (janela: true), sobre um plano 3D desfocado ---
const manchete = (k: Kit) =>
  k.jornal({
    veiculo: 'WIRED',
    data: 'NOV 23, 2011',
    titulo: 'The Rise and Fall of Bitcoin',
    grifo: {trecho: 'Fall', em: 'its fall'},
    autor: 'Benjamin Wallace',
    fonte: 'wired.com · 2011',
  });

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

// --- ideia sem modelo 3D: painel de vidro sobre a água ---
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
  {id: 'manchete', frase: 'In 2011', altura: 1056, janela: true, cena: manchete},
  {id: 'empresa', frase: 'In 2014', altura: 1056, cena: empresa},
  {id: 'sumiu', frase: 'and most of its', altura: 1056, cena: sumiu},
  {id: 'rede', frase: 'But the network', altura: 1056, cena: rede},
  {id: 'chave', frase: 'One curve', altura: 1056, cena: chave},
  {id: 'whitepaper', frase: 'The original paper', altura: 1056, janela: true, cena: whitepaper},
  {id: 'bip340', frase: 'Later a public', altura: 1056, janela: true, cena: bip340},
  {id: 'passos', frase: 'Any new upgrade', altura: 1056, cena: passos},
  {id: 'fecho', frase: 'Cryptography can change', altura: 1056, cena: fecho},
];
