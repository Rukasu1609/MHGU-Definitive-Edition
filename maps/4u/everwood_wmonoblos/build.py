"""build.py : rebuild the Everwood map package of 4U m01021's chain from the dumps (game data: the outputs are gitignored,
never published).

  python3 maps/4u/everwood_wmonoblos/build.py [STEP ...]      default: every step, in order (--list: the steps)

Outputs: maps/4u/everwood_wmonoblos/romfs/ (stage folder m37 = 4U m13 in the chain of 4U m01021, on the alias of GU stage
24, the Ruined Pinnacle: area + stage arcs, map_com, area streams, battle theme) and its own data file
maps/4u/everwood_wmonoblos/gen/everwood_wmonoblos.bin (the board name, TXTA; it ships with the core's data files:
allocations.toml [map.append]). The builder is everwood's (maps/4u/everwood/tools/build_everwood.py --map
everwood_wmonoblos). Inputs: the 4U ROM, dump/4u/m13_unpacked (made when missing), dump/gu_stage and the GU dumps of
tools/paths.py. Notes: maps/4u/everwood_wmonoblos/notes/plan.md, maps/4u/everwood/notes/plan.md.
One line per step on stdout, the step's own output in $BUILD_LOGS/<step>.log (tools/steps.py).
"""
import os, sys
MAP = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(MAP, '..', '..', '..', 'tools'))
from steps import py, main

T = os.path.join(MAP, '..', 'everwood', 'tools')
NAME = 'everwood_wmonoblos'
STEPS = [
    ('stage', 'stage m37 (alias of 24): the m01021 chain\'s areas, map_com, streams, routes',
     lambda: [py(os.path.join(T, 'build_everwood.py'), '--map', NAME, flags=('-B',), timeout=1800)]),
    ('ui', 'area maps + whole map (after stage): 4U\'s pictures for the chain',
     lambda: [py(os.path.join(T, 'build_everwood_ui.py'), '--map', NAME, flags=('-B',))]),
    ('stagename', 'board name "Everwood" (TXTA)',
     lambda: [py('tools/stage_name_map.py', NAME, flags=('-B',))]),
    ('pack', 'gen/*.sec -> gen/everwood_wmonoblos.bin', lambda: [py('tools/portdata.py', 'pack', NAME)]),
]

if __name__ == '__main__':
    main(NAME, STEPS)
