"""leave4u.py : where a monster leaves an area and where it appears in the next one, as 4U's AI table and emd data
give it (2026-12-06, the area-move audit's group 4; the user's rule: every area change as in 4U, read from 4U's data
and code). The core (module/area4u.c) puts these points in place of GU's exit / entry points; the data travels in the
packages' data files (section AR4U, write_section / section()).

4U's side (C for the reads, S for the roles; notes in the shared audit notes "area-move-4u-vs-gu.md"):
  * The leave starts in g0 s0: op 0x3f (an area move is wanted) true -> its `20 n` selector (start); op 0x61 (a move
    runs) true -> its `14 n` script (run). Both are run symbolically here for the hop (stage, area, next area and
    move reason known; every other condition branches, each branch kept): run_traces().
  * `01 00 05 08 n` sets the walk target to the class's own point n of the area (emd word 18, routes4u.emd_points):
    the monster walks there first ('point').
  * `06 n 00` (0x9459c4) sets W+0xb58 = route n of the area (emd word 19, emd_routes; n = 255: the route whose head
    is the next area). The walk starts at the first step in list order the monster can see (0x92ef9c) and counts
    down to step 0 (0x954058 / 0x9541dc); within step 0's radius (or after 10 passes of the walk action per step,
    0x954090) it moves the monster on (0x927958 -> 0x930264 / 0x927730): head = an area -> 0x936894 puts it at own
    point (w8 & 0xff) of the next area ('route': exit = step 0, entry = that point). Head 252 / 254 / 250 = a walk
    inside the area, not tied to the hop: left to GU here.
  * No such target: 4U's walk-over (the plane half way between the areas' centres) or the class's own leave from
    where the monster stands: GU's own way stays.
A hop-state (hop a -> b, normal or weakened) is taken only when EVERY trace of it ends in the same target
(one_target); hop-states with two or more possible targets, or a target in some traces and none in others, depend on
a condition or chance that is read per class before they are added (alternatives()).

Section AR4U (format 1): u32 n, n x {u16 em_id, u8 where (GU stage number of a native map, or the alias's folder,
port_stages[].folder), u8 from, u8 to, u8 state (bit 0 normal, bit 1 weakened, bits 2 / 3 the same for a move that
passes the area (run_traces transit); bits 4..7 the posture, op 0x0c: GU
rec+0x1ba at the move's start must match), u8 kind (1 point, 2 route), u8 steps
(the route's step count, for the log), f32 exit[3], f32 entry[3] (route only; 0 for a point)} = 32 B.
"""
import os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import paths, emc, emdata4u, routes4u

TAG, KIND_POINT, KIND_ROUTE, FLAG_ENTRY, NO_COND = 'AR4U', 1, 2, 4, 0xff
ENTRY = struct.Struct('<HBBBBBBB3xI3f3f')
assert ENTRY.size == 40
KNOWN = {0x2a: 'stage', 0x07: 'area', 0x49: 'next', 0x40: 'reason', 0x0c: 'posture'}   # switches known for a hop
POSTURES = (0, 4)      # op 0x0c = the monster's state (GU rec+0x1ba, 4U W+0x1c8: the same handler, C): 0 on the
                       # ground, 4 burrowed (Monoblos' notes); a move started in another state keeps GU's own way
MAX_TRACES = 6000
START = (0, 0)         # g0 s0, the script 4U's think starts each pass in (0x94f858): `61 IF` (a move runs) -> its `14 n`
                       # run script, ELSE `3f IF` (a move is wanted) -> its `20 n` start selector, in every class read
                       # (C; the shared notes "area-move-4u-decisions.md" 1c); both phases run from here, so a selector
                       # nested under a class condition (the Rath class's `6f 0c`: s25 when it is 1, s24 else; Emerald's
                       # under `6a`, Desert Seltas' under `6f 0a`) is reached as 4U reaches it (until 2026-12-06 the
                       # first `20 n` / `14 n` found was taken: s25 for the Rath class, none for those two)
# Class conditions that are a constant of the species (C): op 0x6f k 9 of the Rath class = 4U 0x6ec290: 0 for em id
# W+0x1c0 1 / 3 / 5 (Rathian, Pink, Gold), else 1; GU's slot 133 case 9 (0xcf4950) the same by its em id byte
# this+0xb5f4 == 1. Taken as the case here, so a hop-state that depends on it and on another condition (k 12) can still
# be split by that other one.
CLASS_CONST = {'em001': {'6f:09': 0}, 'em003': {'6f:09': 0}, 'em002': {'6f:09': 1}, 'em004': {'6f:09': 1}}
# op 0x35 IF (4U 0x9517ec): true when the HP ratio is at or below the class's weakened threshold (0x90f9a0, the table
# and compare of the weakened move 0x93e0ac, C); GU's op 0x35 (0x84a70 -> 0x87898) asks 0x817a4(enemy): rec+880 /
# rec+884 <= 0xbeecc() (C). In a weakened move (reason 1) it is true (C: the same threshold started it). A hop-state that
# depends on it carries COND_HP: module/area4u.c asks GU's 0x817a4 when the move starts (2026-12-06; before: GU's way)
COND_HP = 0xf5
# ops 0x51 / 0x18 (2026-12-07, Red Khezu / Khezu in Sunken Hollow area 8, C): 4U's op 0x51 (op table 0x9504b4 + 4 * op
# - 0x4a -> 0x952460) is a switch on W+0x5f5, the floor id of the ground it stands on (kind 81); GU keeps that id at
# enemy+0x1065 (its op 0x51, 0x833a4; module/stage_alias.c EN_FLOOR); COND_FLOOR: mask bit v = floor id v. 4U's
# op 0x18 (0x950688) `18 00 p` is a switch, kind 7 (0x92b50c -> 0x92b744), on the distance in the ground plane (y
# term 0.0, 0x92b85c) from the monster (W+408 / +416) to its own point p of the area it is in ((W+0x14c << 8) | p,
# 0x936894); CASE v holds when that distance is at most 100 * v (0x92bbf8 scales the case by 100, 0x92bd14: the case
# fails only while 100 * v < the distance). COND_NEAR: that test against the entry's own exit point (asserted: the
# target the CASE leads to is own point p itself), mask = v. Both answered by module/area4u.c from GU's own enemy
# fields; an entry list split by them is ordered floor, near, none (find() takes the first that holds).
COND_FLOOR, COND_NEAR = 0xf3, 0xf4
_G = {}


