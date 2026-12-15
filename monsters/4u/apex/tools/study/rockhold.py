"""rockhold.py : offline check of where Apex Rajang's lifted rock sits in his hand (dump/efxpreview/rajang_rock_hold.png).

  python3 monsters/4u/apex/tools/study/rockhold.py      (needs the built em023_03.arc and Blender, as tools/efxpreview.py)

Poses his model (em023_03.arc's MOD) with a motion of his LMTs at some frames and draws a rock where the rock shell
holds it. The hold, read in code (C): GU uShellEm023_sp_22 slot 85 0x40be20 (4U uShell027 0xc79b04, same math) puts
the shell at offset (x, y, z, 1) x the world matrix of joint J (jointMtx 0x5394..: the joint ID through the model's
ID -> index map, 0x53aad8 / 4U 0xb05478) every frame while the motion is 0x405 / 0x406 / 0x21d..0x220 (0xde68ac), and
turns it with that joint; GU's J / offset = the sh FUP's int 0 / vector 0 (slot 83 0xdf1bc0), 4U's = the post's r3 /
[sp] (0x7383b0 / 0x738400). The rock is the effect the shell starts (tools/efxpreview.py Effect, its Model units at
t = 30), in the joint's frame at the offset.

LMT v67 keys as decoded here (checked: every key's frame counts sum to the motion's frames - 1, and the first key
equals the track's reference value): type 2 = the reference value; 4 = u16 x3 + u16 frames, value = bounds[4:] +
bounds[:4] x v / 65535; 5 = the same with u8 / 255; 6 = u64, x y z w 14-bit signed / 4095 from bit 42 down, frames in bits 56..63; 7 = u32,
x y z w 7-bit from bit 21 down, bounded as 4, frames bits 28..31; 11 / 12 / 13 = u32, x / y / z = bits 0..13, w = 14..27 (bounded,
the other two = their bounds minimum), frames bits 28..31; 14 = 48-bit, x y z w 11-bit (bounded) at bits 0 / 11 / 22 / 33, the
part of y / z in the lower u16 being their high bits (S: within a few codes of the reference), frames bits 44..47. Usage 0 = local rotation, 1 = local translation; bone 255 (root motion) is left out.
Skinning: vertex (normalised) x inverse bind x posed joint (row vectors).
"""
import json, os, struct, subprocess, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import numpy as np
import efxpreview as fxp, lmt, mod as modlib, mod4u2gu, paths  # noqa: E402

ARC = os.path.join(ROOT, 'monsters', '4u', 'apex', 'romfs', 'nativeNX', 'arc', 'enemy', 'em023_03.arc')
MODEL = 'enemy\\em023\\em023_03\\mod\\em023_03'
BANK = 'enemy\\em023\\em023_03\\mot\\em023_03_4', 'enemy\\em023\\em023_00\\mot\\em023_00_2'
GU_ROCK = 'effect\\pel\\em\\em023_00u:2:262'                    # GU kind 0 (mask 4), the one his 1/60 picks
U4_ROCK = os.path.join(paths.DUMP_4U, 'romfs', 'data', 'em112.arc'), 'effect\\efl\\em\\em112\\em112_003'
HOLD_4U61 = 8, (62.0, -135.0, -378.0)                          # 4U 1/61 (0x7383e8), his def since b35ce9b
HOLD_GU = 12, (10.0, -90.0, -15.0)                             # GU's def = 4U 1/57 (0x738398)
VIEWS = (('3/4 front-left', 135.0, 20.0), ('left', 90.0, 5.0))
CELL = 300


