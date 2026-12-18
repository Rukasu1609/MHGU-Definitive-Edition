"""build_quests4u.py : the 4U quest batch for MHGU: 4U quests of GU-native monsters the mod had not ported, in the
quests package (shared/4u/quests, allocations.toml [[shared]], its package.toml [[quest]]: GU ID, 4U quest, map).
Appended to GU's quest list by the core after the monsters' quests (module/quest.c, port_tours rows with tour 0),
anchored on their boards (tools/board_order.py).

  build_quests4u.py [--hp-table N] [--package PKG] [--out DIR] [--only ID]

Writes (default DIR = shared/4u/quests/romfs), per quest of package.toml: the quest arc, loose questData / questLink
and the 7 GMDs; for a `dropped` quest none, and its files of an earlier build are deleted. With --package, the
batch's quests with a ported boss instead (quests.toml `owner`: the allocations.toml
entry that holds the quest, an entry of monster package PKG; default DIR = that package's romfs, its build.py step
`batch`): the owner's boss is named by its stand-in (its standin_alt in a quest with a real one), another port's
boss by its guest_in row, as the guests and Apex intruders of the package's own quests (PORTED, ported()); each
port's materials map onto their appended items (materials()). Placement and stat references: quests.toml (the maintainer's approved table, notes/placement.md).
Every quest is built by the frenzy package's quest builder (shared/4u/frenzy/tools/build_frenzy_quest.py build(): its
docstring has the rules for the template, objectives, subquest, rewards, supply box, intruders, small monsters and
texts) with this spec:
  star, rank  quests.toml's (rank: village quests only, the rank class)
  rows        per boss: ('ref', quests.toml's ref of its monster), ('none',) where that ref is the quest itself (GU's
              own rows), ('partner', i) for a boss GU has no record of at that star: by the 4U ratio to boss i, the
              first boss with one
Names: setEmMain b_m<stage>em<GU em>_<slot><K0 + the quest's index in package.toml>, past the frenzy package's 0..27;
an owned quest's <K_OWNED + its index among quests.toml's owned ones>, unique over every package.
"""
import argparse, importlib, inspect, os, sys, tomllib

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)                         # shared/4u/quests
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(PKG)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, os.path.join(ROOT, 'shared', '4u', 'frenzy', 'tools'))
import paths                        # noqa: E402
import build_frenzy_quest as bf     # noqa: E402
import alloc, gear4u, quest4u, tour4u   # noqa: E402
from items4u import text_4u         # noqa: E402
from romfs import RomFS             # noqa: E402 (bf puts paths.GU_PY on the path)

NAME = 'quests'
K0 = 300            # setEmMain names of the package's quests: K0 + index in package.toml
K_OWNED = 500       # ... of the quests a monster package owns (quests.toml owner): K_OWNED + their index

# The Battlequarters alias (stage 26), the Apex package's rules (monsters/4u/apex/tools/build_apex_quest.py AREA_4U,
# apex_targets, _Quest4u): 4U m19's area 3 is the alias' area 2; the camp start; Gogmazios' questPlus under the quest's
# own name, since a template's plain one has fortress HP 0, which fails a stage-26 quest at once (Apex playtest 2: 11392)
AREA_4U = {19: {3: 2}}
_spawns = bf.spawns_4u
bf.spawns_4u = lambda q: [s[:2] + (AREA_4U.get(q[0xC4], {}).get(s[2], s[2]),) + s[3:] for s in _spawns(q)]


class _Quest4u:
    def __getattr__(self, name):
        return getattr(quest4u, name)

    def assemble(self, res, link, gmds, qd, sid):
        if qd[0x14] == 26:
            qd = bytearray(qd)
            qd[0x15] = 0
            name = '%04d' % (int(sid) % 10000)
            plus = [(p, d) for p, t, d in res if t == quest4u.T_PLUS]
            assert len(plus) == 1 and link[-20:] == quest4u.ref(quest4u.T_PLUS, plus[0][0].split('_')[-1]), sid
            res = [(p, t, d) for p, t, d in res if t != quest4u.T_PLUS]
            res.append(('quest\\plus\\questPlus_' + name, quest4u.T_PLUS, quest4u.battlequarters_plus(plus[0][1])))
            link = link[:-20] + quest4u.ref(quest4u.T_PLUS, name)
            qd = bytes(qd)
        return quest4u.assemble(res, link, gmds, qd, sid)


bf.quest4u = _Quest4u()


def placements():
    """{4U quest: its quests.toml table}"""
    with open(os.path.join(PKG, 'quests.toml'), 'rb') as f:
        return {e['from_4u']: e for e in tomllib.load(f)['quest']}