def _groups(em):
    if em not in _G:
        _G[em] = [[routes4u.tree(routes4u.tokens(s)) for s in g] for g in emc.parse(routes4u.emc_of(em))[1]]
    return _G[em]


class _Runner:
    """symbolic run of em's scripts: known switches take their case, other conditions branch (the same condition
    takes the same branch within one trace), calls (0x14 g1 script, 0x20 g0 selector) are followed"""
    def __init__(self, em, ctx):
        self.G, self.ctx, self.out, self.const = _groups(em), ctx, [], CLASS_CONST.get(em, {})

    def run(self, start):
        self._exec([(self.G[start[0]][start[1]], 0)], {}, (), frozenset(), 0)
        assert self.out, 'no trace passes the move gate'
        return self.out

    def _exec(self, stack, assign, trace, seen, n):
        if len(self.out) >= MAX_TRACES: raise AssertionError('more than %d traces' % MAX_TRACES)
        while stack:
            items, i = stack[-1]
            if i >= len(items):
                stack = stack[:-1]
                continue
            stack = stack[:-1] + [(items, i + 1)]
            it = items[i]
            n += 1
            assert n <= 4000, 'trace loops'
            if it[0] == 'BLOCK':
                op, cond, cs = it[1], it[2], it[3]
                switch = any(l.startswith('CASE') for l, _ in cs)
                key = '%02x%s' % (op, (':' + cond.hex()) if cond else '')
                if (op in KNOWN or key in self.const) and switch:
                    v = self.const[key] if key in self.const else self.ctx[KNOWN[op]]
                    body = next((s for l, s in cs if l == 'CASE %d' % v), None)
                    stack = stack + [(body if body is not None else next((s for l, s in cs if l == 'ELSE'), []), 0)]
                    continue
                if op == 0x35 and not switch and self.ctx['reason'] == 1:     # weakened: HP is low (COND_HP, C)
                    trace += (('?', '35', 'IF'),)
                    stack = stack + [(cs[0][1], 0)]
                    continue
                if op in (0x3f, 0x61, 0x54) and not switch:
                    t = (op == 0x3f and self.ctx['phase'] == 'start') or (op == 0x61 and self.ctx['phase'] == 'run')
                    if t: trace += (('gate', op),)
                    stack = stack + [(cs[0][1] if t else next((s for l, s in cs if l == 'ELSE'), []), 0)]
                    continue
                alts = [(l, s) for l, s in cs if not (l == 'IF' and switch and not s)]
                if switch and not any(l == 'ELSE' for l, _ in alts): alts.append(('none', []))
                if not switch and not any(l == 'ELSE' for l, _ in alts): alts.append(('ELSE', []))
                vals = {int(l.split()[1]) for l, _ in cs if l.startswith('CASE')}
                st = assign.get(key)
                if st is not None:
                    if not switch:
                        alts = [x for x in alts if x[0] == st[1]]
                    elif st[0] == 'eq':
                        alts = [x for x in alts if x[0] == 'CASE %d' % st[1]] or \
                               [x for x in alts if x[0] in ('ELSE', 'none')]
                    else:
                        alts = [x for x in alts if not (x[0].startswith('CASE') and int(x[0].split()[1]) in st[1])]
                for l, s in alts:
                    a2 = dict(assign)
                    if not switch: a2[key] = ('if', l)
                    elif l.startswith('CASE'): a2[key] = ('eq', int(l.split()[1]))
                    else: a2[key] = ('ne', (st[1] if st and st[0] == 'ne' else set()) | vals)
                    ne = (('?ne', key, frozenset(vals)),) if switch and not l.startswith('CASE') else ()
                    self._exec(stack + [(s, 0)], a2, trace + (('?', key, l),) + ne, seen, n)
                return
            op, a = it
            if op == 0xff:
                continue
            if op == 0x14:
                if ('g1', a[0]) in seen: continue
                seen = seen | {('g1', a[0])}
                stack = stack + [(self.G[1][a[0]], 0)]
                continue
            if op == 0x20:
                if ('g0', a[0]) in seen:
                    self._done(trace); return
                self._exec([(self.G[0][a[0]], 0)], assign, trace, seen | {('g0', a[0])}, n)
                return
            if op == 0x01 and a[:3] == bytes([0, 5, 8]): trace += (('point', a[3]),)
            elif op == 0x06: trace += (('route', a[0]),)
            elif op == 0x03: trace += (('dest', a[0], a[1] if len(a) > 1 else None),)
        self._done(trace)

    def _done(self, trace):
        # a trace that never passed its phase's gate (`3f IF` start / `61 IF` run) starts or runs no area move in 4U
        # (another state of the class: em122's `6f 00 CASE 1 -> 20 17`, em095's `6f 0f CASE 2 -> 14 2e`): left out
        if any(e[0] == 'gate' for e in trace): self.out.append(trace)


