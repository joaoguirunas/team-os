#!/usr/bin/env bash
# publish-public.sh — monta uma cópia LIMPA do pack numa pasta-espelho do repositório público.
# SÓ DO MANTENEDOR. Nunca dá push.
#
# Por que existe: o Git local do CT rastreia arquivos privados (docs/smart-memory/, .team-os/).
# Publicar a main como está vazaria memória privada. Aqui só vai o que está no pack-manifest.json
# (mais pack-manifest.json, docs/agentes.html, .github/workflows/audit.yml e .gitignore).
#
# Uso: publish-public.sh <pasta-espelho> [--tag vX.Y.Z] [--dry-run]
#   <pasta-espelho>  um clone do repositório público (precisa ser um repositório git)
#   --tag vX.Y.Z     tag anotada a criar no espelho (padrão: v + conteúdo de VERSION)
#   --dry-run        copia para uma pasta temporária, mostra o diff contra o espelho e NÃO altera
#                    o espelho (sem cópia, sem commit, sem tag)
#
# O que faz, em ordem:
#   1. exige o arquivo .team-os-maintainer; confere pack-manifest.json (--check) e a versão;
#   2. RECUSA (exit 1) se algum arquivo a publicar for privado — caminho em docs/smart-memory/,
#      .team-os/, .team-os-maintainer, .env*, .mcp.json, settings.local.json — ou se o CONTEÚDO
#      tiver caminho de máquina do usuário REAL desta máquina (/Users/<ele>, /home/<ele>) ou qualquer
#      C:\Users\<nome>; exemplos genéricos (/Users/<genérico>, $USER, <nome>) passam; symlink é recusado
#      e binário é pulado com aviso (SKIPPED_BINARY=);
#   3. sem --dry-run: copia os arquivos para o espelho (e apaga do espelho o que saiu do manifest);
#   4. mostra o diff (git status/diff --stat do espelho);
#   5. sem --dry-run: cria o commit "release: vX.Y.Z" e a tag anotada vX.Y.Z NO ESPELHO;
#   6. IMPRIME o comando de push. Este script NUNCA executa push.
#
# Saída KEY=value (PUBLISH_VERSION, PUBLISH_FILES, REFUSED=<motivo: arquivo>, PUBLISH_COMMIT,
# PUBLISH_TAG, PUSH_COMMAND, ERROR). Exit: 0 ok · 1 erro/recusa. Bash 3.2-safe.

set -u

HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../../.." && pwd)"
MIRROR=""; TAG=""; DRY=0

while [ $# -gt 0 ]; do
  case "$1" in
    --dry-run) DRY=1; shift ;;
    --tag)     [ $# -ge 2 ] || { echo "ERROR=--tag precisa de um valor"; exit 1; }; TAG="$2"; shift 2 ;;
    -h|--help) sed -n '2,29p' "$0"; exit 0 ;;
    -*)        echo "ERROR=argumento desconhecido: $1"; exit 1 ;;
    *)         [ -z "$MIRROR" ] && MIRROR="$1" || { echo "ERROR=pasta-espelho duplicada: $1"; exit 1; }; shift ;;
  esac
done

die() { echo "ERROR=$*"; exit 1; }

[ -n "$MIRROR" ] || die "informe a pasta-espelho: publish-public.sh <pasta-espelho> [--tag vX.Y.Z] [--dry-run]"
[ -f "$ROOT/.team-os-maintainer" ] || die "publicar é só do mantenedor: falta o arquivo .team-os-maintainer na raiz do pack"
command -v git >/dev/null 2>&1 || die "git não encontrado"
command -v python3 >/dev/null 2>&1 || die "python3 não encontrado"
[ -d "$MIRROR" ] || die "a pasta-espelho não existe: $MIRROR"
MIRROR="$(cd "$MIRROR" && pwd)"
[ "$MIRROR" != "$ROOT" ] || die "a pasta-espelho não pode ser o próprio CT"
git -C "$MIRROR" rev-parse --is-inside-work-tree >/dev/null 2>&1 || die "a pasta-espelho não é um repositório git (use um clone do repositório público)"
[ "$(git -C "$MIRROR" rev-parse --show-toplevel)" -ef "$MIRROR" ] || die "a pasta-espelho não é a raiz de um repositório git"
[ -f "$ROOT/pack-manifest.json" ] || die "falta pack-manifest.json (rode pack-manifest.sh)"
[ -f "$ROOT/VERSION" ] || die "falta VERSION"

bash "$HERE/pack-manifest.sh" --root "$ROOT" --check >/dev/null 2>&1 \
  || die "pack-manifest.json desatualizado — rode pack-manifest.sh antes de publicar"

