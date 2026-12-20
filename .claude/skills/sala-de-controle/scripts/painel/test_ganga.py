#!/usr/bin/env python3
"""Testes da Ganga (sem rede, sem microfone): níveis de pedido, filtro de segredos, fila, Copiloto, arquivos.

  python3 .claude/skills/sala-de-controle/scripts/painel/test_ganga.py     → sai 0 se tudo passar
"""
import json
from datetime import datetime, timedelta
import os
import re
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
TMP = tempfile.mkdtemp(prefix="ganga-test-")
os.environ["GANGA_QDIR"] = os.path.join(TMP, "fila")
sys.path.insert(0, HERE)
import copilot  # noqa: E402
import ganga  # noqa: E402

ganga.MEM_DIR, ganga.MEM_FILE = TMP, os.path.join(TMP, "memoria.json")
ganga.PREFS_FILE = os.path.join(TMP, "prefs.json")
# NENHUMA fala real nos testes: todo som passa por Copilot._run, trocado por um gravador
SPOKEN = []                                   # argv que teriam sido tocados
copilot.Copilot._run = lambda self, argv, timeout=60: SPOKEN.append(list(argv))
FAIL = []


def check(name, cond, extra=""):
    if not cond:
        FAIL.append(name)
    print(("PASS " if cond else "FAIL ") + name + (f" — {extra}" if extra and not cond else ""))


# ---- níveis: piso duro (sem classificador) ----
for t in ["paga o boleto da Vercel", "faz um pix de 200", "roda rm -rf na pasta", "git push --force", "cola o .env no relatório",
          "troca a senha do admin"]:
    check(f"piso sensível: {t}", copilot.level(t) == "sensivel")
# ---- níveis: reserva por regex (sem classificador) ----
for t, exp in [("faz o deploy", "sensivel"), ("sobe para produção", "sensivel"), ("apaga o rascunho antigo", "sensivel"),
               ("manda o PDF no WhatsApp do Carlos", "externo"), ("manda pro Carlos o PDF", "externo"),
               ("envia o relatório por e-mail", "externo"),
               ("incluir a página exclusiva no site", "normal"), ("acelerar a produção das três páginas", "normal"),
               ("manda o Comercial revisar a proposta", "normal"), ("continua o capítulo 4", "normal")]:
    check(f"regex {exp}: {t}", copilot.level(t, "Acme | Comercial") == exp, copilot.level(t, "Acme | Comercial"))
# ---- classificador decide, piso não rebaixa ----
check("voz sem limite diário por padrão", ganga.DEFAULT_PREFS["daily_minutes"] == 0)
check("classificador decide", copilot.level("sobe o site", "", lambda t: "sensivel") == "sensivel")
check("classificador libera falso positivo", copilot.level("revisa o token de design", "", lambda t: "normal") == "normal")
check("piso vence o classificador", copilot.level("paga o boleto", "", lambda t: "normal") == "sensivel")
check("classificador fora do ar cai na regex", copilot.level("faz o deploy", "", lambda t: None) == "sensivel")

# ---- filtro de segredos ----
for t in ["postgres://user:minhasenha123@db.host/x", "STRIPE_SECRET_KEY=sk_live_abcdefghij1234", '"api_key": "abcd1234efgh5678"',
          "Authorization: Bearer abcdefghijklmnop123", "ANON_KEY=abc123def456ghi", "senha: Xy12345678",
          "sk-ant-abcdefghijklmnopqrstuv", "AIzaSyA1234567890abcdefghijklmn", "ghp_abcdefghijklmnopqrstuvwxyz0123"]:
    check(f"oculta: {t[:28]}", "[segredo oculto]" in ganga.redact(t) and "minhasenha123" not in ganga.redact(t))
for t in ["Senha: definida pelo cliente", "Token: aproximadamente 2 mil por resposta", "tokens: 1.108.751",
          "o token de design é azul-500", "a chave do sucesso é constância"]:
    check(f"não mutila: {t[:30]}", ganga.redact(t) == t, ganga.redact(t))
for f, exp in [(".env", 1), (".env.local", 1), ("env.sh", 1), ("secrets/prod.yaml", 1), ("senhas.txt", 1), ("server.pem", 1),
               ("credentials.json", 1), ("firebase-adminsdk-x.json", 1), ("design-tokens.md", 0), ("politica-de-senhas.pdf", 0),
               ("secretaria-contatos.md", 0), ("deck.key", 0), ("config.json", 0), ("proposta.pdf", 0)]:
    check(f"arquivo {'protegido' if exp else 'liberado'}: {f}", ganga.is_secret_path(f) == bool(exp))

# ---- fila: confirmações e ciclo de vida ----
P = {"name": "X | Site", "path": "/x", "sessions": []}
n = copilot.draft(P, "revisa o texto", {"sessions": []}, lambda t: "normal")
check("normal: 1 chamada envia", copilot.confirm(n["id"]).get("enviado") is True)
e = copilot.draft(P, "manda o PDF pro Carlos", {"sessions": []}, lambda t: "externo")
check("externo: 1 sim envia", copilot.confirm(e["id"]).get("enviado") is True)
s = copilot.draft(P, "publica a página nova", {"sessions": []}, lambda t: "sensivel")
r1 = copilot.confirm(s["id"])
check("sensível: 1º sim não envia", r1.get("precisa_segunda") is True and not r1.get("enviado"))
check("sensível: 2º sim envia", copilot.confirm(s["id"]).get("enviado") is True)
q = {r["id"]: r for r in copilot.read_queue(50)}
check("sensível chega aprovado, sem OK no chat", q[s["id"]].get("aprovado_pelo_usuario") is True and not q[s["id"]].get("ok_no_chat"))
d2 = copilot.draft(P, "revisa o texto", {"sessions": []}, lambda t: "normal")
check("mesmo pedido em 2 min não duplica", copilot.confirm(d2["id"]).get("duplicado") is True)
check("aprovar o que não espera OK é recusado", "error" in copilot.set_status(n["id"], "aprovado"))
copilot.append_status(e["id"], "aguardando_ok")
check("aprovar aguardando_ok", copilot.set_status(e["id"], "aprovado").get("ok") is True)
with open(copilot.QUEUE, "a", encoding="utf-8") as f:
    f.write("{quebrado\n" + json.dumps({"sem": "id"}) + "\n[1,2]\n")
check("linha estragada não derruba a fila", len(copilot.read_queue(50)) == 3)

# ---- ganga-fila --wait: anuncia uma vez só, avisa cancelamento ----
def run_wait(secs=5):
    p = subprocess.Popen([sys.executable, "-u", os.path.join(HERE, "ganga-fila.py"), "--wait"], stdout=subprocess.PIPE, text=True,
                         env=dict(os.environ))
    time.sleep(secs)
    p.terminate()
    return p.communicate()[0]

out1 = run_wait()
check("anuncia os pendentes", out1.count("PEDIDO_GANGA") == 3, out1)
out2 = run_wait(4)
check("reinício não anuncia de novo", out2.count("PEDIDO_GANGA") == 0, out2)
check("sala_listening depois do batimento", copilot.sala_listening())

# ---- Copiloto: pergunta x conclusão x erro ----
for t, exp in [("Revisei o capítulo 3. Quer que eu siga para o 4?", True), ("Fiz as 3 versões. Qual você prefere: A, B ou C?", True),
               ("Terminei o deploy do site.", False), ("Pronto, tudo certo por aqui.", False),
               ("A pauta está no painel. Preciso de 1 decisão: quantos posts por dia? - ★ **2 Reels** nas 2 primeiras semanas. "
                "- **3 Reels** desde já. Depois disso a VERA vai precisar de mais 3 respostas.", True),
               ("Pronto: o formulário envia o e-mail. Testei com 3 envios e todos chegaram.", False)]:
    check(f"pergunta={exp}: {t[:36]}", copilot.needs_reply(t) == exp)

# ---- memória: a última fala do Copiloto vira o assunto de uma resposta curta ----
_now = time.time()
_ctx = ganga.notices_context([{"spoken": True, "line": "O Livro quer saber se pode fechar o PDF?", "speak_at": _now - 20, "session": "Livro", "project": "X | Livro"},
                              {"spoken": True, "line": "A Acme terminou.", "speak_at": _now - 900, "session": "Acme", "project": "Acme"}], now=_now)
check("contexto: marca a última fala recente", "A ÚLTIMA COISA QUE VOCÊ FALOU" in _ctx and "PDF" in _ctx.split("AVISOS QUE")[0], _ctx[:200])
_old = ganga.notices_context([{"spoken": True, "line": "A Acme terminou.", "speak_at": _now - 900, "session": "Acme"}], now=_now)
check("contexto: aviso de 15 min atrás não vira 'última fala'", "A ÚLTIMA COISA" not in _old and "A Acme terminou" in _old)

# ---- fase 1: pedido escrito pelo Claude, sessão certa, assunto e glossário ----
r_, p_ = ganga.parse_order("RESUMO: Animações Three.js na Content Machine.\nPEDIDO:\n- Pipeline Kanban\n- Fábrica de Reels e carrossel")
check("pedido do Claude: separa resumo e texto", r_.startswith("Animações") and "Kanban" in p_ and "\n" in p_)
check("pedido do Claude: resposta sem PEDIDO cai fora", ganga.parse_order("não sei") == (None, None))
check("nome falado por extenso", ganga.expand_name("Mkt Ads") == "Marketing Ads")
_data = {"projects": [{"path": "/s", "name": "Acme | Site", "sessions": ["a", "b"]}],
         "sessions": [{"id": "a", "name": "Site", "project": "/s", "status": "idle", "age": 5},
                      {"id": "b", "name": "Mkt Ads", "project": "/s", "status": "idle", "age": 50}]}
_d = copilot.draft(_data["projects"][0], "Linha 1\n- item a\n- item b", _data, session_name="Marketing Ads")
check("pedido vai para a sessão citada (Marketing Ads = Mkt Ads)", _d.get("session_id") == "b", str(_d))
check("pedido mantém os tópicos", "\n- item a" in _d.get("text", ""))
_d2 = copilot.draft(_data["projects"][0], "x", _data)
check("sem sessão citada: a mais recente do projeto", _d2.get("session_id") == "a")
ganga.save_memory({"assunto": {"projeto": "Acme | Site", "sessao": "Mkt Ads", "resumo": "Animações Three.js na Content Machine"}})
ganga.save_memory({"termo": {"errado": "Akmi", "certo": "Acme"}})
_w = ganga.work_context(_data)
check("assunto atual entra no contexto da voz", "ASSUNTO ATUAL" in _w and "Marketing Ads" in _w and "Three.js" in _w, _w[:300])
check("glossário entra no contexto da voz", '"Akmi" → Acme' in _w)
check("nomes exatos das sessões, por extenso", "Marketing Ads (projeto" in _w or "Marketing Ads" in _w)
_op = ganga.order_prompt("Acme | Site", "Mkt Ads", [{"who": "eu", "text": "quero Three.js"}, {"who": "ganga", "text": "entendi"}], "animações")
check("prompt do pedido leva a conversa e o formato", "ELE: quero Three.js" in _op and "RESUMO:" in _op and "PEDIDO:" in _op)

