# Evidências na tela

A credibilidade da série depende disto: o que aparece como documento é o documento.

## Site, terminal ou jornal

| Tipo | Quando | Componente |
|---|---|---|
| **Site** | comunicado, artigo, post de fórum, página de documentação, notícia | `k.site` |
| **Terminal** | especificação (BIP, RFC), dado técnico (bloco, hash, parâmetro), trecho de código, cabeçalho de arquivo | `k.terminal` |
| **Jornal** | manchete, reportagem, comunicado oficial, documento de processo: quando o peso histórico da notícia importa | `k.jornal` |

PDF científico: site, com o título, autores e data da primeira página, e o trecho do
resumo no corpo.

## Copiar o texto

1. Abra a página da fonte (não um resumo de busca) e copie **palavra por palavra**:
   título, data como a página mostra, trecho. Mantenha o idioma original.
2. Encurte só com `…` no começo ou no fim do trecho, nunca no meio de uma frase de modo
   que mude o sentido.
3. Confirme que o trecho diz o que a narração afirma. Se diz menos (ex.: "separately",
   "draft" em vez de "present"), avise a pessoa antes de animar.
4. Terminal: o comando é ilustrativo (`head bip-0340.mediawiki`), mas as linhas exibidas
   são as do arquivo real. Nunca mostre saída inventada (hash, número de bloco, valor).
5. Registre em `entrega/fontes.md`: nome, URL, data, trecho usado, cena.

## Jornal

- Veículo, data, manchete e autor **como foram publicados**. Nunca escreva manchete: se a notícia não existe, não há jornal.
- `veiculo` em letra comum, sem logotipo nem imitação da capa. Matéria que só saiu na web também pode virar recorte; o rodapé diz a origem.
- `grifo` sublinha uma ou duas palavras da manchete, na hora da fala. `recorte` traz uma frase copiada da matéria, com marca-texto.
- As linhas cinza são só textura. Não ponha texto inventado no lugar.
- Jornal ou site? Jornal para "noticiaram", "declararam", passado; site para "está publicado", "veja aqui". Não use os dois para a mesma fonte.

## Moldura

- A janela é neutra (bolinhas, barra de endereço, o nome de `marca.terminal`). Sem logotipo,
  cores ou layout do site original.
- Endereço na barra: o real, encurtado com `…` se não couber.
- Rodapé sempre: `SOURCE · <autor/organização> · <data>` (`FONTE` em português). O componente põe o rótulo e encolhe a letra
  para caber; passe só `<autor/organização> · <data>`, curto.
- Acima da janela vai uma palavra grande (`k.topo`): data, autor ou a ideia. Ela é nossa, por isso fica **fora** da moldura.
- Uma síntese nossa (ex.: "No practical break publicly demonstrated") **não** vai numa janela de evidência: vai numa
  tela de título, porque não é citação.

## Sincronia

- A tela chega na `frase` do item, quando a narração começa a falar da fonte.
- Cada grifo tem o `trecho` (copiado igual do `texto`; se não bater, o vídeo não monta) e o `em`, as palavras da
  narração em que ele acende. A página rola sozinha até o trecho 1,4 s antes do primeiro grifo; mude com `rola`.
- Dois trechos da mesma página: dois itens em `trechos`. A página rola de um para o outro.
- Terminal: `k.fimTerminal(dados)` diz quando ele termina de escrever. Tem que ser antes de a fala mudar de assunto.
