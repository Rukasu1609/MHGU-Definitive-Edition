"""gear_weapons_em003_01.py : Red Khezu's weapons (4U's 7 lines of his materials, 20 weapons) as records appended to GU's
loaded weapon tables -> data file sections TBLA / TXTA of the red_khezu entry (gen/*-weapons.sec, tools/portdata.py; read
by module/gear.c). Tables, 4U records and the rules every monster shares: tools/weapons4u.py; this file: Red Khezu's inputs
(as Blue Yian Kut-Ku's gear_weapons_em008_01.py). Facts: C = read in code / data, S = strong, G = guess.

  gear_weapons_em003_01.py          write the sections (and check module/gear_hooks.txt holds the weapon class hooks)
  gear_weapons_em003_01.py show     print the per-weapon summary, the tables and the hooks; write nothing

Lines (C, 4U v1.1 exe, 2026-11-29: the 4U weapons whose create or upgrade recipes use Alluring Hide / Webbing /
Glosshide / Fellwing, along the upgrade table's child IDs; scratch rk/lines.py). Each branches off a Khezu weapon in 4U
(the parent below); standalone lines, no GU weapon record touched, the first weapon forged from the materials of its 4U
upgrade recipe (the parent left out) unless it has a create recipe, every later one an upgrade:
  GS     Blood Sword -> Blood Shock                              (144 145; parent 13 Khezu Shock Full; its create recipe)
  SnS    Thor Indora -> Thor Rigindora                           (43 167; parent 42 Frightbane)
  Hammer Bleeding Bopper -> Bleeding Basher -> Bleeding Basher+ -> Bleeding Bludgeon   (18 19 152 153; parent 17 Purse Bop+)
  LBG    Blood Injection                                         (121, no child; parent 120 Blood Syringe)
  GL     Red Generator -> Bloodied Dynamo -> Blood Bolt -> Blood Thunder   (21 22 136 137; parent 20 Full Generator)
  Bow    Bloodcurdler -> Bloodcurdler+ -> Splattika              (37 128 129; parent 36 Khezu Bow III)
  HH     Blood Horn -> Blood Flute -> Blood Flute+ -> Brute Flute (44 45 126 127; parent 43 Khezu Flute)
Other ports' materials (OTHER_PORTS): 4U's recipes name Purple Gypceros' (Thor Indora: P.Gypceros Wing; Thor
Rigindora: Rubbery Purple Hide+), Black Diablos' (Blood Thunder: B.Diablos Chine), Black Gravios' (Bloodied Dynamo, Blood
Flute, Brute Flute: B.Gravios Carapace / Crown) and Stygian Zinogre's (Bleeding Basher: S.Zinogre Carapace). The items
exist with the core whether those packages are installed or not (every registered data file ships with it), so the
recipes stand as in 4U (the user, 2026-11-29: the ported monsters count). GU lacks three (SUBSTITUTES, G).
Left out (C): the CB lines Sentinel Blade / K. Captain's Blade, which GU has itself (GU CB 12 / 13; one Red Khezu part in
a 4U upgrade each), Sonic Glass (an HH record past the class's upgrade table).
Data: affinity, defense, slots, rarity, price, bowgun ammo = the 4U records'. Raw and element = the 4U records' on GU's
balance (weapons4u.gu_scale, prompt point 37). Sharpness: entries GU holds take its row, the others keep their 4U row in
KIRX with the nearest GU row as the fallback (the Desert Seltas' rule).
Stand-ins (records copied, then every 4U field set): GU Khezu's weapon of each class (C: the GU record of the 4U parent's
model): GS 7 Khezu Shock Sword, SnS 22 Khezu Razor, Hammer 37 Bag o' Horrors (model 10 = 4U Purse Bop), LBG 22 Khezu
Syringe, GL 5 Full Voltage (model 13 = 4U Full Generator), Bow 28 Khezu Bow, HH 29 Khezu Horn.
Models (C): 4U's numbers (allocations.toml weapon_models, free in GU: check_pwl), arcs tools/weapon4u2gu.py (build.py
weapons). Sounds (C): each 4U arc's own set (sound_set_4u, checked).
"""
import os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/red_khezu
ROOT = os.path.dirname(os.path.dirname(MON))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
sys.path.insert(0, HERE)
import paths
sys.path.insert(0, paths.GU_PY)
import arcpack, gear4u, importlib, items_em003_01, portdata, weapons4u   # noqa: E402
from gear4u import EXE, EXE_BASE, RomFS, gu_arc, gmd   # noqa: E402

