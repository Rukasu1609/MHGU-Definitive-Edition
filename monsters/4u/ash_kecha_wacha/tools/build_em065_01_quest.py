"""build_em065_01_quest.py : Ash Kecha Wacha's 4U quests for MHGU (one caravan quest for the village, three guild quests
for the hub), appended to GU's quest list by the core (module/quest.c quest_group_append; allocations.toml quests +
quest_append). Builder rules: Emerald Congalala's (monsters/4u/emerald_congalala/tools/build_em021_01_quest.py), Azure
Rathalos' frenzy subquest, Berserk Tetsucabra's hunt-all of three (monsters/4u/berserk_tetsucabra/tools/
build_berserk_quest.py: GU objective type 3). C = read in code / data, S = strong, G = guess.

  build_em065_01_quest.py [--hp-table N] [--out DIR] [--only ID]

Writes (default DIR = monsters/4u/ash_kecha_wacha/romfs), per quest: the quest arc, loose questData / questLink and the 7
GMDs (tools/quest4u.py assemble / write); and gen/QGAT-quest.sec (the village quest's gate: none, it holds no GU monster).

Quests (C, every 4U quest of quest00 / 01.arc that spawns em 90 as a boss; caravan -> village, guild -> hub, no Arena or
event quests):
  1071   m01020 caravan 10 "Advanced: Beyond the Pale", Ancestral Steppe: hunt it (area 3, frenzied: spawn byte 1); no
         intruders; subquest 0x4004 "Suppress its Frenzy (2x)" (4U's flag word, tools/quest4u.py) -> SUBQ_FRENZY {0x141, 2}
  11143  m10804 guild G1 "Seeing Spots", Ancestral Steppe: hunt it (area 3); intruders Kecha Wacha 80 / Rajang 20 (both
         frenzy 1), 30 % from minute 10, the first check 10 %; subquest 0x204 part 2 "Wound Ash Kecha Wacha's ears"
  11144  m10817 guild G1 "Advanced: Terrible Twins", Primal Forest: hunt a Kecha Wacha (area 2) and it (area 4), both
         frenzy 1, both at the start; subquest deliver 1 Large Beast Tear
  11145  m10832 guild G1 "Advanced: Frenzied Trading", Primal Forest, hunt all (+0xA0 8; text "Hunt all large
         monsters"): an Iodrome and it (list 0, area 5), then a Najarala (list 1, area 5); it and the Najarala frenzy 1;
         subquest 4U 0x81 "Capture an Iodrome"
  It intrudes in no 4U quest (C: no intruder list of quest00 / 01.arc names em 90).
Placement (allocations.toml quests): caravan 10 -> village 10 (G class 5: 4U em 90 has G tables only, C, and GU's G-class
carves / rewards are s4 / class 5); G1 -> hub G1, star 11 (4U Kecha Wacha's lowest G quest m10817 is G1, GU's lowest G
Kecha Wacha hunts q11107 / q11127 are hub G1, C).

Sources (C unless marked):
  Template     per quest (QUESTS tpl), board 10, not urgent, no Hyper record; re-staged where GU has none (tpl_stage):
                 1071   q1012 (village 10, class 5, board 10, a one-target hunt without intruders or subquest; GU's only
                        village 10 G-class board-10 one-target hunts are q1012 / q1013, Deviant Rathalos / Rathian),
                        re-staged 2 -> 11; its money is a Deviant's (fee 1900): the money words come from q1040 (GU's
                        village 10 G-class regular hunt, fee 1000, the nearest to 4U's 800; board 5) (money_tpl)
                 11143  q11109 (G1 one-target hunt on stage 11 with intruder slots and a wound subquest, fee 1000, 4U 800)
                 11144  q11105 (GU's only G1 board-10 hunt of two different monsters at the start, fee 800, 4U 1300),
                        re-staged 3 -> 13
                 11145  q11107 (G1 one-target hunt on stage 13, fee 1000, 4U 1600), turned into GU's hunt all (objective
                        type 3, rule 0, category 5 as every GU type-3 quest, Berserk Tetsucabra's 11254) with three
                        bosses: quest type 5 with 4U's waves as the spawn type (quest4u.spawn_type: [2, 1]), every round 0
                        (the Desert Seltas Queen's rule, issue #53). GU has no G1 / G2 hunt-all on a field map (its G
                        type-3 quests are G3 / G4 or arena, C)
  Money        the template's money words where its fee is not 4U's (fee_tpl: Stygian's rule), 1071 q1040's (above)
  Boss records the role's record in a GU quest, the species' size table / stamina bytes 9 / 10 (species_bytes; it takes
               Kecha Wacha's) and 4U's size %:
                 1071   it: q1040 slot 0 (GU's village 10 G-class one-target hunt of a regular monster; GU has no village
                        G-class Kecha Wacha)
                 11143  it: q11107 slot 0 (GU's G1 Kecha Wacha hunt); Kecha Wacha q11109 slot 3 (GU's G1 Kecha Wacha
                        intruder); Rajang q11108 slot 3 (GU's G1 Rajang intruder, Berserk Tetsucabra's 11141)
                 11144  both q11105 slot 0 (GU's G1 board-10 hunt of two at the start; its slot-1 Bulldrome record
                        carries subtype byte 1, so slot 0's for both, one row for both)
                 11145  all three q11105 slot 0 (GU's G1 two-boss record; Berserk Tetsucabra's rule: one record for a
                        hunt-all's bosses where GU has no such quest at the star)
  Names        Ash Kecha Wacha = the stand-in Kecha Wacha (allocations.toml standin_id 0x41), swapped to 0x141 at spawn;
               in 11144, where a real Kecha Wacha stands, standin_alt 0x22 (Giadrome). Every partner is GU's own monster
               by English name.
  Frenzy       4U spawn byte +0xF (module/frenzy.c s_quests): 1071 it 1; 11143 the intruders Kecha Wacha / Rajang 1;
               11144 Kecha Wacha and it 1; 11145 it and the Najarala 1. module/frenzy.c holds NO rows for these quests
               yet and none for Ash's class (module work, notes/plan.md): the builder prints the rows needed (OPEN) and
               keeps 4U's states in its specs; the board shows 4U's OUTBREAK icon (quest4u.board_icons).
  Intruders    4U's list (+0x30, tour4u.intruders_4u): weight per entry, slots 2..4 in 4U's order; 4U's chance / first
               minute / first check (tour4u.intrude_4u) -> +0xCC / +0xCD / +0xCE, weights +0xD2..; +0x16F bit 3 set
               exactly with them.
  Subquest     4U 0x204 {em, part} -> GU type 8 {spawn ID, code}: GU's Kecha Wacha codes are digits of break groups,
               by GU's texts (C): q10411 code 1 "Wound Kecha Wacha's ears", q10645 12 "claws & ears", q11244 13 "ears and
               tail" -> 1 ears, 2 claws, 3 tail; 4U part 2 = its ears (m10804's text, C) -> 1. 4U 2 {item, n} -> GU type
               5 {GU item, n} by English name. 4U 0x4004 {em, n} -> SUBQ_FRENZY {GU ID, n} (Azure Rathalos'; counted by
               module/frenzy.c subq_overcome, which needs its frenzy: OPEN with the rows above). 4U 0x81 {em, n}
               (capture) -> GU type 2 {GU ID, n}: GU's subquest type byte indexes the flag-word table 0x162a760, whose
               word 2 is 0x81 (C: [0, 1, 0x81, 0x1000, ...]); no GU quest has a type-2 subquest (C: types 0, 1, 5, 6, 8, 9,
               12 only), so whether GU's subquest check counts it is S (table-driven, the same words as 4U's). Sub money:
               the template's where its subquest is of the same kind, else sub_money (a GU quest of the star and board
               family with that kind; a frenzy subquest takes a wound's, the frenzy package's rule; a capture a large
               monster hunt's, type 1): 1071 q1001 (village 10 class 3 wound: GU's village G class has no subquest at all,
               C; the frenzy package's rule takes the first quest of the star with the kind, whatever its class),
               11144 q11107 (G1 delivery), 11145 q11112 (G1 "hunt 1 Cephadrome").
  Supply box   village and hub: the 4U quest's as 4U gives it (2026-12-14, user rule "supply box as in 4U";
               quest4u.box_4u): its start box, its deliveries by 4U's trigger records (questData +0x58..+0x63); no
               start item moved, no Map added, no GU box. Before: village one Map at the start, hub a GU hub box
               (q11109 / q11107).
  Rewards      its own materials (items_em065_01.py) and the other 4U items as its OTHER_4U_GU, else by English name;
               a 4U item GU lacks is left out, logged.
  Gate         1071 (village): its GU monsters met once (tools/quest_gates.py): it holds none, so no condition. Hub
               quests none.
  Small monsters 4U's first set per area (the Desert Seltas' esl_4u).
  Spawns       each boss's setEmMain (+0x0C area, +0x10 yaw, +0x14 x / y / z) = its 4U spawn record's.
  setEmMain    b_mSSemNNN_VV with VV = 80 + 5 k + slot (Emerald Congalala 75.., Berserk 70.., Black Gravios 60..), one
               content per name over this builder's quests, every other package's built quest arcs and GU's own quest
               arcs (asserted).
"""
import argparse, collections, glob, os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/ash_kecha_wacha
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import paths                        # noqa: E402
sys.path.insert(0, paths.GU_PY)
import alloc, portdata, quest4u, quest_gates, tour4u   # noqa: E402
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'monsters', '4u', 'desert_seltas', 'tools'))
import items_em065_01               # noqa: E402
import build_seltas_quest as DS     # noqa: E402
from items4u import msg4u, text_4u  # noqa: E402
from quest4u import (arc_files, text4u, ref, T_SET, T_ESL, T_REM, T_SUPP, T_PLUS, REWARD_ROWS_4U,  # noqa: E402
                     SUB_ROW_4U)
