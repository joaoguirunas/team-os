# Fluxo default — Command Center

> Movido do SKILL.md (M18). As regras absolutas ficam no SKILL; aqui está o passo a passo.

### Passo 0 — Render do Command Center (determinístico)

Rodar o script que escaneia e renderiza o painel:
```bash
bash .claude/skills/team-os-creator/scripts/dashboard.sh
```
Ele chama o `scan-ct-projects.sh` (que reporta, por projeto: `team-os` instalada, nº de agentes, smart-memory e **drift vs CT por hash** — em dia / desatualizados / ausentes) e imprime o painel + as ações. Mostre a saída ao usuário.

No topo sai sempre a linha *"Sala de Controle: no CT · /sala-de-controle abre o painel em 127.0.0.1:8787"*. Se o scan marcar alguma pasta de Sala antiga (`IS_LEGACY_CONTROL_ROOM=1`), sai um bloco destacado *"⚠ Sala de Controle em pasta separada: <pasta>…"* com o comando de migração: **avise o usuário e sugira o `*migrate-sala`** (dry-run primeiro). Nada muda sem OK.

### Passo 1 — Layout do painel (referência)

O `dashboard.sh` produz um painel neste espírito (o formato exato é o que o script imprimir — não reformate):

```
╔═══════════════════════════════════════════════════════════╗
║  team-os-creator  ·  Command Center  ·  by João Guirunas  ║
╚═══════════════════════════════════════════════════════════╝

  CT (fonte): {N} agentes · {N} skills · {N} squads

  Projetos irmãos:
  ┌─────────────────┬──────────┬──────────┬──────────────┬────────────┐
  │ Projeto         │ team-os  │ agentes  │ smart-memory │ drift      │
  ├─────────────────┼──────────┼──────────┼──────────────┼────────────┤
  │ {projeto-a}     │ ✓        │ 22       │ ✓            │ 3 desatual.│
  │ {projeto-b}     │ ✗        │ 0        │ ✗            │ não instal.│
  └─────────────────┴──────────┴──────────┴──────────────┴────────────┘

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  [1] Criar equipe       → novos agentes/squad (segue todo o processo: NTP + smart-memory + skills + modelo híbrido)
  [2] Atualizar equipes  → propaga o drift detectado para os projetos (*propagate)
  [3] Instalar equipe    → instala squad + skills + team-os num projeto (*install)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

Cada ação mapeia para os fluxos abaixo (`*create`/`*squad`, `*propagate`, `*install`). Toda criação/edição roda `*audit` ao final.
