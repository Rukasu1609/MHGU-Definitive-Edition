"""build_em067_01_quest.py : the Tigerstripe Zamtrios quest for MHGU, EXTRA G3 Hub quest 11493 = 4U m10821 "Grand
Finals Confrontation" (4U data: notes/content-data.md section 4). Rank: G3, a deviation (user 2026-10-27: 4U's G1 sits
below GU's own Zamtrios, G2, and Hyper Zamtrios, G3), so the rank values are GU's G3 ones (Sources). Second quest
11376 = 4U m10830 "Advanced: Tiger-sharq" (G★8, the Dunes; 2026-11-29, with the core's frenzy engine): the same quest as
m10821 (spawn record, stat block, minutes, C) except its spawn byte +0xF = 1 (frenzied: module/frenzy.c s_quests row
{11376, 0x143, 1}), its money and rewards (its own 4U rows A / B; its G1 money is not used either), its text, and
its subquest 0x4004 "Suppress its Frenzy (2x)": the mod's subquest type (tools/quest4u.py SUBQ_FRENZY {ID, 2}, counted
by module/frenzy.c) with its 4U text. Ranked as 11493 (G3, the maintainer).

  build_em067_01_quest.py [--hp-table N] [--out DIR]       (both quests)

Writes (default DIR = monsters/4u/tigerstripe_zamtrios/romfs): the quest arc, loose questData / questLink and the 5 GMDs
(tools/quest4u.py assemble / write). All new files; the quest shows up through the module's quest_group hook
(allocations.toml quests + quest_append).

Sources:
  GU template  q0011327 (G3 Hub Dunes, stage 5, one hunt): questData fields (stars 13), money (fee 1400z, reward
               13500z, sub 4200z, academy / HRP), supply box, questPlus, slot 2 / 3 rewards (GU's G3 Hub coin
               tables), GMD unk word. Its monster and small monsters are dropped.
  GU rows      q0011330 (G3 Hub, Hyper Zamtrios alone, GU's only G3 Zamtrios hunt): stat rows 102 / 108 / 96 (HP x3.6,
               attack x7.9, defense x0.75), without the Hyper aura. 4U's were 60 / 100 / 82 (HP x1.9, G1).
  4U quest     m10821 (loc/data/quest01.arc, v005): 5-language text, 50 min, subquest "Wound T.Zamtrios's dorsal
               fin", spawn (area 4, (-996, 57, 2142)), reward rows A / B (row A = the subquest's). Not used: its G1
               money (fee 1100z, reward 11100z) and stat rows.
Spawn: GU's Dunes area 4 (m05a04d) is 4U's geometry: its floor under (-996, 2142) is at y 57.2 (4U y 57).
Shrouded Nerscylla's 11370 (4U m10902): its intruder entry there is added by the core (GUEST_ADD, checked only).
"""
import argparse, os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/tigerstripe_zamtrios
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
sys.path.insert(0, HERE)
import paths                        # noqa: E402
sys.path.insert(0, paths.GU_PY)
import alloc, items_em067_01, quest4u   # noqa: E402
from quest4u import (arc_files, text4u, ref, LANGS, T_SET, T_ESL, T_REM, T_SUPP, T_PLUS,  # noqa: E402
                     REWARD_ROWS_4U, SUB_ROW_4U)
from romfs import RomFS             # noqa: E402

# the entry without the 4U quest batch's quests (shared/4u/quests: this package's step batch builds them)
ALLOC = alloc.own(alloc.monster('tigerstripe_zamtrios'))
EM_ID, BOSS_ID = ALLOC['em_id'], ALLOC['standin_id']   # 0x143; Zamtrios 0x43, swapped to 0x143 at spawn (main.c)
SOURCES = ('m10821', 'm10830')                       # 4U quest of quests[0], quests[1]
ARC_4U, STAGE_4U, EM_4U = 'quest01.arc', 17, 92
Q4U_DIR = os.path.join(ROOT, 'dump/4u/romfs/loc/data')
TPL = 11327                       # G3 Hub Dunes, one hunt
ROWS_GU = 11330                   # GU's G3 Zamtrios hunt (Hyper): the stat rows
STAGE = 5                         # GU Dunes = 4U Dunes (stage 17), user's choice
# GU subquest code: decimal digits, each a break group (GU Zamtrios quests: 1 head, 2 top fin, 14 head + tail);
# 4U's dorsal fin = 4U break group 3 = GU group 2 (tools/items_em067_01.py)
SUB_CODE = 2
REMS = ('rem_921%s', 'rem_922%s')           # rows A / B (4U em 92, row, quest 10821 / 10830: its last 3 digits): no GU
                                             # quest uses the names
