"""build_em024_01_quest.py : Rusted Kushala Daora's 4U quests for MHGU (two guild quests for the hub), appended to GU's
quest list by the core (module/quest.c quest_group_append; allocations.toml quests + quest_append). Builder = G Crimson
Fatalis' single-target one (monsters/4u/g_crimson_fatalis/tools/build_em013_06_quest.py: its stat-row ratio rule and money
rule) with Plum Daimyo Hermitaur's 4U spawn records and the Apex builder's Battlequarters handling
(monsters/4u/apex/tools/build_apex_quest.py). C = read in code / data, S = strong, G = guess.

  build_em024_01_quest.py [--hp-table N] [--out DIR] [--only ID]

Writes (default DIR = monsters/4u/rusted_kushala_daora/romfs), per quest: the quest arc, loose questData / questLink and
the 7 GMDs (tools/quest4u.py assemble / write); and gen/QGAT-quest.sec (no gates: hub quests).

Quests (C, every 4U quest of quest00 / 01.arc that spawns em 82: m01002, m11023, m11024, m11038):
  11148  m11023 guild G "Advanced: Winds of Discord", 4U stage 20 = GU's Polar Field (stage 20): slay or repel it
         (area 1), 30 min, no subquest, no intruder, no small monster
  11149  m11024 guild G "Operation Rust Remover", 4U stage 19 = the Battlequarters alias (GU stage 26, maps/
         battlequarters): slay or repel it (4U area 3 = alias area 2), 30 min, no subquest, no intruder
  Left out: m11038 (= m11023 in play: spawns, stats, objective, rewards, money, time and texts equal except the German
  description / 'other monsters' strings and the bytes +0x8c / +0xA2, a second board copy, notes/plan.md) and m01002
  (caravan story quest "Kushala Kushowdown": the user's rule 2026-12-10, its story mode is not ported).
Placement (allocations.toml quests): hub G4, star 14 (4U Kushala Daora's lowest G quests m11006 / m11007 are G3 = 4U's
top rank; GU's G Kushala Daora hub quests q11412 / q11413 are G4, star 14, C).

Sources (C unless marked):
  Template     q11413 for both (GU's hub G4 Kushala Daora slay on stage 23, not urgent; q11412 is the same quest on
               stage 103): board, star / class bytes, flags 0x310, +0x1A, GMD unk word, boss record's restore / byte 8 /
               size table / stamina (16 / 3, Kushala Daora's own), objective type 1 (GU's elder slay: GU ends it by
               repel too and q11413's row A carries a condition-4 repel group, quest4u.rem_4u), re-staged 23 -> 20 / 26.
               Its subquest (break, type 8 code 0x11) and its sub money cleared: 4U's quests have none.
  Money        4U's fee / reward (3100 / 30300; 4U's sub reward 10100 has no subquest to pay: dropped); academy points
               and HRP = the 4U reward x the template's ratio, rounded to 10 (G Crimson Fatalis' rule).
  Stat rows    the ratio rule (G Crimson Fatalis): r = the quest's 4U em_nando_tbl value over REF's (4U m11007, G3
               Kushala Daora on the Battlequarters, 70 / 109 / 86; the stronger of 4U's two G3 Kushala quests, m11006
               65 / 107 / 82, and the one on m11024's stage; S), target = q11413's row x r, the nearest GU row not below
               it and never below q11413's own row. The other row is q11413's.
  Boss record  the stand-in Kushala Daora (allocations.toml standin_id 0x18), swapped to 0x118 at spawn; the objective
               names 0x118 (G Crimson Fatalis' builder); size % 4U's.
  Spawn        setEmMain = q11413's with 4U's spawn record (+0x0C area, +0x10 yaw, +0x14 x / y / z). Polar Field: GU's
               stage-20 area-map records (main 0x1774dec, 14 per stage) equal 4U m20's (4U 0xeebe0c) area by area
               (2.0 / 30 / 2, 1.2 / 10 / 13): GU's Polar Field uses 4U's world coordinates, 4U's point is valid (C).
               GU's own Ukanlos sits elsewhere there (q11424: 227 / 0 / 226) than 4U's (m10725: -2700 / 3 / 300):
               Capcom's choice for Ukanlos, not a coordinate change.
  Start area   Polar Field: 0, as every GU stage-20 quest (q1018, q10763, q11424, C); Battlequarters: 0 (the Apex /
               Gogmazios rule, apex_targets; q11413 starts at 1).
  Battlequarters 4U areas 0 / 1 / 3 = the alias' 0 / 1 / 2 (maps/4u/battlequarters maprec, the Apex builder's AREA_4U):
               spawn area 3 -> 2; questPlus = quest4u.battlequarters_plus(q11413's) under questPlus_1149 (no GU quest
               arc and no other package's quest names it, asserted): Dragonator usable as 4U's, fortress HP 600 (with
               fortress HP 0 a stage-26 quest fails at once, Apex playtest 2).
  Supply box   both (2026-12-14, user rule "supply box as in 4U"): the 4U quest's box, start items and deliveries with
               4U's own triggers (quest4u.box_4u: questData +0x58..+0x63, zeros when 4U delivers nothing); no GU
               template box (before: q11424's / q11413's). Both 4U boxes are start boxes only (no delivery kinds, C:
               supp_4u): no delivery, +0x58 zeros. 11149's 4 Torches are left out (GU has none, logged).
  Rewards      rows A / B from 4U (row A with 4U's repel list as a condition-4 group, quest4u.rem_4u); slots 3 / 4 and
               the subquest row = GU's empty rem_000000 (q11413's extra rows are its own quest's). Items: its own
               materials 4U 1434..1438 -> GU 3168..3172 (allocations.toml items), the rest by English name; a 4U item GU
               lacks is left out, logged.
  Small monsters 4U's first set per area (Desert Seltas' esl_4u): none in either quest.
  Gate         hub quests: none (GU's way, tools/quest_gates.py; the user's rule 2026-11-10).
  Frenzy / intruders: none in 4U (asserted).
  setEmMain    b_mSSem024_VV with VV = 85 + 5 k + slot (Plum Daimyo Hermitaur 50.., Ash Kecha Wacha 80..), one content
               per name over this builder's quests, every other package's built quest arcs and GU's own (asserted).
  Text         4U's (5 languages; chT / chS from lang/zh_*.toml [quests], else English).
"""
import argparse, collections, glob, os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/rusted_kushala_daora
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import paths                        # noqa: E402
sys.path.insert(0, paths.GU_PY)
import alloc, arcpack, portdata, quest4u, quest_gates, tour4u   # noqa: E402
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'monsters', '4u', 'desert_seltas', 'tools'))
import build_seltas_quest as DS     # noqa: E402
from items4u import EXE, EXE_BASE, text_4u   # noqa: E402
from quest4u import (arc_files, text4u, ref, T_SET, T_ESL, T_REM, T_SUPP, T_PLUS, REWARD_ROWS_4U, SUB_ROW_4U,  # noqa
                     STATS_4U, NANDO_4U)
