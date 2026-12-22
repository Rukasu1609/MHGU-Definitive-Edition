"""gear_weapons_em092.py : the 39 Dah'ren Mohran weapons (4U's 11 lines of its materials in 8 classes) as records
appended to GU's loaded weapon tables -> data file sections TBLA / TXTA / KIRX of the dahren_mohran entry
(gen/*-weapons.sec, tools/portdata.py; read by module/gear.c). Tables, 4U records and the rules every monster shares:
tools/weapons4u.py; this file: Dah'ren Mohran's inputs (as Rusted Kushala Daora's gear_weapons_em024_01.py and Azure
Rathalos' gear_weapons_em002_01.py, whose two lines in a class it follows). Facts: C = read in code / data, S = strong,
G = guess.

  gear_weapons_em092.py          write the sections (and check module/gear_hooks.txt holds the weapon class hooks)
  gear_weapons_em092.py show     print the per-weapon summary, the tables and the hooks; write nothing

Lines (C, 4U v1.1 exe, 2026-12-10: every 4U weapon whose create or upgrade recipe holds its materials 650..659, 879,
1493..1497, along the upgrade table's child IDs). Each is created from its own 4U create recipe (no parent: standalone
lines, no GU weapon record touched), every later one an upgrade of the previous one:
  SnS    Poise -> Ame-no-habakiri -> Orochi -> Yaegaki              (101 102 215 216, model 59)
  SnS    EX Poise -> EX Ame-no-habakiri                             (110 111, model 66; the class's second line)
  Hammer Eminence -> Kushinada -> Fugaku -> Nadeshiko               (104 105 206 207, model 13)
  HBG    Peerless -> Masterless -> Arahabaki -> Utsurowazaru -> Eigoh   (44 45 46 120 121, model 18)
  LS     Arbiter -> Susano-o -> Nenekirimaru -> Onamuchi            (74 75 180 181, model 6)
  LS     EX Arbiter -> EX Susano-o                                  (91 92, model 51; second line)
  SA     Rupture -> Izanagi -> Futara -> Yamatsumi                  (68 69 163 164, model 4)
  SA     EX Rupture -> EX Izanagi                                   (85 86, model 49; second line)
  GL     Brilliance -> Amaterasu -> Iwato -> Amatsuhiko             (87 88 185 186, model 11)
  Bow    Supplication -> Tsukuyomi -> Amenokago -> Tamanoya         (71 72 160 161, model 11)
  CB     Permanence -> Izanami -> Kyusen -> Watatsumi               (29 30 71 72, model 6; 4U Watatsumi has a second
         parent, CB 109 Elite Blade, not ported)
Left out (listed for review):
  - 4U create recipes with its Dah'renstone that GU ships itself (same name, same model number, C): GS 225 Black Belt
    Blade (GU GS 93, model 127), SnS 229 Black Belt Sword (GU SnS 88, model 129), Hammer 226 Black Belt Hammer (GU
    Hammer 95, model 126), LS 203 Chainslaughter (GU LS 6, model 117). Additions only: GU's own weapons stay as shipped.
  - Other monsters' 4U lines with one Dah'ren material in an upgrade recipe (their GU twins keep GU's recipes): GS
    Plesioth Watercutter+, Lance Twistcrawl+ / Stream Spear / Undertaker / Caduceus, HBG Pressurized Plaser+ /
    Monodevilcaster+, LS Coiled Nail+ / Barbarian "Sharq", SA Notched Doom+, Bow Golden Ray, DB Dual Dragon Ultimus+ /
    Plesioth Machetes, IG Medusa Mirror / Cannibal Happa, CB Heroic Deceadeus.
Data: affinity, defense, slots, rarity, price, bowgun ammo, phials, shelling = the 4U records'. Raw and element = the 4U
records' on GU's balance (weapons4u.gu_scale), the rule of the other ports, a DEVIATION from 4U, wanted. Sharpness:
entries GU holds take its row; an HR entry ending below 450 takes GU's row of the same index where that row equals it
up to its end; the others keep their 4U row in KIRX, mKireType the nearest GU row as the fallback (Azure's kire_near).
Stand-ins (records copied, then every 4U field set; G, GU has no Dah'ren Mohran): GU Lao-Shan Lung's weapon of the class
(the donor, GU's siege elder; C: the GU weapons whose recipes hold Lao-Shan items): SnS 79, Hammer 113, HBG 89, LS 110,
SA 94, Bow 89, CB 68; GL: GU has no Lao-Shan gunlance, Gogmazios' / Dalamadur's stand-in GL 60 (Akantor Gunlance). Kept
from them (logged): the HBG's ammo slot 32, the bow's arc shot (not in the 4U record).
Recipe items: its own, GU's by English name, the other ports' appended items (OTHER_PORTS: Stygian Zinogre's
S.Zinogre Umbrage, Dalamadur's Skyblade Gem; the project's rule 2026-11-29: the ported monsters count), else
SUBSTITUTES (G, for review).
Models (C): 4U's numbers (allocations.toml weapon_models, free in GU: check_pwl), arcs tools/weapon4u2gu.py (build.py
weapons). Sounds (C, sound_set_4u): SnS 066's 4U arc holds set 014, which GU does not ship: converted under its own
model number 066 (Capcom's way on 78 of its 579 pairs, tools/wsnd4u2gu.py); LS 051 and SA 049 hold sets 006 / 004 =
the main lines' own sets, converted once (SRQR_MODEL, Dalamadur's rule: one snd arc per set).
"""
import os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/dahren_mohran
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
sys.path.insert(0, HERE)
import paths
sys.path.insert(0, paths.GU_PY)
import arcpack, gear4u, importlib, items_em092, portdata, weapons4u   # noqa: E402
from gear4u import EXE, EXE_BASE, RomFS, gu_arc, gmd   # noqa: E402

