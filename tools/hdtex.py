"""hdtex.py : AI-upscaled port textures and the HD pack built from them (module/hd.c switches it on in game).

  HD_TEX=<dir>        the converters take each 4U texture from <dir>/<kind>/<name>.png instead (name = the 4U path,
                      or the ui key, with '\\' -> '__'), made 4x by `upscale`; unset: the build is unchanged.
                      Scales as Monkbreh's HD Project: monsters and effects 4x (GU's monster size), stages and
                      minimaps 2x, gear 2x for its albedo of 128 px and up only (each converter's hdtex.get call);
                      a model texture already at the cap (body_scale 1) goes through the model at its own size, as
                      Monkbreh sharpened GU's 1024 monsters.
  HD_TEX_GRAB=<dir>   the converters save each 4U texture they use as <dir>/<kind>/<name>.png (the build is unchanged)

  python3 tools/hdtex.py grab [OUT]               every package's texture steps with HD_TEX_GRAB=OUT (default
                                                  dump/hd/src), plus the icon atlases of tools/ui_icons.py
  python3 tools/hdtex.py pack HD OUT              the HD pack: every package's texture steps with HD_TEX=HD (the
                                                  upscale's OUT); each texture that changes -> OUT/romfs/<its
                                                  path>_hd[N].tex + mhgu_de/hd_files.lst, an arc whose effect lists
                                                  or animations change too -> <path>_hd.arc, the HD icon atlases ->
                                                  <name>_hd.tex (module/hd.c, icons.c); then the normal build again,
                                                  checked to give back every file
  PYTHON tools/hdtex.py upscale SRC OUT MODEL     SRC/<kind>/*.png -> OUT/<kind>/*.png at 4x through MODEL (a 4x
                                                  spandrel model file, e.g. 4x-UltraSharpV2.safetensors); PYTHON = one
                                                  with torch + spandrel (chaiNNer's bundled python has both). Resumes:
                                                  an output is kept while its source is the one it was made from
                                                  (OUT/<kind>/<name>.png.src: that source's pixel hash; an output
                                                  without one is taken as made from today's source).

Kinds: body = model textures (monster, stage, armor, weapons): RGB through the model, alpha (specular mask / cut-out)
Lanczos, normal maps (*_NM*) Lanczos only (a model bends the vectors); efx = effect textures: RGB and alpha through
the model (soft sprites), clamped at build time (get); ui = minimaps and icons: RGB and alpha through the model, edge
padding (they do not tile). The PNGs are game data: keep them under dump/.
"""
import os, sys
import numpy as np

SCALE = 4
MAX_BODY = 1024                   # largest side of an HD model texture (get)
MAX_EFX = 256                     # effect textures up to this side go 4x, larger ones stay (get, has_efx): GU's
                                  # 1024 cap; an EAN's rescale is all-or-nothing (efl4u2gu.hd_ean)
KINDS = ('body', 'efx', 'ui')


def active():
    return bool(os.environ.get('HD_TEX'))


def grabbing():
    return bool(os.environ.get('HD_TEX_GRAB'))


def _file(d, kind, path):
    return os.path.join(d, kind, path.replace('\\', '__') + '.png')


def has_efx(path):
    """whether the build uses an upscaled effect texture for path (efl4u2gu rescales the units drawing it and their
    EANs): HD_TEX holds one, of a 4U texture up to MAX_EFX"""
    if not active():
        return False
    f = _file(os.environ['HD_TEX'], 'efx', path)
    if not os.path.exists(f):
        return False
    from PIL import Image
    with Image.open(f) as im:
        return max(im.size) <= MAX_EFX * SCALE


