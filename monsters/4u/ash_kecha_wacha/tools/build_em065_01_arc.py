r"""build_em065_01_arc.py : build nativeNX/arc/enemy/em065_01.arc (Ash Kecha Wacha = GU Kecha Wacha variant 1, ID 0x141)
+ its data file section FILE.

  build_em065_01_arc.py      build, verify, then write (paths in monsters/4u/ash_kecha_wacha/):
      romfs/nativeNX/arc/enemy/em065_01.arc
      tools/em065_01_manifest.json         (51 manifest fields, file IDs, sources)
      gen/FILE.sec                         (data file section FILE: manifest + file table, tools/portdata.py)

Layout = GU's own variant arcs: the variant's own files under enemy\em065\em065_01\..., the files it shares with variant 0
under em065_00's paths and file IDs (Emerald Congalala's builder is the template). GU's class uEm065_00 runs it (variant
byte 1). 4U runs Ash on Kecha Wacha's class uEm020 (C, notes/study-4u.md): em090.arc ships em020.arc's AI table and
sound call, its own model, motions, effects and sound bank. C = read in code / data, S = strong, G = guess.
  own:
      mod\em065_01 MOD + MRL + textures   its 4U model converted (tools/mod4u2gu.py) with its OWN 4U textures (albedo BC3 +
                                           specular '+A' from 4U's mask, normal map BC5): its atlas is not GU Kecha
                                           Wacha's (r 0.50 against GU's albedo at 256, while 4U em020's is r 0.92: its
                                           islands are moved / repainted, C 2026-12-10), so GU's detail cannot be laid on
                                           it without changing its look (the user's rule 2026-12-10: Ash looks exactly as
                                           in 4U; GU detail only where the result still looks like 4U). Materials: the
                                           four GU Kecha Wacha has by name / role (far, body -> body01, eye, m02_add) on
                                           GU em065_00's own materials (its shading), the two Ash-only ones by the
                                           Monoblos / Shrouded Nerscylla rules (body02: E0 with a tExtendMap ->
                                           'solid_sphere'; m00_add -> 'add'); every 4U material animation converted
      mod\em065_01 XFS                    GU em065_00's parts states for its mesh groups (parts_xfs: its 4U rows pair the
                                           groups as GU's states do; 50 / 51 / 52, which GU's model dropped, hidden)
      mot\em065_01_0                      GU em065_00_0 (39 slots) grown to 41 with 4U em090_0's slot 40 (only Ash's 4U table
                                           reaches it: action 2/20, GU's handler 0xf4eea0 starts motion 40; C)
      dt_tune\em065_01_dttune             GU em065_00's with 4U em090's values where the 4U em020 and em090 conversions differ
                                           (Emerald Congalala's rule), GU's retunes scaled by em090 / em020 where both meet;
                                           dt_base = GU's (the conversions are equal, asserted)
      hagi\hagi_s0..s4_em065_01           carves: 4U G tables in s4, GU's filler (hagi_em065_01.py)
      cmd_tbl\em065_01_cmdtbl             ai_em065_01.py (GU's, variant 1; g0 s2 4U's em-90 body)
      area_link / area_eat / map_info /    GU em065_00's with maps 11 (Ancestral Steppe = 4U stage 1) and 13 (Primal Forest =
      area_select (em065_01)               4U stage 3) replaced from 4U em090's data (tools/routes_native.py): hop table, stay
                                           timers, its routing read from 4U g0 s18 (the Ash-only script, notes/study-4u.md
                                           item 5: routes4u's own pick takes Kecha Wacha's g0 s13 on stage 3), sleep / eat
                                           areas of uEm020 slot 66 0x746cd4 (stage 1: sleep 9, stage 3: sleep 7, hunger area 2
                                           on both, C for the constants)
      sound\se\em\em065_01\snd_em065_01   request (field 13) + bank: GU Kecha Wacha's under its path, its 6 own 4U waves,
                                           4U em090's levels and request 206 (sound_em065_01.py, 2026-12-10)
      effect\pel\em\em065_01u             PEL u (field 17): GU em065_00u with its shot records on its 4U EFLs em090_000 /
                                           _009 / _011 (shots_em065_01.py) + the 4U frenzy aura of em090_0
                                           (frenzy_arc.add_aura), the EFLs and their resources converted
      shell\em\em065_01_shellNN\...       copies of GU families 0x116..0x119 with its 4U fire / fireblight hit data, defs
                                           outside the manifest (file IDs after the own fields; module/em065_01.c)
      effect\psl\...\em065_01_0 / _2 / _5  GU's PSLs with its 4U motion-effect slots, PEL u list 1 + its 4U motion records,
      sound\pts\em\em065_01u              its tied SE list (effects_em065_01.py, 2026-12-10; IDs after the shell defs)
      body_data\em065_01_bodydata         GU em065_00's + 4U em090's front record (body_data(), 2026-12-10)
  shared, GU em065_00 (original paths + file IDs): motion banks 2 / 3 / 5, camera, effects (PEL c, PSL of bank 3),
      sound call, GU's shells (for Kecha Wacha), attack / hit / cambody data, dtbase, dtbparts, area_patrol. 4U em090's
      attackdata / hitsize / cambody equal em020's (asserted).
"""
import json, os, re, struct, sys, zlib
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/ash_kecha_wacha
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
sys.path.insert(0, HERE)
import paths
import hdtex                      # HD_TEX: upscaled textures (hd-textures branch test)
sys.path.insert(0, paths.GU_PY)
from romfs import RomFS
import alloc, arcpack, efl4u2gu, emc, emdata4u, frenzy_arc, lmt, mod as modlib, mod4u2gu, mrl, mrl_anim, mrl_build
import portdata, snd4u2gu, tex

