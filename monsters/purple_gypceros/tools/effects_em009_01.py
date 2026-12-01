"""effects_em009_01.py : Purple Gypceros' own effects for build_em009_01_arc.py: his PEL u (manifest field 17) = GU
em009_00u naming his copies of GU's shot and glow EFLs (em009_01_000 / 001 / 002 / 010, every unit in his 4U colour),
his gas clouds' EFLs and his charged crest's record, and his 4U EFLs em010_000 / 201 / 202 / 203 converted
(notes/shots.md).
C = read in code / data, S = strong, G = guess. 4U = MH4U v1.1, GU = MHGU 1.4.

The mouth glow (C): 4U slot 39 0x6fbb7c stores a per-species RGBA at this+0xc78+0x34, inside the MEF player
(0x6fbc0c..0x6fbc7c: 123,27,255,255 for em 9, 75,15,65,255 for em 10, decoded from the instructions below), and the MEF
post hands it to the code-colour setter 0xc48378 for each record with flag bit 3 (0x392174 / 0x391530): the 9 records of
em009_000 in em009_0 (shared by both arcs byte for byte), 5 / 6 / 15 / 16 in motion 0x404, 10 / 20 / 21 / 22 in 0x406.
GU (C): em009_00u list 1 names em009_00_000 (Capcom's rebuild of em009_000: 2 model and 2 particle units) in ids 200 /
220 (motions 0x404 / 0x406 / 0x431) at 551d8b and 280 (motions 0x407 / 0x409) at 8907f1, but the colour switch +0x70 is
off on 200 / 220 (0x327cb8 recolours only at 1), so GU's glow is the purple Capcom baked into the file's four units;
280 has it on (mode 3, RGB lerp at factor 1.0: its particles take 8907f1). GU's slot 118 d5614c stores no colour for
any variant. His glow: his copy em009_01_000 of the file with every unit in his 4U colour (the screen rule below,
his 4U glow 521046), named by his records 200 / 220 / 280; their colours by the same rule (200 / 220 switch off as
GU's: unused).
The shots (C): 4U's uShell001 and uShell012 kinds of his take the code colour 690f41 where Gypceros' take 9646ff (the
static initializers 0xd34794 -> 0x10ba3fc and 0xd36b48 -> 0x10bb4e8, emulated in the phase-1 study: scratch u001col.py /
u012col.py; set on the flight and impact effects by 0xc48378, uShell001 0xc4c680 / 0xc4f054), on EFLs with a
code-colour block (em009_001 flight, em009_002 ground, em009_011 wall: asserted). GU keeps 9646ff at factor 1.0 in
em009_00u list 2 ids 0 / 1 / 2 (em009_00_001 / 002 / 010; GU's shell00 / shell13 kinds post 0 / 2 / 1, shell01 kind 0
posts 1: their ef files, asserted) with the colour switch off (asserted): Capcom baked Gypceros' purple into every unit
of the three files, particles and model units alike, and the record colour reaches nothing. His records name his
copies (SHOT_COPY) with every unit in his 4U colour; 690f41 stays in them, unused as GU's 9646ff.
The screen rule (C for 4U's numbers, S for the reading of Capcom's purples; notes/shots.md "His shots' colour"): 4U
draws the four files' units grey (a2a2a2, the glow's 8d8d8d; colour mode 0, no colour curves) times the code colour
(0xc48274), at Intensity 1 = x2 (efl4u2gu UNIT_INTENSITY) but em009_001's first unit, on grey textures (every Intensity-1
unit samples cm000_GSM, LA8). At a white texel his spit is 841252 (132, 18, 82), his glow 521046 (82, 16, 70);
Gypceros' be58ff / 881cff, their blue clamped at 255 (screen_4u). GU draws Capcom's purples on textures, vertex colours
and material colours without colour (textures and vertex colours asserted, the materials' colour constants all white /
grey: scratch rk/pcol/mrlcol.py), so a unit's colour words alone give its hue; their blue is always the largest
channel. his_colour reads a GU unit as a level of Gypceros' 4U colour by its blue (blue / 255, Gypceros' 4U blue at
that level) and gives him that level of his 4U colour: 4U's hue in every unit, 4U's brightness where Capcom's blue is
full, Capcom's darker parts as dark as Capcom made them.
The gas clouds (C): 4U's uShell037 effect table 0x102f538 gives his kinds their own EFLs: 1 / 3 em010_000 (Gypceros' 0 /
2: em009_006), 5 em010_202 (4: em009_201), 7 em010_203 (6: em009_202). The table's word +4 (-1) is not the post's
element mask: the init 0xc836a8 sets the effect request's mask +0x10 (0xc0ca90's request, posted by 0xc08628 ->
0xc07528 -> 0xafd76c) by kind and by the request's flat flag +0xf3 (notes/shots.md): kinds 0 / 1 mask 1 on flat ground
and 2 on a slope (0xc839dc), kinds 2 / 3 4 / 8 (0xc839c4, jump table 0xc837b4), kinds 4 / 5 / 8 1 (0xc839ec), kinds 6 /
7 1 (their own request, 0xc83834). em009_006 and his em010_000 hold four sets of four elements (element words 1 / 2 / 4
/ 8) and one element for all (-1): one cloud look per rank and ground (asserted). GU's cloud families post list-2 ids 3
/ 4 (shell44 kinds 0 / 1, below G / G: em009_00_006, Capcom's rebuild with two sets, masks 1 / 2), 10 (shell52:
em009_00_021) and 20 (shell53: em009_00_020). His records name his converted 4U EFLs: ids 3 / 4 with 4U's flat-ground
masks of his kinds 1 / 3 (1 / 4; a cloud of his on a slope gets 2 / 8 by code: module/em009_01_shots.c section 4,
check_module), ids 10 / 20 with -1, which selects what 4U's mask 1 does (every element of em010_202 / 203 is -1,
asserted). Before 2026-11-30 (phase-3 review) ids 3 / 4 took -1 and drew all four sets at once. None of the six 4U
cloud EFLs has a colour block (asserted),
so 4U draws them in their own colours (uShell037's code colours 642341 / 503cce, 0xc83bbc, reach nothing: S); GU's
records carry 9646ff (ids 10 / 20) or its default black at 0.5 (3 / 4): his take no tint (white at factor 0, the Desert
Seltas rule, porting guide). Everything else in em009_00u stays GU's (ids, transforms, the other records).
His charged crest (C unless marked; notes/shots.md "His charged crest", module/em009_01.c section 6): while charged
(work+0x4d, set by his 1/37 only), 4U slot 48 posts an effect on him every 12 frames (accumulator work+0x50) through
0xc08698 with a request built on the stack (0x70258c..0x702724, CHARGE_FX): group +6 23, element +8 15 (the EFL table
0xef895c: em010_201, his own file, one particle unit on the common cm000 sprite, no colour block, element words -1),
joint +0x60 3 (the crest), mask +0x10 -1, offset +0x28 (0, 100, 75), rotation +0x38 / scale +0x48 the MT zero / unit
vectors (pointers 0x702760 / 0x702764 = 0x10e6378 / 0x10e6388, as 0xc0ca90's defaults: S), owner +0x5c him; it keeps
no handle. GU has no such effect: Gypceros never charges in either game, and em009_00u's joint-3 records are the crest
flash 320 (em009_00_011 = 4U em009_013, MEF 17) and 321 (em009_00_012, 4U MEF 18's em009_014 by joint and offset, S:
motion 0x408 frame 49), both motion effects. So his record is his 4U file: list-2 id 2315 (free, asserted: GU's ids here
are 0..20 and 1031..1314, uEnemy's table 0x159fa1c names 900..1400) on em010_201 converted, joint 3, offset (0, 100,
75), mask -1, and the tail of GU's own record 1120 (CHARGE_TAIL_FROM): uEnemy 0xa4274 posts it on Gypceros' joint 3
by code every 30 s while enraged, through the same request this+0xb640, with no handle, so it is GU's form of this kind
of post. It follows the joint, turns with the joint's matrix (+0x38 0) and plays once (+0x3a 0); efl4u2gu's one-shot
follow tail (Stygian Zinogre's charge change) differs from it only at +0x38 (1, the body's rotation: asserted). That it
turns the offset as 4U's 0xc08698 attach does is S (4U's motion posts take the body's rotation only with MEF flag 4,
which a code post does not carry, efl4u2gu MEF_BODY). The module posts it from GU's slot 130 at the accumulator's reset
(CREST_FX_ID, check_module).
"""
import os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import paths   # noqa: E402
sys.path.insert(0, paths.GU_PY)
import arcpack, efl4u2gu   # noqa: E402

