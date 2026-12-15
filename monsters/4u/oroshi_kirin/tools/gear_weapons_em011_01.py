"""gear_weapons_em011_01.py : Oroshi Kirin's 4U weapon lines (0.4.0: the whole GS / SnS / LBG / SA / DB lines with
their High Rank weapons and the IG Icephantom, LINES; the text below up to "Data:" is the 0.2.0 state, see LINES and
notes/plan.md 12 for the current one) as records appended to
GU's loaded weapon tables -> data file sections TBLA / TXTA / KIRX of the oroshi_kirin entry (gen/*-weapons.sec,
tools/portdata.py; read by module/gear.c). Tables, 4U records and the rules every monster shares: tools/weapons4u.py;
this file: Oroshi Kirin's inputs (Ash Kecha Wacha's gear_weapons_em065_01.py, Rusted Kushala Daora's stand-ins).
Facts: C = read in code / data, S = strong, G = guess.

  gear_weapons_em011_01.py          write the sections (and check module/gear_hooks.txt holds the weapon class hooks)
  gear_weapons_em011_01.py show     print the per-weapon summary, the tables and the hooks; write nothing

Lines (C, 4U v1.1 exe, 2026-12-14: every 4U weapon whose create or upgrade recipe holds 4U 632 / 633 / 1455 / 1456,
the Oroshi Kirin materials, along the upgrade table's child IDs, record +16, weapons4u.UPGRADE_4U). Seven weapons hold
them: GS Frostsword (206, High Rank: Icehorn), LBG Frigid Kirin (78, High Rank: Icehorn) and five G weapons, each
the G upgrade of a High Rank weapon, each the end of its line (no child, C):
  GS     King Frostsword       (207, model 50; 4U parent 206 Frostsword)
  SnS    Icemaster Kirin       (212, model 47; 4U parent 100 Kirin Ice Ultimus)
  LBG    Frigid Kirin King     (138, model 31; 4U parent 78 Frigid Kirin)
  SA     Bitterbeast Kirin     (167, model 11; 4U parent 72 Kirin Thunderbolt)
  DB     Ritual Eidolons       (191, model 28; 4U parent 96 Ritual Hailscreamers)
None of the five 4U parents is a GU weapon (no GU level name equals one, any language, C: check_names), and the High
Rank ones need Kirin Icehorn, which no ported quest gives (the port has no High Rank Oroshi Kirin quest, as 4U:
notes/plan.md 4 / 5). So each G weapon is its own line, forged from its own 4U upgrade recipe's materials (weapons4u
first_upgrade, the repo's rule for a line whose 4U parent is missing: Ash Kecha Wacha's SA, Black Diablos'), the
parent left out. Left out (C): Frostsword and Frigid Kirin (High Rank, Icehorn, no source); the DB Ritual Eidolons
(two recipe items GU lacks with no repo substitute: LEFT_OUT, the user decides).
Data: affinity, defense, slots, rarity, price, phial, bowgun ammo = the 4U records'. Raw and element = the 4U records'
on GU's balance (each class's median of GU's final level / 4U at 4U G rarity, weapons4u.gu_scale), as every port since
Black Diablos (prompt point 37: a DEVIATION from 4U, wanted). Elements: ice on the three melee weapons (4U +12 = 5,
C); the LBG has none (C).
Sharpness: entries GU holds take its row; the others keep their 4U row in KIRX, mKireType the nearest GU row
(kire_near) as the fallback (the Desert Seltas' rule).
Stand-ins (records copied, then every 4U field set): GU Kirin's weapon of each class (C, GU MsgData_eng; Rusted Kushala
Daora's rule when the 4U parent is not in GU: the GU member of the monster's family): GS 63 Kirin Thundersword, SnS 60
Kirin Bolt Ultimus, LBG 6 Blitz Bowgun (level "Blitz Kirin"; its recoil / reload / deviation / rapid fire / special
ammo kept where 4U has none, logged by weapons4u), SA 47 Peal (level "Kirin Thunderpeal"), DB 36 Monarch (level
"Kirin Bolts").
Smithy order: after GU's and the earlier monsters' weapons of each class (weapons4u mSortID rule).
Models (C): 4U's numbers (allocations.toml weapon_models, free in GU: check_pwl), arcs tools/weapon4u2gu.py (build.py
weapons). Sounds (C): each 4U arc holds its own set (050 / 047 / 031 / 011 / 028), none a GU snd arc: converted
(build.py weapons, tools/wsnd4u2gu.py).
"""
import os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/oroshi_kirin
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
sys.path.insert(0, HERE)
import paths
sys.path.insert(0, paths.GU_PY)
import arcpack, gear4u, items_em011_01, portdata, weapons4u   # noqa: E402
from gear4u import EXE, EXE_BASE, RomFS, gu_arc, gmd   # noqa: E402
sys.path.insert(0, os.path.join(ROOT, 'monsters', '4u', 'white_monoblos', 'tools'))
import items_em007_05                               # noqa: E402  (0.5.1: Argent Stouthorn = White Monoblos' 3197)

