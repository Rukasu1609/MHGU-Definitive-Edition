"""build.py : rebuild the palico package from the dumps (game data: the outputs are gitignored, never published).

  python3 shared/4u/palico/build.py [STEP ...]      default: every step, in order (--list: the steps)

Outputs: the data files shared/4u/palico/gen/palico.bin (the scraps the ported weapons give, tools/items_palico.py),
shared/4u/palico/gen/forge4u.bin (the create rows of ported weapons 4U also forges outright, tools/forge_4u.py) and
shared/4u/palico/gen/palico_gear.bin (4U's Palico sets and weapons, tools/gear_palico.py), shipped in core; the models
of those sets and weapons, shared/4u/palico/romfs/nativeNX/arc/otomo/mod/<model>/{h,b,w}.arc, and the weapons' sounds,
.../otomo/wp_se/<model>.arc (tools/palico4u2gu.py).
Inputs: dump/4u/exefs_v11 and dump/gear_src/palico (4U), the GU RomFS of tools/paths.py. One line per step on stdout, the
step's own output in $BUILD_LOGS/<step>.log (tools/steps.py).
"""
import os, sys
PKG = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(PKG, '..', '..', '..', 'tools'))
from steps import GS, py, main

MODELS = (63, 92, 94)      # the 4U models of tools/gear_palico.py's sets (head, body and weapon share the number)
# weapon model (= its sound bank) -> GU bank of its pair weapon (tools/gear_palico.py PAIRS), the template of its
# sounds: F Akantor Sword (X) 019, F Diablos Hammer (X) 009. 063 replaces GU's placeholder wp_se/063 (no GU weapon
# plays it).
SOUNDS = {63: 19, 92: 9, 94: 19}


def models():
    for n in MODELS:
        out = os.path.join(PKG, 'romfs', 'nativeNX', 'arc', 'otomo', 'mod', '%03d' % n)
        os.makedirs(out, exist_ok=True)
        for part, gu in (('helm', 'h'), ('body', 'b'), ('we', 'w')):
            src = os.path.join(GS, 'palico', '4u', 'data', 'o_%s%03d.arc' % (part, n))
            yield py('tools/palico4u2gu.py', 'convert', src, os.path.join(out, gu + '.arc'),
                     os.path.join(GS, 'armor', 'out', 'mrl_index.pkl'))


def sounds():
    out = os.path.join(PKG, 'romfs', 'nativeNX', 'arc', 'otomo', 'wp_se')
    os.makedirs(out, exist_ok=True)
    for n, t in SOUNDS.items():
        yield py('tools/palico4u2gu.py', 'sound', os.path.join(GS, 'palico', '4u', 'data', 'o_we%03d.arc' % n),
                 os.path.join(out, '%03d.arc' % n), str(t))


STEPS = [
    ('items', 'TBLA + TXTA: Monoblos Scrap+ and the scrap families (palico)',
     lambda: [py(os.path.join(PKG, 'tools', 'items_palico.py'))]),
    ('forge', 'TBLA: the 4U forge rows of ported weapons reached by upgrading only (forge4u)',
     lambda: [py(os.path.join(PKG, 'tools', 'forge_4u.py'))]),
    ('gear', 'TBLA + TXTA: 4U\'s Palico sets and weapons (palico_gear)',
     lambda: [py(os.path.join(PKG, 'tools', 'gear_palico.py'))]),
    ('models', 'romfs: the sets\' and weapons\' models (tools/palico4u2gu.py)', models),
    ('sounds', 'romfs: the weapons\' sounds (tools/palico4u2gu.py sound)', sounds),
    ('pack', 'gen/*.sec -> gen/palico.bin, gen/<entry>/*.sec -> gen/<entry>.bin (forge4u, palico_gear)',
     lambda: [py('tools/portdata.py', 'pack', n) for n in ('palico', 'forge4u', 'palico_gear')]),
]

if __name__ == '__main__':
    main('palico', STEPS)
