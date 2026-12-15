"""build_em032_01_arc.py : build nativeNX/arc/enemy/em032_01.arc (Brute Tigrex = GU Tigrex variant 1, ID 0x120) + its
data file section FILE. Blue Yian Kut-Ku's build_em008_01_arc.py is the template (recolour route, frenzy layer, aura).

  build_em032_01_arc.py      build, verify, then write (paths in monsters/4u/brute_tigrex/):
      romfs/nativeNX/arc/enemy/em032_01.arc
      tools/em032_01_manifest.json         (51 manifest fields, file IDs, sources)
      gen/FILE.sec                         (data file section FILE: manifest + file table, tools/portdata.py)

Layout = GU's own variant arcs: the variant's own files under enemy\\em032\\em032_01\\..., the files it shares with
variant 0 under em032_00's paths and file IDs. GU's class uEm032_00 runs it (variant byte 1, notes/plan.md 3): GU's AI
table keeps 4U's Brute branches as variant 1 and GU code e2352c sets his speed factor 1.1 (C, study). 4U runs Brute
Tigrex on Tigrex's class uEm011 and files (C, 2026-12-14): em012.arc ships 86 of its 100 files byte for byte as
em011.arc (motions, camera, Tigrex's effects, sounds, AI table em011_cmd), and em012's attackdata, hitsize, bodydata,
cambodydata and visibility rows equal em011's (asserted in shared_4u). His own:
  mod\\em032_01 (+ _tail) MOD + MRL        GU em032_00's (4U em012's model = em011's, C), texture paths his, with 4U
                                           em012's frenzy layer for the core frenzy engine (module/frenzy.c):
                                           frenzy_model()
  mod\\em032_01_BM                         his 4U colours on GU em032_00's albedo detail (recolour_em032_01.py)
  mod\\em032_01_BM+A, _NM_MIRROR, _blood_BM  GU em032_00's under his paths (the rage layer stays GU's: recolour)
  mod\\em032_01 XFS                        GU em032_00's parts states (his 4U rows = em011's, C), frenzy groups hidden
  effect\\pel\\em\\em032_01u + effect\\psl\\...\\em032_01_2   GU's + his 4U em012_1 records 2001..2004 (effects_em032_01.py)
                                           + the frenzy aura (4U MEF em011_0, shipped in em012.arc: frenzy_arc.add_aura)
  dt_tune\\em032_01_dttune, dt_base\\em032_01_dtbase   GU em032_00's with 4U em012's values where 4U em011 and em012
                                           differ (Tigerstripe's rule, dt_merge)
  hagi\\hagi_s0..s4_em032_01               carves: 4U High tables in s2, G in s4, GU's filler in s0 / s1 / s3
  area_link / area_eat / map_info / area_select (em032_01)   GU em032_00's with map 24 (Heaven's Mount alias) from 4U
                                           em012's stage-5 data (tools/routes_hm.py) and maps 12 / 13 / 5 from his
                                           stage-15 / 3 / 17 data (tools/routes_native.py); NATIVE_MAPS below
  cmd_tbl\\em032_01_cmdtbl                his AI table (tools/ai_em032_01.py, PR 89 Nachtrag 3)
  shared, GU em032_00 (original paths + file IDs): motion banks, camera, sounds, PEL c, PSL banks 0 / 1 / 3, shells,
      attack / hit / body / cambody data, dtbparts, other area data.
Inputs besides the arcs: dump/converted/em012/dt_*/ (build.py step dt).
"""
import json, os, re, struct, sys, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/brute_tigrex
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import paths
sys.path.insert(0, paths.GU_PY)
from romfs import RomFS
import alloc, arcpack, emc, emdata4u, frenzy_arc, lmt, mod as modlib, mrl, portdata, tex

