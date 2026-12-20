#!/usr/bin/env bash
# .claude/hooks/context-watch.sh
# Aviso de contexto grande / sessão longa. Eventos: UserPromptSubmit, PostToolUse e TaskCompleted
# (registrados no .claude/settings.json pelo ensure-settings.sh). Rodada autônoma longa não tem
# prompt do usuário: por isso PostToolUse e TaskCompleted também.
#
# Por quê: a cada turno o Claude relê TODO o histórico (cache_read). Sessão com 300k de contexto
# gasta 3x mais por turno do que uma com 100k.
#
# Lê o transcript e avisa quando: contexto >= WARN (150k) ou >= HIGH (300k); sessão com mais de 2 dias
# (1º timestamp do transcript); mais de 5 compactações. Cada condição avisa UMA vez por sessão
# (estado em $TMPDIR). Texto factual (sem imperativo); propõe /team-os *handoff + sessão nova, ou /compact.
#   TEAM_OS_CTX_WARN (150000) · TEAM_OS_CTX_HIGH (300000) · TEAM_OS_CTX_AGE_DAYS (2) · TEAM_OS_CTX_COMPACTS (5)
#   TEAM_OS_CTX_WATCH=0 desliga.
#
# NUNCA bloqueia (sempre exit 0) e é fail-open: JSON inválido, sem transcript ou sem python3 → silêncio.
# Saída: UserPromptSubmit/PostToolUse → additionalContext; TaskCompleted → systemMessage. bash 3.2-safe.

[ "${TEAM_OS_CTX_WATCH:-1}" = "0" ] && exit 0
command -v python3 >/dev/null 2>&1 || exit 0

INPUT=$(cat)
num_or() { case "$1" in ''|*[!0-9]*) echo "$2" ;; *) echo "$1" ;; esac; }
WARN=$(num_or "${TEAM_OS_CTX_WARN:-}" 150000)
HIGH=$(num_or "${TEAM_OS_CTX_HIGH:-}" 300000)
AGE=$(num_or "${TEAM_OS_CTX_AGE_DAYS:-}" 2)
CMP=$(num_or "${TEAM_OS_CTX_COMPACTS:-}" 5)
STATE_DIR="${TMPDIR:-/tmp}"

printf '%s' "$INPUT" | CW_WARN="$WARN" CW_HIGH="$HIGH" CW_AGE="$AGE" CW_CMP="$CMP" CW_STATE="$STATE_DIR" python3 -c '
import json, os, sys, time, datetime

try:
    d = json.load(sys.stdin)
    path = d.get("transcript_path") or ""
    sid = str(d.get("session_id") or "x")
    event = str(d.get("hook_event_name") or "UserPromptSubmit")
    warn, high = int(os.environ["CW_WARN"]), int(os.environ["CW_HIGH"])
    max_age, max_cmp = int(os.environ["CW_AGE"]), int(os.environ["CW_CMP"])
    os.path.getsize(path)
except Exception:
    sys.exit(0)

ctx, compacts, first_ts, last_usage = 0, 0, None, None
try:
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            if first_ts is None and "\"timestamp\"" in line:
                try:
                    first_ts = json.loads(line).get("timestamp")
                except Exception:
                    pass
            if "compact_boundary" in line or "\"isCompactSummary\"" in line:
                compacts += 1
            if "\"usage\"" in line:
                last_usage = line
except Exception:
    sys.exit(0)
if last_usage:
    try:
        m = json.loads(last_usage)
        u = (m.get("message") or {}).get("usage")
        if m.get("type") == "assistant" and isinstance(u, dict):
            ctx = int(u.get("input_tokens") or 0) + int(u.get("cache_read_input_tokens") or 0) + int(u.get("cache_creation_input_tokens") or 0)
    except Exception:
        pass

age_days = 0.0
if isinstance(first_ts, str):
    try:
        t = datetime.datetime.fromisoformat(first_ts.replace("Z", "+00:00"))
        age_days = (datetime.datetime.now(datetime.timezone.utc) - t).total_seconds() / 86400.0
    except Exception:
        pass

tags = []
if ctx >= high:
    tags.append("c2")
elif ctx >= warn:
    tags.append("c1")
if age_days > max_age:
    tags.append("age")
if compacts > max_cmp:
    tags.append("cmp")
if not tags:
    sys.exit(0)

state = os.path.join(os.environ["CW_STATE"], "team-os-context-watch-" + "".join(c for c in sid if c.isalnum() or c in "-_")[:60])
fired = set()
try:
    fired = set(open(state).read().split())
except Exception:
    pass
# c2 já cobre c1: se o aviso forte foi dado, o 1o não repete (e vice-versa não se aplica)
if "c2" in fired:
    fired.add("c1")
new = [t for t in tags if t not in fired]
if not new:
    sys.exit(0)
try:
    open(state, "w").write(" ".join(sorted(fired | set(tags))))
except Exception:
    pass

facts = []
if "c1" in new or "c2" in new:
    facts.append("o contexto da sessão está em %dk tokens (cada turno relê todo esse histórico)" % (ctx // 1000))
if "age" in new:
    facts.append("a sessão tem %.1f dias" % age_days)
if "cmp" in new:
    facts.append("a sessão já foi compactada %d vezes" % compacts)
msg = ("Aviso de contexto (team-os): " + "; ".join(facts) + ". "
       "Opções para o usuário: /team-os *handoff e continuar em sessão nova, ou /compact com foco na story ativa e no ledger.")
if event == "TaskCompleted":
    out = {"systemMessage": msg}
else:
    out = {"hookSpecificOutput": {"hookEventName": event, "additionalContext": msg}}
print(json.dumps(out, ensure_ascii=False))
' 2>/dev/null
exit 0
