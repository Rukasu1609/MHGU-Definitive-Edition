"""build.py : rebuild every Brute Tigrex output from the dumps (game data: the outputs are gitignored, never published).

  python3 monsters/4u/brute_tigrex/build.py [STEP ...]      default: every step, in order (--list: the steps)

Outputs (monsters/4u/brute_tigrex/): romfs/ (converted RomFS = its assets package), gen/brute_tigrex.bin (its data file,
  packed from the gen/*.sec sections, tools/portdata.py), tools/em032_01_manifest.json.
Inputs: dump/4u/romfs (4U em011.arc, em012.arc, em_data.arc, quest00 / 01.arc) and the GU RomFS / main of tools/paths.py
  (the .venv runs the dt step). Work files in dump/converted/em012/. One line per step on stdout, the step's own output
  in $BUILD_LOGS/<step>.log (tools/steps.py).
"""
import os, sys
MON = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(MON, '..', '..', '..', 'tools'))
from steps import DUMP, GS, py, weapon, weapon_sound, main

T = os.path.join(MON, 'tools')
ROMFS = os.path.join(MON, 'romfs')
# Tigrex U 86 / 87, Tigrex Z 440 / 441 (tools/gear_em032_01.py): his 4U armor models; --opaque-tint: the 4U dye reaches
# every piece (prompt point 40)
ARMOR = (86, 87, 440, 441)
# helm XFS (hair and face shown per hairstyle; no 4U source, porting guide): each from its template's GU model
# (GU Tigrex S 480 / 481 -> 84 / 85, Tigrex X 972 / 973 -> 338 / 339; gear_em032_01.py asserts them)
XFS_FROM = {86: 84, 87: 85, 440: 338, 441: 339}


def armors():
    """steps.armor's calls with 4U's three-digit source names (Dahren Mohran's armors(): 4U pads the model number,
    pl_m_helm086.arc; the GU folder stays unpadded, player\\com\\m\\86)"""
    for s in 'mf':
        for n in ARMOR:
            for p in ('helm', 'arm', 'wst', 'leg', 'body'):
                out = os.path.join(ROMFS, 'nativeNX', 'arc', 'player', 'com', s, str(n))
                os.makedirs(out, exist_ok=True)
                yield py('tools/armor4u2gu.py', 'convert', os.path.join(GS, 'armor', '4u', 'data',
                                                                        'pl_%s_%s%03d.arc' % (s, p, n)),
                         os.path.join(out, p + '.arc'), os.path.join(GS, 'armor', 'out', 'mrl_index.pkl'),
                         '--opaque-tint', '--xfs-from', XFS_FROM[n], '--alpha-test-4u')


# class, 4U arc prefix, models, sound sets (tools/gear_weapons_em032_01.py check_pwl / sound_arcs): every 4U arc holds
# its own set, which GU lacks: converted; but SA 003, whose set GU ships unused (its SRQR_MODEL): GU's arc as it is
WEAPONS = (('00', 'two', ('035', '062'), ('035', '062')), ('01', 'one', ('038', '061'), ('038', '061')),
           ('02', 'ham', ('030',), ('030',)), ('03', 'lan', ('042', '041'), ('042', '041')),
           ('04', 'hbg', ('016',), ('016',)), ('07', 'swo', ('038', '021'), ('038', '021')),
           ('08', 'axe', ('003', '033'), ('033',)), ('09', 'gun', ('047', '032'), ('047', '032')),
           ('10', 'bow', ('043',), ('043',)), ('11', 'sou', ('051',), ('051',)),
           ('12', 'hue', ('017',), ('017',)))


def weapons():
    for c, pf, ms, ss in WEAPONS:
        for m in ms:
            yield weapon(ROMFS, int(c), pf + m, m, '--alpha-test-4u', '--anim-4u', '--shield-bone0')
        for m in ss:
            yield weapon_sound(ROMFS, int(c), pf + m, m)


def dt():     # dtbase / dttune of 4U em011 and em012 on GU em032_00, GU's AI distance ranges kept: the arc step takes
    # GU's file with em012's value where the two 4U conversions differ (Tigerstripe's rule)
    return [py('tools/dt_convert.py', 'build', em, 'em032_00',
               os.path.join(DUMP, 'converted', 'em012', 'dt_%s_gu_ranges' % em), '--keep-ranges', venv=True)
            for em in ('em012', 'em011')]


STEPS = [
    ('dt', 'dump/converted/em012/dt_em012_gu_ranges/ + dt_em011_gu_ranges/', dt),
    ('arc', 'monster arc (model, carves, effects, area files) + manifest + FILE',
     lambda: [py(os.path.join(T, 'build_em032_01_arc.py'))]),
    ('name', 'TXTA name (4U names, 5 languages)', lambda: [py(os.path.join(T, 'name_em032_01.py'))]),
    ('items', 'TBLA + TXTA (materials) + BUI2 / BUI4', lambda: [py(os.path.join(T, 'items_em032_01.py'))]),
    ('gear', 'armor records (Tigrex U + Tigrex Z)', lambda: [py(os.path.join(T, 'gear_em032_01.py'))]),
    ('armor', 'armor model arcs', armors),
    ('weapons', 'weapon model + sound arcs', weapons),
    ('gearw', 'weapon table records', lambda: [py(os.path.join(T, 'gear_weapons_em032_01.py'))]),
    ('notes', "Hunter's Notes entry 148", lambda: [py(os.path.join(T, 'notes_em032_01.py'), flags=('-B',))]),
    ('quest', '651 village + 1077..1079 village + 10680..10682 hub + 11152 hub G4 + QGAT',
     lambda: [py(os.path.join(T, 'build_em032_01_quest.py'), flags=('-I', '-B'))]),
    ('pack', 'gen/*.sec -> gen/brute_tigrex.bin', lambda: [py('tools/portdata.py', 'pack', 'brute_tigrex')]),
]

if __name__ == '__main__':
    main('brute_tigrex', STEPS)
