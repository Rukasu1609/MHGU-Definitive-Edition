"""hagi_em001_01.py : Pink Rathian carve tables from 4U for the em001_01 arc (manifest fields 46-50 =
enemy\\hagi\\hagi_s0..s4_em001_01, tools/build_em001_01_arc.py). Format and 4U tables: tools/hagi4u.py.

  hagi_em001_01.py       print the tables

4U em 3 is High and G rank (low null, C, 2026-12-01): carve point 0 = body, point 1 = tail, shiny drop set 0. Layout as
GU em001_00's own s2 / s4 (GU Rathian: body = table 0, tail set 1 at header byte 8, shiny set 1 at byte 14, one set
each, C), written as Black Diablos' (tables body, tail, shiny). Her carve points 2 / 3 and shiny set 1 are the next
family member's records (A.Rathalos items: Azure Rathalos', C, review 2026-12-01; Red Khezu's point 1 likewise), not
hers. s0 / s1 / s3 = GU's filler (her quests are High and G rank); items via tools/items_em001_01.py.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core tools
sys.path.insert(0, HERE)
import hagi4u, items_em001_01
from hagi4u import KIND_BYTE

EM_4U = 3


def files():
    """{manifest field: data} for fields 46..50 (hagi s0..s4)"""
    exe = hagi4u.exe()
    gu_item = items_em001_01.materials().gu_item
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
