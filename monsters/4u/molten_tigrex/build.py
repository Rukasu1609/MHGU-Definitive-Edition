"""build.py : rebuild every Molten Tigrex output from the dumps (game data: the outputs are gitignored, never published).

  python3 monsters/4u/molten_tigrex/build.py [STEP ...]      default: every step, in order (--list: the steps)

Outputs (monsters/4u/molten_tigrex/): romfs/ (converted RomFS = its assets package), gen/molten_tigrex.bin (its data file,
  packed from the gen/*.sec sections, tools/portdata.py), tools/em032_02_manifest.json.
Inputs: dump/4u/romfs (4U em011.arc, em080.arc, em_data.arc, quest00 / 01.arc, the 4U gear arcs) and the GU RomFS / main
  of tools/paths.py (the .venv runs the dt step). Work files in dump/converted/em080/. One line per step on stdout, the
  step's own output in $BUILD_LOGS/<step>.log (tools/steps.py).
"""
import os, sys
MON = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(MON, '..', '..', '..', 'tools'))
from steps import DUMP, GS, py, weapon, weapon_sound, main

T = os.path.join(MON, 'tools')
ROMFS = os.path.join(MON, 'romfs')
NAME = 'molten_tigrex'
# Excello (HR) / Excello Z (G), Blademaster / Gunner: his 4U armor models (tools/gear_em032_02.py); --opaque-tint: the
# 4U dye reaches every piece (prompt point 40). XFS_FROM: helm XFS (hair and face shown per hairstyle; no 4U source,
# porting guide) from each template's GU model (tools/gear_em032_02.py asserts them)
ARMOR = (5, 6, 442, 443)
# GU Tigrex S 480 / 481 -> 84 / 85, Tigrex X 972 / 973 -> 338 / 339
XFS_FROM = {5: 84, 6: 85, 442: 338, 443: 339}


def armors():
    """steps.armor's calls with 4U's three-digit source names (4U pads the model number, pl_m_helm086.arc; the GU
    folder stays unpadded, player\\com\\m\\86)"""
    for s in 'mf':
        for n in ARMOR:
            for p in ('helm', 'arm', 'wst', 'leg', 'body'):
                out = os.path.join(ROMFS, 'nativeNX', 'arc', 'player', 'com', s, str(n))
                os.makedirs(out, exist_ok=True)
                yield py('tools/armor4u2gu.py', 'convert', os.path.join(GS, 'armor', '4u', 'data',
                                                                        'pl_%s_%s%03d.arc' % (s, p, n)),
                         os.path.join(out, p + '.arc'), os.path.join(GS, 'armor', 'out', 'mrl_index.pkl'),
                         '--opaque-tint', '--xfs-from', XFS_FROM[n], '--alpha-test-4u')


# class, 4U arc prefix, models, sound sets (tools/gear_weapons_em032_02.py check_pwl / sound_arcs): every 4U arc holds
# its own set, which GU lacks: converted; but LBG 057, whose set is GU's 065 (its SRQR_MODEL): GU's arc as it is. His
# GS 062, SnS 061, Lance 041, LS 021, SA 033 and GL 032 arcs are Brute Tigrex's package's (one path, one package);
# Hammer 026 / Bow 033 do not convert yet (their lines are left out)
WEAPONS = (('04', 'hbg', ('025',), ('025',)), ('06', 'lbg', ('057',), ()),
           ('11', 'sou', ('053',), ('053',)), ('12', 'hue', ('042',), ('042',)))


def weapons():
    for c, pf, ms, ss in WEAPONS:
        for m in ms:
            yield weapon(ROMFS, int(c), pf + m, m, '--alpha-test-4u', '--anim-4u', '--shield-bone0')
        for m in ss:
            yield weapon_sound(ROMFS, int(c), pf + m, m)


def dt():     # dtbase / dttune of 4U em080 and em011 on GU em032_00, GU's AI distance ranges kept: the arc step takes
    # GU's file with em080's value where the two 4U conversions differ (Tigerstripe's rule, Brute Tigrex's dt)
    return [py('tools/dt_convert.py', 'build', em, 'em032_00',
               os.path.join(DUMP, 'converted', 'em080', 'dt_%s_gu_ranges' % em), '--keep-ranges', venv=True)
            for em in ('em080', 'em011')]


STEPS = [
    ('dt', 'dump/converted/em080/dt_em080_gu_ranges/ + dt_em011_gu_ranges/', dt),
    ('arc', 'monster arc (model, glow layer, AI table, effects, shells, carves, area files) + manifest + FILE',
     lambda: [py(os.path.join(T, 'build_em032_02_arc.py'))]),
    ('name', 'TXTA name (4U names, 5 languages)', lambda: [py(os.path.join(T, 'name_em032_02.py'))]),
    ('items', 'TBLA + TXTA (materials) + BUI2 / BUI4', lambda: [py(os.path.join(T, 'items_em032_02.py'))]),
    ('gear', 'armor records (Excello + Excello Z)', lambda: [py(os.path.join(T, 'gear_em032_02.py'))]),
    ('armor', 'armor model arcs', armors),
    ('weapons', 'weapon model + sound arcs', weapons),
    ('gearw', 'weapon table records', lambda: [py(os.path.join(T, 'gear_weapons_em032_02.py'))]),
    ('notes', "Hunter's Notes entry 149", lambda: [py(os.path.join(T, 'notes_em032_02.py'), flags=('-B',))]),
    ('quest', '1080 village G + 10683 hub 7 + 11153 hub G1 + QGAT',
     lambda: [py(os.path.join(T, 'build_em032_02_quest.py'), flags=('-I', '-B'))]),
    ('pack', 'gen/*.sec -> gen/molten_tigrex.bin', lambda: [py('tools/portdata.py', 'pack', NAME)]),
]

if __name__ == '__main__':
    main(NAME, STEPS)
