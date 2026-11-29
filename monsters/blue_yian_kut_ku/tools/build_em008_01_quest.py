"""build_em008_01_quest.py : Blue Yian Kut-Ku's 4U caravan quest for MHGU's village, and its copy for the hub (the user,
2026-11-29: a multiplayer quest too), appended to GU's quest list by the core (module/quest.c quest_group_append;
allocations.toml quests + quest_append). Builder rules: Black Diablos' (the Desert Seltas' readers,
monsters/desert_seltas/tools/build_seltas_quest.py), the village parts the Desert Seltas' village quest's (its 4U box
with one Map at the start), the intruders as GU's own (tools/tour4u.py), and a gate for the village quest only
(tools/quest_gates.py, section QGAT).

Hub copy 10450 (the user, 2026-11-29; Monoblos' hub copies are the precedent: 4U has no multiplayer quest of his): the
same 4U quest m00707 (text, map, time, intruders and their timing, subquest, rewards) on the board of GU's own High Rank
Yian Kut-Ku hub hunt, q10409 (hub 4 star, Ancestral Steppe, intruder slots: the template); 4-player rows: his = q10409's
Yian Kut-Ku (33 / 40 / 34, byte 7 2), Kecha Wacha = q10401's hub 4-star Kecha Wacha intruder (26 / 40 / 31), Deviljho
and Savage Deviljho = q10409's Deviljho intruder (40 / 72 / 56; G for Savage, GU has no hub 4-star Savage); GU's hub box
of q10409 (4 Maps, its delivery groups); sub money of q10411 (hub 4 star, the Steppe, a wound subquest: 1200 / 120 /
10); no gate (hub quests open with their star, the user's rule 2026-11-10). ID 10450: free (no file, no quest_group
entry, not in the catalog), past the 10435..10449 the Sunken Hollow quests of 0.3.1 used.

G2 quest 11255: an ADDITION, NOT A 4U QUEST (the user, 2026-11-29: "Ja, G★2 dazu", "mache dazu aber ein Vermerk").
No 4U quest file (quest00 / 01.arc) has a G-rank quest of his; in 4U his G materials come from the Everwood, which the
port leaves out (the 4U DLC event quests are not checked: no extdata dump). The quest gives his G materials (Blue
Kut-Ku Shard / Cortex) and so his G gear (Kut-Ku Z, the G ends of his weapon lines) a source. Built like the hub copy:
the same 4U quest m00707 (text, map, time, intruders and their timing, subquest); everything of the rank from GU's G2
quests (helpers quest-g2 + verify-quest-g2, scratch wf2/; C unless marked):
  - Template q11243 "Revenge from the Skies", GU's only G2 Yian Kut-Ku hunt (hub G2, Ancestral Steppe, board 10,
    entry 8, "wound Yian Kut-Ku's head" code 1). A DEVIATION from the "no Hyper template" rule: it is a Hyper quest
    without intruder slots, but apart from the boss records, the intruder bytes, the icons and flag bit 3 (all
    rewritten here) its questData equals q11226, the non-Hyper G2 Steppe hunt with intruders; its money 1000 / 9300 /
    750 is GU's lowest non-Hyper G2 level too (q11202 / q11224), only HRP 540 against 530.
  - Rows: his = GU's G2 one-target row 67 / 86 / 85 (q11226 slot 0, 25 of 27 non-Hyper G2 one-target hunts); Kecha
    Wacha = q11226 slot 2 (56 / 86 / 85), Deviljho = q11224 slot 4 (68 / 103 / 91, every GU G Deviljho intruder),
    Savage Deviljho = q11307 slot 4 (G3, 70 / 105 / 92: GU has no G1 / G2 Savage Deviljho, a DEVIATION as 10450's).
  - Box q11243's (= GU's G1 Kut-Ku box q11106: 4 Maps, First-aid Med+). Sub money q11202's 3000 / 300 / 50 (GU's
    non-Hyper G2 wound subquest at this money level; q11243's 3600 is a Hyper value), on stage 22 (sub_money_any_stage).
  - Rewards: a CONSTRUCTED row (4U has none for him at G): row A = m00707's row A with every High Rank item replaced
    by its 4U G form (G_OF_HR: Carapace -> Cortex, Scale+ -> Shard, Monster Keenbone -> Monster Slogbone, Inferno Sac
    -> Conflagrant Sac, Kut-Ku Webbing -> Kut-Ku Fellwing, no GU item: left out, its share to the most likely item),
    counts and chances kept; only items of 4U's G tables (the user's rule: no GU tickets, no other monsters'
    materials). Row B = 4U's own shared G Ancestral Steppe gathering row (m01020 = m10804 = m10805 = m10811). The
    sub row = row A, as m00707's. Carves and breaks: questData +0x30 = 4 (G) picks hagi s4 / BUI4, his 4U G tables.

  build_em008_01_quest.py [--hp-table N] [--out DIR]

Writes (default DIR = monsters/blue_yian_kut_ku/romfs) the quest arc, loose questData / questLink and the 5 GMDs
(tools/quest4u.py assemble / write), and gen/QGAT-quest.sec.

Quest (C, 4U quest file, notes/plan.md): his only 4U quest outside the Arena, m00707 "Singin' the Blues" (caravan 7,
High Rank, Ancestral Steppe): hunt a Blue Yian Kut-Ku, 50 minutes; subquest wound his head; intruders Kecha Wacha 78,
Deviljho 20, Savage Deviljho 2 (4U weights; 4U's emName calls em 43 "Deviljho" too: tour4u's NAME_4U), 30 % from
minute 5, the first check 10 %. Caravan -> village (the user's rule): 737, village 7 star, the board of GU's own High
Rank Yian Kut-Ku hunt q706.
Sources (C unless marked):
  GU template  q707 (village 7 star, Ancestral Steppe, a one-target hunt with intruder slots): stars / class bytes,
               board, start area, flags (+0x16F bit 3 = intruders), money, questPlus, GMD unk word.
  Boss records Blue Kut-Ku = q706's Yian Kut-Ku (restore 1, rows 28 / 34 / 13, byte 7 1): 4U's row
               28 is the row of every 4U caravan 7-star one-boss hunt of the star's own monsters (m00701 Daimyo,
               m00702 Emerald Congalala, m00708 Purple Gypceros, m00715 Cephadrome), and GU's village 7-star one-boss
               hunts all have 28 / 34 / 13 (q706, q707, q709, q710, q711). Intruders: GU's own village record of the
               species as an intruder, the nearest star: Kecha Wacha = q706's slot 2 (23 / 35 / 13, GU's every
               village 7-star intruder: Bulldrome, Great Maccao, Seltas); Deviljho = q622's slot 4 (village 6 star, 29 /
               72 / 53, GU's only village High Rank Deviljho intruder below 10 star); Savage Deviljho = the same record
               (G: GU has no village Savage Deviljho; its hub 6-star intruder rows 41 / 74 / 56 are 4-player rows).
               Bytes 9 / 10 per species (size table / stamina): the most common over GU's records of the same board
               family and rank tier (species_bytes; his village quest 3 / 1 like GU's village High Rank Yian Kut-Ku,
               the hub copy 4 / 1 like GU's hub High Rank).
  Names        Blue Kut-Ku = the stand-in Yian Kut-Ku (allocations.toml standin_id 0x8), swapped to 0x108 at spawn by
               module/main.c (no real Yian Kut-Ku in the quest).
  Intruders    4U's list (+0x30, tour4u.intruders_4u): weight per entry, slots 2..4; 4U's chance / first minute /
               first check (tour4u.intrude_4u) -> +0xCC / +0xCD / +0xCE, limits +0xCF..+0xD1 0 (as GU's village 7-star
               quests: 50 05 32 00 00 00 ..), weights +0xD2..+0xD4.
  Subquest     4U 0x204 {em 8, part 2} "wound his head" -> GU type 8 {0x8, code 1} (C: GU q318 / q10659 / q11243 "Wound
               Yian Kut-Ku's head" = 08 08 00 01 00); sub money of a GU village 7-star wound subquest on the Steppe,
               q703 (1200 / 120 / 10; q707's subquest is another kind).
  Supply box   the 4U quest's (quest4u.supp_4u) with one Map at the start (map_only_start), as the Desert Seltas' and
               Shrouded Nerscylla's village quests.
  Rewards      his own materials (items_em008_01.py, appended IDs) and the other 4U items as its OTHER_4U_GU, else by
               English name; a 4U item GU lacks is left out, logged. Reward slots 3 / 4 = GU's empty row rem_000000.
  Gate         (the user, 2026-11-28: "Ja, mit Sperre", asked for Kecha Wacha and Deviljho) the quest waits until
               Kecha Wacha and Deviljho have been slain or captured once (neither has a GU intro cutscene; quest_gates).
               Savage Deviljho (2 %) is NOT a condition: GU has him at High Rank only as a hub 6-star intruder, so his
               gate would hide the quest until a rare intrusion (a question to the user; GATE_SKIP).
  Small monsters 4U's first set per area (the Desert Seltas' esl_4u).
"""
import argparse, collections, os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/blue_yian_kut_ku
ROOT = os.path.dirname(os.path.dirname(MON))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import paths                        # noqa: E402
sys.path.insert(0, paths.GU_PY)
import alloc, portdata, quest4u, quest_gates, tour4u   # noqa: E402
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'monsters', 'desert_seltas', 'tools'))
import items_em008_01               # noqa: E402
import build_seltas_quest as DS     # noqa: E402  the Desert Seltas' readers (4U quest files, GU records, small monsters)
from items4u import msg4u, text_4u  # noqa: E402
from quest4u import arc_files, text4u, ref, T_SET, T_ESL, T_REM, T_SUPP, T_PLUS, REWARD_ROWS_4U, SUB_ROW_4U  # noqa: E402
from romfs import RomFS             # noqa: E402

