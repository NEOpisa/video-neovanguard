"""Junta os planos do João com os feitos na skill. `uc` = avanço da câmera, `ue` = avanço dos acontecimentos."""
from glm import mat4
from . import camera02, camera03
from .camera02 import R, T, sm, v

DO_03 = set('energia volta parada controle maioria interrupcao empresa risco pergunta deslocamento mundo fecho taxa seleciona ativas espera meta pendente demora ajuste caminho propoe recusa verifica local regra proprio emissao quantia unidade limite carga'.split())
X, Y = (1., 0., 0.), (0., 1., 0.)


def _meus(nome, u, t):
    s = camera02.setup('', u, t); m = s['models']; w = camera02.ease(u)
    if nome.startswith('cofre'):
        a = sm((u - .3) / .5); gira = sm((u - .1) / .25)
        porta = T(-2.8, 0, .16) * R(-1.95 * a, Y) * T(2.8, 0, -.16)
        m[1] = m[6] = porta; m[2] = porta * R(-2.6 * gira); m[4] = None if nome == 'cofre-vazio' else mat4(1)
        for k in (3,): m[k] = porta if a else mat4(1)
        s.update(eye=v((1.5, .5, 9.6), (1.15, .25, 8.2), w), at=(-.1, -.55, 0), fov=52, focus=(0, 0, .3 - 3.2 * a), source=v((-2.6, 3.2, 3.4), (-.9, 1.1, 3.6), a), sun=(4, .9, 1.2), iris=15, key=v((3.45, 4.36, 5.12), (2.5, 3.1, 3.7), a),
                 env=.5, grade=.8, shadow=8, atmosphere=.012, sky=(.01, .016, .03), powers={5: .1 + 1.5 * a, 6: 1.1 - .9 * a})
    else:
        fecha, abre = nome == 'tranca', nome == 'abre'
        q = sm((u - .42) / .13) if fecha else 1 - sm((u - .62) / .12)
        m[1] = T(0, .62 * (1 - q), 0)
        entra, gira = sm((u - .08) / .34), sm((u - .45) / .16)
        m[2] = None if fecha else T(0, -1.9 + 1.9 * entra, 0) * R(1.57 * gira, Y)
        m[4] = m[2]
        luz = sm((u - .53) / .07) if fecha else sm((u - .6) / .08)
        s.update(eye=v((-3.4, -.3, 10.6), (-2.5, -.6, 10.0), w), at=(0, -1.3 if fecha else -1.6, 0), fov=50 if fecha else 60, focus=(0, -.9, .6), source=(-3.2, 3.4, 3.), sun=(4, 1.1, .6),
                 iris=20, env=.56, grade=.86, shadow=6.5, atmosphere=.03, powers={3: .12 + 1.2 * luz, 4: 1.})
    return s


def montar(nome, uc, ue, t):
    f = _meus if nome.startswith('cofre') or nome in ('tranca', 'abre') else camera03.setup if nome in DO_03 else camera02.setup
    s, e = f(nome, uc, t), f(nome, ue, t)
    for k in ('models', 'powers', 'power', 'window', 'grade'):   # o que acontece segue a fala; a câmera segue livre
        if k in e: s[k] = e[k]
    if nome in ('city', 'mt', 'ftx', 'failure', 'inter'):  # o letreiro falha e apaga junto com as janelas
        if nome in ('mt', 'city'): e['window'] = s['window'] = 1.2 - 1.6 * sm((ue - .5) / .16)   # a empresa cai: apaga tudo
        w = e['window']; p = sm((w + .12) / .5)
        if 0 < p < .9: p *= .35 + .65 * (camera02.sin(t * 37) * camera02.sin(t * 23.3) > -.15)
        s['powers'] = {900: .03 + p}
    return s
