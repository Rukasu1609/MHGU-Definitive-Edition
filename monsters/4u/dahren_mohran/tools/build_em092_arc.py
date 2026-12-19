"""build_em092_arc.py : build Dah'ren Mohran's arc + its file manifest and data file section FILE.

  build_em092_arc.py            build, verify, then write (paths in monsters/4u/dahren_mohran/):
      romfs/nativeNX/arc/enemy/em092_00.arc   Dah'ren Mohran (4U em046)
      tools/em092_00_manifest.json            51 manifest fields, file IDs, sources, notes
      gen/FILE.sec                            manifest + file table (tools/portdata.py)

Pattern: Dalamadur's build_dalamadur_arc.py (a 4U monster GU lacks, its own class number, data on a donor class) with
one arc. C = read in code / data, S = strong, G = guess.
  own (4U em046, dump/4u/romfs/data/em046.arc):
      mod\\em092_00 MOD + MRL, textures (look = 4U's own model, skeleton, colours: no GU detail added): albedo BC3 + a
          specular map '+A' from the 4U mask (normal map's left-half alpha for mask type 2, the BM alpha for type 1,
          Monoblos' textures()), normal maps BC5, the env sphere map BC3. Materials (C, the 4U MRL): body1 / body2 /
          body3 and the pop2_01 / pop2_02 back outcrops (normal-mapped) -> 'solid_nm'; XfB__E_m00_env (tExtendMap,
          specular colour type 1 = the 'E1' preset) -> 'solid_e1' (Capcom's GU Kushala conversion of that preset,
          registered by build_dalamadur_arc.py); XfBAN__E0__m00_Alpha (alpha-tested, normal-mapped) -> 'tar';
          XfBA1__m01_sand (BSBlendAlpha, 2 material animations) -> 'blend' with its 4U constants, both animations
          converted (the class plays them: module work).
      mot\\em092_00_0 / 2 / 3       4U motion lists em046_0 / 2 / 3 (LMT 67, unchanged)
      mot\\em092_00_cam             4U camera list e046_cam (tools/lcm4u2gu.py)
      cmd_tbl\\em092_00_cmdtbl      4U em046_cmd (emc.to_gu; switch blocks on the em number (4U op 0x46) reduced to
                                    em 46's body, emc.em_only: GU has no op 0x46); its stage-6 case as the alias
                                    host's 26 (stage_cases)
      area_patrol (donor file)      map-26 records = 4U em046 stage-6 own points (patrol_file)
      XFS parts visibility          every donor state = 4U's spawn visibility (emdata4u.row_visible, state word 0)
      attackdata, hitsize, bodydata, cambodydata (tools/emdata4u.py), dtbase / dttune (tools/dt_convert.py on the donor,
          dump/converted/em046/dt_em046, --sensor)
      effects (tools/efl4u2gu.py effect_set): its 4U MEF em046_0 (53 records: groups 46 = em046 EFLs, 13 = qe013), PEL u,
          PSL per motion list, area colour of the Great Desert ship (4U m06a01d-col soil). No effect added that 4U lacks.
      sound call / waves / bank / request (tools/snd4u2gu.py monster_entries)
      hagi s0..s4 (tools/hagi_em092.py: body + back mining table)
      extras (no manifest field, IDs after the fields'; module code finds them by file ID): bgm_stqr (tools/bgm_em092.py),
          walk collision: one GU ground SBC per distinct (4U joint, strip list) of its 17 walk sets (emd word 10: the
          walkable back; the sets differ by which outcrops stand, so a joint can have several variants), attribute
          0x41 (tools/walk4u2gu.py ATTR: 0x3f / 0x40 are Dalamadur's, 0x41 the next free monster slot; G). The set ->
          file table is in the manifest json (walk_sets) for the class.
  donor (Lao-Shan Lung em012_00, registry index 116, GU's only class wired to the Fortress HP): renamed placeholders under
      em092_00 paths (dtbparts, actiontune, area_link / eat / map_info / select / patrol: Lao-Shan's Fortress area data,
      the Great Desert being an alias of stage 26; G until the own class), and its effect / sound / shell chain under its
      original paths and file IDs (pts c / u, pel c, shell arc), its collision files (its class loads them by path while
      it runs the data: interim). Field 36 keeps the donor's -2.
"""
import collections, json, os, re, struct, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/dahren_mohran
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
import paths
import hdtex                      # HD_TEX: upscaled textures (hd-textures branch test)
sys.path.insert(0, paths.GU_PY)
from romfs import RomFS
sys.path.insert(0, HERE)
import hagi_em092, items_em092                      # this package's carve / item tools
sys.path.insert(0, os.path.join(ROOT, 'monsters', '4u', 'dalamadur', 'tools'))
import build_dalamadur_arc as DA                    # noqa: E402  (pel_slot_end, manifest readers; registers 'solid_e1')
import alloc, arcpack, efl4u2gu, emc, emdata4u, hagi4u, lcm4u2gu, mod as modlib, mod4u2gu, mrl, mrl_anim, mrl_build, \
    portdata, snd4u2gu, tex, walk4u2gu

T = DA.T
NAME, EM4 = 'dahren_mohran', 'em046'
GU = 'em092_00'
P = 'enemy\\em092\\em092_00\\'
P4 = 'enemy\\em046\\'
SRC = os.path.join(ROOT, 'dump/4u/romfs/data/em046.arc')
DONOR, DONOR_INDEX = 'em012_00', 116                # Lao-Shan Lung (allocations.toml donor_index)
DT_DIR = os.path.join(ROOT, 'dump/converted/em046/dt_em046')
BANKS = (0, 2, 3)
FIELD_KIND = DA.FIELD_KIND
RENAMED = [34, 35, 40, 41, 42, 43, 44]
HAGI = [46, 47, 48, 49, 50]
KEPT = [14, 15, 16, 25]
SPECIAL = {36: -2}                                  # the donor's own value, kept (not a file ID)
OWN_ORDER = [0, 3, 4, 6, 7, 11, 37, 12, 13, 17, 18, 20, 21, 26, 28, 30, 31, 32, 33] + RENAMED + HAGI
BGM_STQR = 'sound\\bgm\\battle\\bgm_em092'
STQR_FILE = os.path.join(ROOT, 'dump/converted/em046/bgm_em092.stqr')
T_STQR = 0x167DBBFF
T_SBC = 0x51FC779F
T_BDD = 0x1AC7B52D                 # rBodyData (build_berserk_arc.py T_BDD)
WALK_ATTR = 0x41
SOIL_SRC = os.path.join(ROOT, 'dump/4u/m06_unpacked/m06a01/stage/m06d/m06a01d/sdl/m06a01d-col.4c0db839')
SOIL_REF = os.path.join(ROOT, 'dump/4u/m19_unpacked/m19a03/stage/m19d/m19a03d/sdl/m19a03d-col.4c0db839')
GU_RS = {a for _, (a, _) in mrl.records(0x22).items() if a and a.startswith('RS')}     # GU's rasterizer states


def src_arc():
    _, src = arcpack.read(open(SRC, 'rb').read())
    return {(p, t): d for p, t, d in src}


def std_int(mm, field):
    std = [v for n, t, v in mm['params'] if t == 1 and n == 'CBMaterialStd']
    if not std: return None
    fo = mrl.cb_layout(0x20, 'CBMaterialStd')[field][0]
    return struct.unpack_from('<i', mm['block'], std[0] + 4 * fo)[0]


