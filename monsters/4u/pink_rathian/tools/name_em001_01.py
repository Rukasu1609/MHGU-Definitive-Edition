"""name_em001_01.py : Pink Rathian's name -> data file section TXTA (gen/TXTA-name.sec, tools/portdata.py name_section).

  name_em001_01.py           write the section

monsterName_<lang>.gmd entry k = registry index k, but entry 137 already starts the GMD's second list, so ported
indexes take an unused entry. None is left (Black Diablos took the last dummy, 222; Blue Yian Kut-Ku the empty 249; the
first list's 'dummy5' 109 that issue #40 named is the save slot of the Dalamadur tails, refused in PR #17), so hers is
appended to the GMD: entry 270 = GU's count + Red Khezu's 268 and Purple Gypceros' 269 (allocations.toml name_entry,
tools/alloc.py NAME_GU_COUNT), which module/gear.c appends to the loaded GMD (gmd_append: only while it holds 270
strings) and the name_index hook returns for index 163 (and for a save slot it leases, module/save.c); module/build.py
turns the Notes detail page's three byte reads of the entry into word reads. Names = 4U emName[3] per language. Chinese
(chT, chS): lang/zh_TW.toml / zh_CN.toml [monsters], added by portdata.pack (4U has none).
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/pink_rathian
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import paths
sys.path.insert(0, paths.GU_PY)
from romfs import RomFS
import alloc, gmd, portdata
from items4u import LANGS, msg4u

NAME, EM4U = 'pink_rathian', 3


def main():
    entry = alloc.monster(NAME)['name_entry']
    assert entry >= alloc.NAME_GU_COUNT, entry
    rom = RomFS(paths.GU_ROMFS)
    names = []
    for lang in LANGS:
        s0 = gmd.gmd_strings(rom.read('/nativeNX/%s/GUI/06_msg/monsterName_%s.gmd' % (lang, lang)))
        assert len(s0) == alloc.NAME_GU_COUNT, (lang, len(s0))
        n = msg4u(lang)['emName'][EM4U]
        assert n and '\0' not in n and '\n' not in n, (lang, n)
        assert n not in s0, ('a GU monster has this name: label it (4U)', lang, n)
        names.append(n)
    sec = portdata.name_section(NAME, entry, names, rom)
    print('wrote', portdata.write_section(NAME, sec, 'name'), '(name entry %d = %s)' % (entry, ' / '.join(names)))


if __name__ == '__main__':
    main()