NAME = 'oroshi_kirin'
STATUS = {2: 7}                          # 4U Paralysis -> GU mElement 7 (Black Diablos' map): the DB's second
# recipe items GU lacks (listed for review): Cosmicite Ore (Icemaster Kirin's; 4U's top regular G ore) -> Meldspar Ore
# (GU's top regular G ore: Gogmazios' / Azure Rathalos' / Red Khezu's substitute, S).
# 0.4.0 (the user's decision 2026-12-14: substitutes allowed, each written down; G = chosen, not traced):
#   Argent Stouthorn (Frostsword's; 4U White Monoblos' horn): 0.4.0 Diablos Hardhorn; 0.5.1 the real item, White
#   Monoblos' GU 3197 (3156 before 2026-12-15; monsters/4u/white_monoblos/tools/items_em007_05.py, its materials passed in spec()). The DB line's Yama Tsukami items (4U item texts: grown / found on Yama Tsukami; GU has no Yama Tsukami, C):
#   Dragonwood+ (High Rank) -> Elder Dragon Bone, Tsukami Fluid (High Rank) -> Elder Dragon Blood (GU's High Rank
#   Elder Dragon materials for a High Rank Elder Dragon's parts, G); Ancient Dragonmoss (G, 4U price 9,500) ->
#   Lrg ElderDragon Bone, Ancient Dragonwood (G, 4U price 17,620: the rarer) -> Lrg Elder Dragon Gem (GU's common /
#   rare G Elder Dragon materials, matched by 4U price, G).
SUBSTITUTES = {'Cosmicite Ore': 'Meldspar Ore',
               'Dragonwood+': 'Elder Dragon Bone', 'Tsukami Fluid': 'Elder Dragon Blood',
               'Ancient Dragonmoss': 'Lrg ElderDragon Bone', 'Ancient Dragonwood': 'Lrg Elder Dragon Gem'}
# GU NN, GU stand-in ID, 4U parent (None: the line starts with a 4U create recipe), 4U IDs, first_upgrade
# 0.4.0: the whole 4U lines (C, 2026-12-14: create rows + the upgrade table's children, scratch scan): the High Rank
# weapons need Kirin Icehorn, now GU 3194 (items_em011_01.py). The 0.2.0 G weapons' GU IDs move up within Oroshi's own
# rows (not shipped, not played: no save holds them).
LINES = [(0, 63, None, (99, 206, 207), False),     # Emperor Frostsword .. Frostsword .. King Frostsword
         (1, 60, None, (100, 212), False),         # Kirin Ice Ultimus .. Icemaster Kirin
         (6, 6, None, (77, 78, 138), False),       # Frigid Bowgun .. Frigid Kirin .. Frigid Kirin King
         (8, 47, None, (72, 167), False),          # Kirin Thunderbolt .. Bitterbeast Kirin
         (11, 36, None, (96, 191), False),         # Ritual Hailscreamers .. Ritual Eidolons (ice + paralysis)
         (13, 41, None, (93,), True)]              # Icephantom (G, model 35; its 4U IG upgrade row has ID / level 0,
                                                   # a G weapon upgraded from an HR one, C; that parent not traced):
                                                   # forged from its own upgrade materials, first_upgrade
