"""gear_palico.py : 4U's Palico gear of Monoblos, Gogmazios and Dalamadur -> the palico_gear entry's data file sections
(allocations.toml [[shared]] palico_gear, the palico package's third entry): TBLA of GU's otArmorData / otWeaponData
(resident.arc) and otArmorCreate / otWeaponCreate (blacksmith.arc), TXTA of otArmorData / otWeaponData, in
shared/4u/palico/gen/palico_gear/ (data file palico_gear.bin, tools/portdata.py; module/gear.c appends them).
  gear_palico.py          write the sections
  gear_palico.py show     print the records only

GU (notes/palico-gear.md): a set is one otArmorData record (head and body), one otArmorCreate row (both recipes) and
four strings (head name, body name, head description, body description); a weapon is one otWeaponData record, one
otWeaponCreate row and two strings. 4U (v1.1 exe): body records 0xf59a00 and helm records 0xf5a4e0 (16 B), weapon
records 0xf58c04 (20 B), recipes 0xf5b158 helm / 0xf5c088 body / 0xf5d018 weapon (24 B), texts core_common
Ot<Helm|Armor|Weapon><Name|Exp>, all by the piece's 4U ID.
Rules (the maintainer's decisions, 2026-12-14):
- IDs in 4U order after GU's (sets Spartan, Olympian, Monoblos S, Gog; their weapons the same), sort = ID.
- Each record starts from its pair's (PAIRS): GU's set or weapon of a monster both games have at the piece's rank.
- Stats: 4U value x GU / 4U of the pair (defense per part, attack), capped at GU's highest of the rank (over the records
  whose recipe holds that tier's scraps); boomerang attack = attack x the pair's boomerang / attack. Resistances,
  affinity (melee and boomerang), element, cut / blunt and the weapon's +20 / +21 bytes are 4U's.
- Model and sound bank: the 4U model number (GU keeps 4U's numbers; 63, 92 and 94 are free in GU).
- Recipes: 4U's items and counts, each scrap at GU's tier of the 4U rank (High Rank '+', G Heavy).
- Unlock (create +4 = 2): the set's scrap and two of the monster's materials of the rank, as GU's monster sets
  (UNLOCK: the kinds GU picks, scale and carapace).
- Rarity, price, sharpness, colours, sound type and GU's other fields: the pair's.
"""
import os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import paths
sys.path.insert(0, paths.GU_PY)
import importlib, alloc, items4u, portdata, weapons4u
from build_assets import arc as gu_arc, gmd
from gear4u import gu_item_names
from romfs import RomFS

NAME = 'palico_gear'
B = items4u.EXE_BASE
BODY_4U, HELM_4U, WEAPON_4U = 0xf59a00, 0xf5a4e0, 0xf58c04
RECIPE_4U = {'helm': 0xf5b158, 'body': 0xf5c088, 'weapon': 0xf5d018}
ARMOR_REC, WEAPON_REC, CREATE_REC = 33, 31, 36
# 4U pieces (helm, body, weapon IDs), rank, owner (scrap family, materials), pair (4U set / weapon -> GU's)
SETS = [dict(helm=57, body=57, weapon=65, rank='HR', owner='dalamadur', pair='akantor'),      # Spartan, Kitty Cornerer
        dict(helm=127, body=130, weapon=142, rank='G', owner='dalamadur', pair='akantor'),    # Olympian, King Catpetter
        dict(helm=141, body=144, weapon=153, rank='G', owner='monoblos', pair='diablos'),     # Monoblos S, Lance S
        dict(helm=143, body=146, weapon=155, rank='G', owner='gogmazios', pair='akantor')]    # Gog Burden / Prison S
# (pair, rank) -> 4U helm, body, weapon of the pair; GU set (by its head's name) and weapon at that rank
PAIRS = {('akantor', 'HR'): ('F Akantor Visage', 'F Akantor Facade', 'F Akantor Sword', 'F Akantor Visage',
                             'F Akantor Sword'),
         ('akantor', 'G'): ('F Akantor Visage S', 'F Akantor Facade S', 'F Akantor Sword S', 'F Akantor Visage X',
                            'F Akantor Sword X'),
         ('diablos', 'G'): ('F Diablos Helm S', 'F Diablos Mail S', 'F Diablos Hammer S', 'F Diablos Helm X',
                            'F Diablos Hammer X')}
