"""items_em002_01.py : Azure Rathalos materials and break rewards for module/items.c and module/gear.c -> data file
sections TBLA + TXTA (his 7 items APPENDED after Pink Rathian's, notes/items-append.md) and BUI2 / BUI4
(tools/portdata.py, tools/items4u.py).
  items_em002_01.py          write the sections
  items_em002_01.py show     print them only
Materials (C, 2026-12-01: 4U item names and his carve / shiny / break tables, notes/plan.md): the 4U items named for
Azure Rathalos, in 4U ID order -> GU 3094..3100 (allocations.toml azure_rathalos items): A.Rathalos Scale+ / Carapace
/ Tail / Wing (High Rank), A.Rathalos Shard / Cortex / Lash (G rank); GU has none of them (no Azure Rathalos). GU
category: the most common category of the GU items with the same icon.
Break rewards (C): 4U lookup items4u.breaks_em of em 4, groups 0 / 2 / 3 / 4, mapped to GU Rathalos' own break record
(result.arc bui_s2 / bui_s4 em 0x2: cond 10 / 20 / 30 / 40 = the item mixes of 4U em002's groups 0 / 2 / 3 / 4, C: the
same items, scratch rk/bui.py; GU retuned some chances and counts), his 4U chances. 4U group 1 (Frenzy crystals) has
no GU part: left out; groups 5..7 are Gold Rathian's rows of the Rath family table (as Pink Rathian's 5..7 are his).
High (4U rank 2) -> BUI2, G (rank 3) -> BUI4.
"""
import collections, os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/azure_rathalos
ROOT = os.path.dirname(os.path.dirname(MON))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import paths
sys.path.insert(0, paths.GU_PY)
import gear4u, items4u, portdata
from items4u import EXE, LANGS, text_4u
from romfs import RomFS

NAME, EM4U = 'azure_rathalos', 4
# 4U IDs (text_4u, C). Order = GU IDs from 3094: never reorder once released (saves keep them).
ITEMS_4U = [510,    # A.Rathalos Scale+
            511,    # A.Rathalos Carapace
            512,    # A.Rathalos Tail
            513,    # A.Rathalos Wing
            1280,   # A.Rathalos Shard
            1281,   # A.Rathalos Cortex
            1282]   # A.Rathalos Lash
# the other 4U items of his carve, shiny and break tables -> GU items of the same English name (C, GU itemData_eng;
# checked by check_other)
OTHER_4U_GU = {278: 433,    # Wyvern Claw
               292: 461,    # Inferno Sac
               508: 1213,   # Rathalos Plate
               509: 1214,   # Rathalos Ruby
               517: 1232,   # Rath Wingtalon
               518: 1234,   # Rath Marrow
               519: 1235,   # Rath Medulla
               825: 2128,   # Wyvern Tear
               826: 2129,   # Large Wyvern Tear
               1268: 1233,  # Rath Wingtalon+
               1279: 1215,  # Rathalos Mantle
               1600: 462}   # Conflagrant Sac
NO_GU_4U = set()   # every other item of his tables is a GU item (the Frenzy group is left out)
BREAK_GROUPS = [(0, 10), (2, 20), (3, 30), (4, 40)]   # (4U group, GU cond): GU Rathalos' layout (4U em002's 0 / 2..4)
RANKS_4U = (2, 3)                                      # High, G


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
    """every OTHER_4U_GU pair has the same English name in both games"""
    gn = gear4u.gmd(gear4u.gu_arc(R.read('/nativeNX/eng/arc/resident_eng.arc'))['eng\\table\\itemData_eng'])
    n4 = text_4u('eng')[0]
    bad = [(k, n4[k], g, gn[2 * g]) for k, g in OTHER_4U_GU.items() if n4[k] != gn[2 * g]]
    assert not bad, 'OTHER_4U_GU names differ: %s' % bad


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
