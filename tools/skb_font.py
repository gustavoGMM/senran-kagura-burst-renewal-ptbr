#!/usr/bin/env python3
"""Fontes do SENRAN KAGURA Burst Re:Newal: binary_win_NN.bin + fontImage_win_NN.lds.

Spec: .claude/specs/fonte-acentos-skb.md. Dependência: Pillow (só para ler/compor
bitmaps; o formato em si é lido com struct).

Uso:
  skb_font.py rt  BIN LDS                    # ida e volta byte-idêntica
  skb_font.py acentos SRC_FONT_DIR OUT_DIR   # gera as 4 fontes EN com acentos + prévias
"""
import io
import os
import struct
import sys

from PIL import Image

DDS_HDR = 148
ALPHA_MIN = 16                       # limiar de "tinta"
ACENTUADAS = "áàâãçêíóôõúÁÀÂÃÇÉÊÍÓÔÕÚ"
KEY_SPLIT_LO = 0xC380                # primeira chave "latina" nova
KEY_SPLIT_HI = 0xE28000              # a partir daqui: setas, ícones, kana


def key_of(ch):
    return int.from_bytes(ch.encode("utf-8"), "big")


def f2u(f):
    return struct.unpack("<I", struct.pack("<f", f))[0]


def u2f(u):
    return struct.unpack("<f", struct.pack("<I", u))[0]


class FontError(ValueError):
    pass


class Page:
    def __init__(self, raw):
        if raw[:4] != b"DDS " or raw[84:88] != b"DX10":
            raise FontError("textura inesperada")
        self.hdr = bytearray(raw[:DDS_HDR])
        self.h, self.w = struct.unpack_from("<II", raw, 12)
        self.dxgi = struct.unpack_from("<I", raw, 128)[0]
        self.data = bytes(raw[DDS_HDR:])
        bpp = {29: 4, 98: 1}.get(self.dxgi)
        if bpp is None or len(self.data) != self.w * self.h * bpp:
            raise FontError("formato/tamanho de textura não suportado (dxgi=%r)" % self.dxgi)

    def raw(self):
        return bytes(self.hdr) + self.data

    def image(self):
        if self.dxgi == 29:
            return Image.frombytes("RGBA", (self.w, self.h), self.data)
        return Image.open(io.BytesIO(self.raw())).convert("RGBA")

    @classmethod
    def from_image(cls, template, img):
        """Página RGBA8 nova com o cabeçalho do template e altura da imagem."""
        if template.dxgi != 29:
            raise FontError("só página RGBA8 pode ser gerada")
        w, h = img.size
        hdr = bytearray(template.hdr)
        struct.pack_into("<II", hdr, 12, h, w)
        p = cls.__new__(cls)
        p.hdr, p.h, p.w, p.dxgi, p.data = hdr, h, w, 29, img.convert("RGBA").tobytes()
        return p


class Block:
    def __init__(self, first, last, recs, page):
        self.first, self.last, self.recs, self.page = first, last, recs, page


