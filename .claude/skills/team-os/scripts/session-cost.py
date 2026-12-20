#!/usr/bin/env python3
"""session-cost.py — custo visivel: le os .jsonl do Claude Code (so local, sem rede) e resume
contexto atual, compactacoes, turnos >200k, spawns de subagente por modelo, tokens e US$ ESTIMADO.

Uso: python3 -I session-cost.py [--project <pasta>] [--session <id>] [--days N] [--json]
  --project  pasta do projeto (default: pwd)      --session  id da sessao (default: todas no periodo)
  --days     janela em dias (default 7)           --json     saida JSON em vez de KEY=valor
Formato desconhecido/ilegivel -> COST_STATUS=UNAVAILABLE e exit 0 (nunca derruba quem chama).
Precos: ../reference/precos-modelos.json (estimativa; editavel).
"""
import glob, json, os, re, sys, time

HOME = os.environ.get("HOME") or os.path.expanduser("~")
HERE = os.path.dirname(os.path.abspath(__file__))
PRICES = os.path.join(HERE, "..", "reference", "precos-modelos.json")
DEFAULT_PRICES = {"opus": (5, 6.25, 0.5, 25), "sonnet": (3, 3.75, 0.3, 15), "haiku": (1, 1.25, 0.1, 5)}


def slug(path):
    return re.sub(r"[^A-Za-z0-9]", "-", os.path.abspath(path))


def load_prices():
    p = dict(DEFAULT_PRICES)
    try:
        with open(PRICES) as f:
            for k, v in json.load(f)["modelos"].items():
                p[k] = (v["input"], v["cache_write"], v["cache_read"], v["output"])
    except Exception:
        pass
    return p


def fam(model):
    m = (model or "").lower()
    for k in ("opus", "sonnet", "haiku"):
        if k in m:
            return k
    return "other"


def args():
    a = {"project": os.getcwd(), "session": None, "days": 7, "json": False}
    it = iter(sys.argv[1:])
    for x in it:
        if x == "--json":
            a["json"] = True
        elif x in ("--project", "--session", "--days"):
            v = next(it, None)
            if v is None:
                sys.exit("erro: %s precisa de valor" % x)
            a[x[2:]] = int(v) if x == "--days" and v.isdigit() else v
        else:
            sys.exit("uso: session-cost.py [--project <pasta>] [--session <id>] [--days N] [--json]")
    if not isinstance(a["days"], int):
        sys.exit("erro: --days precisa ser numero")
    return a


def analyze(a):
    pdir = os.path.join(HOME, ".claude", "projects", slug(a["project"]))
    if not os.path.isdir(pdir):
        return None
    cut = time.time() - a["days"] * 86400
    prices = load_prices()
    files = glob.glob(pdir + "/*.jsonl") + glob.glob(pdir + "/*/subagents/*.jsonl")
    seen = set()
    tot = {"input": 0, "cache_write": 0, "cache_read": 0, "output": 0}
    usd = 0.0
    turns = big = comp = 0
    spawns = {}
    unknown = {}
    sessions = {}  # sid -> (last_ts, last_ctx)
    nrec = 0
    for f in files:
        rel = os.path.relpath(f, pdir).split(os.sep)
        sub = len(rel) > 1
        sid = rel[0] if sub else rel[0][:-6]
        if a["session"] and sid != a["session"]:
            continue
        try:
            if os.path.getmtime(f) < cut:
                continue
            fh = open(f, errors="ignore")
        except OSError:
            continue
        nb = ns = 0
        last_model = None
        with fh:
            for line in fh:
                try:
                    d = json.loads(line)
                except ValueError:
                    continue
                if not isinstance(d, dict):
                    continue
                if d.get("subtype") == "compact_boundary":
                    nb += 1
                elif d.get("isCompactSummary"):
                    ns += 1
                m = d.get("message")
                if not isinstance(m, dict) or m.get("role") != "assistant":
                    continue
                u = m.get("usage")
                if not isinstance(u, dict) or m.get("model") == "<synthetic>":
                    continue
                k = m.get("id") or d.get("uuid")
                if k is None or k in seen:
                    continue
                seen.add(k)
                nrec += 1
                v = (u.get("input_tokens") or 0, u.get("cache_creation_input_tokens") or 0,
                     u.get("cache_read_input_tokens") or 0, u.get("output_tokens") or 0)
                for n, x in zip(("input", "cache_write", "cache_read", "output"), v):
                    tot[n] += x
                f_ = fam(m.get("model"))
                last_model = f_
                p = prices.get(f_)
                if p:
                    usd += sum(x * y for x, y in zip(v, p)) / 1e6
                else:
                    mn = str(m.get("model") or "?")
                    unknown[mn] = unknown.get(mn, 0) + sum(v)
                turns += 1
                if not sub:
                    ctx = v[0] + v[1] + v[2]
                    if ctx > 200000:
                        big += 1
                    ts = d.get("timestamp") or ""
                    if sid not in sessions or ts >= sessions[sid][0]:
                        sessions[sid] = (ts, ctx)
        if not sub:
            comp += nb if nb else ns
        elif last_model:
            spawns[last_model] = spawns.get(last_model, 0) + 1
    ctx = max(sessions.values())[1] if sessions else 0
    return {"turns": turns, "ctx": ctx, "compactions": comp, "turns_over_200k": big,
            "spawns": spawns, "tokens": tot, "unknown": unknown, "usd": round(usd, 2), "sessions": len(sessions)}


