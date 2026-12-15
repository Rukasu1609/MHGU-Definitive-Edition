"""build.py : rebuild every Great Jaggi output from the dumps (game data: the outputs are gitignored, never published).

  python3 monsters/4u/great_jaggi/build.py [STEP ...]      default: every step, in order (--list: the steps)

Outputs (monsters/4u/great_jaggi/): romfs/ (converted RomFS = its assets package: the monster arc em093_00, its theme
  stream), gen/great_jaggi.bin (its data file, packed from the gen/*.sec sections, tools/portdata.py),
  tools/em093_00_manifest.json.
Inputs: dump/4u/romfs (4U em015.arc, em_data.arc, the 4U battle BGM) and the GU RomFS / main of tools/paths.py (the .venv
  runs the dt step). Work files in dump/converted/em015/. One line per step on stdout, the step's own output in
  $BUILD_LOGS/<step>.log (tools/steps.py).
His own class em093 (4U uEm015) is module code (monsters/4u/great_jaggi/module/), built by module/build.py.
"""
import os, sys
MON = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(MON, '..', '..', '..', 'tools'))
from steps import DUMP, py, weapon, weapon_sound, main

T = os.path.join(MON, 'tools')
ROMFS = os.path.join(MON, 'romfs')
NAME = 'great_jaggi'
# class, 4U arc prefix, models, sound sets (tools/gear_weapons_em093.py converted / sound_set_4u): every 4U arc holds its
# own set, which GU lacks: converted; his LS 024 / HH 026 weapons use GU's own arcs (GU_MODELS there), none here
WEAPONS = (('00', 'two', ('007',), ('007',)), ('01', 'one', ('004', '051'), ('004', '051')),
           ('06', 'lbg', ('004',), ('004',)), ('08', 'axe', ('021',), ('021',)), ('09', 'gun', ('005',), ('005',)),
           ('11', 'sou', ('013',), ('013',)))


def weapons():
    for c, pf, ms, ss in WEAPONS:
        for m in ms:
            yield weapon(ROMFS, int(c), pf + m, m, '--alpha-test-4u', '--anim-4u', '--shield-bone0')
        for m in ss:
            yield weapon_sound(ROMFS, int(c), pf + m, m)


def dt():     # dtbase / dttune of 4U em015 on GU Great Maccao em085_00 (tools/dt_convert.py, needs unicorn: the .venv)
    return [py('tools/dt_convert.py', 'build', 'em015', 'em085_00', os.path.join(DUMP, 'converted', 'em015', 'dt_em015'),
               '--sensor', venv=True)]


STEPS = [
    ('dt', 'dump/converted/em015/dt_em015/', dt),
    ('bgm', '4U bgm_mid01 -> opus + dump/converted/em015/bgm_em093.stqr', lambda: [py(os.path.join(T, 'bgm_em093.py'))]),
    ('arc', 'monster arc (model, motions, AI, effects, sound, data, carves) + manifest + FILE',
     lambda: [py(os.path.join(T, 'build_em093_arc.py'))]),
    ('name', 'TXTA monsterName (4U names, 5 languages)', lambda: [py(os.path.join(T, 'name_em093.py'))]),
    ('items', 'TBLA + TXTA (6 materials) + BUI1 / BUI2', lambda: [py(os.path.join(T, 'items_em093.py'))]),
    ('gear', 'armor records: 4U Jaggi / Jaggi S / Jaggi Mask "(4U)" (GU models, no arcs)',
     lambda: [py(os.path.join(T, 'gear_em093.py'))]),
    ('weapons', 'weapon model + sound arcs', weapons),
    ('gearw', 'weapon table records (his 8 lines GU lacks)', lambda: [py(os.path.join(T, 'gear_weapons_em093.py'))]),
    ('notes', "Hunter's Notes entry (150)", lambda: [py(os.path.join(T, 'notes_em093.py'), flags=('-B',))]),
    ('quest', '235 village 2 + 745 village 7 + 10136 hub 1 + 10452 hub 4, intruder quests 236 / 351 / 845 / 10137 '
     '+ QGAT',
     lambda: [py(os.path.join(T, 'build_em093_quest.py'), flags=('-I', '-B'))]),
    ('pack', 'gen/*.sec -> gen/great_jaggi.bin', lambda: [py('tools/portdata.py', 'pack', NAME)]),
]

if __name__ == '__main__':
    main(NAME, STEPS)
