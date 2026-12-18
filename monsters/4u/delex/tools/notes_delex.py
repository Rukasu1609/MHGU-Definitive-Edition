"""notes_delex.py : Delex in the Hunter's Notes Monster List -> data file sections NOTE + TXTA
(gen/*-notes.sec; tools/notes4u.py for the tables and the format).

  notes_delex.py          write the sections
  notes_delex.py show     print it only

GU lists its small monsters in the same 123-entry list as the large ones, inside their type's group, before the large
ones (C: record +12 = 2, no capture, no size records, no tips page for every small entry). Record as GU Cephalos'
(found by em 0x100c: GU's small Piscine Wyvern, type 2, threat; G: 4U's own threat value not located), listed right
after it. Description: 4U emExp[62] (C). No tips page (GU's small monsters have none, C).
Unlock: GU opens a small monster's entry by story progress (flag or quest, 0x162d1f8, C); a small port has no quests
of its own, so Delex opens with Dah'ren Mohran's entry, whose quests all spawn it (module/notes.c NOTES_WITH_ENTRY).
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/delex
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import alloc, notes4u

NAME = 'delex'
EM4U = 62                               # 4U em number = emName / emExp index
GU_EM = 0x100c                          # GU Cephalos
SMALL = 2                               # list record +12: 2 small / 3 large


def main():
    hit = [k for k in range(notes4u.N) if notes4u.gu_record(k)[1] == GU_EM]
    assert len(hit) == 1, hit
    k = hit[0]
    gu = notes4u.gu_record(k)
    kind, threat = gu[2], gu[3]
    assert gu[5:9] == (0xFFFF, SMALL, 0, 0), gu      # no tips page, small, no capture, no size records
    with_entry = alloc.monster('dahren_mohran')['notes_entry']
    assert with_entry >= notes4u.N, with_entry

    def desc(t):
        assert t['emExp'][EM4U] not in ('DUMMY', ''), '4U has no description of em62'
        return t['emExp'][EM4U]
    print('GU Cephalos: entry %d, threat %d; opens with entry %d' % (k, threat, with_entry))
    secs = notes4u.sections(NAME, kind, threat, k, with_entry, desc=desc, tips=None, large=SMALL,
                            check_after=gu[:2], unlock=notes4u.UNLOCK_WITH_ENTRY)
    notes4u.main(NAME, secs)


if __name__ == '__main__':
    main()
