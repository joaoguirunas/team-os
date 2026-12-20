# Smart-Memory Compaction (detalhe)

> Movido do SKILL.md (M18). Passos e prompt do archivist: compact-flow.md.

A smart-memory é um **cache quente**, não um baú infinito. Ela guarda **estado e decisões, não histórico narrativo** (ver `reference/obsidian-patterns.md` §0-1). Com o tempo acumula conteúdo frio — stories concluídas, episódios resolvidos, cadeias supersedidas, logs — que infla o working set e queima tokens a cada sessão. A compactação separa o quente do frio.

**Princípio:** conteúdo frio é **movido** (nunca deletado) para `docs/smart-memory/_archive/YYYY-QN/`, fora do caminho de leitura. O `summary` de cada episódio sobrevive na tabela do `DIGEST.md` da área (memória institucional), e os LEDGERs indexam o que foi arquivado. O `_archive/` **não é lido** no bootstrap nem pelos agentes.

### Sinalização (automática, barata)

O `weigh-memory.sh` roda na **Fase 0** de todo `/team-os` e classifica a smart-memory:

| Limiar (env override) | Default | Efeito |
|---|---|---|
| `TOTAL_LINES_WARN` | 8.000 linhas | **HEAVY** — working set pesado |
| `DONE_FILES_WARN` | 30 arquivos em `stories/done/` | **HEAVY** — stories frias acumuladas |
| `FAT_FILE_LINES` | 1.500 linhas num único arquivo | **informativo** — aparece no dashboard, não dispara HEAVY sozinho |
| `resolved`/`superseded` não-arquivados | ≥ 1 | **informativo** — idem (o `*compact` arquiva quando rodar) |
| `WEIGH_BOOTSTRAP_MAX` acima do budget | `BOOTSTRAP_BUDGET_TOKENS` = 2.000 tokens | **HEAVY** — a pior área custa mais que o budget no L0 (DIGEST gordo); a linha `bootstrap` do painel marca `[⚠]` |
| `DIGEST.md` acima do teto | `DIGEST_MAX_LINES` = 60 linhas | **HEAVY** — `WEIGH_DIGEST_OVER`/`_LIST`; o archivist enxuga cada um para ~40 no `*compact` |

Qualquer limiar **HEAVY** cruzado (linhas, done, bootstrap > budget **ou** DIGEST > teto) → `WEIGH_STATUS=HEAVY` e a linha do painel vira `⚠ PESADA (…) → /team-os *compact`. Os sinais informativos (`resolved`/`expired`/fat) entram no `WEIGH_DASHBOARD` como "arquiváveis" mas não mudam o status sozinhos. HEAVY ou arquivável dispara a compactação mecânica automática (2-F); DIGEST gordo e bootstrap só se resolvem no `*compact`. O script emite `WEIGH_DASHBOARD` **sem** o prefixo `smart-memory :` (o rótulo é do painel).

### `*compact` — resumo

`/team-os *compact` = plano completo + **UMA** confirmação + execução integral; `--auto` aplica sem confirmar. Três frentes: (1) **mecânica** — `compact-memory.sh` arquiva `stories/done/*`, notas `resolved`/`superseded` e **TTL vencido** (`expires:`); **só faz `mv`, nunca `rm`**; nunca toca em stories ativas, `project/`, `decisions/`, INDEXes, DIGESTs, `kind: reference` (o `--archive-file` valida o alvo e recusa paths protegidos); reporta wikilinks órfãos e o `_inbox/` pendente; (2) **consolidação do `_inbox/`** — o **archivist** (subagent built-in `general-purpose`, Sonnet, missão fixa — **não é agente instalado nem teammate**; nunca improvise com agente da squad) lê todo o inbox de uma vez, funde/deduplica e aplica `supersedes` nos DIGESTs; depois `--clear-inbox`; (3) **semântica** — o archivist infere frontmatter (`kind`/`status`/`summary`/`expires`), atualiza DIGESTs (Core vs Contexto recente, decay ~14 dias) e propõe o plano quente/frio. Julgamento semântico é do archivist, nunca do lead; o lead só consolida o plano e dispara os scripts. Órfãos corrigidos, re-pesagem e placar (`--report`) ao final. Passos, prompt do archivist e comandos → `reference/compact-flow.md`.

### Estrutura criada

`discovery.sh` cria `INDEX.md` · `_inbox/` · `project/{overview,tech-stack,conventions,architecture,modules}.md` · `decisions/` · `stories/BACKLOG.md` + `stories/{backlog,active,in-review,done}/` (story = `<id>-<slug>.md`, `<id>` livre por squad) · `agents/<squad>/<área>/DIGEST.md` (uma área por agente instalado; nota de squad inteira pode ficar em `agents/<squad>/`) · `_archive/` (fora do working set — o `weigh-memory.sh` o exclui e os agentes não o leem). Árvore completa e template do `INDEX.md` → ler `reference/estrutura-smart-memory.md` quando precisar.

**Contexto de marketing:** projeto com squad de canal (instagram, tiktok, youtube, linkedin, traffic ou sales) e **sem** squad brand → criar `docs/smart-memory/project/marketing-context.md` a partir de `reference/marketing-context.md`, preenchido com o usuário (nunca inventado). Com a squad brand instalada, o arquivo só aponta para a plataforma de marca.

**Correção do usuário vira `[skill-feedback]`:** quando o usuário corrigir o trabalho de um agente ou o método de uma skill (regra quebrada, passo esquecido, critério errado), o lead grava **uma linha** em `docs/smart-memory/_inbox/` — `[skill-feedback] <skill|agente>: <correção, em 1 frase> (AAAA-MM-DD)` — além de corrigir o trabalho. Uma linha por correção, sem dado de cliente nem segredo. No `*compact`, essas linhas não se fundem com outros fatos: o archivist as copia como estão (com o marcador) para o `DIGEST.md` da área antes de limpar o `_inbox/`; no CT, `/team-os-creator *feedback` as junta de todos os projetos e propõe a melhoria na skill ou no agente. Formato e exemplos → `reference/estrutura-smart-memory.md`.

**Injetar no `CLAUDE.md` do projeto** (Fase 2-E — passo obrigatório): se falta a seção `## Smart-Memory Protocol`, injetar o conteúdo de **`reference/claude-md-block.md` verbatim** (criar o `CLAUDE.md` se não existir; **nunca duplicar** se a seção já existe). O bloco canônico vive só nesse arquivo — não copie versões divergentes daqui. Ele cobre: fonte de verdade em `docs/smart-memory/`, leitura L0/L1/L2 com `sm-find.sh` (summary-first, máx 3 notas por tarefa), nunca ler pastas inteiras nem `_archive/`, escrita de sessão via `_inbox/`, fatos atômicos datados com `supersedes`, TTL via `expires:` e proibição de worktrees/branches novas.
