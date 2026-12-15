"""shots_delex.py : the data of Delex's sand spit for build_delex_arc.py (module/ems049_shot.c). C = read in code /
data, S = strong, G = guess. 4U = MH4U v1.1.

The shot (C): action 7/2 (0x873630) posts at motion frame 42 the uShell001 of KIND 84 = 0x661bec(mgr, this, &{u32 100,
vec (0, -50, 120), byte +0x18 = 0, u16 +26 = pitch to target slot 0, u16 +28 = 0}, 84, 0xffff). uShell001 (ctor
0xc4fd84, init 0xc4c54c, frame 0xc4d940) for kind 84, every table below asserted by check_4u():
  - starts at joint 100 (the request's +0) + the offset (0, -50, 120) through that joint's matrix (init case 0xc4d384);
    velocity 0x10ba5ec[84] = (0, 0, 50) x 0x101b5f4[request byte +0x18 = 0] = 1.0, turned by the shell's angles (x =
    the owner's x angle + the pitch, y = the owner's yaw); acceleration 0x10babbc[84] = (0, -1, 0); life 0x101b024[84]
    = 72 frames. The two vectors and the code colour 0x10ba3fc[84] = ffffffff (none) are .bss tables written by the
    static initializer 0xd34794..0xd35fe4 (C: emulated with unicorn, 2026-12-13; not asserted here, no emulator in
    the build).
  - flight effect 0x1017980[84] = (group 1, file 151, all elements) = effect\\efl\\qe\\qe014\\qe014_005 at scale
    0x101b214[2 x 84] = 1.5, on the shell; at a wall hit and at a hit on a hunter 0x1018140[84] = (1, 153) =
    qe014_007, at a ground hit 0x1017d60[84] = (1, 152) = qe014_006 turned to the ground (0xaad40c / 0xd076b0) or, on
    ground whose attribute word has bits 6 (0xc4ef78, kind 84 only), (1, 148) = qe014_002; all at scale
    0x101b214[2 x 84 + 1] = 1.5. Delex's arc has no EFL of its own: these are 4U's common files (core arcs), the
    family its motion effects (MEF group 14) already come from; converted here by efl4u2gu like those.
  - sounds: no start sound (0x1018520[84] id -1), no flight sound (0x10194a0[84] id -1), 202 at every impact
    (0x1018900[84]: wall / ground / hunter); 202 is in Delex's own request (asserted by the builder).
  - hit: record 0x101ae30[84] = 78 of uShell001's records (0x1019f30) with volume 47 (a sphere, radius 50), armed
    with (31, 2); no follow-up shell and no camera shake (0x1019c60[84] / 0x1019a70[84] = ffffff00).
GU has no Delex and no twin of kind 84 (its only other 4U user of these files is kind 83, life 320 / scale 2.1; no GU
monster's family was found for it, G: not searched in every GU arc), so the three effect files are 4U's.

The shell family shell\\em\\ems49_00_shell00\\ems49_00_00: GU Kushala's family 00 (row 175, the core framework's
tested donor: Gogmazios, Dalamadur, Dah'ren Mohran) under Delex's path by a same-length rename, its HDS / HTS rebuilt
from the 4U record / volume (Stygian Zinogre's hds_rule / hts_rule). The kind files stay GU's bytes: the module's
class reads only the hit data.
"""
import os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import paths
sys.path.insert(0, paths.GU_PY)
import arcpack, efl4u2gu
sys.path.insert(0, os.path.join(ROOT, 'monsters', '4u', 'stygian_zinogre', 'tools'))
from build_em057_01_arc import hds_rule, hts_rule, rec_4u, vol_4u, efl_4u   # noqa: E402

