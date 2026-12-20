# Discovery Engine e leitura em camadas (detalhe)

> Movido do SKILL.md (M18).

Quando `docs/smart-memory/` não existe, o team-os **não cria scaffolding vazio** — ele faz *discovery* do projeto real e popula a base com conteúdo verdadeiro. Isso roda ANTES do Team Design, porque é o contexto que todos os agentes vão ler.

**Processo de discovery:**
1. **Rodar o script determinístico** (faz a detecção e gera a base populada):
   ```bash
   bash "${CLAUDE_PROJECT_DIR:-$(git rev-parse --show-toplevel 2>/dev/null || pwd)}/.claude/skills/team-os/scripts/discovery.sh"          # ou --dry-run para só inspecionar
   ```
   Detecta stack e módulos e gera `INDEX.md` (linka `[[agents/<squad>/<área>/DIGEST]]` e `[[stories/active/]]`), `project/*.md`, `stories/BACKLOG.md` + `stories/{backlog,active,in-review,done}/`, `decisions/`, `_inbox/` e as áreas **`agents/<squad>/<área>/`** — lidas da linha `**Área na smart-memory:**` de cada agente em `.claude/agents/` (fallback: tabela por squad) — cada uma com seu `DIGEST.md`. Self-contained (só depende da skill team-os).
   **Modos:** `--repair` completa uma base existente sem sobrescrever nada (caminho padrão de conserto); `--force` regenera do zero com backup automático da base atual.
2. **Enriquecer os `<!-- TODO -->`** — o script deixa marcados os pontos que o código não revela (domínio/propósito do projeto, responsabilidade de cada módulo). Você (ou um teammate `*-analyst`/`*-architect`) preenche lendo o código e o README.
3. **Acelerar com paralelismo** — em codebase grande, delegue o enriquecimento a teammates em paralelo (um por área/módulo), cada um gravando sua seção.
4. **Injetar o protocolo no `CLAUDE.md`** — Fase 2-E: se falta a seção `## Smart-Memory Protocol`, injetar `reference/claude-md-block.md` verbatim.
5. **Validar com o usuário** — apresentar o resumo do que foi inferido e pedir correção do que estiver impreciso antes de seguir.
6. **Automações sugeridas** — se `project/tech-stack.md` trouxer o bloco `## Automações sugeridas (não aplicadas)` (formatar/lintar ao editar, bloquear `.env`, não editar lockfile, MCP de documentação), mostre a lista ao usuário e aplique **cada item só com o OK dele**; nada é ativado por padrão. O bloqueio de `.env`/lockfile é o hook opcional `guard-env-files.sh`, instalado a partir do CT com `install-to-project.sh --with-env-guard`.

Use `team-os/reference/obsidian-patterns.md` para o padrão de frontmatter/wikilinks/tags. Só depois da smart-memory populada → Fase 4 (Team Design).

---

## Leitura em camadas (L0 → L1 → L2)

Regra de ouro: **summary-first** — ninguém abre nota inteira sem o `summary` do frontmatter confirmar relevância (é o que o `*memory` verifica e o bloco do CLAUDE.md impõe a todo agente). **L0** (sempre, e só isto): `INDEX.md` + `DIGEST.md` da sua área (`agents/<squad>/<área>/DIGEST.md`, path na linha `**Área na smart-memory:**` do agente) + `stories/active/*.md`. O DIGEST tem "Core (permanente)" e "Contexto recente (expira ~14 dias)"; todo fato é atômico e datado, fato novo **substitui** o antigo. **L1**: `bash "${CLAUDE_PROJECT_DIR:-$(git rev-parse --show-toplevel 2>/dev/null || pwd)}/.claude/skills/team-os/scripts/sm-find.sh" "<termo>"` — busca pelos `summary` e devolve `path / kind / status / summary` sem abrir nota. **L2**: nota inteira só com summary confirmando — **máx 3 notas por tarefa**. ⛔ Nunca ler pastas inteiras, `_archive/` ou notas "para ver se tem algo útil" — o hook `guard-smart-memory-read.sh` bloqueia `_archive/`, pasta inteira e a 4ª nota L2 sem nova busca (o `sm-find.sh` zera o contador). O custo do L0 por área é o `WEIGH_BOOTSTRAP_<AREA>` do `weigh-memory.sh` (budget 2000 tokens) — linha `bootstrap` do painel.