# ---- plano 2: diário, busca, agenda, briefing, página ----
import assistente
assistente.diary_append([{"who": "eu", "text": "quero animações Three.js no site da Acme"}, {"who": "ganga", "text": "entendi"}])
check("diário guarda a conversa do dia", "Three.js" in open(os.path.join(assistente.qdir(), "diario", time.strftime("%Y-%m-%d") + ".md")).read())
_h = assistente.search_memory("three acme")
check("busca na memória acha o trecho", _h and "Three.js" in _h[0]["trecho"], str(_h))
_fut = (datetime.now() + timedelta(minutes=30)).strftime("%Y-%m-%dT%H:%M")
_a = assistente.add_item(_fut, "aprovar a capa")
check("agenda: cria lembrete", _a.get("ok") and "aprovar a capa" in _a["texto"], str(_a))
check("agenda: horário passado sem repetir é recusado", "error" in assistente.add_item("2020-01-01T09:00", "x"))
check("agenda: horário inválido é recusado", "error" in assistente.add_item("amanhã", "x"))
_r = assistente.add_item("2020-01-06T08:00", "resumo da semana", tipo="briefing", repetir="semanal")
check("agenda: repetida no passado pula para a próxima", _r.get("ok"), str(_r))
check("agenda: lista", any(i["texto"] == "aprovar a capa" for i in assistente.list_agenda()))
_past = (datetime.now() - timedelta(minutes=1)).timestamp()
_items = assistente.load_agenda(); _items[0]["quando"] = _past; assistente._save_agenda(_items)
_fired = assistente.due()
check("agenda: dispara o que venceu, uma vez", len(_fired) == 1 and _fired[0]["texto"] == "aprovar a capa" and not assistente.due())
check("agenda: cancelar pelo texto", assistente.cancel_item("resumo da semana").get("ok"))
check("agenda: pedido sem projeto é recusado", "error" in assistente.add_item(_fut, "x", tipo="pedido"))
_b = assistente.briefing({"sessions": [{"id": "1", "name": "X | Livro", "status": "busy"}, {"id": "2", "name": "X | Site", "state": "approval"}]}, [])
check("briefing: quem trabalha e quem espera", any("Livro" in x for x in _b["itens"]) and any("Site" in x for x in _b["itens"]), str(_b))
check("página: endereço local é aceito para print", assistente.page_url_ok("http://localhost:3000/") is not None)
check("página: esquema estranho é recusado", assistente.page_url_ok("file:///etc/passwd") is None and assistente.page_url_ok("javascript:alert(1)") is None)
check("leitura: endereço local é recusado", "error" in assistente.read_page("http://127.0.0.1:8787/", ganga.safe_url))
check("vídeo: reconhece YouTube", assistente.is_youtube("https://youtu.be/abc") and not assistente.is_youtube("https://vimeo.com/1"))
check("legenda vira texto sem repetição", assistente._vtt_to_text("WEBVTT\n\n00:00.000 --> 00:01.000\nOlá mundo\n\n00:01.000 --> 00:02.000\nOlá mundo\n\n00:02.000 --> 00:03.000\n<c>tudo bem</c>") == "Olá mundo tudo bem")

# ---- arquivos: achar, ler, recusar ----
proj = os.path.join(TMP, "proj")
os.makedirs(os.path.join(proj, "docs", "_lixo"))
os.makedirs(os.path.join(proj, "secrets"))
for rel, txt in [("docs/proposta-acme-v2.md", "Proposta ACME\napi_key = abcd1234efgh5678\nfim"), ("docs/_lixo/proposta-acme-v1.md", "velha"),
                 (".env", "KEY=1"), ("secrets/prod.yaml", "x: 1"), ("docs/roda.command", "echo oi")]:
    with open(os.path.join(proj, rel), "w", encoding="utf-8") as f:
        f.write(txt)
os.symlink(os.path.join(proj, "docs", "roda.command"), os.path.join(proj, "docs", "falso.pdf"))
hits = ganga.find_files(proj, "proposta acme", exts=ganga.READ_EXT)
check("acha o arquivo e ignora o lixo", [h["nome"] for h in hits] == ["proposta-acme-v2.md"], str(hits))
txt = ganga.read_file_text(proj, "docs/proposta-acme-v2.md") or ""
check("lê o texto sem o segredo", "Proposta ACME" in txt and "abcd1234" not in txt, txt)
check("não lê .env", ganga.read_file_text(proj, ".env") is None)
check("não lê pasta secrets", ganga.read_file_text(proj, "secrets/prod.yaml") is None)
check("não lê fora do projeto", ganga.read_file_text(proj, "../x.md") is None)
_popen, ganga.subprocess.Popen = ganga.subprocess.Popen, lambda *a, **k: None
check("não abre programa", ganga.open_file(proj, "docs/roda.command") is None)
check("não abre link disfarçado de PDF", ganga.open_file(proj, "docs/falso.pdf") is None)
check("abre documento", ganga.open_file(proj, "docs/proposta-acme-v2.md") is not None)
ganga.subprocess.Popen = _popen

# ---- Copiloto ativo: age sozinha no que já foi decidido, chama o usuário para decidir ----
def sess(st, tail, sid="s1", state=""):
    return {"projects": [{"path": "/p", "name": "X | Livro"}],
            "sessions": [{"id": sid, "name": "X | Livro", "project": "/p", "status": st, "state": state, "tail": tail, "goal": "escrever os capítulos"}]}

def cop(decide, **prefs):
    c = copilot.Copilot(lambda: {"on": True, "mode": "copiloto", "notify": {"wait": True, "error": True}, **prefs})
    c.decide_fn = decide
    c.said = []
    c._say = lambda text, voice, seq: c.said.append(text)
    return c

def settle(c, secs=1.5):
    time.sleep(secs)
    c.last_spoken = 0
    c._pump(c.prefs_fn())
    time.sleep(0.4)

n0 = len([r for r in copilot.read_queue(200) if r.get("auto")])
c1 = cop(lambda s, g, t: {"tipo": "continuar", "resposta": "Pode seguir para o capítulo 4.", "pergunta": ""})
c1.feed(sess("busy", "x")); c1.feed(sess("idle", "Revisei o capítulo 3. Posso seguir para o capítulo 4?")); settle(c1)
autos = [r for r in copilot.read_queue(200) if r.get("auto")]
check("continuação: responde sozinha", len(autos) == n0 + 1 and "resposta automática" in autos[0]["text"] and "Não publique" in autos[0]["text"])
check("continuação: não chama o usuário", not c1.said and any(n["kind"] == "auto" for n in c1.notices))
c2 = cop(lambda s, g, t: {"tipo": "decisao", "resposta": "", "pergunta": "Prefere o título A ou B?"})
c2.feed(sess("busy", "x", "s2")); c2.feed(sess("idle", "Fiz dois títulos. Qual você prefere, A ou B?", "s2")); settle(c2)
check("decisão: chama o usuário", len(c2.said) == 1 and len([r for r in copilot.read_queue(200) if r.get("auto")]) == n0 + 1)
c3 = cop(lambda s, g, t: {"tipo": "continuar", "resposta": "Pode publicar.", "pergunta": ""})
c3.feed(sess("busy", "x", "s3")); c3.feed(sess("idle", "Página pronta. Posso publicar no ar e fazer o deploy?", "s3")); settle(c3)
check("publicar nunca é continuação automática", len(c3.said) == 1 and not any(n["kind"] == "auto" for n in c3.notices))
c4 = cop(lambda s, g, t: {"tipo": "decisao", "resposta": "", "pergunta": "Quer revisar?"})
c4.feed(sess("busy", "x", "s4")); c4.feed(sess("idle", "Pronto: o PDF está em docs/builds e passou no QA.", "s4")); settle(c4)
check("terminou sem perguntar: silêncio", not c4.said and not c4.notices)
c4b = cop(lambda s, g, t: {"tipo": "nada", "resposta": "", "pergunta": ""})
c4b.feed(sess("busy", "x", "s4b")); c4b.prev["s:s4b"]["busy_since"] = time.time() - 300   # trabalhou 5 min
c4b.feed(sess("idle", "Pronto: o PDF está em docs/builds e passou no QA.", "s4b")); settle(c4b)
check("terminou trabalho longo: avisa e agora é falado (voz_fim)", len(c4b.notices) == 1 and c4b.notices[0]["kind"] == "done" and c4b.notices[0]["wants_voice"])
c4c = cop(lambda s, g, t: {"tipo": "nada", "resposta": "", "pergunta": ""}, notify={"done": False})
c4c.feed(sess("busy", "x", "s4c")); c4c.prev["s:s4c"]["busy_since"] = time.time() - 300
c4c.feed(sess("idle", "Pronto: o PDF está em docs/builds.", "s4c")); settle(c4c)
check("aviso de 'terminou' desligado no ⚙: nada", not c4c.said and not c4c.notices)
c4d = cop(lambda s, g, t: None)
c4d.feed(sess("busy", "x", "s4d")); c4d.feed(sess("idle", "A pauta está pronta. Preciso de 1 decisão: quantos posts por dia? - ★ 2 Reels. - 3 Reels. Depois a VERA precisa de mais 3 respostas.", "s4d")); settle(c4d)
check("sem Gemini: decisão no meio da mensagem chama o usuário", len(c4d.said) == 1)
c5 = cop(lambda s, g, t: None)
c5.feed(sess("busy", "x", "s5")); c5.feed(sess("idle", "Terminei, tudo passou sem erro.", "s5")); settle(c5)
check("sem Gemini: 'sem erro' não é erro", not c5.said and not c5.notices)
c6 = cop(lambda s, g, t: {"tipo": "continuar", "resposta": "Siga.", "pergunta": ""})
for i in range(5):
    c6.feed(sess("busy", "x", "s6")); c6.feed(sess("idle", f"Passo {i} pronto. Sigo com o próximo?", "s6")); time.sleep(0.5)
