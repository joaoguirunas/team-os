#!/usr/bin/env bash
# test-teamos-scripts.sh — teste hermético dos scripts de campo da skill team-os
# (por ora: discovery.sh; cresce a cada script novo) e do pipefail do install-to-project.sh.
#
# Tudo acontece numa pasta temporária, com HOME e TMPDIR falsos (como test-propagate.sh). O CT
# real só é lido (os scripts); nenhum projeto de fixture sai da pasta temporária.
#
# Cenários (discovery.sh):
#   · projeto com caminho normal e projeto em "a | b.c[1]" (barra vertical, ponto, colchetes):
#     INDEX/DIGEST/project/BACKLOG criados e ENV_FILES (em tech-stack.md) idêntico nos dois —
#     a regressão do sed "s|^$TARGET/||" que perdia o ENV_FILES em silêncio
#   · .env.example e .env aninhado entram; node_modules/.env fica de fora (prune)
#   · 2ª execução sem flag aborta (rc 2); --repair é idempotente (árvore idêntica), recria só o que
#     falta e não toca em arquivo editado; --force faz backup em _archive/pre-force-<data>/ mesmo
#     com "[" no caminho; --dry-run não escreve; argumentos inválidos → rc 2
#   · passo que falha → rc ≠ 0, mensagem "ERRO: o discovery falhou ao <passo>" em stderr e sem
#     linha DONE (nunca sai 0 depois de falhar)
#   · pipefail presente no discovery.sh e no install-to-project.sh; o sed antigo não volta
#
# Uso: bash test-teamos-scripts.sh   (exit 0 = tudo passou). Bash 3.2-safe (macOS) e Linux.

set -u

SRC_SCRIPTS="$(cd "$(dirname "$0")" && pwd)"
CT="$(cd "$SRC_SCRIPTS/../../../.." && pwd)"
DISC="$CT/.claude/skills/team-os/scripts/discovery.sh"
INST="$SRC_SCRIPTS/install-to-project.sh"
ORIG_TMP="${TMPDIR:-/tmp}"
T="$(mktemp -d "$ORIG_TMP/team-os-test-scripts.XXXXXX")" || exit 1
[ "${TEAM_OS_TEST_KEEP:-0}" = "1" ] && echo "(mantendo $T)" || trap 'rm -rf "$T"' EXIT

export HOME="$T/home"
export TMPDIR="$T/tmp"
export XDG_DATA_HOME="$T/home/.local/share"
export COPYFILE_DISABLE=1
mkdir -p "$HOME" "$TMPDIR"

PASS=0; FAIL=0
ok()   { PASS=$((PASS + 1)); }
bad()  { FAIL=$((FAIL + 1)); echo "  ❌ $*"; }
check() { local d="$1"; shift; if "$@"; then ok; else bad "$d"; fi; }

# disc <prefixo-saída> <args...> → stdout em <prefixo>.out, stderr em <prefixo>.err, rc em $RC
disc() {
  local o="$1"; shift
  bash "$DISC" "$@" > "$o.out" 2> "$o.err"; RC=$?
}
# treesum <pasta> → soma de cada arquivo (caminho relativo + cksum): igual = árvore igual
treesum() {
  ( cd "$1" && find . -type f | LC_ALL=C sort | while IFS= read -r f; do printf '%s ' "$f"; cksum < "$f"; done )
}
env_of() { grep -o 'encontrado: [^)]*' "$1/docs/smart-memory/project/tech-stack.md" | head -1; }

# Fixture de projeto: agente com a linha de área, .env.example, .env aninhado, .env em node_modules
mkproj() {
  local d="$1"
  mkdir -p "$d/.claude/agents" "$d/sub" "$d/node_modules/pkg" "$d/src/app"
  printf '%s\n' '---' 'name: dev-fake' '---' '# Fake' \
    '**Área na smart-memory:** `docs/smart-memory/agents/dev/research/`' > "$d/.claude/agents/dev-fake.md"
  printf 'KEY=exemplo\n' > "$d/.env.example"
  printf 'KEY=x\n' > "$d/sub/.env.local"
  printf 'KEY=ignorado\n' > "$d/node_modules/pkg/.env"
  printf '{ "dependencies": { "react": "1" } }\n' > "$d/package.json"
}

# ═══ 1. caminho normal e caminho com "|" "." "[ ]" ═══════════════════════════
echo "── 1. discovery em caminho normal e em 'a | b.c[1]'"
PN="$T/normal"
PW="$T/a | b.c[1]"
mkproj "$PN"; mkproj "$PW"
disc "$T/1n" --target "$PN"; RC_N=$RC
disc "$T/1w" --target "$PW"; RC_W=$RC
for pair in "normal:$PN:$RC_N:1n" "especial:$PW:$RC_W:1w"; do
  label="${pair%%:*}"; rest="${pair#*:}"; P="${rest%%:*}"; rest="${rest#*:}"; R="${rest%%:*}"; o="${rest#*:}"
  SM="$P/docs/smart-memory"
  check "$label: rc=0 ($R)" [ "$R" = "0" ]
  check "$label: stderr vazio" [ ! -s "$T/$o.err" ]
  check "$label: linha DONE" grep -q '^DONE: smart-memory gerada' "$T/$o.out"
  check "$label: INDEX.md" [ -s "$SM/INDEX.md" ]
  check "$label: DIGEST da área declarada pelo agente (dev/research)" [ -s "$SM/agents/dev/research/DIGEST.md" ]
  check "$label: INDEX linka o DIGEST da área" grep -q '\[\[agents/dev/research/DIGEST\]\]' "$SM/INDEX.md"
  check "$label: project/{overview,tech-stack,conventions,architecture,modules}.md" \
    sh -c "cd '$SM/project' && [ -s overview.md ] && [ -s tech-stack.md ] && [ -s conventions.md ] && [ -s architecture.md ] && [ -s modules.md ]"
  check "$label: stories/BACKLOG.md e pastas de stories" \
    sh -c "cd '$SM' && [ -s stories/BACKLOG.md ] && [ -d stories/active ] && [ -d stories/done ] && [ -d _inbox ] && [ -d _archive ]"
  check "$label: ENV_FILES traz .env.example" sh -c "grep -o 'encontrado: [^)]*' '$SM/project/tech-stack.md' | grep -q '\.env\.example'"
  check "$label: ENV_FILES traz o .env aninhado (sub/.env.local)" sh -c "grep -o 'encontrado: [^)]*' '$SM/project/tech-stack.md' | grep -q 'sub/\.env\.local'"
  check "$label: ENV_FILES ignora node_modules" sh -c "! grep -o 'encontrado: [^)]*' '$SM/project/tech-stack.md' | grep -q node_modules"
  check "$label: ENV_FILES em caminho relativo (sem o caminho do projeto)" sh -c "! grep -o 'encontrado: [^)]*' '$SM/project/tech-stack.md' | grep -qF '$P'"
  check "$label: stack detectada (React)" grep -q 'React' "$SM/project/tech-stack.md"
