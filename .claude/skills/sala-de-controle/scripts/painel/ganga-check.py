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
]

missing = 0
for name, ok, essential, what, how in ITEMS:
    if not ok:
        missing += 1
    print(f"DEP={name}|{'ok' if ok else 'falta'}|{'essencial' if essential else 'opcional'}: {what}|{'' if ok else how}")
print(f"FALTANDO={missing}")
if missing:
    print("NOTA=pip3 --user instala em ~/Library/Python/<versão>/bin; a Ganga já procura lá, não precisa mexer no PATH.")