settle(c6)
check("limite de 3 ações automáticas por sessão por hora", len(c6.autos.get("s6", [])) <= 3 and len(c6.said) >= 1)
c7 = cop(lambda s, g, t: {"tipo": "decisao", "resposta": "", "pergunta": "A ou B?"})
c7.live, c7.live_at = True, time.time()
c7.feed(sess("busy", "x", "s7")); c7.feed(sess("idle", "Qual você prefere, A ou B?", "s7")); settle(c7)
held = not c7.said and len(c7.todo) == 1
c7.live = False; settle(c7, 0.2)
check("aviso durante conversa espera e depois é falado", held and len(c7.said) == 1)
c8 = cop(lambda s, g, t: {"tipo": "decisao", "resposta": "", "pergunta": "?"})
c8.feed({"sessions": [{"id": "a", "name": "A", "status": "busy", "state": "", "tail": ""}, {"id": "b", "name": "B", "status": "busy", "state": "", "tail": ""}]})
c8.feed({"sessions": [{"id": "a", "name": "A", "status": "idle", "state": "", "tail": "Qual você prefere, A ou B?"}, {"id": "b", "name": "B", "status": "idle", "state": "", "tail": "Posso mudar o preço para 99?"}]})
settle(c8); settle(c8, 0.3)
check("duas sessões ao mesmo tempo: as duas são faladas, uma por vez", len(c8.said) == 2, str(c8.said))
c9 = cop(lambda s, g, t: {"tipo": "continuar", "resposta": "Siga.", "pergunta": ""}, auto=False)
c9.feed(sess("busy", "x", "s9")); c9.feed(sess("idle", "Sigo com a página 2?", "s9")); settle(c9)
check("com 'age sozinha' desligado, pergunta ao usuário", len(c9.said) == 1 and not c9.autos)

# ---- links e vídeos ----
for u, ok in [("https://www.youtube.com/watch?v=abc123", 1), ("http://example.com/pagina", 1), ("file:///etc/passwd", 0),
              ("javascript:alert(1)", 0), ("https://localhost:8787/api", 0), ("http://127.0.0.1:8787/", 0), ("http://192.168.0.1/", 0),
              ("https://user:senha@site.com/", 0), ("https://evil.com/?k=sk-ant-abcdefghijklmnopqrstuv", 0), ("https://site.com/a b", 0),
              ("ftp://site.com/x", 0), ("https://intranet/", 0), ("https://evil.com/?" + "a" * 400, 0)]:
    check(f"link {'aceito' if ok else 'recusado'}: {u[:40]}", (ganga.safe_url(u) is not None) == bool(ok))
_popen, ganga.subprocess.Popen = ganga.subprocess.Popen, lambda *a, **k: None
check("vídeo vira busca do YouTube", (ganga.open_link(video="aula de piano 1") or "").startswith("https://www.youtube.com/results?search_query=aula+de+piano+1"))
check("vídeo com segredo é recusado", ganga.open_link(video="token=abc12345xyz") is None)
ganga.subprocess.Popen = _popen

# ---- memória ----
ganga.save_memory({"name": "Ana"})
ganga.save_memory({"fact": "prefere resumo curto"})
check("memória guarda nome e fato", ganga.user_name() == "Ana" and "prefere resumo curto" in ganga.name_rule())
ganga.save_memory({"fact": "o projeto do livro chama Atlas"})
ganga.save_memory({"forget": "a"})
check("'esquece a' não apaga tudo", len(ganga.load_memory()["facts"]) == 2)
ganga.save_memory({"forget": "livro atlas"})
check("esquece só o fato pedido", ganga.load_memory()["facts"] == ["prefere resumo curto"])
ganga.save_memory({"conversation": [{"who": "eu", "text": "como está o site?"}, {"who": "ganga", "text": "token=abc12345xyz está pronto"}]})
check("memória guarda a conversa, sem segredo", "como está o site?" in ganga.name_rule() and "abc12345xyz" not in ganga.name_rule())

# ---- menos repetição e minutos por motivo ----
ganga.save_memory({"name": "Ana"})
ganga.save_memory({"conversation": [{"who": "eu", "text": "como está o livro?"}, {"who": "ganga", "text": "Ana, o livro está no capítulo 3."}]})
rule = ganga.name_rule()
check("fala antiga dela entra sem o nome na frente", "você: o livro está no capítulo 3." in rule and "você: Ana," not in rule, rule[-300:])
check("regra do nome: no máximo uma vez", "no máximo uma vez" in rule)
ganga.save_prefs({"add_seconds": 30, "why": "palmas"})
ganga.save_prefs({"add_seconds": 12, "why": "aviso"})
uw = ganga.load_prefs()["usage_why"].get(time.strftime("%Y-%m-%d"), {})
check("minutos separados por motivo", uw.get("palmas") == 30 and uw.get("aviso") == 12, str(uw))

# ---- qual projeto ele quis dizer ----
PJ = [{"name": "0 | Centro de Treinamento (casa da Sala)", "kind": "ct", "path": "/r/0 | Centro de Treinamento", "session_names": ["CT"]},
      {"name": "0 | Centro de Treinamento", "kind": "external", "path": "/drive/0 | Centro de Treinamento"},
      {"name": "Ana Souza | Calendário", "kind": "project", "path": "/r/Ana Souza/Ana Souza | Calendário"},
      {"name": "Acme | Comercial", "kind": "project", "path": "/r/Acme/Acme | Comercial", "session_names": ["Propostas"]}]
mp = lambda q: [p["path"] for p in ganga.match_projects(q, PJ)]
check("'centro de treinamento' vai para o CT da raiz, sem perguntar", mp("centro de treinamento") == [PJ[0]["path"]], str(mp("centro de treinamento")))
check("'CT' é o Centro de Treinamento", mp("CT") == [PJ[0]["path"]], str(mp("CT")))
check("'manda pro CT instalar' acha o CT", mp("manda pro CT instalar os agentes de livro") == [PJ[0]["path"]])
check("nome idêntico da cópia fora da raiz ainda resolve pelo caminho", mp(PJ[1]["path"]) == [PJ[1]["path"]])
check("nome da sessão aberta acha o projeto", mp("propostas") == [PJ[3]["path"]])
check("nome do projeto continua valendo", mp("calendário da ana") == [PJ[2]["path"]])
check("nada citado → nada", mp("bom dia") == [])

# ================= M14 (G1): "terminou" falado sem tela aberta =================
import importlib.util  # noqa: E402
import threading  # noqa: E402
from unittest import mock  # noqa: E402

PANEL = {"on": True, "mode": "silencioso", "voz_fim": True, "done_min_busy": 30, "falas_por_hora": 12,
         "silencio_de": "", "silencio_ate": "", "silenciar_ate": 0, "notify": {"wait": True, "done": True, "error": True, "hourly": False}}
FAKE_WHICH = lambda c: "/usr/bin/" + c


def new_cop(**over):
    p = dict(PANEL, **over)
    c = copilot.Copilot(lambda: p)
    return c, p


def settle(c, t=3.0):
    t0 = time.time()
    while (c.speaking) and time.time() - t0 < t:
        time.sleep(0.02)
    time.sleep(0.05)


def data(status, tail="Terminei, está pronto.", sid="x1", name="Acme | Comercial"):
    return {"projects": [], "sessions": [{"id": sid, "name": name, "status": status, "state": "", "tail": tail}]}


