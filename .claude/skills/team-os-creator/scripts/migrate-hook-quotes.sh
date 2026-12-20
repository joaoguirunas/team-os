#!/usr/bin/env bash
# migrate-hook-quotes.sh — corrige o `command:` de hook no frontmatter dos agentes:
#   command: "$CLAUDE_PROJECT_DIR/.claude/hooks/x.sh"
#   → command: "\"$CLAUDE_PROJECT_DIR\"/.claude/hooks/x.sh"
# O harness roda o hook via `sh -c`; sem aspas, espaço ou "|" no caminho do projeto
# (ex.: "0 | Centro de Treinamento") quebram o comando (exit 127) e o hook nunca roda.
#
# Idempotente: rodar duas vezes não muda nada. --dry-run mostra o diff e não grava.
#
# Usage: migrate-hook-quotes.sh [--dir <.claude/agents>] [--dry-run] [<agente>...]
#   --dir      diretório dos agentes (default: <git root>/.claude/agents)
#   --dry-run  imprime `diff -u` por agente, sem gravar
#   <agente>   nomes (sem .md) para migrar só alguns; sem args = todos
#
# Bash 3.2 / macOS — sem mapfile, sem declare -A, sem grep -P.

set -u

ROOT="$(git rev-parse --show-toplevel 2>/dev/null || pwd)"
DIR="$ROOT/.claude/agents"
DRY=0
ONLY=""

while [ $# -gt 0 ]; do
  case "$1" in
    --dir)     [ $# -ge 2 ] || { echo "⛔ --dir exige um valor" >&2; exit 2; }; DIR="$2"; shift 2 ;;
    --dry-run) DRY=1; shift ;;
    -h|--help) sed -n '2,15p' "$0"; exit 0 ;;
    --*)       echo "⛔ flag desconhecida: $1" >&2; exit 2 ;;
    *)         ONLY="$ONLY ${1%.md}"; shift ;;
  esac
done

[ -d "$DIR" ] || { echo "⛔ diretório de agentes não existe: $DIR" >&2; exit 1; }

TMP="$(mktemp -d "${TMPDIR:-/tmp}/migrate-hook-quotes.XXXXXX")" || exit 1
trap 'rm -rf "$TMP"' EXIT

changed=0; same=0; failed=0
for f in "$DIR"/*.md; do
  [ -f "$f" ] || continue
  name="$(basename "$f" .md)"
  if [ -n "$ONLY" ]; then
    case " $ONLY " in *" $name "*) ;; *) continue ;; esac
  fi
  # só linhas `command:` (com ou sem aspas YAML) cujo valor começa com $CLAUDE_PROJECT_DIR/ sem aspas internas
  sed -E \
    -e 's#^([[:space:]]*command:[[:space:]]*)"\$\{CLAUDE_PROJECT_DIR\}/#\1"\\"${CLAUDE_PROJECT_DIR}\\"/#' \
    -e 's#^([[:space:]]*command:[[:space:]]*)"\$CLAUDE_PROJECT_DIR/#\1"\\"$CLAUDE_PROJECT_DIR\\"/#' \
    "$f" > "$TMP/new.md" || { failed=$((failed + 1)); continue; }
  if cmp -s "$f" "$TMP/new.md"; then
    same=$((same + 1)); continue
  fi
  changed=$((changed + 1))
  if [ $DRY -eq 1 ]; then
    echo "── $name (dry-run) ──"
    diff -u "$f" "$TMP/new.md" | sed '1,2d'
  else
    cp "$TMP/new.md" "$f"
    echo "✓ $name — aspas do hook corrigidas"
  fi
done

echo ""
echo "HOOK_QUOTES_MIGRATE: ${changed} alterado(s) · ${same} já ok · ${failed} falha(s)$([ $DRY -eq 1 ] && printf ' · dry-run (nada gravado)')"
[ $failed -eq 0 ] || exit 1
exit 0