NAME = 'dahren_mohran'
STATUS = {}                              # filled where a 4U status shows up (weapons4u stops on an unknown one)
# recipe items GU lacks (G, for review): the 4U honours -> GU's Hero's Seal (Dalamadur's rule for Conqueror's Seal G;
# its items_em090.py maps Conqueror's Seal the same way), Silver Guild Ticket (4U rarity 5, between Bronze 4 and Gold 6)
# -> GU's Bronze Guild Ticket (GU rarity 6, the nearest of GU's two tickets; Gold is 8)
SUBSTITUTES = {"Conqueror's Seal": "Hero's Seal", "Conqueror's Seal G": "Hero's Seal",
               'Silver Guild Ticket': 'Bronze Guild Ticket'}
# the other ports whose appended materials 4U's recipes name (their data files ship with the core, installed or not)
OTHER_PORTS = (('stygian_zinogre', 'items_em057_01'), ('dalamadur', 'items_em090'))
# GU NN, GU stand-in ID, 4U parent (None: created), 4U IDs (first weapon, then each upgrade of the previous one), first
# weapon forged from its 4U upgrade recipe
LINES = [(1, 79, None, (101, 102, 215, 216), False),       # Poise .. Yaegaki
         (1, 79, None, (110, 111), False),                 # EX Poise .. EX Ame-no-habakiri
         (2, 113, None, (104, 105, 206, 207), False),      # Eminence .. Nadeshiko
         (4, 89, None, (44, 45, 46, 120, 121), False),     # Peerless .. Eigoh
         (7, 110, None, (74, 75, 180, 181), False),        # Arbiter .. Onamuchi
         (7, 110, None, (91, 92), False),                  # EX Arbiter .. EX Susano-o
         (8, 94, None, (68, 69, 163, 164), False),         # Rupture .. Yamatsumi
         (8, 94, None, (85, 86), False),                   # EX Rupture .. EX Izanagi
         (9, 60, None, (87, 88, 185, 186), False),         # Brilliance .. Amatsuhiko
         (10, 89, None, (71, 72, 160, 161), False),        # Supplication .. Tamanoya
         (14, 68, None, (29, 30, 71, 72), False)]          # Permanence .. Watatsumi