CODE_4U = os.path.join(ROOT, 'dump', '4u', 'exefs_v11', 'code.bin')      # MH4U v1.1 code, loaded at 0x100000
CODE_4U_BASE = 0x100000
T_HDS, T_HTS, T_SHELL = 0x4EB68CEE, 0x5653C1B0, 0x4AA69872
KIND = 84
JOINT = 100                      # the request's +0 (0x873688)
U001 = (0x1019f30, 0x1019e50)    # uShell001 init 0xc4d814: 0x9ab120(this, 0x1019e50 + 224, 0x1019e50, 0x101ae30[kind])
RECORD = 78
SND_HIT = 202
SHELL_SRC = 'shell\\em\\em024_00_shell00\\em024_00_00'
SHELL_DST = 'shell\\em\\ems49_00_shell00\\ems49_00_00'
SHELL_ARC = '/nativeNX/arc/enemy/em024_00.arc'
SHELL_FILE_ID = 0x1105d          # module ems049_shot.c DLX_SHELL_FILE (the builder asserts both)
# HDS entries in the module's order (ems049_shot.c DLX_HDS_*)
SHELL_HDS = [('sand spit (uShell001 84, record 78)', U001, RECORD)]
# code-posted effects (PEL lists 1 / 2 after the MEF records; ems049_shot.c DLX_EFX_*): (id, 4U group, file, how)
SCALE = 1.5
CODE_FX = [
    (4700, 1, 151, 'follow', 'flight 0x1017980[84], on the shell'),
    (4701, 1, 153, 'world', 'wall / hunter impact 0x1018140[84]'),
    (4702, 1, 152, 'world', 'ground impact 0x1017d60[84], turned to the ground'),
    (4703, 1, 148, 'world', 'ground impact on attribute bits 6 (0xc4ef78), turned to the ground'),
]
CODE_FX_EFL = {4700: 'qe014_005', 4701: 'qe014_007', 4702: 'qe014_006', 4703: 'qe014_002'}


def u32(code, a): return struct.unpack_from('<I', code, a - CODE_4U_BASE)[0]
def s32(code, a): return struct.unpack_from('<i', code, a - CODE_4U_BASE)[0]
def f32(code, a): return struct.unpack_from('<f', code, a - CODE_4U_BASE)[0]
def raw(code, a, n): return code[a - CODE_4U_BASE:a - CODE_4U_BASE + n]


def check_4u(code):
    """the 4U facts the module and this file stand on (module ems049_shot.c)"""
    k = KIND
    fx = lambda a: (code[a + 8 * k - CODE_4U_BASE], code[a + 8 * k + 1 - CODE_4U_BASE], s32(code, a + 8 * k + 4))
    assert u32(code, 0xc4c83c + 8 + 4 * k) == 0xc4d384, 'init case'
    assert u32(code, 0xc4d878) == 0x101b5f4 and f32(code, 0x101b5f4) == 1.0, 'speed factor of request byte 0'
    assert u32(code, 0x101ae30 + 4 * k) == RECORD and f32(code, 0x101b024 + 4 * k) == 72.0, 'record / life'
    assert (fx(0x1017980), fx(0x1018140), fx(0x1017d60)) == ((1, 151, -1), (1, 153, -1), (1, 152, -1)), 'effects'
    assert (f32(code, 0x101b214 + 8 * k), f32(code, 0x101b214 + 8 * k + 4)) == (SCALE, SCALE), 'effect scales'
    assert raw(code, 0x1018520 + 8 * k, 8) == bytes((2, 255, 0, 0)) + struct.pack('<i', -1), 'start sound'
    assert raw(code, 0x1018900 + 24 * k, 24) == (bytes((2, 0, 0, 0)) + struct.pack('<i', SND_HIT)) * 3, 'hit sounds'
    assert s32(code, 0x10194a0 + 12 * k + 8) == -1, 'loop sound'
    assert (u32(code, 0x1019c60 + 4 * k), u32(code, 0x1019a70 + 4 * k)) == (0xffffff00, 0xffffff00), 'follow-ups'
    # literals of the frame 0xc4d940 / the impact 0xc4eb80: window 100, life 10 at life-out, the tables' addresses
    assert (f32(code, 0xc4dd58), f32(code, 0xc4dd60)) == (100.0, 10.0)
    assert (u32(code, 0xc4eeac), u32(code, 0xc4eeb4), u32(code, 0xc4f12c)) == (0x1018140, 0x1017d60, 0x101b214)
    # the kind-84 ground test 0xc4ef78: cmp r0, #84; ...; tst r0, #6; ...; mov r0, #148
    assert (u32(code, 0xc4ef78), u32(code, 0xc4ef84), u32(code, 0xc4ef8c)) == (0xe3500054, 0xe3100006, 0xe3a00094)
    # the post in 7/2 (0x873630): joint 100, offset (0, -50, 120), kind 84, group 0xffff
    assert (u32(code, 0x873688), u32(code, 0x873704)) == (0xe3a00064, 0xe3a03054), 'post: joint / kind'
    assert (f32(code, 0x873864), f32(code, 0x873868), u32(code, 0x87386c)) == (-50.0, 120.0, 0xffff), 'post literals'
    for rid, grp, fil, _, _ in CODE_FX:
        assert efl_4u(code, grp, fil) == 'effect\\efl\\qe\\qe014\\' + CODE_FX_EFL[rid], (rid, efl_4u(code, grp, fil))
    r = rec_4u(code, U001, RECORD)
    assert r[0x19] == 47 and struct.unpack_from('<hHH', r, 0) == (0, 99, 20) and not any(r[0x10:0x18]), r.hex()
    v = vol_4u(code, U001, 47)
    assert struct.unpack_from('<H', v, 0)[0] == 1001 and struct.unpack_from('<f', v, 0x0c)[0] == 50.0, v.hex()


