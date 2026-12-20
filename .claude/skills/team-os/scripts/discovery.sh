#!/usr/bin/env bash
# discovery.sh — Smart-Memory Discovery Engine (self-contained)
# Analisa o codebase real e gera uma docs/smart-memory/ POPULADA (não scaffolding vazio).
# Roda nos projetos (onde só existe a skill team-os). Sem dependências externas (jq não exigido).
#
# Usage: discovery.sh [--target <dir>] [--force] [--repair] [--dry-run] [--areas "a,b,c"]
#   --target <dir>   raiz do projeto (default: git root ou pwd)
#   --force          sobrescreve docs/smart-memory/ existente — MAS antes faz backup de
#                    cada arquivo que vai sobrescrever em _archive/pre-force-<data>/
#   --repair         cria SÓ o que falta (pastas/DIGESTs/INDEX/arquivos ausentes);
#                    nunca sobrescreve nada existente
#   --dry-run        mostra o que faria, sem escrever
#   --areas "a,b,c"  override manual das áreas de agents/ (ignora a detecção por squad)
#
# Áreas de agents/: convenção `agents/<squad>/<área>/` (DIGEST.md + arquivos).
#   Fonte primária: a linha machine-readable de cada agente instalado em
#   $TARGET/.claude/agents/*.md:
#     **Área na smart-memory:** `docs/smart-memory/agents/<squad>/<área>/`
#   Fallback (agente sem a linha): tabela squad_areas por prefixo do agente.
# Squads combinam (união). Sem .claude/agents/ → fallback (dev).
# --repair também MIGRA layouts antigos (mv, nunca rm; tudo logado):
#   agents/<área>/ sem squad → agents/<squad>/<área>/ quando só há UMA squad instalada;
#   docs/smart-memory/pm/*.md → agents/pm/*.md quando a squad pm está instalada.
#
# Saída: cria docs/smart-memory/{INDEX.md, project/, decisions/,
#        stories/{backlog,active,in-review,done}, agents/<squad>/<área>/, _inbox/, _archive/}
#        com conteúdo detectado (architecture e modules vivem como arquivos em project/).
# Pontos narrativos (domínio/propósito) ficam marcados com <!-- TODO --> para o agente enriquecer.

# NB: sem `set -e` — o script usa muitos `teste && add ...` cujo lado esquerdo
# falha de propósito quando um arquivo não existe (isso não é erro). Em troca, cada passo que
# ESCREVE (mkdir, gravação de arquivo, backup, migração) é checado à mão e chama fail(): mensagem
# clara do passo + exit 1. Nunca sai 0 depois de falhar. `pipefail` evita que falha no meio de um
# pipeline passe despercebida; caminho do projeto nunca entra em regex de sed/grep (aceita "|",
# "[", "&" etc. no nome da pasta).
set -o pipefail

# fail <passo> — aborta com a causa à vista (stderr) e exit 1
fail() {
  echo "ERRO: o discovery falhou ao $1. Nada depois deste passo foi gerado; corrija a causa (permissão, disco cheio, arquivo no lugar de pasta) e rode de novo com --repair." >&2
  exit 1
}

TARGET=""; FORCE=0; DRY=0; REPAIR=0; AREAS_OVERRIDE=""
while [ $# -gt 0 ]; do
  case "$1" in
    --target)
      if [ $# -lt 2 ] || [ -z "$2" ]; then
        echo "ERRO: --target requer um valor (diretório do projeto)" >&2
        exit 2
      fi
      TARGET="$2"; shift 2 ;;
    --force)  FORCE=1; shift ;;
    --repair) REPAIR=1; shift ;;
    --dry-run) DRY=1; shift ;;
    --areas)
      if [ $# -lt 2 ] || [ -z "$2" ]; then
        echo "ERRO: --areas requer um valor (lista \"a,b,c\")" >&2
        exit 2
      fi
      AREAS_OVERRIDE="$2"; shift 2 ;;
    *) shift ;;
  esac
done

if [ "$FORCE" -eq 1 ] && [ "$REPAIR" -eq 1 ]; then
  echo "ERRO: --force e --repair são mutuamente exclusivos." >&2
  exit 2
fi

if [ -z "$TARGET" ]; then
  TARGET="$(git -C "$(pwd)" rev-parse --show-toplevel 2>/dev/null || pwd)"
fi
# Guarda: se o cd falhar (typo no path), TARGET viraria vazio e o script
# tentaria criar /docs/smart-memory na raiz do filesystem. Abortar limpo.
TARGET_RESOLVED="$(cd "$TARGET" 2>/dev/null && pwd)"
if [ -z "$TARGET_RESOLVED" ] || [ ! -d "$TARGET_RESOLVED" ]; then
  echo "ERRO: target não existe ou não é acessível: $TARGET" >&2
  exit 2
