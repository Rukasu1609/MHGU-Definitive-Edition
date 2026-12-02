"""notes_em001_01.py : Pink Rathian in the Hunter's Notes large-monster list -> data file sections NOTE + TXTA
(gen/*-notes.sec; tools/notes4u.py for the tables and the format).

  notes_em001_01.py          write the sections
  notes_em001_01.py show     print it only

Description = 4U emExp[3]. No tips page: GU Rathian's page is GU's own text about Rathian (Monoblos' rule).
Record as GU's Rathian entry 79 (C: type 11 flying wyvern, capturable, size records shown), listed right after it (GU
lists every variant next to its base: Rathian 79, Dreadqueen 80, Gold Rathian 81). Threat 5 (G: one step above GU's
Rathian 4, as Red Khezu 5 above Khezu 4; GU's Gold Rathian has 6; 4U's own value not located). Her entry 138 is past the
save map: module/notes.c shows it as soon as one of her quests is cleared and writes nothing. Her quests come in the
next phase (notes/quests.md): until then allocations.toml lists none and the unlock record names quest 0 (module/
notes.c takes the first of allocations.toml's quests anyway). Her name entry 270 is an appended one (tools/alloc.py
NAME_GU_COUNT): the record holds it as a u32, as GU's do (notes4u.sections).
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/pink_rathian
ROOT = os.path.dirname(os.path.dirname(MON))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import alloc, notes4u

NAME = 'pink_rathian'
EM4U = 3                                 # 4U em number = emName / emExp index
RATHIAN = 79                             # GU's Rathian entry (name entry 0, em 0x1)
THREAT = 5


def main():
    gu = notes4u.gu_record(RATHIAN)
    kind, large, capturable, sizes = gu[2], gu[6], gu[7], gu[8]
    quest = (alloc.monster(NAME).get('quests') or [0])[0]
    secs = notes4u.sections(NAME, kind, THREAT, RATHIAN, quest, desc=lambda t: t['emExp'][EM4U], tips=None, large=large,
                            capturable=capturable, sizes=sizes, check_after=(0, 0x1))
    notes4u.main(NAME, secs)


if __name__ == '__main__':
    main()
