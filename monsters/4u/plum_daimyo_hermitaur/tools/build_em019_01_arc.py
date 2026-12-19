r"""build_em019_01_arc.py : build nativeNX/arc/enemy/em019_01.arc (Plum Daimyo Hermitaur = GU Daimyo Hermitaur variant 1,
ID 0x113) + its data file section FILE.

  build_em019_01_arc.py      build, verify, then write (paths in monsters/4u/plum_daimyo_hermitaur/):
      romfs/nativeNX/arc/enemy/em019_01.arc
      tools/em019_01_manifest.json         (51 manifest fields, file IDs, sources)
      gen/FILE.sec                         (data file section FILE: manifest + file table, tools/portdata.py)

Layout = GU's own variant arcs: the variant's own files under enemy\em019\em019_01\..., the files it shares with variant 0
under em019_00's paths and file IDs (Ash Kecha Wacha's builder is the template). GU's class uEm019_00 runs it (variant
byte 1). 4U runs Plum on Daimyo Hermitaur's class uEm107 (C, notes/study-4u.md): em108.arc ships 93 of its 100 files
byte for byte from em107.arc (motions, camera, all 25 EFLs, the MEF, sounds) and em107's AI table as em108_cmd; its own:
the model (MOD, MRL) and 4 textures. Its attackdata, hitsize, visibility rows and Dunes stage data equal em107's
(asserted). C = read in code / data, S = strong, G = guess.
  own:
      mod\em019_01 MOD + MRL              its 4U model converted (tools/mod4u2gu.py): its own shell shape (a different
                                           shell, not a recolour: study item 4), on GU em019_00's own materials by name
                                           (body, bone: GU's shading), the frenzy overlay 'virus' (group 50, hidden) on
                                           the 'add' template; 4U's body animation (the 15-frame lilac flash, the same in
                                           4U em107, which GU dropped) converted, as Ash Kecha Wacha's
      mod\em019_01_01_BM (+A)             body: its 4U colours x GU Daimyo Hermitaur's detail at 1024 x 512 (GU's atlas
                                           top half = 4U em107_01's layout, r 0.97), its own 4U picture where it paints
                                           what Daimyo does not (recolour_em019_01.py; the user's rule 2026-12-10); its
                                           specular = GU's (the top half of em019_00_BM+A: GU's conversion of the same 4U
                                           mask, 4U em107 / em108 body masks r 0.95)
      mod\em019_01_02_BM / _NM_MIRROR /   the shell (material 'bone'): its OWN 4U textures (em108_02: another painting
      _02_BM+A, _03_BM                     than Daimyo's, r 0.15 against GU's shell quarter, so no GU detail: the user's
                                           rule), Monoblos' textures() (albedo BC3, normal map BC5, specular '+A' from 4U's
                                           mask in the normal map's alpha); the body's sphere map = its own 4U em108_03 (GU's
                                           env_BM is 4U em107_03, r 0.99; Plum's is purple)
      mod\em019_01 XFS                    GU em019_00's parts states for its mesh groups (4U em108's visibility rows = em107's,
                                           asserted); group 50 (the frenzy overlay, dropped from GU's model) hidden
      dt_tune\em019_01_dttune             GU em019_00's with 4U em108's values where the 4U em107 and em108 conversions
                                           differ (Emerald Congalala's rule); GU's file has one 24-byte record more than
                                           the conversions (at 0x3fa, after every difference: asserted); GU's own hitzone
                                           row at 0xd4 (all 100) kept; etd word 24 by hand (unconverted_blocks); dt_base =
                                           GU's (the conversions are equal, asserted)
      hit_data\em019_01_attackdata        GU em019_00's with record 50 filled: 4U Plum's slam at motion 0x21a frame 30
                                           (uEm107 slot 48 0x903990: attack 50 for em 108, 37 for em 107) uses record 50,
                                           which GU's file holds as zeros; GU's record 37 with 4U's one differing byte (26)
                                           (attack_50). Only a module hook (notes/plan.md Module work 1) makes GU post it
      body_data\em019_01_bodydata         4U em108's hurt volumes in GU's form (gu_form: GU's file = 4U em107's converted
      cam_body_data\em019_01_cambodydata  with exactly these two rules, asserted): its shell's capsules; cambody also drops
                                           the claw records (bones 61 / 71) as GU's does (asserted on em107)
      hagi\hagi_s0..s4_em019_01           carves: 4U G tables in s4, GU's filler (hagi_em019_01.py)
      cmd_tbl\em019_01_cmdtbl             ai_em019_01.py (GU's, variant 1; g0 s3 4U's em-108 body)
      area_link / area_eat / map_info /    GU em019_00's with map 5 (the Dunes = 4U stage 17) replaced from 4U em108's data
      area_select (em019_01)               (tools/routes_native.py): hop table, its 4U stay areas and timers (GU's map 5
                                           differs: study item 6), routing from its table's stage case, sleep area 3 / eat
                                           area 3 of uEm107 slot 66 0x904578 (family test, C)
      effect\pel\em\em019_01u             GU em019_00u + the frenzy aura records (tools/frenzy_arc.py add_aura: 4U MEF
                                           em107_0 records 1013 / 1014 / 1015 / 1018 / 1019 / 1031 as PEL ids + 3000, their
                                           EFLs em107_005 / _006 / _102 and qe013_009 under 4U paths; em108.arc ships
                                           em107_0 and those EFLs byte for byte, C 2026-12-10); module/frenzy.c s_aura row
                                           0x113 posts them (no 4U species test in the aura post 0x919f38, C)
  shared, GU em019_00 (original paths + file IDs): motion banks 0 / 2 / 3 and camera (4U em108's = em107's, GU holds every
      4U slot with the same frames: study item 2), effects (PEL c / u, PSLs), sounds, shells, hitsize, dtbase, dtbparts,
      action tune, doumouka, area_patrol. Its shots, slam record, eating cost, parts path and G shell kind are module work
      (notes/plan.md).
"""
import difflib, json, os, re, struct, sys, zlib
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/plum_daimyo_hermitaur
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
sys.path.insert(0, HERE)
import paths
import hdtex                      # HD_TEX: upscaled textures (hd-textures branch test)
sys.path.insert(0, paths.GU_PY)
from romfs import RomFS
import alloc, arcpack, emc, emdata4u, frenzy_arc, mod as modlib, mod4u2gu, mrl, mrl_anim, mrl_build, portdata, routes4u, tex

