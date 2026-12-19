#!/usr/bin/env python3
"""Tempo de cada palavra da narração aqui no PC, com whisper.cpp (sem ElevenLabs).

Uso: alinhar_local.py <audio> <texto.txt> <saida-palavras.json> [--modelo ~/.local/share/whisper/ggml-small.en.bin]

O whisper só dá os tempos; as palavras da saída são as do texto aprovado (com a pontuação),
casadas com o que o whisper ouviu. Palavras que ele não ouviu ganham tempo interpolado
entre as vizinhas. Imprime quantas casaram: abaixo de ~90% o texto provavelmente difere do áudio.
Requer: pacote whisper-cpp (whisper-cli) e um modelo ggml (inglês: ggml-small.en.bin;
português: ggml-small.bin com --idioma pt).
"""
import argparse, difflib, json, os, re, shutil, subprocess, sys, tempfile, unicodedata

def norm(s):
    s = unicodedata.normalize('NFD', s.lower())
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9]+', '', s)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('audio'); ap.add_argument('texto'); ap.add_argument('saida')
    ap.add_argument('--modelo', default=os.path.expanduser('~/.local/share/whisper/ggml-small.en.bin'))
    ap.add_argument('--idioma', default='en')
    a = ap.parse_args()
    if not shutil.which('whisper-cli'):
        sys.exit('Falta o whisper.cpp (comando whisper-cli). Veja "Instalar" no README.')
    if not os.path.exists(a.modelo):
        sys.exit(f'Falta o modelo de voz em {a.modelo}. Veja "Instalar" no README.')
    nucleos = str(max(1, (os.cpu_count() or 4) * 3 // 4))
    leve = ['nice', '-n', '15'] if shutil.which('nice') else []
    texto = open(a.texto, encoding='utf-8').read().split()
    with tempfile.TemporaryDirectory() as d:
        wav = os.path.join(d, 'a.wav')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a.audio, '-ar', '16000', '-ac', '1', wav], check=True)
        subprocess.run([*leve, 'whisper-cli', '-m', a.modelo, '-l', a.idioma, '-t', nucleos,
                        '-ml', '1', '-sow', '-oj', '-of', os.path.join(d, 'r'), '-f', wav,
                        '--prompt', ' '.join(texto)[:800]],
                       check=True, capture_output=True)
        segs = json.load(open(os.path.join(d, 'r.json'), encoding='utf-8'))['transcription']
    ouvidas = []
    for s in segs:
        t = s['text'].strip()
        if not norm(t):
            continue
        ouvidas.append({'n': norm(t), 'i': s['offsets']['from'] / 1000, 'f': s['offsets']['to'] / 1000})
    alvo = [norm(w) for w in texto]
    sm = difflib.SequenceMatcher(a=alvo, b=[o['n'] for o in ouvidas], autojunk=False)
    tempos = [None] * len(texto)
    for bloco in sm.get_matching_blocks():
        for k in range(bloco.size):
            o = ouvidas[bloco.b + k]
            tempos[bloco.a + k] = (o['i'], o['f'])
    casadas = sum(t is not None for t in tempos)
    # Interpola as que faltaram, repartindo o vão entre as vizinhas casadas.
    k = 0
    while k < len(tempos):
        if tempos[k] is not None:
            k += 1; continue
        j = k
        while j < len(tempos) and tempos[j] is None:
            j += 1
        ini = tempos[k - 1][1] if k > 0 else 0.0
        fim = tempos[j][0] if j < len(tempos) else ini + 0.35 * (j - k)
        passo = (fim - ini) / (j - k)
        for m in range(k, j):
            tempos[m] = (ini + passo * (m - k), ini + passo * (m - k + 1))
        k = j
    palavras = [{'t': w, 'i': round(t[0], 3), 'f': round(t[1], 3)} for w, t in zip(texto, tempos)]
    json.dump(palavras, open(a.saida, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(f'{casadas}/{len(texto)} palavras casadas ({100 * casadas / len(texto):.0f}%); salvo em {a.saida}')

if __name__ == '__main__':
    main()
