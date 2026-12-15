"""hagi_em065_01.py : Ash Kecha Wacha carve tables from 4U for the em065_01 arc (manifest fields 46-50 =
enemy\\hagi\\hagi_s0..s4_em065_01, tools/build_em065_01_arc.py). Format and 4U tables: tools/hagi4u.py.

  hagi_em065_01.py       print the tables

4U em 90 is G rank only (low / high null, C, 2026-12-10): carve point 0 = body, shiny drop set 0 (Large Beast Tear,
A.Kecha Fur / Lash). Its 4U points 1..3 and shiny set 1 are the next monsters' rows (A.Tetsucabra etc., C: their items),
as 4U Kecha Wacha em 20 has one carve point and one shiny set of its own too. Layout = GU em065_00's own s4 (C): body =
table 0, one shiny set at header byte 14 (no tail carve). s4 = G, s0..s3 = GU's filler (its quests are G rank); items
via tools/items_em065_01.py.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core tools
sys.path.insert(0, HERE)
import hagi4u, items_em065_01
from hagi4u import KIND_BYTE

EM_4U = 90
GU_ARC = '/nativeNX/arc/enemy/em065_00.arc'


def gu_layout():
    """GU em065_00's s4 header: table 0 = body, shiny set 1 at byte 14, nothing else (asserted)"""
    import paths
    sys.path.insert(0, paths.GU_PY)
    import arcpack
    from romfs import RomFS
    d = [d for p, t, d in arcpack.read(RomFS(paths.GU_ROMFS).read(GU_ARC))[1] if p.endswith('hagi_s4_em065_00')][0]
    assert d[6:26] == bytes([0xff] * 8 + [d[14]] + [0xff] * 11) and d[14] != 0xff, d[6:26].hex()


def files():
    """{manifest field: data} for fields 46..50 (hagi s0..s4)"""
    gu_layout()
    exe = hagi4u.exe()
    gu_item = items_em065_01.materials().gu_item
    recs = {'body': hagi4u.carve_record_4u(exe, EM_4U, 0), 'shiny': hagi4u.shiny_record_4u(exe, EM_4U)}
    t = {}
    for kind, rec in recs.items():
        low, high, g, _ = hagi4u.record_4u(exe, rec)
        assert low == 0 and high == 0 and g, kind
        rows = [(n, c, gu_item(item)) for n, c, item in hagi4u.table_4u(exe, g)]
        assert all(r[2] is not None for r in rows), (kind, rows)
        t[kind] = rows
    filler = hagi4u.filler()
    out = {46: filler, 47: filler, 48: filler, 49: filler}
    out[50] = hagi4u.hagi([t['body'], t['shiny']], {KIND_BYTE['shiny']: 1})
    return out


if __name__ == '__main__':
    hagi4u.show(files())