TIER = {'HR': '+', 'G': 'H'}
GENERIC = {('Handsome Scrap', '+'): 'Handsome Scrap+', ('Handsome Scrap', 'H'): 'Heavy Handsome Scrap',
           ('Humble Scrap', '+'): 'Humble Scrap+', ('Humble Scrap', 'H'): 'Heavy Humble Scrap'}
UNLOCK = {('dalamadur', 'HR'): ('Dalamadur Steel', 'Dalamadur Pectus'),
          ('dalamadur', 'G'): ('Dalamadur Steel+', 'Dalamadur Pectus+'),
          ('monoblos', 'G'): ('Monoblos Cortex', 'Monoblos Chine'),
          ('gogmazios', 'G'): ('Gogmazios Battlement', 'Gogmazios Fortress')}
MATERIALS = {'dalamadur': ('dalamadur', 'items_em090'), 'monoblos': ('monoblos', 'items_em007_01'),
             'gogmazios': ('gogmazios', 'items_em089')}


def armor_4u(exe, table, k):
    r = exe[table - B + 16 * k:][:16]
    return dict(model=struct.unpack_from('<H', r, 0)[0], res=list(struct.unpack_from('<5b', r, 2)), defense=r[8])


def weapon_4u(exe, k):
    r = exe[WEAPON_4U - B + 20 * k:][:20]
    return dict(model=struct.unpack_from('<H', r, 0)[0], cut=r[2], element=r[3],
                attack=struct.unpack_from('<H', r, 4)[0], affinity=struct.unpack_from('<h', r, 8)[0],
                element_value=struct.unpack_from('<H', r, 10)[0], b12=r[12], b13=r[13])


def recipe_4u(exe, part, k):
    """[(4U item ID, count)] of piece k"""
    a = RECIPE_4U[part]
    while True:
        r = struct.unpack_from('<HH8HHH', exe, a - B)
        assert r[0] != 255, (part, k)
        if r[1] == k:
            return [(r[2 + 2 * j], r[3 + 2 * j]) for j in range(4) if r[2 + 2 * j]]
        a += 24


def records(d, size):
    return [bytearray(d[8 + size * k: 8 + size * (k + 1)]) for k in range(struct.unpack_from('<I', d, 4)[0])]


