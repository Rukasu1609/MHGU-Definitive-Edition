"""hagi_em093.py : Great Jaggi carve tables from 4U for the em093_00 arc (manifest fields 46-50 =
enemy\\hagi\\hagi_s0..s4_em093_00, tools/build_em093_arc.py). Format and 4U tables: tools/hagi4u.py.

  hagi_em093.py       print the tables

4U em 15 (C, 2026-12-14, scratch gjb/loot.py): Low and High rank, no G table; ONE carve point (point 0 = body: Low
G.Jaggi Claw 30, Hide 43, Jaggi Scale 8, Screamer Sac 19; High G.Jaggi Claw+ 28, Hide+ 40, Claw 5, Screamer Sac 17,
Hide 5, Bird Wyvern Gem 5). The reader's points 1..3 of em 15 return Velocidrome's / Congalala's / Emerald
Congalala's records = the next monsters' (S: no tail carve; Great Jaggi has no severable tail in 4U). One shiny drop
set (set 0: Low Wyvern Tear 75, Jaggi Scale 25; High Wyvern Tear 50, Large Wyvern Tear 25, Bird Wyvern Gem 2,
G.Jaggi Hide+ 23); sets 1 / 2 are Velocidrome's / a dung set (S, the next records). Layout = GU Great Maccao's own
s1 / s2 kinds (asserted in gu_layout): body = table 0, shiny set 1 at header byte 14; s1 = his Low tables, s2 = his
High tables; s0 / s3 / s4 = GU's filler (no G rank).
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core tools
sys.path.insert(0, HERE)
import hagi4u, items_em093
from hagi4u import KIND_BYTE

EM_4U = 15
GU_ARC = '/nativeNX/arc/enemy/em085_00.arc'


def gu_layout():
    """GU em085_00's s1 / s2 headers: which kinds Great Maccao's carve files use (a shiny set at byte 14 asserted)"""
    import paths
    sys.path.insert(0, paths.GU_PY)
    import arcpack
    from romfs import RomFS
    ents = arcpack.read(RomFS(paths.GU_ROMFS).read(GU_ARC))[1]
    for k in (1, 2):
        d = [d for p, t, d in ents if p.endswith('hagi_s%d_em085_00' % k)][0]
        set_at = [i for i in range(6, 26) if d[i] != 0xff]
        assert KIND_BYTE['shiny'] in set_at, (k, d[6:26].hex())


def files():
    """{manifest field: data} for fields 46..50 (hagi s0..s4)"""
    gu_layout()
    exe = hagi4u.exe()
    gu_item = items_em093.materials().gu_item
    recs = {'body': hagi4u.carve_record_4u(exe, EM_4U, 0), 'shiny': hagi4u.shiny_record_4u(exe, EM_4U)}
    t = {}
    for kind, rec in recs.items():
        low, high, g, _ = hagi4u.record_4u(exe, rec)
        assert low and high and not (hagi4u.EXE_BASE <= g < hagi4u.EXE_BASE + len(exe)), (kind, hex(low), hex(g))
        for rank, p in (('low', low), ('high', high)):
            rows = [(n, c, gu_item(item)) for n, c, item in hagi4u.table_4u(exe, p)]
            assert all(r[2] is not None for r in rows), (kind, rank, rows)
            t[kind, rank] = rows
    filler = hagi4u.filler()
    out = {46: filler, 49: filler, 50: filler}
    for field, rank in ((47, 'low'), (48, 'high')):
        out[field] = hagi4u.hagi([t['body', rank], t['shiny', rank]], {KIND_BYTE['shiny']: 1})
    return out


if __name__ == '__main__':
    hagi4u.show(files())
