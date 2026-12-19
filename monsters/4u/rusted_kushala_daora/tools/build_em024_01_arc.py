r"""build_em024_01_arc.py : build nativeNX/arc/enemy/em024_01.arc (Rusted Kushala Daora = GU Kushala Daora variant 1, ID
0x118) + its data file section FILE.

  build_em024_01_arc.py      build, verify, then write (paths in monsters/4u/rusted_kushala_daora/):
      romfs/nativeNX/arc/enemy/em024_01.arc
      tools/em024_01_manifest.json         (51 manifest fields, file IDs, sources)
      gen/FILE.sec                         (data file section FILE: manifest + file table, tools/portdata.py)

Layout = GU's own variant arcs: the variant's own files under enemy\em024\em024_01\..., the files it shares with variant 0
under em024_00's paths and file IDs (Plum Daimyo Hermitaur's builder is the template). GU's class uEm024_00 runs it
(variant byte 1). 4U runs Rusted on Kushala Daora's class uEm031 (C, notes/study-4u.md): em082.arc ships 84 of its 100
files from em031.arc (motions, camera, MEF and all 18 EFLs, the sound call, most waves; asserted below), its own: the
model (MOD, MRL, tail MOD, MRL), the albedo and a normal map, its AI table, its sound bank (request + bank) with 5 waves,
and two EFLs no code posts (em082_200 / 201). Its attackdata, hitsize, body / camera-body data equal em031's (asserted).
C = read in code / data, S = strong, G = guess.
  own:
      mod\em024_01 (+ _tail) MOD + MRL    its 4U models converted (tools/mod4u2gu.py): its own shape (23 meshes, groups 0..10
                                           + 100 / 101, the same 49 bones as GU's: asserted), on GU templates by its 4U
                                           materials (tools/mrl_build.py): normal-mapped body / tail 'teo_body', the
                                           alpha-tested normal-mapped wing 'teo_alpha' with 4U's reference 0x80 and depth
                                           bias 10 (Capcom's GU Teostra materials = its conversion of this same 4U preset,
                                           looks pass 2026-12-10), the emissive eye 'unlit'. Not GU Kushala's own materials:
                                           those light the body with a sphere map (4U em031's extend map em031_02); 4U
                                           em082 has none (C: no tExtendMap on its body / wing / tail), so GU's sphere
                                           would be a look 4U Rusted does not have
      mod\em024_01_BM                     its albedo: its 4U colours x GU Kushala's detail at 1024 x 1024, its own 4U
                                           picture where it paints what Kushala does not; alpha = its 4U alpha (the torn
                                           wings' cutout) (recolour_em024_01.py; the user's rule 2026-12-10)
      mod\em024_01_BM+A                   specular: its 4U mask (type 2 = the normal map's left-half alpha), in R, G, B
      mod\em024_01_NM_MIRROR              its OWN 4U normal map (BC5), the right half of the 2:1 4U map (tex.nm_mirror_4u_to_gu):
                                           GU's em024_00_NM_MIRROR is GU's own painting for Kushala (4U em031 has none;
                                           em082's against GU's: r 0.12..0.3), so no GU detail
      mod\em024_01 XFS                    GU em024_00's parts states, groups 9 / 10 added to its horn states 2 / 7
                                           (parts_xfs: 4U em082's two extra visibility rows)
      dt_tune\em024_01_dttune             GU em024_00's with 4U em082's values where the 4U em031 and em082 conversions
                                           differ (HP 4200 -> 4000, hitzone rows), etd word 24 by hand (unconverted_blocks);
                                           dt_base = GU's (the conversions are equal, asserted)
      hagi\hagi_s0..s4_em024_01           carves: 4U G tables in s4, GU's filler (hagi_em024_01.py)
      cmd_tbl\em024_01_cmdtbl             its own 4U AI table in GU's area language (ai_em024_01.py)
      sound\se\em\em024_01\snd_em024_01   request (field 13) + bank: GU Kushala's under our path, its 5 own 4U waves
                                           (wav\em024_01_se_*) and 4U em082's level differences to em031 (sound())
  shared, GU em024_00 (original paths + file IDs): motion banks 0..3 and camera (GU holds every 4U em031 slot: study item
      4), effects (PEL c / u, PSLs), sound call (4U em082 ships em031's call too) and GU Kushala's sound files,
      shells, attackdata, hitsize, bodydata, cambodydata, dtbase, dtbparts, action tune, area files (no block for the
      Polar Field or map 26: it stays in its area, notes/plan.md Deviations), em001_00_option.
"""
import json, os, re, struct, sys, zlib
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/rusted_kushala_daora
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
sys.path.insert(0, HERE)
import paths
import hdtex                      # HD_TEX: upscaled textures (hd-textures branch test)
sys.path.insert(0, paths.GU_PY)
from romfs import RomFS
import alloc, arcpack, emc, emdata4u, mod as modlib, mod4u2gu, mrl, mrl_build, portdata, snd4u2gu, tex

