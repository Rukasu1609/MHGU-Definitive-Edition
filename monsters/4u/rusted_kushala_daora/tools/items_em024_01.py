"""items_em024_01.py : Rusted Kushala Daora materials and break rewards for module/items.c and module/gear.c -> data file
sections TBLA + TXTA (its 5 items APPENDED after Plum Daimyo Hermitaur's, notes/items-append.md) and BUI4
(tools/portdata.py, tools/items4u.py).
  items_em024_01.py          write the sections
  items_em024_01.py show     print them only
Materials (C, 2026-12-10: 4U item names and its carve / shiny / break tables and gear recipes): the 4U items named for
Rusted Kushala Daora, in 4U ID order -> GU 3168..3172 (allocations.toml rusted_kushala_daora items): Steelrust
Drakeshell, Silverpeak Corona, Steelrust Claw, Maelstriker Wing, Steelrust Scale, all G rank (4U em 82's own items are
in its G tables only; its high-rank tables are Kushala Daora's items, C). GU has none of them (C, by English name). GU
category: the most common category of the GU items with the same icon (Emerald Congalala's rule).
Break rewards (C, 2026-12-10): 4U lookup items4u.breaks_em of em 82 at rank 3 (G), groups 0 head (Daora Hardhorn,
Silverpeak Corona, Lrg Elder Dragon Gem) and 1 wings (Daora Fellwing, Maelstriker Wing, Steelrust Claw), mapped to GU
Kushala Daora's own G record (result.arc bui_s4 em 0x18): cond 20 its horn items (Daora Hardhorn ...), 30 its wing /
claw items (Daora Fellwing ...); the same two in bui_s2 (C for the conditions and items, S for the part names). 4U
groups 2 / 3 are the next table rows (Dalamadur's items, another monster's) and not read. Its rank-2 (high) groups 0 / 1
are Kushala Daora's own (asserted) and its quests are G only: no BUI2. G (4U rank 3) -> BUI4.
"""
import collections, os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/rusted_kushala_daora
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import paths
sys.path.insert(0, paths.GU_PY)
import gear4u, items4u, portdata
from items4u import EXE, LANGS, text_4u
from romfs import RomFS

NAME, EM4U, EM4U_PARENT = 'rusted_kushala_daora', 82, 31
# 4U IDs (text_4u, C). Order = GU IDs from 3168: never reorder once released (saves keep them).
ITEMS_4U = [1434,   # Steelrust Drakeshell
            1435,   # Silverpeak Corona
            1436,   # Steelrust Claw
            1437,   # Maelstriker Wing
            1438]   # Steelrust Scale
# the other 4U items of its carve, shiny and break tables and of its gear recipes -> GU items of the same English name
# (C, GU itemData_eng; checked by check_other)
OTHER_4U_GU = {640: 1552,    # Daora Gem
               830: 2133,    # Old Dragon Treasure
               1429: 1545,   # Daora Hardhorn
               1430: 1543,   # Daora Fellwing
               1431: 1548,   # Daora Lash
               1433: 1551,   # Daora Hardclaw
               1442: 1582,   # Fire Dragon Hardclaw
               1608: 419,    # Lrg ElderDragon Bone
               1609: 1553,   # Lrg Elder Dragon Gem
               1630: 402,    # Flutterfly
               1635: 330,    # Eltalite Ore
               1636: 331,    # Meldspar Ore
               1637: 327}    # Allfire Stone
NO_GU_4U = set()   # every other item of its tables is a GU item
BREAK_GROUPS = [(0, 20), (1, 30)]                        # (4U group, GU cond): head, wings
RANKS_4U = (3,)                                          # G only


def categories(R, exe):
    """{4U id: GU category} = the most common category among the GU items with the 4U item's icon"""
    d = gear4u.gu_arc(R.read('/nativeNX/loc/arc/resident.arc'))['table\\itemData']
    names = gear4u.gmd(gear4u.gu_arc(R.read('/nativeNX/eng/arc/resident_eng.arc'))['eng\\table\\itemData_eng'])
    by_icon = collections.defaultdict(collections.Counter)
    for i in range(struct.unpack_from('<I', d, 4)[0]):
        r = d[8 + 44 * i:8 + 44 * (i + 1)]
        if r[4] == 0 and names[2 * i] not in ('DUMMY', ''):           # materials (type 0) with a name
            by_icon[r[0x10]][r[0x1b]] += 1
    out = {}
    for k in ITEMS_4U:
        icon = items4u.item_4u(exe, k)[1]
        assert by_icon[icon], '4U item %d: no GU material has icon %d' % (k, icon)
        out[k] = by_icon[icon].most_common(1)[0][0]
    return out


def check_other(R):
    """every OTHER_4U_GU pair has the same English name in both games; none of ITEMS_4U is a GU item"""
    gn = gear4u.gmd(gear4u.gu_arc(R.read('/nativeNX/eng/arc/resident_eng.arc'))['eng\\table\\itemData_eng'])
    n4 = text_4u('eng')[0]
    bad = [(k, n4[k], g, gn[2 * g]) for k, g in OTHER_4U_GU.items() if n4[k] != gn[2 * g]]
    assert not bad, 'OTHER_4U_GU names differ: %s' % bad
    assert not {n4[k] for k in ITEMS_4U} & set(gn[0::2]), 'a GU item has the name of one of its materials'


def materials(R=None, exe=None):
    R = R or RomFS(paths.GU_ROMFS)
    exe = exe or open(EXE, 'rb').read()
    check_other(R)
    return items4u.Materials(NAME, [(k, c) for k, c in categories(R, exe).items()], (), OTHER_4U_GU, NO_GU_4U)


def main():
    R = RomFS(paths.GU_ROMFS)
    exe = open(EXE, 'rb').read()
    text = {lang: text_4u(lang) for lang in LANGS}
    m = materials(R, exe)
    out = list(m.append_sections(exe, text, R))
    ident = lambda k: k
    assert items4u.breaks_em(exe, EM4U, BREAK_GROUPS, 2, ident) == \
        items4u.breaks_em(exe, EM4U_PARENT, BREAK_GROUPS, 2, ident), 'its high-rank breaks are no longer Kushala\'s'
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
