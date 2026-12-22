"""build_em093_quest.py : Great Jaggi's 4U quests for MHGU (four hunts: two caravan quests for the village, two guild
quests for the hub; four where he only intrudes: docstring Intruder quests), appended to GU's quest list by the core (module/quest.c quest_group_append; allocations.toml quests +
quest_append). Brute Tigrex's builder (monsters/4u/brute_tigrex/tools/build_em032_01_quest.py) runs every quest, as for
Molten Tigrex: this file gives it his IDs, quests and stage map. Its one addition for him is the opt-in subquest kind
'slay' (4U 0x101 {small monster, n} -> GU type 1 {small GU ID, n}, GU's q212 form); its other quests are unchanged.
C = read in code / data, S = strong, G = guess.

  build_em093_quest.py [--hp-table N] [--out DIR] [--only ID]

Quests (C, 4U quest00 / 01.arc with em 15 as a boss and a hunt objective, study-great-jaggi.md; the user's default
2026-12-14: only the 4 hunts; his intruder-only quests and the Harvest Tours are open questions, not built):
  235    m00208 caravan 2 (4U rank 1 = Low): hunt him, Ancestral Steppe (4U stage 1 -> GU 11) area 6; subquest slay 3
         Jaggia (4U 0x101 {57, 3} -> GU {0x1023, 3}); fee 100
  745    m00713 caravan 7 (rank 2 = High): hunt him (area 4) and a Gendrome (area 7), Dunes (17 -> GU 5); subquest
         deliver 1 Large Wyvern Tear; fee 400
  10136  m10110 guild 1 (Low): hunt him, Ancestral Steppe area 6; subquest wound his head (4U 0x204 {15, group 2})
  10452  m10415 guild 4 (High): hunt 2 Great Jaggi (areas 6 and 4), Ancestral Steppe; subquest slay 6 Jaggia
Placement (S, Brute's rules): caravan N -> village N, guild N -> hub N (GU's own Great Maccao / Jaggi quests sit on
  village 2 / hub 1 / hub 4: q206 / q10106 / q10421, C). The Ancestral Steppe opens in High Rank only in GU (its first
  quests there: village 7 class 3, hub 4, C), so his Low Rank quests on it go to High Rank on the same map (placement
  v2, the maintainer, 2026-12-18, community report): 235 village 2 -> 7, 10136 and 10137 hub 1 -> 4, with the reward
  rows of his 4U High Rank quest of that board (Brute's rem_4u: m00713 village, m10415 hub; 4U's rows are his Low
  Rank materials).
Templates (a GU quest of the same board family, star, rank tier and kind; re-staged, Brute's tpl_stage):
  235    q728 (village 7 High one-target Great Maccao hunt, stage 24, fee 200, 4U 100: the template's money); sub
         money q705 (village 7 High slay subquest)
  745    q732 (village 7 High two-target hunt on the Dunes, fee 800, 4U 400: the template's money); sub money q706
         (village 7 High delivery subquest)
  10136  q10409 (hub 4 one-target hunt on the Steppe, fee 500, 4U 200: the template's money); sub money q10421 (hub 4
         wound subquest, Great Maccao's head)
  10452  q10421 (hub 4 two-Great-Maccao hunt, board 8, fee 400 = m10415's); sub money q10423 (hub 4 slay subquest)
Boss records (Brute's rule: the role's record in a GU quest of the same star / rank; species bytes 9 / 10 of his stand-in
  Great Maccao 0x55): 235 q728 slot 0 (GU's village 7 High Great Maccao hunt), 745 q732 slots 0 / 1 (GU's village 7
  two-target hunt), 10136 q10410 slot 0 (GU's hub 4 Great Maccao capture on the Steppe), 10452 q10421 slots 0 / 1 (GU's
  hub 4 two-Maccao hunt).
Subquest codes: 10136 wound the head -> GU code 1 = Great Maccao's head code (q208 / q728 / q10421 '08 55 00 01 00',
  C) = GU break group 1, his own head record's (build_em093_arc.py dtbparts). 4U's second word is the break group too
  (0x6a8920, C): 2 = his head record's group (emd word 32).
Supply box: the 4U quest's (quest4u.box_4u, 2026-12-14 user rule), deliveries by 4U's triggers.
Gate: village quests their GU monsters met once (tools/quest_gates.py): 745 Gendrome; 235 has no other monster, so
  none. Hub quests none.
setEmMain: b_mSSem085_VV / b_mSSem015_VV with VV = 80 + 5 k + slot (Brute 10.., Molten / Azure 50.., Emerald 75..;
  asserted against every other quest); the intruder quests their own set_vv 40 / 45 / 50 / 55 + slot (80 + 5 k would
  pass 99).
Intruder quests (2026-12-15, user "Eindringling-Quests auch einbauen"; C: 4U quest00 / 01.arc, every record read by
  the builder; Brute's builder opt-ins intruder_only / objective 'slay' / obj_item / obj_icon / stats_4u / set_vv):
  236    m00211 "Bug Appetit" caravan 2 (Low), Sunken Hollow (4U stage 2 -> the alias 13): hunt a Seltas (area 2);
         he intrudes 100 % in area 2 (4U chance 50, from minute 5, first check 30); subquest slay 5 Bnahabra; fee
         200 -> q212's money (tpl q212, village 2 one-target hunt, re-staged 5 -> 13). Seltas' record = q212 slot 0
         (GU's village 2 one-target row 11 / 2 / 3; GU has Seltas only in High Rank quests, C, but its carve file has a
         Low Rank table, S). Gate: Seltas slain once (registry 61).
  351    m00304 "Rhenoplos Slayer" caravan 3 (Low), Sunken Hollow: slay 5 Rhenoplos (GU type 1 {0x1019, 5}, q207's
         form); he intrudes 100 % in area 2 (4U 80 / minute 4 / 30); no subquest; tpl q307 (village 3 slay with an
         intruder slot, fee 200, 4U 100: its money), re-staged 101 -> 13. No GU monster: no gate.
  845    m00815 "Desert Delinquents" caravan 8 (High), Dunes (17 -> GU 5): slay 8 Remobra; intruders (4U order) him 40
         (area 4), Gendrome 40 (area 10), Pink Rathian 20 (area 2; a port: guest, named by her stand-in Rathian 0x1,
         allocations.toml pink_rathian guest_in 845); 4U chance 100 / minute 2 / 80; subquest deliver 5 Tropical
         Berry (money q833's: village 8 High delivery subquest); tpl q816 (village 8 slay with an intruder slot, fee
         300, 4U 400), re-staged 23 -> 5. Gendrome's record q816 slot 2 (GU's village 8 intruder row), Rathian's q828
         slot 2 (GU's village 8 Rathian intruder). Gate: Gendrome's and Rathian's intro cutscenes (9 / 0). 4U's Delex
         in the small-monster set: no GU monster, left out (as Brute's Dunes quests).
  10137  m10103 "Local Yolk" guild 1 (Low), Ancestral Steppe: deliver 4 Gargwa Eggs (GU 2105; GU has no egg item
         point, its Gargwa drop the eggs, S: 4U's set has Gargwa); he intrudes 100 % in area 6 (4U 100 / minute 2 /
         90); subquest deliver 1 Gold Gargwa Egg; hub 4 (placement v2, above): tpl q10419 (hub 4 delivery with an
         intruder slot and a delivery subquest, fee 300, 4U 200: the template's money), re-staged 13 -> 11; his record
         and rows GU's hub 4 Great Maccao intruder (q10409 slot 2), not his 4U Low Rank rows. Hub: no gate.
  His record in each: the role quest's intruder record (q210 / q309 slot 4 / q816 / q10409: Great Maccao's or the
  star's intruder row) for bytes 3 / 7, his HP / attack / other rows = his 4U stat block's em_nando_tbl rows mapped to
  GU's equal rows (stats_4u, Dah'ren Mohran's rule; 845's other row 102 -> GU 12 is the nearest, logged; 10137: the
  record's own rows, above), size 4U's.
  Board icons: the objective's (GU q207 Rhenoplos 92, q520 Remobra 88, q327 Gargwa Egg) or Seltas' (q703), then
  GU's intruder icon 106. Not built: m00210 "Crystal Clearing" (deliver 4 Sulfur Crystals: no GU item, and the
  Sunken Hollow drops it from its gathering points, C: maps/4u/sunken_hollow build_sunken_hollow.py ITEM_DROPPED).
"""
import argparse, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/great_jaggi
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import paths                        # noqa: E402
sys.path.insert(0, paths.GU_PY)
sys.path.insert(0, os.path.join(ROOT, 'monsters', '4u', 'brute_tigrex', 'tools'))
import alloc, portdata, tour4u      # noqa: E402
import build_em032_01_quest as B    # noqa: E402  Brute Tigrex's builder (its code; its globals set below)
sys.path.insert(0, HERE)
import items_em093                  # noqa: E402
from items4u import text_4u         # noqa: E402
from romfs import RomFS             # noqa: E402

