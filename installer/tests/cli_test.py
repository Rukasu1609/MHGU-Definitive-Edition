"""cli_test.py : the installer end to end, without a window and without game data: a fake release (dummy files in one
zip made as tools/release.py makes it, a manifest of schema 4) installed by mhgu-de-cli into every kind of place.

  python3 installer/tests/cli_test.py [CLI]      CLI default: installer/target/debug/mhgu-de-cli(.exe)

Checks: the files land where each place wants them (Ryujinx, the yuzu family, the recomp, an SD card, a folder), maps
come and go with their monsters, a hand-extracted install (or the `MH4U Port` folder of a release before 2.0.0) is
replaced only when asked, releases before 4.0.0 (one zip per package) left out, an update to a newer release (its
update zip alone downloaded), the HD textures from their own zip and out with --no-hd, a pre-release only when asked,
a save migrated by a release's step (backed up, every copy), the gear of a removed monster taken off, a save that
cannot be migrated stopping the install, the removal leaves other mods alone. The saves are synthetic (zeros with valid
slot pointers). Exit 1 at the first failure.
"""
import hashlib, json, os, shutil, struct, subprocess, sys, tempfile, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
EXE = '.exe' if os.name == 'nt' else ''
CLI = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'target', 'debug', 'mhgu-de-cli' + EXE)
TID = '0100770008DD8000'
MOD = 'MHGU Definitive Edition'

PACKAGES = [   # name, kind, requires, files
    ('core', 'core', [], ['mod.json', 'exefs/subsdk1', 'exefs/FB08F1D2.ips', 'romfs/nativeNX/mhgu_de/alpha.bin',
                          'romfs/nativeNX/mhgu_de/beta.bin', 'romfs/nativeNX/mhgu_de/LICENSE',
                          'romfs/nativeNX/mhgu_de/CREDITS.md']),
    ('alpha', 'monster', ['arena'], ['romfs/nativeNX/arc/enemy/em100_00.arc', 'romfs/nativeNX/loc/quest/q1.ext']),
    ('beta', 'monster', ['arena'], ['romfs/nativeNX/arc/enemy/em101_00.arc']),
    ('gamma', 'monster', [], ['romfs/nativeNX/arc/enemy/em102_00.arc']),
    ('arena', 'map', [], ['romfs/nativeNX/arc/stage/m28d/m28d.arc', 'romfs/nativeNX/eng/arc/stage/map_com/m28_eng.arc']),
    ('kit', 'utility', [], ['romfs/nativeNX/arc/otomo/kit.arc']),     # a shared utility (the Palico gear): always comes
    ('tours', 'bundle', ['arena'], []),
]
KIT = 'romfs/nativeNX/arc/otomo/kit.arc'
HD = 'romfs/nativeNX/mhgu_de/hd_files.lst'


def sha(b):
    return hashlib.sha256(b).hexdigest()


# a synthetic save (MHGU_Editor docs/11-save-map.md offsets): slot 1 in use, character base SLOT1
SAVE_SIZE, SLOT1 = 5_159_100, 0x18CC9C
ITEM_BOX, EQ_BOX, WORN, STORE = 0x278, 0x62EE, 0x23B39, 0x533A


def blank_save():
    b = bytearray(SAVE_SIZE)
    for k, base in enumerate((0x18CC9C, 0x2AC560, 0x3CBE24)):
        struct.pack_into('<I', b, 0x34 + 4 * k, base - 0x24)
    b[0x28] = 1
    return b


def set_bits(b, at, pos, width, v):
    for k in range(width):
        o, m = at + (pos + k) // 8, 1 << ((pos + k) % 8)
        b[o] = b[o] | m if v >> k & 1 else b[o] & ~m


