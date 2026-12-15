"""palico4u2gu.py : convert an MH4U Palico armor or weapon arc (data/o_{helm,body,we}<N>.arc) into an MHGU one
(nativeNX/arc/otomo/mod/<N>/{h,b,w}.arc), notes/palico-gear.md "Models".

  palico4u2gu.py convert IN.arc OUT.arc IDX.pkl    IDX: tools/armor4u2gu.py's material index (the player one)
  palico4u2gu.py check OUT.arc                     tools/armor4u2gu.py check
  palico4u2gu.py sound IN.arc OUT.arc TPL          4U o_we<N>.arc -> GU otomo/wp_se/<N>.arc on GU's wp_se/<TPL>.arc
  palico4u2gu.py soundtest DIR4U                   rebuild GU's wp_se arcs from 4U's (DIR4U/o_we<N>.arc), report

The piece: tools/armor4u2gu.convert (textures, MRL, MOD with edge meshes). GU's Palico models are remakes, not
conversions (no material name and few skeletons in common with 4U's same-number models), so they give no 4U -> GU
material pairs: the materials come from the player armor index, the common textures from GU's Palico arcs. The
weapon's sounds go to their own arc (sound).

The cat under a helm or body (C, the 4U and GU files): 4U draws a whole base cat (data/otomoNNN.arc, one per coat)
under every piece and hides parts of it with two u16 masks per model in the v1.1 exe (MASK_4U, models 0..113,
0x3fff = all shown): bits 0..10 = the base's mesh groups 0..10, bit 11 its ears, bit 12 its tail, bit 13 its eyes.
GU has no base cat (otomo/mod/skin/NNN.arc holds only a coat's texture and MRL): each helm draws the face and each
body the fur, GU's model 000 "(None)" being the bare cat, and the piece's XFS shows or hides GU's separate ear, eye
and tail models. So a helm gets 000/h's face mesh and a body 000/b's fur in its MOD (GU's skeleton, one quantisation
cube for both), less the triangles nearest to a 4U base group the piece hides (S: the 4U base and GU's cat have the
same bones and rest pose), and an XFS of GU model 001's layout with every entry set from the mask: helm mDispFlag0
bit 0 = 4U bit 11 (ears), mDispFlag1 bit 1 = 4U bit 13 (eyes), body mDispFlag0 bit 2 = 4U bit 12 (tail). S: on the
models both games have, Capcom's flags follow 4U's masks (ears on 49 of 49 helms, eyes 19 of 20, tail 15 of 15
bodies). 4U's own base mesh does not fit GU's coats: their textures are laid out differently (no correlation).

Weapon sounds (C, soundtest): 4U keeps them in the weapon's arc (waves otm_wp<N>_down / _up, a bank and a request),
GU in otomo/wp_se/<N>.arc (175 arcs): waves neko_wp<N>_down / _up (4U's, bit for bit outside the wave's build stamp,
on 60 of the 61 weapons both games have; 084 re-encoded, 063 a placeholder without them, 090 plays 001's), GU's hit
waves of a material class (nyan_<normal|bone|metal|wood|leather>_down / _up and nyan_wp_whoosh: one class per weapon,
no 4U source, 4U has no hit waves), then the class's bank (the number masked: 161 of 175 arcs; the others GU-only
weapons, 047 and 063) and request. So an arc is GU's template arc TPL renamed to N with 4U's two waves in place of
its own: that rebuilds 46 of the 61 from their class majority; 13 differ in GU's request volumes (word 9, set per
weapon, while 4U's requests do not vary there), 047 in its bank, 084 in its waves. TPL = the pair weapon's bank
(shared/4u/palico/build.py SOUNDS), the class majority in both of its classes.
"""
import collections, os, re, struct, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import paths
sys.path.insert(0, paths.GU_PY)
import arcpack, armor4u2gu, items4u, mod as modlib, mod4u2gu, mrl, xfs
import snd4u2gu as S4

