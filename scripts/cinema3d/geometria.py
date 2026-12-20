"""Modelos feitos na hora: letreiro de fachada, prensa com qualquer texto, cofre e cadeado com chave.
Mesmo formato e mesmos materiais das malhas do João. Cada vértice: posição 3, normal 3, uv 2, cor 3 (linear), aspereza, metal, luz, tipo."""
import functools, math
from pathlib import Path
import mapbox_earcut as earcut
import numpy as np
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont

PI = math.pi
FONTE = Path(__file__).resolve().parents[2] / 'assets/3d/Oswald-600.ttf'


def mat(hexa, aspereza=.46, metal=0., luz=0., tipo=0):
    c = np.array([(hexa >> s & 255) / 255 for s in (16, 8, 0)])
    c = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
    return np.array([*c, aspereza, metal, luz, tipo], np.float32)


CARVAO, PRETO, FERRO, NIQUEL = mat(0x2d343a, .46, .66), mat(0x161b20, .54, .31), mat(0x57616b, .35, .86), mat(0x91999e, .29, .91)
COBRE, BRONZE, BREU = mat(0xd47b3b, .28, .9), mat(0x9b5b35, .39, .86), mat(0x080b0e, .72, .22)
BRANCO = mat(0xdcebff, .24, .1, 2.2, 3)       # letra acesa
BRASA = mat(0xff863d, .25, .2, 2.7, 3)        # luz de acento (vira azul na paleta da série)
OURO = mat(0xe29b57, .31, .92, 0, 12)         # o ouro do B: nunca troca de cor


def T(x=0, y=0, z=0):
    m = np.eye(4); m[:3, 3] = x, y, z
    return m


def R(a, eixo='z'):
    c, s, m = math.cos(a), math.sin(a), np.eye(4)
    i, j = {'x': (1, 2), 'y': (2, 0), 'z': (0, 1)}[eixo]
    m[i, i] = m[j, j] = c; m[i, j] = -s; m[j, i] = s
    return m


