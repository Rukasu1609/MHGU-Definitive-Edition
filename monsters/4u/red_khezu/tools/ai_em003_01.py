"""ai_em003_01.py : Red Khezu's own AI table enemy\\cmd_tbl\\em003_01_cmdtbl (manifest field 37), for
build_em003_01_arc.py: GU's em003_00_cmdtbl with two scripts changed, g1 s87 (2026-11-30) and g0 s1
(2026-12-01), each with 4U's stage-2
case back as 254 and g0 s1 also with 4U's stage-4 case as 14. C unless marked.

g1 s87 is the way down from an upper ledge: GU's root g0 s0 (and 4U's em036_cmd g0 s0) calls it on every think that
has no area move set up (op 0x54 = this+0x73f4 != 0: the area move set up, GU 0x88cd8; its else branch calls s87; 4U's
true branch calls s79, its area-move layer, S that 4U's 0x54 means the same; both roots reach it only under the else
branches of op 0x61, enemy+0x73f0 set, GU 0x88ff0, and op 0x3f, an area move requested, GU 0x87bfc, C for GU). 4U's
s87 (em036_cmd, the table em037.arc ships, C):
  stage 2 (the Sunken Hollow): area 2 on floor 2 (op 0x51 = enemy+0x1065, the floor id of his ground record):
      `01 00 05 08 01` (the walk target: area_patrol key-127 point 1), g1 s68 (on the ground: 2/12, 2/14, then 3/91 the
      ceiling jump when AI condition 1 finds a ceiling, else 7/79 / 7/78), `01 00 05 08 00`, g1 s52 (on the ceiling:
      3/92, then g1 s86: 3/96 or 3/93, ceiling crawls, posture 6 in GU's d185a8 / d16184); area 3 on floor 3 the
      same with points 3 / 2; he stays on the ceiling over the lower floor until his ceiling AI drops him;
  stage 4 (the Frozen Seaway): areas 5 / 6 on floor 2 with points 3 / 2.
GU's s87 keeps only its own stage-14 case (area 6 on floor 2: g1 s68, g1 s52, no walk targets: GU em003_00's
area_patrol has no key-127 record at all). This table: s87 = GU's STAGE switch with 4U's stage-2 case as case 254 (GU's
number for 4U stage 2 in this table, which the core's stage_ai_case gives him on his own map's alias, module/
stage_alias.c) in front of GU's stage-14 case (kept: 4U's stage-4 walk targets are not in GU's data).
The walk targets are 4U's stage-2 points, which the Sunken Hollow's em003_00 area_patrol
copy carries as map-13 key-127 records at 4U's numbering (maps/4u/sunken_hollow package.toml [patrol]; GU's walk op reads
them through 0xb3d5c with the stage from vt slot 39, 13 on the alias). Asserted: the 4U case uses only ops 0x07 / 0x51
/ 0x01 (`00 05 08 n`) / 0x14 (s68, s52), GU's s68 / s52 / s86 equal 4U's (so the called bodies are 4U's).

g0 s1 is the think with no hunter to fight (GU's root g0 s0 goes there as Gypceros' does: out of battle, or in
battle when target slot 0 is empty). GU's is the bare
patrol on every stage and area (`4e 00, 4e 02, 96 00 00, 4e ff, 97 00`: GU's patrol ops 0x96 / 0x97, whose walk runs
his area_act_tbl scripts, entry 6: wait g1 s100, move g1 s101, sleep g1 s102, rest g1 s103; and whose start 0x8a7fc
also does GU's sleep / rest walk: this+0x1404 bit 7 / 8 with the area in map_info's sleep / eat mask -> move types 129
/ 128 to the spot, then kind 2 / 3). 4U's (em036_cmd, the same for em 36 / 37) switches on the stage and the area;
P = 4U's patrol `4e 00, 4e 02, 36 00 00, 4e ff, 4d 00` (ops 0x36 / 0x4d, GU no-ops), R = 4U's route walk `06 a 00`
(4U 0x9411a8: route a of the area from his emd data, 0x9459c4, walked over the area's points, 0x92ef28 -> 0x689f7c;
a GU no-op, 0x8470c, with no route data in GU), posture = op 0x0c (rec+0x1ba / W+0x1c8), weak = op 0x35 (GU 0x817a4
/ 4U 0x90f9a0: HP / max HP at or below the weakened ratio), tired = op 0x41 20 (GU 0x87c94: the stamina word <= 200 or
the tired state):
  stage 2: area 2: posture {6: P, else s46}, posture {0: R 4}, s80; area 3: s80, weak {R 4 / 1 by op 0x63, 3/82,
      else s83}; area 7: posture {6: tired {R 1, s53 (3/76)} else P, else s46}, posture {0: R 3}, s80; areas 8 / 9:
      s46, P; else (1, 6) s82;
  stage 4: areas 3 / 4 / 9: s46, P; area 5: s80, tired {R 3, s53} else P; area 6: s80, weak {R 4 / 3, 3/82} else P;
      else s82;
  stage 13 (GU 250, no GU stage, no quest of his): not taken; any other stage: s82.
(s46 = down to the ground: 3/26 off the ceiling, 3/79 off a wall, 3/1 from the air; s80 = up onto the ceiling: s77
off a wall, s61 = 3/24 when AI condition 1 finds a ceiling; s82 = s46, a random point near him, s71 = 2/1 / 2/5, s72 =
1/4, 1/9 or 1/0; s83 = a random point, s73 = 3/27 then 3/95 (weak) or 3/83, s74 = 3/25 at 90 %; s53 = 3/76.)
GU's form of the arms (the closest faithful one; GU has no op for 4U's routes): P -> GU's patrol body; R -> GU's
patrol body; the weak arm's sleep (R + 3/82) and the tired arm's rest (R + s53) -> GU's patrol body, whose start does
GU's own sleep / rest walk to GU's spot and then g1 s102 (on the ceiling 3/27 + 3/82) / g1 s103 (3/27 + 3/76), the
actions 4U's arms start; a weak / tired block whose else is P too becomes the patrol body alone, the one with s83
(stage 2 area 3) keeps 4U's weak block; in the areas whose 4U route 0 is a ceiling crawl (s73 / s74: stage 2 areas
2 / 7, stage 4 areas 5 / 6) P on the ceiling is s83 and GU's patrol body only off it (GU's patrol on the ceiling drops
him on GU 14 and is no 4U crawl on the alias: CEIL_P below, 2026-12-01). Every call (s46 / s80 / s82 /
s83 and theirs) is GU's script, equal to 4U's
em-37 body (asserted); 4U's case names no area_patrol point (s82 / s83 aim with kind 5 sub-kinds 0..3, which read no
record). This table: g0 s1 = STAGE {254: 4U's stage-2 case, 14: 4U's stage-4 case, else: GU's patrol body}.
Asserted: the 4U cases as listed (shapes, routes, actions), GU's g0 s1 = P with GU's ops, the rebuilt table differs
from GU's in g0 s1 and g1 s87 only.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import emc

EMC_TYPE = 0x3AABBA02
PATH = 'enemy\\cmd_tbl\\em003_01_cmdtbl'
PATH_4U = 'enemy\\em036\\data\\em036_cmd'      # em037.arc's AI table = em036.arc's (C, shared_4u)
S1, S87 = 1, 87                                # g0 s1, g1 s87
OP_STAGE, OP_AREA, OP_FLOOR, OP_TARGET, OP_CALL = 0x2a, 0x07, 0x51, 0x01, 0x14
OP_POSTURE, OP_WEAK, OP_TIRED, OP_ROUTE, OP_PICK = 0x0c, 0x35, 0x41, 0x06, 0x63
STAGE_4U2, STAGE_4U4, STAGE_4U13, STAGE_GU_4U2, STAGE_GU_14 = 2, 4, 13, 254, 14
CALLED = (68, 52, 86)                          # s87's callees (s52 calls s86)
CALLED_S1 = (46, 61, 71, 72, 73, 74, 77, 80, 82, 83)   # what g0 s1's kept arms reach (s80, s82, s83, s46 and theirs)
EM_4U, VAR_GU = 37, 1                          # 4U em037's bodies (op 0x46), GU variant 1's (op 0x92)
DONOR_INDEX = 6                                # GU Khezu's area_act_tbl record (allocations.toml donor_index)
GAP_4U = {   # 4U em-37 actions on his maps not started by a reachable script here (PR 89 Nachtrag 4), C
    (2, 11): '4U\'s area leave: g1 s78 (`1d 07 -> 2/1`, then 2/11) is the walk to an own exit point of g1 s47 / s63 / '
             's67, which only 4U\'s area-move script g1 s79 (4U-only op 0x49) and the leave g1 s69 call: GU\'s root runs '
             'its engine area move there with his area kinds (g1 s100..s109), GU\'s language for the same move, kept'}
PATROL_4U = [bytes.fromhex(x) for x in ('4e00', '4e02', '360000', '4eff', '4d00')]
PATROL_GU = [bytes.fromhex(x) for x in ('4e00', '4e02', '960000', '4eff', '9700')]
SLEEP, REST = bytes([0, 3, 82]), bytes([OP_CALL, 53])    # 4U's 3/82 (the weak arm), g1 s53 = 3/76 (the tired arm)
TIRED_ARG = 20
# g0 s1's arms in GU's form, by the signature below (P = GU's patrol body)
S1_CASES = {
    STAGE_4U2: {2: 'posture{ 6: s83 else: s46 } posture{ 0: P else: } s80', 3: 's80 weak{ P else: s83 }',
                7: 'posture{ 6: tired{ P else: s83 } else: s46 } posture{ 0: P else: } s80', 8: 's46 P', 9: 's46 P',
                'else': 's82'},
    STAGE_4U4: {3: 's46 P', 4: 's46 P', 5: 's80 tired{ P else: posture{ 6: s83 else: P } }',
                6: 's80 weak{ P else: posture{ 6: s83 else: P } }', 9: 's46 P', 'else': 's82'},
}
# 4U's P walks route 0 of the area (`36 00 00`: route index 0, 0x9399c8; emd word 7, steps (point, script A while the
# XZ distance is >= 800, script B on arrival), 0x93d0d0). Where route 0 is a ceiling route (points at y 1500, A = g1
# s73 = 3/27 + 3/83 / 3/95, B = g1 s74 = 3/25), 4U's P is a crawl along the ceiling. In GU's form
# (GU 14 areas 5 / 6) GU's patrol cannot stand for it: GU's 0xb4e58 gives Khezu's kind 23 there (g1 s108 = 3/26, the
# drop) when the patrol point lies more than 700 below him, so s80 + P looped up / down (test 2026-12-01, quest 11259).
# On the Sunken Hollow (stage 13 on the alias) GU's patrol runs kind 1 (g1 s101: 3/27, then 3/95 / 3/28) and kind 0
# (g1 s100: 1/4 / 1/9 / 1/0, no posture test; what those do on the ceiling is not traced, G): no loop, but not 4U's
# crawl either. So in every area whose route 0 is a ceiling
# route, P on the ceiling is g1 s83 (4U's own ceiling crawl: a random point near him, s73, s74; the route's scripts,
# the points random) and GU's patrol body only off the ceiling (inside a posture-6 arm s83 alone). Asserted against
# 4U's emd (route0_ceiling).
CEIL_P = {(STAGE_4U2, 2), (STAGE_4U2, 7), (STAGE_4U4, 5), (STAGE_4U4, 6)}
CEIL_ROUTE0 = {(2, 2), (2, 7), (4, 5), (4, 6)}       # 4U em037's areas whose route 0 is s73 / s74 (C, emd word 7)
P_CEIL = [bytes([OP_POSTURE, 0]), bytes([OP_POSTURE, 1, 6]), bytes([OP_CALL, 83]), bytes([OP_POSTURE, 2])] + \
    PATROL_GU + [bytes([OP_POSTURE, 0xff])]


def route0_ceiling(em='em037'):
    """{(stage, area)} whose 4U route 0 has script A s73 / B s74 at every step (emd word 7 -> [ptr]: {u8 stage, pad,
    u32 areas} -> {u8 area, pad, u32 routes} -> 8-B {u8 n, pad, u32 steps}, 3-B steps; 4U 0x68d85c / 0x9399c8)"""
    import struct
    import emdata4u
    d = emdata4u.load_4u(em)['emd']
    U = lambda o: struct.unpack_from('<I', d, o)[0]

    def entries(p):
        while d[p] != 0xff:
            yield d[p], U(p + 4); p += 8
    out = set()
    for st, o in entries(U(U(4 * 7))):
        for area, ro in entries(o):
            n, sp = d[ro], U(ro + 4)
            steps = [d[sp + 3 * k: sp + 3 * k + 3] for k in range(n)]
            if steps and all(s[1:] == bytes([73, 74]) for s in steps): out.add((st, area))
    return out
# 4U's route walks (stage, area, route a), sleep / rest arms: what GU's patrol body stands for
S1_ROUTES = [(2, 2, 4), (2, 3, 4), (2, 3, 1), (2, 7, 1), (2, 7, 3), (4, 5, 3), (4, 6, 4), (4, 6, 3)]
S1_SPOTS = [(2, 3, 'sleep'), (2, 7, 'rest'), (4, 5, 'rest'), (4, 6, 'sleep')]


def is_block(t, lens):
    return t[0] < len(lens) and lens[t[0]] >= 0x80


def switch(s, lens, op):
    """a script that is one top-level `op` switch block (then the script end) -> (open token, [(case token or else
    token, body bytes)], end token, the rest)"""
    toks = emc.tokens(s, lens)
    assert toks[0][:2] == bytes([op, 0]), ('not a switch of op %#x' % op)
    depth, arms, k = 0, [], 0
    for k, t in enumerate(toks):
        block = is_block(t, lens)
        if block and t[1] == 0x00:
            depth += 1
            if depth == 1: continue
        if block and t[1] == 0xff:
            depth -= 1
            if depth == 0: break
        if depth == 1 and t[0] == op and t[1] in (0x01, 0x02):
            arms.append([t, b''])
            continue
        arms[-1][1] += t
    rest = b''.join(toks[k + 1:])
    return toks[0], [(t, b) for t, b in arms], toks[k], rest


def block(toks, i, lens):
    """the block opened at toks[i] -> ([(opener / case / else token, [body tokens])], index of its end token)"""
    op, arms, depth = toks[i][0], [(toks[i], [])], 0
    for k in range(i, len(toks)):
        t = toks[k]
        if is_block(t, lens) and t[1] == 0x00:
            depth += 1
            if depth == 1: continue
        if is_block(t, lens) and t[1] == 0xff:
            depth -= 1
            if depth == 0: return arms, k
        if depth == 1 and t[0] == op and t[1] in (0x01, 0x02):
            arms.append((t, [])); continue
        arms[-1][1].append(t)
    raise AssertionError('block of op %#x not closed' % op)


def cases(arms):
    return [t[2] if t[1] == 0x01 else 'else' for t, _ in arms]


def check_case_2(body, lens):
    """4U's stage-2 case: only area / floor switches, `01 00 05 08 n` walk targets and calls of s68 / s52"""
    targets, calls = [], []
    for t in emc.tokens(body, lens):
        assert t[0] in (OP_AREA, OP_FLOOR, OP_TARGET, OP_CALL), ('4U s87 stage-2 case: unexpected op', hex(t[0]))
        if t[0] == OP_TARGET:
            assert t[1:4] == bytes([0, 5, 8]), ('4U s87 walk target kind', t.hex())
            targets.append(t[4])
        if t[0] == OP_CALL:
            assert t[1] in CALLED[:2], ('4U s87 call', t[1])
            calls.append(t[1])
        if t[0] == OP_AREA and t[1] == 0x01: assert t[2] in (2, 3), ('4U s87 area case', t[2])
    return targets, calls