fi
TARGET="$TARGET_RESOLVED"
SM="$TARGET/docs/smart-memory"
DATE="$(date +%F)"
PROJECT_NAME="$(basename "$TARGET")"

echo "DISCOVERY target=$TARGET"

if [ -d "$SM" ] && [ "$FORCE" -ne 1 ] && [ "$REPAIR" -ne 1 ] && [ "$DRY" -ne 1 ]; then
  echo "ABORT: docs/smart-memory já existe. Use --repair (cria só o que falta) ou --force (sobrescreve com backup)." >&2
  exit 2
fi

# ── Escrita segura (repair nunca sobrescreve; force faz backup antes) ─────────
BACKUP_DIR="$SM/_archive/pre-force-$DATE"

# want <path> → retorna 0 se o arquivo deve ser (re)escrito.
#   --repair : escreve só se NÃO existir.
#   --force  : faz backup do existente em _archive/pre-force-<data>/ e escreve.
#   fresh    : escreve.
want() { # $1=path-absoluto-dentro-da-SM
  local p="$1" rel
  if [ -e "$p" ]; then
    if [ "$REPAIR" -eq 1 ]; then
      return 1
    fi
    if [ "$FORCE" -eq 1 ]; then
      rel="${p#"$SM"/}"   # aspas: "[" e "*" no caminho não viram glob
      mkdir -p "$BACKUP_DIR/$(dirname "$rel")" || fail "criar a pasta de backup _archive/pre-force-$DATE/"
      cp "$p" "$BACKUP_DIR/$rel" || fail "fazer o backup de $rel antes de sobrescrever"
      echo "  backup: $rel → _archive/pre-force-$DATE/$rel"
    fi
  fi
  return 0
}

# ── Áreas de agents/ — derivadas das squads instaladas ────────────────────────
AREAS=""
add_area() { case " $AREAS " in *" $1 "*) : ;; *) AREAS="$AREAS${AREAS:+ }$1" ;; esac; }