VERSION="$(tr -d ' \r\n' < "$ROOT/VERSION")"
[ -n "$TAG" ] || TAG="v$VERSION"
printf '%s' "$TAG" | grep -Eq '^v[0-9]+\.[0-9]+\.[0-9]+$' || die "tag inválida '$TAG' (esperado vX.Y.Z)"
echo "PUBLISH_VERSION=$VERSION"
echo "PUBLISH_TAG=$TAG"
echo "PUBLISH_MIRROR=$MIRROR"

# lista do que publicar: manifest + extras públicos que não são do manifest
LIST="$(mktemp "${TMPDIR:-/tmp}/publish-public.XXXXXX")" || die "não consegui criar arquivo temporário"
STAGE=""
cleanup() { rm -f "$LIST"; [ -n "$STAGE" ] && rm -rf "$STAGE"; }
trap cleanup EXIT

python3 - "$ROOT" > "$LIST" <<'PY' || die "não consegui ler o pack-manifest.json"
import json, os, sys
root = sys.argv[1]
files = list(json.load(open(os.path.join(root, "pack-manifest.json"), encoding="utf-8"))["files"])
for extra in ("pack-manifest.json", "docs/agentes.html", ".github/workflows/audit.yml", ".gitignore"):
    if extra not in files and os.path.isfile(os.path.join(root, extra)):
        files.append(extra)
for f in sorted(set(files)):
    print(f)
PY

# 2. barreira de privacidade
REFUSED=0
refuse() { echo "REFUSED=$1: $2"; REFUSED=1; }
# Caminho de máquina: só conta se o nome for o de uma pessoa real. Exemplos de terceiros
# (pasta de usuário genérica de terceiros) e placeholders ($USER, <nome>) passam. Recusa o usuário
# desta máquina (login e nome da pasta pessoal; extras em PUBLISH_PRIVATE_NAMES, separados por vírgula)
# e QUALQUER nome em caminho do Windows (C:\Users\<nome>), que não dá para conferir.
REAL_NAMES="$(id -un 2>/dev/null) $(basename "${HOME:-/}") $(printf '%s' "${PUBLISH_PRIVATE_NAMES:-}" | tr ',' ' ')"
GENERIC='^(me|you|user|username|name|your|yourname|shared|public|guest|nobody|data|admin|default|john|jdoe|robo|ubuntu|runner|vagrant|pi|ros|home|root|x|foo|bar|example|test)$'
is_real_name() {  # is_real_name <nome> → 0 se for o usuário real desta máquina
  local n="$1" r lc
  lc="$(printf '%s' "$n" | tr 'A-Z' 'a-z')"
  printf '%s' "$lc" | grep -Eq "$GENERIC" && return 1
  for r in $REAL_NAMES; do
    [ -n "$r" ] || continue
    [ "$lc" = "$(printf '%s' "$r" | tr 'A-Z' 'a-z')" ] && return 0
  done
  return 1
}
TERMS_FILE="${PUBLISH_PRIVATE_TERMS_FILE:-$ROOT/.team-os/nomes-privados.txt}"
if [ -f "$TERMS_FILE" ]; then   # tira comentários e linhas vazias para o grep -f
  _t="$(mktemp)"; grep -v '^[[:space:]]*#' "$TERMS_FILE" | grep -v '^[[:space:]]*$' > "$_t"; TERMS_FILE="$_t"
