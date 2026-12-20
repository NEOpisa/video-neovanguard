#!/usr/bin/env python3
"""Planos 3D em tela cheia da skill: lê public/dados/planos.json do episódio e gera os quadros em public/cinema/.

  cinema.py <projeto> --prova          3 quadros de cada plano em entrega/conferencia/cinema.jpg (segundos)
  cinema.py <projeto> [--so id …]      todos os quadros (só refaz o que mudou)
  cinema.py catalogo [--so nome …] [--saida arquivo.jpg] [--paleta azul|laranja]

planos.json: {"<id do item>": {"plano": "mt", "marcas": {"collapsed": 0.6}, "camera": "empurra", "letreiro": "MT. GOX"}}
Campos e catálogo: references/cinema.md. Na primeira vez cria um ambiente Python próprio (uns 100 MB).
"""
import argparse, hashlib, io, json, lzma, math, os, subprocess, sys, time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
BASE = AQUI.parent / 'assets/3d'
VENV = Path(os.environ.get('XDG_DATA_HOME') or Path.home() / '.local/share') / 'video-neovanguard/venv'
PACOTES = ['moderngl', 'numpy', 'pillow', 'pyglm', 'fonttools', 'mapbox_earcut']

try:
    import moderngl as gl, numpy as np, glm, fontTools, mapbox_earcut  # noqa: F401
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
except ImportError:
    if Path(sys.prefix) == VENV: raise
    if not (VENV / 'pronto').exists():
        print('Preparando o ambiente 3D (só na primeira vez)…', flush=True)
        subprocess.run([sys.executable, '-m', 'venv', str(VENV)], check=True)
        subprocess.run([str(VENV / 'bin/pip'), 'install', '-q', '--disable-pip-version-check', *PACOTES], check=True)
        (VENV / 'pronto').touch()
    os.execv(str(VENV / 'bin/python'), [str(VENV / 'bin/python'), str(Path(__file__).resolve()), *sys.argv[1:]])

sys.path.insert(0, str(AQUI))
from glm import cross, dot, lookAt, mat4, normalize, ortho, perspective, radians, vec3
from cinema3d import cenas, geometria, movimentos
from cinema3d.planos import PLANOS
import conferir

FPS, ANTES, DEPOIS = 30, 1.0, .2   # o plano existe desde o começo da rolagem de entrada até o fim da de saída
OURO = np.array([.761, .328, .095])
ACENTO = {'azul': ((.16, .27, .82), (.10, .22, 1.)), 'perigo': ((.72, .13, .2), (1., .11, .19)), 'ok': ((.1, .62, .33), (.09, .85, .36))}


def ler_malha(nome):
    z = np.load(io.BytesIO(lzma.decompress((BASE / f'modelos/{nome}.npz.xz').read_bytes())), allow_pickle=False)
    def solta(k, tipo, colunas=None):
        a = np.frombuffer(z[k].T.tobytes(), tipo)
        return a if colunas is None else a.reshape(colunas, -1).T
    v = np.concatenate([solta('p', '<f4', 3), solta('n', '<i2', 3) / 32767, solta('t', '<f2', 2), z['mats'][solta('m', '<u2')]], 1).astype(np.float32)
    return v, np.cumsum(solta('i', '<i4')).astype(np.uint32), json.loads(str(z['partes']))


def pintar(v, acento):
    """Troca o laranja do João pela cor do episódio. O ouro do B (material próprio) fica como está."""
    c = v[:, 8:11]
    b = np.all(np.abs(c - OURO) < .004, 1) & (v[:, 14] == 2)
    v[b, 14] = 12
    if acento == 'laranja': return v
    metal, luz = (np.array(x) for x in ACENTO[acento])
    q = (c[:, 0] > 1.6 * c[:, 2]) & (v[:, 14] != 12)
    brilho = c[q] @ np.array([.45, .45, .1]); aceso = v[q, 13] > 0
    metal, luz = metal / (metal @ [.45, .45, .1]), luz / (luz @ [.45, .45, .1])
    cor = np.where(aceso[:, None], luz * np.minimum(brilho, .244)[:, None], metal * brilho[:, None])
    cinza = brilho[:, None] * [.72, .95, 1.35]          # madeira, livro, janela quente: azul discreto
    suave = np.where(v[q, 14] == 5, .8, np.where(~aceso & (v[q, 12] < .5), .8, 0.))[:, None]
    v[q, 8:11] = np.minimum(cor * (1 - suave) + cinza * suave, 1)
    return v


