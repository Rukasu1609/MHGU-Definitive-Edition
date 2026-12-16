"""build.py : rebuild the Great Desert map package from the dumps (game data: the outputs are gitignored, never
published).

  python3 maps/4u/great_desert/build.py [STEP ...]      default: every step, in order (--list: the steps)

Outputs: maps/4u/great_desert/romfs/ (stage folder m33 = 4U m06 on the alias of GU stage 26, the Fortress: area + stage
arcs, map_com, area streams) and its own data file maps/4u/great_desert/gen/great_desert.bin (the board name, TXTA; it
ships with the core's data files: allocations.toml [map.append]). Inputs: the 4U ROM, dump/4u/m06_unpacked (made when
missing), dump/gu_stage and the GU dumps of tools/paths.py. Notes: maps/4u/great_desert/notes/plan.md.
One line per step on stdout, the step's own output in $BUILD_LOGS/<step>.log (tools/steps.py).
"""
import os, sys
MAP = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(MAP, '..', '..', '..', 'tools'))
from steps import py, main

T = os.path.join(MAP, 'tools')
STEPS = [
    ('stage', 'stage m33 (alias of 26): areas, Dragonship + scroll collision, map_com, streams',
     lambda: [py(os.path.join(T, 'build_great_desert.py'), flags=('-B',), timeout=1800)]),
    ('ui', 'its area maps + whole map from 4U m06_map.arc (after stage)',
     lambda: [py(os.path.join(T, 'build_great_desert_ui.py'), flags=('-I', '-B'))]),
    ('stagename', 'board name "Great Desert" (TXTA)',
     lambda: [py('tools/stage_name_map.py', 'great_desert', flags=('-B',))]),
    ('pack', 'gen/*.sec -> gen/great_desert.bin', lambda: [py('tools/portdata.py', 'pack', 'great_desert')]),
]

if __name__ == '__main__':
    main('great_desert', STEPS)