def keys(t, nframes):
    """per-frame values of one track (nframes x 3 or 4)"""
    bt, b, B, ref = t['type'], t['buf'], t['bounds'], t['ref']
    vals, fr = [], []
    if bt == 2 or not b:
        return np.tile(ref, (nframes, 1))
    if bt == 4:
        for i in range(len(b) // 8):
            x = struct.unpack_from('<4H', b, 8 * i)
            vals.append([B[4 + j] + B[j] * x[j] / 65535 for j in range(3)] + [1.0]); fr.append(x[3])
    elif bt == 5:
        for i in range(len(b) // 4):
            x = b[4 * i:4 * i + 4]
            vals.append([B[4 + j] + B[j] * x[j] / 255 for j in range(3)] + [1.0]); fr.append(x[3])
    elif bt == 6:
        for i in range(len(b) // 8):
            v = struct.unpack_from('<Q', b, 8 * i)[0]
            c = [(v >> (42 - 14 * k)) & 0x3fff for k in range(4)]
            vals.append([(x - 0x4000 if x & 0x2000 else x) / 4095 for x in c]); fr.append(v >> 56)
    elif bt == 7:
        for i in range(len(b) // 4):
            v = struct.unpack_from('<I', b, 4 * i)[0]
            vals.append([B[4 + j] + B[j] * ((v >> (21 - 7 * j)) & 127) / 127 for j in range(4)]); fr.append(v >> 28)
    elif bt == 14:
        for i in range(len(b) // 6):
            k = int.from_bytes(b[6 * i:6 * i + 6], 'little')
            c = (k & 0x7ff, (k >> 11 & 0x1f) << 6 | k >> 16 & 0x3f, (k >> 22 & 0x3ff) << 1 | k >> 32 & 1, k >> 33 & 0x7ff)
            vals.append([B[4 + j] + B[j] * c[j] / 2047 for j in range(4)]); fr.append(k >> 44)
    elif bt in (11, 12, 13):
        c = bt - 11
        for i in range(len(b) // 4):
            v = struct.unpack_from('<I', b, 4 * i)[0]
            q = list(B[4:7]) + [B[7] + B[3] * ((v >> 14) & 0x3fff) / 16383]
            q[c] = B[4 + c] + B[c] * (v & 0x3fff) / 16383
            vals.append(q); fr.append(v >> 28)
    else:
        raise SystemExit('LMT buffer type %d not decoded' % bt)
    assert sum(fr) == nframes - 1, (bt, sum(fr), nframes)
    at = np.cumsum([0] + fr[:-1])
    V = np.array(vals)
    out = np.array([np.interp(np.arange(nframes), at, V[:, j]) for j in range(V.shape[1])]).T
    if bt not in (4, 5):
        out /= np.linalg.norm(out, axis=1, keepdims=True)
    return out


def tracks(d, i):
    o = lmt.anims(d)[i]
    tr, tc, nf = struct.unpack_from('<IIi', d, o)
    out = []
    for k in range(tc):
        b = tr + 0x24 * k
        bt, us, _, bid, _, bs, bo = struct.unpack_from('<BBBBfII', d, b)
        bnd = struct.unpack_from('<I', d, b + 0x20)[0]
        out.append(dict(type=bt, usage=us, bone=bid, buf=d[bo:bo + bs], ref=struct.unpack_from('<4f', d, b + 0x10),
                        bounds=struct.unpack_from('<8f', d, bnd) if bnd else None))
    return nf, out


def quat_rows(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y + z * w), 2 * (x * z - y * w)],
                     [2 * (x * y - z * w), 1 - 2 * (x * x + z * z), 2 * (y * z + x * w)],
                     [2 * (x * z + y * w), 2 * (y * z - x * w), 1 - 2 * (x * x + y * y)]])


def pose(m, d, anim, frame):
    """posed world matrices (row vectors, monster frame) of every joint, by list index"""
    nf, T = tracks(d, anim)
    remap = m['remap']
    loc = [np.array(x).reshape(4, 4) for x in m['local']]
    for t in T:
        if t['bone'] == 255 or t['usage'] not in (0, 1): continue
        i = remap[t['bone']]
        v = keys(t, nf)[min(frame, nf - 1)]
        if t['usage'] == 0: loc[i][:3, :3] = quat_rows(v)
        else: loc[i][3, :3] = v[:3]
    W = [None] * len(loc)
    for i, b in enumerate(m['bone_list']):
        W[i] = loc[i] if b['parent'] == 255 else loc[i] @ W[b['parent']]
    return W


def skin(m, W):
    """(verts, tris, cols) of the posed model, flat-lit grey (edge meshes left out)"""
    IB = [np.array(x).reshape(4, 4) for x in m['invbind']]
    S = np.array([ib @ w for ib, w in zip(IB, W)])
    verts, tris = [], []
    for me in m['mesh_list']:
        st, f = me['stride'], me['fmt']
        if f not in (0x14D40022, 0xA8FAB018, 0xC31F201D): continue
        t = np.array(mod4u2gu.strip_triangles(m['ib'], me['indexStart'], me['numIndices']), np.int64)
        if not len(t): continue
        lo, hi = int(t.min()), int(t.max()) + 1
        V = np.frombuffer(m['vb'], np.uint8, hi * st, me['streamOff']).reshape(-1, st)[lo:]
        P = np.c_[V[:, 0:6].copy().view('<i2').reshape(-1, 3) / 32767.0, np.ones(len(V))]
        if f == 0xA8FAB018:
            bi, w = V[:, 6:7].astype(int), np.ones((len(V), 1))
        elif f == 0xC31F201D:
            w0 = V[:, 6:8].copy().view('<i2')[:, 0] / 32767.0
            bi = V[:, 20:24].copy().view('<f2').astype(int)
            w = np.c_[w0, 1 - w0]
        else:
            w0 = V[:, 6:8].copy().view('<i2')[:, 0] / 32767.0
            w12 = V[:, 24:28].copy().view('<f2').astype(float)
            bi, w = V[:, 16:20].astype(int), np.c_[w0, w12, 1 - w0 - w12.sum(1)]
        out = np.zeros((len(V), 4))
        for k in range(bi.shape[1]):
            out += w[:, k:k + 1] * np.einsum('ni,nij->nj', P, S[bi[:, k]])
        tris += (t - lo + sum(len(v) for v in verts)).tolist()
        verts.append(out[:, :3])
    V = np.concatenate(verts)
    N = np.zeros_like(V)
    tr = np.array(tris)
    fn = np.cross(V[tr[:, 1]] - V[tr[:, 0]], V[tr[:, 2]] - V[tr[:, 0]])
    for k in range(3): np.add.at(N, tr[:, k], fn)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    lit = 0.3 + 0.6 * np.abs(N @ np.array([0.4, 0.8, 0.45]) / np.linalg.norm([0.4, 0.8, 0.45]))
    cols = np.c_[np.tile(lit[:, None], 3) * [0.85, 0.8, 0.75], np.ones(len(V))]
    return V, tris, cols


def held(items, Wj, offset):
    """effect Model items moved into joint frame Wj at offset (the shell's place and turn)"""
    out = []
    for it in items:
        if 'verts' not in it: continue
        P = np.c_[np.asarray(it['verts']) + offset, np.ones(len(it['verts']))] @ Wj
        out.append(dict(it, verts=P[:, :3].round(3).tolist()))
    return out


def marker(p, col, r=6.0):
    o = [(r, 0, 0), (-r, 0, 0), (0, r, 0), (0, -r, 0), (0, 0, r), (0, 0, -r)]
    return dict(entry=-1, verts=(np.array(o) + p).tolist(), tris=[[0, 2, 4], [2, 1, 4], [1, 3, 4], [3, 0, 4], [2, 0, 5],
                                                                     [1, 2, 5], [3, 1, 5], [0, 3, 5]],
                uvs=[[0, 0]] * 6, cols=[col] * 6, tex=None, blend='alpha')


def surface(items, n=16):
    """points sampled on the rock's triangles with outward normals (the rock frame)"""
    rng = np.random.default_rng(1)
    P, N = [], []
    for it in items:
        V, T = np.asarray(it['verts']), np.asarray(it['tris'])
        fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
        ok = np.linalg.norm(fn, axis=1) > 1e-6
        T, fn = T[ok], fn[ok] / np.linalg.norm(fn[ok], axis=1, keepdims=True)
        a, b = rng.random((2, len(T), n))
        sw = a + b > 1
        a[sw], b[sw] = 1 - a[sw], 1 - b[sw]
        Q = V[T[:, 0]][:, None] + a[..., None] * (V[T[:, 1]] - V[T[:, 0]])[:, None] + \
            b[..., None] * (V[T[:, 2]] - V[T[:, 0]])[:, None]
        P.append(Q.reshape(-1, 3)); N.append(np.repeat(fn, n, 0))
    P, N = np.concatenate(P), np.concatenate(N)
    return P, N if np.mean(np.sum((P - P.mean(0)) * N, 1)) > 0 else -N


def depth(S, off, p):
    """signed distance of point p from the rock at offset off (< 0 = inside), by the nearest surface sample"""
    P, N = S
    k = np.argmin(np.linalg.norm(P + off - p, axis=1))
    return float(np.linalg.norm(P[k] + off - p) * np.sign(np.dot(p - P[k] - off, N[k])))


def fit(m, gu_items):
    """his offset at joint 8: 4U 1/61's, moved along the line from the rock's centre to the hand (joint 40) until the
    hand sits as deep in GU's kind-0 rock as GU's own hold (1/57, joint 12) puts its hand (joint 50) (rounded)"""
    loc = lambda j: np.array(m['local'][m['remap'][j]]).reshape(4, 4)[3, :3]
    S = surface(gu_items)
    want = depth(S, np.array(HOLD_GU[1]), loc(50))
    o4, hand = np.array(HOLD_4U61[1]), loc(40)
    u = hand - o4 - S[0].mean(0)
    u /= np.linalg.norm(u)
    hi = 0.0                                                    # the first crossing: the hand's side of the rock
    while depth(S, o4 + hi * u, hand) > want: hi += 10.0
    lo = hi - 10.0
    for _ in range(30):
        t = (lo + hi) / 2
        lo, hi = (t, hi) if depth(S, o4 + t * u, hand) > want else (lo, t)
    return tuple(float(x) for x in np.round(o4 + lo * u)), want


def main():
    from PIL import Image, ImageDraw, ImageFont
    G = fxp.load([ARC])
    files = {p: d for (p, t), d in G.items()}
    m = modlib.parse(G[(MODEL, 0x58A15856)])
    outdir = os.path.join(paths.DUMP, 'efxpreview')
    work = os.path.join(outdir, 'work', 'rajang_rock_hold')
    os.makedirs(work, exist_ok=True)
    rec = fxp.pel_record(G, GU_ROCK)
    gu = fxp.Effect(G, rec['efl'], rec)
    gu_items = [it for it in gu.items(30, 180, work)[0] if 'verts' in it]
    G4 = fxp.load_4u(*U4_ROCK)
    u4_items = [it for it in fxp.Effect(G4, U4_ROCK[1]).items(30, 180, work)[0] if 'verts' in it]
    idx = lambda jid: m['remap'][jid]
    off, want = fit(m, gu_items)
    print('fit: GU 1/57 hand depth %.0f -> his joint 8 offset %s' % (want, off))
    # his hold motions (0xde68ac: 0x405 / 0x406 held, 0x407 from f14), GU's lift 0x21c (held from f56)
    his = [(0, 5, 0), (0, 5, 120), (0, 5, 226), (0, 6, 16), (0, 7, 14), (0, 7, 36)]
    gus = [(1, 0x1c, 56), (1, 0x1c, 80), (1, 0x1c, 110), (1, 0x1c, 140), (1, 0x1c, 160), (1, 0x1c, 182)]
    rows = [('his Apex motions, GU kind-0 rock at 4U 1/61 joint 8 + (62, -135, -378): his def since b35ce9b', his,
             gu_items, HOLD_4U61),
            ('same, 4U\'s Apex rock em112_003 (efl4u2gu-converted) at 4U 1/61 joint 8 + (62, -135, -378): what 4U draws',
             his, u4_items, HOLD_4U61),
            ('same, GU kind-0 rock at GU\'s def joint 12 + (10, -90, -15) (before b35ce9b)', his, gu_items, HOLD_GU),
            ('fixed: GU kind-0 rock at joint 8 + %s (4U 1/61\'s grip line, the hand as deep in the rock as GU\'s own '
             'hold puts it: %.0f)' % (off, want), his, gu_items, (8, off)),
            ('reference: GU\'s own lift 0x21c (1/57), GU kind-0 rock at GU\'s def joint 12 + (10, -90, -15)', gus,
             gu_items, HOLD_GU)]
    shots, labels = [], []
    for label, frames, its, (j, off) in rows:
        for bank, anim, fr in frames:
            W = pose(m, files[BANK[bank]], anim, fr)
            V, tris, cols = skin(m, W)
            items = [dict(entry=-1, verts=V.round(2).tolist(), tris=tris, uvs=[[0, 0]] * len(V), cols=cols.tolist(),
                          tex=None, blend='alpha')]
            items += held(its, W[idx(j)], np.array(off))
            for jid, col in ((8, [1, 0.2, 0.2, 1]), (40, [1, 0.7, 0.2, 1]), (12, [0.2, 0.5, 1, 1]), (50, [0.2, 0.9, 1, 1])):
                items.append(marker(W[idx(jid)][3, :3], col))
            shots.append(items)
            labels.append('%#x f%d' % ((0x405 - 5 if bank == 0 else 0x200) + anim, fr))
    centre, radius = fxp.frame_box([s[:1] for s in shots])    # the monster's poses; big rocks may leave the frame
    radius *= 1.25
    job = dict(cell=CELL, centre=centre, radius=radius, hunter=[centre[0] + 5000, 0.0, centre[2]],
               hunter_size=fxp.HUNTER, views=VIEWS, renders=[])
    for k, items in enumerate(shots):
        job['renders'].append(dict(t=k, items=items, out=[os.path.join(work, 'r%02d_v%d.png' % (k, v))
                                                          for v in range(len(VIEWS))]))
    jp = os.path.join(work, 'job.json')
    with open(jp, 'w', encoding='utf-8') as fh: json.dump(job, fh)
    res = subprocess.run([fxp.blender(), '-b', '--factory-startup', '--python-exit-code', '1', '-P', fxp.__file__,
                          '--', jp], capture_output=True, text=True)
    if res.returncode:
        raise SystemExit('Blender failed (%d):\n%s\n%s' % (res.returncode, res.stdout[-3000:], res.stderr[-3000:]))
    font = ImageFont.load_default(size=13)
    head = ['Apex Rajang rock hold (monsters/4u/apex/tools/study/rockhold.py): his model posed by the motion, the rock in the joint\'s '
            'frame at the offset (GU 0x40be20 / 4U 0xc79b04, C)',
            'markers: red = joint 8 (left wrist), orange = 40 (left hand), blue = 12 (right wrist), cyan = 50 (right hand); '
            'views per frame: ' + ', '.join(v[0] for v in VIEWS) + '; view span %.0f units' % (2.2 * radius)]
    per = len(rows[0][1])
    H0, CW = 16 * len(head) + 8, CELL * len(VIEWS)
    sheet = Image.new('RGB', (CW * per, H0 + (CELL + 36) * len(rows)), (30, 30, 30))
    dr = ImageDraw.Draw(sheet)
    for k, h in enumerate(head): dr.text((6, 4 + 16 * k), h, fill=(235, 235, 235), font=font)
    for k, rj in enumerate(job['renders']):
        row, col = divmod(k, per)
        y = H0 + row * (CELL + 36)
        if col == 0: dr.text((6, y + 2), rows[row][0], fill=(255, 220, 120), font=font)
        dr.text((col * CW + 6, y + 18), 'motion ' + labels[k], fill=(255, 255, 255), font=font)
        for v, p in enumerate(rj['out']):
            sheet.paste(Image.open(p).convert('RGB'), (col * CW + v * CELL, y + 36))
    out = os.path.join(outdir, 'rajang_rock_hold.png')
    sheet.save(out)
    print('sheet', out)


if __name__ == '__main__':
    main()