class Estudio:
    def __init__(self, largura=1080, msaa=4):
        self.w, self.h = largura, largura * 16 // 9
        try: c = gl.create_standalone_context(backend='egl', require=330)
        except Exception: c = gl.create_standalone_context(require=330)
        self.c, tam = c, (self.w, self.h); self.tam = tam
        ler = lambda n: (BASE / f'shaders/{n}.glsl').read_text()
        self.cor = c.program(vertex_shader=ler('main.vert'), fragment_shader=ler('main.frag'))
        self.sombra = c.program(vertex_shader='#version 330\nin vec3 p;uniform mat4 world;uniform mat4 light;void main(){gl_Position=light*world*vec4(p,1.);}', fragment_shader='#version 330\nvoid main(){}')
        self.lente = c.program(vertex_shader=ler('plane'), fragment_shader=ler('lens')); self.filme = c.program(vertex_shader=ler('plane'), fragment_shader=ler('film'))
        self.vl, self.vf = c.vertex_array(self.lente, []), c.vertex_array(self.filme, [])
        self.mapa = c.depth_texture((2048, 2048)); self.mapa.repeat_x = self.mapa.repeat_y = False; self.mapa.compare_func = '<='
        self.fsombra = c.framebuffer(depth_attachment=self.mapa)
        self.ms = c.framebuffer([c.renderbuffer(tam, components=4, samples=msaa, dtype='f2')], depth_attachment=c.depth_renderbuffer(tam, samples=msaa))
        def tex(tipo='f2'):
            t = c.texture(tam, 4, dtype=tipo); t.repeat_x = t.repeat_y = False
            return t
        self.bruto, self.meio = tex(), tex()
        self.fbruto, self.fmeio, self.fim = c.framebuffer([self.bruto]), c.framebuffer([self.meio]), c.framebuffer([tex('f1')])
        s = Image.open(BASE / 'superficie.png').convert('RGBA'); self.sup = c.texture(s.size, 4, s.tobytes()); self.sup.build_mipmaps(); self.sup.anisotropy = 4
        self.terra, self.chave, self.vaos = None, None, []

    def carregar(self, cfg):
        chave = json.dumps([PLANOS[cfg['plano']][0], cfg.get('acento'), cfg.get('letreiro'), cfg.get('linhas'), cfg['paleta'], cfg['plano'] if cfg.get('letreiro') else 0])
        if chave == self.chave: return
        for x in self.vaos: x.release()
        malha = PLANOS[cfg['plano']][0]
        if malha == 'press' and cfg.get('linhas'): v, i, partes = geometria.prensa(cfg['linhas']).pronta()
        elif malha in geometria.FEITOS: v, i, partes = geometria.FEITOS[malha]().pronta()
        else: v, i, partes = ler_malha(malha)
        if cfg.get('letreiro'):
            m = geometria.Malha(); geometria.letreiro(m, cfg['plano'], cfg['letreiro'])
            v2, i2, p2 = m.pronta()
            partes = partes + [{**p, 'first': p['first'] + len(i)} for p in p2]
            i = np.concatenate([i, i2 + len(v)]).astype(np.uint32); v = np.concatenate([v, v2])
        v = pintar(v, cfg.get('acento') or cfg['paleta'])
        vb, ib = self.c.buffer(v.astype('f4').tobytes()), self.c.buffer(i.tobytes())
        self.geo = self.c.vertex_array(self.cor, [(vb, '3f 3f 2f 3f 4f', 'p', 'n', 'tc', 'pigment', 'prop')], ib, skip_errors=True)
        self.prof = self.c.vertex_array(self.sombra, [(vb, '3f 48x', 'p')], ib)
        self.vaos, self.partes, self.chave = [self.geo, self.prof, vb, ib], partes, chave
        if self.terra is None:
            t = Image.open(BASE / 'terra.png').convert('RGB') if malha == 'globo' else Image.new('RGB', (4, 4))
            atlas = self.c.texture(t.size, 3, t.tobytes(), alignment=1)
            if malha == 'globo': atlas.build_mipmaps(); atlas.anisotropy = 4; self.terra = atlas
            self.atlas = atlas

    def quadro(self, cfg, t, dura):
        self.carregar(cfg)
        u = min(1, max(0, t / dura)); ue = cfg['acontece'](t, u)
        cam = cfg.get('camera'); uc = float(cfg.get('enquadra', .5)) if cam else u
        s = cenas.montar(cfg['plano'], uc, ue, t)
        if cam:
            o = cam if isinstance(cam, dict) else {'movimento': cam}
            movimentos.aplicar(s, o['movimento'], t, dura, o.get('forca', 1), o.get('sentido', 1))
        if cfg['paleta'] != 'laranja':
            x = np.array(s['rim']); cor = np.array(ACENTO[cfg.get('acento') or 'azul'][0]); s['contra'] = tuple(x)
            if x[0] > x[2]: s['rim'] = tuple(cor / (cor @ [.35, .5, .15]) * (x @ [.35, .5, .15]) * .9)
        else: s['contra'] = s['rim']
        eye, at, up = (vec3(*s[k]) for k in ('eye', 'at', 'up'))
        a, b, x = normalize(vec3(*s['source'])), normalize(vec3(*s['sun'])), s['shadow']
        L = ortho(-x, x, -x, x, .05, x * 5) * lookAt(at + a * x * 2, at, vec3(.02, 1., 0.))
        V = lookAt(eye, at, up); P = perspective(radians(s['fov']), self.w / self.h, .024, 420.)
        foco = dot(normalize(at - eye), (vec3(*s['focus']) if s['focus'] is not None else at) - eye)
        c, pr, poderes = self.c, self.cor, s.get('powers', {}); c.enable(gl.DEPTH_TEST)
        def desenha(vao, prog):
            for g in self.partes:
                m = s['models'].get(g['id'], mat4(1))
                if m is None: continue
                prog['world'].write(m)
                if prog is pr: pr['power'].value = float(poderes.get(g['id'], s['power']))
                vao.render(vertices=g['count'], first=g['first'])
        self.fsombra.use(); self.fsombra.clear(depth=1.); self.sombra['light'].write(L); desenha(self.prof, self.sombra)
        self.ms.use(); self.ms.clear(0., 0., 0., 0., depth=1.)
        self.sup.use(0); self.mapa.use(1); self.atlas.use(2)
        for k, n in (('material', 0), ('shadow', 1), ('geoAtlas', 2)): pr[k].value = n
        pr['vp'].write(P * V); pr['vm'].write(V); pr['light'].write(L); pr['source'].value, pr['sun'].value = tuple(a), tuple(b)
        for k in ('eye', 'sky', 'key', 'rim', 'contra', 'env', 'fog', 'sc', 'window', 'style'): pr[k].value = s[k]
        pr['elapsed'].value = t; desenha(self.geo, pr)
        c.copy_framebuffer(self.fbruto, self.ms); c.disable(gl.DEPTH_TEST)
        self.fmeio.use(); self.bruto.use(0); q = self.lente; q['img'].value = 0
        for k, y in (('size', self.tam), ('focus', foco), ('iris', s['iris']), ('sky', s['sky']), ('sunlight', s.get('glow', s['key'])), ('hotspot', s['hotspot']), ('ssao', s['ssao']), ('atmosphere', s['atmosphere'])): q[k].value = y
        self.vl.render(vertices=3); self.meio.build_mipmaps(0, 6)
        self.fim.use(); self.meio.use(0)
        for k, y in (('img', 0), ('grade', s['grade'] * cfg.get('luz', 1)), ('time', t)): self.filme[k].value = y
        self.vf.render(vertices=3)
        im = Image.frombytes('RGB', self.tam, self.fim.read(components=3, alignment=1), 'raw', 'RGB', 0, -1)
        if cfg.get('fundo'):  # atrás de janela ou jornal: desfocado e escuro
            im = im.resize((270, 480), Image.BILINEAR).filter(ImageFilter.GaussianBlur(5)).resize((540, 960), Image.BICUBIC).point(lambda p: int(p * .62))
        return im


