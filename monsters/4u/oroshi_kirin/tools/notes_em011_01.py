"""notes_em011_01.py : Oroshi Kirin in the Hunter's Notes large-monster list -> data file sections NOTE + TXTA
(gen/*-notes.sec; tools/notes4u.py for the tables and the format).

  notes_em011_01.py          write the sections
  notes_em011_01.py show     print it only

Description: its own 4U text, emExp[35] (C: it differs from Kirin's emExp[34]). No tips page: GU Kirin's page is GU's
own text about the normal one (Monoblos' rule). Record as GU's Kirin entry (found by name entry 10 / em 0x0b: type,
threat, capturable, size records), listed right after it (GU lists every variant next to its base). Threat: GU Kirin's
+ 1 (G: Purple Gypceros' / Emerald Congalala's / Rusted Kushala Daora's rule, capped at GU's highest 8; 4U's own value
not located). Its entry 146 is past the save map: module/notes.c shows it as soon as its quest is cleared and writes
nothing. Its name entry is an appended one (tools/alloc.py NAME_GU_COUNT): the record holds it as a u32, as GU's do.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/oroshi_kirin
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import alloc, notes4u

NAME = 'oroshi_kirin'
EM4U, EM4U_PARENT = 35, 34              # 4U em numbers = emName / emExp index


def kirin_entry():
    hit = [k for k in range(notes4u.N) if notes4u.gu_record(k)[:2] == (10, 0x0b)]
    assert len(hit) == 1, hit
    return hit[0]


def main():
    kirin = kirin_entry()
    gu = notes4u.gu_record(kirin)
    kind, large, capturable, sizes = gu[2], gu[6], gu[7], gu[8]
    threat = min(gu[3] + 1, 8)          # gu[3] = GU's threat (Rusted's: GU Kushala Daora 7)

    def desc(t):
        assert t['emExp'][EM4U] not in ('DUMMY', t['emExp'][EM4U_PARENT]), '4U has no own description of em35'
        return t['emExp'][EM4U]
    print('GU Kirin: entry %d, threat %d -> %d' % (kirin, gu[3], threat))
    secs = notes4u.sections(NAME, kind, threat, kirin, alloc.monster(NAME)['quests'][0], desc=desc, tips=None,
                            large=large, capturable=capturable, sizes=sizes, check_after=(10, 0x0b))
    notes4u.main(NAME, secs)


if __name__ == '__main__':
    main()
