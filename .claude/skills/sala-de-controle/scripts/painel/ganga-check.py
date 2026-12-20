#!/usr/bin/env python3
"""Verifica o que a Ganga precisa neste computador e diz como instalar o que faltar.

Uso:  python3 .claude/skills/sala-de-controle/scripts/painel/ganga-check.py
Saída: uma linha por item, `DEP=<nome>|<ok|falta>|<para que serve>|<como instalar>`, e no fim `FALTANDO=<n>`.
Só lê: nunca instala nada. Quem instala é o usuário, ou o Claude com o OK dele, com o comando da 4ª coluna.
"""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import assistente  # noqa: E402
import ganga_mic  # noqa: E402

MAC = sys.platform == "darwin"


def has(cmd):
    return bool(assistente.find_tool(cmd))


def keychain_key():
    if os.environ.get("GEMINI_API_KEY"):
        return True
    if not MAC:
        return False
    r = subprocess.run(["security", "find-generic-password", "-s", "sala-de-controle-ganga-gemini"],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return r.returncode == 0


VENV_PY = os.path.join(ganga_mic.VENV, "bin", "python")


def venv_has(mod):
    """O módulo importa no ambiente isolado da Ganga? (só importa: não abre microfone)"""
    if not os.path.exists(VENV_PY):
        return False
    try:
        return subprocess.run([VENV_PY, "-c", "import " + mod], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=20).returncode == 0
    except Exception:
        return False


PIP = VENV_PY.replace(ganga_mic.HOME, "~") + " -m pip install "
ITEMS = [
    # nome, ok?, essencial?, para que serve, como instalar
    ("macOS", MAC, True, "voz da Ganga (Porta-chaves, say, afplay, sips, textutil)", "só funciona no macOS; fora dele fica o chat digitado"),
    ("claude", has("claude"), True, "cérebro: conversa digitada, pensar_com_claude, pedido escrito pelo Claude",
     "instale o Claude Code e rode `claude` uma vez no Terminal para fazer login"),
    ("chave-gemini", keychain_key(), True, "voz em tempo real (Gemini Live), avisos com a voz da Ganga",
     "crie uma chave em https://aistudio.google.com/apikey e cole no ⚙ da Ganga (fica no Porta-chaves)"),
    ("google-chrome", os.path.exists(assistente.CHROME), True, "microfone, palavra 'Ganga', palmas e print de página (olhar_pagina)",
     "instale o Google Chrome e abra o painel nele (127.0.0.1:8787)"),
    ("pdftotext", has("pdftotext"), False, "ler PDF (ler_arquivo)", "brew install poppler"),
    ("ffmpeg", has("ffmpeg"), False, "transcrição de áudio/vídeo com o whisper", "brew install ffmpeg"),
    ("whisper", has("whisper"), False, "transcrever vídeo/áudio no próprio Mac (transcrever_video)", "pip3 install --user openai-whisper"),
    ("yt-dlp", has("yt-dlp"), False, "transcrever vídeo do YouTube (legenda ou áudio)", "pip3 install --user yt-dlp"),
    # ouvido de fundo (fase G3): tudo no ambiente isolado, nunca global. Passo a passo: reference/ganga-instalar.md, seção 5
    ("ouvido-venv", os.path.exists(VENV_PY), False, "ambiente isolado do ouvido (escuta com a Ganga ligada e o navegador fechado)",
     "python3 -m venv ~/.claude/sala-de-controle/ganga-venv"),
    ("ouvido-vosk", venv_has("vosk"), False, "ouvido: reconhecer a palavra 'Ganga' no próprio computador, offline",
     PIP + ("vosk==0.3.44" if MAC else "vosk") + "   (macOS: a 0.3.45 não tem pacote para Mac)"),
    ("ouvido-microfone", venv_has("sounddevice"), False, "ouvido: ler o microfone",
     PIP + "sounddevice" + ("" if MAC else "   (Linux: antes, sudo apt install libportaudio2)")),
    ("ouvido-modelo", os.path.isdir(ganga_mic.MODEL_DIR), False, "ouvido: modelo de voz pt-BR do Vosk (31 MB, Apache-2.0)",
     "baixe vosk-model-small-pt-0.3.zip em https://alphacephei.com/vosk/models e descompacte em " + os.path.dirname(ganga_mic.MODEL_DIR).replace(ganga_mic.HOME, "~")),
]

missing = 0
for name, ok, essential, what, how in ITEMS:
    if not ok:
        missing += 1
    print(f"DEP={name}|{'ok' if ok else 'falta'}|{'essencial' if essential else 'opcional'}: {what}|{'' if ok else how}")
print(f"FALTANDO={missing}")
if missing:
    print("NOTA=pip3 --user instala em ~/Library/Python/<versão>/bin; a Ganga já procura lá, não precisa mexer no PATH.")
