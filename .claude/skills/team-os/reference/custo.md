# Custo visível (`session-cost.py`)

Lê os transcritos locais do Claude Code (`~/.claude/projects/<projeto>/*.jsonl`), sem rede, e mostra o que a sessão está gastando.

```bash
python3 -I <raiz>/.claude/skills/team-os/scripts/session-cost.py [--project <pasta>] [--session <id>] [--days N] [--json]
```

Padrão: projeto = pasta atual, últimos 7 dias, todas as sessões. Saída `COST_*=valor` + até 5 linhas em português.

## Como ler
- **Contexto atual**: tamanho da conversa agora. Acima de 200k cada turno fica caro: compacte ou abra sessão nova.
- **Compactações / turnos >200k**: muitas compactações ou muitos turnos grandes = sessão longa demais.
- **Subagentes (em Opus)**: cada spawn em Opus custa bem mais que em Sonnet; deve ser raro.
- **Tokens**: entrada, cache escrito, cache lido e saída. O cache lido domina o volume, mas é barato por token.
- **US$ estimado**: tokens × `reference/precos-modelos.json`. É **estimativa**: quem usa assinatura não paga por token; serve para comparar semanas, não para fatura. Se os preços mudarem, edite o JSON.

## Falhas
Sem transcritos ou formato desconhecido: `COST_STATUS=UNAVAILABLE` ("custo indisponível"), exit 0. Sem uso no período: `COST_STATUS=EMPTY`. Mensagens repetidas (mesmo id) contam uma vez.
