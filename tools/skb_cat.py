#!/usr/bin/env python3
"""Leitor/empacotador dos containers .cat de texto do SENRAN KAGURA Burst Re:Newal.

Spec: .claude/specs/cat-container-skb.md. Somente stdlib. Lê e grava só nos
caminhos que o chamador passa; nunca assume o diretório do jogo.

Uso:
  skb_cat.py rt   ARQ.cat                      # ida e volta, compara SHA-256
  skb_cat.py dump ARQ.cat SAIDA.jsonl          # {"id","text"} por linha
  skb_cat.py build ORIG.cat ENTRADA.jsonl OUT.cat   # injeta textos alterados
"""
import hashlib
import json
import struct
import sys

U32 = struct.Struct("<I")


def _align(n, a):
    return (n + a - 1) // a * a


class CatError(ValueError):
    pass


# ---------------------------------------------------------------- container
class Cat:
    """Container: cabeçalho, tabela de membros e membros alinhados."""

    def __init__(self, raw):
        if len(raw) < 0x20:
            raise CatError("arquivo pequeno demais")
        h = struct.unpack_from("<8I", raw, 0)
        if h[0] != 1 or h[1] != 1:
            raise CatError("cabeçalho inesperado: %r" % (h,))
        self.head = list(h)
        self.off_tab = h[3]
        n = h[6]
        t = self.off_tab
        pre = struct.unpack_from("<5I", raw, t)
        if pre[1] != n:
            raise CatError("contagem de membros diverge")
        self.pre = list(pre)               # [0, n, 0, alinhamento, 0]
        self.align = pre[3]
        offs = struct.unpack_from("<%dI" % n, raw, t + 0x14)
        sizes = struct.unpack_from("<%dI" % n, raw, t + 0x14 + 4 * n)
        self.members = [raw[t + o:t + o + s] for o, s in zip(offs, sizes)]
        self.gap = raw[0x20:t]             # bytes entre cabeçalho e tabela (0x20 no EN/Sub)
        self.raw = raw
        # Verifica que a reconstrução sem alterações é possível.
        if self.pack() != raw:
            raise CatError("ida e volta do container não é byte-idêntica")

    def pack(self, members=None):
        members = self.members if members is None else members
        n = len(members)
        t = self.off_tab
        cursor = _align(0x14 + 8 * n, self.align)
        offs, sizes, body = [], [], bytearray()
        for m in members:
            offs.append(cursor)
            sizes.append(len(m))
            body += m
            nxt = _align(cursor + len(m), self.align)
            body += b"\0" * (nxt - cursor - len(m))
            cursor = nxt
        data_size = cursor
        head = list(self.head)
        head[4] = data_size
        head[6] = n
        out = bytearray(struct.pack("<8I", *head))
        out += self.gap
        out += struct.pack("<5I", *self.pre[:1], n, *self.pre[2:])
        out += struct.pack("<%dI" % n, *offs)
        out += struct.pack("<%dI" % n, *sizes)
        pad_to = t + _align(0x14 + 8 * n, self.align)
        if len(out) > pad_to:
            raise CatError("tabela maior que o esperado")
        out += b"\0" * (pad_to - len(out))
        out += body
        return bytes(out)


# ------------------------------------------------------------ membros de texto
class TextTable:
    """Membro: registros [0, id, offset] de 12 bytes + pool UTF-8 com NUL."""

    kind = "tabela"

    def __init__(self, data):
        first = struct.unpack_from("<I", data, 8)[0]
        if first % 12:
            raise CatError("fim da tabela não múltiplo de 12")
        n = first // 12
        self.recs = [struct.unpack_from("<III", data, 12 * i) for i in range(n)]
        self.strings = []
        pos = first
        for a, idx, off in self.recs:
            if off != pos:
                raise CatError("pool não contíguo")
            end = data.index(b"\0", off)
            self.strings.append(data[off:end].decode("utf-8"))
            pos = end + 1
        self.tail = data[pos:]

    def ids(self):
        return [r[1] for r in self.recs]

    def pack(self):
        n = len(self.recs)
        pool = bytearray()
        head = bytearray()
        pos = 12 * n
        for (a, idx, _), s in zip(self.recs, self.strings):
            head += struct.pack("<III", a, idx, pos + len(pool))
            pool += s.encode("utf-8") + b"\0"
        return bytes(head + pool + self.tail)


