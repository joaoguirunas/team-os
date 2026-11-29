# Spawn prompts — exemplos, plan mode e modelos por tarefa

> Extraído do SKILL.md — carregar sob demanda. As regras (estrutura ideal, quando plan mode é obrigatório, quem vence entre `model` do arquivo e `/config`) continuam no SKILL.md.

## Exemplos de spawn prompt

**Exemplo ruim:**
```
"Revise o código de autenticação e melhore o que precisar."
```

**Exemplo excelente:**
```
"Você é o dev-qa responsável por auditar o módulo de autenticação.
 Seu scope EXCLUSIVO: src/auth/, tests/auth/, docs/smart-memory/agents/dev/qa/
 Stack: Next.js 15, Supabase Auth, JWT em httpOnly cookies.
 Ative /dev-security-patterns e /dev-testing-strategy para referência.
 Entregável: relatório em docs/smart-memory/agents/dev/qa/auth-audit.md com findings,
 severity ratings (CRITICAL/HIGH/MEDIUM/LOW) e recomendações priorizadas.
 Ao concluir: SendMessage para 'archi' com o path do relatório."
```

## Plan mode — instrução de spawn

```
"Spawn {agente} em plan mode para {tarefa}.
 Só aprovar o plano se incluir: {critério 1}, {critério 2}.
 Rejeitar se: {critério de rejeição}."
```

## Modelos por tipo de tarefa

| Tarefa | Modelo sugerido | Razão |
|---|---|---|
| Planejamento: arquitetura, ADRs, stories, estratégia (architect/planner/strategist) | Modelo da sessão (`inherit`) | Onde a decisão custa caro — Fable/Opus só aqui, se a sessão estiver nele |
| Review / veredicto (reviewer/QA) | Sonnet (fixo no arquivo) | Revisar com checklist e evidência é execução |
| Implementação, dados, devops, UX, conteúdo | Sonnet (fixo no arquivo) | Um modelo abaixo da sessão: maior economia do pack |
| Tarefa simples: busca, compilar, formatar, contar | Haiku (no spawn: `"usando modelo haiku"`) | O mais barato; basta para trabalho mecânico |

