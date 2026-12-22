"""build.py : rebuild every Black Diablos output from the dumps (game data: the outputs are gitignored, never published).

  python3 monsters/4u/black_diablos/build.py [STEP ...]      default: every step, in order (--list: the steps)

Outputs (monsters/4u/black_diablos/): romfs/ (converted RomFS = its assets package), gen/black_diablos.bin (its data file,
  packed from the gen/*.sec sections, tools/portdata.py), tools/em007_02_manifest.json.
Inputs: dump/4u/romfs (4U em099.arc, em100.arc, em_data.arc, quest00 / 01.arc) and the GU RomFS / main of tools/paths.py
  (the .venv runs the dt step). Work files in dump/converted/em100/. One line per step on stdout, the step's own output
  in $BUILD_LOGS/<step>.log (tools/steps.py).
"""
import os, sys
MON = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(MON, '..', '..', '..', 'tools'))
from steps import DUMP, py, armor, weapon, weapon_sound, main

T = os.path.join(MON, 'tools')
ROMFS = os.path.join(MON, 'romfs')
# Diablos Z 376 / 377 (tools/gear_em007_02.py); --opaque-tint: the 4U dye reaches every piece (prompt point 40)
# --alpha-test-4u (#102): without it some pieces took a GU template with a stricter alpha test than 4U's, and the
# albedo alpha, 4U's specular mask, cut them away
ARMOR = (376, 377)
# class, 4U arc prefix, models, sound models (tools/gear_weapons_em007_02.py): every model arc of the line, and the
# sound set of each model whose 4U arc holds its own set (IG 041 holds 023, GU's own snd/023: none converted)
WEAPONS = (('00', 'two', ('109',), ('109',)), ('01', 'one', ('112',), ('112',)), ('03', 'lan', ('093',), ('093',)),
           ('04', 'hbg', ('054',), ('054',)), ('08', 'axe', ('091',), ('091',)), ('10', 'bow', ('089',), ('089',)),
           ('11', 'sou', ('100',), ('100',)), ('13', 'rod', ('041',), ()))


def dt():     # dtbase / dttune of 4U em099 and em100 on GU em007_00, GU's AI distance ranges kept: em099's shows GU's
    # retunes of 4U Diablos, which the arc step carries over to his values (GU's balance, Monoblos' rule)
    return [py('tools/dt_convert.py', 'build', em, 'em007_00',
               os.path.join(DUMP, 'converted', 'em100', 'dt_%s_gu_ranges' % em), '--keep-ranges', venv=True)
            for em in ('em100', 'em099')]


def weapons():
    for c, pf, ms, ss in WEAPONS:
        for m in ms:
            yield weapon(ROMFS, int(c), pf + m, m, '--alpha-test-4u', '--anim-4u', '--shield-bone0')
        for m in ss:
            yield weapon_sound(ROMFS, int(c), pf + m, m)


STEPS = [
    ('dt', 'dump/converted/em100/dt_em100_gu_ranges/ + dt_em099_gu_ranges/', dt),
    ('arc', 'monster arc (carves) + manifest + FILE', lambda: [py(os.path.join(T, 'build_em007_02_arc.py'))]),
    ('name', 'NAME (4U names, 5 languages)', lambda: [py(os.path.join(T, 'name_em007_02.py'))]),
    ('items', 'TBLA + TXTA (materials) + BUI4', lambda: [py(os.path.join(T, 'items_em007_02.py'))]),
    ('gear', 'armor records (Diablos Z)', lambda: [py(os.path.join(T, 'gear_em007_02.py'))]),
    ('armor', 'armor model arcs (20)', lambda: armor(ROMFS, ARMOR, '--opaque-tint', '--alpha-test-4u')),
    ('weapons', 'weapon model + sound arcs', weapons),
    ('gearw', 'weapon table records (8 lines, 14)', lambda: [py(os.path.join(T, 'gear_weapons_em007_02.py'))]),
    ('notes', "Hunter's Notes entry 134", lambda: [py(os.path.join(T, 'notes_em007_02.py'), flags=('-B',))]),
    ('quest', '11378 11379 11380 (4U m10921 m10926 m11011)',
     lambda: [py(os.path.join(T, 'build_em007_02_quest.py'), flags=('-I', '-B'))]),
    ('pack', 'gen/*.sec -> gen/black_diablos.bin', lambda: [py('tools/portdata.py', 'pack', 'black_diablos')]),
]

if __name__ == '__main__':
    main('black_diablos', STEPS)