# 4U ems of ported monsters in these quests: the quest is in that entry's allocations.toml quests (its owner), guest_in
# (a further boss or an intruder of another entry's quest) or upgrade_in (an Apex); m10929's Apex Tidal comes through
# Tidal Najarala's guest swap, then her upgrade
PORTED = {3: 'pink_rathian', 4: 'azure_rathalos', 8: 'blue_yian_kut_ku', 10: 'purple_gypceros', 12: 'brute_tigrex',
          18: 'emerald_congalala', 35: 'oroshi_kirin', 37: 'red_khezu', 49: 'stygian_zinogre', 80: 'molten_tigrex',
          89: 'gogmazios', 90: 'ash_kecha_wacha', 91: 'berserk_tetsucabra', 92: 'tigerstripe_zamtrios',
          93: 'tidal_najarala', 94: 'desert_seltas', 95: 'desert_seltas_queen', 96: 'shrouded_nerscylla',
          108: 'plum_daimyo_hermitaur', 112: 'apex_rajang', 115: 'apex_gravios', 120: 'apex_tidal_najarala',
          121: 'apex_tigrex', 122: 'apex_seregios'}


def materials(entry):
    """items4u.Materials of a ported entry, from its package's items tool (tools/items_*.py: MATERIALS, or materials()
    taking the entry's name where the package holds several entries); None for an Apex (its gems are the apex
    package's items_apex.Items)"""
    if 'variant_alias' in alloc.monster(entry): return None
    tools = os.path.join(paths.monster(alloc.package(alloc.monster(entry))), 'tools')
    mods = [f[:-3] for f in sorted(os.listdir(tools)) if f.startswith('items_') and f.endswith('.py')]
    if not mods: return None
    assert len(mods) == 1, (entry, mods)
    sys.path.insert(0, tools)
    mod = importlib.import_module(mods[0])
    if hasattr(mod, 'MATERIALS'): return mod.MATERIALS
    return mod.materials(entry) if 'name' in inspect.signature(mod.materials).parameters else mod.materials()


def context():
    R = RomFS(paths.GU_ROMFS)
    mats = [m for m in map(materials, sorted(set(PORTED.values()))) if m]
    items_gu, items4u_eng = gear4u.gu_item_names(R, mats), text_4u('eng')[0]
    return dict(H=bf.GU(R), V=bf.GU(R, village=True), exe=open(bf.EXE, 'rb').read(), nando=bf.nando_gu(R),
                gu_item=lambda k: items_gu.get(items4u_eng[k]), map_id=items_gu['Map'], em_gu=tour4u.gu_ems(R))


def ported(em, qid):
    """(ID naming 4U em in quest qid, species of its record rows, its ID at spawn): its stand-in, or its standin_alt ID
    there (its own quest), its alt_in ID there or its stand-in (a guest), or its alias parent's (an upgrade; a ported
    parent is itself a guest there)"""
    m = alloc.monster(PORTED[em])
    if qid in m.get('quests', []):
        alt = m.get('standin_alt', [0])
        return alt[0] if qid in alt[1:] else m['standin_id'], m['standin_id'], m['em_id']
    alt = dict(map(tuple, m.get('alt_in', [])))
    if qid in m.get('guest_in', []):
        return alt.get(qid, m['standin_id']), m['standin_id'], m['em_id']
    assert qid in m.get('upgrade_in', []), (qid, PORTED[em], 'not its quest, no guest_in / upgrade_in row for it')
    parent = [p for p in alloc.load()['monster'] if p['em_id'] == m['variant_alias']]
    if parent:
        p = parent[0]
        assert qid in p.get('guest_in', []), (qid, m['name'], 'its ported parent is no guest of the quest')
        return dict(map(tuple, p.get('alt_in', []))).get(qid, p['standin_id']), p['standin_id'], m['em_id']
    return alt.get(qid, m['variant_alias']), m['variant_alias'], m['em_id']


