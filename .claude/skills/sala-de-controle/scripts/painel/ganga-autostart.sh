#!/usr/bin/env bash
# Faz o ícone da Ganga (ganga-tray.py) abrir sozinho ao entrar no computador.
# macOS: LaunchAgent em ~/Library/LaunchAgents · Linux: unit de usuário do systemd em ~/.config/systemd/user.
#
#   ganga-autostart.sh --install           → só MOSTRA o que faria (nada é gravado)
#   ganga-autostart.sh --install --yes     → grava o arquivo e ativa (só rode com o OK do usuário)
#   ganga-autostart.sh --remove [--yes]    → desativa e apaga o arquivo
#   ganga-autostart.sh --status            → diz se está instalado
# Opções: --dir <pasta> (onde gravar; usado nos testes, e então NADA é ativado) · --python <python> (padrão: o do ambiente
# isolado ~/.claude/sala-de-controle/ganga-venv, se existir) · --no-activate (grava sem ativar).
# O autostart só abre o ícone e sobe o painel em segundo plano; não liga a Ganga, não abre navegador, não abre sessão.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TRAY="$HERE/ganga-tray.py"
LABEL="com.teamos.ganga-tray"
MODE="" ; YES=0 ; DIR="" ; PY="" ; ACTIVATE=1
while [ $# -gt 0 ]; do
  case "$1" in
    --install|--remove|--status) MODE="$1" ;;
    --yes) YES=1 ;;
    --dir) DIR="$2"; ACTIVATE=0; shift ;;
    --python) PY="$2"; shift ;;
    --no-activate) ACTIVATE=0 ;;
    *) echo "ERRO=opcao_desconhecida|$1" >&2; exit 64 ;;
  esac
  shift
done
[ -n "$MODE" ] || { echo "ERRO=faltou --install, --remove ou --status" >&2; exit 64; }

VENV_PY="${SALA_STATE_DIR:-$HOME/.claude/sala-de-controle}/ganga-venv/bin/python"
if [ -z "$PY" ]; then if [ -x "$VENV_PY" ]; then PY="$VENV_PY"; else PY="$(command -v python3 || true)"; fi; fi
[ -n "$PY" ] || { echo "ERRO=sem_python" >&2; exit 65; }

OS="$(uname -s)"
if [ "$OS" = "Darwin" ]; then
  TARGET="${DIR:-$HOME/Library/LaunchAgents}/$LABEL.plist"
else
  TARGET="${DIR:-$HOME/.config/systemd/user}/ganga-tray.service"
fi

xml() { printf '%s' "$1" | sed -e 's/&/\&amp;/g' -e 's/</\&lt;/g' -e 's/>/\&gt;/g'; }

render() {
  if [ "$OS" = "Darwin" ]; then
    cat <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>$LABEL</string>
  <key>ProgramArguments</key>
  <array>
    <string>$(xml "$PY")</string>
    <string>$(xml "$TRAY")</string>
    <string>--start-server</string>
  </array>
  <key>RunAtLoad</key><true/>
  <key>KeepAlive</key><false/>
  <key>StandardOutPath</key><string>$(xml "$HOME")/.claude/sala-de-controle-tray.log</string>
  <key>StandardErrorPath</key><string>$(xml "$HOME")/.claude/sala-de-controle-tray.log</string>
</dict>
</plist>
PLIST
  else
    cat <<UNIT
[Unit]
Description=Icone da Ganga (Sala de Controle)
After=graphical-session.target

[Service]
ExecStart="$PY" "$TRAY" --start-server
Restart=on-failure

[Install]
WantedBy=default.target
UNIT
  fi
}

case "$MODE" in
  --status)
    if [ -f "$TARGET" ]; then echo "AUTOSTART=instalado|$TARGET"; else echo "AUTOSTART=nao_instalado|$TARGET"; fi ;;
  --install)
    if [ "$YES" -ne 1 ]; then
      echo "SIMULACAO=1|nada foi gravado. Com o OK do usuário, rode de novo com --yes."
      echo "ARQUIVO=$TARGET"; echo "---"; render; exit 3
    fi
    mkdir -p "$(dirname "$TARGET")"
    render > "$TARGET"
    echo "ARQUIVO=$TARGET"
    if [ "$ACTIVATE" -eq 1 ]; then
      if [ "$OS" = "Darwin" ]; then
        launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null || true
        launchctl bootstrap "gui/$(id -u)" "$TARGET" && echo "ATIVADO=1"
      else
        systemctl --user daemon-reload && systemctl --user enable --now ganga-tray.service && echo "ATIVADO=1"
      fi
    else
      echo "ATIVADO=0|gravado sem ativar"
    fi ;;
  --remove)
    if [ "$YES" -ne 1 ]; then echo "SIMULACAO=1|nada foi removido. Com o OK do usuário, rode de novo com --yes."; echo "ARQUIVO=$TARGET"; exit 3; fi
    if [ "$ACTIVATE" -eq 1 ]; then
      if [ "$OS" = "Darwin" ]; then launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null || true
      else systemctl --user disable --now ganga-tray.service 2>/dev/null || true; fi
    fi
    rm -f "$TARGET"; echo "REMOVIDO=1|$TARGET" ;;
esac
