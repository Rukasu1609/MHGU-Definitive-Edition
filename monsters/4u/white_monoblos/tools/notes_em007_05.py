"""notes_em007_05.py : White Monoblos in the Hunter's Notes large-monster list -> data file sections NOTE + TXTA
(gen/*-notes.sec; tools/notes4u.py for the tables and the format).

  notes_em007_05.py          write the sections
  notes_em007_05.py show     print it only

Description = 4U emExp[102] (C: his own text, not Monoblos'). No tips page: as Monoblos (4U's HunterNote has no string
naming him, S). Record as GU's Diablos entry 112 (type 11, capturable, size records shown), listed after it (GU lists
every variant next to its base), as Monoblos' notes_em007_01.py. Threat 6 = Black Diablos' (G: a subspecies one step
above Monoblos' 5; 4U's own value not located). His entry 147 is past the save map: module/notes.c shows it as soon as
his quest 1076 is cleared and writes nothing.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/white_monoblos
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import alloc, notes4u

NAME = 'white_monoblos'
EM4U, EM4U_PARENT = 102, 101             # 4U em numbers = emName / emExp index
DIABLOS = 112                            # GU's Diablos entry (name entry 114, em 0x7)
THREAT = 6


def main():
    gu = notes4u.gu_record(DIABLOS)
    kind, large, capturable, sizes = gu[2], gu[6], gu[7], gu[8]

    def desc(t):
        assert t['emExp'][EM4U] not in ('DUMMY', t['emExp'][EM4U_PARENT]), '4U has no own description of em102'
        return t['emExp'][EM4U]
    secs = notes4u.sections(NAME, kind, THREAT, DIABLOS, alloc.monster(NAME)['quests'][0], desc=desc, tips=None,
                            large=large, capturable=capturable, sizes=sizes, check_after=(114, 0x7))
    notes4u.main(NAME, secs)


if __name__ == '__main__':
    main()
