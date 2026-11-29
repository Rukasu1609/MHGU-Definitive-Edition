"""waypoint.py : GU monster way points, stage\\_way_point\\mapNN\\mNNaMM (class rAIWayPoint, type 0x5f36b659 =
~crc32("rAIWayPoint") & 0x7fffffff; magic "WAY\\0", version 38).

  python tools/waypoint.py selftest     every GU way_point file -> parse -> build == the file

Layout (C = GU's writer 0xb56630, a virtual of rAIWayPoint, whose constructor 0xb56268 sets magic 0x594157 and
version 38; its stream helpers 0x8278e0 u16, 0x827998 u32, 0x827bbc f32, 0x8283a8 3 x f32, 0x827cd0 raw bytes, the
inline stores u8; S = what every GU file shows, 108 files / 766 nodes / 1621 links; G = meaning guessed):
  header  'WAY\\0', u32 38, u32 attr (0 in every file, C: obj+0x6c), then 7 counters (C): total = sum n1 + sum c +
          sum m, groups (sum of group sizes, 0), nodes, links, sum n1, sum c, sum m
  node    u16 id (0..n-1, S), 3 x f32 position, u16 n1, u16 n2 (links), n1 x u32 (always 1 x 0 but in 3 nodes:
          flags, G), u8 has-object (0 in every file; a nested object would follow, C: 0xb56a98), n2 links,
          u8 shape (0 in every file; 1 -> 16, 2 -> 80 raw bytes follow, C), u8 m + m x u32 (m 0 in every file)
  link    u16 target node id, u8 c + c x u32 (c 1, value 0 in every link, S), 3 x f32 (distance / 100, 0, 0: S,
          every link; G that it is the path cost); links come in both directions (S)
  tail    u8 3 (S; quadtree depth, G), 3 x f32 bbox max, 3 x f32 bbox min (C order: max first; S: the node
          positions' box grown to include the origin), 21 cells (C: written without a count) {u32 c, c x (u16 node
          id, u32 0)}: a depth-3 xz quadtree, nodes in the 16 leaves only (S: every file): leaf = 5 + 4 p + cx + 2 cz,
          p = px + 2 pz (the level-1 quadrant), (px, cx) / (pz, cz) the high / low bit of the node's column / row
          ix = floor(4 (x - min) / (max - min)) clamped to 0..3 (same for z); then u32 group count (0) + groups
"""
import os, struct, sys

MAGIC, VERSION, CELLS = b'WAY\0', 38, 21


def parse(d):
    """-> {'attr', 'nodes': [{'id', 'pos', 'l1', 'links': [(target, [u32], (f, f, f))], 'shape', 'raw', 'l2'}],
    'depth', 'bbox': (max, min), 'cells': [[(id, u32)]], 'groups': [[u32]]}"""
    o = [0]

    def rd(fmt):
        v = struct.unpack_from('<' + fmt, d, o[0]); o[0] += struct.calcsize('<' + fmt)
        return v if len(v) > 1 else v[0]
    assert d[:4] == MAGIC, d[:4]
    o[0] = 4
    assert rd('I') == VERSION
    attr, total, gsum, nn, nl, sn1, sc, sm = rd('8I')
    nodes = []
    for _ in range(nn):
        nid = rd('H'); pos = rd('3f'); n1, n2 = rd('2H')
        l1 = [rd('I') for _ in range(n1)]
        assert rd('B') == 0, 'nested object (not in any GU file)'
        links = []
        for _ in range(n2):
            t, c = rd('H'), rd('B')
            links.append((t, [rd('I') for _ in range(c)], rd('3f')))
        shape = rd('B')
        raw = d[o[0]:o[0] + {0: 0, 1: 16, 2: 80}[shape]]; o[0] += len(raw)
        m = rd('B')
        nodes.append(dict(id=nid, pos=pos, l1=l1, links=links, shape=shape, raw=raw, l2=[rd('I') for _ in range(m)]))
    depth = rd('B')
    bmax, bmin = rd('3f'), rd('3f')
    cells = []
    for _ in range(CELLS):
        c = rd('I')
        cells.append([rd('HI') for _ in range(c)])
    groups = []
    for _ in range(rd('I')):
        n = rd('I')
        groups.append([rd('I') for _ in range(n)])
    assert o[0] == len(d), (o[0], len(d))
    assert (nl, sn1, sc, sm) == (sum(len(n['links']) for n in nodes), sum(len(n['l1']) for n in nodes),
                                 sum(len(l[1]) for n in nodes for l in n['links']), sum(len(n['l2']) for n in nodes))
    assert total == sn1 + sc + sm and gsum == sum(len(g) for g in groups)
    return dict(attr=attr, nodes=nodes, depth=depth, bbox=(bmax, bmin), cells=cells, groups=groups)