with mock.patch.object(copilot.shutil, "which", FAKE_WHICH), mock.patch.object(copilot.sys, "platform", "darwin"):
    # silencioso + terminou depois de 60 s ocupada → 1 fala
    SPOKEN.clear()
    c, p = new_cop()
    c.feed(data("idle"))                         # 1ª leitura só aprende
    c.feed(data("busy"))
    c.prev["s:x1"]["busy_since"] = time.time() - 60
    c.feed(data("idle"))
    t0 = time.time()
    while not SPOKEN and time.time() - t0 < 3:
        time.sleep(0.05)
    settle(c)
    check("silencioso + done (60 s ocupada) → 1 fala", len(SPOKEN) == 1 and SPOKEN[0][0] == "say" and "terminou" in SPOKEN[0][-1], str(SPOKEN))
    check("o aviso 'done' existe e é falado", [n["kind"] for n in c.notices] == ["done"] and c.notices[0]["spoken"])

    # ocupada menos que o mínimo → nada
    SPOKEN.clear()
    c, p = new_cop()
    c.feed(data("idle")); c.feed(data("busy")); c.prev["s:x1"]["busy_since"] = time.time() - 5
    c.feed(data("idle")); time.sleep(0.3)
    check("ocupada 5 s (< 30 s) → nenhum aviso, nenhuma fala", not c.notices and not SPOKEN, str(c.notices))
    # o mínimo é configurável
    c, p = new_cop(done_min_busy=2)
    c.feed(data("idle")); c.feed(data("busy")); c.prev["s:x1"]["busy_since"] = time.time() - 5
    c.feed(data("idle")); time.sleep(0.4); settle(c)
    check("mínimo configurável (2 s): 5 s ocupada avisa", [n["kind"] for n in c.notices] == ["done"], str(c.notices))

    # voz_fim desligada → silencioso volta a ficar mudo
    SPOKEN.clear()
    c, p = new_cop(voz_fim=False)
    c.feed(data("idle")); c.feed(data("busy")); c.prev["s:x1"]["busy_since"] = time.time() - 60
    c.feed(data("idle")); time.sleep(0.3)
    check("voz_fim desligada → silencioso não fala", not SPOKEN and not c.notices, str(c.notices))

    # silencioso + pergunta → ask falado (sem Gemini, sem agir sozinha)
    SPOKEN.clear(); n_auto = len([r for r in copilot.read_queue(400) if r.get("auto")])
    c, p = new_cop()
    c.feed(data("idle", "Posso seguir com a opção B?")); c.feed(data("busy", "Posso seguir com a opção B?"))
    c.prev["s:x1"]["busy_since"] = time.time() - 40
    c.feed(data("idle", "Posso seguir com a opção B?")); time.sleep(0.4); settle(c)
    check("silencioso + pergunta → aviso 'ask' falado", [n["kind"] for n in c.notices] == ["ask"] and len(SPOKEN) == 1, f"{c.notices} {SPOKEN}")
    check("silencioso nunca cria pedido automático", len([r for r in copilot.read_queue(400) if r.get("auto")]) == n_auto)

    # aviso comum 'error'/'hourly' continua mudo no silencioso
    SPOKEN.clear()
    c, p = new_cop()
    c.notify("error", "A sessão X parou com erro.", {"session": "X"}); c._pump(p); time.sleep(0.2)
    check("silencioso: erro não é falado", not SPOKEN)

    # cota por hora
    SPOKEN.clear()
    c, p = new_cop(falas_por_hora=2)
    for i in range(4):
        c.notify("done", f"A sessão S{i} terminou.", {"session": f"S{i}", "session_id": f"s{i}", "ask": str(i)}, speak=True)
        c._pump(p); settle(c); c.last_spoken = 0
    check("cota: 4 'terminou' com limite 2/h → 2 falas", len(SPOKEN) == 2, str(len(SPOKEN)))
    SPOKEN.clear()
    c, p = new_cop(falas_por_hora=1)
    c.notify("done", "A sessão A terminou.", {"session": "A", "session_id": "a", "ask": "a"}); c._pump(p); settle(c); c.last_spoken = 0
    c.notify("lembrete", "Lembrete: ligar", {"session": "Agenda"}); c._pump(p); settle(c)
    check("cota não corta o lembrete que ele pediu", len(SPOKEN) == 2, str(SPOKEN))

    # agrupar "mais N terminaram"
    SPOKEN.clear()
    c, p = new_cop()
    for i in range(3):
        c.notify("done", f"A sessão S{i} terminou.", {"session": f"S{i}", "session_id": f"s{i}", "ask": str(i)})
    c._pump(p); settle(c)
    check("3 'terminou' juntos → 1 fala só com 'mais 2 terminaram'", len(SPOKEN) == 1 and "mais 2 terminaram" in SPOKEN[0][-1], str(SPOKEN))

    # horário de silêncio e silêncio de 1 h
    SPOKEN.clear()
    c, p = new_cop(silenciar_ate=time.time() + 3600)
    c.notify("done", "A sessão A terminou.", {"session": "A", "session_id": "a", "ask": "a"}); c._pump(p); time.sleep(0.2)
    check("silenciar 1 h → aviso não é falado (fica no chat)", not SPOKEN and len(c.notices) == 1)
    noon = time.mktime(time.strptime("2026-12-12 23:30", "%Y-%m-%d %H:%M"))
    check("horário 22:00–08:00 vale às 23:30", copilot.in_quiet_hours({"silencio_de": "22:00", "silencio_ate": "08:00"}, noon))
    check("horário 22:00–08:00 não vale ao meio-dia", not copilot.in_quiet_hours({"silencio_de": "22:00", "silencio_ate": "08:00"}, noon - 11 * 3600))
    check("sem horário → nunca em silêncio", not copilot.in_quiet_hours({}, noon))

    # uma fala por vez
    SPOKEN.clear()
    c, p = new_cop()
    c.speaking = True
    c.notify("done", "A sessão A terminou.", {"session": "A", "session_id": "a", "ask": "a"}); c._pump(p); time.sleep(0.2)
    check("já falando → _pump não inicia outra fala", not SPOKEN and len(c.todo) == 1)
    live, peak, gate = [0], [0], threading.Lock()

    def slow_run(self, argv, timeout=60):
        with gate:
            live[0] += 1; peak[0] = max(peak[0], live[0])
        time.sleep(0.15)
        with gate:
            live[0] -= 1
    with mock.patch.object(copilot.Copilot, "_run", slow_run):
        c2, _ = new_cop()
        ts = [threading.Thread(target=c2._say, args=(f"fala {i}", "Ganga", None)) for i in range(3)]
        [t.start() for t in ts]; [t.join() for t in ts]
    check("3 falas ao mesmo tempo → nunca duas tocando juntas", peak[0] == 1, f"pico {peak[0]}")

# ---- escolha da voz por sistema (mock de shutil.which) ----
def which_only(*names):
    return lambda c: "/usr/bin/" + c if c in names else None


with mock.patch.object(copilot.shutil, "which", which_only("espeak-ng")):
    check("Linux sem spd-say/say → espeak-ng", copilot.speak_cmd("oi", "Ganga", None, plat="linux") == ["espeak-ng", "--", "oi"])
with mock.patch.object(copilot.shutil, "which", which_only("spd-say", "espeak-ng")):
    check("Linux com spd-say → spd-say", copilot.speak_cmd("oi", "Ganga", None, plat="linux")[0] == "spd-say")
with mock.patch.object(copilot.shutil, "which", which_only("paplay", "espeak-ng")):
    check("Linux com WAV → paplay", copilot.speak_cmd("oi", "Ganga", "/t/a.wav", plat="linux") == ["paplay", "/t/a.wav"])
with mock.patch.object(copilot.shutil, "which", which_only()):
    check("Linux sem nenhuma voz → None (aviso só no chat)", copilot.speak_cmd("oi", "Ganga", None, plat="linux") is None)
with mock.patch.object(copilot.shutil, "which", which_only("say", "afplay")):
    check("macOS com WAV → afplay", copilot.speak_cmd("oi", "Ganga", "/t/a.wav", plat="darwin") == ["afplay", "/t/a.wav"])
    check("macOS sem WAV → say", copilot.speak_cmd("oi", "Ganga", None, plat="darwin")[0] == "say")
with mock.patch.object(copilot.shutil, "which", which_only("espeak-ng")), mock.patch.object(copilot.sys, "platform", "linux"):
    SPOKEN.clear()
    c, p = new_cop()
    c._say("A sessão A terminou.", "Ganga", None)
    check("_say no Linux sem say toca espeak-ng", SPOKEN == [["espeak-ng", "--", "A sessão A terminou."]], str(SPOKEN))

# ---- Ganga desligada = silêncio total (lembrete incluso) ----
with mock.patch.object(copilot.shutil, "which", FAKE_WHICH), mock.patch.object(copilot.sys, "platform", "darwin"):
    SPOKEN.clear()
    c, p = new_cop(on=False)
    c.notify("lembrete", "Lembrete: ligar", {"session": "Agenda"}); c._pump(p); time.sleep(0.2)
    check("desligada: lembrete não é falado", not SPOKEN and not c.todo)
# texto que começa com '-' nunca vira opção do comando
with mock.patch.object(copilot.shutil, "which", which_only("say", "spd-say", "espeak-ng")):
    check("'--' antes do texto (say/spd-say/espeak)", copilot.speak_cmd("-v x", "Ganga", None, plat="darwin")[-2:] == ["--", "-v x"]
          and copilot.speak_cmd("-v x", "Ganga", None, plat="linux")[-2:] == ["--", "-v x"])

# ---- preferências novas ----
d0 = ganga.load_prefs()
check("padrões: voz_fim ligada, mínimo 30 s", d0["voz_fim"] is True and d0["done_min_busy"] == 30 and d0["falas_por_hora"] == 12)
q = ganga.save_prefs({"voz_fim": False, "done_min_busy": 45, "falas_por_hora": 5, "silencio_de": "22:00", "silencio_ate": "08:00"})
check("⚙ grava voz_fim, mínimo, cota e horário", q["voz_fim"] is False and q["done_min_busy"] == 45 and q["falas_por_hora"] == 5 and q["silencio_de"] == "22:00")
q = ganga.save_prefs({"silencio_de": "25:99", "done_min_busy": -9, "falas_por_hora": 9999})
check("valores inválidos são limpos/limitados", q["silencio_de"] == "" and q["done_min_busy"] == 0 and q["falas_por_hora"] == 120)
q = ganga.save_prefs({"silenciar_min": 60})
check("silenciar_min=60 → silenciar_ate daqui a ~1 h", 3500 < q["silenciar_ate"] - time.time() < 3700)
q = ganga.save_prefs({"silenciar_min": 0, "voz_fim": True, "done_min_busy": 30, "falas_por_hora": 12, "silencio_de": "", "silencio_ate": ""})
check("silenciar_min=0 tira o silêncio", q["silenciar_ate"] == 0)

# ================= M15 (G2): ícone que mostra o estado =================
c, p = new_cop(on=False)
check("estado: desligada", c.state(p)["estado"] == "desligada")
p["on"] = True
check("estado: ouvindo", c.state(p)["estado"] == "ouvindo")
c.thinking = 1
check("estado: pensando", c.state(p)["estado"] == "pensando")
c.speaking = True
check("estado: falando vence pensando", c.state(p)["estado"] == "falando")
c.speaking = False; c.thinking = 0; c.speak_until = time.time() + 5
check("estado: falando pela duração estimada", c.state(p)["estado"] == "falando")
c.speak_until = 0
c.notify("done", "A sessão A terminou.", {"session": "A", "session_id": "a", "ask": "a"}, speak=False)
c.notify("ask", "A sessão B quer saber de você.", {"session": "B", "session_id": "b", "ask": "b"}, speak=False)
c.notify("auto", "agiu sozinha", {"session": "C", "session_id": "c", "ask": "c"}, speak=False)
st = c.state(p)
check("N avisos conta só o que pede o usuário (2) e traz o último", st["avisos"] == 2 and "quer saber" in st["ultimo"], str(st))
c.ack()
check("ack zera os avisos", c.state(p)["avisos"] == 0)
p["silenciar_ate"] = time.time() + 600
check("estado mostra 'silenciada'", c.state(p)["silenciada"] is True)

# ---- ícone da barra de menu com backend falso (CI sem tela) ----
spec = importlib.util.spec_from_file_location("ganga_tray", os.path.join(HERE, "ganga-tray.py"))
tray = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tray)


class FakeBackend:
    def __init__(self):
        self.states, self.notes, self.opened = [], [], []

    def set_state(self, **k):
        self.states.append(k)

    def notify(self, t, m):
        self.notes.append((t, m))

    def open_url(self, u):
        self.opened.append(u)


class FakePanel:
    """Painel falso: guarda prefs e devolve o mesmo formato do /api/ganga/state."""
    def __init__(self):
        self.on, self.calls, self.acked, self.sil = False, [], False, False
        self.estado_forcado, self.avisos = None, 0

    def __call__(self, method, path, body=None):
        self.calls.append((method, path, body))
        if method == "POST" and path == "/api/ganga":
            if "on" in (body or {}):
                self.on = body["on"]
            if (body or {}).get("silenciar_min"):
                self.sil = True
        if method == "POST" and path == "/api/ganga/state" and (body or {}).get("ack"):
            self.acked, self.avisos = True, 0
        return {"estado": self.estado_forcado or ("ouvindo" if self.on else "desligada"), "avisos": self.avisos,
                "ultimo": "A sessão A terminou." if self.avisos else "", "silenciada": self.sil}


