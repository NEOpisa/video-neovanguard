# Estilo da série

Um minidocumentário com cara de feed: cada informação é uma tela, e a tela rola como num TikTok. O que é fonte aparece
como site, terminal ou jornal. O que se pode mostrar vira plano 3D em tela cheia. O resto é ilustração vetorial grande,
sobre água escura.

Tudo é desenhado por `src/nv/motor.ts`. O episódio só escreve `src/cenas/`, e a marca fica em `src/marca.ts`.

## Identidade (nunca tirar)

1. **Rolagem de feed**: a tela atual sobe inteira e a próxima vem de baixo, uma informação por vez. O motor faz sozinho.
2. **Sites, terminal e jornal**: fonte da web aparece em `k.site`; arquivo técnico, em `k.terminal`; notícia, em `k.jornal`.
3. **Planos 3D em tela cheia**, azuis, com o **B do Bitcoin sempre dourado** (`references/cinema.md`).
4. **Cenas grandes**: o painel ocupa a área útil e a palavra-chave é enorme.
5. **Água escura e vidro** nas telas sem plano 3D; **cometa** a cada troca de tela.
6. **Moeda com a curva elíptica** (secp256k1, calculada pela equação), que vira chave, cadeado e hexágono. É o objeto
   recorrente da série; um episódio de outro assunto pode ter outro objeto, escolhido pela pessoa.

Já foi reprovado: linha ou fio na tela, néon cruzando o quadro, bichos ou estrelas no fundo, rastro de bolinhas, itens
antigos atrás do novo, painel pequeno com muito fundo vazio, visual parado, pausas inseridas na voz.

## Quadro

1080×1920, 30 fps. Painel: x 78–934, y 220–1276, centro x 506. Legenda: y 1380–1500. Abaixo de 1500 e à direita de 940
fica a interface do Reels/TikTok: nada importante ali.

| Zona de uma tela de título | y |
|---|---|
| Linha pequena acima da palavra-chave | 346–387, tamanho 70–95 |
| Palavra-chave | 437–556, tamanho 120–236 |
| Objeto (moeda, pessoa, lista) | 560–1000 |
| Fecho da ideia | 1010–1195, tamanho 76–185 |

## Cores (`src/marca.ts`)

`destaque` é a palavra ou o objeto que importa agora, um por vez. `texto` é o resto. `perigo` só para risco ou ataque.
`ok` só para confirmação. Letras: Oswald (títulos e legenda), JetBrains Mono (rótulos, endereço, terminal) e Inter (página).

## Escrever uma cena

```ts
const chave = (k: Kit) => {
  k.mostra(0, () => k.titulo('ONE CURVE', 470, 150), 'secret key');
  k.mostra('secret key', () => k.titulo('SECRET KEY', 437, 146, 'secret key'));
  k.moeda({y: 878, tamanho: 2.7, chave: k.vai('secret key', 0.9)});
};
// na lista `itens`:
{id: 'chave', frase: 'One curve', altura: 1056, cena: chave},
```

Todo tempo (`em`, `de`, `ate`) aceita as **palavras da narração** ou segundos desde a chegada da tela. Prefira as
palavras: se o áudio mudar, tudo acompanha. Palavras que não existem na narração dão erro ao montar, de propósito.

| Peça | Para quê |
|---|---|
| `k.titulo(texto, y, tamanho, em, cor)` | título letra por letra; encolhe para caber |
| `k.rotulo(texto, y, em, cor)` | contexto pequeno em letra de máquina |
| `k.mostra(de, desenho, ate)` | trocar uma informação por outra no mesmo lugar |
| `k.moeda({y, tamanho, desenho, chave, cadeado, hexagono, risco})` | a moeda; os valores de 0 a 1 transformam |
| `k.site({endereco, titulo, data, fonte, trechos})` | página que rola até o trecho e grifa (item com `janela: true`) |
| `k.terminal({caminho, comando, linhas, fonte})` | terminal que digita (item com `janela: true`) |
| `k.chamada(cima, palavra, {em, ate, cor, alto, tamanho})` | título sobre plano 3D; `alto: true` aqui e no item põe no alto |
| `k.etiqueta(texto, em)` | data, lugar ou ILLUSTRATION no alto do plano 3D |
| `k.jornal({veiculo, data, titulo, grifo, autor, recorte, fonte})` | folha de jornal com traço na manchete; `recorte` cai por cima com um trecho (item com `janela: true`) |
| `k.topo(texto, de, ate)` | palavra grande acima de uma janela |
| `k.lista([{texto, em}])` | até 3 passos |
| `k.pessoa(x, y, tamanho)` | silhueta neutra; pessoa real nunca ganha rosto |
| `k.certo(x, y, em)` · `k.luz(y)` | confirmação · foco de luz atrás do que importa |
| `k.vai(em, dura)` | 0→1 suave, para animar qualquer valor |
| `k.grupo/fecha`, `k.caixa`, `k.oval`, `k.texto`, `k.bruto(svg)` | desenhar algo novo em SVG |

`src/cenas/Exemplo.ts` usa quase todas. Desenho novo que sirva a outros episódios: proponha levar para o motor.

## Ritmo

- Uma tela a cada 3–8 s e algo novo na tela a cada ~2 s, puxado por uma palavra: troca de título, grifo, confirmação.
- Tela com menos de 3 s: junte com a vizinha. Com mais de 10 s: troque o `topo` ou role para outro trecho no meio.
- Um conceito abstrato vira um objeto concreto. Proponha a metáfora quando o roteiro não trouxer; não invente sem aprovação.
- A primeira tela faz a pergunta do vídeo em até 2 s.
- Movimento suave, sem zoom brusco, tremor ou piscar.
- Alterne as estéticas: no máximo três telas seguidas do mesmo tipo (3D, janela, jornal, água).
