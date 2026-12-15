"""gear_weapons_em032_02.py : Molten Tigrex's 4U weapon lines (the weapons of his 4U lines that Brute Tigrex's package
does not ship) as records appended to GU's loaded weapon tables -> data file sections TBLA / TXTA / KIRX of the
molten_tigrex entry (gen/*-weapons.sec, tools/portdata.py; read by module/gear.c). Tables, 4U records and the rules
every monster shares: tools/weapons4u.py; this file: his inputs (Brute Tigrex's gear_weapons_em032_01.py is the
template, Oroshi Kirin's the cross-package materials). Facts: C = read in code / data, S = strong, G = guess.

  gear_weapons_em032_02.py          write the sections (and check module/gear_hooks.txt holds the weapon class hooks)
  gear_weapons_em032_02.py show     print the per-weapon summary, the tables and the hooks; write nothing

Lines (C, 4U v1.1 exe, 2026-12-14, scratch molten_gear/scan.py + scan2.py: every 4U weapon whose create or upgrade
recipe holds 4U 582..587 / 1311..1316, his materials, along the upgrade table's child IDs; check_lines asserts the
whole list). His 4U lines are the "Grave" lines that branch off Brute Tigrex's "Accursed" weapons (and the LBG off GU
Tigrex's Tigrex Wargun); Brute Tigrex's package ships the first Grave weapons up to the last one holding Brute's
materials (its LINES, imported here and asserted disjoint). The rest is his: each a standalone line, no GU or Brute
record touched, the first weapon forged from the materials of its own 4U upgrade recipe (first_upgrade, the parent left
out), but the HBG Gravecannon, which has a 4U create recipe (C):
  GS     Deified Grisblade                                                  (161; 4U parent 160 Veined Graveblade+, Brute's)
  SnS    Roaring Gravesword+ -> Reigning Grissword                          (177 178; parent 61 Roaring Gravesword, Brute's)
  Lance  Ruthless Grislance                                                 (139; parent 138 Predator Gravelance+, Brute's)
  HBG    Gravecannon -> Furious Gravecannon -> Furious Gravecannon+ -> Livid Griscannon
                                                                            (33 34 100 101; create row; parent 31 Brute's)
  LBG    Heavy Grisfire                                                     (144; parent 143 Tigrex Wargun, a GU level name)
  LS     Tigrine Esurience                                                  (149; parent 148 Tigrine Appetence+, Brute's)
  SA     Crazed Grisaxe                                                     (140; parent 139 Sheltered Graveaxe+, Brute's)
  GL     Hounding Grisgun                                                   (155; parent 154 Menacing Gravegun+, Brute's)
  DB     Pouncing Graveclaws -> Pouncing Graveclaws+ -> Razor Grisclaws     (12 138 139; parent 11 Accursed Slicers, Brute's)
  HH     Howling Gravedrum -> Howling Gravedrum+ -> Dancing Grisdrum        (38 117 118; parent 37 Accursed Wail, Brute's)
OPEN (2026-12-14, C: tools/weapon4u2gu.py run on the two models, scratch): the two Grave models still do not convert,
so these lines are LEFT_OUT (no other model stands in: no look change):
  Hammer Tussive Gravemace -> Tussive Gravemace+ -> Wracking Grismace (46 171 172, model 026): "no GU template with
         signature (('BSSolid', 'DSZTestWrite', 'RSMesh', 'IAFilter2', 'tEnvMap'), ('tAlbedoMap',), 9)"
  Bow    Piercing Gravebow -> Piercing Gravebow+ -> Soaring Grisbow (33 126 127, model 033): "0x7BA7401B mesh with a
         second bone weight: no 1-weight GU format"
Not his (OTHERS, S: other monsters' 4U lines with one M.Tigrex part; GU's / their ports' own): Cheda Blade+, Rose
Highness, Naab Sword+, Matraca Hammer+, Harbah Lance+, Sayyad Cannon+, Rasasa Bowgun+, Khanga Edge+, Aksa Switch+, Jaya
Gunlance+, Shalya Bow+, Zakun Twins+, Vadya Muse+, the IGs Forewalker / Idrovellir / Altair+, the CB Aslat Charger+;
SA 194 Motor Burst (rarity 1, raw 70, a recipe equal to DB 12's: G, a row read past a table's end, not a weapon of his).
Materials: his (items_em032_02), Brute Tigrex's (items_em032_01: B.Tigrex parts of the Hammer / Bow "+" steps, needed
once those lines convert) and Black Gravios' (items_em005_01: B.Gravios Pallium, Deified Grisblade's, 4U 1471 = its
GU 3036.. item, C) passed together (Oroshi Kirin's rule). Every other recipe item is a GU item under its 4U English name
(C: Tigrex Hardclaw / Cortex / Lash / Hardfang / Mantle / Maw, Meldspar Ore, Brach Scalp+, Wyvern Gem, Teostra Claw+,
Rathalos Ruby): SUBSTITUTES is empty.
Data: affinity, defense, slots, rarity, price, phial, bowgun ammo, notes = the 4U records'. Raw and element = the 4U
records' on GU's balance (weapons4u.gu_scale, prompt point 37, a DEVIATION from 4U, wanted). Blast: 4U status 4 -> GU
mElement 9 (Brute's STATUS).
Sharpness: entries GU holds take its row, the others keep their 4U row in KIRX with the nearest GU row as the fallback.
Stand-ins (records copied, then every 4U field set): GU Tigrex's weapon of each class (C, GU MsgData_eng; Brute's
choice): GS 38 Tiger Jawblade, SnS 40 Rex Talon, Lance 16 Tiger Stinger, HBG 16 Tigrex Howl, LBG 35 Tigrex Tank (its
level "Tigrex Wargun" = the 4U parent of Heavy Grisfire), LS 29 Tigrine Edge, SA 36 Rex Slasher, GL 33 Tiger Blast, DB
19 Rex Slicers, HH 34 Striped Dragonga.
Models (C): 4U's numbers. GS 062, SnS 061, Lance 041, LS 021, SA 033, GL 032 are Brute Tigrex's package's arcs (his
"Grave" weapons, build.py WEAPONS there: two packages may not ship one path, tools/release.py): these weapons need
that package's arcs. HBG 025, LBG 057, DB 053, HH 042 are converted here (build.py WEAPONS, allocations.toml
weapon_models). Sounds (C): each 4U arc's own set (sound_set_4u, checked), converted; but the LBG's, whose 4U arc
names GU Tigrex Tank's set 065: GU's snd arc 065 (SRQR_MODEL).
"""
import os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/molten_tigrex
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
sys.path.insert(0, HERE)
import paths
sys.path.insert(0, paths.GU_PY)
import arcpack, gear4u, items_em032_02, portdata, weapons4u   # noqa: E402
from gear4u import EXE, EXE_BASE, RomFS, gu_arc, gmd   # noqa: E402
sys.path.insert(0, os.path.join(ROOT, 'monsters', '4u', 'brute_tigrex', 'tools'))
import items_em032_01, gear_weapons_em032_01 as brute   # noqa: E402  (Brute Tigrex's materials and LINES)
sys.path.insert(0, os.path.join(ROOT, 'monsters', '4u', 'black_gravios', 'tools'))
import items_em005_01                               # noqa: E402  (B.Gravios Pallium)

