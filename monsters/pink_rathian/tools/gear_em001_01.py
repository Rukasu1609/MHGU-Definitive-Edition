"""gear_em001_01.py : Pink Rathian's armor (4U Rath Heart and Rath Heart Z: HR + G = 2 series pairs, 20 pieces, crafted
from Pink Rathian materials in 4U) as records appended to GU's loaded tables -> data file sections TBLA / TXTA
(gen/*-armor.sec, tools/portdata.py; module/gear.c). Formats, 4U records and the shared rules: tools/gear4u.py. Weapons:
gear_weapons_em001_01.py. Models: build.py step armor (tools/armor4u2gu.py --opaque-tint --alpha-test-4u, the 40 arcs
pl_{m,f}_<part>{175,176,382,383}).
  gear_em001_01.py          write the sections
  gear_em001_01.py show     print them only
4U data (C, 2026-12-01, scratch ap/Pink_Rathian/p_armor.py): Rath Heart, the pieces whose 4U create recipes use her High
Rank materials (Blademaster IDs head 48, body 49, arms 48, waist 49, legs 49; Gunner = ID + 1, the same recipes),
rarity 6, dye 12, models 175 / 176; Rath Heart Z (G rank: head 578, body 582, arms 566, waist 566, legs 574), rarity 8,
dye 41, models 382 / 383, from her G materials. Left out: 4U's records of the same names without a recipe (rarity 7,
defense 77: models 290 / 291 and 175 / 176; rarity 8, defense 1: model 481), which no 4U smithy row creates (G: unused
placeholders). No GU armor arc or series has these models (C), and no GU set is named Rath Heart (GU has Rathian, S, R,
X, XR, GX, EX).
Choices (the rules of Monoblos' armor, listed for review):
  - Template: GU Rathian Helm S / Cap S (379 / 380, HR) for Rath Heart, GU Rathian Helm X / Cap X (857 / 858, G) for
    Rath Heart Z: max level, limit levels, defense table, sound, look.
  - Defense: 4U defense x the GU / 4U ratio of the plain set of the same tier: 4U Rathian S (46 / 47) -> GU Rathian S;
    4U Rathian X (574 / 575) -> GU Rathian X.
  - Skills by GU tree name (TREE_4U_GU for renamed ones).
  - Default dye = 4U's colour index (12, Z 41), one per series.
  - Level rows: the template's, Rathian's own materials swapped for hers (LEVEL_SWAP, LEVEL_SWAP_G; GU has no Hyper
    Pink Rathian: her High / G scale stands in, Monoblos' rule). Rathian Ruby and Rathian Mantle in the templates' rows
    stay: they are in her 4U tables too.
  - Recipes: every item is a GU item (C: no substitute needed).
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/pink_rathian
ROOT = os.path.dirname(os.path.dirname(MON))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
sys.path.insert(0, HERE)
import gear4u, items_em001_01, portdata           # noqa: E402
from gear4u import EXE, RomFS, gu_arc, gmd, text4u   # noqa: E402
NAME = 'pink_rathian'
LEVEL_SWAP = {'Hyper Rathian Scale': 'P.Rathian Scale+'}
LEVEL_SWAP_G = {'Hyper Rathian Shard': 'P.Rathian Shard'}
PAIRS = [('Rath Heart', [48, 49, 48, 49, 49], (379, 380), (175, 176), 'HR', LEVEL_SWAP),
         ('Rath Heart Z', [578, 582, 566, 566, 574], (857, 858), (382, 383), 'G', LEVEL_SWAP_G)]
ANCHORS = {'HR': ([(46, 379)], [(47, 380)]),
           'G': ([(574, 857)], [(575, 858)])}
TREE_4U_GU = {}
DROPPED_TREES = set()
TEMPLATE_WORD = '\0'
SUBSTITUTES = {}


def defense_map(exe, series, tier, defs):
    """{4U defense: GU defense} of one pair's Blademaster / Gunner defenses `defs`"""
    out = {}
    for g, d4 in enumerate(defs):
        ratios = [series[8 + 127 * gu + 106] / gear4u.armor_4u(exe, 33, k)['defense'] for k, gu in ANCHORS[tier][g]]
        out[d4] = int(d4 * sum(ratios) / len(ratios) + 0.5)
    return out


def armor_specs(R, exe, mats):
    t4 = text4u('eng')
    res = gu_arc(R.read('/nativeNX/loc/arc/resident.arc'))
    series = res['table\\armorSeriesData']
    gst = gmd(gu_arc(R.read('/nativeNX/eng/arc/resident_eng.arc'))['eng\\table\\skillTypeData_eng'])
    gtree = {gst[i]: i // 2 for i in range(0, len(gst), 2)}

    def tree(tree4, name):
        if name in DROPPED_TREES: return None
        return gtree[TREE_4U_GU.get(name, name)]
    specs = []
    for pair, parts, tpl, model, tier, swap in PAIRS:
        recipes = []
        for (part, _), k in zip(gear4u.PARTS, parts):
            r = [(t4['itemName'][it], c) for it, c in gear4u.armor_recipe_4u(exe, part, k)]
            assert r == [(t4['itemName'][it], c) for it, c in gear4u.armor_recipe_4u(exe, part, k + 1)], (pair, part)
            recipes.append([(SUBSTITUTES.get(n, n), c) for n, c in r])
        defs = [gear4u.armor_4u(exe, 33, parts[0] + g)['defense'] for g in range(2)]
        specs.append(dict(template=tpl, model=model, parts=parts, defense=defense_map(exe, series, tier, defs),
                          tree=tree, recipes=recipes, scrap=None, level_swap=swap, template_word=TEMPLATE_WORD))
    return specs


def main():
    R = RomFS(gear4u.GU_ROMFS)
    exe = open(EXE, 'rb').read()
    mats = items_em001_01.materials(R, exe)
    specs = armor_specs(R, exe, mats)
    for (pair, *_), s in zip(PAIRS, specs):
        print('%-12s defense %s' % (pair, s['defense']))
    tables, texts = gear4u.armors(NAME, [mats], specs, R, exe)
    secs = [portdata.tbla(tables), portdata.txta(texts)]
    if sys.argv[1:] == ['show']:
        for s in secs: print(s.tag, portdata.decode(s.tag, s.bytes()))
        return
    for s in secs: print('wrote', portdata.write_section(NAME, s, 'armor'))


if __name__ == '__main__':
    main()