done
check "ENV_FILES do caminho normal não está vazio" [ -n "$(env_of "$PN")" ]
check "ENV_FILES especial == normal (regressão do sed com '|')" [ "$(env_of "$PN")" = "$(env_of "$PW")" ]
check "tech-stack.md sugere o guard de .env (automação ligada ao ENV_FILES)" grep -q 'Bloquear edição de .env' "$PW/docs/smart-memory/project/tech-stack.md"

# ═══ 2. reexecução e --repair ════════════════════════════════════════════════
echo "── 2. 2ª execução aborta; --repair idempotente e cirúrgico"
SMW="$PW/docs/smart-memory"
disc "$T/2a" --target "$PW"
check "sem flag com smart-memory existente: rc=2" [ "$RC" = "2" ]
check "sem flag: mensagem ABORT em stderr" grep -q '^ABORT:' "$T/2a.err"
S0="$(treesum "$PW")"
disc "$T/2b" --target "$PW" --repair
check "--repair: rc=0" [ "$RC" = "0" ]
check "--repair: árvore idêntica (nada sobrescrito)" [ "$(treesum "$PW")" = "$S0" ]
bash "$DISC" --target "$PW" --repair >/dev/null 2>&1
check "--repair 2x: continua idêntica" [ "$(treesum "$PW")" = "$S0" ]
printf '\nlinha minha, editada à mão\n' >> "$SMW/project/overview.md"
S1="$(treesum "$PW")"
rm -f "$SMW/INDEX.md" "$SMW/agents/dev/research/DIGEST.md"
disc "$T/2c" --target "$PW" --repair
check "--repair com arquivos apagados: rc=0" [ "$RC" = "0" ]
check "--repair recria INDEX.md" [ -s "$SMW/INDEX.md" ]
check "--repair recria o DIGEST apagado" [ -s "$SMW/agents/dev/research/DIGEST.md" ]
check "--repair não toca no arquivo editado" grep -q 'linha minha, editada à mão' "$SMW/project/overview.md"
check "--repair: ENV_FILES continua certo após recriar" [ "$(env_of "$PW")" = "$(env_of "$PN")" ]
check "--repair: árvore volta ao estado anterior (INDEX/DIGEST recriados iguais)" [ "$(treesum "$PW")" = "$S1" ]

# ═══ 3. --force (backup) e --dry-run ═════════════════════════════════════════
echo "── 3. --force faz backup; --dry-run não escreve"
disc "$T/3a" --target "$PW" --force
check "--force: rc=0" [ "$RC" = "0" ]
D="$(date +%F)"
check "--force: backup do INDEX.md em _archive/pre-force-$D/ (caminho com '[1]')" [ -s "$SMW/_archive/pre-force-$D/INDEX.md" ]
check "--force: backup do DIGEST da área" [ -s "$SMW/_archive/pre-force-$D/agents/dev/research/DIGEST.md" ]
check "--force: backup com caminho relativo certo (project/overview.md, editado à mão antes)" grep -q 'linha minha, editada à mão' "$SMW/_archive/pre-force-$D/project/overview.md"
PD="$T/dry | run"; mkproj "$PD"
disc "$T/3b" --target "$PD" --dry-run
check "--dry-run: rc=0" [ "$RC" = "0" ]
check "--dry-run: não cria docs/smart-memory" [ ! -e "$PD/docs" ]
check "--dry-run: mostra o relatório" grep -q -- '--- DRY-RUN ---' "$T/3b.out"

# ═══ 4. passo que falha → rc ≠ 0 e mensagem clara ════════════════════════════
echo "── 4. falha de passo: exit ≠ 0, mensagem do passo, sem DONE"
PF="$T/falha | passo"; mkproj "$PF"
mkdir -p "$PF/docs/smart-memory"; : > "$PF/docs/smart-memory/project"      # arquivo onde deveria haver pasta
disc "$T/4a" --target "$PF" --repair
check "mkdir impossível: rc ≠ 0 ($RC)" [ "$RC" != "0" ]
check "mkdir impossível: stderr diz 'ERRO: o discovery falhou ao criar a estrutura de pastas'" grep -q 'ERRO: o discovery falhou ao criar a estrutura de pastas' "$T/4a.err"
check "mkdir impossível: sem linha DONE no stdout" sh -c "! grep -q '^DONE:' '$T/4a.out'"
PG="$T/falha2"; mkproj "$PG"
disc "$T/4b0" --target "$PG"            # gera tudo
rm -rf "$PG/docs/smart-memory/INDEX.md"; mkdir -p "$PG/docs/smart-memory/INDEX.md"   # pasta no lugar do arquivo
disc "$T/4b" --target "$PG" --force
check "backup impossível (arquivo é pasta) com --force: rc ≠ 0 ($RC)" [ "$RC" != "0" ]
check "backup impossível: stderr diz 'ERRO: o discovery falhou ao fazer o backup'" grep -q 'ERRO: o discovery falhou ao fazer o backup' "$T/4b.err"
check "backup impossível: sem linha DONE" sh -c "! grep -q '^DONE:' '$T/4b.out'"
disc "$T/4c" --target "$T/nao existe | aqui"
check "target inexistente: rc=2" [ "$RC" = "2" ]
disc "$T/4d" --target
check "--target sem valor: rc=2" [ "$RC" = "2" ]
disc "$T/4e" --target "$PN" --force --repair
check "--force + --repair: rc=2" [ "$RC" = "2" ]

