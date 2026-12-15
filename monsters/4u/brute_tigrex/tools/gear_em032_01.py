"""gear_em032_01.py : Brute Tigrex's armor (4U Tigrex U and Tigrex Z: HR + G = 2 series pairs, 20 pieces, crafted from
Brute Tigrex materials in 4U) as records appended to GU's loaded tables -> data file sections TBLA / TXTA
(gen/*-armor.sec, tools/portdata.py; module/gear.c). Formats, 4U records and the shared rules: tools/gear4u.py. Weapons:
gear_weapons_em032_01.py. Models: build.py step armor (tools/armor4u2gu.py --opaque-tint, the arcs
pl_{m,f}_<part>{86,87,440,441}).
  gear_em032_01.py          write the sections
  gear_em032_01.py show     print them only
4U data (C, 2026-12-14, study-brute-tigrex.md 9: the 4U create recipes holding his materials): Tigrex U (High Rank,
rarity 6), Blademaster head 118, body 119, arms 114, waist 113, legs 115; Tigrex Z (G, rarity 9), head 606, body 610,
arms 594, waist 594, legs 602 (Gunner = ID + 1, the same recipes, asserted); models 86 / 87 and 440 / 441 (4U record
+0; no GU armor arc and no GU series has them, asserted). No GU set is named Tigrex U / Tigrex Z (asserted).
Choices (Blue Kut-Ku's armor rules, listed for review):
  - Template: GU Tigrex Helm S / Cap S (480 / 481, HR) for Tigrex U, GU Tigrex Helm X / Cap X (972 / 973, G) for Tigrex
    Z: max level, limit levels, defense table, sound, look.
  - Defense: 4U defense x the GU / 4U ratio of the plain set of the same tier: 4U Tigrex S (116 / 117) -> GU Tigrex S
    (480 / 481); 4U Tigrex X (602 / 603) -> GU Tigrex X (972 / 973).
  - Skills by GU tree name.
  - Level rows: the template's, Tigrex's own materials swapped for his (LEVEL_SWAP / LEVEL_SWAP_G, C: the rows' items,
    `show`).
  - Recipe items GU lacks: SUBSTITUTES (listed there, G).
  - Helm XFS (hair and face per hairstyle, build.py XFS_FROM): from the template's GU model (480 / 481 -> 84 / 85, 972 /
    973 -> 338 / 339, asserted).
  - Default dye = 4U's colour index.
"""
import os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/brute_tigrex
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
sys.path.insert(0, HERE)
import gear4u, items_em032_01, portdata           # noqa: E402
from gear4u import EXE, RomFS, gu_arc, gmd, text4u   # noqa: E402
NAME = 'brute_tigrex'
# GU Tigrex S's level rows (C, 9 rows): Armor Spheres, Hyper Tigrex Scale, Tigrex Maw, Hyper Heavyclaw; GU Tigrex X's (5
# rows): Armor Spheres, Hyper Tigrex Scale X, Tigrex Mantle. Maw / Mantle stay (he carves them too in 4U, C:
# items_em032_01.py OTHER_4U_GU); GU has no Hyper Brute Tigrex, so his own scale of the tier stands in for the Hyper
# scale (Blue Kut-Ku's / Monoblos' rule, G)
LEVEL_SWAP = {'Hyper Tigrex Scale': 'B.Tigrex Scale+'}
LEVEL_SWAP_G = {'Hyper Tigrex Scale X': 'B.Tigrex Shard'}
# (pair, 4U Blademaster IDs head / body / arms / waist / legs, GU template pair, model pair, tier, level-row swaps)
PAIRS = [('Tigrex U', [118, 119, 114, 113, 115], (480, 481), (86, 87), 'HR', LEVEL_SWAP),
         ('Tigrex Z', [606, 610, 594, 594, 602], (972, 973), (440, 441), 'G', LEVEL_SWAP_G)]
TEMPLATE_NAMES = {(480, 481): ('Tigrex Helm S', 'Tigrex Cap S'), (972, 973): ('Tigrex Helm X', 'Tigrex Cap X')}
# tier -> ([(4U head ID, GU series)] Blademaster, [...] Gunner)
ANCHORS = {'HR': ([(116, 480)], [(117, 481)]),       # 4U Tigrex S -> GU Tigrex S
           'G': ([(602, 972)], [(603, 973)])}        # 4U Tigrex X -> GU Tigrex X
