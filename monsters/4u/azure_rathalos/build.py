"""build.py : rebuild every Azure Rathalos output from the dumps (game data: the outputs are gitignored, never
published).

  python3 monsters/4u/azure_rathalos/build.py [STEP ...]      default: every step, in order (--list: the steps)

Outputs (monsters/4u/azure_rathalos/): romfs/ (converted RomFS = its assets package), gen/azure_rathalos.bin (its data
  file, packed from the gen/*.sec sections, tools/portdata.py), tools/em002_01_manifest.json.
Inputs: dump/4u/romfs (4U em002.arc, em004.arc, em_data.arc) and the GU RomFS / main of tools/paths.py (the .venv runs the
  dt step). Work files in dump/converted/em004/. One line per step on stdout, the step's own output in
  $BUILD_LOGS/<step>.log (tools/steps.py).
"""
import os, sys
MON = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(MON, '..', '..', '..', 'tools'))
from steps import DUMP, py, armor, weapon, weapon_sound, main

T = os.path.join(MON, 'tools')
ROMFS = os.path.join(MON, 'romfs')
# Rath Soul 173 / 174, Rath Soul Z 388 / 389 (tools/gear_em002_01.py); --opaque-tint: the 4U dye reaches every piece;
# --alpha-test-4u: a material without an exact Capcom pair keeps 4U's alpha test (Red Khezu's test 1,
# tools/armor4u2gu.py gu_w7 notes). Helm XFS (hair and face shown per hairstyle; no 4U source, porting guide): each from
# its template's GU model (Rathalos S 41 / 42, Rathalos X 386 / 387), as Pink Rathian's
ARMOR = (173, 174, 388, 389)
XFS_FROM = {173: 41, 174: 42, 388: 386, 389: 387}


def armors():
    for n in ARMOR:
        yield from armor(ROMFS, (n,), '--opaque-tint', '--xfs-from', XFS_FROM[n], '--alpha-test-4u')
# class, 4U arc prefix, models, sound sets (tools/gear_weapons_em002_01.py): every model arc of the line, each with its
# own sound set but CB 038, whose 4U arc holds set 002 (SRQR_MODEL: GU's w14/snd/002.arc, nothing converted)
WEAPONS = (('00', 'two', ('046', '048'), ('046', '048')), ('02', 'ham', ('043',), ('043',)),
           ('03', 'lan', ('044',), ('044',)),
           ('06', 'lbg', ('027',), ('027',)), ('08', 'axe', ('039',), ('039',)), ('14', 'gaxe', ('038',), ()))


def weapons():
    for c, pf, ms, ss in WEAPONS:
        for m in ms:
            yield weapon(ROMFS, int(c), pf + m, m, '--alpha-test-4u', '--anim-4u', '--shield-bone0')
        for m in ss:
            yield weapon_sound(ROMFS, int(c), pf + m, m)


def dt():     # dtbase / dttune of 4U em004 and em002 on GU em002_00: the arc step takes GU's file with em004's value
    # where the two 4U conversions differ (Tigerstripe's rule). The AI distance ranges are converted too (no
    # --keep-ranges): GU keeps them per variant as 4U's (Pink Rathian's finding on the same class, C: GU em001_00 = 4U
    # em001's rows), and dt_merge asserts that GU retuned no byte where em002 and em004 differ
    return [py('tools/dt_convert.py', 'build', em, 'em002_00', os.path.join(DUMP, 'converted', 'em004', 'dt_' + em),
               venv=True)
            for em in ('em004', 'em002')]


STEPS = [
    ('dt', 'dump/converted/em004/dt_em004/ + dt_em002/', dt),
    ('arc', 'monster arc (look, tuning, carves, bank-4 motion, shell families) + manifest + FILE',
     lambda: [py(os.path.join(T, 'build_em002_01_arc.py'))]),
    ('name', 'TXTA monsterName (4U names, 5 languages)', lambda: [py(os.path.join(T, 'name_em002_01.py'))]),
    ('items', 'TBLA + TXTA (materials) + BUI2 / BUI4', lambda: [py(os.path.join(T, 'items_em002_01.py'))]),
    ('gear', 'armor records (Rath Soul + Rath Soul Z)', lambda: [py(os.path.join(T, 'gear_em002_01.py'))]),
    ('armor', 'armor model arcs (40)', armors),
    ('weapons', 'weapon model + sound arcs', weapons),
    ('gearw', 'weapon table records', lambda: [py(os.path.join(T, 'gear_weapons_em002_01.py'))]),
    ('notes', "Hunter's Notes entry 139", lambda: [py(os.path.join(T, 'notes_em002_01.py'), flags=('-B',))]),
    ('quest', '1069 / 1070 village + 10796..10799 / 10679 hub 7 + 11396 / 11397 hub G3 + 11398 G4 board (4U m00904, '
              'm00912, m10602, m10609, m10613, m10617, m10905, m10917, m11012, m10724) + QGAT',
     lambda: [py(os.path.join(T, 'build_em002_01_quest.py'), flags=('-I', '-B'))]),
    ('batch', '10568 (4U m60101; the 4U quest batch, shared/4u/quests/quests.toml owner)',
     lambda: [py('shared/4u/quests/tools/build_quests4u.py', '--package', 'azure_rathalos')]),
    ('pack', 'gen/*.sec -> gen/azure_rathalos.bin', lambda: [py('tools/portdata.py', 'pack', 'azure_rathalos')]),
]

if __name__ == '__main__':
    main('azure_rathalos', STEPS)