fb, fp = FakeBackend(), FakePanel()
core = tray.TrayCore("http://127.0.0.1:8787", fb, http=fp)
core.refresh()
check("tray: desligada mostra 'Ligar a Ganga'", fb.states[-1]["estado"] == "desligada" and fb.states[-1]["toggle_label"] == "Ligar a Ganga")
core.toggle()
check("tray: ligar manda POST on=true e passa a 'ouvindo'", ("POST", "/api/ganga", {"on": True}) in fp.calls and fb.states[-1]["estado"] == "ouvindo"
      and fb.states[-1]["toggle_label"] == "Desligar a Ganga")
fp.estado_forcado = "falando"; fp.avisos = 2
core.refresh()
check("tray: 'falando' com 2 avisos vira rótulo com número", fb.states[-1]["estado"] == "falando" and fb.states[-1]["label"].endswith(" 2"), str(fb.states[-1]))
core.silence_1h()
check("tray: silenciar 1 h manda silenciar_min=60", ("POST", "/api/ganga", {"silenciar_min": 60}) in fp.calls and fb.states[-1]["silenciada"])
core.open_panel()
check("tray: abrir o painel usa a URL do painel", fb.opened == ["http://127.0.0.1:8787"])
core.last_notice()
check("tray: último aviso notifica o texto e dá ack", fb.notes and "terminou" in fb.notes[-1][1] and fp.acked)
core2 = tray.TrayCore("http://127.0.0.1:1", FakeBackend(), http=lambda *a, **k: None)
core2.refresh()
check("tray: painel fora do ar → estado 'offline', sem exceção", core2.backend.states[-1]["estado"] == "offline")
real_backend, msg = None, ""
with mock.patch.object(tray, "RumpsBackend", side_effect=ImportError("sem rumps")), mock.patch.object(tray, "PystrayBackend", side_effect=ImportError("sem pystray")):
    real_backend, msg = tray.pick_backend("darwin")
    check("tray: sem rumps → backend None + dica da doc (não quebra)", real_backend is None and "ganga-instalar.md" in msg, msg)

# ---- autostart: gera o arquivo certo, só com --yes, em pasta temporária ----
AUTO = os.path.join(HERE, "ganga-autostart.sh")
adir = os.path.join(TMP, "autostart")
r = subprocess.run(["bash", AUTO, "--install", "--dir", adir, "--python", "/opt/venv/bin/python"], capture_output=True, text=True)
check("autostart --install sem --yes só simula (sai 3, não grava)", r.returncode == 3 and "SIMULACAO=1" in r.stdout and not os.path.exists(adir), r.stdout + r.stderr)
r = subprocess.run(["bash", AUTO, "--install", "--yes", "--dir", adir, "--python", "/opt/venv/bin/python"], capture_output=True, text=True)
files = os.listdir(adir) if os.path.isdir(adir) else []
body_txt = open(os.path.join(adir, files[0]), encoding="utf-8").read() if files else ""
check("autostart --install --yes grava 1 arquivo e não ativa nada", r.returncode == 0 and len(files) == 1 and "ATIVADO=0" in r.stdout, r.stdout + r.stderr)
check("arquivo aponta para o python do ambiente e para o ganga-tray.py", "/opt/venv/bin/python" in body_txt and "ganga-tray.py" in body_txt and "--start-server" in body_txt, body_txt[:300])
if sys.platform == "darwin":
    import plistlib
    pl = plistlib.loads(body_txt.encode())
    check("macOS: plist válido, RunAtLoad, sem KeepAlive, nome genérico", pl["RunAtLoad"] is True and pl["KeepAlive"] is False and pl["Label"] == "com.teamos.ganga-tray"
          and pl["ProgramArguments"][0] == "/opt/venv/bin/python", str(pl))
else:
    check("Linux: unit com ExecStart e WantedBy", "ExecStart=" in body_txt and "WantedBy=default.target" in body_txt)
r = subprocess.run(["bash", AUTO, "--status", "--dir", adir], capture_output=True, text=True)
check("autostart --status vê o instalado", "AUTOSTART=instalado" in r.stdout, r.stdout)
r = subprocess.run(["bash", AUTO, "--remove", "--yes", "--dir", adir], capture_output=True, text=True)
check("autostart --remove --yes apaga o arquivo", r.returncode == 0 and not os.listdir(adir), r.stdout + r.stderr)
check("nenhuma fala real tocou: só o gravador viu comandos", all(isinstance(a, list) for a in SPOKEN))

# ---- G3: ouvido de fundo (áudio sintético, reconhecedor simulado, sem microfone, sem rede, sem modelo) ----
import array
import builtins
import math
import random
import threading
import urllib.request
from http.server import ThreadingHTTPServer

spec = importlib.util.spec_from_file_location("ganga_ouvido", os.path.join(HERE, "ganga-ouvido.py"))
ouv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ouv)
import ganga_mic  # noqa: E402


def pcm_voice(n=1600, amp=4000):
    return array.array("h", [int(amp * math.sin(2 * math.pi * 220 * i / 16000)) for i in range(n)]).tobytes()


def pcm_silence(n=1600):
    return bytes(2 * n)


class FakeEngine:
    """Reconhecedor simulado: devolve os eventos que o teste enfileirou, um lote por bloco de áudio."""
    def __init__(self):
        self.q, self.fed, self.resets, self.tail = [], 0, 0, []

    def say(self, *events):
        self.q.append(list(events))

    def feed(self, pcm):
        self.fed += 1
        return self.q.pop(0) if self.q else []

    def flush(self):
        t, self.tail = self.tail, []
        return t

    def reset(self):
        self.resets += 1


class Clock:
    def __init__(self):
        self.t = 1000.0

    def __call__(self):
        return self.t


def new_ear(**kw):
    clk, eng, got = Clock(), FakeEngine(), []
    ear = ouv.Ear(eng, lambda t: (got.append(t), kw.get("wait", False))[1], clk, run=lambda fn: fn())
    return ear, eng, got, clk


def run_audio(ear, clk, seconds, voice=False, speaking=False):
    for _ in range(int(seconds * 10)):
        clk.t += 0.1
        ear.feed(pcm_voice() if voice else pcm_silence(), speaking, clk.t)


# a palavra
check("palavra: 'Ganga, o que terminou?' chama e devolve o resto", ouv.wake_rest("Ganga, o que terminou?") == "o que terminou?")
check("palavra: só 'ganga' chama com resto vazio", ouv.wake_rest("ganga") == "")
check("palavra: 'então ganga me diz' acha no meio", ouv.wake_rest("então ganga me diz") == "me diz")
check("palavra: papo comum não chama", ouv.wake_rest("a manga e a granja estão caras") is None and ouv.wake_rest("vamos pra canga") is None)
check("palavra: variação 'ganja' só no começo", ouv.wake_rest("ganja o que houve") == "o que houve" and ouv.wake_rest("eu disse ganja") is None)
check("sim/não: sim curto confirma", all(ouv.yes_no(t) == "sim" for t in ["sim", "Sim, pode mandar", "pode", "manda sim", "Ganga, sim", "isso mesmo", "confirma"]))
check("sim/não: não e cancelamento recusam", all(ouv.yes_no(t) == "nao" for t in ["não", "Não pode mandar", "cancela", "deixa pra lá", "agora não"]))
check("sim/não: frase longa ou solta nunca confirma", all(ouv.yes_no(t) is None for t in ["sim mas antes me fala do projeto do livro", "o que terminou", "talvez", "", "manda o livro revisar"]))

# áudio sintético + detector simulado: a palavra abre a janela, a frase sai, o silêncio fecha
ear, eng, got, clk = new_ear()
run_audio(ear, clk, 3, voice=False)
check("ouvido: silêncio não abre janela e não manda nada", ear.state == "ouvindo" and got == [])
eng.say(("partial", "então eu estava falando de dinheiro"))
eng.say(("final", "então eu estava falando de dinheiro e de prazo"))
run_audio(ear, clk, 0.2, voice=True)
run_audio(ear, clk, 3)
check("ouvido: conversa sem a palavra é descartada (nada mandado)", ear.state == "ouvindo" and got == [])
eng.say(("partial", "ganga"))
run_audio(ear, clk, 0.1, voice=True)
check("ouvido: a palavra abre a janela", ear.state == "janela" and ear.status() == "janela")
eng.say(("final", "ganga o que terminou"))
run_audio(ear, clk, 0.1, voice=True)
run_audio(ear, clk, 0.5)
check("ouvido: ainda dentro do silêncio curto não entrega", got == [] and ear.state == "janela")
run_audio(ear, clk, 1.0)
check("ouvido: fala + silêncio entrega só o que veio depois da palavra", got == ["o que terminou"] and ear.state == "ouvindo", str(got))

ear, eng, got, clk = new_ear()
eng.say(("final", "ganga"))
run_audio(ear, clk, 0.1, voice=True)
check("ouvido: só chamar 'Ganga' abre a janela mas não manda nada", ear.state == "janela" and got == [])
run_audio(ear, clk, 8.5)
check("ouvido: ainda dentro dos ~9 s a janela segue aberta", ear.state == "janela")
run_audio(ear, clk, 1.0)
check("ouvido: silêncio por 9 s fecha a janela sem mandar nada", ear.state == "ouvindo" and got == [], f"{ear.state} {got}")
ear, eng, got, clk = new_ear()
eng.say(("final", "ganga"))
run_audio(ear, clk, 0.1, voice=True)
eng.say(("final", "abre o painel do comercial"))
run_audio(ear, clk, 0.1, voice=True)
run_audio(ear, clk, 1.2)
check("ouvido: o pedido pode vir depois da palavra, na mesma janela", got == ["abre o painel do comercial"], str(got))
ear, eng, got, clk = new_ear()
eng.say(("final", "ganga"))
run_audio(ear, clk, 0.1, voice=True)
eng.tail = [("final", "e fala rápido")]
run_audio(ear, clk, 9.2, voice=True)       # falou sem parar até estourar a janela: o que o reconhecedor guardava entra
check("ouvido: janela estourada entrega o que ainda estava no reconhecedor", got == ["e fala rápido"], str(got))

