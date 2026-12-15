"""gear_em092.py : Dah'ren Mohran's armor (4U Gloaming / Dayspring low, Arch high, Grand G, and Yamato / Mutsu high = 4
series pairs, 40 pieces) as records appended to GU's loaded tables -> data file sections TBLA / TXTA
(gen/*-armor.sec, tools/portdata.py; module/gear.c). Formats, 4U records and the shared rules: tools/gear4u.py.
Weapons: OPEN (notes/plan.md). Models: build.py step armor (tools/armor4u2gu.py, pl_{m,f}_<part>{191,192,55,56,342,343}).

  gear_em092.py          write the sections
  gear_em092.py show     print them only

4U data (C, 2026-12-10: the 4U create recipes holding its materials): 4U names each piece per class AND gender: record
byte +4 bits 0-1 = male 1 / female 2, bit 4 = Gunner (head 13 / 14 / 29 / 30); u16 +0 = the male model, u16 +2 the
female one (the same number). So per part the IDs run Blademaster male k, female k + 1, Gunner male k + 2, female
k + 3, all four with the same recipe, rarity, defense and dye (asserted). GU has one piece per class with both models:
the male piece's name and text are taken (Gloaming / Dayspring, Yamato / Mutsu); the female names (Adamance / Epoch,
Hyuga / Amagi) are dropped (DEVIATION: GU has no gender-named pieces). tools/gear4u.armors reads the Gunner at ID + 1:
this tool maps ID + 1 to ID + 2 for its pieces while it runs (REMAP; nothing else changes).
  Gloaming / Dayspring       rare 3, models 191 / 192  (4U low rank)
  Gloaming / Dayspring Arch  rare 7, models 191 / 192  (4U high rank)
  Yamato / Mutsu             rare 7, models 55 / 56    (4U high rank: Dah'ren materials + Accolade, C)
  Grand Gloaming / Dayspring rare 10, models 342 / 343 (4U G rank)
  Left out: Grand Yamato / Mutsu (its recipes take Mohran Rockskin / Allbrace 1791 / 1792 + Gravios Cortex, arms and
  legs also Earth Dragonsphire; 1791 / 1792 are in no 4U quest reward, ROM or event, nor his carves: no source found,
  C, notes/plan.md "G event quests and G gear"), Escadora, Hawk X, Ranger's / Archer's, God's Peer, Wroth (other monsters' sets naming one Dah'ren item).
  No GU series uses these models and GU has no arcs at their numbers (C).
Choices (Dalamadur's armor rules; listed for review):
  - Templates (max level, limit levels, defense table, sound, look of the level rows): GU Kushala Glare / Crest (178 /
    179, low rarity 3), Kushala Glare S (560 / 561, high rarity 7), Kushala Glare X (996 / 997, G rarity 10): the same
    kind of monster (an elder dragon) in every rank.
  - Defense: 4U defense x the mean GU / 4U ratio of the same-tier 4U sets GU also has (ANCHORS: high and G =
    Dalamadur's; low = every GU rarity-1..3 series whose head name is a 4U low head, median ratio: 1.0, so 4U 26 / 13
    stay 26 / 13 = GU Kushala Glare / Crest's own values).
  - Skills by GU tree name (TREE_4U_GU for 4U's shortened names; DROPPED_TREES: 4U trees GU lacks, a DEVIATION).
  - Level rows: the template's (Kushala Glare 9, S 9 per pair, X 5 = 32 rows); Kushala Glare S's Daora Gem -> Earth
    Dragongem (Dah'ren's high-rank gem; the swaps in PAIRS), no Kushala material left (asserted). No scrap.
  - Default dye = 4U's colour index (11 Gloaming / Dayspring, 13 Yamato). Model arcs with --opaque-tint.
"""
import os, statistics, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/dahren_mohran
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
sys.path.insert(0, HERE)
import gear4u, items_em092, portdata              # noqa: E402
from gear4u import EXE, EXE_BASE, RomFS, gu_arc, gmd   # noqa: E402

NAME = 'dahren_mohran'
# (pair, 4U Blademaster male IDs head / body / arms / waist / legs, GU template pair, model pair, tier, level swaps)
PAIRS = [('Gloaming', [84, 85, 84, 85, 85], (178, 179), (191, 192), 'LR', {}),
         ('Gloaming Arch', [88, 89, 88, 89, 89], (560, 561), (191, 192), 'HR', {'Daora Gem': 'Earth Dragongem'}),
         ('Yamato', [326, 327, 326, 319, 323], (560, 561), (55, 56), 'HR', {'Daora Gem': 'Earth Dragongem'}),
         ('Grand Gloaming', [620, 624, 608, 608, 616], (996, 997), (342, 343), 'X', {})]
