"""build_em009_01_quest.py : Purple Gypceros' 4U quests for MHGU (one caravan quest for the village, two guild quests
for the hub), appended to GU's quest list by the core (module/quest.c quest_group_append; allocations.toml quests +
quest_append). Builder rules: Red Khezu's (monsters/red_khezu/tools/build_em003_01_quest.py: the Desert Seltas'
readers, monsters/desert_seltas/tools/build_seltas_quest.py; standin_alt, guests, a dropped intruder's weight scaled as
Black Diablos'), Blue Yian Kut-Ku's (the village quest: the 4U box with one Map at the start, the gate,
tools/quest_gates.py section QGAT), the intruders as GU's own (tools/tour4u.py: 4U's weights, chance and timing in
questData +0xCC..), the Sunken Hollow on its stage alias as Berserk Tetsucabra's quests (allocations.toml stage_alias,
maps/sunken_hollow), the small-monster subquest as Shrouded Nerscylla's (4U 0x101 -> GU type 1).

  build_em009_01_quest.py [--hp-table N] [--out DIR] [--only ID]

Writes (default DIR = monsters/purple_gypceros/romfs), per quest: the quest arc, loose questData / questLink and the 7
GMDs (tools/quest4u.py assemble / write); and gen/QGAT-quest.sec (the village quest's gate).

Quests (C, every 4U quest of quest00 / 01.arc that spawns em 10; scratch pq4u.py): caravan -> village, guild -> hub (the
user, 2026-11-08), no Arena or event quests:
  738    m00708 caravan 7 (High Rank) "Purse Snatcher", Sunken Hollow: hunt a Purple Gypceros; intruders Nerscylla 78,
         Deviljho 20, Savage Deviljho 2 (4U weights; 4U's emName calls em 43 "Deviljho" too), 30 % from minute 5, the
         first check 10 %; subquest slay 5 Altaroth
  10451  m10408 guild 4 "Purple People Eater", Primal Forest: hunt a Purple Gypceros; intruders Deviljho 30, Savage
         Deviljho 2, Gypceros 68, 30 % from minute 5, the first check 20 %; subquest wound his crest
  11142  m10812 guild 8 = G1 "Purple Pros", Sunken Hollow: hunt a Purple Gypceros; intruders Desert Seltas 50, Berserk
         Tetsucabra 30, Rajang 20 (4U em 19, the plain Rajang), 30 % from minute 10, the first check 10 %; subquest slay
         8 Altaroth
  He is also an intruder in other monsters' 4U quests (m10412 Kecha Wacha, m10416 a delivery, m10501 Rathian, m10825
  Nerscylla): GU's own quests cover those species; not ported here.
Placement (README: each quest sits where its monster's MH4U rank falls among MHGU's quests of the same species, C over
both games' quest lists, scratch pq4u.py / pqgu.py): 4U Gypceros' High Rank caravan quest m00709 is caravan 7, like
m00708, and GU's High Rank village Gypceros hunt q709 is village 7 -> 738 on village 7. 4U Gypceros' lowest High Rank
guild quests (m10419, m10421) are guild 4, like m10408, and GU's lowest High Rank hub Gypceros hunt q10415 is hub 4 ->
10451 on hub 4 (until 2026-11-30 allocations.toml named 10675 on hub 6 after q10644: that is GU's Hyper Gypceros hunt,
record aura 1, C). 4U Gypceros' lowest G quest is the G1 Harvest Tour m10808 he intrudes, and GU's lowest G Gypceros
hunts (q11109, q11124) are hub G1 -> 11142 on hub G1. 738 / 11142 run on the Sunken Hollow map (stage alias 13,
stage_alias_quests, package.toml requires maps/sunken_hollow), 10451 on GU's Primal Forest itself (stage 13 without the
alias: 4U's positions on GU's copy of 4U's map, S, as Black Gravios' 10781 and Stygian's quests there).

Sources (C unless marked):
  Template     per quest (QUESTS tpl): a GU quest of the same board and star and the same kind, board 10, not urgent,
               no Hyper record: stars / rank bytes, entry level +0x1A, start area, flags, money, small-monster rows
               (+0xA5..), questPlus, GMD unk word. Among several, the one whose fee is 4U's:
                 738    q709 (GU's own village 7 Gypceros hunt, on stage 13; fee / reward 400 / 3300, 4U 400 / 3600; the
                        only village 7 one-target hunt of fee 400 on that stage: q707 / q710 / q711 / q733 are not)
                 10451  q10415 (GU's own hub 4 Gypceros hunt on the Primal Forest, three intruder slots; fee / reward
                        600 / 5100, 4U 600 / 5700)
                 11142  q11106 (G1 hunt with two intruder slots and a "slay 8" small-monster subquest; fee / reward
                        800 / 7800 and sub reward 2700, 4U 800 / 8100 / 2700), re-staged 24 -> 13. GU's own G1 Gypceros
                        hunt q11109 and its G1 stage-13 hunt q11107 cost 1000
  Boss records the role's record in a GU quest (restore, HP / attack / other rows, byte 7 difficulty: QUESTS roles), the
               species' size table / stamina bytes 9 / 10 (species_bytes: the most common over GU's records of the
               species on the same board family and rank tier; Purple Gypceros takes Gypceros') and 4U's size % (4U 0 ->
               100, G). His own: GU Gypceros' record of the quest's star (q709 28 / 34 / 13, byte 7 1: 4U's row 28 is
               every 4U caravan 7 one-boss hunt's and GU's village 7 one-boss hunts all hold 28 / 34 / 13, Blue Yian
               Kut-Ku's builder; q10415 33 / 40 / 34, byte 7 2; q11109 60 / 81 / 84, byte 7 2: 4U's 60 is every 4U G1
               one-boss hunt's, Red Khezu's rows4u). Intruders: GU's record of the species as an intruder at the star
               (scratch pqrows.py: GU splits its intruder rows by species into two groups at every star, e.g. village 7
               21 / 34 / 13 for Yian Kut-Ku, Congalala, Daimyo, Cephadrome, Gypceros, Tetsucabra and 23 / 35 / 13 for
               the dromes, Bulldrome, Seltas, Great Maccao, Arzuros; Deviljho has his own row at every star):
                 738    Nerscylla = q733 slot 2 (Tetsucabra, 21 / 34 / 13): GU has no village 7 Nerscylla (her first
                        village records are village 8, q806 / q830), and she shares her group's row with Gypceros at
                        village 8 (23 / 45 / 15, q830 / q813) and hub G2 (56 / 86 / 85, q11217 / q11205), the group whose
                        village 7 row is 21 / 34 / 13; Deviljho and Savage Deviljho = q622 slot 4 (village 6, 29 / 72 /
                        53: GU's only village High Rank Deviljho intruder below 10 star, and GU has no village Savage
                        Deviljho; Blue Yian Kut-Ku's 737 the same)
                 10451  Deviljho = q10415 slot 4 (40 / 72 / 56 = 4U m10408's own block 2); Savage Deviljho = q10610
                        slot 4 (hub 6, 41 / 74 / 56 = m10408's own block 3: GU has none at hub 4 or 5, Red Khezu's 10549
                        the same); Gypceros = q10425 slot 2 (GU's hub 4 Gypceros intruder, 26 / 40 / 31; q10405 the same)
                 11142  Desert Seltas = q11109 slot 2 (GU's G1 Seltas intruder in its own G1 Gypceros hunt, 60 / 83 /
                        84); Rajang = q11108 slot 3 (GU's G1 Rajang intruder, 71 / 94 / 86; the Desert Seltas' 11138 the
                        same)
  Names        Purple Gypceros = the stand-in Gypceros (allocations.toml standin_id 0x9), swapped to 0x109 at spawn by
               module/main.c. 10451 holds a real Gypceros (the 68 % intruder): there he is named by Iodrome 0x10
               (allocations.toml standin_alt; GU has no second ID of the Gypceros class, C: registry pairs 0x1597ea4;
               the choice is argued there and in notes/quests.md). Desert Seltas (4U em 94, ported) = a guest of 11142
               named by his stand-in Seltas 0x4c (allocations.toml desert_seltas guest_in): swapped to his 0x14c while his
               package is installed, else GU's Seltas comes (module/main.c standin_swap), whose area files the Sunken
               Hollow rebuilds (maps/sunken_hollow package.toml [routes] em076_00). His own area files (em076_01) hold
               GU Seltas' Primal Forest records for map 13, not the Sunken Hollow's: an open point of his package or
               the map (notes/quests.md "Open"). Every other partner is GU's own monster by English name
               (tour4u.gu_ems; 4U em 43 = Savage Deviljho 0x52b, NAME_4U, S), each with area files the map rebuilds
               (738 / 11142) or GU's own map-13 records (10451, C: the area_link / area_eat / area_select / map_info of
               em043_00 / em043_05 / em009_00 list map 13; area_patrol, which covers few maps in GU, not Savage
               Deviljho's).
  Intruders    4U's list (+0x30, tour4u.intruders_4u): weight per entry, slots 2..4 in 4U's order; 4U's chance / first
               minute / first check (tour4u.intrude_4u) -> +0xCC / +0xCD / +0xCE, weights +0xD2..; +0x16F bit 3 set
               exactly with them; +0xCF..+0xD1 (each slot's requirement, Red Khezu's notes) 0 as 4U. Berserk
               Tetsucabra (4U em 91, 30 %) is neither a GU monster nor ported (its package is unshipped work in another
               tree): left out, the other weights scaled to 100 (Desert Seltas 71, Rajang 29; Black Diablos' rule), a
               DEVIATION (logged).
  Subquest     4U 0x204 {em 10, part 2} -> GU type 8 {0x109, code 1}: 4U's text names the crest (C: m10408 and Gypceros'
               m00709, same part 2), and GU's Gypceros code 1 is the crest (C: the subquest texts of q339 / q10644 /
               q11109 / q11247). 4U 0x101 {em 67 Altaroth, n} -> GU type 1 {Altaroth 0x101b, n} (C: GU q10431 /
               q10507 "slay 15 Altaroth", q11124 "slay 10"; 4U em 67 = GU's Altaroth by English name, small_gu). Sub
               money (+0x3D reward, +0x49 academy, +0x51 HRP): the template's where its subquest is of the same kind
               (11142), else (sub_money) GU's quest of the star and quest type (+0x10) with that kind of subquest: 738
               q708 (village 7 hunt, "slay 5" small monsters, 1200 / 120 / 20; q705 slays 8), 10451 q10421 (GU's only
               hub 4 hunt with a wound subquest: 1200 / 120 / 20; GU's other hub 4 wound subquest, q10411's 1200 /
               120 / 10, which Blue Yian Kut-Ku's hub copy takes for its Ancestral Steppe, is a quest of type 1 with a
               delivery objective, C: scratch rv_hub4sub.py over GU's hub 4 quests).
  Supply box   village: the 4U quest's (quest4u.supp_4u) with one Map at the start (map_only_start), as the earlier
               ports' village quests. Hub: a GU hub box of the same star, rank, objective type and stage (supp_tpl) with
               its delivery groups (+0x58), 4 Maps: 10451 q10415's, 11142 q11107's (G1, stage 13).
  Rewards      his own materials (items_em009_01.py, appended IDs) and the other 4U items as its OTHER_4U_GU, else by
               English name; a 4U item GU lacks is left out, logged. Reward slots 3 / 4 = GU's empty row rem_000000.
  Gate         738 (village): its GU monsters met once (tools/quest_gates.py: Nerscylla and Deviljho have no GU intro
               cutscene, so each must have been slain or captured once). Savage Deviljho (2 %) is not a condition
               (Blue Yian Kut-Ku's rule: GU has him at High Rank only as a hub 6 intruder). Hub quests none (the user's
               rule, 2026-11-10).
  Frenzy       m10812's intruders' spawn byte +0xF 1 (Desert Seltas, Rajang; the dropped Berserk Tetsucabra too): GU
               has no frenzy, left out (logged).
  Small monsters 4U's first set per area (the Desert Seltas' esl_4u); his subquests need their Altaroth.
  Spawns       each boss's setEmMain (+0x0C area, +0x10 yaw in degrees, +0x14 x / y / z) = its 4U spawn record's area
               (+9), position (+0x10) and yaw (+0x20, 16-bit: tour4u.boss_angles_4u -> degrees), Red Khezu's rule
               (monsters/red_khezu/tools/build_em003_01_quest.py docstring: Spawns). Until 2026-11-30 he took
               spawns_4u's fourth float (+0x1C, 0 in every 4U boss record) as his yaw and faced 0; the intruders'
               were right (tour4u). Gypceros' slot 137 d61740 reads no stage (C), as 4U's slot 54 0x7031c4: he comes
               in at his setEmMain's area and point; so do his quests' intruders (no stage-13 read in their classes'
               slot 137, Seltas' reads 15 only; scratch rk/t1/entry137.py).
  setEmMain    b_mSSemNNN_VV with VV = 60 + 10 k + slot (k = the quest's index in allocations.toml), one content per
               name over this builder's quests AND every other package's built quest arcs (other_sets: asserted). The
               earlier builders' 70 + 5 k + slot would give 10451's Deviljho / Savage Deviljho Red Khezu's 10549 names
               (b_m13em043_77 / _78) and 11142's Rajang the unshipped Berserk Tetsucabra's 11141 name (b_m13em023_73):
               names in use on stage 13 for his quests' ems (C, scratch pqsets.py over every worktree's built arcs):
               GU's below 60, Red Khezu's em043 77 / 78, Berserk Tetsucabra's em023 73, the tours' 90..92.
"""
import argparse, collections, glob, os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/purple_gypceros
ROOT = os.path.dirname(os.path.dirname(MON))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import paths                        # noqa: E402
sys.path.insert(0, paths.GU_PY)
import alloc, portdata, quest4u, quest_gates, tour4u   # noqa: E402
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'monsters', 'desert_seltas', 'tools'))
import items_em009_01               # noqa: E402
import build_seltas_quest as DS     # noqa: E402  the Desert Seltas' readers (4U quest files, GU records, small monsters)
from items4u import msg4u, text_4u  # noqa: E402
from quest4u import arc_files, text4u, ref, T_SET, T_ESL, T_REM, T_SUPP, T_PLUS, REWARD_ROWS_4U, SUB_ROW_4U  # noqa: E402
from romfs import RomFS             # noqa: E402

