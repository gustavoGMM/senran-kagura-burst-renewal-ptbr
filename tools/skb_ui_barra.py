#!/usr/bin/env python3
"""Rótulos 'Heavy' / 'Light' sobre a barra em gradiente (tutorial Lock-On, kbr_act_comb_num_tex 48).
O gradiente é horizontal: o fundo atrás do texto é refeito copiando a linha limpa logo acima."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import skb_uitext as T


def refaz(img, esq="Pesado", dir_="Leve", fonte="semi"):
    a = np.asarray(img.convert("RGBA")).copy()
    H, W = a.shape[:2]
    # caixa do texto: pixels brancos/escuros dentro da barra (y 33..60), x em duas faixas
    def faixa(x0, x1):
        sub = a[34:61, x0:x1, :3].astype(int)
        m = (sub.min(-1) > 235)                       # só o miolo branco; o contorno entra pela margem
        ys, xs = np.nonzero(m)
        return xs.min() + x0 - 2, ys.min() + 34 - 2, xs.max() + x0 + 3, ys.max() + 34 + 3
    bl = faixa(58, 150); br = faixa(480, 566)
    for (x0, y0, x1, y1) in (bl, br):                 # gradiente horizontal: interpola entre colunas limpas
        x0 = max(x0, 56); x1 = min(x1, W)
        for y in range(34, 62):
            e = a[y, x0 - 5:x0 - 1, :3].astype(float).mean(0)
            d = a[y, x1 + 1:x1 + 5, :3].astype(float).mean(0)
            t = np.linspace(0, 1, x1 - x0)[:, None]
            a[y, x0:x1, :3] = (e * (1 - t) + d * t).astype(np.uint8)
    img = Image.fromarray(a, "RGBA")
    d = ImageDraw.Draw(img)
    alt = (bl[3] - bl[1]) + 2
    f = ImageFont.truetype(T.FONTES[fonte], 18)
    for txt, (x0, y0, x1, y1), lado in ((esq, bl, "e"), (dir_, br, "d")):
        bb = f.getbbox(txt)
        w = bb[2] - bb[0]
        x = x0 if lado == "e" else x1 - w
        y = (y0 + y1) / 2 - (bb[1] + bb[3]) / 2
        d.text((x - bb[0], y), txt, font=f, fill=(255, 255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0, 255))
    return img