class Font:
    def __init__(self, binb, ldsb):
        P, self.h1, self.h2, total = struct.unpack_from("<4I", binb, 0)
        if 16 + 16 * P + 56 * total != len(binb):
            raise FontError("tamanho do .bin inconsistente")
        off0, P2, tot_lds, zero = struct.unpack_from("<4I", ldsb, 0)
        if P2 != P or tot_lds != len(ldsb) or zero != 0 or off0 != 16 + 4 * (P - 1):
            raise FontError("cabeçalho do .lds inconsistente")
        pages, o = [], off0
        for _ in range(P):
            h, w = struct.unpack_from("<II", ldsb, o + 12)
            dxgi = struct.unpack_from("<I", ldsb, o + 128)[0]
            n = DDS_HDR + w * h * (4 if dxgi == 29 else 1)
            pages.append(Page(ldsb[o:o + n]))
            o += n
        if o != len(ldsb):
            raise FontError("sobra de bytes no .lds")
        self.blocks = []
        base = 16 + 16 * P
        for i in range(P):
            first, last, start, count = struct.unpack_from("<4I", binb, 16 + 16 * i)
            recs = [list(struct.unpack_from("<14I", binb, base + 56 * (start + k))) for k in range(count)]
            self.blocks.append(Block(first, last, recs, pages[i]))
        starts = [struct.unpack_from("<I", binb, 16 + 16 * i + 8)[0] for i in range(P)]
        if starts != [sum(len(b.recs) for b in self.blocks[:i]) for i in range(P)]:
            raise FontError("blocos não encadeados")
        self.orig = (binb, ldsb)
        if self.pack() != (binb, ldsb):
            raise FontError("ida e volta da fonte não é byte-idêntica")

    # ------------------------------------------------------------------ pack
    def pack(self):
        P = len(self.blocks)
        total = sum(len(b.recs) for b in self.blocks)
        out = bytearray(struct.pack("<4I", P, self.h1, self.h2, total))
        start = 0
        for b in self.blocks:
            out += struct.pack("<4I", b.first, b.last, start, len(b.recs))
            start += len(b.recs)
        for b in self.blocks:
            for r in b.recs:
                out += struct.pack("<14I", *r)
        pages = [b.page.raw() for b in self.blocks]
        off0 = 16 + 4 * (P - 1)
        ends, acc = [], 0
        for p in pages[:-1]:
            acc += len(p)
            ends.append(acc)
        lds = struct.pack("<4I", off0, P, off0 + sum(len(p) for p in pages), 0)
        lds += struct.pack("<%dI" % (P - 1), *ends) + b"".join(pages)
        return bytes(out), lds

    # --------------------------------------------------------------- consulta
    def find(self, key):
        for bi, b in enumerate(self.blocks):
            for r in b.recs:
                if r[1] == key:
                    return bi, r
        return None

    def cell(self, ch):
        """(imagem RGBA da célula, registro) do glifo `ch`."""
        hit = self.find(key_of(ch))
        if not hit:
            raise FontError("glifo ausente: %r" % ch)
        bi, r = hit
        return cell_image(self.blocks[bi].page, r), r


def cell_image(page, r, _cache={}):
    k = id(page)
    if k not in _cache or _cache[k][0] is not page:
        _cache[k] = (page, page.image())
    im = _cache[k][1]
    W, H = page.w, page.h
    x0, x1 = round(u2f(r[7]) * W), round(u2f(r[8]) * W)
    y0, y1 = round(u2f(r[9]) * H), round(u2f(r[10]) * H)
    return im.crop((x0, y0, x1, y1))


def ink_bbox(im):
    return im.getchannel("A").point(lambda v: 255 if v > ALPHA_MIN else 0).getbbox()


# -------------------------------------------------------------- composição
class Marcas:
    """Marcas de acento extraídas dos glifos do próprio idioma EN."""

    def __init__(self, font):
        e, re_ = font.cell("e")
        ea, rea = font.cell("é")
        self.e_top = ink_bbox(e)[1]
        self.e_cx = sum(ink_bbox(e)[0::2]) / 2
        a = ea.crop((0, 0, ea.width, self.e_top))
        bb = ink_bbox(a)
        if not bb:
            raise FontError("marca de acento não encontrada em 'é'")
        self.acute = a.crop(bb)
        self.acute_dx = (bb[0] + bb[2]) / 2 - self.e_cx
        self.gap = self.e_top - bb[3]
        self.ah = bb[3] - bb[1]
        self.dh = u2f(rea[4]) - u2f(re_[4])          # altura extra (ex.: +6)
        self.grave = self.acute.transpose(Image.FLIP_LEFT_RIGHT)
        c, _ = font.cell("^")
        cb = ink_bbox(c)
        self.circ = c.crop((cb[0], cb[1], cb[2], cb[1] + self.ah))   # ápice do ^
        t, _ = font.cell("~")
        self.tilde = t.crop(ink_bbox(t))
        k, _ = font.cell(",")
        kb = ink_bbox(k)
        self.comma = (k.crop(kb), kb)                  # mantém posição na célula
        self.font = font


def _paste(dst, mark, cx, bottom):
    x = round(cx - mark.width / 2)
    y = bottom - mark.height
    if y < 0:
        raise FontError("acento sai da célula (y=%d)" % y)
    dst.alpha_composite(mark, (x, y))


