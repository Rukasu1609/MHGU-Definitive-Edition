"""gear_weapons_em024_01.py : the 16 Rusted Kushala Daora weapons (4U's 14 lines of its materials, one per class) as
records appended to GU's loaded weapon tables -> data file sections TBLA / TXTA / KIRX of the rusted_kushala_daora entry
(gen/*-weapons.sec, tools/portdata.py; read by module/gear.c). Tables, 4U records and the rules every monster shares:
tools/weapons4u.py; this file: Rusted Kushala Daora's inputs (as Plum Daimyo Hermitaur's gear_weapons_em019_01.py and
Black Diablos' gear_weapons_em007_02.py). Facts: C = read in code / data, S = strong, G = guess.

  gear_weapons_em024_01.py          write the sections (and check module/gear_hooks.txt holds the weapon class hooks)
  gear_weapons_em024_01.py show     print the per-weapon summary, the tables and the hooks; write nothing

Lines (C, 4U v1.1 exe, 2026-12-10: every 4U weapon whose create or upgrade recipe holds its materials 1434..1438, along
the upgrade table's child IDs). Every one has its own 4U create recipe and no child (no parent: standalone lines, no
GU weapon record touched); the IG's first weapon is created, its next two are its 4U IG upgrade rows:
  GS     Eldaora's Death        (200, model 64)      SnS    Eldaora's Sturm         (206, model 62)
  Hammer Eldaora's Colossus     (204, model 62)      Lance  Eldaora's Fang          (180, model 50)
  HBG    Eldaora's Delphinidae  (123, model 26)      LBG    Eldaora's Hornet        (149, model 54)
  LS     Eldaora's Raid         (176, model 47)      SA     Eldaora's Farasa        (162, model 82)
  GL     Eldaora's Brigia       (183, model 50)      Bow    Eldaora's Sagittarii    (167, model 45)
  DB     Twin Elders            (189, model 54)      HH     Eldaora's Taus          (149, model 77)
  IG     Eldaora's Entom -> Tethidine -> Samudra (113 114 115, model 36; kinsect: 4U Cutting -> GU 1 Culldrone)
  CB     Eldaora Casca          (75, model 33)
No name clash with a GU weapon in the five languages (check_names; GU's Kushala Daora weapons are "Daora's ...").
Data: affinity, defense, slots, rarity, price, bowgun ammo = the 4U records'. Raw and element = the 4U records' on GU's
balance (each class's median of GU's final level / 4U at 4U G rarity, weapons4u.gu_scale), Plum's / Ash Kecha Wacha's
rule, a DEVIATION from 4U, wanted (prompt point 37). Sharpness: entries GU holds take its row; the others keep their 4U
row in KIRX, mKireType the nearest GU row (kire_near) as the fallback (the Desert Seltas' rule).
Stand-ins (records copied, then every 4U field set): GU Kushala Daora's weapon of each class (C: GU names, the line
whose level names are "Daora's ..." / Daora Blades): GS 77, SnS 69, Hammer 75, Lance 71, HBG 48, LBG 51, LS 74, SA 48,
GL 65, Bow 40, DB 86, HH 65, IG 39, CB 37 (STANDIN_OF).
Recipe items: every one a GU item by English name or one of its own (SUBSTITUTES empty, C).
Models (C): 4U's numbers (allocations.toml weapon_models, free in GU: check_pwl), arcs tools/weapon4u2gu.py (build.py
weapons). Sounds (C): each 4U arc's own set (sound_set_4u, checked) unless SRQR_MODEL says otherwise; the own sets GU
lacks are converted (build.py weapons, tools/wsnd4u2gu.py).
"""
import os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/rusted_kushala_daora
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
sys.path.insert(0, HERE)
import paths
sys.path.insert(0, paths.GU_PY)
import arcpack, gear4u, items_em024_01, portdata, weapons4u   # noqa: E402
from gear4u import EXE, EXE_BASE, RomFS, gu_arc, gmd   # noqa: E402