def _lanczos(img, w, h):
    # PIL premultiplies RGBA when resizing: colour under low alpha would be lost, so RGB and A go separately
    from PIL import Image
    lz = getattr(Image, "Resampling", Image).LANCZOS     # chaiNNer's Pillow 9 warns on Image.LANCZOS
    rgb = Image.fromarray(np.ascontiguousarray(img[..., :3])).resize((w, h), lz)
    a = Image.fromarray(np.ascontiguousarray(img[..., 3])).resize((w, h), lz)
    return np.dstack([np.asarray(rgb), np.asarray(a)])


def body_scale(img):
    """the most get scales a model texture: GU's model textures stop at 1024 (its monsters; Monkbreh's HD Monsters
    keeps that size), so 4U's big sheets (Gogmazios' 1024x512 body) keep their size (get sharpens them at it)"""
    return min(SCALE, max(1, MAX_BODY // max(img.shape[:2])))


def mask(m, like):
    """a single-channel map (a specular mask read off a 4U normal map) resized to the texture like's size (Lanczos,
    as get does a model texture's alpha); unchanged when the sizes match"""
    if m.shape == like.shape[:2]:
        return m
    from PIL import Image
    lz = getattr(Image, "Resampling", Image).LANCZOS
    return np.asarray(Image.fromarray(np.ascontiguousarray(m)).resize((like.shape[1], like.shape[0]), lz))


def get(img, path, kind='body', clamp=False, scale=SCALE):
    """img = a decoded 4U texture (h, w, 4), path = its 4U path (or a ui key). HD_TEX: its upscale at `scale` x
    (Lanczos from the 4x file when scale differs); HD_TEX_GRAB: saved, img returned; neither: img.
    clamp: keep every texel inside the range of the 2x2 4U texels it is filtered from (see below)."""
    from PIL import Image
    h, w = img.shape[:2]
    if kind == 'body':
        scale = min(scale, body_scale(img))
        if scale == 1 and '_NM' in path:
            return img      # a normal map's 4x is Lanczos only (upscale): back at its own size it is itself
    elif kind == 'efx' and max(h, w) > MAX_EFX:
        return img
    g = os.environ.get('HD_TEX_GRAB')
    if g:
        f = _file(g, kind, path)
        if os.path.exists(f):
            if not np.array_equal(np.asarray(Image.open(f).convert('RGBA')), img):
                raise SystemExit('HD_TEX_GRAB: two different textures named %s (%s)' % (path, f))
        else:
            os.makedirs(os.path.dirname(f), exist_ok=True)
            Image.fromarray(np.ascontiguousarray(img), 'RGBA').save(f)
        return img
    d = os.environ.get('HD_TEX')
    if not d:
        return img
    f = _file(d, kind, path)
    if not os.path.exists(f):
        raise SystemExit('HD_TEX: no upscaled texture %s (tools/hdtex.py grab + upscale)' % f)
    hd = np.asarray(Image.open(f).convert('RGBA'))
    if hd.shape[:2] != (h * SCALE, w * SCALE):
        raise SystemExit('HD_TEX: %s is %dx%d, expected %dx the 4U %dx%d' % (f, hd.shape[1], hd.shape[0], SCALE, w, h))
    if clamp:
        # The models leave faint alpha / colour where the 4U texture has none (qe001_BM's edge 0 -> 23, the qe000_BM
        # atlas up to 228 between its cells): in game that rim drew the particle's quad, a square around additive
        # sprites (Gogmazios test 2026-12-13). Bound each texel by the 2x2 4U texels bilinear filtering blends at its
        # centre (wrapping: textures tile), the range the 4U texture itself can show there.
        def taps(n):
            i0 = np.floor((np.arange(n * SCALE) + 0.5) / SCALE - 0.5).astype(int) % n
            return i0, (i0 + 1) % n
        (y0, y1), (x0, x1) = taps(h), taps(w)
        q = [img[ys][:, xs] for ys in (y0, y1) for xs in (x0, x1)]
        hd = np.clip(hd, np.minimum.reduce(q), np.maximum.reduce(q))
    return hd if scale == SCALE else _lanczos(hd, w * scale, h * scale)


def ui_art(img, key, s):
    """4U ui art at s x: its upscale under HD_TEX, else nearest neighbour (as the SD atlases)"""
    hd = get(img, key, 'ui', scale=s)
    return hd if hd is not img else img.repeat(s, 0).repeat(s, 1)


# ------------------------------------------------------------------ grab

TEX_STEPS = ('arc', 'arcs', 'armor', 'weapons', 'stage', 'mapui', 'ui', 'models')   # the steps that convert 4U textures


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _build_all(env, jobs=4):
    """every package's texture steps under env, up to `jobs` packages at once (4: an HD build holds 4x textures), each
    started once its release.build_deps() are built (Apex after Tidal Najarala, whose built arc it copies:
    build_apex_arc.py refuses one built in the other HD mode), none after a failure; a package's output is printed
    when it ends. Returns the packages that failed."""
    import subprocess, concurrent.futures, paths, release
    deps, todo = release.build_deps(), []
    for name in release.build_order():
        b = os.path.join(paths.package_dir(name), 'build.py')
        listed = subprocess.run([sys.executable, b, '--list'], check=True, capture_output=True, text=True).stdout
        todo.append((name, [b] + [s for s in (l.split('\t')[0] for l in listed.splitlines()) if s in TEX_STEPS]))

    def run(job):
        if len(job[1]) == 1:
            return 0, ''
        r = subprocess.run([sys.executable] + job[1], env=env, cwd=ROOT, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, text=True)
        return r.returncode, '%s: %s\n%s' % (job[0], ' '.join(job[1][1:]), r.stdout)
    done, running, failed = set(), {}, []
    with concurrent.futures.ThreadPoolExecutor(jobs) as ex:
        while (todo and not failed) or running:
            for job in [j for j in todo if set(deps[j[0]]) <= done and not failed][:jobs - len(running)]:
                todo.remove(job)
                running[ex.submit(run, job)] = job
            if not running:
                assert failed, ('build: nothing can start', [j[0] for j in todo])
                break
            for f in concurrent.futures.wait(running, return_when=concurrent.futures.FIRST_COMPLETED)[0]:
                name = running.pop(f)[0]
                rc, out = f.result()
                print(out, end='', flush=True)
                (failed.append if rc else done.add)(name)
    return failed


def grab(out):
    import tempfile
    env = dict(os.environ, HD_TEX_GRAB=os.path.abspath(out))
    env.pop('HD_TEX', None)
    failed = _build_all(env, jobs=1)                # packages compare their textures in the same PNG files
    os.environ['HD_TEX_GRAB'] = env['HD_TEX_GRAB']
    import ui_icons
    with tempfile.TemporaryDirectory() as t:
        ui_icons.build(t)
    for k in KINDS:
        p = os.path.join(out, k)
        print('%s: %d textures' % (k, len(os.listdir(p)) if os.path.isdir(p) else 0))
    if failed:
        raise SystemExit('grab: build failed in %s (logs: $BUILD_LOGS/<package>/)' % ', '.join(failed))


# ------------------------------------------------------------------ pack

def _snapshot():
    """{file under a package's romfs/: md5}"""
    import glob, hashlib
    snap = {}
    for group in ('maps', 'monsters', 'shared'):
        for top in sorted(glob.glob(os.path.join(ROOT, group, '*', '*', 'romfs'))):
            for r, _, fs in os.walk(top):
                for f in fs:
                    p = os.path.join(r, f)
                    snap[p] = hashlib.md5(open(p, 'rb').read()).hexdigest()
    return snap


def fnv(b):
    """FNV-1a 32 of bytes b (module/hd.c fnv)"""
    h = 2166136261
    for c in b:
        h = ((h ^ c) * 16777619) & 0xFFFFFFFF
    return h


def _split(pairs, out):
    """(normal arc, HD arc) pairs -> out/romfs: an arc whose changes are textures only -> each changed texture loose as
    nativeNX/<its path>_hd[N].tex (N > 1: the same path with another HD picture in another arc, as the 4U map overlays
    that reuse GU's names) and a line of nativeNX/mhgu_de/hd_files.lst (module/hd.c: loaded before the arc, which
    then reuses it); an arc whose effect lists or animations change too (rescaled for 4x textures: an effect list
    loaded alone could miss its textures) -> nativeNX/<path>_hd.arc whole. Returns (loose files, whole arcs)."""
    import shutil, struct, arcpack
    tex = 0x241F5DEB
    variants, arcs, whole = {}, {}, 0
    for normal, hd in pairs:
        rel = os.path.relpath(normal, os.path.join(normal[:normal.index(os.sep + 'romfs' + os.sep)], 'romfs'))
        a = {(p, t): d for p, t, d in arcpack.read(open(normal, 'rb').read())[1]}
        ch = [(p, t, d) for p, t, d in arcpack.read(open(hd, 'rb').read())[1] if a.get((p, t)) != d]
        assert ch and all((p, t) in a for p, t, _ in ch), ('HD arc entries differ from the normal arc\'s', hd)
        if any(t != tex for _, t, _ in ch):
            dst = os.path.join(out, 'romfs', rel[:-len('.arc')] + '_hd.arc')
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copyfile(hd, dst)
            whole += 1
            continue
        assert rel.startswith('nativeNX' + os.sep), rel
        name = rel[len('nativeNX' + os.sep):-len('.arc')].replace(os.sep, '\\')
        recs = []
        for p, t, d in ch:
            v = variants.setdefault(p, [])
            if d not in v:
                v.append(d)
                n = len(v)
                assert n <= 9, ('more than 9 HD pictures under one texture path (module/hd.c hd_rename)', p)
                dst = os.path.join(out, 'romfs', 'nativeNX', *p.split('\\')) + '_hd' + ('%d' % n if n > 1 else '') + '.tex'
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                open(dst, 'wb').write(d)
            recs.append((fnv(p.encode('latin1')), t, v.index(d) + 1))
        assert len({h for h, _, _ in recs}) == len(recs), ('two texture paths of one arc share a hash', rel)
        h = fnv(name.encode('latin1'))
        assert h not in arcs, ('two arc paths share a hash', rel)
        arcs[h] = sorted(recs)
    lst = [b'HDF1', struct.pack('<2I', len(arcs), sum(map(len, arcs.values())))]
    first = 0
    for h in sorted(arcs):
        lst.append(struct.pack('<3I', h, first, len(arcs[h])))
        first += len(arcs[h])
    for h in sorted(arcs):
        lst += [struct.pack('<3I', *r) for r in arcs[h]]
    assert len(arcs) <= 4096 and first <= 8192, 'hd_files.lst past module/hd.c LIST_ARCS / LIST_FILES'
    os.makedirs(os.path.join(out, 'romfs', 'nativeNX', 'mhgu_de'), exist_ok=True)
    open(os.path.join(out, 'romfs', 'nativeNX', 'mhgu_de', 'hd_files.lst'), 'wb').write(b''.join(lst))
    return sum(map(len, variants.values())), whole


def pack(hd, out):
    """HD_TEX=hd build of every package's texture steps; the arcs that differ from the normal build are kept aside,
    the normal build runs again (it must give back every package file as it was), then _split turns them into the
    pack in out/romfs; the HD icon atlases go to out/romfs/nativeNX/mhgu_de/<name>_hd.tex (module/icons.c)."""
    import shutil, tempfile
    hd = os.path.abspath(hd)
    for k in KINDS:
        if not os.path.isdir(os.path.join(hd, k)):
            raise SystemExit('pack: no %s (tools/hdtex.py upscale first)' % os.path.join(hd, k))
    base = _snapshot()
    env = dict(os.environ, HD_TEX=hd)
    env.pop('HD_TEX_GRAB', None)
    failed = _build_all(env)
    if failed:
        raise SystemExit('pack: HD build failed in %s (logs: $BUILD_LOGS/<package>/); package outputs are now '
                         'mixed: rebuild them' % ', '.join(failed))
    now = _snapshot()
    if set(now) != set(base):
        raise SystemExit('pack: the HD build added or removed files: %s' % sorted(set(now) ^ set(base))[:8])
    changed = sorted(p for p in now if now[p] != base[p])
    other = [p for p in changed if not p.endswith('.arc')]
    if other:
        raise SystemExit('pack: the HD build changed files other than arcs: %s' % other[:8])
    if os.path.isdir(out):
        shutil.rmtree(out)
    aside = os.path.join(out, 'hd_arcs')
    os.makedirs(aside)
    pairs = []
    for i, p in enumerate(changed):
        pairs.append((p, os.path.join(aside, '%d.arc' % i)))
        shutil.copyfile(p, pairs[-1][1])
    os.environ['HD_TEX'] = hd
    import ui_icons
    icons = os.path.join(out, 'romfs', 'nativeNX', 'mhgu_de')
    os.makedirs(icons, exist_ok=True)
    with tempfile.TemporaryDirectory() as t:
        ui_icons.build(t)
        for name in sorted(os.listdir(t)):
            if name.endswith('_hd.tex'):
                shutil.copyfile(os.path.join(t, name), os.path.join(icons, name[:-len('.tex')] + '_hd.tex'))
    del os.environ['HD_TEX']
    print('pack: %d HD arcs kept aside; normal build again' % len(changed), flush=True)
    env.pop('HD_TEX')
    failed = _build_all(env)
    back = _snapshot()
    diff = sorted(p for p in base if back.get(p) != base[p])
    if failed or diff:
        raise SystemExit('pack: the normal rebuild %s: package outputs differ from before the pack: %s' % (
            'failed in ' + ', '.join(failed) if failed else 'ran', diff[:8]))
    print('pack: package outputs back as they were', flush=True)
    loose, whole = _split(pairs, out)
    shutil.rmtree(aside)
    print('pack: %d HD textures loose + hd_files.lst, %d whole arcs, icon atlases in %s' % (loose, whole, out))


# ------------------------------------------------------------------ upscale

PAD, TILE, OVERLAP = 16, 576, 32   # whole up to 544 px (512 + padding), as chaiNNer: DAT windows shift between tiles; 576^2 ~ 5 GB RAM


def _src_hash(f):
    """md5 of a PNG's size and RGBA pixels (upscale: an output is redone once its source changes)"""
    import hashlib
    from PIL import Image
    im = Image.open(f).convert('RGBA')
    return hashlib.md5(b'%dx%d ' % im.size + im.tobytes()).hexdigest()


def upscale(src, out, model_file):
    import time, torch
    from PIL import Image
    from spandrel import ModelLoader
    model = ModelLoader().load_from_file(model_file).eval()
    if model.scale != SCALE:
        raise SystemExit('upscale: %s is a %dx model, %dx needed' % (model_file, model.scale, SCALE))

    def infer(x):                           # float32 (h, w, 3) -> (4h, 4w, 3), in tiles (memory)
        h, w = x.shape[:2]
        y = np.zeros((h * SCALE, w * SCALE, 3), np.float32)
        for y0 in range(0, h, TILE):
            for x0 in range(0, w, TILE):
                y1, x1 = min(y0 + TILE, h), min(x0 + TILE, w)
                ya, xa, yb, xb = max(y0 - OVERLAP, 0), max(x0 - OVERLAP, 0), min(y1 + OVERLAP, h), min(x1 + OVERLAP, w)
                with torch.inference_mode():
                    t = model(torch.from_numpy(np.ascontiguousarray(x[ya:yb, xa:xb])).permute(2, 0, 1)[None])
                r = t[0].permute(1, 2, 0).clamp(0, 1).numpy()
                y[y0 * SCALE:y1 * SCALE, x0 * SCALE:x1 * SCALE] = \
                    r[(y0 - ya) * SCALE:(y1 - ya) * SCALE, (x0 - xa) * SCALE:(x1 - xa) * SCALE]
        return y

    def run(rgb, mode):                     # uint8 (h, w, 3), padded (textures tile: wrap; ui: edge) -> 4x uint8
        p = min(PAD, min(rgb.shape[:2]) // 2) if mode == 'wrap' else PAD
        x = np.pad(rgb, ((p, p), (p, p), (0, 0)), mode=mode).astype(np.float32) / 255
        y = infer(x)[p * SCALE:-p * SCALE or None, p * SCALE:-p * SCALE or None]
        return (y * 255 + 0.5).astype(np.uint8)

    jobs, changed, recorded = [], [], 0
    for k in KINDS:
        d = os.path.join(src, k)
        for n in sorted(os.listdir(d)) if os.path.isdir(d) else ():
            if not n.endswith('.png'):
                continue
            o, h = os.path.join(out, k, n), _src_hash(os.path.join(d, n))
            if os.path.exists(o):
                if not os.path.exists(o + '.src'):
                    open(o + '.src', 'w').write(h)
                    recorded += 1
                    continue
                if open(o + '.src').read() == h:
                    continue
                changed.append(os.path.join(k, n))
            jobs.append((k, n, Image.open(os.path.join(d, n)).size, h))
    if recorded:
        print('%d outputs without a source hash: taken as made from today\'s source' % recorded)
    if changed:
        print('%d sources changed since their upscale, redone: %s' % (len(changed), ' '.join(changed)))
    work = lambda k, n, s, _: 0 if k == 'body' and '_NM' in n else s[0] * s[1] * (1 if k == 'body' else 2)
    total = sum(work(*j) for j in jobs) or 1
    done, t0 = 0, time.time()
    print('%d textures to upscale (%.2f Mpx of model work), %s' % (len(jobs), total / 1e6, model_file), flush=True)
    for i, (k, n, size, src_h) in enumerate(jobs):
        img = np.asarray(Image.open(os.path.join(src, k, n)).convert('RGBA'))
        w, h = size
        if k == 'body' and '_NM' in n:
            o = _lanczos(img, w * SCALE, h * SCALE)
        else:
            mode = 'edge' if k == 'ui' else 'wrap'
            rgb = run(img[..., :3], mode)
            if k == 'body':
                a = _lanczos(img, w * SCALE, h * SCALE)[..., 3]
            else:
                a = run(np.repeat(img[..., 3:], 3, 2), mode).mean(2).round().astype(np.uint8)
            o = np.dstack([rgb, a])
        os.makedirs(os.path.join(out, k), exist_ok=True)
        tmp = os.path.join(out, k, n + '.part')
        Image.fromarray(o, 'RGBA').save(tmp, 'PNG')
        os.replace(tmp, os.path.join(out, k, n))         # a killed run leaves no half file
        open(os.path.join(out, k, n + '.src'), 'w').write(src_h)
        done += work(k, n, size, src_h)
        el = time.time() - t0
        rate = done / el if el else 0
        eta = (total - done) / rate if rate else 0
        sys.stdout.write('\r%3d%%  %d/%d textures  %.2f Mpx/min  ETA %dh%02dm   ' % (
            100 * done // total, i + 1, len(jobs), rate * 60 / 1e6, eta // 3600, eta % 3600 // 60))
        sys.stdout.flush()
    print('\ndone in %.0f min' % ((time.time() - t0) / 60))


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['grab'] and len(a) <= 2:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        grab(a[1] if len(a) > 1 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                                    'dump', 'hd', 'src'))
    elif a[:1] == ['pack'] and len(a) == 3:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        pack(*a[1:])
    elif a[:1] == ['upscale'] and len(a) == 4:
        upscale(*a[1:])
    else:
        raise SystemExit(__doc__)