NAME = 'red_khezu'
STATUS = {}
# recipe items GU lacks (listed for review; Dalamadur's / Stygian Zinogre's / Stygian's quest rules): Cosmicite Ore (4U
# top regular G ore) -> Meldspar Ore (GU's, G), A.Rathalos Wing (Azure Rathalos: no GU monster) -> Rath Wingtalon+
# (GU Rathalos' HR wing, G), Ioprey Piel (4U G Ioprey hide) -> Ioprey Shard (GU's G Ioprey material, G)
SUBSTITUTES = {'Cosmicite Ore': 'Meldspar Ore', 'A.Rathalos Wing': 'Rath Wingtalon+', 'Ioprey Piel': 'Ioprey Shard'}
# the other ports whose appended materials 4U's recipes name (their data files ship with the core, installed or not;
# the user, 2026-11-29: the ported monsters count): Purple Gypceros (Thor Indora / Rigindora), Black Diablos (Blood
# Thunder: B.Diablos Chine), Black Gravios (Blood Flute, Brute Flute, Bloodied Dynamo: B.Gravios Carapace / Crown),
# Stygian Zinogre (Bleeding Basher: S.Zinogre Carapace)
OTHER_PORTS = (('purple_gypceros', 'items_em009_01'), ('black_diablos', 'items_em007_02'),
               ('black_gravios', 'items_em005_01'), ('stygian_zinogre', 'items_em057_01'))
# GU NN, GU stand-in ID, 4U parent (checked: its children include the line's first weapon), 4U IDs (first weapon, then
# each upgrade of the previous one), first weapon forged from its 4U upgrade recipe
LINES = [(0, 7, 13, (144, 145), False),             # Blood Sword (its create recipe) .. Blood Shock
         (1, 22, 42, (43, 167), True),              # Thor Indora .. Thor Rigindora (G)
         (2, 37, 17, (18, 19, 152, 153), True),     # Bleeding Bopper .. Bleeding Bludgeon (152 / 153: G)
         (6, 22, 120, (121,), True),                # Blood Injection (G)
         (9, 5, 20, (21, 22, 136, 137), True),      # Red Generator .. Blood Thunder (136 / 137: G)
         (10, 28, 36, (37, 128, 129), True),        # Bloodcurdler .. Splattika (128 / 129: G)
         (12, 29, 43, (44, 45, 126, 127), True)]    # Blood Horn .. Brute Flute (126 / 127: G)
# 4U children of his weapons that are not ported (checked in spec(): every other child is the line's next weapon)
OTHER_CHILDREN = {}
SRQR_MODEL = {(0, 107): 44, (6, 58): 2}  # 4U arcs whose sound set is another model's (C, sound_set_4u): Blood
                                         # Sword / Shock's = Khezu Shock's 44, Blood Injection's = Khezu
                                         # Syringe's 2: GU's own sound arcs (check_pwl), none converted
LABEL_4U = {}                            # (GU class, 4U ID) -> label after its names (check_names: no clash)
GU_MODELS = {}                           # every model is free in GU (check_pwl)
BOW = dict(kyoku=None)                   # arc shot: the stand-in's; tame, charges, coatings: the 4U record's
PWL_FIX = []                             # every model's GU motion set has its gNN arc (check_pwl)
GEAR_SRC = os.path.join(ROOT, 'dump/gear_src/weapons/4u/data')
PFX = {0: 'two', 1: 'one', 2: 'ham', 3: 'lan', 4: 'hbg', 6: 'lbg', 7: 'swo', 8: 'axe', 9: 'gun', 10: 'bow',
       11: 'sou', 12: 'hue', 13: 'rod', 14: 'gaxe'}