from romfs import RomFS             # noqa: E402

NAME = 'rusted_kushala_daora'
ALLOC = alloc.monster(NAME)
EM_ID, BOSS_ID = ALLOC['em_id'], ALLOC['standin_id']   # 0x118; Kushala Daora 0x18, swapped at spawn
EM_4U = 82
ITEMS_4U = [1434, 1435, 1436, 1437, 1438]   # Steelrust Drakeshell, Silverpeak Corona, Steelrust Claw, Maelstriker Wing,
                                            # Steelrust Scale -> GU 3168.. (items_em024_01.py ITEMS_4U, asserted there)
OTHER_4U_GU = {1643: 351}           # Strong Armor Sphere -> King Armor Sphere (GU has none: Gogmazios' / G Crimson
                                    # Fatalis' / Black Diablos' substitute; name asserted in main)
TPL = 11413                         # GU hub G4 Kushala Daora: template, stat base
TPL_STAGE = 23
REF = 11007                         # 4U G3 Kushala Daora (Battlequarters): the ratio's reference (docstring)
SLAY_4U = 0x101                     # 4U objective: slay or repel
STAGE_GU = {19: 26, 20: 20}         # 4U Battlequarters -> its alias host (the Fortress 26); Polar Field = GU 20
AREA_4U = {19: {3: 2}}              # 4U m19 a03 = the Battlequarters alias' area 2 (the Apex builder's AREA_4U)
BQ_STAGE = 26
ICON = alloc.board_byte(ALLOC['ui_icon'])
REM_EMPTY = struct.pack('<fI', 1.0, 1) + bytes(176)
URGENT = 0x1
INTRUDER_FLAG = 0x8
SET_BASE = 85
# k = index in allocations.toml quests; num = 4U quest; start = start area (questData +0x15)
QUESTS = [dict(k=0, num=11023, start=0),
          dict(k=1, num=11024, start=0)]
