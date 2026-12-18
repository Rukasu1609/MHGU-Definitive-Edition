"""build.py : rebuild every Delex output from the dumps (game data: the outputs are gitignored, never published).

  python3 monsters/4u/delex/build.py [STEP ...]      default: every step, in order (--list: the steps)

Phase 3 (notes/plan.md): romfs/ = the full arc ems049_00 (tools/build_delex_arc.py), tools/ems049_00_manifest.json,
gen/delex.bin. Inputs: dump/4u/romfs (4U em062.arc, em_data.arc), dump/4u/exefs_v11 (carves) and the GU RomFS / main of
tools/paths.py (the .venv runs the dt step). One line per step on stdout, the step's own
output in $BUILD_LOGS/<step>.log (tools/steps.py).
"""
import os, sys
MON = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(MON, '..', '..', '..', 'tools'))
from steps import py, main

T = os.path.join(MON, 'tools')
NAME = 'delex'

DUMP = os.path.join(MON, '..', '..', '..', 'dump')


def dt():     # dtbase / dttune of 4U em062 on GU Zamite ems044_00 (tools/dt_convert.py, needs unicorn: the .venv)
    return [py('tools/dt_convert.py', 'build', 'em062', 'ems044_00', os.path.join(DUMP, 'converted', 'em062', 'dt_em062'),
               '--sensor')]


STEPS = [
    ('dt', 'dump/converted/em062/dt_em062/', dt),
    ('arc', 'small-monster arc ems049_00 (model, motions, XFS, AI table, attack / hit / body data, dtbase / dttune, '
            'effects, sounds, carves, area placeholders) + manifest + FILE',
     lambda: [py(os.path.join(T, 'build_delex_arc.py'))]),
    ('name', 'TXTA monsterName (4U names, 5 languages)', lambda: [py(os.path.join(T, 'name_delex.py'))]),
    ('notes', "Hunter's Notes entry (151)", lambda: [py(os.path.join(T, 'notes_delex.py'), flags=('-B',))]),
    ('pack', 'gen/*.sec -> gen/delex.bin', lambda: [py('tools/portdata.py', 'pack', NAME)]),
]

if __name__ == '__main__':
    main(NAME, STEPS)