# pausa enquanto ela fala (eco)
ear, eng, got, clk = new_ear()
eng.say(("final", "ganga o que terminou"))
fed0 = eng.fed
run_audio(ear, clk, 3, voice=True, speaking=True)
check("ouvido: enquanto ela fala não escuta (o reconhecedor nem recebe áudio)", eng.fed == fed0 and got == [] and ear.state == "ouvindo")
run_audio(ear, clk, 0.3, voice=True)
check("ouvido: logo depois que ela cala ainda fica surdo um instante (eco)", eng.fed == fed0)
run_audio(ear, clk, 1.0, voice=False)
check("ouvido: depois do instante volta a escutar", eng.fed > fed0)
ear, eng, got, clk = new_ear()
eng.say(("final", "ganga"))
run_audio(ear, clk, 0.1, voice=True)
run_audio(ear, clk, 0.5, speaking=True)
check("ouvido: se ela começa a falar, a janela da palavra fecha", ear.state == "ouvindo")

# "sim": a janela do sim só abre depois da fala dela; sem resposta, nada é enviado
ear, eng, got, clk = new_ear(wait=True)
eng.say(("final", "ganga manda o livro revisar"))
run_audio(ear, clk, 0.1, voice=True)
run_audio(ear, clk, 1.2)
check("ouvido: depois de perguntar 'posso mandar?' espera o sim", ear.state == "confirmando" and got == ["manda o livro revisar"], f"{ear.state} {got}")
run_audio(ear, clk, 2, speaking=True)
eng.say(("final", "sim"))
run_audio(ear, clk, 1.0, voice=True)
run_audio(ear, clk, 1.5)
check("ouvido: o sim falado depois da pergunta chega ao diálogo sem precisar da palavra", got[-1] == "sim", str(got))
ear, eng, got, clk = new_ear(wait=True)
eng.say(("final", "ganga manda o livro revisar"))
run_audio(ear, clk, 0.1, voice=True)
run_audio(ear, clk, 1.2)
run_audio(ear, clk, 2, speaking=True)
run_audio(ear, clk, 12)
check("ouvido: sem resposta ao 'posso mandar?' a janela do sim fecha e nada mais sai", ear.state == "confirmando" or got == ["manda o livro revisar"])
check("ouvido: ... e só 1 texto foi entregue", got == ["manda o livro revisar"], str(got))


# diálogo: ação sem "sim" nunca executa
class FakeApi:
    def __init__(self, reply="Beleza, mando o pedido.\nPEDIDO: Livro :: revisar o capítulo 3", nivel="normal", on=True):
        self.reply, self.nivel, self.on = reply, nivel, on
        self.said, self.orders, self.asks, self.confirms, self.reports, self.sess = [], [], [], 0, [], 0

    def ask(self, text):
        self.asks.append(text)
        return {"text": self.reply}

    def order(self, body):
        self.orders.append(body)
        if body.get("confirm"):
            self.confirms += 1
            if self.nivel == "sensivel" and self.confirms == 1:
                return {"ok": True, "precisa_segunda": True}
            return {"ok": True, "enviado": True}
        return {"id": "d1", "project": "2 | Livro", "session": None, "nivel": self.nivel, "resumo": "revisar o capítulo 3", "text": body["text"], "sent": False, "precisa_sim": True}

    def say(self, text):
        self.said.append(text)

    def prefs(self):
        return {"on": self.on}

    def state(self):
        return {"estado": "ouvindo"}

    def mic(self, acao):
        return True

    def report(self, estado, motivo=""):
        self.reports.append((estado, motivo))


api = FakeApi()
dl = ouv.Dialog(api, lambda: 5000.0)
wait = dl.handle("manda o livro revisar o capítulo 3", 5000.0)
check("ação: pedido vira pergunta 'posso mandar?' e espera o sim", wait is True and "Posso mandar" in api.said[-1] and "Diga sim" in api.said[-1], str(api.said))
check("ação: sem o sim, nada foi confirmado (só rascunho, sem 'direto')", api.confirms == 0 and all(not o.get("direto") and not o.get("confirm") for o in api.orders), str(api.orders))
check("ação: a fala não carrega a linha PEDIDO:", all("PEDIDO:" not in s for s in api.said))
api.reply = "O comercial está calmo."
wait = dl.handle("e como está o comercial?", 5001.0)
check("ação: falar de outra coisa descarta o pedido sem enviar", api.confirms == 0 and dl.pending is None and wait is False)
n_ask = len(api.asks)
dl.handle("sim", 5002.0)
check("ação: 'sim' solto, sem pedido esperando, é só conversa (nunca confirma)", api.confirms == 0 and len(api.asks) == n_ask + 1)
api = FakeApi(); dl = ouv.Dialog(api, lambda: 5000.0)
dl.handle("manda o livro revisar", 5000.0)
dl.handle("não", 5003.0)
check("ação: 'não' cancela e nada é enviado", api.confirms == 0 and dl.pending is None and "não mandei" in api.said[-1])
api = FakeApi(); dl = ouv.Dialog(api, lambda: 5000.0)
dl.handle("manda o livro revisar", 5000.0)
dl.handle("sim", 5000.0 + ouv.PENDING_S + 5)
check("ação: 'sim' depois de 1 min não vale (pedido vencido)", api.confirms == 0)
api = FakeApi(); dl = ouv.Dialog(api, lambda: 5000.0)
dl.handle("manda o livro revisar", 5000.0)
dl.handle("sim, pode mandar", 5004.0)
check("ação: com o sim, confirma uma vez e fala que mandou", api.confirms == 1 and api.orders[-1] == {"confirm": "d1"} and "Mandei" in api.said[-1] and dl.pending is None, str(api.said))
api = FakeApi(nivel="sensivel"); dl = ouv.Dialog(api, lambda: 5000.0)
dl.handle("faz o deploy do site", 5000.0)
check("ação sensível: avisa que precisa de dois sins", "dois sins" in api.said[-1])
w1 = dl.handle("sim", 5001.0)
check("ação sensível: o 1º sim NÃO envia, pede o 2º", w1 is True and "Confirma mesmo" in api.said[-1] and dl.pending is not None)
w2 = dl.handle("sim", 5002.0)
check("ação sensível: só o 2º sim envia", w2 is False and "Mandei" in api.said[-1] and dl.pending is None and api.confirms == 2)
api = FakeApi(reply="Está tudo calmo por aqui, nada terminou agora.")
dl = ouv.Dialog(api, lambda: 5000.0)
check("conversa: resposta comum é só falada, sem pedido nem confirmação", dl.handle("o que terminou?", 5000.0) is False and api.said == ["Está tudo calmo por aqui, nada terminou agora."] and api.orders == [])
api = FakeApi(reply="Vou abrir.\nABRIR: Livro :: capa\nLINK: https://exemplo.com\nLEMBRAR: x")
dl = ouv.Dialog(api, lambda: 5000.0)
dl.handle("abre a capa", 5000.0)
check("conversa: ABRIR/LINK/LEMBRAR do chat não agem pela voz de fundo (só falam)", api.orders == [] and api.said == ["Vou abrir."], str(api.said))


class DownApi(FakeApi):
    def ask(self, text):
        return {"error": "sem_claude"}


api = DownApi(); ouv.Dialog(api, lambda: 5000.0).handle("oi", 5000.0)
check("conversa: Claude fora do ar vira fala curta, sem travar", api.said and "Claude" in api.said[-1])

# dois donos do microfone: só um ganha
clk = Clock()
arb = ganga_mic.MicArbiter(clk)
check("microfone: livre, o ouvido leva", arb.claim("ouvido") is True and arb.owner() == "ouvido")
check("microfone: com o ouvido de dono a aba NÃO leva (mas registra que quer)", arb.claim("aba") is False and arb.owner() == "ouvido")
check("microfone: o ouvido recebe NEGADO na batida seguinte e solta", arb.claim("ouvido") is False and arb.owner() is None)
check("microfone: só então a aba leva", arb.claim("aba") is True and arb.owner() == "aba")
check("microfone: com a aba de dona o ouvido não leva", arb.claim("ouvido") is False and arb.owner() == "aba")
clk.t += ganga_mic.TTL["aba"] + ganga_mic.ABA_QUER_S + 1
check("microfone: aba sumiu (fechou) → o ouvido assume", arb.claim("ouvido") is True and arb.owner() == "ouvido")
arb.release("aba")
check("microfone: soltar o que não é seu não tira o dono", arb.owner() == "ouvido")
arb.release("ouvido")
check("microfone: soltar libera", arb.owner() is None)
clk2, arb2, rnd, bad, last_true = Clock(), None, random.Random(7), [], {}
arb2 = ganga_mic.MicArbiter(clk2)
for i in range(3000):
    clk2.t += rnd.choice([0.1, 1.5, 4, 20, 80])
    who = rnd.choice(["ouvido", "aba"])
    if rnd.random() < 0.1:
        arb2.release(who); last_true.pop(who, None)
        continue
    if arb2.claim(who):
        other = "aba" if who == "ouvido" else "ouvido"
        if other in last_true and clk2.t - last_true[other] <= ganga_mic.TTL[other] and arb2.owner() == other:
            bad.append(i)
        last_true[who] = clk2.t
        last_true.pop(other, None) if arb2.owner() == who else None
        if arb2.owner() != who:
            bad.append(i)
check("microfone: 3000 pedidos aleatórios, nunca dois donos ao mesmo tempo", not bad, str(bad[:5]))
v = ganga_mic.view({"t": 100.0, "estado": "janela", "motivo": ""}, "ouvido", True, now=105.0)
check("estado do ouvido: ouvindo/janela contam como ativo e mostram o dono", v["estado"] == "janela" and v["ativo"] and v["microfone"] == "ouvido")
check("estado do ouvido: Ganga desligada = desligado", ganga_mic.view({"t": 100.0, "estado": "ouvindo"}, "ouvido", False, now=101.0)["estado"] == "desligado")
v = ganga_mic.view({"t": 100.0, "estado": "ouvindo"}, None, True, now=130.0)
check("estado do ouvido: processo mudo há 30 s = indisponível com motivo", v["estado"] == "indisponivel" and v["motivo"] and not v["ativo"])


# laço do ouvido: desligada → microfone nunca abre; sem dependência → fechado e diz o motivo
class FakeMic:
    opened = closed = 0

    def __init__(self, frames=None):
        self.frames = frames or []

    def open(self):
        FakeMic.opened += 1

    def read(self):
        f, self.frames = self.frames, []
        return f

    def close(self):
        FakeMic.closed += 1


