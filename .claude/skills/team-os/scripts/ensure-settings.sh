#!/bin/bash
# ensure-settings.sh — team-os
# Garante as chaves mínimas de Agent Teams no .claude/settings.json do PROJETO.
# Idempotente: SÓ ADICIONA o que falta — nunca duplica, nunca remove, nunca
# sobrescreve valor existente (divergência vira aviso). Sempre valida o JSON final.
#
# Garante:
#   env.CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS = "1"
#   env.CLAUDE_CODE_SUBAGENT_MODEL = "sonnet" (só se ausente; subagente sem model explícito não herda Opus)
#   worktree.bgIsolation = "none"
#   subagentPromptCacheTtl = "1h"
#   hooks.PreToolUse  → block-worktree.sh (matchers "Agent|Task|EnterWorktree" e "Bash")
#   hooks.PreToolUse  → guard-smart-memory-read.sh (matcher "Read|Grep|Glob|Bash": _archive/, pasta inteira, orçamento L2;
#                       registro antigo com matcher "Read|Bash" é migrado — única outra exceção a "nunca sobrescreve")
#   hooks.PreToolUse  → guard-message-size.sh (matcher "SendMessage": mensagem curta; [handoff] até 60 linhas)
#   hooks.PreToolUse  → guard-subagent-model.sh (matcher "Agent|Task": fork em sessão Opus → aviso 1 vez)
#   hooks.PreToolUse  → guard-media-in-memory.sh (matcher "Write|Bash": mídia/zip não vai para docs/smart-memory/)
#   hooks.TaskCompleted → check-memory-write.sh (lembra de gravar nota no _inbox/DIGEST; 1 bloqueio por task)
#   hooks.UserPromptSubmit/PostToolUse/TaskCompleted → context-watch.sh (avisa contexto >150k/300k, sessão velha; nunca bloqueia)
#   hooks.TaskCreated → task-quality.sh (rejeita task vaga)
#   hooks.TaskCompleted → check-story-progress.sh (story só fecha com evidência)
#   Comando sempre com aspas: "$CLAUDE_PROJECT_DIR"/.claude/hooks/x.sh. Registro antigo sem aspas é
#   reescrito (auto-reparo; única exceção a "nunca sobrescreve"; log "~ hooks.<evento>: aspas corrigidas").
#
# Opcional (só com --with-env-guard, isto é, com OK do usuário — nunca por padrão):
#   hooks.PreToolUse  → guard-env-files.sh (matcher "Edit|Write|MultiEdit": bloqueia .env e lockfile)
#   Sem a flag nada é adicionado nem removido: um registro já existente é mantido.
#
# Uso:
#   bash ensure-settings.sh                     # aplica na raiz do projeto (CLAUDE_PROJECT_DIR ou cwd)
#   bash ensure-settings.sh --dry-run           # mostra o merge sem gravar nada
#   bash ensure-settings.sh --project-dir <p>   # projeto explícito (combinável com --dry-run)
#   bash ensure-settings.sh --with-env-guard    # registra também o hook opcional guard-env-files.sh
#   bash ensure-settings.sh --session-model sonnet|opusplan|keep   # modelo padrão da sessão: grava "model"
#                                               # SÓ se ausente (padrão keep = não grava nada; nunca sobrescreve)
#
# Compatível com bash 3.2 (macOS). Requer python3 para o merge de JSON.
set -eu

DRY_RUN=0
WITH_ENV_GUARD=0
SESSION_MODEL=keep
PROJECT_DIR="${CLAUDE_PROJECT_DIR:-$(pwd)}"