# Squads conhecidas — nunca lista escrita à mão em outro lugar. Fontes, em ordem:
#   1. presets/*.yaml do pack (campo `name:`), quando o script roda dentro do CT;
#   2. fallback fixo abaixo (o destino não tem presets);
#   3. prefixo dos agentes do destino que declaram a linha "Área na smart-memory" (squads
#      novas do pack e agentes próprios entram sem editar este arquivo).
KNOWN_SQUADS_FALLBACK="dev sites social instagram tiktok youtube linkedin traffic pm sales brand finance legal seo security robotics book"
KNOWN_SQUADS=""
add_squad() { case " $KNOWN_SQUADS " in *" $1 "*) : ;; *) KNOWN_SQUADS="$KNOWN_SQUADS${KNOWN_SQUADS:+ }$1" ;; esac; }
_DISC_DIR="$(cd "$(dirname "$0")" 2>/dev/null && pwd)"
for _pdir in "$TARGET/.claude/skills/team-os-creator/presets" "$_DISC_DIR/../../team-os-creator/presets"; do
  for _y in "$_pdir"/*.yaml; do
    [ -f "$_y" ] || continue
    _n="$(sed -n 's/^name:[[:space:]]*["'\'']\{0,1\}\([a-z][a-z0-9]*\)["'\'']\{0,1\}[[:space:]]*$/\1/p' "$_y" | head -1)"
    [ -n "$_n" ] && add_squad "$_n"
  done
done
for _s in $KNOWN_SQUADS_FALLBACK; do add_squad "$_s"; done
for _af in "$TARGET/.claude/agents/"*-*.md; do
  [ -f "$_af" ] || continue
  grep -q '^\*\*Área na smart-memory:\*\*' "$_af" 2>/dev/null || continue
  _b="$(basename "$_af" .md)"; add_squad "${_b%%-*}"
done

# Fallback por squad — usado SÓ para agente sem a linha "Área na smart-memory".
squad_areas() { # $1=squad → áreas (sem o prefixo da squad)
  case "$1" in
    dev)     echo "research qa ux bi data-engineer data-performance" ;;
    sites)   echo "research qa ux data-engineer" ;;
    social)  echo "design photo video" ;;   # estúdio comum (sob brief de uma squad de plataforma)
    instagram|tiktok|youtube|linkedin) echo "strategy content publisher" ;;
    traffic) echo "traffic qa copy automation bi design research meta google tiktok strategy" ;;
    pm)      echo "analyst client coach data demand engineer ops planner qa reporter" ;;
    sales)   echo "discovery strategy planning finance copy design qa closer" ;;
    brand)   echo "research strategy architecture voice visual tracking rollout qa" ;;
    finance) echo "research strategy planning controller billing tax reporting qa" ;;
    legal)   echo "research strategy architecture drafting compliance disputes ops qa" ;;
    seo)     echo "technical performance schema sitemap content cluster geo local ecommerce backlinks sxo drift google architect qa" ;;
    security) echo "architecture appsec ai-code secrets privacy incident qa" ;;
    robotics) echo "architecture research electronics firmware control autonomy connectivity mechanics bench qa" ;;
    book) echo "architecture market research manuscript editing copyedit design illustration production publishing qa" ;;
  esac
}

# Área declarada no body do agente → "squad/área" (ou "squad" se o agente usa a raiz da squad)
agent_area() { # $1=arquivo do agente → stdout: caminho relativo a agents/ (sem barra final) ou vazio
  grep -m1 '^\*\*Área na smart-memory:\*\*' "$1" 2>/dev/null \
    | sed -n 's|.*`docs/smart-memory/agents/\([^`]*\)`.*|\1|p' | sed 's|/*$||'
}

SQUADS_DETECTED=""
SQUADS_LIST=""            # squads instaladas (separadas por espaço)
FALLBACK_AGENTS=""        # agentes sem a linha (usaram a tabela)
if [ -n "$AREAS_OVERRIDE" ]; then
  for a in $(echo "$AREAS_OVERRIDE" | tr ',' ' '); do
    [ -n "$a" ] && add_area "$a"
  done
  SQUADS_DETECTED="(override --areas)"
elif [ -d "$TARGET/.claude/agents" ]; then
  for sq in $KNOWN_SQUADS; do
    ls "$TARGET/.claude/agents/$sq-"*.md >/dev/null 2>&1 || continue
    SQUADS_DETECTED="$SQUADS_DETECTED${SQUADS_DETECTED:+, }$sq"
    SQUADS_LIST="$SQUADS_LIST${SQUADS_LIST:+ }$sq"
    for af in "$TARGET/.claude/agents/$sq-"*.md; do
      [ -f "$af" ] || continue
      area="$(agent_area "$af")"
      if [ -n "$area" ]; then
        add_area "$area"
      else
        FALLBACK_AGENTS="$FALLBACK_AGENTS${FALLBACK_AGENTS:+ }$(basename "$af" .md)"
      fi
    done
    # Fallback só para os agentes sem a linha: cobre a squad inteira pela tabela
    case " $FALLBACK_AGENTS" in
      *" $sq-"*) for a in $(squad_areas "$sq"); do add_area "$sq/$a"; done ;;
    esac
  done
fi
if [ -z "$AREAS" ]; then
  # fallback: sem .claude/agents/ (ou sem squad reconhecida) → áreas da squad dev
  for a in $(squad_areas dev); do add_area "dev/$a"; done
  [ -z "$SQUADS_DETECTED" ] && SQUADS_DETECTED="(fallback dev — sem .claude/agents/)"
  [ -z "$SQUADS_LIST" ] && SQUADS_LIST="dev"
fi
[ -n "$FALLBACK_AGENTS" ] && echo "AVISO: agente(s) sem a linha '**Área na smart-memory:**' — áreas pela tabela: $FALLBACK_AGENTS"

# ── Helpers de detecção (dependency-free) ────────────────────────────────────
hasf() { [ -e "$TARGET/$1" ]; }
# $1 é o token de grep já com as aspas necessárias, ex: '"next"' ou '"@remix-run'
pkg_has() { [ -f "$TARGET/package.json" ] && grep -q -- "$1" "$TARGET/package.json"; }
pyreq_has() { grep -riq -- "$1" "$TARGET/requirements.txt" "$TARGET/pyproject.toml" "$TARGET/setup.py" 2>/dev/null; }

LANGS=""; FRAMEWORKS=""; STYLING=""; DB=""; TESTING=""; TOOLING=""; PKG_MGR=""
add() { eval "$1=\"\$$1\${$1:+, }$2\""; }

# Linguagens / runtimes
hasf package.json && add LANGS "Node.js / JavaScript"
{ pkg_has '"typescript"' || hasf tsconfig.json; } && add LANGS "TypeScript"
{ hasf pyproject.toml || hasf requirements.txt || hasf setup.py; } && add LANGS "Python"
hasf go.mod && add LANGS "Go"
hasf Cargo.toml && add LANGS "Rust"
hasf Gemfile && add LANGS "Ruby"
hasf composer.json && add LANGS "PHP"
{ hasf pom.xml || hasf build.gradle; } && add LANGS "Java/JVM"

# Frameworks JS
pkg_has '"next"' && add FRAMEWORKS "Next.js"
pkg_has '"nuxt"' && add FRAMEWORKS "Nuxt"
pkg_has '"@remix-run' && add FRAMEWORKS "Remix"
pkg_has '"astro"' && add FRAMEWORKS "Astro"
pkg_has '"react"' && ! pkg_has '"next"' && add FRAMEWORKS "React"
pkg_has '"vue"' && add FRAMEWORKS "Vue"
pkg_has '"svelte"' && add FRAMEWORKS "Svelte"
pkg_has '"@angular/core"' && add FRAMEWORKS "Angular"
pkg_has '"express"' && add FRAMEWORKS "Express"
pkg_has '"fastify"' && add FRAMEWORKS "Fastify"
pkg_has '"@nestjs/core"' && add FRAMEWORKS "NestJS"
pkg_has '"vite"' && add FRAMEWORKS "Vite"
# Frameworks Python
pyreq_has fastapi && add FRAMEWORKS "FastAPI"
pyreq_has django && add FRAMEWORKS "Django"
pyreq_has flask && add FRAMEWORKS "Flask"

# Styling / UI
pkg_has '"tailwindcss"' && add STYLING "Tailwind CSS"
pkg_has '"styled-components"' && add STYLING "styled-components"
{ pkg_has '"@radix-ui' || hasf components.json; } && add STYLING "shadcn/ui · Radix"
pkg_has '"@mui/material"' && add STYLING "MUI"

# DB / ORM
{ hasf prisma/schema.prisma || pkg_has '"prisma"'; } && add DB "Prisma"
pkg_has '"drizzle-orm"' && add DB "Drizzle"
{ pkg_has '"@supabase/supabase-js"' || hasf supabase; } && add DB "Supabase"
pkg_has '"mongoose"' && add DB "MongoDB/Mongoose"
{ pkg_has '"pg"' || pkg_has '"postgres"'; } && add DB "PostgreSQL"
pyreq_has sqlalchemy && add DB "SQLAlchemy"

# Testing
pkg_has '"vitest"' && add TESTING "Vitest"
pkg_has '"jest"' && add TESTING "Jest"
pkg_has '"@playwright/test"' && add TESTING "Playwright"
pkg_has '"cypress"' && add TESTING "Cypress"
pyreq_has pytest && add TESTING "pytest"

# Tooling
hasf tsconfig.json && add TOOLING "tsconfig.json"
{ hasf .eslintrc || hasf .eslintrc.js || hasf .eslintrc.json || hasf eslint.config.js || hasf eslint.config.mjs; } && add TOOLING "ESLint"
{ hasf .prettierrc || hasf .prettierrc.json || hasf prettier.config.js; } && add TOOLING "Prettier"
{ hasf Dockerfile || hasf docker-compose.yml || hasf compose.yaml; } && add TOOLING "Docker"
hasf .github/workflows && add TOOLING "GitHub Actions"
hasf vercel.json && add TOOLING "Vercel"
hasf netlify.toml && add TOOLING "Netlify"
hasf turbo.json && add TOOLING "Turborepo"

# Gerenciador de pacotes
hasf pnpm-lock.yaml && PKG_MGR="pnpm"
[ -z "$PKG_MGR" ] && hasf yarn.lock && PKG_MGR="yarn"
[ -z "$PKG_MGR" ] && hasf bun.lockb && PKG_MGR="bun"
[ -z "$PKG_MGR" ] && hasf package-lock.json && PKG_MGR="npm"

# Monorepo?
MONOREPO="não"
{ hasf turbo.json || hasf pnpm-workspace.yaml || { hasf package.json && grep -q '"workspaces"' "$TARGET/package.json"; }; } && MONOREPO="sim"

# ── Automações sugeridas (só SUGESTÃO em project/tech-stack.md — nada é aplicado) ──
# Cada item diz como ativar; o lead só aplica com OK explícito do usuário.
FMT_TOOLS=""
{ hasf .prettierrc || hasf .prettierrc.json || hasf .prettierrc.js || hasf .prettierrc.cjs || hasf .prettierrc.mjs \
  || hasf .prettierrc.yaml || hasf .prettierrc.yml || hasf prettier.config.js || hasf prettier.config.cjs \
  || hasf prettier.config.mjs || pkg_has '"prettier"'; } && FMT_TOOLS="${FMT_TOOLS}${FMT_TOOLS:+, }Prettier"
{ hasf .eslintrc || hasf .eslintrc.js || hasf .eslintrc.cjs || hasf .eslintrc.json || hasf .eslintrc.yml \
  || hasf eslint.config.js || hasf eslint.config.mjs || hasf eslint.config.cjs || hasf eslint.config.ts \
  || pkg_has '"eslint"'; } && FMT_TOOLS="${FMT_TOOLS}${FMT_TOOLS:+, }ESLint"
{ hasf biome.json || hasf biome.jsonc || pkg_has '"@biomejs/biome"'; } && FMT_TOOLS="${FMT_TOOLS}${FMT_TOOLS:+, }Biome"
# Caminho relativo por expansão de parâmetro (nunca `sed "s|^$TARGET/||"`: um "|" ou "[" no
# caminho quebrava o sed em silêncio e ENV_FILES saía vazio).
_env_raw="$(find "$TARGET" -maxdepth 3 \( -name node_modules -o -name .git -o -name .venv -o -name vendor \) -prune \
  -o -type f \( -name '.env' -o -name '.env.*' \) -print 2>/dev/null)"
_env_rc=$?
[ "$_env_rc" -eq 0 ] || echo "AVISO: o find de arquivos .env terminou com erro ($_env_rc) — alguma subpasta ilegível; a lista pode estar incompleta." >&2
_env_rel=""
while IFS= read -r p; do
  [ -n "$p" ] || continue
  _env_rel="${_env_rel}${p#"$TARGET"/}
"
done <<EOF_ENV
$_env_raw
EOF_ENV
ENV_FILES="$(printf '%s' "$_env_rel" | sort | head -5 | tr '\n' ' ' | sed 's/ *$//')"
LOCKFILES=""
for lf in package-lock.json pnpm-lock.yaml yarn.lock bun.lockb poetry.lock Cargo.lock; do
  hasf "$lf" && LOCKFILES="${LOCKFILES}${LOCKFILES:+, }$lf"
done
AUTOMATIONS=""
add_auto() { AUTOMATIONS="${AUTOMATIONS}- $1
"; }
[ -n "$FMT_TOOLS" ] && add_auto "**Formatar/lintar ao editar** (detectado: $FMT_TOOLS): hook \`PostToolUse\` (matcher \`Edit|Write|MultiEdit\`) que roda o formatador/linter no arquivo editado. Como ativar: o lead propõe o comando exato do projeto e registra em \`.claude/settings.json\` só com o seu OK."
[ -n "$ENV_FILES" ] && add_auto "**Bloquear edição de .env** (encontrado: $ENV_FILES): hook opcional \`guard-env-files.sh\` (\`.env.example\`/\`.sample\`/\`.template\` continuam editáveis). Como ativar: a partir do CT, \`install-to-project.sh --with-env-guard\` — só com o seu OK."
[ -n "$LOCKFILES" ] && add_auto "**Não editar lockfile à mão** ($LOCKFILES): lockfile muda só pelo gerenciador de pacotes. O mesmo \`guard-env-files.sh\` bloqueia a edição manual. Como ativar: \`install-to-project.sh --with-env-guard\` — só com o seu OK."
[ -n "$FRAMEWORKS" ] && add_auto "**MCP de documentação** (framework: $FRAMEWORKS): considerar o MCP context7 para consultar a doc atual do framework em vez de depender de memória. Como ativar: \`claude mcp add\` pelo usuário — só com o seu OK (servidor externo)."
if [ -n "$AUTOMATIONS" ]; then
  AUTOMATIONS_MD="## Automações sugeridas (não aplicadas)

> Só sugestões, detectadas dos arquivos do projeto. **Nada aqui foi ativado.** O lead mostra a lista e aplica cada item só com o OK do usuário.

$AUTOMATIONS"
else
  AUTOMATIONS_MD=""
fi

# ── Mapa de módulos ──────────────────────────────────────────────────────────
MODULE_DIRS=""
for base in src app lib packages apps server api components services modules; do
  [ -d "$TARGET/$base" ] || continue
  # Diretórios de 1º nível dentro do base
  while IFS= read -r d; do
    [ -n "$d" ] && MODULE_DIRS="$MODULE_DIRS$base/$d\n"
  done <<EOF2
$(find "$TARGET/$base" -maxdepth 1 -mindepth 1 -type d -not -name 'node_modules' -exec basename {} \; 2>/dev/null | sort)
EOF2
done

# ── Dry-run: só reporta ──────────────────────────────────────────────────────
if [ "$DRY" -eq 1 ]; then
  echo "--- DRY-RUN ---"
  echo "Modo       : $([ "$REPAIR" -eq 1 ] && echo repair || { [ "$FORCE" -eq 1 ] && echo "force (com backup)" || echo create; })"
  echo "Squads     : ${SQUADS_DETECTED:-—}"
  echo "Áreas      : $AREAS"
  echo "Linguagens : ${LANGS:-(nenhuma detectada)}"
  echo "Frameworks : ${FRAMEWORKS:-—}"
  echo "Styling/UI : ${STYLING:-—}"
  echo "DB/ORM     : ${DB:-—}"
  echo "Testing    : ${TESTING:-—}"
  echo "Tooling    : ${TOOLING:-—}"
  echo "Pkg manager: ${PKG_MGR:-—}  ·  Monorepo: $MONOREPO"
  echo "Módulos    :"
  printf "%b" "$MODULE_DIRS" | sed 's/^/  - /'
  exit 0
fi

# ── Migração de layout antigo (só --repair; mv, nunca rm; tudo logado) ────────
if [ "$REPAIR" -eq 1 ] && [ -d "$SM/agents" ]; then
  n_squads=$(printf '%s\n' $SQUADS_LIST | grep -c .)
  for old in "$SM/agents"/*/; do
    [ -d "$old" ] || continue
    ob="$(basename "$old")"
    case " $KNOWN_SQUADS " in *" $ob "*) continue ;; esac   # já é pasta de squad
    if [ "$n_squads" -eq 1 ]; then
      dest="$SM/agents/$SQUADS_LIST/$ob"
      if [ -e "$dest" ]; then
        echo "  migração: agents/$ob/ NÃO movida — agents/$SQUADS_LIST/$ob/ já existe (resolva à mão)"
      else
        mkdir -p "$SM/agents/$SQUADS_LIST" || fail "criar agents/$SQUADS_LIST/ (migração de layout antigo)"
        mv "$old" "$dest" || fail "mover agents/$ob/ para agents/$SQUADS_LIST/$ob/ (migração de layout antigo)"
        echo "  migração: agents/$ob/ → agents/$SQUADS_LIST/$ob/"
      fi
    else
      echo "  migração: agents/$ob/ sem squad — ambíguo com ${n_squads} squads instaladas ($SQUADS_LIST); mova à mão para agents/<squad>/$ob/"
    fi
  done