class ArbApi(FakeApi):
    """O servidor de mentira: prefs, estado e o árbitro de microfone de verdade."""
    def __init__(self, arb, on=True, **kw):
        super().__init__(on=on, **kw)
        self.arb, self.falando = arb, False

    def mic(self, acao):
        if acao == "soltar" or not self.on:
            self.arb.release("ouvido")
            return False
        return self.arb.claim("ouvido")

    def state(self):
        return {"estado": "falando" if self.falando else "ouvindo"}


def new_runner(api, clk, frames=None, deps=lambda: []):
    FakeMic.opened = FakeMic.closed = 0
    eng = FakeEngine()
    mic = FakeMic(frames)
    r = ouv.Runner(api, lambda: mic, lambda: eng, deps, clk, run=lambda fn: fn())
    return r, mic, eng


def steps(r, clk, n, dt=0.6):
    for _ in range(n):
        clk.t += dt
        r.step()


clk = Clock()
api = ArbApi(ganga_mic.MicArbiter(clk), on=False)
r, mic, eng = new_runner(api, clk, [pcm_voice()] * 5)
steps(r, clk, 20)
check("desligada: o microfone nunca abre", FakeMic.opened == 0 and r.mic is None and api.arb.owner() is None and eng.fed == 0)
check("desligada: o ouvido diz 'desligado' ao servidor", api.reports and api.reports[-1][0] == "desligado")
clk = Clock()
api = ArbApi(ganga_mic.MicArbiter(clk), on=True)
r, mic, eng = new_runner(api, clk, [], deps=lambda: ["vosk", "modelo pt-BR"])
steps(r, clk, 10)
check("sem dependências: microfone fechado e o motivo vai para o painel", FakeMic.opened == 0 and api.reports[-1][0] == "indisponivel" and "vosk" in api.reports[-1][1] and "ganga-instalar" in api.reports[-1][1], str(api.reports[-1:]))
clk = Clock()
api = ArbApi(ganga_mic.MicArbiter(clk), on=True)
r, mic, eng = new_runner(api, clk, [pcm_silence()] * 3)
steps(r, clk, 4)
check("ligada e com dependências: abre o microfone uma vez e vira 'ouvindo'", FakeMic.opened == 1 and api.arb.owner() == "ouvido" and api.reports[-1][0] == "ouvindo", str(api.reports[-1:]))
check("ligada: o reconhecedor recebeu o áudio", eng.fed == 3)
api.falando = True
mic.frames = [pcm_voice()] * 4
fed = eng.fed
steps(r, clk, 3)
check("ela falando: o laço entrega 'pausado' e não escuta", eng.fed == fed and api.reports[-1][0] == "pausado", str(api.reports[-1:]))
api.falando = False
api.on = False
steps(r, clk, 4)
check("desligou: o microfone fecha e é solto", FakeMic.closed >= 1 and r.mic is None and api.arb.owner() is None)
import threading as _th
_gate = _th.Event()


class BlockMic(FakeMic):
    def open(self):
        _gate.wait(10)             # como o macOS esperando a permissão de microfone
        FakeMic.opened += 1


clk = Clock()
api = ArbApi(ganga_mic.MicArbiter(clk), on=True)
FakeMic.opened = FakeMic.closed = 0
_bm, _eng = BlockMic([pcm_silence()] * 3), FakeEngine()
r = ouv.Runner(api, lambda: _bm, lambda: _eng, lambda: [], clk, run=lambda fn: fn())
steps(r, clk, 12)
check("microfone travado na permissão: o ouvido avisa o motivo (não fica mudo) e não abre dois", api.reports[-1][0] == "indisponivel" and "macOS" in api.reports[-1][1] and r.mic is None, str(api.reports[-1:]))
_gate.set()
_bm.opening_done = True
import time as _t; _t.sleep(0.2)
steps(r, clk, 3)
check("permissão liberada: o ouvido abre e vira 'ouvindo'", r.mic is not None and api.reports[-1][0] == "ouvindo", str(api.reports[-1:]))
clk = Clock()
arb = ganga_mic.MicArbiter(clk)
arb.claim("aba")
api = ArbApi(arb, on=True)
r, mic, eng = new_runner(api, clk, [pcm_voice()] * 3)
steps(r, clk, 10)
check("a aba é dona: o ouvido não abre o microfone e diz por quê", FakeMic.opened == 0 and api.reports[-1][0] == "indisponivel" and "aba" in api.reports[-1][1])
clk.t += ganga_mic.TTL["aba"] + ganga_mic.ABA_QUER_S + 1
steps(r, clk, 3)
check("a aba fechou: o ouvido assume o microfone", FakeMic.opened == 1 and arb.owner() == "ouvido")
arb.claim("aba")
steps(r, clk, 3)
check("a aba voltou e pediu: o ouvido solta e fecha o microfone", r.mic is None and FakeMic.closed >= 1 and arb.owner() in (None, "aba"))
clk = Clock()
api = ArbApi(ganga_mic.MicArbiter(clk), on=True)
r, mic, eng = new_runner(api, clk, [bytes(3200)])
steps(r, clk, 2)
for _ in range(int(ouv.ALL_ZERO_S / 0.6) + 3):
    mic.frames = [bytes(3200)]
    steps(r, clk, 1)
check("microfone só com zeros por 25 s = permissão negada, o painel é avisado", api.reports[-1][0] == "indisponivel" and "permissão" in api.reports[-1][1], str(api.reports[-1:]))
clk = Clock()


class DeadApi(ArbApi):
    def prefs(self):
        return None


api = DeadApi(ganga_mic.MicArbiter(clk))
r, mic, eng = new_runner(api, clk, [pcm_silence()])
first = r.step()
for _ in range(6):
    clk.t += 5
    r.step()
check("servidor sumiu: microfone nunca abre e o processo sai depois de ~20 s", first is True and FakeMic.opened == 0 and (clk.__setattr__("t", clk.t + 5) or r.step()) is False)

# nada gravado em disco, nada de rede: durante uma conversa inteira nenhum arquivo é aberto nem escrito
opened_files = []
_real_open = builtins.open
builtins.open = lambda *a, **k: (opened_files.append(a), _real_open(*a, **k))[1]
try:
    clk = Clock()
    api = ArbApi(ganga_mic.MicArbiter(clk), on=True)
    r, mic, eng = new_runner(api, clk, [pcm_voice()] * 5)
    eng.say(("final", "ganga o que terminou"))
    steps(r, clk, 30, dt=0.2)
finally:
    builtins.open = _real_open
check("privacidade: conversa inteira sem abrir nenhum arquivo (nada gravado)", opened_files == [], str(opened_files[:3]))
src = _real_open(os.path.join(HERE, "ganga-ouvido.py"), encoding="utf-8").read()
urls = re.findall(r"https?://[^\s\"')]+", src)
check("privacidade: o ouvido só fala com 127.0.0.1 (nenhuma URL externa no código)", urls and all(u.startswith("http://127.0.0.1") for u in urls), str(urls))

# fala avulsa já conta como "falando" enquanto gera a voz (o ouvido não pode escutar esse trecho)
gate = threading.Event()
cq = copilot.Copilot(lambda: {"on": True, "mode": "silencioso", "mac_voice": "x"})
cq._say = lambda text, voice, seq: gate.wait(3)
cq.say("oi", "x")
check("fala avulsa: estado 'falando' desde o pedido, antes de tocar", cq.state({"on": True})["estado"] == "falando")
gate.set()
t0 = time.time()
while cq.saying and time.time() - t0 < 3:
    time.sleep(0.02)
check("fala avulsa: terminou, volta a 'ouvindo'", cq.state({"on": True})["estado"] == "ouvindo")

# servidor de verdade (rotas), em porta efêmera, com prefs temporárias: o ouvido não é o dono se está desligada
import serve  # noqa: E402
srv = ThreadingHTTPServer(("127.0.0.1", 0), serve.H)
srv.daemon_threads = True
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f"http://127.0.0.1:{srv.server_address[1]}"

# M21: checagem de caminho por commonpath — '/a/b-evil' não passa como dentro de '/a/b'
_d = tempfile.mkdtemp()
_b = os.path.join(_d, "b"); _e = os.path.join(_d, "b-evil")
os.makedirs(_b); os.makedirs(_e)
check("inside: arquivo dentro da base", serve.inside(os.path.join(_b, "x.md"), _b))
check("inside: a própria base", serve.inside(_b, _b))
check("inside: irmão com prefixo igual (b-evil) NÃO passa", not serve.inside(os.path.join(_e, "x.md"), _b))
check("inside: .. escapando NÃO passa", not serve.inside(os.path.join(_b, "..", "b-evil", "x.md"), _b))
os.symlink(_e, os.path.join(_b, "link"))
check("inside: symlink para fora NÃO passa", not serve.inside(os.path.join(_b, "link", "x.md"), _b))

# G1b: hook global Stop da Ganga — instala só no `on`, remove no `off`, nunca falha a sessão
_cfg = tempfile.mkdtemp()
_HK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ganga-hook.sh")
_ST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ganga-stop.sh")
_env = dict(os.environ, CLAUDE_CONFIG_DIR=_cfg)
json.dump({"theme": "auto", "hooks": {"Stop": [{"matcher": "", "hooks": [{"type": "command", "command": "echo outro"}]}]}}, open(os.path.join(_cfg, "settings.json"), "w"))
_r = subprocess.run(["bash", _HK, "on"], env=_env, capture_output=True, text=True)
_set = json.load(open(os.path.join(_cfg, "settings.json")))
_cmds = [h["command"] for g in _set["hooks"]["Stop"] for h in g["hooks"]]
check("hook: on instala o arquivo e registra Stop sem apagar o hook alheio",
      os.path.isfile(os.path.join(_cfg, "hooks", "ganga-stop.sh")) and "echo outro" in _cmds and any("ganga-stop.sh" in c for c in _cmds), _r.stdout)
subprocess.run(["bash", _HK, "on"], env=_env, capture_output=True, text=True)
_set = json.load(open(os.path.join(_cfg, "settings.json")))
check("hook: on é idempotente (1 registro)", sum("ganga-stop.sh" in h["command"] for g in _set["hooks"]["Stop"] for h in g["hooks"]) == 1)
check("hook: status=on", "GANGA_HOOK=on" in subprocess.run(["bash", _HK, "status"], env=_env, capture_output=True, text=True).stdout)
subprocess.run(["bash", _HK, "off"], env=_env, capture_output=True, text=True)
_set = json.load(open(os.path.join(_cfg, "settings.json")))
_cmds = [h["command"] for g in _set["hooks"]["Stop"] for h in g["hooks"]]
check("hook: off remove arquivo e registro, preserva o alheio",
      not os.path.exists(os.path.join(_cfg, "hooks", "ganga-stop.sh")) and _cmds == ["echo outro"], str(_cmds))