class Malha:
    def __init__(self):
        self.partes = {}

    def poe(self, parte, p, n, i, cor, m=None, uv=None):
        if m is not None:
            p = p @ m[:3, :3].T + m[:3, 3]
            n = n @ np.linalg.inv(m[:3, :3])
        n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        v = np.zeros((len(p), 15), np.float32)
        v[:, :3], v[:, 3:6], v[:, 8:] = p, n, cor
        if uv is not None: v[:, 6:8] = uv
        self.partes.setdefault(parte, []).append((v, np.asarray(i, np.uint32).ravel()))

    def pronta(self):
        vs, ix, info, base, primeiro = [], [], [], 0, 0
        for k in sorted(self.partes):
            n = 0
            for v, i in self.partes[k]:
                vs.append(v); ix.append(i + base); base += len(v); n += len(i)
            info.append({'id': k, 'first': primeiro, 'count': n}); primeiro += n
        return np.concatenate(vs), np.concatenate(ix).astype(np.uint32), info

    # --- formas ---
    def caixa(self, centro, dim, cor, raio=0., parte=0, m=None, passos=3):
        p, n, i = _caixa(tuple(dim), min(raio, min(dim) * .499), passos if raio else 0)
        self.poe(parte, p, n, i, cor, T(*centro) if m is None else m @ T(*centro))

    def perfil(self, pontos, cor, parte=0, m=None, lados=160):
        """Gira um perfil [(raio, z)] em volta do eixo z; quinas vivas."""
        for (r0, z0), (r1, z1) in zip(pontos, pontos[1:]):
            a = np.linspace(0, 2 * PI, lados + 1); c, s = np.cos(a), np.sin(a)
            p = np.concatenate([np.stack([c * r, s * r, np.full_like(a, z)], 1) for r, z in ((r0, z0), (r1, z1))])
            nr, nz = z1 - z0, r0 - r1
            n = np.tile(np.stack([c * nr, s * nr, np.full_like(a, nz)], 1), (2, 1))
            k = np.arange(lados)
            i = np.stack([k, k + 1, k + lados + 2, k, k + lados + 2, k + lados + 1], 1)
            self.poe(parte, p, n, i, cor, m)

    def disco(self, centro, raio, altura, cor, parte=0, m=None, lados=160, chanfro=.0):
        h, b = altura / 2, chanfro
        base = T(*centro) if m is None else m @ T(*centro)
        self.perfil([(0, -h), (raio - b, -h), (raio, -h + b), (raio, h - b), (raio - b, h), (0, h)][::1], cor, parte, base, lados)

    def tubo(self, pontos, raio, cor, parte=0, m=None, lados=12, fechado=False):
        q = np.asarray(pontos, float)
        tan = np.roll(q, -1, 0) - np.roll(q, 1, 0) if fechado else np.gradient(q, axis=0)
        tan /= np.linalg.norm(tan, axis=1, keepdims=True)
        nor = np.zeros_like(q); ref = np.array([0, 0, 1.]) if abs(tan[0][2]) < .9 else np.array([1., 0, 0])
        for k, t in enumerate(tan):
            ref = ref - t * (ref @ t); ref /= np.linalg.norm(ref); nor[k] = ref
        bi = np.cross(tan, nor); a = np.linspace(0, 2 * PI, lados, endpoint=False)
        n = (nor[:, None] * np.cos(a)[None, :, None] + bi[:, None] * np.sin(a)[None, :, None])
        p = q[:, None] + n * raio
        L, idx = len(q), []
        for k in range(L if fechado else L - 1):
            for j in range(lados):
                A, B, C, D = k * lados + j, k * lados + (j + 1) % lados, ((k + 1) % L) * lados + j, ((k + 1) % L) * lados + (j + 1) % lados
                idx += [A, C, B, B, C, D]
        self.poe(parte, p.reshape(-1, 3), n.reshape(-1, 3), idx, cor, m)
        if not fechado:
            for k, s in ((0, -1), (-1, 1)): self.poe(parte, *_bola(raio, 12), cor, (T(*q[k]) if m is None else m @ T(*q[k])))

    def anel(self, centro, raio, grossura, cor, parte=0, m=None, lados=160):
        a = np.linspace(0, 2 * PI, lados, endpoint=False)
        self.tubo(np.stack([centro[0] + raio * np.cos(a), centro[1] + raio * np.sin(a), np.full_like(a, centro[2])], 1), grossura, cor, parte, m, 10, True)

    def texto(self, texto, altura, fundo, cor, m, parte=0, largura=None, espaco=.04):
        """Texto em relevo, centrado em x e y; `altura` = altura da maiúscula."""
        x, pecas = 0., []
        for ch in texto:
            g = _letra(ch)
            if g['p'] is not None: pecas.append((x, g))
            x += g['avanco'] + espaco
        x -= espaco
        if not pecas: return
        esc = altura if largura is None else min(altura, largura / x)
        for dx, g in pecas:
            p = g['p'] * [esc, esc, fundo] + [(dx - x / 2) * esc, -esc / 2, 0]
            self.poe(parte, p, g['n'] / [esc, esc, fundo], g['i'], cor, m)


@functools.lru_cache(None)
def _caixa(dim, raio, passos):
    ps, ns, ix, base = [], [], [], 0
    half = np.array(dim) / 2
    ang = np.tan(np.linspace(0, PI / 4, passos + 1)) if passos else np.zeros(1)
    for eixo in range(3):
        u, v = (eixo + 1) % 3, (eixo + 2) % 3
        def lado(h):
            c = h - raio
            return np.concatenate([-(c + raio * ang)[::-1], c + raio * ang]) if passos else np.array([-h, h])
        U, V = np.meshgrid(lado(half[u]), lado(half[v]), indexing='ij')
        for s in (-1, 1):
            p = np.zeros((U.size, 3)); p[:, eixo] = s * half[eixo]; p[:, u] = U.ravel(); p[:, v] = V.ravel()
            if passos:
                miolo = np.clip(p, -(half - raio), half - raio)
                n = p - miolo; n /= np.linalg.norm(n, axis=1, keepdims=True); p = miolo + n * raio
            else:
                n = np.zeros_like(p); n[:, eixo] = s
            a, b = U.shape; k = (np.arange(a - 1)[:, None] * b + np.arange(b - 1)).ravel()
            q = np.stack([k, k + b, k + b + 1, k, k + b + 1, k + 1], 1)
            ps.append(p); ns.append(n); ix.append((q if s > 0 else q[:, ::-1]) + base); base += len(p)
    return np.concatenate(ps), np.concatenate(ns), np.concatenate(ix)


