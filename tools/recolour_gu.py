"""recolour_gu.py : a 4U subspecies' colours on its GU parent's sharp albedo maps (Black Diablos on GU Diablos, 2026-11-29;
the user: "könnte man die normalen Texturen aus MHGU nehmen und schwarz färben?").

For a subspecies that 4U builds as its parent's model with other albedo maps (check that first: porting guide), the
GU parent's model, normal and specular maps can be reused, and only its albedo maps need the subspecies' colours:

  1. every GU triangle of the parent's model (body and tail MODs) is matched to the 4U subspecies' triangle whose
     corners all lie within `tol` of its own (any order; the twin also tells a seam's UV copies apart; of several
     twins at one place, the one with UVs nearest the GU triangle's own: Kut-Ku's intact / torn ears); GU's reshaped
     triangles take the nearest whole 4U triangle and place each corner on it (barycentric); 4U meshes in `skip_groups`
     (e.g. the frenzy look, not on GU's models) are left out;
  2. each GU texel inside a GU triangle reads the subspecies' 4U albedo at the matching 4U point (lightly blurred
     against 4U's ETC1 block noise, bilinear): the COLOUR, at 4U's resolution;
  3. the DETAIL comes from the GU parent's albedo: its luminance over its own blurred luminance (Gaussian sigma = 0.75 x
     the GU / 4U size factor), clipped to DETAIL_CLIP; albedo = 4U colour x GU detail. No hue of the parent survives (the first version
     multiplied GU's albedo by the 4U colour change, and GU Diablos' sand yellow showed through on Black Diablos' tail
     club: the user's screenshot 2026-11-29, "fast gelblich");
  4. texels outside every triangle take their neighbours' value (mip padding); the GU alpha stays.
"""
import os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import paths
sys.path.insert(0, paths.GU_PY)
import arcpack, mod as modlib, mod4u2gu, mrl, tex

T_MOD, T_TEX, T_MRL = 0x58A15856, 0x241F5DEB, 0x2749C8A8
# skinned GU formats: s16 pos[3] at 0, f16 uv at this offset (C: fitted against the 4U twins' UVs, median error < 6e-4,
# on GU em007_00 and em008_00)
GU_UV_OFF = {0x14D40022: 20, 0xA8FAB018: 16, 0xC31F201D: 16, 0xD877801B: 16, 0x64593025: 20, 0xB3921020: 20}
GU_RIGID = 0x5E7F2030                                           # f32 pos[3] at 0, f16 uv at 20 (mod4u2gu RIGID_GU)
EDGE_FMTS = (mod4u2gu.EDGE_FMT, 0xDB7DA014, 0xB0983013)         # GU edge meshes (3, 2, 1 weights): no texture
DETAIL_CLIP = (0.35, 2.5)        # GU luminance / its blurred luminance
EPS = 4.0                        # in 0..255 units, keeps the detail of near-black texels stable


def triangles(m, x):
    """a mesh's triangles as vertex indices into its own vertex range"""
    out = []
    for t in mod4u2gu.strip_triangles(m['ib'], x['indexStart'], x['numIndices']):
        r = tuple(i - x['vertexStart'] for i in t)
        if not all(0 <= i < x['numVertices'] for i in r):
            r = tuple(t)
        assert all(0 <= i < x['numVertices'] for i in r), ('index outside the mesh', t, x['vertexStart'])
        out.append(r)
    return np.array(out, np.int64).reshape(-1, 3)


def gu_vertices(d, m, x):
    """(positions, uv) of a GU mesh; uv in GU texture space (u, v down)"""
    st = x['stride']
    base = m['offsets']['vb'] + x['streamOff'] + x['vertexStart'] * st
    v = np.frombuffer(d[base:base + x['numVertices'] * st], np.uint8).reshape(-1, st)
    if x['fmt'] == GU_RIGID:
        pos = np.frombuffer(v[:, :12].tobytes(), '<f4').reshape(-1, 3).astype(np.float64)
        off = 20
    else:
        pos = np.frombuffer(v[:, :6].tobytes(), '<u2').reshape(-1, 3) / 32767.0
        off = GU_UV_OFF[x['fmt']]
    uv = np.frombuffer(v[:, off:off + 4].tobytes(), '<f2').reshape(-1, 2).astype(np.float64)
    return pos, uv


