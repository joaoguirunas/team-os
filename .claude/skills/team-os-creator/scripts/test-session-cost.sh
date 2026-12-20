#!/usr/bin/env bash
# test-session-cost.sh — teste hermético do session-cost.py (HOME falso, .jsonl sintéticos).
# Uso: bash test-session-cost.sh (exit 0 = tudo passou). Saída N/N.
set -u
SRC="$(cd "$(dirname "$0")" && pwd)"
CT="$(cd "$SRC/../../../.." && pwd)"
SC="$CT/.claude/skills/team-os/scripts/session-cost.py"
T="$(mktemp -d "${TMPDIR:-/tmp}/team-os-test-cost.XXXXXX")" || exit 1
trap 'rm -rf "$T"' EXIT
T="$(cd "$T" && pwd)"
export HOME="$T/home"
PROJ="$T/meu proj.x"; mkdir -p "$PROJ"
SLUG="$(printf '%s' "$PROJ" | sed 's/[^A-Za-z0-9]/-/g')"
D="$HOME/.claude/projects/$SLUG"; mkdir -p "$D/s1/subagents"
now="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
a() { printf '{"timestamp":"%s","message":{"id":"%s","role":"assistant","model":"%s","usage":{"input_tokens":%s,"cache_creation_input_tokens":%s,"cache_read_input_tokens":%s,"output_tokens":%s}}}\n' "$now" "$1" "$2" "$3" "$4" "$5" "$6"; }
{ a m1 claude-sonnet-4 1000000 0 0 0
  a m1 claude-sonnet-4 1000000 0 0 0
  a m2 claude-opus-4 0 0 300000 1000000
  echo '{"subtype":"compact_boundary"}'
  echo 'lixo nao json'; } > "$D/s1.jsonl"
a s1 claude-opus-4 0 0 0 0 > "$D/s1/subagents/agent-a.jsonl"
a s2 claude-haiku-4 0 0 0 0 > "$D/s1/subagents/agent-b.jsonl"
P=0; F=0
ck() { if [ "$2" = "$3" ]; then P=$((P+1)); else F=$((F+1)); echo "FALHOU: $1 (esperado '$3', veio '$2')"; fi; }
O="$(python3 -I "$SC" --project "$PROJ" --days 7)"
g() { printf '%s\n' "$O" | sed -n "s/^$1=//p"; }
ck status "$(g COST_STATUS)" OK
ck "id duplicado conta 1 vez" "$(g COST_TURNS)" 4
ck input "$(g COST_TOKENS_INPUT)" 1000000
ck "cache lido" "$(g COST_TOKENS_CACHE_READ)" 300000
ck saida "$(g COST_TOKENS_OUTPUT)" 1000000
ck "contexto atual" "$(g COST_CONTEXT_NOW)" 300000
ck compactacoes "$(g COST_COMPACTIONS)" 1
ck spawns "$(g COST_SPAWNS)" 2
ck "spawns opus" "$(g COST_SPAWNS_OPUS)" 1
# sonnet 1M in = 3.00; opus 300k cr*0.5 = 0.15 + 1M out*25 = 25 -> 28.15
ck usd "$(g COST_USD_ESTIMATE)" 28.15
ck json "$(python3 -I "$SC" --project "$PROJ" --json | python3 -I -c 'import sys,json;print(json.load(sys.stdin)["usd"])')" 28.15
ck "--session inexistente" "$(python3 -I "$SC" --project "$PROJ" --session zz | sed -n 's/^COST_STATUS=//p')" EMPTY
# corrompido: só lixo -> falha suave
D2="$HOME/.claude/projects/$(printf '%s' "$T/ruim" | sed 's/[^A-Za-z0-9]/-/g')"; mkdir -p "$D2"
printf '\000\377{{{ nao e json\n[1,2]\n"x"\n' > "$D2/c.jsonl"
python3 -I "$SC" --project "$T/ruim" >"$T/o2"; rc=$?
ck "corrompido rc" "$rc" 0
ck "corrompido status" "$(sed -n 's/^COST_STATUS=//p' "$T/o2")" EMPTY
python3 -I "$SC" --project "$T/inexistente" >"$T/o3"; rc=$?
ck "sem pasta rc" "$rc" 0
ck "sem pasta status" "$(sed -n 's/^COST_STATUS=//p' "$T/o3")" UNAVAILABLE
# modelo desconhecido: avisa em vez de US$ 0 calado
D3="$HOME/.claude/projects/$(printf '%s' "$T/novo" | sed 's/[^A-Za-z0-9]/-/g')"; mkdir -p "$D3"
a u1 claude-zzz-9 1000 0 0 1000 > "$D3/u.jsonl"
O4="$(python3 -I "$SC" --project "$T/novo")"
ck "modelo desconhecido avisa" "$(printf '%s\n' "$O4" | sed -n 's/^MODEL_UNKNOWN=\([^|]*\)|.*/\1/p')" claude-zzz-9
ck "modelo desconhecido: usd 0 nao calado" "$(printf '%s\n' "$O4" | grep -c '^AVISO: modelo sem preco')" 1
N=$((P+F)); echo "$P/$N"; [ "$F" = 0 ]
