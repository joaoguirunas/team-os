#!/usr/bin/env bash
# test-hook-paths.sh — prova que os hooks rodam em caminho de projeto com espaço e "|"
# (ex.: "0 | Centro de Treinamento"). O harness do Claude Code executa o `command` via `sh -c`;
# sem aspas em $CLAUDE_PROJECT_DIR isso dá exit 127 e o hook nunca roda.
#
# Cobre: ensure-settings (gera aspas; cada command executado com sh -c; auto-reparo de registro
# antigo; idempotência; --dry-run; --with-env-guard) · migrate-hook-quotes (frontmatter de agentes;
# idempotência) · validate-agent reprova command sem aspas.
# Tudo em pasta temporária. Uso: bash test-hook-paths.sh  (exit 0 = tudo passou). Bash 3.2-safe; precisa de python3.

set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
CT="$(cd "$HERE/../../../.." && pwd)"
ENSURE="$CT/.claude/skills/team-os/scripts/ensure-settings.sh"
MIGRATE="$HERE/migrate-hook-quotes.sh"
VALIDATE="$HERE/validate-agent.sh"

T="$(mktemp -d "${TMPDIR:-/tmp}/hook-paths.XXXXXX")" || exit 1
[ "${TEAM_OS_TEST_KEEP:-0}" = "1" ] && echo "(mantendo $T)" || trap 'rm -rf "$T"' EXIT
PROJ="$T/a | b c/proj"
mkdir -p "$PROJ/.claude/hooks" "$PROJ/.claude/agents"

PASS=0; FAIL=0
ok()  { PASS=$((PASS + 1)); echo "  ✓ $1"; }
bad() { FAIL=$((FAIL + 1)); echo "  ✗ $1"; }
check() { if [ "$1" = "0" ]; then ok "$2"; else bad "$2"; fi; }

# hooks de verdade (copiados do CT) para o sh -c achar o arquivo
cp "$CT"/.claude/hooks/*.sh "$PROJ/.claude/hooks/" 2>/dev/null
cp "$CT/.claude/hooks/block-git-push.sh" "$PROJ/.claude/hooks/" 2>/dev/null

# roda todos os commands de um JSON de settings com sh -c; devolve nº de exit 127 (e de falhas ao localizar)
run_settings_commands() {  # $1 = settings.json
  python3 - "$1" <<'PY' > "$T/cmds.txt"
import json,sys
s=json.load(open(sys.argv[1]))
for ev,es in s.get("hooks",{}).items():
    for e in es:
        for h in e.get("hooks",[]):
            print(h["command"])
PY
  n127=0; total=0
  while IFS= read -r cmd; do
    [ -n "$cmd" ] || continue
    total=$((total + 1))
    CLAUDE_PROJECT_DIR="$PROJ" sh -c "$cmd" </dev/null >/dev/null 2>&1
    [ $? -eq 127 ] && n127=$((n127 + 1))
  done < "$T/cmds.txt"
  echo "$total $n127"
}

echo "ensure-settings"
bash "$ENSURE" --project-dir "$PROJ" --with-env-guard >"$T/o1.txt" 2>&1
check $? "ensure-settings roda no projeto com espaço e |"
grep -q '"command": "\\"\$CLAUDE_PROJECT_DIR\\"/.claude/hooks/' "$PROJ/.claude/settings.json"
check $? "command gerado com aspas"
! grep -qE '"command": "\$CLAUDE_PROJECT_DIR' "$PROJ/.claude/settings.json"
check $? "nenhum command sem aspas"
set -- $(run_settings_commands "$PROJ/.claude/settings.json")
[ "$1" -gt 5 ] && [ "$2" -eq 0 ]
check $? "sh -c de cada command: $1 executados, $2 com exit 127"
cp "$PROJ/.claude/settings.json" "$T/s1.json"
bash "$ENSURE" --project-dir "$PROJ" --with-env-guard >"$T/o2.txt" 2>&1
grep -q 'nada a adicionar' "$T/o2.txt" && cmp -s "$T/s1.json" "$PROJ/.claude/settings.json"
check $? "2ª execução = 0 mudanças"
for hk in guard-subagent-model.sh guard-media-in-memory.sh check-memory-write.sh; do
  grep -q "$hk" "$PROJ/.claude/settings.json"
  check $? "hook novo $hk registrado (1x, idempotente na 2ª execução)"
done
[ "$(grep -c 'check-memory-write.sh' "$PROJ/.claude/settings.json")" = "1" ] && [ "$(grep -c 'context-watch.sh' "$PROJ/.claude/settings.json")" = "3" ]
check $? "context-watch em 3 eventos, check-memory-write em 1 (sem duplicar)"
grep -q '"CLAUDE_CODE_SUBAGENT_MODEL": "sonnet"' "$PROJ/.claude/settings.json" && ! grep -q '"model"' "$PROJ/.claude/settings.json"
check $? "env SUBAGENT_MODEL gravado; padrão keep não grava model"
bash "$ENSURE" --project-dir "$PROJ" --dry-run >"$T/o3.txt" 2>&1
grep -q 'nada a adicionar' "$T/o3.txt"
check $? "--dry-run sem mudanças pendentes"

# auto-reparo de registro antigo
sed -E 's#"command": "\\"\$CLAUDE_PROJECT_DIR\\"/#"command": "$CLAUDE_PROJECT_DIR/#' "$T/s1.json" > "$PROJ/.claude/settings.json"
set -- $(run_settings_commands "$PROJ/.claude/settings.json")
[ "$2" -gt 0 ]
check $? "settings antigo (sem aspas) reproduz exit 127 ($2 de $1)"
bash "$ENSURE" --project-dir "$PROJ" --dry-run >"$T/o4.txt" 2>&1
grep -q 'aspas corrigidas' "$T/o4.txt" && grep -q '\$CLAUDE_PROJECT_DIR/' "$PROJ/.claude/settings.json"
check $? "--dry-run mostra reparo e não grava"
bash "$ENSURE" --project-dir "$PROJ" --with-env-guard >"$T/o5.txt" 2>&1
grep -q '~ hooks.PreToolUse: aspas corrigidas' "$T/o5.txt"
check $? "auto-reparo loga '~ hooks.X: aspas corrigidas'"
set -- $(run_settings_commands "$PROJ/.claude/settings.json")
[ "$2" -eq 0 ]
check $? "após reparo: 0 exit 127"
bash "$ENSURE" --project-dir "$PROJ" --with-env-guard >"$T/o6.txt" 2>&1
grep -q 'nada a adicionar' "$T/o6.txt"
check $? "reparo idempotente (2ª execução = 0 mudanças)"

echo "migrate-hook-quotes (frontmatter)"
for a in dev-one dev-two; do
  cat > "$PROJ/.claude/agents/$a.md" <<EOT
---
name: $a
hooks:
  PreToolUse:
    - matcher: "Bash"
      hooks:
        - type: command
          command: "\$CLAUDE_PROJECT_DIR/.claude/hooks/block-git-push.sh"
---
# X
EOT
done
bash "$MIGRATE" --dir "$PROJ/.claude/agents" --dry-run >"$T/m0.txt" 2>&1
grep -q '2 alterado' "$T/m0.txt" && grep -q 'command: "\$CLAUDE_PROJECT_DIR/' "$PROJ/.claude/agents/dev-one.md"
check $? "--dry-run reporta 2 e não grava"
bash "$MIGRATE" --dir "$PROJ/.claude/agents" >"$T/m1.txt" 2>&1
grep -q '2 alterado' "$T/m1.txt"
check $? "migrate corrige 2 agentes"
bad_cnt=0
for a in dev-one dev-two; do
  cmd="$(grep 'command:' "$PROJ/.claude/agents/$a.md" | sed -E 's/^[[:space:]]*command:[[:space:]]*//')"
  # o valor é uma string YAML entre aspas duplas: desfaz o escape \" para obter o comando de shell
  cmd="$(printf '%s' "$cmd" | python3 -c 'import sys,json;print(json.loads(sys.stdin.read()))')"
  printf '{"tool_input":{"command":"ls"}}' | CLAUDE_PROJECT_DIR="$PROJ" sh -c "$cmd" >/dev/null 2>&1
  [ $? -eq 127 ] && bad_cnt=$((bad_cnt + 1))
