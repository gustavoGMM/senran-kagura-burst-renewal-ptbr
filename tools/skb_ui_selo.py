#!/usr/bin/env python3
"""Selo da escola (texto sobre emblema): apaga o texto inglês por inpainting e desenha o texto novo
no mesmo estilo. Uso como módulo: refaz(img_rgba, [(texto, (y0,y1))...]) -> Image RGBA."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import cv2, numpy as np
from PIL import Image
import skb_uitext as T


def mascara_texto(a, y0, y1):
    """Pixels do texto (miolo creme + contorno marrom-escuro) entre as linhas y0..y1 do selo."""
    r, g, b = a[..., 0].astype(int), a[..., 1].astype(int), a[..., 2].astype(int)
    creme = (r > 200) & (g > 190) & (b > 90) & (b < 238)            # branco puro (linhas do emblema) tem b>=240
    escuro = (r < 150) & (g < 55) & (b < 55)
    m = (creme | escuro) & (a[..., 3] > 200)
    m[:y0] = False; m[y1:] = False
    return m


FILL = ((255, 250, 220), (246, 226, 160))     # creme: topo -> base
CONT = (88, 14, 8)                             # contorno marrom-avermelhado


def desenha(texto, fonte, caixa, W, H, alvo_h, gap=1.0):
    """Camada RGBA com `texto` centrado na caixa (x0,y0,x1,y1): preenchimento em gradiente + contorno."""
    from PIL import ImageDraw, ImageFont
    x0, y0, x1, y1 = caixa
    ls = texto.split("\n"); n = len(ls)
    largura = x1 - x0
    sz = 8
    for t in range(8, 400):
        f = ImageFont.truetype(T.FONTES[fonte], t)
        asc, desc = f.getmetrics()
        ws = [f.getbbox(l)[2] - f.getbbox(l)[0] for l in ls]
        lh = (asc + desc) * gap * 0.92
        if max(ws) > largura or lh * n > alvo_h:
            break
        sz = t
    f = ImageFont.truetype(T.FONTES[fonte], sz)
    asc, desc = f.getmetrics()
    lh = (asc + desc) * gap * 0.92
    m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
    top = (y0 + y1) / 2 - lh * n / 2
    for i, l in enumerate(ls):
        bb = f.getbbox(l)
        d.text(((x0 + x1) / 2 - (bb[2] - bb[0]) / 2 - bb[0], top + i * lh), l, font=f, fill=255)
    mask = np.asarray(m).astype(np.float32) / 255
    ow = max(2, round(sz * 0.06))
    out = cv2.dilate(mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * ow + 1, 2 * ow + 1)))
    ys = np.nonzero(mask.max(1) > 0.1)[0]
    t0, t1 = ys.min(), ys.max() + 1
    u = np.clip((np.arange(H) - t0) / max(1, t1 - t0), 0, 1)[:, None]
    fill = np.array(FILL[0])[None, None] * (1 - u[..., None]) + np.array(FILL[1])[None, None] * u[..., None]
    fill = np.broadcast_to(fill, (H, W, 3))
    rgb = np.array(CONT, np.float32)[None, None].repeat(H, 0).repeat(W, 1) * np.clip(out, 0, 1)[..., None]
    rgb = fill * mask[..., None] + rgb * (1 - mask[..., None])
    A = np.clip(out, 0, 1) * 255
    return Image.fromarray(np.dstack([rgb, A]).astype(np.uint8), "RGBA")


def faixas_auto(a):
    """Separa o texto antigo em (bloco grande, linha pequena final) pelas linhas de pixels de texto."""
    m = mascara_texto(a, 0, a.shape[0])
    linhas = np.nonzero(m.sum(1) > 2)[0]
    grupos, ini = [], linhas[0]
    for p, q in zip(linhas, linhas[1:]):
        if q - p > 6:
            grupos.append((ini, p + 1)); ini = q
    grupos.append((ini, linhas[-1] + 1))
    return grupos


def refaz(img, grande, pequeno, dil=9, rot=None):
    """Troca o texto do selo: `grande` (várias linhas) e `pequeno` (última linha). Texto antigo apagado:
    cor = mediana do emblema; alfa = inpainting do alfa fora do texto."""
    a = np.asarray(img.convert("RGBA")).copy()
    H, W = a.shape[:2]
    gr = faixas_auto(a)
    gb, gp = (gr[0][0], gr[-2][1] if len(gr) > 2 else gr[0][1]), gr[-1]
    if len(gr) > 2:
        gb = (gr[0][0], gr[-2][1])
    else:
        gb = gr[0]
    faixas = [(grande, gb[0], gb[1]), (pequeno, gp[0], gp[1])]
    tudo = np.zeros((H, W), bool); caixas = []
    for _, y0, y1 in faixas:
        m = mascara_texto(a, y0, y1)
        ys, xs = np.nonzero(m)
        caixas.append((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)); tudo |= m
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * dil + 1, 2 * dil + 1))
    grande_m = cv2.dilate(tudo.astype(np.uint8), k)
    fora = (grande_m == 0) & (a[..., 3] > 250)
    cor = np.median(a[fora][:, :3], axis=0)                       # cor dominante do emblema
    a3 = np.where(a[..., 3] > 127, 255, 0).astype(np.uint8)
    a3[grande_m > 0] = 0
    a3 = cv2.inpaint(np.ascontiguousarray(np.where(grande_m > 0, 0, a3)), grande_m, 12, cv2.INPAINT_TELEA)
    alfa = np.where(a3 > 127, 255, 0).astype(np.float32)             # emblema: borda dura, sem manchas
    suave = cv2.GaussianBlur(grande_m.astype(np.float32), (0, 0), 2.0)[..., None]
    rgb = a[..., :3].astype(np.float32) * (1 - suave) + cor[None, None] * suave
    al = a[..., 3].astype(np.float32) * (1 - suave[..., 0]) + alfa * suave[..., 0]
    base = Image.fromarray(np.dstack([rgb, al]).astype(np.uint8), "RGBA")
    for (txt, y0, y1), (cx0, cy0, cx1, cy1) in zip(faixas, caixas):
        base = Image.alpha_composite(base, desenha(txt, "semi", (cx0, cy0, cx1, cy1), W, H, (cy1 - cy0) * 1.0))
    return base
