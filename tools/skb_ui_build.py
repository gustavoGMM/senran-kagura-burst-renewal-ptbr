#!/usr/bin/env python3
"""Regrava texturas de UI traduzidas dentro dos .cat aninhados (mesmo tamanho/formato DXT5).
  skb_ui_build.py ORIG_DIR OUT_DIR [PREVIA_DIR]
ORIG_DIR tem os Ui/*.cat originais; OUT_DIR recebe só os .cat alterados."""
import io, os, struct, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
import skb_cat as C, skb_ui as U, skb_uitext as T, skb_ui_selo as SE, skb_ui_nome as NM, skb_ui_barra as BA
from PIL import Image

# (arquivo, caminho da folha, índice, texto, fonte, desfocada_de_outro_índice|None)
S = []
def add(f, cam, idx, txt, fonte="semi", blur=None): S.append((f, cam, idx, txt, fonte, blur))
CT = "kbr_act_comb_num_tex"
for i, t in ((36, "1º Ano"), (37, "2º Ano"), (38, "3º Ano")): add(CT, (0, 1), i, t, "semi")
for i, t in ((39, "Academia Nacional Hanzō"), (40, "Academia Clandestina Feminina de Hebijo"), (41, "Academia Feminina de Gessen"),
             (42, "Destruidor de Yōma"), (43, "Protetor da Esfera"), (44, "Festival do Milênio de Kagura")): add(CT, (0, 1), i, t, "reg")
A2 = "kbr_action2_ui"
for k, i, t, fo in ((14, 6, "Fracasso", "semi"), (15, 1, "NÍVEL", "bold"), (15, 6, "Melhorar", "semi"), (16, 6, "Sucesso!", "semi"),
                    (20, 1, "Começar!", "semi"), (21, 0, "Academia Nacional Hanzō", "reg"), (21, 1, "1º Ano", "semi"),
                    (31, 5, "Frenético", "semi"), (31, 6, "Frenético", "semi"), (36, 7, "Batalha Final!", "reg"), (36, 8, "Batalha Final!", "reg"),
                    (37, 10, "Vitória!", "semi"), (39, 2, "SUCESSO", "bold")):
    add(A2, (1, k, 1), i, t, fo)
for k, t in ((32, "Dance e caia com a\ngraça das pétalas!"), (33, "Dance enquanto o\nlótus carmesim cai!"),
             (34, "Dance nos sonhos das\nalmas adormecidas!"), (35, "Dance nas almas flamejantes\nda calamidade!")):
    add(A2, (1, k, 1), 7, t, "reg"); add(A2, (1, k, 1), 8, t, "reg")
ST = "kbr_story_title_ui"
for k, sub in ((0, "Sombra Suprema"), (1, "Carmesim"), (2, "Rainha do Gelo"), (3, "Abissal")):
    add(ST, (1, k, 1), 2, "Código das Shinobi Modernas\n-%s-" % sub, "semi")
    add(ST, (1, k, 1), 3, "Código das Shinobi Modernas\n-%s-" % sub, "semi", blur=2)

# selos das escolas (texto sobre emblema): fonte="selo", txt = "grande||pequeno"
HZ, HB, GS = "Academia\nNacional\nHanzō", "Academia\nClandestina\nFeminina\nde Hebijo", "Academia\nFeminina\nde Gessen"
SL = "-Sala Ninja-"
for i, g in ((0, HZ), (1, HB), (2, GS), (3, HB)):
    add("kbr_shool_seal_tex", (0, 1), i, g + "||" + SL, "selo")
add("kbr_top_menu_ui", (1, 19, 1), 0, HZ + "||" + SL, "selo")
# legendas inclinadas sobre kanji
for i, t in enumerate(("Academia Nacional Hanzō", "Academia Clandestina\nFeminina de Hebijo", "Academia Feminina de Gessen",
                       "Academia Clandestina\nFeminina de Hebijo", "Festival do Milênio de Kagura", "Protetor da Esfera", "Destruidor de Yōma")):
    add("kbr_schoolname_tex", (0, 1), i, t, "nome")
add("kbr_top_menu_ui", (1, 7, 1), 0, "Nív.", "semi")
add(CT, (0, 1), 48, "Pesado||Leve", "barra")   # tutorial Lock-On: barra Heavy/Light


def troca(raw, cam, fn):
    cat = C.Cat(raw)
    mem = list(cat.members)
    mem[cam[0]] = fn(mem[cam[0]]) if len(cam) == 1 else troca(mem[cam[0]], cam[1:], fn)
    return cat.pack(mem)


def dxt5(img, hdr_len=128):
    b = io.BytesIO()
    img.save(b, "DDS", pixel_format="DXT5")
    return b.getvalue()[hdr_len:]


def acha_sigma(sharp, blur):
    a, b = np.asarray(blur).astype(np.float32), None
    melhor = (1e18, 2)
    for s in (1, 1.5, 2, 3, 4, 6, 8, 12):
        d = ((np.asarray(T.desfoca(sharp, s)).astype(np.float32) - a) ** 2).mean()
        melhor = min(melhor, (d, s))
    return melhor[1]


def main(orig_dir, out_dir, prev=None):
    os.makedirs(out_dir, exist_ok=True)
    arquivos = sorted({s[0] for s in S})
    for f in arquivos:
        raw = open(os.path.join(orig_dir, f + ".cat"), "rb").read()
        folhas = {cam: fl for cam, fl, _ in U.varre(raw)}
        feitos = {}                                    # (cam, idx) -> imagem nova (para as desfocadas)
        trocas = {}
        for (ff, cam, idx, txt, fonte, blur) in S:
            if ff != f:
                continue
            pk = U.pacote(folhas[cam])
            ini, fim = pk[idx]
            dds = folhas[cam][ini:fim]
            w, h, fcc, dx = U.info(dds)
            if fcc != "DXT5":
                print("PULADO (formato %s):" % fcc, f, cam, idx); continue
            orig = U.png(dds)
            if fonte == "barra":
                e, d_ = txt.split("||")
                nova = BA.refaz(orig, e, d_)
                feitos[(cam, idx)] = nova
            elif fonte == "nome":
                nova, _ = NM.refaz(orig, txt)
                feitos[(cam, idx)] = nova
            elif fonte == "selo":
                g, pq = txt.split("||")
                nova = SE.refaz(orig, g, pq)
                feitos[(cam, idx)] = nova
            elif blur is None:
                nova = T.render(orig, txt, fonte=fonte)
                feitos[(cam, idx)] = nova
            else:
                irm = U.png(folhas[cam][pk[idx - 1][0]:pk[idx - 1][1]])           # versão nítida do mesmo grupo
                sg = acha_sigma(irm, orig)
                nova = T.desfoca(feitos[(cam, idx - 1)], sg)
            novo = dds[:128] + dxt5(nova)
            assert len(novo) == len(dds), (f, cam, idx, len(novo), len(dds))
            trocas.setdefault(cam, []).append((ini, fim, novo))
            if prev:
                os.makedirs(prev, exist_ok=True)
                nova.save(os.path.join(prev, "%s_%s_%03d.png" % (f, "_".join(map(str, cam)), idx)))
        out = raw
        for cam, lst in trocas.items():
            def fn(leaf, lst=lst):
                b = bytearray(leaf)
                for ini, fim, novo in lst:
                    b[ini:fim] = novo
                return bytes(b)
            out = troca(out, cam, fn)
        assert len(out) == len(raw)
        open(os.path.join(out_dir, f + ".cat"), "wb").write(out)
        print(f, "texturas trocadas:", sum(len(v) for v in trocas.values()))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