def spec_of(G, e, em_gu, qid):
    """the frenzy builder's QUESTS entry for quests.toml table e, built as GU quest qid"""
    num = e['from_4u']
    sp = bf.spawns_4u(bf.quest_4u(num))
    names4 = bf.msg4u('eng')['emName']
    ems = list(dict.fromkeys(s[0] for s in sp))
    assert len(ems) == len(e['ref']), (num, 'quests.toml ref: one per distinct boss', ems)
    # 4U names its variants like their base (Apex Rajang em112 "Rajang"): one neither bf.NAME_4U nor PORTED maps would
    # be built as the base
    intr = {x['em'] for x in quest4u.intruders_4u(bf.quest_4u(num))}
    for em in set(ems) | intr:
        assert em in bf.NAME_4U or em in PORTED or names4.index(names4[em]) == em, (
            num, 'em %d: a 4U variant named like its base' % em)
    guests = {em: ported(em, qid) for em in (set(ems) | intr) & set(PORTED)}
    icons = {em: alloc.board_byte(alloc.monster(PORTED[em])['ui_icon']) for em in set(ems) & set(guests)}
    rows_id = lambda em: guests[em][1] if em in guests else em_gu[bf.NAME_4U.get(em, names4[em])]
    ref = dict(zip(ems, e['ref']))
    G.rank = e.get('rank')
    tiers = ('multi', 'single', 'intruder') if len(sp) >= 2 else ('single', 'multi', 'intruder')
    has = [G.base_record(rows_id(s[0]), e['star'], tiers) is not None for s in sp]
    rows_from = {i: e['rows_from'] for i, h in enumerate(has) if not h} if 'rows_from' in e else {}
    assert any(has) or rows_from, (num, 'no boss with a GU record at star %d' % e['star'])
    rows = {i: ('partner', has.index(True)) if not has[i] and i not in rows_from else ('none',) if ref[s[0]] == num
            else ('ref', ref[s[0]]) for i, s in enumerate(sp)}
    return dict(star=e['star'], rows=rows, guests=guests, icons=icons, **({'rank': e['rank']} if 'rank' in e else {}),
                **({'rows_from': rows_from} if rows_from else {}))


def build_one(ctx, e, spec_q, k, out, hp_table=None):
    G = ctx['V'] if spec_q['quest'] < 10000 else ctx['H']
    bf.build(G, ctx['H'], ctx['exe'], ctx['nando'], ctx['gu_item'], ctx['map_id'], ctx['em_gu'], out, k, spec_q,
             hp_table, spec=spec_of(G, e, ctx['em_gu'], spec_q['quest']))


def quest_map(m, qid):
    """the map package quest qid of entry m runs on: its quest_maps', else its stage alias' map where the alias covers
    the quest (stage_alias_quests, default all), else None (a GU map)"""
    qm = dict(map(tuple, m.get('quest_maps', [])))
    if qid in qm: return qm[qid]
    return alloc.stage_map(m) if 'stage_alias' in m and qid in m.get('stage_alias_quests', m['quests']) else None


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--hp-table', type=int, help='boss vital (HP) table byte instead of the computed one (shorter tests)')
    ap.add_argument('--package', help='build the quests.toml quests whose owner is an entry of this monster package, '
                                      'into its romfs')
    ap.add_argument('--out', help='output folder (default: the package\'s romfs)')
    ap.add_argument('--only', type=int, help='build only this GU quest ID')
    a = ap.parse_args()
    toml = placements()
    ctx = context()
    if a.package:
        # every owner's quests: K_OWNED + their index in quests.toml, so no two packages' setEmMain names meet
        owned = [e for e in toml.values() if 'owner' in e]
        mine = [(k, e) for k, e in enumerate(owned) if alloc.package(alloc.monster(e['owner'])) == a.package]
        assert mine, (a.package, 'no quests.toml quest owned by an entry of this package')
        for k, e in mine:
            m = alloc.monster(e['owner'])
            assert e['quest'] in m['quests'], (e['quest'], e['owner'], 'not in its allocations.toml quests')
            if a.only in (None, e['quest']):
                build_one(ctx, e, dict(quest=e['quest'], from_4u=e['from_4u'], map=quest_map(m, e['quest'])),
                          K_OWNED + k, a.out or paths.romfs(a.package), a.hp_table)
        return
    qs = paths.package_toml(NAME).get('quest', [])
    assert [q['quest'] for q in qs] == next(e['quests'] for e in alloc.shared() if e['name'] == NAME)
    for k, q in enumerate(qs):
        e = toml[q['from_4u']]
        assert e['quest'] == q['quest'] and 'owner' not in e, (q, 'package.toml against quests.toml', e['quest'])
        if a.only not in (None, q['quest']): continue
        out = a.out or os.path.join(PKG, 'romfs')
        if q.get('dropped'):                # its files of an earlier build leave the RomFS the release zips
            sid, nx = '%07d' % q['quest'], os.path.join(out, 'nativeNX')
            for p in [os.path.join(nx, 'loc', 'arc', 'quest', 'q%s.arc' % sid),
                      os.path.join(nx, 'loc', 'quest', 'questData', 'questData_%s.ext' % sid),
                      os.path.join(nx, 'loc', 'quest', 'questLink', 'questLink_%s.qdl' % sid)] + \
                     [os.path.join(nx, lang, 'quest', 'questData', 'questData_%s_%s.gmd' % (sid, lang))
                      for lang in quest4u.QLANGS]:
                if os.path.exists(p): os.remove(p)
            continue
        build_one(ctx, e, q, K0 + k, out, a.hp_table)


if __name__ == '__main__':
    main()