NAME = 'brute_tigrex'
ALLOC = alloc.monster(NAME)
FILE_ID_BASE, FILE_ID_LAST = ALLOC['file_ids']      # IDs served by the module (allocations.toml)
EM_4U = 12
SRC_4U = os.path.join(ROOT, 'dump/4u/romfs/data/em012.arc')
SRC_4U_TIGREX = os.path.join(ROOT, 'dump/4u/romfs/data/em011.arc')
GU_ARC = '/nativeNX/arc/enemy/em032_00.arc'
OUT_ARC = os.path.join(MON, 'romfs/nativeNX/arc/enemy/em032_01.arc')
OUT_JSON = os.path.join(HERE, 'em032_01_manifest.json')
FILES_TABLE = 0x1732A68          # registry index -> manifest (51 x s32 file IDs)
FILEID_TABLE = 0x15A0CE0         # file ID -> (path hash, type hash), 8 B, entry = ID
T = dict(MOD=0x58A15856, MRL=0x2749C8A8, TEX=0x241F5DEB, LMT=0x76820D81, XFS=0x7CD0E77E)
BS = chr(92)
P4 = 'enemy\\em012\\'            # 4U Brute Tigrex's own paths
P0 = 'enemy\\em032\\em032_00\\'  # GU variant 0
P = 'enemy\\em032\\em032_01\\'   # ours
# manifest fields with our own file: IDs are given in this order (append only: IDs never move once shipped)
OWN_ORDER = [0, 1, 3, 33, 32, 17, 20, 46, 47, 48, 49, 50, 40, 41, 42, 43, 37]   # 37: his AI table (PR 89 Nachtrag 3)
AI_FIELD = 37
MODEL_FIELDS = {0: 'em032_00', 1: 'em032_00_tail'}
AREA_FIELDS = {40: 'area_link', 41: 'area_eat', 42: 'map_info', 43: 'area_select'}
# His area behaviour (C, 4U uEm011 vtable slot 66 0x716548, no species test: Tigrex's and his; read 2026-12-14): stage
# 5 sleeps in 3, eats in 6 (maps/4u/heavens_mount [behaviour.em032_00] the same); stages 1 / 2 / 3 / 15 sleep in 9, stage
# 4 in 7, 17 / 18 in 3 (0x93e0ac r1); eating (0x942358 r1): stage 1 -> 8, 3 -> 2, 4 -> 7, 15 -> 4, 17 / 18 -> 10.
HM_SLEEP, HM_EAT = [3], [6]
# his quests' GU maps besides Heaven's Mount (notes/plan.md 6): Volcanic Hollow 12 (4U 15), Primal Forest 13 (4U 3),
# Dunes 5 (4U 17)
NATIVE_MAPS = [(15, [9], [4]), (3, [9], [2]), (17, [3], [10])]     # [(4U stage, sleep, eat)]
# GU em032_00's area files have no Volcanic Hollow (map 12) records (C: its maps 1 3 5 7 11 13 14 22): the record
# shapes come from a donor that has them. GU Rathian (routes_native's DONOR) has no map 12 either; GU Rathalos has (C,
# scratch donor.py, every class in Tigrex's file's definitions). Every value is still his 4U data.
NATIVE_DONORS = [([NATIVE_MAPS[0]], ('/nativeNX/arc/enemy/em002_00.arc', 'em002_00', 'GU Rathalos\'')),
                 (NATIVE_MAPS[1:], None)]
DT_DIR = os.path.join(ROOT, 'dump/converted/em012')            # build.py step dt
OWN_TEX = ('em032_00_NM_MIRROR', 'em032_00_BM', 'em032_00_BM+A', 'em032_00_blood_BM')


def phash(path):
    return zlib.crc32(path.encode('ascii')) ^ 0xFFFFFFFF


def manifest_of(img, index):
    return list(struct.unpack_from('<51i', img, struct.unpack_from('<I', img, FILES_TABLE + 4 * index)[0]))


def fileid_entry(img, fid):
    return struct.unpack_from('<II', img, FILEID_TABLE + 8 * fid)


def shared_4u(S, notes):
    """assert what lets the other files stay GU Tigrex's: em012.arc's other files equal em011.arc's, and the 4U attack /
    hit / body data and visibility rows of em011 and em012 are equal"""
    _, s11 = arcpack.read(open(SRC_4U_TIGREX, 'rb').read())
    g11 = {(p, t): d for p, t, d in s11}
    own = sorted({p for p, t in S if 'em012' in p})
    shared = [(k, d) for k, d in S.items() if 'em012' not in k[0]]
    assert shared and all(g11.get(k) == d for k, d in shared), 'em012.arc no longer ships em011.arc\'s files'
    d11, d12 = emdata4u.load_4u('em011'), emdata4u.load_4u('em012')
    for name, conv in (('attackdata', lambda d: emdata4u.attackdata(d['etd'])),
                       ('hitsize', lambda d: emdata4u.hitsize(d['etd'])),
                       ('bodydata', lambda d: emdata4u.bodydata(d['emd'], 8)),
                       ('cambodydata', lambda d: emdata4u.bodydata(d['emd'], 9)),
                       ('visibility rows', lambda d: emdata4u.part_rows(d['emd']))):
        assert conv(d11) == conv(d12), name + ' of em011 and em012 differ: convert it too'
    notes.append('4U em012.arc: %d files = em011.arc\'s (motions, camera, Tigrex\'s effects, sounds, AI table), own: '
                 '%s; attackdata / hitsize / bodydata / cambodydata / visibility rows = em011\'s' % (len(shared), own))


