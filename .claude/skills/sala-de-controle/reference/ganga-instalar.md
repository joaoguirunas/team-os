# Ganga — voz de "terminou" e ícone sempre ativo (roteiro para o Claude)

Vale para qualquer pessoa que clonou o pack. Tudo aqui é opcional e só funciona com a Ganga ligada (`*ganga on`); o padrão continua desligada. O painel funciona sem nada disto. **Nunca instale nada sem o OK do usuário, nunca ative autostart sem o OK dele e nunca abra sessão nova sem perguntar.**

Scripts em `.claude/skills/sala-de-controle/scripts/painel/` (abaixo, `PAINEL=`).

## 1. "Terminou" falado, sem tela aberta (não instala nada)

Com a Ganga ligada, o próprio servidor do painel (`serve.py --bg`, segundo plano) fala quando uma sessão termina uma tarefa, mesmo sem aba aberta e mesmo no modo Silencioso.

- macOS: `afplay` (voz da Ganga, se houver chave do Gemini) ou `say`. Já vêm no sistema.
- Linux: `spd-say`, `espeak-ng` ou `espeak` (texto) e `paplay`/`aplay` (voz da Ganga). Escolhidos com `shutil.which`. Para ter voz: `sudo apt install espeak-ng` (comando do usuário; peça o OK). Sem nenhuma, o aviso só aparece no chat e no ícone.
- Ajustes no ⚙ da Ganga (ou `POST /api/ganga`): `voz_fim` (liga/desliga, padrão ligado), `done_min_busy` (só avisa se a sessão ficou ocupada pelo menos N s, padrão 30), `falas_por_hora` (padrão 12, 0 = sem limite), `silencio_de`/`silencio_ate` ("22:00"/"08:00") e **Silenciar 1 h**.
- Várias sessões que terminam juntas viram uma fala só ("... e mais 2 terminaram"). Uma fala por vez.
- Modo Silencioso: só "terminou" e "quer saber de você" (regra simples, sem gastar Gemini nem agir sozinho). Quem quer a Ganga agindo sozinha usa o modo Copiloto.
- Ainda não há detecção do "Não perturbe" do macOS: use o horário de silêncio ou Silenciar 1 h.

Conferir: `curl -s http://127.0.0.1:8787/api/ganga/state` (painel no ar).

## 2. Estado no título e no favicon da aba (não instala nada)

O painel mostra o estado no título da aba (`⚡ ouvindo`, `… pensando`, `🔊 falando`, `(N)` avisos) e desenha o favicon na hora. Nada a fazer.

`GET /api/ganga/state` devolve `{estado: desligada|ouvindo|pensando|falando, avisos: N, ultimo, silenciada}`. `POST /api/ganga/state {"ack": true}` zera o contador (o painel faz sozinho quando está em foco).

## 3. Ícone na barra de menu (opcional; instala 1 pacote, em ambiente isolado)

Peça o OK do usuário antes. **Nunca `pip install` global.** Ambiente isolado fica em `~/.claude/sala-de-controle/ganga-venv`:

macOS:
```
python3 -m venv ~/.claude/sala-de-controle/ganga-venv
~/.claude/sala-de-controle/ganga-venv/bin/pip install rumps
```
Linux (melhor esforço; precisa de bandeja com AppIndicator, ex.: extensão no GNOME):
```
python3 -m venv ~/.claude/sala-de-controle/ganga-venv
~/.claude/sala-de-controle/ganga-venv/bin/pip install pystray pillow
```
Conferir: `~/.claude/sala-de-controle/ganga-venv/bin/python PAINEL/ganga-tray.py --check` → `TRAY=ok|...` (sai 2 e diz o que falta, sem quebrar nada).

Abrir: `~/.claude/sala-de-controle/ganga-venv/bin/python PAINEL/ganga-tray.py --start-server &`. Menu: ligar/desligar · Silenciar 1 h · Abrir o painel · Último aviso. Ícone: `◌` desligada, `⚡` ouvindo, `…` pensando, `🔊` falando, número = avisos. Com o navegador fechado ele muda de "ouvindo" para "falando" durante um aviso.

## 4. Abrir o ícone ao entrar no computador (só com OK explícito)

```
bash PAINEL/ganga-autostart.sh --install            # só mostra o que faria (nada é gravado)
bash PAINEL/ganga-autostart.sh --install --yes      # grava e ativa: só depois do OK do usuário
bash PAINEL/ganga-autostart.sh --status
bash PAINEL/ganga-autostart.sh --remove --yes       # desfaz
```
macOS: LaunchAgent `~/Library/LaunchAgents/com.teamos.ganga-tray.plist`. Linux: `~/.config/systemd/user/ganga-tray.service`. Usa o Python do ambiente isolado se existir. O autostart só abre o ícone e sobe o painel em segundo plano: não liga a Ganga, não abre navegador, não abre sessão.

## 5. Ouvido de fundo: ela escuta com o navegador fechado (opcional; instala pacotes e baixa 1 modelo)

**Privacidade, diga isto ao usuário antes de pedir o OK:** com este ouvido o **microfone fica aberto enquanto a Ganga estiver ligada** (o macOS mostra o ponto laranja do microfone). O reconhecimento é **local e offline** (Vosk): antes da palavra "Ganga" o que é ouvido é jogado fora na hora (só em memória, nada vai para disco, nada sai do computador). Só depois da palavra, e só a frase dita na janela de ~9 s, vai como **texto** ao Claude (o mesmo caminho do chat digitado). Desligou a Ganga (`*ganga off`, ⏻ ou o ícone da barra) = microfone fechado e processo encerrado. A palavra sozinha nunca manda nada; todo pedido a uma sessão vira "posso mandar?" e só sai com um "sim" falado (dois "sins" se for sensível). A Ganga nunca abre sessão nova sem perguntar.

