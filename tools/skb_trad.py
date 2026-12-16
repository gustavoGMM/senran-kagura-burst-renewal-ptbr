#!/usr/bin/env python3
"""Tradução em lote EN -> pt-BR (ADR-001). Roda no venv de MT.

  skb_trad.py CORPUS.jsonl SAIDA.jsonl [--limit N]

Entrada: linhas {"id","text"} (saída de skb_cat dump). Saída: mesmas ids com o texto em pt-BR
e um relatório de problemas em SAIDA.jsonl.problemas. Tags e códigos de controle são
preservados; só o texto entre eles é traduzido. Quebras de linha de frases partidas são
removidas aqui (a requebra por largura de pixel é um passo posterior).
"""
import json, os, re, sys, time

TAG = re.compile(r"(<[^>]*>|\[[▽◇]\]|[①-⑳]|ﾄ)")
INLINE = re.compile(r"%\d*[sd]")
FIM = re.compile(r"[.!?…~][\"”)」']*$|[」]$")
SENT = re.compile(r"(?<=[.!?…])\s+(?=[A-Z\"“'\[(])")
LATIN = re.compile(r"[A-Za-z]{2}")
MODEL = "Helsinki-NLP/opus-mt-tc-big-en-pt"


def pecas(text):
    """Lista de ('tag'|'txt', str). Junta texto partido por <w_N> no meio de frase."""
    ps = [p for p in TAG.split(text) if p != ""]
    out = []
    i = 0
    while i < len(ps):
        p = ps[i]
        if TAG.fullmatch(p):
            out.append(["tag", p]); i += 1; continue
        out.append(["txt", p]); i += 1
    # une txt <w_N> txt quando o primeiro não termina frase
    j = 0
    res = []
    while j < len(out):
        k, s = out[j]
        if (k == "txt" and j + 2 < len(out) and out[j + 1][0] == "tag" and out[j + 1][1].startswith("<w_")
                and out[j + 2][0] == "txt" and s.strip() and not FIM.search(s.strip())
                and LATIN.search(s) and LATIN.search(out[j + 2][1])):
            res.append(["txt", s.rstrip() + " " + out[j + 2][1].lstrip()])
            res.append(["tag", out[j + 1][1]])
            j += 3
            continue
        res.append([k, s]); j += 1
    return res


def nucleo(s):
    """(prefixo de espaços, núcleo, sufixo de espaços) de um trecho de texto."""
    m = re.match(r"^(\s*)(.*?)(\s*)$", s, re.S)
    return m.group(1), m.group(2), m.group(3)


FIM_FRASE = re.compile(r"[.!?…:][\"”')」*]*$|[」」)]$")
SEPARADOR = re.compile(r"^[\s\-=＝_*~#]{4,}$")
ITEM = re.compile(r"^(?:[-•・*]|[A-ZÀ-Ú]{1,2}:|\d+[.)])\s")


def paragrafos(core):
    """Quebras duras do original (texto quebrado à mão em ~75 colunas) não são fim de frase.
    -> lista de ("u", texto a traduzir) e ("s", literal: separadores/quebras). Duas linhas seguidas
    (sem linha em branco) se unem se a anterior não fecha frase ou a próxima começa em minúscula;
    itens de lista (-, Q:, A:, 1.), separadores (-----, ＝＝＝) e linhas em branco quebram."""
    out, brancas = [], 0
    for l in core.split("\n"):
        t = l.strip()
        if not t:
            brancas += 1
            continue
        if not out:
            out.append(("s" if SEPARADOR.match(t) else "u", t)); brancas = 0
            continue
        ultimo = out[-1]
        if (ultimo[0] == "u" and brancas == 0 and not SEPARADOR.match(t) and not ITEM.match(t)
                and (not FIM_FRASE.search(ultimo[1]) or t[0].islower())):
            ult = ultimo[1]
            out[-1] = ("u", ult + t if re.search(r"[A-Za-z]-$", ult) else ult + " " + t)   # "state-" + "sanctioned"
        else:
            out.append(("s", "\n" * (brancas + 1)))
            out.append(("s" if SEPARADOR.match(t) else "u", t))
        brancas = 0
    return out


def borda(en, pt):
    """Reaplica reticências iniciais e pontuação final do original (o modelo costuma perdê-las)."""
    m = re.match(r"^(\.{2,}|…)\s*", en)
    if m and not re.match(r"^(\.{2,}|…)", pt):
        pt = m.group(1) + pt
    fe = re.search(r"([.!?…]+)[\"”')」]*$", en)
    fp = re.search(r"([.!?…]+)([\"”')」]*)$", pt)
    if fe:
        if fp and fp.group(1) != fe.group(1):
            pt = pt[:fp.start(1)] + fe.group(1) + fp.group(2)
        elif not fp:
            pt = pt + fe.group(1)
    return pt


