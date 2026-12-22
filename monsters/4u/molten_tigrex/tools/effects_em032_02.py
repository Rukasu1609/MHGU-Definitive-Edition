"""effects_em032_02.py : Molten Tigrex's own motion effects and sounds for build_em032_02_arc.py (GU Tigrex variant 2,
em 0x220). Interface as Brute's effects_em032_01.py:
  effects(gfile, gpath, notes) -> (files, late, fields)   his PEL u (field 17) + PSLs of motion banks 0 / 2 (18 / 20)
  sounds(gfile, gpath, notes)  -> (files, late, fields)   his sound request + bank (field 13) + his 3 waves
  code_fx()  -> [(EFL path, record)]   his code / shell posted records (already in his PEL u list 2 by effects())
  rock_pts(gfile, gpath, notes) -> (path, type, data)   his tied SE list (GU's + his rock records' rows; field 15)
  b0_table() -> {PEL id: b0}           his motion records 4U gates by bit b0 of this+0xca8 (for module/b0gate.c)
gfile(k) / gpath(k) = GU em032_00's file / (path, type) of manifest field k. files go before the GU files in the arc,
late after them (they name GU files); run tools/snd4u2gu.py sound_order over the finished list (Ash's builder).
C = read in 4U / GU code or data, S = strong inference, G = guess. 4U = MH4U v1.1, GU = MHGU 1.4.

4U facts (C, asserted in check_4u):
- em080.arc ships Tigrex's motions enemy\\em011\\mot\\em011_0..3 byte for byte (em011.arc's); their LMT effect slots name
  the MEF ids of all three species, and each species' MEF decides what plays. Molten's MEF em080_0 / em080_1 against
  Tigrex's em011_0: the common records (MEF groups 6 / 8 / 13 / 0 = 4U's qe / cm dust, roar, ground files) are
  Tigrex's (some only differ in flag bits); every Tigrex record of group 11 (Tigrex's own em011_NNN files) is a group-80
  record in Molten's (his own em080_NNN, same file numbers), several with an element mask k and a b0 gate, plus
  em080_1's own 3010..3042 (b0 2, his "Gekkou" variants) and Brute's 2001..2004 (group 12, em012_000 / 002).
- em080_000 / 012 / 016 are byte-identical to Tigrex's em011_000 / 012 / 016: Tigrex's effects. GU replaced those on
  Tigrex (em011_012 at 0x00e / 0x00f -> GU PEL u 350 cm202_001; em011_016 at 0x211 / 0x212 -> nothing), so they stay
  GU's (the user's rule "GU effects on same animations"); records 21 (012) and 32 / 33 (016) are left out. Records no
  4U animation plays (11, 13, 29, 1009, 3025, 3026) are left out too.
- His code posts: uEm011 calls no flat-table effect post (0xc088d8 / 0xc0a2f8) in 0x705000..0x716fff; its one
  0xc08628 post (0x714e50) is Apex-only (W+0x1c0 == 121, group 90). uShell041 (vtable 0xe6e480, DTI 0x10bc14c)
  creates at its start (slot 0xc85da4: 0xc0a2f8 with the sub-kind table 0x102fe80) a live effect it keeps at +0x274
  (local space, 0xc4800c(., 1)) and stops at its end (0xc8615c -> 0xc470dc): sub-kind 0 = flat group 62 element 19
  = em080_020, sub-kind 1 = group 0 element 0 = 4U's common cm000_000 (not his file; left to the shells' port).
  So em080_020 is his one code-posted file from uShell041: PEL u list 2 record CODE_FX_ID (code_fx()).
  em080_002 / 003 / 004 (no MEF record) are his 7/58 rock's (0.1.4, C): 4U 7/58 frame 70 posts 0x7137c4 = uShell001
  kind 19, whose effect entries are flat group 62 elements 4 (flight) / 6 / 5 (impacts), mask 1, scale 1.0
  (uShell001's static tables, emulated init). They are list 2 records ROCK_FX on the post flags of GU kind 1's
  records 0 / 30 (rock_tails), tied to GU's rock sounds by his PTS copy (rock_pts); shells_em032_02.rock_family
  names them. Intensity: em080_002 has one unit at level 0, em080_003 / 004 mix soil dust and own fire units (C):
  baked whole, the mixed-file rule (INTENSITY_1X unchanged).
- Sounds: em080.arc ships Tigrex's em011 bank / request / call; the bank's group 20 holds em080_fx_spark / bomb /
  blast at notes 3 / 4 / 5, requested by 207 (spark, -4 dB, w7 low = 208: chains to the bomb), 208 (bomb), 209 / 210
  (blast, -7 dB). uShell041 posts 209 / 210 on the shell (0xc8610c / 0xc8611c, 0x304d3c); 4U's sound call posts 207
  in 28 records (bank 0: 9..13, 31..33, 40, 62, 65..67; bank 2: 1, 2, 4, 5, 9..11, 15, 16, 26, 27, 29, 31, 34, 35)
  behind the call's condition command 0x140 (66, 0, 1) (97 of them in 4U's call).
GU facts (C, asserted): em032_00 has none of the three waves, no request 207..210 and its bank group 20 has notes 0
/ 6 only; GU's sound call has no condition 66 left (it kept 2 / 1 / 100). GU rebuilt Tigrex's own effects: PEL u list
1 records 200 / 230 / 260 / 290 (em032_00_000, the claws on 0x205 / 0x21a / 0x21b / 0x21d) and 320 (em032_00_008 on
0x204 / 0x209) where 4U Tigrex plays em011_005 / 008 / 009 / 014; everything else in GU's PSLs is common (PEL c
cm2xx dust / roar, PEL u cm202_050 / cm202_001).

What this builds:
- PEL u em032_02u = GU em032_00u + his records in list 1 (ids: 4U id + 4000 for 4U ids < 1000, else the 4U id: GU's
  list 1 uses 10..13 / 20) + CODE_FX in list 2. EFLs converted with efl4u2gu (resources under their 4U paths,
  hide_grey_models 'chunks' as every port, mef_rotation as Brute): em080 files with the 4U Tower Summit area colour
  (m07a01d-col +0xd0: his quests are all there, Black Gravios' volcano_soil method); em012_000 / 002 with Brute's
  settings (default soil), so both ports ship the same bytes under those shared 4U paths.
- PSLs: GU's of banks 0 and 2 (others unchanged, GU's), per animation: GU's common slots stay except its dust slots
  that stand for 4U Tigrex's own records (DROP_GU_C, 0.1.1, the user's option (a)); GU's own Tigrex slots
  (records naming em032_00_*: 200 / 230 / 260 / 290 / 320) go where his own records replace them (4U plays no group-11
  record on Molten: REPLACE_GU_OWN); his slots added at 4U's frames (PSL kind 4 = PEL u list 1). Entries past GU's
  bank-2 count (0x21f / 0x222 / 0x223 / 0x228) are added as Brute does (GU's LMT has those animations, frames
  asserted equal).
- Sound: request + bank = GU em032_00's under sound\\se\\em\\em032_02\\snd_em032_02 (Ash Kecha Wacha's pattern): the
  three 4U waves (lossless, snd4u2gu) appended to GU's bank group 20 with 4U's entries, 4U's requests 207..210
  converted (snd4u2gu.req_ent_gu: Capcom's -2 dB re-level, G) in id order. GU's sound call stays: 207 on his motions
  needs either an own call with 4U's conditional events or a module post with the b0-2 gate (OPEN, see sounds()).
Not built here (module / shell side): the b0 gates (b0_table), the posts of CODE_FX, sound 207 on the motions.
"""
import os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import paths   # noqa: E402
sys.path.insert(0, paths.GU_PY)
import arcpack, efl4u2gu, snd4u2gu as S4   # noqa: E402

