"""gear_weapons_em032_01.py : Brute Tigrex's 4U weapon lines (11 lines, 24 weapons: the "Accursed" High Rank weapons
and the G "Grave" weapons up to the last one holding his materials) as records appended to GU's loaded weapon tables ->
data file sections TBLA / TXTA (/ KIRX) of the brute_tigrex entry (gen/*-weapons.sec, tools/portdata.py; read by
module/gear.c). Tables, 4U records and the rules every monster shares: tools/weapons4u.py; this file: his inputs (Blue
Kut-Ku's gear_weapons_em008_01.py). Facts: C = read in code / data, S = strong, G = guess.

  gear_weapons_em032_01.py          write the sections (and check module/gear_hooks.txt holds the weapon class hooks)
  gear_weapons_em032_01.py show     print the per-weapon summary, the tables and the hooks; write nothing

Lines (C, 4U v1.1 exe, 2026-12-14, scratch scan: every 4U weapon whose upgrade / create recipe holds 4U 578..581 /
1307..1310, his materials, along the upgrade table's child IDs). Each line branches off a GU Tigrex weapon in 4U (the
parent, a GU name: GU's Tigrex weapons; DB / HH off Blizzarioths / Sonic Glass): standalone lines, no GU weapon record
touched, the first weapon forged from the materials of its 4U upgrade recipe (the parent left out, first_upgrade):
  GS     Accursed Blade -> Veined Graveblade -> Veined Graveblade+                  (43 44 160)
  SnS    Accursed Claw -> Roaring Gravesword                                         (60 61)
  Hammer Accursed Striker                                                            (45; 46 / 171: OPEN below)
  Lance  Accursed Stinger -> Predator Gravelance -> Predator Gravelance+             (32 33 138)
  HBG    Accursed Roar -> Accursed Bellow -> Accursed Bellow+                        (31 32 99)
  LS     Tigrine Hunger -> Tigrine Appetence -> Tigrine Appetence+                   (38 39 148)
  SA     Accursed Switcher -> Sheltered Graveaxe -> Sheltered Graveaxe+              (46 47 139)
  GL     Accursed Blast -> Menacing Gravegun -> Menacing Gravegun+                   (41 42 154)
  Bow    Accursed Bow                                                                (32; 33 / 126: OPEN below)
OPEN (2026-12-14, C: build.py step weapons): two Grave models do not convert with tools/weapon4u2gu.py, so their
weapons are left out for now: Hammer model 026 (Tussive Gravemace / Gravemace+: a type-9 material with a tEnvMap
state, "no GU template with signature"), Bow model 033 (Piercing Gravebow / Gravebow+: "mesh with a second bone
weight: no 1-weight GU format"). A converter fix brings them (still failing on the Molten port's try, 2026-12-14); no
other model stands in (no look change).
  DB     Accursed Slicers                                                            (11)
  HH     Accursed Wail                                                               (37)
The G "Grave" weapons are Molten Tigrex's line (4U M.Tigrex materials, C) with his materials in the "+" step (C);
the plain Grave weapons (44, 61, 46, 33, 39, 47, 42, 33) hold only Molten items and stand in the line to reach the
"+" one. Left out (OTHER_CHILDREN, the Molten port's: monsters/4u/molten_tigrex/tools/gear_weapons_em032_02.py): the pure Molten ends (Deified Grisblade, Roaring Gravesword+ /
Reigning Grissword, Wracking Grismace, Ruthless Grislance, Tigrine Esurience, Crazed Grisaxe, Hounding Grisgun, Soaring
Grisbow, DB Pouncing Graveclaws line, HH Howling Gravedrum line), the HBG Gravecannon line (a Molten create row), the
4U children that are other monsters' lines (GL Demon Gunlance, SA Axe Semper Tyrannis: GU names). Also left out: other
monsters' weapons with one of his parts (Scylla Razor, Dark of Night, Dual Cross Brand, Master Musterer, Overclocker,
Barroth Hammer, Diablos Spear, Omnivoracious, Crimson Monoblos, Orcus Barqus, Tigrex Wargun, Vermilingua, Big
Slugger, Jungle Bow II, Frozen Cleavers, Blizztrios Fangs, Arachnoscale+, the IGs Reaper's Stroke / Sand Fauchard+, the
event GS Universal Chrome): GU's own recipes stay (additions only), the ports' own lines are theirs.
Molten Tigrex's items (0.1.1, 2026-12-14): the Grave weapons' M.Tigrex Fang+ / Scale+ / Carapace / Blastclaw / Tail
and Pulsating Blastheart are the real items, Molten Tigrex's GU 3206..3211 (monsters/4u/molten_tigrex/tools/
items_em032_02.py, its materials passed in spec(), Oroshi Kirin's cross-package rule; C: 4U recipe names). 0.1.0 had
Brute's own G items / Tigrex Lash / Tigrex Mantle as substitutes.
SUBSTITUTES (G, the user's rule 2026-12-14: a material GU lacks gets a GU stand-in, written down): Yoldspar Ore ->
Fucium Ore, Cosmicite Ore -> Meldspar Ore (the repo's ore rule: Black Gravios', Oroshi's; no package ships them).
Data: affinity, defense, slots, rarity, price, phial, bowgun ammo, notes = the 4U records'. Raw and element = the 4U
records' on GU's balance (weapons4u.gu_scale, prompt point 37, a DEVIATION from 4U, wanted).
Sharpness: entries GU holds take its row, the others keep their 4U row in KIRX with the nearest GU row as the fallback.
Stand-ins (records copied, then every 4U field set): GU Tigrex's weapon of each class (C, GU MsgData_eng): GS 38 Tiger
Jawblade, SnS 40 Rex Talon, Hammer 4 Striped Striker, Lance 16 Tiger Stinger, HBG 16 Tigrex Howl, LS 29 Tigrine Edge, SA
36 Rex Slasher, GL 33 Tiger Blast, Bow 19 Tigrex Archer, DB 19 Rex Slicers, HH 34 Striped Dragonga.
Models (C): 4U's numbers (free in GU: check_pwl; allocations.toml weapon_models holds the first per class), arcs
tools/weapon4u2gu.py (build.py weapons). Sounds (C): each 4U arc's own set (sound_set_4u, checked).
"""
import os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/brute_tigrex
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
sys.path.insert(0, HERE)
import paths
sys.path.insert(0, paths.GU_PY)
import arcpack, gear4u, items_em032_01, portdata, weapons4u   # noqa: E402
from gear4u import EXE, EXE_BASE, RomFS, gu_arc, gmd   # noqa: E402
sys.path.insert(0, os.path.join(ROOT, 'monsters', '4u', 'molten_tigrex', 'tools'))
import items_em032_02                               # noqa: E402  (0.1.1: Molten Tigrex's items, GU 3206..)

