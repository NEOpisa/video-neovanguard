# Vídeo Neovanguard

Skill para o **Claude Code** e o **Codex** que transforma uma narração pronta num minidocumentário vertical
(1080×1920) para Reels, TikTok e Shorts.

![Quadros do exemplo](docs/previa.jpg)

- Feed que rola como TikTok, uma informação por tela
- Planos 3D de cinema: moeda, rede, servidores, prédios com letreiro, cofre, cadeado, globo e mais, com a câmera presa à fala
- Recorte de jornal com a manchete real e o traço que corre na hora certa
- Fontes reais em janela de site, que rola até o trecho e grifa na hora da fala, e em terminal
- Moeda com a curva elíptica do Bitcoin, que vira chave, cadeado e hexágono
- Legenda sincronizada palavra por palavra, feita no próprio PC
- Conferência automática antes do render: tempo de tela, legenda, sincronia e quadros

## Instalar

Precisa de Linux, macOS ou Windows com WSL, e de **Node 18+**, **Python 3**, **ffmpeg** e **whisper.cpp**.

| Sistema | Comando |
|---|---|
| Arch | `sudo pacman -S nodejs npm python ffmpeg` e `whisper.cpp` pelo AUR |
| macOS | `brew install node python ffmpeg whisper-cpp` |
| Ubuntu / WSL | `sudo apt install python3 ffmpeg`, Node pelo [site oficial](https://nodejs.org) e [whisper.cpp](https://github.com/ggml-org/whisper.cpp) compilado |

Os planos 3D usam a placa de vídeo (OpenGL 3.3) e preparam sozinhos um ambiente Python na primeira vez.

O programa do whisper precisa responder pelo nome `whisper-cli`. Depois, o modelo de voz em inglês (cerca de 490 MB):

```bash
mkdir -p ~/.local/share/whisper
curl -L -o ~/.local/share/whisper/ggml-small.en.bin \
  https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-small.en.bin
```

Para narração em português, baixe também o `ggml-small.bin` do mesmo lugar.

Por fim, a skill:

```bash
git clone https://github.com/NEOpisa/video-neovanguard.git
cd video-neovanguard
./instalar.sh
```

O `instalar.sh` liga a pasta ao Claude Code e ao Codex e mostra o que ainda falta. Para atualizar: `git pull`.

## Usar

Abra o Claude Code ou o Codex e peça, com o áudio, o texto narrado e as fontes:

> Faz um vídeo com a narração ~/Downloads/narracao.mp3. O texto está em narracao.txt. As fontes são: (links)

O assistente propõe as telas, mostra quadros para você aprovar e entrega o MP4 com as legendas em `.srt`.

## Usar com a sua marca

Nome, slogan e cores ficam num arquivo só do projeto: `src/marca.ts`. Se não mudar, o vídeo termina com "NEOVANGUARD".

## Ver o exemplo sem narração

```bash
VIDEOS_DIR=~/videos scripts/novo-projeto.sh teste
cd ~/videos/teste
python3 <pasta da skill>/scripts/cinema.py .
npx remotion render Episodio exemplo.mp4
```

## Créditos e licenças

Os modelos 3D, o motor de luz e lente, a maior parte dos planos e as texturas de papel são de **João**, da
[3D-model-LIB](https://github.com/joaoinky/3D-model-LIB). Para usá-los fora desta skill, fale com ele.
Mapa do globo: [Natural Earth](https://www.naturalearthdata.com) (domínio público). Letra dos letreiros: Oswald (OFL).

![Planos 3D](docs/catalogo-3d.jpg)

O vídeo é montado com o [Remotion](https://www.remotion.dev/docs/license), gratuito para pessoas e empresas pequenas;
empresas maiores precisam de licença. Use só narração e fontes que você tem direito de usar.
