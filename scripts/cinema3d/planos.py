"""Catálogo dos planos: malha, o que mostra e o instante (0 a 1) em que algo acontece. É o `marcas` que prende esse instante à fala."""
PLANOS = {
 # moeda (o B fica sempre dourado)
 'hook': ('coin', 'moeda inteira, apagando aos poucos', .45), 'limit': ('coin', 'moeda de cima, respiro no alto para número', 0), 'lens': ('coin', 'macro do B, foco corre', .3),
 'confusion': ('coin', 'borda do B em contraluz', 0), 'collapse': ('coin', 'moeda rente ao chão, quase apagada', 0), 'fear2': ('coin', 'moeda some no escuro', .5),
 'emissao': ('moeda', 'macro por baixo do B', 0), 'quantia': ('moeda', 'topo do B de perto', 0), 'unidade': ('moeda', 'moeda inteira de frente', 0), 'limite': ('moeda', 'borda serrilhada, macro', 0),
 # blocos e rede
 'chain': ('chain', 'um bloco encaixa na fila e acende', .62), 'proof3': ('chain', 'bloco pela direita, fenda acende', .38), 'proof7': ('chain', 'bloco pela esquerda, fenda acende', .38),
 'prova': ('chain', 'macro da fenda que acende entre blocos', .35), 'continues': ('chain', 'outro bloco chega', .65), 'final': ('chain', 'a fila inteira acende em sequência', .5),
 'ind': ('nodes', 'a rede vista de cima, acende do centro', .3), 'verify': ('nodes', 'um nó em primeiro plano, a rede acende', .3), 'panic2': ('nodes', 'o nó da frente APAGA e os outros seguem', .4),
 # chips e máquinas
 'quiet': ('circuit', 'chip escuro que liga', .65), 'nodes': ('circuit', 'chip de cima, trilhas acendem', .3), 'active': ('circuit', 'chip de lado, trilhas acendem', .35),
 'taxa': ('placas', 'placa com muitos chips, luz atravessa', .3), 'seleciona': ('placas', 'placas de cima, acendem por coluna', .3), 'ativas': ('placas', 'campo de placas ligando', .3),
 'separation': ('servers', 'corredor de servidores, avança', 0), 'survive': ('servers', 'luzes do servidor de perto', 0), 'risk': ('servers', 'corredor escuro, rente ao chão', .5), 'fear': ('servers', 'alto do rack, foco corre', 0),
 'interrupcao': ('galpao', 'galpão de mineração APAGA fileira a fileira', .35), 'empresa': ('galpao', 'galpão inteiro ligado', 0), 'risco': ('galpao', 'galpão visto do alto', 0),
 'parada': ('ventoinha', 'ventoinha desacelera e para', .4), 'controle': ('ventoinha', 'ventoinha girando com o B no eixo', 0), 'maioria': ('ventoinha', 'parede de ventoinhas', 0),
 'energia': ('chave', 'a chave geral DESLIGA', .62), 'volta': ('chave', 'a chave geral DESLIGA, de cima', .37),
 # empresas, bancos, dinheiro (aceitam letreiro)
 'city': ('city', 'prédio da empresa de baixo, APAGA inteiro', .55), 'mt': ('city', 'fachada com letreiro, APAGA inteira', .55), 'ftx': ('city', 'prédio alto da direita, apaga', .7),
 'failure': ('city', 'fachada de perto, APAGA inteira', .35), 'inter': ('city', 'do chão para o céu entre prédios', .45),
 'bank': ('bank', 'colunas de perto', 0), 'columns': ('bank', 'colunas de baixo', 0), 'gov': ('bank', 'fachada com frontão, de frente', 0),
 'loss': ('chairs', 'sala de reunião vazia', 0), 'chair': ('chairs', 'a cadeira do chefe, vazia', 0),
 'cofre': ('cofre', 'a porta do cofre abre e mostra as moedas', .5), 'cofre-vazio': ('cofre', 'a porta abre e não há NADA dentro', .5),
 # mundo, tempo, logística
 'pergunta': ('globo', 'globo alto, espaço embaixo para a pergunta (Ásia)', 0), 'deslocamento': ('globo', 'globo girando (Ásia, Oriente Médio)', 0), 'mundo': ('globo', 'globo com as Américas', 0), 'fecho': ('globo', 'globo baixo, espaço em cima para o fecho', 0),
 'espera': ('relogio', 'macro do ponteiro', 0), 'meta': ('relogio', 'cronômetro inteiro', 0), 'pendente': ('relogio', 'cronômetro de baixo', 0), 'carga': ('porto', 'porto de contêineres', 0),
 'demora': ('esteira', 'um bloco sozinho na esteira', 0), 'ajuste': ('esteira', 'a travessa SOBE e os blocos passam', .45), 'caminho': ('esteira', 'blocos em fila, de cima', 0), 'propoe': ('esteira', 'um bloco passa pela inspeção', 0), 'recusa': ('esteira', 'o bloco é REJEITADO e sai da fila', .45),
 'verifica': ('escritorio', 'mesa com o nó em casa', 0), 'local': ('escritorio', 'cabo de rede com a luz piscando', 0), 'regra': ('escritorio', 'frente do aparelho, macro', 0), 'proprio': ('escritorio', 'o nó próprio perto da janela', 0),
 # palavras e chave
 'past': ('press', 'tipos de metal, lateral', 0), 'years': ('press', 'tipos de metal, de cima', 0), 'predictions': ('press', 'a 5ª linha AFUNDA', .4), 'news': ('press', 'a 7ª linha SOBE', .25),
 'tranca': ('cadeado', 'o arco desce e o cadeado TRANCA', .55), 'abre': ('cadeado', 'a chave entra, gira e ABRE', .62),
}
