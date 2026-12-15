"""build_em007_05_quest.py : White Monoblos' one 4U quest for MHGU (a caravan quest -> the village), appended to GU's
quest list by the core (module/quest.c quest_group_append; allocations.toml quests + quest_append), on 4U's Everwood
chain of that quest (allocations.toml quest_maps -> maps/4u/everwood_wmonoblos). Builder rules: Oroshi Kirin's Everwood
quest (monsters/4u/oroshi_kirin/tools/build_em011_01_quest.py) with Monoblos' boss rows, objective and horn subquest
(monsters/4u/monoblos/tools/build_em007_01_quest.py). C = read in code / data, S = strong, G = guess.

  build_em007_05_quest.py [--hp-table N] [--out DIR]

Writes (default DIR = monsters/4u/white_monoblos/romfs): the quest arc, loose questData / questLink and the 7 GMDs
(tools/quest4u.py assemble / write); and gen/QGAT-quest.sec (the village quest's gate).

Quest (C, every 4U quest of quest00 / 01.arc that spawns em 102 as a boss or intruder: m01021 only):
  1076   m01021 caravan 10 "The Silvery Spear", the Everwood (4U stage 13; chain pieces 4 / 11 / 12 / 11, set m13d_X,
         maps/4u/everwood_wmonoblos): hunt one White Monoblos (objective 1), spawn area 2 at 4U's record, no intruders,
         subquest 0x204 {em 102, part 2} = break the horn, small monsters Gargwa / Jaggi (4U's sets), rewards rows A / B
         and the subquest row.
  11155  the same quest as a hub G4 quest (multiplayer): NOT in 4U, an addition as Monoblos' hub copies (the user's
         wish, 2026-12-14), on the same Everwood chain (quest_maps), no gate (a hub quest, GU's way).
Placement: caravan 10 -> village 10 (G class 5: 4U em 102 has G tables only, C), as Monoblos' 1059 / Oroshi Kirin's 1074.
Sources (C unless marked):
  Template     q1012 (village 10 G class, a plain single hunt: Monoblos' 1059 template), re-staged 2 -> 24 (the
               Everwood's GU host, the Ruined Pinnacle; the core loads maps/4u/everwood_wmonoblos' folder for 1076).
  Start        the camp (start byte 0): Apex Seregios' / Oroshi Kirin's rule for the Everwood.
  Objective    4U 1 (hunt) -> GU type 1 {0x507, 1}, Monoblos' form (his real ID; module/main.c swaps the record).
  Boss record  Monoblos' rule (build_em007_01_quest.py stat_rows): rows = GU's village 10 G single-hunt rows (q1012's
               boss 0x202: HP / attack / other) x his 4U ratio to 4U Diablos at the same tier and kind (m01021 vs
               m01025, caravan 10 G), the nearest GU row not below; 4U's size % (stats block).
  Subquest     4U 0x204 {em 102, part 2} = horn -> GU type 8 {0x507, code 1} (Monoblos' 1059: GU code 1 = horn).
  Supply box   (2026-12-14, user rule "supply box as in 4U"): the 4U quest's box with 4U's triggers (quest4u.box_4u:
               questData +0x58..+0x63); m01021's 4U box is EMPTY (C), so 1076 and the hub copy 11155 have an empty
               box and no deliveries; no Map added (Oroshi Kirin's map_only_start is a check now).
  Rewards      his own materials (items_em007_05.py), Monoblos Heart (Monoblos' 3047), the other 4U items by English
               name; a 4U item GU lacks is left out, logged.
  Gate         1076 (village): GU Diablos met once (tools/quest_gates.py: its intro cutscene seen, else slain or
               captured once), the GU species of his stand-in (S: the user's rule counts the GU species of every boss;
               Oroshi Kirin's 1074 waits on Kirin the same way). Monoblos is no GU monster: no cutscene of his own.
  Small monsters 4U's first set per area (the Desert Seltas' esl_4u).
  Hub copy     11155 = Monoblos' 11452 (his hub copy of caravan 10 G m01018, build_em007_01_quest.py): G4, template
               q11448 (GU's only hub G Diablos hunt, C) re-staged 22 -> 24, base q11448's Diablos (107 / 108 / 97: GU's
               hub rows are its multiplayer values) x the same 4U ratio as 1076, the nearest GU row not below; Byte 2
               of q11448's record (1) is not taken over, as in 11452 (C: Monoblos' record writes 0). The box as
               1076 (4U m01021's; docstring: Supply box; until 0.2.0 q11448's hub box without its drinks). Its money (sub
               money included: q11448 has a type-8 subquest). 4U's rewards, text, spawn and small monsters as 1076;
               camp start; no gate.
  setEmMain    b_mSSem007_VV with VV = 85 + 5 k + slot (one content per name over every other package's built quest arcs
               and GU's own quest arcs, asserted).
"""
import argparse, os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/white_monoblos
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import paths                        # noqa: E402
sys.path.insert(0, paths.GU_PY)
import alloc, portdata, quest4u, quest_gates, tour4u   # noqa: E402
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'monsters', '4u', 'desert_seltas', 'tools'))
sys.path.insert(0, os.path.join(ROOT, 'monsters', '4u', 'oroshi_kirin', 'tools'))
sys.path.insert(0, os.path.join(ROOT, 'monsters', '4u', 'monoblos', 'tools'))
import items_em007_05               # noqa: E402
import build_seltas_quest as DS     # noqa: E402
import build_em011_01_quest as OK   # noqa: E402  (Oroshi Kirin's: other_sets, map_only_start)
import build_em007_01_quest as MBQ  # noqa: E402  (Monoblos': stat_rows, stats_block, quest_4u)
sys.path.insert(0, os.path.join(ROOT, 'monsters', '4u', 'berserk_tetsucabra', 'tools'))
import build_berserk_quest as BQ    # noqa: E402  (esl_4u without the link check)
from items4u import EXE, text_4u    # noqa: E402
from quest4u import (arc_files, text4u, ref, T_SET, T_ESL, T_REM, T_SUPP, T_PLUS, REWARD_ROWS_4U,  # noqa: E402
                     SUB_ROW_4U)
