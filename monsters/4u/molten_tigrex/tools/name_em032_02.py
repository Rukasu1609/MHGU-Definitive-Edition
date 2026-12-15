"""name_em032_02.py : Molten Tigrex's name -> data file section TXTA (gen/TXTA-name.sec, tools/portdata.py name_section).

  name_em032_02.py           write the section

monsterName_<lang>.gmd entry k = registry index k, but entry 137 already starts the GMD's second list, so ported
indexes take an appended entry: 282 (allocations.toml name_entry; tools/alloc.py NAME_GU_COUNT), which module/gear.c
appends to the loaded GMD and the name_index hook returns for its registry index (and for a save slot it leases), as
Brute Tigrex's. 4U's monster-name table names em80 apart from Tigrex (em11) in all five languages (C: emName[80] !=
emName[11], asserted): those are its names (asserted: no GU monster has it). Chinese (chT, chS): lang/zh_TW.toml /
zh_CN.toml [monsters], added by portdata.pack (4U has none).
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/molten_tigrex
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import paths
sys.path.insert(0, paths.GU_PY)
from romfs import RomFS
import alloc, gmd, portdata
from items4u import LANGS, msg4u

NAME, EM4U, EM4U_PARENT = 'molten_tigrex', 80, 11


def main():
    entry = alloc.monster(NAME)['name_entry']
    assert entry >= alloc.NAME_GU_COUNT, entry
    rom = RomFS(paths.GU_ROMFS)
    names = []
    for lang in LANGS:
        s0 = gmd.gmd_strings(rom.read('/nativeNX/%s/GUI/06_msg/monsterName_%s.gmd' % (lang, lang)))
        assert len(s0) == alloc.NAME_GU_COUNT, (lang, len(s0))
        m4 = msg4u(lang)['emName']
        n = m4[EM4U]
        assert n != m4[EM4U_PARENT], ('4U names em80 as Tigrex', lang)
        assert n and '\0' not in n and '\n' not in n and n not in s0, ('a GU monster has this name', lang, n)
        names.append(n)
    sec = portdata.name_section(NAME, entry, names, rom)
    print('wrote', portdata.write_section(NAME, sec, 'name'), '(name entry %d = %s)' % (entry, ' / '.join(names)))


if __name__ == '__main__':
    main()