NAME = 'ash_kecha_wacha'
ALLOC = alloc.monster(NAME)
FILE_ID_BASE, FILE_ID_LAST = ALLOC['file_ids']      # IDs served by the module (allocations.toml)
SRC_4U = os.path.join(ROOT, 'dump/4u/romfs/data/em090.arc')
SRC_4U_PARENT = os.path.join(ROOT, 'dump/4u/romfs/data/em020.arc')
GU_ARC = '/nativeNX/arc/enemy/em065_00.arc'
OUT_ARC = os.path.join(MON, 'romfs/nativeNX/arc/enemy/em065_01.arc')
OUT_JSON = os.path.join(HERE, 'em065_01_manifest.json')
FILES_TABLE = 0x1732A68          # registry index -> manifest (51 x s32 file IDs)
FILEID_TABLE = 0x15A0CE0         # file ID -> (path hash, type hash), 8 B, entry = ID
T = dict(MOD=0x58A15856, MRL=0x2749C8A8, TEX=0x241F5DEB, XFS=0x7CD0E77E, LMT=0x76820D81)
P4 = 'enemy\\em090\\'            # 4U Ash's own paths
P0 = 'enemy\\em065\\em065_00\\'  # GU variant 0
P = 'enemy\\em065\\em065_01\\'   # ours
MOD_4U = P4 + 'mod\\em090'
GU_MOD = P0 + 'mod\\em065_00'
EM_4U = 90
# manifest fields with our own file: IDs are given in this order (append only: IDs never move once shipped)
OWN_ORDER = [0, 3, 4, 33, 37, 40, 41, 42, 43, 46, 47, 48, 49, 50,
             13, 17]          # 2026-12-10: its sound request (sound_em065_01.py), its PEL u (shots + frenzy aura)
# then, outside the manifest, the defs of its four shell family copies (shots_em065_01.py, module/em065_01.c FIDs)
# then these own fields (2026-12-10, after the shell defs so their IDs stay): its tied SE list and its PSLs of banks
# 0 / 2 / 5 (effects_em065_01.py, its 4U motion effects), its bodydata (body_data: 4U em090's front record)
OWN_LATE = [15, 18, 20, 23, 30]
MOTION_FIELD = 4                 # motion list 0 (fields 4.. = lists 0..)
OWN_SLOTS = (40,)                # 4U em090_0 slots only Ash has (C: em020_0 / GU em065_00_0 end at 38)
DT_DIR = os.path.join(ROOT, 'dump/converted/em090')            # build.py step dt
AREA_FIELDS = {40: 'area_link', 41: 'area_eat', 42: 'map_info', 43: 'area_select'}
# [(4U stage, sleep areas, eating areas)] (uEm020 slot 66 0x746cd4, no species test: C for the constants)
NATIVE_MAPS = [(1, [9], [2]), (3, [7], [2])]
ROUTE_SCRIPT = (0, 18)           # 4U em020_cmd g0 s18 = Ash's routing (g0 s0's em-90 arm, C)
# GU Kecha Wacha's materials (GU em065_00 MRL order = template index, asserted; its MOD lists body before eye) and the
# 4U Ash material each one shades
GU_MATS = {'XfBAN__E0__m00_far': 0, 'XfB__m01_eye': 1, 'XfB_N__E_m00_body01': 2, 'XfB__m02_add': 3}
GU_NAMES = ['XfBAN__E0__m00_far', 'XfB__m01_eye', 'XfB_N__E_m00_body', 'XfB__m02_add']
for i in range(4):
    mrl_build.TEMPLATES.setdefault('kecha_%d' % i, (GU_ARC, GU_MOD, i))
    assert mrl_build.TEMPLATES['kecha_%d' % i] == (GU_ARC, GU_MOD, i)
GU_RS = {a for _, (a, _) in mrl.records(0x22).items() if a and a.startswith('RS')}     # GU's rasterizer states
# its 4U visibility rows (emd +0x88, tools/emdata4u.py part_rows; C 2026-12-10) and the groups GU's states never name
PART_ROWS = [(1, 0, 1, 0, 0), (2, 7, 1, 1, 0), (3, 7, 1, 2, 0), (4, 7, 1, 4, 0), (102, 7, 1, 6, 0), (12, 7, 1, 8, 0),
             (13, 7, 1, 16, 0), (14, 7, 1, 32, 0), (15, 7, 1, 64, 0), (51, 7, 1, 128, 0), (52, 7, 1, 256, 0),
             (50, 10, 1, 0, 0), (50, 11, 0, 0, 0), (103, 6, 0, 0, 2), (5, 6, 1, 0, 2), (6, 6, 0, 2, 1), (9, 6, 1, 2, 1),
             (7, 6, 0, 2, 1), (8, 6, 1, 2, 1), (10, 6, 0, 5, 1), (11, 6, 1, 5, 1)]
HIDDEN = (50, 51, 52)


def phash(path):
    return zlib.crc32(path.encode('ascii')) ^ 0xFFFFFFFF


def manifest_of(img, index):
    return list(struct.unpack_from('<51i', img, struct.unpack_from('<I', img, FILES_TABLE + 4 * index)[0]))


def fileid_entry(img, fid):
    return struct.unpack_from('<II', img, FILEID_TABLE + 8 * fid)


def shared_4u(notes):
    """assert what lets those data files stay GU Kecha Wacha's: 4U em020 / em090 attack, hit and camera body data equal"""
    d0, d9 = emdata4u.load_4u('em020'), emdata4u.load_4u('em090')
    for name, conv in (('attackdata', lambda d: emdata4u.attackdata(d['etd'])),
                       ('hitsize', lambda d: emdata4u.hitsize(d['etd'])),
                       ('cambodydata', lambda d: emdata4u.bodydata(d['emd'], 9))):
        assert conv(d0) == conv(d9), name + ' of em020 and em090 differ: convert it too'
    notes.append('4U em090 attackdata / hitsize / cambodydata = em020\'s (GU\'s files shared); bodydata: its own '
                 '(body_data below)')