BS = '\\'
SRC_4U = os.path.join(ROOT, 'dump', '4u', 'romfs', 'data', 'em080.arc')
SRC_4U_TIGREX = os.path.join(ROOT, 'dump', '4u', 'romfs', 'data', 'em011.arc')
SRC_4U_BRUTE = os.path.join(ROOT, 'dump', '4u', 'romfs', 'data', 'em012.arc')
MEM_4U = os.path.join(ROOT, 'dump', '4u', 'exefs_v11', 'mem.bin')       # 4U code + data, flat from 0x100000
GU_ARC = '/nativeNX/arc/enemy/em032_00.arc'
T = efl4u2gu.T
T_PEL, T_PSL, T_LMT, T_MEF, T_EFL = T['PEL'], T['PSL'], T['LMT'], T['MEF'], T['EFL']
PEL_GU, PEL_U = BS.join(['effect', 'pel', 'em', 'em032_00u']), BS.join(['effect', 'pel', 'em', 'em032_02u'])
PEL_FIELD = 17
PSL_FIELD0, LMT_FIELD0 = 18, 4                   # manifest fields 18..21 = PSLs of banks 0..3, 4..7 = motion banks
PSL_GU = BS.join(['effect', 'psl', 'enemy', 'em032', 'em032_00', 'mot', 'em032_00_%d'])
PSL_OURS = BS.join(['effect', 'psl', 'enemy', 'em032', 'em032_02', 'mot', 'em032_02_%d'])
LMT_4U = BS.join(['enemy', 'em011', 'mot', 'em011_%d'])
MEF_HIS = [BS.join(['effect', 'mef', 'em', 'em080_0']), BS.join(['effect', 'mef', 'em', 'em080_1'])]
MEF_TIGREX = BS.join(['effect', 'mef', 'em', 'em011_0'])
EFL80 = BS.join(['effect', 'efl', 'em', 'em080', 'em080_%03d'])
EFL11 = BS.join(['effect', 'efl', 'em', 'em011', 'em011_%03d'])
EFL12 = BS.join(['effect', 'efl', 'em', 'em012', 'em012_%03d'])
GROUP_EFL = {80: EFL80, 12: EFL12}               # MEF group -> his EFL family (11 = Tigrex's, not his)
TIGREX_SAME = (0, 12, 16)                        # em080_NNN byte-identical to em011_NNN (asserted)
# his own motion records some 4U animation plays (asserted against the MEFs and LMTs)
OWN_IDS = (2, 3, 10, 12, 14, 15, 16, 17, 18, 19, 20, 22, 23, 24, 27, 28, 2001, 2002, 2003, 2004, 3010, 3011, 3021,
           3022, 3023, 3024, 3030, 3031, 3040, 3041, 3042)