NAME = 'rusted_kushala_daora'
ALLOC = alloc.monster(NAME)
FILE_ID_BASE, FILE_ID_LAST = ALLOC['file_ids']      # IDs served by the module (allocations.toml)
SRC_4U = os.path.join(ROOT, 'dump/4u/romfs/data/em082.arc')
SRC_4U_PARENT = os.path.join(ROOT, 'dump/4u/romfs/data/em031.arc')
GU_ARC = '/nativeNX/arc/enemy/em024_00.arc'
OUT_ARC = os.path.join(MON, 'romfs/nativeNX/arc/enemy/em024_01.arc')
OUT_JSON = os.path.join(HERE, 'em024_01_manifest.json')
FILES_TABLE = 0x1732A68          # registry index -> manifest (51 x s32 file IDs)
FILEID_TABLE = 0x15A0CE0         # file ID -> (path hash, type hash), 8 B, entry = ID
T = dict(MOD=0x58A15856, MRL=0x2749C8A8, TEX=0x241F5DEB, XFS=0x7CD0E77E, LMT=0x76820D81)
P4 = 'enemy\\em082\\'            # 4U Rusted's own paths
P0 = 'enemy\\em024\\em024_00\\'  # GU variant 0
P = 'enemy\\em024\\em024_01\\'   # ours
GU_MOD = P0 + 'mod\\em024_00'
MODELS = (('em082', 'em024_01', 0), ('em082_tail', 'em024_01_tail', 1))    # 4U name, ours, manifest field
ALBEDO_4U = P4 + 'mod\\em082_01_BM'
# manifest fields with our own file: IDs are given in this order (append only: IDs never move once shipped)
OWN_ORDER = [0, 1, 3, 33, 37, 46, 47, 48, 49, 50, 13]
# sound (sound()): GU Kushala's request + bank under our paths, its 4U em082 waves where they differ from em031's
PG0_SND = 'sound\\se\\em\\em024_00\\snd_em024_00'           # GU's request + bank (manifest field 13)
PG_SND = 'sound\\se\\em\\em024_01\\snd_em024_01'            # ours (the same length: a same-size string swap)
PG0_WAV, PG_WAV = 'sound\\se\\em\\em024_00\\wav\\em024_se_', 'sound\\se\\em\\em024_01\\wav\\em024_01_se_'
P4_WAV = 'sound\\se\\em\\em082\\wave\\em082_se_'
DT_DIR = os.path.join(ROOT, 'dump/converted/em082')            # build.py step dt
GU_RS = {a for _, (a, _) in mrl.records(0x22).items() if a and a.startswith('RS')}     # GU's rasterizer states
# 4U em082's visibility rows = em031's + these two (C, emd +0x88): groups 9 / 10 swap with bit 2 of condition 7 as 2 / 3
# with bit 1, both set by the horn break (4U slot 48 0x7d2d7c: +0x24 -> W+0x7814 |= 1, em 82 also |= 2; S for "horn").
# GU's slot 132 0xdffdd8 applies XFS state 7 when +0x24 is set, else state 2 (C): so 9 / 10 go into those two states.
EXTRA_ROWS = [(9, 7, 0, 2, 0), (10, 7, 1, 2, 0)]
HORN_STATES = {2: [(9, 1), (10, 0)], 7: [(9, 0), (10, 1)]}
GU_HORN = {2: [(2, 1), (3, 0)], 7: [(2, 0), (3, 1)]}          # GU's states 2 / 7 (asserted)
# etd word 24 (u16 + 5 pairs of u8; the trap times, Plum's W24_AT), a block dt_convert leaves as GU's: GU em024_00_dttune
# 0x3a9 = ffff / 16 255 / 12 255 / 12 255 / 8 255 / 8 255 (C, the only such run in the file); 4U em031 ffff / 12 255 /
# 12 255 / 8 255 / 8 255 / 6 255, em082 the same but 6 / 4 in the last two pairs (C). Plum's rule: a value GU kept from
# 4U Kushala takes Rusted's, a retuned one is GU's x em082 / em031 (rounded)
W24_AT = 0x3a9


def phash(path):
    return zlib.crc32(path.encode('ascii')) ^ 0xFFFFFFFF


def manifest_of(img, index):
    return list(struct.unpack_from('<51i', img, struct.unpack_from('<I', img, FILES_TABLE + 4 * index)[0]))


def fileid_entry(img, fid):
    return struct.unpack_from('<II', img, FILEID_TABLE + 8 * fid)


