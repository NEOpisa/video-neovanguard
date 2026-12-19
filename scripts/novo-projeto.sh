#!/usr/bin/env bash
# Cria o projeto de um episódio a partir do modelo da skill.
# Uso: novo-projeto.sh <nome-curto>   →  $VIDEOS_DIR/<nome-curto> (padrão: ~/projetos/videos-neovanguard)
set -euo pipefail
nome="${1:?uso: novo-projeto.sh <nome-curto>}"
destino="${VIDEOS_DIR:-$HOME/projetos/videos-neovanguard}/$nome"
[ -e "$destino" ] && { echo "Já existe: $destino"; exit 1; }
modelo="$(cd "$(dirname "$0")/../assets/modelo" && pwd)"
mkdir -p "$destino"
cp -r "$modelo"/. "$destino"/
mkdir -p "$destino"/{roteiro,entrega,public/dados}
cd "$destino"
nice -n 15 npm ci --no-fund --no-audit >/dev/null
echo "Projeto pronto: $destino"