def main():
    R = RomFS(paths.GU_ROMFS)
    exe = open(items4u.EXE, 'rb').read()
    res = gu_arc(R.read('/nativeNX/loc/arc/resident.arc'))
    bs = gu_arc(R.read('/nativeNX/arc/facility/blacksmith.arc'))
    eng = gu_arc(R.read('/nativeNX/eng/arc/resident_eng.arc'))
    oa, ow = res['table\\otArmorData'], res['table\\otWeaponData']
    ac, wc = bs['table\\otArmorCreate'], bs['table\\otWeaponCreate']
    armors, weapons = records(oa, ARMOR_REC), records(ow, WEAPON_REC)
    acre, wcre = records(ac, CREATE_REC), records(wc, CREATE_REC)
    at = gmd(eng['eng\\table\\otArmorData_eng'])
    wt = gmd(eng['eng\\table\\otWeaponData_eng'])
    assert len(at) == 4 * len(armors) and len(wt) == 2 * len(weapons), 'GU Palico text counts'
    set_id = {at[4 * k]: k for k in range(len(armors))}
    weapon_id = {wt[2 * k]: k for k in range(len(weapons))}
    mats = {}
    for owner, (pkg, mod) in MATERIALS.items():
        sys.path.insert(0, os.path.join(paths.monster(pkg), 'tools'))
        m = importlib.import_module(mod)
        mats[owner] = m.materials(R, exe) if hasattr(m, 'materials') else m.MATERIALS
    names = gu_item_names(R, list(mats.values()))
    items_eng = gmd(eng['eng\\table\\itemData_eng'])
    name4 = items4u.msg4u('eng')['itemName']

    # caps: GU's highest of a rank over the records whose create row holds that tier's scraps
    def tier_of(row):
        nm = [items_eng[2 * struct.unpack_from('<H', row, 12 + 4 * j)[0]] for j in range(6)]
        return 'G' if any(n.startswith(('Hvy', 'Heavy')) and 'Scrap' in n for n in nm) else \
            'HR' if any(n.endswith('Scrap+') for n in nm) else None
    cap = {}
    for rank in ('HR', 'G'):
        sets = [struct.unpack_from('<I', r, 0)[0] for r in acre if tier_of(r) == rank]
        wps = [struct.unpack_from('<I', r, 0)[0] for r in wcre if tier_of(r) == rank]
        cap[rank] = (max(struct.unpack_from('<H', armors[k], 14)[0] for k in sets),
                     max(struct.unpack_from('<H', armors[k], 21)[0] for k in sets),
                     max(struct.unpack_from('<H', weapons[k], 10)[0] for k in wps))

    helm_n, body_n, wpn_n = (items4u.msg4u('eng')[k] for k in ('OtHelmName', 'OtArmorName', 'OtWeaponName'))
    first = dict(set=len(armors), weapon=len(weapons), acre=len(acre), wcre=len(wcre))
    a = alloc.data_entry(NAME)['append']
    assert [a.get(k) for k in ('ot_armor', 'ot_weapon', 'ot_armor_create', 'ot_weapon_create')] == [len(SETS)] * 4, \
        'allocations.toml palico_gear append != the %d sets' % len(SETS)
    for k in ('ot_armor', 'ot_weapon', 'ot_armor_create', 'ot_weapon_create'):
        assert alloc.offset(NAME, k) == 0, 'another entry appends %s before palico_gear: IDs would move' % k
    out_a, out_w, out_ac, out_wc, log = b'', b'', b'', b'', []
    for n, s in enumerate(SETS):
        rank, tier, owner = s['rank'], TIER[s['rank']], s['owner']
        ph, pb, pw, pgs, pgw = PAIRS[s['pair'], rank]
        gs, gw = set_id[pgs], weapon_id[pgw]
        h4, b4, w4 = armor_4u(exe, HELM_4U, s['helm']), armor_4u(exe, BODY_4U, s['body']), weapon_4u(exe, s['weapon'])
        ph4, pb4 = armor_4u(exe, HELM_4U, helm_n.index(ph)), armor_4u(exe, BODY_4U, body_n.index(pb))
        pw4 = weapon_4u(exe, wpn_n.index(pw))
        assert h4['model'] == b4['model'] == w4['model'], s
        assert w4['element'] == 0 and w4['element_value'] == 0, 'a 4U element: map it to GU element IDs'
        c = cap[rank]
        sid, wid = first['set'] + n, first['weapon'] + n

        r = bytearray(armors[gs])                               # the set
        hd = min(round(h4['defense'] * struct.unpack_from('<H', r, 14)[0] / ph4['defense']), c[0])
        bd = min(round(b4['defense'] * struct.unpack_from('<H', r, 21)[0] / pb4['defense']), c[1])
        struct.pack_into('<IH', r, 0, sid, sid)
        r[6] = h4['model']
        struct.pack_into('<H5b', r, 14, hd, *h4['res'])
        struct.pack_into('<H5b', r, 21, bd, *b4['res'])
        out_a += r

        w = bytearray(weapons[gw])                              # the weapon
        g_atk, g_boom = struct.unpack_from('<H', w, 10)[0], struct.unpack_from('<H', w, 15)[0]
        atk = min(round(w4['attack'] * g_atk / pw4['attack']), c[2])
        struct.pack_into('<IH', w, 0, wid, w4['model'])
        w[6], w[8], w[13], w[18] = 1 - w4['cut'], 0, 0, 0       # GU 0 = cut (4U 1)
        struct.pack_into('<Hb', w, 10, atk, w4['affinity'])
        struct.pack_into('<Hb', w, 15, round(atk * g_boom / g_atk), w4['affinity'])
        w[20], w[21] = w4['b12'], w4['b13']
        struct.pack_into('<H', w, 23, wid)
        w[29] = w4['model']
        out_w += w

        fam = weapons4u.scrap_family(owner)
        scrap = names[fam[tier]] if isinstance(fam[tier], str) else fam[tier]
        def gu_recipe(part, k):
            out = []
            for i4, cnt in recipe_4u(exe, part, k):
                nm = name4[i4]
                base = nm[:-1] if nm.endswith('+') else nm
                own = base in ('Dalamadur Scrap', 'Monoblos Scrap', 'Gogmazios Scrap')
                gu = scrap if own else names[GENERIC[base, tier]]
                out.append((gu, cnt))
            assert len(out) <= 3, (part, k, out)
            return out + [(0, 0)] * (3 - len(out))
        unlock = [scrap] + [mats[owner].gu_item(name4.index(x)) for x in UNLOCK[owner, rank]]
        for rows, base, ident, parts in ((acre, gs, sid, (('helm', s['helm']), ('body', s['body']))),
                                         (wcre, gw, wid, (('weapon', s['weapon']),))):
            tpl = next(x for x in rows if struct.unpack_from('<I', x, 0)[0] == base)
            row = bytearray(tpl)
            struct.pack_into('<IHHHH', row, 0, ident, 2, *unlock)
            for j, (part, k) in enumerate(parts):
                for i, (item, cnt) in enumerate(gu_recipe(part, k)):
                    struct.pack_into('<HH', row, 12 + 12 * j + 4 * i, item, cnt)
            if len(parts) == 1:
                row[24:36] = bytes(12)
            if rows is acre: out_ac += row
            else: out_wc += row
        log.append('set %d %s / %s: model %d, defense %d / %d (pair %s %s), res %s / %s; weapon %d %s: attack %d, '
                   'boomerang %d, affinity %d, %s; scrap %d' % (
                       sid, helm_n[s['helm']], body_n[s['body']], h4['model'], hd, bd, s['pair'], rank, h4['res'],
                       b4['res'], wid, wpn_n[s['weapon']], atk, round(atk * g_boom / g_atk), w4['affinity'],
                       'cut' if w4['cut'] else 'blunt', scrap))

    for l in log: print(l)
    print('caps (head, body, attack):', cap)
    if sys.argv[1:] == ['show']:
        return
    cls = lambda name, ver: (lambda c: (c['alloc'], c['free'], c['ctor'], c['parse'], c['size']))(
        weapons4u.gu_class(name, ver))
    ca, cw, cc = (cls('rOtArmorData', oa[:4]), cls('rOtWeaponData', ow[:4]), cls('rOtEquipCreate', ac[:4]))
    assert ac[:4] == wc[:4]
    tbla = portdata.tbla([
        dict(path='table\\otArmorData', cls=ca, rec_bytes=ARMOR_REC, base=first['set'], records=out_a),
        dict(path='table\\otWeaponData', cls=cw, rec_bytes=WEAPON_REC, base=first['weapon'], records=out_w),
        dict(path='table\\otArmorCreate', cls=cc, rec_bytes=CREATE_REC, base=first['acre'], records=out_ac),
        dict(path='table\\otWeaponCreate', cls=cc, rec_bytes=CREATE_REC, base=first['wcre'], records=out_wc)])
    sa, sw = [], []
    for lang in items4u.LANGS:
        m = items4u.msg4u(lang)
        t = lambda key, k: items4u.gu_text(m[key][k])
        sa.append([x for s in SETS for x in (t('OtHelmName', s['helm']), t('OtArmorName', s['body']),
                                              t('OtHelmExp', s['helm']), t('OtArmorExp', s['body']))])
        sw.append([x for s in SETS for x in (t('OtWeaponName', s['weapon']), t('OtWeaponExp', s['weapon']))])
    txta = portdata.txta([('otArmorData', 4 * first['set'], sa), ('otWeaponData', 2 * first['weapon'], sw)])
    print('wrote', portdata.write_section(NAME, tbla))
    print('wrote', portdata.write_section(NAME, txta))


if __name__ == '__main__':
    main()