OWN_BANKS = (0, 2)                               # motion banks where they play
REPLACE_GU_OWN = True                            # GU's own Tigrex slots out where his records replace them
KIND_U1 = 4                                      # PSL kind: PEL u list 1 (C, Red Khezu)
KIND_C = 3                                       # PSL kind: PEL c (GU's common dust records)
# 4U's Intensity (unit +0x18 bits 12-15 = x2 / x4, C: efl4u2gu UNIT_INTENSITY) baked into the colours (0.1.1, USER
# 2026-12-14 "wie in mh4u", study-molten-effects.md 1): without it his fire drew at 1/2 .. 1/4 of 4U's brightness.
# Kept at 1x: the four files that hold only soil dust (C, audit-effect-intensity.md), as the other ports' dust rule.
# The mixed files (em080_005 / 006 / 008 / 009 / 014, em012_002) bake whole: their dust units go x2 too, which is
# 4U's drawn value (C). Note: em012_002 / em012_000 share their 4U paths with Brute's arc, which bakes nothing, so
# Molten's em012_002 now differs from Brute's (no quest has both: S).
INTENSITY_1X = ('em012_000', 'em080_007', 'em080_010', 'em080_011')
SOLID_FILL = (127, 127, 127, 255)                # BSSolid colourless meshes at 1x (the recent ports' fill, C: 255 = 2x)
# GU's PEL c dust slots that are Capcom's GU versions of 4U TIGREX's own records (em011_006 / 007 / 010 / 014 = recs
# 2 / 3 / 16 / 19 / 20 / 27 / 28), which Molten's 4U MEF replaces by his own (em080_006 / 007 / 010 / 014, C: MEF
# group 80 on the same ids, check_4u) or, for the b0-1 records 2 / 3 / 27 / 28, by nothing (4U never sets bit 1 in
# those actions, C). Keeping them drew GU's brown Tigrex step dust over / instead of his own: USER 2026-12-14 option
# (a) "wie in mh4u": these slots go out (study-molten-effects.md 3, match2: category C only). Slots whose GU dust also
# stands for a 4U common record (category A: 0xc 20 / 21, 0xd 21, 0x28 20, 0x44 1) and the GU-only ones (D: roar
# cm202_050, cm202_000 j4, cm202_070, cm200_067) stay (S: one GU slot, two 4U meanings). {(bank, anim): PEL c ids}
DROP_GU_C = {
    (0, 0x9): (0, 1), (0, 0xa): (46,), (0, 0xb): (46, 47), (0, 0xd): (20,), (0, 0x1f): (20, 2), (0, 0x20): (20, 21, 3),
    (0, 0x21): (46, 47), (0, 0x26): (61,), (0, 0x28): (21, 60), (0, 0x30): (0, 1), (0, 0x3b): (1,), (0, 0x3e): (21,),
    (0, 0x41): (3, 20), (0, 0x42): (1,), (0, 0x43): (0,), (0, 0x44): (0,), (0, 0x48): (0, 1), (0, 0x4b): (0, 1),
    (2, 0x01): (20, 21), (2, 0x02): (20, 21), (2, 0x04): (46, 47), (2, 0x07): (2, 3), (2, 0x08): (60,),
    (2, 0x09): (46, 47), (2, 0x0b): (0, 1), (2, 0x0d): (0, 1), (2, 0x0f): (0, 1), (2, 0x10): (0, 1), (2, 0x19): (1, 60),
}
ENTRY_DATA = 0x144
REC_ID = 2 + 0x30
# 4U flat effect table 0xef895c: group 62 = Molten (em012_000, em012_002, em080_000 .. 016, em080_020)
FLAT_TABLE, FLAT_GROUP = 0xef895c, 62
SHELL041_FX = 0x102fe80                          # uShell041 sub-kind -> (group, element) bytes
CODE_FX_ID = 6219                                # 6200 + flat element: em080_020, uShell041 sub-kind 0
# his 7/58 rock (4U uShell001 kind 19, effect entries {62, 4 / 6 / 5, mask 1}, scale 0x101b214 = 1.0, C): 6200 + flat
# element = em080_002 (flight), em080_004 / em080_003 (impacts); shells_em032_02.ROCK_FX names them in his ef018.
# Each takes the post flags (+0x34..+0x47) of the GU record its slot had in GU kind 1 (ROCK_TAIL_FROM: flight 0 =
# cm202_200, impacts 30 = cm202_250, C), and his PTS copy ties GU's sounds of those records to them (rock_pts).
ROCK_FX = {6204: (2, 0), 6206: (4, 30), 6205: (3, 30)}   # id: (flat element - 2 = em080 file, GU record)
PTS_FIELD = 15
PTS_GU, PTS_U = BS.join(['sound', 'pts', 'em', 'em032_00u']), BS.join(['sound', 'pts', 'em', 'em032_02u'])
T_PTS = 0x4541367C
PTS_OBJ, PTS_UID, PTS_REQ = 60, 17, 33           # Emerald's / Ash's pts_rows layout (C there)
TAIL = (2 + 0x34, 2 + 0x48)                       # a list record's post flags (record = 2 + 160-byte state)
# 4U Tower Summit summit area (his 4 quests' area, C quest +0xC4 = 7, spawn area 1)
TOWER_COL = ('/loc/data/m07a01.arc', BS.join(['stage', 'm07d', 'm07a01d', 'sdl', 'm07a01d-col']))
M19_COL = os.path.join(ROOT, 'dump', '4u', 'm19_unpacked', 'm19a03', 'stage', 'm19d', 'm19a03d', 'sdl', 'm19a03d-col.4c0db839')


def pel_id(i4):
    return 4000 + i4 if i4 < 1000 else i4


def records(n, body):
    """[[path, bytearray 162 B]] of a PEL list"""
    out, i = [], 0
    for _ in range(n):
        L = body[i]
        out.append([body[i + 1:i + 1 + L].decode('ascii'), bytearray(body[i + 1 + L:i + 1 + L + 162])])
        i += 1 + L + 162
    assert i == len(body), 'PEL list layout'
    return out


def rid(r): return struct.unpack_from('<H', r, REC_ID)[0]


def psl_entries(d):
    """[(header 16 B, data 0x144 B, runs [(bits, frames)]) or None] of a PSL v2 (Red Khezu's effects_em003_01.py)"""
    assert d[:4] == b'PSL\0' and struct.unpack_from('<H', d, 4)[0] == 2, 'not a PSL v2'
    n = struct.unpack_from('<H', d, 6)[0]
    out = []
    for o in struct.unpack_from('<%dI' % n, d, 8):
        if not o:
            out.append(None); continue
        head = bytearray(d[o:o + 16])
        da = struct.unpack_from('<I', head, 8)[0]
        head[8:12] = bytes(4)
        nr, ra = struct.unpack_from('<II', d, da + ENTRY_DATA)
        out.append((bytes(head), d[da:da + ENTRY_DATA], [struct.unpack_from('<II', d, ra + 8 * k) for k in range(nr)]))
    return out


def psl_build(entries):
    """a PSL v2 from psl_entries' form (efl4u2gu.build_psl's layout)"""
    n = len(entries)
    pos = (8 + 4 * n + 15) & ~15
    offs, blob = [], bytearray()
    for e in entries:
        if not e:
            offs.append(0); continue
        head, data, runs = e
        ent_at = pos + len(blob)
        data_at = ent_at + 16
        ev_at = data_at + len(data) + 8
        h = bytearray(head)
        struct.pack_into('<I', h, 8, data_at)
        blob += h + data + struct.pack('<II', len(runs), ev_at) + b''.join(struct.pack('<II', b, f) for b, f in runs)
        while len(blob) % 16: blob += b'\0'
        offs.append(ent_at)
    head = b'PSL\0' + struct.pack('<HH', 2, n) + struct.pack('<%dI' % n, *offs)
    return head + b'\0' * (pos - len(head)) + bytes(blob)


