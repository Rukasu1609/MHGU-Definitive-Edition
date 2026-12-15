"""notes_em024_01.py : Rusted Kushala Daora in the Hunter's Notes large-monster list -> data file sections NOTE + TXTA
(gen/*-notes.sec; tools/notes4u.py for the tables and the format).

  notes_em024_01.py          write the sections
  notes_em024_01.py show     print it only

Description: 4U has none of its own (C: emExp[82] is 'DUMMY' in all five languages; 4U's Hunter's Notes never list
em82 apart from Kushala Daora, whose name it shares), so it takes 4U emExp[31], 4U Kushala Daora's description (G: the
text 4U gives the species; a choice to review, notes/plan.md Open). No tips page: GU Kushala Daora's page is GU's own
text about the normal one (Monoblos' rule). Record as GU's Kushala Daora entry 97 (C: name entry 23, em 0x18, type 13 Elder Dragon, threat 7, not capturable,
size records shown), listed right after it (GU lists every variant next to its base). Threat 8 (G: one step above GU's
Kushala Daora 7, Purple Gypceros' / Emerald Congalala's / Plum Daimyo Hermitaur's rule; 8 = GU's highest, its final
elders'; 4U's own value not located). Its entry 144 is past the save map: module/notes.c shows it as soon as one of its
quests is cleared and writes nothing; the quest here (quests[0]) is only what the unlock table names. Its name entry is
an appended one (tools/alloc.py NAME_GU_COUNT): the record holds it as a u32, as GU's do.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/rusted_kushala_daora
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import alloc, notes4u

NAME = 'rusted_kushala_daora'
EM4U, EM4U_PARENT = 82, 31              # 4U em numbers = emName / emExp index
KUSHALA = 97                             # GU's Kushala Daora entry (name entry 23, em 0x18)
THREAT = 8


def main():
    gu = notes4u.gu_record(KUSHALA)
    kind, large, capturable, sizes = gu[2], gu[6], gu[7], gu[8]
    assert gu[3] == THREAT - 1, ('GU Kushala Daora\'s threat changed', gu[3])

    def desc(t):
        assert t['emExp'][EM4U] == 'DUMMY', '4U has its own description now: take emExp[%d]' % EM4U
        return t['emExp'][EM4U_PARENT]
    secs = notes4u.sections(NAME, kind, THREAT, KUSHALA, alloc.monster(NAME)['quests'][0], desc=desc, tips=None, large=large, capturable=capturable,
                            sizes=sizes, check_after=(23, 0x18))
    notes4u.main(NAME, secs)


if __name__ == '__main__':
    main()
