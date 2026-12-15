"""hagi_em011_01.py : Oroshi Kirin carve tables from 4U for the em011_01 arc (manifest fields 46-50 =
enemy\\hagi\\hagi_s0..s4_em011_01, tools/build_em011_01_arc.py). Format and 4U tables: tools/hagi4u.py.

  hagi_em011_01.py       print the tables

4U em 35 (C, 2026-12-14): carve point 0 = body with a high table (Kirin Hide+ 70, Kirin Frost Tail 30) and a G table
(Kirin Finehide 70, Kirin Frostlash 30), shiny drop set 0 (high: Kirin Hide+ 20, Novacrystal 50, Old Dragon Treasure
30; G: Kirin Finehide 20, Purecrystal 50, Old Dragon Treasure 30); no low table. Its carve point 1 record holds other
monsters' items (Khezu-like rows: the next table rows, not Oroshi's, C) and is not used. Layout = GU em011_00's own s4
(C): body = table 0, one shiny set at header byte 14, no tail / broken set. s4 = its 4U G tables; s0..s3 = GU's filler
(its one quest is G rank); items via tools/items_em011_01.py.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core tools
sys.path.insert(0, HERE)
import hagi4u, items_em011_01
from hagi4u import KIND_BYTE

EM_4U = 35
GU_ARC = '/nativeNX/arc/enemy/em011_00.arc'


def gu_layout():
    """GU em011_00's s4 header: table 0 = body, shiny set 1 at byte 14, nothing else (asserted)"""
    import paths
    sys.path.insert(0, paths.GU_PY)
    import arcpack
    from romfs import RomFS
    d = [d for p, t, d in arcpack.read(RomFS(paths.GU_ROMFS).read(GU_ARC))[1] if p.endswith('hagi_s4_em011_00')][0]
    want = bytearray([0xff] * 20)
    want[KIND_BYTE['shiny'] - 6] = d[KIND_BYTE['shiny']]
    assert d[6:26] == bytes(want) and d[KIND_BYTE['shiny']] != 0xff, d[6:26].hex()


def files():
    """{manifest field: data} for fields 46..50 (hagi s0..s4)"""
    gu_layout()
    exe = hagi4u.exe()
    gu_item = items_em011_01.materials().gu_item
    recs = {'body': hagi4u.carve_record_4u(exe, EM_4U, 0), 'shiny': hagi4u.shiny_record_4u(exe, EM_4U)}
    t = {}
    for kind, rec in recs.items():
        low, high, g, _ = hagi4u.record_4u(exe, rec)
        assert low == 0 and high and g, kind
        rows = [(n, c, gu_item(item)) for n, c, item in hagi4u.table_4u(exe, g)]
        assert all(r[2] is not None for r in rows), (kind, rows)
        t[kind] = rows
    filler = hagi4u.filler()
    out = {46: filler, 47: filler, 48: filler, 49: filler}
    out[50] = hagi4u.hagi([t['body'], t['shiny']], {KIND_BYTE['shiny']: 1})
    return out


if __name__ == '__main__':
    hagi4u.show(files())
