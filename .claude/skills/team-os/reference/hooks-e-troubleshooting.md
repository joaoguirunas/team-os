# Hooks de time e troubleshooting (resumo)

> Movido do SKILL.md (M18). Detalhes: hooks-de-time.md e troubleshooting.md.

`TaskCreated` (`task-quality.sh` — rejeita task vaga) e `TaskCompleted` (`check-story-progress.sh` — story só fecha com evidência; `check-social-progress.sh`, `check-proposal-progress.sh`, `check-finance-progress.sh` e `check-legal-progress.sh` — publicação, envio de proposta, execução financeira e saída jurídica só com PASS + confirmação do usuário) fazem parte do **settings padrão** (garantidos pelo `ensure-settings.sh`/`*install`), junto com os PreToolUse de economia `guard-smart-memory-read.sh` e `guard-message-size.sh`. `TeammateIdle` é receita **opcional** — CUIDADO: `exit 2` incondicional gera loop infinito (idle é o estado desejado). Detalhes e exemplos → ver `reference/hooks-de-time.md`.

---

## Troubleshooting — Limitações conhecidas

**Garantia dura anti-worktree (regra):** agentes criando branches extras = lead usou `isolation: worktree` (proibido — ownership disjunto resolve conflito); worktrees sem spawn manual = falta `"worktree": { "bgIsolation": "none" }` + hook `block-worktree.sh` no settings (Fase 2-C). Zumbis: `git worktree list` → `remove` + delete da branch (devops). Tabela → `reference/troubleshooting.md`.

Demais problemas conhecidos (resume não restaura teammates, task travada, idle-hide do panel, lead implementando/encerrando cedo, permission prompts, tmux órfão, agente em loop) → ver `reference/troubleshooting.md`.