def get_bits(b, at, pos, width):
    return sum(((b[at + (pos + k) // 8] >> ((pos + k) % 8)) & 1) << k for k in range(width))


def write_save(d, b):
    for c in ('0', '1'):
        os.makedirs(os.path.join(d, c), exist_ok=True)
        for f in ('system', 'system_backup'):
            open(os.path.join(d, c, f), 'wb').write(b)


def make_release(root, tag, version, pre=False, change=(), migrations=(), cleaning=None, save_format=None, base=None,
                 hd=None):
    """a release folder root/<tag>/ with its one zip + manifest.json; `change`: packages whose files differ; `base`: an
    earlier release (its tag), for an update zip of the files changed since (tools/release.py write_updates); `hd`: the
    contents of its one HD texture file, for an HD zip"""
    d = os.path.join(root, tag)
    os.makedirs(d)
    pkgs, assets = [], []
    zname = 'MHGU-Definitive-Edition-%s-all-in-one.zip' % version
    with zipfile.ZipFile(os.path.join(d, zname), 'w', zipfile.ZIP_DEFLATED) as z:
        for name, kind, req, files in PACKAGES:
            pv = version if name in change or kind == 'core' else '1.0.0'
            entries = []
            for f in sorted(files):
                data = ('%s %s %s' % (name, pv, f)).encode()
                zi = zipfile.ZipInfo('%s/%s' % (MOD, f), date_time=(2026, 1, 1, 0, 0, 0))
                zi.compress_type = zipfile.ZIP_DEFLATED
                z.writestr(zi, data)
                entries.append(dict(path=f, size=len(data), sha256=sha(data)))
            p = dict(name=name, kind=kind, title=name.title(), subtitle='', version=pv, since='4.0.0', requires=req,
                     files=entries)
            if kind == 'map': p['folder'] = 28
            pkgs.append(p)
    zb = open(os.path.join(d, zname), 'rb').read()
    m = dict(schema=4, release=version, prerelease=pre, installer_min='4.0.0', title_id=TID, mod_folder=MOD,
             zips=[dict(name=zname, size=len(zb), sha256=sha(zb))], packages=pkgs, migrations=list(migrations),
             cleaning=cleaning or {}, warnings=[])
    if base:
        old = {f['path']: f['sha256'] for p in json.load(open(os.path.join(root, base, 'manifest.json')))['packages']
               for f in p['files']}
        uname = 'Zip-update-%s-to-%s-installer-only.zip' % (base[1:], version)
        files = [f['path'] for p in pkgs for f in p['files'] if old.get(f['path']) != f['sha256']]
        with zipfile.ZipFile(os.path.join(d, zname)) as full, zipfile.ZipFile(os.path.join(d, uname), 'w') as z:
            for f in files:
                z.writestr('%s/%s' % (MOD, f), full.read('%s/%s' % (MOD, f)))
        ub = open(os.path.join(d, uname), 'rb').read()
        m['updates'] = [dict(name=uname, size=len(ub), sha256=sha(ub), files=files)]
    if hd:
        hname = 'Zip-MHGU-Definitive-Edition-HD-%s.zip' % version
        with zipfile.ZipFile(os.path.join(d, hname), 'w') as z:
            z.writestr('%s HD/%s' % (MOD, HD), hd)
        hb = open(os.path.join(d, hname), 'rb').read()
        m['hd'] = dict(zip=dict(name=hname, size=len(hb), sha256=sha(hb)),
                       package=dict(name='hd_textures', kind='hd', title='HD textures', version=version,
                                    files=[dict(path=HD, size=len(hd), sha256=sha(hd.encode()))]))
    if save_format:
        m.update(save_format=save_format)
    json.dump(m, open(os.path.join(d, 'manifest.json'), 'w'), indent=1)
    for f in sorted(os.listdir(d)):
        assets.append(dict(name=f, browser_download_url='%s/%s' % (tag, f), size=os.path.getsize(os.path.join(d, f))))
    return dict(tag_name=tag, prerelease=pre, draft=False, html_url='', published_at='2026-11-09T00:00:00Z', assets=assets)


def publish(root, rels):
    json.dump(rels, open(os.path.join(root, 'releases.json'), 'w'))


def cli(*args, ok=(0,)):
    r = subprocess.run([CLI, *args], capture_output=True, text=True)
    if r.returncode not in ok:
        sys.exit('FAILED: mhgu-de-cli %s -> %d\n%s%s' % (' '.join(args), r.returncode, r.stdout, r.stderr))
    return r


def check(cond, what):
    print(('ok   ' if cond else 'FAIL ') + what, flush=True)
    if not cond:
        sys.exit(1)


def read(p):
    return open(p, encoding='utf-8').read() if os.path.isfile(p) else None


def main():
    tmp = tempfile.mkdtemp(prefix='mhgu-de-cli-')
    try:
        rel = os.path.join(tmp, 'releases')
        os.makedirs(rel)
        os.environ['MHGU_DE_RELEASES'] = rel
        os.environ['MHGU_DE_CACHE'] = os.path.join(tmp, 'cache')
        os.environ.pop('MHGU_MODS_DIR', None)
        v200 = make_release(rel, 'v4.0.0', '4.0.0')
        v110 = make_release(rel, 'v3.1.1', '3.1.1')         # older than the first release the installer installs
        publish(rel, [v200, v110])
        # the places
        ryu, eden, sd, recomp, folder = (os.path.join(tmp, n) for n in ('Ryujinx', 'eden-test', 'sd', 'recomp', 'folder'))
        for d in (ryu, eden, os.path.join(sd, 'atmosphere'), recomp, folder):
            os.makedirs(d)
        open(os.path.join(recomp, 'mhgurecomp' + EXE), 'w').close()
        other = os.path.join(sd, 'atmosphere/contents', TID, 'romfs/other_mod/file.bin')
        os.makedirs(os.path.dirname(other))
        open(other, 'w').write('theirs')
        mods = {
            'ryujinx': os.path.join(ryu, 'mods/contents', TID.lower(), MOD),
            'yuzu': os.path.join(eden, 'load', TID, MOD),
            'recomp': os.path.join(recomp, 'mods', MOD),
            'folder': os.path.join(folder, MOD),
        }
        roots = dict(ryujinx=ryu, yuzu=eden, recomp=recomp, folder=folder, sdcard=sd)
        places = [a for k, r in roots.items() for a in ('--place', '%s:%s' % (k, r))]

        r = cli('releases')
        check(r.stdout.startswith('v4.0.0\t') and 'v3.1.1' not in r.stdout, 'the release list (3.x left out)')
        r = cli('install', *places, '--monsters', 'alpha', ok=(1,))
        check('add --yes' in r.stderr and 'arena add 1.0.0 (for Alpha)' in r.stdout, 'a plan without --yes changes nothing')
        check(not os.path.exists(mods['folder']), '... nothing installed')
        cli('install', *places, '--monsters', 'alpha', '--yes')
        for k, d in mods.items():
            check(read(os.path.join(d, 'romfs/nativeNX/arc/stage/m28d/m28d.arc')) == 'arena 1.0.0 romfs/nativeNX/arc/stage/m28d/m28d.arc'
                  and os.path.isfile(os.path.join(d, 'exefs/subsdk1')) and os.path.isfile(os.path.join(d, 'mhgu-de-install.json'))
                  and os.path.isfile(os.path.join(d, 'mod.json')) and os.path.isfile(os.path.join(d, KIT)),
                  '%s: core, alpha and its map, the shared utility, the record, mod.json' % k)
        a = os.path.join(sd, 'atmosphere')
        check(os.path.isfile(os.path.join(a, 'exefs_patches', MOD, 'FB08F1D2.ips'))
              and os.path.isfile(os.path.join(a, 'contents', TID, 'exefs/subsdk1'))
              and os.path.isfile(os.path.join(a, 'contents', TID, 'romfs/nativeNX/arc/enemy/em100_00.arc'))
              and os.path.isfile(os.path.join(a, 'contents', TID, 'mhgu-de-install.json'))
              and os.path.isfile(os.path.join(a, 'contents', TID, 'romfs/nativeNX/mhgu_de/mod.json'))
              and not os.path.exists(os.path.join(a, 'contents', TID, 'mod.json')), 'sdcard: Atmosphère folders')
        r = cli('install', *places, '--monsters', 'alpha')
        check(r.stdout.count('up to date') == 5, 'installed again: up to date everywhere')
        # beta shares the map; alpha leaves, the map stays; then gamma alone, the map leaves
        cli('install', *places, '--monsters', 'beta', '--yes')
        check(os.path.isfile(os.path.join(mods['ryujinx'], 'romfs/nativeNX/arc/stage/m28d/m28d.arc'))
              and not os.path.exists(os.path.join(mods['ryujinx'], 'romfs/nativeNX/arc/enemy/em100_00.arc')), 'a shared map stays with beta')
        cli('install', *places, '--monsters', 'gamma', '--yes')
        check(not os.path.exists(os.path.join(mods['yuzu'], 'romfs/nativeNX/arc/stage'))
              and not os.path.exists(os.path.join(a, 'contents', TID, 'romfs/nativeNX/arc/stage')), 'the map leaves with its last monster')
        check(os.path.isfile(os.path.join(mods['yuzu'], KIT)), '... the shared utility stays')
        # a newer release: core and gamma change, the rest moves along
        v210 = make_release(rel, 'v4.1.0', '4.1.0', change=('gamma',), base='v4.0.0')
        pre = make_release(rel, 'v4.2.0-pre.1', '4.2.0-pre.1', pre=True)
        publish(rel, [v200, v210, pre])
        r = cli('install', *places, ok=(1,))
        check('gamma update 1.0.0 -> 4.1.0' in r.stdout and 'core update 4.0.0 -> 4.1.0' in r.stdout, 'an update plan (pre-release left out)')
        cli('install', *places, '--yes')
        check(read(os.path.join(mods['recomp'], 'romfs/nativeNX/arc/enemy/em102_00.arc')) == 'gamma 4.1.0 romfs/nativeNX/arc/enemy/em102_00.arc', 'updated')
        check(os.listdir(os.path.join(os.environ['MHGU_DE_CACHE'], '4.1.0')) == ['Zip-update-4.0.0-to-4.1.0-installer-only.zip'],
              '... from the update zip alone')
        fresh = os.path.join(tmp, 'fresh')
        os.makedirs(fresh)
        cli('install', '--place', 'folder:' + fresh, '--yes')
        check(all(os.path.isfile(os.path.join(fresh, MOD, f)) for f in ('romfs/nativeNX/arc/enemy/em100_00.arc', KIT,
                                                                       'romfs/nativeNX/arc/stage/m28d/m28d.arc')),
              'a new place without --monsters: every monster, the bundle and the shared utility')
        r = cli('install', '--place', 'folder:' + folder, '--pre', ok=(1,))
        check('core update 4.1.0 -> 4.2.0-pre.1' in r.stdout, 'the pre-release only with --pre')
        # a hand-extracted install
        hand = os.path.join(tmp, 'hand')
        os.makedirs(os.path.join(hand, MOD, 'romfs/old'))
        open(os.path.join(hand, MOD, 'romfs/old/leftover.arc'), 'w').write('x')
        cli('install', '--place', 'folder:' + hand, '--monsters', 'gamma', '--yes', ok=(3,))
        check(os.path.isfile(os.path.join(hand, MOD, 'romfs/old/leftover.arc')), 'a hand install is kept without --replace')
        cli('install', '--place', 'folder:' + hand, '--monsters', 'gamma', '--yes', '--replace')
        check(not os.path.exists(os.path.join(hand, MOD, 'romfs/old')) and os.path.isfile(os.path.join(hand, MOD, 'mhgu-de-install.json')),
              'replaced with --replace')
        # the mod's folder from before 2.0.0 (MH4U Port): a hand install too, removed with the install
        old = os.path.join(tmp, 'old')
        os.makedirs(os.path.join(old, 'MH4U Port', 'exefs'))
        open(os.path.join(old, 'MH4U Port', 'exefs', 'subsdk1'), 'w').write('v1.9.0')
        r = cli('install', '--place', 'folder:' + old, '--monsters', 'gamma', '--yes', ok=(3,))
        check('the mod from before 2.0.0' in r.stdout and os.path.isdir(os.path.join(old, 'MH4U Port')),
              'the old folder is kept without --replace')
        cli('install', '--place', 'folder:' + old, '--monsters', 'gamma', '--yes', '--replace')
        check(not os.path.exists(os.path.join(old, 'MH4U Port')) and os.path.isfile(os.path.join(old, MOD, 'mhgu-de-install.json')),
              'the old folder goes with the install')
        # a damaged download is refused
        z = os.path.join(rel, 'v4.1.0', 'MHGU-Definitive-Edition-4.1.0-all-in-one.zip')
        open(z, 'ab').write(b'tampered')
        shutil.rmtree(os.environ['MHGU_DE_CACHE'])
        r = cli('install', '--place', 'folder:' + folder, '--monsters', 'gamma,beta', '--yes', ok=(1,))
        check('checksum' in r.stderr and not os.path.exists(os.path.join(mods['folder'], 'romfs/nativeNX/arc/enemy/em101_00.arc')),
              'a download that does not match the manifest is refused')
        # saves: a release with a migration step, then the gear of a monster that leaves
        sd_ = os.path.join(ryu, 'bis/user/save/0000000000000002')
        b = blank_save()
        set_bits(b, SLOT1 + ITEM_BOX, 0, 12, 2977); set_bits(b, SLOT1 + ITEM_BOX, 12, 7, 4)
        struct.pack_into('<HH', b, SLOT1 + EQ_BOX, 1, 1287)               # entry 0: alpha's head (armor series 1287)
        struct.pack_into('<HH', b, SLOT1 + EQ_BOX + 36, 7 + 5, 7)        # entry 1: a GU weapon, class 5
        struct.pack_into('<7H', b, SLOT1 + WORN, 1, 0, 0xFFFF, 0xFFFF, 0xFFFF, 0xFFFF, 0xFFFF)
        write_save(sd_, bytes(b))
        clean = {'alpha': dict(items=[[2977, 2985]], armor=[1287], weapons=[])}
        step1 = dict(step=1, release='4.4.0', items=[[2977, 3050]], decorations=[], armor=[], weapons=[], quests=[], save_slots=[])
        v240 = make_release(rel, 'v4.4.0', '4.4.0', migrations=[step1], cleaning=clean)
        publish(rel, [v200, v210, pre, v240])
        ry = ('--place', 'ryujinx:' + ryu)
        os.environ['MHGU_DE_BACKUPS'] = os.path.join(tmp, 'backups')
        r = cli('install', *ry, '--monsters', 'alpha', '--yes')
        check('save Ryujinx' not in r.stderr and 'migrate [(1, [1])]' in r.stdout, 'a save to migrate is listed')
        for c in ('0/system', '0/system_backup', '1/system', '1/system_backup'):
            s2 = open(os.path.join(sd_, c), 'rb').read()
            check(get_bits(s2, SLOT1 + ITEM_BOX, 0, 12) == 3050 and struct.unpack_from('<HHHHI', s2, SLOT1 + STORE + 4)[0] == 2
                  and struct.unpack_from('<I', s2, SLOT1 + STORE + 12)[0] == 1, 'migrated: item 2977 -> 3050, store v2 level 1 (%s)' % c)
        backups = [os.path.join(dp, f) for dp, _, fs in os.walk(os.environ['MHGU_DE_BACKUPS']) for f in fs]
        check(len(backups) == 4 and all(get_bits(open(f, 'rb').read(), SLOT1 + ITEM_BOX, 0, 12) == 2977 for f in backups),
              'the four copies backed up before the write')
        r = cli('install', *ry, '--monsters', 'alpha', ok=(0, 1))
        check('migrate' not in r.stdout, 'migrated once')
        r = cli('install', *ry, '--monsters', 'gamma', '--yes')
        s2 = open(os.path.join(sd_, '0/system'), 'rb').read()
        check(struct.unpack_from('<2H', s2, SLOT1 + WORN) == (1, 0xFFFF) and struct.unpack_from('<H', s2, SLOT1 + EQ_BOX + 2)[0] == 1287,
              'alpha leaves: its head taken off, kept in the box (unequip)')
        # a save holding another tool's data where the store is: the install stops unless --anyway
        b = bytearray(open(os.path.join(sd_, '0/system'), 'rb').read())
        b[SLOT1 + STORE + 8] ^= 0xFF                                     # the check word: not a store any more
        write_save(sd_, bytes(b))
        step2 = dict(step1, step=2, release='4.5.0', items=[[3050, 3051]])
        v250 = make_release(rel, 'v4.5.0', '4.5.0', migrations=[step1, step2], cleaning=clean)
        publish(rel, [v200, v210, pre, v240, v250])
        r = cli('install', *ry, '--monsters', 'gamma', '--yes', ok=(4,))
        check('cannot be migrated' in r.stdout, 'a save that cannot be migrated stops the install')
        cli('install', *ry, '--monsters', 'gamma', '--yes', '--anyway')
        check(open(os.path.join(sd_, '0/system'), 'rb').read() == bytes(b), '--anyway installs and leaves that save alone')
        # the mod's own save files (core 3.0.0 on): a save from before them is split, once
        sd3 = os.path.join(ryu, 'bis/user/save/0000000000000003')
        b3 = blank_save()
        set_bits(b3, SLOT1 + ITEM_BOX, 0, 12, 2991); set_bits(b3, SLOT1 + ITEM_BOX, 12, 7, 2)
        write_save(sd3, bytes(b3))
        v300 = make_release(rel, 'v5.0.0', '5.0.0', migrations=[step1, step2], cleaning=clean,
                            save_format=dict(version=1, quests=[[1509, 10542]]))
        publish(rel, [v200, v210, pre, v240, v250, v300])
        r = cli('install', *ry, '--monsters', 'gamma', '--yes', '--anyway')
        check('split [1]' in r.stdout, "a save from before the mod's files is listed for the split")
        check(all(os.path.getsize(os.path.join(sd3, c, 'mhgu_de_1.bin')) == 0x8000
                  and get_bits(open(os.path.join(sd3, c, 'system'), 'rb').read(), SLOT1 + ITEM_BOX, 0, 12) == 0
                  for c in '01'), "split: the item in the mod's file of each copy, out of GU's box")
        r = cli('install', *ry, '--monsters', 'gamma', '--anyway', ok=(0, 1))
        check('split' not in r.stdout, 'split once')
        # the HD textures: with the mod by default, their zip alone downloaded, the copy extracted by hand replaced
        hd1 = make_release(rel, 'v5.1.0', '5.1.0', migrations=[step1, step2], base='v5.0.0', hd='HD 1')
        publish(rel, [v300, hd1])
        by_hand = mods['yuzu'] + ' HD'
        os.makedirs(by_hand)
        cli('install', *places, '--yes', '--no-hd', '--anyway')
        check(not os.path.exists(os.path.join(mods['yuzu'], HD)) and os.path.isdir(by_hand), '--no-hd: the mod alone')
        shutil.rmtree(os.environ['MHGU_DE_CACHE'])
        r = cli('install', *places, '--yes', '--anyway')
        hds = [os.path.join(x, HD) for x in mods.values()] + [os.path.join(a, 'contents', TID, HD)]
        check([read(f) for f in hds] == ['HD 1'] * 5, 'the HD textures in every place')
        check(os.listdir(os.path.join(os.environ['MHGU_DE_CACHE'], '5.1.0')) == ['Zip-MHGU-Definitive-Edition-HD-5.1.0.zip'],
              '... from their zip alone')
        check('the HD textures extracted by hand' in r.stdout and not os.path.exists(by_hand),
              '... in place of the folder extracted by hand')
        hd2 = make_release(rel, 'v5.2.0', '5.2.0', migrations=[step1, step2], base='v5.1.0', hd='HD 2')
        publish(rel, [v300, hd1, hd2])
        cli('install', *places, '--yes', '--anyway')
        check([read(f) for f in hds] == ['HD 2'] * 5, 'updated with the next release')
        cli('install', *places, '--yes', '--no-hd', '--anyway')
        check(not any(os.path.exists(f) for f in hds) and os.path.isfile(os.path.join(mods['yuzu'], 'exefs/subsdk1')),
              '--no-hd takes them out, the mod stays')
        cli('install', *places, '--yes', '--anyway')
        # removal
        cli('remove', *places, '--yes', '--anyway')
        check(all(not os.path.exists(d) for d in mods.values()), 'removed from every mod folder')
        left = sorted(os.path.relpath(os.path.join(dp, f), a).replace(os.sep, '/') for dp, _, fs in os.walk(a) for f in fs)
        check(left == ['contents/%s/romfs/other_mod/file.bin' % TID], 'sdcard: only the other mod is left')
        print('all ok')
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    main()