# LEFT OUT (C): the 4U IG line Verdant Levin 22 (a GU weapon level: GU IG 41) / Violindigo Hail 23 / Violazure Sleet 24 /
# Violverdant Glaze 25 (model 9; Kirin Frost Tail / Icehorn in its rows, but also the normal Kirin's Thundertail and
# Azure Horn, C). Its upgrade links (4U's IG table) were not traced within the time box, so whether it is Oroshi's line
# and whether Icephantom ends it stays OPEN (G that it is a mixed Kirin / Oroshi line). Not built.
LEFT_OUT = [(13, 22), (13, 23), (13, 24), (13, 25)]
# a GU level name the stand-in carries (checked): GU Kirin's weapon of the class
STANDIN_OF = {0: 'Kirin Thundersword', 1: 'Kirin Bolt Ultimus', 6: 'Blitz Kirin', 8: 'Kirin Thunderpeal',
              11: 'Kirin Bolts', 13: 'Verdant Levin'}
# every 4U arc holds its own sound set (converted), but the IG Icephantom's (model 35) names set 2 (C: its waves),
# GU's IG snd arc 002 (checked in check_pwl): that set (Rusted Kushala Daora's SRQR_MODEL rule)
SRQR_MODEL = {(13, 35): 2}
IG_INSECT, IG_INSECT_4U = 12, 1          # 4U extra 1 = Impact -> GU mInsectType 12 Mauldrone (Tidal Najarala's rule)
PWL_FIX = []                             # every model's GU motion set has its gNN arc (check_pwl)
GEAR_SRC = os.path.join(ROOT, 'dump/gear_src/weapons/4u/data')
PFX = {0: 'two', 1: 'one', 2: 'ham', 3: 'lan', 4: 'hbg', 6: 'lbg', 7: 'swo', 8: 'axe', 9: 'gun', 10: 'bow',
       11: 'sou', 12: 'hue', 13: 'rod', 14: 'gaxe'}
LANGS_GU = ('eng', 'fre', 'ger', 'ita', 'spa')
OUR_4U = {632, 633, 1455, 1456}          # Kirin Icehorn, Kirin Frost Tail, Kirin Ice Peak, Kirin Frostlash (4U)


def arc_4u(nn, model):
    """the 4U weapon arc of a model (LBG arcs may be named hue, the Desert Seltas' arc_4u)"""
    for pfx in (PFX[nn],) + (('hue',) if nn == 6 else ()):
        p = os.path.join(GEAR_SRC, 'pl_%s%03d.arc' % (pfx, model))
        if os.path.exists(p): return p
    raise FileNotFoundError((nn, model))


def sound_set_4u(nn, model):
    """the wave set number of the 4U weapon arc of a model (its waves are named <pfx>NNN_k)"""
    ents = arcpack.read(open(arc_4u(nn, model), 'rb').read())[1]
    sets = {re.match(r'[a-z]+(\d+)_', p.split('\\')[-1]).group(1) for p, t, d in ents if '\\wave\\' in p}
    assert len(sets) == 1, (nn, model, sets)
    return int(sets.pop())


def upgrade_row(exe, nn, i):
    """(4 x {item, count}, child IDs) of a 4U weapon's upgrade row (24 B: +0 items, +16 4 x u16 children)"""
    ctype = weapons4u.CLASS_INFO[nn][3]
    a = weapons4u.u32(exe, weapons4u.UPGRADE_4U + 4 * (ctype - 7)) + 24 * i - EXE_BASE
    return struct.unpack_from('<8H', exe, a), [c for c in struct.unpack_from('<4H', exe, a + 16) if c]


def check_lines(exe):
    """the lines are every 4U weapon whose upgrade recipe holds its materials, but the two High Rank ones left out
    (docstring); each G weapon is its parent's child and has no child"""
    t4 = gear4u.text4u('eng')
    found = set()
    create = {}
    for a in range(weapons4u.CREATE_4U[0], weapons4u.CREATE_4U[1], 24):
        ty, k = struct.unpack_from('<HH', exe, a + 4 - EXE_BASE)
        create[(ty, k)] = struct.unpack_from('<8H', exe, a + 8 - EXE_BASE)[0::2]
    for nn, (short, key, ptab, ctype) in sorted(weapons4u.CLASS_INFO.items()):
        names = t4.get(key + 'Name') or t4.get(key + 'name')
        for i in range(1, len(names)):
            if nn == 13:      # the IG's own upgrade table (weapons4u.IG_UPGRADE_4U)
                items = struct.unpack_from('<6H', exe, weapons4u.IG_UPGRADE_4U + 12 * i - EXE_BASE)[2::2]
            else:
                items = upgrade_row(exe, nn, i)[0][0::2]
            if (set(items) | set(create.get((ctype, i), ()))) & OUR_4U: found.add((nn, i))
    want = sorted({(nn, i) for nn, sid, parent, ids4u, _ in LINES for i in ids4u} | set(LEFT_OUT))
    assert sorted(found) == want, ('4U weapons with its materials changed', sorted(found))
    for nn, sid, parent, ids4u, first_upgrade in LINES:
        if nn != 13:
            for a, b in zip(ids4u, ids4u[1:]):
                assert upgrade_row(exe, nn, a)[1] == [b], (nn, a, b)
            assert upgrade_row(exe, nn, ids4u[-1])[1] == [], (nn, ids4u[-1], 'has a child')
        assert first_upgrade or (weapons4u.CLASS_INFO[nn][3], ids4u[0]) in create, (nn, ids4u[0], 'no create row')