def sentencas(u):
    return [x for x in SENT.split(u) if x.strip()]


def preparar(text):
    """-> (peças, lista de unidades a traduzir). Cada peça txt guarda (pre, [idx unidades], sep, suf)."""
    unidades, ps = [], []
    for k, s in pecas(text):
        if k == "tag" or not LATIN.search(s):
            ps.append((k, s, None)); continue
        pre, core, suf = nucleo(s)
        idx = []
        for kk, u in paragrafos(core):
            if kk == "u" and LATIN.search(u):
                m = re.match(r"^([QA]): (.*)$", u, re.S)
                if m:
                    idx.append(("P: " if m.group(1) == "Q" else "R: ", len(unidades))); unidades.append(m.group(2))
                else:
                    idx.append(len(unidades)); unidades.append(u)
            else:
                idx.append(u)
        ps.append((k, s, (pre, idx, "", suf)))
    return ps, unidades


def montar(ps, trad):
    out = []
    for k, s, info in ps:
        if info is None:
            out.append(s); continue
        pre, idx, sep, suf = info
        out.append(pre + sep.join((i[0] + trad[i[1]]) if isinstance(i, tuple) else (trad[i] if isinstance(i, int) else i) for i in idx) + suf)
    return "".join(out)


def contagem(s):
    return sorted(INLINE.findall(s)) + sorted(TAG.findall(s))


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    lim = int(argv[argv.index("--limit") + 1]) if "--limit" in argv else None
    ent, sai = args[0], args[1]
    regs = [json.loads(l) for l in open(ent, encoding="utf-8")]
    regs = [r for r in regs if LATIN.search(r["text"])]
    if lim:
        regs = regs[:lim]
    prep = {r["id"]: preparar(r["text"]) for r in regs}
    unicas = {}
    for ps, us in prep.values():
        for u in us:
            for s in sentencas(u):
                unicas[s] = None
    print("textos %d, sentenças únicas %d" % (len(regs), len(unicas)), flush=True)

    import ctranslate2
    from transformers import AutoTokenizer
    tk = AutoTokenizer.from_pretrained(MODEL)
    here = os.environ.get("SKB_CT2", "ct2_enpt")
    tr = ctranslate2.Translator(here, device="cpu", inter_threads=1, intra_threads=2, compute_type="int8")
    ss = sorted(unicas, key=len)
    t0 = time.time()
    B = 32
    for i in range(0, len(ss), B):
        lote = ss[i:i + B]
        toks = [tk.convert_ids_to_tokens(tk.encode(">>pob<< " + s)) for s in lote]
        res = tr.translate_batch(toks, beam_size=4, max_decoding_length=256, repetition_penalty=1.1)
        for s, r in zip(lote, res):
            raw = tk.decode(tk.convert_tokens_to_ids(r.hypotheses[0]), skip_special_tokens=False)
            raw = raw.replace("</s>", "").replace("<pad>", "").replace("<unk>", "¤")
            raw = re.sub(r"¤\s+", "¤", raw)       # vocabulário não tem À Â Ã Ê Í Ó Ô Õ Ú Ç maiúsculos
            unicas[s] = borda(s, raw.strip())
        if (i // B) % 20 == 0:
            print("%d/%d %.0fs" % (i, len(ss), time.time() - t0), flush=True)

    probs = []
    with open(sai, "w", encoding="utf-8") as fo:
        for r in regs:
            ps, us = prep[r["id"]]
            trad = [" ".join(unicas[s] for s in sentencas(u)) for u in us]
            pt = montar(ps, trad)
            if contagem(pt) != contagem(r["text"]):
                probs.append({"id": r["id"], "motivo": "códigos/tags diferentes", "en": r["text"], "pt": pt})
            fo.write(json.dumps({"id": r["id"], "text": pt}, ensure_ascii=False) + "\n")
    with open(sai + ".problemas", "w", encoding="utf-8") as fp:
        for p in probs:
            fp.write(json.dumps(p, ensure_ascii=False) + "\n")
    print("ok: %d textos, %d com problema de códigos, %.0fs" % (len(regs), len(probs), time.time() - t0))


if __name__ == "__main__":
    main(sys.argv)
