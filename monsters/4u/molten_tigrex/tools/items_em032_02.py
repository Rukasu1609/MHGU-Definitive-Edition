"""items_em032_02.py : Molten Tigrex materials and break rewards for module/items.c and module/gear.c -> data file
sections TBLA + TXTA (his 12 items APPENDED after Brute Tigrex's, notes/items-append.md) and BUI2 / BUI4
(tools/portdata.py, tools/items4u.py; Brute Tigrex's items_em032_01.py is the template).
  items_em032_02.py          write the sections
  items_em032_02.py show     print them only
Materials (C, 2026-12-14: 4U item names and his carve / shiny / break tables, notes/plan.md 8): the 4U items named for
Molten Tigrex, in 4U ID order -> GU 3206..3217 (allocations.toml molten_tigrex items): M.Tigrex Scale+, Carapace,
Blastclaw, Fang+, Tail, Pulsating Blastheart (High Rank, 4U 582..587) and M.Tigrex Shard, Cortex, Hardfang, Trigger,
Lash, Dire Blastheart (G rank, 4U 1311..1316). None is a GU item (asserted). GU category: the most common category of
the GU items with the same icon.
Break rewards (C): 4U lookup items4u.breaks_em of em 80 (scratch molten/brk.py, 2026-12-14). His groups: 0 = body
(M.Tigrex Carapace / Fang+ / Scale+ / Tail / Pulsating Blastheart: Tigrex's group-0 layout), 1 = head (M.Tigrex Fang+
/ Tigrex Maw / M.Tigrex Carapace / Blastheart: the item mix of Tigrex's head group 2), 2 = claws (M.Tigrex Blastclaw /
Trigger 100 %: Tigrex's claws are its group 3); his groups 3 / 4 read on into the next em's table (Kushala's items:
not his). Mapped to GU Tigrex's own break record (result.arc bui_s2 / bui_s4 em 0x20: cond 10 body, 20 head, 30 claws,
C) by that item mix (S). High (4U rank 2) -> BUI2, G (rank 3) -> BUI4.
"""
import collections, os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/molten_tigrex
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import paths
sys.path.insert(0, paths.GU_PY)
import gear4u, items4u, portdata
from items4u import EXE, LANGS, text_4u
from romfs import RomFS

NAME, EM4U = 'molten_tigrex', 80
# 4U IDs (text_4u, C). Order = GU IDs from 3206: never reorder once released (saves keep them).
ITEMS_4U = [582,    # M.Tigrex Scale+
            583,    # M.Tigrex Carapace
            584,    # M.Tigrex Blastclaw
            585,    # M.Tigrex Fang+
            586,    # M.Tigrex Tail
            587,    # Pulsating Blastheart
            1311,   # M.Tigrex Shard
            1312,   # M.Tigrex Cortex
            1313,   # M.Tigrex Hardfang
            1314,   # M.Tigrex Trigger
            1315,   # M.Tigrex Lash
            1316]   # Dire Blastheart
# the other 4U items of his carve, shiny and break tables -> GU items of the same English name (C, GU itemData_eng;
# checked by check_other)
OTHER_4U_GU = {577: 1390,    # Tigrex Maw
               825: 2128,    # Wyvern Tear
               826: 2129,    # Large Wyvern Tear
               1306: 1391}   # Tigrex Mantle
NO_GU_4U = set()
BREAK_GROUPS = [(0, 10), (1, 20), (2, 30)]     # (4U group, GU cond): body, head, claws (GU Tigrex's layout)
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
    assert all(n4[k].startswith('M.Tigrex') or 'Blastheart' in n4[k] for k in ITEMS_4U), [n4[k] for k in ITEMS_4U]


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
