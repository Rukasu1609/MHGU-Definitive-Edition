"""build.py : rebuild the palico package from the dumps (game data: the outputs are gitignored, never published).

  python3 shared/palico/build.py [STEP ...]      default: every step, in order (--list: the steps)

Outputs: the data files shared/palico/gen/palico.bin (the scraps the ported weapons give, tools/items_palico.py),
shared/palico/gen/forge4u.bin (the create rows of ported weapons 4U also forges outright, tools/forge_4u.py) and
shared/palico/gen/palico_gear.bin (4U's Palico sets and weapons, tools/gear_palico.py), shipped in core; the models
of those sets and weapons, shared/palico/romfs/nativeNX/arc/otomo/mod/<model>/{h,b,w}.arc (tools/palico4u2gu.py).
Inputs: dump/exefs_v11 and dump/gear_src/palico (4U), the GU RomFS of tools/paths.py. One line per step on stdout, the
step's own output in $BUILD_LOGS/<step>.log (tools/steps.py).
"""
import os, sys
PKG = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(PKG, '..', '..', 'tools'))
from steps import GS, py, main

MODELS = (63, 92, 94)      # the 4U models of tools/gear_palico.py's sets (head, body and weapon share the number)


def models():
    for n in MODELS:
        out = os.path.join(PKG, 'romfs', 'nativeNX', 'arc', 'otomo', 'mod', '%03d' % n)
        os.makedirs(out, exist_ok=True)
        for part, gu in (('helm', 'h'), ('body', 'b'), ('we', 'w')):
            src = os.path.join(GS, 'palico', '4u', 'data', 'o_%s%03d.arc' % (part, n))
            yield py('tools/palico4u2gu.py', 'convert', src, os.path.join(out, gu + '.arc'),
                     os.path.join(GS, 'armor', 'out', 'mrl_index.pkl'))


STEPS = [
    ('items', 'TBLA + TXTA: Monoblos Scrap+ and the scrap families (palico)',
     lambda: [py(os.path.join(PKG, 'tools', 'items_palico.py'))]),
    ('forge', 'TBLA: the 4U forge rows of ported weapons reached by upgrading only (forge4u)',
     lambda: [py(os.path.join(PKG, 'tools', 'forge_4u.py'))]),
    ('gear', 'TBLA + TXTA: 4U\'s Palico sets and weapons (palico_gear)',
     lambda: [py(os.path.join(PKG, 'tools', 'gear_palico.py'))]),
    ('models', 'romfs: the sets\' and weapons\' models (tools/palico4u2gu.py)', models),
    ('pack', 'gen/*.sec -> gen/palico.bin, gen/<entry>/*.sec -> gen/<entry>.bin (forge4u, palico_gear)',
     lambda: [py('tools/portdata.py', 'pack', n) for n in ('palico', 'forge4u', 'palico_gear')]),
]

if __name__ == '__main__':
    main('palico', STEPS)
