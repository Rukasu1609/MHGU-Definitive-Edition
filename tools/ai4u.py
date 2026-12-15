"""ai4u.py : shared helpers for the ports' AI tables (monsters/*/*/tools/ai_*.py): 4U's patrol bodies in GU's language and
the reachability check every table asserts (PR 89 Nachtrag 3, 2026-12-15; side-session audit-missing-moves.md). C unless
marked.

Reachability (`reached`): the scripts a table can run, from the root g0 s0, every script of groups 2.. (engine groups:
g8 s0 the combat start, g16 the frenzy start, g20 s0 the area arrival, ...) and, for a GU table, the group-1 scripts GU's
area-move engine picks by number (the monster's area_act_tbl record, `aat_kinds`), over `14 n` (group 1) and `20 n`
(group 0). `stage_view` reduces every op-0x2a stage switch to one stage (its case, else the ELSE arm), so a check can ask
"what can 4U run on the maps of his quests" and compare it with "what can ours run on the same maps".

Patrol (`patrol_4u`): a 4U patrol body (g0 s1 of most classes) in GU's language, Capcom's own conversion where it has one:
  - 4U's route patrol `4e 00, 4e 02, 36 00 00, 4e ff, 4d 00` -> GU's engine patrol `4e 00, 4e 02, 96 00 00, 4e ff, 97 00`
    (Capcom's conversion, asserted in monsters/4u/purple_gypceros/tools/ai_em009_01.py and Great Jaggi's g0 s5);
  - every op-0x35 block (weakened) whose IF arm walks one of 4U's own routes (op 0x06, the route op GU runs as a no-op,
    handler 0x8470c) -> GU's engine patrol in that arm: 4U walks a weakened monster to its sleep spot by such a route,
    GU walks it there through its patrol (the weakened path of the patrol op, as for Oroshi Kirin, Pink Rathian's note);
  - any other arm that walks one of 4U's own routes (op 0x06: 4U's "walk route n, then an idle action") -> GU's engine
    patrol in that arm too: GU has no op that walks a 4U emd route (S: no GU op handler reads emd word 19), and the idle
    after the walk would play where he stands (the listed actions go to the table's notes);
  - op-0x2a stage cases: 4U's stage numbers -> the number GU's stage op reads on that map (GU_STAGE below, or the
    table's own `extra` numbers for the ports' alias maps); a case whose 4U stage has no number here is dropped (listed);
  - ops whose 4U meaning GU does not share (FOUR_ONLY) must not be left: the case holding one is dropped (listed).
"""
import emc

# GU's numbers for 4U's stages in GU's own tables' op-0x2a cases (C: em001_00_cmdtbl's case lists align 4U 1 -> 11,
# 2 -> 254, 3 -> 13, 5 -> 182, 13 -> 250, 15 -> 12, 17 -> 5, 18 -> 248, module/stage_alias.c; 4 -> 14 in em024_00 g1 s0)
GU_STAGE = {1: 11, 2: 254, 3: 13, 4: 14, 5: 182, 13: 250, 15: 12, 17: 5, 18: 248}
GU_NOOP = {0x03, 0x06, 0x2d, 0x36, 0x39, 0x46, 0x4d, 0x62, 0x8d, 0x9f, 0xa4, 0xa5, 0xa6}   # GU handler 0x8470c (C)
# ops GU runs with another meaning than 4U, or not at all (build_seltas_arc.py EMC_4U_ONLY + 4U's route / patrol ops)
FOUR_ONLY = {0x03, 0x05, 0x06, 0x36, 0x40, 0x46, 0x49, 0x4a, 0x4d, 0x5d, 0x7e, 0x8a, 0x8b, 0x8c, 0x8d}
OP_STAGE, OP_WEAK, OP_ROUTE, OP_CALL, OP_GOTO = 0x2a, 0x35, 0x06, 0x14, 0x20
PATROL_4U = ['4e00', '4e02', '360000', '4eff', '4d00']
PATROL_GU = ['4e00', '4e02', '960000', '4eff', '9700']


def tok(s, lens):
    return emc.tokens(s, lens)


def hexes(s, lens):
    return [t.hex() for t in emc.tokens(s, lens)]


def is_block(op, lens):
    return op < len(lens) and lens[op] >= 0x80