def u4_triangles(d, m, albedo_of, skip_groups):
    """[(material, 4U albedo path, positions (k, 3, 3), uv (k, 3, 2) in image space (u, 1 - v))] of a 4U MOD"""
    out = []
    for x in m['mesh_list']:
        name = m['material_names'][x['material']]
        if name not in albedo_of or x['group'] in skip_groups: continue
        pos, nrm, uv, *_ = mod4u2gu.read_4u_vertices(d, m, x)
        t = triangles(m, x)
        if len(t):
            out.append((name, albedo_of[name], pos[t], np.stack([uv[:, 0], 1.0 - uv[:, 1]], 1)[t]))
    return out


def gu_triangles(d, m):
    """[(material, positions (k, 3, 3), uv (k, 3, 2))] of a GU MOD's textured meshes"""
    out = []
    for x in m['mesh_list']:
        if x['fmt'] in EDGE_FMTS: continue
        pos, uv = gu_vertices(d, m, x)
        t = triangles(m, x)
        if len(t): out.append((m['material_names'][x['material']], pos[t], uv[t]))
    return out


def bary(q, t):
    """barycentric coordinates of the points q (k, 3) on triangle t (3, 3), projected onto its plane"""
    e1, e2 = t[1] - t[0], t[2] - t[0]
    M = np.array([[e1 @ e1, e1 @ e2], [e1 @ e2, e2 @ e2]])
    if abs(np.linalg.det(M)) < 1e-30: return np.full((len(q), 3), 1 / 3)
    r = q - t[0]
    ab = np.linalg.solve(M, np.stack([r @ e1, r @ e2]))
    return np.stack([1 - ab[0] - ab[1], ab[0], ab[1]], 1)


def match(gu_tris, u4_tris, mat_4u, notes, unmatched=(), tol=2e-4, near=48):
    """per GU triangle: (4U albedo path, 4U uv (3, 2) in GU corner order); step 1 of the module docstring. GU materials
    listed in `unmatched` (spec unmatched_gu) are left out (Red Khezu's blood: its map is recoloured as a whole,
    recolour_em003_01.py); every other GU material must be in mat_4u"""
    skipped = sorted({g for g, _, _ in gu_tris if g not in mat_4u})
    assert set(skipped) <= set(unmatched), ('GU materials in neither mat_4u nor unmatched_gu',
                                            sorted(set(skipped) - set(unmatched)))
    if skipped: notes.append('recolour: GU materials not matched (no 4U triangles asked for): %s' % skipped)
    gu_tris = [t for t in gu_tris if t[0] in mat_4u]
    by_set = {}
    for gname in {g for g, _, _ in gu_tris}:
        sel = [(tx, P, U) for name, tx, P, U in u4_tris if name in mat_4u[gname]]
        assert sel, ('no 4U triangles for GU material', gname)
        P4 = np.concatenate([P for _, P, _ in sel]); U4 = np.concatenate([U for _, _, U in sel])
        T4 = np.concatenate([[tx] * len(P) for tx, P, _ in sel])
        by_set[gname] = (P4, U4, T4, P4.mean(1))
    out, n_twin, n_near, n_amb = [], 0, 0, 0
    for gname, P, U in gu_tris:
        P4, U4, T4, C4 = by_set[gname]
        res = []
        for p, ug in zip(P, U):
            cd = ((C4 - p.mean(0)) ** 2).sum(1)
            cand = np.flatnonzero(cd <= (3 * tol) ** 2)
            hit = None
            if len(cand):
                d = np.sqrt(((P4[cand][:, :, None, :] - p[None, None, :, :]) ** 2).sum(-1))   # (k, 4U corner, GU corner)
                ok = (d.min(2) < tol).all(1) & (d.min(1) < tol).all(1)
                twins = np.flatnonzero(ok)
                if len(twins):
                    # several twins (one place, other UVs: Kut-Ku's intact and torn ears, Diablos' body01 / body02
                    # seams): the one whose UVs lie nearest the GU triangle's own (GU kept 4U's layout where it could)
                    pick = [(np.abs(U4[cand[k]][d[k].argmin(0)] - ug).sum(), k) for k in twins]
                    n_amb += len({(T4[cand[k]], tuple(np.round(U4[cand[k]][d[k].argmin(0)].ravel(), 4)))
                                  for k in twins}) > 1
                    k = min(pick)[1]
                    hit = (T4[cand[k]], U4[cand[k]][d[k].argmin(0)]); n_twin += 1
            if hit is None:
                cand = np.argsort(cd)[:near]
                dsum = np.sqrt(((P4[cand][:, :, None, :] - p[None, None, :, :]) ** 2).sum(-1)).min(1).sum(1)
                i = cand[int(np.argmin(dsum))]
                L = np.clip(bary(p, P4[i]), 0, None); L /= L.sum(1, keepdims=True)
                hit = (T4[i], L @ U4[i]); n_near += 1
            res.append(hit)
        out.append((gname, U, res))
    notes.append('recolour: %d GU triangles matched to their 4U twin (corners within %.0e), %d to the nearest whole 4U '
                 'triangle; %d with twins on different UV places' % (n_twin, tol, n_near, n_amb))
    return out


