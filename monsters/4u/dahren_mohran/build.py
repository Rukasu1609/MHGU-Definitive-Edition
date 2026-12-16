"""build.py : rebuild every Dah'ren Mohran output from the dumps (game data: the outputs are gitignored, never published).

  python3 monsters/4u/dahren_mohran/build.py [STEP ...]      default: every step, in order (--list: the steps)

Outputs (monsters/4u/dahren_mohran/): romfs/ (converted RomFS = its assets package: the monster arc em092_00, its three
  theme streams, the armor model arcs, the quests), gen/dahren_mohran.bin (its data file, packed from the gen/*.sec
  sections, tools/portdata.py), tools/em092_00_manifest.json.
Inputs: dump/4u/romfs (4U em046.arc, em_data.arc, quest00 / 01.arc, the stage BGM, the 4U armor arcs), dump/4u/m06_unpacked
  and dump/4u/m19_unpacked (area colour files) and the GU RomFS / main of tools/paths.py (the .venv runs the dt step). Work
  files in dump/converted/em046/. One line per step on stdout, the step's own output in $BUILD_LOGS/<step>.log
  (tools/steps.py). Its map is maps/4u/great_desert (built by that package).
"""
import os, sys
MON = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(MON, '..', '..', '..', 'tools'))
from steps import DUMP, GS, py, weapon, weapon_sound, main

T = os.path.join(MON, 'tools')
ROMFS = os.path.join(MON, 'romfs')
NAME = 'dahren_mohran'
# its 4U armor (tools/gear_em092.py), --opaque-tint (notes/porting-guide.md, armor colour). Helm XFS (hair and face shown
# per hairstyle; no 4U source, porting guide): from its templates' GU models (GU Kushala Glare / Crest + S = 209 / 210,
# Kushala Glare / Snarl X = 362 / 363). --alpha-test-4u: a material without an exact Capcom pair keeps 4U's alpha test.
ARMOR = (191, 192, 55, 56, 342, 343)     # Gloaming / Dayspring, Yamato / Mutsu, Grand Gloaming / Dayspring (B / G)
XFS_FROM = {191: 209, 192: 210, 55: 209, 56: 210, 342: 362, 343: 363}
# class, 4U arc prefix, models, sound sets (tools/gear_weapons_em092.py, which checks this table): the model arcs of its
# lines; a sound set per model whose 4U arc it converts (LS 051 / SA 049 hold the sets of 006 / 004: converted once)
WEAPONS = (('01', 'one', ('059', '066'), ('059', '066')), ('02', 'ham', ('013',), ('013',)),
           ('04', 'hbg', ('018',), ('018',)), ('07', 'swo', ('006', '051'), ('006',)),
           ('08', 'axe', ('004', '049'), ('004',)), ('09', 'gun', ('011',), ('011',)), ('10', 'bow', ('011',), ('011',)),
           ('14', 'gaxe', ('006',), ('006',)))


def armors():
    """steps.armor's calls, with 4U's three-digit source names: 4U pads the model number (pl_m_helm055.arc), steps.armor
    asks for pl_m_helm55.arc (no model below 100 ported before); the GU folder stays unpadded (player\\com\\m\\55)"""
    for s in 'mf':
        for n in ARMOR:
            for p in ('helm', 'arm', 'wst', 'leg', 'body'):
                out = os.path.join(ROMFS, 'nativeNX', 'arc', 'player', 'com', s, str(n))
                os.makedirs(out, exist_ok=True)
                yield py('tools/armor4u2gu.py', 'convert', os.path.join(GS, 'armor', '4u', 'data',
                                                                        'pl_%s_%s%03d.arc' % (s, p, n)),
                         os.path.join(out, p + '.arc'), os.path.join(GS, 'armor', 'out', 'mrl_index.pkl'),
                         '--opaque-tint', '--xfs-from', XFS_FROM[n], '--alpha-test-4u')


def weapons():
    for c, pf, ms, ss in WEAPONS:
        for m in ms:
            yield weapon(ROMFS, int(c), pf + m, m, '--alpha-test-4u', '--anim-4u', '--shield-bone0')
        for m in ss:
            yield weapon_sound(ROMFS, int(c), pf + m, m)


def dt():     # dtbase / dttune of 4U em046 on GU Lao-Shan Lung em012_00 (tools/dt_convert.py, needs unicorn: the .venv)
    return [py('tools/dt_convert.py', 'build', 'em046', 'em012_00', os.path.join(DUMP, 'converted', 'em046', 'dt_em046'),
               '--sensor', venv=True)]


STEPS = [
    ('dt', 'dump/converted/em046/dt_em046/', dt),
    ('bgm', 'three 4U themes -> opus + dump/converted/em046/bgm_em092.stqr', lambda: [py(os.path.join(T, 'bgm_em092.py'))]),
    ('arc', 'monster arc (model, motions, AI, effects, sound, data, carves, walk collision) + manifest + FILE',
     lambda: [py(os.path.join(T, 'build_em092_arc.py'))]),
    ('name', 'TXTA monsterName (4U names, 5 languages)', lambda: [py(os.path.join(T, 'name_em092.py'))]),
    ('items', 'TBLA + TXTA (16 materials, 2 scraps) + categories + BUI1 / BUI2 / BUI4', lambda: [py(os.path.join(T, 'items_em092.py'))]),
    ('gear', 'armor records (4 series pairs)', lambda: [py(os.path.join(T, 'gear_em092.py'))]),
    ('armor', 'armor model arcs', armors),
    ('weapons', 'weapon model + sound arcs', weapons),
    ('gearw', 'weapon table records (11 lines, 39 weapons)', lambda: [py(os.path.join(T, 'gear_weapons_em092.py'))]),
    ('notes', "Hunter's Notes entry (145)", lambda: [py(os.path.join(T, 'notes_em092.py'), flags=('-B',))]),
    ('quest', '8 quests: village 648 / 649 / 1072, hub 10345 / 10676 / 10677, hub G4 events 11150 / 11151 + QGAT '
              '(the events from $EXTDATA_4U, else dump/4u/extdata_4u)',
     lambda: [py(os.path.join(T, 'build_em092_quest.py'), flags=('-I', '-B'))]),
    ('walksec', 'WALK: 4U walk triangles for the back (em092_walk.c)', lambda: [py(os.path.join(T, 'walk_em092.py'))]),
    ('rope', "romfs mhgu_de/em092_rope.lmt + .psl: 4U's four hunter rope motions and their GU dust (em092_rope.c)",
     lambda: [py(os.path.join(T, 'rope_em092.py'))]),
    ('deck', "romfs mhgu_de/em092_deck.lmt + .psl: 4U's four hunter deck-reaction motions (co_0 100 / 101 / 102 / "
             "105) and their GU fall dust (em092_deck.c)", lambda: [py(os.path.join(T, 'deck_em092.py'))]),
    ('ropeline', "romfs mhgu_de/em092_rope_line.mod + .mrl + .tex: 4U's rope line, qe000_000 mesh 34 alone "
                 "(em092_ropeline.c)", lambda: [py(os.path.join(T, 'ropeline_em092.py'))]),
    ('pack', 'gen/*.sec -> gen/dahren_mohran.bin', lambda: [py('tools/portdata.py', 'pack', NAME)]),
]

if __name__ == '__main__':
    main(NAME, STEPS)