def textures(S, r4, slots, out, gu_tex, mask_type, opaque=False):
    """GU texture paths of one 4U material (Monoblos' textures()): albedo -> BC3 + its '+A' specular map (the 4U mask:
    BM alpha for mask type 1, the normal map's left-half alpha for type 2), normal map -> BC5, extend map -> BC3.
    opaque (test 9, 2026-12-13): a 4U BSSolid material without alpha test whose specular mask is in the normal map
    (type 2) never reads its BM's alpha (C: 4U states / w7 bit 24 / iMaterialStdSpecularMaskType), but its BM is
    shared with a material that does (01_BM: the alpha-tested 'Alpha' cards' cut-outs; 02_BM: 'env''s type-1 mask).
    GU drew those texels of the body black (user's picture: the patch at the jaw has the shape of 01_BM's alpha-0
    island at u 0.43..0.50 that body1's meshes 44 / 45 / 46 map; black texel specks on body2 = 02_BM's alpha noise,
    27 % of its mapped texels are 0; S: which GU shader step does it was not read). Such a material gets its own
    copy '<BM>_op' with alpha 255, as the rest of his body has (01_BM: 97.8 % of the texels are 255); the shared
    BM stays as it is for the other material. A BM without an alpha-0 texel is not copied (03_BM)."""
    paths_of = {}
    nm = slots.get('tNormalMap') if mask_type == 2 else None
    nm_src = r4['textures'][nm - 1][1] if nm else None
    for slot, v in slots.items():
        if not v: continue
        src = r4['textures'][v - 1][1]
        name = src.split('\\')[-1]
        if src not in gu_tex:
            t = hdtex.get(tex.decode(S[(src, T['TEX'])]), src)
            path = P + 'mod\\%s_%s' % (GU, name.split(EM4 + '_')[-1])
            out.append((path, T['TEX'], tex.encode_gu(t, 'bc5' if slot == 'tNormalMap' else 'bc3')))
            gu_tex[src] = path
        paths_of[slot] = gu_tex[src]
        if slot == 'tAlbedoMap':
            key = ('spec', src, nm_src)
            if key not in gu_tex:
                t0 = tex.decode(S[(src, T['TEX'])]); t = hdtex.get(t0, src)
                m = t[..., 3]
                if nm_src:
                    n = tex.decode(S[(nm_src, T['TEX'])])   # em046's NM_MIRROR maps are the BM's size (C): the
                    assert n.shape[0] == t0.shape[0] and n.shape[1] in (t0.shape[1], 2 * t0.shape[1]), \
                        (src, nm_src, n.shape, t0.shape)      # whole alpha; a double-width map: its left half
                    m = hdtex.mask(n[:, :t0.shape[1], 3], t)  # (4U size, then t's: HD)
                s = np.empty_like(t); s[..., 0] = s[..., 1] = s[..., 2] = m; s[..., 3] = 255
                k = sum(1 for x in gu_tex if isinstance(x, tuple) and x[1] == src)
                gu_tex[key] = gu_tex[src] + ('+A' if not k else '+A%d' % (k + 1))
                out.append((gu_tex[key], T['TEX'], tex.encode_gu(s, 'bc3')))
            paths_of['tSpecularMap'] = gu_tex[key]
            if opaque and mask_type == 2:
                t = tex.decode(S[(src, T['TEX'])])
                if (t[..., 3] == 0).any():
                    key = (src, 'opaque')               # not ('..', src): the '+A' count above reads x[1]
                    if key not in gu_tex:
                        o = hdtex.get(t, src).copy(); o[..., 3] = 255
                        gu_tex[key] = gu_tex[src] + '_op'
                        out.append((gu_tex[key], T['TEX'], tex.encode_gu(o, 'bc3')))
                    paths_of[slot] = gu_tex[key]
    return paths_of


CONST_KEEP = (('$Globals', 'fAlbedoColor'), ('CBMaterial', 'fDiffuseColor'), ('$Globals', 'fEmissionColor'))
# The sand band 'XfBA1__m01_sand' (meshes 34 / 35: a strip along his waterline, 4U BSBlendAlpha, "sand_on" scrolls its
# sand texture). 4U fades it by VERTEX alpha (normal w, C: mesh 34 has 150 of 203 vertices at 0, 47 at 127, 6 at
# 106; every one of its 192 triangles has a 0 corner: opaque only along its middle line, gone at both rims). GU's
# monster vertex format 0x14D40022 has no vertex alpha (mod4u2gu: N.w = 127), so the whole strip was drawn at the
# texture's alpha with a hard rim = the dark shape on the sand along his body (user, test 9, picture 4; the material's
# unlit side is emission 0.4 x the sand texture = dark brown). A fade per vertex was not built (it needs a GU vertex
# format with colour and a material that reads it on a monster model: not found, not testable here), and constant
# steps would leave the hard rim. So the band is not drawn: its diffuse alpha is scaled by this value in the
# constants and in both animations. 1.0 = the state before (the band with the dark shape). DEVIATION: 4U's soft
# sand band at his waterline is missing.
SAND_ALPHA = 1.0    # ON again, the user 2026-12-13 evening: the dark outlines under the sand were NOT the band
                    # ("schalte sand spur wieder ein, mehr nicht machen"). Earlier the same day it was 0.0 ("Ganz aus
                    # lassen"). The cause of the dark outlines is open; the comment above (band = the dark shape) is
                    # refuted by the user's test.


def model(S, rom, notes):
    """the 4U MOD + MRL with its own textures -> [(path, type, data)] (textures before MRL and MOD), the parsed 4U MOD"""
    src = P4 + 'mod\\' + EM4
    d4, d4m = S[(src, T['MOD'])], S[(src, T['MRL'])]
    m4, r4 = modlib.parse(d4), mrl.read(d4m)
    anims4 = mrl_anim.material_anims(d4m)[1]
    out, tex_paths, tex_index, mats, gu_tex = [], [], {}, [], {}
    for mname in m4['material_names']:
        mm = [x for x in r4['mats'] if x['name'] == mrl_build.name_hash(mname)]
        assert len(mm) == 1, mname
        mm = mm[0]
        states = [s for s in mm['states'] if s]
        mask_type = std_int(mm, 'iMaterialStdSpecularMaskType') or 0
        col_type = std_int(mm, 'iMaterialStdSpecularColorType')
        assert mask_type in (0, 1, 2), (mname, mask_type)
        opaque = 'BSSolid' in states and not mm['words'][7] & mrl_build.W7_ALPHATEST
        gp = textures(S, r4, {n: v for n, _, v in mm['params'] if n in ('tAlbedoMap', 'tNormalMap', 'tExtendMap')},
                      out, gu_tex, mask_type, opaque)
        slots = {}
        for slot, path in gp.items():
            slot = 'tSphereMap' if slot == 'tExtendMap' else slot
            if path not in tex_index:
                tex_paths.append(path); tex_index[path] = len(tex_paths)
            slots[slot] = tex_index[path]
        w7 = mm['words'][7]
        alpha_test = 'BSSolid' in states and w7 & mrl_build.W7_ALPHATEST
        std_off = [v for n, t, v in mm['params'] if t == 1 and n == 'CBMaterialStd']
        mt = re.search(r'_m(\d\d)_', mname)
        extra = dict(mtype=int(mt.group(1)) if mt else 0, bias=(w7 >> 16) & 0xF)
        consts = {}
        if 'BSBlendAlpha' in states:
            key = 'blend'
        elif 'BSAddAlpha' in states:
            key = 'add'
        elif alpha_test:
            key = 'tar' if 'tNormalMap' in slots else 'solid_at'
            extra['alpha_ref'] = (w7 >> 8) & 0xFF
        elif 'tSphereMap' in slots and col_type == 1:
            key = 'solid_e1'
        elif 'tSphereMap' in slots:
            raise SystemExit('%s: extend map with specular colour type %s: no template chosen' % (mname, col_type))
        elif 'tNormalMap' in slots:
            key = 'solid_nm'
        else:
            key = 'solid'
        if key == 'solid_e1':                       # 'solid_e1' takes no specular mask slot of its own
            slots['tSpecularMap'] = slots['tAlbedoMap']
        if std_off and key in ('solid_nm', 'solid', 'solid_e1', 'tar', 'solid_at'):
            consts = {k: v for k, v in mrl_anim.static_constants(mm['block'][std_off[0]:], 1.0).items()
                      if k in CONST_KEEP}
        ents4 = anims4.get(mm['name'], [])
        malpha = SAND_ALPHA if key == 'blend' else 1.0
        if key == 'blend':
            consts.update(mrl_anim.static_constants(mm['block'][std_off[0]:], malpha))
            if ents4:
                consts.update(mrl_anim.solid_constants(ents4[0], malpha))
        anote = ''
        if ents4:   # 4U material animations: converted, none autoplays; the class plays them (module work)
            try:
                extra['anim'] = mrl_anim.build(mrl_anim.gu_entries(ents4, mrl_build.cb_words(rom, key), alpha=malpha))
                anote = ', %d 4U animations' % len(ents4)
            except Exception as e:      # noqa: BLE001 (reported, the material stays static)
                anote = ', %d 4U animations NOT converted (%s)' % (len(ents4), e)
        rs = [s for s in states if s.startswith('RS')]
        rs_gu = [s for s in rs if s in GU_RS]
        mats.append((mname, key, slots, rs_gu[:1], consts, extra))
        notes.append('material %s: template %s, type %d, %s, 4U mask type %d colour type %s%s%s' % (
            mname, key, extra['mtype'], sorted(p.split('\\')[-1] for p in gp.values()), mask_type, col_type, anote,
            ', 4U states %s -> %s' % (rs, rs_gu[:1]) if rs != rs_gu[:1] else ''))
    # 0.2.19 test (user, 2026-12-14: black outlines of his parts under the sand, only inside the ship / his shadow):
    # 4U's own drawMode per mesh (mod4u2gu.gu_drawmode_4u: 4U 0xEDD7 (body) -> 0xEFDF = GU's word without the edge /
    # outline pass bit 0x20, S; 0xECD3 (the pop pieces, groups 30..37) -> 0xEEDB (also without 0x4 / 0x100, as 4U);
    # proxies 0xE6C8 -> GU 0xE4C0; the shadow-caster bits 0x8 / 0x200 as before, so his shadow is unchanged).
    # 0.2.21 (user, 2026-12-15: "Schatten müssen bleiben"): 0.2.20's no-cast rule is reverted, his shadow is back exactly
    # as in 0.2.19 (the black under the sand was his body seen through a hole in the floor, study-black-body-sand.md;
    # fixed in the map, great_desert 0.1.5). Asserted: his 4U meshes carry only these three words, and the converted
    # model differs from the default conversion in the drawMode words of the drawn meshes only.
    DM_4U = {0xEDD7: 0xEFDF, 0xECD3: 0xEEDB, 0xE6C8: 0xE4C0}
    dms = {x['drawMode'] for x in m4['mesh_list']}
    assert dms <= set(DM_4U) and all(mod4u2gu.gu_drawmode_4u(k) == v for k, v in DM_4U.items()), \
        sorted(hex(v) for v in dms)
    mod_bytes = mod4u2gu.convert(d4, drawmode_4u=True)
    mod_old = mod4u2gu.convert(d4)
    pa, pb = modlib.parse(mod_bytes), modlib.parse(mod_old)
    assert len(mod_bytes) == len(mod_old) and len(pa['mesh_list']) == len(pb['mesh_list'])
    diff = [i for i in range(len(mod_bytes)) if mod_bytes[i] != mod_old[i]]
    om = pa['offsets']['meshes']
    assert om == pb['offsets']['meshes'] and set(diff) <= {om + 48 * k + j for k in range(len(pa['mesh_list']))
                                                         for j in (0, 1)}, 'drawmode_4u changed more than drawMode words'
    assert all(a['drawMode'] in (0xEFDF, 0xEEDB, 0xE4C0) and b['drawMode'] == (0xE4C0 if a['drawMode'] == 0xE4C0
                                                                               else 0xEFFF)
               for a, b in zip(pa['mesh_list'], pb['mesh_list'])), 'drawmode_4u: unexpected mesh words'
    cnt = collections.Counter(a['drawMode'] for a in pa['mesh_list'])
    notes.append('model drawMode: 4U per mesh (drawmode_4u): %s, %d bytes differ from the '
                 'default conversion' % (
        ', '.join('%d x 0x%04X' % (n, k) for k, n in sorted(cnt.items())), len(diff)))
    mrl_bytes = mrl_build.build(rom, mats, tex_paths)
    assert [m[0] for m in mats] == modlib.parse(mod_bytes)['material_names'], 'MOD / MRL material lists differ'
    out += [(P + 'mod\\' + GU, T['MRL'], mrl_bytes), (P + 'mod\\' + GU, T['MOD'], mod_bytes)]
    return out, m4


