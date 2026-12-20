# Fases 0–6 do /team-os (detalhe)

> Movido do SKILL.md (M18). As regras duras vivem no SKILL; aqui está o passo a passo.

### Fase 0 — Scan silencioso (antes de mostrar qualquer coisa)

Executar em paralelo, sem output:
1. (Gate 0 já confirmou o runtime) Ler `teammateMode` em `~/.claude/settings.json`
2. Listar `.claude/agents/` **do projeto atual** → contar os agentes **instalados aqui** e agrupar por squad (prefixo `dev-`/`sites-`/`social-`/`traffic-`/`pm-`/`sales-`/`brand-`/`finance-`/`legal-`/`seo-`/`security-`/`robotics-`/`book-`). **NUNCA reporte o total de agentes do CT** — só o que está instalado neste projeto. Se houver mais de uma squad instalada, sinalize (cada projeto deve ter só a squad da sua categoria). **Exceção:** se o projeto é o próprio CT — detectado pela existência de `.claude/skills/team-os-creator/` — múltiplas squads são o esperado (é o repositório fonte): **não** mostre o aviso de múltiplas squads.
3. Ler `docs/smart-memory/RETOMADA.md` se existir (**antes** do INDEX; rode `check-retomada.sh` e avise se falhar ou estiver velho) e `docs/smart-memory/INDEX.md` (contexto geral). As **stories ativas** são extraídas **diretamente de `docs/smart-memory/stories/active/*.md`** (frontmatter `summary`/`status` de cada arquivo) — não do INDEX.
4. **Pesar a smart-memory** (barato, determinístico) → rodar `bash "${CLAUDE_PROJECT_DIR:-$(git rev-parse --show-toplevel 2>/dev/null || pwd)}/.claude/skills/team-os/scripts/weigh-memory.sh" --quiet --save-start` e capturar o bloco `WEIGH_*` (o `--save-start` grava a baseline do **placar** da sessão). O script emite:
   - `WEIGH_DASHBOARD` — **só o valor** (sem prefixo de rótulo; o rótulo `smart-memory :` é do painel da Fase 1)
   - `WEIGH_BOOTSTRAP_<AREA>` — custo estimado de leitura inicial (L0) por área, em tokens, mais o pior caso (`WEIGH_BOOTSTRAP_MAX`) e o budget (default **2000 tokens**)
   - `WEIGH_STATUS` — se `HEAVY`, o painel sinaliza a compactação. Ver "Smart-Memory Compaction".
5. Consultar a task list (via as ferramentas de gerenciamento de tasks) → tasks pendentes, in-progress, completadas
6. Verificar o `CLAUDE.md` do projeto → contém a seção `## Smart-Memory Protocol`? Se não, o painel mostra o aviso e a Fase 2-E injeta o bloco canônico de `reference/claude-md-block.md`.
7. **É o CT?** (existe `.claude/skills/team-os-creator/`) → marque `IS_CT=1`: no repositório fonte **não há smart-memory de produto nem bloco no CLAUDE.md** — as Fases 2-D e 2-E são **puladas** (ver Fase 2) e o painel diz isso.

### Fase 1 — Dashboard de abertura

Após o scan, mostrar SEMPRE este painel antes de qualquer pergunta:

