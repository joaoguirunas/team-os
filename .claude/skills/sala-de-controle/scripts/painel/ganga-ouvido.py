#!/usr/bin/env python3
"""Ouvido da Ganga: escuta de fundo, local, com palavra de ativação (fase G3). Processo filho do `serve.py`.

  python3 ganga-ouvido.py --url http://127.0.0.1:8787   → o servidor sobe isto sozinho quando a Ganga liga
  python3 ganga-ouvido.py --check                       → `OUVIDO=ok` ou `OUVIDO=falta|<o que falta>` (sai 0 ou 2); não abre microfone

O que faz (e só isto):
  1. Com a Ganga LIGADA e o servidor dando o microfone a este processo, abre o microfone. Desligada = microfone fechado.
  2. Reconhece fala no próprio computador (Vosk, offline). O texto antes da palavra "Ganga" é jogado fora na hora:
     nada vai para disco, nada vai para a rede, nada é guardado.
  3. Depois da palavra abre uma janela de ~9 s; o que foi dito nela vai, como texto, ao caminho de conversa que já
     existe (`POST /api/ganga/ask`). Silêncio fecha a janela. Só a palavra, sozinha, nunca manda nada.
  4. Pedido a uma sessão só vira "posso mandar?" e só sai depois de um "sim" falado (dois, se for sensível).
  5. Pausa enquanto a Ganga fala (eco) e solta o microfone se a aba do painel o pedir (um dono por vez).

As dependências (vosk, sounddevice, modelo) ficam num ambiente isolado: `reference/ganga-instalar.md`, seção 5.
Sem elas este processo só diz "indisponível" e o motivo: o resto do painel funciona igual. Este arquivo nunca instala nada.
"""
import array
import json
import math
import os
import re
import signal
import sys
import threading
import time
import unicodedata
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ganga_mic  # noqa: E402

RATE = 16000
CHUNK = 1600                     # 100 ms de áudio 16 kHz, 16 bits, mono
WINDOW_S = 9.0                   # janela depois da palavra
QUIET_S = 1.0                    # silêncio depois de fala já reconhecida fecha a janela antes dos 9 s
ENERGY = int(os.environ.get("GANGA_OUVIDO_ENERGIA", "500"))   # rms (0–32767) que conta como voz
TAIL_S = 0.7                     # depois que ela cala, mais um pouco de surdez (eco da sala)
CONFIRM_WAIT_S = 6.0             # sem perceber a fala dela (sem voz neste Mac), a janela do "sim" abre depois disto
PENDING_S = 60.0                 # o "sim" vale por 1 min depois da pergunta (com ou sem janela aberta)
ALL_ZERO_S = 25.0                # microfone só com zeros por este tempo = permissão negada no sistema

# mesma regra do painel (ganga.js): "ganga" em qualquer lugar; variações só no começo da frase
WAKE_RE = re.compile(r"\b(ganga|gangá)\b[\s,.!?:;-]*(.*)$", re.I | re.S)
WAKE_START = re.compile(r"^\s*(ganja|gangue)\b[\s,.!?:;-]*(.*)$", re.I | re.S)


def wake_rest(text):
    """Se a frase chama a Ganga, devolve o que veio depois do nome ('' se só chamou). Senão None."""
    m = WAKE_RE.search(text or "") or WAKE_START.match(text or "")
    return m.group(2).strip() if m else None


