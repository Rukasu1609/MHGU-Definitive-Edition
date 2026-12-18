"""build.py : rebuild every Red Khezu output from the dumps (game data: the outputs are gitignored, never published).

  python3 monsters/4u/red_khezu/build.py [STEP ...]      default: every step, in order (--list: the steps)

Outputs (monsters/4u/red_khezu/): romfs/ (converted RomFS = its assets package), gen/red_khezu.bin (its data
  file, packed from the gen/*.sec sections, tools/portdata.py), tools/em003_01_manifest.json.
Inputs: dump/4u/romfs (4U em036.arc, em037.arc, em_data.arc, quest00 / 01.arc) and the GU RomFS / main of tools/paths.py
  (the .venv runs the dt step). Work files in dump/converted/em037/. One line per step on stdout, the step's own output
  in $BUILD_LOGS/<step>.log (tools/steps.py).
"""
import os, sys
MON = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(MON, '..', '..', '..', 'tools'))
from steps import DUMP, py, armor, weapon, weapon_sound, main

T = os.path.join(MON, 'tools')
ROMFS = os.path.join(MON, 'romfs')
# Khezu U 189 / 190, Khezu Z 418 / 419 (tools/gear_em003_01.py); --opaque-tint: the 4U dye reaches every piece.
# Helm XFS (hair and face shown per hairstyle; no 4U source, porting guide): each from its template's
# GU model (Khezu / Khezu S 187 / 188, Khezu X 416 / 417), as Blue Yian Kut-Ku's (the default 354 hid the face)
# --alpha-test-4u (2026-11-30, test 1: the Khezu Z Blademaster helm showed only a small red dot): a
# material without an exact Capcom pair keeps 4U's alpha test (tools/armor4u2gu.py gu_w7 notes)
ARMOR = (189, 190, 418, 419)
XFS_FROM = {189: 187, 190: 188, 418: 416, 419: 417}


def armors():
    for n in ARMOR:
        yield from armor(ROMFS, (n,), '--opaque-tint', '--xfs-from', XFS_FROM[n], '--alpha-test-4u')
# class, 4U arc prefix, models, sound sets (tools/gear_weapons_em003_01.py): every model arc of the line, each with its
# own sound set but GS 107 / LBG 58, which borrow GU's own sets 44 / 2 (SRQR_MODEL: nothing converted)
WEAPONS = (('00', 'two', ('107',), ()), ('01', 'one', ('013',), ('013',)), ('02', 'ham', ('031',), ('031',)),
           ('06', 'lbg', ('058',), ()), ('09', 'gun', ('019',), ('019',)), ('10', 'bow', ('044',), ('044',)),
           ('12', 'hue', ('024',), ('024',)))


def weapons():
    for c, pf, ms, ss in WEAPONS:
        for m in ms:
            yield weapon(ROMFS, int(c), pf + m, m, '--alpha-test-4u', '--anim-4u', '--shield-bone0')
        for m in ss:
            yield weapon_sound(ROMFS, int(c), pf + m, m)


def dt():     # dtbase / dttune of 4U em036 and em037 on GU em003_00, GU's AI distance ranges kept: the arc step takes
    # GU's file with em037's value where the two 4U conversions differ (Tigerstripe's rule)
    return [py('tools/dt_convert.py', 'build', em, 'em003_00',
               os.path.join(DUMP, 'converted', 'em037', 'dt_%s_gu_ranges' % em), '--keep-ranges', venv=True)
            for em in ('em037', 'em036')]


STEPS = [
    ('dt', 'dump/converted/em037/dt_em037_gu_ranges/ + dt_em036_gu_ranges/', dt),
    ('arc', 'monster arc (carves, motions, effects) + manifest + FILE',
     lambda: [py(os.path.join(T, 'build_em003_01_arc.py'))]),
    ('name', 'TXTA monsterName (4U names, 5 languages)', lambda: [py(os.path.join(T, 'name_em003_01.py'))]),
    ('items', 'TBLA + TXTA (materials) + BUI2 / BUI4', lambda: [py(os.path.join(T, 'items_em003_01.py'))]),
    ('gear', 'armor records (Khezu U + Khezu Z)', lambda: [py(os.path.join(T, 'gear_em003_01.py'))]),
    ('armor', 'armor model arcs (40)', armors),
    ('weapons', 'weapon model + sound arcs', weapons),
    ('gearw', 'weapon table records', lambda: [py(os.path.join(T, 'gear_weapons_em003_01.py'))]),
    ('notes', "Hunter's Notes entry 136", lambda: [py(os.path.join(T, 'notes_em003_01.py'), flags=('-B',))]),
    ('quest', '842 village + 10549 / 10550 hub + 11256 / 11259 hub G2 (4U m00810, m10511, m10516, m10823, m10836) + QGAT',
     lambda: [py(os.path.join(T, 'build_em003_01_quest.py'), flags=('-I', '-B'))]),
    ('batch', '11172 (4U m60248; the 4U quest batch, shared/4u/quests/quests.toml owner)',
     lambda: [py('shared/4u/quests/tools/build_quests4u.py', '--package', 'red_khezu')]),
    ('pack', 'gen/*.sec -> gen/red_khezu.bin', lambda: [py('tools/portdata.py', 'pack', 'red_khezu')]),
]

if __name__ == '__main__':
    main('red_khezu', STEPS)
