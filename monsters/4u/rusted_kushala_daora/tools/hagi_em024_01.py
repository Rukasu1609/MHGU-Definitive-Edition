"""hagi_em024_01.py : Rusted Kushala Daora carve tables from 4U for the em024_01 arc (manifest fields 46-50 =
enemy\\hagi\\hagi_s0..s4_em024_01, tools/build_em024_01_arc.py). Format and 4U tables: tools/hagi4u.py.

  hagi_em024_01.py       print the tables

4U em 82 (C, 2026-12-10): carve point 0 = body, point 1 = tail, shiny drop set 0; each with a high table (Kushala
Daora's own high items, played only in the caravan story quest m01002, which is not ported) and a G table (body:
Steelrust Drakeshell / Scale / Claw, Lrg Elder Dragon Gem, Silverpeak Corona; tail: Daora Lash, Steelrust Drakeshell,
Lrg Elder Dragon Gem, Daora Gem; shiny: Old Dragon Treasure, Steelrust Scale, Lrg Elder Dragon Gem, Daora Gem), no low
table. Layout = GU em024_00's own s4 (C): body = table 0, tail set 1 at header byte 8, one shiny set at byte 14, nothing
else. s4 = its 4U G tables; s0..s3 = GU's filler (its quests are G rank only); items via tools/items_em024_01.py.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core tools
sys.path.insert(0, HERE)
import hagi4u, items_em024_01
from hagi4u import KIND_BYTE

EM_4U = 82
GU_ARC = '/nativeNX/arc/enemy/em024_00.arc'


def gu_layout():
    """GU em024_00's s4 header: table 0 = body, tail set 1 at byte 8, shiny set 1 at byte 14, nothing else (asserted)"""
    import paths
    sys.path.insert(0, paths.GU_PY)
    import arcpack
    from romfs import RomFS
    d = [d for p, t, d in arcpack.read(RomFS(paths.GU_ROMFS).read(GU_ARC))[1] if p.endswith('hagi_s4_em024_00')][0]
    want = bytearray([0xff] * 20)
    want[KIND_BYTE['tail'] - 6], want[KIND_BYTE['shiny'] - 6] = d[KIND_BYTE['tail']], d[KIND_BYTE['shiny']]
    assert d[6:26] == bytes(want) and 0xff not in (d[KIND_BYTE['tail']], d[KIND_BYTE['shiny']]), d[6:26].hex()


def files():
    """{manifest field: data} for fields 46..50 (hagi s0..s4)"""
    gu_layout()
    exe = hagi4u.exe()
    gu_item = items_em024_01.materials().gu_item
    recs = {'body': hagi4u.carve_record_4u(exe, EM_4U, 0), 'tail': hagi4u.carve_record_4u(exe, EM_4U, 1),
            'shiny': hagi4u.shiny_record_4u(exe, EM_4U)}
    t = {}
    for kind, rec in recs.items():
        low, high, g, _ = hagi4u.record_4u(exe, rec)
        assert low == 0 and high and g, kind
        rows = [(n, c, gu_item(item)) for n, c, item in hagi4u.table_4u(exe, g)]
        assert all(r[2] is not None for r in rows), (kind, rows)
        t[kind] = rows
    filler = hagi4u.filler()
    out = {46: filler, 47: filler, 48: filler, 49: filler}
    out[50] = hagi4u.hagi([t['body'], t['tail'], t['shiny']], {KIND_BYTE['tail']: 1, KIND_BYTE['shiny']: 2})
    return out


if __name__ == '__main__':
    hagi4u.show(files())
