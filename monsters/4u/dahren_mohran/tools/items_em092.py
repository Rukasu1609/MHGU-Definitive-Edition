"""items_em092.py : Dah'ren Mohran materials and break rewards for module/items.c and module/gear.c -> data file sections
TBLA + TXTA (its 18 items APPENDED after Rusted Kushala Daora's, notes/items-append.md), TBLA-categories +
TXTA-categories (its own material categories: items4u.category_sections) and BUI1 / BUI2 / BUI4 (tools/portdata.py,
tools/items4u.py).
  items_em092.py          write the sections
  items_em092.py show     print them only
Materials (C, 2026-12-10: 4U item names and its carve / break tables, gear recipes): the 4U items named for Dah'ren
Mohran, in 4U ID order -> GU 3173..3188 (allocations.toml dahren_mohran items), then 949 / 1711 (Dah'ren Mohran Scrap /
Scrap+) -> 3189 / 3190: since upstream's scrap rule (2026-12-14, notes/gear-weapons.md "Scraps") its gear gives them
(tools/weapons4u.py SCRAP_FAMILY; before, left out as no GU system read them). GU has none of them (C, by English
name; GU has no Dah'ren / Jhen Mohran). Left out: 1791 / 1792 Mohran Rockskin / Allbrace (Jhen Mohran's G items: its
Yamato G armor, not Dah'ren's tables). GU category value: the most common value of the GU items with the same icon
(Emerald Congalala's rule). Categories: its own (GU has no Mohran; items4u.OWN_CATEGORY, as Gogmazios').
Break rewards (C, 2026-12-10): 4U lookup items4u.breaks_em of em 46, groups 0 horn (Brutal Horn ...), 1 and 2 the two
back / shell breaks (equal lists: Shell / Carapace / Rockskin, Bloodscale, Elder Dragon Blood, ore), 3 the arms / fin
braces (Brace ...). 4U groups 4 / 5 are the next rows (Lagombi's, the Frenzy's) and not read. Ranks: 4U rank 1 = low
(its low quests' rank byte +0x8a = 1, C; rank 0 is a copy of rank 2, unused), 2 high, 3 G -> BUI1 / BUI2 / BUI4
(module/items.c: GU's bui_s1 / s2 / s4). GU cond per group: 10 x (group + 2) (Dalamadur's rule, module-defined: the
own class sets them, notes/plan.md Module work; G).
"""
import collections, os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/dahren_mohran
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import paths
sys.path.insert(0, paths.GU_PY)
import gear4u, items4u, portdata
from items4u import EXE, LANGS, text_4u
from romfs import RomFS

NAME, EM4U = 'dahren_mohran', 46
# 4U IDs (text_4u, C). Order = GU IDs from 3173: never reorder once released (saves keep them).
ITEMS_4U = [650,    # D.Mohran Shell
            651,    # D.Mohran Carapace
            652,    # D.Mohran Bloodscale
            653,    # D.Mohran Bloodscale+
            654,    # D.Mohran Brace
            655,    # D.Mohran Brace+
            656,    # Brutal Horn
            657,    # Brutal Horn+
            658,    # Dah'renstone
            659,    # Earth Dragongem
            879,    # D.Mohran Ticket
            1493,   # D.Mohran Rockskin
            1494,   # D.Mohran Heavyscale
            1495,   # Brutal Biter
            1496,   # D.Mohran Allbrace
            1497,   # Earth Dragonsphire
            949,    # Dah'ren Mohran Scrap   (the scraps its gear gives: tools/weapons4u.py SCRAP_FAMILY, 2026-12-15)
            1711]   # Dah'renMohran Scrap+
# the other 4U items of its carve and break tables -> GU items of the same English name (C, checked by check_other)
OTHER_4U_GU = {210: 325,     # Dragonite Ore
               218: 334,     # Fucium Ore
               281: 442,     # Elder Dragon Blood
               1636: 331,    # Meldspar Ore
               317: 436,     # Sharp Fang      (back mining points 3 / 4, 2026-12-10: same English name in GU, C)
               810: 2094,    # Monster Guts
               1619: 437}    # Crushing Fang
NO_GU_4U = set()   # every other item of its tables is a GU item
BREAK_GROUPS = [(0, 20), (1, 30), (2, 40), (3, 50)]     # (4U group, GU cond): horn, back, back, braces
RANK_GU = {1: 1, 2: 2, 3: 4}                            # 4U rank -> GU bui_s<r> (docstring)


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
    assert items4u.breaks_em(exe, EM4U, BREAK_GROUPS, 0, ident) == \
        items4u.breaks_em(exe, EM4U, BREAK_GROUPS, 2, ident), 'its rank-0 rows are no longer a copy of the high rows'
    for rank, gu_rank in RANK_GU.items():
        brk = items4u.breaks_em(exe, EM4U, BREAK_GROUPS, rank, m.gu_item)
        assert len(brk) == len(BREAK_GROUPS) and all(i is not None for _, es in brk for _, _, i in es), rank
        out.append(items4u.bui_section(brk, gu_rank))
    cats = items4u.category_sections(m, EM4U, exe)
    if sys.argv[1:] == ['show']:
        for s in out + list(cats): print(s.tag, portdata.decode(s.tag, s.bytes()))
        return
    for s in out: print('wrote', portdata.write_section(NAME, s))
    for s in cats: print('wrote', portdata.write_section(NAME, s, 'categories'))


if __name__ == '__main__':
    main()
