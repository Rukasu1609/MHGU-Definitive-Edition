"""gear_em003_01.py : Red Khezu's armor (4U Khezu U and Khezu Z: HR + G = 2 series pairs, 20 pieces, crafted from Red Khezu
materials in 4U) as records appended to GU's loaded tables -> data file sections TBLA / TXTA (gen/*-armor.sec,
tools/portdata.py; module/gear.c). Formats, 4U records and the shared rules: tools/gear4u.py. Weapons:
gear_weapons_em003_01.py. Models: build.py step armor (tools/armor4u2gu.py --opaque-tint, the 40 arcs
pl_{m,f}_<part>{189,190,418,419}).
  gear_em003_01.py          write the sections
  gear_em003_01.py show     print them only
4U data (C, 2026-11-29, scratch rk/armors.py): Khezu U, the pieces whose 4U create recipes use his High Rank materials
(Blademaster IDs head 224, body 225, arms 220, waist 219, legs 221; Gunner = ID + 1, the same recipes), rarity 6, models
189 / 190; Khezu Z (G rank: head 570, body 574, arms 558, waist 558, legs 566), rarity 8, models 418 / 419, from his G
materials. No GU armor arc or series has these models, and no GU set is named Khezu U / Z (GU has Khezu, S, R, X, XR).
Choices (the rules of Monoblos' armor, listed for review):
  - Template: GU Khezu Helm S / Cap S (375 / 376, HR) for Khezu U, GU Khezu Helm X / Cap X (853 / 854, G) for Khezu Z:
    max level, limit levels, defense table, sound, look.
  - Defense: 4U defense x the GU / 4U ratio of the plain set of the same tier: 4U Khezu S (222 / 223) -> GU Khezu S;
    4U Khezu X (566 / 567) -> GU Khezu X: Khezu U 51 -> 51, 26 -> 26; Khezu Z 86 -> 111, 46 -> 65.
  - Skills by GU tree name; renamed: 4U LightEater -> Light Eater. 4U Ferocity (Khezu Z arms / waist, 2 + 3 points; its
    skill Bloodthirst = Focus + Meat Lover in one) -> GU FastCharge: GU has no such combined tree, and the pieces already
    hold 5 trees each (GU's maximum), so its meat half (Carnivore) is lost: a DEVIATION.
  - Default dye = 4U's colour index (41), as one per series: 4U Khezu U's Mail has 46 (a blue) where its other pieces have
    41, and GU's own Khezu sets (whose Mail is 4U's model too) carry 41 for the whole series (C, GU series 119 / 375 /
    853 +116 / +119 = 0x29): the majority dye (gear4u colour_majority), a DEVIATION as GU's own.
  - Level rows: the template's, Khezu's own materials swapped for his (LEVEL_SWAP, LEVEL_SWAP_G; GU has no Hyper Red
    Khezu: his High / G hide stand in, Monoblos' rule). Khezu Special Cut and Pale Steak in the templates' rows stay:
    they are in his 4U tables too.
  - Recipes: every item is a GU item (C: no substitute needed).
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/red_khezu
ROOT = os.path.dirname(os.path.dirname(MON))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
sys.path.insert(0, HERE)
import gear4u, items_em003_01, portdata           # noqa: E402
from gear4u import EXE, RomFS, gu_arc, gmd, text4u   # noqa: E402
NAME = 'red_khezu'
LEVEL_SWAP = {'Hyper Khezu Hide': 'Alluring Hide'}
LEVEL_SWAP_G = {'Hyper Khezu Glosshide': 'Alluring Glosshide'}
PAIRS = [('Khezu U', [224, 225, 220, 219, 221], (375, 376), (189, 190), 'HR', LEVEL_SWAP),
         ('Khezu Z', [570, 574, 558, 558, 566], (853, 854), (418, 419), 'G', LEVEL_SWAP_G)]
ANCHORS = {'HR': ([(222, 375)], [(223, 376)]),
           'G': ([(566, 853)], [(567, 854)])}
TREE_4U_GU = {'LightEater': 'Light Eater', 'Ferocity': 'FastCharge'}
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
                          tree=tree, recipes=recipes, scrap=None, level_swap=swap, template_word=TEMPLATE_WORD,
                          colour_majority=True))
    return specs


def main():
    R = RomFS(gear4u.GU_ROMFS)
    exe = open(EXE, 'rb').read()
    mats = items_em003_01.materials(R, exe)
    specs = armor_specs(R, exe, mats)
    for (pair, *_), s in zip(PAIRS, specs):
        print('%-10s defense %s' % (pair, s['defense']))
    tables, texts = gear4u.armors(NAME, [mats], specs, R, exe)
    secs = [portdata.tbla(tables), portdata.txta(texts)]
    if sys.argv[1:] == ['show']:
        for s in secs: print(s.tag, portdata.decode(s.tag, s.bytes()))
        return
    for s in secs: print('wrote', portdata.write_section(NAME, s, 'armor'))


if __name__ == '__main__':
    main()
