"""build_em092_quest.py : Dah'ren Mohran's six 4U quests for MHGU (three village, three hub), appended to GU's quest
list by the core (module/quest.c quest_group_append; allocations.toml quests + quest_append), all on the Great Desert
(maps/4u/great_desert: 4U m06 as an alias of GU stage 26, folder m33). Builder = Rusted Kushala Daora's
(monsters/4u/rusted_kushala_daora/tools/build_em024_01_quest.py) with its own-row stat rule (porting guide) and 4U's supply
boxes (Ash Kecha Wacha's village rule, here for every quest). C = read in code / data, S = strong, G = guess.

  build_em092_quest.py [--hp-table N] [--out DIR] [--only ID]

Writes (default DIR = monsters/4u/dahren_mohran/romfs), per quest: the quest arc, loose questData / questLink and the 7
GMDs (tools/quest4u.py assemble / write); and gen/QGAT-quest.sec (no gates).

Quests (C, every 4U quest of quest00 / 01.arc that spawns em 46, 2026-12-10; all on 4U stage 6, 35 min, one em-46 spawn,
4U board icon 47):
  648    m00608 caravan 6 "Advanced: Shipping Out" (low, rank byte 1)        -> village 9 High Rank
  649    m02607 caravan 6 "Advanced: Fleet Action" (low)                       -> village 9 High Rank
         (the maintainer, 2026-12-18: village 6 reads as Low Rank; both were on village 6 class 3)
  1072   m01012 caravan 10 "Advanced: Moving Mountains" (G, rank byte 3)       -> village 10 (G class)
  10345  m10325 guild 3 "Advanced: Sand Sailor" (low)                          -> hub 3
  10676  m10707 guild 7 "Advanced: Fleet Action" (high, rank byte 2)           -> hub 7 (star byte 7; ID 106NN: no 107NN free)
  10677  m10717 guild 7 "Advanced: More Mohran" (high)                         -> hub 7
  11150  m60206 event (DLC) "Desert Strike" (star 10 = G)                     -> hub G4 (star byte 14, ID 111NN)
  11151  m62206 event (DLC) "Bonus: Into Eternity!" (star 10 = G)             -> hub G4 (star byte 14, ID 111NN)
  10350  m60011 event (DLC, rank byte 1 = low; the 4U quest batch, 2026-12-18) -> hub 3 (as m10325: template q10331)
  The two event quests (2026-12-14) come from the user's 4U DLC extdata (tools/extdata4u.py; folder: $EXTDATA_4U, else
  dump/4u/extdata_4u), placed as Stygian Zinogre's / Dalamadur's event quests (4U G event -> GU hub G4), template q11413
  (GU hub G4 Kushala Daora, Rusted Kushala Daora's template). "Bonus" (C, the two files compared): m62206 has m60206's
  money, minutes, supply box and size, LOWER HP / attack / other rows, no subquest (m60206: wound / sever code 2, the
  blowhole, restored 2026-12-14), and its reward row A adds Instructor's Ticket (4U 1880: no GU item, left out, logged). What
  4U's "Bonus" label means beyond that is not read (G).
  Left out: m00100 (no text, fee 0: an unused test record). m02607 is a real caravan quest (4U board tables list it next
  to m00608, C), not a copy of m10707: other subquest, money and stats (study, allocations.toml).
Sources:
  Template     GU Kushala Daora quests of the same board, star and kind (Kushala = GU's elder of the same rank band):
               village 9 q915 (Kirin: GU has no village 9 Kushala quest), village 10 q1009, hub 3 q10331,
               hub 7 q10756, hub G4 q11413: board, star / class bytes, flags, +0x1A,
               GMD unk word, re-staged to 26. Its subquest cleared, 4U's set where 4U has one (below).
  Boss record  the stand-in Lao-Shan Lung (allocations.toml standin_id 0xc), swapped to 0x5c at spawn; its species bytes
               (restore +3, +7, size table +9, stamina +10) from GU's own Lao-Shan quest q11319 (1 / 0 / 0 / 3, C);
               size % 4U's. The objective names 0x5c.
  Stat rows    the 4U quest's own em_nando_tbl rows (porting guide): per column the GU row whose value equals the 4U
               row's (HP column 0, attack column 1, the other row by all 6 other columns), else the nearest (logged).
  Money        4U's fee / reward; academy points and HRP = the 4U reward x the template's ratio, rounded to 10.
  Spawn        setEmMain = the template's with 4U's spawn record (area, yaw, x / y / z): the map package ships 4U m06's
               areas 0..2 as the alias' 0..2 with 4U's world coordinates (maps/4u/great_desert), so 4U's point is valid.
  Start area   0 (4U m06's camp a00, the alias' area 0).
  questPlus    quest4u.battlequarters_plus(the template's plain one) under questPlus_<qid % 10000>: Dragonator usable at
               once, reuse 600 s (= 4U m06's, maps/4u/great_desert plan), Fortress HP 1000 / 1000 = 4U's Dragonship
               integrity (C: 4U's quest setup stores 1000 into sQuest+0xad4c for every quest, 0x69c3ac / 0x69c3d0;
               its HUD lines at 500 / 300 / 100 = 50 / 30 / 10 %). GU lowers FortHpS in siege phase 1, which GU's
               quest setup sets on stage 26 (0x3acbb8) and so on this alias; Dah'ren's ship hits {30, 60, 120, 20}
               go through GU's 0x3aec00 (module em092_act7a.c).
  Supply box   4U's own box as 4U gives it (2026-12-14, user rule "supply box as in 4U"; quest4u.box_4u): its start
               box, its deliveries by 4U's trigger records (questData +0x58..+0x63: time -> GU type 1, after the
               subquest -> GU type 4); a 4U item GU lacks is left out (Torch), Ballista Binder -> GU One-shot Binder
               (substitute), both logged. m01012's delivery after the subquest is NOT written (its subquest is dropped,
               below: GU's type 4 would never come; logged).
  Rewards      rows A / B from 4U (row A with 4U's repel list as a condition-4 group, quest4u.rem_4u); slots 2 / 3 = GU's
               empty rem_000000; slot 4 (the subquest's) = 4U's subquest row (+0x24, else row A: Azure Rathalos' rule)
               where the subquest is kept, else rem_000000. Items: its own materials -> GU 3173.. (items_em092.py), the
               rest by English name; a 4U item GU lacks is left out, logged.
  Subquest     (2026-12-14, restored) 4U 0x204 {em 46, part} -> GU type 8 {0x5c, code}: code = the GU break group digit
               of the part's dtbparts break record (module/em092_slots.c break_install, C: part 0 horn -> group 1,
               part 2 blowhole -> group 3; GU's 0x3a6f54 reads the code as break group digits, Gogmazios' rule, S:
               confirmed in game on Gogmazios' own records): "break the horn" m00608 / m10325 / m10707 -> code 1,
               "wound the blowhole" m02607 / m60206 -> code 3. Sub money (+0x3D, +0x49, +0x51): the hub templates'
               own (Kushala type 8: q10331 / q10756 / q11413); village 6 = GU q620's (village 6 hunt with a type-8
               subquest, class 0: GU has no village 6 class-3 quest with one; porting guide "the sub money of a GU
               quest of the rank with that kind"). 4U's own sub money (4200 ...) is not used (GU's, as every builder).
               m01012's "slay 5 Delex" stays DROPPED (DEVIATION): Delex cannot spawn in GU (the core drops its records),
               so the subquest could never be cleared. m10717 / m62206 have none.
  Small monsters 4U's first set per area; Delex (every quest) has no GU monster: left out (DEVIATION, logged).
  Gate         none: GU has no Dah'ren Mohran (tools/quest_gates.py rule: gates only wait for GU monsters).
  Frenzy / intruders: none in 4U (asserted).
  setEmMain    b_m26em012_VV with VV = SET_BASE + k, one content per name over this builder's quests, every other
               package's built quest arcs and GU's own (asserted).
  Text         4U's (5 languages; chT / chS from lang/zh_*.toml [quests], else English).
"""
import argparse, collections, glob, os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/dahren_mohran
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import paths                        # noqa: E402
sys.path.insert(0, paths.GU_PY)
import alloc, arcpack, extdata4u, portdata, quest4u, quest_gates, tour4u   # noqa: E402
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'monsters', '4u', 'desert_seltas', 'tools'))
import build_seltas_quest as DS     # noqa: E402
from items4u import EXE, EXE_BASE, text_4u   # noqa: E402
from quest4u import (arc_files, text4u, ref, T_SET, T_ESL, T_REM, T_SUPP, T_PLUS, REWARD_ROWS_4U, SUB_ROW_4U,  # noqa
                     NANDO_4U)