def blur(a, sigma):
    r = int(np.ceil(3 * sigma))
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2); k /= k.sum()
    out = a.astype(np.float64)
    for ax in (0, 1):
        out = sum(w * np.roll(out, s, axis=ax) for s, w in zip(range(-r, r + 1), k))
    return out


def sample(img, u, v):
    """bilinear, wrapping; img (H, W, C), u / v in 0..1 image space"""
    H, W = img.shape[:2]
    x = u * W - 0.5; y = v * H - 0.5
    x0 = np.floor(x).astype(np.int64); y0 = np.floor(y).astype(np.int64)
    fx = (x - x0)[:, None]; fy = (y - y0)[:, None]
    g = lambda yy, xx: img[yy % H, xx % W]
    return ((g(y0, x0) * (1 - fx) + g(y0, x0 + 1) * fx) * (1 - fy) +
            (g(y0 + 1, x0) * (1 - fx) + g(y0 + 1, x0 + 1) * fx) * fy)


def raster(size, matched, maps, gnames):
    """the 4U maps' values over a GU texture of `size` through the matched triangles of the GU materials gnames"""
    H, W = size
    acc = np.zeros((H, W, 3)); cov = np.zeros((H, W), bool)
    for gname, U, res in matched:
        if gname not in gnames: continue
        for (tx, u4), ug in zip(res, U):
            px = ug * [W, H] - 0.5                      # texel centres at integer coords
            x0, y0 = np.floor(px.min(0)).astype(int); x1, y1 = np.ceil(px.max(0)).astype(int)
            x0, y0 = max(x0, -W), max(y0, -H)
            xs, ys = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
            q = np.stack([xs.ravel(), ys.ravel()], 1).astype(np.float64)
            a, b, c = px
            den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(den) < 1e-12: continue
            l0 = ((b[1] - c[1]) * (q[:, 0] - c[0]) + (c[0] - b[0]) * (q[:, 1] - c[1])) / den
            l1 = ((c[1] - a[1]) * (q[:, 0] - c[0]) + (a[0] - c[0]) * (q[:, 1] - c[1])) / den
            l2 = 1 - l0 - l1
            inside = (l0 >= -1e-3) & (l1 >= -1e-3) & (l2 >= -1e-3)
            if not inside.any(): continue
            uv4 = np.stack([l0, l1, l2], 1)[inside] @ u4
            qx = q[inside, 0].astype(int) % W; qy = q[inside, 1].astype(int) % H
            acc[qy, qx] = sample(maps[tx], uv4[:, 0], uv4[:, 1]); cov[qy, qx] = True
    return acc, cov


