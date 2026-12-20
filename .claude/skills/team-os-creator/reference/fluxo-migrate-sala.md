# Fluxo `*migrate-sala`

> Movido do SKILL.md (M18). As regras absolutas ficam no SKILL; aqui está o passo a passo.

Leva uma pasta de Sala de Controle antiga (de versões em que a Sala morava numa pasta própria, ex.: `<raiz>/1 | Sala de Controle`, ou uma pasta com `maestri-os`) para o CT. Gatilho: aviso do Command Center, `LEGACY_CONTROL_ROOM=1` no `*propagate`, `PROJECT_ARCHETYPE=legacy-control-room` ou achado `SALA_ANTIGA` do `org-map.py`.

1. **Simulação (padrão):** `bash .claude/skills/team-os-creator/scripts/migrate-sala-to-ct.sh "<pasta-antiga>"` — mostra o que seria copiado de `<antiga>/docs/smart-memory/sala-de-controle/` (e `maestri/`, como histórico) para `CT/docs/smart-memory/sala-de-controle/`. Colisão vira `-da-pasta-antiga`, nunca sobrescreve; `PANORAMA.md` e `snapshot.json` não são copiados (regeneram). Lista sessões abertas na pasta antiga.
2. Resuma ao usuário em linguagem simples e peça **um OK**. Avise para fechar as sessões abertas na pasta antiga.
3. Com OK: `… migrate-sala-to-ct.sh "<pasta-antiga>" --apply` — copia, anota no `registry.md` "Sala migrada para o CT em <data>" e manda a pasta antiga para a Lixeira (`trash.sh`, nunca apaga).
4. Oriente: sessão no CT → `/sala-de-controle` (abre o painel em 127.0.0.1:8787). Teste hermético: `test-migrate-sala.sh`.
