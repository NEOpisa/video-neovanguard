#!/usr/bin/env python3
"""Confere um episódio contra o padrão da série, antes e depois do render.

Uso: conferir.py <projeto> [--quadros] [--video entrega/nome.mp4]

Sempre: lê a lista `itens` em src/cenas e calcula quando cada item chega (como o Feed faz).
  ERRO   frase fora da narração, item fora de ordem, item alto demais, legenda com mais de
         2 linhas, resto do modelo (Exemplo) no episódio
  ERRO   plano 3D que falta ou ficou com o tempo antigo
  AVISO  item pouco tempo na tela, fontes.md ausente
--quadros  tira 3 quadros de cada item (entrada, meio, saída) e junta em entrega/conferencia/*.jpg
--video    confere o MP4: 1080x1920, 30 fps, tem áudio, duração = imagem prevista
Sai com código 1 se houver ERRO.
"""
import argparse, glob, json, math, os, re, shutil, subprocess, sys, unicodedata

MINIMO = 3.0       # segundos na tela abaixo dos quais o item é rápido demais para ler
ALTURA_MAX = 1060  # o painel vai de y 220 a 1276; a legenda começa em 1340
DESCE = 1.06       # a rolagem começa 0,86 s antes da frase seguinte (motor.ts)
FPS = 30

def norm(s):
    s = unicodedata.normalize('NFD', s.lower())
    return re.sub(r'[^a-z0-9]+', '', ''.join(c for c in s if unicodedata.category(c) != 'Mn'))

def quando(ps, frase, depois):
    alvo = [norm(w) for w in frase.split()]
    for k, p in enumerate(ps):
        if p['i'] >= depois and [norm(x['t']) for x in ps[k:k + len(alvo)]] == alvo:
            return p['i']
    return None

