#!/usr/bin/env bash
# .claude/hooks/guard-media-in-memory.sh
# PreToolUse hook (matcher "Write|Bash") — mídia fora da smart-memory.
# Bloqueia (exit 2) gravar/mover/copiar áudio, vídeo, imagem ou zip para docs/smart-memory/ e sugere
# docs/builds/ (ou a pasta de entrega). Mídia pesada deixa a memória lenta e infla o Git/Dropbox.
#   • Write: tool_input.file_path em docs/smart-memory/ com extensão de mídia
#   • Bash: comando que cita docs/smart-memory/ junto com arquivo de mídia, em mv/cp/ffmpeg/curl/wget/
#     redirecionamento/-o/--output/tee/unzip/zip/rsync/ditto/install
# Leituras (ls, cat, grep, git) passam. TEAM_OS_MEDIA_GUARD=0 desliga. Fail-open. bash 3.2-safe.

[ "${TEAM_OS_MEDIA_GUARD:-1}" = "0" ] && exit 0
command -v python3 >/dev/null 2>&1 || exit 0

INPUT=$(cat)
RESULT=$(printf '%s' "$INPUT" | python3 -c '
import sys, json, re
try:
    d = json.load(sys.stdin)
except Exception:
    print("OK"); sys.exit(0)
ti = d.get("tool_input") if isinstance(d.get("tool_input"), dict) else {}
EXT = r"(?:wav|mp3|m4a|aac|flac|ogg|opus|aiff|mp4|mov|mkv|avi|webm|m4v|png|jpe?g|gif|webp|heic|bmp|tiff?|psd|zip|tar|tgz|gz|7z|rar)"
MEDIA = re.compile(r"\.%s(?![A-Za-z0-9])" % EXT, re.I)
SM = "docs/smart-memory/"
tool = d.get("tool_name")
if tool == "Write" or (tool is None and "file_path" in ti):
    p = str(ti.get("file_path") or "")
    if SM in p and MEDIA.search(p.rsplit("/", 1)[-1]):
        print("BLOCK:" + p); sys.exit(0)
    print("OK"); sys.exit(0)
cmd = str(ti.get("command") or "")
if SM not in cmd:
    print("OK"); sys.exit(0)
WRITERS = re.compile(r"(?:^|[\s;&|(])(?:mv|cp|rsync|ditto|install|ffmpeg|curl|wget|tee|unzip|zip|tar|say|sox|convert|magick|screencapture|touch)\b|>\s*\S|(?:\s-o|--output)\b", re.I)
if not WRITERS.search(cmd):
    print("OK"); sys.exit(0)
# alguma palavra do comando é mídia E está dentro de docs/smart-memory/ (destino) — ou o destino é a pasta
# e a origem é mídia (mv x.wav docs/smart-memory/_inbox/)
words = re.findall(r"[^\s\"\x27]+", cmd)
has_media = any(MEDIA.search(w) for w in words)
if has_media:
    print("BLOCK:" + cmd[:120]); sys.exit(0)
print("OK")
' 2>/dev/null)

case "$RESULT" in
  BLOCK:*)
    {
      echo "Mídia (áudio, vídeo, imagem, zip) não vai para docs/smart-memory/: a memória é só texto e fica no Git."
      echo "Grave em docs/builds/ (ou na pasta de entrega do projeto) e referencie o caminho na nota."
      echo "TEAM_OS_MEDIA_GUARD=0 desliga este bloqueio."
    } >&2
    exit 2 ;;
  *) exit 0 ;;
esac
