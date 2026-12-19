"""ropeline_em092.py : the rope line of 4U's Great Desert pull-back (the band from the lying hunter to the ship's stern,
notes/plan.md "Ship fight" D) as a small model of its own, loaded by path by module/em092_ropeline.c.

  python3 monsters/4u/dahren_mohran/tools/ropeline_em092.py

In (C, the tenth rope search 2026-12-14): 4U core_quest.arc effect\\base\\qe\\qe000\\qe000_000 (+ .mrl, textures), the
model 4U's 0x3281c8 makes per hunter (path table 0xef5cd0[0]) and shows with mesh group 34 alone (+0x10c bit 2).
Mesh 34 = group 34: a cylinder of radius ~3.1 along z 0..1000, rigid format 0x82917009 (asserted below).
Out: monsters/4u/dahren_mohran/romfs/nativeNX/mhgu_de/em092_rope_line.mod + .mrl (GU loads a model's MRL by the model's
path), and its textures as mhgu_de/em092_rope_line_<k>.tex (the MRL names them there, never GU's own qe paths).
Only mesh 34 is converted (efl4u2gu.convert_effect_mod keep=), so GU needs no group mask. Colourless opaque meshes
get (127, 127, 127, 255) = 1.0, as Gogmazios' qe000_000 (efl4u2gu.SOLID_FILLS, test 2026-11-18).
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import efl4u2gu as E
import mod as modlib

SRC = 'effect\\base\\qe\\qe000\\qe000_000'
MESH = 34
OUT_DIR = os.path.join(ROOT, 'monsters', '4u', 'dahren_mohran', 'romfs', 'nativeNX', 'mhgu_de')
NAME = 'em092_rope_line'


def main():
    S = E.sources()
    mod4, mrl4 = S[(SRC, E.T['MOD'])], S[(SRC, E.T['MRL'])]
    m = modlib.parse(mod4)
    x = m['mesh_list'][MESH]
    assert x['group'] == MESH and x['fmt'] == 0x82917009, ('mesh 34', x['group'], hex(x['fmt']))
    base = m['offsets']['vb'] + x['streamOff'] + x['vertexStart'] * x['stride']
    import numpy as np
    v = np.frombuffer(mod4[base:base + x['numVertices'] * x['stride']], np.uint8).reshape(-1, x['stride'])
    pos = np.frombuffer(v[:, 0:12].tobytes(), '<f4').reshape(-1, 3)
    lo, hi = pos.min(0), pos.max(0)
    assert abs(lo[2]) < 0.5 and abs(hi[2] - 1000.0) < 0.5 and max(abs(lo[0]), hi[0], abs(lo[1]), hi[1]) < 4.0, (lo, hi)
    order = []
    def tex_map(p):
        if p not in order: order.append(p)
        return 'mhgu_de\\%s_%d' % (NAME, order.index(p))
    gmod, gmrl, tex_paths = E.convert_model(SRC, mod4, mrl4, solid_fill=E.SOLID_FILLS[SRC], keep={MESH},
                                            tex_map=tex_map)
    g = modlib.parse(gmod)
    assert g['meshes'] == 1 and g['mesh_list'][0]['group'] == MESH, g['meshes']
    os.makedirs(OUT_DIR, exist_ok=True)
    open(os.path.join(OUT_DIR, NAME + '.mod'), 'wb').write(gmod)
    open(os.path.join(OUT_DIR, NAME + '.mrl'), 'wb').write(gmrl)
    for k, p in enumerate(tex_paths):
        assert tex_map(p).endswith('_%d' % k)
        open(os.path.join(OUT_DIR, '%s_%d.tex' % (NAME, k)), 'wb').write(E.convert_tex(S[(p, E.T['TEX'])], p))
    print('%s.mod: mesh %d alone (%d vertices, material %s), z %.0f..%.0f, radius %.2f; %d bytes; .mrl %d bytes; '
          '%d textures' % (NAME, MESH, x['numVertices'], m['material_names'][x['material']], lo[2], hi[2],
                            float(max(hi[0], hi[1])), len(gmod), len(gmrl), len(tex_paths)))


if __name__ == '__main__':
    main()
