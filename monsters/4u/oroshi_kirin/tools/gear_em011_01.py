"""gear_em011_01.py : the Kirin Z armor (4U, 1 series pair, 10 pieces, crafted from Oroshi Kirin's G materials in 4U)
as records appended to GU's loaded tables -> data file sections TBLA / TXTA of the oroshi_kirin entry
(gen/*-armor.sec, tools/portdata.py; module/gear.c). Formats, 4U records and the shared rules: tools/gear4u.py.
Models: build.py step armor (tools/armor4u2gu.py, the arcs pl_{m,f}_<part>379).
  gear_em011_01.py          write the sections
  gear_em011_01.py show     print them only
4U data (C, 2026-12-14: the 4U create recipes holding its G materials 1455 / 1456): Kirin Z, per part the Blademaster
piece ID (Gunner = ID + 1, the same recipes): Horn / Crest Z 726, Jacket / Cape Z 730, Longarms / Gloves Z 714, Hoop /
Shorts Z 714, Leg Guards / Boots Z 722; rarity 10, model 379 for both (4U record +0; no GU armor arc and no GU series
has it, C). GU has no set named Kirin Z (C, armorSeriesData_eng). The 4U Kirin U set (High Rank, rarity 7): built in 0.4.0 (the
user's decision; Kirin Icehorn's source is a stand-in, notes/plan.md 12), on GU Kirin S (PAIRS).
Choices (Rusted Kushala Daora's armor rules, listed for review):
  - Template: GU Kirin Horn X / Crest X (934 / 935, G rank, the same species: GU's X set is Kirin's G set): max level,
    limit levels, defense table, sound, look.
  - Defense: 4U defense x the GU / 4U ratio of the template's set: 4U Kirin Horn X / Crest X -> GU Kirin X (934 / 935).
  - Skills by GU tree name (TREE_4U_GU for 4U's shortened names; DROPPED_TREES: 4U trees GU lacks, a DEVIATION).
  - Level rows: the template's 5 (GU Kirin X's).
  - Recipe items: GU items by English name (C) but two GU lacks (G, SUBSTITUTES): R.Basarios Fellwing (4U Ruby
    Basarios' G item, C: its break table) -> Basarios Fellwing (the same part of the parent species, Black Diablos'
    rule); Argent Stouthorn (4U White Monoblos' horn, C: its break group 2) -> Diablos Hardhorn (GU's G horn of the
    same family; GU has no Monoblos, G).
  - Default dye = 4U's colour index. Model arcs with --opaque-tint (notes/porting-guide.md, armor colour).
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/oroshi_kirin
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
sys.path.insert(0, HERE)
import gear4u, items_em011_01, portdata           # noqa: E402
from gear4u import EXE, RomFS, gu_arc, gmd, text4u   # noqa: E402
NAME = 'oroshi_kirin'
LEVEL_SWAP = {}
TPL = (934, 935)                         # GU Kirin Horn X / Crest X
TPL_U = (486, 487)                       # GU Kirin Horn S / Crest S (High Rank, model 199, C)
# (pair, 4U Blademaster IDs head / body / arms / waist / legs, GU template pair, model pair, level-row swaps,
#  template names, a word no level-row material may keep)
# Kirin U (0.4.0, the user's decision 2026-12-14; C: the 4U create recipes holding Kirin Icehorn / Frost Tail): Horn /
# Crest U 234, Jacket / Cape U 235, Longarms / Gloves U 230, Hoop / Shorts U 229, Leg Guards / Boots U 231; rarity 7,
# model 200 for both (4U record +0; no GU series has it, C), its own 4U model. Appended after Kirin Z (IDs only grow).
PAIRS = [('Kirin Z', [726, 730, 714, 714, 722], TPL, (379, 379), LEVEL_SWAP, ('Kirin Horn X', 'Kirin Crest X'),
          'Thunderlash'),
         ('Kirin U', [234, 235, 230, 229, 231], TPL_U, (200, 200), {}, ('Kirin Horn S', 'Kirin Crest S'),
          'Thundertail')]
# Helm XFS (hair and face per hairstyle, build.py step armor): from the template's GU model (Kirin X 934 / 935 -> 378,
# Kirin S 486 / 487 -> 199, C)
XFS_FROM = {379: 378, 200: 199}
TREE_4U_GU = {'Constitutn': 'Constitution'}   # 4U's 10-character tree names, GU's full ones (the same tree, C)
DROPPED_TREES = set()
# recipe items GU lacks (G): R.Basarios Fellwing / R.Basarios Wing (4U Ruby Basarios' G / High Rank wing, C: its
# break tables) -> Basarios Fellwing / Basarios Wing (the same part of the parent species, Black Diablos' rule);
# Argent Stouthorn (4U White Monoblos' horn) -> Diablos Hardhorn (GU's G horn of the same family; GU has no Monoblos)
SUBSTITUTES = {'R.Basarios Fellwing': 'Basarios Fellwing', 'Argent Stouthorn': 'Diablos Hardhorn',
               'R.Basarios Wing': 'Basarios Wing'}
SERIES_NAMES_GU = ('Kirin Horn Z', 'Kirin Crest Z', 'Kirin Horn U', 'Kirin Crest U')


def anchors(t4, tpl, names):
    """([(4U head ID, GU series)], [..]) Blademaster, Gunner: 4U's piece of GU's template name"""
    hit = {n: k for k, n in enumerate(t4['HeadName']) if n in names}
    return [(hit[names[0]], tpl[0])], [(hit[names[1]], tpl[1])]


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
    assert not set(SERIES_NAMES_GU) & set(s), 'GU has a Kirin Z / U set'
    series = gu_arc(R.read('/nativeNX/loc/arc/resident.arc'))['table\\armorSeriesData']
    n = struct.unpack_from('<I', series, 4)[0]
    for pair, parts, tpl, models, swap, tnames, word in PAIRS:
        assert (s[10 * tpl[0]], s[10 * tpl[1]]) == tnames, (s[10 * tpl[0]], s[10 * tpl[1]])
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
    for pair, parts, tpl, model, swap, tnames, word in PAIRS:
        anch = anchors(t4, tpl, tnames)
        recipes = []
        for (part, _), k in zip(gear4u.PARTS, parts):
            r = [(t4['itemName'][it], c) for it, c in gear4u.armor_recipe_4u(exe, part, k)]
            assert r == [(t4['itemName'][it], c) for it, c in gear4u.armor_recipe_4u(exe, part, k + 1)], (pair, part)
            recipes.append([(SUBSTITUTES.get(n, n), c) for n, c in r])
        defs = [gear4u.armor_4u(exe, 33, parts[0] + g)['defense'] for g in range(2)]
        specs.append(dict(template=tpl, model=model, parts=parts, defense=defense_map(exe, series, defs, anch),
                          tree=tree, recipes=recipes, level_swap=swap, template_word=word))
    return specs


def main():
    R = RomFS(gear4u.GU_ROMFS)
    exe = open(EXE, 'rb').read()
    check_gu(R)
    sys.path.insert(0, MON)
    import build as build_py
    assert build_py.XFS_FROM == XFS_FROM and tuple(build_py.ARMOR) == tuple(sorted({m for p in PAIRS for m in p[3]})), \
        'build.py ARMOR / XFS_FROM'
    mats = [items_em011_01.materials(R, exe)]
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
