"""hagi_em007_02.py : Black Diablos carve tables from 4U for the em007_02 arc (manifest fields 46-50 =
enemy\\hagi\\hagi_s0..s4_em007_02, tools/build_em007_02_arc.py). Format and 4U tables: tools/hagi4u.py.

  hagi_em007_02.py       print the tables

4U em 100 is G rank only (low and High null, C, 2026-11-28): carve point 0 = body, point 1 = tail, one shiny drop set.
Layout = GU em007_00's own s4 (GU Diablos: body = table 0, tail set 1 at header byte 8, shiny set 1 at byte 14, as
Monoblos'). s4 = G, s0..s3 = GU's filler (his quests are G rank only); items via tools/items_em007_02.py.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core tools
sys.path.insert(0, HERE)
import hagi4u, items_em007_02
from hagi4u import KIND_BYTE

EM_4U = 100


def files():
    """{manifest field: data} for fields 46..50 (hagi s0..s4)"""
    exe = hagi4u.exe()
    gu_item = items_em007_02.materials().gu_item
    recs = {'body': hagi4u.carve_record_4u(exe, EM_4U, 0), 'tail': hagi4u.carve_record_4u(exe, EM_4U, 1),
            'shiny': hagi4u.shiny_record_4u(exe, EM_4U)}
    t = {}
    for kind, rec in recs.items():
        low, high, g, _ = hagi4u.record_4u(exe, rec)
        assert low == 0 and high == 0 and g, kind
        t[kind] = [(n, c, gu_item(item)) for n, c, item in hagi4u.table_4u(exe, g)]
    filler = hagi4u.filler()
    out = {46: filler, 47: filler, 48: filler, 49: filler}
    out[50] = hagi4u.hagi([t['body'], t['tail'], t['shiny']], {KIND_BYTE['tail']: 1, KIND_BYTE['shiny']: 2})
    return out


if __name__ == '__main__':
    hagi4u.show(files())
