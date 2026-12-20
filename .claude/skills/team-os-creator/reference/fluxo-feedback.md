# Fluxo `*feedback`

> Movido do SKILL.md (M18). As regras absolutas ficam no SKILL; aqui está o passo a passo.

As correções que o usuário faz nos projetos voltam para o CT. Nos destinos, o lead da `/team-os` anota cada correção como uma linha `[skill-feedback] <skill|agente>: <correção> (AAAA-MM-DD)` no `_inbox/` (convenção em `team-os/reference/estrutura-smart-memory.md`); o `*compact` leva a linha para o `DIGEST.md` da área.

1. **Varredura (só leitura):** `bash .claude/skills/team-os-creator/scripts/feedback-scan.sh` — mesma raiz do `scan-ct-projects.sh` (`--root <pasta>` ou `--project <pasta>` para um só). Lê só `_inbox/*.md` e `DIGEST.md` de cada `docs/smart-memory/`, nunca `_archive/`. Saída: `FEEDBACK=<projeto>|<alvo>|<texto>`, `TARGET=<alvo>|<skill|agente|desconhecido>|<ocorrências>|<projetos>`, `REPEAT=<alvo>|<projetos>` e os totais. `FEEDBACK_TOTAL=0` → diga isso em uma linha e encerre.
2. **Mostrar agrupado** — uma tabela por alvo (mais projetos primeiro): alvo, tipo, quantas vezes, em quais projetos, as correções em 1 linha cada. Alvo `desconhecido` (nome que não existe no CT) → pergunte a qual skill/agente se refere.
3. **Propor, alvo por alvo** — leia o arquivo do alvo no CT e proponha a menor mudança que evita a repetição: (a) ajuste no método da skill ou no body do agente (regra, passo, critério), ou (b) linha nova na tabela `| Desculpa | Realidade |` do agente quando a correção desmonta uma racionalização. Mostre o diff proposto. **Nunca** mexa no bloco `## Native Teams Protocol` (é canônico; só `*migrate`).
4. **Regra da repetição:** a mesma falha corrigida **2 vezes em projetos diferentes** (`REPEAT=`) é sinal de que texto não basta → além da edição, **considere uma barreira estrutural**: hook novo ou ampliado em `.claude/hooks/` (com casos no `test-hooks.sh`), gate de task ou checagem no `*audit`. Proponha; não crie sem OK.
5. **Aplicar só com OK** — um alvo por vez; o usuário pode aceitar, ajustar ou pular cada um. Nada é alterado nos projetos destino (as linhas `[skill-feedback]` ficam lá; quem limpa é o `*compact` daquele projeto).
6. **Ciclo Definition of Done** para cada alvo alterado (suba `version`/`updated` da skill; regra de garantia alterada → `*pressure-test`) → `*audit` → `generate-agents-page.py` → `*propagate --match-target-squads`.