def visibility_xfs(emd, donor_xfs, groups, notes):
    """XFS parts states: every one of the donor's states = 4U's spawn visibility (state word 0)"""
    rows = emdata4u.part_rows(emd)
    vis = [(g, emdata4u.row_visible(rows, g, word=0)) for g in groups]
    r, states = emdata4u.parse_xfs_states(donor_xfs)
    data, nobj = emdata4u.xfs_states([vis] * len(states))
    head = bytearray(donor_xfs[:r])
    struct.pack_into('<I', head, 8, nobj)
    notes.append('XFS: %d states, visible at spawn %s, hidden %s' % (len(states), [g for g, v in vis if v],
                                                                      [g for g, v in vis if not v]))
    return bytes(head) + data


def data_files(mod4, notes):
    """4U emd / etd -> {field: (path, type, data)}: attackdata, hitsize, bodydata, cambodydata, dtbase / dttune"""
    d4 = emdata4u.load_4u(EM4)
    ids = {i for i in range(256) if mod4['remap'][i] != 255}
    out = {26: ('enemy\\hit_data\\%s_attackdata' % GU, 0x70BB64BA, emdata4u.attackdata(d4['etd'])),
           # off2_gu (test 9, 2026-12-13, "some attacks do not hit"): 220 of his 229 attack volumes are capsules; GU
           # reads a capsule's far end at record +0x20 (0x16de2c..0x16de3c), 4U at +0x1c: copied as they were, every
           # one of them pointed the wrong way (far end = (y, z, 0)). As Monoblos / Desert Seltas (emdata4u.hitsize).
           28: ('enemy\\hit_data\\%s_hitsize' % GU, 0x5653C1B0, emdata4u.hitsize(d4['etd'], off2_gu=True)),
           30: ('enemy\\body_data\\%s_bodydata' % GU, T['BDD'], emdata4u.bodydata(d4['emd'], 8)),
           31: ('enemy\\cam_body_data\\%s_cambodydata' % GU, T['BDD'], emdata4u.bodydata(d4['emd'], 9))}
    bad = sorted({b for b in DA.hts_bones(out[28][2])} - ids - {255})
    assert not bad, 'hitsize names bones missing from the model: %s' % bad
    for k in (30, 31):
        b = out[k][2]
        n = struct.unpack_from('<I', b, 8)[0]
        bad = {struct.unpack_from('<H', b, 16 + 44 * i + o)[0] for i in range(n) for o in (0, 2)} - ids - {0xFFFF}
        assert not bad, '%s names bones missing from the model: %s' % (FIELD_KIND[k], sorted(bad))
    for k, kind, typ in ((32, 'dtbase', T['DTB']), (33, 'dttune', 0x48E8AC29)):
        pre = os.path.join(DT_DIR, '%s.bin' % kind)
        assert os.path.exists(pre), 'run build.py step dt first (%s)' % pre
        out[k] = ('enemy\\%s\\%s_%s' % ('dt_base' if k == 32 else 'dt_tune', GU, kind), typ, open(pre, 'rb').read())
    notes.append('data: %d attacks, %d hitsize groups, bodydata %d / cambodydata %d records (4U %s)' % (
        struct.unpack_from('<I', out[26][2], 8)[0], struct.unpack_from('<I', out[28][2], 8)[0],
        struct.unpack_from('<I', out[30][2], 8)[0], struct.unpack_from('<I', out[31][2], 8)[0], EM4))
    return out


def area_soil(notes):
    """RGBA area colour for the effects: the Great Desert ship area's area_color_soil (4U m06a01d-col, the SDL layout of
    the Battlequarters' m19a03d-col whose soil efl4u2gu documents, colour +0xd0; Dalamadur's area_soil)"""
    ref, d = open(SOIL_REF, 'rb').read(), open(SOIL_SRC, 'rb').read()
    assert len(d) == len(ref) and re.findall(rb'[ -~]{4,}', d) == re.findall(rb'[ -~]{4,}', ref), 'm06a01d-col layout'
    soil = bytes(round(255 * x) for x in struct.unpack_from('<4f', d, 0xd0))
    notes.append('effect area colour: Great Desert ship area soil %s' % (tuple(soil),))
    return soil


def cmd_table(S, img, notes):
    lens = img[emc.LEN_TABLE:emc.LEN_TABLE + emc.LEN_COUNT]
    g = emc.to_gu(S[(P4 + 'data\\%s_cmd' % EM4, T['EMC'])])
    ver, groups = emc.parse(g)
    n46 = sum(1 for gr in groups for s in gr for t in emc.tokens(s, lens) if t[0] == 0x46)
    groups = [[emc.em_only(s, 46, lens) for s in gr] for gr in groups] if n46 else groups
    groups, nst = stage_cases(groups, lens)
    groups, nmv = area_moves(groups, lens, notes)
    out = emc.build(groups, ver)
    notes.append('command table: %d groups, %d em-number switch tokens (op 0x46) reduced to em 46; %d op-0x2a stage '
                 'case(s) 4U %d -> GU %d (stage_cases); %d area-move token(s) (area_moves)'
                 % (len(groups), n46, nst, AI_STAGE_4U, AI_STAGE_GU, nmv))
    return out


# Area 1 -> area 2 (2026-12-10 night, test 4: idle 0/7 from 00:18:44; C unless marked). The fight timeline g0 s1 ends in
# state 0x7b, whose else body is `03 01 02` + `06 ff 00`; area 2 is never entered without them. GU's interpreter runs
# ops 0x03 and 0x06 as no-ops (op table 0x837ac -> 0x8470c, module/area4u.c), and 4U's 0x5d (in g2 s0 only) is not
# GU's either. What 4U does with them (dump/4u/mh4u.asm):
#   `03 01 Z`  op 3 kind 1 (0x9361e4 -> 0x936264): dest W+0x202 = Z, next W+0x201 = the hop toward Z (0x947658).
#   `06 ff 00` op 6 (0x9411a8): route W+0xb58 = the area's route whose head is the next area (0x916bcc(this, 8, 255));
#              found: the interpreter JUMPS into group 2 at the route step's script (0x93d584(this, 2, step +8)), the
#              target slot 0 = the step point (0x92d0d4 -> 0x93aab4) and W+0x1ee = W+0x1ef = 1 (route head < 250);
#              none: the area changes at once (0x941300 -> 0x918a30(this, 2)). em046 on stage 6 has ONE route: area 1,
#              head 2, one step = own point 0 of area 1 (3000, 0, -1000) radius 500, its script g2 s0, entry = own
#              point 0 of area 2 (-11500, 2, 52), arrival yaw 16384 (leave4u.emd_routes, asserted below).
#   `5d`       op 0x5d (second jump table 0x94fa14 entry 19 -> 0x95283c): W+0xb4f = 1, the route end may run.
#   per frame  0x927748 (from 0x94d2b8) -> 0x92792c: route target, W+0x1d9 (this machine controls it), W+0xb4f set,
#              distance in the ground plane to the step <= its radius -> 0x930264: own point (w8) of the next area into
#              W+0x198, w10 into W+0x1ac, 0x918a30(this, 0) (the area change, tail call of slot 55).
# GU has the same interpreter for everything else, so the three tokens become GU-runnable ones (Dalamadur's pattern for
# 4U op 0x46, build_dalamadur_arc.py emc_em_switch): each op becomes an empty switch block on op 0x6f with a port-only
# condition id that em092_cond answers by doing the op's job (em092_area.c, which also runs the per-frame route end);
# op 6's jump into g2 s0 becomes `14 n` with g2 s0 appended to group 1 as script n (nothing follows op 6 in its body,
# so call-and-return = 4U's jump there); its target write becomes GU's own `01 00 05 08 p` (own point p of the area,
# area_patrol below = 4U's own points). The module's route numbers are checked against 4U's here (AREA_C).
AREA_COND = {0x03: 80, 0x06: 81, 0x5d: 82}          # port-only em092_cond ids (em092.h DAH_COND_OP03 / 06 / 5D)
AREA_C = os.path.join(MON, 'module', 'em092_area.c')


