# finance-analyst — Template — coleta do período

```markdown
---
kind: report
status: active
summary: "Coleta {AAAA-MM}: {N} documentos, {K} classificados, {P} [DOC PENDENTE], {F} fiscais separados para RENO"
title: "Coleta de documentos — {AAAA-MM}"
agent: finance-analyst
created: {YYYY-MM-DD}
updated: {YYYY-MM-DD}
tags: [finance, research, coleta, "{AAAA-MM}"]
related: ["[[../controller/{AAAA-MM}-fechamento]]", "[[pendencias]]", "[[../../project/finance-context]]"]
---

## Fontes consultadas
| Fonte | Alias | Período | Arquivo (pasta do projeto) | Recebido em |
|---|---|---|---|---|

## Documentos
| # | Tipo | Nº / arquivo | Data | Valor | Contraparte (alias) | Conta sugerida (regra §) | Status |
|---|---|---|---|---|---|---|---|
| 1 | extrato / NF / fatura / contrato / folha / comprovante | … | … | R$ … | cliente-{slug} | 1.1 (regra: …) | classificado / pendente |

## Fiscais (para RENO)
| # | Documento | Natureza declarada | Retenção destacada | Arquivo |
|---|---|---|---|---|

## Declarado pelo usuário — [DOC PENDENTE]
| # | O que | Valor declarado | Declarado em | Documento que falta | Pergunta pronta |
|---|---|---|---|---|---|

## Pendências
- [DOC PENDENTE] {documento} — perguntar a {quem}: "{pergunta}"
- [FONTE PENDENTE] {índice/tarifa} — fonte primária não localizada em 2 tentativas
```