def ler_itens(proj):
    for arq in sorted(glob.glob(f'{proj}/src/cenas/*.ts*')):
        txt = re.sub(r'^\s*//.*$', '', open(arq, encoding='utf-8').read(), flags=re.M)
        m = re.search(r'export const itens\b[^=]*=\s*\[(.*?)\n\];', txt, re.S)
        if not m:
            continue
        itens = []
        for o in re.findall(r'\{([^{}]*)\}', m.group(1)):
            def campo(rx):
                r = re.search(rx, o)
                return r.group(r.lastindex) if r else None
            itens.append({'id': campo(r'\bid:\s*([\'"`])(.*?)\1'),
                          'frase': campo(r'\bfrase:\s*([\'"`])(.*?)\1'),
                          'janela': bool(re.search(r'\bjanela:\s*true', o)),
                          'altura': campo(r'\baltura:\s*(\d+)'),
                          'apos': float(campo(r'\bapos:\s*([\d.]+)') or 0)})
        return arq, itens
    sys.exit('ERRO: nenhuma lista `export const itens` em src/cenas/')

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('projeto'); ap.add_argument('--quadros', action='store_true'); ap.add_argument('--video')
    a = ap.parse_args()
    proj = os.path.abspath(a.projeto)
    ep = json.load(open(f'{proj}/public/dados/episodio.json', encoding='utf-8'))
    ps, total = ep['palavras'], max([ep['duracao'] + 1.5] + [c['fim'] for c in ep['cenas']])
    erros, avisos = [], []
    arq, itens = ler_itens(proj)
    if os.path.basename(arq).startswith('Exemplo.') and ep['audio']:
        erros.append('src/cenas ainda usa o Exemplo do modelo')
    depois = 0.0
    for it in itens:
        if it['id'] is None or it['frase'] is None or it['altura'] is None:
            sys.exit(f'ERRO: não consegui ler o item {it}; escreva id, frase e altura como valores diretos')
        t = quando(ps, it['frase'], depois) if it['frase'] else 0.0
        if t is None:
            erros.append(f"{it['id']}: a frase \"{it['frase']}\" não está na narração depois de {depois:.1f}s (errada ou fora de ordem)")
            t = depois
        it['em'] = depois = t + it['apos']
        if int(it['altura']) > ALTURA_MAX:
            erros.append(f"{it['id']}: altura {it['altura']} passa de {ALTURA_MAX} e invade a legenda ou o topo")
    print(f'{"item":<16}{"chega":>8}{"na tela":>9}')
    for k, it in enumerate(itens):
        fim = itens[k + 1]['em'] - DESCE + 0.2 if k + 1 < len(itens) else total
        it['fim'] = fim
        fica = fim - it['em']
        curto = fica < MINIMO
        if curto:
            avisos.append(f"{it['id']}: só {fica:.1f}s parado na tela; junte com o vizinho ou simplifique (nunca mexa na voz)")
        print(f"{it['id']:<16}{it['em']:>7.1f}s{fica:>8.1f}s{'  <' if curto else ''}")
    for l in ep['legendas']:
        if l['texto'].count('\n') > 1:
            erros.append(f"legenda com {l['texto'].count(chr(10)) + 1} linhas em {l['inicio']:.1f}s: {l['texto']!r}; rode montar.py de novo")
    arq3d = f'{proj}/public/dados/planos.json'
    if os.path.exists(arq3d):
        pedidos3d, prontos = json.load(open(arq3d, encoding='utf-8')), json.load(open(f'{proj}/public/dados/cinema.json', encoding='utf-8'))
        for k, it in enumerate(itens):
            if it['id'] not in pedidos3d:
                continue
            p = prontos.get(it['id'])
            fim = itens[k + 1]['em'] if k + 1 < len(itens) else total
            if not p:
                erros.append(f"{it['id']}: o plano 3D não foi gerado; rode cinema.py")
            elif p['de'] != max(0, math.floor((it['em'] - 1) * FPS)) or p['ate'] != math.ceil((fim + .2) * FPS):
                erros.append(f"{it['id']}: o plano 3D é de outro tempo; rode cinema.py de novo")
            elif len(glob.glob(f"{proj}/public/cinema/{it['id']}/*.jpg")) != p['ate'] - p['de']:
                erros.append(f"{it['id']}: faltam quadros do plano 3D; apague public/cinema/{it['id']} e rode cinema.py")
        for k in set(pedidos3d) - {i['id'] for i in itens}:
            erros.append(f'planos.json: "{k}" não é id de nenhum item')
    if not os.path.exists(f'{proj}/entrega/fontes.md'):
        avisos.append('falta entrega/fontes.md')

    if a.video:
        v = a.video if os.path.isabs(a.video) else f'{proj}/{a.video}'
        d = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', v],
                                      capture_output=True, text=True, check=True).stdout)
        vid = next(s for s in d['streams'] if s['codec_type'] == 'video')
        if (vid['width'], vid['height'], vid['r_frame_rate']) != (1080, 1920, '30/1'):
            erros.append(f"vídeo {vid['width']}x{vid['height']} a {vid['r_frame_rate']}, esperado 1080x1920 a 30/1")
        if not any(s['codec_type'] == 'audio' for s in d['streams']):
            erros.append('vídeo sem áudio')
        if abs(float(d['format']['duration']) - total) > 0.3:
            erros.append(f"duração {float(d['format']['duration']):.2f}s, esperada {total:.2f}s")

    if a.quadros and not erros:
        pasta = f'{proj}/entrega/conferencia'
        os.makedirs(pasta, exist_ok=True)
        for velho in glob.glob(f'{pasta}/*.jpg'):
            os.unlink(velho)
        pedidos = []
        for n, it in enumerate(itens):
            fica = max(0.1, it['fim'] - it['em'])
            for j, u in enumerate((min(0.6, fica * 0.3), fica * 0.55, fica * 0.95)):
                q = min(math.ceil(total * FPS) - 1, round((it['em'] + u) * FPS))
                pedidos.append({'quadro': q, 'arquivo': f'{pasta}/q{n:02}-{j}.jpg'})
        leve = (['nice', '-n', '15'] if shutil.which('nice') else []) + (['ionice', '-c3'] if shutil.which('ionice') else [])
        aqui = os.path.dirname(os.path.abspath(__file__))
        subprocess.run([*leve, 'node', f'{aqui}/quadros.mjs', proj],
                       input=json.dumps(pedidos), text=True, check=True)
        # folhas de 4 itens (linhas) × 3 momentos (colunas), legíveis ao abrir
        for f, ini in enumerate(range(0, len(pedidos), 12)):
            lote = pedidos[ini:ini + 12]
            entradas = [x for p in lote for x in ('-i', p['arquivo'])]
            pos = '|'.join(f'{(k % 3) * 360}_{(k // 3) * 640}' for k in range(len(lote)))
            subprocess.run(['ffmpeg', '-v', 'error', '-y', *entradas, '-filter_complex',
                            f'xstack=inputs={len(lote)}:layout={pos}:fill=black', '-frames:v', '1',
                            f'{pasta}/folha-{f + 1:02}.jpg'], check=True)
            print(f"{pasta}/folha-{f + 1:02}.jpg  (linhas: {', '.join(i['id'] for i in itens[ini // 3:ini // 3 + 4])})")
    for x in avisos: print('AVISO ', x)
    for x in erros: print('ERRO  ', x)
    print(f'{len(erros)} erros, {len(avisos)} avisos')
    sys.exit(1 if erros else 0)

if __name__ == '__main__':
    main()
