# Planos 3D

Modelos 3D em tela cheia, com luz, foco e câmera de cinema. Os modelos e a maior parte dos planos são de **João**
(github.com/joaoinky/3D-model-LIB); letreiro, prensa com texto próprio, cofre e cadeado foram feitos na skill.
`docs/catalogo-3d.jpg` mostra todos. Para ver um plano em três momentos:
`python3 scripts/cinema.py catalogo --so mt cofre --saida /tmp/ver.jpg`.

## Qual estética para cada tela

| A fala traz | Tela |
|---|---|
| Coisa ou acontecimento que se pode mostrar (moeda, rede, empresa, queda, mundo) | **plano 3D** com `k.chamada` |
| Notícia, comunicado, artigo impresso | **`k.jornal`** sobre plano desfocado |
| Página da web ou arquivo técnico | **`k.site`** ou **`k.terminal`** sobre plano desfocado |
| Ideia, lista, comparação, sem objeto que ajude | painel de vidro sobre a **água** (`k.titulo`, `k.lista`, `k.moeda`) |

O modelo precisa **explicar a frase**, não enfeitar. Teste: sem som, a pessoa adivinha o assunto? Prédio sem nome não diz
"corretora": ponha `letreiro`. "O dinheiro sumiu" é `cofre-vazio`, não outro prédio. Se nenhum plano explica, use a água
ou proponha um modelo novo em `scripts/cinema3d/geometria.py`. Não repita o mesmo plano no episódio; o mesmo modelo, só com outro ângulo.

## Pedir um plano

`public/dados/planos.json`, com o mesmo `id` do item:

```json
{
  "empresa": {"plano": "mt", "letreiro": "MT. GOX", "marcas": {"collapsed": 0.55}, "camera": "respira"},
  "rede": {"plano": "verify", "marcas": {"every node": 0.3}, "camera": {"movimento": "orbita", "sentido": -1}}
}
```

| Campo | Para quê |
|---|---|
| `plano` | nome no catálogo, abaixo |
| `marcas` | palavras da narração → instante do plano (0 a 1). Prende o acontecimento (acender, cair, trancar) à fala |
| `camera` | movimento medido (tabela abaixo), com `forca` (1) e `sentido` (1 ou -1). Sem ele, vale a câmera original do plano |
| `enquadra` | de 0 a 1: qual ponto da câmera original serve de enquadramento ao usar `camera` (0.5) |
| `letreiro` | nome na fachada: `city`, `mt`, `ftx`, `failure`, `inter`, `gov`, `bank`. Curto, em letra comum, nunca logotipo |
| `linhas` | 12 frases curtas para a prensa (`past`, `years`, `predictions`, `news`); a 5ª afunda, a 7ª sobe |
| `acento` | `perigo` ou `ok`: troca o azul das luzes. Só para risco ou confirmação |
| `luz` | claridade do plano (1) |

Item com `janela: true` recebe o mesmo plano desfocado e escuro, atrás da janela ou do jornal.

Cor: `cinema` em `src/marca.ts` (`azul` ou `laranja`). **O B do Bitcoin é sempre dourado**, em qualquer paleta.

## Câmera

Medida num documentário 3D (fern, "How Hackers Stole $1,000,000,000 From Banks"): 50 planos, **nenhum com tremor**, um
movimento por plano, velocidade constante, algo novo a cada 1,6 s.

| `camera` | Velocidade | Quando |
|---|---|---|
| `respira` | aproxima 2%/s | o padrão: a maioria das telas, e sempre que há algo acontecendo em cena |
| `empurra` | aproxima 7%/s | pergunta, tensão, o detalhe que importa |
| `recua` | afasta 7%/s e gira 2,5°/s | revelar o tamanho ou a consequência |
| `trilho` | lateral 5%/s | percorrer coisas iguais: servidores, blocos, letras |
| `orbita` | gira 5°/s | mostrar o objeto como prova |
| `sobe` | sobe 4%/s | prédio, poder, escala |
| `mergulha` | aproxima 26%/s | entrar no macro; no máximo uma vez por episódio |

- Alterne: aberto, detalhe, aberto. Dois `empurra` seguidos perdem a força.
- Se o modelo já faz algo (porta abre, prédio apaga), câmera `respira` ou a original. Um movimento de cada vez.
- Para copiar a câmera de outro vídeo, meça com a skill `copiadora-camera-movimento` (`./cc estilo analisar`) e acrescente
  o movimento em `scripts/cinema3d/movimentos.py`, com a fonte.

## Gerar

1. `python3 scripts/cinema.py <projeto> --prova`: 3 momentos de cada plano em `entrega/conferencia/cinema.jpg`, em segundos.
   Olhe: o assunto está acima da chamada? O acontecimento cai na palavra certa? Dá para entender sem som?
