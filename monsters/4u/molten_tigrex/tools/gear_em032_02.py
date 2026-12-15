"""gear_em032_02.py : Molten Tigrex's armor (4U Excello and Excello Z: HR + G = 2 series pairs, 20 pieces, crafted from
Molten Tigrex materials in 4U) as records appended to GU's loaded tables -> data file sections TBLA / TXTA
(gen/*-armor.sec, tools/portdata.py; module/gear.c). Formats, 4U records and the shared rules: tools/gear4u.py. Weapons:
gear_weapons_em032_02.py. Models: build.py step armor (tools/armor4u2gu.py --opaque-tint, the arcs
pl_{m,f}_<part>{5,6,442,443}). Brute Tigrex's gear_em032_01.py is the template.
  gear_em032_02.py          write the sections
  gear_em032_02.py show     print them only
4U data (C, 2026-12-14, 4U v1.1 exe: the create recipes holding his materials, scratch molten_gear/arm.py): Excello
(High Rank, rarity 7), Blademaster head 120, body 121, arms 116, waist 115, legs 117; Excello Z (G, rarity 10), head
610, body 614, arms 598, waist 598, legs 606 (Gunner = ID + 1, the same recipes, asserted); models 5 / 6 and 442 / 443
(4U record +0, the same on all five parts; no GU armor arc and no GU series has them, asserted; in no allocations.toml),
4U dye index 41 on every piece. No GU set name equals one of the 20 4U piece names in any of GU's five languages
(asserted: prompt point 38, no " (4U)" label needed).
Every recipe item exists in GU under its 4U English name (C, asserted by gear4u through the GU item names): Teostra Gem,
Akantor Gem, Daora Gem, Rath Medulla, Gravios Medulla, Lrg Elder Dragon Gem, Conquest Sphere, Lrg Wyvern Gem, Tigrex
Maw; no substitute.
Choices (Brute Tigrex's, listed for review):
  - Template: GU Tigrex Helm S / Cap S (480 / 481, HR) for Excello, GU Tigrex Helm X / Cap X (972 / 973, G) for Excello
    Z: GU Tigrex's own High Rank / G sets (he is Tigrex's subspecies, as Brute): max level, limit levels, defense
    table, sound, look. Rarity is 4U's (7 / 10).
  - Defense: 4U defense x the GU / 4U ratio of the plain set of the same tier: 4U Tigrex S (116 / 117) -> GU Tigrex S
    (480 / 481); 4U Tigrex X (602 / 603) -> GU Tigrex X (972 / 973).
  - Skills by GU tree name.
  - Level rows: the template's, the Hyper Tigrex scale swapped for his own scale of the tier (LEVEL_SWAP /
    LEVEL_SWAP_G; Tigrex Maw / Mantle stay: he carves them in 4U, C: items_em032_02.py OTHER_4U_GU; G, Brute's rule).
  - Helm XFS (hair and face per hairstyle, build.py XFS_FROM): from the template's GU model (480 / 481 -> 84 / 85, 972 /
    973 -> 338 / 339, asserted).
  - Default dye = 4U's colour index.
"""
import os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/molten_tigrex
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
sys.path.insert(0, HERE)
import gear4u, items_em032_02, portdata           # noqa: E402
from gear4u import EXE, RomFS, gu_arc, gmd, text4u   # noqa: E402
NAME = 'molten_tigrex'
# GU Tigrex S's level rows (C, 9 rows): Armor Spheres, Hyper Tigrex Scale, Tigrex Maw, Hyper Heavyclaw; GU Tigrex X's (5
# rows): Armor Spheres, Hyper Tigrex Scale X, Tigrex Mantle. GU has no Hyper Molten Tigrex: his own scale of the tier
# stands in for the Hyper scale (Brute Tigrex's rule, G)
LEVEL_SWAP = {'Hyper Tigrex Scale': 'M.Tigrex Scale+'}
LEVEL_SWAP_G = {'Hyper Tigrex Scale X': 'M.Tigrex Shard'}
# (pair, 4U Blademaster IDs head / body / arms / waist / legs, GU template pair, model pair, tier, level-row swaps)
PAIRS = [('Excello', [120, 121, 116, 115, 117], (480, 481), (5, 6), 'HR', LEVEL_SWAP),
         ('Excello Z', [610, 614, 598, 598, 606], (972, 973), (442, 443), 'G', LEVEL_SWAP_G)]