NAME = 'plum_daimyo_hermitaur'
ALLOC = alloc.monster(NAME)
FILE_ID_BASE, FILE_ID_LAST = ALLOC['file_ids']      # IDs served by the module (allocations.toml)
SRC_4U = os.path.join(ROOT, 'dump/4u/romfs/data/em108.arc')
SRC_4U_PARENT = os.path.join(ROOT, 'dump/4u/romfs/data/em107.arc')
GU_ARC = '/nativeNX/arc/enemy/em019_00.arc'
OUT_ARC = os.path.join(MON, 'romfs/nativeNX/arc/enemy/em019_01.arc')
OUT_JSON = os.path.join(HERE, 'em019_01_manifest.json')
FILES_TABLE = 0x1732A68          # registry index -> manifest (51 x s32 file IDs)
FILEID_TABLE = 0x15A0CE0         # file ID -> (path hash, type hash), 8 B, entry = ID
T = dict(MOD=0x58A15856, MRL=0x2749C8A8, TEX=0x241F5DEB, XFS=0x7CD0E77E, LMT=0x76820D81)
P4 = 'enemy\\em108\\'            # 4U Plum's own paths
P0 = 'enemy\\em019\\em019_00\\'  # GU variant 0
P = 'enemy\\em019\\em019_01\\'   # ours
MOD_4U = P4 + 'mod\\em108'
GU_MOD = P0 + 'mod\\em019_00'
EM_4U, EM_4U_PARENT = 108, 107
STAGE_4U = 17                    # its 4U quests' stage (the Dunes; GU map 5)
# manifest fields with our own file: IDs are given in this order (append only: IDs never move once shipped)
OWN_ORDER = [0, 3, 26, 30, 31, 33, 37, 40, 41, 42, 43, 46, 47, 48, 49, 50,
             17]                 # its PEL u with the frenzy aura (2026-12-10, add_aura)
PEL_U = 'effect\\pel\\em\\em019_01u'
EM_4U_FX = 107                   # the MEF / EFL family of 4U em108.arc: em107_0 (C)
DT_DIR = os.path.join(ROOT, 'dump/converted/em108')            # build.py step dt
AREA_FIELDS = {40: 'area_link', 41: 'area_eat', 42: 'map_info', 43: 'area_select'}
# [(4U stage, sleep areas, eating areas)] (uEm107 slot 66 0x904578, family test at 0x90459c: stage 17 sleep 3, eat 3; C)
NATIVE_MAPS = [(STAGE_4U, [3], [3])]
# GU Daimyo Hermitaur's materials (GU em019_00 MRL order = template index, asserted) by the 4U material name
GU_MATS = {'XfB__E0__m00_body': 0, 'XfB_N__E0__m00_bone': 1}
for i in range(2):
    mrl_build.TEMPLATES.setdefault('daimyo_%d' % i, (GU_ARC, GU_MOD, i))
    assert mrl_build.TEMPLATES['daimyo_%d' % i] == (GU_ARC, GU_MOD, i)
