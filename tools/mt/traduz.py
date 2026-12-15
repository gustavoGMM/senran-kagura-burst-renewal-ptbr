#!/usr/bin/env python3
"""Tradução em lote EN->pt-BR (spec traducao-lote-skb.md). Rode com o python do venv do MT.
Uso: traduz.py CORPUS.jsonl SAIDA.jsonl [--modelo DIR] [--limite N]"""
import json, re, sys, time

TAG = re.compile(r"(<[^<>]*>|\[[^\[\]]*\]|[\u2460-\u2473\u25a0-\u25ff\u2190-\u21ff\u2605\u2606])")
SOFT = re.compile(r"^<w_\d+>$")
CODE = re.compile(r"%\d*[sd]")
LETRA = re.compile(r"[A-Za-z]")
SENT = re.compile(r"(?<=[.!?])\s+(?=[\"'(\[]?[A-Z])")
NORM = str.maketrans({"“": '"', "”": '"', "‘": "'", "’": "'", "–": "-", "—": "-"})


def _gloss():
    import os
    regs = []
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "glossario.tsv")
    for l in open(f, encoding="utf-8"):
        if l.strip() and not l.startswith("#"):
            a, b = l.rstrip("\n").split("\t")
            regs.append((re.compile(r"\b" + a + r"\b", re.I), b))
    return regs


GLOSS = _gloss()


def glossario(t):
    for rx, b in GLOSS:
        def sub(m, b=b):
            r = m.expand(b)
            return r[:1].upper() + r[1:] if m.group(0)[:1].isupper() else r
        t = rx.sub(sub, t)
    return t


def norm(s):
    return s.translate(NORM).replace("…", "...")


def segmentar(texto):
    """Lista de ('tag'|'txt'|'ws', str). Une trechos separados só por <w_N>/espaços."""
    partes = [p for p in TAG.split(texto) if p != ""]
    itens = []
    for p in partes:
        itens.append(("tag", p) if TAG.fullmatch(p) else ("txt", p))
    out, i = [], 0
    while i < len(itens):
        k, v = itens[i]
        if k == "txt" and LETRA.search(v):
            core, j = [v], i + 1
            softs = []
            while j < len(itens):
                k2, v2 = itens[j]
                if k2 == "tag" and SOFT.match(v2):
                    softs.append(v2); j += 1
                elif k2 == "txt" and not LETRA.search(v2) and v2.strip() == "":
                    j += 1
                elif k2 == "txt" and LETRA.search(v2) and softs and not core[-1].rstrip().endswith(("\n\n",)):
                    core.append(v2); j += 1
                else:
                    break
            if len(core) > 1:
                # junta; mantém o último <w_N> depois do texto
                out.append(("mt", " ".join(c.strip() for c in core), core[0][:len(core[0]) - len(core[0].lstrip())],
                            softs[-1] if softs else ""))
                i = j
                continue
            lead = v[:len(v) - len(v.lstrip())]
            trail = v[len(v.rstrip()):]
            out.append(("mt", " ".join(v.split()), lead, trail))
        else:
            out.append((k, v))
        i += 1
    return out


def sentencas(t):
    return [s for s in SENT.split(t) if s.strip()]


def reconstruir(segs, trad):
    r = []
    for s in segs:
        if s[0] == "mt":
            r.append(s[2] + trad[s[1]] + s[3])
        else:
            r.append(s[1])
    return "".join(r)


def assinatura(t):
    return sorted(TAG.findall(t)) , sorted(CODE.findall(t))


def main(a):
    if len(a) < 3:
        print(__doc__); return 2
    modelo = a[a.index("--modelo") + 1] if "--modelo" in a else "/home/claude/mt/ct2_enpt"
    lim = int(a[a.index("--limite") + 1]) if "--limite" in a else None
    linhas = [json.loads(l) for l in open(a[1], encoding="utf-8")][:lim]
    segs = {d["id"]: segmentar(d["text"]) for d in linhas}
    unicos = sorted({s[1] for v in segs.values() for s in v if s[0] == "mt"})
    sents = sorted({x for u in unicos for x in sentencas(u)}, key=len)
    print("textos", len(linhas), "trechos", len(unicos), "sentencas", len(sents), flush=True)
    import ctranslate2
    from transformers import AutoTokenizer
    tk = AutoTokenizer.from_pretrained("Helsinki-NLP/opus-mt-tc-big-en-pt")
    tr = ctranslate2.Translator(modelo, device="cpu", inter_threads=1, intra_threads=2, compute_type="int8")
    ts, t0, mapa = [], time.time(), {}
    B = 32
    for i in range(0, len(sents), B):
        lote = sents[i:i + B]
        toks = [tk.convert_ids_to_tokens(tk.encode(">>pob<< " + s)) for s in lote]
        res = tr.translate_batch(toks, beam_size=4, max_decoding_length=200, max_batch_size=B)
        for s, r in zip(lote, res):
            o = glossario(norm(tk.decode(tk.convert_tokens_to_ids(r.hypotheses[0]), skip_special_tokens=True)))
            if o.endswith(".") and not o.endswith("..") and not s.rstrip().endswith((".", "!", "?", ":", ")")):
                o = o[:-1]
            mapa[s] = o
        if (i // B) % 20 == 0:
            print("  %d/%d  %.0fs" % (i, len(sents), time.time() - t0), flush=True)
    trad = {u: " ".join(mapa[x] for x in sentencas(u)) for u in unicos}
    flag = 0
    with open(a[2], "w", encoding="utf-8") as f:
        for d in linhas:
            pt = reconstruir(segs[d["id"]], trad)
            fl = ""
            if assinatura(pt) != assinatura(d["text"]) and any(s[0] == "mt" for s in segs[d["id"]]):
                # soft tags podem ser fundidas de propósito: compara sem <w_N>
                f1 = lambda t: (sorted(x for x in TAG.findall(t) if not SOFT.match(x)), sorted(CODE.findall(t)))
                if f1(pt) != f1(d["text"]):
                    fl, pt = "codigos", d["text"]; flag += 1
            f.write(json.dumps({"id": d["id"], "en": d["text"], "pt": pt, "flag": fl}, ensure_ascii=False) + "\n")
    print("pronto: %d textos, %d sinalizados, %.0fs" % (len(linhas), flag, time.time() - t0))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
