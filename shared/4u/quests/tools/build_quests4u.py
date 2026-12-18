"""build_quests4u.py : the 4U quest batch for MHGU: 4U quests of GU-native monsters the mod had not ported, in the
quests package (shared/4u/quests, allocations.toml [[shared]], its package.toml [[quest]]: GU ID, 4U quest, map).
Appended to GU's quest list by the core after the monsters' quests (module/quest.c, port_tours rows with tour 0),
anchored on their boards (tools/board_order.py).

  build_quests4u.py [--hp-table N] [--out DIR] [--only ID]

Writes (default DIR = shared/4u/quests/romfs), per quest of package.toml: the quest arc, loose questData / questLink
and the 7 GMDs. Placement and stat references: quests.toml (the maintainer's approved table, notes/placement.md).
Every quest is built by the frenzy package's quest builder (shared/4u/frenzy/tools/build_frenzy_quest.py build(): its
docstring has the rules for the template, objectives, subquest, rewards, supply box, intruders, small monsters and
texts) with this spec:
  star, rank  quests.toml's (rank: village quests only, the rank class)
  rows        per boss: ('ref', quests.toml's ref of its monster), ('none',) where that ref is the quest itself (GU's
              own rows), ('partner', i) for a boss GU has no record of at that star: by the 4U ratio to boss i, the
              first boss with one
Names: setEmMain b_m<stage>em<GU em>_<slot><300 + the quest's index in package.toml>, past the frenzy package's 0..27.
"""
import argparse, os, sys, tomllib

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
K0 = 300


def placements():
    """{4U quest: its quests.toml table}"""
    with open(os.path.join(PKG, 'quests.toml'), 'rb') as f:
        return {e['from_4u']: e for e in tomllib.load(f)['quest']}


def context():
    R = RomFS(paths.GU_ROMFS)
    items_gu, items4u_eng = gear4u.gu_item_names(R, []), text_4u('eng')[0]
    return dict(H=bf.GU(R), V=bf.GU(R, village=True), exe=open(bf.EXE, 'rb').read(), nando=bf.nando_gu(R),
                gu_item=lambda k: items_gu.get(items4u_eng[k]), map_id=items_gu['Map'], em_gu=tour4u.gu_ems(R))


# 4U ems of other packages' monsters in these quests: allocations.toml guest_in (a ported variant) or upgrade_in (an
# Apex) of that entry names the quest; m10929's Apex Tidal comes through Tidal Najarala's guest swap, then her upgrade
GUEST = {3: 'pink_rathian', 10: 'purple_gypceros', 18: 'emerald_congalala', 37: 'red_khezu', 49: 'stygian_zinogre',
         108: 'plum_daimyo_hermitaur', 112: 'apex_rajang', 115: 'apex_gravios', 120: 'apex_tidal_najarala',
         121: 'apex_tigrex', 122: 'apex_seregios'}


def guest_of(em, qid):
    """(ID naming 4U em in quest qid, species of its record rows, its ID at spawn): its alt_in ID there or its stand-in
    (a guest), or its alias parent's (an upgrade; a ported parent is itself a guest there)"""
    m = alloc.monster(GUEST[em])
    alt = dict(map(tuple, m.get('alt_in', [])))
    if qid in m.get('guest_in', []):
        return alt.get(qid, m['standin_id']), m['standin_id'], m['em_id']
    assert qid in m.get('upgrade_in', []), (qid, GUEST[em], 'no guest_in / upgrade_in row for this quest')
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
    # 4U names its variants like their base (Apex Rajang em112 "Rajang"): one neither bf.NAME_4U nor GUEST maps would be
    # built as the base
    intr = {x['em'] for x in quest4u.intruders_4u(bf.quest_4u(num))}
    for em in set(ems) | intr:
        assert em in bf.NAME_4U or em in GUEST or names4.index(names4[em]) == em, (
            num, 'em %d: a 4U variant named like its base' % em)
    assert not set(ems) & set(GUEST), (num, 'a guest as a boss: its objectives would need its ID at spawn')
    ref = dict(zip(ems, e['ref']))
    G.rank = e.get('rank')
    tiers = ('multi', 'single', 'intruder') if len(sp) >= 2 else ('single', 'multi', 'intruder')
    has = [G.base_record(em_gu[bf.NAME_4U.get(s[0], names4[s[0]])], e['star'], tiers) is not None for s in sp]
    assert any(has), (num, 'no boss with a GU record at star %d' % e['star'])
    rows = {i: ('partner', has.index(True)) if not has[i] else ('none',) if ref[s[0]] == num else ('ref', ref[s[0]])
            for i, s in enumerate(sp)}
    return dict(star=e['star'], rows=rows, guests={em: guest_of(em, qid) for em in intr & set(GUEST)},
                **({'rank': e['rank']} if 'rank' in e else {}))


def build_one(ctx, e, spec_q, k, out, hp_table=None):
    G = ctx['V'] if spec_q['quest'] < 10000 else ctx['H']
    bf.build(G, ctx['H'], ctx['exe'], ctx['nando'], ctx['gu_item'], ctx['map_id'], ctx['em_gu'], out, K0 + k, spec_q,
             hp_table, spec=spec_of(G, e, ctx['em_gu'], spec_q['quest']))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--hp-table', type=int, help='boss vital (HP) table byte instead of the computed one (shorter tests)')
    ap.add_argument('--out', default=os.path.join(PKG, 'romfs'))
    ap.add_argument('--only', type=int, help='build only this GU quest ID')
    a = ap.parse_args()
    toml = placements()
    qs = paths.package_toml(NAME).get('quest', [])
    assert [q['quest'] for q in qs] == next(e['quests'] for e in alloc.shared() if e['name'] == NAME)
    ctx = context()
    for k, q in enumerate(qs):
        e = toml[q['from_4u']]
        assert e['quest'] == q['quest'], (q, 'package.toml against quests.toml', e['quest'])
        if a.only in (None, q['quest']):
            build_one(ctx, e, q, k, a.out, a.hp_table)


if __name__ == '__main__':
    main()