def run_traces(em, stage, a, b, weak, posture=0, conds=False, transit=False, reason=None):
    """every target sequence of the hop: a start trace followed by a run trace (the run goes on from the target the
    start set; a condition both test may take different branches here, which can only add alternatives), each as the
    tuple of its target events ((kind, n), ...), with conds also its conditions ('?', key, label); transit = a move
    that began in another area and passes area a: 4U runs only the run script there (C: g0 s0's `61 IF` is true while
    W+0x1ee is set, and the area change 0x918a30 keeps the move when its destination W+0x202 lies further on,
    0x918c60), so the start phase gives no target; reason: the move reason W+0x1f3 (default 1 weakened / 0)"""
    keep = ('point', 'route', '?', '?ne') if conds else ('point', 'route')
    ph = {'start': {()}} if transit else {}
    for phase in ('run',) if transit else ('start', 'run'):
        ctx = dict(stage=stage, area=a, next=b, reason=(1 if weak else 0) if reason is None else reason, phase=phase,
                   posture=posture)
        ph[phase] = {tuple(e for e in t if e[0] in keep) for t in _Runner(em, ctx).run(START)}
    return [s + r for s in ph['start'] for r in ph['run']]


def emd_routes(em, stage):
    """{area: [route]} of 4U em on stage: emd word 19 (C: word 19 -> pointer list, [0] -> {u8 stage, pad, u32} list ->
    per area 8 B {u8 area, s8 count, u16, u32 routes} -> 12-B routes {u8 head, 3 B, u32 steps, u16 w8, u16 w10} ->
    12-B steps {u16 own point, u16, f32 radius, u32} closed by 0xffff); route = dict(head, entry, steps=[(point,
    radius)])"""
    d = emdata4u.load_4u(em)['emd']
    w = struct.unpack_from('<I', d, 4 * 19)[0]
    lst = struct.unpack_from('<I', d, w)[0] if w else 0
    st = {}
    while lst and d[lst] != 0xff:
        st[d[lst]] = struct.unpack_from('<I', d, lst + 4)[0]
        lst += 8
    out, p = {}, st.get(stage)
    while p and d[p] != 0xff:
        area, cnt, _, rp = struct.unpack_from('<BbHI', d, p)
        rs = []
        for i in range(cnt):
            head, sp, w8 = d[rp + 12 * i], struct.unpack_from('<I', d, rp + 12 * i + 4)[0], \
                struct.unpack_from('<H', d, rp + 12 * i + 8)[0]
            steps = []
            while struct.unpack_from('<H', d, sp)[0] != 0xffff:
                pt, _, rad = struct.unpack_from('<HHf', d, sp)
                steps.append((pt, rad))
                sp += 12
            rs.append(dict(head=head, next=w8 >> 8, entry=w8 & 0xff, steps=steps))
        out[area] = rs
        p += 8
    return out


def own_points(em, stage):
    """{area: [(x, y, z)]}: 4U em's own points on stage (emd word 18, routes4u.emd_points' layout); point n = position
    n of the list, as 0x689f7c reads it (the position only, C); the extras' index is not asserted here (the Seltas
    Queen's stage-17 area 10 numbers them otherwise)"""
    d = emdata4u.load_4u(em)['emd']
    out, p = {}, routes4u._stage_list(d, 18).get(stage)
    while p and d[p] != 0xff:
        a, n, pad, pts, n2, _ = struct.unpack_from('<BBHIII', d, p)
        assert pad == 0 and n == n2, (em, stage, a, 'emd word 18 entry')
        out[a] = [struct.unpack_from('<3f', d, pts + 12 * i) for i in range(n)]
        p += 16
    return out


def hops(em, stage):
    """4U em's one-hop links on stage (emd word 14 value 1; rows without a 0 on the diagonal are other data)"""
    dist = routes4u.emd_stage(em, stage)['dist']
    areas = [a for a in dist if a and dist[a][a] == 0]
    return [(a, b) for a in areas for b, v in enumerate(dist[a]) if v == 1 and b != a and b in areas]