def build(w):
    nodes, groups = w['nodes'], w['groups']
    nl = sum(len(n['links']) for n in nodes)
    sn1 = sum(len(n['l1']) for n in nodes)
    sc = sum(len(l[1]) for n in nodes for l in n['links'])
    sm = sum(len(n['l2']) for n in nodes)
    out = bytearray(MAGIC + struct.pack('<9I', VERSION, w['attr'], sn1 + sc + sm, sum(len(g) for g in groups),
                                         len(nodes), nl, sn1, sc, sm))
    for n in nodes:
        out += struct.pack('<H3fHH', n['id'], *n['pos'], len(n['l1']), len(n['links']))
        out += b''.join(struct.pack('<I', v) for v in n['l1']) + b'\0'
        for t, vs, f in n['links']:
            out += struct.pack('<HB', t, len(vs)) + b''.join(struct.pack('<I', v) for v in vs) + struct.pack('<3f', *f)
        out += bytes([n['shape']]) + n['raw'] + bytes([len(n['l2'])]) + b''.join(struct.pack('<I', v) for v in n['l2'])
    out += bytes([w['depth']]) + struct.pack('<3f3f', *w['bbox'][0], *w['bbox'][1])
    for c in w['cells']:
        out += struct.pack('<I', len(c)) + b''.join(struct.pack('<HI', *e) for e in c)
    out += struct.pack('<I', len(groups))
    for g in groups:
        out += struct.pack('<I', len(g)) + b''.join(struct.pack('<I', v) for v in g)
    return bytes(out)


def make(points, edges):
    """a GU-form way-point file from points [(x, y, z)] and undirected edges [(i, j)]: GU's field values (l1 [0], link
    value 0, cost = distance / 100, shape 0, no m, depth 3, no groups), the bbox and quadtree computed as GU's"""
    import math
    adj = {i: [] for i in range(len(points))}
    for i, j in edges:
        adj[i].append(j); adj[j].append(i)
    nodes = [dict(id=i, pos=tuple(p), l1=[0], shape=0, raw=b'', l2=[],
                  links=[(j, [0], (math.dist(p, points[j]) / 100, 0.0, 0.0)) for j in adj[i]])
             for i, p in enumerate(points)]
    w = dict(attr=0, nodes=nodes, depth=3, groups=[])
    bbox(w)
    return w


def bbox(w, keep=False):
    """bbox (nodes + origin; keep=True: w's own) and the quadtree cells of w's nodes, as GU's files have them (168
    of GU's 192 files have exactly this box; the other 24 a larger one, S: editor leftovers; their cells follow the
    stored box, checked by selftest)"""
    if keep:
        bmax, bmin = w['bbox']
    else:
        ps = [n['pos'] for n in w['nodes']] + [(0.0, 0.0, 0.0)]
        bmax = tuple(max(p[k] for p in ps) for k in range(3))
        bmin = tuple(min(p[k] for p in ps) for k in range(3))
    w['bbox'] = (bmax, bmin)
    cells = [[] for _ in range(CELLS)]
    for n in w['nodes']:
        ix, iz = (min(3, max(0, int(4 * (n['pos'][k] - bmin[k]) / (bmax[k] - bmin[k])))) if bmax[k] > bmin[k] else 0
                  for k in (0, 2))
        cells[5 + 4 * ((ix >> 1) + 2 * (iz >> 1)) + (ix & 1) + 2 * (iz & 1)].append((n['id'], 0))
    w['cells'] = cells


def selftest():
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import paths
    sys.path.insert(0, paths.GU_PY)
    import arcpack
    from romfs import RomFS
    R = RomFS(paths.GU_ROMFS)
    n = bad = 0
    for st in range(1, 32):
        try: d = R.read('/nativeNX/loc/arc/stage/map_com/m%02d.arc' % st)
        except Exception: continue
        for p, t, dd in arcpack.read(d)[1]:
            if t != 0x5f36b659: continue
            n += 1
            w = parse(dd)
            ok = build(w) == dd
            cells = [sorted(c) for c in w['cells']]
            bbox(w, keep=True)
            ok_tree = [sorted(c) for c in w['cells']] == cells
            if not (ok and ok_tree):
                bad += 1; print('MISMATCH', p, 'bytes' if not ok else '', 'quadtree' if not ok_tree else '')
    print('way_point selftest: %d GU files, %d mismatches' % (n, bad))
    return bad == 0


if __name__ == '__main__':
    if sys.argv[1:] == ['selftest']:
        sys.exit(0 if selftest() else 1)
    print(__doc__)
