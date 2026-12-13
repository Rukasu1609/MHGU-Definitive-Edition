"""efxpreview.py : offline Blender preview of a GU effect list (EFL): a contact sheet of what its units draw over its life.

  efxpreview.py ARC [EFL_PATH] [--rec PEL_PATH:LIST:ID] [--with ARC2 ...] [--entries 0,2] [--times 5,30,90]
                [--frames N] [--stop F] [--out PNG] [--title TEXT]
      ARC = an arc file or a GU RomFS path (/nativeNX/...); EFL_PATH as the arc stores it (effect\\em\\em071\\em071_00_018).
      --rec takes the EFL, the entry masks (+0x48 / +0x4c) and the offset / rotation / scale of that PEL record (LIST
      0 / 1 / 2); EFL_PATH may then be left out. --with adds arcs to look resources up in (after ARC). --stop = the
      frame the effect is stopped (held particles fade out, repeating bursts end; default 180). Writes
      dump/efxpreview/<EFL name>[_<list>_<id>].png and prints one line per entry (structure only).
  efxpreview.py --4u 4U_ARC EFL_PATH [...]   a 4U EFL (dump/4u/romfs/data/emNNN.arc + the 4U core arcs), converted in
      memory as efl4u2gu converts a port's (no hide_grey_models), then drawn as above: how a port of it would look
  efxpreview.py --overview OUT.png SHEET.png=LABEL ...    sheets side by side, each under its label ('|' = new line)

Needs Blender (`blender` on PATH, or $BLENDER) for the render, run headless (-b, factory settings, Cycles on the CPU):
this file is also the script Blender runs. Rows = effect frames (1/60 s), columns = a 3/4 view and a top view, over a
mid-grey ground (lines every 100 units) with a hunter-size capsule (170 high) beside the effect. Colours are blended
as display values (Blender view transform Raw, textures Non-Color).

What is drawn, from the bytes and the decode in notes (C = traced in code, S = corpus, G = guess; layouts in the
Magnet Spike notes, origin/magnet-spike weapons/magnet_spike/notes/gu-efl-units.md and its fxplace.py / fxlook.py):
- Model units (type 5): the one MOD mesh whose group = the unit's frame (+0x100 bits 12-21 + random, C; the frame
  curve +0x44 is not read), its MRL's tAlbedoMap texture, the UV layer +0x134 scroll (C), scale +0x90 (or the +0x132
  curve) x size (+0x28, rate +0x30, rate x +0x1c per frame: the Billboard rule, G for Models) x element +0x40,
  rotation +0xd0 + speed +0xe8 x age in order +0x100 bits 0-3 (0 and 4 decoded, C), colour = the +0x42 curve or colour
  A / B (+0x40 random mode, C) x intensity +0x20 (C) x vertex colour (x 255 / 127 for FDiffuseVertexColor*, S; 1 for
  materials without it, G), blend = unit byte 3 (0 add, 1 alpha, 5 dst - src x a, 6 dst x (1 - a) - src x a, C).
- Billboards (types 0, 0x13, 0x14 and the Lite class): camera-facing quads of the texture +0x70 cut by the EAN +0x130
  frame (entry +0x50 byte 2, frame +0x54 + speed +0x58 x age, C), side = the frame's texels x size (G), rotation
  +0x170 + speed +0x178 (damping +0x190, C), colour as Models (intensity G), centred (the pivot +0x60 is not used).
  The orientation modes of +0x18 bits 4-7 (gen +0x46 0x17 / 0x2f) are not decoded: every quad faces the camera.
- Life (C): the emit block's fade-in A, hold B, fade-out C (u16 frames + random); the emit type's high nibble fades
  alpha ((1 << n) & 0xaa) or colour (& 0x154). Emit word 3 bit 0 = held until the effect stops (G). Emission: type 1 =
  one particle (C); type 2 = bursts of element +0x48 particles (C), repeated every element +0x68 frames (G) element
  +0x4c times (0 = until the stop, G), at most element +0xc slots alive (C).
- Motion: move kind 5 = the +0x70 position curve (C); kinds 1 / 2 = speed +0x28 along +y turned by the angles +0x10..
  (Rz Ry Rx), the speed + acceleration +0x30 each frame and x damping +0x40 (G); others and the spawn shapes of move
  +0x04 = at the emitter. Element +0xbe sub-block offset added (C). PEL record: offset, rotation (degrees, Rz Ry Rx, G),
  scale; joint and owner ignored (the effect sits at the origin); its recolour (+0x70 == 1) applied to Billboards only
  (efl4u2gu: GU's recolour does not reach Model units, S).
- Polygon units (type 2), G from their fields only: the Billboard head and a world quad of +0x1c0 x +0x1c8 (value,
  range) x size in the x / y plane, turned by (+0x170, +0x178, +0x180) + age x (+0x188, +0x190, +0x198) (value, range
  pairs, order Rz Ry Rx; 4U's ground decals carry x = pi / 2, most GU polygons 0).
- Not drawn (labelled box at the emitter, listed on the sheet): Polyline, Line, Texline, Trail and every
  other unit type; screen filters, lights, nodes and forces are listed without a box. Random ranges use one fixed
  draw per particle. No depth sorting beyond Cycles' own, no fog, lighting, soft particles or screen distortion.
"""
import json, math, os, shutil, struct, subprocess, sys, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
TYPES = {0: 'Billboard', 1: 'Polyline', 2: 'Polygon', 3: 'Texline', 4: 'Line', 5: 'Model', 6: 'PrimModel',
         7: 'LensFlare', 8: 'MassBillboard', 9: 'Filter', 0xa: 'Light', 0xb: 'Hit', 0xc: 'Polyline', 0xd: 'Texline',
         0xe: 'Line', 0xf: 'PolygonStrip', 0x10: 'Custom', 0x11: 'ClothPolygon', 0x12: 'Adhesion',
         0x13: 'BillboardStrip', 0x14: 'SizeBillboard', 0x15: 'LightShaft', 0x16: 'Point', 0x17: 'AxisPolygon',
         0x18: 'Force', 0x19: 'Node', 0x1a: 'Trail'}