def target(em, stage, a, b, ev, R):
    """one target event of a hop a -> b as (kind, exit own point of area a, (next area, entry own point) or None,
    steps): a point; a route of the area = its step 0, where 4U leaves (C: the walk 0x954058 counts the step index
    down, 0x9541dc, and the leave 0x927958 needs index 0 and step 0's radius; the list is stored exit-first; until
    2026-12-06 the last step was taken here), with the entry when its head is the next area (head 252 / 254 / 250: a
    walk inside the area before the class's own leave, no entry)"""
    k, n = ev
    if k == 'point':
        return (KIND_POINT, n, None, 0)
    rs = R.get(a, [])
    if n == 255:
        r = next((x for x in rs if x['head'] == b), None)
        if r is None: return None       # 0x9459c4 finds no route for the next area: W+0xb58 = 0, no route (C)
    else:
        assert n < len(rs), (em, stage, a, b, 'route', n, 'not in the emd')
        r = rs[n]
    assert r['steps'], (em, stage, a, b, 'route without steps')
    if r['head'] >= 250:
        return (KIND_ROUTE, r['steps'][0][0], None, len(r['steps']))
    assert r['head'] == r['next'] == b, (em, stage, a, b, 'route to', r)
    return (KIND_ROUTE, r['steps'][0][0], (r['next'], r['entry']), len(r['steps']))


def finals(em, stage, a, b, weak, posture, R, transit=False, reason=None):
    """[(target or None, {condition key: set of labels})] over every trace of the hop-state (its last target event),
    the start and run traces paired only where they answer each condition the same way"""
    out = []
    for t in run_traces(em, stage, a, b, weak, posture, conds=True, transit=transit, reason=reason):
        ev = [e for e in t if e[0] in ('point', 'route')]
        c, ne = {}, {}
        for e in t:
            if e[0] == '?': c.setdefault(e[1], set()).add(e[2])
            if e[0] == '?ne': ne.setdefault(e[1], set()).update(e[2])
        if any(len({l for l in ls if l.startswith('CASE')}) > 1 or {'IF', 'ELSE'} <= ls for ls in c.values()):
            continue        # a start and a run trace that answer one condition two ways: not one think's path
        if any(int(l.split()[1]) in ne.get(k, ()) for k, ls in c.items() for l in ls if l.startswith('CASE')):
            continue        # the same with a switch's ELSE (its value none of that switch's cases) and a CASE of one
                            # of them (since 2026-12-06: the Rath class's `6f 0c` CASE 1 in one phase, ELSE in the other)
        out.append((target(em, stage, a, b, ev[-1], R) if ev else None, c))
    return out


def _split(fs):
    """the alternatives of one hop-state split by one class condition (op 0x6f: GU 0x81ff8(enemy, k), the same
    evaluator GU's interpreter calls for the op, C; that GU's class answers it as 4U's does: S, GU's own AI tables
    test the same conditions): [(target, k, mask)] (mask bit v = the condition's value v, bit 31 = 31 or more), or
    None when no single op-0x6f condition separates them (a condition of another op, or chance: left to GU)"""
    by = {}
    for t, c in fs:
        by.setdefault(t, []).append(c)
    keys = {k for cs in by.values() for c in cs for k in c if k.startswith('6f:') and len(k) == 5}
    if any('35' in c for cs in by.values() for c in cs):       # op 0x35 (COND_HP): IF = 1, ELSE = 0
        out, ok = [], True
        for t, cs in by.items():
            m = 0
            for c in cs:
                labs = c.get('35')
                if not labs or len(labs) > 1: ok = False; break
                m |= 2 if 'IF' in labs else 1
            if not ok: break
            out.append((t, COND_HP, m))
        if ok and all(not (x[2] & y[2]) for i, x in enumerate(out) for y in out[i + 1:]):
            return out
    nested = _split_floor_near(by)
    if nested is not None:
        return nested
    for k in sorted(keys):
        cases = {int(l.split()[1]) for cs in by.values() for c in cs for l in c.get(k, ()) if l.startswith('CASE')}
        assert all(v < 31 for v in cases), (k, cases)
        out, ok = [], True
        for t, cs in by.items():
            m = 0
            for c in cs:
                labs = c.get(k)
                if not labs: ok = False; break         # a trace of this target never tests it
                vs = {int(l.split()[1]) for l in labs if l.startswith('CASE')}
                assert len(vs) <= 1, (k, labs)
                m |= (1 << next(iter(vs))) if vs else (0xffffffff & ~sum(1 << v for v in cases))
            if not ok: break
            out.append((t, int(k[3:], 16), m))
        if ok and all(not (x[2] & y[2]) for i, x in enumerate(out) for y in out[i + 1:]):
            return out
    return None


def hop_states(em, stage, transit=False):
    """{(a, b, weak): [(walk target or None, entry (b, own point) or None, cond k or None, mask)] or None (two or more
    targets no op-0x6f condition separates: GU's own way)}: the walk before the leave = the target the posture-0
    traces end in (on the ground), one per value of the class condition when they differ; the entry = that target's
    when it is the hop's route, else the one route a burrowed monster takes under ground (posture 4, op 0x0c case 4)
    when the class has such a case (posture 4 gives other targets than posture 0); transit: the hop-states of a move
    passing area a (run_traces)"""
    R = emd_routes(em, stage)
    out = {}
    for a, b in hops(em, stage):
        for weak in (0, 1):
            f0 = finals(em, stage, a, b, weak, 0, R, transit)
            assert f0, (em, stage, a, b, weak, 'no consistent trace')
            t0 = {t for t, _ in f0}
            f4 = {t for t, _ in finals(em, stage, a, b, weak, 4, R, transit)}
            t4 = next(iter(f4)) if len(f4) == 1 and f4 != t0 else None
            under = t4[2] if t4 else None
            if len(t0) == 1:
                t = next(iter(t0))
                out[a, b, weak] = [(t, (t[2] if t else None) or under, None, 0)]
                continue
            sp = _split(f0)
            out[a, b, weak] = None if sp is None else [(t, (t[2] if t else None) or under, k, m) for t, k, m in sp]
    return out