SETNAME = 'b_m%02dem067_00' % STAGE          # no GU quest has Zamtrios on the Dunes (name unused, checked)
# 4U's random intruders GU has: {4U em: (GU ID, GU quest, boss slot)}, the GU intruder record of the same rank whose
# rows they take (quest4u.intruders_gu). m10821 (C, its +0xCC list): Plum D.Hermitaur (4U 108, weight 50) and Pink
# Rathian (3, 40) are not in GU: left out; Rajang (19, weight 10, state 1 = frenzied: module/frenzy.c s_quests) takes
# GU's G3 Hub Rajang intruder record (11303 slot 3, 71 / 94 / 86, as Tidal Najarala's m10822). 30 % in 4U -> 3 %.
# m10830 (C, its +0xCC list): Plum D.Hermitaur (108, weight 50) left out; Rathian (1, weight 40, state 1) takes GU's G3
# Hub Rathian intruder record (11308 slot 2, 59 / 92 / 86), Rajang (19, weight 10, state 1) 11303's as above; both
# frenzied (module/frenzy.c s_quests rows by slot). 30 % in 4U -> 15 %.
INTRUDERS = {'m10821': {19: (0x17, 11303, 3)}, 'm10830': {1: (0x01, 11308, 2), 19: (0x17, 11303, 3)}}
# 4U quests of other packages with it (allocations.toml guest_in; nothing is built here, the owner's file stays as
# shipped): 11370 = Shrouded Nerscylla's m10902, whose builder left its intruder entry out (weight 30, state 1; the core
# adds it, allocations.toml guest_add, module/quest.c port_guest_add; rows from GU's G3 Zamtrios intruder q11304 slot
# 3, GU's only one of that rank). Checked by guest_checks (tools/quest4u.py guest_add_check).
GUEST_ADD = [(11370, 'shrouded_nerscylla', 'm10902', (11304, 3))]
# quests of another package that name it by its stand-in themselves (that owner's builder writes the record and asserts
# this guest_in): 11152 = Brute Tigrex's m10922 intruder (2026-12-14)
GUEST_NAMED = [(11152, 'brute_tigrex')]
ICON = alloc.board_byte(ALLOC['ui_icon'])   # board icon: Tigerstripe's cell (module/icons.c; 4U m10821 +0xE8 = 102 = icon 101 + 1,
                                             # its second icon 84 is a label cell, not a monster)


def spawn_4u(q):
    """4U boss spawn record ([+0x28] -> list of record pointers): (em, area, (x, y, z, w))"""
    rec = struct.unpack_from('<I', q, struct.unpack_from('<I', q, 0x28)[0])[0]
    return struct.unpack_from('<I', q, rec)[0], q[rec + 9], struct.unpack_from('<4f', q, rec + 0x10)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--hp-table', type=int, help="boss vital (HP) table byte, default GU's G3 Zamtrios hunt's (102 = "
                                                 'HP x 3.6); a lower table = shorter tests')
    ap.add_argument('--out', default=os.path.join(MON, 'romfs'))
    a = ap.parse_args()
    R = RomFS(paths.GU_ROMFS)
    q4s = arc_files(open(os.path.join(Q4U_DIR, ARC_4U), 'rb').read())
    for QID, SRC_4U in zip(ALLOC['quests'], SOURCES):
        build(R, a, q4s, QID, SRC_4U)
    guest_checks(R, q4s)


def guest_checks(R, q4s):
    """its places in other packages' quests (GUEST_ADD): asserted, nothing written"""
    for qid, owner, src, ref_ in GUEST_ADD:
        arc = os.path.join(paths.monster(owner), 'romfs', 'nativeNX', 'loc', 'arc', 'quest', 'q%07d.arc' % qid)
        quest4u.guest_add_check(R, ALLOC['name'], arc, qid, q4s['loc\\quest\\' + src][1], EM_4U, ref_)
    assert sorted(q for q, *_ in GUEST_ADD + GUEST_NAMED) == sorted(ALLOC.get('guest_in', [])), (
        'allocations.toml guest_in', ALLOC.get('guest_in'))


