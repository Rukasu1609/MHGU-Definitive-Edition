"""build.py : rebuild the Tower Summit map package from the dumps (game data: the outputs are gitignored, never
published).

  python3 maps/4u/tower_summit/build.py [STEP ...]      default: every step, in order (--list: the steps)

Outputs: maps/4u/tower_summit/romfs/ (stage folder m34 = 4U m07 on the alias of GU stage 18, the Sanctuary: area + stage
arcs, map_com, area maps, area streams) and its own data file maps/4u/tower_summit/gen/tower_summit.bin (the board name,
TXTA; it ships with the core's data files: allocations.toml [map.append]). Inputs: the 4U ROM, dump/4u/m07_unpacked (made
when missing), dump/gu_stage and the GU dumps of tools/paths.py. Notes: maps/4u/tower_summit/notes/plan.md.
One line per step on stdout, the step's own output in $BUILD_LOGS/<step>.log (tools/steps.py).
"""
import os, sys
MAP = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(MAP, '..', '..', '..', 'tools'))
from steps import py, main

T = os.path.join(MAP, 'tools')
STEPS = [
    ('stage', 'stage m34 (alias of 18): areas, breakable rocks, map_com, streams',
     lambda: [py(os.path.join(T, 'build_tower_summit.py'), flags=('-B',), timeout=1800)]),
    ('ui', 'its area maps + whole map from 4U m07*_map.arc (after stage)',
     lambda: [py(os.path.join(T, 'build_tower_summit_ui.py'), flags=('-I', '-B'))]),
    ('stagename', 'board name "Tower Summit" (TXTA)',
     lambda: [py('tools/stage_name_map.py', 'tower_summit', flags=('-B',))]),
    ('pack', 'gen/*.sec -> gen/tower_summit.bin', lambda: [py('tools/portdata.py', 'pack', 'tower_summit')]),
]

if __name__ == '__main__':
    main('tower_summit', STEPS)