2. `python3 scripts/cinema.py <projeto>`: todos os quadros. Só refaz o que mudou; rode de novo sempre que mudar a
   narração, os itens ou o `planos.json` (o `conferir.py` acusa tempo antigo).

Usa a placa de vídeo. Na primeira vez prepara sozinho um ambiente Python (`~/.local/share/video-neovanguard`).

## Catálogo

O número é o instante do acontecimento, para usar em `marcas`. Sem número: nada acontece, só a câmera.

| Plano | Mostra | Instante |
|---|---|---|
| `hook` | moeda inteira, apagando aos poucos | 0.45 |
| `limit` | moeda de cima, respiro no alto para número |  |
| `lens` | macro do B, foco corre | 0.3 |
| `confusion` | borda do B em contraluz |  |
| `collapse` | moeda rente ao chão, quase apagada |  |
| `fear2` | moeda some no escuro | 0.5 |
| `emissao` | macro por baixo do B |  |
| `quantia` | topo do B de perto |  |
| `unidade` | moeda inteira de frente |  |
| `limite` | borda serrilhada, macro |  |
| `chain` | um bloco encaixa na fila e acende | 0.62 |
| `proof3` | bloco pela direita, fenda acende | 0.38 |
| `proof7` | bloco pela esquerda, fenda acende | 0.38 |
| `prova` | macro da fenda que acende entre blocos | 0.35 |
| `continues` | outro bloco chega | 0.65 |
| `final` | a fila inteira acende em sequência | 0.5 |
| `ind` | a rede vista de cima, acende do centro | 0.3 |
| `verify` | um nó em primeiro plano, a rede acende | 0.3 |
| `panic2` | o nó da frente APAGA e os outros seguem | 0.4 |
| `quiet` | chip escuro que liga | 0.65 |
| `nodes` | chip de cima, trilhas acendem | 0.3 |
| `active` | chip de lado, trilhas acendem | 0.35 |
| `taxa` | placa com muitos chips, luz atravessa | 0.3 |
| `seleciona` | placas de cima, acendem por coluna | 0.3 |
| `ativas` | campo de placas ligando | 0.3 |
| `separation` | corredor de servidores, avança |  |
| `survive` | luzes do servidor de perto |  |
| `risk` | corredor escuro, rente ao chão | 0.5 |
| `fear` | alto do rack, foco corre |  |
| `interrupcao` | galpão de mineração APAGA fileira a fileira | 0.35 |
| `empresa` | galpão inteiro ligado |  |
| `risco` | galpão visto do alto |  |
| `parada` | ventoinha desacelera e para | 0.4 |
| `controle` | ventoinha girando com o B no eixo |  |
| `maioria` | parede de ventoinhas |  |
| `energia` | a chave geral DESLIGA | 0.62 |
| `volta` | a chave geral DESLIGA, de cima | 0.37 |
| `city` | prédio da empresa de baixo, APAGA inteiro | 0.55 |
| `mt` | fachada com letreiro, APAGA inteira | 0.55 |
| `ftx` | prédio alto da direita, apaga | 0.7 |
| `failure` | fachada de perto, APAGA inteira | 0.35 |
| `inter` | do chão para o céu entre prédios | 0.45 |
| `bank` | colunas de perto |  |
| `columns` | colunas de baixo |  |
| `gov` | fachada com frontão, de frente |  |
| `loss` | sala de reunião vazia |  |
| `chair` | a cadeira do chefe, vazia |  |
| `cofre` | a porta do cofre abre e mostra as moedas | 0.5 |
| `cofre-vazio` | a porta abre e não há NADA dentro | 0.5 |
| `pergunta` | globo alto, espaço embaixo para a pergunta (Ásia) |  |
| `deslocamento` | globo girando (Ásia, Oriente Médio) |  |
| `mundo` | globo com as Américas |  |
| `fecho` | globo baixo, espaço em cima para o fecho |  |
| `espera` | macro do ponteiro |  |
| `meta` | cronômetro inteiro |  |
| `pendente` | cronômetro de baixo |  |
| `carga` | porto de contêineres |  |
| `demora` | um bloco sozinho na esteira |  |
| `ajuste` | a travessa SOBE e os blocos passam | 0.45 |
| `caminho` | blocos em fila, de cima |  |
| `propoe` | um bloco passa pela inspeção |  |
| `recusa` | o bloco é REJEITADO e sai da fila | 0.45 |
| `verifica` | mesa com o nó em casa |  |
| `local` | cabo de rede com a luz piscando |  |
| `regra` | frente do aparelho, macro |  |
| `proprio` | o nó próprio perto da janela |  |
| `past` | tipos de metal, lateral |  |
| `years` | tipos de metal, de cima |  |
| `predictions` | a 5ª linha AFUNDA | 0.4 |
| `news` | a 7ª linha SOBE | 0.25 |
| `tranca` | o arco desce e o cadeado TRANCA | 0.55 |
| `abre` | a chave entra, gira e ABRE | 0.62 |