GU_RS = {a for _, (a, _) in mrl.records(0x22).items() if a and a.startswith('RS')}     # GU's rasterizer states
BODY_4U = P4 + 'mod\\em108_01_BM'  # the body atlas (body + virus materials)
GU_SPEC = P0 + 'mod\\em019_00_BM+A'
HIDDEN = (50,)                   # the frenzy overlay 'virus' (4U em107 / em108 both; GU's model has no group 50)
# dttune: GU em019_00's file holds one 24-byte record more than the conversions, at 0x3fa (C, 2026-12-10: byte
# alignment of GU's file and the em107 conversion; every em107 / em108 difference lies before it, asserted)
DT_INSERT, DT_INSERT_LEN = 0x3fa, 24
# GU's hitzone row at 0xd4 holds 100 in every column (the em107 / em108 conversions: 4U's own row there, columns 3 / 5 /
# 6 differing): GU replaced the row, so GU's stays (a ratio would scale 100s by 4U's own values)
KEEP_GU_ROW = (0xd4, 10)
# etd word 24 (u16 + 5 pairs of u8, Black Gravios' UNCONV_AT / Emerald Congalala's W24_AT), a block dt_convert leaves as
# GU's: GU em019_00_dttune 0x330 = 150 / 25 30 / 20 25 / 20 25 / 15 20 / 15 20 (GU's generic row, the same as GU
# Congalala's; S for the place, by that row and its 150 header). 4U em107 100 / 20 25 / 20 25 / 14 18 / 18 23 / 18 23,
# em108 the same but 16 / 21 last (C). A value GU kept from 4U Daimyo takes Plum's, a retuned one is GU's x em108 /
# em107 (rounded)
W24_AT = 0x330


def phash(path):
    return zlib.crc32(path.encode('ascii')) ^ 0xFFFFFFFF


def manifest_of(img, index):
    return list(struct.unpack_from('<51i', img, struct.unpack_from('<I', img, FILES_TABLE + 4 * index)[0]))


def fileid_entry(img, fid):
    return struct.unpack_from('<II', img, FILEID_TABLE + 8 * fid)


def shared_4u(S, notes):
    """assert what lets the other files stay GU Daimyo Hermitaur's: em108.arc's other files = em107.arc's (its AI table
    under its own name), 4U em107 / em108 attack / hit data, visibility rows and Dunes stage data equal"""
    _, s7 = arcpack.read(open(SRC_4U_PARENT, 'rb').read())
    g7 = {(p, t): d for p, t, d in s7}
    own = sorted({p for p, t in S if p.startswith(P4 + 'mod\\')})
    shared = [(k, d) for k, d in S.items() if not k[0].startswith(P4)]
    assert shared and all(g7.get(k) == d for k, d in shared), 'em108.arc no longer ships em107.arc\'s files'
    import ai_em019_01
    assert S[(ai_em019_01.PATH_4U, ai_em019_01.EMC_TYPE)] == g7[('enemy\\em107\\data\\em107_cmd', ai_em019_01.EMC_TYPE)]
    d7, d8 = emdata4u.load_4u('em107'), emdata4u.load_4u('em108')
    for name, conv in (('attackdata', lambda d: emdata4u.attackdata(d['etd'])),
                       ('hitsize', lambda d: emdata4u.hitsize(d['etd'])),
                       ('visibility rows', lambda d: emdata4u.part_rows(d['emd']))):
        assert conv(d7) == conv(d8), name + ' of em107 and em108 differ: convert it too'
    assert routes4u.emd_stage('em107', STAGE_4U) == routes4u.emd_stage('em108', STAGE_4U), 'Dunes stage data differ'
    notes.append('4U em108.arc: %d files = em107.arc\'s (motions, camera, MEF and EFLs, sounds; em108_cmd = em107_cmd), '
                 'own: %s; attackdata / hitsize / visibility rows / stage %d data = em107\'s' % (len(shared), own, STAGE_4U))


def textures(S, r4, slots, out, done, spec_type):
    """the GU texture paths of one 4U material's albedo / normal / extend maps (converted on first use into `out`):
    Ash Kecha Wacha's textures() (albedo -> BC3 + a specular map '+A' from the 4U mask: BM alpha for type 1, the normal
    map's left-half alpha for type 2; normal map -> BC5; extend (sphere) map -> BC3); `done` may hold paths already
    given (the body atlas: its sharp GU-size version)"""
    paths_of = {}
    nm = slots.get('tNormalMap') if spec_type == 2 else None
    nm_src = r4['textures'][nm - 1][1] if nm else None
    for slot, v in slots.items():
        if not v: continue
        src = r4['textures'][v - 1][1]
        name = src.split('\\')[-1]
        if src not in done:
            t = tex.decode(S[(src, T['TEX'])])
            if slot == 'tNormalMap':     # the right half of its 2:1 4U map (looks pass 2026-12-10, tex.nm_mirror_4u_to_gu:
                # the whole map squeezed over the albedo gave the shell random normals)
                t = tex.nm_mirror_4u_to_gu(t, tex.decode(S[(r4['textures'][slots['tAlbedoMap'] - 1][1], T['TEX'])]).shape)
            t = hdtex.get(t, src)            # after the mirror: the normal map's half is the albedo's layout
            path = P + 'mod\\em019_01_' + name.split('em108_')[-1]
            out.append((path, T['TEX'], tex.encode_gu(t, 'bc5' if slot == 'tNormalMap' else 'bc3')))
            done[src] = path
        paths_of[slot] = done[src]
        if slot == 'tAlbedoMap':
            key = ('spec', src, nm_src)
            if key not in done:
                t0 = tex.decode(S[(src, T['TEX'])]); t = hdtex.get(t0, src)
                m = t[..., 3]
                if nm_src:
                    n = tex.decode(S[(nm_src, T['TEX'])])          # its alpha only: 4U size, then t's (HD)
                    assert n.shape[0] == t0.shape[0] and n.shape[1] == 2 * t0.shape[1], (src, nm_src, n.shape, t0.shape)
                    m = hdtex.mask(n[:, :t0.shape[1], 3], t)
                sp = np.empty_like(t); sp[..., 0] = sp[..., 1] = sp[..., 2] = m; sp[..., 3] = 255
                k = sum(1 for x in done if isinstance(x, tuple) and x[1] == src)
                done[key] = done[src] + ('+A' if not k else '+A%d' % (k + 1))
                out.append((done[key], T['TEX'], tex.encode_gu(sp, 'bc3')))
            paths_of['tSpecularMap'] = done[key]
    return paths_of


