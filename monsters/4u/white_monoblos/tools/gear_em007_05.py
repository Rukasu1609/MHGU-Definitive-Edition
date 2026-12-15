"""gear_em007_05.py : White Monoblos' 4U armor (Monodevil, Blademaster + Gunner) for MHGU -> data file sections
TBLA + TXTA (module/gear.c, tools/gear4u.py armors; Monoblos' rules, monsters/4u/monoblos/tools/gear_em007_01.py).

  gear_em007_05.py           write the sections
  gear_em007_05.py show      print them only

Series (C, 4U armor tables, tools/gear4u.py): Monodevil, 4U Blademaster parts head 676 / body 680 / arms 664 / waist 664
/ legs 672 (Gunner = +1), G rank. Model pair 372 / 373 (allocations.toml armor_models: his 4U look, built by the armor
step from 4U). Template = GU Diablos X (976 / 977), as Monoblos' Mono X (S: the same G rank and body shape family).
Defense: 4U value x the ratio of the anchor pair (4U Diablos X 682 / 683 -> GU 976 / 977, Monoblos' G anchor, C).
Recipes: the 4U recipes by English name (his own items, Monoblos' items, GU items of the same name). Level rows: the
template's with its Diablos materials swapped for his (level_swap; S, as Monoblos' X rows): Hyper Diablos Cortex ->
W.Monoblos Cortex, Diablos Hardhorn -> Argent Stouthorn. Skills: the 4U trees by English name.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/white_monoblos
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
sys.path.insert(0, HERE)
import gear4u, items_em007_05, portdata           # noqa: E402
from gear4u import EXE, RomFS, gu_arc, gmd, text4u   # noqa: E402
sys.path.insert(0, os.path.join(ROOT, 'monsters', '4u', 'monoblos', 'tools'))
import items_em007_01                               # noqa: E402  (Monoblos' items: Monoblos Heart etc.)
import gear_em007_01 as MBG                         # noqa: E402  (Monoblos' armor rules: defense_map)

NAME = 'white_monoblos'
PAIRS = [('Monodevil', [676, 680, 664, 664, 672], (976, 977), (372, 373), 'G',
          {'Hyper Diablos Cortex': 'W.Monoblos Cortex', 'Diablos Hardhorn': 'Argent Stouthorn'})]
DROPPED_TREES = {'FreeElemnt'}
TREE_4U_GU = {'Constitutn': 'Constitution'}   # 4U's 10-character tree name, GU's full one (the other ports', C)
TEMPLATE_WORD = 'Diablos'        # no Diablos material may stay in the level rows (after PAIRS' swaps)


def armor_specs(R, exe):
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
            recipes.append(r)
        defs = [gear4u.armor_4u(exe, 33, parts[0] + g)['defense'] for g in range(2)]
        specs.append(dict(template=tpl, model=model, parts=parts, defense=MBG.defense_map(exe, series, tier, defs),
                          tree=tree, recipes=recipes, level_swap=swap, template_word=TEMPLATE_WORD))
    return specs


def main():
    R = RomFS(gear4u.GU_ROMFS)
    exe = open(EXE, 'rb').read()
    mats = items_em007_05.materials(R, exe)
    mb = items_em007_01.materials(R, exe)
    specs = armor_specs(R, exe)
    for (pair, *_), s in zip(PAIRS, specs):
        print('%-10s defense %s' % (pair, s['defense']))
    tables, texts = gear4u.armors(NAME, [mats, mb], specs, R, exe)
    secs = [portdata.tbla(tables), portdata.txta(texts)]
    if sys.argv[1:] == ['show']:
        for s in secs: print(s.tag, portdata.decode(s.tag, s.bytes()))
        return
    for s in secs: print('wrote', portdata.write_section(NAME, s, 'armor'))


if __name__ == '__main__':
    main()