LANGS_GU = ('eng', 'fre', 'ger', 'ita', 'spa')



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


def check_pwl(R, exe):
    """every model's GU motion set (pl_wNN record at the model number) has its gNN arc, and no GU model arc / snd arc
    exists at our numbers (GU_MODELS: GU's model of the same number is the 4U model, its arcs exist)"""
    res = gu_arc(R.read('/nativeNX/loc/arc/resident.arc'))
    ours = {(nn, weapons4u.weapon_4u(exe, nn, weapons4u.CLASS_INFO[nn][2], i)['model'])
            for nn, sid, parent, ids4u, _ in LINES for i in ids4u}
    assert set(GU_MODELS) <= ours, GU_MODELS
    for nn, m in sorted(ours):
        pwl = res['weapon\\w%02d\\pwl\\pl_w%02d' % (nn, nn)]
        assert m < struct.unpack_from('<I', pwl, 4)[0], (nn, m)
        g = struct.unpack_from('<I', pwl, 8 + 16 * m)[0]
        assert '/nativeNX/arc/weapon/w%02d/g%02d.arc' % (nn, g) in R.files, (nn, m, g)
        gu = (nn, m) in GU_MODELS
        assert ('/nativeNX/arc/weapon/w%02d/%03d.arc' % (nn, m) in R.files) == gu, (nn, m)
        assert ('/nativeNX/arc/weapon/w%02d/snd/%03d.arc' % (nn, m) in R.files) == gu, (nn, m)
    for (nn, m), st in SRQR_MODEL.items():           # a borrowed set: GU's own sound arc
        assert '/nativeNX/arc/weapon/w%02d/snd/%03d.arc' % (nn, st) in R.files, (nn, m, st)
    for (nn, m), gid in GU_MODELS.items():           # the GU weapon of that model, and the 4U one of the same name
        n, rows = weapons4u.table(res[[k for k in res if k.endswith('weapon%02dBaseData' % nn)][0]],
                                  weapons4u.base_layout(nn))
        assert [r['mIndex'] for r in rows if r['mModelID'] == m] == [gid], (nn, m)