NAME = 'blue_yian_kut_ku'
ALLOC = alloc.monster(NAME)
EM_ID, BOSS_ID = ALLOC['em_id'], ALLOC['standin_id']   # 0x108; Yian Kut-Ku 0x8, swapped at spawn
EM_4U = 8
STAGE_GU = {1: 11}                  # 4U Ancestral Steppe -> GU's
# rank tier (questData +0x13) and star (+0x12) per quest: QUESTS tier / star (3 = High Rank, 5 = G)
# 4U's G form of each High Rank item of m00707's row A (G2 quest 11255, docstring; C: 4U's own pairs in his carve /
# break tables and its HR / G quest rows), checked by English name below
G_OF_HR = {377: 1291,               # Blue Kut-Ku Carapace -> Blue Kut-Ku Cortex
           376: 1290,               # Blue Kut-Ku Scale+ -> Blue Kut-Ku Shard
           269: 1611,               # Monster Keenbone -> Monster Slogbone (4U's G bone: Keenbone is in no 4U G row)
           374: 1288,               # Kut-Ku Webbing -> Kut-Ku Fellwing (no GU item: left out)
           292: 1600}               # Inferno Sac -> Conflagrant Sac
G_OF_HR_NAMES = {377: 'Blue Kut-Ku Cortex', 376: 'Blue Kut-Ku Shard', 269: 'Monster Slogbone', 374: 'Kut-Ku Fellwing',
                 292: 'Conflagrant Sac'}