# ═══ 5. pipefail e regressão estática ════════════════════════════════════════
echo "── 5. pipefail nos scripts de campo; sed antigo não volta"
check "discovery.sh tem 'set -o pipefail'" grep -q '^set -o pipefail' "$DISC"
check "install-to-project.sh tem 'set -o pipefail'" grep -q '^set -o pipefail' "$INST"
check "discovery.sh sem sed com \$TARGET/\$SM interpolado" sh -c "! grep -v '^[[:space:]]*#' '$DISC' | grep -E 'sed[^#]*[$](\\{)?(TARGET|SM)([^A-Za-z_]|$)'"
check "discovery.sh: bash -n" bash -n "$DISC"
check "install-to-project.sh: bash -n" bash -n "$INST"
# install em destino com '|' no nome: roda de ponta a ponta (dry-run) sem erro
PI="$T/inst | b.c[1]"; mkdir -p "$PI/.claude/agents"; cp "$CT/.claude/agents/dev-architect.md" "$PI/.claude/agents/"
bash "$INST" --source "$CT" --target "$PI" --match-target-squads --dry-run > "$T/5i.out" 2>&1; RC=$?
check "install --dry-run em 'inst | b.c[1]': rc=0 ($RC)" [ "$RC" = "0" ]
check "install --dry-run: STATUS=done" grep -q '^STATUS=done' "$T/5i.out"
check "install --dry-run: não escreveu no destino" [ ! -e "$PI/.team-os" ]

# ═══ 5b. RETOMADA.md: molde do discovery + validador ═════════════════════════
echo "── 5b. RETOMADA.md (molde e check-retomada.sh)"
CHK="$CT/.claude/skills/team-os/scripts/check-retomada.sh"
PR="$T/retomada-proj"; mkproj "$PR"
disc "$T/5r1" --target "$PR"
check "discovery cria RETOMADA.md" [ -f "$PR/docs/smart-memory/RETOMADA.md" ]
bash "$CHK" "$PR/docs/smart-memory/RETOMADA.md" > "$T/5r1.chk" 2>&1; RC=$?
check "o molde passa no validador (rc=0, $RC)" [ "$RC" = "0" ]
printf 'meu conteudo\n' > "$PR/docs/smart-memory/RETOMADA.md"
disc "$T/5r2" --target "$PR" --repair
check "--repair não sobrescreve RETOMADA.md" grep -q '^meu conteudo' "$PR/docs/smart-memory/RETOMADA.md"
rm "$PR/docs/smart-memory/RETOMADA.md"
disc "$T/5r3" --target "$PR" --repair
check "--repair recria RETOMADA.md se faltar" [ -f "$PR/docs/smart-memory/RETOMADA.md" ]
cp "$PR/docs/smart-memory/RETOMADA.md" "$T/ret-ok.md"
bash "$CHK" "$T/ret-ok.md" >/dev/null 2>&1; check "validador aceita arquivo válido" [ "$?" = "0" ]
{ cat "$T/ret-ok.md"; for i in $(seq 1 60); do echo "linha $i"; done; } > "$T/ret-long.md"
bash "$CHK" "$T/ret-long.md" > "$T/ret-long.out" 2>&1; RC=$?
check "validador recusa >60 linhas (rc=1, $RC)" [ "$RC" = "1" ]
check "mensagem cita as linhas" grep -q 'máx 60' "$T/ret-long.out"
grep -v '^## Não reler' "$T/ret-ok.md" > "$T/ret-nosec.md"
bash "$CHK" "$T/ret-nosec.md" > "$T/ret-nosec.out" 2>&1; RC=$?
check "validador recusa seção faltando (rc=1, $RC)" [ "$RC" = "1" ]
check "mensagem cita a seção" grep -q 'Não reler' "$T/ret-nosec.out"
grep -v '^Atualizado:' "$T/ret-ok.md" > "$T/ret-nodate.md"
bash "$CHK" "$T/ret-nodate.md" >/dev/null 2>&1; check "validador recusa sem data" [ "$?" = "1" ]
bash "$CHK" "$T/nao-existe.md" >/dev/null 2>&1; check "validador recusa arquivo inexistente" [ "$?" = "1" ]
check "check-retomada.sh: bash -n" bash -n "$CHK"

