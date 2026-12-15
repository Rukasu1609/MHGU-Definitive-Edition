"""name_em024_01.py : Rusted Kushala Daora's name -> data file section TXTA (gen/TXTA-name.sec, tools/portdata.py
name_section).

  name_em024_01.py           write the section

monsterName_<lang>.gmd entry k = registry index k, but entry 137 already starts the GMD's second list, so ported
indexes take an unused entry. None is left, so its name is appended to the GMD: entry 276 (allocations.toml
name_entry; tools/alloc.py NAME_GU_COUNT), which module/gear.c appends to the loaded GMD and the name_index hook returns
for its registry index (and for a save slot it leases, module/save.c), as Plum Daimyo Hermitaur's.
4U's monster-name table names em82 "Kushala Daora" in all five languages, as em31 (C: emName[82] == emName[31]; its
emExp[82] is 'DUMMY'), but 4U's own texts name the rusted one apart: the description of its quest m11024 ("Operation
Rust Remover") says, per language, NAMES below (C, 2026-12-10: German nominative "Rostiger Kushala Daora" there; the
same words in 4U's weapon descriptions, e.g. LswordExp[90] "A Rusted Kushala Daora blade ..."). Those are its names
here: 4U's own words, nothing invented (asserted: each is in m11024's text of its language, whitespace folded; no GU
monster has it). Chinese (chT, chS): lang/zh_TW.toml / zh_CN.toml [monsters], added by portdata.pack (4U has none).
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/rusted_kushala_daora
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import paths
sys.path.insert(0, paths.GU_PY)
from romfs import RomFS
import alloc, gmd, portdata, quest4u
from items4u import LANGS, msg4u
sys.path.insert(0, os.path.join(ROOT, 'monsters', '4u', 'desert_seltas', 'tools'))
import build_seltas_quest as DS     # noqa: E402  (its 4U quest reader)

NAME, EM4U, EM4U_PARENT = 'rusted_kushala_daora', 82, 31
QUEST_4U = 11024                    # m11024: its description names it in every language
NAMES = {'eng': 'Rusted Kushala Daora', 'fre': 'Kushala Daora de cuivre', 'ger': 'Rostiger Kushala Daora',
         'ita': 'Kushala Daora ruggine', 'spa': 'Kushala Daora oxidado'}


def main():
    entry = alloc.monster(NAME)['name_entry']
    assert entry >= alloc.NAME_GU_COUNT, entry
    rom = RomFS(paths.GU_ROMFS)
    text = quest4u.text4u(DS.quest_4u(QUEST_4U))
    names = []
    for lang in LANGS:
        s0 = gmd.gmd_strings(rom.read('/nativeNX/%s/GUI/06_msg/monsterName_%s.gmd' % (lang, lang)))
        assert len(s0) == alloc.NAME_GU_COUNT, (lang, len(s0))
        m4 = msg4u(lang)['emName']
        assert m4[EM4U] == m4[EM4U_PARENT], ('4U\'s name table names it apart now: use emName', lang, m4[EM4U])
        n = NAMES[lang]
        assert any(n in re.sub(r'\s+', ' ', s) for s in text[lang]), ('not in 4U m%05d\'s text' % QUEST_4U, lang, n)
        assert '\0' not in n and '\n' not in n and n not in s0, ('a GU monster has this name', lang, n)
        names.append(n)
    sec = portdata.name_section(NAME, entry, names, rom)
    print('wrote', portdata.write_section(NAME, sec, 'name'), '(name entry %d = %s)' % (entry, ' / '.join(names)))


if __name__ == '__main__':
    main()
