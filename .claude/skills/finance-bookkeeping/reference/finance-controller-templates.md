# finance-controller — Template — fechamento mensal

```markdown
---
kind: report
status: active
summary: "Fechamento {AAAA-MM} — {ABERTO | FECHADO} · {n}/{m} contas conciliadas · {k} diferenças · {p} [DOC PENDENTE] · resultado #F{AAAA-MM}-10 R$ ____ · QA {pendente | PASS {data}}"
title: "Fechamento Mensal — {AAAA-MM}"
agent: finance-controller
created: {YYYY-MM-DD}
updated: {YYYY-MM-DD}
tags: [finance, fechamento, controller, "{AAAA-MM}"]
related: ["[[conciliacao-{AAAA-MM}]]", "[[../research/{AAAA-MM}-coleta]]", "[[../../project/chart-of-accounts]]", "[[../tax/para-o-contador-{AAAA-MM}]]"]
---

## Status: ABERTO | FECHADO
FECHADO em {data} · PASS de TIGRE em {data} (`agents/finance/qa/…`). Enquanto ABERTO, nenhum `#id` abaixo pode ser citado fora deste arquivo.

## 1. Números do mês
| # | Número | Valor | Origem (lançamentos / extrato) | Conciliação | Status |
|---|---|---|---|---|---|
| #F{AAAA-MM}-01 | Receita bruta (Σ 1.x) | R$ ____ | #lanc … | ✅ / ⚠ | |
| #F{AAAA-MM}-05 | Margem de contribuição (valor · %) | R$ ____ · __% | fórmula 03 − 04 | | |
| #F{AAAA-MM}-10 | Resultado do mês | R$ ____ | fórmula 08 + 09 | | |
| #F{AAAA-MM}-17 | Saldo final — conta operacional | R$ ____ | extrato {data} | ✅ diferença 0 | |
| #F{AAAA-MM}-19 | Saldo conciliado total | R$ ____ | Σ saldos por conta | | |
| #F{AAAA-MM}-20 | Custo fixo mensal (média 3 FECHADOS) | R$ ____ | #F…-06 × 3 | | |

## 2. Conciliação por conta
| Conta (alias) | Saldo extrato | Saldo contábil | Diferença | Pares ✅ | Itens ⚠ | Status |
|---|---|---|---|---|---|---|

## 3. Diferenças de conciliação e estornos
| ⚠ / #lanc-E | Valor | Hipótese ou motivo | Documento esperado | Referência ao original | Resolvido em |
|---|---|---|---|---|---|

## 4. Pendências [DOC PENDENTE]
| #lanc | Valor | Conta 9.x | Contraparte (alias) | Pergunta pronta (NILO) | Desde |
|---|---|---|---|---|---|

## 5. Checklist de fechamento (10 itens — `/finance-bookkeeping` §7)
## 6. Planilhas
```