# ═══ 5c. weigh-memory.sh — saúde da memória (M11) ═══════════════════════════
echo "── 5c. weigh-memory.sh: saúde da memória (DIGEST vazio, inbox velho, mídia, RETOMADA)"
WEIGH="$CT/.claude/skills/team-os/scripts/weigh-memory.sh"
HP="$T/health"; HS="$HP/docs/smart-memory"
mkdir -p "$HS/agents/dev/a" "$HS/agents/dev/b" "$HS/agents/dev/c" "$HS/_inbox" "$HS/_archive"
printf -- '---\nkind: digest\n---\n# DIGEST a\n\n## Core\n- [2026-01-01] Área criada pelo discovery — sem fatos registrados ainda.\n<!-- - exemplo -->\n' > "$HS/agents/dev/a/DIGEST.md"
printf -- '---\nkind: digest\n---\n# DIGEST b\n\n## Core\n- [2026-01-01] Fato real da área b.\n' > "$HS/agents/dev/b/DIGEST.md"
printf -- '---\nkind: digest\n---\n# DIGEST c\n\n## Core\n- [2026-01-01] Fato real da área c.\n' > "$HS/agents/dev/c/DIGEST.md"
echo nota > "$HS/agents/dev/c/nota.md"
touch -t 202001010000 "$HS/agents/dev/c/DIGEST.md"          # DIGEST muito mais velho que a nota -> área velha
for i in 1 2 3 4 5 6; do echo x > "$HS/_inbox/n$i.md"; done
touch -t 202001010000 "$HS/_inbox/n1.md" "$HS/_inbox/n2.md"  # 2 notas velhas
head -c 3000 /dev/zero > "$HS/_inbox/anexo.dat"             # "mídia" = qualquer não-.md
printf 'x\n' > "$HS/_archive/pesado.dat"                     # _archive/ não conta como mídia
printf '# R\n\nAtualizado: 2020-01-01\n' > "$HS/RETOMADA.md"
WO="$(bash "$WEIGH" --quiet --target "$HP" 2>&1)"
wv() { printf '%s\n' "$WO" | grep -m1 "^$1=" | sed "s/^$1=//"; }
check "weigh: 1 DIGEST vazio (a)" [ "$(wv WEIGH_DIGEST_EMPTY)" = "1" ]
check "weigh: lista do DIGEST vazio" [ "$(wv WEIGH_DIGEST_EMPTY_LIST)" = "agents/dev/a" ]
check "weigh: inbox com 7 arquivos, 2 velhos" [ "$(wv WEIGH_INBOX_COUNT)/$(wv WEIGH_INBOX_STALE)" = "7/2" ]
check "weigh: mídia = 3000 bytes (sem _archive)" [ "$(wv WEIGH_MEDIA_BYTES)" = "3000" ]
check "weigh: RETOMADA velho (>1000 dias)" [ "$(wv WEIGH_RETOMADA_AGE)" -gt 1000 ]
check "weigh: área c com DIGEST velho (mtime, sem Git)" [ "$(wv WEIGH_STALE_AREAS)" = "1" ]
check "weigh: propõe *compact" [ "$(wv WEIGH_PROPOSE_COMPACT)" = "1" ]
check "weigh: WEIGH_HEALTH preenchido" [ -n "$(wv WEIGH_HEALTH)" ]
GP="$T/health-ok"; GS="$GP/docs/smart-memory"; mkdir -p "$GS/agents/dev/a" "$GS/_inbox"
printf -- '# D\n- [2026-01-01] fato\n' > "$GS/agents/dev/a/DIGEST.md"
printf '# R\n\nAtualizado: %s\n' "$(date +%F)" > "$GS/RETOMADA.md"
GO="$(bash "$WEIGH" --quiet --target "$GP" 2>&1)"
check "weigh: projeto saudável → WEIGH_HEALTH vazio" sh -c "printf '%s\\n' \"\$1\" | grep -qx 'WEIGH_HEALTH='" _ "$GO"
check "weigh: projeto saudável → sem proposta de compact" sh -c "printf '%s\n' \"\$1\" | grep -qx 'WEIGH_PROPOSE_COMPACT=0'" _ "$GO"
if command -v git >/dev/null 2>&1; then
  GG="$T/health-git"; GGS="$GG/docs/smart-memory/agents/dev/a"; mkdir -p "$GGS"
  git -C "$GG" init -q 2>/dev/null
  printf -- '# D\n- [2026-01-01] fato\n' > "$GGS/DIGEST.md"
  git -C "$GG" add -A; GIT_AUTHOR_DATE="2026-01-01T00:00:00" GIT_COMMITTER_DATE="2026-01-01T00:00:00" git -C "$GG" -c user.name=t -c user.email=t@t commit -qm d 2>/dev/null
  echo n > "$GGS/nota.md"; git -C "$GG" add -A; GIT_AUTHOR_DATE="2026-02-15T00:00:00" GIT_COMMITTER_DATE="2026-02-15T00:00:00" git -C "$GG" -c user.name=t -c user.email=t@t commit -qm n 2>/dev/null
  GGO="$(bash "$WEIGH" --quiet --target "$GG" 2>&1)"
  check "weigh: área velha por git log (45d)" sh -c "printf '%s\n' \"\$1\" | grep -q '^WEIGH_STALE_AREAS=1'" _ "$GGO"
fi
check "weigh-memory.sh: bash -n" bash -n "$WEIGH"

