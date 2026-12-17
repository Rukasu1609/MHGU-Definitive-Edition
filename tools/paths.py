"""paths.py : where the inputs live and where a monster's outputs go (one place for every tool).

Each game's dump has its own folder: MH4U dump/4u/ (DUMP_4U: base/*.3ds + update/*.cia = ROM_4U, UPDATE_4U), MH3U
dump/3u/ (DUMP_3U: the 3DS version in 3ds/, DUMP_3DS: base/*.3ds = ROM_3U; the Wii U version in wiiu/, DUMP_WIIU:
base/ + update/ = the decrypted game and v32 update folders, code/ content/ meta/; RPX_3U = the update's code), MHGU the
GU_* folders below.
GU inputs, made from your own MHGU v1.4 by tools/setup.py (each one overridable with the environment variable of the
same name):
  GU_EXEFS     dump/gu_exefs: Ryujinx, right-click MHGU > Extract Data > ExeFS (main, main.npdm, rtld, sdk, subsdk0)
  GU_ROMFS     dump/gu_romfs: Ryujinx, Extract Data > RomFS (update 1.4 selected), or a RomFS image file
  GU_CODE      dump/gu_main: made by `tools/setup.py gu_code` from GU_EXEFS: mem.bin (main, flat), main32.elf, main.asm
GU_PY = tools/gulib: the GU readers (romfs, arc, gmd, asm ...), vendored from MHGU_Editor.
Repo layout: tools/ + module/ + notes/ = shared core; monsters/<game>/<package>/{module,tools,notes} = one package
ported from <game> (GAMES, its package.toml `game`), monsters/<game>/<package>/{gen,romfs} = its generated tables and
converted RomFS (gitignored: game data). A package holds one
allocations.toml entry, or several (their `package` key, e.g. Dalamadur, Shah Dalamadur and their tail halves): the
functions below take an entry name and resolve its package; gen/ keeps one data file per entry.
maps/<game>/<map>/{package.toml,build.py,tools,notes} = a map package (a ported arena: stage arcs, map UI, map_com,
stage BGM), required by the monsters whose package.toml lists it in `requires`; maps/<game>/<map>/romfs = its RomFS
(gitignored). A map has no allocations.toml entry: its stage folder is the stage_alias of the monsters requiring it.
shared/<game>/<name>/{package.toml,build.py} = a shared package (kind "utility": files that packages requiring it
use, e.g. shared/4u/frenzy = the frenzy arcs); shared/<game>/<name>/romfs = its converted RomFS (gitignored).
bundles/<name> = a bundle (no files, no game).
"""
import contextlib, glob, os, tomllib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(ROOT, 'tools')
DUMP = os.path.join(ROOT, 'dump')
DUMP_4U = os.path.join(DUMP, '4u')
ROM_4U = (sorted(glob.glob(os.path.join(DUMP_4U, 'base', '*.3ds'))) or [os.path.join(DUMP_4U, 'base', 'MH4U.3ds')])[0]
UPDATE_4U = (sorted(glob.glob(os.path.join(DUMP_4U, 'update', '*.cia'))) or [os.path.join(DUMP_4U, 'update', 'v1.1.cia')])[0]
# MH3U: everything 3U lives in dump/3u/; the 3DS version never got an update, so its code and RomFS both come from
# the base ROM
DUMP_3U = os.path.join(DUMP, '3u')
DUMP_3DS = os.path.join(DUMP_3U, '3ds')
ROM_3U = (sorted(glob.glob(os.path.join(DUMP_3DS, 'base', '*.3ds'))) or [os.path.join(DUMP_3DS, 'base', 'MH3U.3ds')])[0]
# the Wii U version: the same game, with larger textures and sounds (notes/3u-formats.md), PowerPC code
DUMP_WIIU = os.path.join(DUMP_3U, 'wiiu')
RPX_3U = (sorted(glob.glob(os.path.join(DUMP_WIIU, 'update', 'code', '*.rpx'))) or
          [os.path.join(DUMP_WIIU, 'update', 'code', 'MH3G_Cafe_EU.rpx')])[0]

GU_EXEFS = os.environ.get('GU_EXEFS', os.path.join(DUMP, 'gu_exefs'))
GU_ROMFS = os.environ.get('GU_ROMFS', os.path.join(DUMP, 'gu_romfs'))
GU_CODE = os.environ.get('GU_CODE', os.path.join(DUMP, 'gu_main'))
GU_PY = os.path.join(TOOLS, 'gulib')                 # romfs.py, asm.py, arc.py ... (put first on sys.path)
GU_MAIN = os.path.join(GU_CODE, 'mem.bin')           # MHGU 1.4 main, flat


# the games packages are ported from, each a folder under monsters/, maps/ and shared/
GAMES = ('4u', '3u')
_PACKAGES = None


