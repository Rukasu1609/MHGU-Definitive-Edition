"""stage_name_map.py : a map's board name -> data file section TXTA (gen/*-stagename.sec, tools/portdata.py; the map's
build.py step pack makes gen/<map>.bin, the map's own data file). Its quests run on the alias of a GU stage
(package.toml gu_stage), and GU's boards name a quest's stage from its stage number; module/stage_alias.c shows this
string instead for them (allocations.toml [[map]] <map>, [map.append] stage_name = 1: no monster of the map names it;
questMessage index = 120 + alloc.offset, after every monster's appended stage names, module/gear.c). chT / chS:
lang/zh_*.toml [text] "questMessage.<index>" (tools/portdata.py pack).

  stage_name_map.py MAP          write the section (MAP = sunken_hollow, battlequarters)
  stage_name_map.py MAP show     print it only

Text = 4U's own board name, mapName[package.toml stage_4u] of core_common (eng "S. Hollow", "Battlequarters": the form
4U shows; C), as Stygian's Heaven's Mount (monsters/4u/stygian_zinogre/tools/stage_name_em057_01.py).
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import alloc, paths, portdata                       # noqa: E402
from items4u import LANGS, msg4u, gu_text           # noqa: E402

GU_QUEST_MESSAGE = 120                              # module/build.py: GU's questMessage strings


def main():
    name = sys.argv[1]
    stage_4u = paths.package_toml(name)['stage_4u']
    assert alloc.map_entry(name).get('append', {}).get('stage_name') == 1, 'allocations.toml [map.append] stage_name = 1'
    base = GU_QUEST_MESSAGE + alloc.offset(name, 'stage_name')
    sec = portdata.txta([('questMessage', base, [[gu_text(msg4u(lang)['mapName'][stage_4u])] for lang in LANGS])])
    if sys.argv[2:] == ['show']:
        print(sec.tag, portdata.decode(sec.tag, sec.bytes()))
        return
    print('wrote', portdata.write_section(name, sec, 'stagename'))


if __name__ == '__main__':
    main()
