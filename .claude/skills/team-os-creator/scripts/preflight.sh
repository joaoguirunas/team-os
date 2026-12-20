#!/usr/bin/env bash
# preflight.sh — pré-condições do pack: python3, git e bash (obrigatórios) + criar agentes
# Exit 0: ok (mostra status)
# Exit 1: bloqueante (mostra orientação)

ERRORS=0
WARNINGS=0

# Check 0: ferramentas básicas do pack (python3, git, bash) — avisa o que falta e como instalar
os_hint() {
  case "$(uname -s 2>/dev/null)" in
    Darwin) echo "macOS: instale as Xcode Command Line Tools (xcode-select --install) ou Homebrew (brew install $1)" ;;
    Linux)  echo "Linux/WSL: sudo apt install $1  (ou o gerenciador da sua distro)" ;;
    *)      echo "Windows: use o WSL (Ubuntu) e instale lá: sudo apt install $1" ;;
  esac
}
if ! command -v python3 >/dev/null 2>&1; then
  echo "❌ python3 não encontrado — usado por hooks, *install, *propagate e geração de páginas."
  echo "   $(os_hint python3)"
  ERRORS=$((ERRORS + 1))
else
  PYV=$(python3 -c 'import sys; print("%d.%d" % sys.version_info[:2])' 2>/dev/null)
  echo "✅ python3 $PYV"
  python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)' 2>/dev/null \
    || { echo "⚠️  python3 $PYV < 3.10 — ok para o pack, mas a skill seo pede 3.10+ (CLAUDE_SEO_PYTHON)."; WARNINGS=$((WARNINGS + 1)); }
fi
if ! command -v git >/dev/null 2>&1; then
  echo "❌ git não encontrado — travas de segurança, scan de projetos e *update dependem dele."
  echo "   $(os_hint git)"
  ERRORS=$((ERRORS + 1))
else
  echo "✅ git $(git --version 2>/dev/null | awk '{print $3}')"
fi
if ! command -v bash >/dev/null 2>&1; then
  echo "❌ bash não encontrado — todos os hooks e scripts do pack são bash."
  echo "   $(os_hint bash)"
  ERRORS=$((ERRORS + 1))
else
  echo "✅ bash ${BASH_VERSION:-$(bash --version 2>/dev/null | head -1)}"
fi

# Check 1: skills CLI disponível (pra instalar do skills.sh)
if ! command -v npx >/dev/null 2>&1; then
  echo "⚠️  npx não encontrado — só necessário para instalar skills externas do skills.sh (Node.js: https://nodejs.org/)."
  WARNINGS=$((WARNINGS + 1))
fi

# Check 2: .claude/agents/ existe ou pode ser criada
if [ ! -d ".claude/agents" ]; then
  mkdir -p .claude/agents 2>/dev/null || {
    echo "❌ Não consegui criar .claude/agents/ — permissão?"
    ERRORS=$((ERRORS + 1))
  }
fi

# Check 3: .claude/skills/ existe ou pode ser criada
if [ ! -d ".claude/skills" ]; then
  mkdir -p .claude/skills 2>/dev/null || {
    echo "❌ Não consegui criar .claude/skills/ — permissão?"
    ERRORS=$((ERRORS + 1))
  }
fi

# Check 4: agentes existentes (warning, não erro)
EXISTING=0
if [ -d ".claude/agents" ]; then
  EXISTING=$(find .claude/agents -maxdepth 1 -name "*.md" -type f 2>/dev/null | wc -l | tr -d ' ')
fi

if [ $ERRORS -gt 0 ]; then
  exit 1
fi

echo "STATUS=ok"
echo "WARNINGS=$WARNINGS"
echo "EXISTING_AGENTS=$EXISTING"
if [ $EXISTING -gt 0 ]; then
  echo "EXISTING_LIST=$(find .claude/agents -maxdepth 1 -name "*.md" -type f -exec basename {} .md \; 2>/dev/null | sort | tr '\n' ',' | sed 's/,$//')"
fi

exit 0