def area_moves(groups, lens, notes):
    import leave4u, routes4u
    R = leave4u.emd_routes(EM4, AI_STAGE_4U)
    assert list(R) == [1] and len(R[1]) == 1, ('em046 stage-6 routes', R)
    r = R[1][0]
    assert r['head'] == 2 and r['next'] == 2 and len(r['steps']) == 1 and r['g2'] == [0], ('the area-1 route', r)
    (step_pt, radius), entry_pt = r['steps'][0], r['entry']
    emd = emdata4u.load_4u(EM4)['emd']
    pts, p = {}, routes4u._stage_list(emd, 18).get(AI_STAGE_4U)
    while p and emd[p] != 0xff:
        a, n, pad, at, n2, ext = struct.unpack_from('<BBHIII', emd, p)
        pts[a] = [struct.unpack_from('<3f', emd, at + 12 * i) for i in range(n)]
        p += 16
    want = list(pts[1][step_pt]) + [radius] + list(pts[2][entry_pt]) + [float(r['yaw'])]
    src = open(AREA_C, encoding='utf-8').read()
    m = re.search(r'k_route4u\[\] = \{([^}]*)\}', src)
    assert m, 'em092_area.c: k_route4u'
    have = [float(x.strip().rstrip('f')) for x in m.group(1).split(',') if x.strip()]
    assert have == want, ('em092_area.c k_route4u differs from 4U em046', have, want)
    hdr = open(os.path.join(MON, 'module', 'em092.h'), encoding='utf-8').read()
    for k, v in AREA_COND.items():
        assert re.search(r'#define DAH_COND_OP%02X\s+%d\b' % (k, v), hdr), ('em092.h cond id', hex(k), v)
    blk = lambda k: bytes((0x6f, 0x00, AREA_COND[k], 0x6f, 0x02, 0x6f, 0xff))
    seen = [(gi, si, t.hex()) for gi, gr in enumerate(groups) for si, s in enumerate(gr) for t in emc.tokens(s, lens)
            if t[0] in AREA_COND]
    # g0 s1 = the area-1 timeline of our quests; g0 s7 = its variant for 4U spawn byte 3 == 1 (cond 4 == 3, never on the
    # six quests, em092_cond case 4), the same pair at its end: both converted alike
    assert seen == [(0, 1, '030102'), (0, 1, '06ff00'), (0, 7, '030102'), (0, 7, '06ff00'), (2, 0, '5d')], \
        ('4U area-move tokens', seen)
    n_new = len(groups[1])
    out = [list(gr) for gr in groups]
    for si in (1, 7):
        b = bytearray()
        for t in emc.tokens(groups[0][si], lens):
            if t[0] == 0x03: t = blk(0x03)
            elif t[0] == 0x06: t = blk(0x06) + bytes((0x01, 0x00, 0x05, 0x08, step_pt, 0x14, n_new))
            b += t
        assert b''.join(emc.tokens(bytes(b), lens)) == bytes(b)
        out[0][si] = bytes(b)
    g2 = b''.join(blk(0x5d) if t[0] == 0x5d else t for t in emc.tokens(groups[2][0], lens))
    assert b''.join(emc.tokens(g2, lens)) == g2
    out[1].append(g2)
    notes.append('area moves: g0 s1 / s7 `03 01 02` / `06 ff 00` and g2 s0 `5d` -> op-0x6f blocks with conditions %s, '
                 'route target `01 00 05 08 %d` + `14 %d` (g2 s0 appended as g1 s%d); route area 1 own point %d '
                 '(r %g) -> area 2 own point %d, yaw %d (em092_area.c k_route4u checked)'
                 % (sorted(AREA_COND.values()), step_pt, n_new, n_new, step_pt, radius, entry_pt, r['yaw']))
    return out, len(seen)


# Stage cases (test 2, 2026-12-10): g0 s0, the root of the think, is `2a 00 / 2a 01 06 / <area switch> / 2a 02 /
# 00 00 07 / 2a ff` (C, the table above): op 0x2a = the stage switch, its value = vt slot 39 (GU 0x6bbdc: ldrb this +
# 0x1053, C). 4U runs the case on its stage 6; on the Great Desert alias GU's stage byte stays the host's 26 (the
# alias keeps the host stage, module/stage_alias.c; log 2026-12-10 19:16: action 0/7 for the whole quest = the else
# body `00 00 07`), so the case never ran. The table's only op-0x2a token (all groups, C) is case 6; it becomes the
# host's 26, the number GU's code hands op 0x2a there (C). Every Dah'ren quest runs on the alias (allocations.toml
# stage_alias, no stage_alias_quests), so 26 is always the Great Desert for this table. No GU AI table has a 4U-stage-6
# number (GU dropped the map; all GU cmd tables scanned 2026-12-10, C), so no core ai_stage_maps entry is used.
AI_STAGE_4U, AI_STAGE_GU = 6, 26


def stage_cases(groups, lens):
    out, n = [], 0
    for gr in groups:
        new = []
        for s in gr:
            b = bytearray()
            for t in emc.tokens(s, lens):
                if t[0] == 0x2a and len(t) == 3 and t[1] == 0x01:
                    assert t[2] == AI_STAGE_4U, ('op 0x2a case', t.hex())
                    t = bytes((0x2a, 0x01, AI_STAGE_GU)); n += 1
                b += t
            assert len(b) == len(s)
            new.append(bytes(b))
        out.append(new)
    assert n == 1, ('op 0x2a cases', n)
    return out, n


# area_patrol (test 2, 2026-12-10): the donor's file is Lao-Shan Lung's Fortress points (map 26, key 127: area 1 19,
# area 2 9 points). Dah'ren's think targets its own points by number (`01 00 05 08 n`: area 1 up to 66, area 2 up to
# 3, C in this table), which GU resolves through these records (mMapNo = vt slot 39 = 26 on the alias, mAreaNo, mIndex
# 127; GU 0xb3d5c -> 0x69e664, C) and 4U through emd word 18 (C, routes4u layout). So the map-26 records become 4U
# em046's stage-6 own points: area 1 67, area 2 4 (positions C). em046's stage-6 entries carry no extras list (n2 = 0,
# no radius): the arrival radius stays GU's template 100 of the donor's points (G), the other fields GU's (asserted
# equal in every point: move 1, act 0, flag 0).
def patrol_file(donor, notes):
    import copy, routes4u, xfs
    f2i = lambda v: struct.unpack('<I', struct.pack('<f', v))[0]
    emd = emdata4u.load_4u(EM4)['emd']
    pts, p = {}, routes4u._stage_list(emd, 18).get(AI_STAGE_4U)
    while p and emd[p] != 0xff:
        a, n, pad, at, n2, ext = struct.unpack_from('<BBHIII', emd, p)
        assert pad == 0 and n2 in (0, n), ('emd word 18', a, n, n2)
        pts[a] = [struct.unpack_from('<3f', emd, at + 12 * i) for i in range(n)]
        p += 16
    assert sorted(pts) == [1, 2] and len(pts[1]) > 66 and len(pts[2]) > 3, {a: len(v) for a, v in pts.items()}
    root = xfs.parse(donor)
    arr = root['RouteFindDataResource']['mpArray']
    arr = arr if isinstance(arr, list) else [arr]
    plist = lambda o: o['mAreaDataArray']['mpArray'] if isinstance(o['mAreaDataArray']['mpArray'], list) else \
        [o['mAreaDataArray']['mpArray']]
    mine = [o for o in arr if o['mMapNo'] == AI_STAGE_GU]
    assert sorted(o['mAreaNo'] for o in mine) == [1, 2] and {o['mIndex'] for o in mine} == {127}, 'donor records'
    every = [q for o in mine for q in plist(o)]
    assert {(q['mMoveNo'], q['mActNo'], q['mFlag'], q['mRadius'], q['mPointPos'] >> 96) for q in every} == \
        {(1, 0, 0, f2i(100.0), 0)}, 'donor point fields'
    for o in mine:
        tpl = plist(o)[0]
        o['mAreaDataArray']['mpArray'] = [dict(copy.deepcopy(tpl), mPointPos=sum(
            f2i(v) << (32 * k) for k, v in enumerate((x, y, z, 0.0)))) for x, y, z in pts[o['mAreaNo']]]
    out = xfs.build(donor, root)
    assert xfs.build(out, xfs.parse(out)) == out
    notes.append('area_patrol: map %d records = 4U em046 stage-%d own points (area 1 %d, area 2 %d), radius 100 GU'
                 % (AI_STAGE_GU, AI_STAGE_4U, len(pts[1]), len(pts[2])))
    return out


