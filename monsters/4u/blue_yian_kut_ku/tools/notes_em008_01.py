"""notes_em008_01.py : Blue Yian Kut-Ku in the Hunter's Notes large-monster list -> data file sections NOTE + TXTA
(gen/*-notes.sec; tools/notes4u.py for the tables and the format).

  notes_em008_01.py          write the sections
  notes_em008_01.py show     print it only

Description = 4U emExp[8]. No tips page: GU Yian Kut-Ku's page is GU's own text about Yian Kut-Ku (Monoblos' rule).
Record as GU's Yian Kut-Ku entry 35 (C: type 4 bird wyvern, capturable, size records shown), listed right after it (GU
lists every variant next to its base). Threat 4 (G: one step above GU's Yian Kut-Ku 3, as Black Diablos 6 is one above
GU's Diablos 5; 4U's own value not located). His entry 135 is past the save map: module/notes.c shows it as soon as his
quest is cleared and writes nothing; the quest here (quests[0]) is only what the unlock table names.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/blue_yian_kut_ku
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import alloc, notes4u

NAME = 'blue_yian_kut_ku'
EM4U = 8                                 # 4U em number = emName / emExp index
KUTKU = 35                               # GU's Yian Kut-Ku entry (name entry 7, em 0x8)
THREAT = 4


def main():
    gu = notes4u.gu_record(KUTKU)
    kind, large, capturable, sizes = gu[2], gu[6], gu[7], gu[8]
    secs = notes4u.sections(NAME, kind, THREAT, KUTKU, alloc.monster(NAME)['quests'][0],
                            desc=lambda t: t['emExp'][EM4U], tips=None, large=large, capturable=capturable,
                            sizes=sizes, check_after=(7, 0x8))
    notes4u.main(NAME, secs)


if __name__ == '__main__':
    main()
