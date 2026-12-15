"""hagi_em009_01.py : Purple Gypceros carve tables from 4U for the em009_01 arc (manifest fields 46-50 =
enemy\\hagi\\hagi_s0..s4_em009_01, tools/build_em009_01_arc.py). Format and 4U tables: tools/hagi4u.py.

  hagi_em009_01.py       print the tables

4U em 10 is High and G rank (low null, C, 2026-11-29): carve point 0 = body, point 1 = tail, one shiny drop set.
Layout = GU em009_00's own s2 / s4 (C): body = table 0, shiny set 1 at header byte 14, and a "dropped" table (kind 4,
byte 20) that 4U's tables do not have, but no tail table (byte 8 = ff: GU's Gypceros has no tail carve, so his 4U tail
table has no carve point to sit on and is left out, logged). The dropped table = GU Gypceros' own (G: what triggers
it), its Gypceros materials swapped for his as 4U's family tables swap them (Rubbery Hide -> Rubbery Purple Hide,
Gypceros Wing -> P.Gypceros Wing; G: Rubbery Finehide -> Rubbery Purple Hide+, Gypceros Weave -> P.Gypceros Fellwing),
the rest kept. s0 / s1 / s3 = GU's filler (his quests are High and G rank); items via tools/items_em009_01.py.
"""
import os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core tools
sys.path.insert(0, HERE)
import hagi4u, items_em009_01
from hagi4u import KIND_BYTE

EM_4U = 10
GU_ARC = '/nativeNX/arc/enemy/em009_00.arc'
DROPPED = 8 + 3 * 4                      # header byte of kind 4 set 1 (hagi4u: dropped / mined)
# GU Gypceros' materials in its dropped tables (GU IDs) -> his (4U IDs 381 / 382 / 1299 / 1300; their GU IDs from
# items_em009_01's gu_item, allocations.toml purple_gypceros items)
SWAP = {'high': {697: 381, 702: 382}, 'g': {699: 1299, 701: 1300}}


def gu_tables():
    """{(rank, header byte): [(count, chance, item)]} of GU em009_00's own s2 / s4"""
    import paths
    sys.path.insert(0, paths.GU_PY)
    import arcpack
    from romfs import RomFS
    files = {p.split(chr(92))[-1]: d for p, t, d in arcpack.read(RomFS(paths.GU_ROMFS).read(GU_ARC))[1] if 'hagi' in p}
    out = {}
    for rank, s in (('high', 2), ('g', 4)):
        d = files['hagi_s%d_em009_00' % s]
        assert d[6:26] == bytes([0xff] * 8 + [d[14]] + [0xff] * 5 + [d[20]] + [0xff] * 5), (s, d[6:26].hex())
        v = struct.unpack_from('<%dH' % (2 * hagi4u.ENTRIES), d, 26)
        ents = list(zip(v[0::2], v[1::2]))
        for byte in (14, DROPPED):
            k, rows = d[byte], []
            while ents[k][0] != 0xFFFF:
                rows.append((ents[k][0] >> 8, ents[k][0] & 0xFF, ents[k][1]))
                k += 1
            out[rank, byte] = rows
    return out


def files():
    """{manifest field: data} for fields 46..50 (hagi s0..s4)"""
    exe = hagi4u.exe()
    gu_item = items_em009_01.materials().gu_item
    recs = {'body': hagi4u.carve_record_4u(exe, EM_4U, 0), 'tail': hagi4u.carve_record_4u(exe, EM_4U, 1),
            'shiny': hagi4u.shiny_record_4u(exe, EM_4U)}
    t = {}
    for kind, rec in recs.items():
        low, high, g, _ = hagi4u.record_4u(exe, rec)
        assert low == 0 and high and g, kind
        for rank, p in (('high', high), ('g', g)):
            rows = [(n, c, gu_item(item)) for n, c, item in hagi4u.table_4u(exe, p)]
            assert all(r[2] is not None for r in rows), (kind, rank, rows)
            t[kind, rank] = rows
    gu = gu_tables()
    filler = hagi4u.filler()
    out = {46: filler, 47: filler, 49: filler}
    for field, rank in ((48, 'high'), (50, 'g')):
        drop = [(n, c, gu_item(SWAP[rank][i]) if i in SWAP[rank] else i) for n, c, i in gu[rank, DROPPED]]
        assert sum(i in SWAP[rank] for n, c, i in gu[rank, DROPPED]) == 2, (rank, gu[rank, DROPPED])
        print('%s: 4U tail table left out (GU Gypceros has no tail carve): %s; dropped = GU\'s %s' % (
            rank, t['tail', rank], drop))
        out[field] = hagi4u.hagi([t['body', rank], t['shiny', rank], drop], {KIND_BYTE['shiny']: 1, DROPPED: 2})
    return out


if __name__ == '__main__':
    hagi4u.show(files())