# Effects its class code posts (2026-12-10), PEL records appended to list 1 (and so to list 2, list2=None) under ids the
# module names (em092_shell.h DAH_EFX_*): only em046's own EFLs, at the 4U request's element mask; scale 1.0 as 4U's
# requests. 'follow' = on the unit (PEL_TAIL_PREV, the code stops it), 'world' = at a point the code computes
# (PEL_TAIL_WORLD), 'once' = on the monster, plays once (no stop in 4U's code). (id, EFL, mask, how, joint), C per
# record from the module comments: em092_shell012.c (0xc61058 / 0xc62588), em092_shell020.c (0xc740e8 / 0xc7435c),
# em092_act7b.c (7.21: 0x82e390 / 0x82e460).
# Element mask (C, 2026-12-10 correction): 4U's request word +0x10 (0xc07528 passes it to 0xafd76c -> effect +0x1c8,
# the element selection); the word +0xc is a FLAGS word (0xc08654: 0x100 = post outside the player's area; 0xc0b714:
# bits 1 / 2 / 4 ...). The landing (0xc74000: +0x10 = -1, +0xc = 0x2101) and the break (0xc7426c..0xc74278: +0x10 =
# -1, +0xc = -1, the post's own argument r2 = 0x100) post every element: 4602..4604 had 0x2101 / 0x100 as their mask
# until this correction.
CODE_FX = [(4600, 'em046_005', -1, 'follow', -1),     # thrown rock's flight, on the uShell012 sub 2 shell
           (4601, 'em046_006', -1, 'world', -1),      # thrown rock's impact, at the point
           (4602, 'em046_010', -1, 'follow', -1),     # back rock (uShell020) landing, on the shell
           (4603, 'em046_033', -1, 'follow', -1),     # the same in area 2 off info byte +9 == 1
           (4604, 'em046_012', -1, 'world', -1),      # back rock broken, at its position, turned by its yaw
           (4605, 'em046_001', -1, 'once', -1),       # 7.21 frame 200 on the monster (joint 255, id 27 -> (55, 1))
           (4606, 'em046_021', -1, 'once', 4),        # 7.21 frame 1480 on joint 4 (element 17)
           (4607, 'em046_000', -1, 'world', -1),      # uEffect002 26 -> (55, 0): the 7.21 sand jet, moved by the module
           (4608, 'em046_002', -1, 'world', -1),      # uEffect002 32 -> (55, 2): the same (em092_shell016.c)
           (4625, 'em046_015', -1, 'world', -1),      # effect controller kind 5 (0x32402c): (55, 12) on joint 0
                                                      # while surfaced, its y = his ground height (request flag 0x20
                                                      # -> 0xc49ae8, C): moved by em092_slots.c sand_fx (test 4)
           (4626, 'em046_007', -1, 'world', -1)]      # 0x949a74 brace sever: (55, 7) at the record's point
                                                      # (em092_slots.c sever_fx)
# Code posts of files that are not em046's (2026-12-10):
# - 4609 the Hunting Gong's ring (module em092_gong.c, DAH_EFX_GONG_RING): 4U uShell022 kind 1 (0xc76304) posts
#   group 99 file 0 = table 0xef895c[99] -> 0xef7e7c[0] = effect\efl\st\m06com\m06com_000 (C) every 6 units, request
#   +0x10 = -1 (all elements), +0xc = 0x100 (flags), at the gong point (world). The EFL is the Great Desert's own 4U
#   stage file (4U m06.arc, dump/4u/m06_unpacked/m06): converted here from the map's 4U arc (efl4u2gu stage_unpacked)
#   because a PEL record only finds an EFL loaded with its own arc (the Battlequarters' stage EFLs ride in Gogmazios'
#   arc the same way); the map package ships no PEL of its own that code could post.
# - 4610 + i the climb arrows (module em092_slots.c k_arrow[i], DAH_EFX_ARROW): 4U slot 39 0x82b6fc posts uEffect002
#   28 three times (0xc0a9d4(mgr, 28, area, this, s0 1.75, .., mask 4), C) = table 0xfd0b94[28] = (0, 2) =
#   effect\efl\cm\cm000\cm000_002 (4U common file, C), placed by 0x835594 at a joint + offset per state. GU has no
#   climb-arrow effect of its own (no GU monster has a climbable back): 4U's file, as Dalamadur's port ships it
#   (build_dalamadur_arc.py 2800..2802: element mask 4 -> k 2, the 4U scale as is). One follow record per (joint,
#   offset) of k_arrow, asserted against the module's table.
# - 4627..4631 the hunter's sand dust of the rope pull-back and the deck fall (module em092_dust.c, DAH_EFX_DUST_*;
#   2026-12-14 night, user: "the dust at the pull is dark, in 4U it is pale sand"). 4U posts them from the hunter's own
#   MEF effect\mef\pl\pl_qe (records 6 = qe007_000, 5 = cm007_002, 53 = qe007_005 at rot (0, 180, 0), offset (0, 0, 40),
#   scale 1.2, slot mode 2 every 26; deck fall 7 = qe007_000 at scale 1.6, 11 = qe007_005; joint 0, flags 0x206 =
#   on the ground under the joint, body rotation; C, read from 4U's core arcs, asserted in hunter_dust()). GU's
#   hunter PSL can only name the hunter's own PELs (GU 0x2ae6b0: kind 1 -> hunter +0x1358, 2 -> +0x3304, 5 ->
#   +0x330c, C), so they ride in Dah'ren's arc and the module posts them at the hunter (world records: position,
#   rotation and scale come with the request, so the record keeps 0 / 0 / 1). Area colour = this arc's soil (the
#   ship area's m06a01d-col = 4U's). 0.2.20: at 1x (4U colour x soil, the project's dust rule), no Intensity bake any
#   more: the 0.2.19 bake (intensity_only) drew them too bright, GU's particle path brightens on top of it (C, pixels;
#   the same finding as Nerscylla / Desert Seltas / Berserk DUST_1X; study-black-spots-shadow.md section 3).
HUNTER_DUST = [(4627, 'effect\\efl\\qe\\qe007\\qe007_000', 6), (4628, 'effect\\efl\\cm\\cm007\\cm007_002', 5),
               (4629, 'effect\\efl\\qe\\qe007\\qe007_005', 53), (4630, 'effect\\efl\\qe\\qe007\\qe007_000', 7),
               (4631, 'effect\\efl\\qe\\qe007\\qe007_005', 11)]
PL_MEF = 'effect\\mef\\pl\\pl_qe'
# 4U pl_qe records as read (C): id -> (list kind 0 = cm / 1 = qe, group, file, joint, flags, pos, rot, scale, slot, iv)
HUNTER_MEF = {6: (1, 7, 0, 0, 0x206, (0.0, 0.0, 0.0), (0.0, 0.0, 0.0), 1.0, 0, 0.0),
              5: (0, 7, 2, 0, 0x206, (0.0, 0.0, 0.0), (0.0, 0.0, 0.0), 1.0, 0, 0.0),
              53: (1, 7, 5, 0, 0x100206, (0.0, 0.0, 40.0), (0.0, 180.0, 0.0), 1.2, 2, 26.0),
              7: (1, 7, 0, 0, 0x206, (0.0, 0.0, 0.0), (0.0, 0.0, 0.0), 1.6, 0, 0.0),
              11: (1, 7, 5, 0, 0x206, (0.0, 0.0, 0.0), (0.0, 0.0, 0.0), 1.0, 0, 0.0)}


def hunter_dust(S):
    """the extra records of HUNTER_DUST, after asserting 4U's pl_qe records and the module's table (em092_dust.c)"""
    recs = {r['id']: r for r in efl4u2gu.mef_records(S[(PL_MEF, efl4u2gu.T['MEF'])])}
    src = open(os.path.join(MON, 'module', 'em092_dust.c'), encoding='utf-8').read()
    hdr = open(os.path.join(MON, 'module', 'em092_shell.h'), encoding='utf-8').read()
    out = []
    for rid, path, mef in HUNTER_DUST:
        r, (kind, grp, fil, joint, flags, pos, rot, scl, slot, iv) = recs[mef], HUNTER_MEF[mef]
        got = (r['kind'], r['grp'], r['file'], r['joint'], r['flags'], r['pos'], r['rot'], round(r['scl'][0], 4),
               r['slot'], r['interval'])
        assert got == (kind, grp, fil, joint, flags, pos, rot, scl, slot, iv), ('4U pl_qe record', mef, got)
        assert r['scl'][0] == r['scl'][1] == r['scl'][2], r
        fam = ('effect\\efl\\qe\\qe%03d\\qe%03d_%03d' if kind else 'effect\\efl\\cm\\cm%03d\\cm%03d_%03d') % (grp, grp, fil)
        assert fam == path and (path, efl4u2gu.T['EFL']) in S, (mef, fam, path)
        assert re.search(r'\{%d, %du, ' % (mef, rid), src), ('em092_dust.c k_dust has no row for MEF %d -> %d' % (mef, rid))
        assert re.search(r'#define DAH_EFX_DUST_%d\s+%du' % (mef, rid), hdr), ('em092_shell.h DAH_EFX_DUST_%d' % mef)
        out.append((path, dict(id=rid, joint=-1, k=-1, pos=(0.0, 0.0, 0.0), rot=(0.0, 0.0, 0.0), scl=(1.0, 1.0, 1.0),
                               flags=0, follow=False, world=True)))
    return out