NAME = 'brute_tigrex'
STATUS = {4: 9}                          # 4U Blast -> GU mElement 9 (Dalamadur's spec, C): the Grave weapons
SUBSTITUTES = {'Yoldspar Ore': 'Fucium Ore', 'Cosmicite Ore': 'Meldspar Ore'}
# GU NN, GU stand-in ID, 4U parent (checked: its children include the line's first weapon), 4U IDs, first_upgrade
LINES = [(0, 38, 42, (43, 44, 160), True),
         (1, 40, 59, (60, 61), True),
         (2, 4, 44, (45,), True),
         (3, 16, 31, (32, 33, 138), True),
         (4, 16, 30, (31, 32, 99), True),
         (7, 29, 37, (38, 39, 148), True),
         (8, 36, 45, (46, 47, 139), True),
         (9, 33, 40, (41, 42, 154), True),
         (10, 19, 31, (32,), True),
         (11, 19, 224, (11,), True),
         (12, 34, 177, (37,), True)]
# 4U children of his weapons that are not ported (checked in spec(): every other child is the line's next weapon)
OTHER_CHILDREN = {(0, 160): (161,), (1, 61): (177,), (2, 45): (46,), (3, 138): (139,), (4, 31): (33,),
                  (7, 148): (149,), (8, 47): (141,), (8, 139): (140,), (9, 41): (43,), (9, 154): (155,),
                  (10, 32): (33,), (11, 11): (12,), (12, 37): (38,)}