# ═══ 5d. compact-memory.sh — só MOVE, nunca apaga (M2/M21) ═══════════════════
echo "── 5d. compact-memory.sh: dry-run, real, '..', '|', idempotência, nada apagado"
COMPACT="$CT/.claude/skills/team-os/scripts/compact-memory.sh"
QNOW="$(date +%Y)-Q$(( ($(date +%m | sed 's/^0//') - 1) / 3 + 1 ))"
cmp_run() { local o="$1"; shift; bash "$COMPACT" "$@" > "$o.out" 2> "$o.err"; RC=$?; }
cmpv() { grep -m1 "^$2=" "$1" | sed "s/^$2=//"; }
# nfiles <pasta> → quantos arquivos há (nada pode sumir da árvore da smart-memory)
nfiles() { find "$1" -type f | wc -l | tr -d ' '; }
mkcompact() {
  local sm="$1/docs/smart-memory"
  mkdir -p "$sm/stories/done" "$sm/stories/active" "$sm/agents/dev/x" "$sm/project" "$sm/_inbox" "$sm/notas"
  printf -- '---\ntitle: "Story um | com pipe"\n---\n# s1\n' > "$sm/stories/done/1.1-um.md"
  printf '# Story dois\n' > "$sm/stories/done/1.2-dois.md"
  printf '# Ativa (nunca mexe)\nVeja [[1.1-um]]\n' > "$sm/stories/active/2.1-ativa.md"
  printf -- '---\nstatus: resolved\n---\n# Resolvida\n' > "$sm/agents/dev/x/res.md"
  printf -- '---\nstatus: superseded\n---\n# Superada\n' > "$sm/agents/dev/x/sup.md"
  printf -- '---\nexpires: 2020-01-01\n---\n# Vencida\n' > "$sm/agents/dev/x/exp.md"
  printf -- '---\nexpires: 2999-01-01\n---\n# Futura\n' > "$sm/agents/dev/x/fut.md"
  printf -- '---\nkind: reference\nstatus: resolved\n---\n# Referência viva\n' > "$sm/agents/dev/x/ref.md"
  printf -- '---\nstatus: resolved\n---\n# Em project/ (intocável)\n' > "$sm/project/p.md"
  printf -- '---\nkind: digest\n---\n# DIGEST\n' > "$sm/agents/dev/x/DIGEST.md"
  printf '# inbox\n' > "$sm/_inbox/n.md"
  printf '# grosso\n' > "$sm/notas/grosso.md"
  printf '# pipe\n' > "$sm/notas/a | b.md"
}
CP="$T/cmp | b.c[1]"; CS="$CP/docs/smart-memory"
mkcompact "$CP"
BEFORE="$(treesum "$CS")"; NF0="$(nfiles "$CS")"
cmp_run "$T/5d1" --target "$CP" --dry-run
check "compact --dry-run: rc=0 ($RC)" [ "$RC" = "0" ]
check "compact --dry-run: árvore idêntica (nada movido)" [ "$(treesum "$CS")" = "$BEFORE" ]
check "compact --dry-run: não cria _archive/" [ ! -e "$CS/_archive" ]
check "compact --dry-run: COMPACT_MOVED=0" [ "$(cmpv "$T/5d1.out" COMPACT_MOVED)" = "0" ]
check "compact --dry-run: WOULD_MOVE=5 (2 stories + res + sup + exp)" [ "$(cmpv "$T/5d1.out" COMPACT_WOULD_MOVE)" = "5" ]
cmp_run "$T/5d2" --target "$CP"
check "compact real: rc=0 ($RC)" [ "$RC" = "0" ]
check "compact real: sem erro em stderr" [ ! -s "$T/5d2.err" ]
check "compact real: COMPACT_MOVED=5" [ "$(cmpv "$T/5d2.out" COMPACT_MOVED)" = "5" ]
check "compact real: 2 stories, 2 resolved, 1 expired" [ "$(cmpv "$T/5d2.out" COMPACT_MOVED_STORIES)/$(cmpv "$T/5d2.out" COMPACT_MOVED_RESOLVED)/$(cmpv "$T/5d2.out" COMPACT_MOVED_EXPIRED)" = "2/2/1" ]
check "compact real: nenhum arquivo some (só muda de pasta + ledgers novos)" [ "$(nfiles "$CS")" -ge "$NF0" ]
check "compact real: stories em _archive/$QNOW/stories-done/" [ -f "$CS/_archive/$QNOW/stories-done/1.1-um.md" ]
check "compact real: resolved/superseded em _archive/$QNOW/resolved/ (nome achatado)" [ -f "$CS/_archive/$QNOW/resolved/agents-dev-x-res.md" ]
check "compact real: expirada em _archive/$QNOW/expired/" [ -f "$CS/_archive/$QNOW/expired/agents-dev-x-exp.md" ]
check "compact real: stories/done esvaziada (sem LEDGER)" [ -z "$(ls "$CS/stories/done" | grep -v '^LEDGER.md$')" ]
check "compact real: LEDGER de stories com 2 linhas" [ "$(grep -c '^| `1\.' "$CS/stories/done/LEDGER.md")" = "2" ]
check "compact real: título com '|' não quebra a tabela do LEDGER" grep -q 'Story um / com pipe' "$CS/stories/done/LEDGER.md"
check "compact real: _archive/LEDGER.md registra o expired" grep -q '(expired)' "$CS/_archive/LEDGER.md"
check "compact real: intocáveis ficam (active, project, kind: reference, futura, DIGEST, inbox)" \
  sh -c "cd '$CS' && [ -f stories/active/2.1-ativa.md ] && [ -f project/p.md ] && [ -f agents/dev/x/ref.md ] && [ -f agents/dev/x/fut.md ] && [ -f agents/dev/x/DIGEST.md ] && [ -f _inbox/n.md ]"