GONG_RING = (4609, 'effect\\efl\\st\\m06com\\m06com_000')
ARROW_EFL, ARROW_BASE, ARROW_SCALE, ARROW_K = 'effect\\efl\\cm\\cm000\\cm000_002', 4610, 1.75, 2
STAGE_4U = 'm06_unpacked/m06'                         # efl4u2gu stage_unpacked: the Great Desert's 4U stage arc
# uShell020's model (module em092_shell020.c, its 4U effect-model object 0xc0a360 {group 55, model 0} = table
# 0xef8c4c -> effect\base\em\em046\em046_missle, C): no EFL names it (checked: none of em046's EFLs), so it is converted
# on its own with a stage material ('model_renderer': a code-made uBaseModel drawn by GU's model renderer, Gogmazios'
# tar-coat lesson: an effect material there crashed Ryujinx's Vulkan renderer; its textures come with it)
MISSLE = 'effect\\base\\em\\em046\\em046_missle'


def arrow_table():
    """the module's k_arrow rows (em092_slots.c): [(handle, joint, x, y, z)]"""
    src = open(os.path.join(MON, 'module', 'em092_slots.c'), encoding='utf-8').read()
    body = re.search(r'k_arrow\[\] = \{(.*?)\};', src, re.S).group(1)
    rows = [tuple(int(v) for v in r) for r in re.findall(r'\{(-?\d+), (-?\d+), (-?\d+), (-?\d+), (-?\d+)\}', body)]
    assert len(rows) == 15, rows
    hdr = open(os.path.join(MON, 'module', 'em092_shell.h'), encoding='utf-8').read()
    assert re.search(r'#define DAH_EFX_ARROW\s+%du' % ARROW_BASE, hdr), 'em092_shell.h DAH_EFX_ARROW != %d' % ARROW_BASE
    assert re.search(r'#define DAH_EFX_GONG_RING\s+%du' % GONG_RING[0], hdr), 'em092_shell.h DAH_EFX_GONG_RING'
    return rows


def effects(soil, notes):
    """its 4U effects (tools/efl4u2gu.py effect_set): MEF em046_0 = PEL list 1; MEF slot mode 1 -> PEL end mode 1
    (DA.pel_slot_end). No class code posts in a MEF (no MEF _1 in 4U em046.arc, C): the own class's code posts are the
    CODE_FX records above (2026-12-10; uEffect002 26 / 32 = table 0xfd0b94 (55, 0) / (55, 2) = em046_000 / _002, C),
    the gong ring (4U m06's m06com_000), the climb arrows (4U common cm000_002) and uShell020's model em046_missle."""
    S = efl4u2gu.sources(SRC, [])
    mef_path = 'effect\\mef\\em\\%s_0' % EM4
    assert ('effect\\mef\\em\\%s_1' % EM4, T['MEF']) not in S, 'a MEF _1 appeared: convert it'
    groups = {46: 'effect\\efl\\em\\em046\\em046_%03d', 13: 'effect\\efl\\qe\\qe013\\qe013_%03d'}
    mef = efl4u2gu.mef_records(S[(mef_path, T['MEF'])])
    assert {r['grp'] for r in mef} <= set(groups), sorted({r['grp'] for r in mef})
    pel = 'effect\\pel\\em\\%su' % GU
    psl = 'effect\\psl\\enemy\\em092\\%s\\mot\\%s_%%d' % (GU, GU)
    extra = []
    for rid, name, mask, how, joint in CODE_FX:
        path = 'effect\\efl\\em\\em046\\' + name
        assert (path, efl4u2gu.T['EFL']) in S and rid not in {r['id'] for r in mef}, (rid, path)
        extra.append((path, dict(id=rid, joint=joint, k=-1, pos=(0.0, 0.0, 0.0), rot=(0.0, 0.0, 0.0), scl=(1.0, 1.0, 1.0),
                                 flags=0, mask=mask, follow=how != 'world', world=how == 'world', once=how == 'once')))
    S2 = efl4u2gu.sources(SRC, [STAGE_4U])
    assert (GONG_RING[1], efl4u2gu.T['EFL']) in S2 and (ARROW_EFL, efl4u2gu.T['EFL']) in S2, 'gong ring / arrow EFL'
    extra.append((GONG_RING[1], dict(id=GONG_RING[0], joint=-1, k=-1, pos=(0.0, 0.0, 0.0), rot=(0.0, 0.0, 0.0),
                                     scl=(1.0, 1.0, 1.0), flags=0, follow=False, world=True)))
    extra += hunter_dust(S2)
    for i, (_, joint, x, y, z) in enumerate(arrow_table()):
        extra.append((ARROW_EFL, dict(id=ARROW_BASE + i, joint=joint, k=ARROW_K, pos=(float(x), float(y), float(z)),
                                      rot=(0.0, 0.0, 0.0), scl=(ARROW_SCALE,) * 3, flags=0, follow=True)))
    assert (MISSLE, T['MOD']) in S and (MISSLE, T['MRL']) in S, MISSLE
    src20 = open(os.path.join(MON, 'module', 'em092_shell020.c'), encoding='utf-8').read()
    assert '#define MISSLE_HASH    0x%08xu' % DA.phash(MISSLE) in src20, 'em092_shell020.c MISSLE_HASH != phash(MISSLE)'
    spec = dict(arc=SRC, stage_unpacked=[STAGE_4U], mef=mef_path, em_efl='effect\\efl\\em\\em046\\', groups=groups,
                extra=extra, lmts=[(P4 + 'mot\\%s_%d' % (EM4, b), psl % b) for b in BANKS], pel=pel, soil=soil,
                list2=None, model_renderer=[MISSLE],     # not in 'models': the effect converter can't read
                                                         # its vertex format 0x6180300a (the stage converter can)
                # 0.2.18: ef_em046's colourless BSSolid meshes (groups 2-6, 11-13: the thrown rock, its landing
                # shards, the brace / back rocks) at fill 127 = 1.0: GU's effect material doubles the vertex colour,
                # so the default 255 drew them at 2x 4U's unit colour = white (study-dahren-shards.md, C). Per model:
                # qe000_001 (the I1 dark chunks) and the sand / dust (particles, blend meshes) stay as they are
                solid_fills={'effect\\base\\em\\em046\\ef_em046': (127, 127, 127, 255)})
    log = []
    out = efl4u2gu.effect_set(spec, log)
    notes.append('effects: %d entries (tools/efl4u2gu.py effect_set), %d MEF records' % (len(out), len(mef)))
    notes.extend('  ' + l for l in log if not l.startswith('EFL '))
    assert all(r['slot'] in (0, 1) for r in mef), 'MEF slot mode 2 (repeat interval): not mapped'
    out[(pel, efl4u2gu.T['PEL'])], ids = DA.pel_slot_end(out[(pel, efl4u2gu.T['PEL'])],
                                                         {r['id'] for r in mef if r['slot'] == 1})
    notes.append('PEL list 1: end mode 1 on the %d records of MEF slot mode 1: %s' % (len(ids), ' '.join(map(str, ids))))
    fields = {17: (pel, efl4u2gu.T['PEL'])}
    fields.update({18 + b: (psl % b, efl4u2gu.T['PSL']) for b in BANKS})
    return [(p, t, d) for (p, t), d in out.items()], fields


def sound(rom, notes):
    """4U sound call, waves, bank, request (tools/snd4u2gu.py monster_entries)"""
    spec = dict(name=EM4, src=SRC, p4_wave='sound\\se\\em\\%s\\wave\\' % EM4, pg_wave='sound\\se\\em\\%s\\wav\\' % GU,
                p4_bank='sound\\se\\em\\%s\\snd_%s' % (EM4, EM4), pg_bank='sound\\se\\em\\%s\\snd_%s' % (GU, GU),
                p4_call='sound\\call\\em\\%s' % EM4, pg_call='sound\\call\\em\\%s' % GU,
                donor_arc='/nativeNX/arc/enemy/%s.arc' % DONOR, donor_name='GU Lao-Shan Lung', donor_extra=False)
    log = []
    out = snd4u2gu.monster_entries(spec, rom=rom, log=log)
    snd4u2gu.verify(out, spec)
    notes.extend(log)
    return out, {12: (spec['pg_call'], snd4u2gu.TG['CALL']), 13: (spec['pg_bank'], snd4u2gu.TG['REQ'])}


def walk(emd, notes):
    """[(name, (path, type), data)] walk collision files + {set: {joint: name}}: one SBC per distinct (joint, strips)"""
    walk4u2gu.ATTR.setdefault(EM4, WALK_ATTR)
    assert walk4u2gu.ATTR[EM4] == WALK_ATTR and list(walk4u2gu.ATTR.values()).count(WALK_ATTR) == 1, walk4u2gu.ATTR
    sets = walk4u2gu.walk_sets(emd)
    variants, set_map = {}, {}
    for i, s in enumerate(sets):
        per = {}
        for j, v in s:
            per.setdefault(j, []).append(v)
        set_map[i] = {}
        for j, strips in per.items():
            key = b''.join(v.tobytes() for v in strips) + struct.pack('<%dI' % len(strips), *[len(v) for v in strips])
            vs = variants.setdefault(j, [])
            if key not in [k for k, _ in vs]: vs.append((key, strips))
            set_map[i][j] = 'walk_b%03d_%d' % (j, [k for k, _ in vs].index(key))
    out = []
    for j in sorted(variants):
        for n, (_, strips) in enumerate(variants[j]):
            d, info = walk4u2gu.convert_joint(EM4, strips)
            name = 'walk_b%03d_%d' % (j, n)
            out.append((name, ('collision\\%s_g%03d_%d' % (GU, j, n), T_SBC), d))
    notes.append('walk collision: %d sets, %d files (joints %s), attribute 0x%x' % (len(sets), len(out),
                                                                                   sorted(variants), WALK_ATTR))
    return out, set_map


