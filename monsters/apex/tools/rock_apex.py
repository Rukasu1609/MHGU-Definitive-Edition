"""rock_apex.py : Apex Rajang's own copy of GU Rajang's rock family em023_00_shell22 (row 170), held where 4U's Apex
lift holds it, for build_apex_arc.py; swapped in for that one post by the core (module/shellswap.c, marked by
monsters/apex/module/apex_shells.c apex_rajang_rock). C = read in code / data, S = strong.

4U (C): uEm019 slot 47 0x73825c posts the rock shell (0x66238c) with a joint and an offset per call: 1/57 joint 12 +
(10, -90, -15) (0x738398), the Apex's 1/61 joint 8 + (62, -135, -378) (0x7383e8). GU's 1/57 post (0xde5578) passes
neither: every kind's sh FUP holds 1/57's, int 0 = joint 12 (S: the FUP's first int, the joint as in Red Khezu's
uShell001 sh FUP; 4U's value) and floats 8..10 (words 15..17) = the offset (S: 4U's values, nothing else in the file
matches). GU's em023 model has 4U em019's skeleton (C: the same 35 joint IDs, list order, parents and bind matrices),
so 4U's joint 8 is GU's joint 8. His copy = GU's bytes under his paths with every kind's sh at 4U's 1/61 joint and
offset; GU's def stays for his base 1/57 throws (4U's 1/57 hold).
"""
import re, struct
import shots_apex as sa                             # 4U code access (sa.u4, sa.rk) and the family def helpers (sa.ar)

T_SHELL, T_FUP = sa.T_SHELL, sa.T_FUP
FAM = ('shell\\em\\em023_00_shell22\\em023_00_22', 'shell\\em\\em023_03_shell22\\em023_03_22')
SHELL_ID = 170                                      # GU shell table row of em023_00_shell22 (0xde55f0, variant 0)
KINDS = 4                                           # GU's kinds 0..3 (0xde554c..0xde55dc)
POST_57, POST_61 = 0x738550, 0x738560               # 4U literal pools of 1/57's / 1/61's offset (x, y, z)
JOINT_57, JOINT_61 = 12, 8                          # 4U `mov r3, #12` (0x7383b0) / `mov r3, #8` (0x738400)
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
            struct.pack_into('<3f', d, SH_OFFSET, *off61)
            d, held = bytes(d), held + 1
        files.append((dst + p[len(src):], t, d))
    assert held == KINDS, held
    d = fam[-1][2].replace(src.encode(), dst.encode())
    named = set(x.decode() for x in re.findall(rb'shell\\[ -~]+', d))
    assert named <= {p for p, _, _ in files}, sorted(named - {p for p, _, _ in files})[:4]
    files.append((dst, T_SHELL, d))
    notes.append('shell family %s: GU %s (row %d), every kind held at 4U 1/61\'s joint %d + %s (GU: 1/57\'s %d + %s); '
                 '%d files' % (dst, src, SHELL_ID, JOINT_61, off61, JOINT_57, off57, len(files)))
    return [files]
