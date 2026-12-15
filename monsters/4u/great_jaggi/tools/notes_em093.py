"""notes_em093.py : Great Jaggi in the Hunter's Notes large-monster list -> data file sections NOTE + TXTA
(gen/*-notes.sec; tools/notes4u.py for the tables and the format).

  notes_em093.py          write the sections
  notes_em093.py show     print it only

Description: his own 4U text, emExp[15] (C). No tips page (as Dah'ren Mohran's / Molten Tigrex's: no 4U tips text
ported). Record as GU Great Maccao's entry (found by em 0x55: type, threat, capturable, size records; G: 4U's own
threat value not located; Great Maccao is GU's leader raptor of the same skeleton), listed right after it. Size: 4U
table 0xf32008 row 15 = 934.4 / 0.9 / 1.15 / 1.23 (C, package.toml [size]). Entry 150 is past the save map:
module/notes.c shows it as soon as his first quest is cleared.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/great_jaggi
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import alloc, notes4u

NAME = 'great_jaggi'
EM4U = 15                               # 4U em number = emName / emExp index
GU_EM = 0x55                            # GU Great Maccao


def maccao_entry():
    hit = [k for k in range(notes4u.N) if notes4u.gu_record(k)[1] == GU_EM]
    assert len(hit) == 1, hit
    return hit[0]


def main():
    k = maccao_entry()
    gu = notes4u.gu_record(k)
    kind, threat, large, capturable, sizes = gu[2], gu[3], gu[6], gu[7], gu[8]

    def desc(t):
        assert t['emExp'][EM4U] not in ('DUMMY', ''), '4U has no description of em15'
        return t['emExp'][EM4U]
    print('GU Great Maccao: entry %d, threat %d' % (k, threat))
    secs = notes4u.sections(NAME, kind, threat, k, alloc.monster(NAME)['quests'][0], desc=desc, tips=None,
                            large=large, capturable=capturable, sizes=sizes, check_after=gu[:2])
    notes4u.main(NAME, secs)


if __name__ == '__main__':
    main()