NAME = 'purple_gypceros'
ALLOC = alloc.monster(NAME)
EM_ID, BOSS_ID = ALLOC['em_id'], ALLOC['standin_id']   # 0x109; Gypceros 0x9, swapped at spawn
ALT, ALT_QUESTS = ALLOC['standin_alt'][0], ALLOC['standin_alt'][1:]   # Iodrome 0x10 where a real Gypceros is
EM_4U, GYPCEROS = 10, 0x9
STAGE_GU = {2: ALLOC['stage_alias'][0], 3: 13}   # 4U Sunken Hollow -> its alias (13), Primal Forest -> GU's 13
ICON = alloc.board_byte(ALLOC['ui_icon'])   # board icon: his cell (module/icons.c; 4U +0xE8 = 10)
INTRUDER_ICON = 106                 # GU's board icon of intruders (C: q10415 / q11109 [main, 106])
INTRUDER_SLOTS = tour4u.INTRUDER_SLOTS
INTRUDER_FLAG = 0x8                 # questData +0x16F bit 3: set exactly with +0xCC (C)
URGENT = 0x1
NAME_4U = {43: 'Savage Deviljho'}   # 4U emName names em 43 like its base ("Deviljho")
NO_GU = {91}                        # 4U intruders with no GU or ported monster: left out (docstring: Intruders)
GUEST = {94: 'desert_seltas'}       # 4U ems of another port, named by its standin_id (allocations.toml guest_in)
GATE_SKIP = {0x52b}                 # Savage Deviljho: never a gate condition (docstring: Gate)
ALTAROTH = (67, 0x101b, 10431)      # 4U em, GU ID, a GU quest whose subquest slays Altaroth (docstring: Subquest)
REM_EMPTY = struct.pack('<fI', 1.0, 1) + bytes(176)     # GU's rem_000000 (184 B, no group; C: q10706)
REWARD_SUBST = {}                   # 4U reward items GU names otherwise (none in his rows: every other one goes by name)
# k = index in allocations.toml quests; num = 4U quest; tpl = GU template (tpl_stage: its stage when re-staged); star /
# tier = GU star / rank tier (+0x12 / +0x13); roles = per boss in spawn order (GU quest, slot, the GU em that record
# holds) whose record gives restore / rows / byte 7; intruders = the same per kept 4U intruder em; sub = ('break', 4U em,
# 4U part, GU code) | ('slay', 4U small em); sub_money = the GU quest whose sub money it takes where the template's
# subquest is of another kind; supp_tpl = the GU hub quest whose box it takes (hub only); gate = the village rule (QGAT)
QUESTS = [
    dict(k=0, num=708, tpl=709, star=7, tier=3, roles=[(709, 0, 0x9)],
         intruders={27: (733, 2, 0x42), 42: (622, 4, 0x2b), 43: (622, 4, 0x2b)},
         sub=('slay', 67), sub_money=708, gate=True),
    dict(k=1, num=10408, tpl=10415, star=4, tier=3, roles=[(10415, 0, 0x9)],
         intruders={42: (10415, 4, 0x2b), 43: (10610, 4, 0x52b), 9: (10425, 2, 0x9)},
         sub=('break', 10, 2, 1), sub_money=10421, supp_tpl=10415, gate=False),
    dict(k=2, num=10812, tpl=11106, tpl_stage=24, star=11, tier=5, roles=[(11109, 0, 0x9)],
         intruders={94: (11109, 2, 0x4c), 19: (11108, 3, 0x17)},
         sub=('slay', 67), supp_tpl=11107, gate=False),
]
_SETS = {}           # setEmMain name -> data over every quest built: one content per name, as GU's


