"""ai_em065_01.py : Ash Kecha Wacha's own AI table enemy\\cmd_tbl\\em065_01_cmdtbl (manifest field 37), for
build_em065_01_arc.py: GU's em065_00_cmdtbl reduced to variant 1, with 4U's em-90 body of g0 s2. C unless marked
(2026-12-10; notes/study-4u.md item 2).

4U em090.arc ships em020.arc's em020_cmd byte for byte: Kecha Wacha and Ash share one table whose op-0x46 blocks are
`case 90 / else` in g0 s0, g0 s2 and g1 s85. GU kept two of them as op-0x92 variant switches (g0 s2, g1 s85; GU's
variant-1 arm = 4U's em-90 arm, asserted) and dropped the third: GU's g0 s0 has no switch and always starts `20 0d`
(g0 s13), which GU rewrote into its engine area move `94 00 00 95 00 00` (the move reads the monster's area files,
manifest fields 40..43). 4U's Ash arm `20 12` (g0 s18) is 4U's own routing script in 4U's area language (ops 0x03 /
0x40 / 0x4a ...), which GU's interpreter does not run as an area move (porting guide, Tigerstripe: 4U's 0x03 / 0x06 /
0x36 / 0x4d are no-ops in GU); GU's g0 s18 is still 4U's body with its stage cases renumbered (1 -> 11, 3 -> 13) and
nothing reaches it. So g0 s0 stays GU's (the engine move for both variants) and Ash's 4U routing of g0 s18 goes into
its own area files instead (build_em065_01_arc.py area(), tools/routes_native.py with the routing read from g0 s18:
the same next-area weights, timers and links as 4U's script; and the core's AR4U / AR4S / AR4W / SP4U sections of the
data file, tools/leave4u.py PORTS, which run 4U's g0 s0 for em 90 into g0 s18 themselves).
g0 s2: GU added, outside the variant switch (for both variants), `4b 00 00 13 00 { 20 14 } else { 20 07 }` in the
area-case 0x4108 arm (GU's own new g0 s20 first); 4U's em-90 body has `20 07` there. This table takes 4U's em-90 body
(Emerald Congalala's rule for GU's additions to its selector: not carried to the subspecies), asserted to differ from
GU's variant-1 body in exactly that block. Every other script: GU's variant-1 body (equal to its variant-0 body where
GU has no switch).
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import emc

EMC_TYPE = 0x3AABBA02
PATH = 'enemy\\cmd_tbl\\em065_01_cmdtbl'
PATH_4U = 'enemy\\em020\\data\\em020_cmd'      # em090.arc's AI table = em020.arc's (C)
EM_KECHA, EM_ASH, OP_EM = 20, 90, 0x46         # 4U
VAR0, VAR1, OP_VAR = 0, 1, 0x92                # GU
SWITCH_4U = {(0, 0), (0, 2), (1, 85)}
SWITCH_GU = {(0, 2), (1, 85)}
GU_ADD = bytes.fromhex('4b00001300 2014 4b02 2007 4bff'.replace(' ', ''))   # GU's g0 s2 addition (docstring)
ASH_LINE = bytes.fromhex('2007')


def cmdtbl(gu, tbl_4u, lens, notes):
    ver, g = emc.parse(gu)
    assert emc.build(g, ver) == gu, 'GU em065_00_cmdtbl does not rebuild byte for byte'
    _, u = emc.parse(tbl_4u)
    has = lambda s, op: any(t[0] == op for t in emc.tokens(s, lens))
    sw_gu = {(gi, k) for gi, grp in enumerate(g) for k, s in enumerate(grp) if has(s, OP_VAR)}
    sw_4u = {(gi, k) for gi, grp in enumerate(u) for k, s in enumerate(grp) if has(s, OP_EM)}
    assert sw_gu == SWITCH_GU and sw_4u == SWITCH_4U, ('switch scripts changed', sw_gu, sw_4u)
    # g1 s85: GU's arms are 4U's (both variants)
    assert emc.em_only(g[1][85], VAR1, lens, OP_VAR) == emc.em_only(u[1][85], EM_ASH, lens)
    assert emc.em_only(g[1][85], VAR0, lens, OP_VAR) == emc.em_only(u[1][85], EM_KECHA, lens)
    # g0 s0: GU's engine area start, the 4U switch dropped (docstring)
    toks = [t.hex() for t in emc.tokens(g[0][0], lens)]
    assert '9e0000' in toks and '200d' in toks and '2012' not in toks, 'GU g0 s0 changed'
    assert [t.hex() for t in emc.tokens(g[0][13], lens)] == ['940000', '950000', 'ff'], 'GU g0 s13 changed'
    # g0 s2: 4U's em-90 body = GU's variant-1 body without GU's addition
    ash2 = emc.em_only(u[0][2], EM_ASH, lens)
    gu2 = emc.em_only(g[0][2], VAR1, lens, OP_VAR)
    assert gu2.count(GU_ADD) == 1 and gu2.replace(GU_ADD, ASH_LINE) == ash2, 'GU g0 s2 differs from 4U em 90 otherwise'
    out = [[emc.em_only(s, VAR1, lens, OP_VAR) for s in grp] for grp in g]
    out[0][2] = ash2
    ops = {t[0] for grp in g for s in grp for t in emc.tokens(s, lens)}
    assert {t[0] for t in emc.tokens(ash2, lens)} <= ops
    notes.append('AI table: GU em065_00_cmdtbl reduced to variant 1 (g1 s85 = 4U em-90 arm, asserted); g0 s2 = 4U '
                 'em020_cmd\'s em-90 body (GU\'s addition `4b 00 00 13 00 -> g0 s20` left out); g0 s0 GU\'s engine '
                 'area start (4U\'s em-90 arm `20 12` = 4U-language routing g0 s18: its routing is in the area files)')
    return emc.build(out, ver)