# SA model 3 (Accursed Switcher): GU ships w08/snd/003.arc, used by no GU SA (no BaseData mSrqrNo 3, C) and no model
# arc 003: GU's own leftover of the same set number (GU kept 4U's numbers, S), taken as it is, not overwritten
SRQR_MODEL = {(8, 3): 3}
# SA phial: 4U type 4 (Exhaust) on all three axes; its strength is 4U's own hidden value (tools/weapons4u.py PHIAL_4U,
# upstream 2026-12-14; until then a chosen value: 32 / 38 / 45)
LABEL_4U = {}
GU_MODELS = {}
BOW = dict(kyoku=None)                   # arc shot: the stand-in's; tame, charges, coatings: the 4U record's
PWL_FIX = []
GEAR_SRC = os.path.join(ROOT, 'dump/gear_src/weapons/4u/data')
PFX = {0: 'two', 1: 'one', 2: 'ham', 3: 'lan', 4: 'hbg', 6: 'lbg', 7: 'swo', 8: 'axe', 9: 'gun', 10: 'bow',
       11: 'sou', 12: 'hue', 13: 'rod', 14: 'gaxe'}
LANGS_GU = ('eng', 'fre', 'ger', 'ita', 'spa')
OUR_4U = {578, 579, 580, 581, 1307, 1308, 1309, 1310}


def arc_4u(nn, model):
    """the 4U weapon arc of a model (LBG arcs are named hue in the 4U RomFS, the Desert Seltas' arc_4u)"""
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


def children_4u(exe, nn, i):
    """child weapon IDs of a 4U weapon (upgrade table record +16, 4 x u16)"""
    ctype = weapons4u.CLASS_INFO[nn][3]
    a = weapons4u.u32(exe, weapons4u.UPGRADE_4U + 4 * (ctype - 7)) + 24 * i - EXE_BASE
    return [c for c in struct.unpack_from('<4H', exe, a + 16) if c]


def upgrade_items(exe, nn, i):
    ctype = weapons4u.CLASS_INFO[nn][3]
    a = weapons4u.u32(exe, weapons4u.UPGRADE_4U + 4 * (ctype - 7)) + 24 * i - EXE_BASE
    return set(struct.unpack_from('<8H', exe, a)[0::2]) - {0}


def check_lines(exe):
    """every line holds his materials in its first weapon and its last (the lines end at the last one with them)"""
    for nn, sid, parent, ids4u, _ in LINES:
        assert upgrade_items(exe, nn, ids4u[0]) & OUR_4U and upgrade_items(exe, nn, ids4u[-1]) & OUR_4U, (nn, ids4u)
        for (c, a), kids in OTHER_CHILDREN.items():
            if c == nn and a == ids4u[-1]:
                assert not any(upgrade_items(exe, nn, k) & OUR_4U for k in kids), (nn, a, 'a left-out child with his items')


def check_pwl(R, exe):
    """every model's GU motion set (pl_wNN record at the model number) has its gNN arc, and no GU model arc / snd arc
    exists at our numbers"""
    res = gu_arc(R.read('/nativeNX/loc/arc/resident.arc'))
    ours = {(nn, weapons4u.weapon_4u(exe, nn, weapons4u.CLASS_INFO[nn][2], i)['model'])
            for nn, sid, parent, ids4u, _ in LINES for i in ids4u}
    for nn, m in sorted(ours):
        pwl = res['weapon\\w%02d\\pwl\\pl_w%02d' % (nn, nn)]
        assert m < struct.unpack_from('<I', pwl, 4)[0], (nn, m)
        g = struct.unpack_from('<I', pwl, 8 + 16 * m)[0]
        assert '/nativeNX/arc/weapon/w%02d/g%02d.arc' % (nn, g) in R.files, (nn, m, g)
        assert '/nativeNX/arc/weapon/w%02d/%03d.arc' % (nn, m) not in R.files, (nn, m)
        assert ('/nativeNX/arc/weapon/w%02d/snd/%03d.arc' % (nn, m) in R.files) == ((nn, m) in SRQR_MODEL), (nn, m)
    res_rows = {nn: weapons4u.table(res['table\\weapon%02dBaseData' % nn], weapons4u.base_layout(nn))[1]
                for nn, m in SRQR_MODEL}
    for (nn, m), st in SRQR_MODEL.items():
        assert not [r for r in res_rows[nn] if r['mSrqrNo'] == st or r['mModelID'] == m], (nn, m, st)
    return sorted(ours)


