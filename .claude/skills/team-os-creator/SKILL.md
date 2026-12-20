---
name: team-os-creator
description: "Factory de agentes do Claude Code, exclusiva deste repositório fonte. Use ao criar agentes ou squads, atualizar o pack (*update), propagar, instalar, auditar ou migrar o bloco NTP."
user-invocable: true
argument-hint: "[*analyze | *squad <preset> | *create <role> | *migrate | *bootstrap | *skills <agente> | *pressure-test <agente> | *audit | *update | *propagate | *feedback | *migrate-social <pasta> | *migrate-sala <pasta> | *install | *organize | *painel]"
version: "3.9.1"
updated: "2026-12-12"
---

# team-os-creator — Agent Factory

Skill criadora de agentes do Claude Code. Propósito único: **gerar e manter agentes nativos** seguindo o Native Teams Protocol — autônomos, com smart-memory integrada, sem orquestrador externo. Output: `.md` em `.claude/agents/` + skills + bootstrap de `docs/smart-memory/` + injeção em `CLAUDE.md`.

> Os fluxos longos moram em `reference/fluxo-<nome>.md` (lidos só quando o fluxo roda). Aqui ficam as regras absolutas, a tabela de comandos e o essencial de cada fluxo.

---

## Regras absolutas

1. **NUNCA criar agente sem `memory: project`** no frontmatter.
2. **SEMPRE injetar "Native Teams Protocol"** em todo agente criado ou atualizado — nunca o antigo "Contrato com team-os".
3. **SEMPRE validar compliance** após criar (`scripts/validate-agent.sh`).
4. **SEMPRE propor skills** relevantes ao role do agente.
5. **Idempotente** — se agente com mesmo nome existe, oferecer: atualizar / pular / renomear / cancelar.
6. **Squad focada** — cada agente com escopo distinto, sem sobreposição de autoridade. **Sem teto de tamanho**: a squad tem os agentes que o domínio exige (`social` — o estúdio — e cada squad de plataforma têm 3, `dev` 12, `seo` 15). "Essencial" = 5, "completa" = preset.
7. **NUNCA criar agente de orquestração/lead** — o main session do Claude Code é o lead nativo.
8. **`team-os-creator` e `sala-de-controle` nunca são copiadas para projetos destino** — existem SÓ no CT. São as duas skills exclusivas do CT: o `install-to-project.sh` pula as duas sempre (nem `--extra-skills` as leva).
9. **`*install` entrega a infra, não a smart-memory** — copia agents + skills (incluindo `team-os`) + `settings.json` (+ hooks opcionais). A smart-memory é construída no projeto pelo próprio `/team-os` na 1ª sessão, a partir do codebase real (Discovery Engine). `*bootstrap` continua disponível para criação manual/no CT.
10. **`*migrate` converte agentes antigos** — remove "Contrato com team-os", injeta "Native Teams Protocol".
11. **`team-os` É DISTRIBUÍDA aos projetos** — é obrigatória no destino para o usuário rodar `/team-os` em cada sessão. `*install` sempre a inclui. Só `team-os-creator` e `sala-de-controle` ficam no CT.
12. **DEFINITION OF DONE — toda alteração em agente/skill é entregue COMPLETA e REFINADA, sem ser lembrado.** Ao criar/atualizar qualquer agente ou skill, executar SEMPRE o ciclo inteiro de uma vez (ver "Definition of Done" abaixo): refinar tudo → sincronizar docs (contagens + catálogo no `README.md` e `CLAUDE.md`) → `*audit` → **(só o mantenedor) commit no CT com descrição** → `*propagate --match-target-squads` para TODOS os projetos com a squad afetada → relatar quais destinos ficaram com mudanças no working tree. **O COMMIT É SÓ NO CT, e só do MANTENEDOR** (quem tem o arquivo `.team-os-maintainer` na raiz do CT — ignorado pelo git, existe só na máquina do criador): quem apenas baixou o pack **não recebe proposta de commit, push nem CHANGELOG** — o ciclo dele termina no `*audit`/`*propagate`. Nunca commitar os projetos destino a partir do CT — o commit de cada destino é feito dentro da sessão daquele projeto, pelo usuário. Nunca entregar pela metade nem deixar contagem/catálogo desatualizados. Push continua exigindo confirmação de branch (padrão `main`).
13. **A Sala de Controle mora no CT.** É exclusiva do CT, como o `team-os-creator`: nunca vai para projeto por `*install`/`*propagate` — `--extra-skills sala-de-controle` e `--squads none` (antigo modo Sala) são recusados com `ERROR=sala_mora_no_ct`. Para usar, abra uma sessão no CT e rode `/sala-de-controle` (painel de agentes em produção em 127.0.0.1:8787). O `maestri-os` foi removido do pack. Pasta de Sala antiga (`1 | Sala de Controle`, ou pasta sem agentes com `sala-de-controle`/`maestri-os`) → **avisar e sugerir** `migrate-sala-to-ct.sh` (dry-run primeiro); nada muda sem OK.
14. **O `*update` nunca faz commit nem push — e nunca sugere isso ao usuário.** Ele troca arquivos do pack um a um, guarda cópia de segurança, nunca roda `git pull`/`merge`/`checkout`/`commit`/`push` e não mexe no índice git. O que fazer com o git dele é decisão do usuário: o relatório só lista os arquivos alterados.
15. **Agente criado por quem não é o mantenedor é agente PRÓPRIO.** Sem `.team-os-maintainer` na raiz, o `*create` gera o agente com `origin: custom` no frontmatter e o registra em `presets/custom/custom.yaml` (o `generate-agent.sh` faz os dois). Essa pasta e esses agentes nunca são tocados pelo `*update`; o `*audit` os confere com as mesmas regras e os conta à parte ("N do pack + M próprios"). Nunca registrar agente próprio num preset do pack.