def compor(font, marcas, ch):
    """Devolve (imagem da célula, registro novo sem uv) do glifo acentuado `ch`."""
    import unicodedata
    dec = unicodedata.normalize("NFD", ch)
    base_ch, mk = dec[0], dec[1:]
    base, brec = font.cell(base_ch)
    cell = Image.new("RGBA", base.size, (0, 0, 0, 0))
    troca_ponto = False
    if base_ch == "i" and mk == "\u0301":                # í: o acento substitui o ponto (métrica do 'i' intacta)
        b = base.copy()
        dot = b.crop((0, 0, b.width, marcas.e_top))
        bd = ink_bbox(dot)
        b.paste((0, 0, 0, 0), (0, 0, b.width, marcas.e_top))
        cell.alpha_composite(b)
        if bd:
            troca_ponto = True
            cxd = (bd[0] + bd[2]) / 2
            _paste(cell, marcas.acute, cxd + marcas.acute_dx, bd[3])
        else:
            base = b
    else:
        cell.alpha_composite(base)
    bb = ink_bbox(base)
    cx, top = (bb[0] + bb[2]) / 2, bb[1]
    bottom = top - marcas.gap
    if troca_ponto:
        pass
    elif mk == "\u0301":
        _paste(cell, marcas.acute, cx + marcas.acute_dx, bottom)
    elif mk == "̀":
        _paste(cell, marcas.grave, cx - marcas.acute_dx, bottom)
    elif mk == "̂":
        _paste(cell, marcas.circ, cx, bottom)
    elif mk == "̃":
        t = marcas.tilde
        w = max(7, min(t.width, bb[2] - bb[0] + 1))
        _paste(cell, t.resize((w, t.height), Image.LANCZOS), cx, bottom)
    elif mk == "̧":
        k, kb = marcas.comma
        cell.alpha_composite(k, (round(cx - k.width / 2), kb[1]))
    else:
        raise FontError("marca não suportada: %r" % mk)
    r = list(brec)
    r[1] = key_of(ch)
    r[2] = len(ch.encode("utf-8"))
    h_base = u2f(brec[4])
    r[4] = f2u(h_base + (0 if troca_ponto else marcas.dh))
    return cell, r


