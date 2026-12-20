"""Copiloto da Ganga (etapa 5) e fila de pedidos às sessões (etapa 4).

Copiloto: compara cada leitura do painel com a anterior e gera avisos curtos —
  • alguém precisa de você (sessão ou agente esperando resposta/permissão)
  • uma sessão terminou o que estava fazendo
  • deu erro
  • resumo a cada hora cheia
Só fala (voz do Mac, `say`) com a Ganga ligada no modo Copiloto e fora de uma conversa por voz.
Agrupa avisos próximos, nunca fala mais de uma vez a cada 20 s e nunca repete o mesmo aviso em 10 min.

Pedidos: a Ganga só PREPARA o pedido (rascunho) e, depois do "sim" do usuário, grava na fila
`~/.claude/sala-de-controle/ganga/pedidos.jsonl` (por usuário, fora do Dropbox). Quem entrega é a sessão da Sala,
que escuta a fila com `ganga-fila.py --wait` e despacha pelas regras dela. Nada perigoso sai direto:
envio para fora (WhatsApp, e-mail, cliente, publicar) pede um "sim" falado na Ganga e sai com `ok_por_voz`;
só o muito sensível (pagar, apagar, push, deploy, produção, senha) fica `ok_no_chat` e a Sala pergunta no chat.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
CT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
# Estado da Ganga (fila, batimento, aviso): por usuário e por máquina, em ~/.claude — NUNCA no CT, que o Dropbox sincroniza.
STATE_DIR = os.environ.get("SALA_STATE_DIR") or os.path.join(os.path.expanduser("~"), ".claude", "sala-de-controle")
QDIR = os.environ.get("GANGA_QDIR") or os.path.join(STATE_DIR, "ganga")
QUEUE = os.path.join(QDIR, "pedidos.jsonl")
HEARTBEAT = os.path.join(QDIR, ".sala-ouvindo")

ERR_RE = re.compile(r"\b(erro|falhou|falha|quebrou|failed|error|exception|traceback|FAIL)\b", re.I)
NOERR_RE = re.compile(r"\b(sem|nenhum|zero|0|corrig\w+|resolv\w+|consert\w+|tratamento de|handling)\s+(o\s+|os\s+|de\s+)?(erros?|falhas?|errors?)\b|"
                      r"\berror handling\b", re.I)
# muito sensível: mexe em dinheiro, apaga, vai para produção ou toca em senha → OK no chat da Sala
SENSITIVE_RE = re.compile(
    r"\b(push|deploy|merge|(em|para|na|no\s+ambiente\s+de|subir\s+(para|pra))\s+produ[cç][aã]o|"
    r"apag(a|ue|ar|ando)|delet(a|e|ar)|exclu(a|i|ir|indo|s[aã]o)\b|drop\b|rm\s+-|reset\s+--hard|--force|force[- ]push|"
    r"descart(a|e|ar)\s+(as\s+|os\s+)?(mudan|altera)|limp(a|e|ar)\s+(a\s+|o\s+)?(pasta|banco|base|tabela|disco|dados)|"
    r"instal(a|e|ar)\s+(o\s+|um\s+)?(pacote|programa|app)|execut(a|e|ar)\s+(o\s+|um\s+)?(script|comando)|"
    r"rod(a|e|ar)\s+(o\s+|um\s+)?(script|comando|\.sh)|pag(a|ue|ar|amento)\b|transfer[eê]ncia|transf(ira|erir)|\bpix\b|boleto|"
    r"rotacion|senha|credencia|token|cancel(a|ar)\s+(o\s+)?(contrato|assinatura))", re.I)
# sai para fora (WhatsApp, e-mail, cliente, publicar): basta o "sim" falado na Ganga, depois de ela ler destino e texto
EXTERNAL_RE = re.compile(
    r"\b(publi(ca|que|car)|post(a|e|ar)\b|github|whats|zap|e-?mail|sms|instagram|telegram|linkedin|slack|\bdm\b|direct|"
    r"dispar(a|e|ar)|cliente|contato|n[uú]mero\s+\d|\+?\d{10,}|"
    r"(envi|mand|respond|encaminh)\w*\b.{0,50}\b(mensagem|fora|cliente|contato|n[uú]mero))", re.I)
# "manda pro Carlos" / "responde a Ana": verbo de envio + pessoa (nome com maiúscula) → externo
PERSON_RE = re.compile(r"\b(?i:mand\w*|envi\w*|respond\w*|encaminh\w*|fal[ae])\b.{0,40}\b(?i:pr[oa]|para|ao|à|a)\s+([A-ZÁ-Ú][a-zá-ú]+)")
DANGER_RE = re.compile(SENSITIVE_RE.pattern + "|" + EXTERNAL_RE.pattern, re.I)   # compatibilidade


ASK_RE = re.compile(r"(\?\s*$|quer que eu|posso (seguir|continuar|fazer|mandar|enviar|aplicar|subir|publicar)|voc[eê] prefere|"
                    r"(me )?confirma[s]?\b|voc[eê] aprova|me (diga|fala)\b|qual (voc[eê]|delas|deles|op[cç][aã]o)|"
                    r"aguardo (sua|seu|voc)|preciso (de|que) voc|sua (resposta|aprova|decis|confirma)|depende de voc)", re.I)


DECIDE_RE = re.compile(r"(preciso de (1|uma|\d+|duas|tr[eê]s) (decis|resposta|escolha)|decis[aã]o (sua|do usu)|"
                       r"qual (voc[eê] )?prefere|o que (voc[eê] )?prefere|escolh(a|e) (entre|uma|um)|★|"
                       r"(s[oó] )?falta (a sua|sua|voc[eê]) (decidir|aprovar|responder|escolher)|esperando (a )?(sua|voc[eê]))", re.I)


def needs_reply(text):
    """A última mensagem da sessão termina pedindo algo do usuário (pergunta, decisão, aprovação)? Olha só o final."""
    tail = (text or "").strip()
    if not tail:
        return False
    # a pergunta nem sempre é a última frase: no formato curto (modo TDAH) vem "Preciso de 1 decisão: …?" e depois
    # as opções e uma linha final. Olha as 4 últimas frases para "?" e o fim inteiro para um pedido explícito de decisão.
    end = tail[-700:]
    last = re.split(r"(?<=[.!?…])\s+", end)[-4:]
    return bool(ASK_RE.search(" ".join(last[-2:])) or any(x.rstrip(" *_)»\"'").endswith("?") for x in last) or DECIDE_RE.search(end))


def has_error(text):
    t = (text or "")[-400:]
    return bool(ERR_RE.search(NOERR_RE.sub(" ", t)))


def short(name):
    name = name or ""
    return name.split("|")[-1].strip() if "|" in name else name.replace("(casa da Sala)", "").strip()


DONE_MIN_BUSY = 30        # padrão (o ⚙ muda: pref `done_min_busy`): só avisa "terminou" de trabalho que levou pelo menos isso (segundos)
SPEAK_KINDS_QUIET = ("lembrete", "pronto")     # no modo silencioso, o que ELE pediu
SPEAK_KINDS_FIM = ("done", "ask")              # ... mais o fim de tarefa e a pergunta, com `voz_fim` ligada
EXEMPT_QUOTA = ("lembrete", "pronto", "order")  # nunca contam na cota por hora nem no horário de silêncio de aviso comum


def _hm(v):
    try:
        h, m = str(v).split(":")
        return int(h) * 60 + int(m)
    except Exception:
        return None


def in_quiet_hours(p, now=None):
    """Horário de silêncio (`silencio_de` → `silencio_ate`, "22:00" → "08:00" atravessa a meia-noite) ou silêncio temporário."""
    now = time.time() if now is None else now
    if (p.get("silenciar_ate") or 0) > now:
        return True
    a, b = _hm(p.get("silencio_de")), _hm(p.get("silencio_ate"))
    if a is None or b is None or a == b:
        return False
    lt = time.localtime(now)
    cur = lt.tm_hour * 60 + lt.tm_min
    return (a <= cur < b) if a < b else (cur >= a or cur < b)


def speak_cmd(text, voice="Ganga", wav_path=None, plat=None):
    """Escolhe, com `shutil.which`, o que toca a fala neste sistema. Devolve a lista do comando ou None (sem voz).
    macOS: afplay (WAV da voz da Ganga) ou say. Linux: paplay/aplay (WAV) ou spd-say / espeak-ng / espeak."""
    plat = plat or sys.platform
    w = shutil.which
    if plat == "darwin":
        if wav_path and w("afplay"):
            return ["afplay", wav_path]
        if w("say"):
            return ["say", "-r", "190", "--", text] if voice == "Ganga" else ["say", "-v", voice, "-r", "190", "--", text]
        return None
    if wav_path:
        for player in ("paplay", "aplay"):
            if w(player):
                return [player, wav_path]
    if w("spd-say"):
        return ["spd-say", "-w", "--", text]
    for tts in ("espeak-ng", "espeak"):
        if w(tts):
            return [tts, "--", text]
    return None

AUTO_NOTE = ("[Copiloto da Ganga — resposta automática; o usuário NÃO foi consultado] ")
AUTO_GUARD = (" Limite: siga só com o que o usuário já tinha pedido. Não publique, não envie nada para fora, não apague, "
              "não gaste dinheiro e não decida por ele — nesses casos pare e pergunte.")


class Copilot:
    """Olha as sessões e mantém o trabalho andando.

    · Sessão parou pedindo só licença para continuar o que o usuário já pediu → responde sozinha ("pode seguir").
    · Sessão parou com erro que ela mesma pode corrigir → pede uma tentativa (uma vez).
    · Pedido entregue há mais de 10 min e sem retorno → cobra a sessão (uma vez).
    · Decisão de verdade (escolha, aprovação, publicar, enviar, apagar, gastar, permissão do app) → chama o usuário.
    Tudo o que ela faz sozinha vira pedido na fila com `auto: true` e aparece no painel. Avisos são falados um por vez;
    o que chega durante uma conversa por voz espera a conversa acabar.
    """

    def __init__(self, prefs_fn, tts_fn=None):
        self.prefs_fn = prefs_fn
        self.tts_fn = tts_fn      # texto → WAV com a voz da Ganga (ou None)
        self.line_fn = None       # aviso → fala curta com a personalidade da Ganga (ou None)
        self.decide_fn = None     # (sessão, objetivo, fim da fala) → {"tipo", "resposta", "pergunta"} (ou None)
        self.panel_at = 0.0       # último contato do painel aberto no navegador
        self.prev = {}            # chave -> estado anterior
        self.notices = []         # [{seq, kind, text, epoch, spoken, ...}]
        self.seq = 0
        self.lock = threading.Lock()
        self.todo = []            # avisos esperando a vez de serem falados
        self.speaking = False
        self.saying = 0           # falas avulsas (say) em curso: o ouvido da Ganga não escuta enquanto fala
        self.last_spoken = 0.0
        self.recent = {}          # chave -> epoch (anti-repetição)
        self.autos = {}           # session_id -> [epochs das ações automáticas]
        self.nudged = set()       # pedidos já cobrados
        self.last_hour = time.strftime("%Y-%m-%d %H")
        self.live = False         # o painel avisa quando há conversa por voz aberta
        self.live_at = 0.0        # e repete a cada 5 s; sem aviso por 30 s, a conversa acabou (aba fechada)
        self.primed = False
        self.thinking = 0         # >0 enquanto o cérebro da Ganga responde (serve.py conta)
        self.speak_until = 0.0    # fim estimado da fala em curso (para o estado "falando")
        self.spoken_at = []       # epochs das falas de aviso (cota por hora)
        self.acked = 0            # último aviso que o usuário já viu (painel em foco ou ícone da barra de menu)

    # ---------- leitura do estado ----------
    def feed(self, data):
        p = self.prefs_fn()
        events, cur = [], {}
        pname = {pr.get("path"): pr.get("name") for pr in data.get("projects", [])}
        for s in data.get("sessions", []):
            if s.get("stopped") or s.get("is_self") or s.get("is_sala"):
                continue
            proj = pname.get(s.get("project")) or s.get("name") or ""
            sname = short(s.get("name") or proj)
            k = "s:" + s["id"]
            tail = s.get("tail") or next((t.get("text", "") for t in reversed(s.get("turns") or []) if t.get("who") == "agente"), "")
            st = {"status": s.get("status", ""), "state": s.get("state", "")}
            pv = self.prev.get(k)
            st["busy_since"] = (pv.get("busy_since") or time.time()) if (st["status"] == "busy" and pv) else (time.time() if st["status"] == "busy" else 0)
            cur[k] = st
            meta = {"session": sname, "project": proj, "session_id": s["id"], "session_full": s.get("name") or sname,
                    "project_path": s.get("project") or s.get("cwd") or "", "goal": s.get("goal", ""), "ask": tail[-1200:],
                    "busy_s": time.time() - pv["busy_since"] if pv and pv.get("busy_since") else 0}
            if pv:
                if st["state"] == "approval" and pv["state"] != "approval":
                    events.append(("wait", f"A sessão {sname} está pedindo uma permissão sua no app.", meta))
                elif pv["status"] == "busy" and st["status"] != "busy" and st["state"] != "approval":
                    events.append(("stopped", "", meta))
        # pedido parado esperando o OK do usuário → a Ganga chama e pergunta
        queue = read_queue(40)
        for r in queue:
            if r.get("status") == "aguardando_ok":
                cur["o:" + r["id"]] = {"status": "aguardando_ok", "state": ""}
                if "o:" + r["id"] not in self.prev:
                    events.append(("order", f"Um pedido para {short(r.get('project', ''))} está esperando sua aprovação.",
                                   {"session": short(r.get("project", "")), "project": r.get("project", ""), "order_id": r["id"],
                                    "ask": (r.get("text", "") + (" — " + r["note"] if r.get("note") else ""))[:900]}))
        # sessão respondeu um pedido que ELE fez pela Ganga → ela conta (pedido automático do Copiloto fica só no painel)
        for r in queue:
            if r.get("status") == "respondido" and not r.get("auto"):
                cur["r:" + r["id"]] = {"status": "respondido", "state": ""}
                if "r:" + r["id"] not in self.prev and (r.get("note") or "").strip():
                    who = short(r.get("session") or r.get("project", ""))
                    events.append(("resposta", f"{who} respondeu: {r['note'][:240]}",
                                   {"session": who, "project": r.get("project", ""), "order_id": None, "session_id": r.get("session_id"),
                                    "ask": (r.get("text", "")[:400] + " — resposta: " + r["note"])[:900]}))
        self.prev = cur
        if not self.primed:               # 1ª leitura só aprende o estado, não avisa
            self.primed = True
            return
        active = bool(p.get("on")) and p.get("mode") == "copiloto"
        fim = bool(p.get("on")) and bool(p.get("voz_fim", True)) and not active      # modo silencioso + voz de fim de tarefa
        notify = p.get("notify", {})
        for kind, text, meta in events:
            if kind == "stopped":
                if active or fim:         # decidir pode chamar o Gemini: fora do laço de coleta
                    threading.Thread(target=self._on_stop, args=(meta, p), daemon=True).start()
            elif kind == "resposta":
                if notify.get("done", True):
                    self.notify(kind, text, meta)
            elif notify.get("wait", True):
                self.notify(kind, text, meta)
        if active and p.get("auto", True):
            self._nudge(queue, data)
        hour = time.strftime("%Y-%m-%d %H")
        if hour != self.last_hour:
            self.last_hour = hour
            if notify.get("hourly", False):
                self.notify("hourly", self.summary(data), {})
        self._pump(p)

    def _on_stop(self, meta, p):
        """A sessão parou: decide se é nada, continuação (age sozinha), erro (tenta uma vez) ou decisão (chama o usuário)."""
        try:
            tail = meta.get("ask", "")
            quiet = not (bool(p.get("on")) and p.get("mode") == "copiloto")
            if quiet:                 # modo silencioso: só "terminou" e "quer saber de você"; nada age sozinho, sem custo de Gemini
                notify = p.get("notify", {})
                if needs_reply(tail) and not has_error(tail):
                    if notify.get("wait", True):
                        self.notify("ask", f"A sessão {meta['session']} terminou e quer saber de você.", meta)
                elif notify.get("done", True) and meta.get("busy_s", 0) >= float(p.get("done_min_busy", DONE_MIN_BUSY)):
                    self.notify("done", f"A sessão {meta['session']} terminou o que estava fazendo.", meta)
                self._pump(p)
                return
            d = (self.decide_fn(meta["session"], meta.get("goal", ""), tail) if self.decide_fn else None) or {}
            tipo = d.get("tipo")
            if tipo not in ("nada", "continuar", "erro", "decisao"):          # sem Gemini: regra simples e conservadora
                tipo = "decisao" if needs_reply(tail) else "erro" if has_error(tail) else "nada"
                d = {}
            if tipo == "decisao" and not needs_reply(tail) and not has_error(tail):
                tipo = "nada"             # ela não perguntou nada: não incomoda o usuário
            # continuar nunca cobre o que publica, envia, apaga ou gasta — isso é decisão do usuário
            if tipo == "continuar" and (HARD_RE.search(tail[-500:]) or SENSITIVE_RE.search(tail[-500:]) or EXTERNAL_RE.search(tail[-500:])):
                tipo = "decisao"
            auto_ok = p.get("auto", True) and self._can_auto(meta["session_id"])
            notify = p.get("notify", {})
            if tipo == "continuar" and auto_ok:
                txt = d.get("resposta") or "Pode seguir com o que já estava combinado."
                if self._auto(meta, txt, "continuar"):
                    return
            if tipo == "continuar":       # não pôde agir sozinha (desligado, limite ou repetido): pergunta ao usuário
                tipo = "decisao"
            if tipo == "erro" and auto_ok and not self._did(meta["session_id"], "erro"):
                txt = d.get("resposta") or "Tente corrigir esse erro e seguir. Se não conseguir, diga em uma frase o que falta."
                if self._auto(meta, txt, "erro"):
                    return
            if tipo == "erro":
                if notify.get("error", True):
                    self.notify("error", f"A sessão {meta['session']} parou com erro.", meta)
            elif tipo == "decisao":
                if notify.get("wait", True):
                    self.notify("ask", d.get("pergunta") or f"A sessão {meta['session']} terminou e quer saber de você.", meta)
            elif tipo == "nada" and p.get("auto_next") and auto_ok and not self._did(meta["session_id"], "proximo"):
                self._auto(meta, "Se o plano ou o backlog do projeto tem um próximo passo já aprovado, siga para ele. "
                                 "Se não tem, ou se precisar de decisão, responda só com o que falta decidir.", "proximo")
            elif tipo == "nada" and notify.get("done", True) and meta.get("busy_s", 0) >= float(p.get("done_min_busy", DONE_MIN_BUSY)):
                # terminou um trabalho de verdade (não uma resposta rápida): avisa que acabou, falado (`voz_fim` desliga a fala)
                self.notify("done", f"A sessão {meta['session']} terminou o que estava fazendo.", meta, speak=bool(p.get("voz_fim", True)))
            self._pump(p)
        except Exception:
            pass

    # ---------- ações automáticas ----------
    def _can_auto(self, sid, per_hour=3):
        now = time.time()
        ts = [t for t, _ in self.autos.get(sid, []) if now - t < 3600]
        return len(ts) < per_hour

    def _did(self, sid, kind):
        now = time.time()
        return any(k == kind and now - t < 3600 for t, k in self.autos.get(sid, []))

    def _auto(self, meta, text, kind):
        full = AUTO_NOTE + text.strip()[:400] + AUTO_GUARD
        if not auto_order(meta, full, kind):
            return False
        self.autos.setdefault(meta["session_id"], []).append((time.time(), kind))
        label = {"continuar": "disse para seguir", "erro": "pediu uma correção", "proximo": "mandou seguir o plano",
                 "cobrar": "cobrou o retorno"}.get(kind, "agiu")
        self.notify("auto", f"{meta['session']}: {label} sozinha. “{text.strip()[:140]}”", meta, speak=False)
        return True

    def _nudge(self, queue, data):
        """Pedido entregue há mais de 10 min, sessão parada e sem retorno → cobra uma vez."""
        by_id = {s["id"]: s for s in data.get("sessions", [])}
        for r in queue:
            if r.get("status") != "entregue" or r.get("auto") or r["id"] in self.nudged or r.get("cobrado"):
                continue
            age = time.time() - _epoch(r.get("updated") or r.get("confirmed"))
            if age < 600 or age > 7200:          # só cobra o que foi entregue entre 10 min e 2 h atrás
                continue
            s = by_id.get(r.get("session_id") or "")
            if not s or s.get("status") == "busy" or s.get("state") == "approval" or s.get("stopped"):
                continue
            self.nudged.add(r["id"])
            append_status(r["id"], "entregue", r.get("note", ""), cobrado=True)
            meta = {"session": short(r.get("session") or r.get("project", "")), "project": r.get("project", ""), "session_id": s["id"],
                    "session_full": r.get("session"), "project_path": r.get("project_path", "")}
            if self._can_auto(s["id"]) and not self._did(s["id"], "cobrar"):     # uma cobrança por sessão por hora
                self._auto(meta, f"Como ficou este pedido: “{r.get('text', '')[:160]}”? Se terminou, responda com um resumo curto; "
                                 f"se falta algo, diga o quê.", "cobrar")

    def summary(self, data):
        c = data.get("counts", {})
        ss = [s for s in data.get("sessions", []) if s.get("recent") and not s.get("is_self") and not s.get("stopped")]
        busy = [short(s.get("name", "")) for s in ss if s.get("status") == "busy"]
        wait = [short(s.get("name", "")) for s in ss if s.get("state") == "approval"]
        parts = [f"Resumo das {time.strftime('%H')} horas."]
        if busy:
            parts.append(f"{len(busy)} {'sessão trabalhando' if len(busy) == 1 else 'sessões trabalhando'}: {', '.join(busy[:3])}.")
        else:
            parts.append("Nenhuma sessão trabalhando agora.")
        if wait:
            parts.append(f"Esperando você: {', '.join(wait[:3])}.")
        return " ".join(parts)

    # ---------- avisos: um por item, falados um de cada vez ----------
    def notify(self, kind, text, meta, speak=True):
        now = time.time()
        key = kind + "|" + (meta.get("session_id") or meta.get("order_id") or "") + "|" + (meta.get("ask") or text)[-200:]
        with self.lock:
            for k in [k for k, t in self.recent.items() if now - t > 600]:
                self.recent.pop(k, None)
            if key in self.recent:
                return
            self.recent[key] = now
            self.seq += 1
            n = {"seq": self.seq, "kind": kind, "text": text, "epoch": now, "spoken": False, "wants_voice": bool(speak),
                 "session": meta.get("session"), "project": meta.get("project"), "ask": (meta.get("ask") or "")[-900:],
                 "order_id": meta.get("order_id"), "line": None, "call": False}
            self.notices.append(n)
            self.notices = self.notices[-80:]
            if speak:
                self.todo.append(n)

    def _pump(self, p):
        """Fala o próximo aviso da fila, se ninguém está falando e não há conversa por voz aberta."""
        now = time.time()
        if not p.get("on"):
            with self.lock:
                self.todo.clear()
            return
        if p.get("mode") != "copiloto":       # silencioso: o que ELE pediu (lembrete, transcrição pronta, pesquisa) + fim de tarefa/pergunta
            ok = SPEAK_KINDS_QUIET + (SPEAK_KINDS_FIM if p.get("voz_fim", True) else ())
            with self.lock:
                self.todo = [n for n in self.todo if n["kind"] in ok]
        if in_quiet_hours(p, now):            # silêncio: aviso fica só no chat/painel; lembrete que ele pediu ainda toca
            with self.lock:
                self.todo = [n for n in self.todo if n["kind"] == "lembrete"]
        live = self.live and now - self.live_at < 30
        with self.lock:
            self.todo = [n for n in self.todo if now - n["epoch"] < 1800]       # aviso com mais de 30 min não é mais falado
            if self.speaking or live or not self.todo or now - self.last_spoken < 6:
                return
            self.todo.sort(key=lambda n: {"lembrete": 0, "order": 0, "ask": 0, "wait": 1, "error": 2, "resposta": 2, "pronto": 2, "done": 3}.get(n["kind"], 9))
            cota = int(p.get("falas_por_hora", 12) or 0)
            self.spoken_at = [t for t in self.spoken_at if now - t < 3600]
            if cota and len(self.spoken_at) >= cota:                  # cota por hora: o resto fica só no chat
                self.todo = [n for n in self.todo if n["kind"] in EXEMPT_QUOTA]
                if not self.todo:
                    return
            n = self.todo.pop(0)
            if n["kind"] not in EXEMPT_QUOTA:
                self.spoken_at.append(now)
            if n["kind"] == "done":                   # vários "terminou" juntos viram uma fala só: "... e mais N terminaram"
                outros = [m for m in self.todo if m["kind"] == "done"]
                self.todo = [m for m in self.todo if m["kind"] != "done"]
                for m in outros:
                    m["spoken"] = True
                n["mais_done"] = len(outros)
            n["mais"] = len(self.todo)
            n["spoken"] = True
            self.speaking = True
        threading.Thread(target=self._announce, args=(n, p), daemon=True).start()

    def _announce(self, n, p):
        """A Ganga chama o usuário. Com o painel aberto, ele abre a conversa por voz (ela fala e já escuta a resposta);
        sem painel, ou se ele não atender em 8 s, toca a fala com a voz dela no Mac."""
        try:
            line = (self.line_fn(n) if self.line_fn else None) or n["text"]
            k = n.get("mais_done") or 0
            if k:
                line += f" E mais {k} {'terminou' if k == 1 else 'terminaram'}."
            if n.get("mais"):
                line += f" Depois tenho mais {n['mais']} {'ponto' if n['mais'] == 1 else 'pontos'} para você."
            with self.lock:
                n["line"] = line
                # o aviso sai pela voz dela no Mac e vai para o chat; o painel escuta a resposta com o reconhecimento grátis
                # do Chrome e só abre a voz ao vivo (paga) se ele responder. Pedido parado esperando OK abre a voz direto.
                n["call"] = time.time() - self.panel_at < 8 and n["kind"] == "order"
            if n["call"]:
                t0 = time.time()
                while time.time() - t0 < 8:
                    if self.live and self.live_at > t0:
                        return                      # o painel atendeu: a fala sai pela conversa ao vivo
                    time.sleep(0.5)
            self._say(line, p.get("mac_voice") or "Ganga", n["seq"])
        finally:
            self.last_spoken = time.time()
            self.speaking = False

    def say(self, text, voice="Ganga", seq=None):
        """Fala um texto (teste de voz no ⚙). Padrão: a voz da própria Ganga (Gemini TTS) tocada no Mac."""
        self.saying += 1                     # já conta como "falando" enquanto gera a voz (antes de tocar)

        def run():
            try:
                self._say(text, voice, seq)
            finally:
                self.saying = max(0, self.saying - 1)
        threading.Thread(target=run, daemon=True).start()

    _say_lock = threading.Lock()

    def _run(self, argv, timeout=60):
        """Único ponto que toca som de verdade (os testes trocam por um falso)."""
        subprocess.run(argv, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=timeout)

    def _say(self, text, voice, seq):
        dur, how = 0.0, "mac"
        wav = self.tts_fn(text) if (voice == "Ganga" and self.tts_fn) else None
        with self._say_lock:                         # uma fala por vez, um arquivo por vez
            try:
                path = None
                if wav:
                    path = os.path.join(QDIR, ".aviso.wav")
                    os.makedirs(QDIR, exist_ok=True)
                    with open(path, "wb") as f:
                        f.write(wav)
                argv = speak_cmd(text, voice, path)
                if argv is None and path:             # sem player de WAV: cai para a voz de texto do sistema
                    argv = speak_cmd(text, voice, None)
                    path = None
                if argv is None:
                    return                           # sem voz neste computador: o aviso fica no chat/ícone
                if path and argv[-1] == path:
                    dur, how = max(0.5, (len(wav) - 44) / 48000), "ganga"
                else:
                    dur = max(1.5, len(text) / 14)
                self.speak_until = time.time() + dur
                self._mark(seq, how, dur)
                self._run(argv)
            except Exception:
                pass
            finally:
                self.speak_until = 0.0

    def _mark(self, seq, how, dur):
        with self.lock:
            for n in self.notices:
                if n["seq"] == seq:
                    n.update(voz=how, speak_at=time.time(), dur=round(dur, 1))

    ATTN = ("done", "ask", "wait", "error", "order", "resposta", "pronto")

    def pending(self, now=None):
        """Avisos que pedem o usuário e ele ainda não viu (últimos 30 min)."""
        now = now or time.time()
        with self.lock:
            return [n for n in self.notices if n["seq"] > self.acked and n["kind"] in self.ATTN and now - n["epoch"] < 1800]

    def ack(self):
        with self.lock:
            self.acked = self.seq

    def state(self, p, now=None):
        """Estado da Ganga para o ícone (aba, barra de menu): desligada · ouvindo · pensando · falando, mais N avisos."""
        now = now or time.time()
        if not p.get("on"):
            est = "desligada"
        elif self.speaking or self.saying > 0 or self.speak_until > now:
            est = "falando"
        elif self.thinking > 0:
            est = "pensando"
        else:
            est = "ouvindo"
        pend = self.pending(now)
        last = pend[-1] if pend else (self.notices[-1] if self.notices else None)
        return {"estado": est, "avisos": len(pend), "ultimo": (last or {}).get("text", ""),
                "silenciada": in_quiet_hours(p, now), "silenciar_ate": p.get("silenciar_ate") or 0, "seq": self.seq}

    def since(self, seq):
        with self.lock:
            return [dict(n) for n in self.notices if n["seq"] > seq]


def auto_order(meta, text, kind):
    """Pedido criado pelo Copiloto (não pelo usuário): vai para a fila como normal, marcado `auto`."""
    recent = [r for r in read_queue(40) if r.get("auto") and r.get("session_id") == meta.get("session_id")
              and r.get("auto_kind") == kind and time.time() - _epoch(r.get("confirmed")) < 600]
    if recent:
        return False
    os.makedirs(QDIR, exist_ok=True)
    line = {"id": uuid.uuid4().hex[:8], "created": time.time(), "project": meta.get("project", ""),
            "project_path": meta.get("project_path", ""), "session": meta.get("session_full") or meta.get("session"),
            "session_id": meta.get("session_id"), "text": text, "nivel": "normal", "status": "na_fila", "via": "copiloto",
            "auto": True, "auto_kind": kind, "confirmed": time.strftime("%Y-%m-%dT%H:%M:%S")}
    with open(QUEUE, "a", encoding="utf-8") as f:
        f.write(json.dumps(line, ensure_ascii=False) + "\n")
    return True


# ---------- etapa 4: pedidos às sessões ----------
DRAFTS = {}


def _sessions_of(project, data):
    ids = set(project.get("sessions", []))
    ss = [s for s in data.get("sessions", []) if s["id"] in ids and not s.get("stopped") and not s.get("is_self") and not s.get("is_sala")]
    ss.sort(key=lambda s: (s.get("age") is None, s.get("age") or 0))
    return ss


# piso que nenhum classificador rebaixa: dinheiro, apagar por comando, forçar, segredo
HARD_RE = re.compile(r"\b(pag(a|ue|ar|amento)\b|\bpix\b|boleto|transfer[eê]ncia|transf(ira|erir)|rm\s+-|drop\s+(table|database)|"
                     r"reset\s+--hard|force[- ]push|senha|credencia)|--force|\.env\b", re.I)
RANK = {"normal": 0, "externo": 1, "sensivel": 2}


def level(text, project_name="", classify=None):
    """Nível do pedido. Com classificador (Gemini), ele decide; a regex fica de reserva e HARD_RE é o piso."""
    if HARD_RE.search(text):
        return "sensivel"
    lv = classify(text) if classify else None
    if lv in RANK:
        return lv
    if SENSITIVE_RE.search(text):
        return "sensivel"
    if EXTERNAL_RE.search(text):
        return "externo"
    words = {w.lower() for w in re.findall(r"[A-Za-zÀ-ÿ]+", project_name or "")}
    for m in PERSON_RE.finditer(text):
        if m.group(1).lower() not in words:      # "manda pro Comercial" é o projeto; "manda pro Carlos" é pessoa
            return "externo"
    return "normal"


def draft(project, text, data, classify=None, session_name=""):
    text = re.sub(r"[ \t]+", " ", re.sub(r"\n{3,}", "\n\n", (text or ""))).strip()[:6000]   # pedido escrito pelo Claude vem em tópicos
    if not text:
        return {"error": "pedido vazio"}
    ss = _sessions_of(project, data)
    sess = ss[0] if ss else None
    if session_name and ss:                 # a sessão que ele citou ("a Marketing Ads"), não só a mais recente do projeto
        want = _norm_name(session_name)
        pick = [s for s in ss if want and (want in _norm_name(s.get("name", "")) or _norm_name(s.get("name", "")) in want)]
        if pick:
            sess = pick[0]
    did = uuid.uuid4().hex[:8]
    d = {"id": did, "created": time.time(), "project": project["name"], "project_path": project.get("path", ""),
         "session": sess["name"] if sess else None, "session_id": sess["id"] if sess else None,
         "session_status": (sess.get("status") if sess else None), "text": text,
         "nivel": level(text, project.get("name", ""), classify), "passo": 0}
    d["ok_no_chat"] = False       # toda aprovação é dada na Ganga (voz ou botão); a Sala não pergunta de novo no chat
    DRAFTS[did] = d
    for k in [k for k, v in DRAFTS.items() if time.time() - v["created"] > 600]:
        DRAFTS.pop(k, None)
    return d


def _norm_name(n):
    import unicodedata
    n = unicodedata.normalize("NFKD", str(n or "")).encode("ascii", "ignore").decode().lower()
    n = re.sub(r"\bmkt\b", "marketing", n)
    return re.sub(r"[^a-z0-9]+", " ", n).strip()


def recent_to(project, session_id, minutes=15):
    """Último pedido da Ganga para a mesma sessão nos últimos minutos (para ela avisar antes de mandar outro)."""
    for r in reversed(read_queue(40)):
        if r.get("auto") or r.get("project") != project or (session_id and r.get("session_id") != session_id):
            continue
        if r.get("status") in ("cancelado",):
            continue
        if time.time() - _epoch(r.get("confirmed")) < minutes * 60:
            return r
    return None


def confirm(did):
    """1 "sim" para externo. Para sensível, 2: o primeiro devolve precisa_segunda; o segundo envia."""
    d = DRAFTS.get(did or "")
    if not d:
        return {"error": "rascunho não encontrado ou expirado — prepare de novo"}
    if time.time() - d["created"] > 300:
        DRAFTS.pop(did, None)
        return {"error": "rascunho expirou (5 min) — prepare de novo"}
    if d["nivel"] == "sensivel" and not d.get("passo"):
        d["passo"] = 1
        return {"ok": True, "id": did, "enviado": False, "precisa_segunda": True, "nivel": "sensivel",
                "instrucao": "Ação sensível (vai ao ar, apaga ou mexe com dinheiro). Diga em 1 frase exatamente o que vai "
                             "acontecer e pergunte de novo: \"Confirma mesmo?\". Só com o segundo sim chame confirmar_pedido outra vez."}
    DRAFTS.pop(did, None)
    dup = [r for r in read_queue(30) if r.get("project") == d["project"] and r.get("text") == d["text"]
           and r.get("status") in ("na_fila", "anunciado", "entregue") and time.time() - _epoch(r.get("confirmed")) < 120]
    if dup:
        return {"ok": True, "id": dup[0]["id"], "enviado": True, "duplicado": True, "sala_ouvindo": sala_listening()}
    os.makedirs(QDIR, exist_ok=True)
    # o "sim" do usuário na Ganga (2 para sensível) É a aprovação dele para ESTE pedido
    line = {**d, "status": "na_fila", "confirmed": time.strftime("%Y-%m-%dT%H:%M:%S"), "via": "ganga",
            "ok_por_voz": d["nivel"] != "normal", "aprovado_pelo_usuario": d["nivel"] != "normal"}
    with open(QUEUE, "a", encoding="utf-8") as f:
        f.write(json.dumps(line, ensure_ascii=False) + "\n")
    return {"ok": True, "id": d["id"], "enviado": True, "nivel": d["nivel"], "sala_ouvindo": sala_listening()}


def _epoch(stamp):
    try:
        return time.mktime(time.strptime((stamp or "")[:19], "%Y-%m-%dT%H:%M:%S"))
    except ValueError:
        return 0.0


_QCACHE = {"key": None, "rows": []}


def read_queue(limit=20):
    try:
        st = os.stat(QUEUE)
    except OSError:
        return []
    key = (QUEUE, st.st_mtime_ns, st.st_size)
    if _QCACHE["key"] == key:                 # a fila é lida várias vezes por segundo: só relê se o arquivo mudou
        return [dict(r) for r in _QCACHE["rows"][:limit]]
    rows = {}
    for ln in open(QUEUE, encoding="utf-8"):
        try:
            r = json.loads(ln)
        except Exception:
            continue
        if not isinstance(r, dict) or not r.get("id"):
            continue
        rows[r["id"]] = {**rows.get(r["id"], {}), **r}   # linhas de status atualizam o pedido
    out = sorted(rows.values(), key=lambda r: r.get("confirmed", ""), reverse=True)
    _QCACHE.update(key=key, rows=out)
    return [dict(r) for r in out[:limit]]


def append_status(pid, status, note="", **extra):
    with open(QUEUE, "a", encoding="utf-8") as f:
        f.write(json.dumps({"id": pid, "status": status, "note": (note or "")[:500],
                            "updated": time.strftime("%Y-%m-%dT%H:%M:%S"), **extra}, ensure_ascii=False) + "\n")


OPEN_STATES = ("na_fila", "anunciado", "aguardando_ok", "aprovado", "entregue")


def set_status(pid, status, note=""):
    """Aprovar ou cancelar pela Ganga (voz ou botão). Aprovar só o que espera OK; cancelar só o que ainda está aberto."""
    rows = {r["id"]: r for r in read_queue(500)}
    r = rows.get(pid or "")
    if not r:
        return {"error": "pedido não encontrado"}
    cur = r.get("status")
    if status == "aprovado" and cur != "aguardando_ok":
        return {"error": f"esse pedido está {cur}, não espera aprovação"}
    if status == "cancelado" and cur not in OPEN_STATES:
        return {"error": f"esse pedido já está {cur}"}
    append_status(pid, status, note, **({"aprovado_pelo_usuario": True, "aprovado_em": time.strftime("%Y-%m-%dT%H:%M:%S")}
                                        if status == "aprovado" else {}))
    return {"ok": True, "id": pid, "status": status, "ja_estava_com_a_sessao": cur == "entregue", "sala_ouvindo": sala_listening()}


def queue_waiting(d, note):
    """Pedido preparado por uma tarefa agendada: entra na fila PARADO, esperando o OK dele (o Copiloto pergunta)."""
    os.makedirs(QDIR, exist_ok=True)
    line = {**d, "status": "aguardando_ok", "note": note[:300], "confirmed": time.strftime("%Y-%m-%dT%H:%M:%S"), "via": "agenda",
            "ok_por_voz": False, "aprovado_pelo_usuario": False}
    DRAFTS.pop(d.get("id"), None)
    with open(QUEUE, "a", encoding="utf-8") as f:
        f.write(json.dumps(line, ensure_ascii=False) + "\n")
    return line


def research_order(ct_project, text):
    """Pesquisa que a própria sessão da Sala faz (navegador/WebSearch, só leitura) e devolve como 'respondido'."""
    os.makedirs(QDIR, exist_ok=True)
    line = {"id": uuid.uuid4().hex[:8], "created": time.time(), "project": ct_project.get("name", ""),
            "project_path": ct_project.get("path", ""), "session": None, "session_id": None, "tipo": "pesquisa",
            "text": "[PESQUISA DA GANGA — só leitura; a própria Sala faz e responde] " + re.sub(r"\s+", " ", text).strip()[:1500],
            "nivel": "normal", "status": "na_fila", "via": "ganga", "confirmed": time.strftime("%Y-%m-%dT%H:%M:%S")}
    with open(QUEUE, "a", encoding="utf-8") as f:
        f.write(json.dumps(line, ensure_ascii=False) + "\n")
    return line


def sala_listening():
    try:
        return time.time() - os.path.getmtime(HEARTBEAT) < 90
    except OSError:
        return False