def species_bytes(R, gid, hub, tier):
    """(byte 9, byte 10) of GU's boss records of species gid (size table, stamina): the most common over GU's quests of
    the same board family (hub / village) and rank tier (+0x13), a tie broken by the count over all its records, and
    all its records where GU has none there (Black Diablos' rule)"""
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
        return (ALT if qid in ALT_QUESTS else BOSS_ID), EM_ID
    if em in GUEST:                        # another port's monster: its stand-in (the core swaps it while installed)
        g = alloc.monster(GUEST[em])
        assert qid in g.get('guest_in', []), (GUEST[em], qid, 'not in its guest_in')
        return g['standin_id'], g['standin_id']
    gid = ems[NAME_4U.get(em, msg4u('eng')['emName'][em])]
    # a GU boss must not hold the ID that names him in this quest (the core would swap it to him too)
    assert gid != (ALT if qid in ALT_QUESTS else BOSS_ID), (qid, hex(gid), 'a GU boss with his stand-in ID')
    return gid, gid


def set_name(stage, gid, k, slot):
    """setEmMain names: b_mSSemNNN_VV with VV = 60 + 10 k + slot (docstring: setEmMain)"""
    assert k < 3 and slot < 5, (k, slot)
    return 'b_m%02dem%03d_%02d' % (stage, gid & 0xff, 60 + 10 * k + slot)


