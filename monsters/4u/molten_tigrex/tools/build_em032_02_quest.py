"""build_em032_02_quest.py : Molten Tigrex's 4U quests for MHGU (one caravan quest for the village, two guild quests for
the hub), appended to GU's quest list by the core (module/quest.c quest_group_append; allocations.toml quests +
quest_append). Brute Tigrex's builder (monsters/4u/brute_tigrex/tools/build_em032_01_quest.py, Azure Rathalos' rules) runs
every quest: this file gives it his IDs, quests and stage map and changes nothing of its code. C = read in code / data,
S = strong, G = guess.

  build_em032_02_quest.py [--hp-table N] [--out DIR] [--only ID]

Writes (default DIR = monsters/4u/molten_tigrex/romfs), per quest: the quest arc, loose questData / questLink and the 7
GMDs; and gen/QGAT-quest.sec (the village quest's gate).

Quests (C, every 4U quest of quest00 / 01.arc with em 80 as a boss, study-molten-tigrex.md; all three on 4U stage 7 =
Tower Summit (maps/4u/tower_summit, the Sanctuary 18 alias, allocations.toml quest_maps), one boss, area 1, spawn (-321, 0,
2204), no intruders, no small monsters, 50 minutes; caravan -> village, guild -> hub, no Arena; the event quest m60130
is left out on the user's decision (2026-12-14: no event quests, Dah'ren Mohran's were the one exception)):
  1080   m01003 caravan 10 "Terrible Tyrant": 4U rank byte +0x8a 2 = High Rank (C; the study's "G" was the caravan
         star's class, not the quest's rank); hunt him; subquest break his claws (4U 0x204 {80, part 2}, text "Break
         Molten Tigrex's claw" -> GU code 2, the claws, as Brute's m10614)
  10683  m10714 guild 7 "Busted Hell Hunters" (High); hunt him; subquest wound his head (4U part 1, text "Wound the
         Molten Tigrex's head" -> GU code 1, the head)
  11153  m11025 guild G1 "The Sky Is Falling" (4U rank 3 = G); hunt him; subquest wound his head (part 1 -> code 1)
Placement (S, Brute's rules): caravan 10 High -> village 10 High Rank (tier 3); guild 7 -> hub 7 under a 106NN ID (no
107NN free); G1 -> the hub G4 board (questData star 14) under 111NN: GU's only G Tigrex hub quests are G4 and Brute's
4U G2 sits there (C; issue #93: G1 copied 4U's star, below every GU G Tigrex quest).
Templates (GU has no village 10 / hub 7 / G1 hunt on the Sanctuary but Amatsu's: re-staged to 18, Brute's tpl_stage):
  1080   q1003 (village 10 High one-target hunt, Brute's 1077 template; fee 900, 4U 1400: the template's money)
  10683  q10705 (hub 7 one-target hunt, Brute's; fee 1300, 4U 2000: the template's money); sub money q10750 (Brute's)
  11153  q11405 (G4 one-target Tigrex hunt with intruder slots, Brute's 11152 template; fee 2300, 4U 2700: the
         template's money); the slots stay empty (4U has none) and the intruder flag off; sub money q11405's own (its
         subquest wounds the head, code 1, as his)
Boss records (Brute's rule: the role's record in a GU quest of the same star and rank, GU Tigrex's bytes 9 / 10, 4U's
  size % 100): 1080 q1003 slot 0 (37 / 66 / 19, Brute's 1077), 10683 q10705 slot 0 (43 / 64 / 57, Brute's 10680),
  11153 q11405 slot 0 (GU's G4 Tigrex hunt, 84 / 97 / 87: Brute's 11152). 4U's rows (+0x414):
  m01003 34 / 60 / 108, m10714 70 / 98 / 59, m11025 65 / 109 / 87 stay unused (GU's balance, Brute's rule).
Supply box (2026-12-14, user rule "supply box as in 4U"): every quest, village and hub, takes its 4U quest's box
  through Brute's builder (quest4u.box_4u: start box, deliveries by 4U's trigger records); m01003's 4U box has no Map
  at all and stays so (no Map added; its Torch has no GU item, left out). Before: village 4U's with one Map, hub GU
  boxes q10764 / q11125 (the latter with a waived map check).
Gate: village quests: their GU monsters met once (tools/quest_gates.py); 1080 has no other monster, so no gate (the
  rule gives none). Hub quests none.
Gekkou: 4U and GU start a monster in anger state 2 (the 'Gekkou' material animation of his glow layer, GU look bits
  8 / 16 / 128 / 256 / 512 / 1024 of e23764) only through spawn flag bit 16 (4U 0x92479c, GU 0xcc53c: the same code,
  C); which quest field sets that flag is not traced, and none of his three quests is known to set it (OPEN, S).
setEmMain: b_m18em032_VV with VV = 50 + 5 k + slot (Brute's names use 10..49; asserted against every other quest).
"""
import argparse, os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/molten_tigrex
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import paths                        # noqa: E402
sys.path.insert(0, paths.GU_PY)
sys.path.insert(0, os.path.join(ROOT, 'monsters', '4u', 'brute_tigrex', 'tools'))
import alloc, portdata, quest4u, tour4u   # noqa: E402
import build_em032_01_quest as B    # noqa: E402  Brute Tigrex's builder (its code; its globals set below)
sys.path.insert(0, HERE)
import items_em032_02               # noqa: E402
from items4u import text_4u         # noqa: E402
from romfs import RomFS             # noqa: E402

