"""items_em007_05.py : White Monoblos' materials and break rewards for module/items.c and module/gear.c -> data file
sections TBLA + TXTA (his 3 items APPENDED after Oroshi Kirin's, notes/items-append.md) and BUI4 (tools/portdata.py,
tools/items4u.py).
  items_em007_05.py          write the sections
  items_em007_05.py show     print them only
Materials (C, 2026-12-14: 4U item names and his carve / shiny / break tables): the 4U items named for White Monoblos plus
his horn (Argent Stouthorn: his break group 2, C), in 4U ID order -> GU 3195..3197 (allocations.toml white_monoblos
items). Monoblos Heart (4U 1551) is Monoblos' item (GU 3047, monsters/4u/monoblos/tools/items_em007_01.py); Vile / Pure
Frenzy Crystal of his break group 1 have no GU part (left out, as Monoblos'). GU category: the most common category of
the GU items with the same icon (as Monoblos').
Break rewards (C): 4U lookup items4u.breaks_em of em 102 (4U base 1116 = em101's + 16, groups 0 body, 1 frenzy
crystals, 2 horn, 3 back), mapped to GU Diablos' own break record conds 10 / 20 / 30 (Monoblos' BREAK_GROUPS). 4U em102
has G tables only (rank 3) -> BUI4 (module/items.c: GU file bui_s<rank>).
"""
import collections, os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/white_monoblos
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
sys.path.insert(0, os.path.join(ROOT, 'monsters', '4u', 'monoblos', 'tools'))
import paths
sys.path.insert(0, paths.GU_PY)
import items4u, portdata
import items_em007_01 as MB                         # Monoblos' (his Monoblos Heart, the shared rules)
from items4u import EXE, LANGS, text_4u
from romfs import RomFS

NAME, EM4U = 'white_monoblos', 102
# 4U IDs (text_4u, C). Order = GU IDs from 3195: never reorder once released (saves keep them).
ITEMS_4U = [1552,   # W.Monoblos Cortex
            1553,   # W.Monoblos Chine
            1554]   # Argent Stouthorn
# the other 4U items of his break, carve and shiny tables -> GU items: Monoblos' pairs (same English names, checked
# there) and his Monoblos Heart (Monoblos' appended item)
OTHER_4U_GU = dict(MB.OTHER_4U_GU)
NO_GU_4U = set()
BREAK_GROUPS = MB.BREAK_GROUPS                 # (4U group, GU cond): body, horn, back (GU Diablos' layout)
RANKS_4U = (3,)                                # G only (4U em102 has no Low / High tables, C)


def categories(R, exe):
    """{4U id: GU category}: Monoblos' rule (the most common category of the GU materials with the item's icon)"""
    keep = MB.ITEMS_4U
    try:
        MB.ITEMS_4U = ITEMS_4U
        return MB.categories(R, exe)
    finally:
        MB.ITEMS_4U = keep


def materials(R=None, exe=None):
    R = R or RomFS(paths.GU_ROMFS)
    exe = exe or open(EXE, 'rb').read()
    MB.check_other(R)
    mb = MB.materials(R, exe)
    other = dict(OTHER_4U_GU)
    other[1551] = mb.gu_item(1551)                   # Monoblos Heart = Monoblos' 3047
    assert other[1551] == 3047, other[1551]
    return items4u.Materials(NAME, [(k, c) for k, c in categories(R, exe).items()], (), other, NO_GU_4U)


def main():
    R = RomFS(paths.GU_ROMFS)
    exe = open(EXE, 'rb').read()
    text = {lang: text_4u(lang) for lang in LANGS}
    m = materials(R, exe)
    out = list(m.append_sections(exe, text, R))
    for rank in RANKS_4U:
        brk = items4u.breaks_em(exe, EM4U, BREAK_GROUPS, rank, m.gu_item)
        assert len(brk) == len(BREAK_GROUPS) and all(i is not None for _, es in brk for _, _, i in es), rank
        out.append(items4u.bui_section(brk, items4u.RANK_4U_GU[rank]))
    if sys.argv[1:] == ['show']:
        for s in out: print(s.tag, portdata.decode(s.tag, s.bytes()))
        return
    for s in out: print('wrote', portdata.write_section(NAME, s))


if __name__ == '__main__':
    main()
