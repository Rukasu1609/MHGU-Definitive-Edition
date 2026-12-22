"""items_em093.py : Great Jaggi materials and break rewards for module/items.c and module/gear.c -> data file sections
TBLA + TXTA (his 6 items APPENDED after Molten Tigrex's, notes/items-append.md) and BUI1 / BUI2 (tools/portdata.py,
tools/items4u.py).
  items_em093.py          write the sections
  items_em093.py show     print them only
Materials (C, 2026-12-14: 4U item names, his carve / break tables): the 4U items named for Great Jaggi that GU lacks, in
4U ID order -> GU 3218..3223 (allocations.toml great_jaggi items). GU has Jaggi Scale / Scale+ / Jaggi Hide and Great
Jaggi Scrap / Scrap+ already (same English names, C): those stay GU's (OTHER_4U_GU), no new item. GU category: the most
common category of the GU items with the same icon (Emerald Congalala's rule).
Break rewards (C, 2026-12-14, scratch gjb/brk.py): 4U's break lookup (items4u.breaks_em) gives em 15 three groups (the
per-em bases step by 12 = 3 groups x 4 ranks from em 13 to em 16): group 0 (G.Jaggi Claw / Hide, Great Jaggi Head,
Screamer Sac, Bird Wyvern Gem), group 1 (Frenzy Shard / Crystal), group 2 (King's Frill, Great Jaggi Head, Screamer
Sac, Bird Wyvern Gem). Group 0 = the capture reward (C: 4U 0x6aaf10 / 0x6ad870 add group 0 on a capture; GU's twin
0x3a6bc4 gives cond 10), group 1 = 4U's frenzied-monster row (C: 0x6aadf8; GU has no frenzied Great Jaggi, left out),
group 2 = the head / frill break (C: his only rewarding break record, emd word 32: part 0, count 3). GU cond of the head
= 20 = {10, 20, 30, ..}[GU break group 1] (GU 0x3a6f54), the group build_em093_arc.py dtbparts() gives his record.
Ranks: 4U rank 1 = low, 2 high (rank 0 is a copy of rank 2, asserted) -> BUI1 / BUI2; no G rank (4U has
no G Great Jaggi quest, C).
"""
import collections, os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/great_jaggi
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import paths
sys.path.insert(0, paths.GU_PY)
import gear4u, items4u, portdata
from items4u import EXE, LANGS, text_4u
from romfs import RomFS

NAME, EM4U = 'great_jaggi', 15
# 4U IDs (text_4u, C). Order = GU IDs from 3218: never reorder once released (saves keep them).
ITEMS_4U = [329,    # G.Jaggi Hide
            330,    # G.Jaggi Hide+
            331,    # G.Jaggi Claw
            332,    # G.Jaggi Claw+
            333,    # King's Frill
            334]    # Great Jaggi Head
# the other 4U items of his carve and break tables -> GU items of the same English name (C, checked by check_other)
OTHER_4U_GU = {324: 586,     # Jaggi Scale
               325: 587,     # Jaggi Scale+
               326: 589,     # Jaggi Hide
               286: 450,     # Screamer Sac
               279: 438,     # Bird Wyvern Gem
               825: 2128,    # Wyvern Tear
               826: 2129,    # Large Wyvern Tear
               911: 2180,    # Great Jaggi Scrap
               1660: 2181}   # Great Jaggi Scrap+
NO_GU_4U = set()   # every other item of his tables is a GU item (items4u's name map)
BREAK_GROUPS = [(0, 10), (2, 20)]                       # (4U group, GU cond): capture, head; group 1 left out
RANK_GU = {1: 1, 2: 2}                                  # 4U rank -> GU bui_s<r> (docstring)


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
    ident = lambda k: k
    assert items4u.breaks_em(exe, EM4U, BREAK_GROUPS, 0, ident) == \
        items4u.breaks_em(exe, EM4U, BREAK_GROUPS, 2, ident), 'its rank-0 rows are no longer a copy of the high rows'
    for rank, gu_rank in RANK_GU.items():
        brk = items4u.breaks_em(exe, EM4U, BREAK_GROUPS, rank, m.gu_item)
        assert len(brk) == len(BREAK_GROUPS) and all(i is not None for _, es in brk for _, _, i in es), rank
        out.append(items4u.bui_section(brk, gu_rank))
    if sys.argv[1:] == ['show']:
        for s in out: print(s.tag, portdata.decode(s.tag, s.bytes()))
        return
    for s in out: print('wrote', portdata.write_section(NAME, s))


if __name__ == '__main__':
    main()