HEAD_NAMES = {'Excello': 'Excello Helm', 'Excello Z': 'Excello Helm Z'}
TEMPLATE_NAMES = {(480, 481): ('Tigrex Helm S', 'Tigrex Cap S'), (972, 973): ('Tigrex Helm X', 'Tigrex Cap X')}
# tier -> ([(4U head ID, GU series)] Blademaster, [...] Gunner)
ANCHORS = {'HR': ([(116, 480)], [(117, 481)]),       # 4U Tigrex S -> GU Tigrex S
           'G': ([(602, 972)], [(603, 973)])}        # 4U Tigrex X -> GU Tigrex X
XFS_FROM = {5: 84, 6: 85, 442: 338, 443: 339}
# 4U Ferocity (tree 11; Excello Helm / Cap / Coil / Coat, Helm Z / Cap Z: 1..4 points; its skill Bloodthirst = Focus +
# Meat Lover in one) is no GU tree (C: no GU tree of its name or description in any language): GU FastCharge, Red
# Khezu's rule (gear_em003_01.py, G): its meat half is lost, a DEVIATION
TREE_4U_GU = {'Ferocity': 'FastCharge'}
DROPPED_TREES = set()
# GU Tigrex's materials are 'Tigrex ...' and his 'M.Tigrex ...': the word check cannot tell them apart, so it is off;
# LEVEL_SWAP / LEVEL_SWAP_G cover the Tigrex materials of the templates' rows
TEMPLATE_WORD = '\0'
SUBSTITUTES = {}                         # every 4U recipe item is a GU item (docstring)
LANGS_GU = ('eng', 'fre', 'ger', 'ita', 'spa')


def defense_map(exe, series, tier, defs):
    """{4U defense: GU defense} of one pair's Blademaster / Gunner defenses `defs`"""
    out = {}
    for g, d4 in enumerate(defs):
        ratios = [series[8 + 127 * gu + 106] / gear4u.armor_4u(exe, 33, k)['defense'] for k, gu in ANCHORS[tier][g]]
        out[d4] = int(d4 * sum(ratios) / len(ratios) + 0.5)
    return out


def model_4u(exe, ptab, k):
    """the 4U armor record's +0 u16: its model number"""
    o = struct.unpack_from('<I', exe, 0xf58868 + 4 * ptab - gear4u.EXE_BASE)[0] - gear4u.EXE_BASE + 40 * k
    return struct.unpack_from('<H', exe, o)[0]


def check_gu(R, exe):
    """GU's template names and models; no GU set name equals one of his 4U piece names (5 languages); his models are
    the 4U records' and no GU arc / series uses them; the 4U anchors"""
    series = gu_arc(R.read('/nativeNX/loc/arc/resident.arc'))['table\\armorSeriesData']
    n = struct.unpack_from('<I', series, 4)[0]
    for lang in LANGS_GU:
        s = gmd(gu_arc(R.read('/nativeNX/%s/arc/resident_%s.arc' % (lang, lang)))
                ['%s\\table\\armorSeriesData_%s' % (lang, lang)])
        t = text4u(lang)
        ours = [t[part + 'Name'][k + g] for p in PAIRS for (part, _), k in zip(gear4u.PARTS, p[1]) for g in range(2)]
        clash = sorted(set(ours) & set(s))
        assert not clash, ('a GU armor name: label it " (4U)" (prompt point 38)', lang, clash)
        if lang == 'eng':
            for tpl, names in TEMPLATE_NAMES.items():
                assert (s[10 * tpl[0]], s[10 * tpl[1]]) == names, (s[10 * tpl[0]], s[10 * tpl[1]])
    t4 = text4u('eng')['HeadName']
    for pair, parts, tpl, models, tier, swap in PAIRS:
        assert [t4[k] for k, _ in ANCHORS[tier][0] + ANCHORS[tier][1]] == list(TEMPLATE_NAMES[tpl]), (pair, 'anchors')
        assert t4[parts[0]] == HEAD_NAMES[pair], (pair, t4[parts[0]])
        for g in range(2):
            assert {model_4u(exe, pt, k + g) for (_, pt), k in zip(gear4u.PARTS, parts)} == {models[g]}, (pair, g)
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
    check_gu(R, exe)
    sys.path.insert(0, MON)
    import build as build_py
    assert build_py.XFS_FROM == XFS_FROM and tuple(build_py.ARMOR) == tuple(sorted({m for p in PAIRS for m in p[3]})), \
        'build.py ARMOR / XFS_FROM'
    mats = items_em032_02.materials(R)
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