class AdvMember:
    """Membro do AdvText: [total, n_cenas, (contagem, offset)*n] + registros de
    48 bytes [0, flags, id, offset_texto, chave16, campo16] + pool UTF-8."""

    kind = "adv"
    ENT = 48

    def __init__(self, data):
        total, ncen = struct.unpack_from("<II", data, 0)
        scenes = [struct.unpack_from("<II", data, 8 + 8 * i) for i in range(ncen)]
        self.ent_pos = []     # posição de cada registro dentro do membro
        for count, off in scenes:
            for k in range(count):
                self.ent_pos.append(off + k * self.ENT)
        if len(self.ent_pos) != total:
            raise CatError("total de registros diverge: %d != %d" % (len(self.ent_pos), total))
        self.ent_pos.sort()
        offs = [struct.unpack_from("<I", data, p + 12)[0] for p in self.ent_pos]
        self.pool_start = min(offs)
        self.prefix = bytearray(data[:self.pool_start])
        self.keys = []
        self.strings = []
        pos = self.pool_start
        for p, off in zip(self.ent_pos, offs):
            if off != pos:
                raise CatError("pool do AdvText não contíguo em 0x%x" % off)
            end = data.index(b"\0", off)
            self.strings.append(data[off:end].decode("utf-8"))
            self.keys.append(bytes(data[p + 16:p + 32]).split(b"\0")[0].decode("ascii", "replace"))
            pos = end + 1
        self.tail = data[pos:]

    def ids(self):
        return list(self.keys)

    def pack(self):
        pre = bytearray(self.prefix)
        pool = bytearray()
        for p, s in zip(self.ent_pos, self.strings):
            struct.pack_into("<I", pre, p + 12, self.pool_start + len(pool))
            pool += s.encode("utf-8") + b"\0"
        return bytes(pre + pool + self.tail)


def parse_cat(raw, kind=None):
    """Devolve (Cat, [membro...]). kind: 'tabela' | 'adv' (padrão: pelo alinhamento)."""
    cat = Cat(raw)
    kind = kind or ("adv" if cat.off_tab == 0x20 else "tabela")
    cls = AdvMember if kind == "adv" else TextTable
    return cat, [cls(m) for m in cat.members]


def pack_cat(cat, members):
    return cat.pack([m.pack() for m in members])


# ------------------------------------------------------------------- JSONL
def dump_entries(name, members):
    """Gera (id_estável, texto). Tabela: nome:membro:id. Adv: nome:membro:índice:chave."""
    for mi, m in enumerate(members):
        if m.kind == "tabela":
            for idx, s in zip(m.ids(), m.strings):
                yield "%s:%d:%d" % (name, mi, idx), s
        else:
            for i, (k, s) in enumerate(zip(m.ids(), m.strings)):
                yield "%s:%d:%d:%s" % (name, mi, i, k), s


def apply_entries(name, members, table):
    changed = 0
    for mi, m in enumerate(members):
        if m.kind == "tabela":
            keys = ["%s:%d:%d" % (name, mi, idx) for idx in m.ids()]
        else:
            keys = ["%s:%d:%d:%s" % (name, mi, i, k) for i, k in enumerate(m.ids())]
        for j, key in enumerate(keys):
            if key in table and table[key] != m.strings[j]:
                m.strings[j] = table[key]
                changed += 1
    return changed


def _sha(b):
    return hashlib.sha256(b).hexdigest()


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    cmd, path = argv[1], argv[2]
    raw = open(path, "rb").read()
    name = path.replace("\\", "/").rsplit("/", 1)[-1]
    cat, members = parse_cat(raw)
    if cmd == "rt":
        out = pack_cat(cat, members)
        ok = out == raw
        n = sum(len(m.strings) for m in members)
        print("%s membros=%d strings=%d sha_orig=%s sha_rt=%s %s" % (
            name, len(members), n, _sha(raw)[:16], _sha(out)[:16], "OK" if ok else "DIFERENTE"))
        return 0 if ok else 1
    if cmd == "dump":
        with open(argv[3], "w", encoding="utf-8") as f:
            for i, t in dump_entries(name, members):
                f.write(json.dumps({"id": i, "text": t}, ensure_ascii=False) + "\n")
        return 0
    if cmd == "build":
        table = {}
        for line in open(argv[3], encoding="utf-8"):
            o = json.loads(line)
            table[o["id"]] = o["text"]
        ch = apply_entries(name, members, table)
        open(argv[4], "wb").write(pack_cat(cat, members))
        print("alteradas=%d" % ch)
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
