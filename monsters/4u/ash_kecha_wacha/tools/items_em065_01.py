"""items_em065_01.py : Ash Kecha Wacha materials and break rewards for module/items.c and module/gear.c -> data file
sections TBLA + TXTA (its 5 items APPENDED after Berserk Tetsucabra's, notes/items-append.md) and BUI4
(tools/portdata.py, tools/items4u.py).
  items_em065_01.py          write the sections
  items_em065_01.py show     print them only
Materials (C, 2026-12-10: 4U item names and its carve / shiny / break tables): the 4U items named for Ash Kecha Wacha,
in 4U ID order -> GU 3161..3165 (allocations.toml ash_kecha_wacha items; PROVISIONAL with the entries before it):
A.Kecha Fur / Leadbone / Auricle / Ripper / Lash, all G rank (4U em 90 has carve and break tables at G only, C). GU
category: the most common category of the GU items with the same icon (Emerald Congalala's rule).
Break rewards (C, 2026-12-10): 4U lookup items4u.breaks_em of em 90 at rank 3 (G; ranks 0..2 are empty), groups 0
general (bones, Leadbone, Lash, Auricle, Ripper, Conflagrant Sac, Massive Bone), 2 ears (Auricle, Conflagrant Sac), 3
claws (Leadbone, Ripper), 4 tail (Fur, Leadbone, Lash), mapped to GU Kecha Wacha's own G record (result.arc bui_s4 em
0x41: cond 10 general, 20 its ear items, 30 its claw items, 40 its fur / tail items; the same four in bui_s2; S for the
part names, C for the conditions). 4U groups 1 / 6 (Frenzy crystals: Frenzy Crystal / Pure Frenzy Crystal) have no GU
part: left out (as Emerald Congalala's group 1); groups 5 / 7 (Berserk Tetsucabra's A.Tetsucabra items: the table
slots after em 90's own, another monster's rows) neither. G (4U rank 3) -> BUI4.
"""
import collections, os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/ash_kecha_wacha
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import paths
sys.path.insert(0, paths.GU_PY)
import gear4u, items4u, portdata
from items4u import EXE, LANGS, text_4u
from romfs import RomFS

NAME, EM4U = 'ash_kecha_wacha', 90
# 4U IDs (text_4u, C). Order = GU IDs from 3161: never reorder once released (saves keep them).
ITEMS_4U = [1338,   # A.Kecha Fur
            1339,   # A.Kecha Leadbone
            1340,   # A.Kecha Auricle
            1341,   # A.Kecha Ripper
            1342]   # A.Kecha Lash
# the other 4U items of its carve, shiny and break tables -> GU items of the same English name (C, GU itemData_eng;
# checked by check_other)
OTHER_4U_GU = {828: 2131,   # Large Beast Tear
               1600: 462,   # Conflagrant Sac
               1613: 426}   # Massive Bone
NO_GU_4U = set()   # every other item of its tables is a GU item (the Frenzy groups are left out)
BREAK_GROUPS = [(0, 10), (2, 20), (3, 30), (4, 40)]     # (4U group, GU cond): general, ears, claws, tail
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
    for rank in (0, 1, 2):                         # 4U em 90 has no break rewards below G (C)
        assert not items4u.breaks_em(exe, EM4U, BREAK_GROUPS, rank, m.gu_item), rank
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