def norm(text):
    t = unicodedata.normalize("NFKD", (text or "").lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", t)).strip()


NO_WORDS = {"nao", "nunca", "cancela", "cancelar", "cancele", "esquece", "esqueca", "para", "pare", "depois", "deixa", "jamais"}
YES_CORE = {"sim", "pode", "manda", "mande", "mandar", "envia", "enviar", "confirmo", "confirma", "confirmado", "isso", "claro", "ok", "positivo", "beleza"}
YES_FILL = {"mesmo", "tudo", "bem", "com", "certeza", "por", "favor", "ganga", "obrigado", "obrigada", "ai", "la", "pode"}


def yes_no(text):
    """'sim' · 'nao' · None. Curto e sem ambiguidade: frase longa nunca confirma nada."""
    toks = norm(wake_rest(text) if wake_rest(text) is not None else text).split()
    if not toks or len(toks) > 5:
        return None
    if any(t in NO_WORDS for t in toks):
        return "nao"
    if all(t in YES_CORE or t in YES_FILL for t in toks) and any(t in YES_CORE for t in toks):
        return "sim"
    return None


def rms(pcm):
    s = array.array("h")
    s.frombytes(pcm[: len(pcm) - (len(pcm) % 2)])
    if not s:
        return 0.0
    return math.sqrt(sum(x * x for x in s) / len(s))


def short(name):
    return (str(name or "").split("|")[-1]).replace("(casa da Sala)", "").strip()


def clip_speech(text, limit=520):
    """Corta no fim de uma frase para a fala não ficar pela metade."""
    t = re.sub(r"\s+", " ", text or "").strip()
    if len(t) <= limit:
        return t
    cut = t[:limit]
    i = max(cut.rfind(". "), cut.rfind("? "), cut.rfind("! "))
    return cut[: i + 1] if i > 80 else cut.rsplit(" ", 1)[0] + "…"


# ---------------------------------------------------------------- conversa: texto → resposta falada, ação só com "sim"
class Dialog:
    """Leva o texto da janela ao caminho de conversa que já existe e fala a resposta.
    Pedido a uma sessão NUNCA sai daqui sem um "sim": ele vira rascunho ("posso mandar?") e só `confirm` o envia."""

    ERRO = {"desligada": "Estou desligada.", "sem_claude": "Não achei o Claude neste computador.",
            "login": "O Claude pediu login. Abra o Terminal e rode claude uma vez.", "falhou": "Não consegui pensar agora. Tenta de novo?"}

    def __init__(self, api, clock=time.time):
        self.api, self.clock = api, clock
        self.pending = None            # {"id", "nivel", "expires"}

    def has_pending(self, now=None):
        now = now or self.clock()
        if self.pending and now > self.pending["expires"]:
            self.pending = None
        return self.pending is not None

    def handle(self, text, now=None):
        """Devolve True se ficou esperando um "sim" (o ouvido abre a janela do sim depois da fala)."""
        now = now or self.clock()
        text = re.sub(r"\s+", " ", text or "").strip()[:400]
        if not text:
            return False
        if self.has_pending(now):
            yn = yes_no(text)
            if yn == "sim":
                return self._confirm(now)
            if yn == "nao":
                self.pending = None
                self.api.say("Combinado, não mandei.")
                return False
            self.pending = None                  # falou de outra coisa: o pedido antigo morre, nada é enviado
        r = self.api.ask(text)
        if not isinstance(r, dict) or r.get("error") or not r.get("text"):
            err = (r or {}).get("error") if isinstance(r, dict) else "falhou"
            self.api.say(self.ERRO.get(err, self.ERRO["falhou"]))
            return False
        reply = r["text"]
        m = re.search(r"^\s*PEDIDO:\s*(.+?)\s*::\s*(.+?)\s*$", reply, re.M)
        spoken = re.sub(r"^\s*(PEDIDO|ABRIR|NOME|LEMBRAR|VIDEO|LINK):.*$", "", reply, flags=re.M).strip()
        if m:
            return self._draft(m.group(1), m.group(2), spoken, now)
        self.api.say(clip_speech(spoken))
        return False

    def _draft(self, project, order_text, spoken, now):
        d = self.api.order({"project": project, "text": order_text})      # sem "direto": nunca sai sozinho
        if not isinstance(d, dict) or d.get("error"):
            self.api.say(clip_speech(spoken) + " Mas " + (str((d or {}).get("error") or "não consegui preparar o pedido")) + ".")
            return False
        dest = short(d.get("project")) + (" · " + short(d.get("session")) if d.get("session") else "")
        resumo = d.get("resumo") or d.get("text") or order_text
        nivel = d.get("nivel") or "normal"
        self.pending = {"id": d["id"], "nivel": nivel, "expires": now + PENDING_S}
        lead = {"sensivel": "Isso é sensível e vai precisar de dois sins. ", "externo": "Isso sai para fora. "}.get(nivel, "")
        if d.get("ja_mandado"):
            lead += f"Já mandei um pedido para lá há {d['ja_mandado'].get('ha_min', 0)} minutos. "
        self.api.say(clip_speech(f"{lead}Posso mandar para {dest}: {resumo}? Diga sim."))
        return True

    def _confirm(self, now):
        pid = self.pending["id"]
        r = self.api.order({"confirm": pid})
        if not isinstance(r, dict) or r.get("error"):
            self.pending = None
            self.api.say("Não consegui mandar: " + str((r or {}).get("error") or "o painel não respondeu") + ".")
            return False
        if r.get("precisa_segunda"):
            self.pending["expires"] = now + PENDING_S
            self.api.say("Ação sensível. Confirma mesmo? Diga sim de novo.")
            return True
        self.pending = None
        self.api.say("Mandei. A Sala entrega na sessão." if r.get("enviado") else "Não mandei.")
        return False


# ---------------------------------------------------------------- máquina de estados do ouvido
class Ear:
    """Recebe blocos de áudio e decide: esperando a palavra → janela → pensando. Não sabe de microfone nem de rede:
    o reconhecedor (`engine`) e a resposta (`on_text`) entram de fora, para testar com áudio sintético."""

    def __init__(self, engine, on_text, clock=time.time, run=None, window_s=WINDOW_S, quiet_s=QUIET_S, energy=ENERGY):
        self.engine, self.on_text, self.clock = engine, on_text, clock
        self.run = run or (lambda fn: threading.Thread(target=fn, daemon=True).start())
        self.window_s, self.quiet_s, self.energy = window_s, quiet_s, energy
        self.state = "ouvindo"           # ouvindo | janela | confirmando | pensando
        self.parts, self.opened, self.last_voice = [], None, 0.0
        self.deaf_until, self._was_speaking = 0.0, False
        self.confirm_since, self.confirm_started, self.heard_speech = 0.0, None, False

    # -- API
    def feed(self, pcm, speaking=False, now=None):
        now = self.clock() if now is None else now
        if speaking:                      # ela fala: não escuta (eco). Janela da palavra fecha; a do "sim" espera a fala acabar
            if not self._was_speaking:
                self.engine.reset()
            self._was_speaking = True
            if self.state == "janela":
                self._close()
            if self.state == "confirmando":
                self.heard_speech, self.confirm_started = True, None
            return
        if self._was_speaking:
            self._was_speaking = False
            self.engine.reset()
            self.deaf_until = now + TAIL_S
        if now < self.deaf_until or self.state == "pensando":
            return
        if self.state == "confirmando" and self.confirm_started is None:
            if self.heard_speech or now - self.confirm_since >= CONFIRM_WAIT_S:
                self.confirm_started, self.last_voice, self.parts = now, now, []
            else:
                return
        if rms(pcm) >= self.energy:
            self.last_voice = now
        for kind, text in self.engine.feed(pcm):
            if self.state == "ouvindo":
                rest = wake_rest(text)
                if rest is None:
                    continue              # fala comum: descartada aqui, sem guardar
                self.state, self.opened, self.last_voice, self.parts = "janela", now, now, []
                if kind == "final" and rest:
                    self.parts.append(rest)
            elif kind == "final":
                rest = wake_rest(text)
                t = text if rest is None else rest
                if t:
                    self.parts.append(t)
        self._tick(now)

    def _tick(self, now):
        start = self.opened if self.state == "janela" else self.confirm_started if self.state == "confirmando" else None
        if start is None:
            return
        if self.parts and now - self.last_voice >= self.quiet_s:
            return self._deliver()
        if now - start >= self.window_s:      # tempo esgotado: o que ainda estava no reconhecedor entra; sem texto, fecha
            for kind, text in self.engine.flush():
                rest = wake_rest(text)
                t = text if rest is None else rest
                if t:
                    self.parts.append(t)
            return self._deliver() if self.parts else self._close()

    def _deliver(self):
        text = " ".join(self.parts).strip()
        self.state, self.parts, self.opened = "pensando", [], None
        self.engine.reset()

        def work():
            try:
                wait = bool(self.on_text(text))
            except Exception:
                wait = False
            self.engine.reset()
            if wait:
                self.state, self.confirm_since, self.confirm_started, self.heard_speech = "confirmando", self.clock(), None, False
            else:
                self.state = "ouvindo"
        self.run(work)

    def _close(self):
        self.state, self.parts, self.opened, self.confirm_started = "ouvindo", [], None, None
        self.engine.reset()

    def status(self, speaking=False):
        if speaking:
            return "pausado"
        return {"ouvindo": "ouvindo", "janela": "janela", "confirmando": "janela", "pensando": "pensando"}[self.state]


# ---------------------------------------------------------------- reconhecimento local (Vosk) e microfone (sounddevice)
class VoskEngine:
    def __init__(self, model_dir):
        import vosk
        vosk.SetLogLevel(-1)
        self.rec = vosk.KaldiRecognizer(vosk.Model(model_dir), RATE)

    def feed(self, pcm):
        if self.rec.AcceptWaveform(pcm):
            t = json.loads(self.rec.Result()).get("text", "")
            return [("final", t)] if t else []
        t = json.loads(self.rec.PartialResult()).get("partial", "")
        return [("partial", t)] if t else []

    def flush(self):
        t = json.loads(self.rec.FinalResult()).get("text", "")
        return [("final", t)] if t else []

    def reset(self):
        self.rec.Reset()


class SoundDeviceMic:
    def __init__(self):
        self.stream, self.q = None, None

    def open(self):
        import queue
        import sounddevice as sd
        self.q = queue.Queue(maxsize=200)

        def cb(indata, frames, t, status):
            try:
                self.q.put_nowait(bytes(indata))
            except queue.Full:
                pass
        self.stream = sd.RawInputStream(samplerate=RATE, channels=1, dtype="int16", blocksize=CHUNK, callback=cb)
        self.stream.start()

    def read(self):
        out = []
        while self.q is not None and not self.q.empty():
            out.append(self.q.get_nowait())
        return out

    def close(self):
        s, self.stream, self.q = self.stream, None, None
        if s is not None:
            try:
                s.stop()
                s.close()
            except Exception:
                pass


def check_deps():
    """Lista o que falta (vazia = pronto). Só importa; nunca abre microfone nem instala."""
    falta = []
    try:
        import vosk  # noqa: F401
    except Exception:
        falta.append("vosk")
    try:
        import sounddevice  # noqa: F401
    except Exception:
        falta.append("sounddevice (no Linux, precisa do PortAudio do sistema)")
    if not os.path.isdir(ganga_mic.MODEL_DIR):
        falta.append("modelo pt-BR em " + ganga_mic.MODEL_DIR)
    return falta


# ---------------------------------------------------------------- conversa com o servidor do painel (HTTP local)
class Api:
    def __init__(self, base):
        self.base = base.rstrip("/")

    def _http(self, method, path, body=None, timeout=5):
        try:
            data = json.dumps(body or {}).encode() if method == "POST" else None
            req = urllib.request.Request(self.base + path, data=data, method=method, headers={"Content-Type": "application/json"})
            return json.loads(urllib.request.urlopen(req, timeout=timeout).read() or b"{}")
        except Exception:
            return None

    def prefs(self):
        return self._http("GET", "/api/ganga")

    def state(self):
        return self._http("GET", "/api/ganga/state")

    def mic(self, acao):
        r = self._http("POST", "/api/ganga/mic", {"quem": "ouvido", "acao": acao})
        return bool(isinstance(r, dict) and r.get("ok"))

    def report(self, estado, motivo=""):
        self._http("POST", "/api/ganga/ouvido", {"estado": estado, "motivo": motivo})

    def ask(self, text):
        return self._http("POST", "/api/ganga/ask", {"text": text}, timeout=130)

    def order(self, body):
        return self._http("POST", "/api/ganga/order", body, timeout=100)

    def say(self, text):
        self._http("POST", "/api/ganga/say", {"text": text})


# ---------------------------------------------------------------- laço: liga o microfone só quando pode
class Runner:
    """Um passo por vez (`step`), para testar sem microfone e sem rede. Regras do microfone:
    desligada → fechado · outro dono → fechado · sem dependência → fechado e diz o motivo."""

    BEAT_S, STATE_S, RETRY_S = 1.5, 0.4, 10.0

    def __init__(self, api, mic_factory, engine_factory, deps=check_deps, clock=time.time, run=None):
        self.api, self.mic_factory, self.engine_factory, self.deps, self.clock, self.run = api, mic_factory, engine_factory, deps, clock, run
        self.mic = self.ear = None
        self.granted = False
        self.next_beat = self.next_state = self.retry_at = self.deps_at = 0.0
        self.falta = None
        self.speaking = False
        self.zero_since = None
        self.dead_since = None
        self.opening = None

    def _close(self):
        m, self.mic, self.ear, self.granted, self.zero_since = self.mic, None, None, False, None
        if m is not None:
            m.close()

    def step(self):
        """Devolve False se o servidor sumiu por tempo demais (o processo deve sair)."""
        now = self.clock()
        if now < self.next_beat:
            return self._pump(now)
        self.next_beat = now + self.BEAT_S
        prefs = self.api.prefs()
        if not isinstance(prefs, dict):               # sem servidor: não dá para saber se está ligada → microfone fechado
            self._close()
            self.dead_since = self.dead_since or now
            return now - self.dead_since < 20
        self.dead_since = None
        if not prefs.get("on"):
            self._close()
            self.api.mic("soltar")
            self.api.report("desligado")
            return True
        if self.falta is None or (self.falta and now >= self.deps_at):
            self.falta, self.deps_at = self.deps(), now + 30
        if self.falta:
            self._close()
            self.api.mic("soltar")
            self.api.report("indisponivel", "faltam: " + "; ".join(self.falta) + " (veja reference/ganga-instalar.md, seção 5)")
            return True
        if not self.api.mic("pedir"):                 # a aba (ou outro dono) tem o microfone: este processo não toca nele
            self._close()
            self.api.report("indisponivel", "a aba do painel está com o microfone; fecho a aba para eu escutar")
            return True
        self.granted = True
        if self.mic is None and now >= self.retry_at:
            try:
                if self.opening is None:
                    # abrir o microfone pode travar sem erro enquanto o macOS espera a permissão (a janela de pedido não
                    # aparece para processo de fundo): abre numa thread e, se demorar, avisa o motivo em vez de ficar mudo.
                    m, box = self.mic_factory(), {}

                    def _abre(m=m, box=box):
                        try:
                            m.open()
                            box["ok"] = True
                        except Exception as e:      # noqa: BLE001
                            box["erro"] = e
                    th = threading.Thread(target=_abre, daemon=True)
                    th.start()
                    self.opening = (m, th, box, now)
                m, th, box, t0 = self.opening
                th.join(1.0)
                if th.is_alive():
                    self.api.report("indisponivel", "esperando o macOS liberar o microfone para o Python (Ajustes do Sistema > Privacidade e Segurança > Microfone)" if now - t0 >= 5 else "abrindo o microfone")
                    return True
                self.opening = None
                if "erro" in box:
                    raise box["erro"]
                self.mic = m
                self.ear = Ear(self.engine_factory(), Dialog(self.api, self.clock).handle, self.clock, self.run)
                self.zero_since = None
            except Exception as e:
                self.opening = None
                self._close()
                self.retry_at = now + self.RETRY_S
                self.api.mic("soltar")
                self.api.report("indisponivel", "microfone: " + type(e).__name__ + " " + str(e)[:80])
                return True
        if self.ear is not None:
            self.api.report(self.ear.status(self.speaking), "")
        return self._pump(now)

    def _pump(self, now):
        if self.mic is None or self.ear is None:
            return True
        if now >= self.next_state:
            st = self.api.state()
            self.speaking = isinstance(st, dict) and st.get("estado") == "falando"
            self.next_state = now + self.STATE_S
        for pcm in self.mic.read():
            if any(pcm):
                self.zero_since = None
            elif self.zero_since is None:
                self.zero_since = now
            self.ear.feed(pcm, self.speaking, now)
        if self.zero_since is not None and now - self.zero_since >= ALL_ZERO_S:
            self.api.report("indisponivel", "o microfone só manda silêncio: libere a permissão de microfone para o Terminal/Python em Ajustes do Sistema")
        return True

    def shutdown(self):
        self._close()
        self.api.mic("soltar")
        self.api.report("desligado")


def main():
    a = sys.argv[1:]
    if "--check" in a:
        falta = check_deps()
        print("OUVIDO=" + ("ok" if not falta else "falta|" + "; ".join(falta)))
        sys.exit(0 if not falta else 2)
    url = a[a.index("--url") + 1] if "--url" in a else "http://127.0.0.1:8787"
    parent = int(a[a.index("--parent") + 1]) if "--parent" in a else 0

    def engine():
        return VoskEngine(ganga_mic.MODEL_DIR)
    runner = Runner(Api(url), SoundDeviceMic, engine)
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))      # o servidor manda SIGTERM: sai pelo finally e fecha o microfone
    try:
        while True:
            if parent:
                try:
                    os.kill(parent, 0)
                except OSError:
                    break                              # o servidor morreu: o ouvido não fica órfão com o microfone aberto
            if not runner.step():
                break
            time.sleep(0.05 if runner.mic is not None else 0.5)
    except KeyboardInterrupt:
        pass
    finally:
        runner.shutdown()


if __name__ == "__main__":
    main()
