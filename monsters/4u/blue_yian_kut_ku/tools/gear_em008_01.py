"""gear_em008_01.py : Blue Yian Kut-Ku's armor (4U Kut-Ku U and Kut-Ku Z: HR + G = 2 series pairs, 20 pieces, crafted
from Blue Kut-Ku materials in 4U) as records appended to GU's loaded tables -> data file sections TBLA / TXTA
(gen/*-armor.sec, tools/portdata.py; module/gear.c). Formats, 4U records and the shared rules: tools/gear4u.py. Weapons:
gear_weapons_em008_01.py. Models: build.py step armor (tools/armor4u2gu.py --opaque-tint, the 40 arcs
pl_{m,f}_<part>{167,168,446,447}).
  gear_em008_01.py          write the sections
  gear_em008_01.py show     print them only
4U data (C, 2026-11-28): Kut-Ku U, the pieces whose 4U create recipes use his High Rank materials (Blademaster IDs head
196, body 197, arms 192, waist 191, legs 193; Gunner = ID + 1, the same recipes), rarity 5, models 167 / 168 (no GU
armor arc has them; GU's Kut-Ku / Kut-Ku S are 165 / 166, Kut-Ku X 358 / 359). No GU set is named Kut-Ku U.
Kut-Ku Z (C, 2026-11-29, helpers gear-g + verify-gear-g, scratch wf2/): 4U G rank, Blademaster head 718, body 722, arms
706, waist 706, legs 714 (Gunner = ID + 1, the same recipes), rarity 8, models 446 / 447 (no GU arc or series has
them), crafted from his G materials (Blue Kut-Ku Shard / Cortex). ADDITION (the user, 2026-11-29): no 4U quest file has
a G-rank quest of his (his 4U G materials come from the Everwood, which the port leaves out); here they come from the
added hub G2 quest 11255, a quest 4U does not have (build_em008_01_quest.py). No GU set is named Kut-Ku Z (5
languages).
Choices (the rules of Monoblos' armor, listed for review):
  - Template: GU Kut-Ku Helm S / Cap S (307 / 308, HR) for Kut-Ku U, GU Kut-Ku Helm X / Cap X (809 / 810, G) for Kut-Ku
    Z: max level, limit levels, defense table, sound, look.
  - Defense: 4U defense x the GU / 4U ratio of the plain set of the same tier: 4U Kut-Ku S (194 / 195) -> GU Kut-Ku S
    (307 / 308); 4U Kut-Ku X (716 / 717) -> GU Kut-Ku X (809 / 810): Kut-Ku Z 76 -> 105, 41 -> 63.
  - Skills by GU tree name (Kut-Ku Z's 7 trees all exist in GU under the same name).
  - Level rows: the template's, Kut-Ku's own materials swapped for his (LEVEL_SWAP, LEVEL_SWAP_G).
  - Recipe items GU lacks: SUBSTITUTES (Kut-Ku Z: what GU itself put in the same slot when it ported 4U's Kut-Ku X).
  - Default dye = 4U's colour index.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/blue_yian_kut_ku
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
sys.path.insert(0, HERE)
import gear4u, items_em008_01, portdata           # noqa: E402
from gear4u import EXE, RomFS, gu_arc, gmd, text4u   # noqa: E402
NAME = 'blue_yian_kut_ku'
# Kut-Ku's materials in GU Kut-Ku S's level rows -> his High Rank ones (the same kinds)
# (C: GU Kut-Ku S's rows hold Armor Spheres, Hyper Kut-Ku Scale, Conflagrant Sac and Hyper Mnstr Toughbone: GU has no
# Hyper Blue Kut-Ku, so his High Rank scale stands in, Monoblos' rule for Hyper Diablos Cortex)
LEVEL_SWAP = {'Kut-Ku Carapace': 'Blue Kut-Ku Carapace', 'Kut-Ku Scale+': 'Blue Kut-Ku Scale+',
              'Hyper Kut-Ku Scale': 'Blue Kut-Ku Scale+'}
# GU Kut-Ku X's level rows (C): Heavy / King / True Armor Spheres, Hyper Kut-Ku Shard, Lrg Wyvern Gem: its only Kut-Ku
# material is the Hyper shard; GU has no Hyper Blue Kut-Ku, so his G scale stands in (Monoblos' rule)
LEVEL_SWAP_G = {'Hyper Kut-Ku Shard': 'Blue Kut-Ku Shard'}
# (pair, 4U Blademaster IDs head / body / arms / waist / legs, GU template pair, model pair, tier, level-row swaps)
PAIRS = [('Kut-Ku U', [196, 197, 192, 191, 193], (307, 308), (167, 168), 'HR', LEVEL_SWAP),
         ('Kut-Ku Z', [718, 722, 706, 706, 714], (809, 810), (446, 447), 'G', LEVEL_SWAP_G)]   # G: an addition's gear
# tier -> ([(4U head ID, GU series)] Blademaster, [...] Gunner)
ANCHORS = {'HR': ([(194, 307)], [(195, 308)]),
           'G': ([(716, 809)], [(717, 810)])}           # 4U Kut-Ku X -> GU Kut-Ku X
TREE_4U_GU = {}
DROPPED_TREES = set()
# a word no level-row material may keep: GU Kut-Ku's materials are 'Kut-Ku ...' and his 'Blue Kut-Ku ...', which the
# word check cannot tell apart, so it is off; LEVEL_SWAP covers every Kut-Ku material of GU Kut-Ku S's rows and
# LEVEL_SWAP_G of Kut-Ku X's (C: the rows' items, gear_em008_01.py show)
TEMPLATE_WORD = '\0'
# recipe items GU lacks (listed for review): 4U Tough Bird Wyv Hide (328, a High Rank bird wyvern hide) -> GU
# Velocidrome Hide+ (597, GU's High Rank bird wyvern hide; G). Kut-Ku Z's two (C, GU's own choices when it ported 4U's
# Kut-Ku X, whose Helm / Greaves recipes equal Kut-Ku Z's apart from the Cortex; GU rewrote parts of the other X
# pieces): 4U Kut-Ku Fellwing (1288) -> Kut-Ku Weave (694; GU put Weave for every 4U Fellwing of Kut-Ku X, the same
# counts), 4U Velocidrome Hardclaw (1318) -> Maccao Shard (574; GU Kut-Ku Greaves X, the same slot and count; the match
# by kind would be Velocidrome Talon 601, as GU's Velociprey X)
SUBSTITUTES = {'Tough Bird Wyv Hide': 'Velocidrome Hide+',
               'Kut-Ku Fellwing': 'Kut-Ku Weave',
               'Velocidrome Hardclaw': 'Maccao Shard'}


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
                          tree=tree, recipes=recipes, level_swap=swap, template_word=TEMPLATE_WORD))
    return specs


def main():
    R = RomFS(gear4u.GU_ROMFS)
    exe = open(EXE, 'rb').read()
    mats = items_em008_01.materials(R, exe)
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