from romfs import RomFS             # noqa: E402

NAME = 'ash_kecha_wacha'
# the entry without the 4U quest batch's quests (shared/4u/quests: this package's step batch builds them)
ALLOC = alloc.own(alloc.monster(NAME))
EM_ID, BOSS_ID = ALLOC['em_id'], ALLOC['standin_id']   # 0x141; Kecha Wacha 0x41, swapped at spawn
ALT_ID, ALT_QUESTS = ALLOC['standin_alt'][0], tuple(ALLOC['standin_alt'][1:])   # 0x22 in 11144 (a real Kecha Wacha)
EM_4U, KECHA = 90, 0x41
STAGE_GU = {1: 11, 3: 13}           # 4U Ancestral Steppe -> GU's 11, Primal Forest -> GU's 13
ICON = alloc.board_byte(ALLOC['ui_icon'])
INTRUDER_FLAG = 0x8
URGENT = 0x1
NAME_4U = dict(tour4u.NAME_4U)
NO_GU = set()                       # every 4U monster of its quests is a GU monster
GUEST = {}                          # 4U ems of another port in this tree (none in its quests)
GATE_SKIP = set()
HUNT_ALL_CAT = 5                    # questData +0x10 of every GU type-3 quest (Berserk Tetsucabra's builder, C)
SUBQ_CAPTURE = 2                    # GU subquest type whose flag word (table 0x162a760) is 0x81 = capture (C)
REM_EMPTY = struct.pack('<fI', 1.0, 1) + bytes(176)
LBT = 828                           # 4U Large Beast Tear (11144's delivery)
IODROME_4U = 14
SET_BASE = 80
# k = index in allocations.toml quests; num = 4U quest; tpl / tpl_stage as Emerald's; star / tier = GU star / rank tier;
# roles = per boss in spawn order (GU quest, slot, GU em of that record); intruders = per kept 4U intruder em; sub =
# ('break', 4U em, 4U part, GU code) | ('deliver', 4U item) | ('frenzy', 4U em) | ('capture', 4U em); objective 'hunt' /
# 'all3' (4U +0xA0 8 with three targets: GU type 3); fee_tpl = the template's money (its fee is not 4U's); money_tpl =
# another GU quest's money words; frenzy = {4U em: 4U state} (rows module/frenzy.c needs: OPEN)
QUESTS = [
    dict(k=0, num=1020, tpl=1012, tpl_stage=2, star=10, tier=5, roles=[(1040, 0, 0x2)],
         sub=('frenzy', EM_4U), sub_money=1001, money_tpl=1040, fee_tpl=True, frenzy={EM_4U: 1}, gate=True),
    dict(k=1, num=10804, tpl=11109, star=11, tier=5, roles=[(11107, 0, 0x41)],
         intruders={20: (11109, 3, 0x41), 19: (11108, 3, 0x17)},
         sub=('break', EM_4U, 2, 1), fee_tpl=True, frenzy={20: 1, 19: 1}, gate=False),
    dict(k=2, num=10817, tpl=11105, tpl_stage=3, star=11, tier=5, roles=[(11105, 0, 0x22)] * 2,
         sub=('deliver', LBT), sub_money=11107, fee_tpl=True, frenzy={20: 1, EM_4U: 1}, gate=False),
    dict(k=3, num=10832, tpl=11107, star=11, tier=5, roles=[(11105, 0, 0x22)] * 3, objective='all3',
         sub=('capture', IODROME_4U), sub_money=11112, fee_tpl=True, frenzy={EM_4U: 1, 23: 1},
         gate=False),
]
_SETS = {}


