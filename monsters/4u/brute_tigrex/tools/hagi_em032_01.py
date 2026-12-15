"""hagi_em032_01.py : Brute Tigrex carve tables from 4U for the em032_01 arc (manifest fields 46-50 =
enemy\\hagi\\hagi_s0..s4_em032_01, tools/build_em032_01_arc.py). Format and 4U tables: tools/hagi4u.py.

  hagi_em032_01.py       print the tables

4U em 12 (C, 2026-12-14, scratch other.py): High and G rank, no low table; carve point 0 = body (High: B.Tigrex Scale+
38, Carapace 27, Claw+ 30, Tigrex Maw 5; G: B.Tigrex Shard 38, Cortex 28, Hardclaw 32, Tigrex Mantle 2), point 1 = tail
(High: Tigrex Tail 60, B.Tigrex Scale+ 40; G: Tigrex Lash 58, B.Tigrex Shard 40, Tigrex Mantle 2), one shiny drop set
(High: Wyvern Tear 38, Large Wyvern Tear 37, B.Tigrex Scale+ 20, Claw+ 5; G: B.Tigrex Claw+ 15, Large Wyvern Tear 55,
B.Tigrex Shard 25, Hardclaw 5). Every item is a GU item or his own (items_em032_01.py). Layout = GU em032_00's own s2 /
s4 (C, asserted in gu_layout): body = table 0, tail set 1 at header byte 8, shiny set 2 at byte 14 (Pink Rathian's
form); s2 = his High tables, s4 = his G tables; s0 / s1 / s3 = GU's filler (his quests are High and G rank).
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core tools
sys.path.insert(0, HERE)
import hagi4u, items_em032_01
from hagi4u import KIND_BYTE

EM_4U = 12
GU_ARC = '/nativeNX/arc/enemy/em032_00.arc'


def gu_layout():
    """GU em032_00's s2 / s4 headers: a tail set at byte 8 and a shiny set at byte 14, nothing else (asserted)"""
    import paths
    sys.path.insert(0, paths.GU_PY)
    import arcpack
    from romfs import RomFS
    ents = arcpack.read(RomFS(paths.GU_ROMFS).read(GU_ARC))[1]
    for k in (2, 4):
        d = [d for p, t, d in ents if p.endswith('hagi_s%d_em032_00' % k)][0]
        set_at = [i for i in range(6, 26) if d[i] != 0xff]
        assert set_at == [KIND_BYTE['tail'], KIND_BYTE['shiny']], (k, d[6:26].hex())


def files():
    """{manifest field: data} for fields 46..50 (hagi s0..s4)"""
    gu_layout()
    exe = hagi4u.exe()
    gu_item = items_em032_01.materials().gu_item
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
    filler = hagi4u.filler()
    out = {46: filler, 47: filler, 49: filler}
    for field, rank in ((48, 'high'), (50, 'g')):
        out[field] = hagi4u.hagi([t['body', rank], t['tail', rank], t['shiny', rank]],
                                 {KIND_BYTE['tail']: 1, KIND_BYTE['shiny']: 2})
    return out


if __name__ == '__main__':
    hagi4u.show(files())
