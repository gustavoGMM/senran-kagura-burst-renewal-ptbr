"""Testes de skb_cat. Os sintéticos rodam sem o jogo; os reais usam SKB_GAME_DIR
(pasta GameData copiada) e são pulados se a variável não existir."""
import os, struct, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import skb_cat as C


def make_table_member(strings):
    n = len(strings)
    head, pool = bytearray(), bytearray()
    for i, s in enumerate(strings):
        head += struct.pack("<III", 0, i + 1, 12 * n + len(pool))
        pool += s.encode() + b"\0"
    return bytes(head + pool)


def make_cat(members, align=0x40, off_tab=0x40):
    n = len(members)
    cursor = C._align(0x14 + 8 * n, align)
    offs, body = [], bytearray()
    for m in members:
        offs.append(cursor)
        body += m
        nxt = C._align(cursor + len(m), align)
        body += b"\0" * (nxt - cursor - len(m))
        cursor = nxt
    out = struct.pack("<8I", 1, 1, 0, off_tab, cursor, 0, n, 0) + b"\0" * (off_tab - 0x20)
    out += struct.pack("<5I", 0, n, 0, align, 0)
    out += struct.pack("<%dI" % n, *offs) + struct.pack("<%dI" % n, *[len(m) for m in members])
    out += b"\0" * (off_tab + C._align(0x14 + 8 * n, align) - len(out)) + body
    return bytes(out)


class Sintetico(unittest.TestCase):
    def setUp(self):
        self.raw = make_cat([make_table_member(["a", "bb", "ccc"]), make_table_member(["x"])])

    def test_ida_e_volta(self):
        cat, mem = C.parse_cat(self.raw)
        self.assertEqual(C.pack_cat(cat, mem), self.raw)

    def test_string_maior_e_menor(self):
        cat, mem = C.parse_cat(self.raw)
        mem[0].strings[0] = "um texto bem mais longo, com acentuação: ãõé"
        mem[0].strings[2] = ""
        out = C.pack_cat(cat, mem)
        cat2, mem2 = C.parse_cat(out)
        self.assertEqual(mem2[0].strings, ["um texto bem mais longo, com acentuação: ãõé", "bb", ""])
        self.assertEqual(mem2[1].strings, ["x"])
        self.assertEqual(mem2[0].ids(), [1, 2, 3])

    def test_jsonl_ids_estaveis(self):
        cat, mem = C.parse_cat(self.raw)
        ids = [i for i, _ in C.dump_entries("t.cat", mem)]
        self.assertEqual(ids, ["t.cat:0:1", "t.cat:0:2", "t.cat:0:3", "t.cat:1:1"])
        n = C.apply_entries("t.cat", mem, {"t.cat:1:1": "y"})
        self.assertEqual((n, mem[1].strings), (1, ["y"]))

    def test_rejeita_lixo(self):
        with self.assertRaises(Exception):
            C.parse_cat(b"\0" * 200)


GAME = os.environ.get("SKB_GAME_DIR")
ARQS = ["Localize/EN/Binary/Text/EN.cat", "Localize/EN/Binary/Text/Sub.cat",
        "Localize/EN/Binary/Adv/AdvText.cat", "Localize/FR/Binary/Text/FR.cat",
        "Binary/Text/JP.cat"]


@unittest.skipUnless(GAME, "defina SKB_GAME_DIR")
class Real(unittest.TestCase):
    def test_ida_e_volta_e_edicao(self):
        for rel in ARQS:
            with open(os.path.join(GAME, rel), "rb") as fh:
                raw = fh.read()
            cat, mem = C.parse_cat(raw)
            self.assertEqual(C.pack_cat(cat, mem), raw, rel)
            orig = [list(m.strings) for m in mem]
            mem[0].strings[0] = orig[0][0] + " — acréscimo ãõç"
            mem[-1].strings[-1] = orig[-1][-1][:1]
            out = C.pack_cat(cat, mem)
            cat2, mem2 = C.parse_cat(out)
            self.assertEqual(mem2[0].strings[0], orig[0][0] + " — acréscimo ãõç", rel)
            self.assertEqual(mem2[-1].strings[-1], orig[-1][-1][:1], rel)
            self.assertEqual(mem2[0].strings[1:], orig[0][1:], rel)
            for a, b in zip(mem2[1:-1], orig[1:-1]):
                self.assertEqual(a.strings, b, rel)


if __name__ == "__main__":
    unittest.main()