ANCHORS = {'HR': ([(132, 590), (338, 594), (280, 570), (240, 560)], [(133, 591), (339, 595), (281, 571), (241, 561)]),
           'X': ([(634, 1002), (636, 1054), (642, 1058), (644, 996)],
                 [(635, 1003), (637, 1055), (643, 1059), (645, 997)])}
KIND_4U = [(1, 0), (2, 0), (1, 16), (2, 16)]   # record byte +4 of k .. k + 3: bits 0-1 male 1 / female 2, bit 4
                                               # Gunner (head 13 / 14 / 29 / 30, body 5 / 6 / 25 / 26, C)
TREE_4U_GU = {'PunishDraw': 'Punish Draw', 'LightEater': 'Light Eater',   # Dalamadur's / Red Khezu's renames (C)
              'Unshakable': 'Tremor Res'}   # 4U tree 27 'Unshakable' gives 4U's only 'Tremor Res' skill: GU's tree of
                                            # that skill (S: by skill name)
DROPPED_TREES = set()
TEMPLATE_WORD = 'Daora'
MAX_ITEM_4U = 2000                       # above 4U's last item ID (1880 Instructor's Ticket is among its highest, C)
REMAP = {}                             # (pointer-table entry, 4U ID + 1) -> 4U ID + 2 while gear4u.armors runs


def record_4u(exe, ptab, k):
    o = struct.unpack_from('<I', exe, 0xf58868 + 4 * ptab - EXE_BASE)[0] - EXE_BASE + 40 * k
    return exe[o:o + 40]


def recipes_4u(exe, part, k):
    """every 4U create recipe of piece k (gear4u.armor_recipe_4u asserts one hit; for Dayspring Archplate, body 91, a
    second 24-byte slot of gear4u.CREATE_4U's range matches type and ID but holds no items (counts 245, item IDs past
    4U's item table: not a recipe row, C), so rows with an item past MAX_ITEM_4U are skipped)"""
    out = []
    for a in range(gear4u.CREATE_4U[0], gear4u.CREATE_4U[1], 24):
        if struct.unpack_from('<HH', exe, a + 4 - EXE_BASE) == (gear4u.CREATE_TYPE_4U[part], k):
            v = struct.unpack_from('<8H', exe, a + 8 - EXE_BASE)
            r = tuple((it, c) for it, c in zip(v[0::2], v[1::2]) if it)
            if all(it <= MAX_ITEM_4U for it, _ in r): out.append(r)
    return out


def check_4u(exe):
    """each pair's 4 pieces per part: kinds 13 / 14 / 29 / 30, one model per class, the same recipe and record values"""
    for pair, parts, tpl, model, tier, swap in PAIRS:
        for (part, pt), k in zip(gear4u.PARTS, parts):
            recs = [record_4u(exe, pt, k + j) for j in range(4)]
            assert [(r[4] & 3, r[4] & 16) for r in recs] == KIND_4U, (pair, part, [r[4] for r in recs])
            ms = [struct.unpack_from('<HH', r, 0) for r in recs]
            assert [m[0] for m in ms] == [model[0], 0, model[1], 0], (pair, part, ms)    # the male pieces' model
            a = [gear4u.armor_4u(exe, pt, k + j) for j in range(4)]
            assert a[0] == a[1] and a[2] == a[3], (pair, part)
            rc = [recipes_4u(exe, part, k + j) for j in range(4)]
            assert len(rc[0]) == 1 and all(set(r) == set(rc[0]) for r in rc), (pair, part, rc)
            REMAP[(pt, k + 1)] = k + 2


def patch_gear4u():
    """gear4u.armors reads piece k + 1 as the Gunner: point it at k + 2 for our pieces (docstring)"""
    a4, e4, t4 = gear4u.armor_4u, gear4u.exp_4u, gear4u.text4u
    by_part = {pt: {k: v for (p, k), v in REMAP.items() if p == pt} for _, pt in gear4u.PARTS}
    exp_tab = {gear4u.EXP_4U[part]: pt for part, pt in gear4u.PARTS}
    gear4u.armor_4u = lambda exe, pt, k: a4(exe, pt, REMAP.get((pt, k), k))
    gear4u.exp_4u = lambda exe, table, k: e4(exe, table, by_part[exp_tab[table]].get(k, k))

    def text(lang):
        t = dict(t4(lang))
        for part, pt in gear4u.PARTS:
            lst = list(t[part + 'Name'])
            for k, v in by_part[pt].items():
                lst[k] = lst[v]
            t[part + 'Name'] = lst
        return t
    gear4u.text4u = text