BILLBOARDS = (0, 0x13, 0x14)
NO_GEOMETRY = (9, 0xa, 0xb, 0x18, 0x19)          # filter, light, hit, force, node: nothing to draw in the world
BLENDS = {0: 'add', 1: 'alpha', 5: 'sub', 6: 'revsub'}
# MOD vertex format -> (f16 UV offset, u8 RGBA offset or None); f32 position at 0 in all (stage4u2gu.py, efl4u2gu.py,
# mod4u2gu.py RIGID_GU)
FORMATS = {0x207D603B: (16, 20), 0xA7D7D03A: (16, None), 0x5E7F2030: (20, None)}
VIEWS = (('3/4', 35.0, 35.0), ('top', 0.0, 89.9))   # (name, yaw, pitch) in degrees
CELL = 300
HUNTER = (25.0, 170.0)                             # capsule radius, height (GU units = cm)


# ------------------------------------------------------------------------------------------------ data side

def rnd(*key):
    """a fixed draw in [0, 1) per particle and field: the game's random table is not reproduced"""
    return (zlib.crc32(repr(key).encode()) & 0xFFFFFF) / float(0x1000000)


def load(specs):
    sys.path.insert(0, HERE)
    import arcdiff
    out = {}
    for s in specs:
        for p, t, d in arcdiff.read_arc(s):
            out.setdefault((p, t), d)
    return out


def load_4u(arc, efl_path):
    """a 4U EFL and what it names, converted in memory as efl4u2gu converts a port's (convert_efl + resources; no
    hide_grey_models): GU's draw of the converted bytes, not 4U's own renderer"""
    sys.path.insert(0, HERE)
    import efl4u2gu as E
    S = E.sources(arc, [])
    if (efl_path, E.T['EFL']) not in S:
        raise SystemExit('no 4U EFL %s in %s or the 4U core arcs' % (efl_path, arc))
    d4, log = S[(efl_path, E.T['EFL'])], []
    G = {(efl_path, E.T['EFL']): E.convert_efl(d4, log)}
    conv = {'TEX': {}, 'EAN': {}, 'MRL': {}, 'MOD': {}}
    E.resources(S, set(E.efl_paths(d4)), conv, log, {}, {efl_path: G[(efl_path, E.T['EFL'])]})
    for k, files in conv.items():
        for p, d in files.items(): G[(p, E.T[k])] = d
    return G


def pel_record(G, spec):
    """PEL_PATH:LIST:ID -> the record's fields (layout: efl4u2gu.pel_lists, body offsets as fxsheet.py / fxplace.py)"""
    import efl4u2gu as E
    path, lst, rid = spec.rsplit(':', 2)
    if (path, E.T['PEL']) not in G:
        raise SystemExit('no PEL %s in the arcs given' % path)
    n, body = E.pel_lists(G[(path, E.T['PEL'])])[int(lst)]
    i = 0
    for _ in range(n):
        L = body[i]; efl = body[i + 1:i + 1 + L].decode('ascii'); r = body[i + 3 + L:i + 3 + L + 160]
        if struct.unpack_from('<H', r, 0x30)[0] == int(rid):
            return dict(spec='%s list %s id %s' % (path.split('\\')[-1], lst, rid), efl=efl,
                        pos=struct.unpack_from('<3f', r, 0), rot=struct.unpack_from('<3f', r, 0x10),
                        scale=struct.unpack_from('<3f', r, 0x20), joint=struct.unpack_from('<H', r, 0x32)[0],
                        masks=struct.unpack_from('<II', r, 0x48), rgba=r[0x60:0x64], factor=struct.unpack_from('<f', r, 0x68)[0],
                        recolour=r[0x70], mode=r[0x71])
        i += 3 + L + 160
    raise SystemExit('PEL %s list %s has no record %s' % (path, lst, rid))


def rx(a): c, s = math.cos(a), math.sin(a); return [[1, 0, 0], [0, c, -s], [0, s, c]]
def ry(a): c, s = math.cos(a), math.sin(a); return [[c, 0, s], [0, 1, 0], [-s, 0, c]]
def rz(a): c, s = math.cos(a), math.sin(a); return [[c, -s, 0], [s, c, 0], [0, 0, 1]]


def euler(r, order):
    """GU 0x321694 as a column matrix (fxplace.gu_euler): order 0 -> Rz Ry Rx, 4 -> Ry Rx Rz"""
    import numpy as np
    x, y, z = r
    if order == 4: return np.array(ry(y)) @ np.array(rx(x)) @ np.array(rz(z))
    return np.array(rz(z)) @ np.array(ry(y)) @ np.array(rx(x))