while [ $# -gt 0 ]; do
  case "$1" in
    --dry-run) DRY_RUN=1 ;;
    --with-env-guard) WITH_ENV_GUARD=1 ;;
    --session-model)
      shift
      [ $# -gt 0 ] || { echo "⛔ --session-model requer sonnet|opusplan|keep" >&2; exit 1; }
      case "$1" in sonnet|opusplan|keep) SESSION_MODEL="$1" ;; *) echo "⛔ --session-model inválido: $1 (use sonnet|opusplan|keep)" >&2; exit 1 ;; esac
      ;;
    --project-dir)
      shift
      [ $# -gt 0 ] || { echo "⛔ --project-dir requer um path" >&2; exit 1; }
      PROJECT_DIR="$1"
      ;;
    -h|--help)
      sed -n '2,32p' "$0"; exit 0 ;;
    *) echo "⛔ argumento desconhecido: $1 (use --dry-run | --project-dir <p> | --with-env-guard | --session-model <m>)" >&2; exit 1 ;;
  esac
  shift
done

[ -d "$PROJECT_DIR" ] || { echo "⛔ projeto não encontrado: $PROJECT_DIR" >&2; exit 1; }
command -v python3 >/dev/null 2>&1 || { echo "⛔ python3 é necessário para o merge de JSON" >&2; exit 1; }

SETTINGS_FILE="$PROJECT_DIR/.claude/settings.json"

# Avisa (sem bloquear) hooks referenciados que ainda não existem no projeto.
for h in block-worktree.sh guard-smart-memory-read.sh guard-message-size.sh guard-subagent-model.sh guard-media-in-memory.sh check-memory-write.sh context-watch.sh task-quality.sh check-story-progress.sh check-social-progress.sh check-proposal-progress.sh check-finance-progress.sh check-legal-progress.sh; do
  if [ ! -f "$PROJECT_DIR/.claude/hooks/$h" ]; then
    echo "⚠ hook ausente no projeto: .claude/hooks/$h — rode /team-os-creator *propagate no CT" >&2
  fi
done
if [ "$WITH_ENV_GUARD" = "1" ] && [ ! -f "$PROJECT_DIR/.claude/hooks/guard-env-files.sh" ]; then
  echo "⚠ hook ausente no projeto: .claude/hooks/guard-env-files.sh — instale com install-to-project.sh --with-env-guard" >&2
fi

ES_DRY_RUN="$DRY_RUN" ES_SESSION_MODEL="$SESSION_MODEL" ES_WITH_ENV_GUARD="$WITH_ENV_GUARD" ES_SETTINGS_FILE="$SETTINGS_FILE" python3 <<'PYEOF'
import copy, json, os, sys

path = os.environ["ES_SETTINGS_FILE"]
dry = os.environ.get("ES_DRY_RUN") == "1"

# --- carregar (ou começar do zero), sem tolerar JSON quebrado ---
existed = os.path.exists(path)
settings = {}
if existed:
    with open(path, "r") as f:
        raw = f.read().strip()
    if raw:
        try:
            settings = json.loads(raw)
        except json.JSONDecodeError as e:
            sys.exit(f"⛔ {path} não é JSON válido ({e}) — corrija antes de rodar o ensure-settings")
    if not isinstance(settings, dict):
        sys.exit(f"⛔ {path}: o topo do JSON não é um objeto")

before = copy.deepcopy(settings)
changes, warnings = [], []

def ensure_object(container, key, label):
    """Garante que container[key] é um dict; recusa a mexer se for outro tipo."""
    if key not in container:
        container[key] = {}
        return container[key]
    if not isinstance(container[key], dict):
        warnings.append(f"~ {label} existe mas não é objeto — deixado intacto (corrija manualmente)")
        return None
    return container[key]

def ensure_scalar(container, key, value, label):
    """Adiciona se falta; se existe com outro valor, NÃO sobrescreve (só avisa)."""
    if container is None:
        return
    if key not in container:
        container[key] = value
        changes.append(f"+ {label} = {json.dumps(value)}")
    elif container[key] != value:
        warnings.append(
            f"~ {label} já existe com valor {json.dumps(container[key])} "
            f"(mantido; o team-os espera {json.dumps(value)})"
        )