def expand(runs):
    out = []
    for b, f in runs: out += [b] * f
    return out


def compress(bits):
    runs = []
    for b in bits:
        if runs and runs[-1][0] == b: runs[-1][1] += 1
        else: runs.append([b, 1])
    return [tuple(r) for r in runs]


def lmt_frames(d, i):
    import lmt
    anims = lmt.anims(d)
    if i >= len(anims) or not anims[i]: return None
    return struct.unpack_from('<I', d, anims[i] + 8)[0]


def arc_dict(path):
    return {(p, t): d for p, t, d in arcpack.read(open(path, 'rb').read())[1]}


def mem4u():
    m = open(MEM_4U, 'rb').read()
    u32 = lambda a: struct.unpack_from('<I', m, a - 0x100000)[0]

    def cstr(a):
        o = a - 0x100000
        return m[o:m.index(b'\0', o)].decode('ascii')
    return m, u32, cstr


def check_4u(S, notes):
    """the 4U facts of the docstring; -> ({4U id: (EFL path, MEF record)} of his own used records, motion slots
    {bank: {anim: (frames, remap, events)}})"""
    S11, S12 = arc_dict(SRC_4U_TIGREX), arc_dict(SRC_4U_BRUTE)
    for b in range(4):
        assert S[(LMT_4U % b, T_LMT)] == S11[(LMT_4U % b, T_LMT)], 'em080.arc\'s motions are no longer Tigrex\'s'
    for p, t in S:
        if p.startswith(BS.join(['effect', 'efl', 'em', 'em012'])) or p.startswith(BS.join(['effect', 'base', 'em',
                                                                                             'em012'])):
            assert S12.get((p, t)) == S[(p, t)], ('em080.arc\'s Brute file differs from em012.arc\'s', p)
    same = sorted(n for n in range(32) if (EFL80 % n, T_EFL) in S and S11.get((EFL11 % n, T_EFL)) == S[(EFL80 % n,
                                                                                                         T_EFL)])
    assert tuple(same) == TIGREX_SAME, ('em080 EFLs equal to Tigrex\'s changed', same)
    his = {}
    for m in MEF_HIS:
        for r in efl4u2gu.mef_records(S[(m, T_MEF)]):
            assert r['id'] not in his, ('MEF id twice', r['id'])
            his[r['id']] = r
    tig = {r['id']: r for r in efl4u2gu.mef_records(S11[(MEF_TIGREX, T_MEF)])}
    assert not any(r['grp'] in (80, 12) for r in tig.values()), 'Tigrex\'s MEF names a Molten / Brute file'
    for i, r in his.items():                     # his group-80 records sit on Tigrex's group-11 ids, file for file
        if r['grp'] == 80 and i in tig:
            assert tig[i]['grp'] == 11 and tig[i]['file'] == r['file'] and tig[i]['joint'] == r['joint'], i
        if i in tig and r['grp'] not in (80, 12):
            assert (tig[i]['grp'], tig[i]['file']) == (r['grp'], r['file']), ('a common record moved', i)
    assert not any(r['grp'] == 11 for r in his.values()), 'Molten\'s MEF names a Tigrex em011 file'
    slots, used = {}, set()
    for b in range(4):
        slots[b] = {}
        for e in efl4u2gu.lmt_events(S[(LMT_4U % b, T_LMT)]):
            if not e or not e[2]: continue
            a, frames, remap, evs = e
            on = expand(evs)
            slots[b][a] = (frames, remap, on)
            for k, r in enumerate(remap):
                if r in his and any(x >> k & 1 for x in on):
                    used.add((r, b))
    own = {}
    for i, r in sorted(his.items()):
        fam = GROUP_EFL.get(r['grp'])
        if not fam or (r['grp'] == 80 and r['file'] in TIGREX_SAME): continue
        if not any(i == u for u, _ in used): continue
        assert (fam % r['file'], T_EFL) in S, (i, fam % r['file'])
        own[i] = (fam % r['file'], r)
    assert tuple(sorted(own)) == OWN_IDS, ('his own used records changed', sorted(own))
    assert {b for i, b in used if i in own} == set(OWN_BANKS), 'his records play in other banks now'
    # code posts: flat group 62 = his files; uShell041's sub-kind table names group 62 element 19 (em080_020)
    m, u32, cstr = mem4u()
    arr = u32(FLAT_TABLE + 4 * FLAT_GROUP)
    flat = [cstr(u32(arr + 4 * k)) for k in range(20)]
    assert flat[0] == EFL12 % 0 and flat[2] == EFL80 % 0 and flat[19] == EFL80 % 20, 'flat group 62 changed'
    assert tuple(m[SHELL041_FX - 0x100000:SHELL041_FX - 0x100000 + 4]) == (62, 19, 0, 0), 'uShell041 table changed'
    assert (EFL80 % 20, T_EFL) in S and not any(r['grp'] == 80 and r['file'] == 20 for r in his.values())
    notes.append('4U em080: motions = Tigrex\'s; em080_%s = Tigrex\'s em011 files (GU\'s handling); his own used '
                 'records %s; uShell041 sub-kind 0 posts em080_020 (flat 62/19)' % (
                     '/'.join('%03d' % n for n in TIGREX_SAME), list(OWN_IDS)))
    return own, slots


def tower_soil(notes):
    """RGBA area colour: 4U Tower Summit's summit area (m07a01d-col +0xd0, the Battlequarters' layout), as Black
    Gravios' volcano_soil"""
    import ctr, re
    ref = open(M19_COL, 'rb').read()
    n, _ = ctr.main_ncch(efl4u2gu.ROM_4U)
    arc, path = TOWER_COL
    d = [d for p, t, d in arcpack.read(n.romfs_reader().read(arc))[1] if p == path]
    assert len(d) == 1 and len(d[0]) == len(ref) and re.findall(rb'[ -~]{4,}', d[0]) == re.findall(rb'[ -~]{4,}', ref), \
        'm07a01d-col layout'
    soil = bytes(round(255 * x) for x in struct.unpack_from('<4f', d[0], 0xd0))
    notes.append('effect area colour: 4U Tower Summit area 1 soil %s' % (tuple(soil),))
    return soil


