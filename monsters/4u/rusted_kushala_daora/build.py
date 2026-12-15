"""build.py : rebuild every Rusted Kushala Daora output from the dumps (game data: the outputs are gitignored, never
published).

  python3 monsters/4u/rusted_kushala_daora/build.py [STEP ...]      default: every step, in order (--list: the steps)

Outputs (monsters/4u/rusted_kushala_daora/): romfs/ (converted RomFS = its assets package), gen/rusted_kushala_daora.bin
  (its data file, packed from the gen/*.sec sections, tools/portdata.py), tools/em024_01_manifest.json.
Inputs: dump/4u/romfs (4U em031.arc, em082.arc, em_data.arc, quest01.arc, the 4U gear arcs) and the GU RomFS / main of
  tools/paths.py (the .venv runs the dt step). Work files in dump/converted/em082/. One line per step on stdout, the
  step's own output in $BUILD_LOGS/<step>.log (tools/steps.py).
"""
import os, sys
MON = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(MON, '..', '..', '..', 'tools'))
from steps import DUMP, py, armor, weapon, weapon_sound, main

T = os.path.join(MON, 'tools')
ROMFS = os.path.join(MON, 'romfs')
NAME = 'rusted_kushala_daora'
# its 4U armor (tools/gear_em024_01.py), --opaque-tint (notes/porting-guide.md, armor colour). Helm XFS (hair and face
# shown per hairstyle; no 4U source, porting guide): from its template's GU model (tools/gear_em024_01.py XFS_FROM).
# --alpha-test-4u: a material without an exact Capcom pair keeps 4U's alpha test.
ARMOR = (448, 449)                       # Kujula, Blademaster / Gunner
XFS_FROM = {448: 362, 449: 363}          # GU Kushala X (series 996 / 997; tools/gear_em024_01.py checks it)
# class, 4U arc prefix, models, sound sets (tools/gear_weapons_em024_01.py, which checks this table): the model arcs of
# its lines; a sound set only where the 4U arc holds its own (Hammer, LBG, SA, HH, IG and CB hold GU's sets)
WEAPONS = (('00', 'two', ('064',), ('064',)), ('01', 'one', ('062',), ('062',)), ('02', 'ham', ('062',), ()),
           ('03', 'lan', ('050',), ('050',)), ('04', 'hbg', ('026',), ('026',)), ('06', 'lbg', ('054',), ()),
           ('07', 'swo', ('047',), ('047',)), ('08', 'axe', ('082',), ()), ('09', 'gun', ('050',), ('050',)),
           ('10', 'bow', ('045',), ('045',)), ('11', 'sou', ('054',), ('054',)), ('12', 'hue', ('077',), ()),
           ('13', 'rod', ('036',), ()), ('14', 'gaxe', ('033',), ()))


def armors():
    for n in ARMOR:
        yield from armor(ROMFS, (n,), '--opaque-tint', '--xfs-from', XFS_FROM[n], '--alpha-test-4u')


def weapons():
    for c, pf, ms, ss in WEAPONS:
        for m in ms:
            yield weapon(ROMFS, int(c), pf + m, m, '--alpha-test-4u', '--anim-4u', '--shield-bone0')
        for m in ss:
            yield weapon_sound(ROMFS, int(c), pf + m, m)


def dt():     # dtbase / dttune of 4U em082 and em031 on GU em024_00, GU's AI distance ranges kept: the arc step takes
    # GU's file with em082's value where the two 4U conversions differ (Plum Daimyo Hermitaur's dt)
    return [py('tools/dt_convert.py', 'build', em, 'em024_00',
               os.path.join(DUMP, 'converted', 'em082', 'dt_%s_gu_ranges' % em), '--keep-ranges', venv=True)
            for em in ('em082', 'em031')]


STEPS = [
    ('dt', 'dump/converted/em082/dt_em082_gu_ranges/ + dt_em031_gu_ranges/', dt),
    ('arc', 'monster arc (model, parts, dttune, carves, AI table) + manifest + FILE',
     lambda: [py(os.path.join(T, 'build_em024_01_arc.py'))]),
    ('name', 'TXTA monsterName (4U names, 5 languages)', lambda: [py(os.path.join(T, 'name_em024_01.py'))]),
    ('items', 'TBLA + TXTA (materials) + BUI4', lambda: [py(os.path.join(T, 'items_em024_01.py'))]),
    ('gear', 'armor records', lambda: [py(os.path.join(T, 'gear_em024_01.py'))]),
    ('armor', 'armor model arcs', armors),
    ('weapons', 'weapon model + sound arcs', weapons),
    ('gearw', 'weapon table records', lambda: [py(os.path.join(T, 'gear_weapons_em024_01.py'))]),
    ('notes', "Hunter's Notes entry (144)", lambda: [py(os.path.join(T, 'notes_em024_01.py'), flags=('-B',))]),
    ('quest', '11148 / 11149 hub G4 (4U m11023, m11024) + QGAT',
     lambda: [py(os.path.join(T, 'build_em024_01_quest.py'), flags=('-I', '-B'))]),
    ('pack', 'gen/*.sec -> gen/rusted_kushala_daora.bin', lambda: [py('tools/portdata.py', 'pack', NAME)]),
]

if __name__ == '__main__':
    main(NAME, STEPS)
