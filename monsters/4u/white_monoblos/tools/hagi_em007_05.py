"""hagi_em007_05.py : White Monoblos carve tables from 4U for the em007_05 arc (manifest fields 46-50 =
enemy\\hagi\\hagi_s0..s4_em007_05, tools/build_em007_05_arc.py). Format and 4U tables: tools/hagi4u.py.

  hagi_em007_05.py       print the tables

4U em 102 is G rank only (low and high null, C, 2026-12-14): carve point 0 = body, point 1 = tail, one shiny drop set.
Layout = Monoblos' (GU em007_00's own s4: body = table 0, tail set 1 at header byte 8, shiny set 2 at byte 14):
s4 = G, s0..s3 = GU's filler (Oroshi Kirin's rule for a G-only subspecies); items via tools/items_em007_05.py.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core tools
sys.path.insert(0, HERE)
import hagi4u, items_em007_05
from hagi4u import KIND_BYTE

EM_4U = 102


def files():
    """{manifest field: data} for fields 46..50 (hagi s0..s4)"""
    exe = hagi4u.exe()
    gu_item = items_em007_05.materials().gu_item
    recs = {'body': hagi4u.carve_record_4u(exe, EM_4U, 0), 'tail': hagi4u.carve_record_4u(exe, EM_4U, 1),
            'shiny': hagi4u.shiny_record_4u(exe, EM_4U)}
    t = {}
    for kind, rec in recs.items():
        low, high, g, _ = hagi4u.record_4u(exe, rec)
        assert not low and not high and g, kind
        rows = [(n, c, gu_item(item)) for n, c, item in hagi4u.table_4u(exe, g)]
        assert all(r[2] is not None for r in rows), (kind, rows)
        t[kind] = rows
    filler = hagi4u.filler()
    out = {46: filler, 47: filler, 48: filler, 49: filler}
    out[50] = hagi4u.hagi([t['body'], t['tail'], t['shiny']], {KIND_BYTE['tail']: 1, KIND_BYTE['shiny']: 2})
    return out


if __name__ == '__main__':
    hagi4u.show(files())