def code_fx():
    """[(EFL path, record)] of his code posts (PEL u list 2): uShell041 sub-kind 0's live effect em080_020, posted on
    the shell (target = the shell, follows it; 4U keeps it until the shell ends: PEL_TAIL_PREV restarts it until
    stopped). effects() puts them in; the shells' module posts CODE_FX_ID."""
    z = (0.0, 0.0, 0.0)
    return [(EFL80 % 20, dict(id=CODE_FX_ID, joint=-1, k=-1, pos=z, rot=z, scl=(1.0, 1.0, 1.0), follow=True))] + [
        (EFL80 % f, dict(id=i, joint=-1, k=-1, mask=1, pos=z, rot=z, scl=(1.0, 1.0, 1.0), follow=(g == 0)))
        for i, (f, g) in sorted(ROCK_FX.items())]


def rock_tails(gu_list2, mine):
    """his rock records (code_fx) with the post flags of their GU kind-1 records (ROCK_FX): (n, body) of list 2"""
    gu = {rid(r): r for _, r in records(*gu_list2)}
    out = records(*mine)
    done = []
    for rec in out:
        i = rid(rec[1])
        if i not in ROCK_FX: continue
        g = gu[ROCK_FX[i][1]]
        assert struct.unpack_from('<I', g, TAIL[1])[0] == 1, ('GU record %d mask' % ROCK_FX[i][1])
        rec[1][TAIL[0]:TAIL[1]] = g[TAIL[0]:TAIL[1]]
        done.append(i)
    assert sorted(done) == sorted(ROCK_FX), done
    return mine[0], b''.join(bytes([len(p)]) + p.encode('ascii') + bytes(r) for p, r in out)


def head_break_fx(n, body):
    """list 2 + the break effect of his head at count 3 (build_em032_02_arc.head_break). GU posts common effect 6 + 5 *
    part + count at a break (0xa44e8 -> 0xa3e98): list-2 record 1000 + 5 * part + count - 1, whose tied SE row (1000..1039
    all there, em032_00u) is the break sound. GU Tigrex's PEL has only his own counts (head 2: 1001; claws 1020 / 1030);
    Grimclaw's (em032_04u, counts 3) has 1002 / 1022 / 1032 (C, data). 1002 = a copy of 1001."""
    recs = records(n, body)
    src = [(p, r) for p, r in recs if rid(r) == 1001]
    assert len(src) == 1 and not [r for _, r in recs if rid(r) == 1002], 'GU em032_00u head break records changed'
    p, r = src[0][0], bytearray(src[0][1])
    struct.pack_into('<H', r, 2 + 0x30, 1002)
    return n + 1, body + bytes([len(p)]) + p.encode('ascii') + bytes(r)


def pts_rows(d):
    root = 0x18 + struct.unpack_from('<I', d, 0x14)[0]
    at = root + 8 + 8 + 6 + 4 + 8 + 5
    n = struct.unpack_from('<I', d, at)[0]
    first = at + 4
    assert first + PTS_OBJ * n == len(d) and struct.unpack_from('<I', d, 8)[0] == n + 2
    objs = [d[first + PTS_OBJ * k:first + PTS_OBJ * (k + 1)] for k in range(n)]
    assert all(struct.unpack_from('<HHI', o, 0)[1:] == (2 + k, 56) for k, o in enumerate(objs))
    return root, at, objs


def pts_row(o): return o[12], struct.unpack_from('<H', o, PTS_UID)[0], struct.unpack_from('<H', o, PTS_REQ)[0]


def rock_pts(gfile, gpath, notes):
    """(path, type, data): his tied SE list = GU em032_00u's + for each rock record a copy of every row GU ties to its
    GU record (ROCK_FX; Ash's ash_pts pattern). The motion records' rows stay GU's, so field 15 can name it"""
    assert gpath(PTS_FIELD) == (PTS_GU, T_PTS), 'field 15 is no longer GU em032_00u\'s tied SE list'
    gu = gfile(PTS_FIELD)
    root, at, objs = pts_rows(gu)
    new = []
    for i, (_, g) in sorted(ROCK_FX.items()):
        src = [o for o in objs if pts_row(o)[:2] == (2, g)]
        assert src and not [o for o in objs if pts_row(o)[:2] == (2, i)], ('GU tied SE rows of list-2 id', g)
        for s in src:
            o = bytearray(s)
            struct.pack_into('<H', o, 2, 2 + len(objs) + len(new))
            struct.pack_into('<H', o, PTS_UID, i)
            new.append(bytes(o))
    grow = PTS_OBJ * len(new)
    out = bytearray(gu) + b''.join(new)
    struct.pack_into('<I', out, 8, len(objs) + len(new) + 2)
    struct.pack_into('<I', out, at, len(objs) + len(new))
    for o in (root + 4, root + 8 + 8 + 6 + 4 + 4):                 # root size, mData object size
        struct.pack_into('<I', out, o, struct.unpack_from('<I', out, o)[0] + grow)
    _, _, objs2 = pts_rows(bytes(out))
    assert objs2[:len(objs)] == objs and len(objs2) == len(objs) + len(new)
    notes.append('tied SE %s = GU em032_00u + rows %s' % (PTS_U, [pts_row(o) for o in new]))
    return PTS_U, T_PTS, bytes(out)


