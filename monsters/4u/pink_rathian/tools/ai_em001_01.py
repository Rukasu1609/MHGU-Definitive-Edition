"""ai_em001_01.py : the Rath variants' own AI tables (manifest field 37): Pink Rathian's enemy\\cmd_tbl\\em001_01_cmdtbl
(build_em001_01_arc.py) and Azure Rathalos' em002_01_cmdtbl (monsters/4u/azure_rathalos/tools/build_em002_01_arc.py, which
imports this): GU's em001_00_cmdtbl (shared by every GU Rathian / Rathalos arc) with one script changed, g0 s1, the
think with no hunter to fight, which gets 4U's stage cases of their quests' stages back (2026-12-01, phase 3). C unless
marked. The porting guide's rule (Red Khezu's / Purple Gypceros' g0 s1: GU replaced 4U's whole no-target think with its
patrol engine on every map; a port gets 4U's case of every stage of its quests, in GU's form).

4U (em001_cmd g0 s1, the same table and bodies for em 1..6: no op-0x46 switch in it, asserted): `14 1e` (g1 s30: down
to the ground, 3/2 or 3/27 from the air, 4/1 or 4/22 from posture 3), then AI condition 9 (`6f 00 09`, GU slot 133
id 9 = cf4950: 0 for species 1 (the Rathians), 1 for species 2 (the Rathaloses), C; GU's own g1 s15 keeps the same
split): case 0 lists 4U stages 1, 2, 3, 5, 7, 13, 17, 18 (Rathian's), the else 1, 5, 7, 13, 15 (Rathalos'); each
a STAGE switch (op 0x2a) of AREA switches (op 0x07) whose arms are:
  P     4U's patrol `4e 00, 4e 02, 36 00 00, 4e ff, 4d 00` (route 0 of the area; ops 0x36 / 0x4d are GU no-ops,
        0x8470c);
  F     `76 00 08 { 00 03 39 (3/57), 14 1e } 76 02 76 ff`: op 0x76 = the quest flag word & 8 (GU 0x898cc reads
        [[this+0x1428]+0x958], 4U 0x9531d4 [[this+0xe28]+0xad0]: the same test, S that the two words are the same
        flags), then 3/57 (GU cf2220 -> cfc61c, every variant) and s30; GU's AI never starts 3/57 any more;
  W     weak (op 0x35, HP at or below the weakened ratio): a walk target by op 0x63 (`01 00 05 08 n`, area_patrol key
        127) or route walks (op 0x06), g1 s64 (2/2 / 2/1), 2/7, then `6b`, 1/6 (sleep; under op 0x16 05 or bare);
  T     tired (`41 00 0f`, GU 0x87c94: the stamina word <= 150 or the tired state) with op 0x67 (GU 0x89128) choosing
        P / s28 or g1 s15 (walk to the eating point, then s74: 1/11 / 1/12, which GU's class no longer has: both go to
        bc8b0, C);
  s28   `20 1c` (op 0x20: go to g0 s28, his idle: 0/255, 1/1 or a walk to a random point and 2/1 / 2/7; GU's g0 s28 =
        4U's, asserted), also every area without a case.
GU's g0 s1 is `14 1e` + GU's patrol body `4e 00, 4e 02, 96 00 00, 4e ff, 97 00` on every stage and area. GU's patrol
start (0x8a7fc) does GU's own sleep / eating walk to the map_info spot (this+0x1404 bits 7 / 8) and plays the
area_act_tbl kinds 2 / 3; GU's Rath class sleeps and eats only that way (its AI starts neither 1/6 nor s15 / s74).
GU's form (Red Khezu's rules): P -> GU's patrol body; W's body and T's s15 (4U's sleep and eating walks, which GU does
in its patrol start) -> GU's patrol body; a W / T / op-0x67 block whose arms are then all the patrol body -> the patrol
body alone; F and s28 stay 4U's (GU runs both ops and the actions, the same scripts). 4U stage -> GU stage number in
this table: as GU's own translation of the class's other stage cases (phase 1, C): 2 -> 254 (the Sunken Hollow alias,
core ai_stage_maps), 5 -> 182 (the Heaven's Mount alias), 17 -> 5 (Dunes), 15 -> 12 (Volcanic Hollow). Only the stages
of the two ports' quests are taken (Pink: 2, 5, 17, her 843 on 4U's night Dunes 18 runs on GU 5 = 17's case; Azure: 5,
15); every other stage keeps GU's patrol body. The result per stage / area is asserted against SIG below.
"""
import emc

