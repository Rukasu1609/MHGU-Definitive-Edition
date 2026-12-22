"""build.py : rebuild every White Monoblos output from the dumps (game data: the outputs are gitignored, never
published).

  python3 monsters/4u/white_monoblos/build.py [STEP ...]      default: every step, in order (--list: the steps)

Outputs (monsters/4u/white_monoblos/): romfs/ (converted RomFS = its assets package), gen/white_monoblos.bin (its data
file, packed from the gen/*.sec sections, tools/portdata.py), tools/em007_05_manifest.json.
Inputs: dump/4u/romfs (4U em102.arc, em_data.arc, quest01.arc, the 4U gear arcs), the GU RomFS / main of tools/paths.py
(the .venv runs the dt step) and Monoblos' built arc + manifest (python3 monsters/4u/monoblos/build.py dt arc first:
his shared files, tools/build_em007_05_arc.py). Work files in dump/converted/em102/. One line per step on stdout, the
step's own output in $BUILD_LOGS/<step>.log (tools/steps.py).
"""
import os, sys
MON = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(MON, '..', '..', '..', 'tools'))
from steps import DUMP, py, armor, weapon, weapon_sound, main

T = os.path.join(MON, 'tools')
ROMFS = os.path.join(MON, 'romfs')
NAME = 'white_monoblos'
# Monodevil 372 / 373 (tools/gear_em007_05.py), --opaque-tint (notes/porting-guide.md, armor colour)
# --alpha-test-4u (#102): without it some pieces took a GU template with a stricter alpha test than 4U's, and the
# albedo alpha, 4U's specular mask, cut them away
ARMOR = (372, 373)
# class, 4U arc prefix, models, sound sets (tools/gear_weapons_em007_05.py): every model arc of his weapons and the
# sound set of each (each 4U arc holds its own model's set, checked there). His HBG's model 62 is Monoblos'
# (monsters/4u/monoblos/build.py WEAPONS): not built here (one package per file)
WEAPONS = (('00', 'two', ('115',), ('115',)), ('02', 'ham', ('113',), ('113',)), ('03', 'lan', ('098',), ('098',)),
           ('07', 'swo', ('098',), ('098',)), ('09', 'gun', ('102', '034'), ('102', '034')))   # GL Eutaxy Whitebolt,
                                                                                            # Sea Abyss


def armors():
    yield from armor(ROMFS, ARMOR, '--opaque-tint', '--alpha-test-4u')


def weapons():
    for c, pf, ms, ss in WEAPONS:
        for m in ms:
            yield weapon(ROMFS, int(c), pf + m, m, '--alpha-test-4u', '--anim-4u', '--shield-bone0')
        for m in ss:
            yield weapon_sound(ROMFS, int(c), pf + m, m)


def dt():     # dtbase / dttune of 4U em102 on GU em007_00, GU's AI distance ranges kept, then without them (his 4U
    # distance rows, which his AI table's distance checks name): Monoblos' dt step for em102
    return [py('tools/dt_convert.py', 'build', 'em102', 'em007_00',
               os.path.join(DUMP, 'converted', 'em102', 'dt_em102_gu_ranges'), '--keep-ranges', venv=True),
            py('tools/dt_convert.py', 'build', 'em102', 'em007_00', os.path.join(DUMP, 'converted', 'em102', 'dt_em102'),
               venv=True)]


STEPS = [
    ('dt', 'dump/converted/em102/dt_em102_gu_ranges/ + dt_em102/', dt),
    ('arc', 'monster arc (his model, dttune, AI, carves; Monoblos\' shared files) + manifest + FILE',
     lambda: [py(os.path.join(T, 'build_em007_05_arc.py'))]),
    ('name', 'TXTA monsterName (4U names, 5 languages)', lambda: [py(os.path.join(T, 'name_em007_05.py'))]),
    ('items', 'TBLA + TXTA (materials) + BUI4', lambda: [py(os.path.join(T, 'items_em007_05.py'))]),
    ('gear', 'armor records (Monodevil)', lambda: [py(os.path.join(T, 'gear_em007_05.py'))]),
    ('armor', 'armor model arcs', armors),
    ('weapons', 'weapon model + sound arcs', weapons),
    ('gearw', 'weapon table records', lambda: [py(os.path.join(T, 'gear_weapons_em007_05.py'))]),
    ('notes', "Hunter's Notes entry (147)", lambda: [py(os.path.join(T, 'notes_em007_05.py'), flags=('-B',))]),
    ('quest', '1076 village 10 G (4U m01021, Everwood) + hub G4 copy 11155 (not in 4U) + QGAT',
     lambda: [py(os.path.join(T, 'build_em007_05_quest.py'), flags=('-I', '-B'))]),
    ('pack', 'gen/*.sec -> gen/white_monoblos.bin', lambda: [py('tools/portdata.py', 'pack', NAME)]),
]

if __name__ == '__main__':
    main(NAME, STEPS)
