"""build.py : rebuild the Everwood map package of 4U m01010's chain from the dumps (game data: the outputs are gitignored,
never published).

  python3 maps/4u/everwood_kirin/build.py [STEP ...]      default: every step, in order (--list: the steps)

Outputs: maps/4u/everwood_kirin/romfs/ (stage folder m36 = 4U m13 in the chain of 4U m01010, on the alias of GU stage 24,
the Ruined Pinnacle: area + stage arcs, map_com, area streams, battle theme) and its own data file
maps/4u/everwood_kirin/gen/everwood_kirin.bin (the board name, TXTA; it ships with the core's data files:
allocations.toml [map.append]). The builder is everwood's (maps/4u/everwood/tools/build_everwood.py --map
everwood_kirin). Inputs: the 4U ROM, dump/4u/m13_unpacked (made when missing), dump/gu_stage and the GU dumps of
tools/paths.py. Notes: maps/4u/everwood_kirin/notes/plan.md, maps/4u/everwood/notes/plan.md.
One line per step on stdout, the step's own output in $BUILD_LOGS/<step>.log (tools/steps.py).
"""
import os, sys
MAP = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(MAP, '..', '..', '..', 'tools'))
from steps import py, main

T = os.path.join(MAP, '..', 'everwood', 'tools')
NAME = 'everwood_kirin'
STEPS = [
    ('stage', 'stage m36 (alias of 24): the m01010 chain\'s areas, map_com, streams, routes',
     lambda: [py(os.path.join(T, 'build_everwood.py'), '--map', NAME, flags=('-B',), timeout=1800)]),
    ('ui', 'area maps + whole map (after stage): 4U\'s pictures for the chain',
     lambda: [py(os.path.join(T, 'build_everwood_ui.py'), '--map', NAME, flags=('-B',))]),
    ('stagename', 'board name "Everwood" (TXTA)',
     lambda: [py('tools/stage_name_map.py', NAME, flags=('-B',))]),
    ('pack', 'gen/*.sec -> gen/everwood_kirin.bin', lambda: [py('tools/portdata.py', 'pack', NAME)]),
]

if __name__ == '__main__':
    main(NAME, STEPS)