from romfs import RomFS             # noqa: E402

NAME = 'dahren_mohran'
ALLOC = alloc.monster(NAME)
EM_ID, BOSS_ID = ALLOC['em_id'], ALLOC['standin_id']   # 0x5c; Lao-Shan Lung 0xc, swapped at spawn
EM_4U = 46
STAGE_4U, STAGE = 6, 26
LAO_QUEST = 11319                   # GU's Lao-Shan Lung quest: the species bytes of its boss record
ICON = alloc.board_byte(ALLOC['ui_icon'])
REM_EMPTY = struct.pack('<fI', 1.0, 1) + bytes(176)
DELEX_4U = 62                       # 4U em of Delex (monsters/4u/delex): its set records go in as the port's small ID


def esl_records(esl):
    """offsets of the records of a GU emSetList (DS.esl_4u layout: 14 area offsets at +8, 'ESD' blocks, 36-byte
    records from block + 10)"""
    out = []
    for a in range(14):
        b = struct.unpack_from('<I', esl, 8 + 4 * a)[0]
        if not b: continue
        assert esl[b:b + 4] == b'ESD\0', b
        out += [b + 10 + 36 * k for k in range(struct.unpack_from('<H', esl, b + 8)[0])]
    return out


SHIP_HP_4U = 1000                  # 4U Dragonship integrity sQuest+0xad4c at quest setup (C: 0x69c3ac / 0x69c3d0)
URGENT = 0x1
INTRUDER_FLAG = 0x8
SET_BASE = 60
OTHER_4U_GU = {1643: 351}           # Strong Armor Sphere -> King Armor Sphere (GU has none: Gogmazios' / Rusted Kushala
                                    # Daora's substitute; m01012 row B). Caravan Ticket G (m01012 row B): no GU item, left
                                    # out (its 5 % to the row's most likely item, quest4u.rem_4u)
