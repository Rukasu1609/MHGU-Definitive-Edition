"""gear_em065_01.py : the Kecha Z armor (4U, 1 series pair, 10 pieces, crafted from Ash Kecha Wacha's materials in 4U) as
records appended to GU's loaded tables -> data file sections TBLA / TXTA of the ash_kecha_wacha entry (gen/*-armor.sec,
tools/portdata.py; module/gear.c). Formats, 4U records and the shared rules: tools/gear4u.py. Weapons:
gear_weapons_em065_01.py. Models: build.py step armor (tools/armor4u2gu.py, the 20 arcs pl_{m,f}_<part>{426,427}).
  gear_em065_01.py          write the sections
  gear_em065_01.py show     print them only
4U data (C, 2026-12-10: the 4U create recipes holding its materials 1338..1342): Kecha Z, per part the Blademaster
piece ID (Gunner = ID + 1, the same recipes): Helm 516, Mail 520, Braces 504, Faulds 504, Greaves 512; rarity 8, models
426 / 427 (4U record +0; no GU armor arc has them, C: GU's Kecha / Kecha X wear 126 / 127 and 322 / 323). GU has no set
named Kecha Z (its series names: Kecha, Kecha X; C). Left out: the 4U Fan Club Goldsuit / Silversuit bodies (one-piece
event sets with an Ash material and Fan Club Newsletters, models 569 / 570: not its series, as Emerald Congalala's mixed
sets).
Choices (the rules of Berserk Tetsucabra's and Emerald Congalala's armor, listed for review):
  - Template: GU Kecha Helm X / Cap X (811 / 812, G rank, the same species: 4U's Kecha X is the Kecha Wacha's G set):
    max level, limit levels, defense table, sound, look.
  - Defense: 4U defense x the GU / 4U ratio of the template's set: 4U Kecha Helm X / Cap X (514 / 515) -> GU Kecha X
    (811 / 812).
  - Skills by GU tree name (TREE_4U_GU for 4U's shortened names; DROPPED_TREES: 4U trees GU lacks, a DEVIATION).
  - Level rows: the template's, the Kecha Wacha's own materials swapped for its own (LEVEL_SWAP; GU has no Hyper Ash
    Kecha Wacha: its G fur stands in, Emerald Congalala's rule).
  - Recipe items: every one is a GU item by English name (C; SUBSTITUTES empty).
  - Default dye = 4U's colour index. Model arcs with --opaque-tint (notes/porting-guide.md, armor colour).
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/ash_kecha_wacha
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
sys.path.insert(0, HERE)
import gear4u, items_em065_01, portdata           # noqa: E402
from gear4u import EXE, RomFS, gu_arc, gmd, text4u   # noqa: E402
NAME = 'ash_kecha_wacha'
# GU Kecha X's 6 level rows (C): armor spheres, then Hyper Kecha Pelt+ (level 6) and Kecha Auricle (level 7)
LEVEL_SWAP = {'Hyper Kecha Pelt+': 'A.Kecha Fur',          # GU has no Hyper Ash Kecha Wacha: its G fur stands in
              'Kecha Auricle': 'A.Kecha Auricle'}          # (Emerald Congalala's rule); its own ear
# (pair, 4U Blademaster IDs head / body / arms / waist / legs, GU template pair, model pair, level-row swaps)
PAIRS = [('Kecha Z', [516, 520, 504, 504, 512], (811, 812), (426, 427), LEVEL_SWAP)]
TREE_4U_GU = {'Constitutn': 'Constitution'}   # 4U's 10-character tree name, GU's full one (the same tree, C)
DROPPED_TREES = set()
TEMPLATE_WORD = 'Kecha'                  # no level-row material of the normal Kecha Wacha may stay ('A.Kecha ...' is one
                                         # word, gear4u checks whole words)
SUBSTITUTES = {}
SERIES_NAMES_GU = ('Kecha Helm Z', 'Kecha Cap Z')


def anchors(t4):
    """([(4U head ID, GU series)], [..]) Blademaster, Gunner: 4U's piece of GU's template name"""
    hit = {n: k for k, n in enumerate(t4['HeadName']) if n in ('Kecha Helm X', 'Kecha Cap X')}
    return [(hit['Kecha Helm X'], 811)], [(hit['Kecha Cap X'], 812)]


def defense_map(exe, series, defs, anch):
    """{4U defense: GU defense} of one pair's Blademaster / Gunner defenses `defs`"""
    out = {}
    for g, d4 in enumerate(defs):
        ratios = [series[8 + 127 * gu + 106] / gear4u.armor_4u(exe, 33, k)['defense'] for k, gu in anch[g]]
        out[d4] = int(d4 * sum(ratios) / len(ratios) + 0.5)
    return out


def check_gu(R):
    """GU's template names and no GU set of 4U's name (armorSeriesData_eng: 10 strings per series, names first)"""
    s = gmd(gu_arc(R.read('/nativeNX/eng/arc/resident_eng.arc'))['eng\\table\\armorSeriesData_eng'])
    assert (s[8110], s[8120]) == ('Kecha Helm X', 'Kecha Cap X'), (s[8110], s[8120])
    assert not set(SERIES_NAMES_GU) & set(s), 'GU has a Kecha Z set'
    for m in PAIRS[0][3]:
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
    mats = [items_em065_01.materials(R, exe)]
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