def sound_arcs(exe):
    """[(class, model)] whose 4U arc holds its own set to convert (build.py WEAPONS / step weapons)"""
    return sorted({(nn, weapons4u.weapon_4u(exe, nn, weapons4u.CLASS_INFO[nn][2], i)['model'])
                   for nn, sid, parent, ids4u, _ in LINES for i in ids4u} - set(SRQR_MODEL))


def check_names(R, exe):
    """no 4U name of his weapons is a GU weapon name of the same class (any of its three level names), in any language"""
    for lang in LANGS_GU:
        lres = gu_arc(R.read('/nativeNX/%s/arc/resident_%s.arc' % (lang, lang)))
        t4 = gear4u.text4u(lang)
        for nn, sid, parent, ids4u, _ in LINES:
            g = gmd(lres['%s\\table\\weapon%02dMsgData_%s' % (lang, nn, lang)])
            gu_names = {g[6 * i + j] for i in range(len(g) // 6) for j in (0, 2, 4)}
            key = weapons4u.CLASS_INFO[nn][1]
            names = t4.get(key + 'Name') or t4.get(key + 'name')
            clash = sorted(i for i in ids4u if names[i] in gu_names)
            assert not clash, ('a weapon name GU has too', lang, nn, [names[i] for i in clash])


def kire_near(exe, res, kire4):
    """{4U sharpness entry: GU row} for the entries GU has no equal row of (the Desert Seltas' kire_near)"""
    kn, rows = weapons4u.table(res['table\\kireajiData'], weapons4u.KIRE)
    out = {}
    for i in kire4:
        v = weapons4u.KIRE.dec(exe[weapons4u.KIRE_4U + 14 * i - EXE_BASE:][:14])
        if v in rows: continue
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
        ptab = weapons4u.CLASS_INFO[nn][2]
        assert parent is None or ids4u[0] in children_4u(exe, nn, parent), (nn, parent)
        for a, b in zip(ids4u, ids4u[1:] + (None,)):     # the line follows the upgrade table; the rest is not ported
            want = ([b] if b else []) + list(OTHER_CHILDREN.get((nn, a), ()))
            assert sorted(children_4u(exe, nn, a)) == sorted(want), (nn, a, children_4u(exe, nn, a), want)
        ws = [weapons4u.weapon_4u(exe, nn, ptab, i) for i in ids4u]
        for w in ws:                                     # each 4U arc's sound set: its own model's
            assert sound_set_4u(nn, w['model']) == SRQR_MODEL.get((nn, w['model']), w['model']), (nn, w['model'])
        c = dict(nn=nn, standin=sid, ids4u=ids4u, first_upgrade=first_upgrade)
        c['raw_scale'], c['elem_scale'] = weapons4u.gu_scale(nn, res, lres, t4, exe)
        if nn == 10: c['bow'] = BOW
        print('scale %-6s raw x %.3f, element x %.3f' % (weapons4u.CLASS_INFO[nn][0], c['raw_scale'], c['elem_scale']))
        classes.append(c)
        for w in ws:
            if 'sharp' in w and w['sharp'] not in kire: kire.append(w['sharp'])
    return dict(name=NAME, materials=[items_em032_01.materials(R, exe), items_em032_02.materials(R, exe)], classes=classes, status=STATUS, kire_4u=kire,
                kire_reuse=True, kire_near=kire_near(exe, res, kire), pwl_fix=PWL_FIX, substitutes=SUBSTITUTES)


def main():
    R = RomFS(gear4u.GU_ROMFS)
    models = check_pwl(R, open(EXE, 'rb').read())
    print('models', models)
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
    print('hooks missing from module/gear_hooks.txt:', missing or 'none')
    if sys.argv[1:] == ['show']:
        return
    assert not missing, 'module/gear_hooks.txt lacks %s: run tools/weapons4u.write_hooks' % missing
    for sec in secs: print('wrote', portdata.write_section(NAME, sec, 'weapons'))


if __name__ == '__main__':
    main()
