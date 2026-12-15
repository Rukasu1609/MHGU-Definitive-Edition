"""build.py : rebuild the Apex package's outputs from the dumps (game data: the outputs are gitignored, never published).

  python3 monsters/4u/apex/build.py [STEP ...]      default: every step, in order (--list: the steps)

Outputs (monsters/4u/apex/): romfs/nativeNX/arc/enemy/emNNN_03.arc (the 8 Apex arcs), the 16 quests' files under
romfs/nativeNX/loc, eng.. (tools/build_apex_quest.py), tools/emNNN_03_manifest.json,
gen/<entry>/FILE.sec, BUI*.sec (+ TBLA / TXTA for apex_rajang) and gen/<entry>.bin (one data file per entry, tools/portdata.py), notes/ai-review.md.
Inputs: dump/4u/romfs (4U Apex and base arcs emNNN.arc, em_data.arc), the GU inputs of tools/paths.py, and the Tidal
Najarala package's built arc em068_01.arc + its manifest (Apex Tidal's parent: python3 monsters/4u/tidal_najarala/build.py
arc first). One line per step on stdout, the step's own output in $BUILD_LOGS/<step>.log (tools/steps.py).
"""
import os, sys
MON = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(MON, '..', '..', '..', 'tools'))
from steps import py, main

T = os.path.join(MON, 'tools')
ENTRIES = ('apex_rajang', 'apex_deviljho', 'apex_zinogre', 'apex_gravios', 'apex_diablos', 'apex_tidal_najarala',
           'apex_tigrex', 'apex_seregios')

STEPS = [
    ('arc', 'the 8 Apex arcs (frenzy + Apex look, Apex effects, AI graft, tuning) + manifests + FILE',
     lambda: [py(os.path.join(T, 'build_apex_arc.py'))]),
    ('items', 'the Zenith Wyvern Gems + Twisted Stouthorn (TBLA + TXTA, apex_rajang) + each entry\'s BUI2 / BUI4 '
     'break rewards',
     lambda: [py(os.path.join(T, 'items_apex.py'))]),
    ('quests', 'the 16 Apex quests (allocations.toml, tools/build_apex_quest.py QUESTS)',
     lambda: [py(os.path.join(T, 'build_apex_quest.py'))]),
    ('pack', 'gen/<entry>/*.sec -> gen/<entry>.bin', lambda: [py('tools/portdata.py', 'pack', e) for e in ENTRIES]),
]

if __name__ == '__main__':
    main('apex', STEPS)
