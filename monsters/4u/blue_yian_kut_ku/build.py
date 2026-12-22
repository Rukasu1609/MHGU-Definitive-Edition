"""build.py : rebuild every Blue Yian Kut-Ku output from the dumps (game data: the outputs are gitignored, never published).

  python3 monsters/4u/blue_yian_kut_ku/build.py [STEP ...]      default: every step, in order (--list: the steps)

Outputs (monsters/4u/blue_yian_kut_ku/): romfs/ (converted RomFS = its assets package), gen/blue_yian_kut_ku.bin (its data
  file, packed from the gen/*.sec sections, tools/portdata.py), tools/em008_01_manifest.json.
Inputs: dump/4u/romfs (4U em007.arc, em008.arc, em_data.arc, quest00 / 01.arc) and the GU RomFS / main of tools/paths.py
  (the .venv runs the dt step). Work files in dump/converted/em008/. One line per step on stdout, the step's own output
  in $BUILD_LOGS/<step>.log (tools/steps.py).
"""
import os, sys
MON = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(MON, '..', '..', '..', 'tools'))
from steps import DUMP, py, armor, weapon, weapon_sound, main

T = os.path.join(MON, 'tools')
ROMFS = os.path.join(MON, 'romfs')
# Kut-Ku U 167 / 168, Kut-Ku Z 446 / 447 (tools/gear_em008_01.py); --opaque-tint: the 4U dye reaches every piece
# (prompt point 40)
# --alpha-test-4u (#102): without it some pieces took a GU template with a stricter alpha test than 4U's, and the
# albedo alpha, 4U's specular mask, cut them away
ARMOR = (167, 168, 446, 447)
# helm XFS (hair and face shown per hairstyle; no 4U source, porting guide): each from its template's GU model (Kut-Ku /
# Kut-Ku S 165 / 166, Kut-Ku X 358 / 359), not the default 354, whose male XFS (face flags 0x01ff) hid the face under
# Kut-Ku Helm Z (the user's smithy screenshot 2026-11-29)
XFS_FROM = {167: 165, 168: 166, 446: 358, 447: 359}


def armors():
    for n in ARMOR:
        yield from armor(ROMFS, (n,), '--opaque-tint', '--xfs-from', XFS_FROM[n], '--alpha-test-4u')
# class, 4U arc prefix, models (tools/gear_weapons_em008_01.py): every model arc of the line, each with its own sound
# set (the G ends use their line's models); Dual Kut-Ku is GU's own DB model 9 (its arcs are GU's: none converted)
WEAPONS = (('02', 'ham', ('063',)), ('06', 'lbg', ('013',)), ('10', 'bow', ('027',)))


def weapons():
    for c, pf, ms in WEAPONS:
        for m in ms:
            yield weapon(ROMFS, int(c), pf + m, m, '--alpha-test-4u', '--anim-4u', '--shield-bone0')
            yield weapon_sound(ROMFS, int(c), pf + m, m)


def dt():     # dtbase / dttune of 4U em007 and em008 on GU em008_00, GU's AI distance ranges kept: the arc step takes
    # GU's file with em008's value where the two 4U conversions differ (Tigerstripe's rule)
    return [py('tools/dt_convert.py', 'build', em, 'em008_00',
               os.path.join(DUMP, 'converted', 'em008', 'dt_%s_gu_ranges' % em), '--keep-ranges', venv=True)
            for em in ('em008', 'em007')]


STEPS = [
    ('dt', 'dump/converted/em008/dt_em008_gu_ranges/ + dt_em007_gu_ranges/', dt),
    ('arc', 'monster arc (carves, motions, effects) + manifest + FILE',
     lambda: [py(os.path.join(T, 'build_em008_01_arc.py'))]),
    ('name', 'NAME (4U names, 5 languages)', lambda: [py(os.path.join(T, 'name_em008_01.py'))]),
    ('items', 'TBLA + TXTA (materials) + BUI2 / BUI4', lambda: [py(os.path.join(T, 'items_em008_01.py'))]),
    ('gear', 'armor records (Kut-Ku U + Kut-Ku Z)', lambda: [py(os.path.join(T, 'gear_em008_01.py'))]),
    ('armor', 'armor model arcs (40)', armors),
    ('weapons', 'weapon model + sound arcs', weapons),
    ('gearw', 'weapon table records (4 lines, 11)', lambda: [py(os.path.join(T, 'gear_weapons_em008_01.py'))]),
    ('notes', "Hunter's Notes entry 135", lambda: [py(os.path.join(T, 'notes_em008_01.py'), flags=('-B',))]),
    ('quest', '737 village + 10450 hub + 11255 hub G2 addition (4U m00707) + QGAT',
     lambda: [py(os.path.join(T, 'build_em008_01_quest.py'), flags=('-I', '-B'))]),
    ('pack', 'gen/*.sec -> gen/blue_yian_kut_ku.bin', lambda: [py('tools/portdata.py', 'pack', 'blue_yian_kut_ku')]),
]

if __name__ == '__main__':
    main('blue_yian_kut_ku', STEPS)
