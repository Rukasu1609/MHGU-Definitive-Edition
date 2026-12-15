"""walk_em092.py : 4U em046's walk strips as triangles -> data file section WALK of dahren_mohran, for the module's copy
of 4U's ground query on the back (monsters/4u/dahren_mohran/module/em092_walk.c dah_walk_strip_query, called from
Dalamadur's hunter ground / camera hooks, monsters/4u/dalamadur/module/dala_walk.c).

4U (C, 0x681e44 -> 0x681c84, dala_walk.c header): a hunter's ground on a walkable monster is the HIGHEST strip triangle
of its active walk set whose XZ projection holds him, inside a vertical window around his height; the strips are not
stage collision. Dah'ren's 17 walk sets (emd word 10) hold per joint several strip lists (the outcrops that stand or
not), so the walk SBC files are per (joint, variant): build_em092_arc.py walk() = 27 files, file index = the order
'for joint in sorted joints: for variant in order of first appearance'. This tool walks the sets in the same order, so
piece k here = walk file k = module k_joint[k] / k_set bit k (asserted against the module's tables below).

WALK: u32 n, n x {u16 piece (file index 0..26), u16 triangles, u32 offset}, then per piece triangles x 9 f32 (3
bone-local vertices of the piece's joint, the same vertices and strip winding as its SBC file, walk4u2gu.strip_tris).

  walk_em092.py          write the section (then build.py pack)
  walk_em092.py show     print the pieces only
"""
import os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import emdata4u as E  # noqa: E402
import portdata  # noqa: E402
import walk4u2gu as W  # noqa: E402

NAME = 'dahren_mohran'
EM4 = 'em046'
# module em092_walk.c k_joint / k_set (checked here: the module and this table must name the same pieces)
K_JOINT = [2, 4, 4, 4, 14, 14, 15, 15, 16, 18, 18, 19, 19, 20, 21, 100, 100, 100, 100, 100, 101, 101, 140, 141, 142,
           143, 144]
K_SET = [0x7d0c003, 0x7d0c005, 0x7d16b53, 0x7d16b55, 0x7d26a03, 0x7d26a05, 0x7d44153, 0x7d44155, 0x0000000,
         0x7d0c001, 0x0000008, 0x7e854a3, 0x7e854a5, 0x7e85403, 0x7e85405, 0x7e840a3, 0x7e840a5]


def pieces():
    """[(joint, strips)] in walk-file order + [set mask] (bit k = piece k), as build_em092_arc.py walk()"""
    sets = W.walk_sets(E.load_4u(EM4)['emd'])
    variants, set_pieces = {}, []
    for s in sets:
        per = {}
        for j, v in s:
            per.setdefault(j, []).append(v)
        keys = {}
        for j, strips in per.items():
            key = b''.join(v.tobytes() for v in strips) + struct.pack('<%dI' % len(strips), *[len(v) for v in strips])
            vs = variants.setdefault(j, [])
            if key not in [k for k, _ in vs]: vs.append((key, strips))
            keys[j] = [k for k, _ in vs].index(key)
        set_pieces.append(keys)
    order = [(j, n) for j in sorted(variants) for n in range(len(variants[j]))]
    out = [(j, variants[j][n][1]) for j, n in order]
    masks = [sum(1 << order.index((j, n)) for j, n in keys.items()) for keys in set_pieces]
    return out, masks


def section(P):
    sec = portdata.Section('WALK')
    sec.u32(len(P))
    off = 4 + 8 * len(P)
    body = b''
    for k, (j, strips) in enumerate(P):
        tris = []
        for S in strips:
            tt, _, _ = W.strip_tris(S)
            tris += [[float(x) for t in tt_ for x in S[t]] for tt_ in tt]
        sec.raw(struct.pack('<HHI', k, len(tris), off + len(body)))
        body += b''.join(struct.pack('<9f', *t) for t in tris)
    sec.raw(body)
    return sec


def main():
    P, masks = pieces()
    assert [j for j, _ in P] == K_JOINT, ('module k_joint differs', [j for j, _ in P])
    assert masks == K_SET, ('module k_set differs', [hex(m) for m in masks])
    for k, (j, strips) in enumerate(P):
        print('piece %2d joint %3d: %d strips, %d vertices' % (k, j, len(strips), sum(len(S) for S in strips)))
    if sys.argv[1:] == ['show']: return
    print('wrote', portdata.write_section(NAME, section(P)))


if __name__ == '__main__':
    main()
