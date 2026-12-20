---
name: video-neovanguard
description: Produz minidocumentários verticais (9:16) em Remotion no estilo Neovanguard, a partir de uma narração pronta (áudio) e de um roteiro. Feed que rola como TikTok, planos 3D de cinema (moeda, rede, servidores, prédios, cofre, globo), recorte de jornal, fontes reais em janelas de site e de terminal, títulos enormes, fundo de água escura e legenda sincronizada palavra por palavra. Use sempre que o pedido for montar, animar, sincronizar, renderizar, corrigir ou revisar um vídeo, Reel, TikTok ou episódio nesse estilo, mesmo que a pessoa só mande o áudio da narração ou diga "faz o vídeo", "anima essa cena" ou "renderiza".
---

# Vídeo Neovanguard

Cada episódio é um minidocumentário investigativo, não propaganda. Quem assiste precisa sair entendendo mais e
confiando em quem explicou. Toda decisão abaixo serve a isso.

Serve igual para o Claude Code e para o Codex: só linha de comando e arquivos. `scripts/`, `references/` e `assets/`
são relativos à pasta desta skill; use o caminho completo ao rodar de dentro do projeto do episódio. No Codex, instalar
dependências e abrir fontes pede rede, e os quadros e o render abrem um navegador sem janela: se o isolamento
bloquear, peça a permissão em vez de trocar o jeito de renderizar.

## Quem decide

As escolhas criativas são da pessoa que pediu o vídeo.

- **O que o roteiro diz, faça.** O que ele não diz (metáfora de uma cena, corte, cor nova) **pergunte antes de
  programar**, com 2 a 4 opções concretas, pela ferramenta de perguntas ou em texto numerado. Um quadro parado ajuda a escolher.
- Não mude o padrão dentro de um episódio. Outra marca (nome, slogan, cores): só `src/marca.ts`.
- Combinado o passo, emende o próximo sem pedir licença de novo.

## O que entra

1. **Narração**: o áudio (mp3 ou wav) e o texto exato que foi narrado. Sem o texto, pergunte: o alinhamento precisa dele.
2. **Roteiro**: o que mostrar em cada parte, as fontes (URLs) e as restrições ("não apresentar como ataque comprovado").
   Se vier só a narração, proponha a lista de telas e espere a aprovação.

## Fluxo

1. **Projeto**: `scripts/novo-projeto.sh <nome-curto>` cria a pasta (em `$VIDEOS_DIR`, ou
   `~/projetos/videos-neovanguard`) e instala as dependências. Ponha o áudio em `public/` e o texto em `roteiro/narracao.txt`.
   Primeira vez com outra marca: preencha `src/marca.ts` com a pessoa.
2. **Tempo das palavras**: `scripts/alinhar_local.py public/<audio> roteiro/narracao.txt roteiro/palavras.json` (whisper.cpp,
   no próprio PC; em português use `--idioma pt --modelo <ggml-small.bin>`). Abaixo de ~90% de palavras casadas, o texto
   provavelmente difere do áudio: pergunte qual vale. Com chave da ElevenLabs, `scripts/alinhar.py` faz o mesmo pela API
   deles (envia o áudio); a chave fica em `~/.config/elevenlabs/key`, nunca no chat.
3. **Acertar pelo som** (sempre): `scripts/refinar_tempos.py public/<audio> roteiro/palavras.json`. Sem isso a legenda fica
   até 0,5 s fora.
4. **Roteiro em dados**: escreva `roteiro/roteiro.json` (formato no topo de `scripts/montar.py`): uma cena por bloco, `ref` =
   as primeiras palavras dela, `destaques` da legenda e `semLegenda` para a cena final, cujo texto já está na tela. Rode
   `scripts/montar.py <projeto> roteiro/palavras.json roteiro/roteiro.json`.
5. **Fontes**: abra cada uma e copie o texto original (`references/evidencias.md`). Fonte que não abre ou não diz o que
   a narração afirma: pare e avise antes de animar.
6. **Estética de cada tela**: leia `references/cinema.md` e decida com a pessoa, tela por tela: plano 3D, jornal, site,
   terminal ou água. Mostre a lista com o plano e o motivo, e um quadro da `--prova` quando houver dúvida.
7. **Cenas**: leia `references/estilo.md` e `src/cenas/Exemplo.ts`. Crie `src/cenas/Itens.ts` com a lista `itens`, aponte
   `src/cenas/index.ts` para ele e apague o Exemplo. Os planos 3D vão em `public/dados/planos.json` (troque o do exemplo). Confira os tipos com `npx tsc --noEmit -p .`.
8. **Planos 3D**: `python3 scripts/cinema.py <projeto> --prova`, olhe a folha e ajuste; depois sem `--prova` para gerar todos os
   quadros. Rode de novo sempre que mudar narração, itens ou planos: só refaz o que mudou.
9. **Conferir** (obrigatório antes do render): `python3 scripts/conferir.py <projeto> --quadros` gera
   `entrega/conferencia/folha-NN.jpg` (4 telas por folha: entrada, meio e saída). Abra **todas** e procure texto cortado,
   sobreposição, grifo errado, destaque que não bate com a fala e tela vazia. Corrija até dar 0 erros. Tela com menos
   de 3 s: junte com a vizinha; se ficar, diga qual e por quê.
10. **Render**: veja se não há outro rodando (`pgrep -af "remotion render"`) e rode
   `nice -n 15 npx remotion render Episodio entrega/<nome>.mp4 --codec=h264 --audio-codec=aac`.
11. **Revisão final**: `python3 scripts/conferir.py <projeto> --video entrega/<nome>.mp4`, e olhe quadros de 2 ou 3 rolagens
   e do encerramento no MP4 pronto. Entregue o MP4, `legendas.srt` e `fontes.md` (fonte, URL, data e trecho usado).

## Regras que não mudam

- **A voz manda no tempo.** Nunca corte, acelere nem ponha silêncio na narração. Falta tempo numa tela: junte ou simplifique.
- **Feed, sites, terminal e jornal são a identidade.** Melhorar o visual nunca é motivo para tirar a rolagem ou as janelas.
- **Evidência real.** Texto copiado da fonte, com a fonte no rodapé. Sem logotipo de terceiros, sem imitar o layout de
  um site de verdade, sem rosto de pessoa real, sem saída de terminal inventada.
- **Conceito não é fato.** Possibilidade teórica nunca aparece como algo que aconteceu.
- **Modelo 3D que explica.** Ele ajuda a entender a frase ou não entra. Encenação leva `k.etiqueta('ILLUSTRATION')`.
- **Sem clichê.** Nada de hacker de capuz, chuva de código, moeda girando sem motivo ou foguete. O B é sempre dourado.
- **Uma ideia por vez, sempre viva.** Cada tela traz uma coisa, e algo nela se move puxado pela fala.

## Referências

- `references/estilo.md`: identidade, medidas do quadro, peças do kit e ritmo. Leia antes da primeira cena.
- `references/cinema.md`: planos 3D, câmera, catálogo e qual estética usar. Leia antes de propor as telas.
- `references/evidencias.md`: site, terminal ou jornal, como copiar o texto e sincronizar o grifo.
