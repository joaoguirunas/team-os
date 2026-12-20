# Fluxo `*organize`

> Movido do SKILL.md (M18). As regras absolutas ficam no SKILL; aqui está o passo a passo.

Organização de pastas é parte do Command Center — o `dashboard.sh` já imprime a árvore; este fluxo aprofunda e propõe.

1. `python3 .claude/skills/sala-de-controle/scripts/org-map.py "<raiz>" --tree` (fonte única, read-only — mesma do `/sala-de-controle *organizar`).
2. Padrão esperado: `<raiz>/0 | Centro de Treinamento` (CT — fonte do pack e casa da Sala de Controle) · `<raiz>/<Negócio>/<Negócio> | <Projeto>` (projeto com squad + smart-memory) · `<raiz>/<Grupo>/` (ex.: `Outros/`) reúne negócios menores um nível abaixo — `Outros/<Negócio>/<Negócio> | <Projeto>` ou `Outros/<Negócio> | <Projeto>`; o scan, o `*propagate` e o `*feedback` leem esse nível. Pasta de Sala separada é antiga (achado `SALA_ANTIGA`).
3. Mostre, em linguagem simples: **árvore atual → o que está fora do padrão → árvore proposta → lista de ações**, cada ação com quem executa e o aviso de risco:
   - mover/renomear pasta → **usuário** no Finder (ou você, só com OK explícito para aquela ação). Avisar antes: sessões abertas na pasta ficam órfãs e o histórico do Claude (`~/.claude/projects/<caminho>`) fica preso ao caminho antigo — fechar as sessões antes;
   - squad faltando / squad errada para a categoria → `*install --squads <categoria>` (poda de squad errada: só com OK, e nunca apagar smart-memory);
   - `team-os` ausente ou desatualizada → `*propagate`;
   - smart-memory ausente → abrir sessão na pasta e rodar `/team-os`;
   - pasta de Sala antiga (`SALA_ANTIGA`) → `*migrate-sala` (dry-run primeiro).
4. Uma decisão por vez (memória do usuário: resumo primeiro, sem jargão). **Nada é movido, renomeado ou instalado sem OK explícito, ação por ação.**