# the GU first-level name the stand-in carries (checked)
STANDIN_OF = {1: 'Dragonseal Sword', 2: 'Dragon Destroyer', 4: 'Lao-Shan Lung Cannon', 7: 'Burning Dragonsword',
              8: 'Dragon Ripper', 9: 'Akantor Gunlance', 10: 'Kingdomfall', 14: 'Vermilion Veil'}
OTHER_CHILDREN = {}                      # its weapons have no other 4U children (checked in spec())
BOW = dict(kyoku=None)                   # the bow's arc shot: the stand-in's (not in the 4U record)
# sound set per model where the 4U arc holds another model's set that this package converts itself (C, sound_set_4u)
SRQR_MODEL = {(7, 51): 6, (8, 49): 4}
LABEL_4U = {}                            # (GU class, 4U ID) -> label after its names (check_names: no clash)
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


def models(exe):
    """{(class, model)} of its weapons"""
    return {(nn, weapons4u.weapon_4u(exe, nn, weapons4u.CLASS_INFO[nn][2], i)['model'])
            for nn, sid, parent, ids4u, _ in LINES for i in ids4u}


def check_pwl(R, exe):
    """every model's GU motion set (pl_wNN record at the model number) has its gNN arc, no GU model arc / snd arc exists
    at our numbers, no GU weapon uses the model, every model is allocations.toml's, and every SRQR_MODEL set is one of
    the sets this package converts"""
    res = gu_arc(R.read('/nativeNX/loc/arc/resident.arc'))
    ours = models(exe)
    sys.path.insert(0, os.path.join(ROOT, 'tools'))
    import alloc
    wm = alloc.monster(NAME).get('weapon_models', {})
    assert sorted(ours) == sorted((int(k[1:]), v) for k, v in wm.items()), ('allocations.toml weapon_models', ours)
    for nn, m in sorted(ours):
        pwl = res['weapon\\w%02d\\pwl\\pl_w%02d' % (nn, nn)]
        assert m < struct.unpack_from('<I', pwl, 4)[0], (nn, m)
        g = struct.unpack_from('<I', pwl, 8 + 16 * m)[0]
        assert '/nativeNX/arc/weapon/w%02d/g%02d.arc' % (nn, g) in R.files, (nn, m, g)
        assert '/nativeNX/arc/weapon/w%02d/%03d.arc' % (nn, m) not in R.files, (nn, m)
        assert '/nativeNX/arc/weapon/w%02d/snd/%03d.arc' % (nn, m) not in R.files, (nn, m)
        n, rows = weapons4u.table(res['table\\weapon%02dBaseData' % nn], weapons4u.base_layout(nn))
        assert not [r['mIndex'] for r in rows if r['mModelID'] == m], (nn, m, 'a GU weapon uses the model')
    snd = set(sound_arcs(exe))
    for (nn, m), s in SRQR_MODEL.items():
        assert (nn, s) in snd and (nn, m) in ours, (nn, m, s)


def sound_arcs(exe):
    """[(class, model)] whose 4U arc build.py step weapons converts (tools/wsnd4u2gu.py, under the model's number)"""
    return sorted(k for k in models(exe) if k not in SRQR_MODEL)


def weapon_arcs():
    """build.py's WEAPONS: (class 'NN', 4U arc prefix, models, own sound sets), read from the 4U records, one entry per
    class"""
    exe = open(EXE, 'rb').read()
    snd = set(sound_arcs(exe))
    out = []
    for nn in sorted({l[0] for l in LINES}):
        ms = sorted(m for c, m in models(exe) if c == nn)
        out.append(('%02d' % nn, os.path.basename(arc_4u(nn, ms[0]))[3:-7], tuple('%03d' % m for m in ms),
                    tuple('%03d' % m for m in ms if (nn, m) in snd)))
    return tuple(out)


