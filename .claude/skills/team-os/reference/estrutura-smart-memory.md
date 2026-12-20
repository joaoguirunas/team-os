# Estrutura da smart-memory (criada pelo discovery.sh)

> Extraído do SKILL.md — carregar sob demanda. Convenções: `agents/<squad>/<área>/` (DIGEST.md + arquivos; arquivo de squad inteira pode ficar em `agents/<squad>/`) e `stories/{backlog,active,in-review,done}/<id>-<slug>.md` + `stories/BACKLOG.md`.

## Árvore

```
docs/smart-memory/
├── RETOMADA.md                 ← ponto de retomada (≤60 linhas, lido ANTES do INDEX; *handoff regenera;
│                                  molde do discovery.sh, validado por check-retomada.sh)
├── INDEX.md                    ← MOC raiz — linka [[agents/<squad>/<área>/DIGEST]] e [[stories/active/]]
├── _inbox/                     ← notas rápidas da sessão (<agente>-<data>.md) — consolidadas
│                                  nos DIGESTs no *compact (--clear-inbox esvazia depois)
├── project/
│   ├── overview.md             ← visão geral do projeto (preencher junto com o usuário)
│   ├── tech-stack.md           ← stack detectado automaticamente + confirmar
│   ├── conventions.md          ← padrões de código do projeto
│   ├── architecture.md         ← visão arquitetural + diagrama Mermaid (dev-architect refina)
│   └── modules.md              ← mapa de módulos + God Nodes (devs enriquecem)
├── decisions/                  ← decisões técnicas / ADRs pontuais
├── stories/
│   ├── BACKLOG.md              ← lista master de todas as stories
│   ├── backlog/                ← stories aguardando priorização — <id>-<slug>.md
│   ├── active/                 ← stories em andamento (Fase 0 lê daqui direto)
│   ├── in-review/              ← stories em revisão/QA
│   └── done/                   ← stories concluídas
│                                  (formato do <id> é livre por squad: 1.2, P3, F1…)
├── agents/                     ← agents/<squad>/<área>/ — UMA área por agente da squad
│   │                              INSTALADA (o discovery.sh lê a linha "Área na smart-memory"
│   │                              de cada agente em .claude/agents/ — exemplo: squad dev)
│   └── dev/
│       ├── research/           ← findings de pesquisa (dev-analyst escreve)
│       │   └── DIGEST.md       ← resumo vivo da área (~40 linhas, máx 60) — seções "Core
│       │                          (permanente)" e "Contexto recente (expira ~14 dias)"; fatos
│       │                          atômicos datados
│       ├── qa/      (+DIGEST)  ← resultados de auditorias e QA (dev-qa escreve)
│       ├── data-engineer/ (+DIGEST) ← saídas de dados / schema
│       ├── ux/      (+DIGEST)  ← saídas de UX
│       ├── …        (+DIGEST)  ← demais áreas da squad
│       └── <arquivo>.md        ← nota de squad inteira pode ficar direto em agents/<squad>/
│                                  (ex.: agents/seo/numeros.md, agents/pm/portfolio.md)
└── _archive/                   ← arquivo morto (conteúdo frio compactado). NÃO é lido no
    │                              bootstrap nem pelos agentes — só sob pedido explícito.
    ├── README.md               ← explica a convenção (criado pelo discovery)
    ├── LEDGER.md               ← índice de arquivos gordos esfriados (criado pelo *compact)
    └── YYYY-QN/                ← criado sob demanda pelo *compact (stories-done/, resolved/, misc/)
```

> `_archive/` fica fora do working set: o `weigh-memory.sh` o exclui da contagem de peso e os agentes não o leem (convenção reforçada no Smart-Memory Protocol). Ver "Smart-Memory Compaction".

## `_inbox/` — linha `[skill-feedback]`

Quando o usuário corrige o trabalho de um agente ou o método de uma skill, o lead grava **uma linha** num arquivo do `_inbox/` (ex.: `_inbox/lead-2026-10-20.md`), além de corrigir o trabalho:

```
[skill-feedback] <skill|agente>: <correção, em 1 frase> (AAAA-MM-DD)
```

Exemplos:

```
[skill-feedback] sales-proposal-copy: número entrou na proposta sem id da ficha da LIBRA (2026-10-20)
[skill-feedback] dev-qa: deu PASS sem rodar o teste E2E que a story pedia (2026-10-21)
```

Regras:
- `<skill|agente>` é o **nome exato** da pasta da skill ou do arquivo do agente (sem `.md`) — é a chave que agrupa o feedback.
- Uma linha por correção, em pt-BR, sem dado de cliente, nome de pessoa ou segredo (a linha sai do projeto e vai para o CT).
- No `*compact`, a linha não se funde com outros fatos: vai como está, com o marcador, para o `DIGEST.md` da área do agente (ou da área que usa a skill).
- No CT, `/team-os-creator *feedback` (`feedback-scan.sh`) lê essas linhas de todos os projetos — só `_inbox/` e `DIGEST.md`, nunca `_archive/` — e propõe a melhoria na skill ou no agente.

## `INDEX.md` template

```markdown
---
title: "Smart-Memory — {Nome do Projeto}"
type: index
agent: team-os (discovery)
created: {data}
updated: {data}
tags: [index, smart-memory]
---

# Smart-Memory — {Nome do Projeto}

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
- [[stories/active/]] — Stories em andamento

## DIGESTs por área — agents/<squad>/<área>/ (porta de entrada L0)
- [[agents/dev/research/DIGEST]] · [[agents/dev/qa/DIGEST]] · [[agents/dev/data-engineer/DIGEST]] · [[agents/dev/ux/DIGEST]] · …
  (uma linha por área — o discovery.sh gera conforme a squad instalada)
```