@functools.lru_cache(None)
def _bola(raio, n):
    a, b = np.meshgrid(np.linspace(0, PI, n + 1), np.linspace(0, 2 * PI, 2 * n + 1), indexing='ij')
    p = np.stack([np.sin(a) * np.cos(b), np.sin(a) * np.sin(b), np.cos(a)], -1).reshape(-1, 3)
    w = 2 * n + 1; k = (np.arange(n)[:, None] * w + np.arange(2 * n)).ravel()
    return p * raio, p, np.stack([k, k + w, k + w + 1, k, k + w + 1, k + 1], 1)


class _Caneta(BasePen):
    def __init__(self, g): super().__init__(g); self.linhas = []
    def _moveTo(self, p): self.linhas.append([p])
    def _lineTo(self, p): self.linhas[-1].append(p)
    def _curveToOne(self, a, b, c):
        p = self._getCurrentPoint()
        for t in np.linspace(0, 1, 9)[1:]:
            self.linhas[-1].append(tuple((1 - t) ** 3 * np.array(p) + 3 * (1 - t) ** 2 * t * np.array(a) + 3 * (1 - t) * t * t * np.array(b) + t ** 3 * np.array(c)))
    def _qCurveToOne(self, a, b):
        p = self._getCurrentPoint()
        for t in np.linspace(0, 1, 8)[1:]:
            self.linhas[-1].append(tuple((1 - t) ** 2 * np.array(p) + 2 * (1 - t) * t * np.array(a) + t * t * np.array(b)))


@functools.lru_cache(None)
def _fonte():
    f = TTFont(FONTE)
    return f.getGlyphSet(), f.getBestCmap(), f['OS/2'].sCapHeight


def _area(c): return .5 * np.sum(c[:, 0] * np.roll(c[:, 1], -1) - np.roll(c[:, 0], -1) * c[:, 1])


def _dentro(p, c):
    x, y = p; a, b = c, np.roll(c, -1, 0); k = (a[:, 1] > y) != (b[:, 1] > y)
    return np.count_nonzero(x < (b[k, 0] - a[k, 0]) * (y - a[k, 1]) / (b[k, 1] - a[k, 1]) + a[k, 0]) % 2 == 1


@functools.lru_cache(None)
def _letra(ch):
    gs, cmap, cap = _fonte()
    if ord(ch) not in cmap: raise SystemExit(f'ERRO: a letra "{ch}" não existe na fonte do letreiro')
    g = gs[cmap[ord(ch)]]; pen = _Caneta(gs); g.draw(pen)
    cs = []
    for l in pen.linhas:
        c = np.array(l, float) / cap
        c = c[np.linalg.norm(c - np.roll(c, 1, 0), axis=1) > 1e-6]
        if len(c) > 2: cs.append(c)
    if not cs: return {'p': None, 'avanco': g.width / cap}
    P, N, I, base = [], [], [], 0
    prof = [sum(_dentro(c[0], o) for o in cs if o is not c) for c in cs]
    for c, d in zip(cs, prof):
        if d % 2: continue
        furos = [o for o, e in zip(cs, prof) if e == d + 1 and _dentro(o[0], c)]
        aneis = [c if _area(c) > 0 else c[::-1]] + [o if _area(o) < 0 else o[::-1] for o in furos]
        v = np.concatenate(aneis); fim = np.cumsum([len(a) for a in aneis]).astype(np.uint32)
        tri = earcut.triangulate_float64(v, fim).reshape(-1, 3)
        x, y, z = v[tri[:, 0]], v[tri[:, 1]], v[tri[:, 2]]
        inv = ((y - x)[:, 0] * (z - x)[:, 1] - (y - x)[:, 1] * (z - x)[:, 0]) < 0
        tri[inv] = tri[inv][:, ::-1]
        P.append(np.column_stack([v, np.ones(len(v))])); N.append(np.tile([0, 0, 1.], (len(v), 1))); I.append(tri + base); base += len(v)
        for a in aneis:  # laterais
            b = np.roll(a, -1, 0); e = b - a; n = np.column_stack([e[:, 1], -e[:, 0], np.zeros(len(a))]); n /= np.linalg.norm(n, axis=1, keepdims=True)
            k = np.arange(len(a)) * 4 + base
            q = np.stack([np.column_stack([a, np.zeros(len(a))]), np.column_stack([b, np.zeros(len(a))]), np.column_stack([b, np.ones(len(a))]), np.column_stack([a, np.ones(len(a))])], 1)
            P.append(q.reshape(-1, 3)); N.append(np.repeat(n, 4, 0)); I.append(np.stack([k, k + 1, k + 2, k, k + 2, k + 3], 1)); base += 4 * len(a)
    return {'p': np.concatenate(P), 'n': np.concatenate(N), 'i': np.concatenate([x.ravel() for x in I]), 'avanco': g.width / cap}