def shared_4u(S, notes):
    """assert what lets the other files stay GU Kushala's: em082.arc's other files = em031.arc's (under em031's paths or
    renamed), 4U em031 / em082 attack / hit / body / camera-body data equal, visibility rows em031's + EXTRA_ROWS"""
    _, s1 = arcpack.read(open(SRC_4U_PARENT, 'rb').read())
    g1 = {(p, t): d for p, t, d in s1}
    own = sorted({p for p, t in S if g1.get((p, t)) != S[(p, t)] and g1.get((p.replace('em082', 'em031'), t)) != S[(p, t)]})
    expect = {P4 + 'mod\\em082', P4 + 'mod\\em082_tail', P4 + 'mod\\em082_01_BM', P4 + 'mod\\em082_01_NM_MIRROR',
              P4 + 'data\\em082_cmd', 'sound\\se\\em\\em082\\snd_em082', 'effect\\efl\\em\\em082\\em082_200',
              'effect\\efl\\em\\em082\\em082_201'}
    waves = [p for p in own if p.startswith('sound\\se\\em\\em082\\wave\\')]
    assert set(own) - set(waves) == expect and len(waves) == 5, ('em082.arc\'s own files changed', own)
    assert all(g1.get((p, t)) == d for (p, t), d in S.items() if p.startswith('enemy\\em031\\mot\\')), 'motions differ'
    d1, d2 = emdata4u.load_4u('em031'), emdata4u.load_4u('em082')
    for name, conv in (('attackdata', lambda d: emdata4u.attackdata(d['etd'])),
                       ('hitsize', lambda d: emdata4u.hitsize(d['etd'])),
                       ('bodydata', lambda d: emdata4u.bodydata(d['emd'], 8)),
                       ('cambodydata', lambda d: emdata4u.bodydata(d['emd'], 9))):
        assert conv(d1) == conv(d2), name + ' of em031 and em082 differ: convert it too'
    assert emdata4u.part_rows(d2['emd']) == emdata4u.part_rows(d1['emd']) + EXTRA_ROWS, 'visibility rows changed'
    notes.append('4U em082.arc: %d files, own %d: %s + waves %s; motions / attackdata / hitsize / bodydata / cambodydata '
                 '= em031\'s; visibility rows em031\'s + %s' % (len(S), len(own), sorted(expect),
                                                                [w.split('\\')[-1] for w in waves], EXTRA_ROWS))


def maps(S, rom, out, done, notes):
    """its albedo at GU's size (recolour_em024_01.py), its specular map from its 4U mask and its own normal map, under our
    paths; `done` learns them by 4U path"""
    import recolour_em024_01
    alb = recolour_em024_01.build(rom, notes)
    a4 = tex.decode(S[(ALBEDO_4U, T['TEX'])])
    nm4 = P4 + 'mod\\em082_01_NM_MIRROR'
    n = tex.decode(S[(nm4, T['TEX'])])
    assert n.shape[0] == a4.shape[0] and n.shape[1] == 2 * a4.shape[1], (n.shape, a4.shape)
    # its normal map at the albedo's UVs: the right half (tex.nm_mirror_4u_to_gu; looks pass 2026-12-10: the whole 2:1
    # map, squeezed over the albedo, gave the body random normals)
    ng = tex.nm_mirror_4u_to_gu(n, a4.shape)
    assert ng.shape[:2] == a4.shape[:2], ng.shape
    ng = hdtex.get(ng, nm4)                                  # HD_TEX: after the mirror (the albedo's layout)
    m = hdtex.mask(n[:, :a4.shape[1], 3], ng)                # 4U size, then the normal map's (HD)
    sp = np.empty_like(ng); sp[..., 0] = sp[..., 1] = sp[..., 2] = m; sp[..., 3] = 255
    out += [(P + 'mod\\em024_01_BM', T['TEX'], tex.encode_gu(alb, 'bc3')),
            (P + 'mod\\em024_01_BM+A', T['TEX'], tex.encode_gu(sp, 'bc3')),
            (P + 'mod\\em024_01_NM_MIRROR', T['TEX'], tex.encode_gu(ng, 'bc5'))]
    done.update({ALBEDO_4U: P + 'mod\\em024_01_BM', ('spec', ALBEDO_4U): P + 'mod\\em024_01_BM+A',
                 nm4: P + 'mod\\em024_01_NM_MIRROR'})
    notes.append('specular: its 4U mask (em082_01_NM_MIRROR left-half alpha, %d x %d, mean %.0f) in R, G, B; normal map: '
                 'its own 4U em082_01_NM_MIRROR (%d x %d), its right half (%d x %d, BC5)' % (
                     m.shape[1], m.shape[0], m.mean(), n.shape[1], n.shape[0], ng.shape[1], ng.shape[0]))