def records(em_id, where, em, stage, notes, skip=()):
    """AR4U entries of 4U em on stage for GU em_id at `where`: [(em_id, where, a, b, state, flags, steps, cond, mask,
    exit, entry)] (normal / weakened / passing merged: state bit 0 normal, 1 weakened, 2 / 3 the same for a move that
    passes area a, module/area4u.c), every left-out hop-state named in notes"""
    P = own_points(em, stage)
    merged, alt, gu, conds, unreach = {}, [], [], set(), []
    hs = [((a, b, weak, tr), v) for tr in (0, 1) for (a, b, weak), v in hop_states(em, stage, bool(tr)).items()]
    for (a, b, weak, tr), v in sorted(hs):
        name = '%d->%d %s%s' % (a, b, 'weak' if weak else 'normal', ' passing' if tr else '')
        if (a, b) in skip: continue
        if v is None:
            alt.append(name)
            continue
        if all(t is None and ent is None for t, ent, _, _ in v):
            gu.append(name)
            continue
        for t, ent, k, m in v:
            kind, ex, steps = (t[0], t[1], t[3]) if t else (0, None, 0)
            exit_ = entry = (0.0, 0.0, 0.0)
            if ex is not None and ex >= len(P.get(a, [])):
                # a class script shared by several species (the Rath class's condition 9: Rathalos' area-6 point 7,
                # which Rathian's data lacks): a branch this species' data cannot take, left out
                assert k is not None, (em, stage, a, 'own point', ex, 'not in word 18')
                unreach.append('%s: point %d (condition %d)' % (name, ex, k))
                continue
            if ex is not None:
                exit_ = P[a][ex][:3]
            if ent and ent[1] >= len(P.get(b, [])):
                # the route's entry point past the next area's list (the Seltas Queen's stage-1 route 4 -> 2: point 9
                # of 9): 4U would read past the list there, GU's entry stays
                unreach.append('%s: entry point %d past the %d of area %d' % (name, ent[1], len(P.get(b, [])), b))
                ent = None
            if ent:
                assert ent[0] == b, (em, stage, a, b, 'entry', ent)
                entry = P[b][ent[1]][:3]
            if k is not None: conds.add(k)
            flags = (kind if ex is not None else 0) | (FLAG_ENTRY if ent else 0)
            key = (a, b, flags, steps, NO_COND if k is None else k, m, exit_, entry)
            merged[key] = merged.get(key, 0) | (1 << (weak + 2 * tr))
    out = [(em_id, where, a, b, st, fl, steps, k, m, ex, en) for (a, b, fl, steps, k, m, ex, en), st in
           sorted(merged.items())]
    n = lambda f: len({(r[2], r[3], w) for r in out if f(r) for w in range(4) if r[4] >> w & 1})
    notes.append('4U area moves of em%03x at %d from 4U %s stage %d: %d hop-states with a 4U walk before the leave, %d '
                 'with a 4U entry point, %d of them by class condition %s (op 0x6f); GU\'s own way (4U none): %s; two '
                 'or more 4U targets by another condition (left to GU): %s; branches to an own point the species\' '
                 'data lacks (left out): %s' % (
                     em_id, where, em, stage, n(lambda r: r[5] & 3), n(lambda r: r[5] & FLAG_ENTRY),
                     n(lambda r: r[7] != NO_COND), sorted(conds) or 'none', ', '.join(gu) or 'none',
                     ', '.join(alt) or 'none', ', '.join(unreach) or 'none'))
    return out


TAG_STOP = 'AR4S'
STOP = struct.Struct('<HBBHHB3xI')
assert STOP.size == 16
STOP_REASONS = (1, 3, 4)   # GU move reasons (+0x73f5) = 4U's W+0x1f3: 1 weakened, 3 / 4 hunger (stage_alias.c move_log)


def _by_kind(em, stage, kind):
    """({(reason, cond k, mask): [start areas]}, [left to GU]): the moves of 4U em on stage whose start selector sets
    the destination by `03 kind Z` alone (op 03, 0x9361e4), per GU move reason and start area, from the start
    selector's traces (run from g0 s0, reason known): every trace that sets a destination sets it by that kind -> one
    entry; that kind in some traces only -> split by one class condition as the AR4U targets are (_split), else left to
    GU (named)"""
    first = {}
    for a, b in hops(em, stage):
        first.setdefault(a, b)
    out, other = {}, []
    for reason in STOP_REASONS:
        for a, b in sorted(first.items()):
            ctx = dict(stage=stage, area=a, next=b, reason=reason, phase='start', posture=0)
            fs = []
            for t in _Runner(em, ctx).run(START):
                ks = {e_[1] for e_ in t if e_[0] == 'dest'}
                if not ks: continue                  # this trace sets no destination: no move starts by it
                c = {}
                for e_ in t:
                    if e_[0] == '?': c.setdefault(e_[1], set()).add(e_[2])
                fs.append((ks == {kind}, c))
            if not fs or not any(t for t, _ in fs): continue
            if all(t for t, _ in fs):
                out.setdefault((reason, NO_COND, 0), []).append(a)
                continue
            sp = _split(fs)
            if sp is None:
                other.append('reason %d from %d' % (reason, a))
                continue
            for t, k, m in sp:
                if t: out.setdefault((reason, k, m), []).append(a)
    return out, other