SRC_4U = os.path.join(ROOT, 'dump', 'romfs', 'data', 'em010.arc')
SRC_4U_PARENT = os.path.join(ROOT, 'dump', 'romfs', 'data', 'em009.arc')
MEM4 = open(os.path.join(paths.DUMP, 'exefs_v11', 'mem.bin'), 'rb').read()
BASE4 = 0x100000
T_PEL, T_EFL, T_EF = 0x5A525C16, efl4u2gu.T['EFL'], 0x1EB12C38
PEL_GU, PEL_U = 'effect\\pel\\em\\em009_00u', 'effect\\pel\\em\\em009_01u'
PEL_FIELD = 17                                   # manifest field of PEL u
MEF = 'effect\\mef\\em\\em009_0'
GLOW_EFL = 'effect\\em\\em009\\em009_00_000'      # GU's em009_000
SHOT_IDS = {0: 'em009_00_001', 1: 'em009_00_002', 2: 'em009_00_010'}
# GU list-2 id -> (GU's EFL, the GU family kind files that post it, Gypceros' / his 4U uShell037 kind)
CLOUD_IDS = {3: ('em009_00_006', ('44_ef000',), 0, 1), 4: ('em009_00_006', ('44_ef001',), 2, 3),
             10: ('em009_00_021', ('52_ef000',), 4, 5), 20: ('em009_00_020', ('53_ef000',), 6, 7)}
SHOT_POSTS = {0: ('00_ef000', '13_ef000'), 2: ('00_ef000', '13_ef000'), 1: ('01_ef000', '00_ef006')}
U037_FX = 0x102f538                              # uShell037 per kind {group, element, -, -, s32 (not the post's mask)}
# uShell037 init 0xc836a8, the effect request's element mask by kind and flat flag (docstring): the arms of the jump
# table (kind - 2 < 7), the two arms that read the flag (`ldrb r0, [r4, #0xf3]`), the mask registers set before
U037_JT, U037_ARM_LOW, U037_ARM_G, U037_ARM_ONE = 0xc837b4, 0xc839dc, 0xc839c4, 0xc839ec
LDRB_FLAT = 0xE5D400F3
U037_MASK_IMM = ((0xc83758, 6, 1), (0xc8374c, 8, 2), (0xc839cc, 0, 4), (0xc83718, 11, 8))   # (address, rd, value)
CLOUD_MASK_4U = {1: (1, 2), 3: (4, 8)}           # his kind -> element mask (flat ground, slope): 0xc839dc / 0xc839c4
EFL_SETS = [1] * 4 + [2] * 4 + [4] * 4 + [8] * 4 + [-1]   # element words of em009_006 / his em010_000 (docstring)
EFL_TABLE = 0xef895c                             # EFL path by (group, element)
HIS_SHOT_RGB = bytes((0x69, 0x0f, 0x41))          # 4U 0x10ba3fc[30 / 109 / 116 / 22] = 0x10bb4e8[19 / 49] (docstring)
GYP_SHOT_RGB = bytes((0x96, 0x46, 0xff))          # the same tables at Gypceros' kinds
# His copies of GU's shot and glow EFLs (user tests 3 / 4, 2026-12-01: "the spit looks light purple, his deadly poison
# is darker, slightly reddish"; "look again in 4U how his poison attacks are coloured and bring exactly that colour").
# 4U (C): the four files below draw grey units (colour mode 0, no colour curves) x the code colour at the Intensity
# given per unit, on grey textures; GU (C): Capcom baked Gypceros' purple into every unit of its rebuilds (models and
# particles) and left the records' colour switch off (200 / 220, list-2 0 / 1 / 2; 280 on), so the record colour does
# not recolour them. Until 2026-12-01 his copies scaled the model units only by 690f41 / 9646ff per channel: the
# particles kept Gypceros' light purple and the models Capcom's blue-violet hue, darker. Now every unit takes the
# screen rule (docstring, his_colour). Same path lengths; his records name the copies.
SHOT_COPY = ('em009_00_', 'em009_01_')
# GU file -> (4U file it rebuilds, the 4U units' Intensity in file order): uShell001 / uShell012's flight, ground and
# wall effects (their tables name the same three for both species, C) and the MEF glow
SHOT_4U = {'em009_00_001': ('em009_001', (0, 1)), 'em009_00_002': ('em009_002', (1, 1)),
           'em009_00_010': ('em009_011', (1, 1))}
