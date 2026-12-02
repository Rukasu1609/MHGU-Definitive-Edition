"""notes_em002_01.py : Azure Rathalos in the Hunter's Notes large-monster list -> data file sections NOTE + TXTA
(gen/*-notes.sec; tools/notes4u.py for the tables and the format).

  notes_em002_01.py          write the sections
  notes_em002_01.py show     print it only

Description = 4U emExp[4]. No tips page: GU Rathalos' page is GU's own text about Rathalos (Monoblos' rule).
Record as GU's Rathalos entry 82 (C: type 11 flying wyvern, capturable, size records shown), listed right after it (GU
lists every variant next to its base: Rathalos 82, Dreadking 83, Silver Rathalos 84). Threat 6 (G: one step above GU's
Rathalos 5, as Pink Rathian 5 above Rathian 4; GU's Silver Rathalos and Dreadking have 6; 4U's own value not located).
His entry 139 is past the save map: module/notes.c shows it as soon as one of his quests is cleared and writes nothing.
His quests come in the next phase (notes/quests.md): until then allocations.toml lists none and the unlock record names
quest 0 (module/notes.c takes the first of allocations.toml's quests anyway). His name entry 271 is an appended one
(tools/alloc.py NAME_GU_COUNT): the record holds it as a u32, as GU's do (notes4u.sections).
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/azure_rathalos
ROOT = os.path.dirname(os.path.dirname(MON))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import alloc, notes4u

NAME = 'azure_rathalos'
EM4U = 4                                 # 4U em number = emName / emExp index
RATHALOS = 82                            # GU's Rathalos entry (name entry 3, em 0x2)
THREAT = 6


def main():
    gu = notes4u.gu_record(RATHALOS)
    kind, large, capturable, sizes = gu[2], gu[6], gu[7], gu[8]
    quest = (alloc.monster(NAME).get('quests') or [0])[0]
    secs = notes4u.sections(NAME, kind, THREAT, RATHALOS, quest, desc=lambda t: t['emExp'][EM4U], tips=None,
                            large=large, capturable=capturable, sizes=sizes, check_after=(3, 0x2))
    notes4u.main(NAME, secs)


if __name__ == '__main__':
    main()
