#!/usr/bin/env bash
# .claude/hooks/check-memory-write.sh
# TaskCompleted hook — lembrete de gravar na smart-memory ao fechar task de teammate.
# Exit 2 NEGA a conclusão 1 vez por task (stderr vai ao teammate); a 2ª tentativa passa (fail-open).
# Mesmo padrão dos check-*-progress.sh (exit 2 + stderr).
#
# Task NÃO trivial (vem de teammate_name; subject+description >= 80 caracteres) só fecha se, nas últimas
# TEAM_OS_MEM_WINDOW_H horas (default 12), existe:
#   • nota docs/smart-memory/_inbox/<teammate>-*.md com >= 3 linhas de conteúdo, OU
#   • algum DIGEST.md em docs/smart-memory/agents/ alterado.
# Sem teammate_name, task trivial, projeto sem docs/smart-memory/_inbox ou agents → passa.
#   TEAM_OS_MEMORY_GATE=0 desliga.
# Defensivo: JSON inválido / sem python3 → exit 0. bash 3.2-safe.

[ "${TEAM_OS_MEMORY_GATE:-1}" = "0" ] && exit 0
command -v python3 >/dev/null 2>&1 || exit 0

INPUT=$(cat)
RESULT=$(printf '%s' "$INPUT" | CMW_STATE="${TMPDIR:-/tmp}" python3 -c '
import sys, json, os, re, glob, time
try:
    d = json.load(sys.stdin)
except Exception:
    print("OK"); sys.exit(0)
who = d.get("teammate_name")
if not isinstance(who, str) or not who.strip():
    print("OK"); sys.exit(0)
who = who.strip()
text = str(d.get("task_subject") or "") + " " + str(d.get("task_description") or "")
if len(text.strip()) < 80:
    print("OK"); sys.exit(0)
cwd = d.get("cwd") if isinstance(d.get("cwd"), str) else ""
root = cwd if (cwd and os.path.isdir(cwd)) else (os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd())
sm = os.path.join(root, "docs", "smart-memory")
if not os.path.isdir(sm):
    print("OK"); sys.exit(0)
try:
    hours = float(os.environ.get("TEAM_OS_MEMORY_WINDOW_H") or os.environ.get("TEAM_OS_MEM_WINDOW_H") or 12)
except Exception:
    hours = 12.0
cut = time.time() - hours * 3600
def recent(p):
    try:
        return os.path.getmtime(p) >= cut
    except OSError:
        return False
safe = re.sub(r"[^A-Za-z0-9_-]", "", who)
for p in glob.glob(os.path.join(sm, "_inbox", safe + "-*.md")):
    if not recent(p):
        continue
    try:
        n = sum(1 for l in open(p, encoding="utf-8", errors="replace") if l.strip())
    except OSError:
        continue
    if n >= 3:
        print("OK"); sys.exit(0)
for p in glob.glob(os.path.join(sm, "agents", "**", "DIGEST.md"), recursive=True):
    if recent(p):
        print("OK"); sys.exit(0)
# 1 bloqueio por task
tid = str(d.get("task_id") or text[:40]); sid = str(d.get("session_id") or "x")
key = "".join(c for c in (sid + "-" + tid + "-" + safe) if c.isalnum() or c in "-_")[:100]
state = os.path.join(os.environ["CMW_STATE"], "team-os-memory-gate-" + key)
if os.path.exists(state):
    print("OK"); sys.exit(0)
try:
    open(state, "w").write("1")
except Exception:
    pass
print("BLOCK:" + safe)
' 2>/dev/null)

case "$RESULT" in
  BLOCK:*)
    WHO="${RESULT#BLOCK:}"
    {
      echo "Lembrete de memória (1 vez por task): nenhuma nota recente sua na smart-memory."
      echo "Antes de concluir, grave em docs/smart-memory/_inbox/${WHO}-<data>.md (>= 3 linhas: decisão, path alterado, o que falta)"
      echo "ou atualize o DIGEST.md da sua área. Depois conclua a task de novo (a 2ª tentativa passa de qualquer forma)."
    } >&2
    exit 2 ;;
  *) exit 0 ;;
esac