def species_bytes(R, gid, hub, tier):
    """(byte 9, byte 10) of GU's boss records of species gid: Pink Rathian's rule"""
    here, every = collections.Counter(), collections.Counter()
    for qid in list(range(101, 1100)) + list(range(10001, 11500)):
        p = '/nativeNX/loc/arc/quest/q%07d.arc' % qid
        if p not in R.files: continue
        d = DS.quest_data(R, qid)
        for r in DS.boss_records(d):
            if r[0] == gid and r[1] == 0:
                every[(r[9], r[10])] += 1
                if (qid >= 10000) == hub and d[0x13] == tier: here[(r[9], r[10])] += 1
    assert every, hex(gid)
    c = here or every
    return max(c, key=lambda v: (c[v], every[v]))


def gu_of(em, qid, ems):
    """(the GU ID a boss record names, its GU ID at spawn) of a 4U em in quest qid"""
    if em == EM_4U:
        return (ALT_ID if qid in ALT_QUESTS else BOSS_ID), EM_ID
    if em in GUEST:
        g = alloc.monster(GUEST[em])
        assert qid in g.get('guest_in', []), (GUEST[em], qid, 'not in its guest_in')
        return g['standin_id'], g['standin_id']
    gid = ems[NAME_4U.get(em, msg4u('eng')['emName'][em])]
    assert gid != (ALT_ID if qid in ALT_QUESTS else BOSS_ID), (qid, hex(gid), 'a GU boss with its stand-in ID')
    return gid, gid


