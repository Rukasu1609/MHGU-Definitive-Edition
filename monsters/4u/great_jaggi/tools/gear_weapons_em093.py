"""gear_weapons_em093.py : Great Jaggi's 4U weapon lines (the lines of his materials that GU lacks) as records appended to
GU's loaded weapon tables -> data file sections TBLA / TXTA / KIRX of the great_jaggi entry (gen/*-weapons.sec,
tools/portdata.py; read by module/gear.c). Tables, 4U records and the rules every monster shares: tools/weapons4u.py;
this file: his inputs (Azure Rathalos' gear_weapons_em002_01.py is the template, Molten Tigrex's check_lines the line
check). Facts: C = read in code / data, S = strong, G = guess.

  gear_weapons_em093.py          write the sections (and check module/gear_hooks.txt holds the weapon class hooks)
  gear_weapons_em093.py show     print the per-weapon summary, the tables and the hooks; write nothing

Lines (C, 4U v1.1 exe, 2026-12-15, scratch gjb/wscan.py + wtree.py: every 4U weapon whose create or upgrade recipe
holds 4U 329..334, his materials, along the upgrade table's child IDs; check_lines asserts the whole list). GU has none
of these names in any of its three level names, any language (check_names). Standalone lines, no GU weapon record
touched; the first weapon forged from its 4U create recipe where it has one, else from the materials of its own 4U
upgrade recipe (the parent left out), every later one an upgrade:
  GS   Rugged Great Sword -> Chieftain's Grt Swd                (21 22, create; parent 2 Iron Sword+, GU's Iron Sword)
  SnS  Deadly Knife -> Deadly Knife+ -> Natch Knife -> Acclimated Knife -> Rebellious Knife
                                                              (5 6 7 8 9; parent 4 Commander's Dagger = GU's Soldier's
                                                              Dagger level 2; Natch Knife has its own 4U create recipe
                                                              too: create_too)
  LBG  Jaggid Fire -> Bandit Fire -> Bandit's Rage -> Merciless Rage
                                                              (12 13 14 100; parent 1 Cross Bowgun = GU's; Merciless
                                                              Rage: its own create recipe too)
  LS   Lupine Katana                                          (34, create; parent 33 Canine Katana = GU's)
  SA   Barbarian Axe -> Bold Barbarian Axe -> Barbarian Outcast (35 36 37, create; parent 2 Bone Axe+, GU's Bone Axe)
  GL   Jaggid Gunlance -> Jaggid Gunlance+ -> Hurricane Gunlance (36 37 38; parent 35 Great Bone Gunlance, not in GU;
                                                              Jaggid Gunlance+: its own create recipe too)
  DB   Jaggid Shotels -> Leader's Shotels                     (25 26, create; parent 2 Matched Slicers+)
  HH   Hunter's Horn+                                         (33, create; parent 32 Hunter's Horn = GU's)
Their 4U children that hold no material of his are not ported (OTHER_CHILDREN: other monsters' lines and G-rank
continuations, S). Not his (OTHERS, S: another monster's / GU's own line with one Great Jaggi part, GU has the weapon
or its line): GS Chrome Razor, SnS Soldier's / Commander's Dagger (GU's), HBG Arzuros Gun (GU's), LBG Royal
Inundation (Royal line, GU's Royal Launcher), LS Iron Gospel, Canine Katana (GU's), Bow Hunter's Bow III (GU's Hunter's Bow line, model 38), HH War Drum
(GU's). Rows read past a table's end (S, Molten's note on the same effect: their recipes repeat another class's rows):
GS 231..237, HBG 154..156 (Cahoe, Giant Pan, Romea Crossbow: LBG 12..14's recipes), LBG 175, GL 209.
Materials: his (items_em093) and Azure Rathalos' (items_em002_01: A.Rathalos Carapace, Rebellious Knife's, 4U 511;
the project's rule 2026-11-29: the ported monsters' items ship with the core, installed or not). SUBSTITUTES (G, the
user's rule 2026-12-14: a material GU lacks gets a GU stand-in, written down here and in notes/plan.md):
  Tough Bird Wyv Hide (4U 328, HR bird wyvern hide; Acclimated Knife) -> Velocidrome Hide+ (597, Blue Yian Kut-Ku's
      choice for the same item)
  Congalala Claw (4U LR claw; Deadly Knife, Bandit Fire) -> Congalala Claw+ (769: GU names no LR Congalala claw)
  Congalala Pelt (4U LR pelt; Hurricane Gunlance) -> Congalala Pelt+ (766: likewise)
  Kecha Pelt (4U LR pelt; Chieftain's Grt Swd) -> Kecha Pelt+ (789: likewise)
  Kecha Longbone (4U LR arm bone; Leader's Shotels) -> Kecha Leadbone (792, GU's Kecha arm bone "fine weapon material")
Every other recipe item is a GU item under its 4U English name (C).
Data: affinity, defense, slots, rarity, price, phial, shelling, bowgun ammo, notes = the 4U records'. Raw and element =
the 4U records' on GU's balance (weapons4u.gu_scale, prompt point 37, a DEVIATION from 4U, wanted).
Sharpness: entries GU holds take its row, the others keep their 4U row in KIRX with the nearest GU row as the fallback.
Stand-ins (records copied, then every 4U field set): GU's weapon of each line's 4U parent where GU has it (STANDIN_OF,
checked by name): GS 11 Iron Sword, SnS 18 Soldier's Dagger (level 2 Commander's Dagger), LBG 29 Cross Bowgun, LS 26
Canine Katana, SA 24 Bone Axe, GL 30 Bone Gunlance (4U parent Great Bone Gunlance has no GU weapon: the Bone line's
first), DB 9 Twin Daggers (4U Matched Slicers' GU line), HH 21 Hunter's Horn.
Models (C): 4U's numbers. GS 007, SnS 004 / 051, LBG 004, SA 021, GL 005, DB 013 are free in GU (check_pwl) and
converted here (build.py WEAPONS, allocations.toml weapon_models); LS 024 and HH 026 are GU's own arcs of the 4U parent
(GU_MODELS: Canine Katana 26, Hunter's Horn 21; 4U Lupine Katana / Hunter's Horn+ use their parent's model, C), nothing
converted. Sounds: each 4U arc's own set (sound_set_4u, checked), converted with its model.
"""
import os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/great_jaggi
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
sys.path.insert(0, HERE)
import paths
sys.path.insert(0, paths.GU_PY)
import arcpack, gear4u, importlib, items_em093, portdata, weapons4u   # noqa: E402
from gear4u import EXE, EXE_BASE, RomFS, gu_arc, gmd   # noqa: E402