def fill(acc, cov, steps=4096):
    """texels outside every triangle take the mean of their covered neighbours, ring by ring (wrapping). Only a ring's
    texels are summed, their neighbours added in the same order as whole-image np.roll sums would"""
    acc, cov = acc.copy(), cov.copy()
    H, W = cov.shape
    for _ in range(steps):
        if cov.all(): break
        n = np.zeros(cov.shape, np.uint8)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n += np.roll(cov, (dy, dx), (0, 1))
        ys, xs = np.nonzero(~cov & (n > 0))
        s = np.zeros((len(ys),) + acc.shape[2:])
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            yy, xx = (ys - dy) % H, (xs - dx) % W
            s += acc[yy, xx] * cov[yy, xx][:, None]
        acc[ys, xs] = s / n[ys, xs].astype(np.float64)[:, None]; cov[ys, xs] = True
    return acc


def luma(a):
    return a[..., :3] @ [0.299, 0.587, 0.114]


def recolour(gu_img, colour, scale):
    """albedo = the 4U colour field x the GU map's detail (its luminance over its blurred luminance); GU's alpha kept"""
    y = luma(gu_img.astype(np.float64))
    detail = np.clip((y + EPS) / (blur(y, scale * 0.75) + EPS), *DETAIL_CLIP)
    out = gu_img.copy()
    out[..., :3] = np.clip(np.round(colour * detail[..., None]), 0, 255).astype(np.uint8)
    return out


def build(rom, spec, notes):
    """{GU texture file name: recoloured RGBA uint8 image}. spec: gu_arc (RomFS path), gu_dir (arc path prefix of its
    model, e.g. 'enemy\\\\em007\\\\em007_00\\\\mod\\\\'), gu_models (MOD names), gu_maps {GU albedo name: GU materials
    it serves}, u4_arc (file), u4_models (4U MOD paths of the subspecies), mat_4u {GU material: 4U materials},
    skip_groups, u4_edit (optional {4U albedo path: function(image) -> image}, e.g. a fix of the 4U map), unmatched_gu
    (optional: GU materials left out of the match, their maps made otherwise; every other one needs a mat_4u entry)"""
    G = {(p, t): d for p, t, d in arcpack.read(rom.read(spec['gu_arc']))[1]}
    S = {(p, t): d for p, t, d in arcpack.read(open(spec['u4_arc'], 'rb').read())[1]}
    u4, maps = [], {}
    for path in spec['u4_models']:
        d = S[(path, T_MOD)]
        r = mrl.read(S[(path, T_MRL)])
        m = modlib.parse(d)
        albedo_of = {}
        wanted = {n for v in spec['mat_4u'].values() for n in v}   # only what a GU material reads (Red Khezu's
        for name in m['material_names']:                           # blood meshes: a vertex format read_4u_vertices lacks)
            if name not in wanted: continue
            mm = [x for x in r['mats'] if x['name'] == mrl.name_hash(name)]
            alb = [r['textures'][v - 1][1] for n, k, v in mm[0]['params'] if n == 'tAlbedoMap' and v] if mm else []
            if alb: albedo_of[name] = alb[0]
        for p in set(albedo_of.values()):
            if p not in maps:
                img = tex.decode(S[(p, T_TEX)])
                img = spec.get('u4_edit', {}).get(p, lambda a: a)(img)
                maps[p] = blur(img[..., :3].astype(np.float64), 0.6)
        u4 += u4_triangles(d, m, albedo_of, spec.get('skip_groups', ()))
    gtris = []
    for name in spec['gu_models']:
        d = G[(spec['gu_dir'] + name, T_MOD)]
        gtris += gu_triangles(d, modlib.parse(d))
    matched = match(gtris, u4, spec['mat_4u'], notes, spec.get('unmatched_gu', ()))
    out = {}
    for tname, gnames in spec['gu_maps'].items():
        img = tex.decode(G[(spec['gu_dir'] + tname, T_TEX)])
        acc, cov = raster(img.shape[:2], matched, maps, gnames)
        used = {tx for g, _, res in matched if g in gnames for tx, _ in res}
        scale = max(1.0, max(img.shape[:2]) / max(max(maps[p].shape[:2]) for p in used))
        out[tname] = recolour(img, fill(acc, cov), scale)
        notes.append('recolour: %s %s, %.1f %% of the texels inside a triangle, detail scale %.1f' % (
            tname, img.shape[:2], 100 * cov.mean(), scale))
    return out
