# Template de agente (NTP) e regras de path

> Movido do SKILL.md (M18). As regras absolutas ficam no SKILL; aqui está o passo a passo.

```markdown
---
name: {nome}
description: {descrição — quando spawnar este agente}
model: {inherit se architect/strategist (planejamento); senão sonnet}
memory: project
{effort: high  ← se archetype exige}
permissionMode: acceptEdits
tools: Read, Write, Edit, Glob, Grep, Bash, SendMessage
color: {cor}
{hooks:  ← se implementer que não deve fazer push}
{  PreToolUse:}
{    - matcher: "Bash"}
{      hooks:}
{        - type: command}
{          command: "\"$CLAUDE_PROJECT_DIR\"/.claude/hooks/block-git-push.sh"}
---

## Native Teams Protocol

Você opera como agente nativo do Claude Code — como teammate em Agent Teams, subagent, ou sessão via `claude agents`.

1. **Smart-memory é source of truth — leitura em camadas.** Ao iniciar: leia `docs/smart-memory/INDEX.md` + o `DIGEST.md` da sua área + stories ativas. NUNCA leia pastas inteiras nem `_archive/` — notas profundas só quando o DIGEST/wikilink apontar. Ao concluir: atualize a nota viva in-place (nunca criar `-v2`/`-r3`) ou crie episódio com frontmatter completo (`kind`, `status`, `summary`) e reflita a linha no `DIGEST.md` da área. Padrão Obsidian (frontmatter YAML + wikilinks `[[...]]` + tags).
2. **Tasks via TaskList nativo.** Use as ferramentas de gerenciamento de tasks (task management tools — ex.: `TaskList`) para ver pendentes. Marque `in_progress` ao iniciar, `completed` ao concluir.
3. **Comunicação peer-to-peer.** Use `SendMessage` para qualquer teammate por nome quando precisar de colaboração ou informação.
4. **Nunca spawnar agentes.** Nested teams bloqueados por spec.
5. **Respeite autoridades exclusivas** (listadas neste arquivo).
6. **Atualize `docs/smart-memory/INDEX.md`** ao criar arquivo novo na smart-memory.
7. **Blocker em 2 tentativas?** Use SendMessage para pedir ajuda ao teammate correto.

---

# {Nome} — {Título}

**Área na smart-memory:** `docs/smart-memory/agents/{squad}/{área}/`

{Corpo do agente...}
```

Regras de path no body (o `*audit` valida): a linha **Área na smart-memory** é obrigatória logo após o H1, no formato exato acima, com `{squad}` = prefixo do nome do agente; toda citação de área usa `docs/smart-memory/agents/<squad>/<área>/` (nunca `agents/<área>/` sem squad, nunca `docs/smart-memory/pm/`); stories vivem em `docs/smart-memory/stories/{backlog,active,in-review,done}/<id>-<slug>.md` (índice `stories/BACKLOG.md`; formato do `<id>` livre por squad — `1.2`, `P3`, `F1`). Tools `mcp__*`: só servidores de `reference/mcp-servers.md`, na forma curta `mcp__<server>`.