fi
if [ "$REPAIR" -eq 1 ] && [ -d "$SM/pm" ]; then
  case " $SQUADS_LIST " in
    *" pm "*)
      mkdir -p "$SM/agents/pm" || fail "criar agents/pm/ (migração de layout antigo)"
      for f in "$SM/pm"/*.md; do
        [ -f "$f" ] || continue
        fb="$(basename "$f")"
        if [ -e "$SM/agents/pm/$fb" ]; then
          echo "  migração: pm/$fb NÃO movido — agents/pm/$fb já existe"
        else
          mv "$f" "$SM/agents/pm/$fb" || fail "mover pm/$fb para agents/pm/$fb (migração de layout antigo)"
          echo "  migração: pm/$fb → agents/pm/$fb"
        fi
      done
      rmdir "$SM/pm" 2>/dev/null && echo "  migração: pm/ vazia removida (rmdir)" ;;
    *) echo "  migração: docs/smart-memory/pm/ existe mas a squad pm não está instalada — deixada como está" ;;
  esac
fi

# ── Geração ──────────────────────────────────────────────────────────────────

mkdir -p "$SM"/project "$SM"/decisions \
         "$SM"/stories/backlog "$SM"/stories/active "$SM"/stories/in-review "$SM"/stories/done \
         "$SM"/_inbox "$SM"/_archive || fail "criar a estrutura de pastas em $SM"
for area in $AREAS; do
  mkdir -p "$SM/agents/$area" || fail "criar a pasta agents/$area/"
done

# _inbox/ — anotações baratas durante a sessão; consolidação em lote no *compact
[ -e "$SM/_inbox/.gitkeep" ] || touch "$SM/_inbox/.gitkeep" || fail "criar _inbox/.gitkeep"

# DIGEST.md por área de agente — porta de entrada da leitura em camadas (L0).
# Formato v3: fatos atômicos datados (Core / Contexto recente / Apontadores).
for area in $AREAS; do
  DPATH="$SM/agents/$area/DIGEST.md"
  want "$DPATH" || continue
  cat > "$DPATH" <<EOF || fail "gravar agents/$area/DIGEST.md"
---
kind: digest
area: $area
updated: $DATE
---
# DIGEST — $area

## Core (permanente)
<!-- fatos atômicos duráveis, 1 linha cada, com data. Fato novo SUBSTITUI o antigo. -->
- [$DATE] Área criada pelo discovery — sem fatos registrados ainda.

## Contexto recente (expira em ~14 dias se não renovado)
<!-- - [YYYY-MM-DD] {estado em andamento} -->

## Apontadores
<!-- - [[nota-relevante]] — por que importa (1 linha) -->

<!-- Regras: ~40 linhas por DIGEST (máx 60) · bullets ≤200 chars · nada de prosa.
     Fato novo SUBSTITUI o antigo (mesma linha, data nova) — não acumule histórico. -->
EOF
done

# _archive/ — arquivo morto (fora do working set). Nunca lido no bootstrap nem pelos agentes.
if want "$SM/_archive/README.md"; then
cat > "$SM/_archive/README.md" <<EOF || fail "gravar _archive/README.md"
---
title: "Arquivo Morto (_archive)"
type: readme
agent: team-os (discovery)
created: $DATE
tags: [archive]
---

# _archive — conteúdo frio compactado

Esta pasta guarda o que saiu do **working set** da smart-memory via \`/team-os *compact\`:
stories concluídas, QA/planos antigos, logs append-only esfriados, notas expiradas (TTL)
e inbox já consolidado.

- **Não é lido** no bootstrap do team-os nem pelos agentes (o \`weigh-memory.sh\` o exclui do peso).
- Conteúdo **movido, nunca deletado** — nada se perde.
- Os LEDGERs (\`stories/done/LEDGER.md\` e \`_archive/LEDGER.md\`) indexam o que foi arquivado.
- Consulte um item aqui **só** quando um LEDGER apontar que você precisa dele.
EOF
fi

# Links nominais dos DIGESTs por área
AGENT_LINKS=""
for area in $AREAS; do
  AGENT_LINKS="${AGENT_LINKS}- [[agents/$area/DIGEST]] — resumo vivo da área $area (squad ${area%%/*})
"
done

# Stories ativas existentes (repair/força em memória viva) — lista nominal
ACTIVE_LINKS=""
while IFS= read -r s; do
  [ -n "$s" ] || continue
  b="$(basename "$s" .md)"
  ACTIVE_LINKS="${ACTIVE_LINKS}- [[stories/active/$b]]
"
done <<EOF
$(find "$SM/stories/active" -maxdepth 1 -type f -name '*.md' 2>/dev/null | sort)
EOF
[ -z "$ACTIVE_LINKS" ] && ACTIVE_LINKS="<!-- sem stories ativas — o architect move stories para cá e as lista aqui -->
"

# RETOMADA.md (molde — o `*handoff` do team-os o regenera; nunca sobrescrito em --repair)
if want "$SM/RETOMADA.md"; then
cat > "$SM/RETOMADA.md" <<EOF || fail "gravar RETOMADA.md"
# RETOMADA — $PROJECT_NAME

Atualizado: $DATE

> Ponto de retomada: lido ANTES do INDEX. Até 60 linhas. Regenerado por \`/team-os *handoff\`; validado por \`check-retomada.sh\`.

## Estado
<!-- 2-4 linhas: onde o projeto está agora -->

## Stories ativas
<!-- uma linha por story: [[stories/active/<id>-<slug>]] — status -->

## Decisões vigentes
<!-- até 5 rulings da última rodada: decisão — porquê -->

## Próximos 3 passos
1. <!-- passo -->
2. <!-- passo -->
3. <!-- passo -->

## Não reler
<!-- o que já está pronto/arquivado e não precisa ser aberto de novo -->

## Conta nova em 1 passo
Abrir sessão no projeto e rodar \`/team-os *retomar\` (lê este arquivo + stories ativas e re-spawna só o necessário).
EOF
fi

# INDEX.md (MOC raiz)
if want "$SM/INDEX.md"; then
cat > "$SM/INDEX.md" <<EOF || fail "gravar INDEX.md"
---
title: "Smart-Memory — $PROJECT_NAME"
type: index
agent: team-os (discovery)
created: $DATE
updated: $DATE
tags: [index, smart-memory]
---

# Smart-Memory — $PROJECT_NAME

> Gerado pelo Discovery Engine do team-os em $DATE a partir do codebase. Enriqueça os pontos marcados com \`<!-- TODO -->\`.

## Projeto
- [[project/overview]] — Visão geral
- [[project/tech-stack]] — Stack tecnológico (detectado)
- [[project/conventions]] — Padrões de código

## Arquitetura
- [[project/architecture]] — Visão arquitetural

## Módulos
- [[project/modules]] — Mapa de módulos + God Nodes

## Stories
- [[stories/BACKLOG]] — Backlog master

### Ativas
$ACTIVE_LINKS
## DIGESTs por área — agents/<squad>/<área>/ (porta de entrada L0)
$AGENT_LINKS
## Decisões em vigor (≤15 linhas — o archivist mantém no \`*compact\`)
<!-- - [[decisions/<nota>]] — decisão em 1 frase -->

## Inbox
- \`_inbox/\` — anotações baratas da sessão; consolidadas em lote no \`*compact\` (archivist)
EOF
fi

# project/overview.md
if want "$SM/project/overview.md"; then
cat > "$SM/project/overview.md" <<EOF || fail "gravar project/overview.md"
---
title: "Visão Geral — $PROJECT_NAME"
type: overview
agent: team-os (discovery)
created: $DATE
updated: $DATE
tags: [project]
---

# Visão Geral — $PROJECT_NAME

**Domínio / propósito:** <!-- TODO: o que este projeto faz e para quem (o discovery não infere isso do código) -->

**Stack resumido:** ${FRAMEWORKS:-${LANGS:-—}}${DB:+ · $DB}

**Tipo:** $([ "$MONOREPO" = "sim" ] && echo "Monorepo" || echo "Repositório único")

## Estado atual
<!-- TODO: maturidade, o que já existe, o que está em construção -->
EOF
fi

# project/tech-stack.md
if want "$SM/project/tech-stack.md"; then
cat > "$SM/project/tech-stack.md" <<EOF || fail "gravar project/tech-stack.md"
---
title: "Tech Stack — $PROJECT_NAME"
type: overview
agent: team-os (discovery)
created: $DATE
updated: $DATE
tags: [project, tech-stack]
---

# Tech Stack (detectado)

| Categoria | Detectado |
|---|---|
| Linguagens | ${LANGS:-—} |
| Frameworks | ${FRAMEWORKS:-—} |
| Styling / UI | ${STYLING:-—} |
| Banco / ORM | ${DB:-—} |
| Testes | ${TESTING:-—} |
| Tooling | ${TOOLING:-—} |
| Pkg manager | ${PKG_MGR:-—} |
| Monorepo | $MONOREPO |

> Detectado automaticamente dos manifestos do projeto. Confirme/complete o que faltar.

$AUTOMATIONS_MD
EOF
fi

# project/conventions.md
if want "$SM/project/conventions.md"; then
cat > "$SM/project/conventions.md" <<EOF || fail "gravar project/conventions.md"
---
title: "Convenções — $PROJECT_NAME"
type: overview
agent: team-os (discovery)
created: $DATE
updated: $DATE
tags: [project, conventions]
---

# Convenções de código

- **Gerenciador de pacotes:** ${PKG_MGR:-—}
- **TypeScript:** $(hasf tsconfig.json && echo "sim (tsconfig.json presente)" || echo "—")
- **Lint/format:** $(lf="$(echo "$TOOLING" | grep -o 'ESLint\|Prettier' | awk '{ if (NR > 1) printf(" · "); printf("%s", $0) } END { print "" }')"; echo "${lf:-—}")
- **Estrutura:** $([ "$MONOREPO" = "sim" ] && echo "monorepo (workspaces)" || echo "app único")

## Padrões observados
<!-- TODO: naming, organização de pastas, padrões de import, etc. (enriquecer ao explorar) -->
EOF
fi

# project/architecture.md
if want "$SM/project/architecture.md"; then
cat > "$SM/project/architecture.md" <<EOF || fail "gravar project/architecture.md"
---
title: "Arquitetura — $PROJECT_NAME"
type: overview
agent: team-os (discovery)
created: $DATE
updated: $DATE
tags: [architecture]
---

# Arquitetura — $PROJECT_NAME

\`\`\`mermaid
flowchart TD
  user[Usuário] --> app[$PROJECT_NAME]
$(printf "%b" "$MODULE_DIRS" | sed 's#.*/##' | awk 'NF{printf "  app --> m_%s[%s]\n", NR, $0}')
\`\`\`

<!-- TODO: refinar o diagrama com as relações reais entre os módulos -->
EOF
fi

# project/modules.md (mapa de módulos + God Nodes — lido pelos implementers antes de codar)
if want "$SM/project/modules.md"; then
cat > "$SM/project/modules.md" <<EOF || fail "gravar project/modules.md"
---
title: "Módulos — $PROJECT_NAME"
type: overview
agent: team-os (discovery)
created: $DATE
updated: $DATE
tags: [modules]
---

# Mapa de Módulos — $PROJECT_NAME

$(printf "%b" "$MODULE_DIRS" | while IFS= read -r mod; do
  [ -n "$mod" ] || continue
  files="$(find "$TARGET/$mod" -maxdepth 1 -mindepth 1 -not -name 'node_modules' -not -name '.DS_Store' -not -name "Icon"$'\r' -exec basename {} \; 2>/dev/null | sort | head -12 | awk '{ if (NR > 1) printf(", "); printf("%s", $0) } END { print "" }')"
  printf '## \140%s\140\n**Responsabilidade:** <!-- TODO -->\n\n1º nível: %s\n\n' "$mod" "${files:-—}"
done)

## God Nodes
<!-- TODO: arquivos críticos / de alto acoplamento que exigem testes + QA formal ao serem tocados.
     Liste paths \`src/...\` aqui (um por linha). Os implementers grep esta seção antes de implementar. -->
EOF
fi

# stories/BACKLOG.md
if want "$SM/stories/BACKLOG.md"; then
cat > "$SM/stories/BACKLOG.md" <<EOF || fail "gravar stories/BACKLOG.md"
---
title: "Backlog — $PROJECT_NAME"
type: backlog
agent: team-os (discovery)
created: $DATE
updated: $DATE
tags: [backlog]
---

# Backlog

| Story | Título | Complexidade | Status | Owner |
|---|---|---|---|---|
<!-- architect adiciona stories aqui -->
EOF
fi

# Conta o que foi gerado
MOD_COUNT="$(printf "%b" "$MODULE_DIRS" | grep -c . || true)"
MODE_LABEL="create"
[ "$REPAIR" -eq 1 ] && MODE_LABEL="repair (só o que faltava)"
[ "$FORCE" -eq 1 ] && MODE_LABEL="force (sobrescrito com backup em _archive/pre-force-$DATE/)"
echo "DONE: smart-memory gerada em $SM  [modo: $MODE_LABEL]"
echo "  squads: ${SQUADS_DETECTED:-—}"
echo "  áreas de agents/: $AREAS"
echo "  módulos mapeados: ${MOD_COUNT:-0}"
echo "  stack: ${FRAMEWORKS:-${LANGS:-—}}${DB:+ · $DB}"
echo "PRÓXIMO: o agente enriquece os <!-- TODO --> (domínio, responsabilidades) e o architect cria stories."
exit 0