# --- letreiros nos modelos do João. Parte 900 = letras (acendem e apagam) ---
TORRE_A = T(0, 0, -.2) @ R(-.37, 'y') @ T(0, 0, 2.43)      # prédio do meio (6,2 de largura)
TORRE_C = T(7.337, 0, -1.12) @ R(.22, 'y') @ T(0, 0, 1.86)  # prédio alto da direita (4,7)
LUGARES = {  # plano: (onde, largura, altura da letra)
    'city': (TORRE_A @ T(0, 14.2, 0), 5.6, 1.7), 'mt': (TORRE_A @ T(.25, 16.9, 0), 4.3, 1.5), 'failure': (TORRE_A @ T(1.08, 10.9, 0), 1.85, .62),
    'ftx': (TORRE_C @ T(0, 17.2, 0), 4.3, 1.75), 'inter': (TORRE_A @ T(0, 13.4, 0), 5.6, 1.7), 'gov': (T(0, 9.1, 1.75), 12., 1.0), 'bank': (T(1.4, 9.1, 1.75), 4., .7),
}


def letreiro(malha, plano, texto):
    if plano not in LUGARES: raise SystemExit(f'ERRO: o plano "{plano}" não tem lugar para letreiro; use um destes: {", ".join(LUGARES)}')
    m, larg, alt = LUGARES[plano]
    medida = Malha(); medida.texto(texto, alt, .1, BRANCO, np.eye(4), 0, larg)
    v = medida.pronta()[0][:, :2]; w, h = np.ptp(v, axis=0)
    if plano not in ('gov', 'bank'):  # caixa do letreiro, com hastes
        malha.caixa((0, 0, .1), (w + .55, h + .5, .2), PRETO, .04, 901, m)
        malha.caixa((0, 0, .2), (w + .4, h + .36, .05), BREU, .02, 901, m)
        for s in (-1, 1): malha.caixa((0, s * (h / 2 + .27), .2), (w + .6, .05, .1), NIQUEL, .015, 901, m)
    malha.texto(texto, alt, .16, BRANCO, m @ T(0, 0, .23), 900, larg)


def prensa(linhas):
    """Tipos de metal com as frases do episódio. 12 linhas: a 5ª afunda no plano `predictions`, a 7ª sobe no `news`."""
    m, rng = Malha(), np.random.default_rng(55802)
    linhas = [l.upper() for l in linhas]
    linhas = (linhas * 12)[:12] if len(linhas) < 12 else linhas[:12]
    m.caixa((0, 0, -.37), (25, 19, .27), PRETO)
    tipo, cabeca = mat(0x90969a, .37, .91, 0, 2), mat(0xc2bbb0, .34, .87, 0, 2)
    forte = mat(0xd29e73, .33, .86)
    def escuro(c, k): c = c.copy(); c[:3] *= k; return c
    for r, linha in enumerate(linhas):
        i = r - 6; y = -(i + .88) * 1.24; x = -len(linha) * .43
        for k, ch in enumerate(linha):
            x += .43; q = r * 20 + k + 1
            b = T(x, y, .021 + rng.uniform(-.009, .017)) @ R(rng.uniform(-.011, .011)); x += .43
            m.caixa((0, 0, -.09), (.853, 1.212, .241), escuro(FERRO, rng.uniform(.38, .81)), .024, q, b, 2)
            m.caixa((0, 0, .03), (.811, 1.17, .077), escuro(CARVAO, rng.uniform(.76, 1.35)), .024, q, b, 2)
            if ch != ' ': m.texto(ch, .86, .1, forte if r in (4, 6) else cabeca if k % 4 else tipo, b @ T(0, .03, .067), q, .66)
        for s in (-1, 1): m.caixa((s * (len(linha) * .43 + 2.55), y, -.091), (5.071, 1.216, .263), CARVAO, .022)
        m.caixa((0, -(i + 1.38) * 1.24, -.092), (23, .021, .301), NIQUEL)
    for s in (-1, 1): m.caixa((s * 7.21, 0, -.075), (.172, 20, .4), BRONZE, .019)
    return m


