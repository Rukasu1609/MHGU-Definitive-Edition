"""build.py : rebuild every Ash Kecha Wacha output from the dumps (game data: the outputs are gitignored, never
published).

  python3 monsters/4u/ash_kecha_wacha/build.py [STEP ...]      default: every step, in order (--list: the steps)

Outputs (monsters/4u/ash_kecha_wacha/): romfs/ (converted RomFS = its assets package), gen/ash_kecha_wacha.bin (its data
  file, packed from the gen/*.sec sections, tools/portdata.py), tools/em065_01_manifest.json.
Inputs: dump/4u/romfs (4U em020.arc, em090.arc, em_data.arc, quest00 / 01.arc, the 4U gear arcs) and the GU RomFS / main of
  tools/paths.py (the .venv runs the dt step). Work files in dump/converted/em090/. One line per step on stdout, the
  step's own output in $BUILD_LOGS/<step>.log (tools/steps.py).
"""
import os, sys
MON = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(MON, '..', '..', '..', 'tools'))
from steps import DUMP, py, armor, weapon, weapon_sound, main

T = os.path.join(MON, 'tools')
ROMFS = os.path.join(MON, 'romfs')
NAME = 'ash_kecha_wacha'
# Kecha Z 426 / 427 (tools/gear_em065_01.py), --opaque-tint (notes/porting-guide.md, armor colour). Helm XFS (hair and
# face shown per hairstyle; no 4U source, porting guide): from its template's GU model (Kecha X 322 / 323), as Berserk
# Tetsucabra's. --alpha-test-4u: a material without an exact Capcom pair keeps 4U's alpha test.
ARMOR = (426, 427)
XFS_FROM = {426: 322, 427: 323}
# class, 4U arc prefix, models, sound sets (tools/gear_weapons_em065_01.py): the model arcs of its lines; a sound set
# only where the 4U arc holds its own (the others use GU's arc of that set)
WEAPONS = (('00', 'two', ('103',), ()), ('03', 'lan', ('089',), ()), ('06', 'lbg', ('055',), ()),
           ('07', 'swo', ('086',), ()), ('08', 'axe', ('083',), ()), ('13', 'rod', ('019',), ('019',)))


def armors():
    for n in ARMOR:
        yield from armor(ROMFS, (n,), '--opaque-tint', '--xfs-from', XFS_FROM[n], '--alpha-test-4u')


def weapons():
    for c, pf, ms, ss in WEAPONS:
        for m in ms:
            yield weapon(ROMFS, int(c), pf + m, m, '--alpha-test-4u', '--anim-4u', '--shield-bone0')
        for m in ss:
            yield weapon_sound(ROMFS, int(c), pf + m, m)


def dt():     # dtbase / dttune of 4U em090 and em020 on GU em065_00, GU's AI distance ranges kept: the arc step takes
    # GU's file with em090's value where the two 4U conversions differ (Emerald Congalala's dt)
    return [py('tools/dt_convert.py', 'build', em, 'em065_00',
               os.path.join(DUMP, 'converted', 'em090', 'dt_%s_gu_ranges' % em), '--keep-ranges', venv=True)
            for em in ('em090', 'em020')]


STEPS = [
    ('dt', 'dump/converted/em090/dt_em090_gu_ranges/ + dt_em020_gu_ranges/', dt),
    ('arc', 'monster arc (model, parts, dttune, carves, AI table, area data) + manifest + FILE',
     lambda: [py(os.path.join(T, 'build_em065_01_arc.py'))]),
    ('name', 'TXTA monsterName (4U names, 5 languages)', lambda: [py(os.path.join(T, 'name_em065_01.py'))]),
    ('items', 'TBLA + TXTA (materials) + BUI4', lambda: [py(os.path.join(T, 'items_em065_01.py'))]),
    ('gear', 'armor records (Kecha Z)', lambda: [py(os.path.join(T, 'gear_em065_01.py'))]),
    ('armor', 'armor model arcs (Kecha Z)', armors),
    ('weapons', 'weapon model + sound arcs', weapons),
    ('gearw', 'weapon table records', lambda: [py(os.path.join(T, 'gear_weapons_em065_01.py'))]),
    ('notes', "Hunter's Notes entry (PROVISIONAL 142)", lambda: [py(os.path.join(T, 'notes_em065_01.py'), flags=('-B',))]),
    ('quest', '1071 village 10 + 11143 / 11144 / 11145 hub G1 (4U m01020, m10804, m10817, m10832) + QGAT',
     lambda: [py(os.path.join(T, 'build_em065_01_quest.py'), flags=('-I', '-B'))]),
    ('batch', '11167 11174 (4U m60238 m62202; the 4U quest batch, shared/4u/quests/quests.toml owner)',
     lambda: [py('shared/4u/quests/tools/build_quests4u.py', '--package', 'ash_kecha_wacha')]),
    ('pack', 'gen/*.sec -> gen/ash_kecha_wacha.bin', lambda: [py('tools/portdata.py', 'pack', NAME)]),
]

if __name__ == '__main__':
    main(NAME, STEPS)