def _fmt(out):
    return ', '.join('reason %d from %s%s' % (r, sorted(v), '' if k == NO_COND else ' (condition %d mask %x)' % (k, m))
                     for (r, k, m), v in sorted(out.items())) or 'none'


def stops(em, stage, notes=None):
    """[(reason, start areas, cond k, mask, stay areas)]: the moves of 4U em on stage that end early (C): a selector's
    `03 02 Z` (0x93629c) cuts the destination to the first area of the hop chain that is in emd word 15 (0x92b22c: 1
    when the stage has no word-15 list, else the area is in it), so the monster stops there and decides anew; `03 01
    Z` keeps Z (0x936264) and `03 06 Z` goes to Z directly (0x93623c, directs()). Per GU move reason and start area
    (_by_kind). A move of another kind passes every area on the way, as GU's own move does (GU's move setup writes the
    destination to +0x73f9, 0x8f14c, and the transfer keeps the move while +0x73f9 is not the area entered, 0xb5e74;
    C)"""
    e = routes4u.emd_stage(em, stage)
    areas = sorted(a for a in e['dist'] if a and e['dist'][a][a] == 0)
    stay = sorted(e['stay']) or areas
    out, other = _by_kind(em, stage, 2)
    if notes is not None:
        notes.append('4U moves of %s stage %d that end at the first stay area on the way (op 03 kind 2; stay %s): %s; '
                     'kind 2 by another condition (left to GU): %s' % (em, stage, stay, _fmt(out),
                                                                       ', '.join(other) or 'none'))
    return [(r, sorted(v), k, m, stay) for (r, k, m), v in sorted(out.items())]


TAG_DIRECT = 'AR4D'
STATE_HUNGER = 0x10    # AR4U state bit of a hunger move (reasons 3 / 4): only the direct moves' entries carry it
MOVE_FREE = (0, 1, 5, 6)   # GU move types that need no exit / entry point of the map for the next area (take off where
                           # it stands / after a walk, leave by any flags-4 point: tools/routes_hm.py MOVE_FREE, C)


def directs(em, stage, notes=None):
    """[(reason, start areas, cond k, mask)]: the moves of 4U em on stage that go to their destination directly (C):
    `03 06 Z` (0x93623c) writes Z to both the destination W+0x202 and the next area W+0x201, so the monster leaves for
    Z itself and enters it (0x918a30), no area on the way (0x918c60 steps on only while W+0x202 is not the area
    entered). GU has the same switch: its move setup asks vt+0x470 (0xb8b04: move reason 6 or 9) and on 1 takes the
    destination as the next area (0x8f15c..0x8f174, else 0xb31a0's hop toward it); module/area4u.c area4u_direct
    answers it from section AR4D for these moves"""
    out, other = _by_kind(em, stage, 6)
    if notes is not None:
        notes.append('4U moves of %s stage %d straight to the destination (op 03 kind 6): %s; kind 6 by another '
                     'condition (left to GU: it passes the areas on the way): %s' % (em, stage, _fmt(out),
                                                                                      ', '.join(other) or 'none'))
    return [(r, sorted(v), k, m) for (r, k, m), v in sorted(out.items())]


def gu_types(em_id):
    """GU's move types of GU em ID em_id ([normal main, weakened main, normal sub, weakened sub], area_act_tbl,
    tools/routes_hm.py gu_move): its registry index (GU's pair table), a port its allocations.toml donor_index (the
    area_act_tbl entry it runs on, as Tidal Najarala's routes_em068_01 DONOR_INDEX)"""
    import tomllib
    import routes_hm
    routes_hm.gu_move('em001_00')
    pairs, aat = routes_hm._MOVE
    idx = pairs.get(em_id)
    if idx is None:
        with open(os.path.join(paths.ROOT, 'allocations.toml'), 'rb') as f:
            idx = next(m['donor_index'] for m in tomllib.load(f)['monster'] if m.get('em_id') == em_id)
    return list(aat[12 + 44 * idx + 32:12 + 44 * idx + 36])