# --- chaves escalares ---
env = ensure_object(settings, "env", "env")
ensure_scalar(env, "CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS", "1", "env.CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS")
# Subagente sem `model` explícito cai em Sonnet (não herda Opus da sessão). Só se ausente; valor existente é mantido.
ensure_scalar(env, "CLAUDE_CODE_SUBAGENT_MODEL", "sonnet", "env.CLAUDE_CODE_SUBAGENT_MODEL")

wt = ensure_object(settings, "worktree", "worktree")
ensure_scalar(wt, "bgIsolation", "none", "worktree.bgIsolation")

ensure_scalar(settings, "subagentPromptCacheTtl", "1h", "subagentPromptCacheTtl")

# Modelo padrão da sessão (opt-in, --session-model): grava só se "model" ausente; existente é mantido e avisado.
sm = os.environ.get("ES_SESSION_MODEL", "keep")
if sm in ("sonnet", "opusplan"):
    ensure_scalar(settings, "model", sm, "model")

# --- hooks ---
hooks = ensure_object(settings, "hooks", "hooks")

# Auto-reparo (única exceção a "nunca sobrescreve"): registro antigo cujo command começa com
# $CLAUDE_PROJECT_DIR/ sem aspas nunca rodou em caminho com espaço/"|" (sh -c → exit 127).
if hooks is not None:
    for ev, entries in hooks.items():
        if not isinstance(entries, list):
            continue
        fixed = False
        for entry in entries:
            if not isinstance(entry, dict):
                continue
            for h in entry.get("hooks", []) or []:
                if not isinstance(h, dict):
                    continue
                c = h.get("command")
                if isinstance(c, str) and c.startswith("$CLAUDE_PROJECT_DIR/"):
                    h["command"] = '"$CLAUDE_PROJECT_DIR"/' + c[len("$CLAUDE_PROJECT_DIR/"):]
                    fixed = True
                elif isinstance(c, str) and c.startswith("${CLAUDE_PROJECT_DIR}/"):
                    h["command"] = '"${CLAUDE_PROJECT_DIR}"/' + c[len("${CLAUDE_PROJECT_DIR}/"):]
                    fixed = True
        if fixed:
            changes.append(f"~ hooks.{ev}: aspas corrigidas")

# Auto-reparo 2: o guard de leitura nasceu com matcher "Read|Bash"; agora também vê Grep e Glob.
# Só migra o registro que contém SOMENTE o guard (não mexe em entrada mista do usuário).
GUARD_READ = "guard-smart-memory-read.sh"
GUARD_READ_MATCHER = "Read|Grep|Glob|Bash"
if hooks is not None and isinstance(hooks.get("PreToolUse"), list):
    for entry in hooks["PreToolUse"]:
        if not isinstance(entry, dict) or entry.get("matcher") != "Read|Bash":
            continue
        hs = [h for h in (entry.get("hooks") or []) if isinstance(h, dict)]
        if hs and all(GUARD_READ in str(h.get("command", "")) for h in hs):
            entry["matcher"] = GUARD_READ_MATCHER
            changes.append(f"~ hooks.PreToolUse: matcher do {GUARD_READ} Read|Bash → {GUARD_READ_MATCHER}")

def hook_present(event, script_name, matcher=None):
    """True se algum registro do evento (opcionalmente com o matcher dado) já chama o script."""
    if hooks is None:
        return True  # hooks corrompido: não mexer
    entries = hooks.get(event)
    if not isinstance(entries, list):
        return False
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        if matcher is not None and entry.get("matcher") != matcher:
            continue
        for h in entry.get("hooks", []) or []:
            if isinstance(h, dict) and script_name in str(h.get("command", "")):
                return True
    return False