def b0_table():
    """{his PEL u list-1 id: 4U b0} for the records 4U posts only while bit b0 of this+0xca8 is set (MEF byte 0; the
    porting guide 'MEF byte 0 gates the post'). GU's PSL posts them on every play: without a module gate (core
    module/b0gate.c) the b0 1 and b0 2 variants of one slot draw together. S: b0 2 = the bit Molten's 4U handlers
    set at 0x71628c (this+0xca8 |= 4; GU keeps it at e376d0, study row 6); which actions set bit 1 / 2: tools/gate4u.py
    (needs a PORTS entry for molten_tigrex: em080, 80, uEm011, em032_02)."""
    S = arc_dict(SRC_4U)
    out = {}
    for m in MEF_HIS:
        for r in efl4u2gu.mef_records(S[(m, T_MEF)]):
            if r['id'] in OWN_IDS and r['b0']: out[pel_id(r['id'])] = r['b0']
    return out


def his_psl(bank, gu_psl, gu_lmt, slots, own, gu_own, notes):
    """GU's PSL of a bank: GU's own Tigrex slots (gu_own ids, kind 4) out where his records replace them, his slots
    added at 4U's frames (docstring)"""
    ents = psl_entries(gu_psl)
    n_gu = len(ents)
    template = next(e for e in ents if e)[0]
    drops = {a: ids for (b, a), ids in DROP_GU_C.items() if b == bank}
    for a in sorted(set(slots[bank]) | set(drops)):
        frames, remap, on4 = slots[bank].get(a, (None, [], []))
        mine = [(k, r) for k, r in enumerate(remap) if r in own and any(x >> k & 1 for x in on4)]
        if a in drops:                           # GU's category-C dust slots out (DROP_GU_C)
            assert ents[a] is not None, ('no GU entry to drop dust from', bank, a)
            head, data, runs = ents[a]
            d = bytearray(data)
            mask = struct.unpack_from('<I', d, 0)[0]
            ids = list(struct.unpack_from('<32H', d, 4))
            kinds = list(struct.unpack_from('<32I', d, 68))
            gbits = expand(runs)
            out_k = [k for k in range(32) if mask >> k & 1 and kinds[k] == KIND_C and ids[k] in drops[a]]
            assert sorted(ids[k] for k in out_k) == sorted(drops[a]), ('GU dust slots changed', bank, a,
                                                                        [ids[k] for k in out_k], drops[a])
            for k in out_k:
                mask &= ~(1 << k)
                ids[k], kinds[k] = 0, 0
                struct.pack_into('<I', d, 196 + 4 * k, 0)
                gbits = [x & ~(1 << k) for x in gbits]
            struct.pack_into('<I', d, 0, mask)
            struct.pack_into('<32H', d, 4, *ids)
            struct.pack_into('<32I', d, 68, *kinds)
            ents[a] = (head, bytes(d), compress(gbits))
            notes.append('  PSL %#x: GU dust (PEL c) %s out (4U Molten: his own record there, or none)' % (
                0x100 * bank + a, sorted(drops[a])))
        if not mine: continue
        fg = lmt_frames(gu_lmt, a)
        assert fg == frames, ('GU\'s animation length differs from 4U\'s', bank, a, fg, frames)
        while len(ents) <= a: ents.append(None)
        had = ents[a] is not None
        if had:
            head, data, runs = ents[a]
            gbits = expand(runs)
        else:
            head = bytearray(template)
            struct.pack_into('<I', head, 0, frames)
            head, data, gbits = bytes(head), bytes(ENTRY_DATA), [0] * (frames - 1)   # GU's runs total frames - 1
        assert struct.unpack_from('<I', head, 0)[0] == frames
        d = bytearray(data)
        mask = struct.unpack_from('<I', d, 0)[0]
        ids = list(struct.unpack_from('<32H', d, 4))
        kinds = list(struct.unpack_from('<32I', d, 68))
        gone = []
        if REPLACE_GU_OWN:
            for k in range(32):
                if mask >> k & 1 and kinds[k] == KIND_U1 and ids[k] in gu_own:
                    gone.append(ids[k])
                    mask &= ~(1 << k)
                    ids[k], kinds[k] = 0, 0
                    struct.pack_into('<I', d, 196 + 4 * k, 0)
                    gbits = [b & ~(1 << k) for b in gbits]
        free = [k for k in range(32) if not mask >> k & 1]
        assert len(free) >= len(mine), ('no free PSL slots', bank, a)
        added = []
        for (k4, r), kg in zip(mine, free):
            mask |= 1 << kg
            ids[kg], kinds[kg] = pel_id(r), KIND_U1
            struct.pack_into('<I', d, 196 + 4 * kg, 0)
            for f in range(len(gbits)):
                if f < len(on4) and on4[f] >> k4 & 1: gbits[f] |= 1 << kg
            added.append(pel_id(r))
        struct.pack_into('<I', d, 0, mask)
        struct.pack_into('<32H', d, 4, *ids)
        struct.pack_into('<32I', d, 68, *kinds)
        ents[a] = (head, bytes(d), compress(gbits))
        notes.append('  PSL %#x: %s entry, + %s%s' % (0x100 * bank + a, 'GU\'s' if had else 'new', added,
                                                     ', GU\'s own %s out' % gone if gone else ''))
    out = psl_build(ents)
    assert psl_entries(out) == ents, 'PSL round trip'
    notes.append('  PSL bank %d: %d entries (GU %d)' % (bank, len(ents), n_gu))
    return out


def convert(spec_extra, soil, list2, extra2, log):
    """efl4u2gu.effect_set over em080.arc for exactly these records (no MEF group resolves: groups {})"""
    spec = dict(arc=SRC_4U, stage_unpacked=[], mef=MEF_HIS[1], em_efl=BS.join(['effect', 'efl', 'em', '-']),
                groups={}, extra=spec_extra, lmts=[], pel=PEL_U, soil=soil, list2=list2, extra2=extra2,
                hide_grey_models='chunks', mef_rotation=True, intensity=True, intensity_skip=INTENSITY_1X,
                solid_fill=SOLID_FILL)
    l = []
    out = efl4u2gu.effect_set(spec, l)
    log += [x for x in l if not x.startswith('MEF id ')]
    return out


