"""stage_name_sunken_hollow.py : the board name of Sunken Hollow -> data file section TXTA (gen/*-stagename.sec,
tools/portdata.py; build.py step pack makes gen/sunken_hollow.bin, the map's own data file). Its quests run on the
alias of GU stage 13 (package.toml gu_stage), and GU's boards name a quest's stage from its stage number;
module/stage_alias.c shows this string instead for them (allocations.toml [[map]] sunken_hollow, [map.append]
stage_name = 1: no monster of the map names it yet; questMessage index = 120 + alloc.offset, after every monster's
appended stage names, module/gear.c). chT / chS: lang/zh_*.toml [text] "questMessage.<index>" (tools/portdata.py pack).

  stage_name_sunken_hollow.py          write the section
  stage_name_sunken_hollow.py show     print it only

Text = 4U's own board name, mapName[2] of core_common (eng "S. Hollow", the abbreviated form 4U shows; C), as
Stygian's Heaven's Mount (monsters/stygian_zinogre/tools/stage_name_em057_01.py).
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)                         # maps/sunken_hollow
ROOT = os.path.dirname(os.path.dirname(PKG))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import alloc, portdata                              # noqa: E402
from items4u import LANGS, msg4u, gu_text           # noqa: E402

NAME = 'sunken_hollow'
STAGE_4U = 2                                        # Sunken Hollow = 4U m02
GU_QUEST_MESSAGE = 120                              # module/build.py: GU's questMessage strings


def main():
    assert alloc.map_entry(NAME).get('append', {}).get('stage_name') == 1, 'allocations.toml [map.append] stage_name = 1'
    base = GU_QUEST_MESSAGE + alloc.offset(NAME, 'stage_name')
    sec = portdata.txta([('questMessage', base, [[gu_text(msg4u(lang)['mapName'][STAGE_4U])] for lang in LANGS])])
    if sys.argv[1:] == ['show']:
        print(sec.tag, portdata.decode(sec.tag, sec.bytes()))
        return
    print('wrote', portdata.write_section(NAME, sec, 'stagename'))


if __name__ == '__main__':
    main()
