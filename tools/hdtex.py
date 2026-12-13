"""hdtex.py : AI-upscaled port textures, a test switch of the hd-textures branch (nothing ships with it yet).

  HD_TEX=<dir>        the converters take each 4U texture from <dir>/<kind>/<name>.png instead (name = the 4U path,
                      or the ui key, with '\\' -> '__'), made 4x by `upscale`; unset: the build is unchanged.
  HD_TEX_GRAB=<dir>   the converters save each 4U texture they use as <dir>/<kind>/<name>.png (the build is unchanged)

  python3 tools/hdtex.py grab [OUT]               every package's texture steps with HD_TEX_GRAB=OUT (default
                                                  dump/hd/src), plus the icon atlases of tools/ui_icons.py
  PYTHON tools/hdtex.py upscale SRC OUT MODEL     SRC/<kind>/*.png -> OUT/<kind>/*.png at 4x through MODEL (a 4x
                                                  spandrel model file, e.g. 4x-UltraSharpV2.safetensors); PYTHON = one
                                                  with torch + spandrel (chaiNNer's bundled python has both). Resumes:
                                                  existing outputs are kept.

Kinds: body = model textures (monster, stage, armor, weapons): RGB through the model, alpha (specular mask / cut-out)
Lanczos, normal maps (*_NM*) Lanczos only (a model bends the vectors); efx = effect textures: RGB and alpha through
the model (soft sprites), clamped at build time (get); ui = minimaps and icons: RGB and alpha through the model, edge
padding (they do not tile). The PNGs are game data: keep them under dump/.
"""
import os, sys
import numpy as np

SCALE = 4
KINDS = ('body', 'efx', 'ui')


def active():
    return bool(os.environ.get('HD_TEX'))


def grabbing():
    return bool(os.environ.get('HD_TEX_GRAB'))


def _file(d, kind, path):
    return os.path.join(d, kind, path.replace('\\', '__') + '.png')


def has_efx(path):
    """whether HD_TEX holds an upscaled effect texture for path (efl4u2gu rescales the units drawing it)"""
    return active() and os.path.exists(_file(os.environ['HD_TEX'], 'efx', path))


def _lanczos(img, w, h):
    # PIL premultiplies RGBA when resizing: colour under low alpha would be lost, so RGB and A go separately
    from PIL import Image
    lz = getattr(Image, "Resampling", Image).LANCZOS     # chaiNNer's Pillow 9 warns on Image.LANCZOS
    rgb = Image.fromarray(np.ascontiguousarray(img[..., :3])).resize((w, h), lz)
    a = Image.fromarray(np.ascontiguousarray(img[..., 3])).resize((w, h), lz)
    return np.dstack([np.asarray(rgb), np.asarray(a)])


def get(img, path, kind='body', clamp=False, scale=SCALE):
    """img = a decoded 4U texture (h, w, 4), path = its 4U path (or a ui key). HD_TEX: its upscale at `scale` x
    (Lanczos from the 4x file when scale differs); HD_TEX_GRAB: saved, img returned; neither: img.
    clamp: keep every texel inside the range of the 2x2 4U texels it is filtered from (see below)."""
    from PIL import Image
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
    h, w = img.shape[:2]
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

TEX_STEPS = ('arc', 'arcs', 'armor', 'weapons', 'stage', 'mapui', 'ui')   # the steps that convert 4U textures


def grab(out):
    import importlib.util, subprocess, tempfile
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    env = dict(os.environ, HD_TEX_GRAB=os.path.abspath(out))
    env.pop('HD_TEX', None)
    failed = []
    for group in ('maps', 'monsters', 'shared'):
        for pkg in sorted(os.listdir(os.path.join(root, group))):
            b = os.path.join(root, group, pkg, 'build.py')
            if not os.path.exists(b):
                continue
            spec = importlib.util.spec_from_file_location('build_' + pkg, b)
            m = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(m)
            steps = [s[0] for s in m.STEPS if s[0] in TEX_STEPS]
            if not steps:
                continue
            print('%s/%s: %s' % (group, pkg, ' '.join(steps)), flush=True)
            if subprocess.run([sys.executable, b] + steps, env=env, cwd=root).returncode:
                failed.append(pkg)
    os.environ['HD_TEX_GRAB'] = env['HD_TEX_GRAB']
    import ui_icons
    with tempfile.TemporaryDirectory() as t:
        ui_icons.build(t)
    for k in KINDS:
        p = os.path.join(out, k)
        print('%s: %d textures' % (k, len(os.listdir(p)) if os.path.isdir(p) else 0))
    if failed:
        raise SystemExit('grab: build failed in %s (logs: $BUILD_LOGS/<package>/)' % ', '.join(failed))


# ------------------------------------------------------------------ upscale

PAD, TILE, OVERLAP = 16, 576, 32   # whole up to 544 px (512 + padding), as chaiNNer: DAT windows shift between tiles; 576^2 ~ 5 GB RAM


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

    jobs = []
    for k in KINDS:
        d = os.path.join(src, k)
        for n in sorted(os.listdir(d)) if os.path.isdir(d) else ():
            if n.endswith('.png') and not os.path.exists(os.path.join(out, k, n)):
                jobs.append((k, n, Image.open(os.path.join(d, n)).size))
    work = lambda k, n, s: 0 if k == 'body' and '_NM' in n else s[0] * s[1] * (1 if k == 'body' else 2)
    total = sum(work(*j) for j in jobs) or 1
    done, t0 = 0, time.time()
    print('%d textures to upscale (%.2f Mpx of model work), %s' % (len(jobs), total / 1e6, model_file), flush=True)
    for i, (k, n, size) in enumerate(jobs):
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
        done += work(k, n, size)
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
    elif a[:1] == ['upscale'] and len(a) == 4:
        upscale(*a[1:])
    else:
        raise SystemExit(__doc__)
