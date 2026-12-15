"""gear_weapons_em007_02.py : the 14 Black Diablos weapons (4U's 8 lines of his materials) as records appended to GU's
loaded weapon tables -> data file sections TBLA / TXTA of the black_diablos entry (gen/*-weapons.sec,
tools/portdata.py; read by module/gear.c). Tables, 4U records and the rules every monster shares: tools/weapons4u.py;
this file: Black Diablos' inputs (as Black Gravios' gear_weapons_em005_01.py and Monoblos'). Facts: C = read in code /
data, S = strong, G = guess.

  gear_weapons_em007_02.py          write the sections (and check module/gear_hooks.txt holds the weapon class hooks)
  gear_weapons_em007_02.py show     print the per-weapon summary, the tables and the hooks; write nothing

Lines (C, 4U v1.1 exe, 2026-11-28): the 4U weapons whose recipes are Black Diablos materials, along the upgrade
table's child IDs (record +16, weapons4u.UPGRADE_4U). Each line branches off a Diablos (or Monoblos) weapon in 4U (the
parent below); the user's rule for Stygian: standalone lines, no GU weapon record touched, so the first weapon is
forged from its 4U create recipe where 4U has one (HBG 115, IG 82), else from the materials of its 4U upgrade recipe
(the parent left out). Every later weapon is an upgrade of the previous one, with its 4U upgrade recipe:
  GS     Cera Cigil -> Cera Cymmetry          (167 168; parent 164 Executioner, Monoblos' 4U line: an upgrade of it
         too, his LINKS, UPGRADE_4U; the create record stays, the maintainer's choice 2026-12-14)
  SnS    Blackened Soul -> Blackest Animus    (183 184; parent 182 Studded Club = GU SnS 115)
  Lance  Black Tempest -> Rising Tempest      (128 129; parent 127 Cera Creos; 129 is also 206 Seven-star lance's)
  HBG    Nero's Blazooka -> Griffon Blazooka  (115 116; parent 43 Diablazooka; 115 has its own create recipe)
  SA     Axe of Thanatos -> Axe of Hades      (143 144; parent 141 Axe Semper Tyrannis = GU SA 99)
  Bow    Cera Cyclord                         (155; parent 154 Diablos Coilbender = GU Bow 95)
  DB     Diablos Sinidex -> Sinistrus Dextraos (180 181; parent 179 Diablos Bashers = GU DB 113)
  IG     Thanatos Rod                         (82, its own create recipe; 4U's IG upgrade rows hold no child IDs,
                                               checked as Tidal Najarala's; kinsect: 4U Impact -> GU 12 Mauldrone)
Left out as not his (one Black Diablos part in another monster's line, C: their recipes): SnS Grootslang (Tidal
Najarala), Master Odyssey; Hammer Pufferpounder, DB Psammophages, CB Desert Rose (Tigerstripe Zamtrios); Lance
Asclepius (Najarala); GL Blood Thunder; CB Die Walkuere. The earlier ports' substitutes there stay (shipped output).
No name clash with a GU weapon (C, GU MsgData in the five languages: checked by spec()).
Data: affinity, defense, slots, rarity, price, bowgun ammo = the 4U records'. Raw and element = the 4U records' on GU's
balance (each class's median of GU's final level / 4U over the weapons both games have by name at 4U G rarity,
weapons4u.gu_scale; raw to tens), as Shrouded Nerscylla's and the Desert Seltas' (prompt point 37: GU's weapons go higher
than 4U's), a DEVIATION from 4U, wanted.
Sharpness: mKireType is a byte and the table is full (C): entries GU holds take its row. The others keep their 4U row in
KIRX (weapons4u exact; module/gear.c answers GU's sharpness getter with it), and mKireType holds the GU row nearest the
4U entry (kire_near), the fallback (the Desert Seltas' rule).
Stand-ins (records copied, then every 4U field set): GU Diablos' weapon of each class (C: GU names): GS 124 Quarrel
Hornsword, SnS 115 Studded Club, Lance 115 Diablos Lance, HBG 97 Dual Threat (recoil / reload / deviation / rapid fire /
special ammo kept from it, logged by weapons4u), SA 99 Axe Semper Tyrannis, Bow 95 Diablos Coilbender, DB 113 Diablos
Bashers, IG 74 Diablos Rod.
Models (C): 4U's numbers (allocations.toml weapon_models, free in GU), arcs tools/weapon4u2gu.py (build.py weapons).
Sounds (C): each 4U arc's own set (sound_set_4u, checked), except IG 041 (holds set 023: GU's own snd/023).
"""
import os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/black_diablos
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
sys.path.insert(0, HERE)
import paths
sys.path.insert(0, paths.GU_PY)
import arcpack, gear4u, items_em007_02, portdata, weapons4u   # noqa: E402
from gear4u import EXE, EXE_BASE, RomFS, gu_arc, gmd   # noqa: E402

