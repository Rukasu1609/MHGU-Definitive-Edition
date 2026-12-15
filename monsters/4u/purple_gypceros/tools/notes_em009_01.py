"""notes_em009_01.py : Purple Gypceros in the Hunter's Notes large-monster list -> data file sections NOTE + TXTA
(gen/*-notes.sec; tools/notes4u.py for the tables and the format).

  notes_em009_01.py          write the sections
  notes_em009_01.py show     print it only

Description = 4U emExp[10]. No tips page: GU Gypceros' page is GU's own text about Gypceros (Monoblos' rule).
Record as GU's Gypceros entry 36 (C: type 4 bird wyvern, capturable, size records shown), listed right after it (GU
lists every variant next to its base). Threat 4 (G: one step above GU's Gypceros 3, as Black Diablos 6 is one above
GU's Diablos 5; 4U's own value not located). His entry 137 is past the save map: module/notes.c shows it as soon as his
quest is cleared and writes nothing; the quest here (quests[0]) is only what the unlock table names. His name entry 269
is an appended one (tools/alloc.py NAME_GU_COUNT): the record holds it as a u32, as GU's do (notes4u.sections).
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/purple_gypceros
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import alloc, notes4u

NAME = 'purple_gypceros'
EM4U = 10                                # 4U em number = emName / emExp index
GYPCEROS = 36                            # GU's Gypceros entry (name entry 8, em 0x9)
THREAT = 4


def main():
    gu = notes4u.gu_record(GYPCEROS)
    kind, large, capturable, sizes = gu[2], gu[6], gu[7], gu[8]
    secs = notes4u.sections(NAME, kind, THREAT, GYPCEROS, alloc.monster(NAME)['quests'][0],
                            desc=lambda t: t['emExp'][EM4U], tips=None, large=large, capturable=capturable,
                            sizes=sizes, check_after=(8, 0x9))
    notes4u.main(NAME, secs)


if __name__ == '__main__':
    main()