def check_names(R, exe):
    """no 4U name of its weapons is a GU weapon name of the same class (any of its three level names, MsgData 6 i + 0 /
    2 / 4), in any language, unless LABEL_4U labels it; the stand-in carries STANDIN_OF"""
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
            if lang == 'eng':
                assert g[6 * sid] == STANDIN_OF[nn], (nn, sid, g[6 * sid])


def label_4u(text):
    """weapons4u's MsgData strings of a class with LABEL_4U after the names of the weapons it names (Azure's)"""
    table, entry, strs = text
    m = re.fullmatch(r'weapon(\d\d)MsgData', table)
    if not m: return text
    nn = int(m.group(1))
    ids = sum((ids for c, sid, parent, ids, _ in LINES if c == nn), ())    # every line of the class, in order
    if not any((nn, i) in LABEL_4U for i in ids): return text
    assert all(len(ss) == 6 * len(ids) for ss in strs), (table, [len(ss) for ss in strs])
    return table, entry, [[s + LABEL_4U.get((nn, ids[k // 6]), '') if k % 2 == 0 and s != 'DUMMY' else s for k, s in enumerate(ss)]
                          for ss in strs]


def other_materials(R, exe):
    """the OTHER_PORTS' Materials (their items tools, by path)"""
    out = []
    for pkg, mod in OTHER_PORTS:
        sys.path.insert(0, os.path.join(paths.monster(pkg), 'tools'))
        out.append(importlib.import_module(mod).materials(R, exe))
    return out


def kire_near(exe, res, kire4):
    """{4U sharpness entry: GU row} for the entries GU has no equal row of (Azure Rathalos' kire_near): an HR entry that
    ends below 450 takes GU's row of the same index where that row equals it up to its end, else the least sum of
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
        assert parent is None
        for a, b in zip(ids4u, ids4u[1:] + (None,)):     # the line follows the upgrade table
            want = ([b] if b else []) + list(OTHER_CHILDREN.get((nn, a), ()))
            assert sorted(children_4u(exe, nn, a)) == sorted(want), (nn, a, children_4u(exe, nn, a), want)
        ws = [weapons4u.weapon_4u(exe, nn, ptab, i) for i in ids4u]
        for w in ws:                                     # each 4U arc's sound set: its own model's, or SRQR_MODEL's
            s4 = sound_set_4u(nn, w['model'])
            assert s4 == SRQR_MODEL.get((nn, w['model']), s4), (nn, w['model'], s4)
        srqr = {SRQR_MODEL.get((nn, w['model']), w['model']) for w in ws}
        c = dict(nn=nn, standin=sid, ids4u=ids4u, first_upgrade=first_upgrade)
        if len(srqr) == 1 and srqr != {ws[0]['model']}: c['srqr'] = srqr.pop()   # one set for the whole line
        c['raw_scale'], c['elem_scale'] = weapons4u.gu_scale(nn, res, lres, t4, exe)
        if nn == 10: c['bow'] = BOW
        print('scale %-6s raw x %.3f, element x %.3f' % (weapons4u.CLASS_INFO[nn][0], c['raw_scale'], c['elem_scale']))
        classes.append(c)
        for w in ws:
            if 'sharp' in w and w['sharp'] not in kire: kire.append(w['sharp'])
    return dict(name=NAME, materials=[items_em092.materials(R, exe)] + other_materials(R, exe), classes=classes,
                status=STATUS, kire_4u=kire, kire_reuse=True, kire_near=kire_near(exe, res, kire), pwl_fix=PWL_FIX,
                substitutes=SUBSTITUTES)


def main():
    R = RomFS(gear4u.GU_ROMFS)
    exe = open(EXE, 'rb').read()
    check_pwl(R, exe)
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
