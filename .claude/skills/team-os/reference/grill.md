# `*grill` — modo sabatina

> Extraído do SKILL.md — carregar sob demanda.

Só quando o objetivo é grande ou ambíguo (vários caminhos possíveis, decisões que mudam o time) **ou** o usuário pede (`/team-os *grill`, "me sabatina"). Fora disso vale a pergunta única acima.
1. **Monte a árvore de decisões**: cada decisão abre as que dependem dela.
2. **Pergunte em rodadas**: numa rodada vão **todas** as perguntas cujos pré-requisitos já estão resolvidos — numeradas (P1, P2…). Pergunta que depende de outra ainda aberta fica para a rodada seguinte.
3. **Cada pergunta traz a resposta recomendada**, escrita de forma que um "sim" a aceite: `P1 — Começamos só pelo backend? → Recomendo sim: o front depende da API.`
4. **Fato não se pergunta**: o que está no código ou na smart-memory o lead busca sozinho (`sm-find.sh`, ou um teammate para varrer o código). Ao usuário só vão **decisões**.
5. A cada rodada, recalcule o que ficou liberado e faça a próxima. **Termina** quando não há pergunta aberta **e** o usuário confirma o entendimento — só então Fase 4.
Linguagem simples, sem jargão; nada de "uma pergunta por vez". (Adaptado de mattpocock/skills → grilling, MIT.)
