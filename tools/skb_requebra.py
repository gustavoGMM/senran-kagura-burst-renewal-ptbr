#!/usr/bin/env python3
"""Requebra por largura em pixels (fonte 00). Uso: skb_requebra.py FONTDIR CORPUS_EN PT_IN PT_OUT
O limite de cada arquivo é calibrado nas próprias linhas do inglês (percentil 99 das linhas de
textos com 2+ linhas), medidas com a mesma função: erros de métrica se cancelam."""
import json, re, sys, os
sys.path.insert(0, os.path.dirname(__file__))
import skb_font as F
import skb_dicas as D

TAG = re.compile(r"(<[^>]*>|\[[▽◇]\]|[①-⑳]|ﾄ)")
ICON = re.compile(r"[①-⑳]|ﾄ")
GAP = 2


class Medidor:
    def __init__(self, font):
        self.w = {}
        for b in font.blocks:
            for r in b.recs:
                self.w[r[1]] = F.u2f(r[3])
        self.icon = self.w.get(F.key_of("W"), 17) + GAP

    def ch(self, c):
        return (self.w.get(F.key_of(c), 12) + GAP) if c != " " else 8

    def largura(self, s):
        t = 0
        for p in TAG.split(s):
            if not p:
                continue
            if ICON.fullmatch(p):
                t += self.icon
            elif TAG.fullmatch(p):
                continue
            else:
                t += sum(self.ch(c) for c in p)
        return t


def limite(med, en_textos):
    ws = []
    for t in en_textos:
        ls = t.split("\n")
        if len([l for l in ls if l.strip()]) >= 2:
            ws += [med.largura(l.strip()) for l in ls if l.strip()]
    ws.sort()
    return ws[int(len(ws) * 0.99)] if ws else 9999


def quebra_linha(med, linha, lim):
    ps = [p for p in re.split(r"(\s+)", linha)]
    palavras = [p for p in ps if p and not p.isspace()]
    out, cur = [], ""
    for w in palavras:
        cand = (cur + " " + w) if cur else w
        if cur and med.largura(cand) > lim:
            out.append(cur); cur = w
        else:
            cur = cand
    out.append(cur)
    return out


def requebra(med, en, pt, lim):
    if D.traduz_dica(en) is not None:      # dicas de botão: uma linha, como no original (o jogo ajusta)
        return pt
    ls = pt.split("\n")
    multi_en = "\n" in en.strip("\n")
    res = []
    for l in ls:
        core = l.strip()
        if not core or med.largura(core) <= lim or (not multi_en and len(core) < 40):
            res.append(l); continue
        pre = l[:len(l) - len(l.lstrip())]
        res += [pre + x if i == 0 else x for i, x in enumerate(quebra_linha(med, core, lim))]
    return "\n".join(res)


def main(a):
    fd, cen, pin, pout = a[1:5]
    f = F.Font(open(os.path.join(fd, "binary_win_00.bin"), "rb").read(), open(os.path.join(fd, "fontImage_win_00.lds"), "rb").read())
    med = Medidor(f)
    en = {json.loads(l)["id"]: json.loads(l)["text"] for l in open(cen, encoding="utf-8")}
    lim = min(limite(med, en.values()), int(os.environ.get("SKB_LIM_MAX", 99999)))   # teto: caixa das cenas (Adv) = 615
    n = tot = mx = 0
    with open(pout, "w", encoding="utf-8") as fo:
        for l in open(pin, encoding="utf-8"):
            d = json.loads(l)
            novo = requebra(med, en[d["id"]], d["text"], lim)
            n += novo != d["text"]; tot += 1
            mx = max(mx, max(med.largura(x.strip()) for x in novo.split("\n")))
            fo.write(json.dumps({"id": d["id"], "text": novo}, ensure_ascii=False) + "\n")
    print("%s limite=%d px; %d/%d requebrados; maior linha final %d" % (os.path.basename(cen), lim, n, tot, mx))


if __name__ == "__main__":
    main(sys.argv)
