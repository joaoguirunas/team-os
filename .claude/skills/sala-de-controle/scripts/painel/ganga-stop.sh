#!/usr/bin/env bash
# Hook global (evento Stop) da Ganga: avisa o painel local que uma sessão acabou de parar, para ele
# reler na hora em vez de esperar a próxima varredura. Instalado só por `ganga-hook.sh on` (*ganga on).
# Nunca falha a sessão: servidor fora, curl ausente ou timeout -> sai 0 em silêncio.
cat >/dev/null 2>&1 || true
PORT="${GANGA_PORT:-8787}"
command -v curl >/dev/null 2>&1 || exit 0
curl -s -m 2 --connect-timeout 1 -X POST -H 'Content-Type: application/json' -d '{}' \
  "http://127.0.0.1:${PORT}/api/ganga/poke" >/dev/null 2>&1 || true
exit 0