```
╔═══════════════════════════════════════════════════════════╗
║  team-os  ·  Claude Code Agent Teams  ·  v2               ║
╚═══════════════════════════════════════════════════════════╝

  [✓]   AGENT_TEAMS  : ativo (runtime confirmado no Gate 0)
  [✓/✗] smart-memory : {WEIGH_DASHBOARD — ex.: OK (N linhas · N arquivos) | ⚠ PESADA (…) → /team-os *compact | NÃO encontrada}
  [i]   bootstrap    : {pior área} ≈ {N} tokens (budget {B})
  [✓]   Agentes      : {N} instalados neste projeto · squad: {squad(s) detectada(s)}
  [i]   Tasks        : {N pendentes | nenhuma}
  [i]   teammateMode : {valor atual | sugerido: "auto"}
  [i]   modelo       : {só se a sessão está em Opus/Fable: "sessão em Opus — é planejamento? Execução sai mais barata em Sonnet"}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🎯  Qual é o objetivo desta sessão?
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

Linha `smart-memory` = rótulo do painel + valor de `WEIGH_DASHBOARD` (o script emite só o valor). Linha `bootstrap` = `WEIGH_BOOTSTRAP_MAX` (área mais cara no L0) vs budget (2000 tokens); estourou → `[⚠]` (DIGEST gordo; o script já devolve `WEIGH_STATUS=HEAVY`). HEAVY dispara só a compactação **mecânica** automática (Fase 2-F); a semântica roda apenas quando o usuário pedir `/team-os *compact`. **Saúde:** `WEIGH_HEALTH` não vazio → 1 linha `[!] memória : {WEIGH_HEALTH}` logo após `bootstrap`; `WEIGH_PROPOSE_COMPACT=1` (inbox >5 notas ou >7 dias) → a abertura **PROPÕE** `*compact` (nunca roda sozinho). Archivist semeia DIGEST vazio com `status: draft`; o INDEX tem "Decisões em vigor" (≤15 linhas). Detalhe → `reference/saude-da-memoria.md`.

Linhas condicionais (antes da pergunta): `[⚠] CLAUDE.md sem a seção "Smart-Memory Protocol" — vou injetar o bloco canônico na Fase 2-E` (check 6; **não** no CT); `[!] Sessão anterior detectada: {N} tasks ({N} pendentes, {N} em progresso) — continuar ou novo objetivo?` (se há tasks); `[⚠] Múltiplas squads instaladas ({lista}) — projeto de categoria {X} deveria ter só a squad correspondente; rode /team-os-creator → Atualizar para podar` (prefixos distintos em `.claude/agents/` **e** o projeto NÃO é o CT — no CT múltiplas squads convivem por design, **suprima**); `[i] Projeto é o CT — Fases 2-D/E puladas` (`IS_CT=1`).

### Fase 2 — Correções automáticas (em paralelo com a pergunta de objetivo)

Executar imediatamente, sem esperar o objetivo:

**A) AGENT_TEAMS:** já tratado no **Gate 0** (bloqueante, no topo do fluxo). Se você chegou aqui, o runtime já retornou `1`. Nunca "corrija e siga" — sem a flag ativa, o fluxo PARA no Gate 0 e o usuário reinicia a sessão.

**B) `teammateMode` ausente ou `"in-process"`:**
Sugerir (não forçar): `"auto"` — split panes quando tmux/iTerm2 disponível, in-process caso contrário.
```json
{
  "teammateMode": "auto"
}
```

**C) Settings do projeto (garantia dura, idempotente) — rodar o script, NUNCA editar settings à mão:**
```bash
bash "${CLAUDE_PROJECT_DIR:-$(git rev-parse --show-toplevel 2>/dev/null || pwd)}/.claude/skills/team-os/scripts/ensure-settings.sh"          # --dry-run mostra o merge sem gravar
```
O script garante no `.claude/settings.json` do projeto (criando o arquivo se não existir, preservando todo o resto): `env.CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS="1"`, `"worktree": { "bgIsolation": "none" }` (desliga worktree automático de background tasks), `"subagentPromptCacheTtl": "1h"` e os hooks padrão — **PreToolUse** do `block-worktree.sh` (matchers `Agent|Task|EnterWorktree` e `Bash` — bloqueia `isolation: worktree`, EnterWorktree e `git worktree add`), `guard-smart-memory-read.sh` (`Read|Grep|Glob|Bash`) e `guard-message-size.sh` (`SendMessage`), **TaskCreated** (`task-quality.sh` — rejeita task vaga) e **TaskCompleted** com os 5 gates (`check-story-progress.sh` — story só fecha com evidência; `check-social-progress.sh`, `check-proposal-progress.sh`, `check-finance-progress.sh`, `check-legal-progress.sh` — publicação, proposta, dinheiro e saída jurídica só com PASS + confirmação do usuário). Só adiciona o que falta — nunca duplica nem remove chaves existentes, e valida o JSON final. Rodá-lo é exceção legítima da Lead Discipline (bootstrap de orquestração).
Se o script avisar hook ausente em `.claude/hooks/`, rodar `/team-os-creator *propagate` no CT (os hooks são distribuídos de lá).

**D) Smart-memory ausente ou incompleta → DISCOVERY/REPAIR obrigatório antes de spawnar** (⛔ **pular no CT**: com `IS_CT=1` não rode discovery/repair — o CT é o repositório fonte dos agentes, não um projeto com smart-memory; diga *"Projeto é o CT — Fases 2-D/E puladas"* e siga para a Fase 3):
- **Ausente** (`docs/smart-memory/INDEX.md` não existe): NÃO comece o trabalho direto. Avise e rode o **Smart-Memory Discovery Engine** primeiro (ver seção dedicada): o team-os lê o codebase real e **popula** a smart-memory com conteúdo verdadeiro antes do Team Design.
  `"Smart-memory não encontrada. Vou analisar o projeto e construir a smart-memory antes de começar (recomendado) — isso dá contexto a todos os agentes. Pode ser?"`
- **Existe mas incompleta** (faltam áreas `agents/<squad>/<área>/` da squad instalada, `DIGEST.md` de área, `_inbox/`, subpastas de `stories/`; ou layout antigo `agents/<área>/` sem squad): o **caminho padrão de conserto é `--repair`** — só completa o que falta, **nunca sobrescreve** conteúdo existente, e **migra** (`mv`, logado) `agents/<área>/` → `agents/<squad>/<área>/` quando há uma só squad instalada e `docs/smart-memory/pm/*.md` → `agents/pm/`:
  ```bash
  bash "${CLAUDE_PROJECT_DIR:-$(git rev-parse --show-toplevel 2>/dev/null || pwd)}/.claude/skills/team-os/scripts/discovery.sh" --repair
  ```
- **`--force`** regenera a base do zero, mas faz **backup automático** da base atual antes de tocar em qualquer arquivo — use só com pedido explícito do usuário, nunca como conserto de rotina.

O que o `discovery.sh` cria e como deriva as áreas `agents/<squad>/<área>/` → seção "Smart-Memory Discovery Engine".

**E) Protocolo no CLAUDE.md (passo OBRIGATÓRIO — verificado na Fase 0, corrigido aqui; ⛔ pular no CT, `IS_CT=1`):**
Se o `CLAUDE.md` do projeto não contém a seção `## Smart-Memory Protocol`, injetar o conteúdo de `reference/claude-md-block.md` **verbatim** (criar o `CLAUDE.md` se não existir). Se a seção já existe, **não duplicar** — não faça nada. Esse bloco é o contrato mínimo que qualquer sessão/agente do projeto lê: fonte de verdade em `docs/smart-memory/`, leitura em camadas L0/L1/L2 com `sm-find.sh`, escrita via `_inbox/`, fatos atômicos datados com `supersedes`, TTL via `expires:` e proibição de worktrees/branches novas.

**F) Compactação automática (mecânica, sem confirmação):** se `WEIGH_STATUS=HEAVY` **ou** `WEIGH_ARCHIVABLE>0`, rodar `compact-memory.sh --mechanical-only` (só `mv` de stories done, notas `resolved`/`superseded` e TTL vencido — nada é reescrito nem apagado), ler `COMPACT_MOVED=<n>`, re-pesar (`--quiet`) e mostrar no painel `compactado: N arquivados`. A fase semântica (archivist, DIGEST acima do teto) continua só no `*compact`. Opt-out: `TEAM_OS_AUTO_COMPACT=0`. No CT (sem smart-memory) nada acontece. Detalhe → `reference/compact-flow.md`.

### Fase 3 — Objetivo (SEMPRE — nunca pular)

Aguardar resposta do usuário. Se o usuário responder com objetivo claro → Fase 4.

Se responder com algo vago (ex: "melhorar o app"), fazer UMA pergunta de clarificação:
`"Qual parte? Backend, frontend, ou ambos? Novo feature ou refatoração?"`

#### `*grill` — modo sabatina (opcional)

Só quando o objetivo é grande ou ambíguo **ou** o usuário pede (`/team-os *grill`, "me sabatina"): árvore de decisões, perguntas numeradas em rodadas, cada uma com a resposta recomendada, fato nunca se pergunta (busque), termina com o entendimento confirmado → só então Fase 4. Passos → `reference/grill.md`.

### Fase 4 — Análise do objetivo

Baseado no objetivo + contexto da smart-memory + agentes disponíveis:

**4a. Classificar tipo de trabalho:**
| Tipo | Característica | Estratégia |
|---|---|---|
| Research | Investigar, comparar, analisar | Múltiplos pesquisadores em paralelo, debate adversarial |
| Implementação | Escrever código novo | Divisão por módulo/arquivo, ownership exclusivo |
| Review/Audit | Validar código existente | Revisores com lentes diferentes simultaneamente |
| Mixed | Pesquisa → design → implementação → QA | Pipeline com dependências explícitas |

**4b. Casting — escolher o archetype CERTO por tipo de trabalho (não chute):**

Mapeie cada tipo de trabalho ao papel correto. **Regras duras de casting:**

| Trabalho | Archetype certo | NUNCA use |
|---|---|---|
| Pesquisar/comparar/levantar dados | `analyst`/`researcher` | — |
| **Escrever entregável** (código, tutorial, doc, copy, spec) | `dev-*`/implementer (ou writer/copywriter da squad) | ❌ analyst (analyst só pesquisa, não escreve entregável) |
| **Abrir/gerenciar PR, push, release** | **`devops`** (autoridade EXCLUSIVA) | ❌ analyst, ❌ implementer (bloqueado por hook de push) |
| Validar/QA com veredicto | `qa`/reviewer | — |
| Arquitetura/stories | `architect` | — |

**Erros de casting que causam falha real:**
- "analyst escreve o conteúdo" → analyst entrega pesquisa, não o entregável. Use um `dev-*`/writer.
- "cada agente abre seu próprio PR" → push é gated: só `devops` empurra; implementers têm o hook que bloqueia. Padrão correto: escritores **commitam direto na branch ativa** → handoff (`SendMessage`) ao `devops` → ele faz push e abre os PRs.
- Se a squad não tem o papel ideal (ex.: sites sem copywriter dedicado), use o implementer mais próximo (`dev-gamma`) e avise o usuário — não force um analyst.

**4b.1 Mapear paralelismo real:**
- O que pode rodar SIMULTANEAMENTE? (sem dependência de dados/arquivos)
- O que tem dependência direta? (A deve completar antes de B começar)
- Quais agentes disponíveis em `.claude/agents/` batem com cada subtarefa (pelo casting acima)?

**4c. Dimensionamento — um agente por workstream genuinamente independente:**

A filosofia do team-os é **acelerar com paralelismo real**. **Comece com 3-5 teammates** e escale conforme o trabalho genuinamente se beneficiar de mais paralelismo. **Sem teto fixo** — o dimensionamento não é um número mágico, é **independência real** (workstreams com ownership de arquivos disjunto) + budget de tokens: 15 workstreams genuinamente independentes justificam 15 teammates. Três teammates focados frequentemente superam cinco espalhados; não trate "mais agentes" como default nem imponha um limite arbitrário quando o paralelismo real justifica mais.

**1 workstream independente = 1 agente.** Workstream independente = ownership de arquivos **disjunto** e sem dependência de dados de outro. Mapeie-os, comece pelos 3-5 mais relevantes e adicione só com ganho real de paralelismo.

**Escale conforme o ganho real, com 3 guardrails (da spec oficial — não negociáveis):**
1. **Ownership exclusivo** — dois agentes nunca no mesmo arquivo. Se dois workstreams tocam o mesmo arquivo, eles NÃO são independentes: junte num agente só. **Onde o ownership de arquivo NÃO é disjunto, serialize (task dependencies) — nunca paralelize.**
2. **Dependências viram sequência** — trabalho que depende de outro NÃO paraleliza. **Tasks com dependência: use o campo de dependências do TaskCreate — B só destrava quando A completa.** Não spawne agente ocioso esperando.
3. **Throughput** — ~5-6 tasks por agente mantém o pipeline fluindo com self-claim (throughput esperado, não regra de dimensionamento).
4. **A máquina do usuário é o teto dos processos pesados** — paralelismo de agentes não é paralelismo de processos. Se as tasks rodam algo pesado na máquina (transcrição, IA local, render, build grande, navegadores de teste), meça antes com `/machine-resources` (`check-resources.sh --per-job-gb N`) e não deixe mais que `MAX_PARALLEL` desses processos rodando ao mesmo tempo, somando todos os agentes: dê o processo pesado a um agente só (fila) ou serialize por dependência. Na dúvida, um de cada vez.

> Esta Fase 4c é a **regra canônica de dimensionamento** — qualquer outro número citado na skill (ex.: "5-6 tasks por agente") é throughput, não dimensionamento.

**Research adversarial:** investigação de causa raiz / hipóteses → 3-5 pesquisadores em paralelo mesmo com poucas tasks (valor vem da diversidade de perspectiva). Faça-os debater e refutar uns aos outros.

**Regra de ouro:** prefira **agentes em streams genuinamente independentes** a poucos agentes serializando trabalho paralelizável — mas adicione cada agente porque ele acelera, não por completude. Nunca spawne agentes que vão brigar pelo mesmo arquivo ou ficar esperando: isso queima tokens sem acelerar.

**4d. Identificar riscos:**
- Mudanças em schema/auth/CI → Plan mode obrigatório
- Múltiplos agentes no mesmo arquivo → redesenhar tasks com ownership exclusivo
- Task muito grande (>1 dia de trabalho) → quebrar em subtasks

### Fase 5 — Proposta de time

Formato: cabeçalho (`objetivo · N agentes · N tasks · paralelo máximo`), um bloco por agente (`①` tipo → nome curto · **Ownership** = paths exclusivos · **Skills** `/…` · **Plan mode** SIM/NÃO com razão · **Missão** = spawn prompt com paths e entregável), lista de tasks com owner/self-claim/dependências, modelo e effort sugeridos, e as opções `[s] Spawnar [a] Ajustar [+] Mais agentes [p] Plan mode em todos [n] Cancelar`. Template completo → ler `reference/proposta-de-time.md` quando precisar.

**Effort como alavanca (proposta sempre inclui, junto com o modelo):**
- Sugira effort por papel: **architect/QA → `high`**; **implementers → médio (default)**; **pesquisas rápidas → `low`**. Teammates herdam o effort do lead no spawn — ajuste com `/effort` ANTES de spawnar. `xhigh`/`max` consomem **3-5× tokens**: só onde o erro custa caro.
- **Modelo econômico (regra do pack):** planejamento (architect/planner/strategist) roda no modelo da sessão (`inherit` — Fable/Opus só aqui); execução e QA rodam em **`sonnet`** (fixo no arquivo); tarefa bem simples (busca, compilar, formatar, contar) → peça **`haiku`** no spawn (`"usando modelo haiku"`). Nunca suba um agente de execução para Opus/Fable — se o problema exige, a decisão volta para um agente de planejamento.

### Fase 6 — Orquestração

Após confirmação do usuário:

1. **Smart-memory** (se ausente): rodar o Discovery Engine primeiro — ver seção dedicada
2. **Tasks**: criar na task list (via as ferramentas de gerenciamento de tasks) com dependências corretas antes de spawnar
3. **Spawn imediato**: spawna TODOS os agentes do plano de uma vez (nomes curtos: `archi`, `alpha`, `beta`, `qa`, `ops`). Não execute nenhuma task você mesmo — cada uma é de um teammate.
4. **Lead fica livre**: após spawnar, seu trabalho é **monitorar, rotear e sintetizar** — nunca pegar trabalho. Se há demanda nova no meio, spawna mais um agente (não faça você).
5. **Nomear a sessão pela tarefa** (opcional): o título já vem de projeto+branch (hook `SessionStart`). Para fixar também a tarefa, imprima um `/rename {projeto}: {slug-curto-do-objetivo}` pronto para colar — slash command é input do usuário, a skill não o executa.
6. **Orientar**: lembrar ao usuário os controles do agent panel (↑↓ navegar · Enter abrir · Esc interromper · x parar · Ctrl+T task list; agente sumiu = idle, mande mensagem pelo nome) → detalhes em `reference/controle-do-time.md`.