def direct_records(em_id, where, em, stage, types, notes):
    """(AR4U entries, AR4D records) of 4U em's direct moves (directs) for GU em_id at `where`: the hop start -> every
    other area of em (its destination is map_info's sleep / eating area, read at run time), its 4U walk before the
    leave and entry point as hop_states takes them, but with the move's own reason (state bit 1 weakened, STATE_HUNGER
    hunger); types = GU's move types of the species (area_act_tbl [normal main, weakened main, normal sub, weakened
    sub]): GU makes a hop between areas that are not neighbours with its sub type, so a start area whose sub type needs
    the map's exit / entry points (not MOVE_FREE: 2 walk, 3 walk-then-dive, 4 dig in place, 9) is direct only where 4U's
    own exit and entry points carry every such hop (asserted per hop, else that start area is left to GU and named)"""
    P, R = own_points(em, stage), emd_routes(em, stage)
    e = routes4u.emd_stage(em, stage)
    dist = e['dist']
    areas = sorted(a for a in dist if a and dist[a][a] == 0)
    recs, dl, gu = [], [], []
    for reason, starts, k, m in directs(em, stage, notes):
        weak = reason == 1
        st = 2 if weak else STATE_HUNGER
        sub = types[3 if weak else 2]
        ok = []
        for a in starts:
            rs, fine = [], True
            for z in areas:
                if z == a or (weak and dist[a][z] == 1): continue     # weakened one-hops: records() has them
                fs = finals(em, stage, a, z, weak, 0, R, reason=reason)
                ts = {t for t, _ in fs}
                f4 = {t for t, _ in finals(em, stage, a, z, weak, 4, R, reason=reason)}
                t4 = next(iter(f4)) if len(f4) == 1 and f4 != ts else None
                under = t4[2] if t4 else None
                if len(ts) == 1:
                    v = [(next(iter(ts)), None, 0)]
                else:
                    sp = _split(fs)
                    v = None if sp is None else sp
                far = dist[a][z] > 1
                if v is None:
                    if far and sub not in MOVE_FREE: fine = False
                    gu.append('%d->%d reason %d: two or more 4U targets (GU\'s way)' % (a, z, reason))
                    continue
                for t, ck, cm in v:
                    ent = (t[2] if t else None) or under
                    ex = t[1] if t else None
                    if ex is not None and ex >= len(P.get(a, [])): ex = None
                    if ent and ent[1] >= len(P.get(z, [])): ent = None
                    if far and sub not in MOVE_FREE and (ex is None or not ent): fine = False
                    if ex is None and not ent: continue
                    flags = (t[0] if ex is not None else 0) | (FLAG_ENTRY if ent else 0)
                    rs.append((em_id, where, a, z, st, flags, t[3] if t else 0, NO_COND if ck is None else ck, cm,
                               P[a][ex][:3] if ex is not None else (0.0, 0.0, 0.0),
                               P[z][ent[1]][:3] if ent else (0.0, 0.0, 0.0)))
            if fine:
                ok.append(a)
                recs += rs
            else:
                gu.append('from %d reason %d: GU\'s sub move type %d needs the map\'s points and 4U gives none for '
                          'a hop (GU passes the areas on the way)' % (a, reason, sub))
        if ok: dl.append((em_id, where, reason, ok, k, m))
    notes.append('4U direct moves of em%03x at %d from 4U %s stage %d: %s; AR4U entries %d; left to GU: %s' % (
        em_id, where, em, stage, ', '.join('reason %d from %s' % (r, s_) for _, _, r, s_, _, _ in dl) or 'none',
        len(recs), '; '.join(gu) or 'none'))
    return recs, dl


def direct_section(recs):
    """the AR4D section bytes: as AR4S (stop_section), the stay mask 0 (module/area4u.c area4u_direct)"""
    b = struct.pack('<I', len(recs))
    for em_id, where, reason, starts, k, m in recs:
        assert k not in (COND_FLOOR, COND_NEAR), (em_id, where, 'op 0x51 / 0x18 split: AR4U only (it reads the exit)')
        b += STOP.pack(em_id, where, reason, sum(1 << x for x in starts), 0, k, m)
    return b


def stop_section(recs):
    """the AR4S section bytes: u32 n, n x {u16 em_id, u8 where, u8 reason, u16 start areas, u16 stay areas, u8 cond
    k (0xff none), 3 x pad, u32 mask} (module/area4u.c area4u_keep)"""
    b = struct.pack('<I', len(recs))
    for em_id, where, reason, starts, k, m, stay in recs:
        assert k not in (COND_FLOOR, COND_NEAR), (em_id, where, 'op 0x51 / 0x18 split: AR4U only (it reads the exit)')
        b += STOP.pack(em_id, where, reason, sum(1 << x for x in starts), sum(1 << x for x in stay), k, m)
    return b


def _split_floor_near(by):
    """4U's `51` floor switch with a `18 00 p` distance switch under its ELSE (COND_FLOOR / COND_NEAR above):
    [(target on floor v, COND_FLOOR, 1 << v), (target near own point p, COND_NEAR, v), (the other, NO_COND, 0)] in that
    order, or None when the targets are not split exactly so"""
    if len(by) != 3 or not all('51' in c for cs in by.values() for c in cs):
        return None
    near = {k for cs in by.values() for c in cs for k in c if k.startswith('18:')}
    if len(near) != 1:
        return None
    nk = next(iter(near))
    labels = lambda cs, k: {l for c in cs for l in c.get(k, ())}
    floor_t = [(t, labels(cs, '51')) for t, cs in by.items() if labels(cs, '51') != {'ELSE'}]
    if len(floor_t) != 1 or len(floor_t[0][1]) != 1 or not next(iter(floor_t[0][1])).startswith('CASE'):
        return None
    ft, fl = floor_t[0]
    fv = int(next(iter(fl)).split()[1])
    rest = {t: cs for t, cs in by.items() if t != ft}
    if any(not all(nk in c for c in cs) for cs in rest.values()):
        return None
    near_t = [(t, labels(cs, nk)) for t, cs in rest.items() if labels(cs, nk) != {'ELSE'}]
    else_t = [t for t, cs in rest.items() if labels(cs, nk) == {'ELSE'}]
    if len(near_t) != 1 or len(else_t) != 1 or len(near_t[0][1]) != 1:
        return None
    nt, nl = near_t[0]
    nv = int(next(iter(nl)).split()[1])
    assert fv < 31 and nt is not None and nt[1] == int(nk[3:], 16), (fv, nt, nk)   # the near test's point = its exit
    return [(ft, COND_FLOOR, 1 << fv), (nt, COND_NEAR, nv), (else_t[0], None, 0)]


