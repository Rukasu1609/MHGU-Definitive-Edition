"""build.py : rebuild the palico package from the dumps (game data: the outputs are gitignored, never published).

  python3 shared/palico/build.py [STEP ...]      default: every step, in order (--list: the steps)

Outputs: the data files shared/palico/gen/palico.bin (the scraps the ported weapons give, tools/items_palico.py),
shared/palico/gen/forge4u.bin (the create rows of ported weapons 4U also forges outright, tools/forge_4u.py) and
shared/palico/gen/palico_gear.bin (4U's Palico sets and weapons, tools/gear_palico.py), shipped in core; no RomFS of
its own yet. Inputs: dump/exefs_v11 (4U) and the GU RomFS of tools/paths.py. One line per step on stdout, the step's
own output in $BUILD_LOGS/<step>.log (tools/steps.py).
"""
import os, sys
PKG = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(PKG, '..', '..', 'tools'))
from steps import py, main

STEPS = [
    ('items', 'TBLA + TXTA: Monoblos Scrap+ and the scrap families (palico)',
     lambda: [py(os.path.join(PKG, 'tools', 'items_palico.py'))]),
    ('forge', 'TBLA: the 4U forge rows of ported weapons reached by upgrading only (forge4u)',
     lambda: [py(os.path.join(PKG, 'tools', 'forge_4u.py'))]),
    ('gear', 'TBLA + TXTA: 4U\'s Palico sets and weapons (palico_gear)',
     lambda: [py(os.path.join(PKG, 'tools', 'gear_palico.py'))]),
    ('pack', 'gen/*.sec -> gen/palico.bin, gen/<entry>/*.sec -> gen/<entry>.bin (forge4u, palico_gear)',
     lambda: [py('tools/portdata.py', 'pack', n) for n in ('palico', 'forge4u', 'palico_gear')]),
]

if __name__ == '__main__':
    main('palico', STEPS)