def model(S, rom, src_name, dst_name, done, notes):
    """one em082 MOD + MRL -> [(path, type, data)] (MRL before MOD, as in GU's arcs), the parsed 4U MOD. Templates by the
    4U material: alpha-tested + normal map -> 'teo_alpha' (4U's alpha reference), normal map -> 'teo_body' (Capcom's GU
    Teostra materials, the conversion of the same 4U preset: mrl_build), emissive (4U CBMaterialStd emission > 0,
    diffuse 0) -> 'unlit', else 'solid'"""
    d4, d4m = S[(P4 + 'mod\\' + src_name, T['MOD'])], S[(P4 + 'mod\\' + src_name, T['MRL'])]
    m4, r4 = modlib.parse(d4), mrl.read(d4m)
    spec_at = mrl.cb_layout(0x20, 'CBMaterialStd')['iMaterialStdSpecularMaskType'][0]
    tex_paths, tex_index, mats = [], {}, []
    for mname in m4['material_names']:
        mm = [x for x in r4['mats'] if x['name'] == mrl_build.name_hash(mname)]
        assert len(mm) == 1, (src_name, mname)
        mm = mm[0]
        states = [s for s in mm['states'] if s]
        assert 'BSSolid' in states, (mname, states)
        std = [v for n, t, v in mm['params'] if t == 1 and n == 'CBMaterialStd']
        spec_type = struct.unpack_from('<I', mm['block'], std[0] + 4 * spec_at)[0] if std else 1
        tslots = {n: v for n, _, v in mm['params'] if n in ('tAlbedoMap', 'tNormalMap', 'tExtendMap') and v}
        assert set(tslots) <= {'tAlbedoMap', 'tNormalMap'}, (mname, 'a 4U extend map now', tslots)
        src = {s: r4['textures'][v - 1][1] for s, v in tslots.items()}
        assert src['tAlbedoMap'] == ALBEDO_4U and src.get('tNormalMap', P4 + 'mod\\em082_01_NM_MIRROR') == \
            P4 + 'mod\\em082_01_NM_MIRROR', (mname, src)
        gp = {s: done[p] for s, p in src.items()}
        cs = struct.unpack_from('<8f', mm['block'], 0x60)       # emission rgba, diffuse rgba
        emissive = max(cs[0:3]) > 0 and max(cs[4:7]) == 0
        if spec_type == 2:
            gp['tSpecularMap'] = done[('spec', ALBEDO_4U)]
        else:
            assert spec_type == 0 and emissive, (mname, spec_type)       # the eye: no specular
        w7 = mm['words'][7]
        alpha_test = bool(w7 & mrl_build.W7_ALPHATEST)
        # normal-mapped: Capcom's conversion of this very 4U preset on Teostra (mrl_build 'teo_body' / 'teo_alpha'; looks
        # pass 2026-12-10). Before: Rathian's body ('solid_nm': grey reflection 0.2 + specular 0.4) and em082_04's 'tar';
        # on its dark rust albedo (mean 55 / 44 / 37) the grey cube-map reflection of the Polar Field read as Kushala's
        # silver (user's test 1: silver-grey body, rust-brown wings)
        key = ('teo_alpha' if alpha_test else 'teo_body') if 'tNormalMap' in gp else ('unlit' if emissive else 'solid')
        assert not (alpha_test and key != 'teo_alpha'), mname
        slots = {}
        for slot, path in gp.items():
            if path not in tex_index:
                tex_paths.append(path); tex_index[path] = len(tex_paths)
            slots[slot] = tex_index[path]
        extra = dict(mtype=int(re.search(r'_m(\d\d)_', mname).group(1)), bias=(w7 >> 16) & 0xF)
        if alpha_test:
            extra['alpha_ref'] = (w7 >> 8) & 0xFF
        rs = [s for s in states if s.startswith('RS')]
        rs_gu = [s for s in rs if s in GU_RS]
        mats.append((mname, key, slots, rs_gu[:1], {}, extra))
        notes.append('%s material %s: template %s, type %d, %s, 4U specular mask type %d%s%s' % (
            dst_name, mname, key, extra['mtype'], sorted(p.split('\\')[-1] for p in gp.values()), spec_type,
            ', alpha reference %#x' % extra['alpha_ref'] if alpha_test else '',
            ', 4U states %s -> %s' % (rs, rs_gu[:1]) if rs != rs_gu[:1] else ''))
    mod_bytes = mod4u2gu.convert(d4)
    mrl_bytes = mrl_build.build(rom, mats, tex_paths)
    assert [m[0] for m in mats] == modlib.parse(mod_bytes)['material_names'], 'MOD / MRL material lists differ'
    return [(P + 'mod\\' + dst_name, T['MRL'], mrl_bytes), (P + 'mod\\' + dst_name, T['MOD'], mod_bytes)], m4, tex_paths


