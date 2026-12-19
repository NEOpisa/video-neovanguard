#!/usr/bin/env bash
# Liga a skill ao Claude Code e ao Codex e confere o que falta no PC. Não instala programas nem sobrescreve nada.
set -euo pipefail
aqui="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
for base in "$HOME/.claude" "${CODEX_HOME:-$HOME/.codex}"; do
  [ -d "$base" ] || continue
  alvo="$base/skills/video-neovanguard"
  if [ -e "$alvo" ] && [ "$(cd "$alvo" && pwd -P)" = "$aqui" ]; then echo "ok     $alvo"
  elif [ -e "$alvo" ] || [ -L "$alvo" ]; then echo "AVISO  $alvo já existe e é outra coisa; não mexi"
  else mkdir -p "$base/skills"; ln -s "$aqui" "$alvo"; echo "ligado $alvo"; fi
done
falta=0
for p in node npm python3 ffmpeg ffprobe whisper-cli; do
  if command -v "$p" >/dev/null; then echo "ok     $p"; else echo "FALTA  $p"; falta=1; fi
done
modelo="$HOME/.local/share/whisper/ggml-small.en.bin"
if [ -f "$modelo" ]; then echo "ok     modelo de voz"; else echo "FALTA  $modelo"; falta=1; fi
if [ "$falta" = 1 ]; then echo "Veja \"Instalar\" no README para o que falta."; else echo "Tudo pronto."; fi