def other_sets():
    """{setEmMain path: {data, ...}} of every other package's built quest arcs (monsters/*/romfs, maps/*/romfs)"""
    out = collections.defaultdict(set)
    pat = os.path.join(ROOT, '%s', '*', 'romfs', 'nativeNX', 'loc', 'arc', 'quest', 'q*.arc')
    for p in sorted(glob.glob(pat % 'monsters') + glob.glob(pat % 'maps')):
        if os.path.abspath(p).startswith(os.path.abspath(MON) + os.sep): continue
        for name, (t, d) in arc_files(open(p, 'rb').read()).items():
            if t == T_SET: out[name].add(d)
    return out


def esl_ems(data):
    """{GU em} of a GU emSetList (the Desert Seltas' format: 14 block offsets after 'esl\\0' + u32, a block 'ESD\\0' +
    u32 + u16 n, n records of 0x24 B starting with the u16 em)"""
    out = set()
    for a in range(14):
        b = struct.unpack_from('<I', data, 8 + 4 * a)[0]
        if not b: continue
        assert data[b:b + 4] == b'ESD\0', ('emSetList block', a)
        n = struct.unpack_from('<H', data, b + 8)[0]
        out.update(struct.unpack_from('<H', data, b + 10 + 0x24 * i)[0] for i in range(n))
    return out