NAME = 'molten_tigrex'
STATUS = {4: 9}                          # 4U Blast -> GU mElement 9 (Dalamadur's spec, C; Brute's)
SUBSTITUTES = {}                         # none needed (docstring)
# GU NN, GU stand-in ID, 4U parent (checked: its children include the line's first weapon), 4U IDs, first_upgrade
LINES = [(0, 38, 160, (161,), True),
         (1, 40, 61, (177, 178), True),
         (3, 16, 138, (139,), True),
         (4, 16, 31, (33, 34, 100, 101), False),
         (6, 35, 143, (144,), True),
         (7, 29, 148, (149,), True),
         (8, 36, 139, (140,), True),
         (9, 33, 154, (155,), True),
         (11, 19, 11, (12, 138, 139), True),
         (12, 34, 37, (38, 117, 118), True)]
# OPEN: lines whose 4U model does not convert yet (docstring): (class, 4U parent, 4U IDs, model)
LEFT_OUT = [(2, 45, (46, 171, 172), 26),
            (10, 32, (33, 126, 127), 33)]
# other monsters' 4U weapons with one of his parts (S, docstring)
OTHERS = {(0, 219), (1, 151), (1, 224), (2, 218), (3, 195), (4, 138), (6, 162), (7, 196), (8, 177), (8, 194),
          (9, 198), (10, 180), (11, 205), (12, 161), (13, 15), (13, 74), (13, 127), (14, 95)}
# a GU level name the stand-in carries (checked)
STANDIN_OF = {0: 'Tiger Jawblade', 1: 'Rex Talon', 3: 'Tiger Stinger', 4: 'Tigrex Howl', 6: 'Tigrex Wargun',
              7: 'Tigrine Edge', 8: 'Rex Slasher', 9: 'Tiger Blast', 11: 'Rex Slicers', 12: 'Striped Dragonga'}