def skeleton_check(gu_mod, our_mod, notes):
    """GU's class, motions and shared data drive our model: every bone is GU's with its parent and bind position"""
    def by_id(m):
        bl = m['bone_list']
        return {b['index']: (bl[b['parent']]['index'] if b['parent'] != 255 else None, b['pos']) for b in bl}
    g, o = by_id(modlib.parse(gu_mod)), by_id(modlib.parse(our_mod))
    assert set(o) == set(g) and all(g[k][0] == o[k][0] for k in o), 'em082 skeleton differs from GU em024_00\'s'
    far = max((max(abs(a - b) for a, b in zip(g[k][1], o[k][1])), k) for k in o)
    notes.append('skeleton: %d bones = GU em024_00\'s (IDs, parents; bind positions differ by %.3g at most, bone %d)' % (
        len(o), far[0], far[1]))
    return far


def parts_xfs(gu_xfs, groups, notes):
    """GU em024_00's parts states with groups 9 / 10 in its horn states (HORN_STATES)"""
    r, states = emdata4u.parse_xfs_states(gu_xfs)
    data, nobj = emdata4u.xfs_states(states)
    assert data == gu_xfs[r:], 'XFS round trip differs: emdata4u.xfs_states no longer matches GU files'
    assert all(states[k] == v for k, v in GU_HORN.items()), 'GU em024_00 horn states moved'
    named = {g for st in states for g, _ in st} | {g for v in HORN_STATES.values() for g, _ in v}
    assert named == set(groups), ('groups without a state / states without a mesh', sorted(named ^ set(groups)))
    kept = [st + HORN_STATES.get(k, []) for k, st in enumerate(states)]
    data, nobj = emdata4u.xfs_states(kept)
    head = bytearray(gu_xfs[:r])
    struct.pack_into('<I', head, 8, nobj)
    notes.append('parts states: %d (GU em024_00\'s), groups 9 / 10 added to state 2 %s and state 7 %s (horn intact / '
                 'broken)' % (len(kept), HORN_STATES[2], HORN_STATES[7]))
    return bytes(head) + data


def unconverted_blocks(data, notes):
    """etd word 24 (module comment W24_AT)"""
    import dt_convert
    out = bytearray(data)
    e1, e2 = emdata4u.load_4u('em031')['etd'], emdata4u.load_4u('em082')['etd']
    p1, p2 = dt_convert.block_at(e1, 'etd', 24), dt_convert.block_at(e2, 'etd', 24)
    a, b, g = e1[p1:p1 + 12], e2[p2:p2 + 12], out[W24_AT:W24_AT + 12]
    assert g[:2] == a[:2] == b[:2] == b'\xff\xff', ('etd word 24 header', g.hex(), a.hex())
    assert list(g[2:]) == [16, 255, 12, 255, 12, 255, 8, 255, 8, 255], ('GU row moved', list(g))
    kept = scaled = 0
    for i in range(2, 12):
        out[W24_AT + i] = b[i] if g[i] == a[i] else int(g[i] * b[i] / a[i] + 0.5)
        kept, scaled = kept + (g[i] == a[i]), scaled + (g[i] != a[i] and a[i] != b[i])
    notes.append('dt_tune: etd word 24 at %#x = %s (4U em031 %s, em082 %s; %d of GU\'s values = em031\'s, %d retuned ones '
                 'scaled where em082 differs)' % (W24_AT, list(out[W24_AT:W24_AT + 12]), list(a), list(b), kept, scaled))
    return bytes(out)


def dt_merge(gu, c1, c2, notes):
    """GU's dttune with 4U em082's value at every byte where the conversions of 4U em031 and em082 differ (Plum's rule);
    GU retuned none of those bytes (asserted: GU's file = the em031 conversion but for 8 bytes elsewhere)"""
    assert len(gu) == len(c1) == len(c2), (len(gu), len(c1), len(c2))
    delta = [i for i in range(len(c1)) if c1[i] != c2[i]]
    retuned = [i for i in range(len(gu)) if gu[i] != c1[i]]
    assert delta and not set(delta) & set(retuned), ('GU retuned a byte em082 changes', [hex(i) for i in delta
                                                                                         if i in retuned])
    out = bytearray(gu)
    for i in delta: out[i] = c2[i]
    hp = struct.unpack_from('<H', out, 0x38)[0]
    assert hp == 4000, hp
    notes.append('dt_tune: GU em024_00 + %d bytes of 4U em031 -> em082 differences (base HP %d at 0x38, hitzone rows '
                 '%#x..%#x); GU\'s own %d retuned bytes %s kept' % (len(delta), hp, min(i for i in delta if i > 0x40),
                                                                    max(delta), len(retuned), [hex(i) for i in retuned]))
    return bytes(out)


