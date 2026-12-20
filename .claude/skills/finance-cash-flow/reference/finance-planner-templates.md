# finance-planner — Template — orçamento

```markdown
---
kind: plan
status: active
summary: "Orçamento {ano} v{N} — base #F{AAAA-MM} · receita R$ ____ · custo fixo R$ ____/mês · resultado R$ ____ · gate {pendente | APROVADO {data}}"
title: "Orçamento {ano}"
agent: finance-planner
created: {YYYY-MM-DD}
updated: {YYYY-MM-DD}
tags: [finance, planning, orcamento, "{ano}"]
related: ["[[../controller/{AAAA-MM}-fechamento]]", "[[../../project/finance-policy]]", "[[cash-plan-13w]]", "[[../strategy/validations]]"]
---

## Base
Fechamento #F{AAAA-MM} FECHADO em {data} · política v{N} aprovada em {data} · cenário: base | conservador

## Por grupo (plano de contas) — mês a mês
| Grupo | Jan | … | Dez | Total | Premissa # | Origem |
|---|---|---|---|---|---|---|
| 1 Receita recorrente | | | | | P1 | contratos (TEJO) |
| 4 Despesa fixa | | | | | P3 | média 3 FECHADOS #F…-20 |

## Premissas
| # | Premissa | Valor | Origem | Registrada em | Informada por | Válida até | Cenário |
|---|---|---|---|---|---|---|---|

## Metas e marcos
| Marco | Data | Critério de aceite (verificável por TIGRE) | Dono |
|---|---|---|---|

## Realizado vs plano (atualizado por mês FECHADO)
| Mês | Planejado | Realizado (#id) | Desvio | Causa |
|---|---|---|---|---|
```