check "compact real: relata wikilink órfão ([[1.1-um]] na story ativa)" [ "$(cmpv "$T/5d2.out" COMPACT_ORPHAN_LINKS)" = "1" ]
check "compact real: relata _inbox pendente (1)" [ "$(cmpv "$T/5d2.out" COMPACT_INBOX_PENDING)" = "1" ]
S2="$(treesum "$CS")"
cmp_run "$T/5d3" --target "$CP"
check "compact 2ª vez: rc=0 ($RC)" [ "$RC" = "0" ]
check "compact 2ª vez: nada novo movido (idempotente)" [ "$(cmpv "$T/5d3.out" COMPACT_MOVED)" = "0" ]
check "compact 2ª vez: árvore idêntica" [ "$(treesum "$CS")" = "$S2" ]
cmp_run "$T/5d4" --target "$CP" --mechanical-only
check "compact --mechanical-only = modo padrão (rc=0, MOVED=0)" [ "$RC" = "0" ]
# --archive-file
cmp_run "$T/5d5" --target "$CP" --archive-file "../fora.md"
check "--archive-file com '..': rc=2 ($RC)" [ "$RC" = "2" ]
check "--archive-file com '..': mensagem ABORT" grep -q "^ABORT: path com '..' rejeitado" "$T/5d5.err"
cmp_run "$T/5d5b" --target "$CP" --archive-file "notas/../../../etc/hosts"
check "--archive-file com '..' no meio: rc=2" [ "$RC" = "2" ]
cmp_run "$T/5d5c" --target "$CP" --archive-file "/etc/hosts"
check "--archive-file absoluto: rc=2" [ "$RC" = "2" ]
cmp_run "$T/5d5d" --target "$CP" --archive-file "agents/dev/x/DIGEST.md"
check "--archive-file de DIGEST.md: rc=2 (protegido) e arquivo fica" sh -c "[ '$RC' = 2 ] && [ -f '$CS/agents/dev/x/DIGEST.md' ]"
cmp_run "$T/5d5e" --target "$CP" --archive-file "agents/dev/x/ref.md"
check "--archive-file de kind: reference: rc=2 e arquivo fica" sh -c "[ '$RC' = 2 ] && [ -f '$CS/agents/dev/x/ref.md' ]"
cmp_run "$T/5d5f" --target "$CP" --archive-file "notas/nao-existe.md"
check "--archive-file inexistente: rc=2" [ "$RC" = "2" ]
cmp_run "$T/5d5g" --target "$CP" --archive-file "notas/grosso.md" --dry-run
check "--archive-file --dry-run: rc=0 e não move" sh -c "[ '$RC' = 0 ] && [ -f '$CS/notas/grosso.md' ]"
check "--archive-file --dry-run: WOULD_MOVE=1, MOVED=0" [ "$(cmpv "$T/5d5g.out" COMPACT_WOULD_MOVE)/$(cmpv "$T/5d5g.out" COMPACT_MOVED)" = "1/0" ]
cmp_run "$T/5d6" --target "$CP" --archive-file "notas/a | b.md"
check "--archive-file com '|' no nome: rc=0 ($RC)" [ "$RC" = "0" ]
check "--archive-file com '|': foi para _archive/$QNOW/misc/" [ -f "$CS/_archive/$QNOW/misc/a | b.md" ]
check "--archive-file com '|': saiu de notas/" [ ! -e "$CS/notas/a | b.md" ]
check "--archive-file com '|': registrado no LEDGER" grep -qF 'notas/a | b.md' "$CS/_archive/LEDGER.md"
printf '# grosso de novo\n' > "$CS/notas/a | b.md"
cmp_run "$T/5d7" --target "$CP" --archive-file "notas/a | b.md"
check "colisão de nome no destino: -2, sem sobrescrever" sh -c "[ -f '$CS/_archive/$QNOW/misc/a | b.md' ] && [ -f '$CS/_archive/$QNOW/misc/a | b-2.md' ] && grep -q 'grosso de novo' '$CS/_archive/$QNOW/misc/a | b-2.md'"
# --clear-inbox
cmp_run "$T/5d8" --target "$CP" --clear-inbox "../x.md"
check "--clear-inbox com '..': rc=2" [ "$RC" = "2" ]
cmp_run "$T/5d9" --target "$CP" --clear-inbox "nao-existe.md"
check "--clear-inbox inexistente: rc=2" [ "$RC" = "2" ]
cmp_run "$T/5d10" --target "$CP" --clear-inbox "_inbox/n.md" --dry-run
check "--clear-inbox --dry-run: não move" [ -f "$CS/_inbox/n.md" ]
cmp_run "$T/5d11" --target "$CP" --clear-inbox "_inbox/n.md"
check "--clear-inbox: rc=0, nota em _archive/$QNOW/inbox/ e fora do _inbox" sh -c "[ '$RC' = 0 ] && [ -f '$CS/_archive/$QNOW/inbox/n.md' ] && [ ! -e '$CS/_inbox/n.md' ]"
# argumentos e alvos inválidos
cmp_run "$T/5d12" --target
check "compact --target sem valor: rc=2" [ "$RC" = "2" ]
cmp_run "$T/5d13" --target "$T/nao existe | aqui"
check "compact target inexistente: rc=2" [ "$RC" = "2" ]
mkdir -p "$T/sem-sm"; cmp_run "$T/5d14" --target "$T/sem-sm"
check "compact sem docs/smart-memory: rc=2 + ABORT, nada criado" sh -c "[ '$RC' = 2 ] && grep -q '^ABORT:' '$T/5d14.err' && [ ! -e '$T/sem-sm/docs' ]"
check "compact-memory.sh: bash -n" bash -n "$COMPACT"
check "compact-memory.sh: nunca apaga (sem rm além do .bak do sed)" sh -c "! grep -v '^[[:space:]]*#' '$COMPACT' | grep -E '(^|[;&|[:space:]])rm[[:space:]]' | grep -v 'LEDGER.bak'"

# ═══ 5e. weigh-memory.sh --save-start / --report (grava baseline em TMPDIR) ═══
echo "── 5e. weigh-memory.sh: placar (baseline gravado só em TMPDIR; --report compara)"
WP="$T/placar | b.c[1]"; WPS="$WP/docs/smart-memory"; mkdir -p "$WPS/agents/dev/a" "$WPS/stories/done"
printf -- '# D\n- [2026-01-01] fato\n' > "$WPS/agents/dev/a/DIGEST.md"
for i in 1 2 3; do printf '# s%s\nlinha\nlinha\n' "$i" > "$WPS/stories/done/$i.md"; done
bash "$WEIGH" --report --target "$WP" > "$T/5e0.out" 2>&1
check "weigh --report sem baseline: 'sem baseline desta sessão'" grep -q 'WEIGH_REPORT=sem baseline desta sessão' "$T/5e0.out"
bash "$WEIGH" --save-start --target "$WP" > "$T/5e1.out" 2>&1; RC=$?
check "weigh --save-start: rc=0 ($RC) e informa o arquivo" grep -q '^WEIGH_START_SAVED=' "$T/5e1.out"
SAVED="$(grep -m1 '^WEIGH_START_SAVED=' "$T/5e1.out" | sed 's/^WEIGH_START_SAVED=//')"
check "weigh --save-start: baseline gravado DENTRO do TMPDIR falso" sh -c "case '$SAVED' in '$TMPDIR'/*) [ -s '$SAVED' ];; *) exit 1;; esac"
check "weigh --save-start: nada gravado no projeto" [ "$(nfiles "$WPS")" = "4" ]
bash "$COMPACT" --target "$WP" > "$T/5e2.out" 2>&1
bash "$WEIGH" --report --target "$WP" > "$T/5e3.out" 2>&1; RC=$?
check "weigh --report após compact: rc=0 e delta de arquivos -2 (3 stories saem, LEDGER entra)" sh -c "[ '$RC' = 0 ] && grep -q '^WEIGH_DELTA_FILES=-2$' '$T/5e3.out'"
check "weigh --report: WEIGH_ARCHIVED_SESSION_FILES=3 (as 3 stories arquivadas)" grep -q '^WEIGH_ARCHIVED_SESSION_FILES=3$' "$T/5e3.out"
bash "$WEIGH" --target "$T/projeto-que-nao-existe" --quiet > "$T/5e4.out" 2>&1; RC=$?
check "weigh em alvo inexistente: rc ≠ 0 e mensagem de erro ($RC)" sh -c "[ '$RC' != 0 ] && grep -q '^ERRO:' '$T/5e4.out'"
mkdir -p "$T/sem-sm2"; bash "$WEIGH" --target "$T/sem-sm2" --quiet > "$T/5e5.out" 2>&1
check "weigh em projeto sem smart-memory: WEIGH_STATUS=ABSENT" grep -q '^WEIGH_STATUS=ABSENT' "$T/5e5.out"