NAME = 'rusted_kushala_daora'
STATUS = {4: 9}                          # 4U Blast -> GU mElement 9 (Dalamadur's spec, C): Twin Elders' second element
SUBSTITUTES = {}
# GU NN, GU stand-in ID, 4U parent (None: created), 4U IDs (first weapon, then each upgrade of the previous one),
# first weapon forged from its 4U upgrade recipe
LINES = [(0, 77, None, (200,), False),             # Eldaora's Death
         (1, 69, None, (206,), False),             # Eldaora's Sturm
         (2, 75, None, (204,), False),             # Eldaora's Colossus
         (3, 71, None, (180,), False),             # Eldaora's Fang
         (4, 48, None, (123,), False),             # Eldaora's Delphinidae
         (6, 51, None, (149,), False),             # Eldaora's Hornet
         (7, 74, None, (176,), False),             # Eldaora's Raid
         (8, 48, None, (162,), False),             # Eldaora's Farasa
         (9, 65, None, (183,), False),             # Eldaora's Brigia
         (10, 40, None, (167,), False),            # Eldaora's Sagittarii
         (11, 86, None, (189,), False),            # Twin Elders
         (12, 65, None, (149,), False),            # Eldaora's Taus
         (13, 39, None, (113, 114, 115), False),   # Eldaora's Entom .. Samudra
         (14, 37, None, (75,), False)]             # Eldaora Casca
# the GU level name the stand-in carries (checked): GU Kushala Daora's weapon of the class
STANDIN_OF = {0: "Daora's Decimator", 1: "Daora's Razor", 2: "Daora's Colossus", 3: "Daora's Fang",
              4: "Daora's Delphinidae", 6: "Daora's Hornet", 7: "Daora's Raid", 8: "Daora's Farasa",
              9: "Daora's Brigia", 10: "Daora's Sagittarii", 11: 'Daora Blades', 12: "Daora's Taus",
              13: "Daora's Entom", 14: "Daora's Casca"}
IG_INSECT, IG_INSECT_4U = 1, 0           # 4U extra 0 = Cutting -> GU mInsectType 1 Culldrone (Gogmazios' / Dalamadur's)
OTHER_CHILDREN = {}                      # its weapons have no 4U children (checked in spec())
BOW = dict(kyoku=None)                   # the bow's arc shot: the stand-in's (not in the 4U record)
# sound set per model where the 4U arc holds another model's set (C, sound_set_4u): GU's own snd/NNN of that set
# (checked in check_pwl): Hammer 062 -> 061, LBG 054 -> 044, SA 082 -> 073, HH 077 -> 069, IG 036 -> 018, CB 033 -> 020
SRQR_MODEL = {(2, 62): 61, (6, 54): 44, (8, 82): 73, (12, 77): 69, (13, 36): 18, (14, 33): 20}
PWL_FIX = []                             # every model's GU motion set has its gNN arc (check_pwl)
GEAR_SRC = os.path.join(ROOT, 'dump/gear_src/weapons/4u/data')
PFX = {0: 'two', 1: 'one', 2: 'ham', 3: 'lan', 4: 'hbg', 6: 'lbg', 7: 'swo', 8: 'axe', 9: 'gun', 10: 'bow',
       11: 'sou', 12: 'hue', 13: 'rod', 14: 'gaxe'}
LANGS_GU = ('eng', 'fre', 'ger', 'ita', 'spa')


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


def children_4u(exe, nn, i):
    """child weapon IDs of a 4U weapon (upgrade table record +16, 4 x u16)"""
    ctype = weapons4u.CLASS_INFO[nn][3]
    a = weapons4u.u32(exe, weapons4u.UPGRADE_4U + 4 * (ctype - 7)) + 24 * i - EXE_BASE
    return [c for c in struct.unpack_from('<4H', exe, a + 16) if c]


def check_pwl(R, exe):
    """every model's GU motion set (pl_wNN record at the model number) has its gNN arc, no GU model arc / snd arc exists
    at our numbers, no GU weapon uses the model, and every SRQR_MODEL set is a GU snd arc"""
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


