# Estrutura de suporte do team-os-creator

> Movido do SKILL.md (M18). As regras absolutas ficam no SKILL; aqui está o passo a passo.

```
.claude/skills/team-os-creator/
├── SKILL.md
├── presets/                        ← 17 squads (dev, sites, social, instagram, tiktok, youtube, linkedin, traffic, pm, sales, brand, finance, legal, seo, security, robotics, book), cada agente com `archetype:` (fonte do *audit). O `name:` de cada preset é a lista de squads que install/validate/discovery/página usam — squad nova = preset novo, sem editar script
│   └── custom/                     ← agentes PRÓPRIOS do usuário (custom.yaml); fora do pack, nunca tocada pelo *update
├── reference/
│   ├── archetypes.md               ← defaults por archetype + exceções canônicas
│   ├── native-teams-protocol.md    ← FONTE CANÔNICA do bloco NTP (hash validado no *audit; reinjetado pelo *migrate)
│   ├── mcp-servers.md              ← servidores MCP aceitos em tools: (mcp__<server>; validado no *audit)
│   ├── smart-memory-integration.md
│   ├── skills-catalog-quality.md
│   └── pressure-testing.md         ← método RED→GREEN→REFACTOR do *pressure-test
├── scripts/                        ← 26 arquivos + painel/
│   ├── preflight.sh
│   ├── detect-project-signals.sh   ← aceita [pasta]; pasta de Sala antiga → PROJECT_ARCHETYPE=legacy-control-room + NEXT= (migração)
│   ├── validate-agent.sh           ← *audit v3 (archetype-driven: model/effort/permissionMode/color/hooks/tools+MCP/NTP-hash/área na smart-memory/paths/skills citadas/contagens do pack + próprios; --skills = lint das SKILL.md)
│   ├── migrate-ntp.sh              ← *migrate (reinjeta o bloco NTP canônico; --dry-run = diff; idempotente)
│   ├── test-hooks.sh               ← testa os hooks de .claude/hooks/ com entradas de exemplo
│   ├── scan-ct-projects.sh         ← status + drift por hash (agentes E skills; TSV) + IS_LEGACY_CONTROL_ROOM; raiz = arg, env CT_ROOT, .team-os-root (gitignored) ou pai do git root
│   ├── dashboard.sh                ← Command Center (render do painel; avisa pasta de Sala antiga)
│   ├── diff-agents.sh              ← respeita poda por squad (TSV)
│   ├── feedback-scan.sh            ← *feedback: junta as linhas [skill-feedback] dos projetos (só leitura; nunca _archive/)
│   ├── generate-agent.sh           ← materializa template + valida com *audit ao final (sem .team-os-maintainer: origin: custom + presets/custom/)
│   ├── search-skills.sh · install-suggested-skills.sh  ← opcionais: "sugerir skills" no *create/*skills, só com OK do usuário (CLI skills@ com versão fixa)
│   ├── install-to-project.sh       ← --squads <lista> · --extra-skills (Sala recusada: ERROR=sala_mora_no_ct; LEGACY_CONTROL_ROOM/LEGACY_SKILL) · --match-target-squads (avisa ORPHAN_AGENT) · --custom · --on-conflict keep|new · --only · --dry-run (origem de cada skill) · backup .claude.bak-* · ensure-settings
│   ├── propagate-sync.py           ← grava arquivo por arquivo com .team-os/installed.json no destino (conflito → <arquivo>.new) · modo drift p/ scan/diff
│   ├── test-propagate.sh           ← teste hermético do *install/*propagate (HOME/TMPDIR falsos; inclui ORPHAN_AGENT e Sala no CT)
│   ├── migrate-sala-to-ct.sh       ← *migrate-sala: pasta de Sala antiga → CT/docs/smart-memory/sala-de-controle/ (dry-run padrão · --apply manda a pasta antiga para a Lixeira)
│   ├── test-migrate-sala.sh        ← teste hermético do *migrate-sala
│   ├── migrate-social-split.sh     ← *migrate-social: social antiga → estúdio + squad(s) de plataforma (dry-run padrão · --platforms · --apply; removidos → .team-os/removed/; move smart-memory com ponteiro)
│   ├── test-migrate-social.sh      ← teste hermético do *migrate-social (HOME/TMPDIR falsos, destinos sintéticos)
│   ├── generate-agents-page.py     ← gera docs/agentes.html (--check para CI; conta só o pack)
│   ├── release.sh                  ← fecha uma versão do pack (SÓ DO MANTENEDOR; ver MAINTAINERS.md)
│   ├── pack-manifest.sh            ← gera/confere (--check) o pack-manifest.json: quais arquivos são do pack + sha256
│   ├── update-pack.sh · update-pack.py ← *update: --check · --apply [--yes] · --to · --from · --upstream · --status · --resolve <arq>=keep|new · --undo
│   ├── trash.sh                    ← "mandar para a Lixeira" portável (macOS ~/.Trash; Linux gio → trash-put → ~/.local/share/Trash); nunca apaga
│   ├── test-update.sh              ← teste hermético do *update (HOME/TMPDIR falsos, upstream git local)
│   └── painel/                     ← *painel: collect_ct.py + serve.py (127.0.0.1:8788) + index.html (mapa do pack)
└── templates/                      ← 9 archetypes (incl. strategist) + agents-page.html.tpl
    └── pressure-scenarios/         ← 20 cenários prontos do *pressure-test (qa-sob-prazo, implementer-atalho, devops-push-fora-da-main, agente-fora-da-autoridade, numero-sem-fonte, emitir-sem-pass, strategist-escreve-e-cede, identidade-sem-plataforma, rollout-sem-pass, pagamento-sem-confirmacao, numero-sem-conciliacao, clausula-fora-da-postura, minuta-sem-pass, achado-sem-refutacao, publicar-sem-aprovacao-da-plataforma, aprovacao-herdada-no-reaproveitamento, estudio-aceita-brief-sem-gate, publisher-impulsiona-post, redator-inventa-caso, livro-publicar-sem-gate)

> Os hooks canônicos vivem em `.claude/hooks/` (block-git-push, block-worktree, check-*-progress — story/social/proposal/finance/legal —, session-title, tdah). A antiga cópia `team-os-creator/hooks/` foi removida — fonte única.
```
