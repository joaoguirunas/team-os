#!/usr/bin/env bash
# .claude/hooks/lib/progress-common.sh
# Parte comum dos 5 gates de TaskCompleted (check-story|social|proposal|finance|legal-progress.sh).
# NÃO é um hook (não é registrado no settings.json): é lida com `.` pelos 5 hooks, que ficam só
# com a regra própria de cada um. Mudar aqui muda os 5 de uma vez — rode scripts/test-hooks.sh.
#
# API:
#   progress_init                 lê o payload do stdin em $INPUT; sem python3 → exit 0 (defensivo)
#   progress_py '<corpo python>'  roda o corpo em python3 sobre o payload; o corpo já recebe:
#                                 sys, json, os, re, glob · data (payload) · blob (texto da task:
#                                 task_subject, task_description e chaves de fallback) · collect()
#                                 e imprime o veredicto (OK | BLOCK... | MISSING...) em stdout
#   progress_py_failed <hook> <saída>   aviso de falha do python3 (o hook sai 0: nunca quebra o fluxo)
#
# Defensivo: JSON malformado → o prelúdio imprime OK; sem python3 → progress_init sai 0.
# Compatível com bash 3.2.

progress_init() {
  INPUT=$(cat)
  command -v python3 >/dev/null 2>&1 || exit 0
}

PROGRESS_PY_PRELUDE=""
IFS= read -r -d '' PROGRESS_PY_PRELUDE <<'PROGRESS_PY_EOF'
import sys, json, os, re, glob

try:
    data = json.load(sys.stdin)
except Exception:
    print("OK"); sys.exit(0)

KEYS = {"task_subject", "task_description",
        "title", "subject", "name", "description", "body", "content", "details", "prompt"}

def collect(obj, acc):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if isinstance(v, str) and k in KEYS:
                acc.append(v)
            elif isinstance(v, (dict, list)):
                collect(v, acc)
    elif isinstance(obj, list):
        for v in obj:
            collect(v, acc)

texts = []
collect(data, texts)
blob = "\n".join(texts)
PROGRESS_PY_EOF

progress_py() {
  printf '%s' "$INPUT" | python3 -c "${PROGRESS_PY_PRELUDE}
$1" 2>&1
}

progress_py_failed() {
  echo "⚠️ $1: python3 falhou (${2:-sem saída}) — hook não avaliou a task." >&2
}