ROW_B_G = 1020                      # 4U m01020: the shared G Ancestral Steppe gathering row B (docstring)
ICON = alloc.board_byte(ALLOC['ui_icon'])   # board icon: his cell (module/icons.c)
INTRUDER_ICON = 106                 # GU's board icon of an intruder (C: q706 / q707 [.., 106])
INTRUDER_SLOTS = tour4u.INTRUDER_SLOTS
INTRUDER_FLAG = 0x8                 # questData +0x16F bit 3: set exactly with +0xCC (C)
URGENT = 0x1
NAME_4U = {43: 'Savage Deviljho'}   # 4U emName names em 43 like its base ("Deviljho"): GU's Savage Deviljho 0x52b
GATE_SKIP = {0x52b}                 # docstring: Gate
REM_EMPTY = struct.pack('<fI', 1.0, 1) + bytes(176)     # GU's rem_000000 (184 B, no group; C: q10706)
REWARD_SUBST = {}
# k = index in allocations.toml quests; num = 4U quest; tpl = GU template; star / tier = GU star / rank tier; roles =
# per boss in spawn order: (GU quest, slot, the GU em that record holds) whose record gives restore / rows / byte 7;
# intruders = the same per 4U em; sub = ('break', 4U em, GU code); sub_money = a GU quest of the star with a wound
# subquest on the Steppe (sub_money_any_stage: on another stage); supp_tpl = the GU hub quest whose box it takes (hub
# only); gate = the village rule (QGAT); g_rows = the G2 addition's constructed reward rows (docstring)
QUESTS = [
    dict(k=0, num=707, tpl=707, star=7, tier=3, roles=[(706, 0, 0x8)],
         intruders={20: (706, 2, 0x1e), 42: (622, 4, 0x2b), 43: (622, 4, 0x2b)},     # Bulldrome / Deviljho records
         sub=('break', 8, 1), sub_money=703, gate=True),                            # q703: 1200 / 120 / 10
    dict(k=1, num=707, tpl=10409, star=4, tier=3, roles=[(10409, 0, 0x8)],
         intruders={20: (10401, 2, 0x41), 42: (10409, 3, 0x2b), 43: (10409, 3, 0x2b)},   # Kecha Wacha / Deviljho
         sub=('break', 8, 1), sub_money=10411, supp_tpl=10409, gate=False),        # q10411: 1200 / 120 / 10
    dict(k=2, num=707, tpl=11243, star=12, tier=5, roles=[(11226, 0, 0x1)],           # G2 ADDITION (docstring)
         intruders={20: (11226, 2, 0x41), 42: (11224, 4, 0x2b), 43: (11307, 4, 0x52b)},
         sub=('break', 8, 1), sub_money=11202, sub_money_any_stage=True,           # q11202: 3000 / 300 / 50
         supp_tpl=11243, gate=False, g_rows=True),
]


