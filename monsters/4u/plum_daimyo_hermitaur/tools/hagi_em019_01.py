"""hagi_em019_01.py : Plum Daimyo Hermitaur carve tables from 4U for the em019_01 arc (manifest fields 46-50 =
enemy\\hagi\\hagi_s0..s4_em019_01, tools/build_em019_01_arc.py). Format and 4U tables: tools/hagi4u.py.

  hagi_em019_01.py       print the tables

4U em 108 is G rank only (low / high null, C, 2026-12-10): carve point 0 = body (Purpshell, Purpclaw, Fine Black Pearl,
Monster Hardbone, Carapaceon Brains+), shiny drop set 0 (Purpshell, Crab Pearl+, Fine Black Pearl, Black Pearl). Its 4U
point 1 and shiny set 1 are the next monsters' rows (C: point 1 = em 109 Hermitaur's own point 0, 'Sml Hermitaur
Shell'; shiny set 1 = Large Beast Tear / Rajang pelts), as 4U Daimyo Hermitaur em 107's point 1 is em 108's point 0.
Layout = GU em019_00's own s4 (C): body = table 0, one shiny set at header byte 14 (no tail, no other table). s4 = G,
s0..s3 = GU's filler (its quests are G rank); items via tools/items_em019_01.py.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core tools
sys.path.insert(0, HERE)
import hagi4u, items_em019_01
from hagi4u import KIND_BYTE

EM_4U = 108
GU_ARC = '/nativeNX/arc/enemy/em019_00.arc'


def gu_layout():
    """GU em019_00's s4 header: table 0 = body, shiny set 1 at byte 14, nothing else (asserted)"""
    import paths
    sys.path.insert(0, paths.GU_PY)
    import arcpack
    from romfs import RomFS
    d = [d for p, t, d in arcpack.read(RomFS(paths.GU_ROMFS).read(GU_ARC))[1] if p.endswith('hagi_s4_em019_00')][0]
    assert d[6:26] == bytes([0xff] * 8 + [d[14]] + [0xff] * 11) and d[14] != 0xff, d[6:26].hex()


def files():
    """{manifest field: data} for fields 46..50 (hagi s0..s4)"""
    gu_layout()
    exe = hagi4u.exe()
    gu_item = items_em019_01.materials().gu_item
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
