#!/usr/bin/env python3
"""Junta palavras alinhadas + roteiro de cenas → public/dados/episodio.json do projeto Remotion.

Uso: montar.py <projeto> <palavras.json> <roteiro.json>

roteiro.json:
{
  "titulo": "AI vs Bitcoin",
  "idioma": "en",                     # rótulos fixos na tela: en (padrão) ou pt
  "audio": "narracao.mp3",            # arquivo em <projeto>/public/
  "destaques": ["Bitcoin", "quantum"], # palavras que a legenda pinta de azul
  "cenas": [{"id": "c01", "ref": "What if an artificial"}, ...], # cada cena começa na sua frase
  "cauda": 4.5,                        # segundos de imagem depois que a voz acaba (encerramento)
  "semLegenda": ["c10"]                # cenas cujo texto na tela já é a fala (legenda some)
}
Cada cena vai do início da sua frase até o início da próxima; a última, até o fim do áudio.
"""
import json, re, subprocess, sys, unicodedata

def norm(s):
    s = unicodedata.normalize('NFD', s.lower())
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9]+', '', s)

def achar(palavras, frase, depois):
    alvo = [norm(w) for w in frase.split()]
    for k in range(len(palavras)):
        if palavras[k]['i'] < depois:
            continue
        if [norm(p['t']) for p in palavras[k:k + len(alvo)]] == alvo:
            return k
    sys.exit(f'Frase da cena não está na narração: "{frase}"')

def legendas(palavras, por_linha=24, linhas=2):
    """Blocos de até 2 linhas; quebra em fim de frase, em pausa longa ou quando enche."""
    blocos, atual = [], []
    def fecha():
        if atual:
            texto, linha = [], ''
            for p in atual:
                if linha and len(linha) + 1 + len(p['t']) > por_linha:
                    texto.append(linha); linha = p['t']
                else:
                    linha = (linha + ' ' + p['t']).strip()
            texto.append(linha)
            blocos.append({'inicio': atual[0]['i'], 'fim': atual[-1]['f'], 'texto': '\n'.join(texto)})
            atual.clear()
    def n_linhas(ps):
        n, tam = 1, 0
        for p in ps:
            if tam and tam + 1 + len(p['t']) > por_linha:
                n, tam = n + 1, len(p['t'])
            else:
                tam += len(p['t']) + (1 if tam else 0)
        return n
    for p in palavras:
        if atual and (n_linhas(atual + [p]) > linhas or p['i'] - atual[-1]['f'] > 0.5):
            fecha()
        atual.append(p)
        if re.search(r'[.?!…]$', p['t']) and not re.fullmatch(r'(Mt|Mr|Mrs|Ms|Dr|Sr|Sra|St|No|vs|Inc|Prof|[A-Z])\.', p['t']):
            fecha()
    fecha()
    # Cada legenda fica até a próxima começar (sem piscar no meio de pausas curtas).
    for a, b in zip(blocos, blocos[1:]):
        if b['inicio'] - a['fim'] < 0.6:
            a['fim'] = b['inicio']
    return blocos

def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    proj, fp, fr = sys.argv[1:]
    palavras = json.load(open(fp, encoding='utf-8'))
    rot = json.load(open(fr, encoding='utf-8'))
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0',
                                f'{proj}/public/{rot["audio"]}'], capture_output=True, text=True).stdout)
    inicios, depois = [], 0
    for c in rot['cenas']:
        k = achar(palavras, c['ref'], depois)
        inicios.append(0 if not inicios else palavras[k]['i'] - 0.15)
        depois = palavras[k]['i']
    cenas = [{'id': c['id'], 'ref': c['ref'], 'inicio': round(inicios[n], 3),
              'fim': round(inicios[n + 1] if n + 1 < len(inicios) else dur + rot.get('cauda', 4.5), 3)}
             for n, c in enumerate(rot['cenas'])]
    ep = {'titulo': rot['titulo'], 'idioma': rot.get('idioma', 'en'), 'audio': rot['audio'], 'duracao': dur, 'palavras': palavras,
          'cenas': cenas, 'legendas': legendas(palavras), 'destaques': rot.get('destaques', []),
          'semLegenda': rot.get('semLegenda', [])}
    json.dump(ep, open(f'{proj}/public/dados/episodio.json', 'w', encoding='utf-8'), ensure_ascii=False)
    import os
    os.makedirs(f'{proj}/entrega', exist_ok=True)
    def tc(x):
        ms = int(round(x * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); se, ms = divmod(ms, 1000)
        return f'{h:02}:{m:02}:{se:02},{ms:03}'
    with open(f'{proj}/entrega/legendas.srt', 'w', encoding='utf-8') as f:
        for n, l in enumerate(ep['legendas'], 1):
            f.write(f"{n}\n{tc(l['inicio'])} --> {tc(l['fim'])}\n{l['texto']}\n\n")
    with open(f'{proj}/entrega/tempos-cenas.txt', 'w', encoding='utf-8') as f:
        for c in cenas:
            f.write(f"{c['id']}\t{c['inicio']:.2f}\t{c['fim']:.2f}\t{c['ref']}\n")
    for c in cenas:
        print(f"{c['id']}: {c['inicio']:7.2f}s → {c['fim']:7.2f}s  {c['ref']}")
    print(f"{len(ep['legendas'])} legendas; áudio {dur:.2f}s")

if __name__ == '__main__':
    main()