# ═══ 5f. ensure-settings.sh — merge de JSON sem estragar nada ════════════════
echo "── 5f. ensure-settings.sh: idempotência, JSON do usuário preservado, chaves desconhecidas intactas"
ENS="$CT/.claude/skills/team-os/scripts/ensure-settings.sh"
ens() { local o="$1"; shift; bash "$ENS" "$@" > "$o.out" 2> "$o.err"; RC=$?; }
# pj <arquivo> <expressão python sobre d> → imprime o valor
pj() { python3 -c "import json,sys; d=json.load(open(sys.argv[1])); print(eval(sys.argv[2]))" "$@" 2>/dev/null; }
EP="$T/ens | b.c[1]"; mkdir -p "$EP/.claude"
ens "$T/5f1" --project-dir "$EP"
check "ensure sem settings: rc=0 e cria .claude/settings.json ($RC)" sh -c "[ '$RC' = 0 ] && [ -s '$EP/.claude/settings.json' ]"
check "ensure: JSON válido" python3 -c "import json,sys; json.load(open(sys.argv[1]))" "$EP/.claude/settings.json"
check "ensure: env + worktree + TTL" [ "$(pj "$EP/.claude/settings.json" "d['env']['CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS'] + d['worktree']['bgIsolation'] + d['subagentPromptCacheTtl']")" = "1none1h" ]
check "ensure: guard de leitura registrado com matcher Read|Grep|Glob|Bash" grep -q '"matcher": "Read|Grep|Glob|Bash"' "$EP/.claude/settings.json"
check "ensure: command com aspas ao redor da variável do projeto" grep -qF '"command": "\"$CLAUDE_PROJECT_DIR\"/.claude/hooks/guard-smart-memory-read.sh"' "$EP/.claude/settings.json"
E1="$(cksum < "$EP/.claude/settings.json")"
ens "$T/5f2" --project-dir "$EP"
check "ensure 2ª vez: idempotente (arquivo byte-idêntico)" [ "$(cksum < "$EP/.claude/settings.json")" = "$E1" ]
check "ensure 2ª vez: diz 'nada a adicionar'" grep -q 'nada a adicionar' "$T/5f2.out"
check "ensure: sem hook duplicado (guard registrado 1x)" [ "$(grep -c 'guard-smart-memory-read.sh' "$EP/.claude/settings.json")" = "1" ]
# JSON do usuário: valores próprios, chaves desconhecidas e hooks próprios ficam intactos
EU="$T/ens-user"; mkdir -p "$EU/.claude"
cat > "$EU/.claude/settings.json" <<'JSON'
{
  "model": "opus",
  "env": { "MINHA_VAR": "1", "CLAUDE_CODE_SUBAGENT_MODEL": "haiku" },
  "permissions": { "allow": ["Bash(git status)"], "deny": ["Read(./.env)"] },
  "chaveDesconhecidaDoFuturo": { "a": [1, 2, { "b": null }], "z": "ç é ü" },
  "subagentPromptCacheTtl": "5m",
  "hooks": {
    "PreToolUse": [
      { "matcher": "Edit", "hooks": [ { "type": "command", "command": "meu-hook.sh" } ] }
    ],
    "Stop": [ { "hooks": [ { "type": "command", "command": "echo fim" } ] } ]
  }
}
JSON
ens "$T/5f3" --project-dir "$EU" --session-model sonnet
check "ensure com JSON do usuário: rc=0 ($RC)" [ "$RC" = "0" ]
check "ensure: 'model' do usuário (opus) NÃO sobrescrito pelo --session-model" [ "$(pj "$EU/.claude/settings.json" "d['model']")" = "opus" ]
check "ensure: aviso de divergência do model em stdout" grep -q '~ model já existe' "$T/5f3.out"
check "ensure: env do usuário intacto (MINHA_VAR e SUBAGENT_MODEL=haiku)" [ "$(pj "$EU/.claude/settings.json" "d['env']['MINHA_VAR'] + d['env']['CLAUDE_CODE_SUBAGENT_MODEL']")" = "1haiku" ]
check "ensure: subagentPromptCacheTtl=5m do usuário mantido (+ aviso)" sh -c "[ \"\$(python3 -c \"import json,sys; print(json.load(open(sys.argv[1]))['subagentPromptCacheTtl'])\" '$EU/.claude/settings.json')\" = 5m ] && grep -q 'subagentPromptCacheTtl já existe' '$T/5f3.out'"
check "ensure: permissions intactas" [ "$(pj "$EU/.claude/settings.json" "d['permissions']['deny'][0] + d['permissions']['allow'][0]")" = "Read(./.env)Bash(git status)" ]
check "ensure: chave desconhecida intacta (inclui unicode e null)" [ "$(pj "$EU/.claude/settings.json" "d['chaveDesconhecidaDoFuturo']['z'] + str(d['chaveDesconhecidaDoFuturo']['a'][2]['b'])")" = "ç é üNone" ]
check "ensure: hook próprio (meu-hook.sh) e Stop preservados" sh -c "grep -q 'meu-hook.sh' '$EU/.claude/settings.json' && grep -q 'echo fim' '$EU/.claude/settings.json'"
check "ensure: hooks do team-os adicionados ao lado do hook do usuário" grep -q 'guard-message-size.sh' "$EU/.claude/settings.json"
EU1="$(cksum < "$EU/.claude/settings.json")"
ens "$T/5f4" --project-dir "$EU" --session-model sonnet
check "ensure no JSON do usuário 2x: idempotente" [ "$(cksum < "$EU/.claude/settings.json")" = "$EU1" ]
# --dry-run não escreve
ED="$T/ens-dry"; mkdir -p "$ED/.claude"
ens "$T/5f5" --project-dir "$ED" --dry-run
check "ensure --dry-run: rc=0, não cria settings.json" sh -c "[ '$RC' = 0 ] && [ ! -e '$ED/.claude/settings.json' ] && grep -q 'NÃO gravado' '$T/5f5.out'"
# JSON quebrado: recusa, arquivo intacto
EB="$T/ens-bad"; mkdir -p "$EB/.claude"; printf '{ "env": { quebrado ' > "$EB/.claude/settings.json"
EB1="$(cksum < "$EB/.claude/settings.json")"
ens "$T/5f6" --project-dir "$EB"
check "ensure com JSON inválido: rc ≠ 0 ($RC) e arquivo intacto" sh -c "[ '$RC' != 0 ] && [ \"\$(cksum < '$EB/.claude/settings.json')\" = '$EB1' ]"
printf '[1,2]' > "$EB/.claude/settings.json"
ens "$T/5f7" --project-dir "$EB"
check "ensure com topo não-objeto: rc ≠ 0 e arquivo intacto" sh -c "[ '$RC' != 0 ] && [ \"\$(cat '$EB/.claude/settings.json')\" = '[1,2]' ]"
printf '{"hooks": "texto", "env": [1]}' > "$EB/.claude/settings.json"
ens "$T/5f8" --project-dir "$EB"
check "ensure com 'hooks'/'env' de tipo errado: não quebra, avisa e mantém" sh -c "[ '$RC' = 0 ] && grep -q 'não é objeto' '$T/5f8.out' && grep -q '\"hooks\": \"texto\"' '$EB/.claude/settings.json'"
ens "$T/5f9" --project-dir "$T/nao existe | pasta"
check "ensure com projeto inexistente: rc ≠ 0" [ "$RC" != "0" ]
ens "$T/5f10" --session-model bogus --project-dir "$EP"
check "ensure --session-model inválido: rc ≠ 0" [ "$RC" != "0" ]
# registro antigo sem aspas e matcher antigo Read|Bash → auto-reparo (únicas sobrescritas permitidas)
EO="$T/ens old | b"; mkdir -p "$EO/.claude"
cat > "$EO/.claude/settings.json" <<'JSON'
{ "hooks": { "PreToolUse": [
  { "matcher": "Read|Bash", "hooks": [ { "type": "command", "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/guard-smart-memory-read.sh" } ] }
] } }
JSON
ens "$T/5f11" --project-dir "$EO"
check "ensure: registro antigo sem aspas é reescrito com aspas" grep -qF '"command": "\"$CLAUDE_PROJECT_DIR\"/.claude/hooks/guard-smart-memory-read.sh"' "$EO/.claude/settings.json"
check "ensure: matcher antigo Read|Bash migra para Read|Grep|Glob|Bash (sem duplicar o hook)" sh -c "grep -q '\"matcher\": \"Read|Grep|Glob|Bash\"' '$EO/.claude/settings.json' && ! grep -q '\"matcher\": \"Read|Bash\"' '$EO/.claude/settings.json' && [ \"\$(grep -c guard-smart-memory-read.sh '$EO/.claude/settings.json')\" = 1 ]"
# --with-env-guard só entra com a flag
check "ensure sem --with-env-guard: guard-env-files NÃO registrado" sh -c "! grep -q guard-env-files '$EP/.claude/settings.json'"
ens "$T/5f12" --project-dir "$EP" --with-env-guard
check "ensure --with-env-guard: registrado" grep -q 'guard-env-files.sh' "$EP/.claude/settings.json"
check "ensure-settings.sh: bash -n" bash -n "$ENS"