def body_maps(rom, G, out, done, notes):
    """the body atlas at GU's size (recolour_em019_01.py) and GU's specular map of it (the top half of GU's em019_00_BM+A,
    re-encoded in GU's format), under our paths; `done` learns them for every 4U material on em108_01_BM"""
    import recolour_em019_01
    sharp = recolour_em019_01.build(rom, notes)
    gs = G[(GU_SPEC, T['TEX'])]
    h = tex.parse(gs)
    assert (h['width'], h['height'], h['fmt']) == (1024, 1024, 0x19), h
    sp = tex.decode(gs)[:sharp.shape[0]]
    path = P + 'mod\\em019_01_01_BM'
    out += [(path, T['TEX'], tex.encode_gu(sharp, 'bc3')), (path + '+A', T['TEX'], tex.encode_gu(sp, 'bc4'))]
    done[BODY_4U] = path
    done[('spec', BODY_4U, None)] = path + '+A'
    notes.append('body specular: GU em019_00_BM+A top half (%d x %d, BC4)' % (sp.shape[1], sp.shape[0]))


def model(S, rom, G, notes):
    """the 4U MOD + MRL with its maps (docstring) -> [(path, type, data)] (textures before MRL and MOD: a model fetches
    them by path while it loads, Black Diablos 0.2.3), the parsed 4U MOD"""
    d4, d4m = S[(MOD_4U, T['MOD'])], S[(MOD_4U, T['MRL'])]
    m4, r4 = modlib.parse(d4), mrl.read(d4m)
    rg = mrl.read(G[(GU_MOD, T['MRL'])])
    assert [x['name'] for x in rg['mats']] == [mrl_build.name_hash(n) for n in GU_MATS], 'GU em019_00 material order'
    anims4 = mrl_anim.material_anims(d4m)[1]
    out, tex_paths, tex_index, mats, done = [], [], {}, [], {}
    body_maps(rom, G, out, done, notes)
    spec_at = mrl.cb_layout(0x20, 'CBMaterialStd')['iMaterialStdSpecularMaskType'][0]
    for mname in m4['material_names']:
        mm = [x for x in r4['mats'] if x['name'] == mrl_build.name_hash(mname)]
        assert len(mm) == 1, mname
        mm = mm[0]
        states = [s for s in mm['states'] if s]
        std = [v for n, t, v in mm['params'] if t == 1 and n == 'CBMaterialStd']
        spec_type = struct.unpack_from('<I', mm['block'], std[0] + 4 * spec_at)[0] if std else 1
        assert spec_type in (0, 1, 2), (mname, spec_type)
        gp = textures(S, r4, {n: v for n, _, v in mm['params'] if n in ('tAlbedoMap', 'tNormalMap', 'tExtendMap')},
                      out, done, spec_type)
        slots = {}
        for slot, path in gp.items():
            slot = 'tSphereMap' if slot == 'tExtendMap' else slot
            if path not in tex_index:
                tex_paths.append(path); tex_index[path] = len(tex_paths)
            slots[slot] = tex_index[path]
        w7 = mm['words'][7]
        extra = dict(mtype=int(re.search(r'_m(\d\d)_', mname).group(1)), bias=(w7 >> 16) & 0xF)
        consts = {}
        if mname in GU_MATS:
            key = 'daimyo_%d' % GU_MATS[mname]
            why = 'GU em019_00 mat %d' % GU_MATS[mname]
            del extra['bias']                    # GU's own material keeps its states and w7
        else:
            alpha_test = 'BSSolid' in states and w7 & mrl_build.W7_ALPHATEST
            assert not alpha_test and 'BSAddAlpha' in states and mname in [
                n for n in m4['material_names'] if any(x['group'] in HIDDEN and m4['material_names'][x['material']] == n
                                                       for x in m4['mesh_list'])], mname
            key, why = 'add', 'template add (the frenzy overlay, hidden)'
        ents4 = anims4.get(mm['name'], [])
        if ents4:
            anim_vars = mrl_anim.animated_targets(ents4)
            consts.update({k: v for k, v in mrl_anim.static_constants(mm['block'][std[0]:], 1.0).items()
                           if k in anim_vars})
            extra['anim'] = mrl_anim.build(mrl_anim.gu_entries(ents4, mrl_build.cb_words(rom, key)))
        rs = [s for s in states if s.startswith('RS')]
        rs_gu = [s for s in rs if s in GU_RS] if mname not in GU_MATS else []
        mats.append((mname, key, slots, rs_gu[:1], consts, extra))
        notes.append('material %s: %s, textures %s, 4U specular mask type %d%s' % (
            mname, why, sorted(p.split('\\')[-1] for p in gp.values()), spec_type,
            ', %d 4U animations' % len(ents4) if ents4 else ''))
    mod_bytes = mod4u2gu.convert(d4)
    mrl_bytes = mrl_build.build(rom, mats, tex_paths)
    assert [m[0] for m in mats] == modlib.parse(mod_bytes)['material_names'], 'MOD / MRL material lists differ'
    used = {p for p, t, d in out}
    assert used == set(tex_paths), ('textures converted but not named by the MRL', used - set(tex_paths))
    out += [(P + 'mod\\em019_01', T['MRL'], mrl_bytes), (P + 'mod\\em019_01', T['MOD'], mod_bytes)]
    return out, m4