def effects(gfile, gman_path, notes):
    """([(path, type, data)] of his converted files (before the GU files), [his PEL u and PSLs] (after them),
    {manifest field: (path, type)}). gman_path(k) = GU em032_00's (path, type) of field k."""
    S = arc_dict(SRC_4U)
    own, slots = check_4u(S, notes)
    assert gman_path(PEL_FIELD) == (PEL_GU, T_PEL), 'manifest field 17 is no longer GU em032_00u'
    gu_lists = efl4u2gu.pel_lists(gfile(PEL_FIELD))
    g1 = records(*gu_lists[1])
    assert gu_lists[0][0] == 0, 'GU em032_00u list 0 not empty'
    gu_own = {rid(r) for p, r in g1 if p.split(BS)[-1].startswith('em032_00_')}
    assert gu_own == {200, 230, 260, 290, 320}, ('GU\'s own Tigrex records changed', sorted(gu_own))
    have = {rid(r) for k in (1, 2) for _, r in records(*gu_lists[k])}
    mine_ids = [pel_id(i) for i in OWN_IDS] + [CODE_FX_ID] + sorted(ROCK_FX)
    assert len(set(mine_ids)) == len(mine_ids) and not set(mine_ids) & have, 'his PEL ids collide with GU\'s'
    log = []
    renum = lambda ids: [(p, dict(r, id=pel_id(i))) for i, (p, r) in sorted(own.items()) if i in ids]
    brute = [i for i in OWN_IDS if own[i][1]['grp'] == 12]
    out12 = convert(renum(brute), efl4u2gu.M19A03_AREA_SOIL, gu_lists[2], [], log)    # Brute's settings
    out80 = convert(renum([i for i in OWN_IDS if i not in brute]), tower_soil(notes), gu_lists[2], code_fx(), log)
    p12 = efl4u2gu.pel_lists(out12.pop((PEL_U, T_PEL)))
    p80 = efl4u2gu.pel_lists(out80.pop((PEL_U, T_PEL)))
    assert p12[2] == gu_lists[2] and p80[2][0] == gu_lists[2][0] + len(code_fx()) and p80[2][1].startswith(
        gu_lists[2][1]), 'list 2 = GU\'s (+ code records)'
    p80 = list(p80)
    p80[2] = head_break_fx(*rock_tails(gu_lists[2], p80[2]))
    files = dict(out12)
    for k, d in out80.items():
        assert files.get(k, d) == d, ('a resource converts differently in the two runs', k)
        files[k] = d
    l1 = g1 + records(*p12[1]) + records(*p80[1])
    pel = gfile(PEL_FIELD)[:8] + struct.pack('<I', 0) + struct.pack('<I', len(l1)) + \
        b''.join(bytes([len(p)]) + p.encode('ascii') + bytes(r) for p, r in l1) + struct.pack('<I', p80[2][0]) + \
        p80[2][1]
    back = efl4u2gu.pel_lists(pel)
    assert [rid(r) for _, r in records(*back[1])] == [rid(r) for _, r in g1] + [pel_id(i) for i in brute] + [
        pel_id(i) for i in OWN_IDS if i not in brute] and back[2] == p80[2]
    assert all(p in {q for q, _ in files} for p, _ in [own[i] for i in OWN_IDS] + code_fx()), 'an EFL is missing'
    late = [(PEL_U, T_PEL, pel)]
    fields = {PEL_FIELD: (PEL_U, T_PEL)}
    for bank in OWN_BANKS:
        k = PSL_FIELD0 + bank
        assert gman_path(k) == (PSL_GU % bank, T_PSL), ('field %d is no longer GU\'s bank-%d PSL' % (k, bank))
        assert gman_path(LMT_FIELD0 + bank)[1] == T_LMT
        late.append((PSL_OURS % bank, T_PSL, his_psl(bank, gfile(k), gfile(LMT_FIELD0 + bank), slots, own, gu_own,
                                                     notes)))
        fields[k] = (PSL_OURS % bank, T_PSL)
    flist = [(p, t, d) for (p, t), d in files.items()]
    notes.append('effects: PEL u %s = GU em032_00u + %d own records (list 1: %s) + code records %d (list 2: '
                 'em080_020) and %s (his 7/58 rock: em080_002 / 004 / 003), 1002 (head break at count 3 = GU 1001); '
                 'PSL banks %s; %d converted 4U files %s' % (
                     PEL_U, len(OWN_IDS), sorted(pel_id(i) for i in OWN_IDS), CODE_FX_ID, sorted(ROCK_FX),
                     list(OWN_BANKS),
                     len(flist), sorted(p.split(BS)[-1] for p, t, _ in flist if t == T_EFL)))
    notes += ['  ' + l for l in log]
    return flist, late, fields


# ------------------------------------------------------------------ sound
REQ_FIELD = 13
PG0 = BS.join(['sound', 'se', 'em', 'em032_00', 'snd_em032_00'])  # GU Tigrex's request + bank (field 13)
PG = BS.join(['sound', 'se', 'em', 'em032_02', 'snd_em032_02'])   # ours (same length)
PG_WAV = BS.join(['sound', 'se', 'em', 'em032_02', 'wav', ''])
P4_BANK = BS.join(['sound', 'se', 'em', 'em011', 'snd_em011'])
P4_WAV = BS.join(['sound', 'se', 'em', 'em011', 'wave', ''])
P4_CALL = BS.join(['sound', 'call', 'em', 'em011'])
WAVES = ('em080_fx_spark', 'em080_fx_bomb', 'em080_fx_blast')
GROUP, NOTES4 = 20, (3, 4, 5)
REQS = (207, 208, 209, 210)
COND_66 = bytes.fromhex('400103000b0000000b00000007000000') + struct.pack('<3H', 66, 0, 1)


def req_gu_build(hdr, ents, strs):
    """GU SRQR bytes from its header (hash kept), 132-byte entries and string table (Ash's sound_em065_01.py)"""
    n = len(ents)
    stab = 0x34 + 132 * n
    blob = b''.join(s.encode('ascii') + b'\0' for s in strs)
    offs, o = [], stab + 4 * len(strs)
    for s in strs:
        offs.append(o); o += len(s) + 1
    end = (stab + 4 * len(strs) + len(blob) + 15) // 16 * 16
    h = struct.pack('<4s7I5I', b'SRQR', 5, n, 0, 0, 0, 0, struct.unpack_from('<I', hdr, 0x1c)[0], stab, end, end, end,
                    end)
    body = h + b''.join(ents) + struct.pack('<%dI' % len(strs), *offs) + blob
    return body + bytes(end - len(body))