def body_data(gu, notes):
    """its bodydata (field 30): GU em065_00's 25 records (Capcom's retunes of Kecha's: records 3 / 4 / 22 / 24 differ
    from 4U em020's) with 4U em090's one extra record in front, where 4U has it (C: 4U em090's records 1..25 = em020's
    25). That record (bone 100, sphere r 200, row 0 / part 0, +12 0x8000) is switched by the class's state word: 4U
    0x91a884 / GU slot 220 (uEnemy 0xa3cb0) skip a record while (state & +12) != 0 (C, both read: push pass GU
    0x17d07c, 4U 0xbbea90), and both games' Kecha class write the state 0x8000 while calm and 0 in rage or an Ash-flag
    move (4U slot 48 0x745a4c / 0x745b04, GU 0xf4da2c / 0xf4d9ec, C). So +12 keeps 4U's 0x8000 (Plum's gu_form moves
    bit 15 to bit 0: Daimyo's class, not Kecha's, whose GU state is still 0x8000); bone B 0xffff as GU writes it on
    every shape 0 / 1 record of the file (asserted). The index shift by one is harmless: GU reads body records only
    by walking the list (C: the getter 0x710b0's seven callers 0x16ae14 / 0x16c1bc / 0x17cff0 / 0x17ea80 / 0x17f7e0 /
    0x1057c40 / 0x1130b28 all walk from the first record to the 0xffff end; enemy+0x75cc is read nowhere else but the
    loader 0x6dbe4 / free 0x6f094; no read in uEm065's code); 4U's order (its record first) kept for the walks."""
    d0, d9 = emdata4u.load_4u('em020'), emdata4u.load_4u('em090')
    b0, b9 = emdata4u.bodydata(d0['emd'], 8), emdata4u.bodydata(d9['emd'], 8)
    recs = lambda d: [d[16 + 44 * i:60 + 44 * i] for i in range(struct.unpack_from('<I', d, 8)[0])]
    r0, r9, rg = recs(b0), recs(b9), recs(gu)
    assert r9[1:] == r0 and len(rg) == len(r0) == 25, '4U em090 bodydata is no longer em020\'s + one front record'
    assert all(struct.unpack_from('<H', r, 2)[0] == 0xFFFF for r in rg if struct.unpack_from('<H', r, 4)[0] in (0, 1))
    f = bytearray(r9[0])
    assert struct.unpack_from('<4H', f, 0)[1:] == (0, 0, 0) and struct.unpack_from('<4H', f, 6) == (0, 0, 0, 0x8000), \
        '4U em090 front record changed'
    assert not [r for r in rg if struct.unpack_from('<H', r, 12)[0]], 'GU Kecha bodydata has a state-switched record'
    struct.pack_into('<H', f, 2, 0xFFFF)
    head = bytearray(gu[:16])
    struct.pack_into('<I', head, 8, len(rg) + 1)
    out = bytes(head) + bytes(f) + b''.join(rg) + gu[16 + 44 * len(rg):]
    assert len(out) == len(gu) + 44 and recs(out)[1:] == rg
    notes.append('bodydata: GU em065_00\'s 25 records with 4U em090\'s front record (bone 100, sphere r %g, +12 0x8000: '
                 'on in rage / Ash-flag moves) at index 0' % struct.unpack_from('<f', f, 16)[0])
    return out


def fur_mask_hd(t, G, notes):
    """em090_01_BM (256 x 256) -> a 1024 x 1024 albedo: its own 4U colours enlarged (bicubic, Emerald's rule for own
    colours) and, on the fur tuft islands only, GU Kecha Wacha's cut-out mask (0.1.4, 2026-12-13).
    Why (user test 2026-12-12, "black marks in the fur look odd"): the tufts are cards of the alpha-tested material
    'far' (its 4U w7 0x85958000 / GU's 0x8d958000), cut out by the albedo's alpha. 4U's mask is one texel per hair
    tooth, which at GU's resolution shows as blocky black / white bars (the black ones = its dark fur). C: on every
    island where both 4U masks cut (em090 and em020, within 3 texels) Ash's alpha is byte-equal to Kecha Wacha's (but
    for the few texels where one of Ash's own plate masks touches an island: those are left out), and
    GU em065_00_BM's alpha is Capcom's 1024 version of that same mask (same islands, IoU of the cut texels at 256 >
    0.7, asserted). So those islands take GU's alpha; everywhere else the alpha stays Ash's own (its plate masks, which
    feed '+A2', are read from the 4U texture, not from this one). No colour changes."""
    from PIL import Image
    with open(SRC_4U_PARENT, 'rb') as f:
        k4 = {(p, ty): d for p, ty, d in arcpack.read(f.read())[1]}
    a20 = tex.decode(k4[('enemy\\em020\\mod\\em020_01_BM', T['TEX'])])[..., 3]
    g = tex.decode(G[(P0 + 'mod\\em065_00_BM', T['TEX'])])
    a90 = t[..., 3]
    assert t.shape == (256, 256, 4) and a20.shape == (256, 256) and g.shape == (1024, 1024, 4), (t.shape, g.shape)
    c20, c90 = a20 < 128, a90 < 128
    cg = g[..., 3].reshape(256, 4, 256, 4).mean((1, 3)) < 128
    iou = (c20 & cg).sum() / (c20 | cg).sum()
    assert iou > 0.7, ('GU em065_00_BM alpha is no longer 4U em020_01_BM\'s mask', iou)
    both = c20 & c90
    R = both.copy()
    for _ in range(3):                           # the islands: 3 texels around the texels both masks cut
        p = np.pad(R, 1)
        R = p[1:-1, 1:-1] | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
    # where one of Ash's own plate masks touches an island (26 texels of 8598 on 2026-12-13: the plate left of the
    # bottom tuft strip, the nose beside the comb strips) the texel is Ash's own and stays out
    own = R & (a90 != a20)
    assert own.sum() * 100 < R.sum(), ('Ash\'s fur mask differs from Kecha Wacha\'s on the tuft islands', own.sum())
    R &= ~own
    assert not (cg & ~R & c90 & c20).any()
    up = hdtex.get(t, P4 + 'mod\\em090_01_BM')            # HD_TEX: its 4x upscale instead of the bicubic
    rgb = up[..., :3] if up.shape[:2] == (1024, 1024) else \
        np.asarray(Image.fromarray(np.ascontiguousarray(t[..., :3])).resize((1024, 1024), Image.BICUBIC))
    a = np.repeat(np.repeat(a90, 4, 0), 4, 1)
    R4 = np.repeat(np.repeat(R, 4, 0), 4, 1)
    a[R4] = g[..., 3][R4]
    out = np.dstack([rgb, a]).astype(np.uint8)
    notes.append('em090_01_BM: 1024 x 1024, its 4U colours enlarged; GU em065_00_BM\'s fur cut-out mask on the %d '
                 'texels (of 65536) of the tuft islands both 4U masks share (IoU 4U Kecha / GU %.2f)' % (R.sum(), iou))
    return out