open(os.path.join(_cfg, "settings.json"), "w").write("{quebrado")
_r = subprocess.run(["bash", _HK, "on"], env=_env, capture_output=True, text=True)
check("hook: settings inválido não é tocado", "GANGA_HOOK_TODO" in _r.stdout and open(os.path.join(_cfg, "settings.json")).read() == "{quebrado")
_t0 = time.time()
_r = subprocess.run(["bash", _ST], env=dict(os.environ, GANGA_PORT="1"), input="{}", capture_output=True, text=True, timeout=10)
check("hook Stop: servidor fora -> exit 0 e rápido", _r.returncode == 0 and time.time() - _t0 < 4 and _r.stdout == "", f"rc={_r.returncode}")
serve.POKE.clear()
_r = subprocess.run(["bash", _ST], env=dict(os.environ, GANGA_PORT=str(srv.server_address[1])), input="{}", capture_output=True, text=True, timeout=10)
check("hook Stop: servidor no ar -> acorda a varredura (POKE)", _r.returncode == 0 and serve.POKE.is_set())


def call(method, path, body=None):
    req = urllib.request.Request(BASE + path, data=json.dumps(body or {}).encode() if method == "POST" else None, method=method, headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=5).read() or b"{}")


ganga.save_prefs({"on": False})
r = call("POST", "/api/ganga/mic", {"quem": "ouvido", "acao": "pedir"})
check("rota: Ganga desligada → o microfone não é dado ao ouvido", r["ok"] is False and r["dono"] is None, str(r))
check("rota: /api/ganga/state mostra o ouvido 'desligado'", call("GET", "/api/ganga/state")["ouvido"]["estado"] == "desligado")
ganga.save_prefs({"on": True})
serve.MIC.release("ouvido")
r = call("POST", "/api/ganga/mic", {"quem": "ouvido", "acao": "pedir"})
check("rota: ligada e sem aba → o ouvido leva o microfone", r["ok"] is True and r["dono"] == "ouvido", str(r))
call("POST", "/api/ganga/ouvido", {"estado": "ouvindo"})
st = call("GET", "/api/ganga/state")
check("rota: /api/ganga/state mostra 'ouvindo' e o dono do microfone", st["estado"] == "ouvindo" and st["ouvido"]["estado"] == "ouvindo" and st["ouvido"]["microfone"] == "ouvido" and st["ouvido"]["ativo"], str(st))
d1 = call("POST", "/api/ganga/diag", {"tab": "abaA", "quer": True, "mic": True, "on": True})
check("rota: aba com microfone pede e o ouvido é dono → a aba NÃO vira líder (um dono só)", d1["leader"] is False, str(d1))
r = call("POST", "/api/ganga/mic", {"quem": "ouvido", "acao": "pedir"})
check("rota: na batida seguinte o ouvido recebe NEGADO e solta", r["ok"] is False and r["dono"] is None, str(r))
d2 = call("POST", "/api/ganga/diag", {"tab": "abaA", "quer": True, "mic": True, "on": True})
check("rota: então a aba leva e vira líder", d2["leader"] is True and serve.MIC.owner() == "aba", str(d2))
check("rota: com a aba de dona o ouvido não leva", call("POST", "/api/ganga/mic", {"quem": "ouvido", "acao": "pedir"})["ok"] is False)
serve.MIC.release("aba"); serve.MIC.release("ouvido"); serve.MIC.aba_quis = 0.0
d3 = call("POST", "/api/ganga/diag", {"tab": "abaB", "quer": True, "mic": True, "on": True, "wake": {"state": "ouvindo", "erro": "language-not-supported", "local": False}})
check("rota: aba surda (reconhecimento sem suporte) não prende o microfone", d3["leader"] is False and serve.MIC.owner() is None, str(d3))
check("rota: com a aba surda o ouvido leva o microfone", call("POST", "/api/ganga/mic", {"quem": "ouvido", "acao": "pedir"})["ok"] is True)
ganga.save_prefs({"on": False})
check("rota: desligar tira o pedido do ouvido na hora", call("POST", "/api/ganga/mic", {"quem": "ouvido", "acao": "pedir"})["ok"] is False)
srv.shutdown()
serve.MIC.release("aba"); serve.MIC.release("ouvido")
check("ouvido: --check sem dependências diz o que falta e não abre microfone", subprocess.run([sys.executable, os.path.join(HERE, "ganga-ouvido.py"), "--check"], capture_output=True, text=True).stdout.startswith(("OUVIDO=ok", "OUVIDO=falta|")))

# ---- ativação nunca abre a tela cheia (single) da Ganga: ela responde encolhida; a tela só abre por clique ----
_js = open(os.path.join(HERE, "ganga.js"), encoding="utf-8").read()
_calls = [m.start() for m in re.finditer(r"(?<![\w.])open\(\)", _js)]
_ctx = [_js[max(0, p - 60):p] for p in _calls]
check("single: só o clique no botão chama open() (palavra, palmas, atalho, aviso e #ganga ficam encolhidos)", len(_calls) == 1 and "btn.onclick" not in _js[_calls[0]:_calls[0]] and "G.on = " not in _ctx[0] and _js.rfind("btn.onclick", 0, _calls[0]) > _js.rfind("\n", 0, _calls[0]) - 200, str(_ctx))
check("single: palavra de ativação usa o modo encolhido", re.search(r"stopWake\(\);\s*quiet\(\);\s*G\.flash", _js) is not None)
check("single: palmas e atalho usam o modo encolhido", "quiet(); G.flash && G.flash(); startLive(false, null, 'palmas')" in _js and "quiet(); G.flash && G.flash(); if (!G.live) startLive(false, null, 'atalho')" in _js)
check("single: o botão mostra ouvindo/falando enquanto encolhido", "classList.toggle('listen'" in _js and ".g-btn.listen" in open(os.path.join(HERE, "ganga.css"), encoding="utf-8").read())
_sv = open(os.path.join(HERE, "serve.py"), encoding="utf-8").read() + open(os.path.join(HERE, "ganga-ouvido.py"), encoding="utf-8").read()
check("single: nenhum processo abre o navegador numa rota/hash da tela cheia", "#ganga" not in _sv and "webbrowser" not in _sv)

# ---- encolhida a Ganga FALA os avisos e responde à palavra (rodada 4): o caminho de fala não depende de open()/G.open ----
def _corpo(nome):
    i = _js.index(nome); return _js[i:i + 2600]
_poll = _js[_js.index("let noticeSeq = null;"):_js.index("const pendingVoice = new Set()")]
check("encolhida: o laço de avisos (2 s) não depende da tela cheia aberta", "G.open" not in _poll and "open()" not in _poll and "callOrTalk(" in _poll)
check("encolhida: callOrTalk/talkWhen/listenReply/showNotice não exigem G.open", all("G.open" not in _corpo(n) for n in ("async function callOrTalk", "async function talkWhen", "function listenReply", "function showNotice")))
check("encolhida: quiet() não abre a tela e não bloqueia a fala (sem return/throw, sem hud.show)", re.search(r"const quiet = \(\) => \{[^}]*\}", _js).group(0).count("show") == 0 and "G.open = true" not in re.search(r"const quiet = \(\) => \{[^}]*\}", _js).group(0))
check("encolhida: a palavra 'Ganga' abre a conversa por voz sem tela cheia (quiet + startLive 'palavra')", re.search(r"quiet\(\);\s*G\.flash && G\.flash\(\);\s*startLive\(false, rest\.length > 2 \? rest : null, 'palavra'\)", _js) is not None)
check("encolhida: o fim da fala volta o botão a dormir mesmo com a tela fechada (reset antes do 'return' de G.open)", _js.index("G.orb === 'speak' && now > G.speakUntil") < _js.index("if (!G.open) return;\n    const dt"))
check("versão da aba subiu (diz se recarregou)", "GANGA_VER = 'fases2a5-9'" in _js)
SPOKEN.clear()
with mock.patch.object(copilot.shutil, "which", FAKE_WHICH), mock.patch.object(copilot.sys, "platform", "darwin"):
    c, p = new_cop()
    c.panel_at = 0.0; c.live = False             # nenhuma aba aberta/consultando: o servidor fala sozinho
    c.feed(data("idle")); c.feed(data("busy")); c.prev["s:x1"]["busy_since"] = time.time() - 90; c.feed(data("idle"))
    t0 = time.time()
    while not SPOKEN and time.time() - t0 < 3:
        time.sleep(0.05)
    settle(c)
    check("servidor: aviso de fim de tarefa é falado sem a aba ter a tela cheia nem consultar", len(SPOKEN) == 1 and c.notices and c.notices[0]["spoken"] and c.notices[0].get("speak_at"), str(c.notices))

# ---- despacho: nome curto exato vence; ninguém diz "mandei" antes do envio; pergunta antes de confirmar ----
_projs = [{"name": "Acme | Calendário", "path": "/r/a", "session_names": ["Calendário"]},
          {"name": "Acme | Marketing", "path": "/r/b", "session_names": ["Calendário", "Gravação"]}]
_h = ganga.match_projects("Calendário", _projs)
check("despacho: nome curto exato do projeto vence sessão homônima em outro projeto", [p["name"] for p in _h] == ["Acme | Calendário"], str(_h))
_projs2 = [{"name": "Acme | Calendário", "path": "/r/a"}, {"name": "Beta | Calendário", "path": "/r/c"}]
check("despacho: empate real (dois projetos com o mesmo nome curto) continua perguntando", len(ganga.match_projects("Calendário", _projs2)) == 2)
check("despacho: busca por sessão sem projeto de mesmo nome ainda funciona", [p["name"] for p in ganga.match_projects("Gravação", _projs)] == ["Acme | Marketing"])
check("despacho: prompt proíbe 'mandei' antes do envio e manda perguntar antes de confirmar", "NUNCA diga \"mandei\"" in open(os.path.join(HERE, "ganga.py"), encoding="utf-8").read() and "ANTES de qualquer \"posso mandar?\"" in open(os.path.join(HERE, "ganga.py"), encoding="utf-8").read())
check("despacho: erro/opcoes do pedido volta com instrução de não dizer que mandou", "NÃO saiu nada: não diga que mandou" in _js)

print(f"\n{'OK' if not FAIL else 'FALHOU'}: {len(FAIL)} falha(s)")
sys.exit(1 if FAIL else 0)