EMC_TYPE = 0x3AABBA02
S1, S28 = 1, 28
OP_STAGE, OP_AREA, OP_CALL, OP_COND = 0x2a, 0x07, 0x14, 0x6f
OP_WEAK, OP_TIRED, OP_EAT, OP_FLAG, OP_GOTO = 0x35, 0x41, 0x67, 0x76, 0x20
COND_SEX = 9
STAGES = {2: 254, 5: 182, 17: 5, 15: 12}            # 4U stage -> GU number in this table (docstring)
EM_PINK, DONOR_INDEX, KIND8_GU = 3, 0, 190            # 4U em 3; GU Rathian's area record 0; its kind 8 (Nachtrag 4)
ARRIVAL = {}
EM_AZURE, DONOR_AZURE = 4, 3                          # 4U em 4; GU Rathalos' area record 3 (Nachtrag 6)
STAGES_AZURE = {5: 182, 15: 12}                       # his quests: Heaven's Mount (4U 5), Volcanic Hollow (4U 15)
GAP_4U = {   # 4U em-3 actions on her maps not started by a reachable script here (Nachtrag 4), C unless marked
    (1, 12): 'g1 s74 `24 -> 1/12 else 1/11`, then 4U\'s route walk (op 0x06) to an own point: 4U\'s no-target '
             'think g1 s15 (the tired eating walk, condition 9 case 0) -> g1 s74; this table runs GU\'s patrol body '
             'there (GU\'s patrol start walks to the eating spot itself). GU\'s Rath class has no 1/11 / 1/12: both '
             'fall to its default bc8b0 (C, the module text), so starting them would play nothing of 4U\'s: a class '
             'action port, not built',
    (1, 11): 'the same (g1 s74)'}
GAP_AZURE = dict(GAP_4U)   # his 4U actions not reached here (Nachtrag 6): the same class script g1 s74 (C, the check)
TAKE = {0: (2, 5, 17), 'else': (5, 15)}             # condition-9 arm -> the 4U stages of the two ports' quests
PATROL_4U = [bytes.fromhex(x) for x in ('4e00', '4e02', '360000', '4eff', '4d00')]
PATROL_GU = [bytes.fromhex(x) for x in ('4e00', '4e02', '960000', '4eff', '9700')]
FLAG = [bytes.fromhex(x) for x in ('760008', '000339', '141e', '7602', '76ff')]
GOTO28 = bytes([OP_GOTO, S28])
# GU's form per (condition-9 arm, 4U stage): {area: signature} (P = GU's patrol body, F = the flag block, s28 = g0 s28)
SIG = {
    (0, 2): {1: 'P', 2: 'P', 4: 'tired{ P else: F P }', 5: 'P', 7: 'P', 8: 'P', 9: 'P', 'else': 's28'},
    (0, 5): {1: 'P', 2: 'F P', 3: 'P', 5: 'P', 6: 'tired{ eat{ s28 else: P } else: s28 }', 8: 'P', 'else': 's28'},
    (0, 17): {1: 'P', 2: 'P', 4: 'P', 5: 'P', 7: 'P', 10: 'P', 'else': 's28'},
    ('else', 5): {1: 'P', 2: 'F P', 3: 'P', 5: 'P', 6: 'tired{ eat{ s28 else: P } else: s28 }', 8: 'P',
                  'else': 's28'},
    ('else', 15): {1: 'P', 2: 'P', 4: 'F P', 6: 'P', 8: 'P', 9: 'weak{ P else: s28 }', 'else': 's28'},
}


def is_block(t, lens):
    return t[0] < len(lens) and lens[t[0]] >= 0x80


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


def key(t):
    return 'else' if t[1] == 0x02 else int.from_bytes(t[2:], 'little')


def sleep_walk(body, lens):
    """4U's weak arm: walk targets (op 0x63 of `01 00 05 08 n`) / route walks, then s64 + 2/7, then 6b + 1/6
    (asserted)"""
    flat = bytes(b''.join(body))
    assert flat.endswith(bytes.fromhex('6b000106')) or bytes.fromhex('6b000106') in flat, ('weak arm', flat.hex())
    for t in body:
        assert t[0] in (0x63, 0x01, 0x06, OP_CALL, 0x00, 0x16, 0x6b), ('weak arm op', t.hex())
        if t[0] == OP_CALL: assert t[1] == 64, t.hex()
        if t[0] == 0x00 and len(t) == 3: assert (t[1], t[2]) in ((2, 7), (1, 6)), t.hex()
        if t[0] == 0x01: assert t[1:4] == bytes([0, 5, 8]), t.hex()


