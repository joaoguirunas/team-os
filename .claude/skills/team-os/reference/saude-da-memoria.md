# Saúde da memória à vista (M11)

O `weigh-memory.sh` emite, além do peso, sinais de **higiene** (só leitura, sem varrer `_archive/`):

| Variável | Significado |
|---|---|
| `WEIGH_DIGEST_EMPTY` (+ `_LIST`) | DIGESTs sem nenhum fato real (só placeholder/comentário). Conta bullets `- …` fora de frontmatter/comentário; "sem fatos registrados ainda" e linhas só de `[[link]]` não contam. |
| `WEIGH_STALE_AREAS` (+ `_LIST`) | DIGEST 14+ dias mais velho que o último commit da área (`git log`; mtime só quando não há Git/histórico — mtime do Dropbox engana). |
| `WEIGH_INBOX_COUNT` / `WEIGH_INBOX_STALE` | Notas em `_inbox/` e as paradas há >7 dias (mtime). |
| `WEIGH_RETOMADA_AGE` | Dias desde o `Atualizado:` do `RETOMADA.md` (-1 = não existe). |
| `WEIGH_MEDIA_BYTES` | Bytes de arquivos não-`.md` na smart-memory (mídia pertence ao Dropbox, fora dela). |
| `WEIGH_HEALTH` | Linha única pronta para o `[!] memória` da Fase 1 (vazia = saudável). |
| `WEIGH_PROPOSE_COMPACT` | `1` se inbox >5 notas ou alguma >7 dias. |

Ajustes por env: `STALE_DAYS` (14), `INBOX_STALE_DAYS` (7), `INBOX_MAX_NOTES` (5).

## Regras do lead
- `WEIGH_HEALTH` não vazio → 1 linha `[!] memória : …` no painel da Fase 1.
- `WEIGH_PROPOSE_COMPACT=1` → a abertura **propõe** `/team-os *compact`, com 1 frase do porquê. **Nunca roda sozinho.**

## Archivist e DIGEST vazio
Ao popular um DIGEST que estava vazio, o archivist grava fatos inferidos com `status: draft` no frontmatter do DIGEST (fato pode estar errado). O lead confirma com o usuário (ou o agente da área) e só então troca para `status: active`.

## INDEX — "Decisões em vigor"
O `INDEX.md` tem a seção `## Decisões em vigor` (≤15 linhas, 1 bullet por decisão: `- [[decisions/<nota>]] — decisão em 1 frase`). O archivist a mantém no `*compact`: decisão superada sai, nova entra; passou de 15, as mais antigas ficam só no link de `decisions/`. O molde nasce no `discovery.sh`.
