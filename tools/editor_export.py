"""editor_export.py : the items and gear one PUBLISHED release adds, for MHGU_Editor's asset pack (its
tools/build_assets.py takes the output as 4th argument: names, icons, rarity of the added IDs).

  editor_export.py RELEASE [OUT]   RELEASE like 3.1.1; OUT default dump/editor/mhgu-de-<RELEASE>.json

Only what players have: manifest.json and the core zip are downloaded from the release v<RELEASE> of PACKAGES_REPO
(a draft's assets can't be downloaded without signing in), the zip and each data file checked against that
manifest's sha256. Nothing of this tree is read, so local builds and unreleased packages never get in.
The output holds game text (4U names): it stays in dump/, never commit it.

Output (JSON):
  release, langs   the release; the text languages of the lists below (portdata.TEXT_LANGS)
  items            [{id, rarity, icon, colour, names: [per language]}]: the ITEM sections, GU's DUMMY slots the mod
                   fills (items.c: carry 99)
  tables           {GU table path: [[base, record size, hex records], ...]} by base: the TBLA blocks appended to the
                   tables the editor reads
  texts            {GMD name: [[base, [[string, ...] per language]], ...]} by base: the TXTA strings appended to
                   their texts
  quests           [[list index, quest ID], ...]: the quest list entries that are the mod's (the manifest's
                   save_format), which its save files split by
"""
import hashlib, io, json, os, re, sys, urllib.request, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import paths, portdata, release

DATA = 'romfs/nativeNX/mhgu_de/'
# the GU tables and texts MHGU_Editor's build_assets.py reads names, icons, rarity and slots from
TABLES = re.compile(r'table\\(itemData|armorSeriesData|decoData|weapon\d\d(BaseData|LevelData))')
TEXTS = re.compile(r'itemData|armorSeriesData|weapon\d\dMsgData')


def fetch(rel, name):
    url = 'https://github.com/%s/releases/download/v%s/%s' % (release.PACKAGES_REPO, rel, name)
    try:
        with urllib.request.urlopen(url, timeout=60) as r:
            return r.read()
    except OSError as e:
        sys.exit('%s: %s (is v%s published?)' % (url, e, rel))


def sha(b):
    return hashlib.sha256(b).hexdigest()


def blocks(found, what):
    """found {key: [(base, ...)]} sorted by base; each block must start where the one before ends"""
    for k, v in found.items():
        v.sort(key=lambda b: b[0])
        for a, b in zip(v, v[1:]):
            assert b[0] == a[0] + a[1], '%s %s: block at %d after %d + %d' % (what, k, b[0], a[0], a[1])
    return found


def main(rel, out):
    m = json.loads(fetch(rel, 'manifest.json'))
    if m.get('release') != rel:
        sys.exit('manifest.json of v%s is release %s' % (rel, m.get('release')))
    fmt = m.get('save_format') or {}
    if fmt.get('version') != 1:
        sys.exit('v%s: save_format %s, not 1 (core 3.0.0 and later)' % (rel, fmt.get('version')))
    core = next(p for p in m['packages'] if p['kind'] == 'core')
    z = fetch(rel, core['zip'])
    if sha(z) != core['sha256']:
        sys.exit('%s: sha256 differs from the manifest' % core['zip'])
    zf = zipfile.ZipFile(io.BytesIO(z))
    items, tables, texts = [], {}, {}
    for f in (f for f in core['files'] if f['path'].startswith(DATA) and f['path'].endswith('.bin')):
        d = zf.read(release.MOD_NAME + '/' + f['path'])
        if sha(d) != f['sha256']:
            sys.exit('%s: sha256 differs from the manifest' % f['path'])
        # portdata reads a path: the release's data files are kept beside the output
        p = os.path.join(os.path.dirname(out), 'v' + rel, os.path.basename(f['path']))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, 'wb') as t:
            t.write(d)
        h, secs = portdata.read(p)
        nl = portdata.nlangs(h)
        assert nl == len(portdata.TEXT_LANGS), '%s: data file format %d' % (f['path'], h['format'])
        for tag, b in secs:
            if tag == 'ITEM':
                s = portdata.decode(tag, b, nl)
                items += [dict(id=r[0], rarity=r[1], icon=r[2], colour=r[3], names=[s['text'][l][i][0] for l in range(nl)])
                          for i, r in enumerate(s['items'])]
            elif tag == 'TBLA':
                for t in portdata.decode(tag, b, nl):
                    if TABLES.fullmatch(t['path']):
                        # level rows wait for their sharpness / rapid-fire rows, which a working install appends
                        ok = portdata.TBL_NEEDS_KIREAJI | portdata.TBL_NEEDS_RAPIDSHOT
                        assert not t['flags'] & ~ok, '%s: %s flags %d' % (f['path'], t['path'], t['flags'])
                        tables.setdefault(t['path'], []).append((t['base'], t['count'], t['rec_bytes'], t['records']))
            elif tag == 'TXTA':
                for t in portdata.decode(tag, b, nl):
                    if TEXTS.fullmatch(t['gmd']):
                        texts.setdefault(t['gmd'], []).append((t['base'], len(t['text'][0]), t['text']))
    ids = [i['id'] for i in items]
    assert len(ids) == len(set(ids)), 'an item slot filled twice'
    blocks(tables, 'table')
    blocks(texts, 'text')
    res = dict(release=rel, langs=list(portdata.TEXT_LANGS), items=sorted(items, key=lambda i: i['id']),
               tables={k: [[b, r, h] for b, _, r, h in v] for k, v in tables.items()},
               texts={k: [[b, t] for b, _, t in v] for k, v in texts.items()}, quests=fmt['quests'])
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(res, f, ensure_ascii=False, separators=(',', ':'))
    print('v%s: %d item slots, %d tables, %d texts, %d quests -> %s' % (rel, len(items), len(tables), len(texts),
                                                                      len(fmt['quests']), out))


if __name__ == '__main__':
    a = sys.argv[1:]
    if not 1 <= len(a) <= 2 or not re.fullmatch(r'\d+\.\d+\.\d+(-pre\.\d+)?', a[0]):
        sys.exit(__doc__)
    main(a[0], a[1] if len(a) > 1 else os.path.join(paths.DUMP, 'editor', 'mhgu-de-%s.json' % a[0]))
