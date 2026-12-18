"""build.py : rebuild every Oroshi Kirin output from the dumps (game data: the outputs are gitignored, never published).

  python3 monsters/4u/oroshi_kirin/build.py [STEP ...]      default: every step, in order (--list: the steps)

Outputs (monsters/4u/oroshi_kirin/): romfs/ (converted RomFS = its assets package), gen/oroshi_kirin.bin (its data file,
packed from the gen/*.sec sections, tools/portdata.py), tools/em011_01_manifest.json.
Inputs: dump/4u/romfs (4U em034.arc, em035.arc, em_data.arc, quest01.arc, the 4U gear arcs) and the GU RomFS / main of
tools/paths.py (the .venv runs the dt step). Work files in dump/converted/em035/. One line per step on stdout, the
step's own output in $BUILD_LOGS/<step>.log (tools/steps.py).
"""
import os, sys
MON = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(MON, '..', '..', '..', 'tools'))
from steps import DUMP, py, armor, weapon, weapon_sound, main

T = os.path.join(MON, 'tools')
ROMFS = os.path.join(MON, 'romfs')
NAME = 'oroshi_kirin'
# its 4U armor (tools/gear_em011_01.py), --opaque-tint (notes/porting-guide.md, armor colour). Helm XFS (hair and face
# shown per hairstyle; no 4U source, porting guide): from its template's GU model (tools/gear_em011_01.py XFS_FROM).
# --alpha-test-4u: a material without an exact Capcom pair keeps 4U's alpha test.
ARMOR = (200, 379)                       # Kirin U (0.4.0), Kirin Z; Blademaster and Gunner share each 4U model
XFS_FROM = {379: 378, 200: 199}          # GU Kirin X (934 / 935), Kirin S (486 / 487); tools/gear_em011_01.py checks


# class, 4U arc prefix, models, sound sets (tools/gear_weapons_em011_01.py): every 4U arc holds its own set,
# which GU lacks: all converted
WEAPONS = (('00', 'two', ('050',), ('050',)), ('01', 'one', ('047',), ('047',)), ('06', 'lbg', ('031',), ('031',)),
           ('08', 'axe', ('011',), ('011',)), ('11', 'sou', ('028',), ('028',)),   # 0.4.0: DB Ritual line,
           ('13', 'rod', ('035',), ()))                                             # IG Icephantom (GU snd set 2)


def armors():
    for n in ARMOR:
        yield from armor(ROMFS, (n,), '--opaque-tint', '--xfs-from', XFS_FROM[n], '--alpha-test-4u')


def weapons():
    for c, pf, ms, ss in WEAPONS:
        for m in ms:
            yield weapon(ROMFS, int(c), pf + m, m, '--alpha-test-4u', '--anim-4u', '--shield-bone0')
        for m in ss:
            yield weapon_sound(ROMFS, int(c), pf + m, m)


def dt():     # dtbase / dttune of 4U em034 and em035 on GU em011_00, GU's AI distance ranges kept: the arc step takes
    # GU's file with em035's value where the two 4U conversions differ (Plum Daimyo Hermitaur's dt)
    return [py('tools/dt_convert.py', 'build', em, 'em011_00',
               os.path.join(DUMP, 'converted', 'em035', 'dt_%s_gu_ranges' % em), '--keep-ranges', venv=True)
            for em in ('em034', 'em035')]


STEPS = [
    ('dt', 'dump/converted/em035/dt_em034_gu_ranges/ + dt_em035_gu_ranges/', dt),
    ('arc', 'monster arc (GU model recoloured, dttune, carves) + manifest + FILE',
     lambda: [py(os.path.join(T, 'build_em011_01_arc.py'))]),
    ('name', 'TXTA monsterName (4U names, 5 languages)', lambda: [py(os.path.join(T, 'name_em011_01.py'))]),
    ('items', 'TBLA + TXTA (materials) + BUI4', lambda: [py(os.path.join(T, 'items_em011_01.py'))]),
    ('gear', 'armor records', lambda: [py(os.path.join(T, 'gear_em011_01.py'))]),
    ('armor', 'armor model arcs', armors),
    ('weapons', 'weapon model + sound arcs', weapons),
    ('gearw', 'weapon table records', lambda: [py(os.path.join(T, 'gear_weapons_em011_01.py'))]),
    ('notes', "Hunter's Notes entry (146)", lambda: [py(os.path.join(T, 'notes_em011_01.py'), flags=('-B',))]),
    ('quest', '1074 village 10 G (4U m01010, Everwood) + hub G3 copy 11154 (not in 4U) + QGAT',
     lambda: [py(os.path.join(T, 'build_em011_01_quest.py'), flags=('-I', '-B'))]),
    ('batch', '11297 (4U m60217; the 4U quest batch, shared/4u/quests/quests.toml owner)',
     lambda: [py('shared/4u/quests/tools/build_quests4u.py', '--package', 'oroshi_kirin')]),
    ('pack', 'gen/*.sec -> gen/oroshi_kirin.bin', lambda: [py('tools/portdata.py', 'pack', NAME)]),
]

if __name__ == '__main__':
    main(NAME, STEPS)