def textures(S, r4, slots, out, done, spec_type, hd=None, opaque=False):
    """the GU texture paths of one 4U material's albedo / normal maps (converted on first use into `out`): Monoblos'
    textures(): albedo -> BC3 + a specular map from the 4U mask (BM alpha for type 1, the normal map's left-half alpha
    for type 2; '+A' for an albedo's first mask, '+A2' for a second: body01 (type 2) and body02 (type 1) share
    em090_01_BM), normal map -> BC5; an extend (sphere) map -> BC3.
    opaque (0.1.6, body01 only, Dah'ren's '_op' rule): its albedo is its own copy '<name>_op' = the same image with
    alpha 255. Why (user pictures 21-23, sharp black saw-tooth shapes, study-ash-black-edges.md): body01 (opaque,
    no alpha test, C) maps parts of the fur strips whose alpha the alpha-tested 'far' cards cut out (186 triangles
    >= 30 % on cut texels, C); 4U's body01 never reads that alpha and shows the painted fur there (C), GU draws the
    alpha-0 texels of this opaque material black (S, the same as Dah'ren test 9 (A)). Colours unchanged; 'far',
    body02 and the flame keep the shared masked texture. done-dict key (src, 'opaque'): the '+A' counter reads
    x[1] == src, so this key never counts as a mask."""
    paths_of = {}
    nm = slots.get('tNormalMap') if spec_type == 2 else None
    nm_src = r4['textures'][nm - 1][1] if nm else None
    for slot, v in slots.items():
        if not v: continue
        src = r4['textures'][v - 1][1]
        name = src.split('\\')[-1]
        base = P + 'mod\\em065_01_' + name.split('em090_')[-1]
        if src not in done and (src, 'img') not in done:
            t = tex.decode(S[(src, T['TEX'])])
            if slot == 'tNormalMap':     # the right half of its 2:1 4U map (looks pass 2026-12-10, tex.nm_mirror_4u_to_gu:
                # the whole map squeezed over the albedo gave the fur random normals)
                t = tex.nm_mirror_4u_to_gu(t, tex.decode(S[(r4['textures'][slots['tAlbedoMap'] - 1][1], T['TEX'])]).shape)
            if slot == 'tAlbedoMap' and hd and name in hd:
                t = hd[name](t)
            else:
                t = hdtex.get(t, src)        # after the mirror: the normal map's half is the albedo's layout
            done[(src, 'img')] = t
        if slot == 'tAlbedoMap' and opaque:
            if (src, 'opaque') not in done:
                t = done[(src, 'img')].copy()
                assert t.ndim == 3 and t.shape[2] == 4, t.shape
                t[..., 3] = 255
                out.append((base + '_op', T['TEX'], tex.encode_gu(t, 'bc3')))
                done[(src, 'opaque')] = base + '_op'
            paths_of[slot] = done[(src, 'opaque')]
        else:
            if src not in done:
                out.append((base, T['TEX'], tex.encode_gu(done[(src, 'img')],
                                                          'bc5' if slot == 'tNormalMap' else 'bc3')))
                done[src] = base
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
                done[key] = base + ('+A' if not k else '+A%d' % (k + 1))
                out.append((done[key], T['TEX'], tex.encode_gu(sp, 'bc3')))
            paths_of['tSpecularMap'] = done[key]
    return paths_of


