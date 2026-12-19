#!/usr/bin/env python3
"""Acerta os tempos das palavras pelo som da narração.

O whisper erra o começo e o fim das frases em até ~0,5 s, e a legenda fica fora de
sincronia. Este script acha no áudio onde a voz começa e para (depois/antes de um silêncio)
e encaixa cada trecho entre pontuações nesses pontos, redistribuindo as palavras de dentro.

Uso: refinar_tempos.py <audio> <palavras.json> [<saida.json>]
Sem saída, sobrescreve palavras.json. Imprime quantos trechos ajustou e o maior desvio.
"""
import json
import math
import os
import struct
import subprocess
import sys
import tempfile
import wave

SILENCIO = 0.22  # segundos sem voz que contam como pausa
JANELA = 0.6  # distância máxima para encaixar um início/fim de trecho


def envelope(audio):
    with tempfile.TemporaryDirectory() as d:
        wav = os.path.join(d, 'a.wav')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', audio, '-ar', '16000', '-ac', '1', wav], check=True)
        w = wave.open(wav)
        n = w.getnframes()
        sr = w.getframerate()
        x = struct.unpack('<%dh' % n, w.readframes(n))
    hop = sr // 100  # 10 ms
    env = [math.sqrt(sum(v * v for v in x[i:i + hop]) / hop) for i in range(0, n - hop, hop)]
    limiar = max(env) * 0.06
    return [e > limiar for e in env], 0.01


def bordas(fala, passo):
    """Inícios de voz depois de silêncio e fins de voz antes de silêncio."""
    minimo = int(SILENCIO / passo)
    inicios, fins = [], []
    sil = minimo  # começo do áudio conta como silêncio
    ultimo_fim = None
    for k, f in enumerate(fala):
        if f:
            if sil >= minimo:
                inicios.append(k * passo)
                if ultimo_fim is not None:
                    fins.append(ultimo_fim)
            sil = 0
            ultimo_fim = (k + 1) * passo
        else:
            sil += 1
    if ultimo_fim is not None:
        fins.append(ultimo_fim)
    return inicios, fins


def perto(lista, t):
    m = min(lista, key=lambda v: abs(v - t)) if lista else None
    return m if m is not None and abs(m - t) <= JANELA else None


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    audio, entrada = sys.argv[1], sys.argv[2]
    saida = sys.argv[3] if len(sys.argv) > 3 else entrada
    ps = json.load(open(entrada, encoding='utf-8'))
    inicios, fins = bordas(*envelope(audio))

    # trechos: palavras entre pontuações
    trechos, atual = [], []
    for k, p in enumerate(ps):
        atual.append(k)
        if p['t'][-1] in ',.;:?!' or k == len(ps) - 1:
            trechos.append(atual)
            atual = []

    ajustados, maior = 0, 0.0
    for tr in trechos:
        a, b = tr[0], tr[-1]
        i0, f0 = ps[a]['i'], ps[b]['f']
        i1 = perto(inicios, i0) or i0
        f1 = perto(fins, f0) or f0
        if f1 - i1 < 0.15 or (i1 == i0 and f1 == f0):
            continue
        maior = max(maior, abs(i1 - i0), abs(f1 - f0))
        escala = (f1 - i1) / max(0.05, f0 - i0)
        for k in tr:
            ps[k]['i'] = round(i1 + (ps[k]['i'] - i0) * escala, 3)
            ps[k]['f'] = round(i1 + (ps[k]['f'] - i0) * escala, 3)
        ajustados += 1
    # nenhuma palavra pode começar antes da anterior terminar
    for k in range(1, len(ps)):
        if ps[k]['i'] < ps[k - 1]['f']:
            ps[k]['i'] = ps[k - 1]['f']
        if ps[k]['f'] < ps[k]['i']:
            ps[k]['f'] = ps[k]['i'] + 0.05
    json.dump(ps, open(saida, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(f'{ajustados}/{len(trechos)} trechos ajustados pelo som; maior correção {maior:.2f} s; salvo em {saida}')


if __name__ == '__main__':
    main()
