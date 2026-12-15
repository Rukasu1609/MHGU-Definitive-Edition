"""gear_em093.py : Great Jaggi's 4U armor (4U Jaggi: low rank, Jaggi S: high rank = 2 series pairs, 20 pieces, and the
Jaggi Mask: one head for both classes) as records appended to GU's loaded tables, ADDITIONAL to GU's own Jaggi sets
(GU's stay untouched), every name labelled " (4U)" -> data file sections TBLA / TXTA (gen/*-armor.sec,
tools/portdata.py; module/gear.c). Formats, 4U records and the shared rules: tools/gear4u.py (the Mask through its
opt-in single spec). User 2026-12-15: "Ja bau es mit ein mit dem Zusatz 4U". Study: side-session study-jaggi-armor.md,
notes/armor.md. C = read in data, S = strong, G = guess.
  gear_em093.py          write the sections
  gear_em093.py show     print them only
4U data (C, 4U v1.1 exe): Jaggi = Blademaster ID 26 on all five parts (Gunner 27), rarity 2; Jaggi S = 28 / 29, rarity
4; Jaggi Mask = head 369 (record +4 = 0x1f as 4U's other masks, e.g. Gargwa Mask 370), rarity 3. Models 3 / 4 (both
pairs) and 67 (Mask) = GU's own Jaggi / Jaggi Mask models (GU kept 4U's numbers, C: GU series 23 / 24 / 264 / 265 / 736
use them): no model conversion, GU's arcs (S: the same model as 4U's; GU's arcs may carry GU's textures). Dye 13 = GU's.
Every recipe item is a GU item under its 4U English name or one of his materials 3218..3223 (asserted by gear4u through
the GU item names; SUBSTITUTES empty).
Choices (the other ports' rules, listed for review):
  - Names: every 4U piece name is a GU Jaggi name too (Jaggi Helm ... Jaggi Mask): " (4U)" after the name in every
    language (LABEL_4U, Monoblos' GS rule), so the smithy lists no two pieces of one name (asserted).
  - Templates: GU Jaggi (23 / 24, low) for Jaggi, GU Jaggi S (264 / 265, high) for Jaggi S: max level, limit levels,
    defense growth, sound, look, level rows (11 each: spheres, Bird Wyvern Gem, GU's Jaggi Shard: the same monster
    family, kept). Mask: GU Gargwa Mask (89, low rank, one head for both classes; 4U's Jaggi Mask is low rank too,
    rarity 3 as 4U's Gargwa Mask) (G: GU's Jaggi Mask 736 is high rank); its level row 10 Gargwa Feather -> G.Jaggi
    Hide (G), no Gargwa material left (asserted).
  - Defense (S, the gear4u ratio method): 4U defense x the GU / 4U ratio of the matching GU set: 4U Jaggi (26 / 27) ->
    GU Jaggi (23 / 24), 4U Jaggi S (28 / 29) -> GU Jaggi S (264 / 265), 4U Gargwa Mask (370) -> GU Gargwa Mask (89).
    Max defense follows the template's growth (4U's own max: not read, OPEN in the study).
  - Resistances, slots, skill points, rarity, price, recipes: 4U's. Skills by GU tree name (4U 'LastingPwr' = GU 'Lasting
    Pwr', the same tree; the other five trees have GU's names, C).
  - Scraps: GU's rule (tools/gear4u.py, weapons4u.gear_scrap, 2026-12-15): GU's own Great Jaggi family at the tier of
    each series' rarity (weapons4u.SCRAP_FAMILY), the Mask's too.
  - Default dye = 4U's colour index (13).
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/great_jaggi
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
sys.path.insert(0, HERE)
import gear4u, items_em093, portdata              # noqa: E402
from gear4u import EXE, RomFS, gu_arc, gmd, text4u   # noqa: E402
NAME = 'great_jaggi'
# (pair, 4U Blademaster IDs head / body / arms / waist / legs, GU template pair, model pair, level-row swaps)
PAIRS = [('Jaggi', [26] * 5, (23, 24), (3, 4), {}),
         ('Jaggi S', [28] * 5, (264, 265), (3, 4), {})]
TEMPLATE_NAMES = {23: 'Jaggi Helm', 24: 'Jaggi Cap', 264: 'Jaggi Helm S', 265: 'Jaggi Cap S', 89: 'Gargwa Mask'}
# (4U head ID, GU template series, model, level-row swaps, the template monster's word)
MASK = (369, 89, 67, {'Gargwa Feather': 'G.Jaggi Hide'}, 'Gargwa')
# GU / 4U ratio anchors: pair -> ([(4U head ID, GU series)] Blademaster, [...] Gunner); the Mask: [(4U head, GU series)]
ANCHORS = {'Jaggi': ([(26, 23)], [(27, 24)]), 'Jaggi S': ([(28, 264)], [(29, 265)])}
MASK_ANCHORS = [(370, 89)]                           # 4U Gargwa Mask -> GU Gargwa Mask
TREE_4U_GU = {'LastingPwr': 'Lasting Pwr'}           # 4U's shortened name of GU's tree (C, skillTypeData_eng)
DROPPED_TREES = set()
# GU Jaggi's level rows hold GU's Jaggi Shard (his family's G item, kept), and his own materials say Jaggi too: the word
# check is off for the pairs; the Mask's template word is Gargwa
TEMPLATE_WORD = '\0'
SUBSTITUTES = {}                         # every 4U recipe item is a GU item or his own (docstring)
LABEL_4U = ' (4U)'
LANGS_GU = ('eng', 'fre', 'ger', 'ita', 'spa')        # gear4u.LANGS order (asserted)


def ratio_defense(series, exe, anchors, d4):
    ratios = [series[8 + 127 * gu + 106] / gear4u.armor_4u(exe, 33, k)['defense'] for k, gu in anchors]
    return int(d4 * sum(ratios) / len(ratios) + 0.5)


def armor_specs(R, exe):
    t4 = text4u('eng')
    res = gu_arc(R.read('/nativeNX/loc/arc/resident.arc'))
    series = res['table\\armorSeriesData']
    gst = gmd(gu_arc(R.read('/nativeNX/eng/arc/resident_eng.arc'))['eng\\table\\skillTypeData_eng'])
    gtree = {gst[i]: i // 2 for i in range(0, len(gst), 2)}
    gnames = gmd(gu_arc(R.read('/nativeNX/eng/arc/resident_eng.arc'))['eng\\table\\armorSeriesData_eng'])
    for gu, nm in TEMPLATE_NAMES.items():
        assert gnames[10 * gu] == nm, (gu, gnames[10 * gu])

    def tree(tree4, name):
        if name in DROPPED_TREES: return None
        return gtree[TREE_4U_GU.get(name, name)]

    def recipe(part, k):
        r = [(t4['itemName'][it], c) for it, c in gear4u.armor_recipe_4u(exe, part, k)]
        return [(SUBSTITUTES.get(n, n), c) for n, c in r]
    specs = []
    for pair, parts, tpl, model, swap in PAIRS:
        recipes = []
        for (part, _), k in zip(gear4u.PARTS, parts):
            assert recipe(part, k) == recipe(part, k + 1), (pair, part)          # Blademaster = Gunner (C)
            recipes.append(recipe(part, k))
        defs = [gear4u.armor_4u(exe, 33, parts[0] + g)['defense'] for g in range(2)]
        defense = {d4: ratio_defense(series, exe, ANCHORS[pair][g], d4) for g, d4 in enumerate(defs)}
        specs.append(dict(template=tpl, model=model, parts=parts, defense=defense, tree=tree, recipes=recipes,
                          level_swap=swap, template_word=TEMPLATE_WORD))
    k, tpl, model, swap, word = MASK
    assert t4['HeadName'][k] == 'Jaggi Mask', t4['HeadName'][k]
    d4 = gear4u.armor_4u(exe, 33, k)['defense']
    specs.append(dict(single=True, template=tpl, model=model, parts=[k],
                      defense={d4: ratio_defense(series, exe, MASK_ANCHORS, d4)}, tree=tree,
                      recipes=[recipe('Head', k)], level_swap=swap, template_word=word))
    return specs


def label(texts, specs):
    """' (4U)' after every piece name (pairs: names 0..4 of each series; the Mask: name 0), every language"""
    (gmd_name, base, text), = texts
    idx = []
    s0 = 0
    for spec in specs:
        if spec.get('single'):
            idx += [10 * s0]; s0 += 1
        else:
            idx += [10 * (s0 + g) + p for g in range(2) for p in range(5)]; s0 += 2
    out = []
    for strs in text:
        strs = list(strs)
        assert len(strs) == 10 * s0, len(strs)
        for i in idx:
            strs[i] += LABEL_4U
        out.append(strs)
    return [(gmd_name, base, out)], idx


def check_names(R, texts, idx):
    """no labelled name is a GU armor name in any language"""
    assert gear4u.LANGS == LANGS_GU, gear4u.LANGS
    for lang, strs in zip(LANGS_GU, texts[0][2]):
        g = set(gmd(gu_arc(R.read('/nativeNX/%s/arc/resident_%s.arc' % (lang, lang)))
                    ['%s\\table\\armorSeriesData_%s' % (lang, lang)]))
        clash = sorted({strs[i] for i in idx} & g)
        assert not clash, (lang, clash)


def main():
    R = RomFS(gear4u.GU_ROMFS)
    exe = open(EXE, 'rb').read()
    mats = items_em093.materials(R, exe)
    specs = armor_specs(R, exe)
    for (pair, *_), s in zip(PAIRS, specs):
        print('%-8s defense %s' % (pair, s['defense']))
    print('Mask     defense %s' % specs[-1]['defense'])
    tables, texts = gear4u.armors(NAME, [mats], specs, R, exe)
    texts, idx = label(texts, specs)
    check_names(R, texts, idx)
    secs = [portdata.tbla(tables), portdata.txta(texts)]
    if sys.argv[1:] == ['show']:
        for s in secs: print(s.tag, portdata.decode(s.tag, s.bytes()))
        return
    for s in secs: print('wrote', portdata.write_section(NAME, s, 'armor'))


if __name__ == '__main__':
    main()