from romfs import RomFS             # noqa: E402

NAME = 'white_monoblos'
ALLOC = alloc.monster(NAME)
EM_ID, BOSS_ID = ALLOC['em_id'], ALLOC['standin_id']   # 0x507; Diablos 0x7, swapped at spawn
EM_4U, EM_4U_REF = 102, 99          # White Monoblos; Diablos (the stat ratio's reference)
STAGE_GU = {13: 24}                 # 4U Everwood -> its alias host, the Ruined Pinnacle 24 (maps/4u/everwood_wmonoblos)
ICON = alloc.board_byte(ALLOC['ui_icon'])
URGENT = 0x1
INTRUDER_FLAG = 0x8
REM_EMPTY = struct.pack('<fI', 1.0, 1) + bytes(176)
SET_BASE = 85
RATIO = ((1021, 0), (1025, 0))      # (4U quest, stat block): White Monoblos, Diablos at caravan 10 G (Monoblos' rule)
SUBQ_BREAK, HORN_CODE = 8, 1        # GU subquest type 8 {target, part code}; code 1 = horn (Monoblos' 1059, C)
QUESTS = [dict(k=0, num=1021, tpl=1012, tpl_stage=2, star=10, tier=5, base=(1012, 0x202)),
          # hub G4 copy, NOT in 4U (docstring: Hub copy)
          dict(k=1, num=1021, tpl=11448, tpl_stage=22, star=14, tier=5, base=(11448, 0x7), hub=True)]


