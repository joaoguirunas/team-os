# Defaults de frontmatter por archetype

> Movido do SKILL.md (M18). As regras absolutas ficam no SKILL; aqui está o passo a passo.

| Campo | architect | implementer | hardening | reviewer | researcher | data | devops | ux | strategist |
|---|---|---|---|---|---|---|---|---|---|
| `model` | `inherit` | `sonnet` | `sonnet` | `sonnet` | `sonnet` | `sonnet` | `sonnet` | `sonnet` | `inherit` |
| `memory` | `project` | `project` | `project` | `project` | `project` | `project` | `project` | `project` | `project` |
| `effort` | `high` | omitir | `high` | `high` | `medium` | `high` | omitir | `medium` | `high` |
| `permissionMode` | `acceptEdits` | `acceptEdits` | `acceptEdits` | `acceptEdits` | `acceptEdits` | `acceptEdits` | `acceptEdits` | `acceptEdits` | `acceptEdits` |
| `isolation` | omitir | omitir | omitir | omitir | omitir | omitir | omitir | omitir | omitir |

`permissionMode` é **obrigatório em todo archetype** (o `*audit` dá erro se faltar; reviewer/strategist exigem `acceptEdits`, `bypassPermissions` é proibido neles).

**Estratégia de modelo (Econômica):** o campo `model` do arquivo do agente **PREVALECE** sobre o ajuste "Default teammate model" do `/config` quando o agente roda como teammate. **Planejamento** (`architect`/`strategist`) usa `inherit` — segue o modelo da sessão principal (Fable, Opus…), que fica reservada para planejar. **Execução e QA** (todos os demais archetypes) ficam fixos em `sonnet`, um modelo abaixo, para reduzir o consumo; tarefa bem simples o lead chama em `haiku` no spawn. **Nunca criar archetype `orchestrator`/lead** (RULE #7 — a main session já é o lead nativo).

**Valores válidos dos campos (doc oficial):**
- `model`: `sonnet`, `opus`, `haiku`, `fable`, full model ID (ex: `claude-opus-4-8`), ou `inherit` (default real: `inherit`)
- `permissionMode`: `default`, `acceptEdits`, `auto`, `dontAsk`, `bypassPermissions`, `plan`
- `effort`: `low`, `medium`, `high`, `xhigh`, `max` (níveis disponíveis dependem do modelo)
- `color`: `red`, `blue`, `green`, `yellow`, `purple`, `orange`, `pink`, `cyan`

**Campos opcionais:**
- `disallowedTools`: bloquear ferramentas não usadas (ex: `Write, Edit` para revisores)
- `maxTurns`: limitar turnos em agentes de escopo fechado
- `background`: `true` para rodar sempre como background task
- `hooks`: hooks inline no frontmatter (ex: `block-git-push.sh` — em implementers E em todo agente não-devops com Bash nas squads de código dev/sites; ver `reference/archetypes.md`)

> Nota: Os campos `skills:` e `mcpServers:` no frontmatter são **ignorados** quando o agente roda como teammate em Agent Teams — skills e MCP servers são carregados do projeto/usuário como em sessão normal. Não adicionar `skills:` ao frontmatter de agentes.
>
> Nota: `SendMessage` e as ferramentas de gerenciamento de tasks (task management tools — ex.: `TaskCreate`/`TaskUpdate`/`TaskList`/`TaskGet`; os nomes exatos não são enumerados como contrato fixo na doc oficial) ficam **sempre disponíveis** ao teammate, mesmo que `tools` restrinja outras. Listá-las em `tools` é inofensivo mas não obrigatório.
