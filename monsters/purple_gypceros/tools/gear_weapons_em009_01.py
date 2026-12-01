"""gear_weapons_em009_01.py : Purple Gypceros' weapons (4U's 4 lines of his materials, 13 weapons) as records appended to
GU's loaded weapon tables -> data file sections TBLA / TXTA of the purple_gypceros entry (gen/*-weapons.sec,
tools/portdata.py; read by module/gear.c). Tables, 4U records and the rules every monster shares: tools/weapons4u.py; this
file: Purple Gypceros' inputs (as Blue Yian Kut-Ku's gear_weapons_em008_01.py). Facts: C = read in code / data, S =
strong, G = guess.

  gear_weapons_em009_01.py          write the sections (and check module/gear_hooks.txt holds the weapon class hooks)
  gear_weapons_em009_01.py show     print the per-weapon summary, the tables and the hooks; write nothing

Lines (C, 4U v1.1 exe, 2026-11-29: the 4U weapons whose recipes use Rubbery Purple Hide(+) / P.Gypceros Wing /
Fellwing, along the upgrade table's child IDs; scratch rk/lines.py), each from its first weapon of his materials to the
end of its branch; standalone lines, no GU weapon record touched, the first weapon forged from the materials of its 4U
upgrade recipe (the parent left out), every later one an upgrade:
  SnS    Upper Battleaxe -> Deadly Battleaxe -> Gypcer Francisca -> Gypcer Francisca+   (40 41 165 166; parent 39
         Poison Battleaxe+, GU's Poison Axe line)
  Hammer Purple Mace -> Pitohui Bird Mace -> Gypcer Rammer -> Gypceros Ramplifi       (58 59 179 180; parent 57 Death
         Venom Hammer, GU's Venom Monster line)
  GL     Big Slugger -> Big Slugger+ -> Triple Crown                                  (60 167 168; parent 59 Hard Hitter)
  DB     Terminal Toxin -> Mortal Miasma                                              (41 42; parent 40 Double Tabarzin;
         its child Dual Chameleos is a Chameleos weapon: not ported)
Names (prompt point 38; check_names): GU's own Gypceros GL 3 is "Hard Hitter / Big Slugger / Triple Crown", so 4U's Big
Slugger and Triple Crown carry the label " (4U)" (LABEL_4U, Monoblos' GS rule; Big Slugger+ is no GU name).
Left out (C): the other monsters' lines with one Purple Gypceros part (Bow Wolf Bow / Pox Bow of Yian Garuga, LBG
Usurper's Crime+ of Zinogre, Bow Khezu Bow III), and Red Khezu's lines that name his materials (Thor Indora / Thor
Rigindora: in gear_weapons_em003_01.py).
Data, sharpness and models as Red Khezu's (gear_weapons_em003_01.py). Stand-ins (records copied, then every 4U field
set): GU Gypceros' weapon of each class where GU has one (C: the GU record of the 4U parent's model): SnS 47 Poison Axe,
Hammer 55 Venom Monster, GL 3 Hard Hitter; DB 43 Dual Battleaxes (the GU record of the parent Double Tabarzin's model 5).
"""
import os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/purple_gypceros
ROOT = os.path.dirname(os.path.dirname(MON))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
sys.path.insert(0, HERE)
import paths
sys.path.insert(0, paths.GU_PY)
import arcpack, gear4u, importlib, items_em009_01, portdata, weapons4u   # noqa: E402
from gear4u import EXE, EXE_BASE, RomFS, gu_arc, gmd   # noqa: E402

NAME = 'purple_gypceros'
STATUS = {1: 6}                          # 4U status -> GU mElement: Poison (Black Gravios' map)
# recipe items GU lacks (listed for review, the earlier ports' rules): B.Tigrex Scale+ (Brute Tigrex: no GU monster) ->
# Tigrex Scale+ (Monoblos' / Shrouded Nerscylla's B.Tigrex -> Tigrex), A.Rathalos Lash (Azure Rathalos: no GU monster)
# -> Rathalos Lash (Stygian Zinogre's Azure -> Rathalos rule)
SUBSTITUTES = {'B.Tigrex Scale+': 'Tigrex Scale+', 'A.Rathalos Lash': 'Rathalos Lash'}
# the other ports whose appended materials 4U's recipes name (their data files ship with the core, installed or not; the
# user's rule 2026-11-29): Black Gravios (Mortal Miasma: B.Gravios Carapace)
OTHER_PORTS = (('black_gravios', 'items_em005_01'),)
# GU NN, GU stand-in ID, 4U parent (checked: its children include the line's first weapon), 4U IDs (first weapon, then
# each upgrade of the previous one), first weapon forged from its 4U upgrade recipe
LINES = [(1, 47, 39, (40, 41, 165, 166), True),     # Upper Battleaxe .. Gypcer Francisca+ (165 / 166: G)
         (2, 55, 57, (58, 59, 179, 180), True),     # Purple Mace .. Gypceros Ramplifi (179 / 180: G)
         (9, 3, 59, (60, 167, 168), True),          # Big Slugger .. Triple Crown (167 / 168: G)
         (11, 43, 40, (41, 42), True)]              # Terminal Toxin .. Mortal Miasma
# 4U children of his weapons that are not ported (checked in spec(): every other child is the line's next weapon)
OTHER_CHILDREN = {(11, 42): (43,)}       # Dual Chameleos (a Chameleos weapon)
SRQR_MODEL = {}                          # every 4U arc holds its own model's sound set (checked)
LABEL_4U = {(9, 60): ' (4U)', (9, 168): ' (4U)'}   # GU's GL 3 holds these two names (check_names; Big Slugger+ is free)
GU_MODELS = {}                           # every model is free in GU (check_pwl)
BOW = dict(kyoku=None)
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
    return dict(name=NAME, materials=[items_em009_01.materials(R, exe)] + other_materials(R, exe), classes=classes, status=STATUS, kire_4u=kire,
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
