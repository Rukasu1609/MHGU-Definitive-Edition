"""name_em008_01.py : Blue Yian Kut-Ku's name -> data file section NAME (gen/NAME-ui.sec, tools/portdata.py).

  name_em008_01.py           write the section

monsterName_<lang>.gmd entry k = registry index k, but entry 137 already starts the GMD's second list, so ported
indexes take an unused entry. Every 'dummyN' entry is taken (Black Diablos has the last one, 222), so his is 249
(allocations.toml name_entry), empty in every language: the second list's twin of the nameless registry 133
(tools/alloc.py NAME_EMPTY), which module/items.c renames in the loaded GMD (its empty-entry test) and the name_index
hook returns for index 152 (and for a save slot it leases, module/save.c). Names = 4U emName[8] per language.
Chinese (chT, chS): lang/zh_TW.toml / zh_CN.toml [monsters], added by portdata.pack (4U has none).
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/blue_yian_kut_ku
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import paths
sys.path.insert(0, paths.GU_PY)
from romfs import RomFS
import alloc, gmd, portdata
from items4u import LANGS, msg4u

NAME, EM4U = 'blue_yian_kut_ku', 8


def main():
    entry = alloc.monster(NAME)['name_entry']
    assert entry in alloc.NAME_EMPTY, entry
    rom = RomFS(paths.GU_ROMFS)
    names = []
    for lang in LANGS:
        s0 = gmd.gmd_strings(rom.read('/nativeNX/%s/GUI/06_msg/monsterName_%s.gmd' % (lang, lang)))
        assert s0[entry] == '', (lang, s0[entry])
        n = msg4u(lang)['emName'][EM4U]
        assert n and '\0' not in n and '\n' not in n, (lang, n)
        assert n not in s0, ('a GU monster has this name: label it (4U)', lang, n)
        names.append(n)
    sec = portdata.name_section(NAME, entry, names, rom)
    print('wrote', portdata.write_section(NAME, sec, 'ui'), '(name entry %d = %s)' % (entry, ' / '.join(names)))


if __name__ == '__main__':
    main()