def intruder_frenzy(q4):
    """names of the 4U intruders (weight > 0, kept or not) whose spawn byte +0xF is set (frenzy; GU has none)"""
    o, out = struct.unpack_from('<I', q4, tour4u.INTRUDERS_4U)[0], []
    names4 = msg4u('eng')['emName']
    while o and struct.unpack_from('<I', q4, o)[0] != 0xffff:
        w, em = struct.unpack_from('<II', q4, o)
        if w and q4[o + 4 + 0xF]:
            out.append('%s %d%s' % (NAME_4U.get(em, names4[em]), q4[o + 4 + 0xF], ' (left out)' if em in NO_GU else ''))
        o += 0x2C
    return out


def build(R, ems, gu_item, names, zmap, others, out, spec, hp_table=None):
    k, num, tpl_id = spec['k'], spec['num'], spec['tpl']
    qid = ALLOC['quests'][k]
    sid, m4 = '%07d' % qid, 'm%05d' % num
    village = qid < 10000
    assert village == bool(spec['gate']) == ('supp_tpl' not in spec), (qid, 'the village quest has the gate and the 4U box')
    q4 = DS.quest_4u(num)
    sp = DS.spawns_4u(q4)
    names4 = msg4u('eng')['emName']
    angs = tour4u.boss_angles_4u(q4)       # docstring: Spawns (the yaw at +0x20; spawns_4u's fourth float is 0)
    assert len(angs) == len(sp) and all(s[3][3] == 0 for s in sp), (m4, 'spawn records')
    bosses = [dict(em=s[0], count=s[1], area=s[2], pos=s[3][:3], ang=a, round=r, frenzy=s[6], block=i, slot=i,
                   role=spec['roles'][i])
              for i, (s, r, a) in enumerate(zip(sp, DS.rounds(sp), angs))]
    assert len(bosses) == len(spec['roles']) == 1 and bosses[0]['em'] == EM_4U and bosses[0]['count'] == 1 and \
        not bosses[0]['frenzy'] and len({s[4] for s in sp}) == 1, (m4, sp)   # him alone, no frenzy, one list (C)
    # intruders (tools/tour4u.py readers): weights, 4U's chance / minute / first check; NO_GU ones dropped, the others'
    # weights scaled to 100; entry i of 4U's list has stat block 2 + i (C: m10408 blocks 2..4 = Deviljho's, Savage
    # Deviljho's and Gypceros' rows, Red Khezu's m10511 / m10836)
    intr, dropped = [], []
    o = struct.unpack_from('<I', q4, tour4u.INTRUDERS_4U)[0]
    if o and struct.unpack_from('<I', q4, o)[0] != 0xffff:
        for i, (w, em, area, pos, ang) in enumerate(tour4u.intruders_4u(q4)):
            if not w: continue
            (dropped if em in NO_GU else intr).append((w, em, area, pos, ang, 2 + i))
    assert sorted(e for _, e, *_ in intr) == sorted(spec.get('intruders', {})), (m4, intr)
    assert intr, (m4, 'every quest of his has intruders')
    tot = sum(w for w, *_ in intr)
    weights = [round(100 * w / tot) for w, *_ in intr]
    weights[0] += 100 - sum(weights)
    assert len(intr) <= len(INTRUDER_SLOTS), (m4, intr)
    for (w, em, area, pos, ang, block), slot, gw in zip(intr, INTRUDER_SLOTS, weights):
        bosses.append(dict(em=em, count=1, area=area, pos=pos, ang=ang, round=0, frenzy=0, block=block, slot=slot,
                           role=spec['intruders'][em], weight=gw, weight4=w))
    stage = STAGE_GU[q4[0xC4]]
    tpl = arc_files(R.read('/nativeNX/loc/arc/quest/q%07d.arc' % tpl_id))
    objs, sub4 = DS.objectives_4u(q4)

    # --- questData: the template's (rank, board, start area, flags, money), then 4U's values
    qd = bytearray(tpl['loc\\quest\\questData\\questData_%07d' % tpl_id][1])
    assert len(qd) == quest4u.QD_SIZE and qd[0x14] == spec.get('tpl_stage', stage), (tpl_id, 'not on the stage')
    assert (qd[0x11], qd[0x12], qd[0x13], qd[0x10]) == (10, spec['star'], spec['tier'], 0) and \
        (tpl_id < 10000) == village, (tpl_id, 'board / star / rank tier / board family')
    assert not struct.unpack_from('<H', qd, 0x16F)[0] & URGENT, (tpl_id, 'template is an urgent quest')
    assert not any(qd[0xAD:0xCC]), (tpl_id, 'template with more spawn settings than the +0xA8 condition')
    assert not any(r[0] and r[2] for r in DS.boss_records(qd)), (tpl_id, 'template with a Hyper record')
    assert struct.unpack_from('<I', qd, 0x31)[0] == struct.unpack_from('<I', q4, 0xA4)[0], (tpl_id, 'fee not 4U\'s')
    qd[0x14] = stage
    struct.pack_into('<I', qd, 0x0C, qid)
    qd[0x16] = struct.unpack_from('<I', q4, 0xB4)[0]       # minutes (4U)
    qd[0xA8:0xAD] = bytes(5)                                # GU's spawn condition (the Desert Seltas' rule)
    # objective: hunt (1) him by his spawn ID (4U +0xA0 = 3 on every hunt here; 8 = hunt all, the earlier builders)
    assert q4[0xA0] == 3 and objs == [(1, EM_4U, 1)], (m4, objs)
    qd[0x1D] = 0
    qd[0x1F:0x29] = bytes(10)
    struct.pack_into('<BHH', qd, 0x1F, 1, EM_ID, 1)
    # subquest
    sub = spec['sub']
    if sub[0] == 'break':
        assert sub4 == (0x204, sub[1], sub[2]), (m4, 'the 4U subquest is not this wound', sub4)
        struct.pack_into('<BHH', qd, 0x29, 8, gu_of(sub[1], qid, ems)[1], sub[3])
    else:                                  # slay n small monsters of one kind: GU type 1 (Shrouded Nerscylla's m01014)
        assert sub[0] == 'slay' and sub4[:2] == (0x101, sub[1]) and 1 <= sub4[2] <= 99, (m4, sub4)
        struct.pack_into('<BHH', qd, 0x29, 1, zmap[sub[1]], sub4[2])
    tsub = tpl['loc\\quest\\questData\\questData_%07d' % tpl_id][1][0x29]
    if tsub == qd[0x29]:
        assert 'sub_money' not in spec, (tpl_id, 'the template has this kind of subquest: its own sub money')
        sub_money = 'the template\'s'
    else:                                  # the sub money of a GU quest of this star with this kind of subquest
        mq = DS.quest_data(R, spec['sub_money'])
        assert (mq[0x10], mq[0x12], mq[0x13], mq[0x29]) == (qd[0x10], qd[0x12], qd[0x13], qd[0x29]) and \
            (spec['sub_money'] < 10000) == village, ('sub money quest of another type / star / rank / kind',
                                                     spec['sub_money'])
        assert not any(r[0] and r[2] for r in DS.boss_records(mq)), ('sub money of a Hyper quest', spec['sub_money'])
        for o in (0x3D, 0x49, 0x51):
            qd[o:o + 4] = mq[o:o + 4]
        sub_money = 'GU q%d\'s' % spec['sub_money']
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
            'supp_tpl of another star / rank / objective type / map', st_id)
        qd[0x58:0x60] = sq[0x58:0x60]
        box = 'GU q%d' % st_id

    # --- boss records: the role's record (restore, rows, byte 7), the species' bytes 9 / 10, 4U's size %
    recs, info = [bytes(13)] * 5, []
    for b in bosses:
        named, spawn = gu_of(b['em'], qid, ems)
        rq, rs, rem = b['role']
        role = DS.boss_records(DS.quest_data(R, rq))[rs]
        assert role[0] == rem and role[1] == 0 and role[2] == 0 and role[3] == 1, (rq, rs, role)
        f9, f10 = species_bytes(R, GYPCEROS if b['em'] == EM_4U else spawn, not village, spec['tier'])
        hp = hp_table if (hp_table is not None and b['em'] == EM_4U) else role[4]
        size = DS.stats_block(q4, b['block'])[0] or 100
        recs[b['slot']] = struct.pack('<HBBBBBBBHBB', named, 0, 0, role[3], hp, role[5], role[6], role[7], size, f9, f10)
        info.append('slot %d %#x %d/%d/%d (q%d slot %d) size %d bytes 9 / 10 %d / %d round %d%s' % (
            b['slot'], named, hp, role[5], role[6], rq, rs, size, f9, f10, b['round'],
            ' weight %d (4U %d)' % (b['weight'], b['weight4']) if 'weight' in b else ''))
    qd[0x64:0x64 + 65] = b''.join(recs)
    chance, minute, start = tour4u.intrude_4u(q4)
    ws = [b['weight'] for b in bosses if 'weight' in b]
    assert sum(ws) == 100, ws
    qd[0xCC:0xD5] = bytes([chance, minute, start, 0, 0, 0] + ws + [0] * (3 - len(ws)))
    struct.pack_into('<H', qd, 0x16F, struct.unpack_from('<H', qd, 0x16F)[0] | INTRUDER_FLAG)
    qd[0xD6:0xDB] = bytes([ICON, INTRUDER_ICON, 0, 0, 0])   # his icon, one intruder icon (4U +0xE8 likewise: 10, 84)
    for i, lang in enumerate(quest4u.QLANGS):
        qd[0xDF + 20 * i:0xDF + 20 * (i + 1)] = ref(quest4u.T_GMD, '%s_%s' % (sid, lang))

    # --- questLink + resources: 15 refs = 5 setEmMain, 3 emSetList, 5 rem (A, B, slot 3, slot 4, subquest), supp, questPlus
    tlink, tnames = DS.link_names(tpl, tpl_id)
    assert tnames[0] != 'b_m00em000_00', tpl_id
    base_set = tpl['quest\\boss\\setEmMain\\' + tnames[0]][1]
    res, setrefs = [], ['b_m00em000_00'] * 5
    for b in bosses:                       # the template's first setEmMain, 4U's area, position, yaw, the round
        se = bytearray(base_set)
        (x, y, z), rot = b['pos'], tour4u.degrees(b['ang'])     # 16-bit angle -> GU's degrees (docstring: Spawns)
        struct.pack_into('<I', se, 8, b['round'])
        struct.pack_into('<I4f', se, 0x0C, b['area'], rot, x, y, z)
        n = set_name(stage, gu_of(b['em'], qid, ems)[0], k, b['slot'])
        path = 'quest\\boss\\setEmMain\\' + n
        assert path not in tpl, ('setEmMain name taken by the template', n)
        assert _SETS.setdefault(n, bytes(se)) == bytes(se), ('setEmMain %s differs between quests' % n)
        assert others.get(path, {bytes(se)}) == {bytes(se)}, ('setEmMain %s differs from another package\'s' % n)
        res.append((path, T_SET, bytes(se)))
        setrefs[b['slot']] = n
    res.append(('quest\\boss\\setEmMain\\b_m00em000_00', T_SET, tpl['quest\\boss\\setEmMain\\b_m00em000_00'][1]))
    esl_data, nzak, zak_out = DS.esl_4u(q4, zmap)
    if sub[0] == 'slay':                   # the subquest's small monsters are in the quest's own set
        assert zmap[sub[1]] in esl_ems(esl_data), (m4, 'no subquest small monster in the 4U set')
    esl = ['z_m%02dd_%d' % (stage, qid), 'z_m00d_000', 'z_m00d_000']
    res.append(('quest\\zako\\emSetList\\' + esl[0], T_ESL, esl_data))
    res.append(('quest\\zako\\emSetList\\z_m00d_000', T_ESL, tpl['quest\\zako\\emSetList\\z_m00d_000'][1]))
    ptr = lambda o: struct.unpack_from('<I', q4, o)[0]
    rows = {'rem_%sa' % m4: REWARD_ROWS_4U[0], 'rem_%sb' % m4: REWARD_ROWS_4U[1]}
    sub_name = 'rem_%sa' % m4
    if ptr(SUB_ROW_4U) and ptr(SUB_ROW_4U) != ptr(REWARD_ROWS_4U[0]):
        sub_name = 'rem_%ss' % m4
        rows[sub_name] = SUB_ROW_4U
    rems = {name: quest4u.rem_4u(q4, row, gu_item) for name, row in rows.items()}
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

    # --- text (4U, 5 languages; Chinese from lang/zh_*.toml) + arc layout + files (tools/quest4u.py)
    t4 = text4u(q4)
    gmds = quest4u.quest_gmds(tpl, tpl_id, sid, t4)
    qd = bytes(qd)
    quest4u.write(out, quest4u.assemble(res, link, gmds, qd, sid))
    # --- the gate (village only): its GU monsters' first meetings (tools/quest_gates.py)
    gate_ems = [gu_of(b['em'], qid, ems)[1] for b in bosses if b['em'] != EM_4U]
    conds = quest_gates.gates([e for e in gate_ems if e not in GATE_SKIP]) if spec['gate'] else []
    frenzy = intruder_frenzy(q4)
    print('quest %d = 4U %s (tpl q%d): star %d class %d stage %d, %d min, hunt %s, sub %s (money %s); box %s; '
          'bosses %s; icons %s; small monsters %d%s; intruders +0xCC %s%s%s; gate %s%s; "%s"' % (
              qid, m4, tpl_id, qd[0x12], qd[0x13], stage, qd[0x16], qd[0x1F:0x29].hex(' '), qd[0x29:0x2E].hex(' '),
              sub_money, box, info, list(qd[0xD6:0xDB]), nzak,
              ' (left out: %s)' % ', '.join(zak_out) if zak_out else '', qd[0xCC:0xD5].hex(' '),
              '; 4U intruders with no GU monster LEFT OUT (deviation): %s' % [(w, NAME_4U.get(e, names4[e]))
                                                                             for w, e, *_ in dropped] if dropped else '',
              '; 4U frenzy of %s DROPPED (deviation)' % ', '.join(frenzy) if frenzy else '',
              [quest_gates.describe(c) for c in conds] or 'none (a hub quest)',
              ' (not %s)' % ', '.join('%#x' % e for e in GATE_SKIP) if spec['gate'] else '', t4['eng'][0]))
    return qid, conds


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--hp-table', type=int, help='his vital (HP) table byte instead of the role\'s (shorter tests)')
    ap.add_argument('--out', default=os.path.join(MON, 'romfs'))
    ap.add_argument('--only', type=int, help='build only this GU quest ID')
    a = ap.parse_args()
    R = RomFS(paths.GU_ROMFS)
    names = DS.gu_names(R)
    by_name = {n: ids[0] for n, ids in names.items()}
    mats = items_em009_01.materials(R)
    names4 = text_4u('eng')[0]
    ours = {k: ALLOC['items'][0] + i for i, k in enumerate(items_em009_01.ITEMS_4U)}
    ours.update(items_em009_01.OTHER_4U_GU)
    ours.update(REWARD_SUBST)

    def gu_item(k):
        if k in ours: return ours[k]
        if names4[k] in by_name: return by_name[names4[k]]
        print('reward: 4U %d %s has no GU item (left out)' % (k, names4[k]))
        return None
    assert mats.gu_item(items_em009_01.ITEMS_4U[0]) == ALLOC['items'][0]
    ems = tour4u.gu_ems(R)
    zmap = DS.small_gu()
    em4, gid, gq = ALTAROTH                # 4U Altaroth = GU's, and GU slays it in a type-1 subquest (docstring)
    assert zmap.get(em4) == gid and struct.unpack_from('<BH', DS.quest_data(R, gq), 0x29) == (1, gid), ALTAROTH
    others = other_sets()
    gates = {}
    for spec in QUESTS:
        if a.only in (None, ALLOC['quests'][spec['k']]):
            q, c = build(R, ems, gu_item, names, zmap, others, a.out, spec, a.hp_table)
            if c: gates[q] = c
    if a.only is None:                     # QGAT records only for gated (village) quests
        print('wrote', portdata.write_section(NAME, quest_gates.section(gates), 'quest'))


if __name__ == '__main__':
    main()
