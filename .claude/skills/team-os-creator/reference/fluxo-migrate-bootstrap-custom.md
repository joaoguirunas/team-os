# Fluxos *migrate, *bootstrap, agentes próprios e skills externas

> Movido do SKILL.md (M18). As regras absolutas ficam no SKILL; aqui está o passo a passo.

Script: `scripts/migrate-ntp.sh` — substitui, em cada `.claude/agents/*.md`, o bloco entre `## Native Teams Protocol` (ou o antigo `## Contrato com team-os`) e o próximo `---`/`## ` pelo bloco canônico de `reference/native-teams-protocol.md`; agente sem bloco recebe o bloco logo após o frontmatter. Idempotente.

1. `bash .claude/skills/team-os-creator/scripts/migrate-ntp.sh --dry-run` → mostra o diff por agente (use `--dir <pasta>` para outro projeto, `<nome>…` para só alguns)
2. Mostra o resumo (`NTP_MIGRATE: N alterado(s) · N já canônico(s) · N sem bloco`) e pede confirmação
3. `bash .claude/skills/team-os-creator/scripts/migrate-ntp.sh` → grava
4. `*audit` (o hash do bloco NTP tem que bater com o canônico)
5. Relatório final

---

## Fluxo `*bootstrap`

1. Verifica se `docs/smart-memory/` já existe — pergunta antes de sobrescrever
2. Cria a estrutura de smart-memory **conforme `team-os/scripts/discovery.sh`** (estrutura canônica): `INDEX.md` + `project/` + `decisions/` + `stories/` (com `backlog/active/in-review/done`) + `agents/<área>/`. Não crava outras pastas top-level — `architecture` e `modules` vivem como arquivos dentro de `project/`, e `qa`/`research` ficam sob `agents/`. A referência canônica é sempre a estrutura gerada pelo `discovery.sh`.
3. Injeta Smart-Memory Protocol no `CLAUDE.md` do projeto
4. Relatório

## Agentes próprios (`origin: custom`)

Quem não é o mantenedor cria agentes **próprios** com o `*create` normal (RULE #15): o `generate-agent.sh` acrescenta `origin: custom` ao frontmatter e registra o agente em `presets/custom/custom.yaml` (nome livre; squad = prefixo do nome). O resto é igual: archetype, template, Native Teams Protocol, `*audit`, `*pressure-test`. O `*update` nunca toca nesses arquivos — só reinjeta neles o bloco NTP canônico da versão nova. Com `.team-os-maintainer` (mantenedor), o agente nasce do pack e entra no preset da squad, como sempre. `TEAM_OS_AGENT_ORIGIN=pack|custom` força um dos dois.

### Passo opcional do `*create` / `*skills` — sugerir skills externas

Só quando o usuário pedir ou aceitar ("quer que eu procure skills prontas para este papel?"). Antes, confira as skills do próprio pack (`.claude/skills/`) — elas vêm primeiro.

1. `bash scripts/search-skills.sh <keyword> [min_installs]` — busca no catálogo skills.sh (precisa de rede) com os filtros de `reference/skills-catalog-quality.md`; devolve até 10 candidatas (`owner/repo@skill`, installs, autor confiável).
2. Mostre as candidatas ao usuário com o que cada uma faz e a licença; descarte as fracas pelos sinais do `skills-catalog-quality.md`.
3. **Só com confirmação explícita do usuário, skill por skill:** `bash scripts/install-suggested-skills.sh <owner/repo>@<skill>` (instala em `.claude/skills/` com `-a claude-code`; o lixo que o CLI criar vai para a Lixeira).
4. Skill instalada é material de terceiro: leia inteira antes de usar, padronize frontmatter (pt-BR, `version`/`updated`, `source:`), registre autor e licença em `THIRD_PARTY_NOTICES.md` e rode `*audit` (`validate-agent.sh --skills`).

Os dois scripts chamam o CLI com versão fixa (`skills@1.7.1`, variável `SKILLS_CLI_VERSION`); trocar de versão é decisão consciente, só para uma versão publicada há pelo menos 2 semanas. Nenhum fluxo automático os chama.

## Situações específicas
| Situação | Ação |
|---|---|
| Agente com nome existente | Oferecer: atualizar / pular / renomear / cancelar |
| Projeto destino sem `.claude/` | Criar estrutura mínima antes |
| `docs/smart-memory/` já existe no destino | Perguntar antes de sobrescrever no `*bootstrap` |
| `CLAUDE.md` já tem seção Smart-Memory | Não duplicar — verificar antes de injetar |
| Destino é o mesmo que a fonte (CT) | Bloquear com erro claro |
| `scan-ct-projects.sh` acha só CT | Oferecer digitar caminho manual |
| Agente já canônico no `*migrate` | `migrate-ntp.sh` conta como "já canônico" e não toca no arquivo |
| Usuário pede para instalar `team-os` no destino | Fazer — `team-os` é obrigatória nos projetos. Recusar só `team-os-creator` e `sala-de-controle` (exclusivas do CT). |
| Pasta de Sala de Controle antiga (nome, ou sem agentes com `sala-de-controle`/`maestri-os`) | Não instalar nem atualizar nada ali. Avisar que a Sala mora no CT e sugerir `*migrate-sala` (dry-run primeiro); nada muda sem OK. |
| Usuário pede para instalar a Sala de Controle (ou `maestri-os`) num projeto | Recusar (`ERROR=sala_mora_no_ct`): a Sala mora no CT — abrir uma sessão no CT e rodar `/sala-de-controle`. O `maestri-os` foi removido do pack. |
| Projeto comum ainda tem `sala-de-controle`/`maestri-os` (`LEGACY_SKILL`) | Avisar: a skill não é mais atualizada; pode ir para a Lixeira quando o usuário quiser (com OK). |
