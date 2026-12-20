# *organizar — organização de pastas (detalhe)

```bash
python3 "${CLAUDE_PROJECT_DIR:-$(git rev-parse --show-toplevel 2>/dev/null || pwd)}/.claude/skills/sala-de-controle/scripts/org-map.py" --tree
```

Padrão que o pack entende: na raiz, `0 | Centro de Treinamento` (CT — fonte do pack e casa da Sala) + os negócios, cada um com `<Negócio>/<Negócio> | <Projeto>`; uma pasta-grupo (ex.: `Outros/`) pode reunir negócios menores um nível abaixo (`Outros/<Negócio>/<Negócio> | <Projeto>`). O script aponta: projeto solto na raiz, nome fora do padrão `<Negócio> | …`, nível extra de pasta, projeto sem squad, squad sem smart-memory, sem `team-os`, negócio vazio e **Sala antiga** (`SALA_ANTIGA`: pasta fora do CT com `sala-de-controle`, com a antiga `maestri-os` ou com "Sala de Controle" no nome) — a sugestão traz o comando de migração `migrate-sala-to-ct.sh` (simulação por padrão; quem roda é o usuário ou o `/team-os-creator`).

Entregue ao usuário:
1. **A árvore atual** (negócio → projeto → squads · smart-memory).
2. **O que está fora do padrão**, um item por linha, em linguagem simples.
3. **A proposta**: a árvore como ficaria + a lista de ações, cada uma com **quem executa**:
   - mover/renomear pasta → o **usuário** (Finder), com o aviso: sessões abertas naquela pasta ficam órfãs e o histórico de conversas do Claude fica preso ao caminho antigo — feche as sessões antes;
   - instalar/atualizar squad ou `team-os`, migrar Sala antiga → **`/team-os-creator`** no CT (se houver outra sessão do CT aberta, ofereça despachar o pedido para ela);
   - criar smart-memory → abrir sessão no projeto e rodar `/team-os` (ofereça abrir, passo 7).
4. Grave tudo em `organizacao.md`. **Você não move, não renomeia e não instala nada** — nem com o OK: com o OK, você **despacha** para quem executa.
