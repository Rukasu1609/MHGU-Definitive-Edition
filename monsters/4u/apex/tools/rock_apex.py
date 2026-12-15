"""rock_apex.py : Apex Rajang's own copy of GU Rajang's rock family em023_00_shell22 (row 170), held in the hand 4U's Apex
lift holds it with, for build_apex_arc.py; swapped in for that one post by the core (module/shellswap.c, marked by
monsters/4u/apex/module/apex_shells.c apex_rajang_rock). C = read in code / data, S = strong.

The hold (C): GU's rock shell (uShellEm023_sp_22, slot 83 0xdf1bc0) reads its sh FUP's int 0 as the joint and vector 0
(floats 8..10, words 15..17) as the offset; slot 85 0x40be20 then puts the shell at (offset, 1) x the joint's world
matrix every frame while his motion is 0x405 / 0x406 / 0x21d..0x220 (0x407 from f14, 0x21c from f56: 0xde68ac) and
turns it with that joint. The joint is a joint ID through the model's ID -> index map (0x53aad8). 4U's uShell027
(0xc79b04, ctor 0xc7b230) does the same with the post's joint (r3) and offset ([sp]) (4U 0x930894 / 0xb05478).
4U uEm019 slot 47 0x73825c posts 1/57 at joint 12 + (10, -90, -15) (0x738398), the Apex's 1/61 at joint 8 +
(62, -135, -378) (0x7383e8); GU's sh FUPs hold every kind at 1/57's. GU's em023 model has 4U em019's skeleton (C: the
same 35 joint IDs, list order, parents and bind matrices): joint 8 = the +x (left) wrist, 12 = the -x (right) one.
4U's offset holds its own Apex rock (em112_003, about twice GU's kind-0 rock) by its side; GU's kind-0 rock there floats
about 130 units off his hand (dump/efxpreview/rajang_rock_hold.png, monsters/4u/apex/tools/study/rockhold.py). So his copy
holds every kind at joint 8 with the offset moved along 4U's line (rock centre -> hand) until his hand sits as deep in
the rock as GU's own 1/57 hold puts it (S, rockhold.py fit(): OFFSET_61); GU's def stays for his base 1/57 throws.
"""
import re, struct
import shots_apex as sa                             # 4U code access (sa.u4, sa.rk) and the family def helpers (sa.ar)

T_SHELL, T_FUP = sa.T_SHELL, sa.T_FUP
FAM = ('shell\\em\\em023_00_shell22\\em023_00_22', 'shell\\em\\em023_03_shell22\\em023_03_22')
SHELL_ID = 170                                      # GU shell table row of em023_00_shell22 (0xde55f0, variant 0)
KINDS = 4                                           # GU's kinds 0..3 (0xde554c..0xde55dc)
POST_57, POST_61 = 0x738550, 0x738560               # 4U literal pools of 1/57's / 1/61's offset (x, y, z)
JOINT_57, JOINT_61 = 12, 8                          # 4U `mov r3, #12` (0x7383b0) / `mov r3, #8` (0x738400)
OFFSET_61 = (30.0, -113.0, -160.0)                  # GU's kind-0 rock in his hand on 4U 1/61's line (rockhold.py)
SH_JOINT, SH_OFFSET = 0x14, 0x3c                    # sh FUP int 0, floats 8..10


def families(rom, gents, notes):
    """his family copy for build_apex_arc.py, [(path, type, data)] with the def last"""
    code = sa.rk.code_4u()
    off57, off61 = ([sa.u4(code, a + 4 * i, '<f') for i in range(3)] for a in (POST_57, POST_61))
    assert (off57, off61) == ([10.0, -90.0, -15.0], [62.0, -135.0, -378.0]), '4U rock post offsets changed'
    src, dst = FAM
    fam = [(p, t, d) for p, t, d in gents if p.startswith(src)]
    assert fam[-1][:2] == (src, T_SHELL) and sum(t == T_SHELL for _, t, _ in fam) == 1, 'em023_00_shell22: def not last'
    files, held = [], 0
    for p, t, d in fam[:-1]:
        assert b'em023' not in d and b'shell\\' not in d, p
        if t == T_FUP and p[len(src):].startswith('_sh'):
            assert sa.ar.fup_ints(d)[0] == JOINT_57 and list(struct.unpack_from('<3f', d, SH_OFFSET)) == off57, \
                ('GU sh no longer holds at 4U 1/57', p)
            d = bytearray(d)
            struct.pack_into('<i', d, SH_JOINT, JOINT_61)
            struct.pack_into('<3f', d, SH_OFFSET, *OFFSET_61)
            d, held = bytes(d), held + 1
        files.append((dst + p[len(src):], t, d))
    assert held == KINDS, held
    d = fam[-1][2].replace(src.encode(), dst.encode())
    named = set(x.decode() for x in re.findall(rb'shell\\[ -~]+', d))
    assert named <= {p for p, _, _ in files}, sorted(named - {p for p, _, _ in files})[:4]
    files.append((dst, T_SHELL, d))
    notes.append('shell family %s: GU %s (row %d), every kind held at joint %d + %s (4U 1/61: %s; GU: 1/57\'s %d + %s); '
                 '%d files' % (dst, src, SHELL_ID, JOINT_61, list(OFFSET_61), off61, JOINT_57, off57, len(files)))
    return [files]
