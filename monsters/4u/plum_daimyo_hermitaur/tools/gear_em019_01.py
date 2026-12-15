"""gear_em019_01.py : the Hermitaur Z armor (4U, 1 series pair, 10 pieces, crafted from Plum Daimyo Hermitaur's
materials in 4U) as records appended to GU's loaded tables -> data file sections TBLA / TXTA of the plum_daimyo_hermitaur
entry (gen/*-armor.sec, tools/portdata.py; module/gear.c). Formats, 4U records and the shared rules: tools/gear4u.py.
Weapons: gear_weapons_em019_01.py. Models: build.py step armor (tools/armor4u2gu.py, the 20 arcs pl_{m,f}_<part>{404,405}).
  gear_em019_01.py          write the sections
  gear_em019_01.py show     print them only
4U data (C, 2026-12-10: the 4U create recipes holding its materials 1560 / 1561): Hermitaur Z, per part the
Blademaster piece ID (Gunner = ID + 1, the same recipes): Helm 666, Mail 670, Braces 654, Faulds 654, Greaves 662;
rarity 8, models 404 / 405 (4U record +0; no GU armor arc has them, C: GU's Hermitaur X wears 402 / 403, series record
bytes 11..12). GU has no set named Hermitaur Z (its series names: Hermitaur, Hermitaur S, Hermitaur X ...; C).
Choices (Ash Kecha Wacha's armor rules, listed for review):
  - Template: GU Hermitaur Helm X / Cap X (819 / 820, G rank, the same species: 4U's Hermitaur X is the Daimyo
    Hermitaur's G set): max level, limit levels, defense table, sound, look.
  - Defense: 4U defense x the GU / 4U ratio of the template's set: 4U Hermitaur Helm X / Cap X (662 / 663) -> GU
    Hermitaur X (819 / 820).
  - Skills by GU tree name (TREE_4U_GU for 4U's shortened names; DROPPED_TREES: 4U trees GU lacks, a DEVIATION).
  - Level rows: the template's 6 (C: armor spheres, Hyper Hermitaur Cortex at level 5, Fine Black Pearl at level 6),
    the Daimyo Hermitaur's own material swapped for Plum's (LEVEL_SWAP; GU has no Hyper Plum Daimyo Hermitaur: its G
    shell stands in, Emerald Congalala's / Ash Kecha Wacha's rule); Fine Black Pearl stays (one of Plum's own 4U items too).
  - Recipe items: every one is a GU item by English name (C; SUBSTITUTES empty).
  - Default dye = 4U's colour index. Model arcs with --opaque-tint (notes/porting-guide.md, armor colour).
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/plum_daimyo_hermitaur
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
sys.path.insert(0, HERE)
import gear4u, items_em019_01, portdata           # noqa: E402
from gear4u import EXE, RomFS, gu_arc, gmd, text4u   # noqa: E402
NAME = 'plum_daimyo_hermitaur'
LEVEL_SWAP = {'Hyper Hermitaur Cortex': 'Hermitaur Purpshell'}
# (pair, 4U Blademaster IDs head / body / arms / waist / legs, GU template pair, model pair, level-row swaps)
PAIRS = [('Hermitaur Z', [666, 670, 654, 654, 662], (819, 820), (404, 405), LEVEL_SWAP)]
# Helm XFS (hair and face per hairstyle, build.py step armor): from GU Hermitaur X's models (series 819 / 820, C)
XFS_FROM = {404: 402, 405: 403}
TREE_4U_GU = {'Constitutn': 'Constitution'}   # 4U's 10-character tree names, GU's full ones (the same tree, C)
DROPPED_TREES = set()
TEMPLATE_WORD = 'Cortex'                 # no level-row material of the normal Daimyo Hermitaur may stay (its G Cortex;
                                         # 'Hermitaur' is a word of Plum's own items too, gear4u checks whole words)
SUBSTITUTES = {}
SERIES_NAMES_GU = ('Hermitaur Helm Z', 'Hermitaur Cap Z')


def anchors(t4):
    """([(4U head ID, GU series)], [..]) Blademaster, Gunner: 4U's piece of GU's template name"""
    hit = {n: k for k, n in enumerate(t4['HeadName']) if n in ('Hermitaur Helm X', 'Hermitaur Cap X')}
    return [(hit['Hermitaur Helm X'], 819)], [(hit['Hermitaur Cap X'], 820)]


def defense_map(exe, series, defs, anch):
    """{4U defense: GU defense} of one pair's Blademaster / Gunner defenses `defs`"""
    out = {}
    for g, d4 in enumerate(defs):
        ratios = [series[8 + 127 * gu + 106] / gear4u.armor_4u(exe, 33, k)['defense'] for k, gu in anch[g]]
        out[d4] = int(d4 * sum(ratios) / len(ratios) + 0.5)
    return out


