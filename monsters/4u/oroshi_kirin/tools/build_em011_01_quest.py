"""build_em011_01_quest.py : Oroshi Kirin's one 4U quest for MHGU (a caravan quest -> the village), appended to GU's quest
list by the core (module/quest.c quest_group_append; allocations.toml quests + quest_append), on 4U's Everwood chain
of that quest (allocations.toml quest_maps -> maps/4u/everwood_kirin). Builder rules: Ash Kecha Wacha's
(monsters/4u/ash_kecha_wacha/tools/build_em065_01_quest.py), cut to one boss without intruders or frenzy; the mounted-topple
subquest as the frenzy package's builder (shared/4u/frenzy/tools/build_frenzy_quest.py). C = read in code / data, S =
strong, G = guess.

  build_em011_01_quest.py [--hp-table N] [--out DIR]

Writes (default DIR = monsters/4u/oroshi_kirin/romfs): the quest arc, loose questData / questLink and the 7 GMDs
(tools/quest4u.py assemble / write); and gen/QGAT-quest.sec (the village quest's gate).

Quest (C, every 4U quest of quest00 / 01.arc that spawns em 35 as a boss or intruder: m01010 only):
  1074   m01010 caravan 10 "Advanced: A Hero's Icy Test", the Everwood (4U stage 13; chain pieces 7 / 2 / 4 / 5, set
         m13d_C, maps/4u/everwood/notes/plan.md 2): slay one Oroshi Kirin (objective 0x101), spawn area 3 at 4U's
         record (position 0 / 0 / 0, angle 0: the same as Apex Seregios' m01001 on this map, G what 4U does with a zero
         position), no intruders, subquest 0x2004 "topple while mounted" (4U count 0), 50 minutes, fee 1600.
  11154  the same quest as a hub G3 quest (multiplayer): NOT in 4U, an addition as Monoblos' hub copies (the user's
         wish, 2026-12-14; monsters/4u/monoblos/tools/build_em007_01_quest.py), on the same Everwood chain (quest_maps),
         no gate (a hub quest, GU's way).
Placement: caravan 10 -> village 10 (G class 5: 4U em 35 has G tables in this quest, C; GU's G-class carves / rewards
are s4 / class 5), as Ash Kecha Wacha's 1071 / Apex Seregios' 1073.
Sources (C unless marked):
  Template     q1011 (village 10, class 5, board 10, type 1, a one-target hunt without intruders or subquest; fee 1800,
               the nearest of GU's village 10 G-class one-target hunts to 4U's 1600: q1012 1900, q1040 1000), re-staged
               22 -> 24 (the Everwood's GU host, the Ruined Pinnacle; the core loads maps/4u/everwood_kirin's folder for
               1074, quest_maps); its money (fee_tpl).
  Start        the camp (start byte 0): Apex Seregios' rule for the Everwood (GU's start byte 1 = a random start
               could pick one of the host's areas 5..9, which no Everwood exit reaches; maps/4u/everwood/notes/plan.md 7).
  Objective    4U 0x101 (slay) -> GU type 1 {0x10b, 1}: every GU Kirin quest hunts it with type 1 (C: q618 .. q11318),
               Kirin cannot be captured, so slaying is the only way to clear it in both. The target is his real ID, White
               Monoblos' form (0.7.5, 2026-12-16, user test 11154: killed, the quest never ended; C): the kill tally
               0x3a75c8 compares the killed enemy's ID (0x10b after the spawn swap, module/main.c stats_add_c) with the
               objective's target, so a target 0x0b (the stand-in) was never done; 1074 had the same target.
  Boss record  q1011 slot 0 (GU's village 10 G-class one-target hunt record: HP / attack / other tables), the species'
               stamina bytes 9 / 10 (species_bytes: GU Kirin's), 4U's size % (stats block, 100).
  Names        Oroshi Kirin = the stand-in Kirin (allocations.toml standin_id 0x0b), swapped to 0x10b at spawn.
  Subquest     4U 0x2004 {0, n} -> GU type 9 {0, n} (GU's flag word for type 9 is 0x2004, C: table 0x162a760; the
               frenzy builder's rule); sub money: q1004 (GU's village 10 quest with a type-9 subquest; class 3: GU's
               village G class has none, C).
  Supply box   (2026-12-14, user rule "supply box as in 4U"): the 4U quest's box with 4U's triggers (quest4u.box_4u:
               questData +0x58..+0x63); m01010's 4U box is EMPTY (C), so 1074 and the hub copy 11154 have an empty
               box and no deliveries (until 0.6.0: one Map added / q11316's hub box with 4 Maps).
  Rewards      its own materials (items_em011_01.py) and the other 4U items as its OTHER_4U_GU, else by English name;
               a 4U item GU lacks is left out, logged; but see ICEHORN_FOR.
  Icehorn      0.4.0 (the user's decision 2026-12-14: build the High Rank gear, pick a source): Kirin Icehorn has no
               source in any ported quest (4U drops it from a High Rank horn break only; 4U has no High Rank Oroshi
               quest, C). m01010's row 0x24 holds two 4U nectars GU lacks (Power Nectar: Fire 10 %, Nectar: Fire+
               6 %, C: the reward log); their entries give Kirin Icehorn instead (4U's counts and chances), so every
               other 4U item keeps its exact 4U chance. NOT 4U: a stand-in source, written down in notes/plan.md 12.
  Gate        1074 (village): its GU monsters met once (tools/quest_gates.py): Kirin, its stand-in (S: the user's
               rule counts the GU species of every boss; Apex Seregios' 1073 is gated on Seregios the same way).
  Small monsters 4U's first set per area (the Desert Seltas' esl_4u).
  Hub copy    11154 (Monoblos' rule for his hub copies 10784 / 10785 / 11452): the star = GU Kirin's hub G rank, G3
               (C: q11316 / q11317 / q11318 are GU's only hub G Kirin quests, all star 13 class 5); template q11316
               (G3 Kirin hunt, already on stage 24, type 1, no subquest; its money); boss record = q11316's Kirin
               (71 / 92 / 86: GU's hub rows are its multiplayer values, Monoblos' rule) x r = 1 (S: 4U has no Kirin
               quest at caravan 10 G to compare with, C: Kirin's only 4U quest m01650 is caravan 6), stamina bytes
               GU Kirin's hub G ones; the box as 1074 (4U's, empty; docstring: Supply box); sub
               money q11344 (GU's first G3 quest with a type-9 subquest, stage 24 too, C); 4U's rewards, text, spawn
               and small monsters as 1074; camp start; no gate.
  setEmMain    b_mSSemNNN_VV with VV = 85 + 5 k + slot (one content per name over every other package's built quest
               arcs and GU's own quest arcs, asserted).
"""
import argparse, collections, glob, os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/oroshi_kirin
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import paths                        # noqa: E402
sys.path.insert(0, paths.GU_PY)
import alloc, portdata, quest4u, quest_gates, tour4u   # noqa: E402
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'monsters', '4u', 'desert_seltas', 'tools'))
import items_em011_01               # noqa: E402
import build_seltas_quest as DS     # noqa: E402
from items4u import text_4u         # noqa: E402
from quest4u import (arc_files, text4u, ref, T_SET, T_ESL, T_REM, T_SUPP, T_PLUS, REWARD_ROWS_4U,  # noqa: E402
                     SUB_ROW_4U)