def check_names(R, exe):
    """no 4U name of his weapons is a GU weapon name of the same class (any of its three level names, MsgData 6 i + 0 /
    2 / 4), in any language, unless LABEL_4U labels it; no labelled name is one either (prompt point 38)"""
    for lang in LANGS_GU:
        lres = gu_arc(R.read('/nativeNX/%s/arc/resident_%s.arc' % (lang, lang)))
        t4 = gear4u.text4u(lang)
        for nn, sid, parent, ids4u, _ in LINES:
            g = gmd(lres['%s\\table\\weapon%02dMsgData_%s' % (lang, nn, lang)])
            gu_names = {g[6 * i + j] for i in range(len(g) // 6) for j in (0, 2, 4)}
            key = weapons4u.CLASS_INFO[nn][1]
            names = t4.get(key + 'Name') or t4.get(key + 'name')
            clash = sorted(i for i in ids4u if names[i] in gu_names)
            assert clash == sorted(i for i in ids4u if (nn, i) in LABEL_4U), (
                'a weapon name GU has too: label it (4U) as Monoblos\' GS', lang, nn, [names[i] for i in clash])
            assert not [i for i in ids4u if (nn, i) in LABEL_4U and names[i] + LABEL_4U[nn, i] in gu_names], (lang, nn)


def label_4u(text):
    """weapons4u's MsgData strings of a class (per language: name, description, three times per weapon, in the line's
    order) with LABEL_4U after the names of the weapons it names"""
    table, entry, strs = text
    m = re.fullmatch(r'weapon(\d\d)MsgData', table)
    if not m: return text
    nn = int(m.group(1))
    ids = next(ids for c, sid, parent, ids, _ in LINES if c == nn)
    if not any((nn, i) in LABEL_4U for i in ids): return text
    assert all(len(ss) == 6 * len(ids) for ss in strs), (table, [len(ss) for ss in strs])
    return table, entry, [[s + LABEL_4U.get((nn, ids[k // 6]), '') if k % 2 == 0 else s for k, s in enumerate(ss)]
                          for ss in strs]


def other_materials(R, exe):
    """the OTHER_PORTS' Materials (their items tools, by path)"""
    out = []
    for pkg, mod in OTHER_PORTS:
        sys.path.insert(0, os.path.join(ROOT, 'monsters', pkg, 'tools'))
        out.append(importlib.import_module(mod).materials(R, exe))
    return out


def kire_near(exe, res, kire4):
    """{4U sharpness entry: GU row} for the entries GU has no equal row of (the Desert Seltas' kire_near): an HR entry
    that ends below 450 takes GU's row of the same index where that row equals it up to its end (weapons4u: GU's rows
    0..47 are 4U's HR entries carried to 450; every bar 4U shows is then GU's, no KIRX row), else the least sum of
    absolute differences (the lower row on a tie)"""
    kn, rows = weapons4u.table(res['table\\kireajiData'], weapons4u.KIRE)
    out = {}
    for i in kire4:
        v = weapons4u.KIRE.dec(exe[weapons4u.KIRE_4U + 14 * i - EXE_BASE:][:14])
        if v in rows: continue
        vals = tuple(v.values())
        if vals[-1] < 450 and i < kn and tuple(min(x, vals[-1]) for x in rows[i].values()) == vals:
            out[i] = i
            continue
        out[i] = min(range(kn), key=lambda r: (sum(abs(rows[r][k] - v[k]) for k in v), r))
    return out


def spec(R):
    exe = open(EXE, 'rb').read()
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
    return dict(name=NAME, materials=[items_em003_01.materials(R, exe)] + other_materials(R, exe), classes=classes, status=STATUS, kire_4u=kire,
                kire_reuse=True, kire_near=kire_near(exe, res, kire), pwl_fix=PWL_FIX, substitutes=SUBSTITUTES)


def main():
    R = RomFS(gear4u.GU_ROMFS)
    check_pwl(R, open(EXE, 'rb').read())
    s = spec(R)
    exact = []                                           # the kire_near weapons' own 4U rows (KIRX)
    tables, texts, hooks, summary, log, kire = weapons4u.build(s, exact)
    texts = [label_4u(t) for t in texts]
    secs, hk = weapons4u.sections(tables, texts, hooks, s['pwl_fix'], exact)
    have = set(open(weapons4u.OUT_HOOKS, encoding='utf-8').read().split())
    missing = [l for l in hk.splitlines() if not set(l.split()) <= have]
    weapons4u.show(summary, log, kire, tables, hooks, s['status'])
    print('sharpness rows nearest the 4U entries %s' % s['kire_near'])
    for nn, wid, level, row, slash in exact:
        print('own sharpness w%02d %3d Lv%d: 4U %s, GU row %d the fallback' % (nn, wid, level, slash, row))
    for short, i, name, b, r, mats, k in summary:        # elements (weapons4u.show prints statuses only)
        if 'mElement1' in b:
            print('element %-6s %3d %-24s %d:%d + %d:%d' % (short, i, name, b['mElement1'], r['mElementValue1'] * 10,
                                                           b['mElement2'], r['mElementValue2'] * 10))
        elif 'mElement' in b:
            print('element %-6s %3d %-24s %d:%d' % (short, i, name, b['mElement'], r['mElementValue'] * 10))
    print('hooks missing from module/gear_hooks.txt:', missing or 'none')
    if sys.argv[1:] == ['show']:
        return
    assert not missing, 'module/gear_hooks.txt lacks %s: run tools/weapons4u.write_hooks' % missing
    for sec in secs: print('wrote', portdata.write_section(NAME, sec, 'weapons'))


if __name__ == '__main__':
    main()
