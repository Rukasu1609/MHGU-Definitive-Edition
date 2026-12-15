"""hagi_em092.py : Dah'ren Mohran carve tables from 4U for its arc (manifest fields 46-50 = enemy\\hagi\\hagi_s0..s4,
tools/hagi4u.py: s1 Low, s2 High, s4 G).

  hagi_em092.py       print the tables

4U (C, hagi4u.carve_record_4u, 2026-12-10): carve points 0 and 1 of em046 are one record (the body: Shell / Bloodscale /
Brutal Horn / Earth Dragongem ...); point 2 is another record = the back mining outcrops (Bloodscale / Shell /
Dragonite Ore / Dah'renstone, high + Fucium Ore, G Meldspar Ore ...; S: ore items, 4U's 'pop' outcrop meshes on the
back). No shiny drop set: shiny_record_4u(46) reads no table (C). GU layout (G): the body table = table 0; the mining
table under GU kind 4 'dropped / mined' set 1 (header byte 8 + 3 x 4). Which GU code reads it on the back outcrops is
module work (notes/plan.md Module work, back mining points). Items through items_em092 (the appended materials) and its
OTHER_4U_GU.
2026-12-10 (C, scratch five/pts.py): 4U 0x82ada4 makes SIX records: four from point 2 (the outcrops), record 4 from
point 4 (table base 0x434) and record 5 from point 3 (base 0x430). Points 3 and 4 have their own tables per rank (not
point 2's). They go under GU kind 4 sets 2 / 3 (header bytes 21 / 22; GU uses both in a few files), read only by
the module (em092_slots_48.c point_new: 4U kind 2 / 3 / 4 -> byte 20 / 21 / 22).
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core tools
sys.path.insert(0, HERE)
import paths
sys.path.insert(0, paths.GU_PY)
import hagi4u, items_em092
from hagi4u import FILLER_4U
from romfs import RomFS

EM4U = 46
BODY, BODY2, MINING, MINING3, MINING4 = 0, 1, 2, 3, 4   # 4U carve points (3 / 4: back records 5 / 4)
MINED_BYTE = 8 + 3 * 4                              # GU kind 4 set 1 (hagi4u docstring)
MINED3_BYTE, MINED4_BYTE = MINED_BYTE + 1, MINED_BYTE + 2   # GU kind 4 sets 2 / 3 (em092_slots_48.c point_new)
RANK_FIELD = {1: 47, 2: 48, 3: 50}                  # 4U rank column (low, high, G) -> manifest field (s1, s2, s4)


def tables_of(exe, rec, gu_item):
    """4U record -> {4U rank: [(count, chance, GU item)]} for the ranks that have a table"""
    out = {}
    for rank, a in zip((1, 2, 3), hagi4u.record_4u(exe, rec)[:3]):
        if not hagi4u.EXE_BASE <= a < hagi4u.EXE_BASE + len(exe): continue
        t = hagi4u.table_4u(exe, a)
        if not t or t == [(1, 100, FILLER_4U)]: continue
        out[rank] = [(n, c, gu_item(item)) for n, c, item in t]
        assert all(i is not None for _, _, i in out[rank]), (hex(rec), rank, t)
    return out


def files(exe=None, gu_item=None):
    """{manifest field: data} for fields 46..50 of its arc"""
    exe = exe or hagi4u.exe()
    if gu_item is None:
        gu_item = items_em092.materials(RomFS(paths.GU_ROMFS), exe).gu_item
    assert hagi4u.carve_record_4u(exe, EM4U, BODY) == hagi4u.carve_record_4u(exe, EM4U, BODY2), 'points 0 / 1 differ'
    body = tables_of(exe, hagi4u.carve_record_4u(exe, EM4U, BODY), gu_item)
    mined = tables_of(exe, hagi4u.carve_record_4u(exe, EM4U, MINING), gu_item)
    mined3 = tables_of(exe, hagi4u.carve_record_4u(exe, EM4U, MINING3), gu_item)
    mined4 = tables_of(exe, hagi4u.carve_record_4u(exe, EM4U, MINING4), gu_item)
    assert sorted(body) == sorted(mined) == sorted(mined3) == sorted(mined4) == [1, 2, 3], \
        (sorted(body), sorted(mined), sorted(mined3), sorted(mined4))
    filler = hagi4u.filler()
    out = {f: filler for f in range(46, 51)}
    for rank, field in RANK_FIELD.items():
        out[field] = hagi4u.hagi([body[rank], mined[rank], mined3[rank], mined4[rank]],
                                 {MINED_BYTE: 1, MINED3_BYTE: 2, MINED4_BYTE: 3})
    return out


if __name__ == '__main__':
    exe = hagi4u.exe()
    gi = items_em092.materials(RomFS(paths.GU_ROMFS), exe).gu_item
    hagi4u.show(files(exe, gi))
