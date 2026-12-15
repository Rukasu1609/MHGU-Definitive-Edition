"""gear_weapons_em065_01.py : the 13 Ash Kecha Wacha weapons (4U's 6 lines of its materials) as records appended to GU's
loaded weapon tables -> data file sections TBLA / TXTA / KIRX of the ash_kecha_wacha entry (gen/*-weapons.sec,
tools/portdata.py; read by module/gear.c). Tables, 4U records and the rules every monster shares: tools/weapons4u.py;
this file: Ash Kecha Wacha's inputs (as Black Diablos' gear_weapons_em007_02.py). Facts: C = read in code / data, S =
strong, G = guess.

  gear_weapons_em065_01.py          write the sections (and check module/gear_hooks.txt holds the weapon class hooks)
  gear_weapons_em065_01.py show     print the per-weapon summary, the tables and the hooks; write nothing

Lines (C, 4U v1.1 exe, 2026-12-10: every 4U weapon whose create or upgrade recipe holds its materials 1338..1342, along
the upgrade table's child IDs, record +16, weapons4u.UPGRADE_4U). Each line branches off a 4U weapon that GU has as a
level of one of its own weapons (STANDIN_OF: GU's levels go on where 4U made a new weapon); standalone lines all the
same, no GU weapon record touched (the user's rule for Stygian); the first weapon from its own 4U create recipe (the
SA from its 4U upgrade recipe's materials), every later one an upgrade of the previous one:
  GS     Pavaka Blade -> Jvalayati Blade            (183 184, model 103; parent 61 Thrashgash Blade; 183 has its own
                                                     create recipe)
  Lance  Shula Shuraba -> White Shula Shuraba       (155 156, model 89; parent 49 Rexpelgouger)
  LBG    Precision Pusca -> Precision Punisher      (112 113, model 55; parents 39 Buzzawcannon / 180 Durambarrel)
  LS     Tamopaha -> Tamo Saggrama                  (160 161, model 86; parent 52 Vilcurviscera)
  SA     Tanka Talon -> Tatanka Talon               (122 123, model 83; parent 23 Vavoom Vindication; 122 has no
                                                     create recipe: forged from its 4U upgrade recipe's materials,
                                                     weapons4u first_upgrade)
  IG     Mind Stick "Wonder" -> "Demon" -> "Fiend"  (48 49 50, model 19; 48 has its own create recipe; 4U's IG upgrade
                                                     rows hold no child IDs: the line is the ID order, checked by its
                                                     rows; kinsect: 4U Impact -> GU 12 Mauldrone)
Left out (C): the 4U event LS Fan Club Bamboo Rod (206: one Ash part, Fan Club Newsletters and event tickets). No name
clash with a GU weapon in the five languages (check_names; GU's own IG 20 is "Mind Stick", its levels "Rock" ...).
Data: affinity, defense, slots, rarity, price, bowgun ammo = the 4U records'. Raw and element = the 4U records' on GU's
balance (each class's median of GU's final level / 4U at 4U G rarity, weapons4u.gu_scale), as Black Diablos' and
Berserk Tetsucabra's, a DEVIATION from 4U, wanted (prompt point 37). Elements: fire on every melee line (C).
Sharpness: entries GU holds take its row; the others keep their 4U row in KIRX, mKireType the nearest GU row (kire_near)
as the fallback (the Desert Seltas' rule).
Stand-ins (records copied, then every 4U field set): the GU weapon that carries the 4U parent as one of its level names
(C, GU MsgData_eng; Emerald Congalala's / Berserk Tetsucabra's rule: GU's member of the 4U family): GS 34 Thrash Blade
(level "Thrashgash Blade"), Lance 50 Expelgouger ("Rexpelgouger"), LBG 17 Durambarrel (4U's second parent of 112; its
recoil / reload / deviation / rapid fire / special ammo kept, logged by weapons4u), LS 41 Bicurviscera
("Vilcurviscera"), SA 28 Vavoom Vengeance ("Vavoom Vindication"), IG 20 Mind Stick (the 4U family's GU member).
Recipe items another port appends (PACKAGE-SPLIT, porting guide: the package stays standalone, the merge puts the real
item back): P.Rathian Shard (Pink Rathian's) -> Rathian Shard, B.Gravios Crown (Black Gravios') -> Gravios Crown (G:
the base species' item of the same part; asserted to be GU items by weapons4u).
Models (C): 4U's numbers (allocations.toml weapon_models, free in GU: check_pwl), arcs tools/weapon4u2gu.py (build.py
weapons). Sounds (C): the GS 103 / Lance 89 / LBG 55 / LS 86 / SA 83 arcs hold sets 059 / 043 / 015 / 022 / 026, all GU
arcs (SRQR_MODEL: GU's arc of that set); the IG 019 holds its own set 019, which GU lacks: converted (build.py weapons,
tools/wsnd4u2gu.py).
"""
import os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/ash_kecha_wacha
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
sys.path.insert(0, HERE)
import paths
sys.path.insert(0, paths.GU_PY)
import arcpack, gear4u, items_em065_01, portdata, weapons4u   # noqa: E402
from gear4u import EXE, EXE_BASE, RomFS, gu_arc, gmd   # noqa: E402