NAME = 'great_jaggi'
ALLOC = alloc.monster(NAME)
EM_4U, JAGGIA_4U = 15, 57
BNAHABRA_4U, RHENOPLOS_4U, REMOBRA_4U = 71, 51, 61           # 4U emName (C)
GENDROME_4U, PINK_4U = 13, 3                                 # Gendrome; Pink Rathian (a port: guest, see setup)
TROPICAL_BERRY_4U, GARGWA_EGG_4U, GOLD_GARGWA_EGG_4U = 1726, 812, 813   # 4U item IDs (C: the quests' records)
QUESTS = [
    dict(k=0, num=208, tpl=728, tpl_stage=24, star=7, tier=3, roles=[(728, 0, 0x55)],
         sub=('slay', JAGGIA_4U), sub_money=705, rem_4u=713, fee_tpl=True, gate=True),
    dict(k=1, num=713, tpl=732, tpl_stage=5, star=7, tier=3, roles=[(732, 0, 0x13), (732, 1, 0x2c)],
         sub=('deliver', B.LWT), sub_money=706, fee_tpl=True, gate=True),
    dict(k=2, num=10110, tpl=10409, tpl_stage=11, star=4, tier=3, roles=[(10410, 0, 0x55)],
         sub=('break', EM_4U, 2, 1), sub_money=10421, rem_4u=10415, fee_tpl=True, gate=False),
    dict(k=3, num=10415, tpl=10421, tpl_stage=1, board=8, star=4, tier=3, roles=[(10421, 0, 0x55), (10421, 1, 0x55)],
         sub=('slay', JAGGIA_4U), sub_money=10423, gate=False),
    # his 4U intruder-only quests (user 2026-12-15 "Eindringling-Quests auch einbauen"; docstring: Intruder quests)
    dict(k=4, num=211, tpl=212, tpl_stage=5, star=2, tier=0, roles=[(212, 0, 0xf)], intruder_only=True,
         intruders={EM_4U: (210, 2, 0x55)}, sub=('slay', BNAHABRA_4U), fee_tpl=True, stats_4u=True, set_vv=40,
         gate=True),
    dict(k=5, num=304, tpl=307, tpl_stage=101, type=1, star=3, tier=0, roles=[], intruder_only=True,
         intruders={EM_4U: (309, 4, 0x55)}, objective='slay', obj_small=RHENOPLOS_4U, obj_icon=207, sub=None,
         fee_tpl=True, stats_4u=True, set_vv=45, gate=True),
    dict(k=6, num=815, tpl=816, tpl_stage=23, type=1, star=8, tier=3, roles=[], intruder_only=True,
         intruders={EM_4U: (816, 2, 0x25), GENDROME_4U: (816, 2, 0x25), PINK_4U: (828, 2, 0x1)},
         objective='slay', obj_small=REMOBRA_4U, obj_icon=520, sub=('deliver', TROPICAL_BERRY_4U), sub_money=833,
         fee_tpl=True, stats_4u=True, set_vv=50, gate=True),
    dict(k=7, num=10103, tpl=10419, tpl_stage=13, type=3, star=4, tier=3, roles=[], intruder_only=True,
         intruders={EM_4U: (10409, 2, 0x55)}, objective='deliver', obj_item=GARGWA_EGG_4U, obj_icon=327,
         sub=('deliver', GOLD_GARGWA_EGG_4U), rem_4u=10415, fee_tpl=True, set_vv=55, gate=False),
]


