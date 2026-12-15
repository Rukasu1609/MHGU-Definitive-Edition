"""ai_em011_01.py : Oroshi Kirin's own AI table enemy\\cmd_tbl\\em011_01_cmdtbl (manifest field 37), for
build_em011_01_arc.py: GU's em011_00_cmdtbl reduced to variant 1 with 4U Oroshi's own cases back. C unless marked
(2026-12-15, side-session study study-kirin-areamove.md section 3; Molten Tigrex's pattern, tools/ai_em032_02.py).

4U (C): em035.arc ships em034_cmd (Kirin's, op 0x46 switches on the em number; Oroshi = em 35). GU (C): em011_00_cmdtbl
keeps the em-35 cases as variant-1 cases (op 0x92), and Oroshi (GU variant 1) ran that shared table until 0.6.9.
Reduced to variant 1, GU's table differs from 4U em034_cmd reduced to em 35 in Oroshi's own selectors (C, compared
token for token below):
  - g0 s22, the case `0b 01 01` of its `4b 02` block: GU `14 0d` (13 % g1 s13 = 2/9, then 40 % 7/17 / 60 % 7/18,
    GU Kirin's blue-lightning charge on motion 0x204) where 4U has `14 30` (9 % g1 s48 = 7/31 then 7/29, Oroshi's ice
    combo); GU also changed that case's weights (4U 5 / 5 / 11 / 10 / 11 / 11 -> GU 4 / 4 / 11 / 10 / 10 / 10);
  - g0 s14 and g0 s18: GU `14 0f` (g1 s15: 2/9 2/32 2/33 2/32 2/35 7/19, Kirin's hop series) where 4U has `14 35`
    (g1 s53: 2/9 2/4 2/3 2/4 2/6 7/19, Oroshi's);
  - 4U's own Oroshi never reaches g1 s13 / s15 (4U 0x7e8ea4 also skips every lightning request for em 35), so the
    charge is a GU-only move for him (S that it is the "blue lightning" the user saw: the motion, not a log line).
These three scripts are taken as 4U's (asserted: they differ from GU's in exactly those tokens). Everything else stays
GU's: its framework edits (g0 s0 / s1 / s16 engine patrol and area moves, the variant switches reduced to case 1).
Asserted: no script reached from the root g0 s0, the groups 2.. and the area_act_tbl kinds starts 7/17, 7/18, 2/32,
2/33 or 2/35. GU Kirin's own table (em011_00_cmdtbl in GU's arc) is not touched.
Reported, not changed: g1 s73's GU-only arm `6e CASE 0x51 -> 14 19` (op 6e not read, G) and g1 s45's 4U arm `6a CASE
6` (7/62 80 % / 7/29 20 %: GU has no action 7/62, C).
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import emc

PATH = 'enemy\\cmd_tbl\\em011_01_cmdtbl'
EM_OROSHI, VAR1, OP_VAR = 35, 1, 0x92          # 4U em number; GU variant switch
OWN = {(0, 22): [('020104', '020105'), ('020104', '020105'), ('02010a', '02010b'), ('02010a', '02010b'),
                 ('02010d', '020109'), ('140d', '1430')],         # (GU's token, 4U's) in script order
       (0, 14): [('140f', '1435'), ('140f', '1435')],
       (0, 18): [('140f', '1435')]}
NOT_REACHED = {(7, 17), (7, 18), (2, 32), (2, 33), (2, 35)}   # GU Kirin's lightning charge and hop series
G1_COMBO, G1_HOPS = 0x30, 0x35                 # 4U's g1 s48 (7/31 7/29) and g1 s53 (2/9 2/4 2/3 2/4 2/6 7/19)
KIRIN_AAT = 'em011_00'


def hexes(s, lens):
    return [t.hex() for t in emc.tokens(s, lens)]


def area_kind_scripts():
    """the group-1 scripts GU code picks for him by number: Kirin's area_act_tbl record (tools/routes_hm.py's reader)"""
    import routes_hm
    routes_hm.gu_move(KIRIN_AAT)
    pairs, aat = routes_hm._MOVE
    rec = aat[12 + 44 * pairs[0x0b]:][:44]
    return sorted(set(rec[:26]) - {0})


def reached(groups, lens):
    """{(group, script)} reached from g0 s0, every script of groups 2.. and the area kinds"""
    todo = [(0, 0)] + [(g, s) for g in range(2, len(groups)) for s in range(len(groups[g]))]
    todo += [(1, s) for s in area_kind_scripts()]
    seen = set()
    while todo:
        x = todo.pop()
        if x in seen or x[0] >= len(groups) or x[1] >= len(groups[x[0]]): continue
        seen.add(x)
        for t in emc.tokens(groups[x[0]][x[1]], lens):
            if len(t) == 2 and t[0] in (0x14, 0x20): todo.append((1 if t[0] == 0x14 else 0, t[1]))
    return seen


def acts(groups, live, lens):
    return {(t[1], t[2]) for g, s in live for t in emc.tokens(groups[g][s], lens) if t[0] == 0 and len(t) == 3}


def cmdtbl(gu, tbl_4u, lens, notes):
    """the table's bytes: gu = GU em011_00_cmdtbl, tbl_4u = 4U em034_cmd (em035.arc's)"""
    ver, g = emc.parse(gu)
    assert emc.build(g, ver) == gu, 'GU em011_00_cmdtbl does not rebuild byte for byte'
    u = emc.parse(emc.to_gu(tbl_4u))[1]
    out = [[emc.em_only(s, VAR1, lens, OP_VAR) for s in grp] for grp in g]
    for (gi, si), diff in OWN.items():
        a, b = hexes(out[gi][si], lens), hexes(emc.em_only(u[gi][si], EM_OROSHI, lens), lens)
        assert len(a) == len(b) and [(x, y) for x, y in zip(a, b) if x != y] == diff, \
            ('g%d s%d: GU\'s and 4U Oroshi\'s differ otherwise now' % (gi, si), [(x, y) for x, y in zip(a, b) if x != y])
        out[gi][si] = bytes.fromhex(''.join(b))
    for si in (G1_COMBO, G1_HOPS):
        assert hexes(out[1][si], lens) == hexes(emc.em_only(u[1][si], EM_OROSHI, lens), lens), \
            'g1 s%d is no longer 4U Oroshi\'s' % si
    assert [tuple(t[1:]) for t in emc.tokens(out[1][G1_COMBO], lens) if t[0] == 0 and len(t) == 3 and t[1] == 7] == \
        [(7, 31), (7, 29)], 'g1 s48 is no longer the ice combo (2/9 7/31 2/9 7/29)'
    assert not any(t[0] == OP_VAR for grp in out for s in grp for t in emc.tokens(s, lens) if len(t) > 1 and
                   t[1] in (0, 1)), 'a variant switch is left'
    live = reached(out, lens)
    bad = sorted(a for a in acts(out, live, lens) if a in NOT_REACHED)
    assert not bad, ('GU Kirin\'s lightning / hop actions still reached', bad,
                     sorted(x for x in live if any((t[1], t[2]) in NOT_REACHED for t in emc.tokens(out[x[0]][x[1]], lens)
                                                if t[0] == 0 and len(t) == 3)))
    gu_live = reached([[emc.em_only(s, VAR1, lens, OP_VAR) for s in grp] for grp in g], lens)
    gone = sorted(acts([[emc.em_only(s, VAR1, lens, OP_VAR) for s in grp] for grp in g], gu_live, lens) -
                  acts(out, live, lens))
    notes.append('AI table: GU em011_00_cmdtbl reduced to variant 1, 4U Oroshi\'s g0 s22 (`0b 01 01`: 4U weights, `14 30` '
                 'ice combo 7/31 7/29) and g0 s14 / s18 (`14 35` hop series) back; actions no longer reached: %s '
                 '(asserted: none of %s); reported only: g1 s73\'s GU arm `6e CASE 0x51 -> 14 19`, g1 s45\'s 4U 7/62 '
                 '(no GU action)' % (gone, sorted(NOT_REACHED)))
    return emc.build(out, ver)