def block_end(toks, i, lens):
    """index of the END token of the block opened at toks[i]"""
    op, depth = toks[i][0], 0
    for j in range(i, len(toks)):
        t = toks[j]
        if len(t) >= 2 and is_block(t[0], lens) and t[0] == op:
            if t[1] == 0x00: depth += 1
            elif t[1] == 0xff:
                depth -= 1
                if depth == 0: return j
    raise AssertionError('open block %s' % toks[i].hex())


def arms(toks, i, lens):
    """[(key, start, end)] of the block opened at toks[i]: key = the IF arm 'if' (tokens after the opener), a case value,
    or 'else'; start / end = token range of the arm's body"""
    op, j = toks[i][0], block_end(toks, i, lens)
    out, cur, k, depth = [], ('if', i + 1), i + 1, 0
    while k < j:
        t = toks[k]
        if len(t) >= 2 and is_block(t[0], lens) and t[0] == op and t[1] == 0x00:
            k = block_end(toks, k, lens) + 1; continue
        if t[0] == op and len(t) >= 2 and t[1] in (0x01, 0x02):
            out.append((cur[0], cur[1], k))
            cur = (int.from_bytes(t[2:], 'little') if t[1] == 0x01 else 'else', k + 1)
        k += 1
    out.append((cur[0], cur[1], j))
    return [a for a in out if not (a[0] == 'if' and a[1] == a[2])], j


def has_op(toks, ops):
    return any(t[0] in ops for t in toks)


def patrol_4u(s, lens, stages, notes, g1=None, what='g0 s1', keep_routes=False):
    """4U patrol body s (already reduced to the species) in GU's language (module docstring). stages = the 4U stages whose
    cases stay ({4U: GU number}); every other stage case is dropped; g1 = the table's group 1: a call of a script that
    is only 4U's route patrol becomes GU's patrol in place; keep_routes (PR 89 Nachtrag 10): 4U's route walks `06 a b`
    stay as they are, for module/route4u.c (the table's entry must list them in tools/route4u.py WALKS, whose records
    assert each one); returns the script bytes"""
    gu_patrol = [bytes.fromhex(x) for x in PATROL_GU]
    dropped, routes, smap, inlined = [], [], dict(stages), []

    def direct(toks):
        """the tokens of toks outside its nested blocks"""
        out, i = [], 0
        while i < len(toks):
            t = toks[i]
            if len(t) >= 2 and is_block(t[0], lens) and t[1] == 0x00:
                i = block_end(toks, i, lens) + 1; continue
            out.append(t); i += 1
        return out

    def arm(inner, label):
        """(tokens, routed) of one arm: GU's patrol when 4U walks one of its routes in it (op 0x06 among its own tokens,
        or a nested arm that walks one followed by an action of this arm: 4U's "walk the route, then idle")"""
        acts_of = lambda ts: ' '.join('%d/%d' % (u[1], u[2]) for u in ts if u[0] == 0 and len(u) == 3) or 'walk only'
        isblk = lambda u: len(u) >= 2 and is_block(u[0], lens) and u[1] == 0x00
        walks = any(u[0] == OP_ROUTE for u in direct(inner))
        if keep_routes: return conv(inner, label)
        if not walks:
            res, routed = conv(inner, label)
            if not (routed and any(u[0] == 0 and len(u) == 3 for u in direct(inner))):
                return res, routed
        routes.append('%s: %s' % (label, acts_of(inner)))
        # what 4U plays before it starts the walk stays (Brute's `A1/17 06 .. A1/10`: 1/17, then the walk; Plum's
        # `A1/4 63 { 06 .. } A1/12`: 1/4, then the walk); from the walk on: GU's patrol
        i = 0
        while i < len(inner):
            if inner[i][0] == OP_ROUTE: break
            if isblk(inner[i]):
                j = block_end(inner, i, lens)
                if not walks and conv(inner[i:j + 1], label)[1]: break
                i = j + 1; continue
            i += 1
        head = conv(inner[:i], label)[0] if i else []
        return head + list(gu_patrol), True

    def conv(toks, label):
        out, i, routed = [], 0, False
        while i < len(toks):
            t = toks[i]
            if [x.hex() for x in toks[i:i + 5]] == PATROL_4U:
                out += gu_patrol; i += 5; continue
            if g1 is not None and t[0] == OP_CALL and len(t) == 2 and hexes(g1[t[1]], lens) == PATROL_4U + ['ff']:
                inlined.append('g1 s%d' % t[1])        # a call of a script that is only 4U's route patrol
                out += gu_patrol; i += 1; continue
            if len(t) >= 2 and is_block(t[0], lens) and t[1] == 0x00:
                al, j = arms(toks, i, lens)
                if t[0] == OP_STAGE:
                    body = [t]
                    for key, a, b in al:
                        if key == 'if': continue
                        if key != 'else' and key not in smap:
                            dropped.append('stage %d' % key); continue
                        inner = toks[a:b]
                        if has_op(inner, FOUR_ONLY - {OP_ROUTE, 0x36, 0x4d}):
                            dropped.append('stage %s (4U-only ops %s)' % (key, sorted(
                                '%02x' % x for x in {u[0] for u in inner} & FOUR_ONLY)))
                            continue
                        body.append(bytes((OP_STAGE, 0x01, smap[key])) if key != 'else' else bytes((OP_STAGE, 0x02)))
                        res, r = conv(inner, '%s stage %s' % (label, key))
                        body += res; routed |= r
                    body.append(bytes((OP_STAGE, 0xff)))
                    out += body if len(body) > 2 else []
                    i = j + 1; continue
                body = [t]
                for key, a, b in al:
                    if key != 'if':
                        body.append(toks[a - 1])
                    res, r = arm(toks[a:b], '%s %02x %s' % (label, t[0], key))
                    body += res; routed |= r
                body.append(toks[j])
                out += body
                i = j + 1; continue
            assert t[0] != OP_ROUTE or keep_routes, ('a 4U route op outside a block', what)
            if t[0] == OP_ROUTE: routes.append('%s: `%s` kept (module/route4u.c)' % (label, t.hex()))
            out.append(t); i += 1
        return out, routed

    toks = tok(s, lens)
    res, _ = conv(toks, what)
    b = b''.join(res)
    left = {t[0] for t in tok(b, lens)} & (FOUR_ONLY - ({OP_ROUTE} if keep_routes else set()))
    assert not left, ('4U-only op left in', what, sorted('%02x' % x for x in left))
    notes.append('%s: 4U body in GU\'s language (tools/ai4u.py patrol_4u): stage cases kept %s, dropped %s; 4U route '
                 'walks -> GU\'s patrol: %s; route-patrol calls inlined as GU\'s patrol: %s' % (
                     what, {k: v for k, v in sorted(smap.items())}, dropped or 'none', '; '.join(routes) or 'none',
                     inlined or 'none'))
    return b