def low_anchors(exe, series, gnames):
    """[(4U head, GU series)] Blademaster, [..] Gunner: every GU series of rarity <= 3 (class by its flags +15 / +16,
    as gear4u.armors writes them) whose head name is a 4U head of rarity <= 3 with defense >= 3 (the first of that
    name; 4U's defense-1 heads, e.g. its Death Stench / Lagiacrus event copies, are left out)"""
    t4 = gear4u.text4u('eng')
    first = {}
    for k, n in enumerate(t4['HeadName']):
        a = gear4u.armor_4u(exe, 33, k)
        if n and n not in first and a['rare'] <= 3 and a['defense'] >= 3: first[n] = k
    out = ([], [])
    for i in range(len(gnames) // 10):
        r = series[8 + 127 * i:]
        if r[103] + 1 > 3 or gnames[10 * i] not in first or r[15] == r[16]: continue
        out[0 if r[15] else 1].append((first[gnames[10 * i]], i))
    assert len(out[0]) >= 3 and len(out[1]) >= 3, out
    return out


def defense_map(exe, series, anch, defs, tier):
    """{4U defense: GU defense}: x the anchors' mean GU / 4U ratio (Dalamadur's), the median for the many low ones"""
    out = {}
    for g, d4 in enumerate(defs):
        ratios = [series[8 + 127 * gu + 106] / gear4u.armor_4u(exe, 33, k)['defense'] for k, gu in anch[g]]
        out[d4] = int(d4 * (statistics.median if tier == 'LR' else statistics.mean)(ratios) + 0.5)
    return out


def armor_specs(R, exe):
    t4 = gear4u.text4u('eng')
    res = gu_arc(R.read('/nativeNX/loc/arc/resident.arc'))
    series = res['table\\armorSeriesData']
    gnames = gmd(gu_arc(R.read('/nativeNX/eng/arc/resident_eng.arc'))['eng\\table\\armorSeriesData_eng'])
    assert [gnames[10 * i] for i in (178, 560, 996)] == ['Kushala Glare', 'Kushala Glare S', 'Kushala Glare X']
    assert not {t4['HeadName'][p[1][0]] for p in PAIRS} & set(gnames), 'GU has a set of one of these names'
    gst = gmd(gu_arc(R.read('/nativeNX/eng/arc/resident_eng.arc'))['eng\\table\\skillTypeData_eng'])
    gtree = {gst[i]: i // 2 for i in range(0, len(gst), 2)}
    anchors = dict(ANCHORS, LR=low_anchors(exe, series, gnames))

    def tree(tree4, name):
        if name in DROPPED_TREES: return None
        return gtree[TREE_4U_GU.get(name, name)]
    specs = []
    for pair, parts, tpl, model, tier, swap in PAIRS:
        recipes = []
        for (part, _), k in zip(gear4u.PARTS, parts):
            r = [(t4['itemName'][it], c) for it, c in gear4u.armor_recipe_4u(exe, part, k)]
            assert len(r) == 4, (pair, part, r)
            recipes.append(r)
        defs = [gear4u.armor_4u(exe, 33, parts[0] + g)['defense'] for g in range(2)]
        specs.append(dict(template=tpl, model=model, parts=parts, defense=defense_map(exe, series, anchors[tier], defs, tier),
                          tree=tree, recipes=recipes, level_swap=swap, template_word=TEMPLATE_WORD))
    return specs


def main():
    R = RomFS(gear4u.GU_ROMFS)
    exe = open(EXE, 'rb').read()
    check_4u(exe)
    sys.path.insert(0, MON)
    import build as build_py
    series = gu_arc(R.read('/nativeNX/loc/arc/resident.arc'))['table\\armorSeriesData']
    assert tuple(build_py.ARMOR) == tuple(m for p in PAIRS if p[0] != 'Gloaming Arch' for m in p[3]), 'build.py ARMOR'
    for pair, parts, tpl, model, tier, swap in PAIRS:       # helm XFS from the template's GU model (build.py)
        for g in range(2):
            assert build_py.XFS_FROM[model[g]] == struct.unpack_from('<H', series, 8 + 127 * tpl[g] + 11)[0], (pair, g)
    patch_gear4u()
    mats = [items_em092.materials(R, exe)]
    specs = armor_specs(R, exe)
    for (pair, *_), s in zip(PAIRS, specs):
        print('%-15s defense %s' % (pair, s['defense']))
    tables, texts = gear4u.armors(NAME, mats, specs, R, exe)
    secs = [portdata.tbla(tables), portdata.txta(texts)]
    if sys.argv[1:] == ['show']:
        for s in secs: print(s.tag, portdata.decode(s.tag, s.bytes()))
        return
    for s in secs: print('wrote', portdata.write_section(NAME, s, 'armor'))


if __name__ == '__main__':
    main()