def check_pwl(R, exe):
    """every model's GU motion set (pl_wNN record at the model number) has its gNN arc, no GU model arc / snd arc exists
    at our numbers"""
    res = gu_arc(R.read('/nativeNX/loc/arc/resident.arc'))
    ours = {(nn, weapons4u.weapon_4u(exe, nn, weapons4u.CLASS_INFO[nn][2], i)['model'])
            for nn, sid, parent, ids4u, _ in LINES for i in ids4u}
    for nn, m in sorted(ours):
        pwl = res['weapon\\w%02d\\pwl\\pl_w%02d' % (nn, nn)]
        assert m < struct.unpack_from('<I', pwl, 4)[0], (nn, m)
        g = struct.unpack_from('<I', pwl, 8 + 16 * m)[0]
        assert '/nativeNX/arc/weapon/w%02d/g%02d.arc' % (nn, g) in R.files, (nn, m, g)
        assert '/nativeNX/arc/weapon/w%02d/%03d.arc' % (nn, m) not in R.files, (nn, m)
        assert '/nativeNX/arc/weapon/w%02d/snd/%03d.arc' % (nn, m) not in R.files, (nn, m)
        n, rows = weapons4u.table(res['table\\weapon%02dBaseData' % nn], weapons4u.base_layout(nn))
        assert not [r['mIndex'] for r in rows if r['mModelID'] == m], (nn, m, 'a GU weapon uses the model')
    for (nn, m), s in SRQR_MODEL.items():
        assert '/nativeNX/arc/weapon/w%02d/snd/%03d.arc' % (nn, s) in R.files, (nn, s)


def sound_arcs(exe):
    """[(class, model)] whose 4U arc holds its own set: build.py step weapons converts them (tools/wsnd4u2gu.py)"""
    return sorted({(nn, w['model']) for nn, sid, parent, ids4u, _ in LINES
                   for w in [weapons4u.weapon_4u(exe, nn, weapons4u.CLASS_INFO[nn][2], i) for i in ids4u]
                   if (nn, w['model']) not in SRQR_MODEL})