# ═══ 5d. export-auto-memory.sh — só lista e propõe, nunca move/apaga (M20) ═════
echo "── 5d. export-auto-memory.sh: lista auto-memória e propõe decisions/"
EXPORT="$CT/.claude/skills/team-os/scripts/export-auto-memory.sh"
AM="$T/automem"; mkdir -p "$AM"
printf -- '---\nname: regra-x\ndescription: nunca usar X\nmetadata:\n  type: feedback\n---\ncorpo\n' > "$AM/regra-x.md"
printf -- '---\nname: quem-sou\ndescription: perfil\nmetadata:\n  type: user\n---\ncorpo\n' > "$AM/quem-sou.md"
printf -- '- [x](regra-x.md)\n' > "$AM/MEMORY.md"
before=$(cd "$AM" && cksum *.md | sort)
out=$(bash "$EXPORT" --target "$T" --memory-dir "$AM" 2>&1); rc=$?
check "export-auto-memory: rc=0" [ "$rc" = "0" ]
check "export-auto-memory: conta 2 notas (ignora MEMORY.md)" sh -c "echo '$out' | grep -q '^AUTOMEM_COUNT=2'"
check "export-auto-memory: feedback -> promover com destino decisions/" sh -c "echo \"$out\" | grep -q 'regra-x.md|feedback|promover|docs/smart-memory/decisions/regra-x.md'"
check "export-auto-memory: user -> manter" sh -c "echo \"$out\" | grep -q 'quem-sou.md|user|manter'"
after=$(cd "$AM" && cksum *.md | sort)
check "export-auto-memory: nada alterado na auto-memória" [ "$before" = "$after" ]
check "export-auto-memory: nada criado em decisions/" [ ! -e "$T/docs/smart-memory/decisions" ]
out2=$(bash "$EXPORT" --target "$T" --memory-dir "$T/nao-existe" 2>&1)
check "export-auto-memory: pasta ausente -> AUTOMEM_STATUS=absent" sh -c "echo '$out2' | grep -q 'AUTOMEM_STATUS=absent'"
check "export-auto-memory: bash -n" bash -n "$EXPORT"

# ═══ 6. hermético ════════════════════════════════════════════════════════════
check "fixtures só dentro da pasta temporária" sh -c "case '$PW' in '$T'/*) exit 0;; esac; exit 1"
check "CT real sem docs/smart-memory criada pelo teste neste caminho de fixture" [ ! -e "$CT/a | b.c[1]" ]

echo ""
if [ $FAIL -eq 0 ]; then
  echo "✅ test-teamos-scripts: $PASS/$PASS verificações passaram."
  exit 0
fi
echo "❌ test-teamos-scripts: $FAIL falha(s) de $((PASS + FAIL))."
exit 1