# Dah'ren's shell family (module em092_shell.h): shell\em\em092_00_shell00\em092_00_00 = a copy of Kushala's family
# 00 (em024_00.arc, 108 files) as Dalamadur's build_dalamadur_arc.py shell_family: only the def names the other files
# (same-length path rename); HDS / HTS from the 4U inline records of the shells Dah'ren posts (C, module
# em092_shell*.c). The def's file ID = the extra 'shell00' (appended after the walk files) = module DAH_SHELL_FILE.
SHELL_SRC = 'shell\\em\\em024_00_shell00\\em024_00_00'
SHELL_DST = 'shell\\em\\em092_00_shell00\\em092_00_00'
SHELL_FILE_ID = 0x10f3b          # module em092_shell.h DAH_SHELL_FILE
# HDS entries in the module's order (em092_shell.h DAH_HDS_*): (4U records, volume table, record)
SHELL_HDS = [
    (0x1028958, 0x1028904, 2),   # uShell012 sub 2 (0x10290b0[2])
    (0x1025bc8, 0x1025b58, 9),   # uShell005 sub 9
    (0x102b3d0, 0x102b370, 5),   # uShell016 sub 5 (0x102bad8[5])
    (0x102b3d0, 0x102b370, 6),   # uShell016 sub 6 (0x102bad8[6])
    (0x102c5e0, 0x102c528, 1),   # uShell020 init
    (0x102c5e0, 0x102c528, 0),   # uShell020 launch (record = kind 0)
]
# uShell020's hurt volume (2026-12-10; module em092_shell020.c): 4U 0xbdc1f8(this+0x200, record, 2, this, 0) at init
# (0xc736e4: record 0x102c52c, capsule r 240 on the shell's own matrix) and the record swap at the launch (0xc743a4:
# +0x23c = 0x102c584, r 200), C. GU's twin: the shell base 0x4a2240(this, bodydata i, flag) with the def's bodydata
# slot i (0x48aab0: def +0xc4 + 4i, C; Berserk's blast shell uses it the same way). Kushala's family has 8 empty slots:
# slot 0 / 1 = these two records as GU BDD files (tools/emdata4u.bodydata's layout: the 44-B 4U record + GU's
# terminator), inserted before the def.
SHELL_BDD = [0x102c52c, 0x102c584]


def def_bodydata(d):
    """the def with bodydata slots 0..len(SHELL_BDD)-1 named: the slot array follows the hitsize reference (u32 count 8,
    then `02 'null' NUL NUL` per empty slot; a filled one is `02 'rBodyData' NUL path NUL`); the root object (u16 class
    1, u16 0, u32 size to the file end) grows (Berserk's def_bodydata2)"""
    hs, null = b'_hitsize\x00', b'\x02null\x00\x00'
    assert d.count(hs) == 1, 'hitsize reference'
    j = d.find(hs) + len(hs)
    assert d[j:j + 4] == struct.pack('<I', 8) and d[j + 4:j + 4 + 8 * len(null)] == null * 8, 'bodydata slots not empty'
    root = [r for r in range(16, 0x400) if struct.unpack_from('<HHI', d, r) == (1, 0, len(d) - r - 4)]
    assert len(root) == 1, root
    refs = b''.join(b'\x02rBodyData\x00' + (SHELL_DST + '_%02d_bodydata' % k).encode('ascii') + b'\x00'
                    for k in range(len(SHELL_BDD)))
    d = bytearray(d[:j + 4] + refs + d[j + 4 + len(SHELL_BDD) * len(null):])
    struct.pack_into('<I', d, root[0] + 4, len(d) - root[0] - 4)
    return bytes(d)


def shell_bdd(code, base):
    """[(path, type, data)] of uShell020's bodydata files and a note"""
    out, desc = [], []
    for k, a in enumerate(SHELL_BDD):
        r4 = code[a - base:a - base + 44]
        assert struct.unpack_from('<HHH', r4, 0) == (255, 0, 1), r4.hex()       # one capsule on bone 255 (own matrix)
        assert struct.unpack_from('<H', code, a - base + 44)[0] == 0xFFFF, hex(a)  # a single record
        d = struct.pack('<4sIII', b'BDD\0', 0x20110219, 1, 0) + r4 + struct.pack('<HH', 0xFFFF, 0xFFFF) + bytes(40)
        out.append((SHELL_DST + '_%02d_bodydata' % k, T_BDD, d))
        desc.append('bodydata %02d = 4U %s (capsule r %g)' % (k, hex(a), struct.unpack_from('<f', r4, 16)[0]))
    return out, desc


def shell_family(rom):
    """[(path, type, data)] of Dah'ren's family in Kushala's order, + a note; HDS / HTS by Dalamadur's rules (its
    shell_hds / shell_hts: 4U 40-B records -> GU 56-B HDS, one HTS group per distinct 4U volume)."""
    code = DA.code4u()
    base = DA.CODE_4U_BASE
    order = []
    for rec_base, vol_base, idx in SHELL_HDS:
        key = (vol_base, code[rec_base + 40 * idx - base + 0x19])
        if key not in order: order.append(key)
    group = {k: i for i, k in enumerate(order)}

    def hds(template):
        assert template[:4] == b'HDS\0'
        recs = []
        for rec_base, vol_base, idx in SHELL_HDS:
            o = rec_base + 40 * idx - base
            r4 = code[o:o + 40]
            assert not any(r4[0x24:0x28]), r4.hex()
            r = bytearray(56)
            r[0:0x24] = r4[0:0x24]
            r[0x12] = r4[0x12] & 3
            r[0x1c] = r4[0x1c] if r4[0x1c] in DA.GU_HDS_1C else 6
            struct.pack_into('<f', r, 0x28, 1.0)
            r[0x2c] = r4[0x12] >> 2
            r[0x19] = group[(vol_base, r4[0x19])]
            recs.append(bytes(r))
        ver = struct.unpack_from('<I', template, 4)[0]
        return struct.pack('<4sIII', b'HDS\0', ver, len(recs), 0) + b''.join(recs)

    def hts(template):
        assert template[:4] == b'HTS\0'
        rec0 = template[struct.unpack_from('<I', template, 0x14)[0]:][:48]
        groups = []
        for vol_base, v in order:
            p = struct.unpack_from('<I', code, vol_base + 4 * v - base)[0] - base
            recs = []
            while struct.unpack_from('<H', code, p)[0] != 0xFFFF:
                r4 = code[p:p + 40]
                assert not any(r4[0x0a:0x0c]), r4.hex()
                r = bytearray(48)
                r[0:40] = r4
                r[0x0a:0x0c] = rec0[0x0a:0x0c]
                recs.append(bytes(r))
                p += 40
            assert recs, (hex(vol_base), v)
            groups.append(recs)
        head = bytearray(template[:16])
        struct.pack_into('<I', head, 8, len(groups))
        data_off, table, data = 16 + 8 * len(groups), b'', b''
        for recs in groups:
            table += struct.pack('<II', len(recs), data_off + len(data))
            data += b''.join(recs)
        return bytes(head) + table + data

    _, kents = arcpack.read(rom.read('/nativeNX/arc/enemy/em024_00.arc'))
    out = []
    bdd, bdd_desc = shell_bdd(code, base)
    for p, t, d in kents:
        if not p.startswith(SHELL_SRC): continue
        np_ = SHELL_DST + p[len(SHELL_SRC):]
        assert t != T_BDD, p                                          # Kushala's family has no bodydata
        if t == DA.T_SHELL:
            n = d.count(SHELL_SRC.encode())
            d = d.replace(SHELL_SRC.encode(), SHELL_DST.encode())
            assert n == 107 and b'em024_00_shell00' not in d, n      # 26 x 4 params + cmn + HDS + HTS
            d = def_bodydata(d)
            out += bdd                                               # the files it names, before it
        elif t == DA.T_HDS:
            d = hds(d)
        elif t == DA.T_HTS:
            d = hts(d)
        out.append((np_, t, d))
    assert sum(t == DA.T_SHELL for _, t, _ in out) == 1 and len(out) == 108 + len(SHELL_BDD), len(out)
    return out, 'shell family %s: %d files from %s; HDS %d entries, HTS %d groups (4U volumes %s); %s' % (
        SHELL_DST, len(out), SHELL_SRC, len(SHELL_HDS), len(order), ', '.join('0x%x[%d]' % k for k in order),
        '; '.join(bdd_desc))


