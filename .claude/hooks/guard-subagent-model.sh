#!/usr/bin/env bash
# .claude/hooks/guard-subagent-model.sh
# PreToolUse hook (matcher "Agent|Task") — evita `fork` em sessão Opus.
#
# Por quê: o subagente `fork` sempre usa o modelo da sessão. Em sessão Opus, cada fork custa Opus.
# Um general-purpose (com prompt por caminho) cai em Sonnet via env.CLAUDE_CODE_SUBAGENT_MODEL.
#
# Regra: subagent_type = "fork" E modelo da sessão (último assistant do transcript) contém "opus"
#        → bloqueia 1 vez por sessão (exit 2) com a correção pronta. A 2ª tentativa passa (decisão consciente).
#   TEAM_OS_MODEL_GUARD=0 desliga.
# Fail-open: JSON inválido, sem transcript, sem python3 → exit 0. bash 3.2-safe.

[ "${TEAM_OS_MODEL_GUARD:-1}" = "0" ] && exit 0
command -v python3 >/dev/null 2>&1 || exit 0

INPUT=$(cat)
RESULT=$(printf '%s' "$INPUT" | GSM_STATE="${TMPDIR:-/tmp}" python3 -c '
import json, os, sys
try:
    d = json.load(sys.stdin)
except Exception:
    print("OK"); sys.exit(0)
ti = d.get("tool_input") if isinstance(d.get("tool_input"), dict) else {}
if str(ti.get("subagent_type") or "").strip().lower() != "fork":
    print("OK"); sys.exit(0)
path = d.get("transcript_path") or ""
sid = str(d.get("session_id") or "x")
try:
    size = os.path.getsize(path)
    with open(path, "rb") as f:
        f.seek(max(0, size - 400000))
        data = f.read().decode("utf-8", errors="replace")
except Exception:
    print("OK"); sys.exit(0)
model = ""
for line in reversed(data.splitlines()):
    if "\"model\"" not in line:
        continue
    try:
        m = json.loads(line)
    except Exception:
        continue
    mm = (m.get("message") or {}).get("model")
    if m.get("type") == "assistant" and isinstance(mm, str) and mm and not mm.startswith("<"):
        model = mm; break
if "opus" not in model.lower():
    print("OK"); sys.exit(0)
state = os.path.join(os.environ["GSM_STATE"], "team-os-fork-guard-" + "".join(c for c in sid if c.isalnum() or c in "-_")[:60])
if os.path.exists(state):
    print("OK"); sys.exit(0)
try:
    open(state, "w").write("1")
except Exception:
    pass
print("BLOCK")
' 2>/dev/null)

if [ "$RESULT" = "BLOCK" ]; then
  {
    echo "Aviso de custo (1 vez por sessão): subagent_type=fork herda o modelo da sessão, que está em Opus."
    echo "Alternativa: general-purpose com o prompt por caminho (ver team-os/reference/spawn-prompts.md) e model=\"sonnet\" no spawn."
    echo "Se o fork em Opus é intencional, repita a chamada: a 2ª tentativa passa. TEAM_OS_MODEL_GUARD=0 desliga este aviso."
  } >&2
  exit 2
fi
exit 0