def frenzy_model(rom, notes):
    """({(path, type): data} of GU em032_00's MOD / MRL with 4U em012's frenzy layer, {(path, type): data} of that
    layer's own textures), under GU's paths. tools/frenzy_arc.py build (the frenzy package's code for GU Tigrex) run
    on his 4U em instead of em011 (Blue Kut-Ku's way); his MEF family is em011_0 (shipped in em012.arc)"""
    frenzy_arc.SPECIES['em032_00'], frenzy_arc.EFFECT_FAMILY[EM_4U] = EM_4U, 11
    try:
        data, fnotes = frenzy_arc.build('em032_00')
    finally:
        frenzy_arc.SPECIES['em032_00'] = 11
        del frenzy_arc.EFFECT_FAMILY[EM_4U]
    notes += ['frenzy model: ' + n for n in fnotes if not n.startswith('aura')]
    stem = P0 + 'mod' + BS + 'em032_00'
    ents = arcpack.read(data)[1]
    out = {(p, t): d for p, t, d in ents if (p, t) in ((stem, T['MOD']), (stem, T['MRL']))}
    gu = {p for p, t, _ in arcpack.read(rom.read(GU_ARC))[1]}
    tex4 = {(p, t): d for p, t, d in ents if t == T['TEX'] and p.startswith(P0) and p not in gu}
    assert len(out) == 2
    return out, tex4


def gu_model(G, rom, notes, tex4):
    """GU em032_00's model files under his paths (P), in GU's arc order (textures before MRL and MOD: a model fetches
    them by path while it loads), the albedo map in his 4U colours (recolour_em032_01.py). The MRL names textures by
    path; ours swaps em032_00 for em032_01 (same length). tex4: the frenzy layer's own textures, before the MRL."""
    sys.path.insert(0, HERE)
    import recolour_em032_01
    recoloured = recolour_em032_01.build(rom, notes)
    old, new = b'em032_00', b'em032_01'
    out, put_tex4 = [], False
    for p, t, _ in arcpack.read(rom.read(GU_ARC))[1]:
        if not p.startswith(P0 + 'mod' + BS) or t not in (T['TEX'], T['MRL'], T['MOD']): continue
        d = G[(p, t)]
        name = p.split(BS)[-1]
        if t == T['TEX']:
            assert name in OWN_TEX, ('GU em032_00 has another model texture', name)
            if name in recoloured:
                h = tex.parse(d)
                d = tex.encode_gu(recoloured[name], {0x17: 'bc3'}[h['fmt']])
                assert tex.parse(d)['width'] == h['width'] and tex.parse(d)['mips'] == h['mips'], name
        elif t == T['MRL']:
            r = mrl.read(d)
            assert {q.split(BS)[-1] for th, q in r['textures'] if q} <= set(OWN_TEX) | {
                q.split(BS)[-1] for q, _ in tex4}, r['textures']
            if not put_tex4:
                out += [(q.replace(P0, P).replace('em032_00', 'em032_01'), u, tex4[(q, u)]) for q, u in sorted(tex4)]
                put_tex4 = True
            d = d.replace(old, new)
            assert old not in d and [q for th, q in mrl.read(d)['textures']] == [
                q.replace('em032_00', 'em032_01') for th, q in r['textures']]
        else:
            assert old not in d, 'a GU MOD names a path'
        out.append((p.replace(P0, P).replace('em032_00', 'em032_01'), t, d))
    kinds = [t for _, t, _ in out]
    assert len(out) == len(OWN_TEX) + len(tex4) + 4 and \
        kinds.index(T['MRL']) > max(i for i, t in enumerate(kinds) if t == T['TEX'])
    notes.append('model: GU em032_00 MOD / MRL / textures (and its tail model) under em032_01 paths (GU\'s entry '
                 'order), albedo maps %s in his 4U colours' % sorted(recoloured))
    return out