UNALERTED_HEAD = ['0a00', '0a0100', '000100', '0a02']   # `0a CASE 0 -> 1/0, ELSE`: op 0x0a = the unit's alert byte
                                                        # rec+0x2c0 (GU handler 0x8472c), 0 = no hunter noticed yet


def unalerted_first(gu_s, u_s, lens, notes, what):
    """4U's `0a CASE 0 -> 1/0 ELSE <body>` around GU's body (Tigrex's g8 s0, C): GU cut the arm for every variant,
    GU's class still plays 1/0 (uEm032_00 cat-1 dispatcher 0xe26f48, case 0 at 0xe26ffc, C)"""
    g, u = hexes(gu_s, lens), hexes(u_s, lens)
    assert u == UNALERTED_HEAD + g[:-1] + ['0aff', 'ff'], (what, 'is no longer GU\'s body under 4U\'s 1/0 arm')
    notes.append('%s: 4U\'s `0a CASE 0 -> 1/0` around GU\'s body (GU cut it)' % what)
    return u_s


def stage_view(groups, stage, lens):
    """every script with each op-0x2a switch reduced to `stage` (its case, else the ELSE arm)"""
    return [[emc.em_only(s, stage, lens, OP_STAGE) for s in g] for g in groups]


def reached(groups, lens, kinds=(), roots=None):
    todo = list(roots) if roots is not None else [(0, 0)] + [(g, s) for g in range(2, len(groups))
                                                             for s in range(len(groups[g]))]
    todo += [(1, k) for k in kinds]
    seen = set()
    while todo:
        x = todo.pop()
        if x in seen or x[0] >= len(groups) or x[1] >= len(groups[x[0]]): continue
        seen.add(x)
        for t in emc.tokens(groups[x[0]][x[1]], lens):
            if len(t) == 2 and t[0] in (OP_CALL, OP_GOTO): todo.append((1 if t[0] == OP_CALL else 0, t[1]))
    return seen