NAME = 'great_jaggi'
STATUS = {1: 6, 2: 7, 3: 8}             # 4U Poison / Para / Sleep -> GU mElement 6 / 7 / 8 (Black Gravios', Black
                                         # Diablos', Gogmazios' maps, C); weapons4u stops on any other
SUBSTITUTES = {'Tough Bird Wyv Hide': 'Velocidrome Hide+', 'Congalala Claw': 'Congalala Claw+',
               'Congalala Pelt': 'Congalala Pelt+', 'Kecha Pelt': 'Kecha Pelt+', 'Kecha Longbone': 'Kecha Leadbone'}
OTHER_PORTS = (('azure_rathalos', 'items_em002_01'),)
# GU NN, GU stand-in ID, 4U parent (checked: its children include the line's first weapon), 4U IDs (first weapon, then
# each upgrade of the previous one), first weapon forged from its 4U upgrade recipe (no create recipe), create_too
LINES = [(0, 11, 2, (21, 22), False, ()),
         (1, 18, 4, (5, 6, 7, 8, 9), True, (7,)),
         (6, 29, 1, (12, 13, 14, 100), True, (100,)),
         (7, 26, 33, (34,), False, ()),
         (8, 24, 2, (35, 36, 37), False, ()),
         (9, 30, 35, (36, 37, 38), True, (37,)),
         (11, 9, 2, (25, 26), False, ()),
         (12, 21, 32, (33,), False, ())]
# 4U children of his weapons that are not ported (no material of his; checked in spec())
OTHER_CHILDREN = {(0, 21): (32,),        # Ludroth Bone Sword
                  (0, 22): (23, 27),     # Schattenstolz, Usurper's Storm
                  (1, 5): (10,),         # Sucher-Ankh
                  (1, 9): (142,),        # Rebellious Knife+ (G)
                  (6, 13): (15,),        # Usurper's Crime
                  (7, 34): (35, 44),     # Cerberus Katana, Coiled Nail
                  (8, 35): (38,),        # Pecospander
                  (8, 37): (134,),       # Bruiser Axe
                  (9, 36): (57,),        # Average Hitter
                  (9, 37): (49,),        # Princess Panoply (GU's)
                  (9, 38): (39, 45),     # Tiger Blast (GU's), Tyrannenarm
                  (11, 26): (27, 31),    # Fledderklauen, Cleaving Jaws
                  (12, 33): (34, 42)}    # Native's Horn (a GU level name), Khezu Horn
# other monsters' / GU's 4U weapons with one of his parts (S, docstring) and rows read past a table's end
OTHERS = {(0, 9), (1, 3), (1, 4), (4, 15), (6, 61), (7, 3), (7, 33), (10, 3),
          (12, 46)}
