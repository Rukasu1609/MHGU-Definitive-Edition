"""build.py : rebuild every Purple Gypceros output from the dumps (game data: the outputs are gitignored, never published).

  python3 monsters/4u/purple_gypceros/build.py [STEP ...]      default: every step, in order (--list: the steps)

Outputs (monsters/4u/purple_gypceros/): romfs/ (converted RomFS = its assets package), gen/purple_gypceros.bin (its data
  file, packed from the gen/*.sec sections, tools/portdata.py), tools/em009_01_manifest.json.
Inputs: dump/4u/romfs (4U em009.arc, em010.arc, em_data.arc, quest00 / 01.arc) and the GU RomFS / main of tools/paths.py
  (the .venv runs the dt step). Work files in dump/converted/em010/. One line per step on stdout, the step's own output
  in $BUILD_LOGS/<step>.log (tools/steps.py).
"""
import os, sys
MON = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(MON, '..', '..', '..', 'tools'))
from steps import DUMP, py, armor, weapon, weapon_sound, main

T = os.path.join(MON, 'tools')
ROMFS = os.path.join(MON, 'romfs')
# Gypceros U 145 / 146, Gypceros Z 414 / 415 (tools/gear_em009_01.py); --opaque-tint: the 4U dye reaches every piece.
# Helm XFS (hair and face shown per hairstyle; no 4U source, porting guide): each from its
# template's GU model (Gypceros / Gypceros S 171 / 172, Gypceros X 412 / 413), as Blue Yian Kut-Ku's
# --alpha-test-4u (2026-11-30): a material without an exact Capcom pair keeps 4U's alpha test (tools/armor4u2gu.py
# gu_w7 notes; Gypceros U's male Gunner body lost 89 % of its surface to a reference-128 template)
ARMOR = (145, 146, 414, 415)
XFS_FROM = {145: 171, 146: 172, 414: 412, 415: 413}


def armors():
    for n in ARMOR:
        yield from armor(ROMFS, (n,), '--opaque-tint', '--xfs-from', XFS_FROM[n], '--alpha-test-4u')
# class, 4U arc prefix, models, sound sets (tools/gear_weapons_em009_01.py): every model arc of the line, each with its
# own sound set
WEAPONS = (('01', 'one', ('032',), ('032',)), ('02', 'ham', ('040',), ('040',)), ('09', 'gun', ('029',), ('029',)),
           ('11', 'sou', ('050',), ('050',)))


def weapons():
    for c, pf, ms, ss in WEAPONS:
        for m in ms:
            yield weapon(ROMFS, int(c), pf + m, m, '--alpha-test-4u', '--anim-4u', '--shield-bone0')
        for m in ss:
            yield weapon_sound(ROMFS, int(c), pf + m, m)


def dt():     # dtbase / dttune of 4U em009 and em010 on GU em009_00, GU's AI distance ranges kept: the arc step takes
    # GU's file with em010's value where the two 4U conversions differ (Tigerstripe's rule)
    return [py('tools/dt_convert.py', 'build', em, 'em009_00',
               os.path.join(DUMP, 'converted', 'em010', 'dt_%s_gu_ranges' % em), '--keep-ranges', venv=True)
            for em in ('em010', 'em009')]


STEPS = [
    ('dt', 'dump/converted/em010/dt_em010_gu_ranges/ + dt_em009_gu_ranges/', dt),
    ('arc', 'monster arc (carves, motions, effects) + manifest + FILE',
     lambda: [py(os.path.join(T, 'build_em009_01_arc.py'))]),
    ('name', 'TXTA monsterName (4U names, 5 languages)', lambda: [py(os.path.join(T, 'name_em009_01.py'))]),
    ('items', 'TBLA + TXTA (materials) + BUI2 / BUI4', lambda: [py(os.path.join(T, 'items_em009_01.py'))]),
    ('gear', 'armor records (Gypceros U + Gypceros Z)', lambda: [py(os.path.join(T, 'gear_em009_01.py'))]),
    ('armor', 'armor model arcs (40)', armors),
    ('weapons', 'weapon model + sound arcs', weapons),
    ('gearw', 'weapon table records', lambda: [py(os.path.join(T, 'gear_weapons_em009_01.py'))]),
    ('notes', "Hunter's Notes entry 137", lambda: [py(os.path.join(T, 'notes_em009_01.py'), flags=('-B',))]),
    ('quest', '738 village 7 + 10451 hub 4 + 11142 hub G1 (4U m00708, m10408, m10812) + QGAT',
     lambda: [py(os.path.join(T, 'build_em009_01_quest.py'), flags=('-I', '-B'))]),
    ('batch', '11299 (4U m60219; the 4U quest batch, shared/4u/quests/quests.toml owner)',
     lambda: [py('shared/4u/quests/tools/build_quests4u.py', '--package', 'purple_gypceros')]),
    ('pack', 'gen/*.sec -> gen/purple_gypceros.bin', lambda: [py('tools/portdata.py', 'pack', 'purple_gypceros')]),
]

if __name__ == '__main__':
    main('purple_gypceros', STEPS)