def check_names(R, exe):
    """no 4U name of its weapons and no 4U parent is a GU weapon name of the same class (any of its three level names,
    MsgData 6 i + 0 / 2 / 4), in any language; the stand-in carries STANDIN_OF"""
    for lang in LANGS_GU:
        lres = gu_arc(R.read('/nativeNX/%s/arc/resident_%s.arc' % (lang, lang)))
        t4 = gear4u.text4u(lang)
        for nn, sid, parent, ids4u, _ in LINES:
            g = gmd(lres['%s\\table\\weapon%02dMsgData_%s' % (lang, nn, lang)])
            gu_names = {g[6 * i + j] for i in range(len(g) // 6) for j in (0, 2, 4)}
            key = weapons4u.CLASS_INFO[nn][1]
            names = t4.get(key + 'Name') or t4.get(key + 'name')
            clash = [names[i] for i in ids4u if names[i] in gu_names]
            assert not clash, ('a weapon name GU has too: label it (4U) as Monoblos\' GS', lang, nn, clash)
            assert parent is None or names[parent] not in gu_names, \
                ('its 4U parent is a GU weapon: take it as the stand-in', lang, nn)
            if lang == 'eng':
                assert STANDIN_OF[nn] in (g[6 * sid], g[6 * sid + 2], g[6 * sid + 4]), (nn, sid, g[6 * sid])


def kire_near(exe, res, kire4):
    """{4U sharpness entry: GU row} for the entries GU has no equal row of: the least sum of absolute differences over
    GU's own rows (a port's rows exist only with its package), the lower row on a tie (Desert Seltas' kire_near)"""
    kn, rows = weapons4u.table(res['table\\kireajiData'], weapons4u.KIRE)
    out = {}
    for i in kire4:
        v = weapons4u.KIRE.dec(exe[weapons4u.KIRE_4U + 14 * i - EXE_BASE:][:14])
        if v in rows: continue                          # kire_reuse: GU's equal row
        out[i] = min(range(kn), key=lambda r: (sum(abs(rows[r][k] - v[k]) for k in v), r))
    return out


def spec(R):
    exe = open(EXE, 'rb').read()
    check_lines(exe)
    check_names(R, exe)
    res = gu_arc(R.read('/nativeNX/loc/arc/resident.arc'))
    lres = gu_arc(R.read('/nativeNX/eng/arc/resident_eng.arc'))
    t4 = gear4u.text4u('eng')
    classes, kire = [], []
    for nn, sid, parent, ids4u, first_upgrade in LINES:
        ws = [weapons4u.weapon_4u(exe, nn, weapons4u.CLASS_INFO[nn][2], i) for i in ids4u]
        srqr = {SRQR_MODEL.get((nn, w['model']), w['model']) for w in ws}
        for w in ws:                                     # each 4U arc's sound set: its own model's, or SRQR_MODEL's
            assert sound_set_4u(nn, w['model']) == SRQR_MODEL.get((nn, w['model']), w['model']), (nn, w['model'])
        c = dict(nn=nn, standin=sid, ids4u=ids4u, first_upgrade=first_upgrade)
        if len(srqr) == 1 and srqr != {ws[0]['model']}: c['srqr'] = srqr.pop()   # one set for the whole line
        if nn == 13: c.update(insect=IG_INSECT, insect_4u=IG_INSECT_4U)
        c['raw_scale'], c['elem_scale'] = weapons4u.gu_scale(nn, res, lres, t4, exe)
        print('scale %-6s raw x %.3f, element x %.3f' % (weapons4u.CLASS_INFO[nn][0], c['raw_scale'], c['elem_scale']))
        classes.append(c)
        for w in ws:
            if 'sharp' in w and w['sharp'] not in kire: kire.append(w['sharp'])
    return dict(name=NAME, materials=[items_em011_01.materials(R, exe), items_em007_05.materials(R, exe)], classes=classes, status=STATUS, kire_4u=kire,
                kire_reuse=True, kire_near=kire_near(exe, res, kire), pwl_fix=PWL_FIX, substitutes=SUBSTITUTES)


def main():
    R = RomFS(gear4u.GU_ROMFS)
    exe = open(EXE, 'rb').read()
    check_pwl(R, exe)
    s = spec(R)
    exact = []                                           # the kire_near weapons' own 4U rows (KIRX)
    tables, texts, hooks, summary, log, kire = weapons4u.build(s, exact)
    secs, hk = weapons4u.sections(tables, texts, hooks, s['pwl_fix'], exact)
    have = set(open(weapons4u.OUT_HOOKS, encoding='utf-8').read().split())
    missing = [l for l in hk.splitlines() if not set(l.split()) <= have]
    weapons4u.show(summary, log, kire, tables, hooks, s['status'])
    print('sharpness rows nearest the 4U entries %s' % s['kire_near'])
    for nn, wid, level, row, slash in exact:
        print('own sharpness w%02d %3d Lv%d: 4U %s, GU row %d the fallback' % (nn, wid, level, slash, row))
    for short, i, name, b, r, mats, k in summary:        # elements (weapons4u.show prints statuses only)
        if 'mElement' in b:
            print('element %-6s %3d %-24s %d:%d' % (short, i, name, b['mElement'], r['mElementValue'] * 10))
    print('hooks missing from module/gear_hooks.txt:', missing or 'none')
    print('sound arcs to convert:', sound_arcs(exe))
    if sys.argv[1:] == ['show']:
        return
    assert not missing, 'module/gear_hooks.txt lacks %s: run tools/weapons4u.write_hooks' % missing
    for sec in secs: print('wrote', portdata.write_section(NAME, sec, 'weapons'))


if __name__ == '__main__':
    main()
