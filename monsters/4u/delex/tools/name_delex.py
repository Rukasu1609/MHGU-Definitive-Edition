"""name_delex.py : Delex's name -> data file section TXTA (gen/TXTA-name.sec, tools/portdata.py name_section).

  name_delex.py           write the section

monsterName_<lang>.gmd: no unused entry is left, so its name is appended: entry 278 (allocations.toml name_entry;
tools/alloc.py NAME_GU_COUNT), which module/gear.c appends to the loaded GMD and the name_index hook returns for its
registry index (and for a save slot it leases, module/save.c), as Dah'ren Mohran's (name_em092.py).
Names: 4U's monster-name table emName[62], per language (C). No GU monster has it (asserted). Chinese (chT, chS):
lang/zh_TW.toml / zh_CN.toml [monsters], added by portdata.pack (4U has none; a placeholder until the user decides).
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/delex
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import paths
sys.path.insert(0, paths.GU_PY)
from romfs import RomFS
import alloc, gmd, portdata
from items4u import LANGS, msg4u

NAME, EM4U = 'delex', 62


def main():
    entry = alloc.monster(NAME)['name_entry']
    assert entry >= alloc.NAME_GU_COUNT, entry
    rom = RomFS(paths.GU_ROMFS)
    names = []
    for lang in LANGS:
        s0 = gmd.gmd_strings(rom.read('/nativeNX/%s/GUI/06_msg/monsterName_%s.gmd' % (lang, lang)))
        assert len(s0) == alloc.NAME_GU_COUNT, (lang, len(s0))
        n = msg4u(lang)['emName'][EM4U]
        assert n and '\0' not in n and '\n' not in n and n not in s0, ('a GU monster has this name', lang, n)
        names.append(n)
    sec = portdata.name_section(NAME, entry, names, rom)
    print('wrote', portdata.write_section(NAME, sec, 'name'), '(name entry %d = %s)' % (entry, ' / '.join(names)))


if __name__ == '__main__':
    main()