PAST_END = {(0, i) for i in range(231, 238)} | {(4, 154), (4, 155), (4, 156), (6, 175), (9, 209)}
# a GU level name the stand-in carries (checked)
STANDIN_OF = {0: 'Iron Sword', 1: "Commander's Dagger", 6: 'Cross Bowgun', 7: 'Canine Katana', 8: 'Bone Axe',
              9: 'Bone Gunlance', 11: 'Twin Daggers', 12: "Hunter's Horn"}
# SA phial: 4U type 5 (Poison) on all three axes; its strength is 4U's own hidden value (tools/weapons4u.py PHIAL_4U,
# upstream 2026-12-14; until then a chosen value: 14 / 16 / 20)
GU_MODELS = {(7, 24): 26, (12, 26): 21}  # GU's arcs of these models (the 4U parent's model, C): reused
SRQR_MODEL = {}
LABEL_4U = {}
BOW = dict(kyoku=None)
PWL_FIX = []
GEAR_SRC = os.path.join(ROOT, 'dump/gear_src/weapons/4u/data')
PFX = {0: 'two', 1: 'one', 2: 'ham', 3: 'lan', 4: 'hbg', 6: 'lbg', 7: 'swo', 8: 'axe', 9: 'gun', 10: 'bow',
       11: 'sou', 12: 'hue', 13: 'rod', 14: 'gaxe'}
LANGS_GU = ('eng', 'fre', 'ger', 'ita', 'spa')
OUR_4U = set(range(329, 335))


def arc_4u(nn, model):
    """the 4U weapon arc of a model (LBG arcs are named hue in the 4U RomFS where no lbg arc exists)"""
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


def create_rows(exe):
    out = {}
    for a in range(weapons4u.CREATE_4U[0], weapons4u.CREATE_4U[1], 24):
        ty, k = struct.unpack_from('<HH', exe, a + 4 - EXE_BASE)
        out[(ty, k)] = struct.unpack_from('<8H', exe, a + 8 - EXE_BASE)[0::2]
    return out


def check_lines(exe):
    """every 4U weapon whose recipe holds his materials is ours, OTHERS or PAST_END; the lines follow the upgrade table
    (parent -> first, each next one an upgrade, the other children OTHER_CHILDREN); create rows as LINES says"""
    t4 = gear4u.text4u('eng')
    create = create_rows(exe)
    found = set()
    for nn, (short, key, ptab, ctype) in sorted(weapons4u.CLASS_INFO.items()):
        names = t4.get(key + 'Name') or t4.get(key + 'name')
        for i in range(1, len(names)):
            if nn == 13:      # the IG's own upgrade table (weapons4u.IG_UPGRADE_4U)
                items = struct.unpack_from('<6H', exe, weapons4u.IG_UPGRADE_4U + 12 * i - EXE_BASE)[2::2]
            else:
                items = upgrade_row(exe, nn, i)[0][0::2]
            if (set(items) | set(create.get((ctype, i), ()))) & OUR_4U: found.add((nn, i))
    ours = {(nn, i) for nn, sid, parent, ids4u, _, _ in LINES for i in ids4u}
    assert found == ours | OTHERS | PAST_END, ('4U weapons with his materials changed', sorted(found - ours - OTHERS -
                                               PAST_END), sorted((ours | OTHERS | PAST_END) - found))
    for nn, sid, parent, ids4u, first_upgrade, too in LINES:
        ctype = weapons4u.CLASS_INFO[nn][3]
        assert ids4u[0] in upgrade_row(exe, nn, parent)[1], (nn, parent, ids4u[0])
        for a, b in zip(ids4u, ids4u[1:] + (None,)):
            want = ([b] if b else []) + list(OTHER_CHILDREN.get((nn, a), ()))
            assert sorted(upgrade_row(exe, nn, a)[1]) == sorted(want), (nn, a, upgrade_row(exe, nn, a)[1], want)
        with_create = {i for i in ids4u if (ctype, i) in create}
        assert with_create == set(too) | (set() if first_upgrade else {ids4u[0]}), (nn, sorted(with_create))


