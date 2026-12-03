"""release.py : build, check and package an MHGU Definitive Edition release on the machine that holds the game dumps (a
release can never be built in hosted CI: the converters read ~15 GB of 4U / GU data and the module build reads GU's
main).

  release.py build           every monster's build.py (all steps), then the module, both without test switches
  release.py check           release checks on the current outputs (exit 1 on any failure)
  release.py package [DIR] [--pre N]
                             check, then the zips, the all-in-one zip, icons-<release>.zip, manifest.json, NOTES.md
                             and NOTES-main.md into DIR (default dump/release/v<release>); --pre N: pre-release <core
                             version>-pre.N. The release goes first in the bug report form's release list
                             (.github/ISSUE_TEMPLATE/bug_report.yml): commit that file with the release
  release.py all [DIR] [--pre N]   build + package
  release.py publish DIR [--repo OWNER/NAME] [--yes] [--draft]
                             create the GitHub release v<release> on PACKAGES_REPO (default; manifest.json: a
                             pre-release is published as one, a release is marked Latest) with DIR's assets and NOTES.md
                             as its text (gh CLI); asks first unless --yes. REPO's own releases are the installer's
                             (.github/workflows/installer.yml): a release of the mod is refused there. Then main-notes.
  release.py main-notes [DIR]
                             REPO's draft v<installer version> (drafted by the workflow on the tag) gets NOTES-main.md
                             as its whole text and the title "MHGU Definitive Edition <version>"; a published release
                             is left alone

Packages: core-<v>.zip = MHGU Definitive Edition/exefs/{subsdk1, <build id>.ips} + MHGU Definitive
Edition/romfs/nativeNX/mhgu_de/<every monster>.bin and <every shared package appending items>.bin (tools/alloc.py
data_entries; always installed together: gear and item IDs depend on all of them, whatever packages are installed) + the
icon atlases micon_sd/hd.tex and hudicon_sd/hd.tex + the sounds se4u.* (tools/se4u.py); <monster>-<v>.zip =
MHGU Definitive Edition/romfs/... (that monster's assets, optional); map-<map>-<v>.zip = a map package's RomFS
(maps/<map>: a ported arena, installed with the monsters that require it); shared-<name>-<v>.zip = a shared
package's RomFS (shared/<name>, kind "utility": installed
with the packages that require it; shared/frenzy = the frenzy arcs). Every zip extracts into the game's mod directory ('<mods>/contents/<title>/' for Ryujinx,
'<load>/<TITLE>/' for the yuzu family) and they merge into the one 'MHGU Definitive Edition' folder.
MHGU-Definitive-Edition-<release>-all-in-one.zip = all of them merged (core, every monster, every map) for players who
install by hand: one download, one extract (issue #34); not in manifest.json (the installer takes the packages), and
refused at GitHub's 2 GiB limit per release file. NOTES.md (the release text on PACKAGES_REPO): What's new
(notes/release-news.md, one section per core version: write it before packaging), then how to install: the installer,
or by hand (the all-in-one zip, or the zips and the maps each monster needs). NOTES-main.md (the text of REPO's release,
the page players land on): what the mod is, What's new, the monsters and their quests (read from the quest files), how
to install (the installer's four files, or the zips on PACKAGES_REPO), online play and removals.
manifest.json (schema 2) is what the MHGU Definitive Edition Installer reads (installer/core/src/manifest.rs,
notes/installer.md): the release, every package with its zip, size, sha256, requires and every file (path below 'MHGU
Definitive Edition/', size, sha256), its name in each installer language as the game shows it (titles; class and with:
GU's class name and the package's other monsters, the subtitle; English subtitle for older installers), its quests
(a map's Harvest Tours; board, stars and name in each installer language: its card in the installer), the save
migrations and cleaning data (empty until the installer migrates saves),
the save format (schema 2, core 3.0.0: the quest list entries that are the mod's, for its own save files) and extra
warnings. The releases before 2.0.0 (MH4U Port v1.x, on REPO) have none: the installer supports 2.0.0 and
later.
"""
import glob, hashlib, io, json, os, re, struct, subprocess, sys, tomllib, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import alloc, paths, portdata, se4u, ui_icons

ROOT = paths.ROOT
TITLE_ID = '0100770008DD8000'
MOD_NAME = 'MHGU Definitive Edition'
MANIFEST_SCHEMA = 2        # bump on a change an older installer would misread (installer/core/src/manifest.rs);
                           # 2: save_format, the mod's own save files (core 3.0.0)
INSTALLER_MIN = '2.1.0'    # oldest installer that installs this release (it asks for its own update otherwise)
LEGACY_NAME = 'MH4U Port'  # the mod's folder before 2.0.0 (installer/core/src/places.rs LEGACY_FOLDER)
REPO = 'Scrimas/MHGU-Definitive-Edition'                    # the code and the installer's releases
PACKAGES_REPO = 'Scrimas/MHGU-Definitive-Edition-Packages'  # the mod's releases (installer/core/src/lib.rs)
MODULE_OUT = os.path.join(ROOT, 'module', 'out')
BUG_FORM = os.path.join(ROOT, '.github', 'ISSUE_TEMPLATE', 'bug_report.yml')   # bug_form()
ASSET_MAX = 2 << 30        # GitHub: a release file is under 2 GiB
INSTALLER_FILES = (('x86_64', '.exe', 'Windows 10 / 11'), ('arm64', '.exe', 'Windows 11 on ARM'),
                   ('x86_64', '.AppImage', 'Linux'), ('arm64', '.AppImage', 'Linux on ARM'))   # packaging/build.py