done
[ $bad_cnt -eq 0 ]
check $? "sh -c do command de cada agente: 0 exit 127"
bash "$MIGRATE" --dir "$PROJ/.claude/agents" >"$T/m2.txt" 2>&1
grep -q '0 alterado' "$T/m2.txt"
check $? "migrate idempotente (2ª execução = 0 mudanças)"

echo "validate-agent"
# repositório mínimo: validate-agent usa o git root; copia o necessário (sem os 1.3G de .claude)
V="$T/v | repo"
mkdir -p "$V/.claude/skills/team-os-creator" "$V/.claude/hooks" "$V/.claude/agents"
cp "$CT"/.claude/hooks/*.sh "$V/.claude/hooks/"
for d in presets reference scripts; do cp -R "$CT/.claude/skills/team-os-creator/$d" "$V/.claude/skills/team-os-creator/$d"; done
SAMPLE="$CT/.claude/agents/dev-dev-gamma.md"
[ -f "$SAMPLE" ] || SAMPLE="$(ls "$CT"/.claude/agents/*.md | head -1)"
SNAME="$(basename "$SAMPLE" .md)"
cp "$SAMPLE" "$V/.claude/agents/$SNAME.md"
( cd "$V" && git init -q . ) 
( cd "$V" && bash .claude/skills/team-os-creator/scripts/validate-agent.sh "$SNAME" >"$T/v1.txt" 2>&1 )
# (a fixture não leva as skills, então outros erros de "skill inexistente" são esperados; só importa o de aspas)
! grep -q 'sem aspas' "$T/v1.txt"
check $? "agente com aspas não é reprovado por aspas"
sed -E 's#command: "\\"\$CLAUDE_PROJECT_DIR\\"/#command: "$CLAUDE_PROJECT_DIR/#' "$SAMPLE" > "$V/.claude/agents/$SNAME.md"
( cd "$V" && bash .claude/skills/team-os-creator/scripts/validate-agent.sh "$SNAME" >"$T/v2.txt" 2>&1 )
[ $? -ne 0 ] && grep -q 'sem aspas' "$T/v2.txt"
check $? "fixture sem aspas → validate-agent reprova"

echo ""
echo "HOOK_PATHS: ${PASS}/$((PASS + FAIL)) passaram"
[ $FAIL -eq 0 ]
