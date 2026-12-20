#!/usr/bin/env bash
# export-auto-memory.sh — LISTA o que há na auto-memória do Claude Code deste projeto e PROPÕE
# o que poderia virar nota em docs/smart-memory/decisions/. Nunca move, copia nem apaga nada:
# quem aprova item a item é a pessoa; a promoção (se houver) é feita à mão ou pelo lead.
#
# Uso: export-auto-memory.sh [--target <dir>] [--memory-dir <dir>]
#   --target <dir>      raiz do projeto (padrão: git root ou pwd)
#   --memory-dir <dir>  pasta da auto-memória (padrão: ${CLAUDE_CONFIG_DIR:-~/.claude}/projects/<slug>/memory)
#
# Saída KEY=valor:
#   AUTOMEM_DIR=<pasta> · AUTOMEM_STATUS=ok|absent|empty · AUTOMEM_COUNT=<n>
#   AUTOMEM_ITEM=<arquivo>|<type>|<proposta>|<destino>|<descrição>   (um por nota)
#     proposta = promover (feedback/project: decisão ou regra do projeto) | manter (user/reference)
#   AUTOMEM_NOTE=nada foi movido nem apagado
# Bash 3.2-safe. Exit 0 sempre que conseguiu listar; 2 em uso inválido.

set -u
TARGET=""; MEMDIR=""
while [ $# -gt 0 ]; do
  case "$1" in
    --target) TARGET="${2:-}"; shift 2 ;;
    --memory-dir) MEMDIR="${2:-}"; shift 2 ;;
    -h|--help) sed -n 2,16p "$0"; exit 0 ;;
    *) echo "ERROR=uso|argumento desconhecido: $1"; exit 2 ;;
  esac
done
[ -n "$TARGET" ] || TARGET=$(git rev-parse --show-toplevel 2>/dev/null || pwd)
TARGET=$(cd "$TARGET" 2>/dev/null && pwd) || { echo "ERROR=uso|--target inexistente"; exit 2; }
if [ -z "$MEMDIR" ]; then
  slug=$(printf '%s' "$TARGET" | sed 's/[^A-Za-z0-9]/-/g')
  MEMDIR="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/projects/$slug/memory"
fi
echo "AUTOMEM_DIR=$MEMDIR"
if [ ! -d "$MEMDIR" ]; then
  echo "AUTOMEM_STATUS=absent"; echo "AUTOMEM_COUNT=0"; echo "AUTOMEM_NOTE=nada foi movido nem apagado"; exit 0
fi

n=0
for f in "$MEMDIR"/*.md; do
  [ -f "$f" ] || continue
  b=$(basename "$f")
  [ "$b" = "MEMORY.md" ] && continue
  fm() { awk -v k="$1" 'NR==1&&$0!="---"{exit} NR>1&&$0=="---"{exit} index($0,k":")==1{sub(k":[ ]*","");print;exit}' "$f"; }
  type=$(awk 'NR>1&&$0=="---"{exit} /^[ ]*type:/{sub(/^[ ]*type:[ ]*/,"");print;exit}' "$f")
  desc=$(fm description | tr '|' '/')
  name=$(fm name); [ -n "$name" ] || name="${b%.md}"
  case "$type" in
    feedback|project) prop="promover"; dest="docs/smart-memory/decisions/$name.md" ;;
    *) prop="manter"; dest="-" ;;
  esac
  echo "AUTOMEM_ITEM=$b|${type:-?}|$prop|$dest|$desc"
  n=$((n + 1))
done
if [ $n -eq 0 ]; then echo "AUTOMEM_STATUS=empty"; else echo "AUTOMEM_STATUS=ok"; fi
echo "AUTOMEM_COUNT=$n"
echo "AUTOMEM_NOTE=nada foi movido nem apagado"
exit 0
