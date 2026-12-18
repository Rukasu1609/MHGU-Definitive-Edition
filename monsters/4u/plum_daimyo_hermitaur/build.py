"""build.py : rebuild every Plum Daimyo Hermitaur output from the dumps (game data: the outputs are gitignored, never
published).

  python3 monsters/4u/plum_daimyo_hermitaur/build.py [STEP ...]      default: every step, in order (--list: the steps)

Outputs (monsters/4u/plum_daimyo_hermitaur/): romfs/ (converted RomFS = its assets package), gen/plum_daimyo_hermitaur.bin
  (its data file, packed from the gen/*.sec sections, tools/portdata.py), tools/em019_01_manifest.json.
Inputs: dump/4u/romfs (4U em107.arc, em108.arc, em_data.arc, quest01.arc, the 4U gear arcs) and the GU RomFS / main of
  tools/paths.py (the .venv runs the dt step). Work files in dump/converted/em108/. One line per step on stdout, the
  step's own output in $BUILD_LOGS/<step>.log (tools/steps.py).
"""
import os, sys
MON = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(MON, '..', '..', '..', 'tools'))
from steps import DUMP, py, armor, weapon, weapon_sound, main

T = os.path.join(MON, 'tools')
ROMFS = os.path.join(MON, 'romfs')
NAME = 'plum_daimyo_hermitaur'
# Hermitaur Z 404 / 405 (tools/gear_em019_01.py), --opaque-tint (notes/porting-guide.md, armor colour). Helm XFS (hair
# and face shown per hairstyle; no 4U source, porting guide): from its template's GU model (Hermitaur X, see
# tools/gear_em019_01.py XFS_FROM), as Ash Kecha Wacha's. --alpha-test-4u: a material without an exact Capcom pair keeps
# 4U's alpha test.
ARMOR = (404, 405)
XFS_FROM = {404: 402, 405: 403}          # GU Hermitaur X (series 819 / 820; tools/gear_em019_01.py checks it)
# class, 4U arc prefix, models, sound sets (tools/gear_weapons_em019_01.py, which checks this table): the model arcs of
# its lines; a sound set only where the 4U arc holds its own (the IG 039 holds set 022: GU's arc)
WEAPONS = (('00', 'two', ('113',), ('113',)), ('03', 'lan', ('096',), ('096',)), ('04', 'hbg', ('060',), ('060',)),
           ('07', 'swo', ('096',), ('096',)), ('09', 'gun', ('100',), ('100',)), ('10', 'bow', ('092',), ('092',)),
           ('12', 'hue', ('083',), ('083',)), ('13', 'rod', ('039',), ()))


def armors():
    for n in ARMOR:
        yield from armor(ROMFS, (n,), '--opaque-tint', '--xfs-from', XFS_FROM[n], '--alpha-test-4u')


def weapons():
    for c, pf, ms, ss in WEAPONS:
        for m in ms:
            yield weapon(ROMFS, int(c), pf + m, m, '--alpha-test-4u', '--anim-4u', '--shield-bone0')
        for m in ss:
            yield weapon_sound(ROMFS, int(c), pf + m, m)


def dt():     # dtbase / dttune of 4U em108 and em107 on GU em019_00, GU's AI distance ranges kept: the arc step takes
    # GU's file with em108's value where the two 4U conversions differ (Emerald Congalala's dt)
    return [py('tools/dt_convert.py', 'build', em, 'em019_00',
               os.path.join(DUMP, 'converted', 'em108', 'dt_%s_gu_ranges' % em), '--keep-ranges', venv=True)
            for em in ('em108', 'em107')]


STEPS = [
    ('dt', 'dump/converted/em108/dt_em108_gu_ranges/ + dt_em107_gu_ranges/', dt),
    ('arc', 'monster arc (model, parts, attack / body data, dttune, carves, AI table, area data) + manifest + FILE',
     lambda: [py(os.path.join(T, 'build_em019_01_arc.py'))]),
    ('name', 'TXTA monsterName (4U names, 5 languages)', lambda: [py(os.path.join(T, 'name_em019_01.py'))]),
    ('items', 'TBLA + TXTA (materials) + BUI4', lambda: [py(os.path.join(T, 'items_em019_01.py'))]),
    ('gear', 'armor records (Hermitaur Z)', lambda: [py(os.path.join(T, 'gear_em019_01.py'))]),
    ('armor', 'armor model arcs (Hermitaur Z)', armors),
    ('weapons', 'weapon model + sound arcs', weapons),
    ('gearw', 'weapon table records', lambda: [py(os.path.join(T, 'gear_weapons_em019_01.py'))]),
    ('notes', "Hunter's Notes entry (143)", lambda: [py(os.path.join(T, 'notes_em019_01.py'), flags=('-B',))]),
    ('quest', '11146 / 11147 hub G1 (4U m10820, m10829) + QGAT',
     lambda: [py(os.path.join(T, 'build_em019_01_quest.py'), flags=('-I', '-B'))]),
    ('batch', '11162 (4U m60228; the 4U quest batch, shared/4u/quests/quests.toml owner)',
     lambda: [py('shared/4u/quests/tools/build_quests4u.py', '--package', 'plum_daimyo_hermitaur')]),
    ('pack', 'gen/*.sec -> gen/plum_daimyo_hermitaur.bin', lambda: [py('tools/portdata.py', 'pack', NAME)]),
]

if __name__ == '__main__':
    main(NAME, STEPS)
