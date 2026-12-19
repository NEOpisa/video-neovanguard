#!/usr/bin/env python3
"""Tempo de cada palavra da narração pela API de alinhamento forçado da ElevenLabs.

Uso: alinhar.py <audio> <texto.txt> <saida-palavras.json>

A chave vem de ELEVENLABS_API_KEY ou do arquivo ~/.config/elevenlabs/key (chmod 600).
Nunca imprime a chave. Saída: [{"t": "palavra", "i": inicio_s, "f": fim_s}, ...]
"""
import json, os, subprocess, sys, tempfile

def chave():
    k = os.environ.get('ELEVENLABS_API_KEY', '').strip()
    if k:
        return k
    p = os.path.expanduser('~/.config/elevenlabs/key')
    if os.path.exists(p):
        return open(p).read().strip()
    sys.exit('Sem chave da ElevenLabs: defina ELEVENLABS_API_KEY ou crie ~/.config/elevenlabs/key (chmod 600).')

def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    audio, texto, saida = sys.argv[1:]
    txt = open(texto, encoding='utf-8').read().strip()
    # A chave vai num arquivo de cabeçalho temporário, não na linha de comando (que aparece no ps).
    with tempfile.NamedTemporaryFile('w', delete=False) as h:
        h.write('xi-api-key: ' + chave() + '\n')
        cab = h.name
    os.chmod(cab, 0o600)
    try:
        r = subprocess.run(
            ['curl', '-sS', '--fail-with-body', '-X', 'POST', 'https://api.elevenlabs.io/v1/forced-alignment',
             '-H', '@' + cab, '-F', 'file=@' + audio, '--form-string', 'text=' + txt],
            capture_output=True, text=True)
    finally:
        os.unlink(cab)
    if r.returncode != 0:
        sys.exit('ElevenLabs recusou o alinhamento:\n' + (r.stdout or r.stderr)[:2000])
    d = json.loads(r.stdout)
    palavras = [{'t': w['text'].strip(), 'i': round(w['start'], 3), 'f': round(w['end'], 3)}
                for w in d.get('words', []) if w['text'].strip()]
    json.dump(palavras, open(saida, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(f'{len(palavras)} palavras alinhadas; perda média {d.get("loss")}; salvo em {saida}')

if __name__ == '__main__':
    main()
