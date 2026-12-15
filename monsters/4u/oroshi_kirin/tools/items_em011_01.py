"""items_em011_01.py : Oroshi Kirin materials and break rewards for module/items.c and module/gear.c -> data file sections
TBLA + TXTA (its 4 items APPENDED after Dah'ren Mohran's, notes/items-append.md) and BUI4 (tools/portdata.py,
tools/items4u.py).
2026-12-15: its items moved to GU 3191..3194 (upstream's palico scraps took 3112..3136, never released); the IDs
below are the 0.2.0 / 0.4.0 ones (3150..3153 = now 3191..3194).
0.4.0 (2026-12-14, the user's decision): Kirin Icehorn (4U 632) added as GU 3153 for the High Rank gear (Kirin U,
Frostsword, Frigid Kirin); 4U gives it no source the port has, so its source is a stand-in (build_em011_01_quest.py
ICEHORN_FOR, notes/plan.md 12). The text below is the 0.2.0 state.
  items_em011_01.py          write the sections
  items_em011_01.py show     print them only
Materials (C, 2026-12-14: 4U item names, its carve / shiny / break tables and the Kirin Z recipes): the 4U items named
for Oroshi Kirin that its one quest (G, m01010) gives -> GU 3150 / 3151 / 3152 (allocations.toml oroshi_kirin items):
Kirin Ice Peak (horn break, G), Kirin Frostlash (carve, G), Kirin Frost Tail (4U's High Rank carve, but also a reward of
m01010's rows, C: quest4u.rem_4u). GU has none of them (C, by English name). Its High Rank horn Kirin Icehorn (4U 632)
only drops from a High Rank horn break, and 4U has no High Rank Oroshi Kirin quest: left out (no source; the Kirin U
armor that needs it is left out too). GU
category: the most common category of the GU items with the same icon (Emerald Congalala's rule).
Break rewards (C, 2026-12-14): 4U lookup items4u.breaks_em of em 35 at rank 3 (G), group 0 = the horn (Kirin Ice Peak
100 %), mapped to GU Kirin's own G record (result.arc bui_s4 em 0x0b): cond 20 = its horn items (Kirin Azure Peak 80 /
Kirin Thunderlash .. , C for the cond and items, S for "horn"). 4U groups 1 / 2 of em 35 hold other monsters' items
(Ruby Basarios / Khezu rows: the next table rows, as Rusted's) and are not read. G (4U rank 3) -> BUI4.
"""
import collections, os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/oroshi_kirin
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import paths
sys.path.insert(0, paths.GU_PY)
import gear4u, items4u, portdata
from items4u import EXE, LANGS, text_4u
from romfs import RomFS

NAME, EM4U = 'oroshi_kirin', 35
# 4U IDs (text_4u, C). Order = GU IDs from 3191 (3150 before 2026-12-15): never reorder once released (saves keep them).
ITEMS_4U = [1455,   # Kirin Ice Peak
            1456,   # Kirin Frostlash
            633,    # Kirin Frost Tail (added after the ID plan's 3150 / 3151: m01010's rewards hold it)
            632]    # Kirin Icehorn (0.4.0, the user's decision 2026-12-14: build the High Rank gear; its source is
                    # build_em011_01_quest.py ICEHORN_FOR, a stand-in, not 4U)
# the other 4U items of its G carve, shiny and break tables and of the Kirin Z recipes -> GU items of the same English
# name (C, GU itemData_eng; checked by check_other)
OTHER_4U_GU = {217: 332,     # Novacrystal
               281: 442,     # Elder Dragon Blood
               628: 1528,    # Kirin Hide+
               830: 2133,    # Old Dragon Treasure
               1296: 740,    # Garuga Lash
               1451: 1529,   # Kirin Finehide
               1452: 1535,   # Kirin Azure Peak
               1453: 1531,   # Platinum Mane
               1602: 467,    # Cryo Sac
               1638: 333}    # Purecrystal
NO_GU_4U = {1464, 1554}             # R.Basarios Fellwing, Argent Stouthorn
                                    # (recipe items of monsters GU lacks: gear_em011_01.py SUBSTITUTES)
BREAK_GROUPS = [(0, 20)]                                 # (4U group, GU cond): horn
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
    """every OTHER_4U_GU pair has the same English name in both games; none of ITEMS_4U / NO_GU_4U is a GU item"""
    gn = gear4u.gmd(gear4u.gu_arc(R.read('/nativeNX/eng/arc/resident_eng.arc'))['eng\\table\\itemData_eng'])
    n4 = text_4u('eng')[0]
    bad = [(k, n4[k], g, gn[2 * g]) for k, g in OTHER_4U_GU.items() if n4[k] != gn[2 * g]]
    assert not bad, 'OTHER_4U_GU names differ: %s' % bad
    assert not {n4[k] for k in ITEMS_4U + sorted(NO_GU_4U)} & set(gn[0::2]), 'a GU item has the name of one of them'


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