def effect_records(S, mef_ids):
    """[(EFL path, record)] for efl4u2gu.effect_set's spec['extra']: the shell's code posts (CODE_FX)"""
    out = []
    for rid, grp, fil, how, _ in CODE_FX:
        path = 'effect\\efl\\qe\\qe014\\' + CODE_FX_EFL[rid]
        assert (path, efl4u2gu.T['EFL']) in S and rid not in mef_ids, (rid, path)
        out.append((path, dict(id=rid, joint=-1, k=-1, pos=(0.0, 0.0, 0.0), rot=(0.0, 0.0, 0.0), scl=(SCALE,) * 3,
                               flags=0, follow=how == 'follow', world=how == 'world', once=False)))
    return out


def shell_family(rom, code, notes):
    """[(path, type, data)] of Delex's family in Kushala's order (def last), HDS / HTS from the 4U record"""
    assert len(SHELL_SRC) == len(SHELL_DST)
    _, kents = arcpack.read(rom.read(SHELL_ARC))
    src = [(p, t, d) for p, t, d in kents if p.startswith(SHELL_SRC)]
    gu = {t: d for p, t, d in src if t in (T_HDS, T_HTS)}
    assert gu[T_HDS][:4] == b'HDS\0' and gu[T_HTS][:4] == b'HTS\0'
    n = struct.unpack_from('<I', gu[T_HTS], 8)[0]
    tab = [struct.unpack_from('<II', gu[T_HTS], 16 + 8 * k) for k in range(n)]
    rec0 = gu[T_HTS][tab[0][1]:tab[0][1] + 48]
    hds, hts = [], []
    for k, (name, sh, i) in enumerate(SHELL_HDS):
        r4 = rec_4u(code, sh, i)
        hds.append(hds_rule(r4, k))
        hts.append(hts_rule(vol_4u(code, sh, r4[0x19]), rec0))
        notes.append('  HDS %d %s: window %d+%d power %d type 0x%x level %d, status bytes %s -> HTS %d: volume %d '
                     'bone %d r%g' % (k, name, *struct.unpack_from('<hHH', hds[-1], 0), hds[-1][6], hds[-1][0x2c],
                                      hds[-1][0x10:0x18].hex(), k, r4[0x19], struct.unpack_from('<H', hts[-1], 0)[0],
                                      struct.unpack_from('<f', hts[-1], 0x0c)[0]))
    d_hds = struct.pack('<4sIII', b'HDS\0', struct.unpack_from('<I', gu[T_HDS], 4)[0], len(hds), 0) + b''.join(hds)
    head = bytearray(gu[T_HTS][:16])
    struct.pack_into('<I', head, 8, len(hts))
    d_hts = bytes(head) + b''.join(struct.pack('<II', 1, 16 + 8 * len(hts) + 48 * k) for k in range(len(hts))) + \
        b''.join(hts)
    out = []
    for p, t, d in src:
        if t == T_SHELL:
            c = d.count(SHELL_SRC.encode())
            d = d.replace(SHELL_SRC.encode(), SHELL_DST.encode())
            assert c == 107 and b'em024_00_shell00' not in d, c        # 26 x 4 params + cmn + HDS + HTS
        elif t == T_HDS:
            d = d_hds
        elif t == T_HTS:
            d = d_hts
        else:
            assert b'shell\\' not in d, p
        out.append((SHELL_DST + p[len(SHELL_SRC):], t, d))
    assert out[-1][:2] == (SHELL_DST, T_SHELL) and sum(t == T_SHELL for _, t, _ in out) == 1, 'def not last'
    notes.append('shell family %s: %d files from GU %s; HDS / HTS: %d entries' % (SHELL_DST, len(out), SHELL_SRC,
                                                                                len(SHELL_HDS)))
    return out


def code_4u():
    code = open(CODE_4U, 'rb').read()
    check_4u(code)
    return code


if __name__ == '__main__':
    code_4u()
    print('shots_delex: the 4U facts of uShell001 kind %d hold' % KIND)
