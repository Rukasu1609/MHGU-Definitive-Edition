"""items_em032_01.py : Brute Tigrex materials and break rewards for module/items.c and module/gear.c -> data file
sections TBLA + TXTA (his 8 items APPENDED after White Monoblos', notes/items-append.md) and BUI2 / BUI4
(tools/portdata.py, tools/items4u.py; Blue Yian Kut-Ku's items_em008_01.py is the template).
  items_em032_01.py          write the sections
  items_em032_01.py show     print them only
Materials (C, 2026-12-14: 4U item names and his carve / shiny / break tables, notes/plan.md 8): the 4U items named for
Brute Tigrex, in 4U ID order -> GU 3198..3205 (allocations.toml brute_tigrex items): B.Tigrex Scale+, Carapace, Claw+,
Fang+ (High Rank, 4U 578..581) and B.Tigrex Shard, Cortex, Hardfang, Hardclaw (G rank, 4U 1307..1310). None is a GU
item (asserted). GU category: the most common category of the GU items with the same icon.
Break rewards (C): 4U lookup items4u.breaks_em of em 12. His groups are not Tigrex's order (C, scratch brk.py): 4U
em 12 group 0 = body (B.Tigrex Carapace / Fang+ / Scale+ / Tigrex Tail / Maw, Tigrex's group 0 layout), 1 = Frenzy
crystals (no GU part: left out, as every port), 2 = claws (B.Tigrex Claw+ 100 %; Tigrex's claws are its group 3), 3 =
head (B.Tigrex Fang+ / Tigrex Maw / Scalp / B.Tigrex Carapace; Tigrex's head is its group 2). Mapped to GU Tigrex's own
break record (result.arc bui_s2 / bui_s4 em 0x20: cond 10 body, 20 head, 30 claws, C: the item mixes of 4U em011's
groups 0 / 2 / 3, monsters/4u/apex/tools/items_apex.py). High (4U rank 2) -> BUI2, G (rank 3) -> BUI4.
"""
import collections, os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/brute_tigrex
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import paths
sys.path.insert(0, paths.GU_PY)
import gear4u, items4u, portdata
from items4u import EXE, LANGS, text_4u
from romfs import RomFS

NAME, EM4U = 'brute_tigrex', 12
# 4U IDs (text_4u, C). Order = GU IDs from 3198: never reorder once released (saves keep them).
ITEMS_4U = [578,    # B.Tigrex Scale+
            579,    # B.Tigrex Carapace
            580,    # B.Tigrex Claw+
            581,    # B.Tigrex Fang+
            1307,   # B.Tigrex Shard
            1308,   # B.Tigrex Cortex
            1309,   # B.Tigrex Hardfang
            1310]   # B.Tigrex Hardclaw
# the other 4U items of his carve, shiny and break tables -> GU items of the same English name (C, GU itemData_eng;
# checked by check_other)
OTHER_4U_GU = {571: 1381,    # Tigrex Tail
               576: 1389,    # Tigrex Scalp
               577: 1390,    # Tigrex Maw
               825: 2128,    # Wyvern Tear
               826: 2129,    # Large Wyvern Tear
               1305: 1382,   # Tigrex Lash
               1306: 1391}   # Tigrex Mantle
NO_GU_4U = set()
BREAK_GROUPS = [(0, 10), (3, 20), (2, 30)]     # (4U group, GU cond): body, head, claws (GU Tigrex's layout)
RANKS_4U = (2, 3)                              # High, G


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
    assert not {n4[k] for k in ITEMS_4U} & set(gn[0::2]), 'a GU item has the name of one of his materials'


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