def main():
    img = open(paths.GU_MAIN, 'rb').read()
    rom = RomFS(paths.GU_ROMFS)
    _, dents = arcpack.read(rom.read('/nativeNX/arc/enemy/%s.arc' % DONOR))
    D = {(p, t): d for p, t, d in dents}
    dhash = {(DA.phash(p), t): (p, t) for p, t, _ in dents}
    dman = DA.manifest_of(img, DONOR_INDEX)
    assert {k: v for k, v in enumerate(dman) if v < -1} == SPECIAL, 'donor special fields'
    dfield = {k: (fid,) + dhash[DA.fileid_entry(img, fid)] for k, fid in enumerate(dman) if fid >= 0}
    a = alloc.monster(NAME)
    assert a['donor_index'] == DONOR_INDEX and a['em_id'] == 0x5c
    notes, own, ext, extras = [], {}, [], []
    S = src_arc()
    exe4 = hagi4u.exe()
    hg = hagi_em092.files(exe4, items_em092.materials(rom, exe4).gu_item)
    for k in HAGI:
        _, path, typ = dfield[k]
        own[k] = (path.replace(DONOR, GU), typ); ext.append(own[k] + (hg[k],))
        assert own[k][0] != path, path
    notes.append('carves: tools/hagi_em092.py (fields 46-50)')
    ents, mod4 = model(S, rom, notes)
    ext += ents
    own[0] = (P + 'mod\\' + GU, T['MOD'])
    for b in BANKS:
        own[4 + b] = (P + 'mot\\%s_%d' % (GU, b), T['LMT'])
        ext.append(own[4 + b] + (S[(P4 + 'mot\\%s_%d' % (EM4, b), T['LMT'])],))
    cam = [k for k in S if k[1] == T['LCM']]
    assert len(cam) == 1, cam
    own[11] = (P + 'mot\\%s_cam' % GU, T['LCM']); ext.append(own[11] + (lcm4u2gu.convert(S[cam[0]]),))
    own[37] = ('enemy\\cmd_tbl\\%s_cmdtbl' % GU, T['EMC']); ext.append(own[37] + (cmd_table(S, img, notes),))
    fx, fxf = effects(area_soil(notes), notes)
    ext += fx; own.update(fxf)
    snd, sndf = sound(rom, notes)
    ext += snd; own.update(sndf)
    groups = sorted({x['group'] for x in mod4['mesh_list']})
    emd = emdata4u.load_4u(EM4)['emd']
    own[3] = (P + 'mod\\' + GU, T['XFS'])
    ext.append(own[3] + (visibility_xfs(emd, D[dfield[3][1:]], groups, notes),))
    for k, (path, typ, d) in data_files(mod4, notes).items():
        own[k] = (path, typ); ext.append((path, typ, d))
    for k in RENAMED:
        _, path, typ = dfield[k]
        new = path.replace(DONOR, GU)
        assert new != path, path
        if 'area_patrol' in path:
            own[k] = (new, typ); ext.append((new, typ, patrol_file(D[(path, typ)], notes)))
            continue
        own[k] = (new, typ); ext.append((new, typ, D[(path, typ)]))
        notes.append('field %d: placeholder %s (donor %s, renamed)' % (k, path, DONOR))
    if os.path.exists(STQR_FILE):
        extras.append(('bgm_stqr', (BGM_STQR, T_STQR), open(STQR_FILE, 'rb').read()))
    else:
        notes.append('no %s yet (tools/bgm_em092.py): no theme' % STQR_FILE)
    wfiles, set_map = walk(emd, notes)
    extras += wfiles
    fam, fam_note = shell_family(rom)               # appended after the walk files: earlier extra IDs stay
    sdef = [x for x in fam if x[1] == DA.T_SHELL][0]
    extras.append(('shell00', (sdef[0], sdef[1]), sdef[2]))
    ext += [x for x in fam if x[1] != DA.T_SHELL]
    notes.append(fam_note)
    data = {}
    for path, typ, d in ext + [x[1] + (x[2],) for x in extras]:
        assert data.get((path, typ), d) == d, 'two different files at %s' % path
        data[(path, typ)] = d

    # ---- manifest: own fields in OWN_ORDER, then the extras; the donor's kept files and special values
    base, last = a['file_ids']
    manifest, src_of, new_files, extra_ids = [-1] * 51, {}, [], {}
    assert set(own) <= set(OWN_ORDER), sorted(set(own) - set(OWN_ORDER))
    for k in [k for k in OWN_ORDER if k in own]:
        fid = base + len(new_files)
        new_files.append((fid,) + own[k]); manifest[k] = fid; src_of[k] = 'own'
    for name, key, _ in extras:
        fid = base + len(new_files)
        new_files.append((fid,) + key); extra_ids[name] = fid
    assert base + len(new_files) - 1 <= last, 'file IDs past the range: widen file_ids (%d files)' % len(new_files)
    assert extra_ids['shell00'] == SHELL_FILE_ID, 'shell family def at 0x%x: set module em092_shell.h ' \
        'DAH_SHELL_FILE and SHELL_FILE_ID to it' % extra_ids['shell00']
    for k in KEPT:
        manifest[k] = dfield[k][0]; src_of[k] = 'donor %s (original path + file ID)' % DONOR
    for k, v in SPECIAL.items():
        manifest[k] = v; src_of[k] = 'donor %s value %d' % (DONOR, v)
    byid = {fid: (p, t) for fid, p, t in new_files}
    drop = {(dfield[k][1], dfield[k][2]) for k in dfield if k not in KEPT}
    drop |= {(p, t) for p, t, _ in dents if p.startswith('enemy\\em012\\em012_00\\mod\\') or
             p.startswith('enemy\\em012\\em012_00\\mot\\')}
    donor_chain = [(p, t, d) for p, t, d in dents if (p, t) not in drop]
    seen, ents = set(), []
    for key in [byid[manifest[k]] for k in range(51) if manifest[k] >= 0 and k not in KEPT] + \
            [(p, t) for p, t, _ in ext] + [x[1] for x in extras]:
        if key in seen: continue
        seen.add(key); ents.append(key + (data[key],))
    rank = {T['TEX']: 0, T['MRL']: 1, T['MOD']: 2, snd4u2gu.TG['WAVE']: 4, snd4u2gu.TG['BANK']: 5,
            snd4u2gu.TG['REQ']: 6}
    ents.sort(key=lambda e: rank.get(e[1], 3))
    have = {(p, t) for p, t, _ in ents}
    ents += [(p, t, d) for p, t, d in donor_chain if (p, t) not in have]
    notes.append('arc: %d own files + %d donor chain files' % (len(have), len(ents) - len(have)))

    # ---- verify before writing anything
    arc = arcpack.build(ents)
    ver, back = arcpack.read(arc)
    assert ver == 0x11 and len(back) == len(ents)
    assert len({(p, t) for p, t, _ in back}) == len(back), 'duplicate entries'
    present = {(DA.phash(p), t) for p, t, _ in back}
    for k in range(51):
        fid = manifest[k]
        if fid < 0: continue
        ht = (DA.phash(byid[fid][0]), byid[fid][1]) if fid in byid else DA.fileid_entry(img, fid)
        assert ht in present, 'field %d (0x%x) not in the arc' % (k, fid)
    for p, t, d in back:
        if t == T['MOD'] and p.startswith(P): modlib.parse(d)
        if t == T['TEX'] and p.startswith(P): tex.decode(d)

    # ---- write
    out = os.path.join(MON, 'romfs/nativeNX/arc/enemy/%s.arc' % GU)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'wb').write(arc)
    fields = []
    for k in range(51):
        fid = manifest[k]
        if fid == -1:
            fields.append(dict(field=k, kind=FIELD_KIND.get(k, ''), file_id=-1)); continue
        if fid < -1:
            fields.append(dict(field=k, kind=FIELD_KIND.get(k, ''), file_id=fid, source=src_of[k])); continue
        p, t = byid[fid] if fid in byid else dhash[DA.fileid_entry(img, fid)]
        fields.append(dict(field=k, kind=FIELD_KIND.get(k, ''), file_id='0x%x' % fid, path=p, type='0x%08x' % t,
                           source=src_of.get(k, '')))
    json.dump(dict(monster="%s (Dah'ren Mohran)" % GU, entry=NAME, donor=DONOR, file_id_base='0x%x' % base,
                   file_count=len(new_files), manifest=fields, extra={k: '0x%x' % v for k, v in extra_ids.items()},
                   walk_sets={str(i): m for i, m in set_map.items()},
                   files=[dict(file_id='0x%x' % f, path=p, type='0x%08x' % t, path_hash='0x%08x' % DA.phash(p))
                          for f, p, t in new_files], notes=notes),
              open(os.path.join(HERE, '%s_manifest.json' % GU), 'w', encoding='utf-8'), indent=1)
    sec = portdata.Section('FILE')
    sec.u32(base, len(new_files), *[x & 0xFFFFFFFF for x in manifest])
    for fid, p, t in new_files:
        sec.u32(DA.phash(p), t)
    print('wrote', portdata.write_section(NAME, sec))
    print('%s: %d entries, %.1f MB -> %s; own file IDs %d (0x%x..0x%x)' % (GU, len(ents), len(arc) / 1e6, out,
                                                                          len(new_files), base, base + len(new_files) - 1))
    for n in notes: print('  ', n)


if __name__ == '__main__':
    main()