def parts_xfs(gu_xfs, groups, hidden, notes):
    """GU em032_00's parts states for his mesh groups (his 4U rows = em011's, asserted in shared_4u); the frenzy layer's
    groups (hidden) are off in the base state, as GU Tigrex never shows them"""
    r, states = emdata4u.parse_xfs_states(gu_xfs)
    data, nobj = emdata4u.xfs_states(states)
    assert data == gu_xfs[r:], 'XFS round trip differs: emdata4u.xfs_states no longer matches GU files'
    kept = [[(g, v) for g, v in st if g in groups] for st in states]
    unnamed = sorted(set(groups) - {g for st in states for g, _ in st} - set(hidden))
    assert not unnamed, 'em032_01 groups without a GU state: %s' % unnamed
    kept[0] += [(g, 0) for g in hidden]
    data, nobj = emdata4u.xfs_states(kept)
    head = bytearray(gu_xfs[:r])
    struct.pack_into('<I', head, 8, nobj)
    dropped = sorted({g for st in states for g, _ in st} - set(groups))
    notes.append('parts states: %d (GU layout), groups dropped: %s, hidden at spawn (frenzy layer): %s' % (
        len(kept), dropped, list(hidden)))
    return bytes(head) + data


def dt_merge(gu, c11, c12, kind, notes):
    """GU's file with 4U em012's value at every byte where the conversions of 4U em011 and em012 differ (Tigerstripe's
    rule): GU retuned 4U Tigrex at other bytes only (asserted), so his values sit on GU's balance"""
    assert len(gu) == len(c11) == len(c12), (kind, 'sizes differ: convert both with --keep-ranges')
    delta = [i for i in range(len(gu)) if c11[i] != c12[i]]
    retuned = [i for i in range(len(gu)) if gu[i] != c11[i]]
    clash = sorted(set(delta) & set(retuned))
    out = bytearray(gu)
    for i in delta:
        if i in clash: continue
        out[i] = c12[i]
    notes.append('%s: GU em032_00 + %d bytes of 4U em011 -> em012 differences %s; GU\'s retunes of 4U Tigrex kept (%d '
                 'bytes)' % (kind, len(delta) - len(clash), [hex(i) for i in delta if i not in clash][:32],
                             len(retuned)))
    if clash:
        notes.append('%s: OPEN, %d bytes where GU retuned 4U Tigrex AND em011 / em012 differ (GU\'s kept): %s' % (
            kind, len(clash), [hex(i) for i in clash]))
    return bytes(out), delta, clash


