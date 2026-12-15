"""hagi_em008_01.py : Blue Yian Kut-Ku carve tables from 4U for the em008_01 arc (manifest fields 46-50 =
enemy\\hagi\\hagi_s0..s4_em008_01, tools/build_em008_01_arc.py). Format and 4U tables: tools/hagi4u.py.

  hagi_em008_01.py       print the tables

4U em 8 is High and G rank (low null, C, 2026-11-28): carve point 0 = body and one shiny drop set; his carve point 1 is
the family's tail record (the Gypceros' items: Kut-Ku has no tail to carve, C: GU em008_00's own s2 has none either).
Layout = GU em008_00's own s2 / s4 (body = table 0, shiny set 1 at header byte 14); s0 / s1 / s3 = GU's filler.
A 4U item GU lacks (Kut-Ku Fellwing, G body 32 %) leaves the table and its chance goes to the most likely item (the
quest rewards' rule, tools/quest4u.py rem_4u; logged); items via tools/items_em008_01.py.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core tools
sys.path.insert(0, HERE)
import hagi4u, items_em008_01
from hagi4u import KIND_BYTE

EM_4U = 8


def files():
    """{manifest field: data} for fields 46..50 (hagi s0..s4)"""
    exe = hagi4u.exe()
    gu_item = items_em008_01.materials().gu_item
    recs = {'body': hagi4u.carve_record_4u(exe, EM_4U, 0), 'shiny': hagi4u.shiny_record_4u(exe, EM_4U)}
    t = {}
    for kind, rec in recs.items():
        low, high, g, _ = hagi4u.record_4u(exe, rec)
        assert low == 0 and high and g, kind
        for rank, p in (('high', high), ('g', g)):
            rows = [[n, c, gu_item(item)] for n, c, item in hagi4u.table_4u(exe, p)]
            gone = [r for r in rows if r[2] is None]
            rows = [r for r in rows if r[2] is not None]
            for r in gone:              # a 4U item GU lacks: its chance goes to the most likely item (quest4u's rule)
                top = max(rows, key=lambda x: x[1])
                top[1] += r[1]
                print('%s %s: a 4U item GU lacks (%d %%) -> item %d' % (kind, rank, r[1], top[2]))
            t[kind, rank] = [tuple(r) for r in rows]
    filler = hagi4u.filler()
    out = {46: filler, 47: filler, 49: filler}
    for field, rank in ((48, 'high'), (50, 'g')):
        out[field] = hagi4u.hagi([t['body', rank], t['shiny', rank]], {KIND_BYTE['shiny']: 1})
    return out


if __name__ == '__main__':
    hagi4u.show(files())