def toml(path):
    with open(path, 'rb') as f:
        return tomllib.load(f)


# the installer's languages (installer/gui/src/i18n.rs LANGS) in the order of a data file's NAME (portdata LANGS + ZH)
SHOWN = (('en', 'eng'), ('fr', 'fre'), ('de', 'ger'), ('it', 'ita'), ('es', 'spa'), ('zh_TW', 'chT'), ('zh_CN', 'chS'))
GU_CLASSES = range(253, 268)   # monsterName entries: GU's monster classes (package.toml class = the English one)
_CLASSES = []


_GU_HP = {}


def gu_lowest_hp():
    """{(village, star, rank class): GU's lowest boss HP row} over every boss slot of GU's listed board quests (IDs
    below 20000), the floor every quest builder keeps (never below GU's own rows); questData +0x12 star, +0x13 class"""
    if not _GU_HP:
        sys.path.insert(0, paths.GU_PY)
        from romfs import RomFS
        from quest4u import arc_files
        import modsave
        rom = RomFS(paths.GU_ROMFS)
        have = set(rom.files)
        for qid in modsave.gu_quest_indexes():
            p = '/nativeNX/loc/arc/quest/q%07d.arc' % qid
            if qid >= 20000 or p not in have: continue          # event lists, DUMMY entries
            d = arc_files(rom.read(p)).get('loc\\quest\\questData\\questData_%07d' % qid)
            if not d: continue
            d = d[1]
            for k in range(5):
                if struct.unpack_from('<H', d, 0x64 + 13 * k)[0]:
                    key = (qid < 10000, d[0x12], d[0x13])
                    _GU_HP[key] = min(_GU_HP.get(key, 255), d[0x64 + 13 * k + 5])
    return _GU_HP


def gu_classes():
    """{English class: {installer language: GU's own name}} of monsterName 253..267"""
    if not _CLASSES:
        sys.path.insert(0, paths.GU_PY)
        from romfs import RomFS
        import gmd
        rom = RomFS(paths.GU_ROMFS)
        s = [(code, portdata.zh_text(rom, lang)[0] if lang in portdata.ZH else gmd.gmd_strings(
            rom.read('/nativeNX/%s/GUI/06_msg/monsterName_%s.gmd' % (lang, lang)))) for code, lang in SHOWN]
        _CLASSES.append({s[0][1][i]: {code: x[i] for code, x in s} for i in GU_CLASSES})
    return _CLASSES[0]


def entry_names(e):
    """{installer language: name} of entry e as the game shows it (its data file's NAME), None without one; a
    format-1 data file gives English for Chinese, as the game did"""
    hdr, secs = portdata.read(os.path.join(paths.gen(e), e + '.bin'))
    n = [portdata.decode(t, b, portdata.nlangs(hdr))['name'] for t, b in secs if t == 'NAME']
    n += [[x[0] for x in a['text']] for t, b in secs if t == 'TXTA'    # an appended name (portdata.name_section)
          for a in portdata.decode(t, b, portdata.nlangs(hdr)) if a['gmd'] == 'monsterName']
    if not n:
        return None
    n = n[0] + [n[0][0]] * (len(SHOWN) - len(n[0]))
    return {code: x for (code, _), x in zip(SHOWN, n)}


def map_titles(p):
    """{installer language: the map's quest-board name}: 4U's mapName[stage_4u] in its five languages, the Chinese
    from lang/zh_*.toml [maps] board (English without one)"""
    from items4u import msg4u, gu_text
    out = {code: gu_text(msg4u(lang)['mapName'][p['stage_4u']]) for code, lang in SHOWN if lang in portdata.LANGS}
    import translate
    for code in translate.GAME:
        b = translate.load(code).get('maps', {}).get(p['name'], {}).get('board')
        out[code] = b or out['en']
    return out


def shown_names(p):
    """(titles, class, with) of a package for the manifest: its name, class (GU's) and the other named entries
    (Shah Dalamadur), each {installer language: text}; a map has its quest-board names (map_titles); a bundle or a
    shared package its package.toml [titles], and [subtitles] as its class (the installer shows the class in its
    language as the card's second line); so does a monster package with [titles] (the Apex package: its 8 entries show
    their parents' names and span five classes)"""
    if p.get('kind') == 'map':
        return map_titles(p), {}, []
    if p.get('kind') in ('bundle', 'utility') or 'titles' in p:
        return dict(p.get('titles', {'en': p['title']})), dict(p.get('subtitles', {})), []
    names = [n for n in (entry_names(m['name']) for m in shown_entries(p)) if n]
    return names[0], gu_classes()[p['class']], names[1:]


def shown_entries(p):
    """a package's entries with its package.toml `main` first (its name and icon in the installer: the Desert Seltas
    Queen's package), else in allocations.toml order (which never changes: it orders the appended quests)"""
    return sorted(p['entries'], key=lambda m: m['name'] != p.get('main'))


def vtuple(v):
    return tuple(int(x) for x in v.split('.'))


def core():
    return toml(os.path.join(ROOT, 'module', 'core.toml'))