def main():
    img = open(paths.GU_MAIN, 'rb').read()
    rom = RomFS(paths.GU_ROMFS)
    _, src = arcpack.read(open(SRC_4U, 'rb').read())
    S = {(p, t): d for p, t, d in src}
    _, gents = arcpack.read(rom.read(GU_ARC))
    notes = []
    ghash = {(phash(p), t): (p, t) for p, t, _ in gents}
    gman = manifest_of(img, ALLOC['donor_index'])
    G = {(p, t): d for p, t, d in gents}
    gpath = lambda k: ghash[fileid_entry(img, gman[k])]
    gfile = lambda k: G[gpath(k)]                                   # GU em032_00's file of manifest field k
    shared_4u(S, notes)

    # ---- our own files
    own, ents = {}, []
    sys.path.insert(0, HERE)
    for k, stem in MODEL_FIELDS.items():
        assert gpath(k) == (P0 + 'mod' + BS + stem, T['MOD']), ('field %d is not GU\'s %s' % (k, stem))
    gu_groups = sorted({x['group'] for x in modlib.parse(G[(P0 + 'mod' + BS + 'em032_00', T['MOD'])])['mesh_list']})
    fm, tex4 = frenzy_model(rom, notes)
    G.update(fm)
    ents += gu_model(G, rom, notes, tex4)
    for k, stem in MODEL_FIELDS.items():
        own[k] = (P + 'mod' + BS + stem.replace('em032_00', 'em032_01'), T['MOD'])
    m = modlib.parse(G[(P0 + 'mod' + BS + 'em032_00', T['MOD'])])
    groups = sorted({x['group'] for x in m['mesh_list']})
    hidden = [g for g in groups if g not in gu_groups]
    assert gpath(3) == (P0 + 'mod' + BS + 'em032_00', T['XFS'])
    ents.append((P + 'mod' + BS + 'em032_01', T['XFS'], parts_xfs(gfile(3), groups, hidden, notes)))
    own[3] = (P + 'mod' + BS + 'em032_01', T['XFS'])
    conv = lambda d, f: open(os.path.join(DT_DIR, d, f), 'rb').read()
    for k, f, kind in ((33, 'dttune.bin', 'dt_tune'), (32, 'dtbase.bin', 'dt_base')):
        typ = gpath(k)[1]
        data, delta, clash = dt_merge(gfile(k), conv('dt_em011_gu_ranges', f), conv('dt_em012_gu_ranges', f), kind,
                                      notes)
        path = 'enemy\\%s\\em032_01_%s' % (kind, kind.replace('_', ''))
        ents.append((path, typ, data))
        own[k] = (path, typ)
    import effects_em032_01              # his 4U motion effects (PEL u list 1 + bank-2 PSL)
    files, late, fields = effects_em032_01.effects(gfile, gpath, notes)
    ents += files                        # his converted files before the GU files; his PEL u / PSL after them (late)
    own.update(fields)
    import hagi_em032_01                # carves: 4U High tables in s2, G in s4, GU's filler in s0 / s1 / s3
    for k, data in hagi_em032_01.files().items():
        path, typ = 'enemy\\hagi\\hagi_s%d_em032_01' % (k - 46), gpath(k)[1]
        ents.append((path, typ, data))
        own[k] = (path, typ)
    notes.append('carves: 4U em012 High / G tables in hagi s2 / s4 (tools/hagi_em032_01.py)')
    import routes_hm, routes_native      # his area data (AREA_FIELDS, NATIVE_MAPS above)
    cmd = [d for (p, t), d in S.items() if re.search(r'\\data\\em\d{3}_cmd$', p)]
    assert len(cmd) == 1, '4U em012.arc: %d AI tables' % len(cmd)
    area = routes_hm.area_files(rom, EM_4U, cmd[0], {kind: gfile(k) for k, kind in AREA_FIELDS.items()},
                                HM_SLEEP, HM_EAT, notes, gu_em='em032_00')
    for maps, donor in NATIVE_DONORS:
        area, _ = routes_native.area_files(rom, EM_4U, cmd[0], area, maps, 'em032_00', notes,
                                           donor or routes_native.DONOR)
    for k, kind in AREA_FIELDS.items():
        gp, typ = gpath(k)
        assert gp == 'enemy\\%s\\em032_00' % kind, (k, gp)
        ents.append(('enemy\\%s\\em032_01' % kind, typ, area[kind]))
        own[k] = ('enemy\\%s\\em032_01' % kind, typ)
    # his own AI table (tools/ai_em032_01.py: GU's variant-1 view with 4U's em-12 g8 s0 / patrol back)
    import ai_em032_01
    p37, typ = gpath(AI_FIELD)
    assert p37 == 'enemy\\cmd_tbl\\em032_00_cmdtbl', ('manifest field %d is not GU Tigrex\'s AI table' % AI_FIELD, p37)
    lens = img[emc.LEN_TABLE:emc.LEN_TABLE + emc.LEN_COUNT]
    ents.append((ai_em032_01.PATH, typ, ai_em032_01.cmdtbl(gfile(AI_FIELD), cmd[0], lens, notes)))
    own[AI_FIELD] = (ai_em032_01.PATH, typ)

    # ---- the shared GU em032_00 files: everything but what ours replace and em032_00's model (MOD, MRL, textures)
    replaced = {gpath(k) for k in own if gman[k] != -1}
    drop = replaced | {(p, t) for p, t, _ in gents if p.startswith(P0 + 'mod' + BS)}
    while True:                                  # a file a kept one names by path stays
        kept = [(p, t, d) for p, t, d in gents if (p, t) not in drop]
        named = {(p, t) for p, t in drop if any(p.encode('ascii') in kd for _, _, kd in kept)}
        if not named: break
        for p, t in sorted(named):
            notes.append('kept %s although replaced: named by %s' % (p, [kp for kp, _, kd in kept
                                                                         if p.encode('ascii') in kd][:4]))
        drop -= named
    have = {(p, t) for p, t, _ in ents}
    ents += [e for e in kept if (e[0], e[1]) not in have]
    notes.append('shared from em032_00: %d files kept, %d dropped (replaced or its model)' % (len(kept), len(drop)))
    ents += late
    # the frenzy aura and start effects (module/frenzy.c) in his PEL u (tools/frenzy_arc.py add_aura)
    ents, aura_notes = frenzy_arc.add_aura('em032_01', 11, SRC_4U, ents)
    notes += aura_notes

    # ---- manifest: own fields -> our IDs (field order: IDs only ever grow), the rest = em032_00's IDs
    new_files, manifest, src_of = [], list(gman), {}
    assert set(own) <= set(OWN_ORDER), 'add new own fields at the end of OWN_ORDER: %s' % (set(own) - set(OWN_ORDER))
    for k in [k for k in OWN_ORDER if k in own]:
        fid = FILE_ID_BASE + len(new_files)
        assert fid <= FILE_ID_LAST, 'file IDs past the allocations.toml range: widen file_ids'
        new_files.append((fid,) + own[k])
        manifest[k] = fid
        src_of[k] = 'GU em032_00 model, albedo in his 4U colours' if k in MODEL_FIELDS else \
                    'GU em032_00 parts states' if k == 3 else \
                    'GU em032_00 %s, maps 24 / 12 / 13 / 5 from 4U em012\'s data' % AREA_FIELDS[k] if k in AREA_FIELDS \
                    else 'GU em032_00 + 4U em012 effects' if k in (17, 20) else \
                    'GU em032_00 variant 1 + 4U em011_cmd\'s em-12 g8 s0 / patrol (ai_em032_01.py)' if k == AI_FIELD \
                    else 'converted (4U em012)'
    for k in range(51):
        if k not in own and manifest[k] != -1: src_of[k] = 'shared (GU em032_00, its file ID)'

    # ---- verify before writing anything
    arc = arcpack.build(ents)
    ver, back = arcpack.read(arc)
    assert ver == 0x11 and len(back) == len(ents)
    assert len({(p, t) for p, t, _ in back}) == len(back), 'duplicate entries'
    present = {(phash(p), t) for p, t, _ in back}
    for fid, p, t in new_files:
        assert (phash(p), t) in present, p
    for k in range(51):
        if manifest[k] != -1 and manifest[k] < FILE_ID_BASE:
            assert fileid_entry(img, manifest[k]) in present, (k, hex(manifest[k]))
    for p, t, d in back:
        if p.startswith(P) and t == T['MOD']: modlib.parse(d)
        if p.startswith(P) and t == T['TEX']: tex.decode(d)

    # ---- write
    os.makedirs(os.path.dirname(OUT_ARC), exist_ok=True)
    open(OUT_ARC, 'wb').write(arc)
    fields = []
    for k in range(51):
        fid = manifest[k]
        if fid == -1:
            fields.append(dict(field=k, file_id=-1)); continue
        p, t = new_files[fid - FILE_ID_BASE][1:] if fid >= FILE_ID_BASE else ghash[fileid_entry(img, fid)]
        fields.append(dict(field=k, file_id='0x%x' % fid, path=p, type='0x%08x' % t, source=src_of[k]))
    json.dump(dict(monster='em032_01 (Brute Tigrex)', id='0x%x' % ALLOC['em_id'],
                   registry_index=ALLOC['registry_index'], file_id_base='0x%x' % FILE_ID_BASE,
                   file_count=len(new_files), manifest=fields,
                   files=[dict(file_id='0x%x' % f, path=p, type='0x%08x' % t, path_hash='0x%08x' % phash(p))
                          for f, p, t in new_files], notes=notes),
              open(OUT_JSON, 'w', encoding='utf-8', newline='\n'), indent=1)    # LF on every OS (.gitattributes)
    sec = portdata.Section('FILE')
    sec.u32(FILE_ID_BASE, len(new_files), *[x & 0xFFFFFFFF for x in manifest])
    for fid, p, t in new_files:
        sec.u32(phash(p), t)
    print('wrote', portdata.write_section(NAME, sec))
    # his own landing kind 8 = 4U's arrival g20 s0 (section AATO, module/area_kinds.c; tools/ai_em032_01.py, Nachtrag 4)
    import ai4u
    print('wrote', portdata.write_section(NAME, ai4u.aato_section(ALLOC['em_id'], {8: ai_em032_01.ARRIVAL['kind8']})))
    print('arc: %d entries, %.1f MB -> %s' % (len(ents), len(arc) / 1e6, OUT_ARC))
    print('own file IDs 0x%x..0x%x (%d)' % (FILE_ID_BASE, FILE_ID_BASE + len(new_files) - 1, len(new_files)))
    for n in notes: print(' ', n)


if __name__ == '__main__':
    main()