def model(S, rom, G, notes):
    """the 4U MOD + MRL with its own textures (docstring) -> [(path, type, data)] (textures before MRL and MOD), the
    parsed 4U MOD"""
    d4, d4m = S[(MOD_4U, T['MOD'])], S[(MOD_4U, T['MRL'])]
    m4, r4 = modlib.parse(d4), mrl.read(d4m)
    rg = mrl.read(G[(GU_MOD, T['MRL'])])
    assert [x['name'] for x in rg['mats']] == [mrl_build.name_hash(n) for n in GU_NAMES], 'GU em065_00 material order'
    anims4 = mrl_anim.material_anims(d4m)[1]
    out, tex_paths, tex_index, mats, done = [], [], {}, [], {}
    n_opaque = 0
    spec_at = mrl.cb_layout(0x20, 'CBMaterialStd')['iMaterialStdSpecularMaskType'][0]
    for mname in m4['material_names']:
        mm = [x for x in r4['mats'] if x['name'] == mrl_build.name_hash(mname)]
        assert len(mm) == 1, mname
        mm = mm[0]
        states = [s for s in mm['states'] if s]
        std = [v for n, t, v in mm['params'] if t == 1 and n == 'CBMaterialStd']
        spec_type = struct.unpack_from('<I', mm['block'], std[0] + 4 * spec_at)[0] if std else 1
        assert spec_type in (0, 1, 2), (mname, spec_type)
        # 0.1.6: an opaque 4U material (BSSolid, no alpha test) with specular mask type 2 gets its own alpha-255
        # albedo (textures() 'opaque'; C: body01 only)
        opaque = 'BSSolid' in states and not mm['words'][7] & mrl_build.W7_ALPHATEST and spec_type == 2
        assert not opaque or mname == 'XfB_N__E_m00_body01', ('another opaque type-2 material', mname)
        n_opaque += opaque
        gp = textures(S, r4, {n: v for n, _, v in mm['params'] if n in ('tAlbedoMap', 'tNormalMap', 'tExtendMap')},
                      out, done, spec_type, hd={'em090_01_BM': lambda t: fur_mask_hd(t, G, notes)}, opaque=opaque)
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
            key = 'kecha_%d' % GU_MATS[mname]
            why = 'GU em065_00 mat %d (%s)' % (GU_MATS[mname], GU_NAMES[GU_MATS[mname]])
            del extra['bias']                    # GU's own material keeps its states and w7
        else:
            alpha_test = 'BSSolid' in states and w7 & mrl_build.W7_ALPHATEST
            assert not alpha_test, mname
            key = 'add' if 'BSAddAlpha' in states else 'solid_sphere' if 'tSphereMap' in slots else 'solid'
            why = 'template %s' % key
            if key == 'solid_sphere':
                consts = {k: v for k, v in mrl_anim.static_constants(mm['block'][std[0]:], 1.0).items()
                          if k in (('$Globals', 'fAlbedoColor'), ('CBMaterial', 'fDiffuseColor'),
                                   ('$Globals', 'fEmissionColor'))}
                consts[('$Globals', 'fSpecularColor')] = (0.5, 0.5, 0.5)
        ents4 = anims4.get(mm['name'], [])
        if ents4:
            anim_vars = mrl_anim.animated_targets(ents4)
            consts.update({k: v for k, v in mrl_anim.static_constants(mm['block'][std[0]:], 1.0).items()
                           if k in anim_vars})
            extra['anim'] = mrl_anim.build(mrl_anim.gu_entries(ents4, mrl_build.cb_words(rom, key)))
        rs = [s for s in states if s.startswith('RS')]
        rs_gu = [s for s in rs if s in GU_RS] if mname not in GU_MATS else []
        mats.append((mname, key, slots, rs_gu[:1], consts, extra))
        notes.append('material %s: %s, its 4U textures %s, 4U specular mask type %d%s' % (
            mname, why, sorted(p.split('\\')[-1] for p in gp.values()), spec_type,
            ', %d 4U animations' % len(ents4) if ents4 else ''))
    assert n_opaque == 1, ('body01 _op albedo: expected exactly one opaque type-2 material', n_opaque)
    notes.append('body01: own albedo em065_01_01_BM_op (alpha 255; far / body02 / flame keep the masked one)')
    mod_bytes = mod4u2gu.convert(d4)
    mrl_bytes = mrl_build.build(rom, mats, tex_paths)
    assert [m[0] for m in mats] == modlib.parse(mod_bytes)['material_names'], 'MOD / MRL material lists differ'
    out += [(P + 'mod\\em065_01', T['MRL'], mrl_bytes), (P + 'mod\\em065_01', T['MOD'], mod_bytes)]
    return out, m4


def skeleton_check(gu_mod, our_mod, notes):
    """GU's class, motions and shared data drive our model: the same bone ids and parents (C)"""
    def by_id(m):
        bl = m['bone_list']
        return {b['index']: (bl[b['parent']]['index'] if b['parent'] != 255 else None, b['pos']) for b in bl}
    g, o = by_id(modlib.parse(gu_mod)), by_id(modlib.parse(our_mod))
    assert set(g) == set(o) and all(g[k][0] == o[k][0] for k in g), 'em090 skeleton differs from GU em065_00\'s'
    far = max((max(abs(a - b) for a, b in zip(g[k][1], o[k][1])), k) for k in g)
    notes.append('skeleton: %d bones equal to GU em065_00\'s; largest bind position difference %.1f (bone %d)' % (
        len(o), *far))


def parts_xfs(gu_xfs, groups, rows, notes):
    """GU em065_00's parts states for our model's groups, plus HIDDEN off in every state (Monoblos' rule for meshes GU's
    model dropped: his 50 / 51). Its 4U visibility rows (emd +0x88, `rows`) are GU's states' pairs (asserted: 6 / 9 and
    7 / 8 swap their modes against 4U em020's, as GU's states pair them; 102 where em020's row says 104, GU's group);
    50 (shown only under cond 10, the frenzy look, hidden when dead) and 51 / 52 (cond 7 bits 128 / 256, bits GU's class
    sets for no other mesh) are drawn by no state of GU's: hidden here (C for the rows; showing them = module work)"""
    r, states = emdata4u.parse_xfs_states(gu_xfs)
    data, nobj = emdata4u.xfs_states(states)
    assert data == gu_xfs[r:], 'XFS round trip differs: emdata4u.xfs_states no longer matches GU files'
    assert rows == PART_ROWS, '4U em090 visibility rows changed: review HIDDEN'
    named = {g for st in states for g, _ in st}
    assert set(groups) - named == set(HIDDEN), ('em090 groups no GU state names', sorted(set(groups) - named))
    kept = [[(g, v) for g, v in st if g in groups] for st in states]
    kept = ear_flame(kept, notes)
    kept = [st + [(g, 0) for g in HIDDEN] for st in kept]     # in every state: which ones GU's class applies is
                                                               # not read here (Monoblos: state 0 never is for him)
    data, nobj = emdata4u.xfs_states(kept)
    head = bytearray(gu_xfs[:r])
    struct.pack_into('<I', head, 8, nobj)
    notes.append('parts states: %d (GU em065_00\'s), groups dropped (not in em090): %s; hidden in every state (no GU state '
                 'names them; 4U shows them only under cond 10 / cond 7 bits 128, 256): %s' % (
                     len(kept), sorted(named - set(groups)), list(HIDDEN)))
    return bytes(head) + data