def set_name(stage, gid, k, slot):
    assert k < 4 and slot < 5, (k, slot)
    return 'b_m%02dem%03d_%02d' % (stage, gid & 0xff, SET_BASE + 5 * k + slot)


def other_sets(R):
    """{setEmMain path: {data, ...}} of every other package's built quest arcs and GU's own quest arcs"""
    out = collections.defaultdict(set)
    pat = os.path.join(ROOT, '%s', '*', '*', 'romfs', 'nativeNX', 'loc', 'arc', 'quest', 'q*.arc')
    for p in sorted(glob.glob(pat % 'monsters') + glob.glob(pat % 'maps') + glob.glob(pat % 'shared')):
        if os.path.abspath(p).startswith(os.path.abspath(MON) + os.sep): continue
        for name, (t, d) in arc_files(open(p, 'rb').read()).items():
            if t == T_SET: out[name].add(d)
    for f in R.files:
        if f.startswith('/nativeNX/loc/arc/quest/q') and f.endswith('.arc'):
            for name, (t, d) in arc_files(R.read(f)).items():
                if t == T_SET: out[name].add(d)
    return out


_ICONS = {}


def gu_icon(R, gid):
    """GU's board icon of monster gid: that of the first GU quest (by ID) whose first boss it is (C)"""
    if gid not in _ICONS:
        for qid in list(range(101, 1100)) + list(range(10001, 11500)):
            if '/nativeNX/loc/arc/quest/q%07d.arc' % qid not in R.files: continue
            d = DS.quest_data(R, qid)
            if struct.unpack_from('<H', d, 0x64)[0] == gid and d[0xD6]:
                _ICONS[gid] = d[0xD6]
                break
    assert gid in _ICONS, hex(gid)
    return _ICONS[gid]


def boss_icon(R, em, qid, ems):
    if em == EM_4U: return ICON
    if em in GUEST: return alloc.board_byte(alloc.monster(GUEST[em])['ui_icon'])
    return gu_icon(R, gu_of(em, qid, ems)[1])


