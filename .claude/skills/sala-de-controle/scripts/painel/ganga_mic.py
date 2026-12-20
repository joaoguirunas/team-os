"""Quem é o dono do microfone da Ganga (o ouvido do servidor ou a aba do painel) e o estado do ouvido.

Sem dependência nenhuma e sem tocar em microfone: é só a regra, usada pelo `serve.py` (que decide) e pelo
`ganga-ouvido.py` (que pede e obedece). Regra: um dono por vez, nunca os dois.

- Quem já é dono e continua batendo o coração (`claim` a cada poucos segundos) mantém o microfone.
- Sem batida dentro do prazo (`TTL`), o dono perde: o servidor cai, a aba fecha, e o outro pode pedir.
- A aba, que é o usuário presente olhando a tela, tem prioridade sobre o ouvido: quando ela pede e o ouvido é o
  dono, o ouvido recebe NEGADO na próxima batida, solta o microfone, e só depois a aba leva o dono (nunca os dois).
- O ouvido não pede enquanto uma aba pediu há pouco (ela está viva e vai levar o microfone).
"""
import os
import sys
import threading
import time

TTL = {"ouvido": 8.0, "aba": 75.0}   # a aba bate a cada ~4 s, mas o navegador espaça abas escondidas (até 1/min)
ABA_QUER_S = 20.0                     # a aba pediu há menos que isso: o ouvido não disputa

HOME = os.path.expanduser("~")
VENV = os.path.join(HOME, ".claude", "sala-de-controle", "ganga-venv")
MODEL_DIR = os.environ.get("GANGA_VOSK_MODEL") or os.path.join(HOME, ".claude", "sala-de-controle", "vosk-model-small-pt-0.3")


def venv_python():
    """Python do ambiente isolado da Ganga, se existir; senão o que está rodando o servidor."""
    cand = os.path.join(VENV, "Scripts", "python.exe") if os.name == "nt" else os.path.join(VENV, "bin", "python")
    return cand if os.path.exists(cand) else sys.executable


class MicArbiter:
    def __init__(self, clock=time.time):
        self.clock = clock
        self.lock = threading.Lock()
        self.dono = None            # None | "ouvido" | "aba"
        self.beat = 0.0
        self.aba_quis = 0.0         # último pedido da aba que não foi atendido (ou foi): a aba está viva e quer o microfone

    def _expira(self, now):
        if self.dono and now - self.beat > TTL[self.dono]:
            self.dono = None

    def owner(self, now=None):
        now = now or self.clock()
        with self.lock:
            self._expira(now)
            return self.dono

    def claim(self, who, now=None):
        """Pede (ou renova) o microfone. True = é seu agora; False = não toque no microfone."""
        now = now or self.clock()
        with self.lock:
            self._expira(now)
            if who == "aba":
                self.aba_quis = now
            if self.dono == who:
                if who == "ouvido" and now - self.aba_quis < ABA_QUER_S:
                    self.dono = None          # a aba pediu: o ouvido solta agora e recebe NEGADO
                    return False
                self.beat = now
                return True
            if self.dono is None:
                if who == "ouvido" and now - self.aba_quis < ABA_QUER_S:
                    return False              # deixa a vez da aba
                self.dono, self.beat = who, now
                return True
            return False                      # o outro é o dono

    def release(self, who):
        with self.lock:
            if self.dono == who:
                self.dono = None


ESTADOS_ATIVOS = ("ouvindo", "janela", "pensando", "pausado")


def view(report, owner, on, now=None, max_age=10.0):
    """O que o /api/ganga/state mostra do ouvido. `report` = último {"estado","motivo","t"} que o processo mandou."""
    now = now or time.time()
    r = report or {}
    fresh = bool(r.get("t")) and now - r["t"] < max_age
    if not on:
        est, why = "desligado", ""
    elif not fresh:
        est, why = "indisponivel", r.get("motivo") or "o processo do ouvido não respondeu"
    else:
        est, why = r.get("estado") or "indisponivel", r.get("motivo") or ""
    return {"estado": est, "motivo": why, "ativo": est in ESTADOS_ATIVOS, "microfone": owner}
