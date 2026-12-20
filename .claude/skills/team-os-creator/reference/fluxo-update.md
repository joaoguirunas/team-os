# Fluxo `*update`

> Movido do SKILL.md (M18). As regras absolutas ficam no SKILL; aqui está o passo a passo.

Para quem usa o pack (mentorado): traz a versão nova do team-os para esta pasta sem perder agentes, skills ou edições próprias. Script: `scripts/update-pack.sh` (saída `KEY=value`; exit 0 ok · 1 erro · 2 há decisões pendentes). Fale sempre em linguagem simples — sem "manifest", "hash" ou "sha256" na conversa.

**O que é de quem:** o `pack-manifest.json` (raiz) lista os arquivos do pack. Tudo que não está nele é do usuário e nunca é tocado: agentes `origin: custom`, skills próprias, `presets/custom/`, `docs/smart-memory/`, `.team-os-root`, `.claude/settings.local.json`. O estado local fica em `.team-os/` (ignorado pelo git): `installed.json`, `backups/`, `removed/`, `update-report.md`.

1. **Verificar** — `bash .claude/skills/team-os-creator/scripts/update-pack.sh --check` (não grava nada). Se `UPDATE_AVAILABLE=0`: diga que está em dia (e, se houver `PENDING_FILE`, ofereça resolver as pendências do passo 6) e pare.
2. **Resumo simples** — a partir da saída, em poucas linhas: versão atual → nova; o que há de novo (leia o `CHANGELOG_FILE` e resuma em 2–4 itens, sem jargão); quantos arquivos vão ser atualizados (`FILES_UPDATE`), adicionados (`FILES_ADD`) e retirados (`FILES_REMOVE` — vão para `.team-os/removed/`, nada é apagado); e quantos arquivos **que você mudou** também mudaram no pack (`FILES_CONFLICT`) — "os seus ficam como estão; a versão nova fica ao lado para você decidir". Diga que os agentes próprios e as edições que o pack não mudou ficam intactos.
3. **UMA confirmação** — "Posso atualizar?" Sem OK explícito, nada é aplicado.
4. **Aplicar** — `update-pack.sh --apply --yes` (baixa a versão, confere cada arquivo e só então aplica; guarda cópia dos trocados em `.team-os/backups/<data>/`, mantém as 3 mais recentes). Se vier `ERROR=` (ex.: verificação falhou), explique em uma linha e pare — nada foi alterado.
5. **Relatar** — o resumo do `.team-os/update-report.md` em linguagem simples. Não liste os `CHANGED=` um a um se forem muitos; diga onde está o relatório.
6. **Decisões, uma de cada vez** — para cada `CONFLICT=<arquivo>` (ou `PENDING_FILE=` do `--status`), pergunte em linguagem simples: *"Você mudou `<arquivo>` e a versão nova do pack também mudou esse arquivo. O que prefere?"* com 3 opções:
   - **Manter o meu** (padrão) → `update-pack.sh --resolve <arquivo>=keep` (a versão nova vai para a Lixeira);
   - **Usar o novo** → `update-pack.sh --resolve <arquivo>=new` (o seu fica guardado em `.team-os/backups/`);
   - **Ver a diferença** → mostre `diff -u <arquivo> <arquivo>.new` resumido em palavras ("o novo acrescenta…, o seu tem…") e pergunte de novo.
   Nunca resolva sem resposta; se o usuário quiser deixar para depois, as pendências continuam (`--status` mostra).
7. **Audit** — `*audit` (`validate-agent.sh` e `--skills`); o `--apply` já roda o `validate-agent.sh` (`AUDIT=`) e reinjeta o bloco Native Teams Protocol nos agentes próprios (`NTP_REINJECTED=`). Se o audit falhar, mostre o motivo em uma linha.
8. **Oferecer o `*propagate`** — "Quer levar a versão nova para os seus projetos?" → rode primeiro em **dry-run** (`install-to-project.sh … --match-target-squads --dry-run`) e mostre o que mudaria em cada projeto; só propague com OK.

Desfazer: `update-pack.sh --undo` volta o último `--apply` (ou `--resolve …=new`): os arquivos trocados voltam, os novos vão para a Lixeira. Outra versão: `--to vX.Y.Z`. Sem internet: `--from <pasta com o pack>`. Sem git o update funciona igual (baixa o pacote da versão pelo GitHub).

**Regras:** o `*update` nunca faz `git commit`/`push`/`pull`/`checkout` e **nunca sugere commit ou push ao usuário** (RULE #14) — ele decide o que fazer com o git dele. Na pasta do mantenedor (`.team-os-maintainer`) o `--apply` é recusado: lá o ciclo é o de release.
