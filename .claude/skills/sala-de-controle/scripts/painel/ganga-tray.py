#!/usr/bin/env python3
"""Ícone da Ganga na barra de menu (macOS: `rumps`; Linux: `pystray`, melhor esforço).

Mostra o estado vindo do painel local (GET /api/ganga/state): desligada · ouvindo · pensando · falando · N avisos.
Menu: ligar/desligar · silenciar 1 h · abrir o painel · último aviso. O painel funciona sem este ícone; ele é opcional.

  python3 ganga-tray.py                  → abre o ícone (painel em 127.0.0.1:8787)
  python3 ganga-tray.py --check          → diz se o backend (rumps/pystray) está instalado (sai 0 = ok, 2 = falta)
  python3 ganga-tray.py --start-server   → antes de abrir, sobe o painel em segundo plano se não estiver no ar
                                           (sem abrir navegador, sem ligar a Ganga)

A dependência NUNCA é instalada globalmente: veja `reference/ganga-instalar.md` (ambiente isolado em
~/.claude/sala-de-controle/ganga-venv). Este arquivo nunca instala nada.
"""
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_URL = "http://127.0.0.1:8787"
POLL_S = 3

# o que aparece na barra de menu (texto simples: sem arquivo de imagem; o Linux desenha um ponto colorido)
LABEL = {"desligada": "◌", "ouvindo": "⚡", "pensando": "…", "falando": "🔊", "offline": "✕"}
COLOR = {"desligada": (107, 111, 106), "ouvindo": (77, 163, 255), "pensando": (245, 197, 66), "falando": (91, 224, 138), "offline": (160, 60, 60)}


def make_http(base):
    """GET/POST JSON no painel local. Nunca levanta: devolve None se o painel não responde."""
    def http(method, path, body=None):
        try:
            data = json.dumps(body or {}).encode() if method == "POST" else None
            req = urllib.request.Request(base + path, data=data, method=method, headers={"Content-Type": "application/json"})
            return json.loads(urllib.request.urlopen(req, timeout=4).read() or b"{}")
        except Exception:
            return None
    return http


class TrayCore:
    """Lógica do ícone, sem depender de tela: o backend (rumps/pystray/falso nos testes) só desenha."""

    def __init__(self, base, backend, http=None):
        self.base, self.backend = base.rstrip("/"), backend
        self.http = http or make_http(self.base)
        self.state = {"estado": "offline", "avisos": 0, "ultimo": "", "silenciada": False}

    def refresh(self):
        st = self.http("GET", "/api/ganga/state")
        self.state = st if isinstance(st, dict) and "estado" in st else {"estado": "offline", "avisos": 0, "ultimo": "", "silenciada": False}
        e, n = self.state["estado"], int(self.state.get("avisos") or 0)
        self.backend.set_state(estado=e, avisos=n, label=LABEL.get(e, "⚡") + (f" {n}" if n else ""),
                               toggle_label="Desligar a Ganga" if e not in ("desligada", "offline") else "Ligar a Ganga",
                               silenciada=bool(self.state.get("silenciada")), ultimo=self.state.get("ultimo") or "")
        return self.state

    def toggle(self):
        ligada = self.state.get("estado") not in ("desligada", "offline")
        self.http("POST", "/api/ganga", {"on": not ligada})
        return self.refresh()

    def silence_1h(self):
        self.http("POST", "/api/ganga", {"silenciar_min": 60})
        return self.refresh()

    def open_panel(self):
        self.backend.open_url(self.base)

    def last_notice(self):
        st = self.refresh()
        self.backend.notify("Ganga", st.get("ultimo") or "Nenhum aviso por enquanto.")
        self.http("POST", "/api/ganga/state", {"ack": True})
        return self.refresh()


def open_url(url):
    cmd = ["open", url] if sys.platform == "darwin" else (["xdg-open", url] if shutil.which("xdg-open") else None)
    if cmd:
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


