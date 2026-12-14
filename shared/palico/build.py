"""build.py : rebuild the palico package from the dumps (game data: the outputs are gitignored, never published).

  python3 shared/palico/build.py [STEP ...]      default: every step, in order (--list: the steps)

Outputs: the data file shared/palico/gen/palico.bin (the scraps the ported weapons give, tools/items_palico.py),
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
    ('pack', 'gen/*.sec -> gen/palico.bin', lambda: [py('tools/portdata.py', 'pack', 'palico')]),
]

if __name__ == '__main__':
    main('palico', STEPS)