def acts(groups, live, lens):
    return {(t[1], t[2]) for g, s in live for t in emc.tokens(groups[g][s], lens) if t[0] == 0 and len(t) == 3}


def where(groups, live, lens, a):
    return sorted((g, s) for g, s in live if any(t[0] == 0 and len(t) == 3 and (t[1], t[2]) == a
                                                for t in emc.tokens(groups[g][s], lens)))


def aat_kinds(gu_em):
    """the group-1 scripts GU's area-move engine picks for gu_em (a GU arc name; a port: its donor's) by kind (C:
    area_act_tbl at its registry index, tools/routes_hm.py's reader)"""
    import routes_hm
    routes_hm.gu_move('em001_00')
    pairs, aat = routes_hm._MOVE
    index = gu_em if isinstance(gu_em, int) else pairs[int(gu_em[6:8]) << 8 | int(gu_em[2:5])]   # or a donor index
    rec = aat[12 + 44 * index:][:44]
    return sorted(set(rec[:26]) - {0})


TARGET_OWN = (0x01, 0x00, 0x05, 0x08)   # 4U `01 00 05 08 n`: own point n as the target (Desert Seltas' area_kinds)
OP_EVT = 0x88                           # g20 s0's event wait (GU's own kind scripts hold none, Seltas' rule)
# ops GU runs with 4U's meaning that FOUR_ONLY lists for the patrol bodies: 0x7e (GU 0x89c94 -> 0xc0200(this, arg, 1),
# 4U 0x95340c -> 0x92c444(this, arg, 1): enter on nonzero, the same shape, S; GU's own Tigrex g1 s0 keeps 4U's
# `7e 00 00 -> 13/0`, C), 0x8a / 0x8b (GU 0x8a278 / 0x8a310 = 4U's for every quest GU has, module/emc4u.c, C)
ARRIVAL_OK = {0x7e, 0x8a, 0x8b}


def arrival_4u(s, lens, stages, notes, what, head=b''):
    """4U's arrival g20 s0 (already reduced to the species) in GU's language for an area kind / walk-in script (PR 89
    Nachtrag 4): its op 0x88 (the arrival event wait: the kind runs at the arrival already) and its own-point targets
    `01 00 05 08 n` dropped (GU's transfer / walk-in already put him at the arrival point: AR4U entry, Desert Seltas'
    rule), op-0x2a stage cases mapped to GU's numbers (stages: {4U: GU}, plus every 4U stage of GU_STAGE; a case of
    another stage dropped); head = GU bytes played after it (a walk-in's own walk); returns the script bytes"""
    smap = dict(GU_STAGE)
    smap.update(stages)
    toks, out, dropped, i = tok(s, lens), [], [], 0
    assert toks and toks[-1] == b'\xff', (what, '4U g20 s0 does not end in ff')
    toks = toks[:-1]
    while i < len(toks):
        t = toks[i]
        if t[0] == OP_EVT and len(t) == 1:
            i += 1; continue
        if tuple(t[:4]) == TARGET_OWN and len(t) == 5:
            dropped.append('target own point %d' % t[4]); i += 1; continue
        if len(t) >= 2 and t[0] == OP_STAGE and t[1] == 0x00:
            al, j = arms(toks, i, lens)
            body = [t]
            for key, a, b in al:
                if key == 'if': continue
                if key != 'else' and key not in smap:
                    dropped.append('stage %d case' % key); continue
                body.append(bytes((OP_STAGE, 0x01, smap[key])) if key != 'else' else bytes((OP_STAGE, 0x02)))
                body += [u for u in toks[a:b] if not (tuple(u[:4]) == TARGET_OWN and len(u) == 5)]
                dropped += ['target own point %d' % u[4] for u in toks[a:b] if tuple(u[:4]) == TARGET_OWN and len(u) == 5]
            body.append(toks[j])
            # a block whose kept arms start nothing (only own-point targets were there) goes as a whole
            does = any((u[0] == 0 and len(u) == 3) or (u[0] in (OP_CALL, OP_GOTO) and len(u) == 2) for u in body)
            out += body if does else []
            if not does: dropped.append('stage block without an action')
            i = j + 1; continue
        out.append(t); i += 1
    b = b''.join(out) + head + (b'' if head.endswith(b'\xff') else b'\xff')
    left = {u[0] for u in tok(b, lens)} & FOUR_ONLY - ARRIVAL_OK
    assert not left, ('4U-only op left in the arrival', what, sorted('%02x' % x for x in left))
    notes.append('%s: 4U\'s arrival g20 s0 in GU\'s language (tools/ai4u.py arrival_4u): `88` and own-point targets '
                 'dropped (%s), stage cases %s' % (what, dropped or 'none', sorted(smap.items())))
    return b