# models Brute Tigrex's package ships (its build.py WEAPONS; asserted against it): not converted here
BRUTE_MODELS = {(0, 62), (1, 61), (3, 41), (7, 21), (8, 33), (9, 32)}
# Heavy Grisfire's 4U arc (LBG 057) holds the waves of set 065 (C: sound_set_4u), GU Tigrex Tank's set (GU LBG 35
# mSrqrNo 65, C): GU's snd arc 065 as it is (Rusted Kushala Daora's SRQR_MODEL rule), nothing converted
SRQR_MODEL = {(6, 57): 65}
# SA phial: 4U type 4 (Exhaust); its strength is 4U's own hidden value (tools/weapons4u.py PHIAL_4U, upstream
# 2026-12-14; until then a chosen value: 45)
BOW = dict(kyoku=None)
PWL_FIX = []
GEAR_SRC = os.path.join(ROOT, 'dump/gear_src/weapons/4u/data')
PFX = {0: 'two', 1: 'one', 2: 'ham', 3: 'lan', 4: 'hbg', 6: 'lbg', 7: 'swo', 8: 'axe', 9: 'gun', 10: 'bow',
       11: 'sou', 12: 'hue', 13: 'rod', 14: 'gaxe'}
LANGS_GU = ('eng', 'fre', 'ger', 'ita', 'spa')
OUR_4U = set(range(582, 588)) | set(range(1311, 1317))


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


def upgrade_row(exe, nn, i):
    """(4 x {item, count}, child IDs) of a 4U weapon's upgrade row (24 B: +0 items, +16 4 x u16 children)"""
    ctype = weapons4u.CLASS_INFO[nn][3]
    a = weapons4u.u32(exe, weapons4u.UPGRADE_4U + 4 * (ctype - 7)) + 24 * i - EXE_BASE
    return struct.unpack_from('<8H', exe, a), [c for c in struct.unpack_from('<4H', exe, a + 16) if c]


def model(exe, nn, i):
    return weapons4u.weapon_4u(exe, nn, weapons4u.CLASS_INFO[nn][2], i)['model']


def check_lines(exe):
    """every 4U weapon whose recipe holds his materials is ours, LEFT_OUT, Brute Tigrex's or OTHERS; the lines follow
    the upgrade table (parent -> first, each next one the only child, the last without a child); only the HBG line has
    a create row"""
    t4 = gear4u.text4u('eng')
    create = {}
    for a in range(weapons4u.CREATE_4U[0], weapons4u.CREATE_4U[1], 24):
        ty, k = struct.unpack_from('<HH', exe, a + 4 - EXE_BASE)
        create[(ty, k)] = struct.unpack_from('<8H', exe, a + 8 - EXE_BASE)[0::2]
    found = set()
    for nn, (short, key, ptab, ctype) in sorted(weapons4u.CLASS_INFO.items()):
        names = t4.get(key + 'Name') or t4.get(key + 'name')
        for i in range(1, len(names)):
            if nn == 13:      # the IG's own upgrade table (weapons4u.IG_UPGRADE_4U)
                items = struct.unpack_from('<6H', exe, weapons4u.IG_UPGRADE_4U + 12 * i - EXE_BASE)[2::2]
            else:
                items = upgrade_row(exe, nn, i)[0][0::2]
            if (set(items) | set(create.get((ctype, i), ()))) & OUR_4U: found.add((nn, i))
    ours = {(nn, i) for nn, sid, parent, ids4u, _ in LINES for i in ids4u}
    left = {(nn, i) for nn, parent, ids4u, m in LEFT_OUT for i in ids4u}
    bru = {(nn, i) for nn, sid, parent, ids4u, _ in brute.LINES for i in ids4u}
    assert not (ours | left) & bru, 'a weapon Brute Tigrex ships'
    assert not found - ours - left - bru - OTHERS and OTHERS <= found, \
        ('4U weapons with his materials changed', sorted(found - ours - left - bru - OTHERS), sorted(OTHERS - found))
    for nn, parent, ids4u in [(c[0], c[2], c[3]) for c in LINES] + [(c[0], c[1], c[2]) for c in LEFT_OUT]:
        assert ids4u[0] in upgrade_row(exe, nn, parent)[1], (nn, parent, ids4u[0])
        for a, b in zip(ids4u, ids4u[1:] + (None,)):
            assert upgrade_row(exe, nn, a)[1] == ([b] if b else []), (nn, a, upgrade_row(exe, nn, a)[1])
    for nn, sid, parent, ids4u, first_upgrade in LINES:
        assert first_upgrade != ((weapons4u.CLASS_INFO[nn][3], ids4u[0]) in create), (nn, ids4u[0], 'create row')
    for nn, parent, ids4u, m in LEFT_OUT:
        assert {model(exe, nn, i) for i in ids4u} == {m}, (nn, m)