XFS_FROM = {86: 84, 87: 85, 440: 338, 441: 339}
SERIES_NAMES_GU = ('Tigrex Helm U', 'Tigrex Cap U', 'Tigrex Helm Z', 'Tigrex Cap Z')
TREE_4U_GU = {'SpeedSetup': 'Speed Setup'}   # 4U's 10-character tree name, GU's full one (the same tree, C)
DROPPED_TREES = set()
# GU Tigrex's materials are 'Tigrex ...' and his 'Brute Tigrex ...' / 'B.Tigrex ...': the word check cannot tell them
# apart, so it is off; LEVEL_SWAP / LEVEL_SWAP_G cover the Tigrex materials of the templates' rows
TEMPLATE_WORD = '\0'
# recipe items GU lacks (G, listed for review): Ioprey Piel (4U 1317, the G Ioprey hide; Tigrex Z waist x 8) -> Ioprey
# Shard (GU's G Ioprey material; Red Khezu's rule, gear_weapons_em003_01.py)
SUBSTITUTES = {'Ioprey Piel': 'Ioprey Shard'}


def defense_map(exe, series, tier, defs):
    """{4U defense: GU defense} of one pair's Blademaster / Gunner defenses `defs`"""
    out = {}
    for g, d4 in enumerate(defs):
        ratios = [series[8 + 127 * gu + 106] / gear4u.armor_4u(exe, 33, k)['defense'] for k, gu in ANCHORS[tier][g]]
        out[d4] = int(d4 * sum(ratios) / len(ratios) + 0.5)
    return out


def check_gu(R):
    """GU's template names and models, no GU set of 4U's names, no GU arc / series on his models; the 4U anchors"""
    s = gmd(gu_arc(R.read('/nativeNX/eng/arc/resident_eng.arc'))['eng\\table\\armorSeriesData_eng'])
    assert not set(SERIES_NAMES_GU) & set(s), 'GU has a Tigrex U / Z set'
    series = gu_arc(R.read('/nativeNX/loc/arc/resident.arc'))['table\\armorSeriesData']
    n = struct.unpack_from('<I', series, 4)[0]
    t4 = text4u('eng')['HeadName']
    for pair, parts, tpl, models, tier, swap in PAIRS:
        assert (s[10 * tpl[0]], s[10 * tpl[1]]) == TEMPLATE_NAMES[tpl], (s[10 * tpl[0]], s[10 * tpl[1]])
        assert [t4[k] for k, _ in ANCHORS[tier][0] + ANCHORS[tier][1]] == list(TEMPLATE_NAMES[tpl]), (pair, 'anchors')
        assert t4[parts[0]] == pair.replace('Tigrex ', 'Tigrex Helm '), (pair, t4[parts[0]])
        for m, gu in zip(models, tpl):
            assert struct.unpack_from('<H', series, 8 + 127 * gu + 11)[0] == XFS_FROM[m], (gu, XFS_FROM[m])
            assert not [f for f in R.files if f.startswith('/nativeNX/arc/player/com/') and '/%d/' % m in f], m
            assert not [i for i in range(n) if struct.unpack_from('<H', series, 8 + 127 * i + 11)[0] == m], m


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
            recipes.append([(SUBSTITUTES.get(n, n), c) for n, c in r])
        defs = [gear4u.armor_4u(exe, 33, parts[0] + g)['defense'] for g in range(2)]
        specs.append(dict(template=tpl, model=model, parts=parts, defense=defense_map(exe, series, tier, defs),
                          tree=tree, recipes=recipes, level_swap=swap, template_word=TEMPLATE_WORD))
    return specs


def main():
    R = RomFS(gear4u.GU_ROMFS)
    exe = open(EXE, 'rb').read()
    check_gu(R)
    sys.path.insert(0, MON)
    import build as build_py
    assert build_py.XFS_FROM == XFS_FROM and tuple(build_py.ARMOR) == tuple(sorted({m for p in PAIRS for m in p[3]})), \
        'build.py ARMOR / XFS_FROM'
    mats = items_em032_01.materials(R)
    specs = armor_specs(R, exe)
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