def packages():
    """one dict per package: its package.toml + romfs = its RomFS folder + entries = its allocations.toml entries (one
    data file each) + alloc = the first entry + data = the entries whose data file it brings (a monster package's
    entries; a shared package's own [[shared]] entry when it appends items, a map's own [[map]] entry when it has
    [map.append]: alloc.data_entries; all ship in core); monster packages in registry order, then the map packages
    (maps/<name>: no entries, alloc None; tours = boards = its Harvest Tour quests, allocations.toml [[map]])"""
    out = []
    for p in alloc.packages():
        ents = [m for m in alloc.monsters() if alloc.package(m) == p]
        out.append(dict(toml(os.path.join(paths.monster(p), 'package.toml')), entries=ents, alloc=ents[0],
                        romfs=paths.romfs(p), data=ents))
    for mp in paths.maps():
        ts = [t for t in alloc.tours() if t['map'] == mp]
        out.append(dict(toml(os.path.join(paths.map_dir(mp), 'package.toml')), entries=[], alloc=None,
                        data=[e for e in alloc.map_data() if e['name'] == mp],   # its own data file (core zip)
                        romfs=paths.map_romfs(mp), tours=[t['quest'] for t in ts], boards=[t['quest'] for t in ts]))
    for b in paths.bundles():               # bundles/<name>: no files (an empty zip), `requires` only
        out.append(dict(paths.package_toml(b), entries=[], alloc=None, data=[], romfs=None))
    for s in paths.shared():                # shared/<name>: installed with the packages requiring it, or ticked when its
        qs = [t['quest'] for t in alloc.pkg_quests() if t['pkg'] == s]   # package.toml has card = true; its quests
        out.append(dict(paths.package_toml(s), entries=[], alloc=None, romfs=os.path.join(paths.package_dir(s), 'romfs'),
                        data=[e for e in alloc.data_entries() if e['name'] == s],
                        tours=qs, boards=qs))   # (allocations.toml [[shared]]) are listed like a map's tours
    return out


def zip_name(p):
    """<monster>-<v>.zip, map-<map>-<v>.zip, bundle-<bundle>-<v>.zip (empty), shared-<name>-<v>.zip"""
    return ({'map': 'map-%s-%s.zip', 'bundle': 'bundle-%s-%s.zip', 'utility': 'shared-%s-%s.zip'}.get(
        p.get('kind'), '%s-%s.zip')) % (
        p['name'], p['version'])


def clean_env():
    env = dict(os.environ)
    for k in ('GOG_DEFINES', 'GOG_MOD_ROOT', 'PORT_ASSETS'):
        env.pop(k, None)
    return env


def build():
    for p in packages():
        if p.get('kind') == 'bundle':        # no files, no build.py (bundles/harvest_tours: its requires only)
            continue
        print('== build %s' % p['name'], flush=True)
        subprocess.run([sys.executable, os.path.join(paths.package_dir(p['name']), 'build.py')], check=True,
                       env=clean_env())
    print('== build module', flush=True)
    subprocess.run([sys.executable, os.path.join(ROOT, 'module', 'build.py')], check=True, env=clean_env())


def build_id():
    ips = [f for f in os.listdir(MODULE_OUT) if f.endswith('.ips')]
    assert len(ips) == 1, ips
    return ips[0]


