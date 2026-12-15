"""name_em019_01.py : Plum Daimyo Hermitaur's name -> data file section TXTA (gen/TXTA-name.sec, tools/portdata.py
name_section).

  name_em019_01.py           write the section

monsterName_<lang>.gmd entry k = registry index k, but entry 137 already starts the GMD's second list, so ported
indexes take an unused entry. None is left, so its name is appended to the GMD: entry 275 (allocations.toml
name_entry; tools/alloc.py NAME_GU_COUNT), which module/gear.c appends to the loaded GMD and the name_index hook returns
for its registry index (and for a save slot it leases, module/save.c), as Ash Kecha Wacha's. Names = 4U emName[108]
per language as 4U shows them (C: 4U shortens it in every language, 'Plum D.Hermitaur', 'Pfl. D.Hermitaur', 'Hermitaur
D prune', 'D.Hermitaur viola', 'D. Hermitaur morado'; kept, as 4U's own name). Chinese (chT, chS): lang/zh_TW.toml /
zh_CN.toml [monsters], added by portdata.pack (4U has none).
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/plum_daimyo_hermitaur
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import paths
sys.path.insert(0, paths.GU_PY)
from romfs import RomFS
import alloc, gmd, portdata
from items4u import LANGS, msg4u

NAME, EM4U = 'plum_daimyo_hermitaur', 108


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