from romfs import RomFS             # noqa: E402

# 4U reward items GU lacks whose entries give Kirin Icehorn (4U 632) instead (docstring, Icehorn; NOT 4U)
ICEHORN_FOR = {134,     # Power Nectar: Fire (m01010 row 0x24, 10 %)
               142}     # Nectar: Fire+ (m01010 row 0x24, 6 %)

NAME = 'oroshi_kirin'
# the entry without the 4U quest batch's quests (shared/4u/quests: this package's step batch builds them)
ALLOC = alloc.own(alloc.monster(NAME))
EM_ID, BOSS_ID = ALLOC['em_id'], ALLOC['standin_id']   # 0x10b; Kirin 0x0b, swapped at spawn
EM_4U, KIRIN = 35, 0x0b
STAGE_GU = {13: 24}                 # 4U Everwood -> its alias host, the Ruined Pinnacle 24 (maps/4u/everwood_kirin)
ICON = alloc.board_byte(ALLOC['ui_icon'])
URGENT = 0x1
INTRUDER_FLAG = 0x8
REM_EMPTY = struct.pack('<fI', 1.0, 1) + bytes(176)
SET_BASE = 85
QUESTS = [dict(k=0, num=1010, tpl=1011, tpl_stage=22, star=10, tier=5, role=(1011, 0, 0x1b), sub_money=1004),
          # hub G3 copy, NOT in 4U (docstring: Hub copy)
          dict(k=1, num=1010, tpl=11316, tpl_stage=24, star=13, tier=5, role=(11316, 0, KIRIN), sub_money=11344,
               hub=True)]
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


