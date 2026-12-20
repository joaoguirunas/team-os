#!/usr/bin/env python3
"""check-readme-links.py — acha link morto nos READMEs (só links relativos; stdlib).

Confere, em README.md e README.en.md (ou nos arquivos passados):
  - [texto](caminho)        → o arquivo/pasta existe (relativo ao próprio .md)
  - [texto](caminho#ancora) → além do arquivo, a âncora existe nos títulos do alvo (.md)
  - [texto](#ancora)        → a âncora existe no próprio arquivo
Ignora http(s)://, mailto:, e blocos de código. Âncoras seguem o slug do GitHub.
Uso: python3 check-readme-links.py [arquivo.md ...]   Exit 0 ok · 1 link morto.
"""
import os, re, sys, unicodedata

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))


def slug(title):
    t = re.sub(r"[`*_~]", "", title).strip().lower()
    t = re.sub(r"<[^>]+>", "", t)
    t = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", t)
    out = []
    for ch in t:
        if ch.isalnum() or ch in "-_":
            out.append(ch)
        elif ch == " ":
            out.append("-")
        elif unicodedata.category(ch).startswith(("L", "N")):
            out.append(ch)
    return "".join(out)


def strip_code(text):
    return re.sub(r"```.*?```", "", text, flags=re.S)


_anchor_cache = {}


def anchors(path):
    if path not in _anchor_cache:
        found, seen = set(), {}
        try:
            text = strip_code(open(path, encoding="utf-8").read())
        except OSError:
            text = ""
        for m in re.finditer(r"^#{1,6}\s+(.+?)\s*#*\s*$", text, re.M):
            s = slug(m.group(1))
            n = seen.get(s, 0)
            seen[s] = n + 1
            found.add(s if n == 0 else "%s-%d" % (s, n))
        for m in re.finditer(r'<a\s+(?:name|id)="([^"]+)"', text):
            found.add(m.group(1))
        _anchor_cache[path] = found
    return _anchor_cache[path]


def check(path):
    bad = []
    text = strip_code(open(path, encoding="utf-8").read())
    text = re.sub(r"`[^`\n]*`", "", text)  # código em linha
    base = os.path.dirname(path)
    for m in re.finditer(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)", text):
        link = m.group(1)
        if re.match(r"^[a-z][a-z0-9+.-]*:", link, re.I) or link.startswith("//"):
            continue
        target, _, frag = link.partition("#")
        dest = path if target == "" else os.path.normpath(os.path.join(base, target))
        if target != "" and not os.path.exists(dest):
            bad.append((link, "arquivo não existe"))
            continue
        if frag and dest.endswith(".md") and os.path.isfile(dest):
            if slug(frag) not in anchors(dest) and frag not in anchors(dest):
                bad.append((link, "âncora não existe em %s" % os.path.relpath(dest, ROOT)))
    return bad


def main(argv):
    files = argv or [f for f in (os.path.join(ROOT, "README.md"), os.path.join(ROOT, "README.en.md")) if os.path.isfile(f)]
    total = 0
    for f in files:
        f = os.path.abspath(f)
        for link, why in check(f):
            print("LINK_MORTO %s: %s (%s)" % (os.path.relpath(f, ROOT), link, why))
            total += 1
    if total:
        print("❌ %d link(s) morto(s)" % total)
        return 1
    print("✅ nenhum link morto em %d arquivo(s)" % len(files))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
