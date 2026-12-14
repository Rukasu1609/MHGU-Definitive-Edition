"""build.py : rebuild the palico package from the dumps (game data: the outputs are gitignored, never published).

  python3 shared/palico/build.py [STEP ...]      default: every step, in order (--list: the steps)

Outputs: the data files shared/palico/gen/palico.bin (the scraps the ported weapons give, tools/items_palico.py) and
shared/palico/gen/forge4u.bin (the create rows of ported weapons 4U also forges outright, tools/forge_4u.py), both
shipped in core; no RomFS of its own. Inputs: dump/exefs_v11 (4U) and the GU RomFS of tools/paths.py. One line per
step on stdout, the step's own output in $BUILD_LOGS/<step>.log (tools/steps.py).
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
    ('pack', 'gen/*.sec -> gen/palico.bin, gen/forge4u/*.sec -> gen/forge4u.bin',
     lambda: [py('tools/portdata.py', 'pack', 'palico'), py('tools/portdata.py', 'pack', 'forge4u')]),
]

if __name__ == '__main__':
    main('palico', STEPS)