def section(recs):
    """the AR4U section bytes of records()"""
    b = struct.pack('<I', len(recs))
    for em_id, where, a, b_, st, fl, steps, k, m, ex, en in recs:
        b += ENTRY.pack(em_id, where, a, b_, st, fl, steps, k, m, *ex, *en)
    return b


# Who carries which moves (data entry -> [(GU em ID, where, 4U em, 4U stage)]): each port its own on every map its
# quests use (the area-move audit's 61 combinations, C by its quest list), the GU monsters on a map alias that map's
# package ([monsters_4u]: their 4U class). where = the alias's folder (31 Sunken Hollow, 30 Heaven's Mount) or GU's
# stage number of a native map (routes_native.MAPS: 4U 1 -> 11, 3 -> 13, 4 -> 14, 15 -> 12, 17 -> 5).
SH, HM = 31, 30
PORTS = {
    'red_khezu': [(0x103, SH, 'em037', 2), (0x103, 14, 'em037', 4)],
    'purple_gypceros': [(0x109, SH, 'em010', 2), (0x109, 13, 'em010', 3)],
    'pink_rathian': [(0x101, SH, 'em003', 2), (0x101, HM, 'em003', 5), (0x101, 5, 'em003', 17)],
    'desert_seltas': [(0x14c, SH, 'em094', 2), (0x14c, 5, 'em094', 17), (0x14c, 11, 'em094', 1)],
    'desert_seltas_queen': [(0x145, 5, 'em095', 17), (0x145, 11, 'em095', 1)],
    'apex_tigrex': [(0x320, SH, 'em121', 2)],
    'stygian_zinogre': [(0x139, HM, 'em049', 5), (0x139, 12, 'em049', 15), (0x139, 14, 'em049', 4)],
    'azure_rathalos': [(0x102, HM, 'em004', 5), (0x102, 12, 'em004', 15)],
    'apex_zinogre': [(0x339, HM, 'em114', 5)],
    'tigerstripe_zamtrios': [(0x143, 5, 'em092', 17)],
    'monoblos': [(0x107, 5, 'em101', 17)],
    'black_diablos': [(0x207, 5, 'em100', 17)],
    'shrouded_nerscylla': [(0x146, 5, 'em096', 17)],
    'apex_seregios': [(0x34d, 5, 'em122', 17)],
    'apex_diablos': [(0x307, 5, 'em119', 17)],
    'black_gravios': [(0x105, 12, 'em041', 15), (0x105, 13, 'em041', 3)],
    'blue_yian_kut_ku': [(0x108, 11, 'em008', 1)],
    'apex_rajang': [(0x317, 11, 'em112', 1)],
    'apex_gravios': [(0x305, 13, 'em115', 3)],
    'apex_deviljho': [(0x32b, 13, 'em113', 3)],
    'tidal_najarala': [(0x144, 14, 'em093', 4)],
}
MAP_ALIASES = {'sunken_hollow': (SH, 2), 'heavens_mount': (HM, 5)}


def places(name):
    """[(GU em ID, where, 4U em, 4U stage)] the data entry `name` carries"""
    if name in MAP_ALIASES:
        where, stage = MAP_ALIASES[name]
        m4 = paths.package_toml(name)['monsters_4u']
        return [(int(gu[2:5]) | int(gu[6:8]) << 8, where, e4, stage) for gu, e4 in sorted(m4.items())]
    return PORTS.get(name, [])


def write_for(name):
    """gen AR4U.sec of data entry `name` (portdata.pack calls it first); None when it carries none"""
    import portdata
    pl = places(name)
    if not pl: return None
    notes, recs, cuts, dl = [], [], [], []
    for em_id, where, e4, stage in pl:
        recs += records(em_id, where, e4, stage, notes)
        cuts += [(em_id, where) + c for c in stops(e4, stage, notes)]
        r, d = direct_records(em_id, where, e4, stage, gu_types(em_id), notes)
        recs += r
        dl += d
    for n in notes: print(n)
    sec = portdata.Section(TAG_STOP)
    sec.raw(stop_section(cuts))
    portdata.write_section(name, sec)
    sec = portdata.Section(TAG_DIRECT)
    sec.raw(direct_section(dl))
    portdata.write_section(name, sec)
    sec = portdata.Section(TAG)
    sec.raw(section(recs))
    return portdata.write_section(name, sec)


if __name__ == '__main__':
    em, stage = sys.argv[1], int(sys.argv[2])
    for (a, b, weak), v in sorted(hop_states(em, stage).items()):
        print('%2d -> %2d %-6s %s' % (a, b, 'weak' if weak else 'normal', v))