> **Dois mecanismos de memória (complementares):** `memory: project` (RULE #1) é campo real de subagent — memória persistente por agente em `.claude/agent-memory/<nome>/`, mantida pelo runtime. A smart-memory compartilhada (`docs/smart-memory/`, Obsidian) é distinta: funciona por **convenção** (NTP + `CLAUDE.md`). Coexistem.

---

## Comandos

| Input | Ação |
|---|---|
| `/team-os-creator` | **Command Center** — escaneia as pastas irmãs, mostra status por projeto e abre 3 ações: Criar / Atualizar / Instalar |
| `/team-os-creator *analyze` | Só análise: archetype detectado, sem criar |
| `/team-os-creator *squad <preset>` | Cria squad inteira de preset (`dev`/`sites`/`social`/`instagram`/`tiktok`/`youtube`/`linkedin`/`traffic`/`pm`/`sales`/`brand`/`finance`/`legal`/`seo`/`security`/`robotics`/`book`/`custom` — a lista real é o `name:` de cada `presets/*.yaml`) |
| `/team-os-creator *create <role>` | Cria UM agente interativamente |
| `/team-os-creator *migrate` | Reinjeta o bloco NTP canônico em todos os agentes (`scripts/migrate-ntp.sh`; `--dry-run` mostra o diff) — também converte o antigo "Contrato com team-os" |
| `/team-os-creator *bootstrap` | Cria `docs/smart-memory/` + injeta protocolo no `CLAUDE.md` do projeto atual |
| `/team-os-creator *skills <agente>` | Enriquece agente existente com skills relevantes |
| `/team-os-creator *pressure-test <agente>` | Testa um agente contra cenários adversariais — obrigatório para agente novo antes do `*propagate` |
| `/team-os-creator *audit` | Valida compliance de todos os agentes (`validate-agent.sh`) **e** das skills (`validate-agent.sh --skills`) |
| `/team-os-creator *update` | **Atualiza o pack** nesta pasta para a versão mais nova **sem perder nada** do que o usuário criou ou editou (`scripts/update-pack.sh`): mostra o que muda, pede UMA confirmação, aplica com cópia de segurança e pergunta, um por um, o que fazer com os arquivos que o usuário mudou. Nunca faz commit/push. Ver "Fluxo `*update`" |
| `/team-os-creator *propagate` | Propaga agentes atualizados para outros projetos |
| `/team-os-creator *feedback` | Junta as correções `[skill-feedback]` anotadas nos projetos (`scripts/feedback-scan.sh`, só leitura), agrupa por skill/agente e propõe, alvo por alvo, a melhoria no CT — aplica só com OK. Ver "Fluxo `*feedback`" |
| `/team-os-creator *migrate-social <pasta>` | Leva um projeto da squad `social` antiga (strategist/content/publisher) para o estúdio `social` + squad(s) de plataforma (`scripts/migrate-social-split.sh`; dry-run primeiro, `--apply --platforms <lista>` só com OK). Ver "Fluxo `*migrate-social`" |
| `/team-os-creator *install` | Instala squads + skills (incluindo `team-os`) + `settings.json` em projeto destino. **Nunca** a Sala de Controle — ela mora no CT (`ERROR=sala_mora_no_ct`) |
| `/team-os-creator *migrate-sala <pasta>` | Leva uma pasta de Sala de Controle antiga (fora do CT) para o CT (`scripts/migrate-sala-to-ct.sh`; dry-run primeiro, `--apply` só com OK). Ver "Fluxo `*migrate-sala`" |
| `/team-os-creator *organize` | Mapa da organização de pastas (negócio → projeto → squads), pontos fora do padrão e proposta de melhoria. **Só propõe** — nada é movido, renomeado ou instalado sem OK explícito, ação por ação |
| `/team-os-creator *painel` | **Mapa do pack** (127.0.0.1:8788) no navegador do próprio Claude: o raio no centro, as squads do pack (17) no anel, os agentes de cada squad ao redor (persona + cargo), skills principais ligadas ao centro; clique na squad expande as skills dela, clique no agente/skill abre o perfil e o arquivo inteiro. Estático (o que existe), read-only. `*painel stop` derruba |

---

## Archetypes (9)

| Archetype | Quando usar |
|---|---|
| `architect` | Design arquitetural, ADRs, stories |
| `implementer` | Escreve código (frontend/backend/fullstack) |
| `hardening` | Resilência, retry, edge cases — APÓS features prontas |
| `reviewer` | QA com veredicto formal, read-only em código |
| `researcher` | Pesquisa técnica, comparação de libs, CVEs |
| `data` | Schema, migrations, queries, RLS |
| `devops` | Git, push, PRs, CI/CD, releases |
| `ux` | Research UX, component specs, a11y |
| `strategist` | Tese/postura/política e gate de aprovação — decide, nunca produz a peça |

Defaults de frontmatter (model/memory/effort/permissionMode/isolation por archetype), valores válidos e campos opcionais → `reference/archetypes-defaults.md` (+ `reference/archetypes.md`). **Regras duras:** `permissionMode` é **obrigatório em todo archetype** (o `*audit` dá erro se faltar; reviewer/strategist exigem `acceptEdits`; `bypassPermissions` é proibido neles). Política de modelo **Econômica**: planejamento (`architect`/`strategist`) = `inherit`; execução e QA = `sonnet` fixo; o `model` do arquivo PREVALECE sobre o `/config`; tarefa simples → `haiku` no spawn. **Nunca criar archetype `orchestrator`/lead** (RULE #7). Não adicionar `skills:` nem `mcpServers:` ao frontmatter (ignorados em Agent Teams).

## Presets e template

Presets (17 squads + `custom`; a lista real é o `name:` de cada `presets/*.yaml`; squad nova = preset novo, sem editar script) → `reference/presets-squads.md`. Template do agente (frontmatter + bloco NTP + H1 + linha `**Área na smart-memory:**`) e regras de path que o `*audit` valida → `reference/template-agente.md`. **O bloco NTP canônico vive só em `reference/native-teams-protocol.md`** (hash validado no `*audit`; só o `*migrate` o troca). Tools `mcp__*`: só servidores de `reference/mcp-servers.md`, forma curta `mcp__<server>`.

---

## Fluxos (resumo — passo a passo em `reference/`)

**Default — Command Center:** rodar `bash .claude/skills/team-os-creator/scripts/dashboard.sh` (scan + drift por hash) e mostrar a saída; 3 ações: Criar / Atualizar (`*propagate`) / Instalar. Pasta de Sala antiga (`IS_LEGACY_CONTROL_ROOM=1`) → avisar e sugerir `*migrate-sala`; nada muda sem OK. Toda criação/edição roda `*audit` ao final. → `reference/command-center.md`

**`*migrate`** — `scripts/migrate-ntp.sh --dry-run` (diff) → confirmação → `migrate-ntp.sh` → `*audit`. **`*bootstrap`** — pergunta antes de sobrescrever `docs/smart-memory/`; estrutura canônica do `team-os/scripts/discovery.sh`; injeta o Smart-Memory Protocol no `CLAUDE.md`. Agentes próprios (`origin: custom`, RULE #15) e "sugerir skills externas" (só com OK, skill por skill) → `reference/fluxo-migrate-bootstrap-custom.md`.

**`*install`** — instala SÓ a(s) squad(s) da categoria do projeto (`--squads <categoria>`; **nunca** `--squads all` → `ERROR=squads_all_without_match_target`; na dúvida pergunte; palpite com `detect-project-signals.sh "<pasta>"`). Social nunca vai sem plataforma (`social,instagram`). **Nunca** copia `team-os-creator` nem `sala-de-controle` (`ERROR=sala_mora_no_ct`); `team-os` vai sempre; **não** cria smart-memory (o `/team-os` constrói no 1º uso). Preview antes; backup `.claude.bak-*`; trava anti-worktree + hooks; `.team-os/installed.json`. → `reference/fluxo-install.md`

**`*propagate`** — scan → diff por hash → confirmação com preview (`--dry-run`) → sync **sempre com `--match-target-squads`**; **NUNCA re-adiciona squad podada**; nunca propagar/instalar sem escopo de squad num projeto podado; arquivos do usuário no destino nunca são tocados; conflito (usuário editou **e** o CT mudou) → `<arquivo>.new` e pergunta, **um arquivo por vez**, em linguagem simples (`--on-conflict keep|new`); **NÃO commita nos destinos** (RULE #12); órfãos só listados. → `reference/fluxo-propagate.md`

**`*update`** (para quem usa o pack) — `scripts/update-pack.sh --check` → resumo simples → **UMA confirmação** → `--apply --yes` → relato → decisões de conflito uma a uma (`--resolve <arq>=keep|new`) → `*audit` → oferecer `*propagate` em dry-run. Linguagem simples (sem "manifest"/"hash"). **Nunca** `git commit/push/pull/checkout` e **nunca sugere commit/push** (RULE #14); no mantenedor o `--apply` é recusado. Desfazer: `--undo`. → `reference/fluxo-update.md`

**`*migrate-social <pasta>`** — social antiga → estúdio + plataformas, um projeto por vez: dry-run (`scripts/migrate-social-split.sh`) → perguntar as redes → `--platforms … --apply` só com OK; nunca apaga (removidos → `.team-os/removed/`), nunca roda git no destino. → `reference/fluxo-migrate-social.md`

**`*migrate-sala <pasta>`** — Sala antiga → CT: dry-run (`scripts/migrate-sala-to-ct.sh`) → resumo e **um OK** → `--apply` (pasta antiga vai para a Lixeira, nunca apaga); avisar para fechar sessões abertas. → `reference/fluxo-migrate-sala.md`

**`*feedback`** — `scripts/feedback-scan.sh` (só leitura; nunca `_archive/`) → tabela por alvo → proposta da menor mudança, alvo por alvo, **aplicar só com OK**; nunca mexer no bloco NTP; falha repetida em 2 projetos (`REPEAT=`) → considerar barreira estrutural (hook/gate/`*audit`); nada é alterado nos destinos. → `reference/fluxo-feedback.md`

**`*organize`** — `org-map.py "<raiz>" --tree` → árvore atual → fora do padrão → proposta → ações com quem executa e risco. **Só propõe**: nada é movido, renomeado ou instalado sem OK explícito, ação por ação; uma decisão por vez. → `reference/fluxo-organize.md`

**`*painel`** — `python3 .claude/skills/team-os-creator/scripts/painel/serve.py --bg` (mapa do pack em 127.0.0.1:8788; `--status`/`--stop`), abrir no navegador do próprio Claude, 1 linha do que está no ar. Read-only. → `reference/fluxo-painel.md`

**`*pressure-test <agente>`** — RED → GREEN → REFACTOR (`reference/pressure-testing.md`); **obrigatório** para agente novo e para regra de garantia alterada: 2–3 cenários de `templates/pressure-scenarios/`, um subagent por cenário (não sabe que é teste), **o lead avalia o transcript** (quase-violação conta), racionalizações viram linhas `| Desculpa | Realidade |`, aprovação = **3 cenários seguidos limpos**. → `reference/fluxo-pressure-test.md`

---

## Definition of Done (RULE #12) — ciclo obrigatório de toda alteração

Só está pronto quando TODO o ciclo rodou, de uma vez, sem ser lembrado:
1. **Refinar** — entrega completa (frontmatter + body + hooks + skills relacionadas).
2. **Agente NOVO ou regra de garantia alterada → `*pressure-test` aprovado** (3 cenários limpos).
3. **Sincronizar docs** — contagens e catálogos no `README.md` e `CLAUDE.md`; skill nova entra no catálogo da squad e na tabela do agente que a usa; **regenerar `docs/agentes.html`** (`python3 .claude/skills/team-os-creator/scripts/generate-agents-page.py`; `--check` só verifica).
4. **`*audit`** — `scripts/validate-agent.sh` **e** `scripts/validate-agent.sh --skills` 100%; hook alterado → `scripts/test-hooks.sh`.
5. **Commit no CT — só se for o mantenedor** (`test -f .team-os-maintainer`), conventional commit + `CHANGELOG.md`; **o commit é SÓ no CT**. Sem o arquivo: **não proponha commit, push nem CHANGELOG** — pule para o 6.
6. **`*propagate --match-target-squads`** para todos os projetos com a squad afetada (varrer os projetos por agentes da squad, não confiar só no dashboard).
7. **NÃO commitar os destinos** — o commit de cada destino é do usuário, na sessão dele.
8. **Relatório final** — o que mudou, onde foi commitado, destinos com working tree atualizado, pendências.

## Estrutura de suporte e situações específicas

Árvore de `scripts/`, `presets/`, `reference/`, `templates/` → `reference/estrutura-de-suporte.md`. Situações (nome existente → atualizar/pular/renomear/cancelar; destino sem `.claude/` → criar estrutura mínima; destino = CT → **bloquear com erro claro**; `team-os` no destino → fazer, recusar só `team-os-creator`/`sala-de-controle`; Sala antiga → avisar e sugerir `*migrate-sala`; pedido de instalar a Sala → recusar `ERROR=sala_mora_no_ct`; `LEGACY_SKILL` → avisar, Lixeira só com OK) → `reference/fluxo-migrate-bootstrap-custom.md`.