def gu_form(toks, lens, where, seen, on_ceil=False):
    """4U g0 s1 arm tokens -> GU's form (module docstring): P / R / the sleep and rest arms -> GU's patrol body; P
    of a ceiling route 0 (CEIL_P) -> s83 on the ceiling (on_ceil: inside a posture-6 arm)"""
    out, i = [], 0
    while i < len(toks):
        t = toks[i]
        if toks[i:i + 5] == PATROL_4U:
            if where in CEIL_P: out += [bytes([OP_CALL, 83])] if on_ceil else P_CEIL
            else: out += PATROL_GU
            i += 5; continue
        if t[0] == OP_ROUTE:
            assert len(t) == 3 and t[2] == 0, ('4U route op', t.hex())
            seen['routes'].append(where + (t[1],)); out += PATROL_GU; i += 1; continue
        if is_block(t, lens) and t[1] == 0x00:
            arms, end = block(toks, i, lens)
            if t[0] in (OP_WEAK, OP_TIRED):
                assert len(arms) == 2 and arms[1][0] == bytes([t[0], 2]), ('4U weak / tired block', t.hex())
                body = arms[0][1]
                if t[0] == OP_WEAK:         # the route picked by op 0x63, then 3/82
                    assert len(body) == 7 and body[0] == bytes([OP_PICK, 0]) and body[1] == bytes([OP_PICK, 1, 1]) \
                        and body[3] == bytes([OP_PICK, 2]) and body[5] == bytes([OP_PICK, 0xff]) \
                        and body[2][0] == body[4][0] == OP_ROUTE and body[6] == SLEEP, ('4U weak arm', where)
                    seen['routes'] += [where + (body[2][1],), where + (body[4][1],)]
                    seen['spots'].append(where + ('sleep',))
                else:                       # tired: the route, then s53 (3/76)
                    assert t == bytes([OP_TIRED, 0, TIRED_ARG]) and len(body) == 2 and body[0][0] == OP_ROUTE \
                        and body[1] == REST, ('4U tired arm', where)
                    seen['routes'].append(where + (body[0][1],))
                    seen['spots'].append(where + ('rest',))
                other = gu_form(arms[1][1], lens, where, seen, on_ceil)
                out += PATROL_GU if other == PATROL_GU else [t] + PATROL_GU + [arms[1][0]] + other + [toks[end]]
            else:
                assert t[0] == OP_POSTURE and not arms[0][1], ('4U g0 s1: unexpected block', where, t.hex())
                out.append(t)
                for a, b in arms[1:]:
                    out.append(a); out += gu_form(b, lens, where, seen, a == bytes([OP_POSTURE, 1, 6]))
                out.append(toks[end])
            i = end + 1; continue
        assert t[0] == OP_CALL and t[1] in CALLED_S1, ('4U g0 s1: unexpected token', where, t.hex())
        out.append(t); i += 1
    return out


