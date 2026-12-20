# Fluxo `*painel`

> Movido do SKILL.md (M18). As regras absolutas ficam no SKILL; aqui está o passo a passo.

**Mapa do pack (8788)**: mostra tudo que existe no CT, não quem está trabalhando. Para os **agentes em produção (8787)** — quem está trabalhando agora em cada projeto — é o `*painel` da `sala-de-controle` (`/sala-de-controle` numa sessão do CT). Mesma identidade e mecânica; link cruzado no topo de cada um.

```bash
python3 .claude/skills/team-os-creator/scripts/painel/serve.py --bg       # sobe (ou reaproveita) em http://127.0.0.1:8788
python3 .claude/skills/team-os-creator/scripts/painel/serve.py --status
python3 .claude/skills/team-os-creator/scripts/painel/serve.py --stop
```

1. Rode o `serve.py --bg` (imprime `STARTED=1 URL=…` ou `ALREADY=1 URL=…`).
2. Abra a URL **no navegador do próprio Claude** (`preview_start` com `url: "http://127.0.0.1:8788"`; em terminal puro, `open http://127.0.0.1:8788`).
3. Diga em uma linha o que está no ar (nº de squads, agentes, skills, projetos) e volte ao Command Center.
4. `*painel stop` → `serve.py --stop`.

O que ele lê (só leitura, só no CT): `presets/*.yaml` (squads, persona, cargo, archetype, skills por agente), `.claude/agents/*.md` (frontmatter, seções, skills citadas), `.claude/skills/*/SKILL.md` (frontmatter, seções, quem usa), `org-map.py` da `sala-de-controle` (em que projetos cada squad está). Relê os arquivos a cada 10 s — agente ou skill novo aparece sozinho. Nunca é propagado: é parte da `team-os-creator`.