def gu_form(toks, lens):
    """4U arm tokens -> GU's form (docstring)"""
    out, i = [], 0
    while i < len(toks):
        t = toks[i]
        if toks[i:i + 5] == PATROL_4U:
            out += PATROL_GU; i += 5; continue
        if toks[i:i + 5] == FLAG:
            out += FLAG; i += 5; continue
        if t == GOTO28:
            out.append(t); i += 1; continue
        if t == bytes([OP_CALL, 15]):                  # the eating walk (s15 -> s74): GU's patrol start does it
            out += PATROL_GU; i += 1; continue
        if is_block(t, lens) and t[1] == 0x00 and t[0] in (OP_WEAK, OP_TIRED, OP_EAT):
            arms, end = block(toks, i, lens)
            assert len(arms) == 3 and not arms[0][1] or len(arms) == 2, ('block arms', t.hex())
            if len(arms) == 3: arms = arms[1:]
            first = arms[0][1]
            if t[0] == OP_WEAK:
                sleep_walk(first, lens); a = PATROL_GU
            else:
                if t[0] == OP_TIRED: assert t == bytes([OP_TIRED, 0, 0x0f]), t.hex()
                a = gu_form(first, lens)
            assert arms[1][0] == bytes([t[0], 2]), ('else arm', t.hex())
            b = gu_form(arms[1][1], lens)
            out += a if a == b else [t] + a + [arms[1][0]] + b + [toks[end]]
            i = end + 1; continue
        raise AssertionError('4U g0 s1: unexpected token %s' % t.hex())
    return out


def sig(toks):
    out, i = [], 0
    while i < len(toks):
        if toks[i:i + 5] == PATROL_GU: out.append('P'); i += 5; continue
        if toks[i:i + 5] == FLAG: out.append('F'); i += 5; continue
        t = toks[i]
        if t == GOTO28: out.append('s28')
        elif t[0] in (OP_WEAK, OP_TIRED, OP_EAT) and t[1] == 0:
            out.append({OP_WEAK: 'weak{', OP_TIRED: 'tired{', OP_EAT: 'eat{'}[t[0]])
        elif t[0] in (OP_WEAK, OP_TIRED, OP_EAT) and t[1] == 2: out.append('else:')
        elif t[0] in (OP_WEAK, OP_TIRED, OP_EAT) and t[1] == 0xff: out.append('}')
        else: out.append(t.hex())
        i += 1
    return ' '.join(out)


def think(g, g4, lens):
    """the new g0 s1 (bytes) from GU's and 4U's tables (docstring)"""
    gs1, s4 = g[0][S1], g4[0][S1]
    assert emc.em_only(s4, 3, lens, 0x46) == s4, '4U g0 s1 has an em switch now'
    assert emc.tokens(gs1, lens) == [bytes([OP_CALL, 30])] + PATROL_GU + [b'\xff'], 'GU g0 s1 changed'
    assert g[0][S28] == g4[0][S28], 'GU g0 s28 is no longer 4U\'s'
    t4 = emc.tokens(s4, lens)
    assert t4[0] == bytes([OP_CALL, 30]) and t4[1] == bytes([OP_COND, 0, COND_SEX]) and t4[-1] == b'\xff'
    conds, end = block(t4, 1, lens)
    assert end == len(t4) - 2 and [key(a) if a[1] else None for a, _ in conds] == [None, 0, 'else'], 'condition 9'
    toks = [t4[0], t4[1]]
    found = {}
    for ct, cbody in conds[1:]:
        stages, send = block(cbody, 0, lens)
        assert send == len(cbody) - 1 and cbody[0] == bytes([OP_STAGE, 0])
        st4 = {key(a): b for a, b in stages[1:]}
        assert st4['else'] == [GOTO28], '4U g0 s1: a stage-switch else that is not g0 s28'
        toks.append(ct)
        toks.append(cbody[0])
        for st in TAKE[key(ct)]:
            body = st4[st]
            areas, aend = block(body, 0, lens)
            assert aend == len(body) - 1 and body[0] == bytes([OP_AREA, 0]) and not areas[0][1], ('stage', st)
            case = [body[0]]
            sigs = {}
            for a, b in areas[1:]:
                arm = gu_form(b, lens)
                sigs[key(a)] = sig(arm)
                case += [a] + arm
            case.append(body[aend])
            found[(key(ct), st)] = sigs
            toks += [bytes([OP_STAGE, 1, STAGES[st]])] + case
        toks += [bytes([OP_STAGE, 2])] + PATROL_GU + [bytes([OP_STAGE, 0xff])]
    toks += [bytes([OP_COND, 0xff]), b'\xff']
    assert found == SIG, found
    s1 = b''.join(toks)
    assert emc.tokens(s1, lens) == toks
    return s1