NAME = 'ash_kecha_wacha'
STATUS = {}                              # no 4U status on its weapons (fire only, C)
# recipe items another port of the project appends: PACKAGE-SPLIT substitutes (the GU item of the base species)
SUBSTITUTES = {'P.Rathian Shard': 'Rathian Shard',      # PACKAGE-SPLIT: Pink Rathian's appended item
               'B.Gravios Crown': 'Gravios Crown'}      # PACKAGE-SPLIT: Black Gravios' appended item
# GU NN, GU stand-in ID, 4U parent (checked: its children include the line's first weapon), 4U IDs (first weapon, then
# each upgrade of the previous one), first weapon forged from its 4U upgrade recipe (False: its own create recipe)
LINES = [(0, 34, 61, (183, 184), False),           # Pavaka Blade .. Jvalayati Blade
         (3, 50, 49, (155, 156), False),           # Shula Shuraba .. White Shula Shuraba
         (6, 17, 39, (112, 113), False),           # Precision Pusca .. Precision Punisher
         (7, 41, 52, (160, 161), False),           # Tamopaha .. Tamo Saggrama
         (8, 28, 23, (122, 123), True),            # Tanka Talon .. Tatanka Talon
         (13, 20, None, (48, 49, 50), False)]      # Mind Stick "Wonder" .. "Fiend"
# the 4U parent's name (eng) that the stand-in carries among its GU level names (checked; LBG: 112's other 4U parent)
STANDIN_OF = {0: 'Thrashgash Blade', 3: 'Rexpelgouger', 6: 'Durambarrel', 7: 'Vilcurviscera', 8: 'Vavoom Vindication',
              13: 'Mind Stick'}
PARENTS_4U = {6: (39, 180)}              # 4U parents other than LINES' one (checked: each lists the line's first weapon)
IG_INSECT, IG_INSECT_4U = 12, 1          # 4U extra 1 = Impact -> GU mInsectType 12 Mauldrone (Tidal Najarala's rule)
OTHER_CHILDREN = {}                      # every child of its weapons is the line's next one (checked in spec())
# sound set per model where the 4U arc holds another model's set (C, sound_set_4u): GU's own snd/NNN of that set
SRQR_MODEL = {(0, 103): 59, (3, 89): 43, (6, 55): 15, (7, 86): 22, (8, 83): 26}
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
    at our numbers, and every SRQR_MODEL set is a GU snd arc"""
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
    """no 4U name of its weapons is a GU weapon name of the same class (any of its three level names, MsgData 6 i + 0 /
    2 / 4), in any language; no 4U parent is a GU weapon (else it would be the stand-in)"""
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
            if lang == 'eng':                           # the stand-in is GU's member of the 4U family
                assert STANDIN_OF[nn] in (g[6 * sid], g[6 * sid + 2], g[6 * sid + 4]), (nn, sid, g[6 * sid])
                assert parent is None or STANDIN_OF[nn] in [names[p] for p in PARENTS_4U.get(nn, (parent,))], nn
                for p in PARENTS_4U.get(nn, ()):
                    assert ids4u[0] in children_4u(exe, nn, p), (nn, p)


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
        if nn == 13:                                     # 12-B IG upgrade rows: {ID, kinsect level, 2 x {item, count}}, no child IDs
            ig = [struct.unpack_from('<2H', exe, weapons4u.IG_UPGRADE_4U + 12 * i - EXE_BASE) for i in ids4u]
            assert all(r[0] == i and r[1] for r, i in zip(ig[1:], ids4u[1:])), (nn, ig)
        else:
            assert ids4u[0] in children_4u(exe, nn, parent), (nn, parent)
            for a, b in zip(ids4u, ids4u[1:] + (None,)):     # the line follows the upgrade table; the rest is not its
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
        print('scale %-6s raw x %.3f, element x %.3f' % (weapons4u.CLASS_INFO[nn][0], c['raw_scale'], c['elem_scale']))
        classes.append(c)
        for w in ws:
            if 'sharp' in w and w['sharp'] not in kire: kire.append(w['sharp'])
    return dict(name=NAME, materials=items_em065_01.materials(R, exe), classes=classes, status=STATUS, kire_4u=kire,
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