def sounds(gfile, gman_path, notes):
    """([his 3 waves] (before the GU files), [bank, request] (after GU's waves they name), {13: request}): docstring"""
    S = arc_dict(SRC_4U)
    from romfs import RomFS
    G = {(p, t): d for p, t, d in arcpack.read(RomFS(paths.GU_ROMFS).read(GU_ARC))[1]}
    assert gman_path(REQ_FIELD) == (PG0, S4.TG['REQ']), gman_path(REQ_FIELD)
    # ---- 4U facts
    b4 = S4.bank_parse(S[(P4_BANK, S4.T4['BANK'])])
    rec = [r for r in b4['recs'] if r[0] == GROUP][0]
    g4 = b4['ents'][rec[2]:rec[2] + (rec[1] & 0x7FF) // 2]
    e4 = {p[len(P4_WAV):]: a for p, _, a in g4}
    assert all(w in e4 and tuple(e4[w][12:15]) == (n, n, n) for w, n in zip(WAVES, NOTES4)), '4U group 20 changed'
    r4 = {w[0] & 0xFFFF: w for w in S4.req4_parse(S[(P4_BANK, S4.T4['REQ'])])['ents']}
    want = {207: 3, 208: 4, 209: 5, 210: 5}
    for k in REQS:
        w = r4[k]
        assert w[7] >> 16 == GROUP and (w[0] >> 16) & 0xFF == want[k] and w[21] == 0, ('4U request %d changed' % k)
    assert r4[207][7] & 0xFFFF == 208, '4U 207 no longer chains to 208'
    call4 = S[(P4_CALL, S4.T4['CALL'])]
    assert call4.count(COND_66) == 97 and gfile(12).count(COND_66) == 0, 'condition-66 counts in the sound calls'
    # ---- GU's bank + his three entries at the end of group 20
    gbank = G[(PG0, S4.TG['BANK'])]
    b = S4.bank_parse(gbank)

    def bank_bytes(recs, ents):
        out = [struct.pack('<4s4I', b['magic'], b['ver'], len(recs), len(ents), b['x'])]
        out += [struct.pack('<HHII', *r) for r in recs]
        out += [p.encode('ascii') + b'\0' + struct.pack('<I', t) + a for p, t, a in ents]
        return b''.join(out) + b['tail_raw']
    assert bank_bytes(b['recs'], b['ents']) == gbank, 'GU SBKR rebuild'
    gi = [r for r in b['recs'] if r[0] == GROUP]
    assert len(gi) == 1
    _, gf, gstart, _ = gi[0]
    gcount = (gf & 0x7FF) // 2
    gnotes = {e[72] for _, _, e in b['ents'][gstart:gstart + gcount]}
    assert not gnotes & set(NOTES4), ('GU group 20 uses notes 3..5 now', gnotes)
    assert not any(w in p for p, _, _ in b['ents'] for w in WAVES), 'GU\'s bank has his waves'
    at = gstart + gcount
    ents = list(b['ents'])
    for j, w in enumerate(WAVES):
        ents.insert(at + j, (PG_WAV + w, S4.TG['WAVE'], S4.bank_ent_gu(e4[w])))
    recs = []
    for r in b['recs']:
        if r[0] == GROUP: r = (r[0], r[1] + 2 * len(WAVES), r[2], r[3])      # count = bits 0..10 / 2
        elif r[2] >= at: r = (r[0], r[1], r[2] + len(WAVES), r[3])
        recs.append(r)
    bank = bank_bytes(recs, ents)
    nb = S4.bank_parse(bank)
    assert [p for p, _, _ in nb['ents'][at:at + 3]] == [PG_WAV + w for w in WAVES] and len(nb['ents']) == len(
        b['ents']) + 3
    # ---- GU's request + 207..210 (4U's, converted) in id order, our bank path
    req = gfile(REQ_FIELD)
    gp = S4.reqgu_parse(req)
    strs = S4.reqgu_strings(req)
    n = len(gp['ents'])
    gents = [req[0x34 + 132 * i:0x34 + 132 * (i + 1)] for i in range(n)]
    assert strs[0] == PG0 and req_gu_build(gp['hdr'], gents, strs) == req, 'GU SRQR rebuild'
    gids = [struct.unpack_from('<I', e, 0)[0] & 0xFFFF for e in gents]
    assert not set(REQS) & set(gids) and gids == sorted(gids), 'GU request ids'
    for k in REQS:
        pos = len([i for i in gids if i < k])
        gents.insert(pos, S4.req_ent_gu(r4[k]))
        gids.insert(pos, k)
    out_req = req_gu_build(gp['hdr'], gents, [PG] + strs[1:])
    back = S4.reqgu_parse(out_req)
    assert [e[0] & 0xFFFF for e in back['ents']] == gids and S4.reqgu_strings(out_req) == [PG] + strs[1:]
    waves = [(PG_WAV + w, S4.TG['WAVE'], S4.gu_wave(S4.madp_parse(S[(P4_WAV + w, S4.T4['WAVE'])]))) for w in WAVES]
    db = {k: round(S4.u2f(struct.unpack_from('<I', S4.req_ent_gu(r4[k]), 36)[0]), 2) for k in REQS}
    notes.append('sound: request + bank = GU em032_00\'s under %s + waves %s (4U, lossless) in bank group 20 notes %s '
                 '+ 4U requests %s converted (dB %s, Capcom\'s -2 dB re-level, G); 207 is posted by 4U\'s sound call '
                 'behind condition 66 (97 commands) and GU\'s call (kept) has none: OPEN' % (
                     PG, list(WAVES), list(NOTES4), list(REQS), db))
    return waves, [(PG, S4.TG['BANK'], bank), (PG, S4.TG['REQ'], out_req)], {REQ_FIELD: (PG, S4.TG['REQ'])}
