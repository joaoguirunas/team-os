# finance-tax — Template — apuração mensal

```markdown
---
kind: report
status: active
summary: "Apuração {AAAA-MM} — {n} tributos · {k} preparados · {v} validados pelo contador · {r} recolhidos · {c} [CONFIRMAR COM CONTADOR] · base #F{AAAA-MM} {FECHADO|ABERTO}"
title: "Apuração fiscal — {AAAA-MM}"
agent: finance-tax
created: {YYYY-MM-DD}
updated: {YYYY-MM-DD}
tags: [finance, tax, apuracao, "{AAAA-MM}"]
related: ["[[../controller/{AAAA-MM}-fechamento]]", "[[calendario-fiscal]]", "[[regras]]", "[[para-o-contador-{AAAA-MM}]]"]
---

## Base
Fechamento #F{AAAA-MM} — {FECHADO em {data} | ABERTO → tudo abaixo é rascunho} · regime lido em finance-context.md (confirmado pelo contador em {data})

## Por tributo
| Tributo | Base (#id listados) | Regra (alíquota/faixa + fonte, consultado em) | Deduções/retenções (comprovante) | Valor preparado | Vencimento (regra + fonte) | Status | Validado por (alias, data, meio) | Recolhido (data, comprovante) |
|---|---|---|---|---|---|---|---|---|

## Variações > 20% vs {mês anterior}
| Tributo | Antes | Agora | Causa (base #id ou regra com fonte) |
|---|---|---|---|

## Conferência de notas
| Nota | Natureza | Parte (alias) | Valor = #id | Retenção | Competência | Par | Resultado |
|---|---|---|---|---|---|---|---|

## [CONFIRMAR COM CONTADOR]
1. {pergunta numerada — o que falta, por que, prazo pedido}
```