def sound(S, S31, G, notes):
    """its own sound (C): 4U em082's bank snd_em082 = em031's bank entry for entry (95 entries, 7 groups, params equal,
    only the wave folder differs: asserted), its 52 waves = em031's but 5 (fs_rear, fs_front, mvmt, wing, whoosh: its
    footsteps, body movement, wing beat and whoosh), its request = em031's but louder levels (w9 / w10 dB) on 59 entries,
    w14 / w15 of entry 200 and one extra entry 154. Its sound call is em031's file (4U em082.arc ships it). GU's call
    (field 12) is not a conversion of 4U's (10 of 4U's 155 records equal) and posts GU's own request numbers (1000..1029
    for 4U's 1100..1199), so the 4U request cannot go in whole under GU's call (tools/snd4u2gu.py monster_entries would
    leave 28 of GU's own-bank requests silent). Ours, the same way 4U made Rusted from Kushala: GU Kushala's request and
    bank under our paths (field 13, same-length path swap), the 5 waves its 4U ones (lossless MADP -> GU ADPCM,
    tools/snd4u2gu.py), and on every request entry where 4U em082 differs from em031 in dB, GU's level + that 4U
    difference (GU's -96 dB entries stay off). Not carried (G): entry 200's w14 / w15 (0x2f -> 0x2d, meaning not
    read; GU keeps 200 at -96 dB), entry 154 (no file we ship posts it: GU's call and request have no 154).
    -> ([(path, type, data)], (path, type) of field 13)"""
    T4, TG = snd4u2gu.T4, snd4u2gu.TG
    own = sorted(p[len(P4_WAV):] for (p, t), d in S.items() if t == T4['WAVE'] and
                 S31.get((p.replace('em082', 'em031'), t)) != d)
    assert own == sorted(['fs_rear', 'fs_front', 'mvmt', 'wing', 'whoosh']), ('em082\'s own waves changed', own)
    b82 = snd4u2gu.bank_parse(S[('sound\\se\\em\\em082\\snd_em082', T4['BANK'])])
    b31 = snd4u2gu.bank_parse(S31[('sound\\se\\em\\em031\\snd_em031', T4['BANK'])])
    assert b82['recs'] == b31['recs'] and [(p.replace('em082', 'em031'), t, a) for p, t, a in b82['ents']] == \
        b31['ents'], 'em082\'s bank is no longer em031\'s with its own waves'
    # GU's bank: same layout as the 4U one once converted (tools/snd4u2gu.py); rebuilt from its parse = GU's bytes
    gbank = G[(PG0_SND, TG['BANK'])]
    b = snd4u2gu.bank_parse(gbank)

    def bank_bytes(rename, params=lambda i, a: a):
        out = [struct.pack('<4s4I', b['magic'], b['ver'], len(b['recs']), len(b['ents']), b['x'])]
        out += [struct.pack('<HHII', *r) for r in b['recs']]
        out += [rename(p).encode('ascii') + b'\0' + struct.pack('<I', t) + params(i, a)
                for i, (p, t, a) in enumerate(b['ents'])]
        return b''.join(out) + b['tail_raw']
    assert bank_bytes(lambda p: p) == gbank
    gnames = {p for p, _, _ in b['ents']}
    ents = []
    for n in own:
        gp = PG0_WAV + n
        assert gp in gnames, ('GU\'s bank has no ' + gp)
        # GU's wave = 4U Kushala's sample data (Capcom's conversion copies it): so ours swaps in Rusted's the same way
        g, m31 = snd4u2gu.gu_wave_parse(G[(gp, TG['WAVE'])]), snd4u2gu.madp_parse(
            S31[('sound\\se\\em\\em031\\wave\\em031_se_' + n, T4['WAVE'])])
        same = g['data'] == m31['data'] and g['coefs'] == m31['coefs']
        ents.append((PG_WAV + n, TG['WAVE'], snd4u2gu.gu_wave(snd4u2gu.madp_parse(S[(P4_WAV + n, T4['WAVE'])]))))
        notes.append('sound: wave %s = 4U em082_se_%s (GU\'s %s %s 4U em031\'s sample data)' % (
            PG_WAV + n, n, gp, '=' if same else '!='))
    rename = lambda p: PG_WAV + p[len(PG0_WAV):] if p[len(PG0_WAV):] in own and p.startswith(PG0_WAV) else p
    # GU raised byte 5 of some entries for its own new 18 kHz recordings (4U fs_front 98 -> GU 123, wing 71 -> 89; the
    # other 75 bytes equal): an entry of an own wave whose byte 5 is no 4U level of that wave and whose other params =
    # a 4U em082 entry of that wave takes 4U's byte 5 (its 4U wave at its 4U setting); the others keep GU's
    p4 = [(p[len(P4_WAV):], snd4u2gu.bank_ent_gu(a)) for p, _, a in b82['ents'] if p.startswith(P4_WAV)]
    set4u = []

    def params(i, a):
        n = b['ents'][i][0][len(PG0_WAV):] if b['ents'][i][0].startswith(PG0_WAV) else None
        if n not in own or a[5] in {x[5] for m, x in p4 if m == n}: return a     # a 4U level of that wave: kept
        v = {x[5] for m, x in p4 if m == n and x[:5] + x[6:] == a[:5] + a[6:]}
        if len(v) != 1 or a[5] in v: return a
        set4u.append((i, n, a[5], min(v)))
        return a[:5] + bytes([min(v)]) + a[6:]
    ents.append((PG_SND, TG['BANK'], bank_bytes(rename, params)))
    notes.append('sound: bank entries of its own waves at 4U em082\'s byte 5 (entry, wave, GU -> 4U): %s' % set4u)
    # the request: GU's, our bank path in its string table, the 4U em082 - em031 level differences on GU's levels
    req = bytearray(G[(PG0_SND, TG['REQ'])])
    assert req.count(PG0_SND.encode('ascii')) == 1 and len(PG_SND) == len(PG0_SND)
    at = req.index(PG0_SND.encode('ascii'))
    req[at:at + len(PG_SND)] = PG_SND.encode('ascii')
    r82 = {w[0] & 0xFFFF: w for w in snd4u2gu.req4_parse(S[('sound\\se\\em\\em082\\snd_em082', T4['REQ'])])['ents']}
    r31 = {w[0] & 0xFFFF: w for w in snd4u2gu.req4_parse(S31[('sound\\se\\em\\em031\\snd_em031', T4['REQ'])])['ents']}
    assert sorted(set(r82) - set(r31)) == [154] and not set(r31) - set(r82), 'em082\'s request ids changed'
    gents = snd4u2gu.reqgu_parse(bytes(req))['ents']
    gidx = {e[0] & 0xFFFF: i for i, e in enumerate(gents)}
    louder, off, missing = [], [], []
    for k in sorted(set(r31)):
        if r82[k][21] != 0: continue                    # common-bank entries: GU's own (snd4u2gu's rule)
        d = [snd4u2gu.u2f(r82[k][j]) - snd4u2gu.u2f(r31[k][j]) for j in (9, 10)]
        if d == [0.0, 0.0]: continue
        if k not in gidx or gents[gidx[k]][21] != 0:
            missing.append(k); continue
        for j, dj in zip((9, 10), d):
            v = snd4u2gu.u2f(gents[gidx[k]][j])
            if v <= -96.0:
                off.append(k); continue
            struct.pack_into('<I', req, 0x34 + 132 * gidx[k] + 4 * j, snd4u2gu.f2u(v + dj))
            if j == 9: louder.append(k)
    assert not missing, ('4U em082 level changes on requests GU lacks', missing)
    assert snd4u2gu.reqgu_parse(bytes(req))['hdr'] == bytes(req[:0x34])
    ents.append((PG_SND, TG['REQ'], bytes(req)))
    notes.append('sound: request + bank = GU em024_00\'s under %s, waves %s its 4U ones; %d requests at GU\'s level + 4U '
                 'em082\'s dB difference to em031 (%d..%d), %s kept off as GU\'s (-96 dB); not carried: 4U request 154, '
                 'entry 200 w14 / w15' % (PG_SND, own, len(louder), louder[0], louder[-1], sorted(set(off))))
    return ents, (PG_SND, TG['REQ'])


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
    gfile = lambda k: G[gpath(k)]                       # GU em024_00's file of manifest field k
    assert gpath(0) == (GU_MOD, T['MOD']) and gpath(1) == (GU_MOD + '_tail', T['MOD'])
    shared_4u(S, notes)

    # ---- our own files
    own, ents, done = {}, [], {}
    maps(S, rom, ents, done, notes)
    used = set()
    for src_name, dst_name, field in MODELS:
        mfiles, m4, tpaths = model(S, rom, src_name, dst_name, done, notes)
        ents += mfiles
        used |= set(tpaths)
        own[field] = (P + 'mod\\' + dst_name, T['MOD'])
        if field == 0:
            our_mod = [d for p, t, d in mfiles if t == T['MOD']][0]
            skeleton_check(G[(GU_MOD, T['MOD'])], our_mod, notes)
            groups = sorted({x['group'] for x in m4['mesh_list']})
    assert used == {p for p, t, d in ents if t == T['TEX']}, 'a converted texture no MRL names'
    ents.append((P + 'mod\\em024_01', T['XFS'], parts_xfs(gfile(3), groups, notes)))
    own[3] = (P + 'mod\\em024_01', T['XFS'])
    conv = lambda d, f: open(os.path.join(DT_DIR, d, f), 'rb').read()
    assert conv('dt_em031_gu_ranges', 'dtbase.bin') == conv('dt_em082_gu_ranges', 'dtbase.bin'), 'dtbase differs now'
    typ = gpath(33)[1]
    data = dt_merge(gfile(33), conv('dt_em031_gu_ranges', 'dttune.bin'), conv('dt_em082_gu_ranges', 'dttune.bin'), notes)
    data = unconverted_blocks(data, notes)
    ents.append(('enemy\\dt_tune\\em024_01_dttune', typ, data))
    own[33] = ('enemy\\dt_tune\\em024_01_dttune', typ)
    import hagi_em024_01                 # carves: 4U G tables in s4, GU's filler in s0..s3
    for k, data in hagi_em024_01.files().items():
        path, typ = 'enemy\\hagi\\hagi_s%d_em024_01' % (k - 46), gpath(k)[1]
        ents.append((path, typ, data))
        own[k] = (path, typ)
    notes.append('carves: 4U em082 G tables in hagi s4 (tools/hagi_em024_01.py)')
    import ai_em024_01                   # its AI table
    assert gpath(37) == ('enemy\\cmd_tbl\\em024_00_cmdtbl', ai_em024_01.EMC_TYPE)
    _, p1 = arcpack.read(open(SRC_4U_PARENT, 'rb').read())
    tbl, _, _ = ai_em024_01.cmdtbl(gfile(37), S[(ai_em024_01.PATH_4U, ai_em024_01.EMC_TYPE)],
                                   [d for p, t, d in p1 if (p, t) == (ai_em024_01.PATH_4U_PARENT, ai_em024_01.EMC_TYPE)][0],
                                   img[emc.LEN_TABLE:emc.LEN_TABLE + emc.LEN_COUNT], notes)
    ents.append((ai_em024_01.PATH, ai_em024_01.EMC_TYPE, tbl))
    own[37] = (ai_em024_01.PATH, ai_em024_01.EMC_TYPE)
    assert gpath(13) == (PG0_SND, snd4u2gu.TG['REQ'])
    files, own[13] = sound(S, {(p, t): d for p, t, d in p1}, G, notes)
    ents += files

    # ---- the shared GU em024_00 files: everything but what ours replace and em024_00's model (MOD, MRL, textures)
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
    notes.append('shared from em024_00: %d files kept, %d dropped (replaced or its model)' % (len(kept), len(drop)))
    for p, t, d in ents:                        # a Kushala Daora next to it keeps every GU file as GU's
        if (p, t) in G:
            assert G[(p, t)] == d, ('a file under GU\'s path differs from GU\'s', p)

    # ---- manifest: own fields -> our IDs (field order: IDs only ever grow), the rest = em024_00's IDs
    new_files, manifest, src_of = [], list(gman), {}
    assert set(own) <= set(OWN_ORDER), 'add new own fields at the end of OWN_ORDER: %s' % (set(own) - set(OWN_ORDER))
    for k in [k for k in OWN_ORDER if k in own]:
        fid = FILE_ID_BASE + len(new_files)
        assert fid <= FILE_ID_LAST, 'file IDs past the allocations.toml range: widen file_ids'
        new_files.append((fid,) + own[k])
        manifest[k] = fid
        src_of[k] = {0: 'its 4U model (own shape), its 4U colours on GU Kushala\'s detail, its own 4U normal map, GU '
                        'templates',
                     1: 'its 4U tail model, as field 0',
                     3: 'GU em024_00 parts states + groups 9 / 10 in the horn states',
                     33: 'GU em024_00_dttune + 4U em031 -> em082 differences, etd word 24',
                     37: '4U em082_cmd group 0 in GU\'s area language + GU em024_00 groups 1..20',
                     13: 'GU em024_00 request + bank, its 4U em082 waves (5) and level differences'}.get(
                         k, 'converted (4U em082)')
    for k in range(51):
        if k not in own and manifest[k] != -1: src_of[k] = 'shared (GU em024_00, its file ID)'

    # ---- its bank after GU's waves it names, its request after its banks (GU's arc order; before 0.1.1 its bank sat
    # before 69 of its 82 waves: no roar, test 2026-12-11; tools/snd4u2gu.py sound_order)
    ents = snd4u2gu.sound_order(ents)
    notes.append('sound: arc order = GU\'s (bank after every wave it names, request after its banks)')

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
        if p.startswith(P) and t == T['MRL']:
            assert {q for _, q in mrl.read(d)['textures']} <= {x for x, tt, _ in back if tt == T['TEX']}, p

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
    json.dump(dict(monster='em024_01 (Rusted Kushala Daora)', id='0x%x' % ALLOC['em_id'],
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
    print('arc: %d entries, %.1f MB -> %s' % (len(ents), len(arc) / 1e6, OUT_ARC))
    print('own file IDs 0x%x..0x%x (%d)' % (FILE_ID_BASE, FILE_ID_BASE + len(new_files) - 1, len(new_files)))
    for n in notes: print(' ', n)


if __name__ == '__main__':
    main()