# 0.1.6 (2026-12-14, the user's order "always on"): the ear / mask flame (groups 12 intact / 13 broken, its additive
# 'XfB_0__m00_add') follows the ear state instead of rage only. 4U shows 12 / 13 in rage OR while its Ash flag is set
# (masked / Ash moves; uEm020 0x73cf6c..0x73cff0, C); GU's parts picker slot 132 (0xf4cfe8) dropped the flag half and
# applies state 17 (12 off, 13 off) whenever not enraged (0xf4d1a0..0xf4d1d8, C). It applies the ear states 3 / 12
# before the emblem states 16 / 17 / 18 (C), so: the ear states carry the flame of their ear (4U ties 12 <-> 103 and
# 13 <-> 5 by the same part-0 break count, C), state 17 names neither (keeps the ear state's), the rage states 16 / 18
# stay GU's (same thresholds, C). Data only (notes: study-ash-look.md Fix B). Not 4U-exact: 4U hides it in calm
# moments outside the Ash flag; "always" is the user's wish.
EAR_STATES = {3: ((5, 0), (103, 1)), 8: ((5, 0), (103, 1)), 12: ((5, 1), (103, 0))}
EMBLEM_STATES = {16: [(12, 1), (13, 0)], 17: [(12, 0), (13, 0)], 18: [(12, 0), (13, 1)]}
EAR_FLAME = {3: [(12, 1), (13, 0)], 8: [(12, 1), (13, 0)], 12: [(12, 0), (13, 1)]}


def ear_flame(kept, notes):
    """Fix B (docstring above EAR_STATES): the ear states 3 / 8 / 12 gain the flame of their ear, state 17 drops 12 / 13;
    asserted: GU's states are the ones read, and nothing else changes"""
    assert len(kept) == 19, len(kept)
    for i, st in EAR_STATES.items():
        assert tuple(kept[i]) == st, ('GU em065_00 ear state changed', i, kept[i])
    for i, st in EMBLEM_STATES.items():
        assert kept[i] == st, ('GU em065_00 emblem state changed', i, kept[i])
    out = [list(st) for st in kept]
    for i, add in EAR_FLAME.items():
        out[i] = out[i] + add
    out[17] = [(g, v) for g, v in out[17] if g not in (12, 13)]
    changed = [i for i in range(len(kept)) if out[i] != kept[i]]
    assert changed == [3, 8, 12, 17], changed
    assert out[16] == kept[16] and out[18] == kept[18]
    notes.append('ear flame (0.1.6, user: always on): states 3 / 8 show 12, state 12 shows 13, state 17 leaves 12 / 13 '
                 'to the ear state; rage states 16 / 18 GU\'s')
    return out


def bank0(gu0, own4, notes):
    """GU em065_00_0 grown to own4's slot count, OWN_SLOTS from 4U em090_0 (only Ash's table starts them)"""
    ga, oa = lmt.anims(gu0), lmt.anims(own4)
    assert all(not ga[s] if s < len(ga) else True for s in OWN_SLOTS) and all(oa[s] for s in OWN_SLOTS)
    d = lmt.grow(gu0, len(oa)) if len(oa) > len(ga) else gu0
    out = lmt.splice(d, own4, [(s, s) for s in OWN_SLOTS])
    frames = lambda d, o: struct.unpack_from('<I', d, o + 8)[0]
    notes.append('motions bank 0: GU em065_00_0 (%d slots) grown to %d, slots %s = 4U em090_0 (frames %s)' % (
        len(ga), len(oa), list(OWN_SLOTS), [frames(own4, oa[s]) for s in OWN_SLOTS]))
    return out


def dt_merge(gu, c0, c9, kind, notes):
    """GU's file with 4U em090's value at every byte where the conversions of 4U em020 and em090 differ (Emerald
    Congalala's rule); where GU retuned such a byte too: GU's value x em090 / em020 (u8 values, rounded; asserted u8:
    the bytes 0xdc..0xe2 of the dttune, C 2026-12-10)"""
    assert len(gu) == len(c0) == len(c9), (kind, 'sizes differ: convert both with --keep-ranges')
    delta = [i for i in range(len(gu)) if c0[i] != c9[i]]
    both = [i for i in delta if gu[i] != c0[i]]
    out = bytearray(gu)
    scaled = []
    for i in delta:
        if i in both:
            assert c0[i], (kind, hex(i), 'GU retuned a 4U 0')
            out[i] = min(255, int(gu[i] * c9[i] / c0[i] + 0.5))
            scaled.append('%#x: %d x %d / %d -> %d' % (i, gu[i], c9[i], c0[i], out[i]))
        else:
            out[i] = c9[i]
    hp = struct.unpack_from('<H', out, 0x38)[0] if kind == 'dt_tune' else None
    notes.append('%s: GU em065_00 + %d bytes of 4U em020 -> em090 differences %s%s; GU\'s retunes scaled where both meet: '
                 '%s' % (kind, len(delta), [hex(i) for i in delta], ' (base HP %d)' % hp if hp else '',
                         '; '.join(scaled) or 'none'))
    return bytes(out)