def acontecimentos(marcas, dura):
    """marcas = [(segundo, instante do plano)] em ordem; entre elas o tempo corre por igual."""
    if not marcas: return lambda t, u: u
    pts = [(0., 0.)] + [m for m in marcas if m[0] > 0] + [(max(dura, marcas[-1][0] + .5), 1.)]
    xs, ys = zip(*pts)
    if any(b <= a for a, b in zip(xs, xs[1:])) or any(b < a for a, b in zip(ys, ys[1:])): raise SystemExit(f'ERRO: marcas fora de ordem: {marcas}')
    return lambda t, u: float(np.interp(t, xs, ys))


CAMPOS = {'plano', 'marcas', 'camera', 'enquadra', 'letreiro', 'linhas', 'acento', 'luz'}


def ler_projeto(proj, paleta):
    ep = json.loads((proj / 'public/dados/episodio.json').read_text()); arq = proj / 'public/dados/planos.json'
    planos = json.loads(arq.read_text()) if arq.exists() else {}
    _, itens = conferir.ler_itens(str(proj)); total = max([ep['duracao'] + 1.5] + [c['fim'] for c in ep['cenas']])
    antes, chega = 0., []
    for it in itens:
        s = conferir.quando(ep['palavras'], it['frase'], antes) if it['frase'] else 0.
        if s is None: raise SystemExit(f"ERRO: {it['id']}: a frase \"{it['frase']}\" não está na narração")
        antes = s; chega.append(s)
    ids = [i['id'] for i in itens]; sobra = set(planos) - set(ids)
    if sobra: raise SystemExit(f'ERRO: planos.json tem {", ".join(sorted(sobra))}, que não está na lista `itens`')
    saida = []
    for n, it in enumerate(itens):
        cfg = planos.get(it['id'])
        if not cfg: continue
        if set(cfg) - CAMPOS: raise SystemExit(f"ERRO: {it['id']}: campo desconhecido {set(cfg) - CAMPOS}")
        if cfg.get('plano') not in PLANOS: raise SystemExit(f"ERRO: {it['id']}: plano \"{cfg.get('plano')}\" não existe (veja references/cinema.md)")
        if cfg.get('linhas') and PLANOS[cfg['plano']][0] != 'press': raise SystemExit(f"ERRO: {it['id']}: `linhas` só vale na prensa (past, years, predictions, news)")
        fim = chega[n + 1] if n + 1 < len(itens) else total
        de, ate = max(0, math.floor((chega[n] - ANTES) * FPS)), math.ceil((fim + DEPOIS) * FPS)
        marcas = []
        for palavra, inst in cfg.get('marcas', {}).items():
            s = conferir.quando(ep['palavras'], palavra, chega[n] - .05)
            if s is None or s > fim: raise SystemExit(f"ERRO: {it['id']}: a marca \"{palavra}\" não é dita nesta tela")
            marcas.append((s - de / FPS, float(inst)))
        dura = (min(ate, math.ceil(total * FPS)) - de) / FPS
        pronto = {**cfg, 'paleta': paleta, 'fundo': bool(it.get('janela'))}
        marca = hashlib.sha256(json.dumps([pronto, de, ate, sorted(marcas), VERSAO], sort_keys=True).encode()).hexdigest()[:16]
        saida.append((it['id'], de, ate, dura, {**pronto, 'acontece': acontecimentos(sorted(marcas), dura)}, marca))
    return saida