def build(R, exe, gu_item, names, zmap, others, out, spec, hp_table=None):
    k, num, tpl_id = spec['k'], spec['num'], spec['tpl']
    qid = ALLOC['quests'][k]
    sid, m4 = '%07d' % qid, 'm%05d' % num
    hub = spec.get('hub', False)
    assert (qid >= 10000) == hub, qid
    q4 = DS.quest_4u(num)
    sp = DS.spawns_4u(q4)
    angs = tour4u.boss_angles_4u(q4)
    assert [(s[0], s[1]) for s in sp] == [(EM_4U, 1)] and len(angs) == 1 and sp[0][3][3] == 0, (m4, sp)
    assert not sp[0][6], (m4, 'a frenzy state')
    assert DS.intruder_4u(q4) is None, (m4, '4U intruders')
    stage = STAGE_GU[q4[0xC4]]
    tpl = arc_files(R.read('/nativeNX/loc/arc/quest/q%07d.arc' % tpl_id))
    objs, sub4 = DS.objectives_4u(q4)
    assert objs == [(1, EM_4U, 1)], (m4, objs)
    assert sub4[0] == 0x204 and sub4[1] == EM_4U and sub4[2] == 2, (m4, 'the 4U subquest is not his horn', sub4)

    # --- questData: the template's (rank, board, flags, money), then 4U's values
    qd = bytearray(tpl['loc\\quest\\questData\\questData_%07d' % tpl_id][1])
    assert len(qd) == quest4u.QD_SIZE and qd[0x14] == spec['tpl_stage'], (tpl_id, 'not on the stage')
    assert (qd[0x11], qd[0x12], qd[0x13]) == (10, spec['star'], spec['tier']) and (tpl_id >= 10000) == hub, tpl_id
    assert qd[0x1F] == 1, (tpl_id, 'not a hunt')
    assert not struct.unpack_from('<H', qd, 0x16F)[0] & URGENT, (tpl_id, 'template is an urgent quest')
    assert not qd[0xB2] and not any(qd[0xA8:0xCC]), (tpl_id, 'template with spawn settings')
    qd[0x14] = stage
    qd[0x15] = 0                                           # docstring: Start (the camp)
    struct.pack_into('<I', qd, 0x0C, qid)
    qd[0x16] = struct.unpack_from('<I', q4, 0xB4)[0]       # minutes (4U)
    qd[0x1D] = 0
    qd[0x1F:0x29] = bytes(10)
    struct.pack_into('<BHH', qd, 0x1F, 1, EM_ID, 1)        # docstring: Objective
    struct.pack_into('<BHH', qd, 0x29, SUBQ_BREAK, EM_ID, HORN_CODE)
    # village and hub copy: 4U's box and its delivery triggers (quest4u.box_4u writes +0x58..+0x63, 2026-12-14)
    supp = quest4u.box_4u(qd, q4, text_4u('eng')[0], names)
    supp = OK.map_only_start(supp, names['Map'][0], m4)    # since 2026-12-14 a check: the box stays 4U's

    # --- boss record: Monoblos' rows rule
    base_qd = MBQ.quest_data(R, spec['base'][0])
    assert (base_qd[0x12], base_qd[0x13]) == (qd[0x12], qd[0x13]), ('template and stat base differ in rank', tpl_id)
    b = MBQ.boss_record(base_qd, spec['base'][1])
    (qm, im), (qz, iz) = RATIO
    qm4, qz4 = MBQ.quest_4u(qm), MBQ.quest_4u(qz)
    assert MBQ.spawns_4u(qm4)[im][0] == EM_4U and MBQ.spawns_4u(qz4)[iz][0] == EM_4U_REF, ('RATIO', RATIO)
    assert qm4[0xC2] == qz4[0xC2], ('RATIO quests of other 4U stars', RATIO)
    (hp, atk, other), trace = MBQ.stat_rows(R, exe, MBQ.stats_block(qm4, im), MBQ.stats_block(qz4, iz), b)
    if hp_table is not None: hp = hp_table
    size = MBQ.stats_block(q4, 0)[0] or 100
    recs = [bytes(13)] * 5
    recs[0] = struct.pack('<HBBBBBBBHBB', BOSS_ID, 0, 0, b[3], hp, atk, other, b[7], size, b[9], b[10])
    info = 'slot 0 %#x rows %d/%d/%d (base q%d %#x %d/%d/%d, r HP %.3f attack %.3f) size %d' % (
        BOSS_ID, hp, atk, other, spec['base'][0], spec['base'][1], b[4], b[5], b[6], trace[0], trace[1], size)
    qd[0x64:0x64 + 65] = b''.join(recs)
    qd[0xCC:0xD5] = bytes(9)
    struct.pack_into('<H', qd, 0x16F, struct.unpack_from('<H', qd, 0x16F)[0] & ~INTRUDER_FLAG)
    qd[0xD6:0xDB] = bytes([ICON, 0, 0, 0, 0])
    for i, lang in enumerate(quest4u.QLANGS):
        qd[0xDF + 20 * i:0xDF + 20 * (i + 1)] = ref(quest4u.T_GMD, '%s_%s' % (sid, lang))

    # --- questLink + resources
    tlink, tnames = DS.link_names(tpl, tpl_id)
    assert tnames[0] != 'b_m00em000_00', tpl_id
    base_set = tpl['quest\\boss\\setEmMain\\' + tnames[0]][1]
    res, setrefs = [], ['b_m00em000_00'] * 5
    se = bytearray(base_set)
    (x, y, z), rot = sp[0][3][:3], tour4u.degrees(angs[0])
    struct.pack_into('<I', se, 8, 0)
    struct.pack_into('<I4f', se, 0x0C, sp[0][2], rot, x, y, z)
    n = 'b_m%02dem%03d_%02d' % (stage, BOSS_ID & 0xff, SET_BASE + 5 * k)
    path = 'quest\\boss\\setEmMain\\' + n
    assert path not in tpl, ('setEmMain name taken by the template', n)
    assert others.get(path, {bytes(se)}) == {bytes(se)}, ('setEmMain %s differs from another quest\'s' % n)
    res.append((path, T_SET, bytes(se)))
    setrefs[0] = n
    res.append(('quest\\boss\\setEmMain\\b_m00em000_00', T_SET, tpl['quest\\boss\\setEmMain\\b_m00em000_00'][1]))
    # 4U's link byte of an Everwood record is the chain piece of its area (C: m01001 / m01010 / m01021 all match their
    # CHAINS pieces); m01021's area 3 is piece 12, past the Desert Seltas' checked GU values (0..11 / 255), so the
    # Berserk Tetsucabra reader (the same format, no link check) passes it through as the other Everwood quests do
    # (G: what GU does with link 12; open)
    esl_data, nzak, zak_out = BQ.esl_4u(q4, zmap)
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
    conds = [] if hub else quest_gates.gates([BOSS_ID])     # a hub quest has no gate (GU's way)
    print('quest %d = 4U %s (tpl q%d): star %d class %d stage %d start %d, %d min, objective %s, sub %s, money %s; '
          'box %s; boss %s; icons %s; small monsters %d%s; gate %s' % (
              qid, m4, tpl_id, qd[0x12], qd[0x13], stage, qd[0x15], qd[0x16], qd[0x1F:0x24].hex(' '),
              qd[0x29:0x2E].hex(' '), list(struct.unpack_from('<9I', qd, 0x31)),
              'the 4U box', info, list(qd[0xD6:0xDB]), nzak,
              ' (left out: %s)' % ', '.join(zak_out) if zak_out else '',
              [quest_gates.describe(c) for c in conds] or 'none'))
    return qid, conds


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--hp-table', type=int, help='its vital (HP) table byte instead of the computed one (tests)')
    ap.add_argument('--out', default=os.path.join(MON, 'romfs'))
    a = ap.parse_args()
    R = RomFS(paths.GU_ROMFS)
    exe = open(EXE, 'rb').read()
    names = DS.gu_names(R)
    by_name = {n: ids[0] for n, ids in names.items()}
    mats = items_em007_05.materials(R)
    names4 = text_4u('eng')[0]
    ours = {k: ALLOC['items'][0] + i for i, k in enumerate(items_em007_05.ITEMS_4U)}
    ours.update(items_em007_05.OTHER_4U_GU)                 # Monoblos' items, Monoblos Heart (3047) among them

    ours[1551] = mats.gu_item(1551)                         # Monoblos Heart = Monoblos' 3047 (items_em007_05)
    subst = {'Strong Armor Sphere': 'King Armor Sphere'}    # the earlier ports' rule (Gogmazios, Berserk, S)

    def gu_item(k):
        if k in ours: return ours[k]
        if names4[k] in by_name: return by_name[names4[k]]
        if subst.get(names4[k]) in by_name:
            print('reward: 4U %d %s -> %s' % (k, names4[k], subst[names4[k]]))
            return by_name[subst[names4[k]]]
        print('reward: 4U %d %s has no GU item (left out)' % (k, names4[k]))
        return None
    assert mats.gu_item(items_em007_05.ITEMS_4U[0]) == ALLOC['items'][0]
    zmap = DS.small_gu()
    others = OK.other_sets(R)
    gates = {}
    assert len(QUESTS) == len(ALLOC['quests'])
    for spec in QUESTS:
        q, c = build(R, exe, gu_item, names, zmap, others, a.out, spec, a.hp_table)
        if c: gates[q] = c
    print('wrote', portdata.write_section(NAME, quest_gates.section(gates), 'quest'))


if __name__ == '__main__':
    main()