def area(rom, S, gfile, gpath, notes):
    """its area files (fields 40..43): GU em065_00's with maps 11 / 13 from 4U em090's data (tools/routes_native.py,
    one map at a time with the routing of 4U g0 s18 for that stage)"""
    import routes_native
    routes = routes_native.routes
    import ai_em065_01
    lens = open(paths.GU_MAIN, 'rb').read()[emc.LEN_TABLE:emc.LEN_TABLE + emc.LEN_COUNT]
    tbl = S[(ai_em065_01.PATH_4U, ai_em065_01.EMC_TYPE)]
    scripts = [[emc.em_only(s, EM_4U, lens) for s in g] for g in emc.parse(tbl)[1]]
    g0s0 = [t.hex() for t in emc.tokens(scripts[0][0], lens)]
    assert '2012' in g0s0 and '200d' not in g0s0, 'g0 s0 reduced to em 90 does not start g0 s18'
    only = [[s if (gi, si) == ROUTE_SCRIPT else b'\xff' for si, s in enumerate(g)] for gi, g in enumerate(scripts)]
    files = {kind: gfile(k) for k, kind in AREA_FIELDS.items()}
    blocked = {}
    for st, sleep, eat in NATIVE_MAPS:
        where, route = routes.routing(only, st)
        assert where == 'g%d s%d' % ROUTE_SCRIPT and route, ('no stage routing in g0 s18', st)
        files, b = routes_native.area_files(rom, EM_4U, None, files, [(st, sleep, eat)], 'em065_00', notes,
                                            scripts=scripts, routing=(where, route))
        blocked.update(b)
    notes.append('area files: maps %s from 4U em090 (routing g0 s18); hops without GU points: %s' % (
        [routes_native.MAPS[s] for s, _, _ in NATIVE_MAPS], blocked))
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
    gfile = lambda k: G[gpath(k)]                       # GU em065_00's file of manifest field k
    assert gpath(0) == (GU_MOD, T['MOD'])
    shared_4u(notes)

    # ---- our own files
    own, ents = {}, []
    mfiles, m4 = model(S, rom, G, notes)
    ents += mfiles
    own[0] = (P + 'mod\\em065_01', T['MOD'])
    skeleton_check(G[(GU_MOD, T['MOD'])], [d for p, t, d in mfiles if t == T['MOD']][0], notes)
    groups = sorted({x['group'] for x in m4['mesh_list']})
    ents.append((P + 'mod\\em065_01', T['XFS'], parts_xfs(gfile(3), groups,
                                                              emdata4u.part_rows(emdata4u.load_4u('em090')['emd']), notes)))
    own[3] = (P + 'mod\\em065_01', T['XFS'])
    gp, gt = gpath(MOTION_FIELD)
    assert gp == P0 + 'mot\\em065_00_0' and gt == T['LMT'], gp
    ents.append((P + 'mot\\em065_01_0', T['LMT'], bank0(gfile(MOTION_FIELD), S[(P4 + 'mot\\em090_0', T['LMT'])], notes)))
    own[MOTION_FIELD] = (P + 'mot\\em065_01_0', T['LMT'])
    conv = lambda d, f: open(os.path.join(DT_DIR, d, f), 'rb').read()
    assert conv('dt_em020_gu_ranges', 'dtbase.bin') == conv('dt_em090_gu_ranges', 'dtbase.bin'), 'dtbase differs now'
    typ = gpath(33)[1]
    ents.append(('enemy\\dt_tune\\em065_01_dttune', typ,
                 dt_merge(gfile(33), conv('dt_em020_gu_ranges', 'dttune.bin'), conv('dt_em090_gu_ranges', 'dttune.bin'),
                          'dt_tune', notes)))
    own[33] = ('enemy\\dt_tune\\em065_01_dttune', typ)
    gp, typ = gpath(30)
    assert gp == 'enemy\\body_data\\em065_00_bodydata', gp
    ents.append(('enemy\\body_data\\em065_01_bodydata', typ, body_data(gfile(30), notes)))
    own[30] = ('enemy\\body_data\\em065_01_bodydata', typ)
    import hagi_em065_01                 # carves: 4U G tables in s4, GU's filler in s0..s3
    for k, data in hagi_em065_01.files().items():
        path, typ = 'enemy\\hagi\\hagi_s%d_em065_01' % (k - 46), gpath(k)[1]
        ents.append((path, typ, data))
        own[k] = (path, typ)
    notes.append('carves: 4U em090 G tables in hagi s4 (tools/hagi_em065_01.py)')
    import ai_em065_01                   # its AI table
    assert gpath(37) == ('enemy\\cmd_tbl\\em065_00_cmdtbl', ai_em065_01.EMC_TYPE)
    ents.append((ai_em065_01.PATH, ai_em065_01.EMC_TYPE, ai_em065_01.cmdtbl(
        gfile(37), S[(ai_em065_01.PATH_4U, ai_em065_01.EMC_TYPE)], img[emc.LEN_TABLE:emc.LEN_TABLE + emc.LEN_COUNT],
        notes)))
    own[37] = (ai_em065_01.PATH, ai_em065_01.EMC_TYPE)
    afiles = area(rom, S, gfile, gpath, notes)
    for k, kind in AREA_FIELDS.items():
        gp, typ = gpath(k)
        assert gp == 'enemy\\%s\\em065_00' % kind, (k, gp)
        ents.append(('enemy\\%s\\em065_01' % kind, typ, afiles[kind]))
        own[k] = ('enemy\\%s\\em065_01' % kind, typ)
    import sound_em065_01                # its sound request + bank + 6 own waves (field 13; 206 for the module)
    assert gpath(13) == (sound_em065_01.PG0, sound_em065_01.TG['REQ']), gpath(13)
    sfiles, own[13] = sound_em065_01.files(S, {(p, t): d for p, t, d in arcpack.read(
        open(SRC_4U_PARENT, 'rb').read())[1]}, G, notes)
    ents += sfiles
    import shots_em065_01                # its PEL u (shot records on its 4U EFLs) and shell family copies
    assert gpath(17) == (shots_em065_01.PEL_GU, shots_em065_01.T_PEL), gpath(17)
    own[17] = (shots_em065_01.PEL_U, shots_em065_01.T_PEL)
    import effects_em065_01              # its 4U motion effects: PEL u list 1, PSLs of banks 0 / 2 / 5, tied SE list
    own[effects_em065_01.PTS_FIELD] = (effects_em065_01.PTS_OURS, effects_em065_01.T_PTS)
    for bank, k in effects_em065_01.PSL_FIELD.items():
        own[k] = (effects_em065_01.PSL_OURS % bank, effects_em065_01.T_PSL)

    # ---- the shared GU em065_00 files: everything but what ours replace and em065_00's model (MOD, MRL, textures)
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
    notes.append('shared from em065_00: %d files kept, %d dropped (replaced or its model)' % (len(kept), len(drop)))
    # its PEL u after the GU files it names, the frenzy aura into it (4U em090_0's records), then its shell family
    # copies, each def after its files (Tidal Najarala's lesson: a def finds only what the arc has loaded)
    ents += shots_em065_01.pel_u(G, efl4u2gu.sources(SRC_4U, []), notes)
    # 'hue' (looks pass 2026-12-10): the plain bake clamped its aura's colours per channel (em090_017 / _018 / _102: 48 /
    # 4 / 8 bytes differ from the hue bake), as its shots in test 1
    ents, aura_notes = frenzy_arc.add_aura('em065_01', EM_4U, SRC_4U, ents, intensity='hue')
    notes += aura_notes
    ents, efx_fields = effects_em065_01.add(ents, efl4u2gu.sources(SRC_4U, []), {(p, t): d for p, t, d in arcpack.read(
        open(SRC_4U_PARENT, 'rb').read())[1]}, gfile, gpath, notes)
    assert all(own[k] == v for k, v in efx_fields.items()) and set(efx_fields) | {30} == set(OWN_LATE)
    shot_ents, shot_defs = shots_em065_01.families(G, shots_em065_01.code_4u(), notes)
    ents += shot_ents
    for p, t, d in ents:                        # a Kecha Wacha next to it keeps every GU file as GU's
        if (p, t) in G:
            assert G[(p, t)] == d, ('a file under GU\'s path differs from GU\'s', p)

    # ---- manifest: own fields -> our IDs (field order: IDs only ever grow), the rest = em065_00's IDs
    new_files, manifest, src_of = [], list(gman), {}
    assert set(own) <= set(OWN_ORDER + OWN_LATE), 'add new own fields at the end of OWN_LATE: %s' % (
        set(own) - set(OWN_ORDER + OWN_LATE))
    for k in [k for k in OWN_ORDER if k in own]:
        fid = FILE_ID_BASE + len(new_files)
        assert fid <= FILE_ID_LAST, 'file IDs past the allocations.toml range: widen file_ids'
        new_files.append((fid,) + own[k])
        manifest[k] = fid
        src_of[k] = {0: 'its 4U model with its own 4U textures, on GU em065_00\'s materials where GU has them',
                     3: 'GU em065_00 parts states',
                     4: 'GU em065_00_0 + 4U em090_0 slot 40',
                     33: 'GU em065_00_dttune + 4U em020 -> em090 differences',
                     37: 'GU em065_00_cmdtbl (variant 1) + 4U g0 s2 em-90 body',
                     40: 'GU em065_00 + maps 11 / 13 from 4U em090 (routes_native)',
                     41: 'GU em065_00 + maps 11 / 13 from 4U em090 (routes_native)',
                     42: 'GU em065_00 + maps 11 / 13 from 4U em090 (routes_native)',
                     43: 'GU em065_00 + maps 11 / 13 from 4U em090 (routes_native)',
                     13: 'GU em065_00 request + bank under its path, its 4U waves, 4U em090 levels, request 206',
                     17: 'GU em065_00u, shot records on its 4U EFLs, the 4U frenzy aura (em090_0), its 4U motion '
                         'records (list 1)'}.get(k, 'converted (4U em090)')
    # its shell family defs: outside the manifest, IDs after its own fields; the module swaps them in by these IDs
    with open(os.path.join(MON, 'module', 'em065_01.c'), encoding='utf-8') as f:
        want = {int(a, 16): int(b, 16) for a, b in re.findall(r'case (0x11[6-9]): return (0x[0-9a-f]+)u;', f.read())}
    for sid, p in shot_defs:
        fid = FILE_ID_BASE + len(new_files)
        assert fid <= FILE_ID_LAST, 'file IDs past the allocations.toml range: widen file_ids'
        assert want.get(sid) == fid, ('module/em065_01.c names file ID %s for shell %#x, the arc gives %#x' % (
            hex(want[sid]) if sid in want else None, sid, fid))
        new_files.append((fid, p, shots_em065_01.T_SHELL))
        notes.append('shots: def of GU shell %#x copy %s = file ID %#x' % (sid, p, fid))
    for k in [k for k in OWN_LATE if k in own]:  # its fields added after the shell defs (IDs after them)
        fid = FILE_ID_BASE + len(new_files)
        assert fid <= FILE_ID_LAST, 'file IDs past the allocations.toml range: widen file_ids'
        new_files.append((fid,) + own[k])
        manifest[k] = fid
        src_of[k] = {15: 'GU em065_00u tied SE + 202 / 205 on its 4U fire records (effects_em065_01.py)',
                     30: 'GU em065_00 bodydata + 4U em090\'s front record (state bit 0x8000)'}.get(
            k, 'GU em065_00 PSL + its 4U motion-effect slots (effects_em065_01.py)')
    for k in range(51):
        if k not in own and manifest[k] != -1: src_of[k] = 'shared (GU em065_00, its file ID)'

    # ---- its bank after GU's waves it names, its request after its banks (GU's arc order; before 0.1.2 its bank sat
    # before 169 of its 175 waves: no roar, test 2026-12-11; tools/snd4u2gu.py sound_order)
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
        if p.startswith(P) and t == T['LMT']:
            for o in lmt.anims(d):
                if o: lmt.blocks(d, o)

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
    json.dump(dict(monster='em065_01 (Ash Kecha Wacha)', id='0x%x' % ALLOC['em_id'],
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
    # his own landing kind 8 = 4U's arrival g20 s0 (section AATO, module/area_kinds.c; tools/ai_em065_01.py, Nachtrag 4)
    import ai4u, ai_em065_01
    print('wrote', portdata.write_section(NAME, ai4u.aato_section(ALLOC['em_id'], {8: ai_em065_01.ARRIVAL['kind8']})))
    print('arc: %d entries, %.1f MB -> %s' % (len(ents), len(arc) / 1e6, OUT_ARC))
    print('own file IDs 0x%x..0x%x (%d)' % (FILE_ID_BASE, FILE_ID_BASE + len(new_files) - 1, len(new_files)))
    for n in notes: print(' ', n)


if __name__ == '__main__':
    main()
