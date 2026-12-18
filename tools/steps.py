"""steps.py : the step runner of every monsters/<game>/<name>/build.py (Linux and Windows, no shell needed).

A package's build.py lists its steps in order, (name, comment, function); each function returns the commands of that
step, made with py() / armor() / weapon() below. The runner then works as the old build.sh did:

  python3 monsters/<game>/<name>/build.py [STEP ...]     default: every step, in order
  python3 monsters/<game>/<name>/build.py --list         the steps, one "name<TAB>comment" line each (install.sh reads it)

One line per step on stdout; the step's own output goes to $BUILD_LOGS/<step>.log (default dump/build_logs/<name>/).
A step stops at its first failing command; the next steps still run; the exit code is 1 when any step failed.
A step made only of CONVERTERS runs its commands side by side (each writes only its own output file), its log still
in command order.

Every command runs from the repo root with this Python (the activated .venv) in UTF-8 mode (-X utf8: Windows would
otherwise read and write text files in its ANSI code page; a no-op on a UTF-8 Linux).
"""
import concurrent.futures, os, subprocess, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DUMP = os.path.join(ROOT, 'dump')
GS = os.path.join(DUMP, 'gear_src')          # 4U armor / weapon arcs (tools/ctr.py x) + the MRL template indexes
VENV_PY = os.path.join(ROOT, '.venv', 'Scripts', 'python.exe') if os.name == 'nt' else \
    os.path.join(ROOT, '.venv', 'bin', 'python')
CONVERTERS = {os.path.join('tools', n) for n in ('armor4u2gu.py', 'weapon4u2gu.py', 'wsnd4u2gu.py', 'frenzy_arc.py',
                                                 'palico4u2gu.py')}


def py(script, *args, flags=(), timeout=None, venv=False):
    """one Python command: script (repo-relative or absolute) + args; flags such as '-I' / '-B'; venv: the repo's
    .venv Python even when build.py runs under another one (the dt steps need unicorn, requirements.txt)"""
    exe = VENV_PY if venv and os.path.exists(VENV_PY) else sys.executable
    return [exe, '-X', 'utf8', *flags, script, *[str(a) for a in args]], timeout


def armor(romfs, series, *flags, pad=False):
    """armor model arcs: 4U pl_{m,f}_<part><n>.arc -> romfs/nativeNX/arc/player/com/<s>/<n>/<part>.arc, one
    tools/armor4u2gu.py process per sex and series (its five parts share the GU reads a process makes once); flags:
    convert options, e.g. '--opaque-tint'; pad: 4U's three-digit source names (pl_m_helm055.arc). The GU folder is
    three digits too: GU opens player\\com\\m\\%03d\\%s (main 0x1558120 / 0x155817a, C); unpadded until 2026-12-18,
    every model below 100 was never found and the hunter kept his previous armor (Tigrex U, Yamato / Mutsu, Excello)"""
    for s in 'mf':
        for n in series:
            out = os.path.join(romfs, 'nativeNX', 'arc', 'player', 'com', s, '%03d' % n)
            os.makedirs(out, exist_ok=True)
            num = '%03d' % n if pad else n
            pairs = [x for p in ('helm', 'arm', 'wst', 'leg', 'body')
                     for x in (os.path.join(GS, 'armor', '4u', 'data', 'pl_%s_%s%s.arc' % (s, p, num)),
                               os.path.join(out, p + '.arc'))]
            yield py('tools/armor4u2gu.py', 'convert', *pairs, os.path.join(GS, 'armor', 'out', 'mrl_index.pkl'),
                     *flags)


def weapon(romfs, cls, arc, model, *flags):
    """one weapon model arc: 4U pl_<arc>.arc -> romfs/nativeNX/arc/weapon/w<cls>/<model>.arc"""
    out = os.path.join(romfs, 'nativeNX', 'arc', 'weapon', 'w%02d' % cls)
    os.makedirs(out, exist_ok=True)
    return py('tools/weapon4u2gu.py', 'convert', cls, os.path.join(GS, 'weapons', '4u', 'data', 'pl_%s.arc' % arc),
              os.path.join(out, '%s.arc' % model), os.path.join(GS, 'weapons', 'out', 'wpn_mrl_index.pkl'), *flags)


def weapon_sound(romfs, cls, arc, model):
    """one weapon sound arc: 4U pl_<arc>.arc -> romfs/nativeNX/arc/weapon/w<cls>/snd/<model>.arc"""
    out = os.path.join(romfs, 'nativeNX', 'arc', 'weapon', 'w%02d' % cls, 'snd')
    os.makedirs(out, exist_ok=True)
    return py('tools/wsnd4u2gu.py', 'convert', cls, os.path.join(GS, 'weapons', '4u', 'data', 'pl_%s.arc' % arc),
              os.path.join(out, '%s.arc' % model))


def run_step(fn, log):
    with open(log, 'w', encoding='utf-8') as f:
        cmds = list(fn())
        if all(os.path.relpath(os.path.join(ROOT, argv[3]), ROOT) in CONVERTERS for argv, _ in cmds):
            with concurrent.futures.ThreadPoolExecutor(os.cpu_count()) as ex:
                runs = [ex.submit(subprocess.run, argv, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                  timeout=timeout) for argv, timeout in cmds]
                for (argv, timeout), run in zip(cmds, runs):
                    f.write('$ %s\n' % ' '.join(argv)); f.flush()
                    try:
                        r = run.result()
                    except subprocess.TimeoutExpired as e:
                        f.buffer.write(e.output or b'')
                        f.write('timed out after %ds\n' % timeout)
                        return False
                    f.buffer.write(r.stdout); f.buffer.flush()
                    if r.returncode:
                        return False
            return True
        for argv, timeout in cmds:
            f.write('$ %s\n' % ' '.join(argv)); f.flush()
            try:
                r = subprocess.run(argv, cwd=ROOT, stdout=f, stderr=subprocess.STDOUT, timeout=timeout)
            except subprocess.TimeoutExpired:
                f.write('timed out after %ds\n' % timeout)
                return False
            if r.returncode:
                return False
    return True


def main(name, steps):
    """steps: [(name, comment, function returning the step's commands)], in build order"""
    by = {s: (c, fn) for s, c, fn in steps}
    args = sys.argv[1:]
    if args == ['--list']:
        for s, c, _ in steps: print('%s\t%s' % (s, c))
        return
    bad = [a for a in args if a not in by]
    if bad:
        sys.exit('unknown step(s) %s; steps: %s' % (' '.join(bad), ' '.join(s for s, _, _ in steps)))
    todo = args or [s for s, _, _ in steps]
    logs = os.environ.get('BUILD_LOGS') or os.path.join(DUMP, 'build_logs', name)
    os.makedirs(logs, exist_ok=True)
    fails = 0; t0 = time.time()
    for k, s in enumerate(todo, 1):
        t = time.time(); log = os.path.join(logs, s + '.log')
        try:
            good = run_step(by[s][1], log)
        except Exception as e:           # a step's own setup (paths, folders) failed
            with open(log, 'a', encoding='utf-8') as f: f.write('%s: %s\n' % (type(e).__name__, e))
            good = False
        fails += not good
        print('[%2d/%d] %-12s %s in %ds' % (k, len(todo), s, 'ok' if good else 'FAILED (see %s)' % log, time.time() - t),
              flush=True)
    print('done: %d step(s) failed, %ds' % (fails, time.time() - t0))
    sys.exit(1 if fails else 0)