def check_pwl(R, exe):
    """every model's GU motion set (pl_wNN record at the model number) has its gNN arc, and no GU model arc / snd arc
    exists at our numbers (GU_MODELS: GU's weapon of that model, its arcs exist)"""
    res = gu_arc(R.read('/nativeNX/loc/arc/resident.arc'))
    ours = {(nn, model(exe, nn, i)) for nn, sid, parent, ids4u, _, _ in LINES for i in ids4u}
    assert set(GU_MODELS) <= ours, GU_MODELS
    for nn, m in sorted(ours):
        pwl = res['weapon\\w%02d\\pwl\\pl_w%02d' % (nn, nn)]
        assert m < struct.unpack_from('<I', pwl, 4)[0], (nn, m)
        g = struct.unpack_from('<I', pwl, 8 + 16 * m)[0]
        assert '/nativeNX/arc/weapon/w%02d/g%02d.arc' % (nn, g) in R.files, (nn, m, g)
        gu = (nn, m) in GU_MODELS
        assert ('/nativeNX/arc/weapon/w%02d/%03d.arc' % (nn, m) in R.files) == gu, (nn, m)
        assert ('/nativeNX/arc/weapon/w%02d/snd/%03d.arc' % (nn, m) in R.files) == gu, (nn, m)
        n, rows = weapons4u.table(res['table\\weapon%02dBaseData' % nn], weapons4u.base_layout(nn))
        users = [r['mIndex'] for r in rows if r['mModelID'] == m]
        assert users == ([GU_MODELS[nn, m]] if gu else []), (nn, m, users)
    return sorted(ours)


def converted(exe):
    """[(class, model)] this package converts (build.py WEAPONS): ours but GU's"""
    return sorted({(nn, model(exe, nn, i)) for nn, sid, parent, ids4u, _, _ in LINES for i in ids4u} - set(GU_MODELS))


def check_names(R, exe):
    """no 4U name of his weapons is a GU weapon name of the same class (any of its three level names), in any language;
    the stand-in carries STANDIN_OF"""
    for lang in LANGS_GU:
        lres = gu_arc(R.read('/nativeNX/%s/arc/resident_%s.arc' % (lang, lang)))
        t4 = gear4u.text4u(lang)
        for nn, sid, parent, ids4u, _, _ in LINES:
            g = gmd(lres['%s\\table\\weapon%02dMsgData_%s' % (lang, nn, lang)])
            gu_names = {g[6 * i + j] for i in range(len(g) // 6) for j in (0, 2, 4)}
            key = weapons4u.CLASS_INFO[nn][1]
            names = t4.get(key + 'Name') or t4.get(key + 'name')
            clash = [names[i] for i in ids4u if names[i] in gu_names]
            assert not clash, ('a weapon name GU has too: label it (4U) as Monoblos\' GS', lang, nn, clash)
            if lang == 'eng':
                assert STANDIN_OF[nn] in (g[6 * sid], g[6 * sid + 2], g[6 * sid + 4]), (nn, sid, g[6 * sid])


def other_materials(R, exe):
    out = []
    for pkg, mod in OTHER_PORTS:
        sys.path.insert(0, os.path.join(paths.monster(pkg), 'tools'))
        out.append(importlib.import_module(mod).materials(R, exe))
    return out


def kire_near(exe, res, kire4):
    """{4U sharpness entry: GU row} for the entries GU has no equal row of (Azure Rathalos' kire_near)"""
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
    check_lines(exe)
    check_names(R, exe)
    res = gu_arc(R.read('/nativeNX/loc/arc/resident.arc'))
    lres = gu_arc(R.read('/nativeNX/eng/arc/resident_eng.arc'))
    t4 = gear4u.text4u('eng')
    classes, kire = [], []
    for nn, sid, parent, ids4u, first_upgrade, too in LINES:
        ws = [weapons4u.weapon_4u(exe, nn, weapons4u.CLASS_INFO[nn][2], i) for i in ids4u]
        for w in ws:                                     # each 4U arc's sound set: its own model's
            assert sound_set_4u(nn, w['model']) == SRQR_MODEL.get((nn, w['model']), w['model']), (nn, w['model'])
        c = dict(nn=nn, standin=sid, ids4u=ids4u, first_upgrade=first_upgrade)
        if too: c['create_too'] = too
        c['raw_scale'], c['elem_scale'] = weapons4u.gu_scale(nn, res, lres, t4, exe)
        print('scale %-6s raw x %.3f, element x %.3f' % (weapons4u.CLASS_INFO[nn][0], c['raw_scale'], c['elem_scale']))
        classes.append(c)
        for w in ws:
            if 'sharp' in w and w['sharp'] not in kire: kire.append(w['sharp'])
    return dict(name=NAME, materials=[items_em093.materials(R, exe)] + other_materials(R, exe), classes=classes,
                status=STATUS, kire_4u=kire, kire_reuse=True, kire_near=kire_near(exe, res, kire), pwl_fix=PWL_FIX,
                substitutes=SUBSTITUTES)


def main():
    R = RomFS(gear4u.GU_ROMFS)
    exe = open(EXE, 'rb').read()
    print('models', check_pwl(R, exe), 'converted', converted(exe))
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
