"""items_em013_06.py : G-rank Crimson Fatalis' break rewards for module/items.c -> data file section BUI4
(tools/portdata.py, tools/items4u.py), its 4U items -> GU items for the gear and quest tools, and the appended Pure
Frenzy Crystal -> sections TBLA + TXTA (notes/items-append.md).
  items_em013_06.py          write the sections
  items_em013_06.py show     print them only
Items (C, 2026-11-22): its 4U materials 1589..1593 are GU's 1658..1662 under GU's names (RENAMED: GU's Crimson Fatalis
G materials are em117's). 4U 1886 Crimson Fatalis Ticket is left out (the maintainer, 2026-11-22): its one use is 4U's
GX Fatalis Crimson set, which GU already ships as its own (series 1076 / 1077, crafted with GU's EX C.Fatalis Ticket;
notes/plan.md 12).
Pure Frenzy Crystal (4U 1645, the maintainer's decision 2026-11-29): no GU item, appended here only because this is the
last [[monster]] entry (allocations.toml items: a shared package has no data file); it is the frenzy engine's G-rank
crystal (module/frenzy.c, tools/frenzy4u.py CRYSTAL_GU), no material of this monster. Record and text from 4U (rarity,
carry 99, icon, colour, sell / buy: items4u.item_4u, C); category = GU's Vile Frenzy Crystal's (2136, same icon).
Break rewards (C): 4U em117's G groups 0..3 (Flamehorn, Devileye+, Flamewing, Flameshell / Flamescale) are GU
Crimson Fatalis' own G record (result.arc bui_s4 em 0x10d: conds 20 / 30 / 40 / 50, the same items and chances), so
the groups map to those conds; 4U groups 4..7 of the em117 index hold Diablos' items (another species' rows): left
out. em117 is G rank only in 4U (no High rows): BUI4.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/g_crimson_fatalis
ROOT = os.path.dirname(os.path.dirname(MON))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import paths
sys.path.insert(0, paths.GU_PY)
import gear4u, items4u, portdata
from items4u import EXE, text_4u
from romfs import RomFS

NAME, EM4U = 'g_crimson_fatalis', 117
# the other 4U items of its break table and gear -> GU items: renamed (RENAMED) or of the same English name
RENAMED = {1589: 1658,   # Fatalis Flamescale -> Crimson Fatalis Scale
           1590: 1659,   # Fatalis Flameshell -> Crimson Fatalis Shell
           1591: 1660,   # Fatalis Flamehorn -> Crimson Fatalis Horn
           1592: 1661}   # Fatalis Flamewing -> Crimson Fatalis Wing
OTHER_4U_GU = {**RENAMED, 1593: 1662}   # Fatalis Devileye+ (the same name)
BREAK_GROUPS = [(0, 20), (1, 30), (2, 40), (3, 50)]     # (4U group, GU cond): horn, eye, wing, back (GU Crimson's)
PURE_FRENZY_4U, VILE_FRENZY_GU = 1645, 2136


def check_other(R):
    """RENAMED pairs: GU's names are 4U's with 'Fatalis Flame<part>' -> 'Crimson Fatalis <Part>'; the rest: the same
    English name in both games"""
    gn = gear4u.gmd(gear4u.gu_arc(R.read('/nativeNX/eng/arc/resident_eng.arc'))['eng\\table\\itemData_eng'])
    n4 = text_4u('eng')[0]
    for k, g in OTHER_4U_GU.items():
        want = 'Crimson Fatalis ' + n4[k][len('Fatalis Flame'):].capitalize() if k in RENAMED else n4[k]
        assert gn[2 * g] == want, (k, n4[k], g, gn[2 * g])


def pure_frenzy_category(R, exe):
    """GU category of the Vile Frenzy Crystal, checked to share the Pure Frenzy Crystal's 4U icon"""
    d = gear4u.gu_arc(R.read('/nativeNX/loc/arc/resident.arc'))['table\\itemData']
    r = d[8 + items4u.ITEM_FILE_REC * VILE_FRENZY_GU:8 + items4u.ITEM_FILE_REC * (VILE_FRENZY_GU + 1)]
    assert r[0x10] == items4u.item_4u(exe, PURE_FRENZY_4U)[1], 'Vile Frenzy Crystal: another icon'
    return r[0x1b]


def materials(R=None, exe=None):
    R = R or RomFS(paths.GU_ROMFS)
    exe = exe or open(EXE, 'rb').read()
    check_other(R)
    return items4u.Materials(NAME, [(PURE_FRENZY_4U, pure_frenzy_category(R, exe))], (), OTHER_4U_GU, ())


def main():
    R = RomFS(paths.GU_ROMFS)
    exe = open(EXE, 'rb').read()
    m = materials(R, exe)
    brk = items4u.breaks_em(exe, EM4U, BREAK_GROUPS, 3, m.gu_item)
    assert len(brk) == len(BREAK_GROUPS) and all(i is not None for _, es in brk for _, _, i in es), brk
    out = [items4u.bui_section(brk, items4u.RANK_4U_GU[3])]
    out += m.append_sections(exe, {lang: text_4u(lang) for lang in items4u.LANGS}, R)
    if sys.argv[1:] == ['show']:
        for s in out: print(s.tag, portdata.decode(s.tag, s.bytes()))
        return
    for s in out: print('wrote', portdata.write_section(NAME, s))


if __name__ == '__main__':
    main()