def map_only_start(supp, map_id, m4):
    """since 2026-12-14 (user rule "supply box as in 4U", no Map added to an empty 4U box): the box stays 4U's, so
    DS.map_only_start (a check that logs the start box). 4U's box of m01010 is EMPTY (C: quest4u.supp_4u gives no
    entry, as m01001's); until 0.6.0 one Map was added to it (the user's port rule 31), now nothing. White Monoblos'
    builder uses this too (OK.map_only_start)."""
    return DS.map_only_start(supp, map_id, m4)


def build(R, gu_item, names, zmap, others, out, spec, hp_table=None):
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
    assert objs == [(0x101, EM_4U, 1)], (m4, objs)
    assert sub4[0] == 0x2004 and sub4[1] == 0, (m4, sub4)

    # --- questData: the template's (rank, board, flags, money), then 4U's values
    qd = bytearray(tpl['loc\\quest\\questData\\questData_%07d' % tpl_id][1])
    assert len(qd) == quest4u.QD_SIZE and qd[0x14] == spec['tpl_stage'], (tpl_id, 'not on the stage')
    assert (qd[0x11], qd[0x12], qd[0x13], qd[0x10]) == (10, spec['star'], spec['tier'], 1) and (tpl_id >= 10000) == hub, tpl_id
    assert not struct.unpack_from('<H', qd, 0x16F)[0] & URGENT, (tpl_id, 'template is an urgent quest')
    assert not qd[0xB2] and not any(qd[0xA8:0xCC]), (tpl_id, 'template with spawn settings')
    assert not any(r[0] and r[2] for r in DS.boss_records(qd)), (tpl_id, 'template with a Hyper record')
    assert qd[0x1D] == 0 and qd[0x1F] == 1 and not any(qd[0x24:0x2E]), (tpl_id, 'one target, no subquest')
    qd[0x14] = stage
    qd[0x15] = 0                                           # docstring: Start (the camp)
    struct.pack_into('<I', qd, 0x0C, qid)
    qd[0x16] = struct.unpack_from('<I', q4, 0xB4)[0]       # minutes (4U)
    struct.pack_into('<BHH', qd, 0x1F, 1, EM_ID, 1)        # docstring: Objective
    struct.pack_into('<BHH', qd, 0x29, quest4u.SUBQ_MOUNT, 0, sub4[2])
    mq = DS.quest_data(R, spec['sub_money'])
    assert (mq[0x11], mq[0x12], mq[0x29]) == (10, qd[0x12], quest4u.SUBQ_MOUNT) and (spec['sub_money'] >= 10000) == hub, \
        ('sub money quest of another board / star / kind', spec['sub_money'])
    for o in (0x3D, 0x49, 0x51):
        qd[o:o + 4] = mq[o:o + 4]
    # village and hub copy: 4U's box and its delivery triggers (quest4u.box_4u writes +0x58..+0x63, 2026-12-14);
    # m01010's is empty, so both get an empty box and +0x58 zeros (no GU template box, no Map added)
    supp = quest4u.box_4u(qd, q4, text_4u('eng')[0], names)
    supp = map_only_start(supp, names['Map'][0], m4)

    # --- boss record
    rq, rs, rem = spec['role']
    role = DS.boss_records(DS.quest_data(R, rq))[rs]
    assert role[0] == rem and role[1] == 0 and role[2] == 0 and role[3] <= 1, (rq, rs, role)
    f9, f10 = species_bytes(R, KIRIN, hub, spec['tier'])
    hp = hp_table if hp_table is not None else role[4]
    size = DS.stats_block(q4, 0)[0] or 100
    recs = [bytes(13)] * 5
    recs[0] = struct.pack('<HBBBBBBBHBB', BOSS_ID, 0, 0, role[3], hp, role[5], role[6], role[7], size, f9, f10)
    info = 'slot 0 %#x %d/%d/%d (q%d slot %d) size %d bytes 9 / 10 %d / %d' % (BOSS_ID, hp, role[5], role[6], rq, rs,
                                                                             size, f9, f10)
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
    conds = [] if hub else quest_gates.gates([BOSS_ID])     # a hub quest has no gate (GU's way)
    print('quest %d = 4U %s (tpl q%d): star %d class %d type %d stage %d start %d, %d min, objective %s, money %s '
          '(4U fee %d), sub %s (money q%d); box %s; boss %s; icons %s; small monsters '
          '%d%s; gate %s' % (
              qid, m4, tpl_id, qd[0x12], qd[0x13], qd[0x10], stage, qd[0x15], qd[0x16], qd[0x1F:0x29].hex(' '),
              list(struct.unpack_from('<9I', qd, 0x31)), struct.unpack_from('<I', q4, 0xA4)[0],
              qd[0x29:0x2E].hex(' '), spec['sub_money'],
              'the 4U box', info, list(qd[0xD6:0xDB]), nzak,
              ' (left out: %s)' % ', '.join(zak_out) if zak_out else '',
              [quest_gates.describe(c) for c in conds] or 'none'))
    return qid, conds


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--hp-table', type=int, help='its vital (HP) table byte instead of the role\'s (shorter tests)')
    ap.add_argument('--out', default=os.path.join(MON, 'romfs'))
    a = ap.parse_args()
    R = RomFS(paths.GU_ROMFS)
    names = DS.gu_names(R)
    by_name = {n: ids[0] for n, ids in names.items()}
    mats = items_em011_01.materials(R)
    names4 = text_4u('eng')[0]
    ours = {k: ALLOC['items'][0] + i for i, k in enumerate(items_em011_01.ITEMS_4U)}
    ours.update(items_em011_01.OTHER_4U_GU)

    def gu_item(k):
        if k in ICEHORN_FOR: return ours[632]
        if k in ours: return ours[k]
        if names4[k] in by_name: return by_name[names4[k]]
        print('reward: 4U %d %s has no GU item (left out)' % (k, names4[k]))
        return None
    assert mats.gu_item(items_em011_01.ITEMS_4U[0]) == ALLOC['items'][0]
    zmap = DS.small_gu()
    others = other_sets(R)
    gates = {}
    assert len(QUESTS) == len(ALLOC['quests'])
    for spec in QUESTS:
        q, c = build(R, gu_item, names, zmap, others, a.out, spec, a.hp_table)
        if c: gates[q] = c
    print('wrote', portdata.write_section(NAME, quest_gates.section(gates), 'quest'))


if __name__ == '__main__':
    main()
