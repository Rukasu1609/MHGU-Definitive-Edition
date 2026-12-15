"""gear_weapons_em007_05.py : White Monoblos' 4U weapons as records appended to GU's loaded weapon tables -> data file
sections TBLA / TXTA / KIRX of the white_monoblos entry (gen/*-weapons.sec, tools/portdata.py; read by module/gear.c).
Tables, 4U records and the shared rules: tools/weapons4u.py; this file: White Monoblos' inputs (Oroshi Kirin's
gear_weapons_em011_01.py as the pattern). Facts: C = read in code / data, S = strong, G = guess.

  gear_weapons_em007_05.py          write the sections (and check module/gear_hooks.txt holds the weapon class hooks)
  gear_weapons_em007_05.py show     print the per-weapon summary, the tables and the hooks; write nothing

Weapons (C, 4U v1.1 exe, 2026-12-14: every 4U weapon whose create or upgrade recipe holds 4U 1552 / 1553 / 1554, his
materials, check_lines). Built (9; each forged from its own 4U upgrade recipe, first_upgrade, because its 4U parent is
another port's weapon or not in GU; the rest of a line follows the 4U upgrade table):
  GS     Enforcer's Axe       (166, model 115; 4U parent 165 Executioner+ = Monoblos' port)
  Hammer The Great Divider    (170, model 113, water; 4U parent 169 Carmine Axe (not in GU, no material of his) <- 168
                               Ceanataur Head Axe = GU hammer 36)
  Lance  Ceramic Blos Lance -> White Catastrophe (134 -> 135, model 98, water; 4U parent 131 Crimson Lance+ = Monoblos')
  HBG    Monodevilblaster     (119, model 62 = Monoblos' Monodevilcaster model; 4U parent 118 Monodevilcaster+ = Monoblos')
  LS     White Mantis -> Weiss Crescent (130 -> 131, model 98, ice; 4U parent 127 Crimson Scythe = Monoblos')
  GL     Eutaxy Whitebolt     (130, model 102, thunder; 4U parent 129 Lagia Burst = GU GL 22); its 4U child 131 Nether
                               Jugulus holds none of his materials (C): not built
  GL     Sea Abyss            (178, model 34, water; 4U parent 177 Diviathan Gunlance, not in GU)
Monoblos' lines stay as they are (his OTHER_CHILDREN already stop at these weapons): no upgrade link from Monoblos'
weapons to these (G: a cross-package upgrade; 4U upgrades them from his weapons, written down as a difference).
Left out (C): GL 205 Bamboo Dragonsbane, Bow 189 Bamboo Kaguya, DB 211 Chum Scarecrows (GU has weapons of these names,
check_names); GS 206 Frostsword (built by the oroshi_kirin package with Argent Stouthorn -> Diablos Hardhorn).
Substitutes (4U recipe items GU lacks, G = chosen, not traced; each the GU item of the same monster and kind):
  Ceanataur Terraclaw -> Ceanataur Hardclaw; I.Lagi D-Shocker -> Deathly Shocker; I.Lagi Hardhorn -> Lagia Hardhorn;
  Fine G.Plesioth Fin -> Plesioth Grandfin; G.Plesioth Shard -> Hyper Plesioth Shard. D.S.Queen Pectus+ is the
  Desert Seltas Queen's appended item (monsters/4u/desert_seltas, its materials passed below).
Data: the 4U records' (affinity, defense, slots, rarity, price, phial, ammo); raw / element on GU's balance
(weapons4u.gu_scale, every port since Black Diablos). Sharpness: GU's equal row, else KIRX + kire_near.
Stand-ins (records copied, then every 4U field set): the GU weapon of the 4U parent's line where GU has it (Hammer 36
Ceanataur Head Axe, GL 22 Lagia Burst), else Monoblos' stand-in of the class (GS 124, Lance 115, HBG 97, LS 81), else the
GU Diablos weapon of the class (GL 103 Diablos Gunlance for Sea Abyss, G).
Models (C): 4U's numbers (allocations.toml weapon_models; HBG 62 = Monoblos' model, his arc). Sounds (C): each 4U arc
holds its own set (sound_set_4u), converted by build.py weapons.
"""
import os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/white_monoblos
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
sys.path.insert(0, HERE)
import paths                                        # noqa: E402
sys.path.insert(0, paths.GU_PY)
import arcpack, gear4u, items_em007_05, portdata, weapons4u   # noqa: E402
from gear4u import EXE, EXE_BASE, RomFS, gu_arc, gmd   # noqa: E402
sys.path.insert(0, os.path.join(ROOT, 'monsters', '4u', 'oroshi_kirin', 'tools'))
import gear_weapons_em011_01 as OKW                 # noqa: E402  (upgrade_row, sound_set_4u, kire_near)
sys.path.insert(0, os.path.join(ROOT, 'monsters', '4u', 'monoblos', 'tools'))
sys.path.insert(0, os.path.join(ROOT, 'monsters', '4u', 'desert_seltas', 'tools'))
import items_em007_01, items_seltas                 # noqa: E402