class RumpsBackend:
    """macOS."""

    def __init__(self):
        import rumps                                   # só aqui: o resto do painel não precisa dele
        self.rumps = rumps
        self.app = rumps.App("Ganga", title=LABEL["desligada"], quit_button="Sair do ícone")
        self.i_toggle = rumps.MenuItem("Ligar a Ganga")
        self.i_sil = rumps.MenuItem("Silenciar 1 h")
        self.i_open = rumps.MenuItem("Abrir o painel")
        self.i_last = rumps.MenuItem("Último aviso")
        self.app.menu = [self.i_toggle, self.i_sil, self.i_open, self.i_last]

    def set_state(self, label, toggle_label, silenciada, **_):
        self.app.title = label + (" 🔕" if silenciada else "")
        self.i_toggle.title = toggle_label

    def notify(self, title, msg):
        self.rumps.notification(title, "", msg)

    def open_url(self, url):
        open_url(url)

    def run(self, core):
        self.i_toggle.set_callback(lambda _: core.toggle())
        self.i_sil.set_callback(lambda _: core.silence_1h())
        self.i_open.set_callback(lambda _: core.open_panel())
        self.i_last.set_callback(lambda _: core.last_notice())
        self.timer = self.rumps.Timer(lambda _: core.refresh(), POLL_S)
        self.timer.start()
        self.app.run()


class PystrayBackend:
    """Linux (melhor esforço; precisa de pystray + Pillow e de uma bandeja com AppIndicator)."""

    def __init__(self):
        import pystray
        from PIL import Image, ImageDraw
        self.pystray, self.Image, self.ImageDraw = pystray, Image, ImageDraw
        self.core, self.toggle_label, self.icon = None, "Ligar a Ganga", None

    def _img(self, estado, avisos):
        im = self.Image.new("RGBA", (64, 64), (0, 0, 0, 0))
        d = self.ImageDraw.Draw(im)
        d.ellipse((6, 6, 58, 58), fill=COLOR.get(estado, COLOR["desligada"]))
        if avisos:
            d.ellipse((38, 0, 64, 26), fill=(255, 90, 77))
        return im

    def set_state(self, estado, avisos, toggle_label, ultimo="", **_):
        self.toggle_label = toggle_label
        if self.icon:
            self.icon.icon = self._img(estado, avisos)
            self.icon.title = f"Ganga — {estado}" + (f" · {avisos} avisos" if avisos else "")
            self.icon.update_menu()

    def notify(self, title, msg):
        if self.icon:
            try:
                self.icon.notify(msg, title)
            except Exception:
                pass

    def open_url(self, url):
        open_url(url)

    def run(self, core):
        P = self.pystray
        menu = P.Menu(P.MenuItem(lambda _: self.toggle_label, lambda *_: core.toggle()),
                      P.MenuItem("Silenciar 1 h", lambda *_: core.silence_1h()),
                      P.MenuItem("Abrir o painel", lambda *_: core.open_panel()),
                      P.MenuItem("Último aviso", lambda *_: core.last_notice()))
        self.icon = P.Icon("ganga", self._img("desligada", 0), "Ganga", menu)

        def loop(icon):
            icon.visible = True
            while True:
                core.refresh()
                time.sleep(POLL_S)
        self.icon.run(setup=loop)


def pick_backend(plat=None, importer=None):
    """macOS → rumps; Linux → pystray. Devolve (backend|None, mensagem)."""
    plat = plat or sys.platform
    try:
        if plat == "darwin":
            return RumpsBackend(), "rumps"
        return PystrayBackend(), "pystray"
    except Exception as e:
        pkg = "rumps" if plat == "darwin" else "pystray pillow"
        return None, f"falta {pkg} neste ambiente ({type(e).__name__}) — veja reference/ganga-instalar.md (ambiente isolado)"


def start_server(base):
    """`serve.py --bg` só se o painel não estiver no ar. Não liga a Ganga nem abre navegador."""
    if make_http(base)("GET", "/api/ganga/state") is not None:
        return False
    port = base.rsplit(":", 1)[-1].strip("/")
    subprocess.run([sys.executable, os.path.join(HERE, "serve.py"), "--bg", "--port", port], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=30)
    return True


def main(argv=None):
    a = argv if argv is not None else sys.argv[1:]
    base = a[a.index("--url") + 1] if "--url" in a else DEFAULT_URL
    backend, msg = pick_backend()
    if "--check" in a:
        print(f"TRAY={'ok' if backend else 'falta'}|{msg}")
        return 0 if backend else 2
    if backend is None:
        print("TRAY=falta|" + msg, file=sys.stderr)
        return 2
    if "--start-server" in a:
        start_server(base)
    core = TrayCore(base, backend)
    core.refresh()
    backend.run(core)
    return 0


if __name__ == "__main__":
    sys.exit(main())