def _find(kind, name):
    """<kind>/<game>/<name>: the game folder holding package `name` (GAMES[0] for one that does not exist yet)"""
    for g in GAMES:
        d = os.path.join(ROOT, kind, g, name)
        if os.path.isdir(d): return d
    return os.path.join(ROOT, kind, GAMES[0], name)


def _names(kind):
    """the package names under <kind>/<game>/<name>/package.toml, sorted"""
    return sorted(os.path.basename(os.path.dirname(p)) for p in glob.glob(os.path.join(ROOT, kind, '*', '*', 'package.toml')))


def package(name):
    """the package folder name of an allocations.toml entry (its `package` key, default the entry name); a name that
    is no entry is taken as a package name"""
    global _PACKAGES
    if _PACKAGES is None:
        with open(os.path.join(ROOT, 'allocations.toml'), 'rb') as f:
            reg = tomllib.load(f)
        _PACKAGES = {m['name']: m.get('package', m['name']) for m in reg.get('monster', []) + reg.get('shared', [])}
    return _PACKAGES.get(name, name)


def monster(name):
    """monsters/<game>/<package of name>"""
    return _find('monsters', package(name))


def romfs(name):
    """monsters/<game>/<package>/romfs: mirror of the game RomFS (nativeNX/...), shared by the package's entries"""
    return os.path.join(monster(name), 'romfs')


def gen(name):
    """monsters/<game>/<package>/gen: generated tables and the entries' data files <name>.bin; maps/<game>/<name>/gen
    for a map with a data file of its own (allocations.toml [map.append]), shared/<game>/<name>/gen for a shared
    package (its data file, allocations.toml [shared.append])"""
    if os.path.exists(os.path.join(map_dir(name), 'package.toml')): return os.path.join(map_dir(name), 'gen')
    if os.path.exists(os.path.join(shared_dir(package(name)), 'package.toml')):
        return os.path.join(shared_dir(package(name)), 'gen')
    return os.path.join(monster(name), 'gen')


def maps():
    """map package names (maps/<game>/<name>/package.toml), sorted"""
    return _names('maps')


def map_dir(name):
    """maps/<game>/<name>"""
    return _find('maps', name)


def map_romfs(name):
    """maps/<game>/<name>/romfs: the map's converted RomFS (nativeNX/...)"""
    return os.path.join(map_dir(name), 'romfs')


BUNDLES = os.path.join(ROOT, 'bundles')


def bundles():
    """bundle package names (bundles/<name>/package.toml: no files, `requires` only, the installer's Harvest Tours)"""
    return sorted(os.path.basename(os.path.dirname(p)) for p in glob.glob(os.path.join(BUNDLES, '*', 'package.toml')))


def shared():
    """shared package names (shared/<game>/<name>/package.toml, kind "utility"), sorted"""
    return _names('shared')


def shared_dir(name):
    """shared/<game>/<name>"""
    return _find('shared', name)


def package_dir(name):
    """the folder of any package: maps/<game>/<name> for a map, bundles/<name> for a bundle, shared/<game>/<name> for
    a shared package, else monsters/<game>/<package of name>"""
    if os.path.exists(os.path.join(map_dir(name), 'package.toml')): return map_dir(name)
    if os.path.exists(os.path.join(BUNDLES, name, 'package.toml')): return os.path.join(BUNDLES, name)
    if os.path.exists(os.path.join(shared_dir(package(name)), 'package.toml')): return shared_dir(package(name))
    return monster(name)


def package_toml(name):
    """the package.toml of any package: a map, or the package of a monster entry (KeyError: no such package)"""
    p = os.path.join(package_dir(name), 'package.toml')
    if not os.path.exists(p): raise KeyError('no package %r (maps/<game>/<name>, shared/<game>/<name> or monsters/<game>/<name>)' % name)
    with open(p, 'rb') as f:
        return tomllib.load(f)


def requires(name):
    """every package that package `name` needs besides the core (its `requires`, theirs first), without itself"""
    out = []
    for r in package_toml(name).get('requires', []):
        for x in requires(r) + [r]:
            if x not in out: out.append(x)
    return out


@contextlib.contextmanager
def lock(name):
    """an exclusive lock across processes on dump/locks/<name>: release.py builds packages in parallel, and work that
    several of them do when it is missing (an extraction into a shared folder) must run once, its result whole before
    another reads it. The OS drops the lock when its process ends"""
    os.makedirs(os.path.join(DUMP, 'locks'), exist_ok=True)
    with open(os.path.join(DUMP, 'locks', name), 'a+b') as f:
        f.seek(0)
        if os.name == 'nt':
            import msvcrt
            while True:
                try:
                    msvcrt.locking(f.fileno(), msvcrt.LK_LOCK, 1)     # gives up after ~10 s: try again
                    break
                except OSError:
                    pass
        else:
            import fcntl
            fcntl.flock(f, fcntl.LOCK_EX)
        try:
            yield
        finally:
            if os.name == 'nt':
                f.seek(0)
                msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(f, fcntl.LOCK_UN)
