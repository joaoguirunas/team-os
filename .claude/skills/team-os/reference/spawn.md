# Protocolos de spawn, fix loop e mensagens (detalhe)

> Movido do SKILL.md (M18). Exemplos de spawn prompt: spawn-prompts.md.

> ⛔ **PROIBIDO: `isolation: worktree`** — NUNCA spawnar agentes com `isolation: worktree`. Isso cria branches isoladas automáticas, impede que as mudanças apareçam no working directory principal (onde o servidor dev roda), gera branches zumbis no git e quebra o fluxo de trabalho local. Todo agente escreve **diretamente na branch ativa** (main). Se dois agentes podem conflitar no mesmo arquivo, resolva com **ownership disjunto** — não com isolation.
>
> **Garantia dura (além da regra):** o hook `block-worktree.sh` (registrado no `.claude/settings.json` do projeto) bloqueia automaticamente spawn com `isolation: worktree`, a ferramenta EnterWorktree e `git worktree add`; e `"worktree": { "bgIsolation": "none" }` desliga o worktree automático de background tasks. A Fase 2-C verifica os dois.

### Como escrever um spawn prompt excelente

Um spawn prompt ruim desperdiça todo o context window do agente em exploração. Um bom prompt entrega contexto cirúrgico:

**Estrutura ideal:** papel e escopo → paths exatos de ownership (APENAS estes) → contexto técnico (stack, padrões, constraints) → entregável ("done" = o quê, em qual path) → a quem reportar (`SendMessage`) → skills disponíveis (`/nome-skill`).

Exemplo ruim vs. excelente (scope exclusivo, stack, skills, entregável com path, a quem reportar) → `reference/spawn-prompts.md`.

### Plan mode — quando usar

Obrigatório para trabalho de ALTO RISCO:
- Mudanças em schema de banco de dados
- Módulo de autenticação/autorização
- CI/CD e pipelines de deploy
- Refatorações grandes (>500 linhas afetadas)
- Qualquer breaking change em API pública

Instrução de spawn em plan mode (critérios de aprovação/rejeição explícitos) → `reference/spawn-prompts.md`.

### Modelos por tipo de tarefa

**Política Econômica (padrão do pack):** a sessão principal é para **planejar**. Planejamento (architect, planner, strategist) → `model: inherit`: segue o modelo da sessão (Fable/Opus só quando a sessão estiver nele). Execução e QA (implementers, data, devops, ux, analysts, publishers, QA…) → `model: sonnet` fixo, um modelo abaixo, para reduzir consumo. Tarefa bem simples → `haiku` no spawn. Tabela → `reference/spawn-prompts.md`.

**Importante — quem vence:** quando você spawna um teammate a partir de uma definição em `.claude/agents/`, o campo `model` do arquivo **prevalece** sobre o "Default teammate model" do `/config`. Para baixar um agente para Haiku numa tarefa simples, especifique no spawn: `"Spawn {nome} usando modelo haiku para pesquisar..."` (o parâmetro por invocação vence o arquivo). Nunca peça Opus/Fable para um agente de execução. Subagent sem arquivo (ex.: o archivist do `*compact`, `general-purpose`) → declare `sonnet` ou `haiku`.

### Fix loop com cap — QA ↔ implementer (máx 3 rodadas)

O ciclo de correção QA → implementer → QA tem **cap de 3 rodadas pelo mesmo par**. Se a 4ª rodada for necessária, o par está em loop — o lead intervém com uma de duas saídas:
1. **Escalar para agente fresco em modelo superior** — spawn novo implementer com model explícito acima do atual (ou ajuste via `/model` antes do spawn); o contexto do loop fica no ledger/story, não na cabeça do par viciado.
2. **Adjudicar finding a finding** — o lead decide cada finding aberto (acata ou rejeita) com `Ruling:` registrado no ledger (ver Lead OS).

Regras duras do ciclo:
- **Descarte silencioso é proibido** — todo finding do QA termina corrigido OU adjudicado com ruling registrado. Nunca "some".
- **Proibido ao lead instruir o QA a "não apontar X"** — isso é pré-julgamento que corrompe o veredicto. Se X não deve ser corrigido, o caminho é adjudicar o finding depois que ele existe, com ruling.

### Mensagens enxutas (SendMessage)

SendMessage é canal de **coordenação, não de conteúdo**: **≤15 linhas por mensagem** (o hook `guard-message-size.sh` bloqueia >20 linhas ou >1.500 caracteres; 1ª linha `[handoff]` = resultado final ao lead, até 60 linhas). Diff, relatório, log ou análise longa vão em **arquivo** (smart-memory ou story) — a mensagem leva só o path.

Contrato de report do teammate ao concluir (exija no spawn prompt):
```
STATUS: DONE | DONE_WITH_CONCERNS | NEEDS_CONTEXT | BLOCKED
Commits: <hashes | "nenhum">
Evidência: <1 linha — o que prova que está pronto>
Detalhe: <path do relatório/artefato completo>
```

## Otimização de tokens

Custo é linear no nº de agentes ativos. As 8 alavancas — spawn prompt cirúrgico, plan mode antes de implementar, ownership exclusivo, self-claim (5-6 tasks/agente), Haiku para pesquisa, "leader's model" para `inherit`, paralelo só com independência real, smart-memory enxuta (L0/L1/L2 + `*compact`, com hooks e compactação automática) → ler `reference/otimizacao-de-tokens.md` quando precisar. **Placar:** `weigh-memory.sh --report` compara com a baseline da Fase 0 (linhas, bootstrap, notas arquivadas).

**O maior custo é contexto grande × turnos** (releitura do histórico): uma peça por agente — concluiu, `[handoff]` e o lead abre outro; o lead compacta quando o hook `context-watch.sh` avisar (200k/400k); passe path, nunca o conteúdo. Dados e regras completas na seção "Contexto grande é o maior custo" do mesmo reference.

**Texto enxuto (lead e agentes):** nunca omitir "não/nunca/só" nem arredondar número exato; nada de texto entre chamadas de ferramenta de rotina; antes de enviar, cortar a frase de abertura que só anuncia e a final que só recapitula → "Escrever curto sem perder sentido" no mesmo reference.

**Teto inicial por squad grande (recomendação, sem alterar presets):** em squad com 10+ agentes, comece com o núcleo e abra o resto só quando a tarefa pedir (custo é linear no nº de agentes ativos; confirmar com o uso real medido por agente, `*custo`). Núcleo = architect/strategist + 1–2 executores da frente pedida + qa:
- **seo** (15): architect + technical + content + qa; demais (backlinks, cluster, drift, ecommerce, geo, google, local, performance, schema, sitemap, sxo) sob demanda.
- **sites** (10): architect + ux + 1 dev + qa; mais devs, data, analyst e devops quando a frente existir.
- **traffic** (10): strategist + analyst + o canal pedido (google, meta ou tiktok) + qa.
- **dev** (12) · **book** (11) · **robotics** (10): architect + 1 implementer + qa; o resto por frente.
