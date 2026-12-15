#!/usr/bin/env python3
"""Pós-processamento: work/trad2/*.pt.jsonl -> work/trad2/*.final.jsonl
(resolve ¤, glossário, termos, correções manuais por id). A requebra roda depois (skb_requebra.py)."""
import collections, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import skb_glossario as G

W = "work/"
manual = json.load(open("tools/skb_manual_pt.json", encoding="utf-8"))
dados = {}
for f in ("EN", "EN_Sub", "EN_Adv"):
    en = {json.loads(l)["id"]: json.loads(l)["text"] for l in open(W + "corpus/%s.jsonl" % f, encoding="utf-8")}
    dados[f] = (en, [json.loads(l) for l in open(W + "trad2/%s.pt.jsonl" % f, encoding="utf-8")])
lex = G.lexico(t["text"] for _, (_, ts) in dados.items() for t in ts if "¤" not in t["text"])
pend = collections.Counter()
for f, (en, ts) in dados.items():
    with open(W + "trad2/%s.final.jsonl" % f, "w", encoding="utf-8") as fo:
        for d in ts:
            t = G.resolve_unk(d["text"], lex, pend)
            t = G.corrige(en[d["id"]], t)
            t = G.termos(t)
            t = manual.get(d["id"], t)
            fo.write(json.dumps({"id": d["id"], "text": t}, ensure_ascii=False) + "\n")
print("¤ não resolvidos:", dict(pend))