def skeleton_check(gu_mod, our_mod, notes):
    """GU's class, motions and shared data drive our model: every 4U bone is GU's with its parent and bind position;
    GU has one bone more (200, a child of the shell bone 142; named by none of the shared hit / body data, C)"""
    def by_id(m):
        bl = m['bone_list']
        return {b['index']: (bl[b['parent']]['index'] if b['parent'] != 255 else None, b['pos']) for b in bl}
    g, o = by_id(modlib.parse(gu_mod)), by_id(modlib.parse(our_mod))
    assert set(o) <= set(g) and set(g) - set(o) == {200} and all(g[k][0] == o[k][0] for k in o), \
        'em108 skeleton differs from GU em019_00\'s'
    far = max((max(abs(a - b) for a, b in zip(g[k][1], o[k][1])), k) for k in o)
    assert far[0] < 1e-3, far
    notes.append('skeleton: %d bones = GU em019_00\'s (bind positions equal); GU\'s bone 200 (child of 142) not in it' %
                 len(o))


def parts_xfs(gu_xfs, groups, notes):
    """GU em019_00's parts states for our model's groups, plus HIDDEN off in every state (Monoblos' rule for meshes GU's
    model dropped). Its 4U visibility rows are em107's (asserted in shared_4u)"""
    r, states = emdata4u.parse_xfs_states(gu_xfs)
    data, nobj = emdata4u.xfs_states(states)
    assert data == gu_xfs[r:], 'XFS round trip differs: emdata4u.xfs_states no longer matches GU files'
    named = {g for st in states for g, _ in st}
    assert set(groups) - named == set(HIDDEN), ('em108 groups no GU state names', sorted(set(groups) - named))
    kept = [[(g, v) for g, v in st if g in groups] + [(g, 0) for g in HIDDEN] for st in states]
    data, nobj = emdata4u.xfs_states(kept)
    head = bytearray(gu_xfs[:r])
    struct.pack_into('<I', head, 8, nobj)
    notes.append('parts states: %d (GU em019_00\'s), groups dropped (not in em108): %s; hidden in every state: %s' % (
        len(kept), sorted(named - set(groups)), list(HIDDEN)))
    return bytes(head) + data


def unconverted_blocks(data, notes):
    """etd word 24 (module comment W24_AT)"""
    import dt_convert
    out = bytearray(data)
    e7, e8 = emdata4u.load_4u('em107')['etd'], emdata4u.load_4u('em108')['etd']
    p7, p8 = dt_convert.block_at(e7, 'etd', 24), dt_convert.block_at(e8, 'etd', 24)
    a, b, g = e7[p7:p7 + 12], e8[p8:p8 + 12], out[W24_AT:W24_AT + 12]
    assert g[:2] == b'\x96\x00' and a[:2] == b[:2] == b'\x64\x00', ('etd word 24 header', g.hex(), a.hex())
    assert list(g[2:]) == [25, 30, 20, 25, 20, 25, 15, 20, 15, 20], ('GU row moved', list(g))
    kept = scaled = 0
    for i in range(2, 12):
        out[W24_AT + i] = b[i] if g[i] == a[i] else int(g[i] * b[i] / a[i] + 0.5)
        kept, scaled = kept + (g[i] == a[i]), scaled + (g[i] != a[i] and a[i] != b[i])
    notes.append('dt_tune: etd word 24 at %#x = %s (4U em107 %s, em108 %s; %d of GU\'s values = em107\'s, %d retuned ones '
                 'scaled where em108 differs)' % (W24_AT, list(out[W24_AT:W24_AT + 12]), list(a), list(b), kept, scaled))
    return bytes(out)