def cmdtbl(gu, tbl_4u, lens, notes, path):
    """GU em001_00_cmdtbl bytes + 4U em001_cmd bytes -> the variant's table (bytes)"""
    ver, g = emc.parse(gu)
    assert emc.build(g, ver) == gu, 'GU em001_00_cmdtbl does not rebuild byte for byte'
    _, g4 = emc.parse(tbl_4u)
    s1 = think(g, g4, lens)
    old, g[0][S1] = g[0][S1], s1
    out = emc.build(g, ver)
    _, back = emc.parse(out)
    _, g0 = emc.parse(gu)
    diff = [(gi, si) for gi in range(len(g0)) for si in range(len(g0[gi])) if back[gi][si] != g0[gi][si]]
    assert diff == [(0, S1)] and [len(x) for x in back] == [len(x) for x in g0], diff
    notes.append('AI table %s: GU em001_00_cmdtbl with g0 s1 = 4U em001_cmd g0 s1\'s stage cases of the ports\' quest '
                 'stages (condition 9 case 0: 4U 2 / 5 / 17 as 254 / 182 / 5; else: 4U 5 / 15 as 182 / 12) '
                 'in GU\'s form '
                 '(patrol, sleep and eating walks as GU\'s patrol body; the flag block 3/57 and g0 s28 as 4U), GU\'s '
                 'patrol body for every other stage; %d -> %d bytes; every other script GU\'s (tools/ai_em001_01.py)'
                 % (path, len(old), len(s1)))
    # PR 89 Nachtrag 4 (2026-12-15, "bau alles wie in MH4U"), C unless marked: 4U's arrival g20 s0 (flying: on stage
    # 17 / 18 area 5 g1 s102, then the landing 3/86, on stage 15 area 2 3/95) as her area kind 8 (GU's s190 `14 1e`,
    # the landing of leap types 0 / 1), appended to group 1 (section AATO, module/area_kinds.c); then every 4U action
    # of her maps reached but GAP_4U (Oroshi Kirin's rule, tools/ai4u.py)
    import ai4u
    if path.endswith('em001_01_cmdtbl'):
        assert ai4u.hexes(back[1][KIND8_GU], lens) == ['141e', 'ff'], 'GU Rathian kind 8 changed'
        u3 = [[emc.em_only(s, EM_PINK, lens) for s in grp] for grp in emc.parse(emc.to_gu(tbl_4u))[1]]
        back[1].append(ai4u.arrival_4u(u3[20][0], lens, STAGES, notes, 'kind 8 (landing)'))
        ARRIVAL.update(kind8=len(back[1]) - 1)
        ai4u.check_reach(u3, back, lens, sorted(STAGES.items()), ai4u.aat_kinds(DONOR_INDEX) + [ARRIVAL['kind8']],
                         GAP_4U, notes, label='Pink Rathian')
        out = emc.build(back, ver)
    # Nachtrag 6 (2026-12-16, C): Azure Rathalos the same way. His 4U g20 s0 (em 4): stage 5 `0c CASE 1 -> 88, 3/86`;
    # stage 15 `0c CASE 1 -> 88, area 2 -> 3/95, else 3/86` (flying in: the landing). GU's Rathalos record (index 3)
    # lands leap types 0 / 1 by kind 8 = g1 s190 `14 1e` (asserted); his own kind 8 = 4U's body (88 dropped), section
    # AATO (monsters/4u/azure_rathalos/tools/build_em002_01_arc.py).
    elif path.endswith('em002_01_cmdtbl'):
        assert ai4u.hexes(back[1][KIND8_GU], lens) == ['141e', 'ff'], 'GU Rathalos kind 8 changed'
        import routes_hm
        ai4u.aat_kinds(DONOR_AZURE)                    # loads routes_hm._MOVE
        assert routes_hm._MOVE[1][12 + 44 * DONOR_AZURE + 8] == KIND8_GU, 'GU Rathalos record: kind 8 is not s190'
        u4 = [[emc.em_only(s, EM_AZURE, lens) for s in grp] for grp in emc.parse(emc.to_gu(tbl_4u))[1]]
        back[1].append(ai4u.arrival_4u(u4[20][0], lens, STAGES_AZURE, notes, 'kind 8 (landing)'))
        ARRIVAL.update(kind8=len(back[1]) - 1)
        ai4u.check_reach(u4, back, lens, sorted(STAGES_AZURE.items()),
                         ai4u.aat_kinds(DONOR_AZURE) + [ARRIVAL['kind8']], GAP_AZURE, notes, label='Azure Rathalos')
        out = emc.build(back, ver)
    return out
