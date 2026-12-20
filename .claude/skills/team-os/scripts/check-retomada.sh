#!/usr/bin/env bash
# check-retomada.sh — valida docs/smart-memory/RETOMADA.md
# Uso: check-retomada.sh [arquivo]   (padrão: <projeto>/docs/smart-memory/RETOMADA.md)
# Regras: existe · até 60 linhas · 6 seções fixas (## ...) · linha "Atualizado: AAAA-MM-DD".
# Saída: RETOMADA_OK ou RETOMADA_FALHA: <motivos>; exit 0 / 1.
set -u
F="${1:-${CLAUDE_PROJECT_DIR:-$(git rev-parse --show-toplevel 2>/dev/null || pwd)}/docs/smart-memory/RETOMADA.md}"
[ -f "$F" ] || { echo "RETOMADA_FALHA: arquivo não existe ($F)"; exit 1; }
ERR=""
N=$(wc -l < "$F" | tr -d ' ')
[ "$N" -le 60 ] || ERR="$ERR; $N linhas (máx 60)"
for sec in "Estado" "Stories ativas" "Decisões vigentes" "Próximos 3 passos" "Não reler" "Conta nova em 1 passo"; do
  grep -qx "## $sec" "$F" || ERR="$ERR; falta a seção '## $sec'"
done
grep -Eq '^Atualizado: [0-9]{4}-[0-9]{2}-[0-9]{2}$' "$F" || ERR="$ERR; falta 'Atualizado: AAAA-MM-DD'"
if [ -n "$ERR" ]; then echo "RETOMADA_FALHA:${ERR#;}"; exit 1; fi
echo "RETOMADA_OK ($N linhas)"
