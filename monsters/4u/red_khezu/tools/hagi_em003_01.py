"""hagi_em003_01.py : Red Khezu carve tables from 4U for the em003_01 arc (manifest fields 46-50 =
enemy\\hagi\\hagi_s0..s4_em003_01, tools/build_em003_01_arc.py). Format and 4U tables: tools/hagi4u.py.

  hagi_em003_01.py       print the tables

4U em 37 is High and G rank (low null, C, 2026-11-29): carve point 0 = body and one shiny drop set; Khezu has no tail
to carve (his carve point 1 is the next family's record, Basarios' items, C; GU em003_00's own s2 has no tail table
either). Layout = GU em003_00's own s2 / s4 (body = table 0, shiny set 1 at header byte 14); s0 / s1 / s3 = GU's
filler (his quests are High and G rank); items via tools/items_em003_01.py.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core tools
sys.path.insert(0, HERE)
import hagi4u, items_em003_01
from hagi4u import KIND_BYTE

EM_4U = 37


def files():
    """{manifest field: data} for fields 46..50 (hagi s0..s4)"""
    exe = hagi4u.exe()
    gu_item = items_em003_01.materials().gu_item
    recs = {'body': hagi4u.carve_record_4u(exe, EM_4U, 0), 'shiny': hagi4u.shiny_record_4u(exe, EM_4U)}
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
        out[field] = hagi4u.hagi([t['body', rank], t['shiny', rank]], {KIND_BYTE['shiny']: 1})
    return out


if __name__ == '__main__':
    hagi4u.show(files())