NAME = 'white_monoblos'
STATUS = {}
SUBSTITUTES = {'Ceanataur Terraclaw': 'Ceanataur Hardclaw', 'I.Lagi D-Shocker': 'Deathly Shocker',
               'I.Lagi Hardhorn': 'Lagia Hardhorn', 'Fine G.Plesioth Fin': 'Plesioth Grandfin',
               'G.Plesioth Shard': 'Hyper Plesioth Shard'}
# GU NN, GU stand-in ID, 4U parent (not built), 4U IDs, first_upgrade
LINES = [(0, 124, 165, (166,), True),        # Enforcer's Axe
         (2, 36, 169, (170,), True),         # The Great Divider
         (3, 115, 131, (134, 135), True),    # Ceramic Blos Lance .. White Catastrophe
         (4, 97, 118, (119,), True),         # Monodevilblaster
         (7, 81, 127, (130, 131), True),     # White Mantis .. Weiss Crescent
         (9, 22, 129, (130,), True),         # Eutaxy Whitebolt
         (9, 103, 177, (178,), True)]        # Sea Abyss
LEFT_GU_NAME = [(9, 205), (10, 189), (11, 211)]   # GU has a weapon of that name (asserted)
LEFT_OTHER = [(0, 206)]                            # Frostsword: the oroshi_kirin package's
STANDIN_OF = {(0, 124): 'Quarrel Hornsword', (2, 36): 'Ceanataur Head Axe', (3, 115): 'Diablos Lance',
              (4, 97): 'Dual Threat', (7, 81): 'Centenarian Dagger', (9, 22): 'Lagia Burst',
              (9, 103): 'Diablos Gunlance'}
SRQR_MODEL = {}
PWL_FIX = []
MODEL_OF_OTHER = {(4, 62)}               # Monoblos' HBG model: his arc (monsters/4u/monoblos), not built here
LANGS_GU = ('eng', 'fre', 'ger', 'ita', 'spa')
OUR_4U = set(items_em007_05.ITEMS_4U)


def names_4u(t4, nn):
    key = weapons4u.CLASS_INFO[nn][1]
    return t4.get(key + 'Name') or t4.get(key + 'name')


def check_lines(exe):
    """the built weapons + the left-out ones are every 4U weapon whose recipes hold his materials; each line follows
    the upgrade table; the parent's child is the line's first weapon"""
    found, create = set(), {}
    for a in range(weapons4u.CREATE_4U[0], weapons4u.CREATE_4U[1], 24):
        ty, k = struct.unpack_from('<HH', exe, a + 4 - EXE_BASE)
        create[(ty, k)] = struct.unpack_from('<8H', exe, a + 8 - EXE_BASE)[0::2]
    t4 = gear4u.text4u('eng')
    for nn, (short, key, ptab, ctype) in sorted(weapons4u.CLASS_INFO.items()):
        for i in range(1, len(names_4u(t4, nn))):
            if nn == 13:
                items = struct.unpack_from('<6H', exe, weapons4u.IG_UPGRADE_4U + 12 * i - EXE_BASE)[2::2]
            else:
                items = OKW.upgrade_row(exe, nn, i)[0][0::2]
            if (set(items) | set(create.get((ctype, i), ()))) & OUR_4U: found.add((nn, i))
    want = sorted({(nn, i) for nn, sid, parent, ids4u, _ in LINES for i in ids4u} | set(LEFT_GU_NAME) | set(LEFT_OTHER))
    assert sorted(found) == want, ('4U weapons with his materials changed', sorted(found))
    for nn, sid, parent, ids4u, first_upgrade in LINES:
        assert ids4u[0] in OKW.upgrade_row(exe, nn, parent)[1], (nn, parent, ids4u[0])
        for a, b in zip(ids4u, ids4u[1:]):
            assert b in OKW.upgrade_row(exe, nn, a)[1], (nn, a, b)
        assert first_upgrade and (weapons4u.CLASS_INFO[nn][3], ids4u[0]) not in create, (nn, ids4u[0])


def check_pwl(R, exe):
    """every model's GU motion set has its gNN arc; no GU model / snd arc and no GU weapon at our numbers"""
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
    return ours