def species_bytes(R, gid, hub, tier):
    """(byte 9, byte 10) of GU's boss records of species gid (size table, stamina): the most common over GU's quests of
    the same board family (hub / village) and rank tier (+0x13), a tie broken by the count over all its records, and
    all its records where GU has none there (Black Diablos' rule; C: GU's village High Rank Yian Kut-Ku is 3 / 1, its
    hub High Rank 4 / 1)"""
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


def gu_of(em, ems):
    """(the GU ID a boss record names, its GU ID at spawn) of a 4U em"""
    if em == EM_4U:
        return BOSS_ID, EM_ID
    gid = ems[NAME_4U.get(em, msg4u('eng')['emName'][em])]
    return gid, gid


def set_name(stage, gid, k, slot):
    """setEmMain names, one content per name: b_mSSemNNN_VV with VV = 70 + 5 k + slot (Black Diablos' rule: GU's own
    names stay below 60, the earlier ports use 60..69 / 80..99 on other ems; em008 / em065 / em043 have none above 59 in
    GU, asserted by the builder against the template)"""
    assert k < 6 and slot < 5, (k, slot)
    return 'b_m%02dem%03d_%02d' % (stage, gid & 0xff, 70 + 5 * k + slot)


def build(R, ems, gu_item, names, zmap, out, spec, hp_table=None):
    k, num, tpl_id = spec['k'], spec['num'], spec['tpl']
    qid = ALLOC['quests'][k]
    sid, m4 = '%07d' % qid, 'm%05d' % num
    village = qid < 10000
    assert village == bool(spec['gate']) == ('supp_tpl' not in spec), (qid, 'the village quest has the gate and the 4U box')
    q4 = DS.quest_4u(num)
    sp = DS.spawns_4u(q4)
    names4 = msg4u('eng')['emName']
    bosses = [dict(em=s[0], count=s[1], area=s[2], pos=s[3], ang=None, round=r, frenzy=s[6], block=i, slot=i,
                   role=spec['roles'][i])
              for i, (s, r) in enumerate(zip(sp, DS.rounds(sp)))]
    assert len(bosses) == len(spec['roles']) == 1 and bosses[0]['em'] == EM_4U and bosses[0]['count'] == 1, (m4, sp)
    # intruders (tools/tour4u.py readers): weights, 4U's chance / minute / first check; every one a GU monster
    intr = [x for x in tour4u.intruders_4u(q4) if x[0]]
    assert sorted(e for _, e, *_ in intr) == sorted(spec['intruders']) and len(intr) <= len(INTRUDER_SLOTS), (m4, intr)
    for (w, em, area, pos, ang), slot in zip(intr, INTRUDER_SLOTS):
        bosses.append(dict(em=em, count=1, area=area, pos=pos, ang=ang, round=0, frenzy=0, block=2, slot=slot,
                           role=spec['intruders'][em], weight=w))
    stage = STAGE_GU[q4[0xC4]]
    tpl = arc_files(R.read('/nativeNX/loc/arc/quest/q%07d.arc' % tpl_id))
    objs, sub4 = DS.objectives_4u(q4)

    # --- questData: the template's (rank, board, start area, flags, money), then 4U's values
    qd = bytearray(tpl['loc\\quest\\questData\\questData_%07d' % tpl_id][1])
    assert len(qd) == quest4u.QD_SIZE and qd[0x14] == stage, (tpl_id, 'not on the stage')
    assert (qd[0x11], qd[0x12], qd[0x13], qd[0x10]) == (10, spec['star'], spec['tier'], 0) and \
        (tpl_id < 10000) == village, (tpl_id, 'board / star / rank tier / board family')
    assert not struct.unpack_from('<H', qd, 0x16F)[0] & URGENT, (tpl_id, 'template is an urgent quest')
    assert not any(qd[0xAD:0xCC]), (tpl_id, 'template with more spawn settings than the +0xA8 condition')
    struct.pack_into('<I', qd, 0x0C, qid)
    qd[0x16] = struct.unpack_from('<I', q4, 0xB4)[0]       # minutes (4U)
    qd[0xA8:0xAD] = bytes(5)                                # GU's spawn condition (the Desert Seltas' rule)
    assert q4[0xA0] != 8 and objs == [(1, EM_4U, 1)], (m4, objs)
    qd[0x1D] = 0
    qd[0x1F:0x29] = bytes(10)
    struct.pack_into('<BHH', qd, 0x1F, 1, EM_ID, 1)
    # subquest: wound a part, the sub money of a GU wound subquest of the star on the Steppe
    sub = spec['sub']
    assert sub[0] == 'break' and sub4[0] == 0x204 and sub4[1] == sub[1], (m4, 'the 4U subquest is not this wound', sub4)
    struct.pack_into('<BHH', qd, 0x29, 8, EM_ID, sub[2])
    mq = DS.quest_data(R, spec['sub_money'])
    assert (mq[0x12], mq[0x13], mq[0x29]) == (qd[0x12], qd[0x13], 8) and \
        (mq[0x14] == stage or spec.get('sub_money_any_stage')), ('sub money quest',)
    assert not any(r[0] and r[2] for r in DS.boss_records(mq)), ('sub money of a Hyper quest', spec['sub_money'])
    assert (spec['sub_money'] < 10000) == village, ('sub money quest of the other board family',)
    for o in (0x3D, 0x49, 0x51):
        qd[o:o + 4] = mq[o:o + 4]
    if village:                            # the 4U box with one Map at the start (GU's village boxes)
        supp, groups = quest4u.supp_4u(q4, text_4u('eng')[0], names)
        qd[0x58:0x60] = groups or bytes(8)
        supp = DS.map_only_start(supp, names['Map'][0], m4)
        box = 'the 4U box, one Map at the start'
    else:                                  # a GU hub box (4 players) with its delivery groups (Black Diablos' rule)
        st_id = spec['supp_tpl']
        st = arc_files(R.read('/nativeNX/loc/arc/quest/q%07d.arc' % st_id))
        supp = st['quest\\supp\\' + DS.link_names(st, st_id)[1][13]][1]
        sq = st['loc\\quest\\questData\\questData_%07d' % st_id][1]
        assert (sq[0x12], sq[0x13], sq[0x1F], sq[0x14]) == (qd[0x12], qd[0x13], qd[0x1F], stage), (
            'supp_tpl of another rank / objective type / map', st_id)
        qd[0x58:0x60] = sq[0x58:0x60]
        box = 'GU q%d' % st_id

    # --- boss records: the role's record (restore, rows, byte 7), the species' bytes 9 / 10, 4U's size %
    recs, info = [bytes(13)] * 5, []
    for b in bosses:
        named, spawn = gu_of(b['em'], ems)
        rq, rs, rem = b['role']
        role = DS.boss_records(DS.quest_data(R, rq))[rs]
        assert role[0] == rem and role[1] == 0 and role[2] == 0 and role[3] == 1, (rq, rs, role)
        f9, f10 = species_bytes(R, 0x8 if b['em'] == EM_4U else spawn, not village, spec['tier'])
        hp = hp_table if (hp_table is not None and b['em'] == EM_4U) else role[4]
        size = DS.stats_block(q4, b['block'])[0] or 100
        recs[b['slot']] = struct.pack('<HBBBBBBBHBB', named, 0, 0, role[3], hp, role[5], role[6], role[7], size, f9, f10)
        info.append('slot %d %#x %d/%d/%d (q%d slot %d) size %d bytes 9 / 10 %d / %d round %d%s' % (
            b['slot'], named, hp, role[5], role[6], rq, rs, size, f9, f10, b['round'],
            ' weight %d' % b['weight'] if 'weight' in b else ''))
    qd[0x64:0x64 + 65] = b''.join(recs)
    flags = struct.unpack_from('<H', qd, 0x16F)[0]
    chance, minute, start = tour4u.intrude_4u(q4)
    ws = [b['weight'] for b in bosses if 'weight' in b]
    assert sum(ws) == 100, ws
    qd[0xCC:0xD5] = bytes([chance, minute, start, 0, 0, 0] + ws + [0] * (3 - len(ws)))
    struct.pack_into('<H', qd, 0x16F, flags | INTRUDER_FLAG)
    qd[0xD6:0xDB] = bytes([ICON, INTRUDER_ICON, 0, 0, 0])
    for i, lang in enumerate(quest4u.QLANGS):
        qd[0xDF + 20 * i:0xDF + 20 * (i + 1)] = ref(quest4u.T_GMD, '%s_%s' % (sid, lang))

    # --- questLink + resources: 15 refs = 5 setEmMain, 3 emSetList, 5 rem (A, B, slot 3, slot 4, subquest), supp, questPlus
    tlink, tnames = DS.link_names(tpl, tpl_id)
    assert tnames[0] != 'b_m00em000_00', tpl_id
    base_set = tpl['quest\\boss\\setEmMain\\' + tnames[0]][1]
    res, setrefs = [], ['b_m00em000_00'] * 5
    for b in bosses:                       # the template's first setEmMain, 4U's area and floats, the round
        se = bytearray(base_set)
        if b['ang'] is None:
            x, y, z, rot = b['pos']
        else:                              # an intruder: tour4u's record (16-bit angle -> degrees)
            (x, y, z), rot = b['pos'], tour4u.degrees(b['ang'])
        struct.pack_into('<I', se, 8, b['round'])
        struct.pack_into('<I4f', se, 0x0C, b['area'], rot, x, y, z)
        n = set_name(stage, gu_of(b['em'], ems)[0], k, b['slot'])
        assert ('quest\\boss\\setEmMain\\' + n) not in tpl, ('setEmMain name taken by the template', n)
        res.append(('quest\\boss\\setEmMain\\' + n, T_SET, bytes(se)))
        setrefs[b['slot']] = n
    res.append(('quest\\boss\\setEmMain\\b_m00em000_00', T_SET, tpl['quest\\boss\\setEmMain\\b_m00em000_00'][1]))
    esl_data, nzak, zak_out = DS.esl_4u(q4, zmap)
    esl = ['z_m%02dd_%d' % (stage, qid), 'z_m00d_000', 'z_m00d_000']
    res.append(('quest\\zako\\emSetList\\' + esl[0], T_ESL, esl_data))
    res.append(('quest\\zako\\emSetList\\z_m00d_000', T_ESL, tpl['quest\\zako\\emSetList\\z_m00d_000'][1]))
    ptr = lambda o: struct.unpack_from('<I', q4, o)[0]
    g = 'g' if spec.get('g_rows') else ''               # the G2 addition's rows: their own names (one content a name)
    rows = {'rem_%s%sa' % (m4, g): REWARD_ROWS_4U[0], 'rem_%s%sb' % (m4, g): REWARD_ROWS_4U[1]}
    sub_name = 'rem_%s%sa' % (m4, g)
    if ptr(SUB_ROW_4U) and ptr(SUB_ROW_4U) != ptr(REWARD_ROWS_4U[0]):
        sub_name = 'rem_%s%ss' % (m4, g)
        rows[sub_name] = SUB_ROW_4U
    if g:                                  # docstring: row A's items in their 4U G form, row B 4U's G Steppe row
        assert sub_name == 'rem_%sga' % m4, (m4, 'a sub row of its own: map it too')
        rems = {'rem_%sga' % m4: quest4u.rem_4u(q4, REWARD_ROWS_4U[0], lambda i: gu_item(G_OF_HR.get(i, i))),
                'rem_%sgb' % m4: quest4u.rem_4u(DS.quest_4u(ROW_B_G), REWARD_ROWS_4U[1], gu_item)}
    else:
        rems = {name: quest4u.rem_4u(q4, row, gu_item) for name, row in rows.items()}
    assert not set(rems) & set(tnames), 'reward row names taken by the template'
    rems['rem_000000'] = REM_EMPTY
    assert tpl.get('quest\\rem\\rem_000000', (0, REM_EMPTY))[1] == REM_EMPTY, "GU's rem_000000 is not the empty row"
    rem = ['rem_%s%sa' % (m4, g), 'rem_%s%sb' % (m4, g), 'rem_000000', 'rem_000000', sub_name]
    for r in sorted(set(rem)):
        res.append(('quest\\rem\\' + r, T_REM, rems[r]))
    res.append(('quest\\supp\\supp_' + sid, T_SUPP, supp))
    plus = tnames[14]
    res.append(('quest\\plus\\questPlus_' + plus, T_PLUS, tpl['quest\\plus\\questPlus_' + plus][1]))
    link = tlink[:8] + b''.join(ref(T_SET, n) for n in setrefs) + b''.join(ref(T_ESL, n) for n in esl)
    link += b''.join(ref(T_REM, r) for r in rem) + ref(T_SUPP, 'supp_' + sid) + ref(T_PLUS, plus)
    assert len(link) == 308

    # --- text (4U, 5 languages) + arc layout + files (tools/quest4u.py)
    t4 = text4u(q4)
    gmds = quest4u.quest_gmds(tpl, tpl_id, sid, t4)
    qd = bytes(qd)
    quest4u.write(out, quest4u.assemble(res, link, gmds, qd, sid))
    # --- the gate (village only): its GU monsters' first meetings (tools/quest_gates.py)
    gate_ems = [gu_of(b['em'], ems)[1] for b in bosses if b['em'] != EM_4U]
    conds = quest_gates.gates([e for e in gate_ems if e not in GATE_SKIP]) if spec['gate'] else []
    print('quest %d = 4U %s%s (tpl q%d): star %d class %d stage %d, %d min, hunt %s, sub %s (money GU q%d\'s); box %s; '
          'bosses %s; icons %s; small monsters %d%s; intruders +0xCC %s; gate %s%s; "%s"' % (
              qid, m4, ' G2 ADDITION, not in 4U, rows %s' % '/'.join(sorted(rems)) if g else '', tpl_id, qd[0x12],
              qd[0x13], stage, qd[0x16], qd[0x1F:0x29].hex(' '), qd[0x29:0x2E].hex(' '),
              spec['sub_money'], box, info, list(qd[0xD6:0xDB]), nzak,
              ' (left out: %s)' % ', '.join(zak_out) if zak_out else '', qd[0xCC:0xD5].hex(' '),
              [quest_gates.describe(c) for c in conds] or 'none (a hub quest)',
              ' (not %s)' % ', '.join('%#x' % e for e in GATE_SKIP) if spec['gate'] else '', t4['eng'][0]))
    return qid, conds


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--hp-table', type=int, help='his vital (HP) table byte instead of the role\'s (shorter tests)')
    ap.add_argument('--out', default=os.path.join(MON, 'romfs'))
    a = ap.parse_args()
    R = RomFS(paths.GU_ROMFS)
    names = DS.gu_names(R)
    by_name = {n: ids[0] for n, ids in names.items()}
    mats = items_em008_01.materials(R)
    names4 = text_4u('eng')[0]
    ours = {k: ALLOC['items'][0] + i for i, k in enumerate(items_em008_01.ITEMS_4U)}
    ours.update(items_em008_01.OTHER_4U_GU)
    ours.update(REWARD_SUBST)

    def gu_item(k):
        if k in ours: return ours[k]
        if names4[k] in by_name: return by_name[names4[k]]
        print('reward: 4U %d %s has no GU item (left out)' % (k, names4[k]))
        return None
    assert mats.gu_item(items_em008_01.ITEMS_4U[0]) == ALLOC['items'][0]
    for hr, gr in G_OF_HR.items():                        # the G forms by 4U English name (docstring)
        assert names4[gr] == G_OF_HR_NAMES[hr], ('G_OF_HR', hr, names4[hr], gr, names4[gr])
    ems = tour4u.gu_ems(R)
    zmap = DS.small_gu()
    gates = dict(build(R, ems, gu_item, names, zmap, a.out, spec, a.hp_table) for spec in QUESTS)
    gates = {q: c for q, c in gates.items() if c}             # QGAT records only for gated (village) quests
    print('wrote', portdata.write_section(NAME, quest_gates.section(gates), 'quest'))


if __name__ == '__main__':
    main()