def setup():
    """Brute's builder on his entry: its module globals (read by its build()) set to Great Jaggi's"""
    B.NAME, B.ALLOC, B.MON = NAME, ALLOC, MON
    B.EM_ID, B.BOSS_ID = ALLOC['em_id'], ALLOC['standin_id']
    B.ALT_ID, B.ALT_QUESTS = None, ()
    B.EM_4U = EM_4U
    B.TIGREX = ALLOC['standin_id']                 # species bytes 9 / 10 of his stand-in Great Maccao (docstring)
    B.STAGE_GU = {1: 11, 17: 5,                    # Ancestral Steppe -> GU's 11, Dunes -> GU's 5,
                  2: ALLOC['stage_alias'][0]}      # Sunken Hollow -> its alias (13, maps/4u/sunken_hollow)
    B.ICON = alloc.board_byte(ALLOC['ui_icon'])
    B.ICON_GU = {0xf: 10111,                       # Gendrome's board icon: GU's q10111 (Gendrome first, C)
                 0x4c: 703}                        # Seltas': GU's q703 (Seltas first, C)
    B.GUEST, B.GUEST_ITEMS = {PINK_4U: 'pink_rathian'}, ()   # m00815's intruder (her guest_in 845)
    B.SET_BASE = 80
    B.QUESTS = QUESTS
    B._SETS.clear()


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--hp-table', type=int, help='his vital (HP) table byte instead of the role\'s (shorter tests)')
    ap.add_argument('--out', default=os.path.join(MON, 'romfs'))
    ap.add_argument('--only', type=int, help='build only this GU quest ID')
    a = ap.parse_args()
    setup()
    R = RomFS(paths.GU_ROMFS)
    names = B.DS.gu_names(R)
    by_name = {n: ids[0] for n, ids in names.items()}
    mats = items_em093.materials(R)
    names4 = text_4u('eng')[0]
    ours = {k: ALLOC['items'][0] + i for i, k in enumerate(items_em093.ITEMS_4U)}
    ours.update(items_em093.OTHER_4U_GU)

    def gu_item(k):
        if k in ours: return ours[k]
        if names4[k] in by_name: return by_name[names4[k]]
        print('reward: 4U %d %s has no GU item (left out)' % (k, names4[k]))
        return None
    assert mats.gu_item(items_em093.ITEMS_4U[0]) == ALLOC['items'][0]
    ems = tour4u.gu_ems(R)
    zmap = B.DS.small_gu()
    others = B.other_sets(R)
    fz = B.frenzy_rows()
    gates = {}
    assert len(QUESTS) == len(ALLOC['quests']) and [s['k'] for s in QUESTS] == list(range(len(QUESTS)))
    for spec in QUESTS:
        qid = ALLOC['quests'][spec['k']]
        if a.only not in (None, qid): continue
        q, c = B.build(R, ems, gu_item, names, zmap, others, fz, a.out, spec, a.hp_table)
        if c: gates[q] = c
    if a.only is None:
        print('wrote', portdata.write_section(NAME, B.quest_gates.section(gates), 'quest'))


if __name__ == '__main__':
    main()