def check_names(R, exe):
    """no built 4U name is a GU weapon name of its class (any language), each LEFT_GU_NAME one is (English); the
    stand-in carries STANDIN_OF"""
    for lang in LANGS_GU:
        lres = gu_arc(R.read('/nativeNX/%s/arc/resident_%s.arc' % (lang, lang)))
        t4 = gear4u.text4u(lang)
        gun = {}
        for nn in {l[0] for l in LINES} | {l[0] for l in LEFT_GU_NAME}:
            g = gmd(lres['%s\\table\\weapon%02dMsgData_%s' % (lang, nn, lang)])
            gun[nn] = (g, {g[6 * i + j] for i in range(len(g) // 6) for j in (0, 2, 4)})
        for nn, sid, parent, ids4u, _ in LINES:
            g, gn = gun[nn]
            clash = [names_4u(t4, nn)[i] for i in ids4u if names_4u(t4, nn)[i] in gn]
            assert not clash, ('a weapon name GU has too', lang, nn, clash)
            if lang == 'eng':
                assert STANDIN_OF[(nn, sid)] in (g[6 * sid], g[6 * sid + 2], g[6 * sid + 4]), (nn, sid, g[6 * sid])
        if lang == 'eng':
            for nn, i in LEFT_GU_NAME:
                assert names_4u(t4, nn)[i] in gun[nn][1], ('left out, but GU has no weapon of that name', nn, i)


def spec(R, exe):
    check_lines(exe)
    check_names(R, exe)
    res = gu_arc(R.read('/nativeNX/loc/arc/resident.arc'))
    lres = gu_arc(R.read('/nativeNX/eng/arc/resident_eng.arc'))
    t4 = gear4u.text4u('eng')
    classes, kire = [], []
    for nn, sid, parent, ids4u, first_upgrade in LINES:
        ws = [weapons4u.weapon_4u(exe, nn, weapons4u.CLASS_INFO[nn][2], i) for i in ids4u]
        for w in ws:
            if (nn, w['model']) in MODEL_OF_OTHER: continue
            assert OKW.sound_set_4u(nn, w['model']) == w['model'], (nn, w['model'])
        c = dict(nn=nn, standin=sid, ids4u=ids4u, first_upgrade=first_upgrade)
        c['raw_scale'], c['elem_scale'] = weapons4u.gu_scale(nn, res, lres, t4, exe)
        print('scale %-6s raw x %.3f, element x %.3f' % (weapons4u.CLASS_INFO[nn][0], c['raw_scale'], c['elem_scale']))
        classes.append(c)
        for w in ws:
            if 'sharp' in w and w['sharp'] not in kire: kire.append(w['sharp'])
    mats = [items_em007_05.materials(R, exe), items_em007_01.materials(R, exe)]
    mats += [items_seltas.materials(n, R, exe) for n in items_seltas.ENTRIES]
    return dict(name=NAME, materials=mats, classes=classes, status=STATUS, kire_4u=kire, kire_reuse=True,
                kire_near=OKW.kire_near(exe, res, kire), pwl_fix=PWL_FIX, substitutes=SUBSTITUTES)


def main():
    R = RomFS(gear4u.GU_ROMFS)
    exe = open(EXE, 'rb').read()
    models = check_pwl(R, exe)
    print('models', sorted(models), '(of another package: %s)' % sorted(MODEL_OF_OTHER & models))
    s = spec(R, exe)
    exact = []
    tables, texts, hooks, summary, log, kire = weapons4u.build(s, exact)
    secs, hk = weapons4u.sections(tables, texts, hooks, s['pwl_fix'], exact)
    have = set(open(weapons4u.OUT_HOOKS, encoding='utf-8').read().split())
    missing = [l for l in hk.splitlines() if not set(l.split()) <= have]
    weapons4u.show(summary, log, kire, tables, hooks, s['status'])
    print('sharpness rows nearest the 4U entries %s' % s['kire_near'])
    for nn, wid, level, row, slash in exact:
        print('own sharpness w%02d %3d Lv%d: 4U %s, GU row %d the fallback' % (nn, wid, level, slash, row))
    for short, i, name, b, r, mats, k in summary:
        if 'mElement' in b:
            print('element %-6s %3d %-24s %d:%d' % (short, i, name, b['mElement'], r['mElementValue'] * 10))
    print('hooks missing from module/gear_hooks.txt:', missing or 'none')
    if sys.argv[1:] == ['show']:
        return
    assert not missing, 'module/gear_hooks.txt lacks %s: run tools/weapons4u.write_hooks' % missing
    for sec in secs: print('wrote', portdata.write_section(NAME, sec, 'weapons'))


if __name__ == '__main__':
    main()