def build(R, a, q4s, QID, SRC_4U):
    sid = '%07d' % QID
    tpl = arc_files(R.read('/nativeNX/loc/arc/quest/q%07d.arc' % TPL))
    q4 = q4s['loc\\quest\\' + SRC_4U][1]
    assert q4[4:8] == b'v005' and struct.unpack_from('<H', q4, 0xC0)[0] == int(SRC_4U[1:]) and q4[0xC4] == STAGE_4U
    em4, area4, pos4 = spawn_4u(q4)
    frenzy = q4[spawn_rec_flag(q4)]
    assert em4 == EM_4U and frenzy == (SRC_4U == 'm10830'), 'not the Tigerstripe spawn of %s' % SRC_4U
    sub4 = struct.unpack_from('<IHH', q4, 0xDC)
    assert sub4 == ((0x204, 92, 3) if SRC_4U == 'm10821' else (0x4004, 92, 2)), SRC_4U

    # --- questData: the template's (G3 = stars 13, Hub, Dunes, start area, +0x1A, flags, money), then 4U's values
    qd = bytearray(tpl['loc\\quest\\questData\\questData_%07d' % TPL][1])
    assert len(qd) == quest4u.QD_SIZE and qd[0x12] == 13 and qd[0x14] == STAGE and qd[0x11] == 10
    struct.pack_into('<I', qd, 0x0C, QID)
    # clear rule +0x1d (C): quest+0xe8 = [1, 2, 3][+0x1d] (table 0x162a75a, init 0x3abe54); the clear check 0x3a027c
    # (per frame while state 2) clears on rule 1 when objective 0 is done (flags & 0x60 == 0x20), rule 2 needs
    # objectives 0 AND 1. One hunt = 0, as this template (tests 2026-10-21 with a two-hunt template: the kill
    # completed objective 0, the quest waited for the dropped objective 1).
    assert qd[0x1D] == 0
    qd[0x16] = struct.unpack_from('<I', q4, 0xB4)[0]       # 50 min (4U)
    qd[0x1F] = 1; struct.pack_into('<HH', qd, 0x20, EM_ID, 1)
    qd[0x24:0x29] = bytes(5)                               # no second objective (the template's Monoblos)
    # subquest {u8 type, u16 target, u16 code}: type 8 = wound / sever (m10821), the mod's frenzy type with 4U's count
    # (m10830); target = the real ID like the objective
    if sub4[0] == 0x204: struct.pack_into('<BHH', qd, 0x29, 8, EM_ID, SUB_CODE)
    else: struct.pack_into('<BHH', qd, 0x29, quest4u.SUBQ_FRENZY, EM_ID, sub4[2])
    # money / points (+0x31: fee, 0, reward, sub reward, academy, 0, sub academy, HRP, sub HRP): the template's (G3)
    # boss record {u16 id, subtype, aura, restore, HP / attack / other rows, byte 8, u16 size %, size table, stamina}:
    # the stand-in Zamtrios, GU's G3 Zamtrios rows (ROWS_GU) with aura 0; byte 8 = 2, size table 5 and stamina 3 as
    # GU's own G Zamtrios hunts (11207 / 11227 / 11304 / 11330; byte 8's meaning not traced); size 100 % (4U)
    hp, atk, other = gu_rows(R)
    if a.hp_table is not None: hp = a.hp_table
    assert struct.unpack_from('<H', q4, quest4u.STATS_4U)[0] == 100
    boss = struct.pack('<HBBBBBBBHBB', BOSS_ID, 0, 0, 1, hp, atk, other, 2, 100, 5, 3)
    qd[0x64:0x64 + 65] = boss + bytes(52)
    intr, intr_info, intr_out = [], [], []
    if SRC_4U in INTRUDERS:
        intr, intr_info, intr_out = quest4u.intruders_gu(
            R, qd, q4, INTRUDERS[SRC_4U], tpl['quest\\boss\\setEmMain\\b_m%02dem044_00' % STAGE][1],
            lambda gid, slot: 'b_m%02dem%03d_%02d' % (STAGE, gid & 0xff, 80 + slot))   # _8x: no GU / package name
    quest4u.board_icons(qd, [ICON], q4)
    for i, lang in enumerate(quest4u.QLANGS):
        qd[0xDF + 20 * i:0xDF + 20 * (i + 1)] = ref(quest4u.T_GMD, '%s_%s' % (sid, lang))
    qd = bytes(qd)

    # --- questLink + resources: setEmMain = the template's record with 4U's area and position (no rotation in 4U)
    se = bytearray(tpl['quest\\boss\\setEmMain\\b_m%02dem044_00' % STAGE][1])
    struct.pack_into('<I4f', se, 0x0C, area4, 0.0, *pos4[:3])
    res = [('quest\\boss\\setEmMain\\' + SETNAME, T_SET, bytes(se)),
           ('quest\\boss\\setEmMain\\b_m00em000_00', T_SET, tpl['quest\\boss\\setEmMain\\b_m00em000_00'][1]),
           ('quest\\zako\\emSetList\\z_m00d_000', T_ESL, tpl['quest\\zako\\emSetList\\z_m00d_000'][1])]
    # rewards: rows A / B from 4U (items: tools/items_em067_01.py), slots 2 / 3 the template's (G3 Hub coins),
    # slot 4 (subquest) = row A's table, as in 4U (its subquest list is row A's)
    rem_names = tuple(r % SRC_4U[-3:] for r in REMS)
    rems = {name: quest4u.rem_4u(q4, row, items_em067_01.gu_item) for row, name in zip(REWARD_ROWS_4U, rem_names)}
    assert struct.unpack_from('<I', q4, SUB_ROW_4U)[0] == struct.unpack_from('<I', q4, REWARD_ROWS_4U[0])[0], \
        'the 4U subquest rewards are not row A'
    tlink = tpl['loc\\quest\\questLink\\questLink_%07d' % TPL][1]
    # 15 refs: 5 setEmMain, 3 emSetList, 5 rem, supp, questPlus
    tnames = [tlink[8 + 20 * i + 4:8 + 20 * (i + 1)].split(b'\0')[0].decode() for i in range(15)]
    REM = [rem_names[0], rem_names[1], tnames[10], tnames[11], rem_names[0]]
    for r in sorted(set(REM)):
        res.append(('quest\\rem\\' + r, T_REM, rems[r] if r in rems else tpl['quest\\rem\\' + r][1]))
    res.append(('quest\\supp\\supp_' + sid, T_SUPP, tpl['quest\\supp\\supp_%07d' % TPL][1]))
    plus = tnames[14]
    res.append(('quest\\plus\\questPlus_' + plus, T_PLUS, tpl['quest\\plus\\questPlus_' + plus][1]))
    set_refs = [SETNAME] + ['b_m00em000_00'] * 4
    for slot, nm, data in intr:
        res.append(('quest\\boss\\setEmMain\\' + nm, T_SET, data))
        set_refs[slot] = nm
    link = tlink[:8] + b''.join(ref(T_SET, n) for n in set_refs) + ref(T_ESL, 'z_m00d_000') * 3
    link += b''.join(ref(T_REM, r) for r in REM) + ref(T_SUPP, 'supp_' + sid) + ref(T_PLUS, plus)
    assert len(link) == 308

    # --- text (4U, 5 languages) + arc layout + files (tools/quest4u.py)
    t4 = text4u(q4)
    gmds = quest4u.quest_gmds(tpl, TPL, sid, t4)
    quest4u.write(a.out, quest4u.assemble(res, link, gmds, qd, sid))
    print('quest %d: stage %d, %d min, em %#x (stand-in %#x), rows %d/%d/%d, spawn area %d %s, "%s"' % (
        QID, qd[0x14], qd[0x16], EM_ID, BOSS_ID, hp, atk, other, area4, pos4[:3], t4['eng'][0]))
    if intr_info: print('quest %d: intruders %s, %d %% from minute %d at %d %%; 4U intruders not added (4U em): %s' % (
        QID, intr_info, *qd[0xCC:0xCF], intr_out))
    kept = [e for e in quest4u.intruders_4u(q4) if e['em'] in INTRUDERS.get(SRC_4U, {})]   # intruders_gu's order
    for (slot, _, _), e in zip(intr, kept):
        if e['state']: print('quest %d: frenzy row { %d, %#x, %d }   /* 4U %s intruder, slot %d */' % (
            QID, QID, INTRUDERS[SRC_4U][e['em']][0], e['state'], SRC_4U, slot))
    if frenzy: print('quest %d: frenzy row { %d, %#x, %d } (4U %s spawn byte +0xF)' % (QID, QID, EM_ID, frenzy, SRC_4U))


def gu_rows(R):
    """(HP, attack, other) stat rows of GU's G3 Zamtrios hunt ROWS_GU: its boss record (questData +0x64) is the Hyper
    Zamtrios (id 0x43, aura byte 1)"""
    qd = arc_files(R.read('/nativeNX/loc/arc/quest/q%07d.arc' % ROWS_GU))['loc\\quest\\questData\\questData_%07d' % ROWS_GU][1]
    em, _, aura = struct.unpack_from('<HBB', qd, 0x64)
    assert qd[0x12] == 13 and em == 0x43 and aura == 1, (qd[0x12], em, aura)
    return tuple(qd[0x64 + 5:0x64 + 8])


def spawn_rec_flag(q):
    """offset of the 4U spawn record's byte +0xF (1 = frenzied in m10830)"""
    return struct.unpack_from('<I', q, struct.unpack_from('<I', q, 0x28)[0])[0] + 0xF


if __name__ == '__main__':
    main()