T_TEX, T_MRL, T_MOD, T_XFS = armor4u2gu.T_TEX, armor4u2gu.T_MRL, armor4u2gu.T_MOD, armor4u2gu.T_XFS
ARC_RE = re.compile(r'o_(helm|body|we)(\d+)\.arc$')
GU_PART = {'helm': 'h', 'body': 'b', 'we': 'w'}
GU_ARC = '/nativeNX/arc/otomo/mod/%03d/%s.arc'
COMMON = '/arc/otomo/mod/'
MASK_4U = {'helm': 0xf5af60, 'body': 0xf5b044}
MASK_MODELS = 114
EARS, TAIL, EYES = 1 << 11, 1 << 12, 1 << 13
BASE_4U = 'otomo001.arc'           # the 4U base cat (coat 1; the coats differ only in texture), next to IN.arc
XFS_FROM = 1                       # the GU model whose XFS (32 entries) the pieces take
BONES_AT = {mod4u2gu.GU_FMT: 16, mod4u2gu.EDGE_FMT: 8}     # the converted piece's formats: bone bytes
MESH = '<HHIIIIIIIIBBHHHI'         # GU mesh record (mod4u2gu.convert)
WP_SE = '/nativeNX/arc/otomo/wp_se/%03d.arc'


def gu_entries(path):
    return arcpack.read(armor4u2gu.rom().read(path))[1]


def mask_4u(part, n):
    exe = open(items4u.EXE, 'rb').read()
    assert n < MASK_MODELS, n
    return struct.unpack_from('<H', exe, MASK_4U[part] - items4u.EXE_BASE + 2 * n)[0]


def base_groups(path):
    """model-space positions and groups of the 4U base cat's vertices in groups 0..10"""
    d = [x for p, th, x in arcpack.read(open(path, 'rb').read())[1] if th == T_MOD][0]
    m = modlib.parse(d)
    L, mn = m['invbind'][0][0], np.array(m['aabb'][:3])
    pos, grp = [], []
    for x in m['mesh_list']:
        if x['group'] > 10: continue
        p = mod4u2gu.read_4u_vertices(d, m, x)[0]
        pos.append(mn + p * L); grp += [x['group']] * len(p)
    return np.concatenate(pos), np.array(grp)


def positions(d, m, x):
    """model-space positions of a GU mesh's vertices (s16 at +0, the MOD's cube)"""
    st, n = x['stride'], x['numVertices']
    v = np.frombuffer(d, np.uint8, n * st, m['offsets']['vb'] + x['streamOff'] + x['vertexStart'] * st)
    q = v.reshape(n, st)[:, 0:6].copy().view('<i2').reshape(n, 3).astype(np.float64) / 32767
    return np.array(m['aabb'][:3]) + q * m['invbind'][0][0]


def kept(d, m, base, hidden):
    """{mesh number: [triangles]} of the bare cat's drawn meshes, without those nearest to a hidden 4U group"""
    bpos, bgrp = base
    out = {}
    for k, x in enumerate(m['mesh_list']):
        if x['drawMode'] == mod4u2gu.GU_DRAW_PROXY: continue
        p = positions(d, m, x)
        tris = mod4u2gu.strip_triangles(m['ib'], x['indexStart'], x['numIndices'])
        c = np.array([p[[i - x['vertexStart'] for i in t]].mean(0) for t in tris])
        g = bgrp[np.argmin(((c[:, None, :] - bpos[None]) ** 2).sum(-1), 1)]
        out[k] = [t for t, gi in zip(tris, g) if gi not in hidden]
    return out