NAME = 'molten_tigrex'
# the entry without the 4U quest batch's quests (shared/4u/quests: this package's step batch builds them)
ALLOC = alloc.own(alloc.monster(NAME))
EM_4U = 80
QUESTS = [
    dict(k=0, num=1003, tpl=1003, tpl_stage=12, star=10, tier=3, roles=[(1003, 0, 0x3f)],
         sub=('break', EM_4U, 2, 2), fee_tpl=True, gate=True),
    dict(k=1, num=10714, tpl=10705, tpl_stage=12, star=7, tier=3, roles=[(10705, 0, 0x3f)],
         sub=('break', EM_4U, 1, 1), sub_money=10750, fee_tpl=True, gate=False),
    dict(k=2, num=11025, tpl=11405, tpl_stage=13, star=14, tier=5, roles=[(11405, 0, 0x20)],
         sub=('break', EM_4U, 1, 1), fee_tpl=True, gate=False),
]


def setup():
    """Brute's builder on his entry: its module globals (read by its build()) set to Molten Tigrex's"""
    B.NAME, B.ALLOC, B.MON = NAME, ALLOC, MON
    B.EM_ID, B.BOSS_ID = ALLOC['em_id'], ALLOC['standin_id']
    B.ALT_ID, B.ALT_QUESTS = None, ()              # no quest of his has a real Tigrex
    B.EM_4U = EM_4U
    B.STAGE_GU = {7: 18}                           # Tower Summit -> the Sanctuary (its alias, quest_maps)
    B.ICON = alloc.board_byte(ALLOC['ui_icon'])
    B.GUEST, B.GUEST_ITEMS = {}, ()
    B.SET_BASE = 50
    B.QUESTS = QUESTS
    B._SETS.clear()
    # supply box (docstring): Brute's builder takes the 4U box for every quest (quest4u.box_4u); DS.map_only_start
    # keeps it unchanged, so m01003's box stays without a Map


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
    mats = items_em032_02.materials(R)
    names4 = text_4u('eng')[0]
    ours = {k: ALLOC['items'][0] + i for i, k in enumerate(items_em032_02.ITEMS_4U)}
    ours.update(items_em032_02.OTHER_4U_GU)

    def gu_item(k):
        if k in ours: return ours[k]
        if names4[k] in by_name: return by_name[names4[k]]
        print('reward: 4U %d %s has no GU item (left out)' % (k, names4[k]))
        return None
    assert mats.gu_item(items_em032_02.ITEMS_4U[0]) == ALLOC['items'][0]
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
