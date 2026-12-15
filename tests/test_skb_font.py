"""Testes de skb_font. Precisam de SKB_FONT_DIR (Localize/EN/system/font copiado)."""
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import skb_font as F

DIR = os.environ.get("SKB_FONT_DIR")


def load(nm):
    with open(os.path.join(DIR, "binary_win_%s.bin" % nm), "rb") as a, \
         open(os.path.join(DIR, "fontImage_win_%s.lds" % nm), "rb") as b:
        return a.read(), b.read()


@unittest.skipUnless(DIR, "defina SKB_FONT_DIR")
class Fontes(unittest.TestCase):
    def test_ida_e_volta(self):
        for nm in ("00", "00a", "01", "02"):
            b, l = load(nm)
            self.assertEqual(F.Font(b, l).pack(), (b, l), nm)

    def test_repack_sem_extras_reproduz_bin(self):
        for nm in ("00", "00a", "01", "02"):
            b, l = load(nm)
            f = F.Font(b, l)
            F.repack(f)
            self.assertEqual(f.pack()[0], b, nm)
            if nm in ("00", "00a"):                      # sem páginas BC7: o .lds também
                self.assertEqual(f.pack()[1], l, nm)

    def test_layout_linha_a_linha_apos_acentos(self):
        for nm in ("00", "00a", "01", "02"):
            b, l = load(nm)
            f = F.Font(b, l)
            F.add_acentos(f)
            F._geometria(F.Font(*f.pack()))              # levanta se o layout não for por índice

    def test_acentos_nao_alteram_glifos_antigos(self):
        for nm in ("00", "00a", "01", "02"):
            b, l = load(nm)
            antigo = F.Font(b, l)
            novo = F.Font(b, l)
            chaves = F.add_acentos(novo)
            self.assertEqual(len(chaves), len(F.ACENTUADAS), nm)
            nb, nl = novo.pack()
            relido = F.Font(nb, nl)                       # reler valida estrutura
            for ch in F.ACENTUADAS:
                self.assertTrue(relido.find(F.key_of(ch)), (nm, ch))
            keys = [r[1] for blk in relido.blocks for r in blk.recs]
            self.assertEqual(keys, sorted(keys), nm)       # ordem global preservada
            for blk in antigo.blocks:
                for r in blk.recs:
                    bi, r2 = relido.find(r[1])
                    self.assertEqual([r[i] for i in (1, 2, 3, 4, 5, 6, 11, 12, 13)],
                                     [r2[i] for i in (1, 2, 3, 4, 5, 6, 11, 12, 13)], (nm, hex(r[1])))
                    a = F.cell_image(blk.page, r)
                    b2 = F.cell_image(relido.blocks[bi].page, r2)
                    self.assertEqual(a.tobytes(), b2.tobytes(), (nm, hex(r[1])))


    def test_campo_pagina_igual_ao_bloco(self):
        """r[0] de cada registro é o índice da página (bug: ç→G no título)."""
        for nm in ("00", "00a", "01", "02"):
            f = F.Font(*load(nm))
            F.add_acentos(f)
            for i, b in enumerate(f.blocks):
                self.assertTrue(all(r[0] == i for r in b.recs), (nm, i))


if __name__ == "__main__":
    unittest.main()

