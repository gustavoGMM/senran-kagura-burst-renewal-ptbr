#!/usr/bin/env python3
"""Redesenha texturas de UI com texto novo, copiando o estilo da textura original
(gradiente de preenchimento, contorno, brilho). Fonte: Crimson Text (OFL) para o desenho.
Só uso local; nada disso é commitado (textura do jogo = conteúdo do jogo)."""
import os
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

FD = "/usr/share/fonts/truetype/google-fonts/ofl/crimsontext/"
FONTES = {"reg": FD + "CrimsonText-Regular.ttf", "semi": FD + "CrimsonText-SemiBold.ttf", "bold": FD + "CrimsonText-Bold.ttf"}


def _a(im):
    return np.asarray(im.convert("RGBA")).astype(np.float32)


def analisa(orig):
    """Estilo do original: bbox do miolo opaco, gradiente vertical do preenchimento (miolo erodido,
    sem o contorno), cor do contorno e do brilho."""
    a = _a(orig)
    al, rgb = a[..., 3], a[..., :3]
    core = (al > 235).astype(np.uint8)
    if core.sum() == 0:
        core = (al > 128).astype(np.uint8)
    ys, xs = np.nonzero(core)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    h = y1 - y0
    ow = max(1, round(h * 0.035))                       # largura estimada do contorno
    ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * ow + 1, 2 * ow + 1))
    miolo = cv2.erode(core, ker) > 0
    if miolo.sum() < 20:
        miolo = core > 0
    anel = (core > 0) & ~miolo
    grad = []
    for y in range(y0, y1):
        m = miolo[y]
        grad.append(rgb[y][m & (rgb[y].mean(-1) >= np.median(rgb[y][m].mean(-1)))].mean(0) if m.any() else (grad[-1] if grad else rgb[core > 0].mean(0)))
    grad = np.array(grad)
    k = max(3, (h // 8) | 1)                            # suaviza o gradiente (evita faixas)
    pad = np.pad(grad, ((k, k), (0, 0)), mode="edge")
    grad = np.stack([np.convolve(pad[:, c], np.ones(k) / k, mode="same")[k:-k] for c in range(3)], 1)
    cor_out = rgb[anel].mean(0) if anel.any() else np.array([0, 0, 0.])
    glow = (al > 8) & (al < 235)
    cor_glow = rgb[glow].mean(0) if glow.any() else cor_out
    gx0, gx1 = np.nonzero((al > 8).any(0))[0][[0, -1]]
    gy0, gy1 = np.nonzero((al > 8).any(1))[0][[0, -1]]
    return dict(bbox=(x0, y0, x1, y1), grad=grad, out=cor_out, glow=cor_glow, ow=ow,
                pad=max(x0 - gx0, gx1 - x1, y0 - gy0, gy1 - y1), glow_a=float(al[glow].max()) if glow.any() else 0,
                size=orig.size)


def render(orig, texto, fonte="semi", alinha="auto", linhas_gap=1.0, margem=0.03, escala=1.0):
    """Textura nova (mesmo tamanho) com `texto` (com \\n) no estilo do original."""
    st = analisa(orig)
    W, H = st["size"]
    x0, y0, x1, y1 = st["bbox"]
    ls = texto.split("\n")
    n = len(ls)
    def medidas(sz):
        f = ImageFont.truetype(FONTES[fonte], sz)
        ws = [f.getbbox(l)[2] - f.getbbox(l)[0] for l in ls]
        asc, desc = f.getmetrics()
        return f, ws, int((asc + desc) * linhas_gap)
    # tamanho: altura da caixa de texto ≈ altura do miolo original, limitada pela largura útil do canvas
    area_w = W * (1 - 2 * margem) - 2 * (st["ow"] + 1)
    alvo_h = (y1 - y0) * escala * 1.12
    sz = 8
    for s in range(8, 800):
        f, ws, lh = medidas(s)
        asc, desc = f.getmetrics()
        if max(ws) > area_w or (lh * (n - 1) + (asc + desc) * 0.8) > alvo_h:
            break
        sz = s
    f, ws, lh = medidas(sz)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    modo = alinha
    if alinha == "auto":
        modo = "esq" if x0 < W * 0.06 and x1 < W * 0.9 else ("dir" if x1 > W * 0.94 and x0 > W * 0.1 else "centro")
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    asc, desc = f.getmetrics()
    top = cy - (lh * (n - 1) + (asc + desc) * 0.8) / 2 - asc * 0.12
    for i, l in enumerate(ls):
        bb = f.getbbox(l)
        w = ws[i]
        x = (x0 - bb[0]) if modo == "esq" else ((x1 - w - bb[0]) if modo == "dir" else (cx - w / 2 - bb[0]))
        d.text((x, top + i * lh), l, font=f, fill=255)
    mask = np.asarray(m).astype(np.float32) / 255
    ow = max(1, round(sz * 0.028))
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * ow + 1, 2 * ow + 1))
    outline = cv2.dilate(mask, k)
    gs = max(1.0, st["pad"] * 0.45)
    glow = cv2.GaussianBlur(outline, (0, 0), gs)
    glow = np.clip(glow * 1.6, 0, 1) * (st["glow_a"] / 255 if st["glow_a"] else 0)
    rgb = np.zeros((H, W, 3), np.float32)
    A = np.zeros((H, W), np.float32)
    def camada(cor3, alfa):
        nonlocal rgb, A
        rgb = cor3 * alfa[..., None] + rgb * (1 - alfa[..., None])
        A = alfa + A * (1 - alfa)
    if st["glow_a"] > 0:
        camada(np.broadcast_to(st["glow"], (H, W, 3)), glow)
    camada(np.broadcast_to(st["out"], (H, W, 3)), np.clip(outline, 0, 1))
    gr = st["grad"]
    ys = np.nonzero(mask.max(1) > 0.1)[0]
    ty0, ty1 = (ys.min(), ys.max() + 1) if len(ys) else (0, H)
    idx = np.clip(((np.arange(H) - ty0) / max(1, ty1 - ty0) * (len(gr) - 1)).astype(int), 0, len(gr) - 1)
    camada(gr[idx][:, None, :].repeat(W, 1), mask)
    res = np.dstack([np.clip(rgb, 0, 255), np.clip(A, 0, 1) * 255])
    return Image.fromarray(res.astype(np.uint8), "RGBA")


def desfoca(im, sigma):
    a = _a(im)
    p = a.copy(); p[..., :3] *= (a[..., 3:] / 255)
    p = cv2.GaussianBlur(p, (0, 0), sigma)
    al = p[..., 3:]
    p[..., :3] = np.where(al > 1, p[..., :3] / np.maximum(al / 255, 1e-3), 0)
    return Image.fromarray(np.clip(p, 0, 255).astype(np.uint8), "RGBA")