def sig(toks):
    """tokens -> 'posture{ 6: P else: s46 } s80' (P = GU's patrol body)"""
    out, i = [], 0
    while i < len(toks):
        if toks[i:i + 5] == PATROL_GU:
            out.append('P'); i += 5; continue
        t = toks[i]
        if t[0] == OP_CALL: out.append('s%d' % t[1])
        elif t[0] in (OP_POSTURE, OP_WEAK, OP_TIRED) and t[1] == 0:
            out.append({OP_POSTURE: 'posture{', OP_WEAK: 'weak{', OP_TIRED: 'tired{'}[t[0]])
        elif t[0] in (OP_POSTURE, OP_WEAK) and t[1] == 1: out.append('%d:' % t[2])
        elif t[0] in (OP_POSTURE, OP_WEAK, OP_TIRED) and t[1] == 2: out.append('else:')
        elif t[0] in (OP_POSTURE, OP_WEAK, OP_TIRED) and t[1] == 0xff: out.append('}')
        else: out.append(t.hex())
        i += 1
    return ' '.join(out)


def think(g, g4, lens, one4, oneg):
    """his g0 s1 (bytes) from GU's and 4U's (module docstring)"""
    for k in CALLED_S1:
        assert oneg(g[1][k]) == one4(g4[1][k]) == g[1][k], ('GU g1 s%d differs from 4U\'s' % k)
    seen = set(); todo = [46, 80, 82, 83]
    while todo:
        k = todo.pop()
        if k in seen: continue
        seen.add(k); todo += [t[1] for t in emc.tokens(g[1][k], lens) if t[0] == OP_CALL]
    assert sorted(seen) == sorted(CALLED_S1), sorted(seen)
    gs1, s4 = g[0][S1], one4(g4[0][S1])
    assert oneg(gs1) == gs1 and s4 == g4[0][S1], 'g0 s1 has an em / variant switch now'
    assert emc.tokens(gs1, lens) == PATROL_GU + [b'\xff'], 'GU g0 s1 is no longer the bare patrol'
    assert [bytes([0x96 if t[0] == 0x36 else 0x97 if t[0] == 0x4d else t[0]]) + t[1:] for t in PATROL_4U] \
        == PATROL_GU
    t4 = emc.tokens(s4, lens)
    assert t4[0] == bytes([OP_STAGE, 0]) and t4[-1] == b'\xff', '4U g0 s1 head / end changed'
    stages, end = block(t4, 0, lens)
    assert end == len(t4) - 2, '4U g0 s1: more after its stage switch'
    assert cases(stages[1:]) == [STAGE_4U2, STAGE_4U4, STAGE_4U13, 'else'] and not stages[0][1], cases(stages[1:])
    assert stages[-1][1] == [bytes([OP_CALL, 82])], '4U g0 s1: its else is no longer g1 s82'
    ceil = route0_ceiling()
    assert ceil == CEIL_ROUTE0 and CEIL_P <= ceil, ('4U ceiling routes 0', sorted(ceil))
    found = {'routes': [], 'spots': []}
    out = {}
    for st in (STAGE_4U2, STAGE_4U4):
        body = [b for t, b in stages[1:] if t[1] == 1 and t[2] == st][0]
        areas, aend = block(body, 0, lens)
        assert aend == len(body) - 1 and body[0] == bytes([OP_AREA, 0]) and not areas[0][1], ('4U stage', st)
        case = [body[0]]
        sigs = {}
        for a, b in areas[1:]:
            key = a[2] if a[1] == 1 else 'else'
            arm = gu_form(b, lens, (st, key), found)
            sigs[key] = sig(arm)
            case += [a] + arm
        case.append(body[aend])
        assert sigs == S1_CASES[st], (st, sigs)
        out[st] = case
    assert found['routes'] == S1_ROUTES and found['spots'] == S1_SPOTS, found
    toks = [bytes([OP_STAGE, 0]), bytes([OP_STAGE, 1, STAGE_GU_4U2])] + out[STAGE_4U2] + \
           [bytes([OP_STAGE, 1, STAGE_GU_14])] + out[STAGE_4U4] + [bytes([OP_STAGE, 2])] + PATROL_GU + \
           [bytes([OP_STAGE, 0xff]), b'\xff']
    s1 = b''.join(toks)
    assert emc.tokens(s1, lens) == toks
    return s1