class Effect:
    def __init__(self, G, efl_path, rec=None):
        import efl4u2gu as E
        self.E, self.G, self.rec, self.notes, self.tex, self.pngs = E, G, rec, [], {}, {}
        if (efl_path, E.T['EFL']) not in G:
            raise SystemExit('no EFL %s in the arcs given' % efl_path)
        self.path = efl_path
        self.d = d = G[(efl_path, E.T['EFL'])]
        if d[:4] != b'EFL\0':
            raise SystemExit('%s: not an EFL' % efl_path)
        self.n = struct.unpack_from('<H', d, 0x10)[0]

    # ---- raw access
    def blocks(self, i):
        return [(w & 0xFF, (w >> 8) + 0x30) for w in struct.unpack_from('<4I', self.d, 0x30 + 16 * i)]

    def f(self, o): return struct.unpack_from('<f', self.d, o)[0]
    def u32(self, o): return struct.unpack_from('<I', self.d, o)[0]
    def u16(self, o): return struct.unpack_from('<H', self.d, o)[0]
    def text(self, o, n): return self.d[o:o + n].split(b'\0')[0].decode('ascii', 'replace')

    def kept(self, i):
        """0x9be8c4 (C): a record builds entry i when element +0 & mask0 and element +4 & mask1"""
        if not self.rec: return True
        eo = self.blocks(i)[0][1]
        return bool(self.u32(eo) & self.rec['masks'][0] and self.u32(eo + 4) & self.rec['masks'][1])

    def curve(self, o, age, kind):
        """unit curve at o: header count | 2 << 8 | flags << 24 (bit 30 = loop), keys {u32 time, ...}: 'rgba' {a, b}
        (lerp by the particle's draw, here its mean), 'f' {value, range}, 'v3' {x, rx, y, ry, z, rz}; linear (G)"""
        import numpy as np
        h = self.u32(o)
        n, size = h & 0xFF, {'rgba': 12, 'f': 12, 'v3': 28}[kind]
        keys = []
        for k in range(n):
            a = o + 4 + size * k
            t = self.u32(a) & 0x7FFFFFFF
            if kind == 'rgba':
                v = (np.frombuffer(self.d[a + 4:a + 8], np.uint8).astype(float) +
                     np.frombuffer(self.d[a + 8:a + 12], np.uint8)) / 510.0
            elif kind == 'f':
                v = np.array([self.f(a + 4) + 0.5 * self.f(a + 8)])
            else:
                v = np.array([self.f(a + 4 + 8 * j) + 0.5 * self.f(a + 8 + 8 * j) for j in range(3)])
            keys.append((t, v))
        if not keys: return None
        if h >> 30 & 1 and keys[-1][0] > 0: age = age % keys[-1][0]
        if age <= keys[0][0]: return keys[0][1]
        for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
            if age <= t1:
                return v0 + (v1 - v0) * ((age - t0) / (t1 - t0) if t1 > t0 else 1.0)
        return keys[-1][1]

    # ---- particles
    def particles(self, i, stop):
        """[(birth, (A, B, C), seed)] of entry i"""
        (te, eo), _, (tp, po), _ = self.blocks(i)
        slots = max(1, self.u16(eo + 0xc))
        lives = []
        def life(seed):
            w = struct.unpack_from('<3I', self.d, po)
            a, b, c = [(x & 0xFFFF) + int(rnd(seed, k) * (((x >> 16) & 0xFFFF) + 1)) for k, x in enumerate(w)]
            return a, b, c
        if tp & 0xF == 2:
            per = self.u16(eo + 0x48) + int(rnd(i, 'n') * (self.u16(eo + 0x4a) + 1))
            reps, gap = self.u16(eo + 0x4c), self.f(eo + 0x68)
            t, k = 0, 0
            while True:
                for j in range(per):
                    alive = [b for b, (A, B, C), s in lives if b + A + B + C > t]
                    if len(alive) < slots:
                        seed = (i, k, j); lives.append((t, life(seed), seed))
                k += 1
                if gap <= 0 or (reps and k >= reps) or t + gap >= stop: break
                t += int(gap)
        else:
            if tp & 0xF != 1: self.notes.append('entry %d: emit type %#x read as one particle (G)' % (i, tp))
            lives.append((0, life((i, 0, 0)), (i, 0, 0)))
        held = self.u32(po + 0xc) & 1
        out = []
        for b, (A, B, C), s in lives:
            if held: B = max(B, stop - b - A)
            out.append((b, (A, B, C), s))
        return out

    def fade(self, i, age, abc):
        A, B, C = abc
        k = age / A if age < A and A else 1.0 if age < A + B else 1.0 - (age - A - B) / C if C else 0.0
        n = self.blocks(i)[2][0] >> 4
        return (max(0.0, min(1.0, k)), 'alpha' if (1 << n) & 0xAA else 'colour' if (1 << n) & 0x154 else None)

    def colour(self, i, age, seed, uo):
        """RGBA 0..1 x intensity (+0x20), before the fade"""
        import numpy as np
        co = self.u16(uo + 0x42)
        c = self.curve(uo + co, age, 'rgba') if co else None
        if c is None:
            A = np.frombuffer(self.d[uo + 0x48:uo + 0x4c], np.uint8).astype(float) / 255.0
            B = np.frombuffer(self.d[uo + 0x4c:uo + 0x50], np.uint8).astype(float) / 255.0
            m = self.d[uo + 0x40]
            if m & 0xF:
                c = A + (B - A) * (np.array([rnd(seed, 'c', k) for k in range(4)]) if m & 0x10 else rnd(seed, 'c'))
            elif m & 0x20:
                c = B if rnd(seed, 'c') >= 0.5 else A
            else:
                c = A
        k = self.f(uo + 0x20)
        return np.array([c[0] * k, c[1] * k, c[2] * k, c[3]])

    def position(self, i, age, seed):
        import numpy as np
        (te, eo), _, _, (tm, mo) = self.blocks(i)
        p = np.zeros(3)
        so = self.u16(eo + 0xbe)
        if so: p += [self.f(eo + so + 4 * k) for k in range(3)]
        kind = tm & 0xF
        if kind == 5:
            c = self.curve(mo + self.u32(mo + 0x70), age, 'v3')
            if c is not None: p += c
        elif kind in (1, 2):
            ang = [self.f(mo + 0x10 + 8 * k) + rnd(seed, 'a', k) * self.f(mo + 0x14 + 8 * k) for k in range(3)]
            d = euler(ang, 0) @ np.array([0.0, 1.0, 0.0])
            v = self.f(mo + 0x28) + rnd(seed, 'v') * self.f(mo + 0x2c)
            acc = self.f(mo + 0x30) + rnd(seed, 'g') * self.f(mo + 0x34)
            damp = self.f(mo + 0x40) + rnd(seed, 'd') * self.f(mo + 0x44)
            s = 0.0
            for _ in range(int(age)):
                s += v; v = (v + acc) * damp
            p += d * s
        return p

    def size(self, i, age, seed, uo):
        """size + rate, rate x +0x1c per frame (0xa6a2d0, C), or the +0x3a curve; x element +0x40"""
        eo = self.blocks(i)[0][1]
        g = self.f(eo + 0x40) + rnd(seed, 'e') * self.f(eo + 0x44)
        cv = self.u16(uo + 0x3a)
        if cv and self.blocks(i)[1][0] != 5:
            return self.curve(uo + cv, age, 'f')[0] * g
        s = self.f(uo + 0x28) + rnd(seed, 's') * self.f(uo + 0x2c)
        r = self.f(uo + 0x30) + rnd(seed, 'r') * self.f(uo + 0x34)
        q = self.f(uo + 0x1c)
        s += r * (age if abs(q - 1.0) < 1e-6 else (1.0 - q ** age) / (1.0 - q))
        return s * g

    # ---- resources
    def png(self, path, work):
        """decoded texture -> PNG in work (cached), None when missing"""
        import tex
        from PIL import Image
        if path in self.pngs: return self.pngs[path]
        d = self.G.get((path, self.E.T['TEX']))
        out = None
        if d is not None:
            out = os.path.join(work, 'tex_%08x.png' % (zlib.crc32(path.encode()) & 0xFFFFFFFF))
            img = tex.decode(d)
            Image.fromarray(img, 'RGBA' if img.shape[2] == 4 else 'RGB').save(out)
            self.tex[path] = img.shape[1], img.shape[0]
        self.pngs[path] = out
        return out

    def model(self, path, mi):
        """(MOD, albedo texture path, vertex colour factor) of material mi, or a reason it cannot draw (the MRL material
        of the MOD's material name: crc32(name) ^ ~0, mod.py)"""
        import mod as modlib, mrl
        E = self.E
        if (path, E.T['MOD']) not in self.G: return 'no MOD %s' % path
        if (path, E.T['MRL']) not in self.G: return 'no MRL %s' % path
        m = modlib.parse(self.G[(path, E.T['MOD'])])
        r = mrl.read(self.G[(path, E.T['MRL'])])
        h = mrl.name_hash(m['material_names'][mi]) if mi < len(m['material_names']) else None
        mat = next((x for x in r['mats'] if x['name'] == h), None)
        if mat is None: return 'MRL %s lacks material %s' % (path, m['material_names'][mi] if h else mi)
        ti = [v for n, t, v in mat['params'] if n == 'tAlbedoMap']
        texp = r['textures'][ti[0] - 1][1] if ti and 0 < ti[0] <= len(r['textures']) else None
        vc = 1.0
        for n, t, v in mat['params']:
            if n == 'FDiffuse' and (v >> 12) == (zlib.crc32(b'FDiffuseVertexColorMD') ^ 0xFFFFFFFF) & 0xFFFFF:
                vc = 255.0 / 127.0
        return m, texp, vc

    # ---- draw items at effect time t
    def items(self, t, stop, work, entries=None):
        import numpy as np
        import mod4u2gu
        out, missing = [], []
        Rrec, Trec, Srec = np.eye(3), np.zeros(3), np.ones(3)
        if self.rec:
            Rrec = euler([math.radians(a) for a in self.rec['rot']], 0)
            Trec, Srec = np.array(self.rec['pos']), np.array(self.rec['scale'])
        world = lambda P: (np.asarray(P) * Srec) @ Rrec.T + Trec
        for i in range(self.n):
            if entries is not None and i not in entries or not self.kept(i): continue
            (te, eo), (tu, uo), _, _ = self.blocks(i)
            for birth, abc, seed in self.particles(i, stop):
                age = t - birth
                if age < 0 or age >= sum(abc): continue
                k, mode = self.fade(i, age, abc)
                pos = self.position(i, age, seed)
                if tu in NO_GEOMETRY: continue
                blend = BLENDS.get(self.d[uo + 3], 'alpha')
                col = self.colour(i, age, seed, uo)
                if mode == 'alpha': col[3] *= k
                elif mode == 'colour': col[:3] *= k
                if tu == 5:
                    path = self.text(uo + 0x50, 0x40)
                    if (path, self.E.T['MOD']) not in self.G:
                        missing.append((i, 'no MOD %s' % path)); out.append(self.box(i, world(pos), 'no MOD')); continue
                    import mod as modlib
                    fr = (self.u32(uo + 0x100) >> 12 & 0x3FF) + int(rnd(seed, 'f') * ((self.u32(uo + 0x100) >> 22) + 1))
                    meshes = modlib.parse(self.G[(path, self.E.T['MOD'])])['mesh_list']
                    me = next((x for x in meshes if x['group'] == fr), None)
                    if me is None:
                        self.note('entry %d: no mesh of group %d, mesh 0 drawn (effect mode, S)' % (i, fr)); me = meshes[0]
                    r = self.model(path, me['material'])
                    if isinstance(r, str):
                        missing.append((i, r)); out.append(self.box(i, world(pos), r)); continue
                    m, texp, vc = r
                    raw = self.G[(self.text(uo + 0x50, 0x40), self.E.T['MOD'])]
                    st = me['stride']
                    tris = np.array(mod4u2gu.strip_triangles(m['ib'], me['indexStart'], me['numIndices']), np.int64)
                    if not len(tris): continue
                    lo, hi = int(tris.min()), int(tris.max()) + 1
                    base = m['offsets']['vb'] + me['streamOff']
                    V = np.frombuffer(raw, np.uint8, hi * st, base).reshape(-1, st)[lo:]
                    tris = tris - lo
                    uvo, cio = FORMATS.get(me['fmt'], (16, 20 if st >= 24 else None))
                    if me['fmt'] not in FORMATS:
                        self.note('entry %d: vertex format %#x read as f32 position, f16 UV +16 (G)' % (i, me['fmt']))
                    P = V[:, 0:12].copy().view('<f4').reshape(-1, 3).astype(float)
                    UV = V[:, uvo:uvo + 4].copy().view('<f2').reshape(-1, 2).astype(float)
                    VC = V[:, cio:cio + 4].astype(float) / 255.0 * [vc, vc, vc, 1.0] if cio else np.ones((len(P), 4))
                    sc = self.u16(uo + 0x132)
                    S3 = (self.curve(uo + sc, age, 'v3') if sc else
                          np.array([self.f(uo + 0x90 + 8 * j) + rnd(seed, 'S', j) * self.f(uo + 0x94 + 8 * j) for j in range(3)]))
                    S3 = S3 * self.size(i, age, seed, uo)
                    rot = [self.f(uo + 0xd0 + 8 * j) + rnd(seed, 'R', j) * self.f(uo + 0xd4 + 8 * j) +
                           age * (self.f(uo + 0xe8 + 8 * j) + rnd(seed, 'W', j) * self.f(uo + 0xec + 8 * j)) for j in range(3)]
                    order = self.u32(uo + 0x100) & 0xF
                    if order not in (0, 4): self.note('entry %d: Euler order %d not decoded, drawn as order 0' % (i, order))
                    P = world(pos + (P * S3) @ euler(rot, order).T)
                    vb = self.u16(uo + 0x134)
                    if vb:
                        u0, ur, v0, vr, du, dur, dv, dvr, damp = struct.unpack_from('<9f', self.d, uo + vb)
                        kk = age if abs(damp - 1.0) < 1e-6 else (1 - damp ** age) / (1 - damp)
                        UV = UV + (math.fmod(u0 + rnd(seed, 'u') * ur + (du + rnd(seed, 'du') * dur) * kk, 1.0),
                                   math.fmod(v0 + rnd(seed, 'v') * vr + (dv + rnd(seed, 'dv') * dvr) * kk, 1.0))
                    png = self.png(texp, work) if texp else None
                    if texp and not png: missing.append((i, 'no TEX %s' % texp))
                    out.append(dict(entry=i, verts=P.round(3).tolist(), tris=tris.tolist(),
                                    uvs=np.c_[UV[:, 0], 1.0 - UV[:, 1]].round(5).tolist(),
                                    cols=(VC * col).round(4).tolist(), tex=png, blend=blend))
                elif tu in BILLBOARDS:
                    if self.rec and self.rec['recolour'] == 1: col = self.recolour(col)
                    texp = self.text(uo + 0x70, 0xc0)
                    png = self.png(texp, work)
                    if not png:
                        missing.append((i, 'no TEX %s' % texp)); out.append(self.box(i, world(pos), 'no TEX')); continue
                    u0, v0, u1, v1, w, h = self.ean_frame(uo, age, seed, texp)
                    side = self.size(i, age, seed, uo)
                    a = self.f(uo + 0x170) + rnd(seed, 'b') * self.f(uo + 0x174)
                    wv = self.f(uo + 0x178) + rnd(seed, 'w') * self.f(uo + 0x17c)
                    q = self.f(uo + 0x190)
                    a += wv * (age if abs(q - 1.0) < 1e-6 or q == 0 else (1 - q ** age) / (1 - q))
                    out.append(dict(entry=i, sprite=world(pos).round(3).tolist(), w=w * side * Srec[0],
                                    h=h * side * Srec[1], angle=a, uv=[u0, 1.0 - v1, u1, 1.0 - v0],
                                    col=col.round(4).tolist(), tex=png, blend=blend))
                elif tu == 2:
                    # Polygon (G, from its fields only): the Billboard head (texture, EAN, colour, size) and a quad of
                    # +0x1c0 x +0x1c8 (value, range) in the x / y plane x size, turned by (+0x170, +0x178, +0x180)
                    # + age x (+0x188, +0x190, +0x198) (value, range pairs; x = pi / 2 in 4U's ground decals)
                    texp = self.text(uo + 0x70, 0xc0)
                    png = self.png(texp, work)
                    if not png:
                        missing.append((i, 'no TEX %s' % texp)); out.append(self.box(i, world(pos), 'no TEX')); continue
                    u0, v0, u1, v1, _, _ = self.ean_frame(uo, age, seed, texp)
                    side = self.size(i, age, seed, uo)
                    hw = 0.5 * side * (self.f(uo + 0x1c0) + rnd(seed, 'pw') * self.f(uo + 0x1c4))
                    hh = 0.5 * side * (self.f(uo + 0x1c8) + rnd(seed, 'ph') * self.f(uo + 0x1cc))
                    rot = [self.f(uo + 0x170 + 8 * j) + rnd(seed, 'R', j) * self.f(uo + 0x174 + 8 * j) +
                           age * (self.f(uo + 0x188 + 8 * j) + rnd(seed, 'W', j) * self.f(uo + 0x18c + 8 * j)) for j in range(3)]
                    Q = np.array([[-hw, -hh, 0], [hw, -hh, 0], [hw, hh, 0], [-hw, hh, 0]]) @ euler(rot, 0).T + pos
                    if self.rec and self.rec['recolour'] == 1: col = self.recolour(col)
                    out.append(dict(entry=i, verts=world(Q).round(3).tolist(), tris=[[0, 1, 2], [0, 2, 3]],
                                    uvs=[[u0, 1 - v1], [u1, 1 - v1], [u1, 1 - v0], [u0, 1 - v0]],
                                    cols=[col.round(4).tolist()] * 4, tex=png, blend=blend))
                else:
                    out.append(self.box(i, world(pos), TYPES.get(tu, hex(tu))))
        return out, missing

    def box(self, i, p, why):
        return dict(entry=i, box=[float(x) for x in p], label=why)

    def note(self, s):
        if s not in self.notes: self.notes.append(s)

    def recolour(self, col):
        """PEL recolour (fxsheet.py's reading): mode 0 RGBA lerp, 1 replace, 2 multiply, 3 RGB lerp by +0x68"""
        import numpy as np
        c = np.frombuffer(self.rec['rgba'], np.uint8).astype(float) / 255.0
        m, f = self.rec['mode'], self.rec['factor']
        if m == 1: return c.copy()
        if m == 2: return col * c
        if m == 3: return np.r_[col[:3] + (c[:3] - col[:3]) * f, col[3]]
        return col + (c - col) * f

    def ean_frame(self, uo, age, seed, texp):
        """(u0, v0, u1, v1 top-down, frame w, h in texels) of a Billboard's EAN frame (layout efl4u2gu, C)"""
        w0, h0 = self.tex.get(texp, (256, 256))
        ean = self.G.get((self.text(uo + 0x130, 0x40), self.E.T['EAN']))
        if not ean: return 0.0, 0.0, 1.0, 1.0, w0, h0
        n = struct.unpack_from('<I', ean, 0xc)[0] & 0xFFFFFF
        b = self.d[uo + 0x50 + 2] + int(rnd(seed, 'E') * (self.d[uo + 0x50 + 3] + 1))
        e = 0x10 + 32 * min(b, max(n - 1, 0))          # entries of 8 u32 from +0x10, data offsets from +0x10
        off, cnt = struct.unpack_from('<2I', ean, e)
        cnt &= 0xFFFF
        fr = self.u16(uo + 0x54) + int(rnd(seed, 'F') * (self.u16(uo + 0x56) + 1)) + int(self.f(uo + 0x58) * age)
        fo = 0x10 + off + 24 * (fr % max(cnt, 1))
        if fo + 24 > len(ean): return 0.0, 0.0, 1.0, 1.0, w0, h0
        wh = struct.unpack_from('<I', ean, fo + 4)[0]
        u0, v0, u1, v1 = struct.unpack_from('<4f', ean, fo + 8)
        return u0, v0, u1, v1, (wh & 0xFFFF) or w0, (wh >> 16) or h0

    def summary(self, stop):
        lines = []
        for i in range(self.n):
            (te, eo), (tu, uo), (tp, po), (tm, mo) = self.blocks(i)
            what = self.text(uo + 0x50, 0x40) if tu == 5 else self.text(uo + 0x70, 0xc0) if tu in BILLBOARDS else ''
            ps = self.particles(i, stop)
            w = struct.unpack_from('<3I', self.d, po)
            lines.append('e%-2d %-12s %-6s %s  life %d+%d+%d%s  %d particle(s) by f%d  %s' % (
                i, TYPES.get(tu, hex(tu)) + ('L' if tm & 0x10 else ''), BLENDS.get(self.d[uo + 3], 'b%d' % self.d[uo + 3]),
                'kept' if self.kept(i) else 'NOT KEPT', w[0] & 0xFFFF, w[1] & 0xFFFF, w[2] & 0xFFFF,
                ' held' if self.u32(po + 0xc) & 1 else '', len(ps), max(b for b, _, _ in ps), what.split('\\')[-1]))
        return lines