def paleta_do(proj):
    import re
    m = re.search(r"cinema:\s*'(\w+)'", (proj / 'src/marca.ts').read_text()); p = m.group(1) if m else 'azul'
    if p not in ('azul', 'laranja'): raise SystemExit(f'ERRO: marca.cinema = {p!r}; use azul ou laranja')
    return p


VERSAO = hashlib.sha256(b''.join(p.read_bytes() for p in sorted([*AQUI.glob('cinema3d/*.py'), *BASE.glob('shaders/*')]))).hexdigest()[:12]


def folha(quadros, colunas, saida, largura=240):
    fonte = ImageFont.truetype(str(BASE / 'Oswald-600.ttf'), 20); h = largura * 16 // 9
    f = Image.new('RGB', (colunas * (largura + 6), math.ceil(len(quadros) / colunas) * (h + 34)), (12, 14, 22)); d = ImageDraw.Draw(f)
    for n, (nome, im) in enumerate(quadros):
        x, y = n % colunas * (largura + 6), n // colunas * (h + 34)
        f.paste(im.resize((largura, h), Image.LANCZOS), (x, y + 28)); d.text((x + 4, y + 1), nome, (235, 238, 255), fonte)
    saida.parent.mkdir(parents=True, exist_ok=True); f.save(saida, quality=90); print(saida)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('projeto'); ap.add_argument('--prova', action='store_true'); ap.add_argument('--so', nargs='+'); ap.add_argument('--saida'); ap.add_argument('--paleta', default='azul')
    a = ap.parse_args()
    if a.projeto == 'catalogo':
        e, qs = Estudio(540), []
        for nome, (_, _, inst) in PLANOS.items():
            if a.so and nome not in a.so: continue
            cfg = {'plano': nome, 'paleta': a.paleta, 'acontece': lambda t, u: u}
            if nome in ('mt', 'ftx', 'failure', 'city', 'inter'): cfg['letreiro'] = 'EXCHANGE'
            if nome == 'gov': cfg['letreiro'] = 'BANK'
            for u in ((.12, .5, .9) if a.so else (.28 if nome in ('mt', 'ftx', 'failure', 'city', 'inter', 'interrupcao', 'energia', 'volta', 'fear2', 'hook') else .72 if inst else .5,)): qs.append((nome, e.quadro(cfg, u * 5, 5)))
        return folha(qs, 3 if a.so else 10, Path(a.saida or 'catalogo-3d.jpg'))
    proj = Path(a.projeto).resolve(); planos = ler_projeto(proj, paleta_do(proj))
    if a.so: planos = [p for p in planos if p[0] in a.so]
    if not planos: return print('Nenhum plano 3D neste episódio.')
    if a.prova:
        e = Estudio(540)
        return folha([(f'{i} · {u:.0%}', e.quadro(cfg, dura * u, dura)) for i, _, _, dura, cfg, _ in planos for u in (.2, .55, .9)], 6, proj / 'entrega/conferencia/cinema.jpg')
    e = None
    for ident, de, ate, dura, cfg, marca in planos:
        pasta = proj / 'public/cinema' / ident; ficha = pasta / 'plano.json'
        if ficha.exists() and json.loads(ficha.read_text())['marca'] == marca: print(f'{ident}: já pronto'); continue
        e = e or Estudio(); pasta.mkdir(parents=True, exist_ok=True); ficha.unlink(missing_ok=True)
        for velho in pasta.glob('*.jpg'): velho.unlink()
        t0 = time.monotonic()
        for q in range(de, ate): e.quadro(cfg, (q - de) / FPS, dura).save(pasta / f'{q - de:05}.jpg', quality=93, subsampling=0)
        ficha.write_text(json.dumps({'marca': marca, 'de': de, 'ate': ate}))
        print(f'{ident}: {ate - de} quadros em {time.monotonic() - t0:.0f}s', flush=True)
    indice = {p.parent.name: {k: v for k, v in json.loads(p.read_text()).items() if k != 'marca'} for p in (proj / 'public/cinema').glob('*/plano.json')}
    (proj / 'public/dados/cinema.json').write_text(json.dumps(indice, indent=1))


if __name__ == '__main__':
    main()