def cmdtbl(gu, tbl_4u, lens, notes):
    """GU em003_00_cmdtbl bytes + 4U em036_cmd bytes -> his table (bytes)"""
    ver, g = emc.parse(gu)
    assert emc.build(g, ver) == gu, 'GU em003_00_cmdtbl does not rebuild byte for byte'
    _, g4 = emc.parse(tbl_4u)
    one4 = lambda s: emc.em_only(s, EM_4U, lens, 0x46)
    oneg = lambda s: emc.em_only(s, VAR_GU, lens, 0x92)
    for k in CALLED:
        assert oneg(g[1][k]) == one4(g4[1][k]), ('GU g1 s%d differs from 4U\'s' % k)
    s4 = one4(g4[1][S87])
    assert s4 == g4[1][S87] and oneg(g[1][S87]) == g[1][S87], 's87 has an em / variant switch now'
    o4, a4, e4, r4 = switch(s4, lens, OP_STAGE)
    og, ag, eg, rg = switch(g[1][S87], lens, OP_STAGE)
    assert cases(a4) == [STAGE_4U2, STAGE_4U4, 'else'] and not a4[2][1], ('4U s87 stage cases', cases(a4))
    assert cases(ag) == [STAGE_GU_14, 'else'] and not ag[1][1], ('GU s87 stage cases', cases(ag))
    assert (og, eg, rg) == (o4, e4, r4) and ag[1][0] == a4[2][0], 'switch tokens differ'
    targets, calls = check_case_2(a4[0][1], lens)
    assert targets == [1, 0, 3, 2] and calls == [68, 52, 68, 52], (targets, calls)
    case254 = bytes([OP_STAGE, 0x01, STAGE_GU_4U2])
    s87 = og + case254 + a4[0][1] + ag[0][0] + ag[0][1] + ag[1][0] + ag[1][1] + eg + rg
    emc.tokens(s87, lens)
    s1 = think(g, g4, lens, one4, oneg)
    old, g[1][S87] = g[1][S87], s87
    old1, g[0][S1] = g[0][S1], s1
    out = emc.build(g, ver)
    _, back = emc.parse(out)
    _, g0 = emc.parse(gu)
    diff = [(gi, si) for gi in range(len(g0)) for si in range(len(g0[gi])) if back[gi][si] != g0[gi][si]]
    assert diff == [(0, S1), (1, S87)] and [len(x) for x in back] == [len(x) for x in g0], diff
    notes.append('AI table em003_01_cmdtbl: GU em003_00_cmdtbl with g1 s87 = 4U em036_cmd s87\'s stage-2 case as 254 '
                 '(area 2 floor 2: points 1 / 0, area 3 floor 3: points 3 / 2; s68 + s52) + GU\'s stage-14 case; %d -> '
                 '%d bytes; g0 s1 = 4U g0 s1\'s stage-2 case as 254 and stage-4 case as 14 (posture / weak arms, s46 / '
                 's80 / s82 / s83 as 4U; 4U\'s patrol, route walks, sleep and rest as GU\'s patrol body, 4U\'s '
                 'ceiling patrols (route 0 of 254 areas 2 / 7, 14 areas 5 / 6) as g1 s83 on the ceiling) + GU\'s '
                 'body for every other stage; %d -> %d bytes; every other script GU\'s (tools/ai_em003_01.py)'
                 % (len(old), len(s87), len(old1), len(s1)))
    # PR 89 Nachtrag 4 (2026-12-15): every 4U action of his maps reached but GAP_4U (Oroshi Kirin's rule)
    import ai4u
    u37 = [[one4(s) for s in grp] for grp in emc.parse(emc.to_gu(tbl_4u))[1]]
    # Nachtrag 6 (2026-12-16, C): g20 s0 = 4U's arrival after GU's walk-in ops (tools/ai4u.py arrival_g20): `88`,
    # then per stage (4U 2 / 4 as 254 / 14) area x came-from (2 <-> 3, 5 <-> 6: the ceiling ways) `01 00 05 02 0a`
    # (setTarget kind 5 sub 2, GU's same op, S) + g1 s86 (on the ceiling, posture 6: weakened 3/96 else 3/93); s86 is
    # GU's = 4U's (asserted above: CALLED), so the call stays. GU's g20 s0 was `88 a0 00 00 a1 00` (asserted)
    stages = [(STAGE_4U2, STAGE_GU_4U2), (STAGE_4U4, STAGE_GU_14)]
    assert ai4u.hexes(back[20][0], lens) == ['88', 'a00000', 'a100', 'ff'], ai4u.hexes(back[20][0], lens)
    back[20][0] = ai4u.arrival_g20(u37, lens, dict(stages), notes, 'g20 s0 (arrival)', ours=back)
    ai4u.check_own_points(back[20][0], lens, 'em037', stages, 'Red Khezu arrival', notes, entry='red_khezu')
    out = emc.build(back, ver)
    ai4u.check_reach(u37, back, lens, stages, ai4u.aat_kinds(DONOR_INDEX), GAP_4U, notes, label='Red Khezu')
    return out