GLOW_4U_EFL = ('em009_000', (1, 1, 1, 1))
SHOT_GREY, GLOW_GREY = 0xa2, 0x8d                 # 4U's unit colour words: grey (R = G = B), alpha per unit
GREY_TEX, TEX_LA8 = 'effect\\base\\cm\\cm000\\cm000_GSM_HQ_NOMIP', 0x07   # every Intensity-1 unit's texture: luminance
# + alpha (tex.py: L copied to R, G, B), so no colour of its own
SCREEN_REF = 1                                    # the Intensity of the reference colours (all units but em009_001's 1st)
UNIT_MODEL = 5                                    # EFL unit type of a model unit (efl4u2gu: types 0 / 1 / 2 particles)
UNIT_TYPES_GU = (0, UNIT_MODEL)                   # the copies' unit types (no type-9 filter, whose colour words moved)
T_TEX, T_MOD, T_MRL = efl4u2gu.T['TEX'], efl4u2gu.T['MOD'], efl4u2gu.T['MRL']
COLOURLESS_FMT = 0xA7D7D03A                       # GU effect vertex format of stride 20 (pos, normal, uv: no colour, S)
# in a PEL record's 162 bytes after its path (shots_seltas.py PEL_RGBA / PEL_FACTOR)
REC_RGBA, REC_FACTOR, REC_ID, REC_MASK = 2 + 0x60, 2 + 0x68, 2 + 0x30, 2 + 0x48
REC_ON, REC_MODE = 2 + efl4u2gu.PEL_COLOUR_ON, 2 + efl4u2gu.PEL_COLOUR_MODE   # colour switch (0x327cb8), mode (3: RGB lerp)
GLOW_SWITCH = {200: 0, 220: 0, 280: 1}            # GU's em009_00_000 records: switch +0x70 (docstring)
NEUTRAL = (b'\xff\xff\xff\xff', 0.0)               # white at factor 0: no tint (shots_seltas.py)
# ARM data-processing immediates of 4U slot 39's colour code (docstring): (address, opcode, Rd, value)
GLOW_4U = {'b+a': (0x6fbbb4, 0xd, 9, 255), 'gyp g': (0x6fbc10, 0xd, 3, 27), 'gyp r': (0x6fbc20, 0xc, 1, 123),
           'his g': (0x6fbc48, 0xd, 2, 15), 'his b': (0x6fbc54, 0xd, 2, 65), 'his r': (0x6fbc5c, 0xc, 1, 75)}
# His charged crest's effect (docstring): 4U slot 48's request, field -> (mov address, rd, value, store address, store
# kind, sp offset); offset floats by literal address (s16 +0x28, s17 +0x2c, s0 +0x30) and the 12-frame bound
CHARGE_FX = {'group': (0x7026d0, 2, 23, 0x7026e4, 'strh', 6), 'element': (0x7026cc, 1, 15, 0x7026d8, 'strh', 8),
             'joint': (0x702650, 8, 3, 0x702718, 'str', 0x60)}
CHARGE_MASK_AT = (0x70261c, 0x702628, 0x10)       # `mvn r0, #0`, `str r0, [sp, #0x10]`
CHARGE_LITS = {0x702088: 0.0, 0x70209c: 100.0, 0x70275c: 75.0, 0x702754: 12.0}
CHARGE_VEC_PTRS = {0x702760: 0x10e6378, 0x702764: 0x10e6388}   # rotation +0x38 / scale +0x48 sources (0, 1 vectors)
CHARGE_EFL = 'effect\\efl\\em\\em010\\em010_201'
CHARGE_ID, CHARGE_JOINT, CHARGE_POS = 2315, 3, (0.0, 100.0, 75.0)
# the record's tail (bytes 0x34.. of the 160) from GU's own em009_00u list-2 record 1120: uEnemy 0xa4274's enraged
# effect, posted by code on Gypceros' joint 3 through the same request this+0xb640 with no handle (docstring)
CHARGE_TAIL_FROM = (1120, 'effect\\cm\\cm200_007')
# His clouds' effect model (user's test 1, 2026-11-30: "when it lands on the ground it is white from the texture"; C
# unless marked): 4U ef_em009 (em009.arc / em010.arc, Gypceros' and his) has 4 mesh groups, 0 / 1 on material 0
# 'XfB_0__m00_1' (BSSolid) and 2 / 3 on material 1 (BSBlendAlpha); groups 0, 1 and 3 have no vertex colour (format
# 0x82917009). His em010_000 (clouds 1 / 3, every landing of his spit) draws groups 0 / 1 in its four model units,
# em010_202 (cloud 5) group 3, em010_203 (cloud 7) group 2 (model_groups, S). efl4u2gu filled the colourless BSSolid
# meshes white (255 = 2x, the Tidal Najarala lesson: a flat white block) and the colourless blended one black; with
# white his landing cloud drew a white textured lump. Now: groups 0 / 1 at vertex RGB 127 = 1.0 (the porting guide's
# rule for colourless solid effect meshes; Capcom rebuilt this part of the cloud as em009_00_000, another mesh, so
# there is no Capcom fill of it, S for the look), group 3 at Capcom's own fill of that very mesh: GU em009_00_001 is
# ef_em009's groups 2 / 3 (same positions; group 2's vertex colours 4U's, group 3 filled (109, 109, 109, 255)).
CLOUD_MODEL, CLOUD_GU = 'effect\\base\\em\\em009\\ef_em009', 'effect\\base\\em009_00_001'
CLOUD_SOLID_FILL, CLOUD_BLEND_FILL = (127, 127, 127, 255), (0x6d, 0x6d, 0x6d, 0xff)


def u32(a): return struct.unpack_from('<I', MEM4, a - BASE4)[0]