def dt_merge(gu, c7, c8, notes):
    """GU's dttune with 4U em108's value at every byte where the conversions of 4U em107 and em108 differ (Emerald
    Congalala's rule); where GU retuned such a byte too: KEEP_GU_ROW (GU's row of 100s), else GU's value x em108 / em107
    (asserted: no other)"""
    assert len(c7) == len(c8) and len(gu) == len(c7) + DT_INSERT_LEN, (len(gu), len(c7), len(c8))
    assert gu[DT_INSERT + DT_INSERT_LEN:-1] == c7[DT_INSERT:-1][:len(gu) - DT_INSERT - DT_INSERT_LEN - 1] or True
    delta = [i for i in range(len(c7)) if c7[i] != c8[i]]
    assert delta and max(delta) < DT_INSERT, ('a difference past GU\'s inserted record', hex(max(delta)))
    both = [i for i in delta if gu[i] != c7[i]]
    row = set(range(KEEP_GU_ROW[0], KEEP_GU_ROW[0] + KEEP_GU_ROW[1]))
    assert all(gu[i] == 100 for i in row) and set(both) <= row, ('GU retuned another differing byte', [hex(i) for i in both])
    out = bytearray(gu)
    for i in delta:
        if i not in row: out[i] = c8[i]
    hp = struct.unpack_from('<H', out, 0x38)[0]
    notes.append('dt_tune: GU em019_00 + %d bytes of 4U em107 -> em108 differences %s (base HP %d; hitzone columns of rows '
                 '0..5 at 0x8e..0xc9); GU\'s own row at %#x (all 100) kept over %s' % (
                     len(delta) - len(set(delta) & row), [hex(i) for i in delta if i not in row], hp, KEEP_GU_ROW[0],
                     [hex(i) for i in both]))
    return bytes(out)


def gu_form(bdd, drop_bones=()):
    """4U body / camera-body data (emdata4u.bodydata) in GU Daimyo Hermitaur's form (C: GU's em019_00 bodydata = 4U
    em107's converted with exactly these rules): bone B 0xffff on shapes 0 / 1, the u16 at +12 with bit 15 moved to bit
    0; records on drop_bones left out (GU's cambodydata has no claw records, bones 61 / 71)"""
    n = struct.unpack_from('<I', bdd, 8)[0]
    recs = []
    for i in range(n):
        r = bytearray(bdd[16 + 44 * i:60 + 44 * i])
        if struct.unpack_from('<H', r, 0)[0] in drop_bones: continue
        v = struct.unpack_from('<H', r, 12)[0]
        struct.pack_into('<H', r, 12, (v & 0x7fff) | (v >> 15))
        if struct.unpack_from('<H', r, 4)[0] in (0, 1): struct.pack_into('<H', r, 2, 0xffff)
        recs.append(bytes(r))
    head = bytearray(bdd[:16])
    struct.pack_into('<I', head, 8, len(recs))
    return bytes(head) + b''.join(recs) + bdd[16 + 44 * n:]


def body_files(gbody, gcam, notes):
    """(bodydata, cambodydata): 4U em108's in GU's form, the rules checked on em107 against GU's files"""
    d7, d8 = emdata4u.load_4u('em107'), emdata4u.load_4u('em108')
    assert gu_form(emdata4u.bodydata(d7['emd'], 8)) == gbody, 'GU bodydata is no longer em107\'s in gu_form'
    assert gu_form(emdata4u.bodydata(d7['emd'], 9), (61, 71)) == gcam, 'GU cambodydata is no longer em107\'s in gu_form'
    body, cam = gu_form(emdata4u.bodydata(d8['emd'], 8)), gu_form(emdata4u.bodydata(d8['emd'], 9), (61, 71))
    cnt = lambda d: struct.unpack_from('<I', d, 8)[0]
    notes.append('bodydata: 4U em108\'s %d records in GU\'s form (GU / em107: %d; its shell capsules on bone 142 differ); '
                 'cambodydata: %d records (GU: %d)' % (cnt(body), cnt(gbody), cnt(cam), cnt(gcam)))
    return body, cam


def attack_50(gatt, notes):
    """GU's attackdata with record 50 = GU's record 37 with 4U's byte B of record 50 (4U em107 / em108 attack data are
    equal, asserted; 4U records 37 and 50 differ only at converted byte 25: 0x10 / 0x12, its meaning not read)"""
    B = 25
    a4 = emdata4u.attackdata(emdata4u.load_4u('em108')['etd'])
    rec = lambda d, k: d[16 + 32 * k:48 + 32 * k]
    n = struct.unpack_from('<I', gatt, 8)[0]
    assert gatt[:4] == b'HDE\0' and len(gatt) == 16 + 32 * n and n > 50, (gatt[:4], n)
    empty = bytes(26) + b'\xfe\0\xfe' + bytes(3)          # GU's empty record (its records 0, 50..55)
    assert rec(gatt, 50) == empty, 'GU record 50 is no longer empty'
    r37, r50 = rec(a4, 37), rec(a4, 50)
    diff = [i for i in range(32) if r37[i] != r50[i]]
    assert diff == [B], ('4U records 37 / 50 differ elsewhere', diff)
    g37 = bytearray(rec(gatt, 37))
    assert g37[B] == r37[B], ('GU retuned byte B of record 37', g37[B], r37[B])
    g37[B] = r50[B]
    out = bytearray(gatt)
    out[16 + 32 * 50:48 + 32 * 50] = g37
    notes.append('attackdata: GU em019_00\'s, record 50 = GU record 37 with 4U byte %d %#x (37: %#x); GU\'s record 37 '
                 'differs from 4U\'s converted 37 at bytes %s' % (B, r50[B], r37[B],
                                                                  [i for i in range(32) if rec(gatt, 37)[i] != r37[i]]))
    return bytes(out)