# 4U's arrival as a walker's g20 s0 (Nachtrag 6, 2026-12-16; C unless marked). 4U's think starts g20 s0 at each area
# arrival (0x918a30 sets event bits 0x12 in W+0x559; the root 0x94f7f0 -> 0x93d584(this, 20, 0, 0) while bit 16 is set;
# op 0x88 0x953954 clears it), and so does GU's (the transfer 0xb5d6c sets bit 16 at 0xb5e28; the root 0x836d0 starts
# g20 s0, +0x72fc / +0x72fd = 20 / 0; op 0x88 0x851fc clears it). A walker's 4U arrival body (its own-point walk, the
# roar, the tired / weakened arms) runs there in GU too; GU's own g20 s0 `88 a0 00 00 a1 00` (every GU table) is 4U's
# `88` plus GU's walk-in ops (0xa0 arms it only on GU's own walk-in flags, 0xa1 runs the walk-in kind), so our g20 s0 =
# GU's walk-in ops `a0 00 00 a1 00` first (before any 4U walk, so 4U's own-point walks come last), then 4U's body with
# its `88`s (some 4U bodies hold two on one path, Black Gravios' area 9; GU's 0x851fc clears the event bit, as 4U's):
#   - `14 n` calls stay where the table's own g1 sn is 4U's script (keep(n), a 4U table in GU's language), else they
#     are written out with 4U's group-1 script (a GU table holds GU's script under n);
#   GU's `a0 00 00 a1 00` stays: GU's own walk-in, armed only by GU's walk-in flags (+0x1404 bit 0x100 and the area's
#   bit, module/area_kinds.c; G: an arrival at a 4U point (AR4U) does not arm it, as 4U has no walk-in, 0x930264), so
#   an area without 4U data keeps GU's walk-in.
#   - `01 00 05 08 n` (own point n) -> `01 00 05 08 (n | 0x80)`: module/area4u.c area4u_point answers it with 4U's
#     own point from section OP4U (tools/leave4u.py OWN_POINTS); n < 0x80 asserted;
#   - op-0x2a stage cases: as arrival_4u (stages, GU_STAGE; another stage's case dropped);
#   - natives through act (the table's action numbers; default: 4U's = GU's);
#   - no 4U-only op may be left (FOUR_ONLY but ARRIVAL_OK; op 0x06, 4U's route walk, has no GU form: asserted).
GU_ARRIVAL = bytes.fromhex('88a00000a100')
GU_WALKIN = GU_ARRIVAL[1:]
OWN_FLAG = 0x80


def _arrival_toks(toks, g1, lens, smap, act, dropped, depth, keep=lambda n: False):
    assert depth < 8, 'arrival calls nest too deep'
    out, i = [], 0
    while i < len(toks):
        t = toks[i]
        if t == b'\xff':
            break
        if t[0] == OP_CALL and len(t) == 2:
            if keep(t[1]):
                out.append(t)
            else:
                out += _arrival_toks(tok(g1[t[1]], lens), g1, lens, smap, act, dropped, depth + 1, keep)
            i += 1; continue
        if t[0] == OP_GOTO and len(t) == 2:
            raise AssertionError('a goto in the arrival body: %s' % t.hex())
        if tuple(t[:4]) == TARGET_OWN and len(t) == 5:
            assert t[4] < OWN_FLAG, ('own point past 127', t.hex())
            out.append(bytes(t[:4]) + bytes((t[4] | OWN_FLAG,)))
            i += 1; continue
        if t[0] == 0 and len(t) == 3:
            out.append(bytes((0,) + tuple(act((t[1], t[2])))))
            i += 1; continue
        if len(t) >= 2 and is_block(t[0], lens) and t[1] == 0x00:
            al, j = arms(toks, i, lens)
            body = [t]
            for key, a, b in al:
                if t[0] == OP_STAGE and key not in ('if', 'else') and key not in smap:
                    dropped.append('stage %d case' % key); continue
                if key != 'if':
                    body.append(bytes((OP_STAGE, 0x01, smap[key])) if t[0] == OP_STAGE and key != 'else'
                                else toks[a - 1])
                body += _arrival_toks(toks[a:b], g1, lens, smap, act, dropped, depth, keep)
            body.append(toks[j])
            out += body
            i = j + 1; continue
        out.append(t)
        i += 1
    return out