def check_pwl(R, exe):
    """every model's GU motion set (pl_wNN record at the model number) has its gNN arc, no GU model arc / snd arc and
    no GU weapon uses our numbers; the models Brute ships are his build.py's"""
    sys.path.insert(0, os.path.join(ROOT, 'monsters', '4u', 'brute_tigrex'))
    import build as brute_build
    sys.path.pop(0)
    shipped = {(int(c), int(m)) for c, pf, ms, ss in brute_build.WEAPONS for m in ms}
    assert BRUTE_MODELS <= shipped, BRUTE_MODELS - shipped
    del sys.modules['build']                             # our own build.py may be imported later (same module name)
    res = gu_arc(R.read('/nativeNX/loc/arc/resident.arc'))
    ours = {(nn, model(exe, nn, i)) for nn, sid, parent, ids4u, _ in LINES for i in ids4u}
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
    return sorted(ours)


def sound_arcs(exe):
    """[(class, model)] whose 4U sound set this package converts (build.py WEAPONS): ours but Brute's arcs and
    SRQR_MODEL's"""
    return sorted({(nn, model(exe, nn, i)) for nn, sid, parent, ids4u, _ in LINES for i in ids4u} - BRUTE_MODELS
                  - set(SRQR_MODEL))


def check_names(R, exe):
    """no 4U name of his weapons and no 4U parent but the LBG's is a GU weapon name of the same class (any of its
    three level names), in any language; the stand-in carries STANDIN_OF, the LBG's English parent name"""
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
            assert nn == 6 or names[parent] not in gu_names, ('the 4U parent is a GU weapon', lang, nn)
            if lang == 'eng':
                assert STANDIN_OF[nn] in (g[6 * sid], g[6 * sid + 2], g[6 * sid + 4]), (nn, sid, g[6 * sid])
                if nn == 6: assert names[parent] == STANDIN_OF[nn], (nn, names[parent])   # English (Italian
                # 4U / GU names of it differ, C)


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
        ws = [weapons4u.weapon_4u(exe, nn, weapons4u.CLASS_INFO[nn][2], i) for i in ids4u]
        srqr = {SRQR_MODEL.get((nn, w['model']), w['model']) for w in ws}
        for w in ws:                                     # each 4U arc's sound set: its own model's, or SRQR_MODEL's
            assert sound_set_4u(nn, w['model']) == SRQR_MODEL.get((nn, w['model']), w['model']), (nn, w['model'])
        c = dict(nn=nn, standin=sid, ids4u=ids4u, first_upgrade=first_upgrade)
        if len(srqr) == 1 and srqr != {ws[0]['model']}: c['srqr'] = srqr.pop()   # one set for the whole line
        c['raw_scale'], c['elem_scale'] = weapons4u.gu_scale(nn, res, lres, t4, exe)
        if nn == 10: c['bow'] = BOW
        print('scale %-6s raw x %.3f, element x %.3f' % (weapons4u.CLASS_INFO[nn][0], c['raw_scale'], c['elem_scale']))
        classes.append(c)
        for w in ws:
            if 'sharp' in w and w['sharp'] not in kire: kire.append(w['sharp'])
    mats = [items_em032_02.materials(R, exe), items_em032_01.materials(R, exe), items_em005_01.materials(R, exe)]
    return dict(name=NAME, materials=mats, classes=classes, status=STATUS, kire_4u=kire, kire_reuse=True,
                kire_near=kire_near(exe, res, kire), pwl_fix=PWL_FIX, substitutes=SUBSTITUTES)


def main():
    R = RomFS(gear4u.GU_ROMFS)
    exe = open(EXE, 'rb').read()
    print('models', check_pwl(R, exe))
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
    print('sound arcs to convert:', sound_arcs(exe))
    if sys.argv[1:] == ['show']:
        return
    assert not missing, 'module/gear_hooks.txt lacks %s: run tools/weapons4u.write_hooks' % missing
    for sec in secs: print('wrote', portdata.write_section(NAME, sec, 'weapons'))


if __name__ == '__main__':
    main()