def arm_imm(a, opcode, rd):
    """the rotated immediate of the `mov / orr rd, .., #imm` at 4U address a"""
    w = u32(a)
    assert (w >> 25) & 7 == 1 and (w >> 21) & 15 == opcode and (w >> 12) & 15 == rd and w >> 28 == 0xE, hex(a)
    imm, rot = w & 0xFF, 2 * ((w >> 8) & 15)
    return ((imm >> rot) | (imm << (32 - rot))) & 0xFFFFFFFF if rot else imm


def mov_imm(a, rd):
    """the immediate of the `mov rd, #imm` (any condition, no rotation) at 4U address a"""
    w = u32(a)
    assert (w >> 21) & 0x7F == 0x1D and (w >> 12) & 15 == rd and not (w >> 8) & 15, hex(a)
    return w & 0xFF


def store(a):
    """(kind, rt, rn, offset) of the AL `str` / `strh rt, [rn, #+imm]` (no writeback) at 4U address a"""
    w = u32(a)
    assert w >> 28 == 0xE and (w >> 24) & 1 and (w >> 23) & 1 and not (w >> 21) & 1 and not (w >> 20) & 1, hex(a)
    rt, rn = (w >> 12) & 15, (w >> 16) & 15
    if (w & 0x0E4000F0) == 0x004000B0: return 'strh', rt, rn, (w >> 4) & 0xF0 | w & 15
    assert (w & 0x0E400000) == 0x04000000, hex(a)
    return 'str', rt, rn, w & 0xFFF


def f32(a): return struct.unpack('<f', struct.pack('<I', u32(a)))[0]


def check_charge(S):
    """4U slot 48's request for his charged crest's effect and the EFL it names (docstring, CHARGE_FX)"""
    for name, (a, rd, v, sa, kind, off) in CHARGE_FX.items():
        assert mov_imm(a, rd) == v, ('4U slot 48 request', name)
        assert store(sa) == (kind, rd, 13, off), ('4U slot 48 request store', name, store(sa))
    a, sa, off = CHARGE_MASK_AT
    assert u32(a) == 0xE3E00000 and store(sa) == ('str', 0, 13, off), '4U slot 48 request mask -1'
    assert {a: f32(a) for a in CHARGE_LITS} == CHARGE_LITS, '4U slot 48 offset / bound literals'
    assert {a: u32(a) for a in CHARGE_VEC_PTRS} == CHARGE_VEC_PTRS, '4U slot 48 rotation / scale vectors'
    assert CHARGE_POS == (CHARGE_LITS[0x702088], CHARGE_LITS[0x70209c], CHARGE_LITS[0x70275c])
    assert CHARGE_JOINT == CHARGE_FX['joint'][2]
    assert efl_4u(CHARGE_FX['group'][2], CHARGE_FX['element'][2]) == CHARGE_EFL, 'EFL table (23, 15)'
    d = S[(CHARGE_EFL, T_EFL)]
    assert efl4u2gu.efl_colour_block(d) is None and set(element_words(d)) == {-1}, CHARGE_EFL


def element_words(d):
    """word 0 of each element of an EFL (the element mask the post's mask selects; efl4u2gu.efl_parse)"""
    p = efl4u2gu.efl_parse(d)
    return [struct.unpack_from('<i', d, (e[0] >> 8) + 0x30)[0] if e[0] >> 8 else None for e in p['ents']]


def check_masks(S, S9):
    """4U's request element masks of the cloud kinds and the element sets they select (docstring)"""
    jt = [u32(U037_JT + 4 * (k - 2)) for k in range(2, 9)]
    assert jt[0] == jt[1] == U037_ARM_G and jt[2] == jt[3] == jt[6] == U037_ARM_ONE, [hex(a) for a in jt]
    assert u32(U037_ARM_LOW) == u32(U037_ARM_G) == LDRB_FLAT, 'uShell037 arms no longer read the flat flag +0xf3'
    assert [mov_imm(a, rd) for a, rd, _ in U037_MASK_IMM] == [v for _, _, v in U037_MASK_IMM]
    assert sorted(CLOUD_MASK_4U) == [hk for _, _, gk, hk in CLOUD_IDS.values() if gk in (0, 2)]
    for A, p in ((S9, 'em009\\em009_006'), (S, 'em010\\em010_000')):
        assert element_words(A[('effect\\efl\\em\\' + p, T_EFL)]) == EFL_SETS, ('cloud EFL element sets', p)
    for p in ('em010_202', 'em010_203'):
        assert set(element_words(S[('effect\\efl\\em\\em010\\' + p, T_EFL)])) == {-1}, p


def check_module():
    """module/em009_01_shots.c section 4 overrides a sloped cloud's element mask with 4U's (CLOUD_MASK_4U);
    module/em009_01.c section 6 posts his charged crest's record (CHARGE_ID)"""
    with open(os.path.join(os.path.dirname(HERE), 'module', 'em009_01_shots.c'), encoding='utf-8') as f:
        src = f.read()
    got = [int(re.search(r'#define %s +(\d+)u' % n, src).group(1)) for n in ('SLOPE_MASK_LOW', 'SLOPE_MASK_G')]
    assert got == [CLOUD_MASK_4U[1][1], CLOUD_MASK_4U[3][1]], ('em009_01_shots.c sloped masks are not 4U\'s', got)
    with open(os.path.join(os.path.dirname(HERE), 'module', 'em009_01.c'), encoding='utf-8') as f:
        got = int(re.search(r'#define CREST_FX_ID +(\d+)u', f.read()).group(1))
    assert got == CHARGE_ID, ('em009_01.c posts another record than his charged crest\'s', got)


def glow_4u():
    """(Gypceros' RGB, his RGB) of 4U slot 39 (docstring)"""
    v = {k: arm_imm(a, op, rd) for k, (a, op, rd, want) in GLOW_4U.items()}
    assert v == {k: x[3] for k, x in GLOW_4U.items()}, ('4U slot 39 colour code changed', v)
    return bytes((v['gyp r'], v['gyp g'], v['b+a'])), bytes((v['his r'], v['his g'], v['his b']))


def efl_4u(group, element):
    p = u32(u32(EFL_TABLE + 4 * group) + 4 * element) - BASE4
    return MEM4[p:MEM4.index(b'\0', p)].decode('ascii')


def cloud_fx(kind):
    """(EFL path, mask) of a 4U uShell037 kind"""
    b = MEM4[U037_FX + 8 * kind - BASE4:U037_FX + 8 * kind + 8 - BASE4]
    return efl_4u(b[0], b[1]), struct.unpack_from('<i', b, 4)[0]