**Nunca instale nada sem o OK do usuário.** Tudo no ambiente isolado da seção 3 (`VENV=~/.claude/sala-de-controle/ganga-venv`), nunca `pip` global. Escolha da biblioteca e fontes: `.team-os/revisao-memoria-tokens/spike-g3.md`.

Ver o que falta (só lê): `python3 PAINEL/ganga-check.py | grep ouvido` → linhas `DEP=ouvido-venv|ouvido-vosk|ouvido-microfone|ouvido-modelo`, cada uma com o comando de instalar.

macOS (completo):
```
python3 -m venv ~/.claude/sala-de-controle/ganga-venv
~/.claude/sala-de-controle/ganga-venv/bin/pip install vosk==0.3.44 sounddevice
```
`vosk==0.3.44` de propósito: a 0.3.45 não publicou pacote para Mac. O `sounddevice` já traz o PortAudio no Mac.

Linux (melhor esforço):
```
sudo apt install libportaudio2          # comando do usuário; peça o OK (outras distros: pacote do PortAudio)
python3 -m venv ~/.claude/sala-de-controle/ganga-venv
~/.claude/sala-de-controle/ganga-venv/bin/pip install vosk sounddevice
```

Modelo de voz pt-BR (31 MB, Apache-2.0), nos dois sistemas:
```
cd ~/.claude/sala-de-controle
curl -LO https://alphacephei.com/vosk/models/vosk-model-small-pt-0.3.zip
unzip vosk-model-small-pt-0.3.zip && rm vosk-model-small-pt-0.3.zip
```
Outra pasta: `GANGA_VOSK_MODEL=/caminho/do/modelo`. Modelo maior = mais acerto em nomes de projeto, mais memória.

Conferir (não abre o microfone): `~/.claude/sala-de-controle/ganga-venv/bin/python PAINEL/ganga-ouvido.py --check` → `OUVIDO=ok` ou `OUVIDO=falta|<o que falta>` (sai 2).

Ligar: não há o que ligar à parte. Com a Ganga ligada (`serve.py --bg --ganga`, ou o botão no painel) o servidor sobe o `ganga-ouvido.py` sozinho, usando o Python do ambiente isolado se existir. Reinicie o painel (`serve.py --stop`, depois `--bg`) se as dependências foram instaladas depois dele subir. Ver: `curl -s http://127.0.0.1:8787/api/ganga/state` → `ouvido`: `estado` (`ouvindo` · `janela` · `pensando` · `pausado` · `indisponivel` · `desligado`), `motivo` (o que falta quando indisponível) e `microfone` (`ouvido` ou `aba`).

Uso: com a Ganga ligada e nenhuma aba do painel aberta, diga "Ganga, o que terminou?". Ela responde falando. Pedido a uma sessão: ela lê destino e resumo e pergunta; responda "sim" (a janela do sim abre sozinha depois da fala dela, sem repetir "Ganga"). "Não", ou falar de outra coisa, cancela.

Regras e limites:
- **Um dono do microfone:** se uma aba do painel (com microfone liberado) está aberta e ligada, a aba tem prioridade: o ouvido solta o microfone (estado `indisponivel`, "a aba do painel está com o microfone"). Fechou a aba, o ouvido assume em até ~1,5 min.
- **Pausa enquanto ela fala** (eco) e mais ~0,7 s depois. Com fone de ouvido o eco some.
- **macOS pede permissão de microfone** na 1ª vez (Terminal/app que iniciou o painel). Sem permissão o microfone entrega só silêncio: após ~25 s o estado vira `indisponivel` ("libere a permissão de microfone"). Ajustes do Sistema > Privacidade e Segurança > Microfone.
- **Precisão:** o modelo pequeno erra nomes próprios; teste a palavra "Ganga" na sala antes de confiar. Se disparar à toa ou não pegar, a palavra e os ajustes de energia (`GANGA_OUVIDO_ENERGIA`, padrão 500) estão em `ganga-ouvido.py`. Palavra falsa nunca executa ação: sem pedido e sem "sim" não sai nada.
- Só falar com a Ganga: pedidos de abrir arquivo/vídeo/link e "lembrar" do chat digitado **não** rodam pelo ouvido (ela só responde falando).
- Sem as dependências o painel inteiro funciona igual; o ouvido só diz "indisponível" e o motivo.

## 6. Testes

`python3 PAINEL/test_ganga.py` (sem rede, sem som real, sem tela, sem microfone, sem modelo: a fala, o ícone e o ouvido usam backends falsos e áudio sintético).

## Pendências conhecidas

- Hook `Stop` global (`ganga-stop.sh`, avisar na hora em vez de esperar a varredura): não feito; o aviso sai em até 1 ciclo de coleta (~1 s do laço do painel).
- Ouvido (G3): a precisão da palavra "Ganga" no modelo pequeno do Vosk e o indicador de microfone do macOS só se confirmam ao vivo (nada foi instalado nem testado com microfone real na construção).
- Conversa Gemini Live fora do navegador (G4): não existe; o ouvido manda texto ao chat do Claude e fala a resposta.