# ------------------------------------------------------------------------------------------------ driver

def blender():
    exe = os.environ.get('BLENDER') or shutil.which('blender')
    if not exe:
        raise SystemExit('Blender not found: put blender on PATH or set BLENDER')
    return exe


def frame_box(frames):
    """(centre, radius) of everything drawn, at least the hunter's reach"""
    import numpy as np
    pts = [np.zeros(3), np.array([0.0, HUNTER[1], 0.0])]
    for items in frames:
        for it in items:
            if 'verts' in it: pts += list(np.asarray(it['verts']))
            elif 'sprite' in it:
                c, r = np.asarray(it['sprite']), 0.5 * max(it['w'], it['h'])
                pts += [c - r, c + r]
            else: pts.append(np.asarray(it['box']))
    P = np.array(pts)
    lo, hi = P.min(0), P.max(0)
    return ((lo + hi) / 2).tolist(), max(float(np.linalg.norm(hi - lo)) / 2, 150.0)


def preview(arcs, efl_path=None, rec=None, entries=None, times=None, frames=5, stop=180, out=None, title=None,
            u4=False):
    sys.path.insert(0, HERE)
    import paths
    from PIL import Image, ImageDraw, ImageFont
    if u4 and (rec or not efl_path): raise SystemExit('--4u takes an EFL path (4U has no PEL records)')
    G = load_4u(arcs[0], efl_path) if u4 else load(arcs)
    r = pel_record(G, rec) if rec else None
    efl_path = efl_path or (r and r['efl'])
    if not efl_path: raise SystemExit('give an EFL path or --rec')
    fx = Effect(G, efl_path, r)
    name = efl_path.split('\\')[-1] + ('_%s_%s' % tuple(rec.rsplit(':', 2)[1:]) if rec else '') + ('_4u' if u4 else '')
    outdir = os.path.join(paths.DUMP, 'efxpreview')
    out = out or os.path.join(outdir, name + '.png')
    work = os.path.join(outdir, 'work', os.path.splitext(os.path.basename(out))[0])
    os.makedirs(work, exist_ok=True)
    lines = fx.summary(stop)
    for l in lines: print(l)
    if times is None:
        ends = [b + sum(abc) for i in range(fx.n) if fx.kept(i) and (entries is None or i in entries)
                for b, abc, _ in fx.particles(i, stop)]
        end = min(max(ends or [60]), stop + 120)
        times = sorted({max(1, int(round(end * (k + 0.5) / frames))) for k in range(frames)})
    shots, missing = [], {}
    for t in times:
        items, miss = fx.items(t, stop, work, entries)
        for e, why in miss: missing.setdefault(why, set()).add(e)
        shots.append(items)
    centre, radius = frame_box(shots)
    hunter = [centre[0] + radius * 0.75, 0.0, centre[2] + radius * 0.35]
    job = dict(cell=CELL, centre=centre, radius=radius, hunter=hunter, hunter_size=HUNTER, views=VIEWS, renders=[])
    for t, items in zip(times, shots):
        job['renders'].append(dict(t=t, items=items, out=[os.path.join(work, 'f%03d_v%d.png' % (t, v))
                                                          for v in range(len(VIEWS))]))
    jp = os.path.join(work, 'job.json')
    with open(jp, 'w', encoding='utf-8') as fh: json.dump(job, fh)
    res = subprocess.run([blender(), '-b', '--factory-startup', '--python-exit-code', '1', '-P', os.path.abspath(__file__),
                          '--', jp], capture_output=True, text=True)
    if res.returncode:
        raise SystemExit('Blender failed (%d):\n%s\n%s' % (res.returncode, res.stdout[-3000:], res.stderr[-3000:]))
    # the sheet
    font = ImageFont.load_default(size=13)
    head = [title or '', '%s%s  (%s)' % (efl_path, ' (4U, converted by efl4u2gu)' if u4 else '', r['spec'] + ', masks %#x %#x, offset %s' % (
        r['masks'][0], r['masks'][1], [round(x) for x in r['pos']]) if r else 'every entry, at the origin')]
    head += lines
    head += ['not drawn: %s (entries %s)' % (k, sorted(v)) for k, v in sorted(missing.items())]
    boxes = sorted({'e%d %s' % (it['entry'], it['label']) for items in shots for it in items if 'box' in it})
    if boxes: head.append('placeholder boxes (type not decoded): ' + ', '.join(boxes))
    head += fx.notes
    head.append('ground lines every 100 units; capsule = hunter (170); view span %.0f units; stop at f%d' % (2.2 * radius, stop))
    head = [h for h in head if h]
    H0 = 16 * len(head) + 8
    W = CELL * len(VIEWS)
    sheet = Image.new('RGB', (max(W, 760), H0 + (CELL + 18) * len(times)), (30, 30, 30))
    dr = ImageDraw.Draw(sheet)
    for k, h in enumerate(head): dr.text((6, 4 + 16 * k), h, fill=(235, 235, 235), font=font)
    for row, rj in enumerate(job['renders']):
        y = H0 + row * (CELL + 18)
        for v, p in enumerate(rj['out']):
            sheet.paste(Image.open(p).convert('RGB'), (v * CELL, y + 18))
            n = sum(1 for it in rj['items'] if 'box' not in it)
            dr.text((v * CELL + 6, y + 2), 'f%d  %s  %d drawn' % (rj['t'], VIEWS[v][0], n), fill=(255, 255, 255), font=font)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    sheet.save(out)
    print('sheet', out)
    return out