def moeda_b(m, parte, onde, raio=.5):
    """Moeda pequena com a borda serrilhada e o B em relevo."""
    m.disco((0, 0, 0), raio, raio * .16, OURO, parte, onde, 64, raio * .02)
    m.anel((0, 0, raio * .08), raio * .86, raio * .025, OURO, parte, onde, 64)
    m.texto('B', raio * .95, raio * .07, OURO, onde @ T(0, 0, raio * .07), parte)


def cofre():
    """Porta redonda (1) com volante (2) e trincos (3); dentro, prateleiras com moedas (4) e a luz (5)."""
    m, rng = Malha(), np.random.default_rng(7)
    aco, escuro = mat(0x4a535e, .33, .86), mat(0x232a31, .42, .74)
    for x, y, w, h in ((-5.2, 0, 5.6, 14), (5.2, 0, 5.6, 14), (0, 5.2, 4.9, 5.6), (0, -5.2, 4.9, 5.6)): m.caixa((x, y, -.45), (w, h, .9), escuro)
    m.perfil([(3.4, 0), (3.4, .12), (2.5, .12), (2.36, -.06), (2.36, -1.3)], aco)  # batente
    m.perfil([(3.4, .0), (2.36, -.0)], escuro)
    for r, g, c in ((3.3, .035, NIQUEL), (2.95, .02, BRONZE), (2.55, .03, NIQUEL)): m.anel((0, 0, .125), r, g, c)
    for k in range(24):
        a = k * PI / 12; m.disco((2.94 * math.cos(a), 2.94 * math.sin(a), .15), .085, .08, NIQUEL, lados=6)
    for k in range(120): a = k * PI / 60; m.caixa((3.18, 0, .125), (.1, .022, .02), BRONZE if k % 5 == 0 else FERRO, m=R(a))
    # câmara interna
    m.caixa((0, 0, -5.2), (5.6, 5.6, .2), escuro)
    for s in (-1, 1):
        m.caixa((s * 2.65, 0, -3.2), (.2, 5.6, 4), escuro); m.caixa((0, s * 2.45, -3.2), (5.6, .2, 4), escuro)
        m.caixa((s * 2.1, 2.3, -3.1), (.07, .05, 3.6), BRANCO, parte=5)
    m.caixa((0, 2.28, -4.95), (4.6, .07, .07), BRANCO, parte=5)
    for j in range(4):
        y = -1.95 + j * 1.05
        m.caixa((0, y, -4.2), (5.1, .07, 1.5), aco, .015); m.caixa((0, y + .0, -3.44), (5.1, .1, .04), NIQUEL, .01)
        for c in range(9):
            x = -2.08 + c * .52
            for h in range(int(rng.integers(3, 9))):
                moeda_b(m, 4, T(x + rng.uniform(-.015, .015), y + .075 + h * .064, -3.95) @ R(-PI / 2, 'x') @ R(rng.uniform(0, 6)), .2)
        for c in range(4):  # moedas em pé, com o B para a câmera
            if j < 3: moeda_b(m, 4, T(-1.82 + c * 1.04 + .26, y + .31, -3.62) @ R(-.12, 'x'), .25)
    # porta
    m.perfil([(0, -.55), (2.1, -.55), (2.1, -.2), (2.33, -.2), (2.33, .1), (2.2, .24), (0, .24)], aco, 1)
    m.perfil([(1.92, .242), (1.92, .3), (1.72, .3), (1.72, .242)], NIQUEL, 1)
    m.disco((0, 0, .26), 1.5, .08, escuro, 1, chanfro=.02); m.disco((0, 0, .3), .62, .16, aco, 1, chanfro=.03)
    for r, g, c in ((2.08, .025, BRONZE), (1.5, .025, NIQUEL), (1.2, .012, BRONZE), (.62, .02, NIQUEL)): m.anel((0, 0, .28 if r < 1.6 else .25), r, g, c, 1)
    m.anel((0, 0, .31), 1.62, .02, BRASA, 6)  # luz que muda quando abre
    for k in range(12):
        a = R(k * PI / 6)
        m.disco((2.0, 0, .27), .06, .08, NIQUEL, 1, a, 6); m.caixa((1.06, 0, .31), (.8, .07, .06), FERRO, .02, 1, a)
        m.tubo([(2.0, 0, -.38), (2.42, 0, -.38)], .105, NIQUEL, 3, a, 20)
    m.tubo([(0, 0, .3), (0, 0, .78)], .15, NIQUEL, 2, lados=28)
    m.anel((0, 0, .74), .86, .06, NIQUEL, 2)
    for k in range(5):
        a = R(k * 2 * PI / 5); m.tubo([(.1, 0, .74), (1.1, 0, .74)], .048, FERRO, 2, a, 16); m.poe(2, *_bola(.1, 14), NIQUEL, a @ T(1.14, 0, .74))
    for y in (-1.1, 1.1):  # dobradiças
        m.caixa((-2.52, y, .12), (.62, .46, .34), aco, .05, 1); m.tubo([(-2.8, y - .36, .16), (-2.8, y + .36, .16)], .15, NIQUEL, 0, lados=24)
    m.caixa((0, -3.6, 2), (20, .12, 9), mat(0x202733, .3, .5, 0, 1))
    return m