NAME = 'black_diablos'
# 4U status -> GU mElement: Paralysis (the SA line Axe of Thanatos / Hades, hidden 16 / 20 in 4U; Dalamadur's Para 2 -> 7,
# Black Gravios' Poison 1 -> 6: GU = 4U + 5, S)
STATUS = {2: 7}
# recipe items GU lacks (G, listed for review): Twisted Stouthorn (4U Diablos' G horn, Cera Cigil) -> Diablos Hardhorn
# (GU Diablos' G horn; Tidal Najarala's substitute)
SUBSTITUTES = {'Twisted Stouthorn': 'Diablos Hardhorn'}
# lines whose 4U parent is another package's weapon that links them (its LINKS): (GU class, 4U parent); the first
# weapon's level-1 process record holds its 4U upgrade recipe (weapons4u upgrade_4u), its create record stays
UPGRADE_4U = {(0, 164)}                  # Cera Cigil, from Monoblos' Executioner (4U)
# GU NN, GU stand-in ID, 4U parent (checked: its children include the line's first weapon), 4U IDs (first weapon, then
# each upgrade of the previous one), first weapon forged from its 4U upgrade recipe (False: its own create recipe)
LINES = [(0, 124, 164, (167, 168), True),          # Cera Cigil .. Cera Cymmetry
         (1, 115, 182, (183, 184), True),          # Blackened Soul .. Blackest Animus
         (3, 115, 127, (128, 129), True),          # Black Tempest .. Rising Tempest
         (4, 97, 43, (115, 116), False),           # Nero's Blazooka .. Griffon Blazooka
         (8, 99, 141, (143, 144), True),           # Axe of Thanatos .. Axe of Hades
         (10, 95, 154, (155,), True),              # Cera Cyclord
         (11, 113, 179, (180, 181), True),         # Diablos Sinidex .. Sinistrus Dextraos
         (13, 74, None, (82,), False)]             # Thanatos Rod (IG: 4U's IG upgrade rows hold no child IDs)
IG_INSECT, IG_INSECT_4U = 12, 1          # 4U extra 1 = Impact -> GU mInsectType 12 Mauldrone (Tidal Najarala's rule)
# 4U children of his weapons that are not his (checked in spec(): every other child is the line's next weapon)
OTHER_CHILDREN = {}
# sound set per model where the 4U arc holds another model's set (C, sound_set_4u): IG 041 holds 023 (GU's own
# snd/023 for the glaive, checked in check_pwl)
SRQR_MODEL = {(13, 41): 23}
BOW = dict(kyoku=None)                   # arc shot: the stand-in's; tame, charges, coatings: the 4U record's (as Shrouded
                                         # Nerscylla's and the Desert Seltas')