def main():
    a = args()
    try:
        r = analyze(a)
    except Exception:
        r = None
    if r is None or r["turns"] == 0:
        st = "UNAVAILABLE" if r is None else "EMPTY"
        msg = "custo indisponivel (nao achei transcritos deste projeto)" if r is None else \
            "sem uso registrado neste periodo"
        if a["json"]:
            print(json.dumps({"status": st, "resumo": msg}))
        else:
            print("COST_STATUS=%s\nCOST_SUMMARY=%s" % (st, msg))
        return
    sp = r["spawns"]
    nsp, nop = sum(sp.values()), sp.get("opus", 0)
    t = r["tokens"]
    lines = [
        "Contexto atual: %s tokens; %d compactacoes; %d turnos acima de 200k." % (
            format(r["ctx"], ","), r["compactions"], r["turns_over_200k"]),
        "Subagentes: %d (%d em Opus)." % (nsp, nop),
        "Tokens: entrada %s, cache escrito %s, cache lido %s, saida %s." % tuple(
            format(t[k], ",") for k in ("input", "cache_write", "cache_read", "output")),
        "Custo ESTIMADO: US$ %.2f nos ultimos %d dias (estimativa; assinatura nao cobra por token)." % (
            r["usd"], a["days"]),
    ]
    if r["unknown"]:
        lines.append("AVISO: modelo sem preco (%s): o custo acima NAO inclui esses tokens." % ", ".join(sorted(r["unknown"])))
    if a["json"]:
        r.update({"status": "OK", "days": a["days"], "resumo": lines})
        print(json.dumps(r, ensure_ascii=False))
        return
    print("COST_STATUS=OK")
    print("COST_DAYS=%d" % a["days"])
    print("COST_SESSIONS=%d" % r["sessions"])
    print("COST_TURNS=%d" % r["turns"])
    print("COST_CONTEXT_NOW=%d" % r["ctx"])
    print("COST_COMPACTIONS=%d" % r["compactions"])
    print("COST_TURNS_OVER_200K=%d" % r["turns_over_200k"])
    print("COST_SPAWNS=%d" % nsp)
    print("COST_SPAWNS_OPUS=%d" % nop)
    for k in ("input", "cache_write", "cache_read", "output"):
        print("COST_TOKENS_%s=%d" % (k.upper(), t[k]))
    print("COST_USD_ESTIMATE=%.2f" % r["usd"])
    print("COST_SUMMARY=" + " | ".join(lines[:1] + lines[1:2] + lines[3:]))
    for mn in sorted(r["unknown"]):
        print("MODEL_UNKNOWN=%s|tokens=%d|custo_nao_contado" % (mn, r["unknown"][mn]))
    for l in lines:
        print(l)


if __name__ == "__main__":
    main()
