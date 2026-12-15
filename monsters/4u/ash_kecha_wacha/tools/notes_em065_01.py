"""notes_em065_01.py : Ash Kecha Wacha in the Hunter's Notes large-monster list -> data file sections NOTE + TXTA
(gen/*-notes.sec; tools/notes4u.py for the tables and the format).

  notes_em065_01.py          write the sections
  notes_em065_01.py show     print it only

Description = 4U emExp[90]. No tips page: GU Kecha Wacha's page is GU's own text about the normal one (Monoblos' rule).
Record as GU's Kecha Wacha entry 42 (C: name entry 53, em 0x41, type 3 fanged beast, threat 3, capturable, size
records shown), listed right after it (GU lists every variant next to its base). Threat 4 (G: one step above GU's Kecha
Wacha 3, Purple Gypceros' / Emerald Congalala's rule; 4U's own value not located). Its entry 142 (PROVISIONAL, final
144) is past the save map: module/notes.c shows it as soon as one of its quests is cleared and writes nothing; the quest
here (quests[0]) is only what the unlock table names. Its name entry is an appended one (tools/alloc.py
NAME_GU_COUNT): the record holds it as a u32, as GU's do.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/ash_kecha_wacha
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import alloc, notes4u

NAME = 'ash_kecha_wacha'
EM4U = 90                                # 4U em number = emName / emExp index
KECHA = 42                               # GU's Kecha Wacha entry (name entry 53, em 0x41)
THREAT = 4


def main():
    gu = notes4u.gu_record(KECHA)
    kind, large, capturable, sizes = gu[2], gu[6], gu[7], gu[8]
    secs = notes4u.sections(NAME, kind, THREAT, KECHA, alloc.monster(NAME)['quests'][0],
                            desc=lambda t: t['emExp'][EM4U], tips=None, large=large, capturable=capturable,
                            sizes=sizes, check_after=(53, 0x41))
    notes4u.main(NAME, secs)


if __name__ == '__main__':
    main()
