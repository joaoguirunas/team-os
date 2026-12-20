# Fluxo `*propagate`

> Movido do SKILL.md (M18). As regras absolutas ficam no SKILL; aqui está o passo a passo.

1. Scan de projetos
2. Diff de agentes **e skills** (por hash/conteúdo) vs CT
3. Confirmação com preview (use `--dry-run` para inspecionar antes)
4. Sincroniza para cada destino, **sempre com `--match-target-squads`** (modo propagate):
   - **Agentes**: atualiza só os das squads **já instaladas** no destino. **NUNCA re-adiciona squad podada** — squad ausente é poda intencional por categoria, não drift. (Internamente o script deriva as squads do que existe no destino; agente de squad ausente é pulado.)
   - **Skills**: atualiza as que diferem (incluindo `team-os`); skills extras do destino são preservadas; `team-os-creator` e `sala-de-controle` nunca são enviadas. Projeto comum que ainda tem `sala-de-controle`/`maestri-os` (versão antiga): a skill **não** é atualizada nem removida — sai `LEGACY_SKILL=<nome>|…` (avise; a pasta pode ir para a Lixeira quando o usuário quiser)
   - **Pasta de Sala antiga** (sem agentes, com `sala-de-controle` ou `maestri-os`): o script **não atualiza nada**, imprime `LEGACY_CONTROL_ROOM=1` + `NEXT=bash "<CT>/…/migrate-sala-to-ct.sh" "<pasta>"` e sai 0 — avise e sugira o `*migrate-sala`
   - **Agentes próprios** (`origin: custom`): os que já existem no destino são atualizados; para levar um novo, `--custom <nome1,nome2|all>`.
   - **Arquivos que o usuário criou no destino** (agente, skill ou arquivo dentro de uma skill) nunca são tocados nem apagados.
   - **Agentes órfãos**: agente do destino que já foi do pack (registrado no `installed.json` ou no histórico git do CT), não existe mais no CT e não é `origin: custom` sai como `ORPHAN_AGENT=<nome>|…` (+ `ORPHAN_AGENTS=<n>`). **Nada é removido.** Órfão `social-*` (strategist/content/publisher/analyst) = projeto ainda na social antiga: o propagate **nunca** instala `instagram` ali (as squads vêm dos agentes do destino) e o projeto fica com dois gates editoriais — rode o `*migrate-social` nele.
5. **Edições feitas no projeto (conflitos)** — o script compara cada arquivo com o `.team-os/installed.json` do destino. Se a pessoa editou um arquivo lá e o CT não mudou, fica o dela, sem perguntar. Se ela editou **e** o CT também mudou, o script **não sobrescreve**: grava a versão nova ao lado (`<arquivo>.new`) e avisa com `CONFLICT_FILES=<n>` + uma linha `CONFLICT=<arquivo>` por arquivo (exit 0 — é aviso, não erro). Aí, **um arquivo de cada vez**, pergunte em linguagem simples (sem "hash", "conflito de merge" etc.): *"No projeto `<pasta>`, você mudou `<arquivo>` e a versão nova do team-os também mudou esse arquivo. O que prefere?"*
   - **Manter o meu** (padrão) → `install-to-project.sh … --match-target-squads --only <nome> --on-conflict keep` (a versão nova vai para a Lixeira e não pergunta de novo até o CT mudar esse arquivo outra vez);
   - **Usar o novo** → `… --only <nome> --on-conflict new` (o dela fica guardado em `.team-os/backups/<data>/` do projeto; guarda os 3 últimos);
   - **Ver a diferença** → mostre `diff -u "<arquivo>" "<arquivo>.new"` resumido em palavras ("o novo acrescenta…, o seu tem…") e pergunte de novo.
   `<nome>` é o nome do agente (`dev-qa`), da skill (`team-os`) ou do hook (`task-quality.sh`) do arquivo. Sem resposta, nada é decidido: o `.new` fica e o próximo `*propagate` lembra. Edição sem decisão nunca se perde — nem com `--dry-run`, que não grava nada.
6. **NÃO commita nos destinos** — as mudanças ficam no working tree de cada projeto (RULE #12). O commit é feito **dentro da sessão daquele projeto**, pelo usuário. Commit a partir do CT é **só no CT**.
7. Relatório (AGENTS_UPDATED, SKILLS_UPDATED, `CHANGED_FILES`, decisões tomadas, projetos com working tree atualizado, …). O `scan-ct-projects.sh`/`dashboard.sh` mostram à parte os arquivos editados no projeto (`DRIFT_CONFLICT`, `SKILLS_CONFLICT`) — não são "desatualizados".

> ⚠️ **Nunca** rode propagate/install sem escopo de squad num projeto já podado — isso re-instalaria as squads removidas. O `--match-target-squads` é a salvaguarda: respeita a categoria de cada projeto. Para um projeto novo, use `--squads <categoria>` explícito.
