# finance-reporter — Template — relatório mensal

```markdown
---
kind: report
status: active
summary: "Relatório {AAAA-MM} v{N} — resultado #F{AAAA-MM}-10 R$ ____ · reserva {n} meses vs mín {m} · {k} alertas · {d} decisões pedidas · PASS {data} · enviado {data | pendente}"
title: "Relatório financeiro — {AAAA-MM} — v{N}"
agent: finance-reporter
created: {YYYY-MM-DD}
updated: {YYYY-MM-DD}
tags: [finance, reporting, "{AAAA-MM}", "v{N}"]
related: ["[[../controller/{AAAA-MM}-fechamento]]", "[[../planning/cash-plan-13w]]", "[[../billing/aging]]", "[[../tax/calendario-fiscal]]", "[[indicadores]]"]
---

## 0. Cabeçalho — {AAAA-MM} · v{N} · #F{AAAA-MM} FECHADO em {data} · PASS TIGRE {data} · destinatários: {papéis}
## (v{N+1} apenas) Correções em relação à v{N}
## 1. Resumo — 5 linhas, cada uma com (#id)
## 2. Alertas
| Alerta | Valor (#id) | Limite (política §) | Data | Opção em análise | Quem decide |
|---|---|---|---|---|---|
## 3. Receita · 4. Custos e despesas (3 maiores variações + causa) · 5. Margem e resultado
## 6. Caixa e runway — saldo por conta (alias) (#id) · reserva {n} meses vs mín · burn · runway · GAP S{n} R$ ____
## 7. Inadimplência — aging por faixa (#id) · % vs limite · concentração · negociações
## 8. Realizado vs plano — | Linha | Planejado | Realizado (#id) | Desvio | Causa |
## 9. Obrigações — | Tributo | Valor | Status (preparado/validado/recolhido) | Atraso (custo) |
## 10. Decisões pedidas — | Decisão | Opções com custo | Prazo | Quem decide (usuário) |
## 11. Anexos — caminhos
```
