"""notes_em003_01.py : Red Khezu in the Hunter's Notes large-monster list -> data file sections NOTE + TXTA
(gen/*-notes.sec; tools/notes4u.py for the tables and the format).

  notes_em003_01.py          write the sections
  notes_em003_01.py show     print it only

Description = 4U emExp[37]. No tips page: GU Khezu's page is GU's own text about Khezu (Monoblos' rule).
Record as GU's Khezu entry 85 (C: type 11 flying wyvern, capturable, size records shown), listed right after it (GU lists
every variant next to its base). Threat 5 (G: one step above GU's Khezu 4, as Black Diablos 6 is one above GU's Diablos
5; 4U's own value not located). His entry 136 is past the save map: module/notes.c shows it as soon as his quest is
cleared and writes nothing; the quest here (quests[0]) is only what the unlock table names. His name entry 268 is an
appended one (tools/alloc.py NAME_GU_COUNT): the record holds it as a u32, as GU's do (notes4u.sections).
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/red_khezu
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import alloc, notes4u

NAME = 'red_khezu'
EM4U = 37                                # 4U em number = emName / emExp index
KHEZU = 85                               # GU's Khezu entry (name entry 6, em 0x3)
THREAT = 5


def main():
    gu = notes4u.gu_record(KHEZU)
    kind, large, capturable, sizes = gu[2], gu[6], gu[7], gu[8]
    secs = notes4u.sections(NAME, kind, THREAT, KHEZU, alloc.monster(NAME)['quests'][0],
                            desc=lambda t: t['emExp'][EM4U], tips=None, large=large, capturable=capturable,
                            sizes=sizes, check_after=(6, 0x3))
    notes4u.main(NAME, secs)


if __name__ == '__main__':
    main()