def weapon_arcs():
    """build.py's WEAPONS: (class 'NN', 4U arc prefix, models, own sound sets), read from the 4U records"""
    exe = open(EXE, 'rb').read()
    snd = set(sound_arcs(exe))
    out = []
    for nn, sid, parent, ids4u, _ in LINES:
        ms = sorted({weapons4u.weapon_4u(exe, nn, weapons4u.CLASS_INFO[nn][2], i)['model'] for i in ids4u})
        out.append(('%02d' % nn, os.path.basename(arc_4u(nn, ms[0]))[3:-7], tuple('%03d' % m for m in ms),
                    tuple('%03d' % m for m in ms if (nn, m) in snd)))
    return tuple(out)


def check_names(R, exe):
    """no 4U name of its weapons is a GU weapon name of the same class (any of its three level names, MsgData 6 i + 0 /
    2 / 4), in any language; the stand-in carries STANDIN_OF"""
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
    check_names(R, exe)
    res = gu_arc(R.read('/nativeNX/loc/arc/resident.arc'))
    lres = gu_arc(R.read('/nativeNX/eng/arc/resident_eng.arc'))
    t4 = gear4u.text4u('eng')
    classes, kire = [], []
    for nn, sid, parent, ids4u, first_upgrade in LINES:
        ptab = weapons4u.CLASS_INFO[nn][2]
        if nn == 13:                                     # 12-B IG upgrade rows: {ID, kinsect level, 2 x {item, count}}
            ig = [struct.unpack_from('<2H', exe, weapons4u.IG_UPGRADE_4U + 12 * i - EXE_BASE) for i in ids4u]
            assert all(r[0] == i and r[1] for r, i in zip(ig[1:], ids4u[1:])), (nn, ig)
        else:
            assert parent is None
            for a, b in zip(ids4u, ids4u[1:] + (None,)):     # the line follows the upgrade table
                want = ([b] if b else []) + list(OTHER_CHILDREN.get((nn, a), ()))
                assert sorted(children_4u(exe, nn, a)) == sorted(want), (nn, a, children_4u(exe, nn, a), want)
        ws = [weapons4u.weapon_4u(exe, nn, ptab, i) for i in ids4u]
        srqr = {SRQR_MODEL.get((nn, w['model']), w['model']) for w in ws}
        for w in ws:                                     # each 4U arc's sound set: its own model's, or SRQR_MODEL's
            assert sound_set_4u(nn, w['model']) == SRQR_MODEL.get((nn, w['model']), w['model']), (nn, w['model'])
        c = dict(nn=nn, standin=sid, ids4u=ids4u, first_upgrade=first_upgrade)
        if len(srqr) == 1 and srqr != {ws[0]['model']}: c['srqr'] = srqr.pop()   # one set for the whole line
        c['raw_scale'], c['elem_scale'] = weapons4u.gu_scale(nn, res, lres, t4, exe)
        if nn == 13: c.update(insect=IG_INSECT, insect_4u=IG_INSECT_4U)
        if nn == 10: c['bow'] = BOW
        print('scale %-6s raw x %.3f, element x %.3f' % (weapons4u.CLASS_INFO[nn][0], c['raw_scale'], c['elem_scale']))
        classes.append(c)
        for w in ws:
            if 'sharp' in w and w['sharp'] not in kire: kire.append(w['sharp'])
    return dict(name=NAME, materials=items_em024_01.materials(R, exe), classes=classes, status=STATUS, kire_4u=kire,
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
        if 'mElement1' in b:
            print('element %-6s %3d %-24s %d:%d + %d:%d' % (short, i, name, b['mElement1'], r['mElementValue1'] * 10,
                                                           b['mElement2'], r['mElementValue2'] * 10))
        elif 'mElement' in b:
            print('element %-6s %3d %-24s %d:%d' % (short, i, name, b['mElement'], r['mElementValue'] * 10))
    print('hooks missing from module/gear_hooks.txt:', missing or 'none')
    print('sound arcs to convert:', sound_arcs(exe))
    sys.path.insert(0, MON)
    import build as build_py
    assert tuple(build_py.WEAPONS) == weapon_arcs(), ('build.py WEAPONS', weapon_arcs())
    if sys.argv[1:] == ['show']:
        return
    assert not missing, 'module/gear_hooks.txt lacks %s: run tools/weapons4u.write_hooks' % missing
    for sec in secs: print('wrote', portdata.write_section(NAME, sec, 'weapons'))


if __name__ == '__main__':
    main()