def check():
    """[problem] of the current outputs (empty = releasable)"""
    bad = ['allocations.toml: ' + e for e in alloc.check()] + moved_ids()
    steps = migrations(core()['version'])
    if [s['step'] for s in steps] != list(range(1, len(steps) + 1)):
        bad.append('migrations.toml: steps are numbered 1, 2, 3... in order (%s)' % [s['step'] for s in steps])
    c = core()
    defines = open(os.path.join(MODULE_OUT, 'defines.txt')).read().split() \
        if os.path.exists(os.path.join(MODULE_OUT, 'defines.txt')) else ['(module not built)']
    if defines:
        bad.append('module built with %s: rebuild without test switches (release.py build)' % ' '.join(defines))
    owner = {}
    for p in packages():
        name = p['name']
        if vtuple(p['requires_core']) > vtuple(c['version']):
            bad.append('%s requires core %s, core is %s' % (name, p['requires_core'], c['version']))
        for e in (m['name'] for m in p['data']):
            data = os.path.join(paths.gen(e), e + '.bin')
            if not os.path.exists(data):
                bad.append('%s: no data file %s' % (e, data)); continue
            hdr, _ = portdata.read(data)
            if hdr['version'] != portdata.version(e)[1]:
                bad.append('%s: data file version %x != package.toml %s' % (e, hdr['version'], p['version']))
            if os.path.getmtime(data) < os.path.getmtime(os.path.join(paths.package_dir(e), 'package.toml')):
                bad.append('%s: data file older than package.toml (repack)' % e)
        if p.get('kind') not in ('map', 'bundle', 'utility') and 'titles' not in p and all(os.path.exists(os.path.join(paths.gen(m['name']), m['name'] + '.bin'))
                                          for m in p['entries']):
            if p.get('class') not in gu_classes():
                bad.append('%s: class %r is not one of GU\'s (%s)' % (name, p.get('class'), ', '.join(gu_classes())))
            else:
                titles = shown_names(p)[0]
                if titles['en'] != p['title']:
                    bad.append('%s: package.toml title %r, the game shows %r' % (name, p['title'], titles['en']))
                if p.get('zh') and titles['zh_CN'] != p['zh'][shown_entries(p)[0]['name']][1]:
                    bad.append('%s: data file has no Chinese name (rebuild its name step)' % name)
        if p.get('kind') in ('bundle', 'utility') or 'titles' in p:
            codes = {code for code, _ in SHOWN}
            for key in ('titles', 'subtitles'):
                if set(p.get(key, {})) != codes:
                    bad.append('%s: package.toml [%s] needs %s' % (name, key, ', '.join(sorted(codes))))
        if p.get('kind') == 'bundle':        # no files: its requires are checked by tools/alloc.py
            continue
        if p.get('kind') == 'map':
            zh = [z for z in ('chT', 'chS') if not os.path.isdir(os.path.join(p['romfs'], 'nativeNX', z, 'arc', 'stage'))]
            if zh:
                bad.append('%s: no %s map UI (its builder copies the English, as GU does)' % (name, ' / '.join(zh)))
        rf = p['romfs']
        files = [os.path.relpath(os.path.join(d, f), rf) for d, _, fs in os.walk(rf) for f in fs]
        if not files:
            bad.append('%s: empty romfs %s' % (name, rf))
        for rel in files:
            if rel in owner:
                bad.append('RomFS path %s shipped by %s and %s' % (rel, owner[rel], name))
            owner[rel] = name
            m = re.search(r'questData_(\d{7})\.ext$', rel)
            if m:                    # boss record +5 = HP row: test builds (--hp-table N) use rows 0..9 (5 % HP), below
                qd = open(os.path.join(rf, rel), 'rb').read()   # GU's lowest at a hub board; the first boss used (a
                                     # Harvest Tour's intruder sits in slot 2)
                qid = int(m.group(1))
                hp = next((qd[0x64 + 13 * k + 5] for k in range(5) if struct.unpack_from('<H', qd, 0x64 + 13 * k)[0]),
                          qd[0x69])
                if qid not in [q for m in p['entries'] for q in m.get('quests', [])] + p.get('tours', []):
                    bad.append('%s: quest %d is not in its allocations' % (name, qid))
                # GU's village Low Rank rows go down to 7 (★4), so no fixed bound; 10 on a board where GU has no boss
                low = gu_lowest_hp().get((qid < 10000, qd[0x12], qd[0x13]), 10)
                if hp < low:
                    bad.append('%s: quest %d has HP row %d, below GU\'s lowest %d at its board (a test build?)' % (
                        name, qid, hp, low))
    import translate
    for code, r in translate.check().items():
        if r['missing'] or r['stale']:
            bad.append('lang/%s.toml: %d missing, %d stale translations (tools/translate.py check %s)' % (
                code, len(r['missing']), len(r['stale']), code))
    for e in (m['name'] for p in packages() for m in p['data']):
        data = os.path.join(paths.gen(e), e + '.bin')
        lt = max([os.path.getmtime(f) for f in glob.glob(os.path.join(translate.LANG_DIR, '*.toml'))] or [0])
        if os.path.exists(data) and os.path.getmtime(data) < lt:
            bad.append('%s: data file older than lang/ (repack: tools/portdata.py pack %s)' % (e, e))
    return bad


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def write_zip(path, members):
    """members: [(zip path, source file)] -> deterministic zip (sorted, fixed timestamps)"""
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for arc, src in sorted(members):
            zi = zipfile.ZipInfo(arc, date_time=(2026, 1, 1, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o644 << 16
            with open(src, 'rb') as f:
                z.writestr(zi, f.read(), compresslevel=9)


def all_in_one_name(rel):
    return '%s-%s-all-in-one.zip' % (MOD_NAME.replace(' ', '-'), rel)


def write_all_in_one(out, rel, members):
    """the all-in-one zip of release rel from every package zip's members (core, every monster, every map: their paths
    never overlap, check()); exits when it reaches GitHub's limit (split it then)"""
    seen = set()
    dup = sorted({a for a, _ in members if a in seen or seen.add(a)})
    assert not dup, 'shipped by two packages: %s' % dup
    path = os.path.join(out, all_in_one_name(rel))
    write_zip(path, members)
    if os.path.getsize(path) >= ASSET_MAX:
        size = os.path.getsize(path)
        os.remove(path)
        sys.exit('%s: %d bytes, GitHub takes release files under %d: split it' % (all_in_one_name(rel), size, ASSET_MAX))


def release_id(pre=None):
    """the release (= tag without 'v'): the core version, '<core>-pre.N' for a pre-release"""
    return core()['version'] + ('-pre.%d' % pre if pre else '')


def zip_files(path):
    """[{path below 'MHGU Definitive Edition/', size, sha256}] of a written zip, in zip order"""
    out = []
    with zipfile.ZipFile(path) as z:
        for zi in z.infolist():
            if zi.is_dir(): continue
            assert zi.filename.startswith(MOD_NAME + '/'), zi.filename
            with z.open(zi) as f:
                h = hashlib.sha256()
                for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
            out.append(dict(path=zi.filename[len(MOD_NAME) + 1:], size=zi.file_size, sha256=h.hexdigest()))
    return out


def write_icons(path):
    """icons-<release>.zip: <package>.png per monster and shared package (tools/ui_icons.py package_icons) and per map
    (its minimap: map_icons), deterministic"""
    from PIL import Image
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_STORED) as z:
        for name, img in sorted({**ui_icons.package_icons(), **ui_icons.map_icons()}.items()):
            b = io.BytesIO()
            Image.fromarray(img, 'RGBA').save(b, 'PNG', optimize=True)
            zi = zipfile.ZipInfo(name + '.png', date_time=(2026, 1, 1, 0, 0, 0))
            zi.external_attr = 0o644 << 16
            z.writestr(zi, b.getvalue())
    with zipfile.ZipFile(path) as z:
        return sorted(n[:-4] for n in z.namelist())


MIGRATIONS = os.path.join(ROOT, 'migrations.toml')
ID_KEYS = alloc.RANGES + alloc.LISTS + alloc.SCALARS + alloc.ORDERED + ('em_id', 'stage_alias', 'append', 'package')


def migrations(rel):
    """the migration steps released up to `rel` (migrations.toml), as the manifest lists them"""
    steps = toml(MIGRATIONS).get('step', []) if os.path.exists(MIGRATIONS) else []
    out = []
    for s in sorted(steps, key=lambda s: s['step']):
        if vtuple(s['release'].split('-')[0]) <= vtuple(rel.split('-')[0]):
            out.append({k: s.get(k, []) if k not in ('step', 'release') else s[k]
                        for k in ('step', 'release', 'items', 'decorations', 'armor', 'weapons', 'quests', 'save_slots')})
    return out


def cleaning(p):
    """what a monster package owns in a save (the installer's cleaning on removal): its items and decorations (item ID
    ranges, allocations.toml), its armor series and weapons (class, ID) as its data files append them (TBLA records
    appended to table\\armorSeriesData and table\\weaponNNBaseData from their `base`)"""
    items, armor, weapons = [], [], []
    for m in p['entries']:
        items += [list(m[k]) for k in ('items', 'decorations') if k in m]
        _, secs = portdata.read(os.path.join(paths.gen(m['name']), m['name'] + '.bin'))
        for tag, b in secs:
            if tag != 'TBLA':
                continue
            for t in portdata.decode(tag, b):
                ids = list(range(t['base'], t['base'] + t['count']))
                w = re.fullmatch(r'table\\weapon(\d\d)BaseData', t['path'])
                if t['path'] == 'table\\armorSeriesData':
                    armor += ids
                elif w:
                    weapons += [[int(w.group(1)), i] for i in ids]
    return dict(items=items, armor=sorted(set(armor)), weapons=weapons)


def last_tag():
    """the newest release tag v<major.minor.patch> before this one (None without git or tags)"""
    r = subprocess.run(['git', '-C', ROOT, 'tag', '--list', 'v*'], capture_output=True, text=True)
    tags = [t for t in r.stdout.split() if re.fullmatch(r'v\d+\.\d+\.\d+', t) and t != 'v' + core()['version']]
    return max(tags, key=lambda t: vtuple(t[1:])) if r.returncode == 0 and tags else None


def moved_ids():
    """[problem]: an ID shipped in the last release tag that allocations.toml moved, without a migration step of this
    release (migrations.toml)"""
    tag = last_tag()
    if not tag:
        return []
    r = subprocess.run(['git', '-C', ROOT, 'show', '%s:allocations.toml' % tag], capture_output=True, text=True)
    if r.returncode:
        return []
    old = {m['name']: m for m in tomllib.loads(r.stdout).get('monster', [])}
    now = {m['name']: m for m in alloc.monsters()}
    names = [m['name'] for m in tomllib.loads(r.stdout).get('monster', [])]
    bad = []
    if [n for n in now if n in old] != names:
        bad.append('allocations.toml: the entries shipped in %s changed order or left (registry order)' % tag)
    # a table no entry appended to at the tag (rapidshot since 3.1.0) moves no shipped ID, whoever appends to it now
    shipped_tables = {t for o in old.values() for t in o.get('append', {})}
    for n, o in old.items():
        for k in ID_KEYS:
            cur = now[n].get(k) if n in now else None
            if k == 'append' and cur is not None:
                cur = {t: v for t, v in cur.items() if t in shipped_tables}
            grown = k in ('quests', 'quest_slots') and isinstance(cur, list) and cur[:len(o.get(k, []))] == o.get(k, [])
            if n in now and o.get(k) != cur and not grown:      # a new quest after the shipped ones moves nothing
                bad.append('allocations.toml: %s %s changed since %s (%s -> %s)' % (n, k, tag, o.get(k), now[n].get(k)))
        # guest_in only grows: module/notes.c keys a guest's spawn bit in the save store by its index (core 3.3.0)
        og, cg = o.get('guest_in', []), now[n].get('guest_in', []) if n in now else []
        if n in now and cg[:len(og)] != og:
            bad.append('allocations.toml: %s guest_in changed since %s (%s -> %s: append only)' % (n, tag, og, cg))
    old_sh = {e['name']: e for e in tomllib.loads(r.stdout).get('shared', [])}   # shared packages: quests, items
    now_sh = {e['name']: e for e in alloc.shared()}
    for n, o in old_sh.items():
        for k in ('quests', 'items', 'append', 'append_after'):
            cur = now_sh.get(n, {}).get(k)
            grown = k == 'quests' and isinstance(cur, list) and cur[:len(o.get(k, []))] == o.get(k, [])
            if o.get(k) != cur and not grown:
                bad.append('allocations.toml: shared %s %s changed since %s (%s -> %s)' % (n, k, tag, o.get(k), cur))
    steps = [s for s in migrations(core()['version']) if s['release'] == core()['version']]
    if bad and steps:
        print('allocations moved shipped IDs since %s, with migration step(s) %s: check that they cover:\n  %s' % (
            tag, [s['step'] for s in steps], '\n  '.join(bad)))
        return []
    return [b + ' (shipped IDs never move: a migration step in migrations.toml if it must)' for b in bad]


def save_format():
    """the mod's own save files (core 3.0.0, notes/mod-save-format.md): the quest list entries that are the mod's,
    the list the core carries too (module/build.py modsave_quests_h, from tools/modsave.py quest_bits)"""
    import modsave
    return dict(version=1, quests=[[i, q] for i, q in modsave.quest_bits()])


def manifest(rel, pre, c, pk, out, icons):
    """manifest.json of the release in out (the zips written): what the installer reads"""
    def pkg(name, kind, title, version, zname, **more):
        z = os.path.join(out, zname)
        return dict(name=name, kind=kind, title=title, version=version, zip=zname, size=os.path.getsize(z),
                    sha256=sha256(z), **more, files=zip_files(z))
    ps = [pkg('core', 'core', 'Core', c['version'], 'core-%s.zip' % c['version'], subtitle='Needed by every monster',
              requires=[])]
    for p in pk:
        titles, cls, also = shown_names(p)
        sub = cls.get('en', '') + ''.join(', with ' + o['en'] for o in also)   # older installers show it as is
        more = dict(subtitle=sub, titles=titles, requires=p.get('requires', []), requires_core=p['requires_core'])
        if cls: more.update({'class': cls, 'with': also})
        if p.get('kind') == 'map':
            more['folder'] = p['folder']
        elif p.get('kind') in ('bundle', 'utility'):
            more['subtitle'] = p.get('subtitles', {}).get('en', '')
            if p.get('card'): more['card'] = True     # a utility shown with the monsters (the frenzy package)
        else:
            more['entries'] = [m['name'] for m in p['entries']]
        if p['name'] in icons: more['icon'] = p['name'] + '.png'
        if p['romfs']:
            qs = [q for _, q in quest_list(p)]
            if qs: more['quests'] = qs
        ps.append(pkg(p['name'], p.get('kind', 'monster'), p['title'], p['version'], zip_name(p), **more))
    return dict(schema=MANIFEST_SCHEMA, release=rel, prerelease=bool(pre), installer_min=INSTALLER_MIN,
                title_id=TITLE_ID, mod_folder=MOD_NAME, icons='icons-%s.zip' % rel, packages=ps,
                migrations=migrations(rel), save_format=save_format(),
                cleaning={p['name']: cleaning(p) for p in pk if p.get('kind') not in ('map', 'bundle', 'utility')},
                warnings=[w if isinstance(w, str) else w['en'] for w in c.get('warnings', [])],
                warnings_i18n=[{'en': w} if isinstance(w, str) else w for w in c.get('warnings', [])])


def package(out, pre=None):
    bad = check()
    if bad:
        sys.exit('not releasable:\n  ' + '\n  '.join(bad))
    os.makedirs(out, exist_ok=True)
    c = core()
    pk = packages()
    rel = release_id(pre)
    members = [('exefs/subsdk1', os.path.join(MODULE_OUT, 'subsdk1')),
               ('exefs/' + build_id(), os.path.join(MODULE_OUT, build_id()))]
    members += [('romfs/nativeNX/mhgu_de/%s.bin' % m['name'], os.path.join(paths.gen(m['name']), m['name'] + '.bin'))
                for p in pk for m in p['data']]
    members += [('romfs/nativeNX/mhgu_de/' + name, os.path.join(MODULE_OUT, name))
                for name in ui_icons.FILES + se4u.FILES]
    core_zip = 'core-%s.zip' % c['version']
    every = [(MOD_NAME + '/' + a, s) for a, s in members]
    write_zip(os.path.join(out, core_zip), every)
    for p in pk:
        rf = p['romfs']                     # None: a bundle, an empty zip
        mem = [(MOD_NAME + '/romfs/' + os.path.relpath(os.path.join(d, f), rf).replace(os.sep, '/'), os.path.join(d, f))
               for d, _, fs in (os.walk(rf) if rf else []) for f in fs]
        write_zip(os.path.join(out, zip_name(p)), mem)
        every += mem
    write_all_in_one(out, rel, every)
    icons = write_icons(os.path.join(out, 'icons-%s.zip' % rel))
    with open(os.path.join(out, 'manifest.json'), 'w', encoding='utf-8') as f:
        json.dump(manifest(rel, pre, c, pk, out, icons), f, indent=1, ensure_ascii=False)
        f.write('\n')
    with open(os.path.join(out, 'NOTES.md'), 'w', encoding='utf-8') as f:
        f.write(notes(c, pk, pre))
    with open(os.path.join(out, 'NOTES-main.md'), 'w', encoding='utf-8') as f:
        f.write(notes_main(c, pk, rel, pre))
    for f in sorted(os.listdir(out)):
        print('%10d %s' % (os.path.getsize(os.path.join(out, f)), os.path.join(out, f)))
    if bug_form(rel):
        print('bug report form: %s added to its release list (commit %s)' % (rel, os.path.relpath(BUG_FORM, ROOT)))
    return out


NEWS = os.path.join(ROOT, 'notes', 'release-news.md')   # "## v<core version>" sections: this release's What's new


def news(version):
    """the What's new section of notes/release-news.md for this core version (its lines up to the next '## v')"""
    text = open(NEWS).read().split('\n')
    head = '## v' + version
    assert head in text, '%s has no section %s' % (NEWS, head)
    i = text.index(head) + 1
    j = next((k for k in range(i, len(text)) if text[k].startswith('## v')), len(text))
    return [l for l in text[i:j]]


def quest_list(p):
    """[(monster title, quest)] of a package's shipped quests (a map's: its Harvest Tours), quest = dict(board, star,
    titles): board from the ID ('village' below 10000, GU's numbering, else 'hub'; questData +0x11 is a quest type, not
    the board: GU uses 0..10 on both), star = questData +0x12 (Hub: 1..7 = Low / High Rank, 11.. = G1..; Village: the
    star count), titles = {installer language: its GMD's first string}"""
    sys.path.insert(0, paths.GU_PY)
    import gmd
    rf, out = p['romfs'], []
    label = p['title'] + (' (Harvest Tours)' if p.get('kind') == 'map' else '')
    gmd_path = os.path.join(rf, 'nativeNX', '%s', 'quest', 'questData', 'questData_%07d_%s.gmd')
    for m in shown_entries(p) + ([{'title': label, 'quests': p['boards']}] if p.get('boards') else []):
        for q in m.get('quests', []):
            qd = open(os.path.join(rf, 'nativeNX/loc/quest/questData/questData_%07d.ext' % q), 'rb').read()
            titles = {code: gmd.gmd_strings(open(gmd_path % (lang, q, lang), 'rb').read())[0] for code, lang in SHOWN}
            out.append((m.get('title', p['title']),
                        dict(board='village' if q < 10000 else 'hub', star=qd[0x12], titles=titles)))
    return out


def quests(p):
    """[(monster title, rank, quest title)] of a package's shipped quests (quest_list), in English"""
    out = []
    for who, q in quest_list(p):
        star = q['star']
        if q['board'] == 'village':
            rank = 'Village ★%d' % star
        else:
            rank = 'Hub ' + ('G★%d' % (star - 10) if star > 10 else '%s ★%d' % ('High Rank' if star >= 4 else 'Low Rank',
                                                                                  star))
        out.append((who, rank, q['titles']['en']))
    return out


def bug_form(rel):
    """the bug report form's release dropdown (id: release) offers `rel` first: GitHub's form and the installer's
    Report a problem read it. True when the file changed"""
    text = open(BUG_FORM, encoding='utf-8').read()
    m = re.search(r'id: release\n(?:.*\n)*?\s+options: (\[.*\])\n', text)
    opts = json.loads(m.group(1))
    if rel in opts:
        return False
    with open(BUG_FORM, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text[:m.start(1)] + json.dumps([rel] + opts, ensure_ascii=False) + text[m.end(1):])
    return True


def notes(c, pk, pre=None):
    """release text: What's new (notes/release-news.md), then how to install: the installer, or by hand"""
    v = c['version']
    by = {p['name']: p for p in pk}
    assert all(r in by for p in pk for r in p.get('requires', [])), 'requires a package that is not in the release'
    need = ', '.join('`%s` for %s' % (zip_name(mp), ', '.join(p['title'] for p in pk if mp['name'] in p.get('requires', [])))
                     for mp in pk if mp.get('kind') in ('map', 'utility'))
    lines = (['> **Pre-release**: a test build that may contain bugs; use it at your own discretion (the installer '
              'offers it only when pre-releases are switched on in its Settings).', ''] if pre else []) + \
            ["## What's new"] + '\n'.join(news(v)).strip().split('\n')
    lines += ['', '## Install',
              '**With the installer** (Windows, Linux; PC or ARM): download the [MHGU Definitive Edition Installer]'
              '(https://github.com/%s/releases/latest) and run it. Tick where to install (Ryujinx, the yuzu '
              'family, an SD card...) and the monsters you want: it downloads them with the maps they need, and '
              'updates or removes them later.' % REPO, '',
              '**By hand**:',
              '1. Download from this release only (never mix zips from different releases): `%s` (everything: core, '
              'every monster and every map, nothing else to download), or the zips you want.' % all_in_one_name(
                  release_id(pre)),
              '2. Open the mod folder: Ryujinx: right-click MHGU > Open Mods Directory. yuzu / Eden and others: '
              'right-click MHGU > Open Mod Data Location.',
              '3. Extract the all-in-one zip there, or **core** (always), then the monsters you want and the maps they '
              'need (%s). They all merge into one `%s` folder.' % (need, MOD_NAME),
              '4. To update: delete `%s` (and `%s`, its name before 2.0.0), then extract the new zip(s).'
              % (MOD_NAME, LEGACY_NAME)]
    return '\n'.join(lines) + '\n'


def installer_version():
    return toml(os.path.join(ROOT, 'installer', 'Cargo.toml'))['workspace']['package']['version']


def notes_main(c, pk, rel, pre=None):
    """the text of REPO's release (the installer's: the page players land on): what the mod is, What's new, the
    monsters and their quests, how to install (the installer's files, or this release's zips by hand), the tips"""
    v, f = c['version'], 'MHGU-Definitive-Edition-Installer-%s' % installer_version()
    lines = (['> **Pre-release**: a test build that may contain bugs; use it at your own discretion.', '']
             if pre else []) + \
            ['MH4U monsters in MHGU (Switch 1.4): the monsters, their arenas, music, quests and gear.', '',
             "## What's new"] + '\n'.join(news(v)).strip().split('\n') + ['', '## Monsters and quests',
             'On the Hub quest board (Village: on the village board):']
    for p in pk:
        qs = quests(p)
        for t in dict.fromkeys(t for t, _, _ in qs):
            mine = [(r.replace('Hub ', ''), q) for tt, r, q in qs if tt == t]
            lines.append('- **%s**: %s' % (t, ' · '.join('%s: %s' % (r, ', '.join('*%s*' % q for rr, q in mine if rr == r))
                                                          for r in dict.fromkeys(r for r, _ in mine))))
    lines += ['', '## Install',
              '**With the installer**: download yours below and run it (an AppImage: make it executable first): %s. '
              'Tick where to install (Ryujinx, the yuzu family, an SD card...) and the monsters you want: it downloads '
              'them with the maps they need, and updates or removes them later.'
              % ', '.join('`%s-%s%s` (%s)' % (f, a, ext, what) for a, ext, what in INSTALLER_FILES), '',
              '**By hand**: the zips of this release are on [MHGU-Definitive-Edition-Packages v%s]'
              '(https://github.com/%s/releases/tag/v%s), `%s` holding everything: follow the instructions there.'
              % (rel, PACKAGES_REPO, rel, all_in_one_name(rel)), '',
              '- **Online**: everyone needs the same release and the same monsters.',
              '- **Removing a monster**: unequip its armor and weapons first (their models leave with it).']
    return '\n'.join(lines) + '\n'


def main_notes(out):
    """REPO's draft v<installer version> gets NOTES-main.md as its whole text and the title "MHGU Definitive Edition
    <version>" (the maintainer's format, 2.0.0); a published release is left alone"""
    v = installer_version()
    tag, body = 'v' + v, os.path.join(out, 'NOTES-main.md')
    assert os.path.exists(body), 'package %s first' % out
    r = subprocess.run(['gh', 'release', 'view', tag, '--repo', REPO, '--json', 'isDraft'], capture_output=True,
                       text=True)
    if r.returncode:
        print('no release %s on %s yet (.github/workflows/installer.yml drafts it on the tag): run release.py '
              'main-notes %s once it is there' % (tag, REPO, out))
        return
    d = json.loads(r.stdout)
    if not d['isDraft']:
        print('%s on %s is published: its text is left alone' % (tag, REPO))
        return
    subprocess.run(['gh', 'release', 'edit', tag, '--repo', REPO, '--title', '%s %s' % (MOD_NAME, v), '--notes-file',
                    body], check=True)
    print('%s on %s (draft): NOTES-main.md as its text' % (tag, REPO))


def publish(out, repo, yes, draft):
    body, mf = os.path.join(out, 'NOTES.md'), os.path.join(out, 'manifest.json')
    assert os.path.exists(body) and os.path.exists(mf), 'package %s first' % out
    if repo.lower() == REPO.lower():
        sys.exit("%s's releases are the installer's: the mod's go to %s" % (REPO, PACKAGES_REPO))
    m = json.load(open(mf, encoding='utf-8'))
    tag, pre = 'v%s' % m['release'], m['prerelease']
    files = [os.path.join(out, f) for f in sorted(os.listdir(out)) if f.endswith('.zip')] + [mf]
    assert any(os.path.basename(f).startswith('core-') for f in files), 'package %s first' % out
    assert os.path.exists(os.path.join(out, all_in_one_name(m['release']))), 'no all-in-one zip: package %s again' % out
    print('%s%s %s on %s with %d files:' % ('draft ' if draft else '', 'pre-release' if pre else 'release', tag, repo,
                                          len(files)))
    for f in files: print('  ', os.path.basename(f))
    if not yes and input('publish? [y/N] ').strip().lower() != 'y':
        sys.exit('not published')
    # a pre-release never takes the Latest badge (the installer installs the Latest release, pre-releases on request)
    subprocess.run(['gh', 'release', 'create', tag, '--repo', repo, '--title', 'MHGU Definitive Edition %s' % tag,
                    '--notes-file', body] + (['--prerelease'] if pre else ['--latest']) + (['--draft'] if draft else [])
                   + files, check=True)
    main_notes(out)


def main():
    a = sys.argv[1:]
    pre = None
    if '--pre' in a:
        i = a.index('--pre')
        pre = int(a[i + 1]); assert pre > 0, '--pre N: N from 1'
        del a[i:i + 2]
    default_out = os.path.join(ROOT, 'dump', 'release', 'v' + release_id(pre))
    if not a or a[0] not in ('build', 'check', 'package', 'all', 'publish', 'main-notes'):
        sys.exit(__doc__)
    if a[0] in ('build', 'all'):
        build()
    if a[0] == 'check':
        bad = check()
        print('releasable' if not bad else 'not releasable:\n  ' + '\n  '.join(bad))
        sys.exit(1 if bad else 0)
    if a[0] in ('package', 'all'):
        package(a[1] if len(a) > 1 else default_out, pre)
    if a[0] == 'publish':
        repo = a[a.index('--repo') + 1] if '--repo' in a else PACKAGES_REPO
        publish(a[1] if len(a) > 1 and not a[1].startswith('--') else default_out, repo, '--yes' in a, '--draft' in a)
    if a[0] == 'main-notes':
        main_notes(a[1] if len(a) > 1 else default_out)


if __name__ == '__main__':
    main()