def check_gu(R):
    """GU's template names and models, no GU set of 4U's name (armorSeriesData_eng: 10 strings per series, names
    first)"""
    import struct
    s = gmd(gu_arc(R.read('/nativeNX/eng/arc/resident_eng.arc'))['eng\\table\\armorSeriesData_eng'])
    assert (s[8190], s[8200]) == ('Hermitaur Helm X', 'Hermitaur Cap X'), (s[8190], s[8200])
    assert not set(SERIES_NAMES_GU) & set(s), 'GU has a Hermitaur Z set'
    series = gu_arc(R.read('/nativeNX/loc/arc/resident.arc'))['table\\armorSeriesData']
    for m, gu in zip(PAIRS[0][3], PAIRS[0][2]):
        assert struct.unpack_from('<H', series, 8 + 127 * gu + 11)[0] == XFS_FROM[m], (gu, XFS_FROM[m])
        assert not [f for f in R.files if f.startswith('/nativeNX/arc/player/com/') and '/%d/' % m in f], m


def armor_specs(R, exe):
    t4 = text4u('eng')
    res = gu_arc(R.read('/nativeNX/loc/arc/resident.arc'))
    series = res['table\\armorSeriesData']
    gst = gmd(gu_arc(R.read('/nativeNX/eng/arc/resident_eng.arc'))['eng\\table\\skillTypeData_eng'])
    gtree = {gst[i]: i // 2 for i in range(0, len(gst), 2)}
    anch = anchors(t4)

    def tree(tree4, name):
        if name in DROPPED_TREES: return None
        return gtree[TREE_4U_GU.get(name, name)]
    specs = []
    for pair, parts, tpl, model, swap in PAIRS:
        recipes = []
        for (part, _), k in zip(gear4u.PARTS, parts):
            r = [(t4['itemName'][it], c) for it, c in gear4u.armor_recipe_4u(exe, part, k)]
            assert r == [(t4['itemName'][it], c) for it, c in gear4u.armor_recipe_4u(exe, part, k + 1)], (pair, part)
            recipes.append([(SUBSTITUTES.get(n, n), c) for n, c in r])
        defs = [gear4u.armor_4u(exe, 33, parts[0] + g)['defense'] for g in range(2)]
        specs.append(dict(template=tpl, model=model, parts=parts, defense=defense_map(exe, series, defs, anch),
                          tree=tree, recipes=recipes, level_swap=swap, template_word=TEMPLATE_WORD))
    return specs


def main():
    R = RomFS(gear4u.GU_ROMFS)
    exe = open(EXE, 'rb').read()
    check_gu(R)
    sys.path.insert(0, MON)
    import build as build_py
    assert build_py.XFS_FROM == XFS_FROM and tuple(build_py.ARMOR) == PAIRS[0][3], 'build.py ARMOR / XFS_FROM'
    mats =[items_em019_01.materials(R, exe)]
    specs = armor_specs(R, exe)
    for (pair, *_), s in zip(PAIRS, specs):
        print('%-12s defense %s' % (pair, s['defense']))
    tables, texts = gear4u.armors(NAME, mats, specs, R, exe)
    secs = [portdata.tbla(tables), portdata.txta(texts)]
    if sys.argv[1:] == ['show']:
        for s in secs: print(s.tag, portdata.decode(s.tag, s.bytes()))
        return
    for s in secs: print('wrote', portdata.write_section(NAME, s, 'armor'))


if __name__ == '__main__':
    main()
