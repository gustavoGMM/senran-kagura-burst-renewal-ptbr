#!/usr/bin/env python3
"""Legenda inclinada (texto creme com contorno) sobre kanji: apaga o creme antigo e desenha o novo,
girado no mesmo ângulo. refaz(img, texto, escala=1.0) -> Image RGBA."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import cv2, numpy as np
from PIL import Image
import skb_ui_selo as S


def creme(a):
    r, g, b = a[..., 0].astype(int), a[..., 1].astype(int), a[..., 2].astype(int)
    return (r > 215) & (g > 205) & (b > 120) & (b < 236) & (a[..., 3] > 200)


def refaz(img, texto, fonte="semi", folga=1.04):
    a = np.asarray(img.convert("RGBA")).copy()
    H, W = a.shape[:2]
    m = creme(a).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    ys, xs = np.nonzero(m)
    pts = np.column_stack([xs, ys]).astype(np.float32)
    (cx, cy), (rw, rh), ang = cv2.minAreaRect(pts)
    if rw < rh:                                     # largura = lado maior
        rw, rh, ang = rh, rw, ang + 90
    if ang > 90: ang -= 180
    if ang < -90: ang += 180
    # tarja preta onde estava a legenda antiga (cobre creme + contorno grosso; o texto novo vai por cima)
    el = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))
    sil = cv2.dilate(m, el(17))
    sil = cv2.morphologyEx(sil, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_RECT, (31, 15)))
    sil = cv2.GaussianBlur(sil.astype(np.float32), (0, 0), 3) > 0.5
    anel = (cv2.dilate(sil.astype(np.uint8), el(7)) > 0) & ~sil
    novo_branco = anel & (a[..., 3] < 60)                 # halo branco só fora dos traços de kanji
    a[novo_branco] = (255, 255, 255, 255)
    a[sil] = (0, 0, 0, 255)
    base = Image.fromarray(a, "RGBA")
    # texto novo na horizontal, num tira maior que a caixa, depois gira
    larg, alt = int(rw * folga) + 8, int(rh * 1.3) + 8
    tira = S.desenha(texto, fonte, (4, 4, larg - 4, alt - 4), larg, alt, alt - 8)
    tira = tira.rotate(-ang, resample=Image.BICUBIC, expand=True)
    base.alpha_composite(tira, (int(cx - tira.width / 2), int(cy - tira.height / 2)))
    return base, (cx, cy, rw, rh, ang)