fi
N=0
while IFS= read -r f; do
  [ -n "$f" ] || continue
  case "$f" in
    docs/smart-memory/*|*/docs/smart-memory/*) refuse "pasta privada (smart-memory)" "$f" ;;
    .team-os/*|*/.team-os/*)                   refuse "pasta privada (.team-os)" "$f" ;;
    .team-os-maintainer|*/.team-os-maintainer) refuse "arquivo do mantenedor" "$f" ;;
    .env|.env.*|*/.env|*/.env.*)               refuse "arquivo de segredos (.env)" "$f" ;;
    .mcp.json|*/.mcp.json)                     refuse "arquivo de segredos (.mcp.json)" "$f" ;;
    *settings.local.json)                      refuse "configuração local da máquina" "$f" ;;
  esac
  if [ -L "$ROOT/$f" ]; then
    refuse "symlink (pode apontar para fora do pack)" "$f"; continue
  fi
  if [ ! -f "$ROOT/$f" ]; then
    refuse "arquivo listado não existe" "$f"; continue
  fi
  N=$((N + 1))
  if ! grep -Iq . "$ROOT/$f" 2>/dev/null && [ -s "$ROOT/$f" ]; then   # binário: não dá para varrer
    echo "SKIPPED_BINARY=$f (conteúdo não varrido)"; continue
  fi
  bad=""
  for pre in 'Users' 'home'; do
    for nm in $(grep -Eo "(^|[^A-Za-z0-9_$./-])/$pre/[A-Za-z0-9_.-]+" "$ROOT/$f" 2>/dev/null | sed "s#.*/$pre/##" | sort -u); do
      nm="${nm%.}"
      is_real_name "$nm" && bad="/$pre/$nm"
    done
  done
  for nm in $(grep -Eo '[A-Za-z]:[\\/]Users[\\/][A-Za-z0-9_.-]+' "$ROOT/$f" 2>/dev/null | sed 's#.*Users[\\/]##' | sort -u); do
    printf '%s' "$nm" | grep -Eiq "$GENERIC" || bad="C:\\Users\\$nm"
  done
  [ -n "$bad" ] && refuse "caminho de máquina no conteúdo ($bad)" "$f"
  # Nomes privados (negócios, clientes, pessoas): 1 por linha em .team-os/nomes-privados.txt
  # (pasta privada, nunca publicada; linhas com # são comentário) ou PUBLISH_PRIVATE_TERMS_FILE.
  if [ -f "$TERMS_FILE" ]; then
    hit="$(grep -Fiof "$TERMS_FILE" "$ROOT/$f" 2>/dev/null | head -1)"
    [ -n "$hit" ] && refuse "nome privado no conteúdo ($hit)" "$f"
  fi
done < "$LIST"
if [ "$REFUSED" = "1" ]; then
  die "publicação RECUSADA: há conteúdo privado ou específico de máquina (veja REFUSED= acima). Nada foi copiado."
fi
echo "PUBLISH_FILES=$N"

# 3. copia (no dry-run, para uma pasta temporária que simula o espelho)
TARGET="$MIRROR"
if [ "$DRY" = "1" ]; then
  STAGE="$(mktemp -d "${TMPDIR:-/tmp}/publish-public-stage.XXXXXX")" || die "não consegui criar pasta temporária"
  (cd "$MIRROR" && tar -cf - --exclude=.git .) | (cd "$STAGE" && tar -xf -) || die "não consegui simular o espelho"
  TARGET="$STAGE"
fi

# o que saiu do manifest desde a última publicação (lido do manifest que o espelho já tem)
if [ -f "$MIRROR/pack-manifest.json" ]; then
  python3 - "$MIRROR/pack-manifest.json" "$LIST" <<'PY' | while IFS= read -r old; do
import json, sys
try:
    old = set(json.load(open(sys.argv[1], encoding="utf-8"))["files"])
except Exception:
    old = set()
new = set(l.strip() for l in open(sys.argv[2], encoding="utf-8"))
for f in sorted(old - new):
    print(f)
PY
    [ -n "$old" ] && rm -f "$TARGET/$old"
  done
fi

while IFS= read -r f; do
  [ -n "$f" ] || continue
  mkdir -p "$TARGET/$(dirname "$f")"
  cp -p "$ROOT/$f" "$TARGET/$f"
done < "$LIST"

# 4. diff
echo "── diff contra o espelho"
if [ "$DRY" = "1" ]; then
  diff -rq --exclude=.git "$MIRROR" "$TARGET" | sed 's#^#DIFF: #' | head -200
  echo "DRY_RUN=1"
  echo "NOTE=dry-run: o espelho NÃO foi alterado (sem cópia, commit nem tag)."
else
  git -C "$MIRROR" add -A
  git -C "$MIRROR" status --short | head -200
  git -C "$MIRROR" diff --cached --stat | tail -5
fi

# 5. commit + tag no espelho
if [ "$DRY" != "1" ]; then
  git -C "$MIRROR" rev-parse -q --verify "refs/tags/$TAG" >/dev/null 2>&1 && die "a tag $TAG já existe no espelho"
  git -C "$MIRROR" commit -q -m "release: $TAG" || die "git commit no espelho falhou (nada mudou? confira user.name/user.email)"
  git -C "$MIRROR" tag -a "$TAG" -m "team-os $TAG" || die "commit criado, mas a tag falhou"
  echo "PUBLISH_COMMIT=$(git -C "$MIRROR" rev-parse --short HEAD)"
fi

# 6. só imprime o push
BR="$(git -C "$MIRROR" symbolic-ref --short HEAD 2>/dev/null || echo main)"
echo "PUSH_COMMAND=git -C \"$MIRROR\" push origin $BR $TAG"
echo "NOTE=este script nunca dá push. Rode o PUSH_COMMAND acima quando quiser publicar."
exit 0