# 4U subquest 0x204 {em 46, part} -> GU type 8 code = the GU break group digit of that part's dtbparts break record
# (module/em092_slots.c break_install: part 0 = the horn -> group 1, part 2 = the blowhole -> group 3; GU's 0x3a6f54
# decodes the code as break group digits, Gogmazios' rule, confirmed in game there on its own records)
SUB_CODE = {0: 1, 2: 3}
SUB_MONEY_V9 = 905          # GU village 9 hunt with a type-8 subquest (2400 / 240 / 50, as every village 9 one): no
                            # village 9 type-1 quest has one, so a type-0 hunt's (was 620 on village 6)
# k = index in allocations.toml quests; num = 4U quest; tpl = GU template and its (type, board, star, class) bytes;
# sub = 4U part of its 0x204 subquest (restored as GU type 8), 'delex' = 4U's "slay 5 Delex" (dropped), None = none
QUESTS = [dict(k=0, num=608, tpl=915, bytes=(1, 10, 9, 3), sub=0, sub_money=SUB_MONEY_V9),
          dict(k=1, num=2607, tpl=915, bytes=(1, 10, 9, 3), sub=2, sub_money=SUB_MONEY_V9),
          dict(k=2, num=1012, tpl=1009, bytes=(1, 10, 10, 5), sub='delex'),
          dict(k=3, num=10325, tpl=10331, bytes=(1, 10, 3, 1), sub=0),
          dict(k=4, num=10707, tpl=10756, bytes=(1, 10, 7, 3), sub=0),
          dict(k=5, num=10717, tpl=10756, bytes=(1, 10, 7, 3), sub=None),
          dict(k=6, num=60206, tpl=11413, bytes=(1, 10, 14, 5), sub=2),      # 4U DLC event (extdata)
          dict(k=7, num=62206, tpl=11413, bytes=(1, 10, 14, 5), sub=None),   # 4U DLC event "Bonus" (extdata)
          dict(k=8, num=60011, tpl=10331, bytes=(1, 10, 3, 1), sub=0)]       # 4U DLC event, low (extdata)
