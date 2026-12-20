#!/usr/bin/env bash
# Liga/desliga o hook global Stop da Ganga (ganga-stop.sh) em ~/.claude (respeita CLAUDE_CONFIG_DIR).
#   bash ganga-hook.sh on|off|status
# Só `*ganga on` instala; `*ganga off` remove (arquivo + registro). Idempotente. Nunca reescreve um
# settings.json inválido (avisa GANGA_HOOK_TODO e não toca). Saída KEY=valor. Exit 0 ok · 1 erro · 2 uso.
set -u
HERE=$(cd "$(dirname "$0")" && pwd)
SRC="$HERE/ganga-stop.sh"
CFG="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
DST="$CFG/hooks/ganga-stop.sh"
SETTINGS="$CFG/settings.json"
if [ -n "${CLAUDE_CONFIG_DIR:-}" ]; then CMD="bash \"$DST\""; else CMD='bash "$HOME/.claude/hooks/ganga-stop.sh"'; fi

edit() {  # $1 = add|remove
  python3 - "$SETTINGS" "$CMD" "$1" <<'PY'
import json, os, shutil, sys
path, cmd, mode = sys.argv[1], sys.argv[2], sys.argv[3]
data = {}
if os.path.exists(path):
    try:
        raw = open(path, encoding="utf-8").read()
        data = json.loads(raw) if raw.strip() else {}
    except Exception:
        print("GANGA_HOOK_TODO=settings.json inválido — não foi tocado"); sys.exit(0)
    if not isinstance(data, dict):
        print("GANGA_HOOK_TODO=settings.json não é um objeto — não foi tocado"); sys.exit(0)
hooks = data.setdefault("hooks", {})
stops = hooks.setdefault("Stop", [])
def mine(h): return "ganga-stop.sh" in str(h.get("command", ""))
has = any(mine(h) for g in stops for h in (g or {}).get("hooks", []))
if mode == "add":
    if has: print("GANGA_HOOK_REGISTERED=already"); sys.exit(0)
    stops.append({"matcher": "", "hooks": [{"type": "command", "command": cmd}]})
else:
    if not has: print("GANGA_HOOK_REGISTERED=0"); sys.exit(0)
    for g in stops:
        g["hooks"] = [h for h in (g or {}).get("hooks", []) if not mine(h)]
    hooks["Stop"] = [g for g in stops if g.get("hooks")]
    if not hooks["Stop"]: del hooks["Stop"]
    if not hooks: del data["hooks"]
if os.path.exists(path): shutil.copy2(path, path + ".bak-ganga")
os.makedirs(os.path.dirname(path), exist_ok=True)
tmp = path + ".tmp-ganga"
with open(tmp, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2, ensure_ascii=False); f.write("\n")
os.replace(tmp, path)
print("GANGA_HOOK_REGISTERED=1" if mode == "add" else "GANGA_HOOK_REGISTERED=0")
PY
}
registered() { [ -f "$SETTINGS" ] && grep -q "ganga-stop.sh" "$SETTINGS" 2>/dev/null; }

case "${1:-status}" in
  on)
    [ -f "$SRC" ] || { echo "ERROR=hook_ausente|$SRC"; exit 1; }
    command -v python3 >/dev/null 2>&1 || { echo "ERROR=python3_ausente"; exit 1; }
    mkdir -p "$CFG/hooks" || { echo "ERROR=sem_permissao|$CFG/hooks"; exit 1; }
    cp "$SRC" "$DST" && chmod +x "$DST"
    echo "GANGA_HOOK=installed"; edit add ;;
  off)
    edit remove; rm -f "$DST"; echo "GANGA_HOOK=removed" ;;
  status)
    if registered && [ -f "$DST" ]; then echo "GANGA_HOOK=on"; else echo "GANGA_HOOK=off"; fi ;;
  *) echo "uso: ganga-hook.sh on|off|status" >&2; exit 2 ;;
esac
exit 0