def build(R, ems, gu_item, names, zmap, others, out, spec, hp_table=None):
    k, num, tpl_id = spec['k'], spec['num'], spec['tpl']
    qid = ALLOC['quests'][k]
    sid, m4 = '%07d' % qid, 'm%05d' % num
    village = qid < 10000
    assert village == bool(spec['gate']), (qid, 'village: gate')
    q4 = DS.quest_4u(num)
    sp = DS.spawns_4u(q4)
    angs = tour4u.boss_angles_4u(q4)
    assert len(angs) == len(sp) and all(s[3][3] == 0 for s in sp), (m4, 'spawn records')
    bosses = [dict(em=s[0], count=s[1], area=s[2], pos=s[3][:3], ang=a, round=r, frenzy=s[6], block=i, slot=i,
                   role=spec['roles'][i])
              for i, (s, r, a) in enumerate(zip(sp, DS.rounds(sp), angs))]
    assert len(bosses) == len(spec['roles']) and all(b['count'] == 1 for b in bosses) and \
        EM_4U in [b['em'] for b in bosses] and (len({s[4] for s in sp}) == 1 or len(sp) > 2), (m4, sp)
    intr, dropped, states = [], [], []
    o = struct.unpack_from('<I', q4, tour4u.INTRUDERS_4U)[0]
    if o and struct.unpack_from('<I', q4, o)[0] != 0xffff:
        e = o
        while struct.unpack_from('<I', q4, e)[0] != 0xffff:
            states.append(q4[e + 4 + 0xF])
            e += 0x2C
        entries = tour4u.intruders_4u(q4)
        assert len(entries) == len(states), m4
        for i, ((w, em, area, pos, ang), st) in enumerate(zip(entries, states)):
            if not w: continue
            if em in NO_GU:
                dropped.append((w, em, st))
                continue
            intr.append((w, em, area, pos, ang, 2 + i, st))
    assert sorted(e for _, e, *_ in intr) == sorted(spec.get('intruders', {})), (m4, intr)
    if intr:
        assert sum(w for w, *_ in intr) + sum(w for w, *_ in dropped) == 100 and \
            len(intr) <= len(quest4u.INTRUDER_SLOTS) and len(bosses) <= quest4u.INTRUDER_SLOTS[0], (m4, intr)
        tot = sum(w for w, *_ in intr)
        weights = [round(100 * w / tot) for w, *_ in intr]
        weights[0] += 100 - sum(weights)
        for (w, em, area, pos, ang, block, st), slot, gw in zip(intr, quest4u.INTRUDER_SLOTS, weights):
            bosses.append(dict(em=em, count=1, area=area, pos=pos, ang=ang, round=0, frenzy=st, block=block, slot=slot,
                               role=spec['intruders'][em], weight=gw, weight4=w))
    # frenzy: 4U's state per spawn, asserted against the spec; module/frenzy.c rows are module work (OPEN): listed
    kept = {}
    for b in bosses:
        if not b['frenzy']: continue
        assert spec.get('frenzy', {}).get(b['em']) == b['frenzy'], (m4, 'frenzy of', b['em'], b['frenzy'])
        kept[b['em']] = b
    assert set(kept) == set(spec.get('frenzy', {})), (m4, set(kept), spec.get('frenzy'))
    rows = ['{%d, %#x, %d, %d}' % (qid, gu_of(em, qid, ems)[1], b['frenzy'], b['slot'] + 1 if 'weight' in b else 0)
            for em, b in kept.items()]
    stage = STAGE_GU[q4[0xC4]]
    tpl = arc_files(R.read('/nativeNX/loc/arc/quest/q%07d.arc' % tpl_id))
    objs, sub4 = DS.objectives_4u(q4)

    # --- questData: the template's (rank, board, start area, flags, money), then 4U's values
    qd = bytearray(tpl['loc\\quest\\questData\\questData_%07d' % tpl_id][1])
    assert len(qd) == quest4u.QD_SIZE and qd[0x14] == spec.get('tpl_stage', stage), (tpl_id, 'not on the stage')
    assert (qd[0x11], qd[0x12], qd[0x13], qd[0x10]) == (10, spec['star'], spec['tier'], spec.get('type', 0)) and \
        (tpl_id < 10000) == village, (tpl_id, 'board / star / rank tier / type / board family')
    assert not struct.unpack_from('<H', qd, 0x16F)[0] & URGENT, (tpl_id, 'template is an urgent quest')
    spawn_t = qd[0xB2]
    qd[0xB2] = 0
    assert not any(qd[0xAD:0xCC]), (tpl_id, 'template with more spawn settings than the +0xA8 condition')
    if len(sp) > 2:                        # docstring: Template (11145; the Desert Seltas Queen's rule, issue #53)
        qd[0x10] = 5
        for b in bosses:
            b['round'] = 0
    if qd[0x10] == 5:
        waves = [sum(1 for s in sp if s[4] == li) for li in sorted({s[4] for s in sp})]
        qd[0xB2] = quest4u.spawn_type(waves)
        spawn_t = 'type 5 spawn type %d (template %d) for 4U waves %s' % (qd[0xB2], spawn_t, waves)
    else:
        assert not spawn_t, (tpl_id, 'a spawn type outside a type-5 quest')
        spawn_t = 'no spawn type'
    assert not any(r[0] and r[2] for r in DS.boss_records(qd)), (tpl_id, 'template with a Hyper record')
    fee4, fee_t = struct.unpack_from('<I', q4, 0xA4)[0], struct.unpack_from('<I', qd, 0x31)[0]
    assert (fee4 == fee_t) != bool(spec.get('fee_tpl')), (tpl_id, 'fee', fee4, fee_t)
    if spec.get('money_tpl'):              # another GU quest's money words (docstring: Template, 1071)
        mq = DS.quest_data(R, spec['money_tpl'])
        assert (mq[0x12], mq[0x13], mq[0x1F]) == (qd[0x12], qd[0x13], 1) and (spec['money_tpl'] < 10000) == village, (
            'money_tpl of another star / rank / objective', spec['money_tpl'])
        qd[0x31:0x55] = mq[0x31:0x55]
    qd[0x14] = stage
    struct.pack_into('<I', qd, 0x0C, qid)
    qd[0x16] = struct.unpack_from('<I', q4, 0xB4)[0]       # minutes (4U)
    qd[0xA8:0xAD] = bytes(5)
    # objectives
    targets = [b['em'] for b in bosses if 'weight' not in b]
    kind = spec.get('objective', 'hunt')
    qd[0x1F:0x29] = bytes(10)
    if kind == 'all3':                     # 4U's hunt all of three: GU type 3, rule 0, no target (Berserk's 11254)
        assert q4[0xA0] == 8 and len(objs) == 1 and objs[0][0] == 1 and objs[0][1] in targets and \
            len(targets) == 3, (m4, objs, targets)
        qd[0x1D], qd[0x1F] = 0, 3
        qd[0x10] = HUNT_ALL_CAT
    else:
        assert all(t == 1 for t, _, _ in objs) and 1 <= len(objs) <= 2, (m4, objs)
        assert q4[0xA0] in (2, 3) and sorted(e for _, e, n in objs for _ in range(n)) == sorted(targets), (m4, objs)
        qd[0x1D] = len(objs) - 1
        for i, (t, e, n) in enumerate(objs):
            struct.pack_into('<BHH', qd, 0x1F + 5 * i, 1, gu_of(e, qid, ems)[1], n)
    # subquest
    sub = spec['sub']
    if sub[0] == 'break':
        assert sub4 == (0x204, sub[1], sub[2]), (m4, 'the 4U subquest is not this wound', sub4)
        struct.pack_into('<BHH', qd, 0x29, 8, gu_of(sub[1], qid, ems)[1], sub[3])
    elif sub[0] == 'deliver':
        assert sub4[:2] == (2, sub[1]) and 1 <= sub4[2] <= 99, (m4, 'the 4U subquest is not this delivery', sub4)
        item = gu_item(sub[1])
        assert item is not None, (m4, '4U item %d has no GU item' % sub[1])
        struct.pack_into('<BHH', qd, 0x29, 5, item, sub4[2])
    elif sub[0] == 'frenzy':
        assert sub4[:2] == (0x4004, sub[1]) and sub[1] in kept, (m4, sub4)
        struct.pack_into('<BHH', qd, 0x29, quest4u.SUBQ_FRENZY, gu_of(sub[1], qid, ems)[1], sub4[2])
    else:                                  # capture n of a large monster: GU type 2 {GU ID, n} (docstring: Subquest)
        assert sub[0] == 'capture' and sub4 == (0x81, sub[1], 1), (m4, sub4)
        struct.pack_into('<BHH', qd, 0x29, SUBQ_CAPTURE, gu_of(sub[1], qid, ems)[1], sub4[2])
    money_kind = {quest4u.SUBQ_FRENZY: 8, SUBQ_CAPTURE: 1}.get(qd[0x29], qd[0x29])
    tsub = tpl['loc\\quest\\questData\\questData_%07d' % tpl_id][1][0x29]
    if tsub == money_kind:
        assert 'sub_money' not in spec, (tpl_id, 'the template has this kind of subquest: its own sub money')
        sub_money = 'the template\'s'
    else:
        mq = DS.quest_data(R, spec['sub_money'])
        assert (mq[0x12], mq[0x29]) == (qd[0x12], money_kind) and (mq[0x13] == qd[0x13] or village) and \
            (spec['sub_money'] < 10000) == village, ('sub money quest of another star / rank / kind', spec['sub_money'])
        assert not any(r[0] and r[2] for r in DS.boss_records(mq)), ('sub money of a Hyper quest', spec['sub_money'])
        for o in (0x3D, 0x49, 0x51):
            qd[o:o + 4] = mq[o:o + 4]
        sub_money = 'GU q%d\'s' % spec['sub_money']
    # supply box as in 4U, village and hub (2026-12-14, docstring: Supply box)
    supp = quest4u.box_4u(qd, q4, text_4u('eng')[0], names)
    supp = DS.map_only_start(supp, names['Map'][0], m4)     # since 2026-12-14 a check only: the box stays 4U's
    box = 'the 4U box'

    # --- boss records
    recs, info = [bytes(13)] * 5, []
    for b in bosses:
        named, spawn = gu_of(b['em'], qid, ems)
        rq, rs, rem = b['role']
        role = DS.boss_records(DS.quest_data(R, rq))[rs]
        assert role[0] == rem and role[1] == 0 and role[2] == 0 and role[3] <= 1, (rq, rs, role)
        f9, f10 = species_bytes(R, KECHA if b['em'] == EM_4U else spawn, not village, spec['tier'])
        hp = hp_table if (hp_table is not None and b['em'] == EM_4U) else role[4]
        size = DS.stats_block(q4, b['block'])[0] or 100
        recs[b['slot']] = struct.pack('<HBBBBBBBHBB', named, 0, 0, role[3], hp, role[5], role[6], role[7], size,
                                      f9, f10)
        info.append('slot %d %#x %d/%d/%d (q%d slot %d) size %d bytes 9 / 10 %d / %d round %d%s' % (
            b['slot'], named, hp, role[5], role[6], rq, rs, size, f9, f10, b['round'],
            ' weight %d' % b['weight'] if 'weight' in b else ''))
    qd[0x64:0x64 + 65] = b''.join(recs)
    flags = struct.unpack_from('<H', qd, 0x16F)[0]
    if intr:
        chance, minute, start = tour4u.intrude_4u(q4)
        ws = [b['weight'] for b in bosses if 'weight' in b]
        qd[0xCC:0xD5] = bytes([chance, minute, start, 0, 0, 0] + ws + [0] * (3 - len(ws)))
        flags |= INTRUDER_FLAG
    else:
        qd[0xCC:0xD5] = bytes(9)
        flags &= ~INTRUDER_FLAG
    struct.pack_into('<H', qd, 0x16F, flags)
    tic = [boss_icon(R, b['em'], qid, ems) for b in bosses if 'weight' not in b]   # the bosses' icons in spawn order
    if kept:
        quest4u.board_icons(qd, tic, q4)
    else:
        has = intr and any(recs[s] != bytes(13) for s in quest4u.INTRUDER_SLOTS)
        qd[0xD6:0xDB] = bytes((tic + [quest4u.INTRUDER_ICON] * bool(has) + [0] * 5)[:5])
    for i, lang in enumerate(quest4u.QLANGS):
        qd[0xDF + 20 * i:0xDF + 20 * (i + 1)] = ref(quest4u.T_GMD, '%s_%s' % (sid, lang))

    # --- questLink + resources
    tlink, tnames = DS.link_names(tpl, tpl_id)
    assert tnames[0] != 'b_m00em000_00', tpl_id
    base_set = tpl['quest\\boss\\setEmMain\\' + tnames[0]][1]
    res, setrefs = [], ['b_m00em000_00'] * 5
    for b in bosses:
        se = bytearray(base_set)
        (x, y, z), rot = b['pos'], tour4u.degrees(b['ang'])
        struct.pack_into('<I', se, 8, b['round'])
        struct.pack_into('<I4f', se, 0x0C, b['area'], rot, x, y, z)
        n = set_name(stage, gu_of(b['em'], qid, ems)[0], k, b['slot'])
        path = 'quest\\boss\\setEmMain\\' + n
        assert path not in tpl, ('setEmMain name taken by the template', n)
        assert _SETS.setdefault(n, bytes(se)) == bytes(se), ('setEmMain %s differs between quests' % n)
        assert others.get(path, {bytes(se)}) == {bytes(se)}, ('setEmMain %s differs from another quest\'s' % n)
        res.append((path, T_SET, bytes(se)))
        setrefs[b['slot']] = n
    res.append(('quest\\boss\\setEmMain\\b_m00em000_00', T_SET, tpl['quest\\boss\\setEmMain\\b_m00em000_00'][1]))
    esl_data, nzak, zak_out = DS.esl_4u(q4, zmap)
    esl = ['z_m%02dd_%d' % (stage, qid), 'z_m00d_000', 'z_m00d_000']
    res.append(('quest\\zako\\emSetList\\' + esl[0], T_ESL, esl_data))
    res.append(('quest\\zako\\emSetList\\z_m00d_000', T_ESL, tpl['quest\\zako\\emSetList\\z_m00d_000'][1]))
    ptr = lambda o: struct.unpack_from('<I', q4, o)[0]
    rrows = {'rem_%sa' % m4: REWARD_ROWS_4U[0], 'rem_%sb' % m4: REWARD_ROWS_4U[1]}
    sub_name = 'rem_%sa' % m4
    if ptr(SUB_ROW_4U) and ptr(SUB_ROW_4U) != ptr(REWARD_ROWS_4U[0]):
        sub_name = 'rem_%ss' % m4
        rrows[sub_name] = SUB_ROW_4U
    rems = {name: quest4u.rem_4u(q4, row, gu_item) for name, row in rrows.items()}
    assert not set(rems) & set(tnames), 'reward row names taken by the template'
    rems['rem_000000'] = REM_EMPTY
    assert tpl.get('quest\\rem\\rem_000000', (0, REM_EMPTY))[1] == REM_EMPTY, "GU's rem_000000 is not the empty row"
    rem = ['rem_%sa' % m4, 'rem_%sb' % m4, 'rem_000000', 'rem_000000', sub_name]
    for r in sorted(set(rem)):
        res.append(('quest\\rem\\' + r, T_REM, rems[r]))
    res.append(('quest\\supp\\supp_' + sid, T_SUPP, supp))
    plus = tnames[14]
    res.append(('quest\\plus\\questPlus_' + plus, T_PLUS, tpl['quest\\plus\\questPlus_' + plus][1]))
    link = tlink[:8] + b''.join(ref(T_SET, n) for n in setrefs) + b''.join(ref(T_ESL, n) for n in esl)
    link += b''.join(ref(T_REM, r) for r in rem) + ref(T_SUPP, 'supp_' + sid) + ref(T_PLUS, plus)
    assert len(link) == 308

    t4 = text4u(q4)
    gmds = quest4u.quest_gmds(tpl, tpl_id, sid, t4)
    qd = bytes(qd)
    quest4u.write(out, quest4u.assemble(res, link, gmds, qd, sid))
    gate_ems = [gu_of(b['em'], qid, ems)[1] for b in bosses if b['em'] != EM_4U]
    conds = quest_gates.gates([e for e in gate_ems if e not in GATE_SKIP]) if spec['gate'] else []
    print('quest %d = 4U %s (tpl q%d): star %d class %d type %d (%s) stage %d, %d min, objective %s rule %d, money %s '
          '(4U fee %d%s), sub %s (money %s); box %s; bosses %s; icons %s; small monsters %d%s%s; gate %s' % (
              qid, m4, tpl_id, qd[0x12], qd[0x13], qd[0x10], spawn_t, stage, qd[0x16], qd[0x1F:0x29].hex(' '),
              qd[0x1D], list(struct.unpack_from('<9I', qd, 0x31)), fee4,
              ', money words of q%d' % spec['money_tpl'] if spec.get('money_tpl') else
              ', the template\'s money' if spec.get('fee_tpl') else '', qd[0x29:0x2E].hex(' '), sub_money, box, info,
              list(qd[0xD6:0xDB]), nzak, ' (left out: %s)' % ', '.join(zak_out) if zak_out else '',
              '; intruders +0xCC %s' % qd[0xCC:0xD5].hex(' ') if intr else '',
              [quest_gates.describe(c) for c in conds] or 'none'))
    print('  frenzy rows needed in module/frenzy.c s_quests (OPEN, module work): %s' % (rows or 'none'))
    return qid, conds, rows


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--hp-table', type=int, help='its vital (HP) table byte instead of the role\'s (shorter tests)')
    ap.add_argument('--out', default=os.path.join(MON, 'romfs'))
    ap.add_argument('--only', type=int, help='build only this GU quest ID')
    a = ap.parse_args()
    R = RomFS(paths.GU_ROMFS)
    names = DS.gu_names(R)
    by_name = {n: ids[0] for n, ids in names.items()}
    mats = items_em065_01.materials(R)
    names4 = text_4u('eng')[0]
    ours = {k: ALLOC['items'][0] + i for i, k in enumerate(items_em065_01.ITEMS_4U)}
    ours.update(items_em065_01.OTHER_4U_GU)

    def gu_item(k):
        if k in ours: return ours[k]
        if names4[k] in by_name: return by_name[names4[k]]
        print('reward: 4U %d %s has no GU item (left out)' % (k, names4[k]))
        return None
    assert mats.gu_item(items_em065_01.ITEMS_4U[0]) == ALLOC['items'][0]
    ems = tour4u.gu_ems(R)
    zmap = DS.small_gu()
    others = other_sets(R)
    gates, rows = {}, []
    assert len(QUESTS) == len(ALLOC['quests']) and [s['k'] for s in QUESTS] == list(range(len(QUESTS)))
    for spec in QUESTS:
        if a.only in (None, ALLOC['quests'][spec['k']]):
            q, c, r = build(R, ems, gu_item, names, zmap, others, a.out, spec, a.hp_table)
            rows += r
            if c: gates[q] = c
    print('frenzy rows needed (OPEN, module/frenzy.c s_quests; Ash\'s own 0x141 also needs a start row for its class): '
          '%s' % ', '.join(rows))
    if a.only is None:
        print('wrote', portdata.write_section(NAME, quest_gates.section(gates), 'quest'))


if __name__ == '__main__':
    main()