def ensure_hook(event, matcher, script_name, match_on_matcher):
    """Adiciona o registro só se o script ainda não está registrado no evento."""
    if hooks is None:
        return
    if hook_present(event, script_name, matcher if match_on_matcher else None):
        return
    entries = hooks.get(event)
    if entries is None:
        entries = []
        hooks[event] = entries
    if not isinstance(entries, list):
        warnings.append(f"~ hooks.{event} existe mas não é lista — deixado intacto (corrija manualmente)")
        return
    # Aspas obrigatórias: o harness roda via `sh -c`; sem elas, espaço/"|" no caminho do projeto dão exit 127.
    command = f'"$CLAUDE_PROJECT_DIR"/.claude/hooks/{script_name}'
    entries.append({"matcher": matcher, "hooks": [{"type": "command", "command": command}]})
    label = matcher if matcher else "(sem matcher)"
    changes.append(f"+ hooks.{event} [{label}] → {script_name}")

# PreToolUse: o mesmo script em dois matchers distintos → deduplicar POR matcher.
ensure_hook("PreToolUse", "Agent|Task|EnterWorktree", "block-worktree.sh", match_on_matcher=True)
ensure_hook("PreToolUse", "Bash", "block-worktree.sh", match_on_matcher=True)
# Economia de tokens como freio (buscar em vez de ler; mensagem curta).
ensure_hook("PreToolUse", GUARD_READ_MATCHER, GUARD_READ, match_on_matcher=False)
ensure_hook("PreToolUse", "SendMessage", "guard-message-size.sh", match_on_matcher=False)
ensure_hook("PreToolUse", "Agent|Task", "guard-subagent-model.sh", match_on_matcher=False)
# Mídia fora da smart-memory (Write|Bash).
ensure_hook("PreToolUse", "Write|Bash", "guard-media-in-memory.sh", match_on_matcher=False)
# Aviso de contexto grande (UserPromptSubmit): nunca bloqueia; propõe /compact ou sessão nova.
ensure_hook("UserPromptSubmit", "", "context-watch.sh", match_on_matcher=False)
ensure_hook("PostToolUse", "", "context-watch.sh", match_on_matcher=False)
ensure_hook("TaskCompleted", "", "context-watch.sh", match_on_matcher=False)
# Eventos de task: basta o script estar registrado no evento (qualquer matcher).
ensure_hook("TaskCreated", "", "task-quality.sh", match_on_matcher=False)
ensure_hook("TaskCompleted", "", "check-story-progress.sh", match_on_matcher=False)
ensure_hook("TaskCompleted", "", "check-social-progress.sh", match_on_matcher=False)
ensure_hook("TaskCompleted", "", "check-proposal-progress.sh", match_on_matcher=False)
ensure_hook("TaskCompleted", "", "check-finance-progress.sh", match_on_matcher=False)
ensure_hook("TaskCompleted", "", "check-legal-progress.sh", match_on_matcher=False)
# Lembrete de gravar na smart-memory ao fechar task de teammate (1 bloqueio por task).
ensure_hook("TaskCompleted", "", "check-memory-write.sh", match_on_matcher=False)
# Opcional (OK do usuário): bloquear escrita em .env e lockfile. Nunca entra por padrão.
if os.environ.get("ES_WITH_ENV_GUARD") == "1":
    ensure_hook("PreToolUse", "Edit|Write|MultiEdit", "guard-env-files.sh", match_on_matcher=False)

# --- validação final (sempre) ---
final_text = json.dumps(settings, indent=2, ensure_ascii=False) + "\n"
json.loads(final_text)  # se isto falhar, nada é gravado

# --- relatório ---
if changes:
    print(f"{'[dry-run] ' if dry else ''}mudanças em {path}:")
    for c in changes:
        print(f"  {c}")
else:
    print(f"✓ {path} já contém tudo — nada a adicionar")

for w in warnings:
    print(f"  {w}")

if dry:
    print("--- resultado do merge (NÃO gravado) ---")
    sys.stdout.write(final_text)
    sys.exit(0)

if changes or not existed:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        f.write(final_text)
    os.replace(tmp, path)
    print(f"✓ gravado: {path}")
PYEOF