def _geometria(font):
    """(N células por página cheia, cw, ch, pitch, W) lidos da 1ª página; confere a ordem de leitura."""
    b0 = font.blocks[0]
    r0 = b0.recs[0]
    W = b0.page.w
    cw = round((u2f(r0[8]) - u2f(r0[7])) * W)
    chh = round((u2f(r0[10]) - u2f(r0[9])) * b0.page.h)
    xs = sorted({round(u2f(r[7]) * W) for r in b0.recs})
    pitch = min(c - a for a, c in zip(xs, xs[1:]))
    cols = (W - cw) // pitch + 1
    N = len(b0.recs)
    for blk in font.blocks:                       # índice -> célula: ordem de leitura, páginas cheias
        for k, r in enumerate(blk.recs):
            x, y = (k % cols) * pitch, (k // cols) * pitch
            if (round(u2f(r[7]) * W), round(u2f(r[9]) * blk.page.h)) != (x, y):
                raise FontError("layout não é linha-a-linha (bloco %d, glifo %d)" % (font.blocks.index(blk), k))
        if blk is not font.blocks[-1] and len(blk.recs) != N:
            raise FontError("bloco intermediário não está cheio")
    return N, cw, chh, pitch, W, cols


def _hdr_rgba(template, w, h):
    hdr = bytearray(template.hdr)
    struct.pack_into("<II", hdr, 12, h, w)
    struct.pack_into("<I", hdr, 128, 29)
    return hdr


def repack(font, extras=None):
    """Reempacota TODOS os glifos em páginas cheias, em ordem de chave (o jogo deriva página e célula
    da posição do glifo na lista: ver diário 2026-12-15). `extras` = {chave: (imagem, registro)}.
    Páginas BC7 viram RGBA8 (necessário porque as células mudam de posição)."""
    N, cw, chh, pitch, W, cols = _geometria(font)
    tpl = next(b.page for b in font.blocks if b.page.dxgi == 29)
    items = []
    for blk in font.blocks:
        for r in blk.recs:
            items.append((r[1], cell_image(blk.page, r), list(r)))
    for key, (img, rec) in (extras or {}).items():
        items.append((key, img, list(rec)))
    items.sort(key=lambda t: t[0])
    if len({t[0] for t in items}) != len(items):
        raise FontError("chaves duplicadas")
    blocks = []
    for p0 in range(0, len(items), N):
        grupo = items[p0:p0 + N]
        rows = -(-len(grupo) // cols)
        H = 32
        while H < rows * pitch:
            H *= 2
        if len(grupo) == N:                       # páginas cheias mantêm a altura original
            H = font.blocks[0].page.h
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        recs = []
        for k, (key, im, r) in enumerate(grupo):
            r[0] = p0 // N                            # r[0] = índice da página do glifo (descoberto 2026-12-15)
            x, y = (k % cols) * pitch, (k // cols) * pitch
            img.paste(im, (x, y))
            r[7], r[8] = f2u(x / W), f2u((x + cw) / W)
            r[9], r[10] = f2u(y / H), f2u((y + chh) / H)
            recs.append(r)
        page = Page.__new__(Page)
        page.hdr, page.w, page.h, page.dxgi, page.data = _hdr_rgba(tpl, W, H), W, H, 29, img.tobytes()
        blocks.append(Block(0, 0, recs, page))
    for i, b in enumerate(blocks):
        b.first, b.last = b.recs[0][1], b.recs[-1][1]      # limites = chaves reais do bloco
    font.blocks = blocks


def add_acentos(font, chars=ACENTUADAS):
    """Compõe os acentos e reempacota a fonte inteira. Modifica `font`; devolve as chaves novas."""
    marcas = Marcas(font)
    extras = {}
    for ch in chars:
        if not font.find(key_of(ch)):
            img, rec = compor(font, marcas, ch)
            extras[key_of(ch)] = (img, rec)
    repack(font, extras)
    return sorted(extras)


# ------------------------------------------------------------------ prévia
def previa(font, texto, escala=3):
    """Desenha `texto` em linha, só para olhar o estilo (não é o layout do jogo)."""
    cells = []
    for ch in texto:
        if ch == " ":
            cells.append((None, 8))
            continue
        c, r = font.cell(ch)
        bb = ink_bbox(c) or (0, 0, 0, 0)
        cells.append((c.crop((bb[0], 0, max(bb[2], bb[0] + 1), c.height)), 2))
    w = sum((c.width if c else 0) + g for c, g in cells) + 4
    h = max((c.height for c, _ in cells if c), default=8)
    im = Image.new("RGBA", (w, h), (40, 40, 60, 255))
    x = 2
    for c, g in cells:
        if c:
            im.alpha_composite(c, (x, 0))
            x += c.width
        x += g
    return im.resize((im.width * escala, im.height * escala), Image.NEAREST)


# --------------------------------------------------------------------- CLI
def main(argv):
    if len(argv) >= 4 and argv[1] == "rt":
        b, l = open(argv[2], "rb").read(), open(argv[3], "rb").read()
        f = Font(b, l)
        ok = f.pack() == (b, l)
        print("%s P=%d glifos=%d %s" % (os.path.basename(argv[2]), len(f.blocks),
              sum(len(x.recs) for x in f.blocks), "OK" if ok else "DIFERENTE"))
        return 0 if ok else 1
    if len(argv) >= 4 and argv[1] == "acentos":
        src, out = argv[2], argv[3]
        os.makedirs(out, exist_ok=True)
        for nm in ("00", "00a", "01", "02"):
            b = open(os.path.join(src, "binary_win_%s.bin" % nm), "rb").read()
            l = open(os.path.join(src, "fontImage_win_%s.lds" % nm), "rb").read()
            f = Font(b, l)
            novos = add_acentos(f)
            nb, nl = f.pack()
            open(os.path.join(out, "binary_win_%s.bin" % nm), "wb").write(nb)
            open(os.path.join(out, "fontImage_win_%s.lds" % nm), "wb").write(nl)
            g = Font(nb, nl)                              # relê e valida
            previa(g, "Ação não, órgão. Você é ótimo! Ênfase à vontade. Ímpar úmido ôni").save(
                os.path.join(out, "previa_%s.png" % nm))
            print("fonte %s: +%d glifos, P=%d, %d -> %d bytes (.lds)" % (nm, len(novos), len(g.blocks), len(l), len(nl)))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