EXTDATA = os.environ.get('EXTDATA_4U') or extdata4u.EXTDATA   # the user's 4U extdata folder (event quests)
_SETS = {}


def quest_4u(num):
    """a 4U quest by number: the ROM's (DS.quest_4u: loc/data/quest00.arc / quest01.arc), else the user's DLC extdata
    (event quests, tools/extdata4u.py; Stygian Zinogre's quest_4u)"""
    try:
        return DS.quest_4u(num)
    except KeyError:
        q = extdata4u.quest(num, EXTDATA)
        assert q[4:8] == b'v005' and struct.unpack_from('<H', q, 0xC0)[0] == num, num
        return q


def stat_rows(R, q4):
    """(HP, attack, other) GU rows equal (else nearest) to the 4U quest's own rows, and a trace"""
    res = {p: d for p, t, d in arcpack.read(R.read('/nativeNX/loc/arc/resident.arc'))[1]}
    gu = res['enemy\\resident\\em_nando_tbl']
    rows = [struct.unpack_from('<8f', gu, 16 + 32 * k) for k in range((len(gu) - 16) // 32)]
    exe = open(EXE, 'rb').read()
    r4 = lambda row: struct.unpack_from('<8f', exe, NANDO_4U - EXE_BASE + 32 * row)
    s = DS.stats_block(q4, 0)[1:]
    out, trace = [], []
    for col, row in zip((0, 1, None), s):
        v = r4(row)
        cost = (lambda k: abs(rows[k][col] - v[col])) if col is not None else \
            (lambda k: sum(abs(rows[k][c] - v[c]) for c in range(2, 8)))
        best = min(range(len(rows)), key=lambda k: (cost(k), abs(k - row)))
        out.append(best)
        trace.append('4U row %d -> GU %d%s' % (row, best, '' if cost(best) < 1e-3 else ' (nearest, off %.3f)' % cost(best)))
    return tuple(out), trace


def other_files(R, kinds):
    """{(type, name): {data, ...}} of the given resource types in every OTHER package's built quest arcs and GU's own
    (Rusted Kushala Daora's other_files, with this package's folder left out)"""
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


def supp_view(q4, log):
    """the 4U quest bytes for quest4u.supp_4u: m10717's box list claims 41 slots in one list (kind 0, no delivery; C)
    but holds its 27 items in slots 0..26 and nothing past slot 31: read as 32 slots (the same items; asserted)"""
    lst = struct.unpack_from('<I', q4, 8)[0]
    n, t = q4[lst + 1], struct.unpack_from('<I', q4, lst + 4)[0]
    if q4[lst] != 0 or n <= 32: return q4
    assert not any(struct.unpack_from('<H', q4, t + 4 * i)[0] for i in range(32, n)), 'items past slot 31'
    v = bytearray(q4)
    v[lst + 1] = 32
    log.append('supply: 4U list of %d slots, items only in the first 32: read as 32' % n)
    return bytes(v)


def without_sub_delivery(q4, log, why):
    """the 4U quest bytes with its type-3 (subquest cleared) delivery record removed: the GU quest has no subquest, so
    GU's type 4 would never come; the kind is left out of the box (quest4u.supp_4u logs it)"""
    v = bytearray(q4)
    for o in quest4u.SUPP_REC:
        if v[o + 1] == 3:
            v[o:o + 8] = bytes(8)
            log.append('supply: 4U kind %d (after the subquest) NOT written: %s' % (q4[o], why))
    return bytes(v)


def build(R, gu_item, names, others, lao, out, spec, hp_table=None):
    k, num, TPL = spec['k'], spec['num'], spec['tpl']
    qid = ALLOC['quests'][k]
    sid, m4 = '%07d' % qid, 'm%05d' % num
    q4 = quest_4u(num)
    log = []
    sp = DS.spawns_4u(q4)
    assert [(s[0], s[1]) for s in sp] == [(EM_4U, 1)], (m4, 'one em-46 spawn', sp)
    assert q4[0xC4] == STAGE_4U, (m4, 'stage', q4[0xC4])
    assert DS.intruder_4u(q4) is None, (m4, '4U intruders')
    objs, sub4 = DS.objectives_4u(q4)
    assert len(objs) == 1 and objs[0][1:] == (EM_4U, 1) and objs[0][0] in (1, 0x101), (m4, objs)
    area = sp[0][2]
    assert area in (1, 2), (m4, 'spawn area', area)
    tpl = arc_files(R.read('/nativeNX/loc/arc/quest/q%07d.arc' % TPL))

    # --- questData: the template's (rank, board, flags), then 4U's values
    qd = bytearray(tpl['loc\\quest\\questData\\questData_%07d' % TPL][1])
    assert len(qd) == quest4u.QD_SIZE and qd[0x1D] == 0, TPL
    assert tuple(qd[0x10:0x14]) == spec['bytes'], (TPL, 'type / board / star / rank tier', tuple(qd[0x10:0x14]))
    assert qd[0x1F] == 1 and struct.unpack_from('<H', qd, 0x22)[0] == 1 and not any(qd[0x24:0x29]), (TPL, 'one target')
    assert not struct.unpack_from('<H', qd, 0x16F)[0] & (URGENT | INTRUDER_FLAG), (TPL, 'urgent / intruders')
    assert not any(qd[0xA8:0xD5]), (TPL, 'spawn settings / intruders')
    t_fee, _, t_reward, _, t_acad, _, _, t_hrp, _ = struct.unpack_from('<9I', qd, 0x31)
    tsub, tmoney = qd[0x29], [bytes(qd[o:o + 4]) for o in (0x3D, 0x49, 0x51)]
    struct.pack_into('<I', qd, 0x0C, qid)
    qd[0x14], qd[0x15] = STAGE, 0
    qd[0x16] = struct.unpack_from('<I', q4, 0xB4)[0]       # minutes (4U)
    struct.pack_into('<BHH', qd, 0x1F, 1, EM_ID, 1)
    fee, reward, sub4u = struct.unpack_from('<III', q4, 0xA4)
    r10 = lambda v: int(round(v, -1))
    acad, hrp = r10(reward * t_acad / t_reward), r10(reward * t_hrp / t_reward)
    struct.pack_into('<9I', qd, 0x31, fee, 0, reward, 0, acad, 0, 0, hrp, 0)
    # subquest (docstring: Subquest): 4U's wound / break -> GU type 8 {real ID, break group}, sub money GU's
    sub, view = spec['sub'], supp_view(q4, log)
    qd[0x29:0x2E] = bytes(5)
    sub_money = 'none'
    if sub is None:
        assert sub4[0] == 0, (m4, 'a 4U subquest', sub4)
    elif sub == 'delex':
        assert sub4 == (0x101, DELEX_4U, 5), (m4, 'the 4U subquest is not slay 5 Delex', sub4)
        view = without_sub_delivery(view, log, "its subquest 'slay 5 Delex' is dropped (Delex cannot spawn in GU)")
    else:
        assert sub4 == (0x204, EM_4U, sub), (m4, 'the 4U subquest is not this wound', sub4)
        struct.pack_into('<BHH', qd, 0x29, 8, EM_ID, SUB_CODE[sub])
        if tsub == 8:
            assert 'sub_money' not in spec, (TPL, 'the template has this kind of subquest: its own sub money')
            for o, d in zip((0x3D, 0x49, 0x51), tmoney): qd[o:o + 4] = d
            sub_money = "the template's"
        else:
            mq = DS.quest_data(R, spec['sub_money'])
            assert mq[0x10] in (0, qd[0x10]) and (mq[0x12], mq[0x29]) == (qd[0x12], 8) and \
                spec['sub_money'] < 10000 and \
                TPL < 10000, ('sub money quest of another type / star / kind', spec['sub_money'])
            assert not any(r[0] and r[2] for r in DS.boss_records(mq)), ('sub money of a Hyper quest', spec['sub_money'])
            for o in (0x3D, 0x49, 0x51): qd[o:o + 4] = mq[o:o + 4]
            sub_money = "GU q%d's (class %d, this quest %d)" % (spec['sub_money'], mq[0x13], qd[0x13])

    # boss record: the stand-in with the 4U rows, Lao-Shan Lung's species bytes, 4U's size
    b = struct.unpack_from('<HBBBBBBBHBB', qd, 0x64)
    assert not any(qd[0x64 + 13:0x64 + 65]), (TPL, 'more than one boss record')
    (hp, atk, other), trace = stat_rows(R, q4)
    if hp_table is not None: hp = hp_table
    size = DS.stats_block(q4, 0)[0] or 100
    struct.pack_into('<HBBBBBBBHBB', qd, 0x64, BOSS_ID, 0, 0, lao[3], hp, atk, other, lao[7], size, lao[9], lao[10])
    qd[0xD6:0xDB] = bytes([ICON, 0, 0, 0, 0])
    for i, lang in enumerate(quest4u.QLANGS):
        qd[0xDF + 20 * i:0xDF + 20 * (i + 1)] = ref(quest4u.T_GMD, '%s_%s' % (sid, lang))

    # supply box: 4U's, its deliveries by 4U's trigger records (questData +0x58..+0x63; docstring: Supply box)
    supp = quest4u.box_4u(qd, view, text_4u('eng')[0], names, log=log.append)

    # --- questLink + resources
    tlink, tnames = DS.link_names(tpl, TPL)
    base_set = tpl['quest\\boss\\setEmMain\\' + tnames[0]][1]
    se = bytearray(base_set)
    x, y, z = sp[0][3][:3]
    rot = tour4u.degrees(tour4u.boss_angles_4u(q4)[0])
    struct.pack_into('<I', se, 8, 0)
    struct.pack_into('<I4f', se, 0x0C, area, rot, x, y, z)
    n = 'b_m%02dem%03d_%02d' % (STAGE, BOSS_ID & 0xff, SET_BASE + k)
    path = 'quest\\boss\\setEmMain\\' + n
    assert path not in tpl, ('setEmMain name taken by the template', n)
    assert _SETS.setdefault(n, bytes(se)) == bytes(se), ('setEmMain %s differs between quests' % n)
    assert others.get((T_SET, path), {bytes(se)}) == {bytes(se)}, ('setEmMain %s differs from another quest\'s' % n)
    empty_set = 'b_m00em000_00'
    setrefs = [n] + [empty_set] * 4
    assert ('quest\\boss\\setEmMain\\' + empty_set) in tpl, TPL
    res = [(path, T_SET, bytes(se)),
           ('quest\\boss\\setEmMain\\' + empty_set, T_SET, tpl['quest\\boss\\setEmMain\\' + empty_set][1])]
    # 4U's small sets with Delex (4U em 62) as the port monsters/4u/delex (its two area-1 points beside the ship, count
    # 255 -> 99): the core drops its records while Delex cannot spawn (module/small_port.c), so the quest runs as before
    zmap = dict(DS.small_gu())
    zmap[DELEX_4U] = alloc.monster('delex')['em_id']
    esl_data, nzak, zak_out = DS.esl_4u(q4, zmap)
    assert len(set(struct.unpack_from('<H', esl_data, o)[0] for o in esl_records(esl_data))) <= 6, \
        'more than 6 small species: GU lists 6 per quest (0x3aad08 -> preload 0x6a0988)'
    if zak_out: log.append('small monsters left out (no GU monster): %s' % sorted(set(zak_out)))
    esl = ['z_m%02dd_%d' % (STAGE, qid), 'z_m00d_000', 'z_m00d_000']
    res.append(('quest\\zako\\emSetList\\' + esl[0], T_ESL, esl_data))
    res.append(('quest\\zako\\emSetList\\z_m00d_000', T_ESL, tpl['quest\\zako\\emSetList\\z_m00d_000'][1]))
    rrows = {'rem_%sa' % m4: REWARD_ROWS_4U[0], 'rem_%sb' % m4: REWARD_ROWS_4U[1]}
    sub_rem = 'rem_000000'
    if qd[0x29]:                           # the subquest's row (GU slot 4) = 4U's (Azure Rathalos' rule)
        ptr = lambda o: struct.unpack_from('<I', q4, o)[0]
        sub_rem = 'rem_%sa' % m4
        if ptr(SUB_ROW_4U) and ptr(SUB_ROW_4U) != ptr(REWARD_ROWS_4U[0]):
            sub_rem = 'rem_%ss' % m4
            rrows[sub_rem] = SUB_ROW_4U
    rems = {name: quest4u.rem_4u(q4, row, gu_item) for name, row in rrows.items()}
    assert not set(rems) & set(tnames), 'reward row names taken by the template'
    assert tpl.get('quest\\rem\\rem_000000', (0, REM_EMPTY))[1] == REM_EMPTY, "GU's rem_000000 is not the empty row"
    rems['rem_000000'] = REM_EMPTY
    rem = ['rem_%sa' % m4, 'rem_%sb' % m4, 'rem_000000', 'rem_000000', sub_rem]
    res += [('quest\\rem\\' + r, T_REM, rems[r]) for r in sorted(set(rem))]
    res.append(('quest\\supp\\supp_' + sid, T_SUPP, supp))
    plus_d = quest4u.battlequarters_plus(tpl['quest\\plus\\questPlus_' + tnames[14]][1], fort_hp=SHIP_HP_4U)
    plus = '%04d' % (qid % 10000)
    assert (T_PLUS, 'quest\\plus\\questPlus_' + plus) not in others, ('questPlus name taken', plus)
    res.append(('quest\\plus\\questPlus_' + plus, T_PLUS, plus_d))
    link = tlink[:8] + b''.join(ref(T_SET, s) for s in setrefs) + b''.join(ref(T_ESL, s) for s in esl)
    link += b''.join(ref(T_REM, r) for r in rem) + ref(T_SUPP, 'supp_' + sid) + ref(T_PLUS, plus)
    assert len(link) == 308

    gmds = quest4u.quest_gmds(tpl, TPL, sid, text4u(q4))
    qd = bytes(qd)
    quest4u.write(out, quest4u.assemble(res, link, gmds, qd, sid))
    print('quest %d = 4U %s (tpl q%d): board %d star %d class %d stage %d, %d min, fee %d reward %d acad %d hrp %d; '
          '4U subquest %s (4U sub money %d) -> GU %s, sub money %s %s, sub row %s; box groups %s; boss %#x rows '
          '%d/%d/%d size %d (%s) area %d rot %.1f; questPlus %s; icons %s' % (
              qid, m4, TPL, qd[0x11], qd[0x12], qd[0x13], qd[0x14], qd[0x16], fee, reward, acad, hrp,
              '%x/%d/%d' % sub4, sub4u, qd[0x29:0x2E].hex(' ') if qd[0x29] else 'none', sub_money,
              [struct.unpack_from('<I', qd, o)[0] for o in (0x3D, 0x49, 0x51)], rem[4], qd[0x58:0x64].hex(' '),
              BOSS_ID, hp, atk, other, size, '; '.join(trace), area, rot, plus, list(qd[0xD6:0xDB])))
    for line in log: print('  ', line)
    return qid


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--hp-table', type=int, help='its vital (HP) table byte instead of the computed one (shorter tests)')
    ap.add_argument('--out', default=os.path.join(MON, 'romfs'))
    ap.add_argument('--only', type=int, help='build only this GU quest ID')
    a = ap.parse_args()
    R = RomFS(paths.GU_ROMFS)
    names = DS.gu_names(R)
    by_name = {n: ids[0] for n, ids in names.items()}
    names4 = text_4u('eng')[0]
    import items_em092
    first, last = ALLOC['items']
    assert last - first + 1 == len(items_em092.ITEMS_4U), 'allocations.toml items'
    ours = {k: first + i for i, k in enumerate(items_em092.ITEMS_4U)}
    assert not {names4[k] for k in ours} & set(by_name), 'a GU item has the name of one of its materials'
    assert names4[1643] == 'Strong Armor Sphere' and by_name.get('King Armor Sphere') == OTHER_4U_GU[1643], 'substitute'
    ours.update(OTHER_4U_GU)

    def gu_item(k):
        if k in ours: return ours[k]
        if names4[k] in by_name: return by_name[names4[k]]
        print('reward: 4U %d %s has no GU item (left out)' % (k, names4[k]))
        return None
    lao = DS.gu_record(R, LAO_QUEST, BOSS_ID)
    others = other_files(R, (T_SET, T_PLUS))
    assert len(QUESTS) == len(ALLOC['quests']) and [s['k'] for s in QUESTS] == list(range(len(QUESTS)))
    for spec in QUESTS:
        if a.only in (None, ALLOC['quests'][spec['k']]):
            build(R, gu_item, names, others, lao, a.out, spec, a.hp_table)
    if a.only is None:
        print('wrote', portdata.write_section(NAME, quest_gates.section({}), 'quest'))


if __name__ == '__main__':
    main()