_SETS = {}
_SETS_NAMES = {}                    # 'names': {GU English item name: [ids]} (DS.gu_names, the supply box)


def other_files(R, kinds):
    """{(type, name): {data, ...}} of the given resource types in every other package's built quest arcs and GU's own"""
    out = collections.defaultdict(set)
    pat = os.path.join(ROOT, '%s', '*', '*', 'romfs', 'nativeNX', 'loc', 'arc', 'quest', 'q*.arc')
    arcs = [open(p, 'rb').read() for p in sorted(glob.glob(pat % 'monsters') + glob.glob(pat % 'maps') +
                                                  glob.glob(pat % 'shared'))
            if not os.path.abspath(p).startswith(os.path.abspath(MON) + os.sep)]
    arcs += [R.read(f) for f in R.files if f.startswith('/nativeNX/loc/arc/quest/q') and f.endswith('.arc')]
    for a in arcs:
        for name, (t, d) in arc_files(a).items():
            if t in kinds: out[(t, name)].add(d)
    return out


def stat_rows(R, q4, qr, b):
    """(HP, attack, other) rows and the trace: G Crimson Fatalis' stat_rows (q4 / qr = the 4U quest / REF, b = the
    template's boss record)"""
    res = {p: d for p, t, d in arcpack.read(R.read('/nativeNX/loc/arc/resident.arc'))[1]}
    gu = res['enemy\\resident\\em_nando_tbl']
    rows = [struct.unpack_from('<8f', gu, 16 + 32 * k) for k in range((len(gu) - 16) // 32)]
    exe = open(EXE, 'rb').read()
    r4 = lambda row: struct.unpack_from('<8f', exe, NANDO_4U - EXE_BASE + 32 * row)
    s, z = q4[STATS_4U + 3:STATS_4U + 6], qr[STATS_4U + 3:STATS_4U + 6]
    r_hp, r_atk = r4(s[0])[0] / r4(z[0])[0], r4(s[1])[1] / r4(z[1])[1]

    def pick(col, base_row, r):
        if r <= 1: return base_row          # GU's floor
        t = rows[base_row][col] * r
        return min((abs(rows[k][col] - t), k) for k in range(len(rows)) if rows[k][col] >= t - 1e-3)[1]
    hp, atk = pick(0, b[4], r_hp), pick(1, b[5], r_atk)
    return (hp, atk, b[6]), (r_hp, r_atk, rows[hp][0], rows[atk][1])


def build(R, gu_item, others, out, spec, hp_table=None):
    k, num = spec['k'], spec['num']
    qid = ALLOC['quests'][k]
    sid, m4 = '%07d' % qid, 'm%05d' % num
    q4, qr = DS.quest_4u(num), DS.quest_4u(REF)
    sp = DS.spawns_4u(q4)
    assert [(s[0], s[1], s[6]) for s in sp] == [(EM_4U, 1, 0)] and sp[0][3][3] == 0, (m4, 'one em-82 spawn, no frenzy')
    assert [s[0] for s in DS.spawns_4u(qr)] == [31] and qr[0xC2] == q4[0xC2] == 10 and q4[0x8b] == qr[0x8b] == 5, \
        (m4, 'not a G quest like REF')
    o = struct.unpack_from('<I', q4, tour4u.INTRUDERS_4U)[0]
    assert not o or struct.unpack_from('<I', q4, o)[0] == 0xffff, (m4, '4U intruders')
    objs, sub4 = DS.objectives_4u(q4)
    assert objs == [(SLAY_4U, EM_4U, 1)] and sub4 == (0, 0, 0), (m4, 'objective / subquest', objs, sub4)
    assert not struct.unpack_from('<I', q4, SUB_ROW_4U)[0] or \
        struct.unpack_from('<I', q4, SUB_ROW_4U)[0] == struct.unpack_from('<I', q4, REWARD_ROWS_4U[0])[0], (m4, 'sub row')
    stage4 = q4[0xC4]
    stage = STAGE_GU[stage4]
    area = AREA_4U.get(stage4, {}).get(sp[0][2], sp[0][2])
    tpl = arc_files(R.read('/nativeNX/loc/arc/quest/q%07d.arc' % TPL))

    # --- questData: the template's (rank, board, flags, boss record bytes), then 4U's values
    qd = bytearray(tpl['loc\\quest\\questData\\questData_%07d' % TPL][1])
    assert len(qd) == quest4u.QD_SIZE and qd[0x14] == TPL_STAGE and qd[0x1D] == 0, (TPL, 'not on its stage')
    assert (qd[0x10], qd[0x11], qd[0x12], qd[0x13]) == (1, 10, 14, 5), (TPL, 'type / board / star / rank tier')
    assert qd[0x1F:0x24] == struct.pack('<BHH', 1, BOSS_ID, 1) and not any(qd[0x24:0x29]), (TPL, 'single slay')
    assert not struct.unpack_from('<H', qd, 0x16F)[0] & (URGENT | INTRUDER_FLAG), (TPL, 'urgent / intruders')
    assert not any(qd[0xA8:0xD5]), (TPL, 'spawn settings / intruders')
    t_fee, _, t_reward, _, t_acad, _, _, t_hrp, _ = struct.unpack_from('<9I', qd, 0x31)
    struct.pack_into('<I', qd, 0x0C, qid)
    qd[0x14], qd[0x15] = stage, spec['start']
    qd[0x16] = struct.unpack_from('<I', q4, 0xB4)[0]       # minutes (4U)
    struct.pack_into('<BHH', qd, 0x1F, 1, EM_ID, 1)
    qd[0x29:0x2E] = bytes(5)                                 # no subquest (4U)
    fee, reward, sub4u = struct.unpack_from('<III', q4, 0xA4)
    r10 = lambda v: int(round(v, -1))
    acad, hrp = r10(reward * t_acad / t_reward), r10(reward * t_hrp / t_reward)
    struct.pack_into('<9I', qd, 0x31, fee, 0, reward, 0, acad, 0, 0, hrp, 0)

    # boss record: the stand-in with the computed rows, the template's other bytes, 4U's size
    b = struct.unpack_from('<HBBBBBBBHBB', qd, 0x64)
    assert b[0] == BOSS_ID and b[1] == b[2] == 0 and not any(qd[0x64 + 13:0x64 + 65]), (TPL, 'not one Kushala record')
    (hp, atk, other), trace = stat_rows(R, q4, qr, b)
    if hp_table is not None: hp = hp_table
    size = DS.stats_block(q4, 0)[0] or 100
    struct.pack_into('<HBBBBBBBHBB', qd, 0x64, BOSS_ID, 0, 0, b[3], hp, atk, other, b[7], size, b[9], b[10])
    qd[0xD6:0xDB] = bytes([ICON, 0, 0, 0, 0])
    for i, lang in enumerate(quest4u.QLANGS):
        qd[0xDF + 20 * i:0xDF + 20 * (i + 1)] = ref(quest4u.T_GMD, '%s_%s' % (sid, lang))

    # supply box: the 4U quest's box and its delivery triggers (quest4u.box_4u writes +0x58..+0x63, 2026-12-14)
    if 'names' not in _SETS_NAMES:
        _SETS_NAMES['names'] = DS.gu_names(R)
    supp = quest4u.box_4u(qd, q4, text_4u('eng')[0], _SETS_NAMES['names'])

    # --- questLink + resources
    tlink, tnames = DS.link_names(tpl, TPL)
    assert tnames[1:5] == ['b_m00em000_00'] * 4, (TPL, tnames)
    base_set = tpl['quest\\boss\\setEmMain\\' + tnames[0]][1]
    se = bytearray(base_set)
    x, y, z = sp[0][3][:3]
    rot = tour4u.degrees(tour4u.boss_angles_4u(q4)[0])
    struct.pack_into('<I', se, 8, 0)
    struct.pack_into('<I4f', se, 0x0C, area, rot, x, y, z)
    n = 'b_m%02dem%03d_%02d' % (stage, BOSS_ID & 0xff, SET_BASE + 5 * k)
    path = 'quest\\boss\\setEmMain\\' + n
    assert path not in tpl, ('setEmMain name taken by the template', n)
    assert _SETS.setdefault(n, bytes(se)) == bytes(se), ('setEmMain %s differs between quests' % n)
    assert others.get((T_SET, path), {bytes(se)}) == {bytes(se)}, ('setEmMain %s differs from another quest\'s' % n)
    setrefs = [n] + ['b_m00em000_00'] * 4
    res = [(path, T_SET, bytes(se)),
           ('quest\\boss\\setEmMain\\b_m00em000_00', T_SET, tpl['quest\\boss\\setEmMain\\b_m00em000_00'][1])]
    esl_data, nzak, zak_out = DS.esl_4u(q4, DS.small_gu())
    assert not nzak and not zak_out, (m4, 'small monsters in 4U')
    esl = ['z_m%02dd_%d' % (stage, qid), 'z_m00d_000', 'z_m00d_000']
    res.append(('quest\\zako\\emSetList\\' + esl[0], T_ESL, esl_data))
    res.append(('quest\\zako\\emSetList\\z_m00d_000', T_ESL, tpl['quest\\zako\\emSetList\\z_m00d_000'][1]))
    rrows = {'rem_%sa' % m4: REWARD_ROWS_4U[0], 'rem_%sb' % m4: REWARD_ROWS_4U[1]}
    rems = {name: quest4u.rem_4u(q4, row, gu_item) for name, row in rrows.items()}
    assert not set(rems) & set(tnames), 'reward row names taken by the template'
    assert tpl.get('quest\\rem\\rem_000000', (0, REM_EMPTY))[1] == REM_EMPTY, "GU's rem_000000 is not the empty row"
    rems['rem_000000'] = REM_EMPTY
    rem = ['rem_%sa' % m4, 'rem_%sb' % m4, 'rem_000000', 'rem_000000', 'rem_000000']
    res += [('quest\\rem\\' + r, T_REM, rems[r]) for r in sorted(set(rem))]
    res.append(('quest\\supp\\supp_' + sid, T_SUPP, supp))
    plus_d = tpl['quest\\plus\\questPlus_' + tnames[14]][1]
    if stage == BQ_STAGE:
        plus, plus_d = '%04d' % (qid % 10000), quest4u.battlequarters_plus(plus_d)
        assert (T_PLUS, 'quest\\plus\\questPlus_' + plus) not in others, ('questPlus name taken', plus)
    else:
        plus = tnames[14]
    res.append(('quest\\plus\\questPlus_' + plus, T_PLUS, plus_d))
    link = tlink[:8] + b''.join(ref(T_SET, s) for s in setrefs) + b''.join(ref(T_ESL, s) for s in esl)
    link += b''.join(ref(T_REM, r) for r in rem) + ref(T_SUPP, 'supp_' + sid) + ref(T_PLUS, plus)
    assert len(link) == 308

    gmds = quest4u.quest_gmds(tpl, TPL, sid, text4u(q4))
    qd = bytes(qd)
    quest4u.write(out, quest4u.assemble(res, link, gmds, qd, sid))
    print('quest %d = 4U %s (tpl q%d): star %d class %d type %d stage %d start %d, %d min, fee %d reward %d (4U sub %d '
          'dropped; tpl %d / %d) acad %d hrp %d, objective %s; boss %#x rows %d/%d/%d size %d (r HP %.3f atk %.3f -> '
          '%.2f / %.2f; q%d %d/%d/%d) area %d (4U %d) rot %.1f; box %s; questPlus %s; icons %s' % (
              qid, m4, TPL, qd[0x12], qd[0x13], qd[0x10], qd[0x14], qd[0x15], qd[0x16], fee, reward, sub4u, t_fee,
              t_reward, acad, hrp, qd[0x1F:0x24].hex(' '), BOSS_ID, hp, atk, other, size, *trace, TPL, b[4], b[5],
              b[6], area, sp[0][2], rot, 'the 4U box', plus, list(qd[0xD6:0xDB])))
    return qid


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--hp-table', type=int, help='its vital (HP) table byte instead of the computed one (shorter tests)')
    ap.add_argument('--out', default=os.path.join(MON, 'romfs'))
    ap.add_argument('--only', type=int, help='build only this GU quest ID')
    a = ap.parse_args()
    R = RomFS(paths.GU_ROMFS)
    by_name = {n: ids[0] for n, ids in DS.gu_names(R).items()}
    names4 = text_4u('eng')[0]
    first, last = ALLOC['items']
    assert last - first + 1 == len(ITEMS_4U), 'allocations.toml items'
    ours = {k: first + i for i, k in enumerate(ITEMS_4U)}
    assert names4[1643] == 'Strong Armor Sphere' and by_name.get('King Armor Sphere') == OTHER_4U_GU[1643], 'substitute'
    ours.update(OTHER_4U_GU)
    try:
        import items_em024_01
    except ImportError:
        items_em024_01 = None
    if items_em024_01 is not None:
        assert list(items_em024_01.ITEMS_4U) == ITEMS_4U, 'items_em024_01.ITEMS_4U'
    assert not {names4[k] for k in ITEMS_4U} & set(by_name), 'a GU item has the name of one of its materials'

    def gu_item(k):
        if k in ours: return ours[k]
        if names4[k] in by_name: return by_name[names4[k]]
        print('reward: 4U %d %s has no GU item (left out)' % (k, names4[k]))
        return None
    others = other_files(R, (T_SET, T_PLUS))
    assert len(QUESTS) == len(ALLOC['quests']) and [s['k'] for s in QUESTS] == list(range(len(QUESTS)))
    assert ALLOC.get('stage_alias_quests') == [ALLOC['quests'][1]], 'stage_alias_quests = the Battlequarters quest'
    for spec in QUESTS:
        if a.only in (None, ALLOC['quests'][spec['k']]):
            build(R, gu_item, others, a.out, spec, a.hp_table)
    if a.only is None:
        print('wrote', portdata.write_section(NAME, quest_gates.section({}), 'quest'))


if __name__ == '__main__':
    main()
