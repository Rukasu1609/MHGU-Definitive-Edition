"""build.py : rebuild every Pink Rathian output from the dumps (game data: the outputs are gitignored, never published).

  python3 monsters/4u/pink_rathian/build.py [STEP ...]      default: every step, in order (--list: the steps)

Outputs (monsters/4u/pink_rathian/): romfs/ (converted RomFS = its assets package), gen/pink_rathian.bin (its data
  file, packed from the gen/*.sec sections, tools/portdata.py), tools/em001_01_manifest.json.
Inputs: dump/4u/romfs (4U em001.arc, em003.arc, em_data.arc) and the GU RomFS / main of tools/paths.py (the .venv runs the
  dt step). Work files in dump/converted/em003/. One line per step on stdout, the step's own output in
  $BUILD_LOGS/<step>.log (tools/steps.py).
"""
import os, sys
MON = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(MON, '..', '..', '..', 'tools'))
from steps import DUMP, py, armor, weapon, weapon_sound, main

T = os.path.join(MON, 'tools')
ROMFS = os.path.join(MON, 'romfs')
# Rath Heart 175 / 176, Rath Heart Z 382 / 383 (tools/gear_em001_01.py); --opaque-tint: the 4U dye reaches every piece;
# --alpha-test-4u: a material without an exact Capcom pair keeps 4U's alpha test (Red Khezu's test 1,
# tools/armor4u2gu.py gu_w7 notes). Helm XFS (hair and face shown per hairstyle; no 4U source, porting guide): each from
# its template's GU model (Rathian S 35 / 36, Rathian X 380 / 381), as Red Khezu's
ARMOR = (175, 176, 382, 383)
XFS_FROM = {175: 35, 176: 36, 382: 380, 383: 381}


def armors():
    for n in ARMOR:
        yield from armor(ROMFS, (n,), '--opaque-tint', '--xfs-from', XFS_FROM[n], '--alpha-test-4u')
# class, 4U arc prefix, models, sound sets (tools/gear_weapons_em001_01.py): every model arc of the line, each with its
# own sound set but HBG 057 / CB 003, whose 4U sets GU already ships under their numbers (GU_SOUNDS: nothing converted)
WEAPONS = (('00', 'two', ('049', '110'), ('049', '110')), ('01', 'one', ('036',), ('036',)),
           ('04', 'hbg', ('057',), ()), ('07', 'swo', ('040',), ('040',)), ('10', 'bow', ('040',), ('040',)),
           ('14', 'gaxe', ('003',), ()))


def weapons():
    for c, pf, ms, ss in WEAPONS:
        for m in ms:
            yield weapon(ROMFS, int(c), pf + m, m, '--alpha-test-4u', '--anim-4u', '--shield-bone0')
        for m in ss:
            yield weapon_sound(ROMFS, int(c), pf + m, m)


def dt():     # dtbase / dttune of 4U em003 and em001 on GU em001_00: the arc step takes GU's file with em003's value
    # where the two 4U conversions differ (Tigerstripe's rule). The AI distance ranges are converted too (no
    # --keep-ranges): GU keeps them per variant as 4U's (C: GU em001_00 = 4U em001's rows and em001_02 = 4U em005's,
    # the same table em001_00_cmdtbl reading them), and 4U em003's rows differ from em001's
    return [py('tools/dt_convert.py', 'build', em, 'em001_00', os.path.join(DUMP, 'converted', 'em003', 'dt_' + em),
               venv=True)
            for em in ('em003', 'em001')]


STEPS = [
    ('dt', 'dump/converted/em003/dt_em003/ + dt_em001/', dt),
    ('arc', 'monster arc (look, tuning, carves, bank-4 motions) + manifest + FILE',
     lambda: [py(os.path.join(T, 'build_em001_01_arc.py'))]),
    ('name', 'TXTA monsterName (4U names, 5 languages)', lambda: [py(os.path.join(T, 'name_em001_01.py'))]),
    ('items', 'TBLA + TXTA (materials) + BUI2 / BUI4', lambda: [py(os.path.join(T, 'items_em001_01.py'))]),
    ('gear', 'armor records (Rath Heart + Rath Heart Z)', lambda: [py(os.path.join(T, 'gear_em001_01.py'))]),
    ('armor', 'armor model arcs (40)', armors),
    ('weapons', 'weapon model + sound arcs', weapons),
    ('gearw', 'weapon table records', lambda: [py(os.path.join(T, 'gear_weapons_em001_01.py'))]),
    ('notes', "Hunter's Notes entry 138", lambda: [py(os.path.join(T, 'notes_em001_01.py'), flags=('-B',))]),
    ('quest', '843 village + 10552 / 10553 hub + 11260 hub G2 + 11395 hub G3 + 10678 hub 7 (4U m00812, m10501, '
              'm10512, m10833, m10915, m10723) + QGAT', lambda: [py(os.path.join(T, 'build_em001_01_quest.py'), flags=('-I', '-B'))]),
    ('batch', '11288 (4U m60202; the 4U quest batch, shared/4u/quests/quests.toml owner)',
     lambda: [py('shared/4u/quests/tools/build_quests4u.py', '--package', 'pink_rathian')]),
    ('pack', 'gen/*.sec -> gen/pink_rathian.bin', lambda: [py('tools/portdata.py', 'pack', 'pink_rathian')]),
]

if __name__ == '__main__':
    main('pink_rathian', STEPS)