def merge(da, db, keep):
    """GU MOD da (the converted 4U piece) + GU MOD db (GU's bare cat part) -> one MOD on db's skeleton, both in
    one quantisation cube; keep: {db mesh number: triangles kept} (others whole)"""
    ma, mb = modlib.parse(da), modlib.parse(db)
    ida, idb = [b['index'] for b in ma['bone_list']], [b['index'] for b in mb['bone_list']]
    assert set(ida) <= set(idb), (ida, idb)
    for b in ma['bone_list']:
        assert np.allclose(b['pos'], mb['bone_list'][idb.index(b['index'])]['pos'], atol=0.05), b
    bmap = np.array([idb.index(i) for i in ida] + list(range(len(ida), 256)), np.uint8)
    pts = [positions(d, m, x) for d, m in ((da, ma), (db, mb)) for x in m['mesh_list']]
    allp = np.concatenate(pts)
    lo, hi = allp.min(0), allp.max(0)
    side = float((hi - lo).max())
    # vertex buffers: positions into the new cube (read from the source, so shared rows are written twice alike),
    # the piece's bone bytes onto db's skeleton
    vb = bytearray(ma['vb']) + bytearray(mb['vb'])
    for d, m, base, remap in ((da, ma, 0, True), (db, mb, len(ma['vb']), False)):
        for x in m['mesh_list']:
            st, n = x['stride'], x['numVertices']
            o = x['streamOff'] + x['vertexStart'] * st
            v = np.frombuffer(d, np.uint8, n * st, m['offsets']['vb'] + o).reshape(n, st).copy()
            q = np.clip(np.round((positions(d, m, x) - lo) / side * 32767), 0, 32767).astype('<i2')
            v[:, 0:6] = q.view(np.uint8).reshape(n, 6)
            if remap:
                assert x['fmt'] in BONES_AT, 'piece format %#x' % x['fmt']
                k = BONES_AT[x['fmt']]
                v[:, k:k + 4] = bmap[v[:, k:k + 4]]
            vb[base + o:base + o + n * st] = v.tobytes()
    # index buffer: the piece's as it is, then each bare-cat mesh's run (kept triangles one strip each; a mesh
    # with none goes, with its envelopes: they follow the meshes' order, f[11] each)
    ib = bytearray(ma['ib'][:2 * ma['indices']])
    recs, n_tri = [], ma['edges']
    for x in ma['mesh_list']:
        recs.append(list(struct.unpack(MESH, x['raw'])))
    envs = bytearray(da[ma['envelopes_off']:ma['envelopes_off'] + 144 * ma['envCount']])
    for j in range(ma['envCount']):          # the piece's bone numbers onto db's skeleton
        struct.pack_into('<I', envs, 144 * j, int(bmap[struct.unpack_from('<I', envs, 144 * j)[0]]))
    mi0, nmat, e0 = max(x['meshIndex'] for x in ma['mesh_list']), ma['materials'], mb['envelopes_off']
    for k, x in enumerate(mb['mesh_list']):
        f = list(struct.unpack(MESH, x['raw']))
        e, e0 = db[e0:e0 + 144 * f[11]], e0 + 144 * f[11]
        if k in keep and not keep[k]:
            continue
        envs += e
        if k in keep:
            idx = []
            for t in keep[k]: idx += list(t) + [0xFFFF]
            run = struct.pack('<%dH' % len(idx), *idx)
            n_tri += len(keep[k])
        else:
            run = bytes(mb['ib'][2 * x['indexStart']:2 * (x['indexStart'] + x['numIndices'])]) + b'\xff\xff'
            n_tri += len(mod4u2gu.strip_triangles(mb['ib'], x['indexStart'], x['numIndices']))
        f[7], f[8] = len(ib) // 2, len(run) // 2 - 1
        ib += run
        f[5] += len(ma['vb'])
        f[2] = (f[2] & ~(0xFFF << 12)) | ((((f[2] >> 12) & 0xFFF) + nmat) << 12)
        f[12] += mi0
        recs.append(f)
    assert e0 == mb['envelopes_off'] + 144 * mb['envCount'], 'envelope counts of db'
    # skeleton: db's, its inverse binds re-based on the new cube (scale = side, translation = min - bone)
    nb, ob = mb['bones'], mb['offsets']['bones']
    bones = bytearray(db[ob:ob + 24 * nb + 128 * nb + 256])
    S = lambda s: np.diag([s, s, s, 1.0])
    T = lambda t: np.vstack([np.eye(4)[:3], np.append(t, 1.0)])
    fix = S(side) @ T(lo) @ T(-np.array(mb['aabb'][:3])) @ S(1 / mb['invbind'][0][0])
    for i in range(nb):
        inv = fix @ np.array(mb['invbind'][i]).reshape(4, 4)
        struct.pack_into('<16f', bones, 24 * nb + 64 * nb + 64 * i, *inv.reshape(16))
    groups = bytearray(da[ma['offsets']['groups']:ma['offsets']['groups'] + 32 * ma['groups']])
    have = {struct.unpack_from('<I', groups, 32 * j)[0] for j in range(ma['groups'])}
    for j in range(mb['groups']):
        g = db[mb['offsets']['groups'] + 32 * j:mb['offsets']['groups'] + 32 * (j + 1)]
        if struct.unpack_from('<I', g, 0)[0] not in have: groups += g
    mats = (da[ma['offsets']['materials']:ma['offsets']['materials'] + 128 * ma['materials']] +
            db[mb['offsets']['materials']:mb['offsets']['materials'] + 128 * mb['materials']])
    meshes = b''.join(struct.pack(MESH, *f) for f in recs)
    o_b = 0x84
    o_g = o_b + len(bones)
    o_m = o_g + len(groups)
    o_me = o_m + len(mats)
    o_vb = o_me + len(meshes) + len(envs)
    o_ib = o_vb + len(vb)
    end = o_ib + len(ib)
    c = (lo + hi) / 2
    r = float(np.linalg.norm(allp - c, axis=1).max())
    hdr = struct.pack('<4shHHHIII', b'MOD\0', 0xD4, nb, len(recs), ma['materials'] + mb['materials'],
                      ma['vertices'] + mb['vertices'], len(ib) // 2, n_tri)
    hdr += struct.pack('<10I', len(vb), 0, len(groups) // 32, o_b, o_g, o_m, o_me, o_vb, o_ib, end)
    hdr += struct.pack('<4f8f', *c, r, *lo, 0.0, *hi, 0.0)
    mid, low, light, bj = ma['metadata']
    hdr += struct.pack('<3IB3xI', mid, low, light | 0x80000000, bj, len(envs) // 144)
    out = hdr + bones + groups + mats + meshes + envs + vb + ib
    assert len(out) == end
    return bytes(out) + b'\0' * 4


def xfs_for(part, mask):
    d = [x for p, th, x in gu_entries(GU_ARC % (XFS_FROM, GU_PART[part])) if th == T_XFS][0]
    root = xfs.parse(d)
    f0 = 0xFFFF & ~(1 if part == 'helm' and not mask & EARS else 0) & ~(4 if part == 'body' and not mask & TAIL else 0)
    f1 = 0xFFFF & ~(2 if part == 'helm' and not mask & EYES else 0)
    for e in root['InfoList']['mpArray']:
        e['mDispFlag0'], e['mDispFlag1'] = f0, f1
    return xfs.build(d, root)


def convert(src, idx, log=print):
    mm = ARC_RE.search(src)
    part, n = mm.group(1), int(mm.group(2))
    if part == 'we':
        return armor4u2gu.convert(src, idx, ctc=False, common_dir=COMMON, log=log)
    mask = mask_4u(part, n)
    other = (TAIL if part == 'helm' else EARS | EYES)
    assert mask & other == other, '4U %s %d mask %#x hides what the other piece shows in GU' % (part, n, mask)
    hidden = {g for g in range(11) if not mask >> g & 1}
    bare_path = GU_ARC % (0, GU_PART[part])
    bare = gu_entries(bare_path)
    (mrl_path, bmrl), = [(p, x) for p, th, x in bare if th == T_MRL]
    bmod = [x for p, th, x in bare if th == T_MOD][0]
    coat = [(p, x) for p, th, x in bare if th == T_TEX]
    bm = modlib.parse(bmod)
    hashes = [m['name'] for m in mrl.read(bmrl)['mats']]
    mats = [(nm, (bare_path, mrl_path, hashes.index(mrl.name_hash(nm))), {'tAlbedoMap': coat[0][0]})
            for nm in bm['material_names']]
    data = armor4u2gu.convert(src, idx, ctc=True, common_dir=COMMON, extra_mats=mats, extra_tex=coat, log=log)
    keep = kept(bmod, bm, base_groups(os.path.join(os.path.dirname(src), BASE_4U)), hidden)
    out = []
    for p, th, d in arcpack.read(data)[1]:
        if th == T_MOD:
            d = merge(d, bmod, keep)
            mod_path = p
        out.append((p, th, d))
    out.append((mod_path, T_XFS, xfs_for(part, mask)))
    log('  4U mask %#06x: base groups hidden %s; GU 000 %s: %d of %d triangles kept; XFS %s' % (
        mask, sorted(hidden), GU_PART[part], sum(len(v) for v in keep.values()),
        sum(len(mod4u2gu.strip_triangles(bm['ib'], bm['mesh_list'][k]['indexStart'], bm['mesh_list'][k]['numIndices']))
            for k in keep), ', '.join(s for s, b in (('ears', EARS), ('tail', TAIL), ('eyes', EYES)) if not mask & b)
        or 'all shown'))
    return arcpack.build(out)


def sound(src, n, tpl):
    """4U o_we<n>.arc bytes -> GU wp_se/<n>.arc bytes: GU's wp_se/<tpl>.arc renamed to n, its own waves 4U's"""
    w4 = {p.rsplit('_', 1)[1]: S4.gu_wave(S4.madp_parse(d)) for p, th, d in arcpack.read(src)[1]
          if th == S4.T4['WAVE']}
    old, new = 'neko_wp%03d' % tpl, 'neko_wp%03d' % n
    out = []
    for p, th, d in gu_entries(WP_SE % tpl):
        name = p.rsplit('\\', 1)[1]
        if th == S4.TG['WAVE'] and name.startswith(old):
            d = w4.pop(name.rsplit('_', 1)[1])
        elif th != S4.TG['WAVE']:
            d = d.replace(old.encode(), new.encode())
        out.append((p.replace(old, new), th, d))
    assert not w4, '4U waves the template lacks: %s' % sorted(w4)
    return arcpack.build(out)


def soundtest(dir4u):
    rom = armor4u2gu.rom()
    gu = {int(f[-7:-4]): arcpack.read(rom.read(f))[1] for f in rom.files if f.startswith(WP_SE[:-8])}
    cls = lambda es: tuple(p for p, th, d in es if '\\nyan_' in p)
    key = {n: (cls(es), b''.join(d.replace(b'neko_wp%03d' % n, b'') for p, th, d in es if th != S4.TG['WAVE']))
           for n, es in gu.items()}
    count = collections.Counter(key.values())
    tpl = {}
    for n in sorted(gu):
        if count[key[n]] > count[key.get(tpl.get(key[n][0]), ())]: tpl[key[n][0]] = n
    res = collections.Counter()
    for n, es in sorted(gu.items()):
        src = os.path.join(dir4u, 'o_we%03d.arc' % n)
        if not os.path.exists(src) or not any(th == S4.TG['WAVE'] and 'neko_wp%03d_' % n in p for p, th, d in es):
            continue                # 063: no waves of its own; 090: 001's
        ours = arcpack.read(sound(open(src, 'rb').read(), n, tpl[cls(es)]))[1]
        if [e[:2] for e in ours] != [e[:2] for e in es]:
            res['entries differ'] += 1; continue
        bad = [p.rsplit('\\', 1)[1] + (' bank' if th == S4.TG['BANK'] else ' request' if th == S4.TG['REQ'] else '')
               for (p, th, d), (_, _, g) in zip(ours, es)
               if (d[:0x10] + d[0x18:] != g[:0x10] + g[0x18:] if th == S4.TG['WAVE'] else d != g)]
        res['rebuilt' if not bad else 'differ: ' + bad[0].split('_', 1)[1].replace('wp%03d' % n, 'wpN')] += 1
    print('class templates (class: arc, arcs with its bank and request):', {c[0].rsplit('_', 2)[0].rsplit('\\', 1)[1] +
          '_' + c[0].rsplit('_', 2)[1]: (n, count[key[n]]) for c, n in tpl.items() if c})
    for k, v in sorted(res.items()): print('%4d  %s' % (v, k))


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'convert':
        import pickle
        data = convert(sys.argv[2], pickle.load(open(sys.argv[4], 'rb')))
        open(sys.argv[3], 'wb').write(data)
        print(len(data), 'bytes ->', sys.argv[3])
    elif cmd == 'check':
        sys.exit(0 if armor4u2gu.check(sys.argv[2]) else 1)
    elif cmd == 'sound':
        n = int(re.search(r'o_we(\d+)\.arc$', sys.argv[2]).group(1))
        data = sound(open(sys.argv[2], 'rb').read(), n, int(sys.argv[4]))
        open(sys.argv[3], 'wb').write(data)
        print(len(data), 'bytes ->', sys.argv[3], '(template wp_se/%03d)' % int(sys.argv[4]))
    elif cmd == 'soundtest':
        soundtest(sys.argv[2])