def check_4u(S, S9):
    """the 4U facts of the docstring: the EFLs per kind, their colour blocks, his MEF = Gypceros'"""
    for rid, (_, _, gk, hk) in CLOUD_IDS.items():
        (gp, gm), (hp, hm) = cloud_fx(gk), cloud_fx(hk)
        assert gm == hm == -1 and gp.startswith('effect\\efl\\em\\em009\\'), rid
        assert hp.startswith('effect\\efl\\em\\em010\\'), rid
        for p, A in ((gp, S9), (hp, S)):
            assert efl4u2gu.efl_colour_block(A[(p, T_EFL)]) is None, ('a 4U cloud EFL has a colour block', p)
    for n in ('001', '002', '011'):
        b = efl4u2gu.efl_colour_block(S9[('effect\\efl\\em\\em009\\em009_' + n, T_EFL)])
        assert b and b[0] & 0x10 and (b[3] >> 16) & 0xFF, ('4U shot EFL without its code colour', n)
    assert S[(MEF, efl4u2gu.T['MEF'])] == S9[(MEF, efl4u2gu.T['MEF'])], 'his MEF is no longer Gypceros\''
    glow = [r for r in efl4u2gu.mef_records(S[(MEF, efl4u2gu.T['MEF'])]) if (r['grp'], r['file']) == (9, 0)]
    assert len(glow) == 9 and all(r['flags'] & 8 for r in glow), 'em009_000 records with the code-colour flag'


