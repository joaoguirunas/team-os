# Retomada — time por rodada, RETOMADA.md, `*handoff`, `*retomar`, `*planejar`

> Extraído do SKILL.md — carregar sob demanda. Objetivo: sessão nova retoma lendo ≤2k tokens de memória antes do 1º spawn; sessão longa custa caro (cada turno relê o histórico).

## Fim de rodada (o lead faz, nesta ordem)
1. Sintetiza o que ficou pronto + `WEIGH_REPORT` (`weigh-memory.sh --report`).
2. Grava o **ledger** `docs/smart-memory/_session/ledger-<data>.md` (teto ~200 linhas; o excedente — as linhas mais antigas — vai para `docs/smart-memory/_archive/<AAAA-QN>/`, com `mv`/cópia, nunca apagado) e **regenera o `RETOMADA.md`** (`*handoff`).
3. **Propõe** encerrar o time e seguir em sessão nova: *"Rodada concluída; ledger e RETOMADA gravados. Quer que eu encerre o time e você continue numa sessão nova com `/team-os *retomar`? Ou mantenho o time de pé?"*
4. Aguarda. Encerrar só com OK explícito do usuário (shutdown é irreversível; pergunta não é comando). Quem prefere sessão longa diz "manter": é proposta, não bloqueio.

## `RETOMADA.md` — `docs/smart-memory/RETOMADA.md`
Até **60 linhas**. Seções fixas, nesta ordem (o `scripts/check-retomada.sh` valida): `Atualizado: AAAA-MM-DD` (logo após o H1) · `## Estado` · `## Stories ativas` · `## Decisões vigentes` (tabela de até 5 rulings da rodada: decisão — porquê — custo se errado) · `## Próximos 3 passos` · `## Não reler` · `## Conta nova em 1 passo`. O molde nasce no `discovery.sh` (nunca sobrescrito; `--repair` cria se faltar). O `CLAUDE.md` do projeto manda ler RETOMADA **antes** do INDEX. Idade velha engana: se `Atualizado` tem mais que alguns dias e `git log` mostra commits depois, avise o usuário antes de confiar.

## `*handoff`
Spawna **1 subagente `general-purpose` com `model: sonnet`** (não é teammate; o lead não escreve o arquivo). Prompt por caminho: ler o ledger do dia, `stories/active/*.md` (frontmatter) e `git log --oneline -20`; regenerar `RETOMADA.md` nas seções fixas, ≤60 linhas, com a data de hoje; rodar `check-retomada.sh` e corrigir até `RETOMADA_OK`. Devolve só o path e a linha do validador.

## `*retomar`
1. Ler `RETOMADA.md` + `stories/active/*.md` (L0; nada além). Se `check-retomada.sh` falhar ou o arquivo for velho, diga e proponha `*handoff`.
2. Mostrar ao usuário: estado, próximos 3 passos, quais agentes são necessários.
3. Re-spawnar **só** os agentes dos próximos passos (Fases 4-6 abreviadas, com OK do usuário). Não reler o que está em "Não reler".

## `*planejar`
Sessão curta de planejamento (modelo da sessão, Opus/Fable justificado só aqui): `*grill` se o objetivo é ambíguo → plano/stories pelos planners/architects → termina gravando o plano na smart-memory e o `RETOMADA.md` (`*handoff`), e propõe seguir a execução em sessão nova em Sonnet (`/model sonnet` ou nova sessão).

## Dica de custo (Fase 1)
Sessão em Opus/Fable → o painel mostra: *"sessão em Opus — é planejamento? Execução sai mais barata em Sonnet"*. `*custo` roda `scripts/session-cost.py` (custo estimado da sessão).

## Roteiro manual de portabilidade
`CLAUDE_CONFIG_DIR` vazio + só o `RETOMADA.md` do projeto → `/team-os *retomar` deve apontar as stories certas e re-spawnar só o necessário.
