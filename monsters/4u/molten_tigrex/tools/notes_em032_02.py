"""notes_em032_02.py : Molten Tigrex in the Hunter's Notes large-monster list -> data file sections NOTE + TXTA
(gen/*-notes.sec; tools/notes4u.py for the tables and the format).

  notes_em032_02.py          write the sections
  notes_em032_02.py show     print it only

Description: its own 4U text, emExp[80] (C: asserted to differ from Tigrex's emExp[11]). No tips page: GU Tigrex's
page is GU's own text about the normal one (Monoblos' rule). Record as GU's Tigrex entry (found by name entry 27 / em
0x20: type, threat, capturable, size records), listed right after it (GU lists every variant next to its base).
Threat: GU Tigrex's + 1 (G: the repo's rule for a subspecies, capped at GU's highest 8; 4U's own value not located).
Size: 4U gives him a fixed size (table 0xf32008 + 16 x 80 = 2313.9, -1, -1, -1, C) and his quests spawn him at 100 %
(C): package.toml [size] carries the -1 crowns, which module/main.c size_set turns into thresholds out of reach (no
crown, as 4U). Its entry 149 is past the save map: module/notes.c shows it as soon as its first quest is cleared and
writes nothing. Its name entry is an appended one (tools/alloc.py NAME_GU_COUNT): the record holds it as a u32.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/molten_tigrex
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import alloc, notes4u

NAME = 'molten_tigrex'
EM4U, EM4U_PARENT = 80, 11              # 4U em numbers = emName / emExp index
GU_PARENT = (27, 0x20)                  # GU Tigrex: name entry, em


def tigrex_entry():
    hit = [k for k in range(notes4u.N) if notes4u.gu_record(k)[:2] == GU_PARENT]
    assert len(hit) == 1, hit
    return hit[0]


def main():
    tigrex = tigrex_entry()
    gu = notes4u.gu_record(tigrex)
    kind, large, capturable, sizes = gu[2], gu[6], gu[7], gu[8]
    threat = min(gu[3] + 1, 8)          # gu[3] = GU's threat

    def desc(t):
        assert t['emExp'][EM4U] not in ('DUMMY', t['emExp'][EM4U_PARENT]), '4U has no own description of em80'
        return t['emExp'][EM4U]
    print('GU Tigrex: entry %d, threat %d -> %d' % (tigrex, gu[3], threat))
    secs = notes4u.sections(NAME, kind, threat, tigrex, alloc.monster(NAME)['quests'][0], desc=desc, tips=None,
                            large=large, capturable=capturable, sizes=sizes, check_after=GU_PARENT)
    notes4u.main(NAME, secs)


if __name__ == '__main__':
    main()