def cadeado():
    """Corpo com a curva secp256k1 em relevo, arco (1), chave (2) e luz (3)."""
    m = Malha(); aco, face = mat(0x4a535e, .31, .88), mat(0x1c232b, .4, .7)
    m.caixa((0, -.95, 0), (3.3, 2.9, 1.15), aco, .22, passos=6)
    m.caixa((0, -.95, .56), (2.86, 2.46, .1), face, .045); m.caixa((0, -.95, -.56), (2.86, 2.46, .1), face, .045)
    for s in (-1, 1):
        for y in (-2.02, .12): m.disco((s * 1.26, y, .615), .055, .03, NIQUEL, lados=24)
        m.perfil([(.36, .0), (.36, .1), (.27, .1), (.27, 0)], NIQUEL, 0, T(s * .98, .48, 0) @ R(-PI / 2, 'x'), 48)
    m.tubo([(-.98, -.9, 0), (-.98, 1.3, 0), *[(-.98 * math.cos(a), 1.3 + .98 * math.sin(a), 0) for a in np.linspace(.08, PI - .08, 40)], (.98, 1.3, 0), (.98, .5, 0)], .235, NIQUEL, 1, lados=40)
    ys = np.linspace(4.6, -4.6, 160); xs = np.cbrt(ys * ys - 7)   # y² = x³ + 7
    m.tubo(np.stack([(xs - .45) * .4, -.95 + ys * .225, np.full_like(xs, .625)], 1), .032, NIQUEL, 0, lados=12)
    m.tubo(np.stack([(xs - .45) * .4, -.95 + ys * .225, np.full_like(xs, .652)], 1), .016, BRASA, 3, lados=8)
    m.anel((0, -.95, .6), 1.12, .012, BRONZE); m.anel((0, -.95, .6), 1.19, .006, NIQUEL)
    for k in range(60): m.caixa((1.06, 0, .61), (.05 if k % 5 else .1, .012, .012), NIQUEL if k % 5 else BRONZE, m=T(0, -.95, 0) @ R(k * PI / 30))
    # chave: entra por baixo, ao longo de y
    k = T(0, -2.4, 0)
    m.disco((0, -1.86, 0), .62, .2, NIQUEL, 2, k, 96, .05)
    for s in (-1, 1): m.disco((0, -1.86, s * .1), .4, .03, face, 2, k, 64, .01)
    m.anel((0, -1.86, .115), .42, .022, BRASA, 4, k); m.anel((0, -1.86, .1), .55, .015, BRONZE, 2, k)
    m.tubo([(0, -1.3, 0), (0, .62, 0)], .1, NIQUEL, 2, k, 24); m.disco((0, 0, 0), .17, .12, NIQUEL, 2, k @ T(0, -1.12, 0) @ R(PI / 2, 'x'), 40, .02)
    for j, w in enumerate((.3, .2, .36, .16, .28)): m.caixa((.08 + w / 2, .5 - j * .125, 0), (w, .1, .09), NIQUEL, .012, 2, k)
    m.caixa((0, -6.2, 0), (60, .1, 60), mat(0x202733, .34, .5, 0, 1)); m.caixa((0, 0, -9), (60, 40, .2), mat(0x141a22, .6, .3, 0, 1))
    return m


FEITOS = {'cofre': cofre, 'cadeado': cadeado}