def arrival_g20(u4, lens, stages, notes, what, act=lambda a: a, evt=None, ours=None, script=None, head=GU_WALKIN,
                allow=()):
    """4U's arrival g20 s0 of the reduced 4U table u4 (groups; script: another 4U body instead of u4[20][0]) as the
    table's g20 s0: head (GU's walk-in ops) first, then 4U's body with its `88`s (evt: what they become instead; b''
    for an area kind, which runs at the arrival already); ours = the table's groups: a call stays where ours[1][n] is
    4U's u4[1][n] (else written out); returns the script bytes"""
    smap = dict(GU_STAGE)
    smap.update(stages)
    dropped, kept = [], []
    keep = lambda n: bool(ours) and n < len(ours[1]) and ours[1][n] == u4[1][n] and not kept.append(n)
    toks = _arrival_toks(tok(u4[20][0] if script is None else script, lens), u4[1], lens, smap, act, dropped, 0, keep)
    if evt is not None:
        toks = [evt if t == bytes((OP_EVT,)) else t for t in toks]
    b = head + b''.join(toks) + b'\xff'
    left = {u[0] for u in tok(b, lens)} & FOUR_ONLY - ARRIVAL_OK
    assert not left - set(allow), ('4U-only op left in the arrival', what, sorted('%02x' % x for x in left))
    if left:                               # the caller's documented OPEN ones (GU skips them: handler 0x8470c)
        notes.append('%s: OPEN, 4U ops left as GU\'s no-op: %s' % (what, sorted('%02x' % x for x in left)))
    own = sorted({u[4] & ~OWN_FLAG for u in tok(b, lens) if tuple(u[:4]) == TARGET_OWN and len(u) == 5})
    notes.append('%s: 4U\'s arrival g20 s0 in GU\'s language (tools/ai4u.py arrival_g20, Nachtrag 6): head `%s`, calls '
                 'kept %s, others written out, `88` -> `%s`, own points %s as n | 0x80 (OP4U), dropped %s, %d bytes' % (
                     what, head.hex(' ') or 'none', sorted(set(kept)) or 'none',
                     '88' if evt is None else (evt.hex(' ') or 'none'), own or 'none', dropped or 'none', len(b)))
    return b


def own_points(script, lens):
    """the own points n (without the flag) a converted arrival names"""
    return sorted({u[4] & ~OWN_FLAG for u in tok(script, lens) if tuple(u[:4]) == TARGET_OWN and len(u) == 5})


def _own_by_area(toks, lens, area, out):
    i = 0
    while i < len(toks):
        t = toks[i]
        if tuple(t[:4]) == TARGET_OWN and len(t) == 5:
            out.append((area, t[4] & ~OWN_FLAG))
        if len(t) >= 2 and is_block(t[0], lens) and t[1] == 0x00:
            al, j = arms(toks, i, lens)
            for key, a, b in al:
                _own_by_area(toks[a:b], lens, key if t[0] == OP_AREA and isinstance(key, int) else area, out)
            i = j + 1; continue
        i += 1
    return out


