#!/usr/bin/env python3
"""Texturas de UI do SKB (Ui/*.cat): containers .cat aninhados com DDS (DXT1/3/5/BC) nas folhas.

  skb_ui.py ls  CAT              # lista caminhos e formatos
  skb_ui.py png CAT OUTDIR       # exporta cada textura como PNG (caminho no nome)
"""
import io, os, struct, sys
sys.path.insert(0, os.path.dirname(__file__))
import skb_cat as C
from PIL import Image


def e_cat(b):
    return len(b) > 0x40 and struct.unpack_from("<2I", b, 0) == (1, 1)


def varre(raw, caminho=()):
    """Gera (caminho, bytes_da_folha, deslocamento_do_DDS) para cada textura."""
    try:
        cat = C.Cat(raw)
    except Exception:
        return
    for i, m in enumerate(cat.members):
        if e_cat(m):
            yield from varre(m, caminho + (i,))
        else:
            k = m.find(b"DDS ", 0, 4096)
            if k >= 0:
                yield caminho + (i,), m, k


def info(dds):
    h, w = struct.unpack_from("<II", dds, 12)
    fcc = dds[84:88]
    return w, h, fcc.decode("latin1"), (struct.unpack_from("<I", dds, 128)[0] if fcc == b"DX10" else 0)


def png(dds):
    return Image.open(io.BytesIO(dds)).convert("RGBA")


def pacote(folha):
    """Folha = [tam_cabeçalho, n, total] + n deslocamentos; devolve [(ini, fim)] relativos à folha."""
    hs, n, total = struct.unpack_from("<3I", folha, 0)
    offs = struct.unpack_from("<%dI" % n, folha, 12)
    if hs != 12 + 4 * n or total != len(folha):
        return None
    fim = [hs + o for o in offs[1:]] + [total]
    return [(hs + o, e) for o, e in zip(offs, fim)]


def texturas(raw):
    """Gera (caminho_da_folha, índice, ini, fim) de cada DDS do arquivo."""
    for cam, folha, k in varre(raw):
        pk = pacote(folha)
        if pk is None:
            yield cam, 0, k, len(folha)
        else:
            for i, (a, b) in enumerate(pk):
                yield cam, i, a, b


def main(a):
    cmd, path = a[1], a[2]
    raw = open(path, "rb").read()
    nm = os.path.basename(path)[:-4]
    folhas = {cam: f for cam, f, _ in varre(raw)}
    for cam, i, ini, fim in texturas(raw):
        dds = folhas[cam][ini:fim]
        w, h, fcc, dx = info(dds)
        if cmd == "ls":
            print(nm, ".".join(map(str, cam)), i, w, h, fcc, dx)
        elif cmd == "png":
            os.makedirs(a[3], exist_ok=True)
            png(dds).save(os.path.join(a[3], "%s_%s_%03d.png" % (nm, "_".join(map(str, cam)), i)))


if __name__ == "__main__":
    main(sys.argv)