PWL_FIX = []                             # every model's GU motion set has its gNN arc (check_pwl)
GEAR_SRC = os.path.join(ROOT, 'dump/gear_src/weapons/4u/data')
PFX = {0: 'two', 1: 'one', 2: 'ham', 3: 'lan', 4: 'hbg', 6: 'lbg', 7: 'swo', 8: 'axe', 9: 'gun', 10: 'bow',
       11: 'sou', 12: 'hue', 13: 'rod', 14: 'gaxe'}
LANGS_GU = ('eng', 'fre', 'ger', 'ita', 'spa')


def sound_set_4u(nn, model):
    """the wave set number of the 4U weapon arc of a model (its waves are named <pfx>NNN_k)"""
    ents = arcpack.read(open(os.path.join(GEAR_SRC, 'pl_%s%03d.arc' % (PFX[nn], model)), 'rb').read())[1]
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
        assert '/nativeNX/arc/weapon/w%02d/snd/%03d.arc' % (nn, m) not in R.files, (nn, m)
    for (nn, m), s in SRQR_MODEL.items():
        assert (nn, s) in ours or '/nativeNX/arc/weapon/w%02d/snd/%03d.arc' % (nn, s) in R.files, (nn, s)


def check_names(R, exe):
    """no 4U name of his weapons is a GU weapon name of the same class (any of its three level names, MsgData 6 i + 0 /
    2 / 4), in any language (prompt point 38)"""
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
            assert ig[0] == (0, 0) and all(r[0] == i and r[1] for r, i in zip(ig[1:], ids4u[1:])), (nn, ig)
        else:
            assert parent is None or ids4u[0] in children_4u(exe, nn, parent), (nn, parent)
            for a, b in zip(ids4u, ids4u[1:] + (None,)):     # the line follows the upgrade table; the rest is not his
                want = ([b] if b else []) + list(OTHER_CHILDREN.get((nn, a), ()))
                assert sorted(children_4u(exe, nn, a)) == sorted(want), (nn, a, children_4u(exe, nn, a), want)
        ws = [weapons4u.weapon_4u(exe, nn, ptab, i) for i in ids4u]
        srqr = {SRQR_MODEL.get((nn, w['model']), w['model']) for w in ws}
        for w in ws:                                     # each 4U arc's sound set: its own model's, or SRQR_MODEL's
            assert sound_set_4u(nn, w['model']) == SRQR_MODEL.get((nn, w['model']), w['model']), (nn, w['model'])
        c = dict(nn=nn, standin=sid, ids4u=ids4u, first_upgrade=first_upgrade, upgrade_4u=(nn, parent) in UPGRADE_4U)
        if len(srqr) == 1 and srqr != {ws[0]['model']}: c['srqr'] = srqr.pop()   # one set for the whole line
        c['raw_scale'], c['elem_scale'] = weapons4u.gu_scale(nn, res, lres, t4, exe)
        if nn == 10: c['bow'] = BOW
        if nn == 13: c.update(insect=IG_INSECT, insect_4u=IG_INSECT_4U)
        print('scale %-6s raw x %.3f, element x %.3f' % (weapons4u.CLASS_INFO[nn][0], c['raw_scale'], c['elem_scale']))
        classes.append(c)
        for w in ws:
            if 'sharp' in w and w['sharp'] not in kire: kire.append(w['sharp'])
    return dict(name=NAME, materials=items_em007_02.materials(R, exe), classes=classes, status=STATUS, kire_4u=kire,
                kire_reuse=True, kire_near=kire_near(exe, res, kire), pwl_fix=PWL_FIX, substitutes=SUBSTITUTES)


def main():
    R = RomFS(gear4u.GU_ROMFS)
    check_pwl(R, open(EXE, 'rb').read())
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
    if sys.argv[1:] == ['show']:
        return
    assert not missing, 'module/gear_hooks.txt lacks %s: run tools/weapons4u.write_hooks' % missing
    for sec in secs: print('wrote', portdata.write_section(NAME, sec, 'weapons'))


if __name__ == '__main__':
    main()