def check_own_points(script, lens, e4, stages, label, notes=None, entry=None, where13=None):
    """assert: every own point a converted arrival names is in section OP4U (tools/leave4u.py own_point_records: 4U's
    emd word 18 of the area its op-0x07 case names, read as 4U reads it, routes4u.emd_points_4u; area None = outside
    such a block: some area of the map must hold it), on each (4U stage, GU stage) of stages (the script's stage
    switches reduced to the GU number first); a number past its 4U list (4U reads the bytes after it) goes to notes;
    returns {(area, n)}"""
    import routes4u, leave4u
    need_all = set()
    for st, sg in stages:
        need = set(_own_by_area(tok(emc.em_only(script, sg, lens, OP_STAGE), lens), lens, None, []))
        need_all |= need
        if st == leave4u.STAGE13:          # the Everwood: the fixed stage-13 table by piece (own_point_records13)
            assert where13 is not None, (label, 'stage 13 needs the map folder')
            raw = {h[2]: p for h, p in leave4u.own_point_records13(0, where13)}
            pts = raw
        else:
            pts, raw = routes4u.emd_points(e4, st), routes4u.emd_points_4u(e4, st, leave4u.OWN_READ)
        bad = [(a, n) for a, n in need if (a is not None and n >= len(raw.get(a, ()))) or
               (a is None and not any(n < len(v) for v in raw.values()))]
        assert not bad, ('%s: own points not in OP4U on stage %d' % (label, st), sorted(bad, key=str))
        past = sorted((a, n, len(pts[a])) for a, n in need if a is not None and n >= len(pts[a]))
        if past and notes is not None:
            notes.append('%s, 4U stage %d: own points past their 4U list (4U 0x689f7c reads the bytes after it, no '
                         'count test, C; OP4U holds the same bytes): %s' % (
                             label, st, ', '.join('area %d point %d of %d' % x for x in past)))
    if entry is not None:                  # no silent GU fallback: an entry whose arrival names points carries OP4U
        assert (entry in leave4u.OWN_POINTS_FOR) == bool(need_all), (label, entry, sorted(need_all, key=str),
                                                                     'tools/leave4u.py OWN_POINTS_FOR')
    return need_all


OP_AREA = 0x07


def aato_section(em_id, kinds, types=(0xff, 0xff, 0xff, 0xff)):
    """section AATO (module/area_kinds.c): one entry, em_id's own kinds {kind: group-1 script} over its donor's"""
    import portdata, struct
    k = [0] * 26
    for n, v in kinds.items():
        assert 0 < v < 256 and 0 <= n < 26
        k[n] = v
    sec = portdata.Section('AATO')
    sec.u32(1)
    sec.raw(struct.pack('<H4B26B', em_id, *types, *k))
    return sec


def aarv_section(em_id, script):
    """section AARV (module/area_kinds.c arrival_walkin): em_id's own walk-in script for GU's op 0xa1"""
    import portdata, struct
    assert 0 <= script < 254
    sec = portdata.Section('AARV')
    sec.u32(1)
    sec.raw(struct.pack('<HBB', em_id, script, 0))
    return sec


def op8c_section():
    """section OP8C (module/emc4u.c): op 0x8c the 4U way for this port"""
    import portdata
    sec = portdata.Section('OP8C')
    sec.u32(0)
    return sec


def check_reach(u4, out, lens, stages, kinds, known, notes, shift=0, roots4=None, roots=None, label='AI table'):
    """assert: on each (4U stage, GU stage) of his quests every action 4U's table can start is started by a script of
    ours reachable on that map, but the documented ones (known: {action: reason}); returns the GU-only actions per stage"""
    gu_only = {}
    for s4, sg in stages:
        a4v, aov = stage_view(u4, s4, lens), stage_view(out, sg, lens)
        a4 = acts(a4v, reached(a4v, lens, roots=roots4), lens)
        live = reached(aov, lens, kinds, roots=roots)
        ao = acts(aov, live, lens)
        miss = {a for a in a4 if a not in ao and (a[0], a[1] + shift) not in ao}
        assert miss <= set(known), ('%s: 4U actions not reached in ours on 4U stage %d / GU %d' % (label, s4, sg),
                                    sorted(miss - set(known)),
                                    {a: where(a4v, reached(a4v, lens, roots=roots4), lens, a) for a in miss - set(known)})
        gu_only[(s4, sg)] = sorted(a for a in ao if a not in a4 and not (shift and (a[0], a[1] - shift) in a4))
        notes.append('%s, reachability on 4U stage %d / GU stage %d: every 4U action reached but %s; GU-only reached: %s'
                     % (label, s4, sg, ', '.join('%d/%d (%s)' % (a[0], a[1], known[a]) for a in sorted(miss)) or 'none',
                        gu_only[(s4, sg)] or 'none'))
    return gu_only