def ef_ids(G, kind_file):
    """the PEL u list-2 ids a GU em009_00 shell kind posts (ef file: 24-B slots from +393, s32 id at +20; the def's
    PEL u, Tidal Najarala's EF_ID0 layout)"""
    fam = kind_file.split('_')[0]
    d = G[('shell\\em\\em009_00_shell%s\\em009_00_%s' % (fam, kind_file), T_EF)]
    assert (len(d) - 393) % 24 == 0
    return {struct.unpack_from('<i', d, 393 + 24 * k + 20)[0] for k in range((len(d) - 393) // 24)} - {-1}


def records(n, body):
    """[[path, bytearray 162 B]] of a PEL list"""
    out, i = [], 0
    for _ in range(n):
        L = body[i]
        out.append([body[i + 1:i + 1 + L].decode('ascii'), bytearray(body[i + 1 + L:i + 1 + L + 162])])
        i += 1 + L + 162
    assert i == len(body), 'PEL list layout'
    return out


def body(recs): return b''.join(bytes([len(p)]) + p.encode('ascii') + bytes(r) for p, r in recs)


def screen_4u(grey, rgb, level):
    """4U's colour of a grey unit (R = G = B = grey) under the code colour rgb at a white texel: 0xc48274's multiply
    (efl4u2gu.area_multiply), then Intensity's x 2^level, clamped (efl4u2gu.intensity_word): RGB bytes"""
    w = efl4u2gu.area_multiply(struct.unpack('<I', bytes((grey, grey, grey, 255)))[0], bytes(rgb) + b'\xff')
    return struct.pack('<I', efl4u2gu.intensity_word(w, level))[:3]


def units_4u(S, S9, name, grey, levels):
    """4U's unit facts of the screen rule (docstring) for one of his four files: the same file in Gypceros' em009.arc,
    a code-colour block, units of type 0, colour mode 0, grey words (both), no colour curve, the Intensities given, and
    every Intensity-1 unit on GREY_TEX, a luminance texture"""
    p = 'effect\\efl\\em\\em009\\' + name
    d = S[(p, T_EFL)]
    assert d == S9[(p, T_EFL)], ('his 4U file is no longer Gypceros\'', name)
    b = efl4u2gu.efl_colour_block(d)
    assert b and b[0] & 0x10 and (b[3] >> 16) & 0xFF, ('4U file without its code colour', name)
    got = []
    for o, size, k in efl4u2gu.efl_parse(d)['blocks']:
        if not (k and k[0] == 1):
            continue
        blk = d[o:o + size]
        w18 = struct.unpack_from('<I', blk, 0x18)[0]
        words = [struct.pack('<I', w) for w in struct.unpack_from('<2I', blk, 0x48)]
        assert k[1] == 0 and w18 & efl4u2gu.UNIT_COLOUR_MODE == 0 and 0 not in efl4u2gu.unit_curve_props(blk), name
        assert all(w[:3] == bytes((grey,)) * 3 for w in words), ('4U unit colour no longer grey', name, words)
        level = (w18 & efl4u2gu.UNIT_INTENSITY) >> 12
        if level:
            assert blk.find(GREY_TEX.encode('ascii') + b'\0') >= 0, ('4U Intensity-1 unit on another texture', name)
        got.append(level)
    assert tuple(got) == levels, ('4U unit Intensities', name, got)


def his_colour(word, his):
    """one GU colour word (bytes R, G, B, A) of Gypceros' look -> his (docstring, the screen rule): Capcom's unit read as
    the level blue / 255 of Gypceros' 4U colour (his blue at a white texel 255), his 4U colour his at that level,
    rounded, alpha kept"""
    b = struct.pack('<I', word)
    assert b[2] == max(b[:3]), ('a GU colour whose largest channel is not blue: no level of Gypceros\' 4U colour',
                                b.hex())
    return struct.unpack('<I', bytes((h * b[2] * 2 + 255) // 510 for h in his) + b[3:])[0]


def check_colourless(G, d, name):
    """the textures (the units' own and their models' materials') and the vertex colours of the mesh group each model
    unit draws (unit word 64 bits 12-15, model_groups) carry no colour of their own, so the units' colour words give
    the hue (docstring). Other groups may (cm101_000's 15..17 are red): not drawn here."""
    import numpy as np
    import mod as modlib, mrl, tex
    texs, meshes = [], 0
    for o, size, k in efl4u2gu.efl_parse(d)['blocks']:
        if not (k and k[0] == 1):
            continue
        blk = d[o:o + size]
        named = list(dict.fromkeys(efl4u2gu.efl_paths(blk)))
        texs += [p for p in named if (p, T_TEX) in G]
        if k[1] != UNIT_MODEL:
            continue
        grp = (struct.unpack_from('<I', blk, 4 * 64)[0] >> 12) & 15
        models = [p for p in named if (p, T_MOD) in G]
        assert models, (name, 'model unit without its model', hex(o))
        for p in models:
            md = G[(p, T_MOD)]
            m = modlib.parse(md)
            xs = [x for x in m['mesh_list'] if x['group'] == grp]
            assert xs, (name, p, 'no mesh group', grp)
            for x in xs:
                meshes += 1
                if x['fmt'] == COLOURLESS_FMT:
                    continue
                assert (x['fmt'], x['stride']) == (efl4u2gu.EFX_GU, efl4u2gu.EFX_GU_STRIDE), (name, p, hex(x['fmt']))
                b = m['offsets']['vb'] + x['streamOff'] + x['vertexStart'] * x['stride']
                v = np.frombuffer(md[b:b + x['numVertices'] * x['stride']], np.uint8).reshape(-1, x['stride'])
                assert (v[:, 20] == v[:, 21]).all() and (v[:, 21] == v[:, 22]).all(), ('coloured vertices', name, p, grp)
            texs += [t for _, t in mrl.read(G[(p, T_MRL)])['textures'] if t and (t, T_TEX) in G]
    assert texs, (name, 'no texture found')
    for t in dict.fromkeys(texs):
        img = tex.decode(G[(t, T_TEX)]).astype(np.float64)
        w = img[..., 3] / 255.0
        spread = ((img[..., :3].max(-1) - img[..., :3].min(-1)) * w).sum() / max(w.sum(), 1.0)
        assert spread < 2.0, ('a coloured texture', name, t, spread)   # block-compression noise only: 0.07 .. 0.4
    return len(texs)


def his_copy(G, name, his, notes):
    """(path, type, data) of his copy of GU's EFL name, every unit's colour words and colour-curve keys through
    his_colour with his 4U colour his (SHOT_COPY docstring)"""
    src = 'effect\\em\\em009\\' + name
    d = bytearray(G[(src, T_EFL)])
    p = efl4u2gu.efl_parse(bytes(d))
    assert p['ver'] == 0x20120306, name
    ntex = check_colourless(G, bytes(d), name)
    done, keys = [], 0
    for o, size, k in p['blocks']:
        if not (k and k[0] == 1):
            continue
        assert k[1] in UNIT_TYPES_GU, (name, 'unit type', k[1])
        old = struct.unpack_from('<I', d, o + 0x48)[0]
        for c in (0x48, 0x4c):
            struct.pack_into('<I', d, o + c, his_colour(struct.unpack_from('<I', d, o + c)[0], his))
        done.append('%s %s -> %s' % ('model' if k[1] == UNIT_MODEL else 'particle', struct.pack('<I', old)[:3].hex(),
                                     struct.pack('<I', struct.unpack_from('<I', d, o + 0x48)[0])[:3].hex()))
        a = struct.unpack_from('<I', d, o + 0x40)[0] >> 16  # colour curve (prop 0), as Red Khezu's drool copies
        while a and a + 4 <= size:
            h = struct.unpack_from('<I', d, o + a)[0]
            if not h & 0xFF or (h >> 8) & 0xFF != 2:
                break
            if h >> 24 == 0:
                for i in range(h & 0xFF):
                    for c in (a + 8 + 12 * i, a + 12 + 12 * i):
                        struct.pack_into('<I', d, o + c, his_colour(struct.unpack_from('<I', d, o + c)[0], his))
                        keys += 1
            a += 4 + 12 * (h & 0xFF)
    _, bad = efl4u2gu.check_efl(bytes(d))
    assert done and not bad and len(d) == len(G[(src, T_EFL)]), (name, done, bad)
    dst = src.replace(*SHOT_COPY)
    assert len(dst) == len(src) and (dst, T_EFL) not in G, dst
    notes.append('  %s -> his %s, his 4U colour %s (%d colour keys; %d colourless textures): %s' % (
        name, dst.split('\\')[-1], bytes(his).hex(), keys, ntex, ', '.join(done)))
    return dst, T_EFL, bytes(d)


def his_efls(S, S9, G, notes):
    """([(path, type, data)] of his copies of GU's shot and glow EFLs, his 4U shot colour, his 4U glow colour), after
    the 4U facts of the screen rule (docstring)"""
    import tex
    gyp_glow, his_glow = glow_4u()
    t4 = efl4u2gu.sources(SRC_4U, [])[(GREY_TEX, T_TEX)]   # a 4U core-arc texture
    assert tex.parse(t4)['fmt'] == TEX_LA8, '4U cm000 GSM is no longer a luminance (grey) texture'
    ref = {}
    for what, files, grey, gyp, his in (('shots', [v for v in SHOT_4U.values()], SHOT_GREY, GYP_SHOT_RGB, HIS_SHOT_RGB),
                                        ('glow', [GLOW_4U_EFL], GLOW_GREY, gyp_glow, his_glow)):
        for name, levels in files:
            units_4u(S, S9, name, grey, levels)
        g, h = screen_4u(grey, gyp, SCREEN_REF), screen_4u(grey, his, SCREEN_REF)
        assert g[2] == 255, ('Gypceros\' 4U blue no longer saturates at Intensity 1: the level reading', what, g.hex())
        ref[what] = h
        notes.append('  4U %s at a white texel (grey %02x x code colour, Intensity %d): his %s, Gypceros %s' % (
            what, grey, SCREEN_REF, h.hex(), g.hex()))
    out = [his_copy(G, name, ref['shots'], notes) for name in SHOT_IDS.values()]
    assert [n for n in SHOT_IDS.values()] == list(SHOT_4U), 'SHOT_4U names other files than SHOT_IDS'
    out.append(his_copy(G, GLOW_EFL.split('\\')[-1], ref['glow'], notes))
    return out, ref['shots'], ref['glow']


def rid(r): return struct.unpack_from('<H', r, REC_ID)[0]
def rgba(r): return bytes(r[REC_RGBA:REC_RGBA + 4])
def factor(r): return struct.unpack_from('<f', r, REC_FACTOR)[0]


def model_groups(d):
    """{entry: mesh group} of an EFL's model units (unit type 5): unit word 64 bits 12-15 (S: Capcom's conversions
    of 4U em009_202 / em009_201 into GU em009_00_020 / em009_00_021 move 4U ef_em009 group 2 / 3 units onto GU
    em009_00_001 = ef_em009 groups 2 / 3 as its groups 0 / 1, and the field goes 0x2000 -> 0 / 0x3000 -> 0x1000)"""
    p = efl4u2gu.efl_parse(d)
    return {i: (struct.unpack_from('<I', d, (e[1] >> 8) + 0x30 + 4 * 64)[0] >> 12) & 15
            for i, e in enumerate(p['ents']) if e[1] >> 8 and e[1] & 0xFF == efl4u2gu.UNIT_MODEL}


def check_cloud_model(S, G):
    """his clouds' model ef_em009 (CLOUD_MODEL docstring): 4U material 0 BSSolid on colourless groups 0 / 1, which
    em010_000's model units draw; colourless group 3 of the blended material 1, which em010_202's draw; and Capcom's
    conversion of groups 2 / 3 (GU em009_00_001) with group 3's fill"""
    import numpy as np
    import mod as modlib, mrl, mrl_build
    m4 = modlib.parse(S[(CLOUD_MODEL, efl4u2gu.T['MOD'])])
    mats = {m['name']: m for m in mrl.read(S[(CLOUD_MODEL, efl4u2gu.T['MRL'])])['mats']}
    solid = [i for i, n in enumerate(m4['material_names'])
             if 'BSSolid' in mats[mrl_build.name_hash(n)]['states']]
    grp = {x['group']: x for x in m4['mesh_list']}
    colourless = {g for g, x in grp.items() if x['fmt'] == 0x82917009}
    assert solid == [0] and colourless == {0, 1, 3} and [grp[g]['material'] for g in range(4)] == [0, 0, 1, 1], \
        ('4U ef_em009 materials / groups', solid, colourless)
    got = {p: sorted(set(model_groups(S[('effect\\efl\\em\\em010\\' + p, T_EFL)]).values()))
           for p in ('em010_000', 'em010_202', 'em010_203')}
    assert got == {'em010_000': [0, 1], 'em010_202': [3], 'em010_203': [2]}, ('cloud model unit groups', got)
    mg = modlib.parse(G[(CLOUD_GU, efl4u2gu.T['MOD'])])

    def pos(d, m, x):
        b = m['offsets']['vb'] + x['streamOff'] + x['vertexStart'] * x['stride']
        v = np.frombuffer(d[b:b + x['numVertices'] * x['stride']], np.uint8).reshape(-1, x['stride'])
        return np.array(sorted(map(tuple, np.frombuffer(v[:, :12].tobytes(), '<f4').reshape(-1, 3).round(2)))), v
    d4, dg = S[(CLOUD_MODEL, efl4u2gu.T['MOD'])], G[(CLOUD_GU, efl4u2gu.T['MOD'])]
    for g4, gg in ((2, 0), (3, 1)):
        xg = [x for x in mg['mesh_list'] if x['group'] == gg][0]
        (a, _), (b, vg) = pos(d4, m4, grp[g4]), pos(dg, mg, xg)
        assert len(a) == len(b) and np.abs(a - b).max() < 0.05, ('GU em009_00_001 is no longer ef_em009', g4)
    assert {bytes(r[-4:]) for r in vg} == {bytes(CLOUD_BLEND_FILL)}, 'Capcom\'s fill of ef_em009 group 3'


def converted(efls, gu_list2, notes):
    """his 4U EFLs (clouds, charged crest) and what they name, converted (efl4u2gu.effect_set: no MEF group maps, no
    family prefix; the PEL it builds is dropped); his cloud model ef_em009's colourless meshes filled as CLOUD_MODEL
    says"""
    extra2 = [(p, dict(id=9000 + k, joint=-1, k=-1, pos=(0.0, 0.0, 0.0), rot=(0.0, 0.0, 0.0), scl=(1.0, 1.0, 1.0),
                       follow=False, world=True, once=False)) for k, p in enumerate(efls)]
    spec = dict(arc=SRC_4U, stage_unpacked=[], mef=MEF, em_efl='effect\\efl\\em\\em010\\none_', groups={}, extra=[],
                lmts=[], pel='effect\\pel\\em\\em010_scratch', soil=efl4u2gu.M19A03_AREA_SOIL, list2=gu_list2,
                extra2=extra2, solid_fills={CLOUD_MODEL: CLOUD_SOLID_FILL}, blend_fills={CLOUD_MODEL: CLOUD_BLEND_FILL})
    log = []
    out = efl4u2gu.effect_set(spec, log)
    out.pop((spec['pel'], T_PEL))
    assert {p for (p, t) in out if t == T_EFL} == set(efls), sorted(out)
    notes += ['  ' + l for l in log if l.startswith(('EFL', 'MODEL', 'MISSING'))]
    notes.append('  %s: colourless BSSolid groups 0 / 1 (em010_000) at vertex %s, colourless blended group 3 '
                 '(em010_202) at %s = Capcom\'s %s' % (CLOUD_MODEL.split('\\')[-1], CLOUD_SOLID_FILL,
                                                       CLOUD_BLEND_FILL, CLOUD_GU.split('\\')[-1]))
    return [(p, t, d) for (p, t), d in out.items()]


def effects(G, gfile, gman, notes):
    """([(path, type, data)] of his converted files (before the PEL u in the arc), [his shot and glow EFL copies, the
    PEL u] (after the GU files they name), {manifest field: (path, type)})"""
    _, s4 = arcpack.read(open(SRC_4U, 'rb').read())
    _, s9 = arcpack.read(open(SRC_4U_PARENT, 'rb').read())
    S, S9 = {(p, t): d for p, t, d in s4}, {(p, t): d for p, t, d in s9}
    check_4u(S, S9)
    check_masks(S, S9)
    check_charge(S)
    check_module()
    check_cloud_model(dict(efl4u2gu.sources(SRC_4U, [])), G)
    copies, _, his_glow = his_efls(S, S9, G, notes)   # his shot / glow EFLs in 4U's colour (docstring, screen rule)
    gu_pel = gfile(PEL_FIELD)
    assert G[(PEL_GU, T_PEL)] == gu_pel, 'manifest field 17 is no longer GU em009_00u'
    lists = efl4u2gu.pel_lists(gu_pel)
    assert lists[0][0] == 0
    l1, l2 = records(*lists[1]), records(*lists[2])
    assert not any(p == GLOW_EFL for p, _ in l2), 'a GU list-2 record names the glow'

    # list 1: the mouth glow (em009_00_000) -> his copy; record colours by the screen rule (on: 280 only)
    done = {}
    for x, (p, r) in enumerate(l1):
        if p != GLOW_EFL: continue
        old = rgba(r)
        assert r[REC_MODE] == 3 and factor(r) == 1.0, ('GU glow record mode / factor', rid(r))
        new = struct.pack('<I', his_colour(struct.unpack('<I', old)[0], his_glow))
        r[REC_RGBA:REC_RGBA + 4] = new
        l1[x][0] = p.replace(*SHOT_COPY)
        done[rid(r)] = r[REC_ON]
        notes.append('  PEL u list 1 id %d (%s -> his copy): colour switch %s, colour GU %s -> %s (screen rule, his 4U '
                     'glow %s)' % (rid(r), p.split('\\')[-1], 'on' if r[REC_ON] else 'off (unused)', old.hex(),
                                   new.hex(), his_glow.hex()))
    assert done == GLOW_SWITCH, ('GU\'s em009_00_000 records changed', done)

    # list 2: his shot colour, his cloud EFLs
    for i, kfs in SHOT_POSTS.items():
        assert all(i in ef_ids(G, k) for k in kfs), ('GU shell kinds no longer post list-2 id', i)
    for i, (_, kfs, _, _) in CLOUD_IDS.items():
        assert all(ef_ids(G, k) == {i} for k in kfs), ('GU cloud kinds no longer post list-2 id', i)
    cloud_efls = sorted({cloud_fx(hk)[0] for _, _, _, hk in CLOUD_IDS.values()})
    by = {rid(r): x for x, (p, r) in enumerate(l2)}
    for i, name in SHOT_IDS.items():
        p, r = l2[by[i]]
        assert p == 'effect\\em\\em009\\' + name and rgba(r)[:3] == GYP_SHOT_RGB and factor(r) == 1.0, (i, p)
        assert r[REC_ON] == 0, ('GU shot record with its colour switch on: the copies\' colour rule', i)
        r[REC_RGBA:REC_RGBA + 3] = HIS_SHOT_RGB
        l2[by[i]][0] = p.replace(*SHOT_COPY)
        notes.append('  PEL u list 2 id %d (%s -> his copy %s): colour %s -> %s (4U code colour), switch off as GU\'s '
                     '(unused)' % (i, name, name.replace(*SHOT_COPY), GYP_SHOT_RGB.hex(), HIS_SHOT_RGB.hex()))
    for i, (name, _, _, hk) in CLOUD_IDS.items():
        p, r = l2[by[i]]
        assert p == 'effect\\em\\em009\\' + name, (i, p)
        path, mask = cloud_fx(hk)
        if hk in CLOUD_MASK_4U: mask = CLOUD_MASK_4U[hk][0]   # flat ground; a slope by code (docstring)
        old = (rgba(r).hex(), factor(r), struct.unpack_from('<I', r, REC_MASK)[0])
        struct.pack_into('<I', r, REC_MASK, mask & 0xFFFFFFFF)
        r[REC_RGBA:REC_RGBA + 4] = NEUTRAL[0]
        struct.pack_into('<f', r, REC_FACTOR, NEUTRAL[1])
        l2[by[i]][0] = path
        notes.append('  PEL u list 2 id %d: GU %s (tint %s at %.1f, mask %08x) -> his %s (4U uShell037 kind %d), mask '
                     '%08x, no tint' % (i, name, old[0], old[1], old[2], path.split('\\')[-1], hk, mask & 0xFFFFFFFF))
    # list 2: his charged crest's effect, appended (docstring; module/em009_01.c section 6 posts it)
    assert CHARGE_ID not in by, ('list-2 id taken', CHARGE_ID)
    tid, tpath = CHARGE_TAIL_FROM
    gp, gr = l2[by[tid]]
    assert gp == tpath and struct.unpack_from('<h', gr, REC_ID + 2)[0] == CHARGE_JOINT, ('GU record', tid, gp)
    rec = efl4u2gu.pel_record(CHARGE_EFL, dict(id=CHARGE_ID, joint=CHARGE_JOINT, k=-1, pos=CHARGE_POS,
                                               rot=(0.0, 0.0, 0.0), scl=(1.0, 1.0, 1.0), follow=True, once=True), S)
    (path, r), = records(1, rec)
    T0 = 2 + 0x34
    # GU's tail = efl4u2gu's one-shot follow tail but for +0x38 (0: the joint's rotation, not the body's)
    assert [k - 2 for k in range(T0, len(r)) if r[k] != gr[k] and not REC_MASK <= k < REC_MASK + 4] == [0x38], tid
    r[T0:] = gr[T0:]
    struct.pack_into('<I', r, REC_MASK, 0xFFFFFFFF)
    assert r[2 + efl4u2gu.PEL_COLOUR_ON] == 0, 'GU tail with a colour override: em010_201 keeps its unit colours'
    l2.append([path, r])
    notes.append('  PEL u list 2 id %d (new): his %s on joint %d, offset %s, mask -1, GU record %d\'s tail (4U slot 48 '
                 'request (%d, %d), his charged crest)' % (CHARGE_ID, CHARGE_EFL.split('\\')[-1], CHARGE_JOINT,
                                                            CHARGE_POS, tid, CHARGE_FX['group'][2],
                                                            CHARGE_FX['element'][2]))
    pel = b'PEL\0' + struct.pack('<III', 15, 0, len(l1)) + body(l1) + struct.pack('<I', len(l2)) + body(l2)
    back = efl4u2gu.pel_lists(pel)
    assert back[1][0] == lists[1][0] and back[2][0] == lists[2][0] + 1 and [rid(r) for _, r in records(*back[2])] == \
        [rid(r) for _, r in records(*lists[2])] + [CHARGE_ID], 'PEL u layout'
    files = converted(cloud_efls + [CHARGE_EFL], lists[2], notes)
    # copies: after GU's kept files, with the PEL u (the GU files they name load first)
    notes.append('effects: PEL u %s = GU em009_00u (lists 1 / 2: %d / %d records) with his colours and cloud EFLs, + '
                 'his charged crest\'s record; %d converted 4U files' % (PEL_U, lists[1][0], lists[2][0], len(files)))
    return files, copies + [(PEL_U, T_PEL, pel)], {PEL_FIELD: (PEL_U, T_PEL)}