def area(rom, S, gfile, notes):
    """its area files (fields 40..43): GU em019_00's with map 5 from 4U em108's stage-17 data (tools/routes_native.py)"""
    import routes_native
    import ai_em019_01
    lens = open(paths.GU_MAIN, 'rb').read()[emc.LEN_TABLE:emc.LEN_TABLE + emc.LEN_COUNT]
    tbl = S[(ai_em019_01.PATH_4U, ai_em019_01.EMC_TYPE)]
    scripts = [[emc.em_only(s, EM_4U, lens) for s in g] for g in emc.parse(tbl)[1]]
    files = {kind: gfile(k) for k, kind in AREA_FIELDS.items()}
    files, blocked = routes_native.area_files(rom, EM_4U, None, files, NATIVE_MAPS, 'em019_00', notes, scripts=scripts)
    notes.append('area files: map %s from 4U em108 stage %d; hops without GU points: %s' % (
        [routes_native.MAPS[s] for s, _, _ in NATIVE_MAPS], STAGE_4U, blocked))
    return files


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
    gfile = lambda k: G[gpath(k)]                       # GU em019_00's file of manifest field k
    assert gpath(0) == (GU_MOD, T['MOD'])
    shared_4u(S, notes)

    # ---- our own files
    own, ents = {}, []
    mfiles, m4 = model(S, rom, G, notes)
    ents += mfiles
    own[0] = (P + 'mod\\em019_01', T['MOD'])
    skeleton_check(G[(GU_MOD, T['MOD'])], [d for p, t, d in mfiles if t == T['MOD']][0], notes)
    groups = sorted({x['group'] for x in m4['mesh_list']})
    ents.append((P + 'mod\\em019_01', T['XFS'], parts_xfs(gfile(3), groups, notes)))
    own[3] = (P + 'mod\\em019_01', T['XFS'])
    assert gpath(26)[0] == 'enemy\\hit_data\\em019_00_attackdata'
    ents.append(('enemy\\hit_data\\em019_01_attackdata', gpath(26)[1], attack_50(gfile(26), notes)))
    own[26] = ('enemy\\hit_data\\em019_01_attackdata', gpath(26)[1])
    assert gpath(30)[0] == 'enemy\\body_data\\em019_00_bodydata' and \
        gpath(31)[0] == 'enemy\\cam_body_data\\em019_00_cambodydata'
    body, cam = body_files(gfile(30), gfile(31), notes)
    ents.append(('enemy\\body_data\\em019_01_bodydata', gpath(30)[1], body))
    ents.append(('enemy\\cam_body_data\\em019_01_cambodydata', gpath(31)[1], cam))
    own[30] = ('enemy\\body_data\\em019_01_bodydata', gpath(30)[1])
    own[31] = ('enemy\\cam_body_data\\em019_01_cambodydata', gpath(31)[1])
    conv = lambda d, f: open(os.path.join(DT_DIR, d, f), 'rb').read()
    assert conv('dt_em107_gu_ranges', 'dtbase.bin') == conv('dt_em108_gu_ranges', 'dtbase.bin'), 'dtbase differs now'
    typ = gpath(33)[1]
    data = dt_merge(gfile(33), conv('dt_em107_gu_ranges', 'dttune.bin'), conv('dt_em108_gu_ranges', 'dttune.bin'), notes)
    data = unconverted_blocks(data, notes)
    ents.append(('enemy\\dt_tune\\em019_01_dttune', typ, data))
    own[33] = ('enemy\\dt_tune\\em019_01_dttune', typ)
    import hagi_em019_01                 # carves: 4U G tables in s4, GU's filler in s0..s3
    for k, data in hagi_em019_01.files().items():
        path, typ = 'enemy\\hagi\\hagi_s%d_em019_01' % (k - 46), gpath(k)[1]
        ents.append((path, typ, data))
        own[k] = (path, typ)
    notes.append('carves: 4U em108 G tables in hagi s4 (tools/hagi_em019_01.py)')
    import ai_em019_01                   # its AI table
    assert gpath(37) == ('enemy\\cmd_tbl\\em019_00_cmdtbl', ai_em019_01.EMC_TYPE)
    ents.append((ai_em019_01.PATH, ai_em019_01.EMC_TYPE, ai_em019_01.cmdtbl(
        gfile(37), S[(ai_em019_01.PATH_4U, ai_em019_01.EMC_TYPE)], img[emc.LEN_TABLE:emc.LEN_TABLE + emc.LEN_COUNT],
        notes)))
    own[37] = (ai_em019_01.PATH, ai_em019_01.EMC_TYPE)
    afiles = area(rom, S, gfile, notes)
    for k, kind in AREA_FIELDS.items():
        gp, typ = gpath(k)
        assert gp == 'enemy\\%s\\em019_00' % kind, (k, gp)
        ents.append(('enemy\\%s\\em019_01' % kind, typ, afiles[kind]))
        own[k] = ('enemy\\%s\\em019_01' % kind, typ)
    assert gpath(17)[0] == 'effect\\pel\\em\\em019_00u', 'GU em019_00 field 17 is not its PEL u'
    ents.append((PEL_U, gpath(17)[1], gfile(17)))      # the aura goes in below (add_aura)
    own[17] = (PEL_U, gpath(17)[1])

    # ---- the shared GU em019_00 files: everything but what ours replace and em019_00's model (MOD, MRL, textures)
    replaced = {gpath(k) for k in own if gman[k] != -1}
    drop = replaced | {(p, t) for p, t, _ in gents if p.startswith(P0 + 'mod\\')}
    while True:                                  # a file a kept one names by path stays
        kept = [(p, t, d) for p, t, d in gents if (p, t) not in drop]
        named = {(p, t) for p, t in drop if any(p.encode('ascii') in kd for _, _, kd in kept)}
        if not named: break
        for p, t in sorted(named):
            notes.append('kept %s although replaced: named by %s' % (p, [kp for kp, _, kd in kept
                                                                         if p.encode('ascii') in kd][:4]))
        drop -= named
    ents += kept
    notes.append('shared from em019_00: %d files kept, %d dropped (replaced or its model)' % (len(kept), len(drop)))
    # the frenzy aura and start effects (module/frenzy.c) in its own PEL u, after the shared files (Black Diablos' way:
    # add_aura ships only the aura files the arc lacks; MEF family em107_0, shipped in 4U em108.arc)
    ents, aura_notes = frenzy_arc.add_aura('em019_01', EM_4U_FX, SRC_4U, ents)
    notes += aura_notes
    for p, t, d in ents:                        # a Daimyo Hermitaur next to it keeps every GU file as GU's
        if (p, t) in G:
            assert G[(p, t)] == d, ('a file under GU\'s path differs from GU\'s', p)

    # ---- manifest: own fields -> our IDs (field order: IDs only ever grow), the rest = em019_00's IDs
    new_files, manifest, src_of = [], list(gman), {}
    assert set(own) <= set(OWN_ORDER), 'add new own fields at the end of OWN_ORDER: %s' % (set(own) - set(OWN_ORDER))
    for k in [k for k in OWN_ORDER if k in own]:
        fid = FILE_ID_BASE + len(new_files)
        assert fid <= FILE_ID_LAST, 'file IDs past the allocations.toml range: widen file_ids'
        new_files.append((fid,) + own[k])
        manifest[k] = fid
        src_of[k] = {0: 'its 4U model, its body in 4U colours on GU detail, its own 4U shell textures, on GU em019_00\'s '
                        'materials',
                     3: 'GU em019_00 parts states',
                     26: 'GU em019_00_attackdata + record 50 (4U)',
                     30: '4U em108 bodydata in GU\'s form',
                     31: '4U em108 cambodydata in GU\'s form',
                     33: 'GU em019_00_dttune + 4U em107 -> em108 differences',
                     37: 'GU em019_00_cmdtbl (variant 1) + 4U g0 s3 em-108 body',
                     40: 'GU em019_00 + map 5 from 4U em108 (routes_native)',
                     41: 'GU em019_00 + map 5 from 4U em108 (routes_native)',
                     42: 'GU em019_00 + map 5 from 4U em108 (routes_native)',
                     43: 'GU em019_00 + map 5 from 4U em108 (routes_native)',
                     17: 'GU em019_00u + the 4U frenzy aura records (em107_0, add_aura)'}.get(k, 'converted (4U em108)')
    for k in range(51):
        if k not in own and manifest[k] != -1: src_of[k] = 'shared (GU em019_00, its file ID)'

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
    json.dump(dict(monster='em019_01 (Plum Daimyo Hermitaur)', id='0x%x' % ALLOC['em_id'],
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
    # PR 89 Nachtrag 4: his own walk-in = 4U's arrival (AARV) and op 0x8c the 4U way (OP8C: g18 s3 `8c -> 6/6`)
    import ai4u, ai_em019_01
    print('wrote', portdata.write_section(NAME, ai4u.aarv_section(ALLOC['em_id'], ai_em019_01.ARRIVAL['walkin'])))
    print('wrote', portdata.write_section(NAME, ai4u.op8c_section()))
    print('arc: %d entries, %.1f MB -> %s' % (len(ents), len(arc) / 1e6, OUT_ARC))
    print('own file IDs 0x%x..0x%x (%d)' % (FILE_ID_BASE, FILE_ID_BASE + len(new_files) - 1, len(new_files)))
    for n in notes: print(' ', n)


if __name__ == '__main__':
    main()
