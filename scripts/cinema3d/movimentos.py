"""Movimentos de câmera medidos em documentário 3D (fern, "How Hackers Stole $1,000,000,000 From Banks", 0-180 s).
Um movimento por plano, sem tremor. Velocidades em % do quadro por segundo: nunca dependem da duração da tela."""
import math
import numpy as np

# nome: (aproxima %/s, lado %/s, altura %/s, órbita graus/s, limite total de aproximação)
MOVIMENTOS = {
    'respira':  (2.0, 0.6, 0.0, 0.0, 1.35),   # o "parado" do documentário: quase não se nota
    'empurra':  (7.0, 0.0, 0.0, 0.0, 1.75),   # tensão, a pergunta, o detalhe que importa
    'mergulha': (26., 2.0, 0.0, 0.0, 3.2),    # raro: entrar no macro de um objeto
    'recua':    (-7.0, 0.0, 1.0, 2.5, 1.7),   # revelar o tamanho, a consequência
    'trilho':   (0.5, 5.0, 0.0, 0.0, 1.2),    # percorrer uma fila de coisas iguais
    'orbita':   (1.0, 0.0, 0.0, 5.0, 1.2),    # mostrar o objeto como prova
    'sobe':     (1.0, 0.0, 4.0, 0.0, 1.2),    # prédio, poder, escala
}


def aplicar(cena, nome, t, dura, forca=1., sentido=1):
    if nome not in MOVIMENTOS: raise SystemExit(f'ERRO: movimento "{nome}" não existe; use {", ".join(MOVIMENTOS)}')
    zoom, lado, alto, giro, teto = MOVIMENTOS[nome]
    k = t - dura / 2  # o enquadramento do plano fica no meio da tela
    # sai do repouso em 0,6 s e depois anda em velocidade constante: a tela rola com a câmera ainda andando
    if t < .6: k -= .3 * (1 - t / .6) ** 2 - .3 * (1 - t / .6)
    eye, at, up = (np.array(cena[c], float) for c in ('eye', 'at', 'up'))
    d = at - eye; dist = np.linalg.norm(d); f = d / dist
    r = np.cross(f, up); r /= np.linalg.norm(r); u = np.cross(r, f)
    quadro = 2 * dist * math.tan(math.radians(cena['fov']) / 2)  # altura do quadro no ponto olhado
    z = np.clip(math.exp(-zoom / 100 * forca * k), teto ** -.5, teto ** .5)
    vai = r * quadro * .5625 * lado / 100 * k * forca * sentido + np.array([0, 1., 0]) * quadro * alto / 100 * k * forca
    novo = at - f * dist * z
    if giro:
        a = math.radians(np.clip(giro * forca * k, -16, 16)) * sentido; eixo = up / np.linalg.norm(up); v = novo - at
        novo = at + v * math.cos(a) + np.cross(eixo, v) * math.sin(a) + eixo * (eixo @ v) * (1 - math.cos(a))
    cena['eye'], cena['at'] = tuple(novo + vai), tuple(at + vai * (1 if lado else .55))
    return cena