def overview(out, specs):
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.load_default(size=15)
    ims = []
    for s in specs:
        p, _, label = s.partition('=')
        ims.append((Image.open(p).convert('RGB'), label.split('|')))
    hh = 20 * max(len(l) for _, l in ims) + 8
    W = sum(im.width for im, _ in ims) + 8 * (len(ims) - 1)
    H = hh + max(im.height for im, _ in ims)
    sheet = Image.new('RGB', (W, H), (15, 15, 15))
    dr = ImageDraw.Draw(sheet)
    x = 0
    for im, label in ims:
        for k, l in enumerate(label): dr.text((x + 6, 4 + 20 * k), l, fill=(255, 230, 120), font=font)
        sheet.paste(im, (x, hh)); x += im.width + 8
    sheet.save(out)
    print('overview', out)


# ------------------------------------------------------------------------------------------------ Blender side

def bpy_main(jp):
    import bpy
    from mathutils import Vector
    with open(jp, encoding='utf-8') as fh: job = json.load(fh)
    B = lambda p: (p[0], -p[2], p[1])                 # GU y-up -> Blender z-up (a rotation: handedness kept)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = 24
    sc.cycles.use_denoising = False
    sc.cycles.transparent_max_bounces = 256
    sc.cycles.max_bounces = 0
    sc.render.film_transparent = False
    sc.view_settings.view_transform = 'Raw'
    sc.render.resolution_x = sc.render.resolution_y = job['cell']
    sc.render.image_settings.file_format = 'PNG'
    sc.world = bpy.data.worlds.new('w')
    sc.world.color = (0.0, 0.0, 0.0)
    images = {}

    def material(name, tex, blend, flat=None):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree; N, L = nt.nodes, nt.links
        N.clear()
        o = N.new('ShaderNodeOutputMaterial')
        em = N.new('ShaderNodeEmission')
        tr = N.new('ShaderNodeBsdfTransparent')
        if flat is not None:
            rgb, alpha = None, None
            em.inputs[0].default_value = flat[:3] + [1.0]
        else:
            at = N.new('ShaderNodeVertexColor'); at.layer_name = 'Col'
            mul = N.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.clamp_result = True
            mul.inputs['Factor'].default_value = 1.0
            am = N.new('ShaderNodeMath'); am.operation = 'MULTIPLY'; am.use_clamp = True
            if tex:
                if tex not in images:
                    images[tex] = bpy.data.images.load(tex)
                    images[tex].colorspace_settings.name = 'Non-Color'
                ti = N.new('ShaderNodeTexImage'); ti.image = images[tex]; ti.extension = 'REPEAT'
                L.new(ti.outputs['Color'], mul.inputs['A']); L.new(ti.outputs['Alpha'], am.inputs[0])
            else:
                mul.inputs['A'].default_value = (1, 1, 1, 1); am.inputs[0].default_value = 1.0
            L.new(at.outputs['Color'], mul.inputs['B']); L.new(at.outputs['Alpha'], am.inputs[1])
            L.new(mul.outputs['Result'], em.inputs['Color'])
            alpha = am.outputs[0]
        if flat is not None:
            f = N.new('ShaderNodeValue'); f.outputs[0].default_value = flat[3]; alpha = f.outputs[0]
        if blend in ('add', 'sub'):
            neg = N.new('ShaderNodeMath'); neg.operation = 'MULTIPLY'
            neg.inputs[1].default_value = 1.0 if blend == 'add' else -1.0
            L.new(alpha, neg.inputs[0]); L.new(neg.outputs[0], em.inputs['Strength'])
            sh = N.new('ShaderNodeAddShader')
            L.new(tr.outputs[0], sh.inputs[0]); L.new(em.outputs[0], sh.inputs[1])
        else:
            em.inputs['Strength'].default_value = -1.0 if blend == 'revsub' else 1.0
            sh = N.new('ShaderNodeMixShader')
            L.new(alpha, sh.inputs[0]); L.new(tr.outputs[0], sh.inputs[1]); L.new(em.outputs[0], sh.inputs[2])
        L.new(sh.outputs[0], o.inputs[0])
        return m

    def mesh(name, verts, tris, uvs=None, cols=None, mat=None):
        me = bpy.data.meshes.new(name)
        me.from_pydata([B(v) for v in verts], [], [tuple(t) for t in tris])
        if uvs is not None:
            uv = me.uv_layers.new(name='UV')
            for lp in me.loops: uv.data[lp.index].uv = uvs[lp.vertex_index]
        if cols is not None:
            ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
            for k, c in enumerate(cols): ca.data[k].color = c
        ob = bpy.data.objects.new(name, me)
        sc.collection.objects.link(ob)
        if mat: me.materials.append(mat)
        return ob

    C, R = job['centre'], job['radius']
    span = 2.2 * R
    # ground: mid grey with a line every 100 units, 1 unit below 0 so ground-level effects are not coplanar
    n = int(math.ceil(span * 4.0 / 100.0)) + 2       # the 3/4 view sees about 1.75 spans of ground deep
    x0, z0 = math.floor((C[0] - n * 50) / 100) * 100, math.floor((C[2] - n * 50) / 100) * 100
    gv, gt, gc = [], [], []
    for a in range(n + 1):
        for b in range(n + 1):
            gv.append((x0 + 100 * a, -1.0, z0 + 100 * b))
    grey, line = 0.5, 0.43
    gm = material('ground', None, 'alpha')
    for a in range(n):
        for b in range(n):
            k = a * (n + 1) + b
            gt += [(k, k + 1, k + n + 2), (k, k + n + 2, k + n + 1)]
    g = mesh('ground', gv, gt, cols=[(grey, grey, grey, 1.0)] * len(gv), mat=gm)
    # lines as thin strips
    lv, lt = [], []
    w = max(span / job['cell'] * 0.8, 0.5)
    for a in range(n + 1):
        for horiz in (0, 1):
            k = len(lv)
            if horiz:
                z = z0 + 100 * a; lv += [(x0, -0.9, z - w), (x0 + 100 * n, -0.9, z - w), (x0 + 100 * n, -0.9, z + w), (x0, -0.9, z + w)]
            else:
                x = x0 + 100 * a; lv += [(x - w, -0.9, z0), (x + w, -0.9, z0), (x + w, -0.9, z0 + 100 * n), (x - w, -0.9, z0 + 100 * n)]
            lt += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
    mesh('lines', lv, lt, cols=[(line, line, line, 1.0)] * len(lv), mat=material('lines', None, 'alpha'))
    # the hunter: a capsule, light blue, half transparent
    r, h = job['hunter_size']
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h - 2 * r, location=B((job['hunter'][0], h / 2, job['hunter'][2])))
    hm = material('hunter', None, 'alpha', flat=[0.45, 0.7, 0.95, 0.55])
    bpy.context.object.data.materials.append(hm)
    for yy in (r, h - r):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=B((job['hunter'][0], yy, job['hunter'][2])))
        bpy.context.object.data.materials.append(hm)
    base = set(bpy.data.objects)
    cams = []
    for name, yaw, pitch in job['views']:
        cam = bpy.data.cameras.new(name); cam.type = 'ORTHO'; cam.ortho_scale = span
        cam.clip_start, cam.clip_end = 1.0, 40 * R + 20000
        ob = bpy.data.objects.new('cam_' + name, cam); sc.collection.objects.link(ob)
        yw, pt = math.radians(yaw), math.radians(pitch)
        fwd = Vector(B((-math.sin(yw) * math.cos(pt), -math.sin(pt), math.cos(yw) * math.cos(pt))))
        ob.location = Vector(B(C)) - fwd * (10 * R + 5000)
        ob.rotation_euler = fwd.to_track_quat('-Z', 'Y').to_euler()
        cams.append(ob)
    base |= set(cams)
    for rj in job['renders']:
        for ob in [o for o in bpy.data.objects if o not in base]:
            bpy.data.objects.remove(ob, do_unlink=True)
        mats = {}
        for k, it in enumerate(rj['items']):
            if 'box' in it:
                bpy.ops.mesh.primitive_cube_add(size=40, location=B(it['box']))
                key = ('box',)
                if key not in mats: mats[key] = material('box', None, 'alpha', flat=[1.0, 0.0, 1.0, 0.6])
                bpy.context.object.data.materials.append(mats[key]); continue
            key = (it['tex'], it['blend'])
            if key not in mats: mats[key] = material('m%d' % len(mats), it['tex'], it['blend'])
            if 'verts' in it:
                mesh('i%d' % k, it['verts'], it['tris'], it['uvs'], it['cols'], mats[key])
            else:
                cx, cy, cz = it['sprite']; hw, hh = it['w'] / 2, it['h'] / 2
                u0, v0, u1, v1 = it['uv']
                ca, sa = math.cos(it['angle']), math.sin(it['angle'])
                corners = [(-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh)]
                ob = mesh('s%d' % k, [(cx + a * ca - b * sa, cy + a * sa + b * ca, cz) for a, b in corners],
                          [(0, 1, 2), (0, 2, 3)], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], [it['col']] * 4, mats[key])
                ob['sprite'] = True
        for v, cam in enumerate(cams):
            # camera-facing sprites: turn each quad into the camera plane about its centre
            q = cam.rotation_euler.to_quaternion()
            for ob in [o for o in bpy.data.objects if o.get('sprite')]:
                me = ob.data
                cen = sum((vv.co for vv in me.vertices), Vector()) / 4
                if 'flat0' not in ob:
                    ob['flat0'] = [list(vv.co - cen) for vv in me.vertices]
                for vv, d0 in zip(me.vertices, ob['flat0']):
                    # flat0 was built in the GU x / y plane = Blender x / z: map (x, z) -> camera (x, y)
                    vv.co = cen + q @ Vector((d0[0], d0[2], 0.0))
            sc.camera = cam
            sc.render.filepath = rj['out'][v]
            bpy.ops.render.render(write_still=True)


def main(argv):
    if '--overview' in argv:
        k = argv.index('--overview')
        return overview(argv[k + 1], argv[k + 2:])
    opt = lambda name, d=None: argv[argv.index(name) + 1] if name in argv else d
    pos, skip = [], set()
    for k, a in enumerate(argv):
        if a.startswith('--'):
            if a != '--4u': skip.add(k + 1)
        elif k not in skip:
            pos.append(a)
    if not pos: raise SystemExit(__doc__)
    arcs = [pos[0]] + [argv[k + 1] for k, a in enumerate(argv) if a == '--with']
    ent = opt('--entries'); tms = opt('--times')
    preview(arcs, pos[1] if len(pos) > 1 else None, opt('--rec'),
            [int(x) for x in ent.split(',')] if ent else None, [int(x) for x in tms.split(',')] if tms else None,
            int(opt('--frames', 5)), int(opt('--stop', 180)), opt('--out'), opt('--title'), '--4u' in argv)


if __name__ == '__main__':
    try:
        import bpy  # noqa: F401  (inside Blender: render the job)
        bpy_main(sys.argv[sys.argv.index('--') + 1])
    except ImportError:
        main(sys.argv[1:])
