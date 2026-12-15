"""patrol4u.py : 4U's patrol (the idle walking rounds of emd word 7) for every place tools/leave4u.py places() names
(PR 89 Nachtrag 8, 2026-12-16; the user's "Baue beides": everything as in 4U, read from 4U's code and data). C unless
marked; side-session notes nachtrag8-progress.md.

  patrol4u.py [NAME | all]     readable table of a data entry's routes, then check() (exit 1 on a problem)

4U's side (MH4U v1.1, read in the 4U code):
  * op 0x36 a f (0x9399c8) stores a in W+0xbb0, the flags in W+0xbb2 (2: bit 1 from W+0x1d2 bit 0, 4: start at the
    nearest step, 1: run backwards), phase W+0xbb3 = 0, and takes the route from 0x68d85c(global, the class's emd
    (0x91df20), area W+0x14c): emd word 7 = a list of {u8 stage, 3 pad, u32 areas} closed by 0xff, matched on the
    quest's stage [global]+0xc8c; areas = {u8 area, u8 routes, 2 pad, u32 list} closed by 0xff, matched through
    0x69dbf0 (the area itself; a piece on stage 13); W+0xbb8 = list + 8 a, a route = {u8 steps, 3 pad, u32 steps},
    a step = 3 B {u8 own point (emd word 18 of that stage and area), u8 far script, u8 arrive script}. The first point
    is targeted at once (0x916bcc(this, 5, 8, point)) with W+0x280 = the own point's radius (its extra, word 18).
  * op 0x4d a (0x93d0d0): no route -> returns 0, nothing. Phase 0: target the step's point, phase 1. Then the 2D
    distance (y term 0) W+0x198 -> W+0x218 against 800.0 (0x44480000): under it phase 2 and the step's arrive script
    as a group-1 call (0x9443fc -> 0x93d584(this, 1, script)); with a == 0 then the next step (0x93d2dc: idx + 1; past
    the last step the route is cleared, W+0xbb8 = 0, and the next think's `4e` test lets 0x36 take it again from step
    0). Not under it: the far script (byte 1), phase 1.
  * Every 4U table uses `36 00 00` / `36 01 00` and `4d 00` only (asserted below): no flags, so "cleared at the end,
    taken again from step 0" = GU's wrap-around at the end (0x9798c), and no backwards / nearest start.
  * The route index: 4U's AI picks it with its stage (op 0x2a), em-number (0x46) and prog_type (0x63) switches; the
    index the 4U table uses on a place = the `36` arguments left after reducing those three (used()); the built table
    must call op 0x96 with each of them (check()).
  * Stage 13 (the Everwood): no 4U class has a stage-13 entry in word 7 (asserted), so 4U's patrol finds nothing
    there; 4U's stage-13 tables (0x1004b88, leave4u records13) belong to op 0x06's route walks, not to 0x36.

GU's side (GU 1.4 main, C): op 0x96 (0x8a7fc) looks the route up by (map, area, index) with 0x69e6f0 in the
monster's own area_patrol (+0x760c, call 0x8ab70) and in the stage's ([glob]+0x4a0, call 0x8ad68); none -> random
points (0x8adc0). Op 0x97 (0x8b2b8, point mode 0x8c2f0) walks it: kind mMoveNo far, at 2D distance <= +0xba2c (300,
set by 0x96) and |dy| <= 300 the kind mActNo (repeated while inside; 0x4f / vt+0x400 = 0x9798c advances), with a
quest flag (0x3a75b0) that skips the act. module/patrol4u.c gives a place of this section 4U's lookup and walk:
the route object is ours (4U's steps, points from word 18), the distance 800, no dy test, no quest flag, the arrive
script once and then the next step (GU's own vt+0x400 advance), its scripts by kind numbers KIND_FAR / KIND_ARR
(0xb4e58 answers them from the step).

The scripts: a 4U step names group-1 scripts of 4U's table; the built table must hold the same script at the same
index (bind(): equal; or Monoblos' own action numbers, 4U + 208, build_em007_01_arc.py PORT_BASE; or GU's own
version with GU's weights where GU's table or the maintainer's rule keeps GU's: GU_WEIGHTS). A script GU emptied in
its own table (`a6 ff`) cannot be bound without changing GU's own monster: that place is not built (NOT_BUILT, with
the proof), GU's patrol stays there and the core logs it.

Section PT4U: u32 n, n x {u16 em ID, u8 where (as leave4u.places), u8 GU area (leave4u.gu_area; 0xff = the place
mark), u8 4U route index, u8 steps, 2 pad} + steps x {f32 x, y, z, radius, u8 far script, u8 arrive script, u8 4U own
point, u8 0} (8 B + 20 B each). Each place of the entry has one mark (area 0xff, 0 steps): there every op 0x96 takes
4U's routes only, and a (area, index) without one is 4U's "no route" (0x36 found none: 0x97 does nothing), never GU's
lookup, in an area where word 7 has a route. In an area where it has none, the core runs GU's patrol (core 5.1.0 part
34, PR 89 update: a think kept in GU's language asks op 0x96 in every area, and 4U's "no route" there left the monster
standing until it saw a hunter; 4U's own tables run another script there, S for GU's patrol as its stand-in).
"""
import os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import paths                                              # noqa: E402
sys.path.insert(0, paths.GU_PY)
import emc, emdata4u, leave4u, routes4u, spots4u          # noqa: E402

TAG = 'PT4U'
HEAD = struct.Struct('<HBBBB2x')
STEP = struct.Struct('<4fBBBx')
MARK = 0xff                        # area byte of a place mark
W7 = 7                             # emd word 7: the patrol routes
OP_PATROL4U, OP_STEP4U = 0x36, 0x4d
OP_PATROL, OP_WALK = 0x96, 0x97
OP_STAGE, OP_EMNUM, OP_PROG = 0x2a, 0x46, 0x63
ARRIVE_4U = 800.0                  # 4U's arrival distance (0x93d0d0: 0x44480000)
SHIFT = {'em101': 208}             # Monoblos: his own actions are 4U's + PORT_BASE (monsters/4u/monoblos/tools/
                                   # build_em007_01_arc.py PORT_BASE = 208)
GU_WEIGHTS = {('em042', 16): 'GU\'s own Deviljho table: GU changed the weights of 4U\'s script (same tokens)',
              ('em043', 16): 'GU\'s own Savage Deviljho table: the same script as Deviljho\'s',
              ('em113', 16): 'Apex Deviljho\'s table is GU\'s Deviljho table with the Apex blocks grafted in (the '
                             'maintainer\'s decision 7, monsters/4u/apex/tools/apex_ai.py): GU\'s weights stay'}
STUB = ['a6', 'ff']                # a script GU emptied in its own table
# places not built, with the proof (the core logs them: GU's patrol stays)
NOT_BUILT = {
    (0x46, leave4u.SH): 'GU\'s own Nerscylla (em027_00): 4U\'s route-0 scripts g1 s75 / s76 / s85 / s86 are `a6 ff` in '
                        'GU\'s own table (GU emptied them); binding them walks nowhere, and bringing them back changes '
                        'GU\'s own monster everywhere (forbidden). GU\'s patrol stays on the Sunken Hollow',
    (0x46, leave4u.DN): 'GU\'s own Nerscylla (em027_00): 4U\'s route-0 far script g1 s76 is `a6 ff` in GU\'s own table '
                        '(the same proof). GU\'s patrol stays on the night Dunes'}
# stage-13 places whose built think keeps GU's engine patrol on purpose (no mark: 4U's patrol has nothing there anyway)
KEEP_13 = {0x10b: 'Oroshi Kirin: on the Everwood his g0 s1 runs 4U\'s calm walk g1 s71 (0.7.2, the user\'s decision); '
                  'GU\'s patrol body runs only weakened / in his sleep area 2, where GU walks him to his sleep spot '
                  '(monsters/4u/oroshi_kirin/tools/ai_em011_01.py); 4U\'s word 7 has no stage 13, so nothing to build'}


def word7(e4):
    """{stage: {4U area: [[(own point, far, arrive)]]}} of 4U class e4's emd word 7 (layout: module docstring)"""
    d = emdata4u.load_4u(e4)['emd']
    out, p = {}, struct.unpack_from('<I', d, 4 * W7)[0]
    if not p: return out
    p = struct.unpack_from('<I', d, p)[0]          # word 7 points to the stage list's address (0x68d85c: [emd+0x14])
    while d[p] != 0xff:
        assert d[p + 1:p + 4] == b'\0\0\0', (e4, 'word 7 stage entry')
        st, q = d[p], struct.unpack_from('<I', d, p + 4)[0]
        while d[q] != 0xff:
            a, n = d[q], d[q + 1]
            rp = struct.unpack_from('<I', d, q + 4)[0]
            routes = []
            for i in range(n):
                cnt, sp = d[rp + 8 * i], struct.unpack_from('<I', d, rp + 8 * i + 4)[0]
                routes.append([tuple(d[sp + 3 * k:sp + 3 * k + 3]) for k in range(cnt)])
            out.setdefault(st, {})[a] = routes
            q += 8
        p += 8
    return out


def _reduced(e4, stage):
    """4U's table of e4 with its em-number, stage and prog_type switches reduced to the place (groups)"""
    L, prog = routes4u.lens(), spots4u.used_prog(e4, stage)
    g = emc.parse(routes4u.emc_of(e4))[1]
    red = lambda s: emc.em_only(emc.em_only(emc.em_only(s, int(e4[2:]), L, OP_EMNUM), stage, L, OP_STAGE), prog, L,
                                OP_PROG)
    return [[red(s) for s in grp] for grp in g]


def used(e4, stage):
    """the 4U route indexes e4's table walks on stage (its `36` arguments reached from the roots after the reduction)"""
    import ai4u
    L, g = routes4u.lens(), _reduced(e4, stage)
    out = set()
    for gi, si in ai4u.reached(g, L):
        for t in emc.tokens(g[gi][si], L):
            if t[0] == OP_PATROL4U:
                assert t[2] == 0 and t[1] < 0x40, (e4, stage, t.hex(), '4U patrol with flags')
                out.add(t[1])
            if t[0] == OP_STEP4U: assert t[1] == 0, (e4, stage, t.hex(), '4U step op with an argument')
    return out


def _hexes(s):
    return [t.hex() for t in emc.tokens(s, routes4u.lens())]


def bind(e4, s, u4, built):
    """(how, mark) of 4U script s (reduced: u4) against the built table's group-1 script s; None = not bindable"""
    if s >= len(built): return None
    a, b = emc.tokens(u4, routes4u.lens()), emc.tokens(built[s], routes4u.lens())
    if [t.hex() for t in b] == STUB and [t.hex() for t in a] != STUB: return None
    if len(a) != len(b): raise AssertionError('%s g1 s%d: built script differs from 4U\'s: %s / %s' % (
        e4, s, ' '.join(t.hex() for t in a), ' '.join(t.hex() for t in b)))
    kinds = set()
    for x, y in zip(a, b):
        if x == y: continue
        if x[0] == y[0] == OP_STAGE and len(x) == len(y) == 3 and x[1] == y[1] == 1:
            continue                               # a stage case in GU's numbers (the table's own conversion)
        if x[0] == y[0] == 0 and len(x) == len(y) == 3 and x[1] == y[1] and y[2] == x[2] + SHIFT.get(e4, -999):
            kinds.add('shift'); continue
        if x[0] == y[0] == 0x02 and len(x) == len(y) == 3 and x[1] == y[1] == 1 and (e4, s) in GU_WEIGHTS:
            kinds.add('weights'); continue
        raise AssertionError('%s g1 s%d: built script differs from 4U\'s at %s / %s' % (e4, s, x.hex(), y.hex()))
    if 'weights' in kinds: return ('GU\'s version: ' + GU_WEIGHTS[(e4, s)], 'S')
    if 'shift' in kinds: return ('4U\'s script in his own action numbers (+%d)' % SHIFT[e4], 'C')
    return ('the same script', 'C')


def built_groups(em_id):
    import actions
    return emc.parse(actions.table(em_id))[1]


def built_routes(em_id):
    """the route indexes the built table's op 0x96 calls name, and its live 4U patrol ops (they are GU no-ops: the
    default case 0x8470c of GU's op table 0x837ac)"""
    import ai4u
    L, g = routes4u.lens(), built_groups(em_id)
    live = ai4u.reached(g, L)
    idx, left = set(), []
    for gi, grp in enumerate(g):
        for si, s in enumerate(grp):
            for t in emc.tokens(s, L):
                if t[0] == OP_PATROL and (gi, si) in live: idx.add(t[1])
                if t[0] in (OP_PATROL4U, OP_STEP4U) and (gi, si) in live: left.append('g%d s%d %s' % (gi, si, t.hex()))
    return idx, left


def place_routes(em_id, where, e4, stage, notes):
    """[(head, steps, how)] of one place (head = HEAD fields but the steps count), the mark first"""
    if stage == leave4u.STAGE13:
        assert 13 not in word7(e4), (e4, 'a stage-13 word-7 entry: 4U patrols the Everwood after all')
        if em_id in KEEP_13:
            notes.append('em %x at %d (4U %s stage 13): no mark, %s' % (em_id, where, e4, KEEP_13[em_id]))
            return []
        notes.append('em %x at %d (4U %s stage 13): 4U\'s word 7 has no stage 13 -> mark only (C); since core part 34 '
                     'an area without a 4U route runs GU\'s patrol there (S), so a GU think never stops' % (em_id, where,
                                                                                                         e4))
        return [((em_id, where, MARK, 0), [], 'mark')]
    if (em_id, where) in NOT_BUILT:
        notes.append('em %x at %d (4U %s stage %d): NOT BUILT: %s' % (em_id, where, e4, stage,
                                                                      NOT_BUILT[(em_id, where)]))
        return []
    if not used(e4, stage):
        notes.append('em %x at %d (4U %s stage %d): 4U\'s table never runs op 0x36 here (no patrol: its word 7 is not '
                     'walked), nothing built; the built think stays as it is' % (em_id, where, e4, stage))
        return []
    w = word7(e4).get(stage, {})
    red = _reduced(e4, stage)
    built = built_groups(em_id)[1]
    g = leave4u.gu_area(where)
    out = [((em_id, where, MARK, 0), [], 'mark')]
    for a, routes in sorted(w.items()):
        need = max(p for r in routes for p, _, _ in r) + 1
        pts = routes4u.emd_points_4u(e4, stage, need).get(a, [])
        for ri, r in enumerate(routes):
            steps, how = [], []
            for p, far, arr in r:
                assert p < len(pts), (e4, stage, a, ri, 'own point %d of %d' % (p, len(pts)))
                for s in (far, arr):
                    b = bind(e4, s, red[1][s], built)
                    assert b, (e4, stage, a, ri, 'script %d cannot be bound (NOT_BUILT lists such places)' % s)
                    how.append('s%d %s %s' % (s, b[1], b[0]))
                steps.append(tuple(pts[p]) + (far, arr, p))
            out.append(((em_id, where, g(a), ri), steps, sorted(set(how))))
    return out


def records(name, notes=None):
    notes = [] if notes is None else notes
    out = []
    for em_id, where, e4, stage in leave4u.places(name):
        out += place_routes(em_id, where, e4, stage, notes)
    return out


def section(name):
    """bytes of section PT4U of data entry `name`; b'' when it carries none"""
    recs = records(name)
    if not recs: return b''
    keys = [h for h, _, _ in recs]
    assert len(keys) == len(set(keys)), (name, 'two routes for one (em, where, area, index)')
    b = struct.pack('<I', len(recs))
    for h, steps, _ in recs:
        assert len(steps) <= 0x10, (name, h, 'more steps than the core holds (patrol4u.c MAX_STEPS)')
        b += HEAD.pack(*h, len(steps)) + b''.join(STEP.pack(*s) for s in steps)
    return b


def write_for(name):
    """gen PT4U.sec of data entry `name` (portdata.pack); an entry without places carries none"""
    import portdata
    b = section(name)
    stale = os.path.join(portdata.sec_dir(name), TAG + '.sec')
    if b:
        sec = portdata.Section(TAG)
        sec.raw(b)
        portdata.write_section(name, sec)
    elif os.path.exists(stale):
        os.remove(stale)


def check(names):
    """problems: a 4U route index the built table never asks for, a live 4U patrol op left in a built table (a GU
    no-op), a 4U route without a record, a place in two entries, a 4U table with flags / step arguments (asserted)"""
    bad, seen = [], {}
    for name in names:
        for em_id, where, e4, stage in leave4u.places(name):
            if (em_id, where) in seen and seen[(em_id, where)] != name:
                bad.append('em %x at %d in %s and %s' % (em_id, where, seen[(em_id, where)], name))
            seen[(em_id, where)] = name
            if stage == leave4u.STAGE13 or (em_id, where) in NOT_BUILT: continue
            idx, left = built_routes(em_id)
            if left: bad.append('em %x: 4U patrol ops left in live built scripts (GU no-ops): %s' % (em_id, left))
            w, u = word7(e4).get(stage, {}), used(e4, stage)
            if not u: continue                    # 4U never patrols there (place_routes notes it)
            for r in sorted(u):
                short = sorted(a for a, routes in w.items() if r >= len(routes))
                if short: bad.append('em %x at %d (4U %s stage %d): 4U walks route %d, areas %s hold fewer (4U reads '
                                     'past the list: not built)' % (em_id, where, e4, stage, r, short))
                if r not in idx and w:
                    bad.append('em %x at %d (4U %s stage %d): 4U walks route %d, the built table calls 0x96 with %s'
                               % (em_id, where, e4, stage, r, sorted(idx)))
            got = {h[2:] for h, _, _ in place_routes(em_id, where, e4, stage, [])}
            g = leave4u.gu_area(where)
            for a, routes in w.items():
                for ri in range(len(routes)):
                    if (g(a), ri) not in got: bad.append('em %x at %d: 4U route %d of area %d has no record' % (
                        em_id, where, ri, a))
    return bad


def table(name):
    notes = []
    print('== %s' % name)
    for h, steps, how in records(name, notes):
        if h[2] == MARK:
            print('  em %x at %d: 4U\'s patrol only' % (h[0], h[1]))
            continue
        print('  em %x at %d area %d route %d: %d steps  %s' % (h[0], h[1], h[2], h[3], len(steps), '; '.join(how)))
        for x, y, z, r, far, arr, p in steps:
            print('      own point %2d (%9.1f %9.1f %9.1f) r %6.1f  far s%d  arrive s%d' % (p, x, y, z, r, far, arr))
    for n in notes: print('  NOTE %s' % n)


if __name__ == '__main__':
    import alloc
    want = sys.argv[1] if len(sys.argv) > 1 else 'all'
    names = [e['name'] for e in alloc.data_entries()]
    for n in names:
        if want in ('all', n): table(n)
    problems = check([n for n in names if want in ('all', n)])
    for p in problems: print('PROBLEM', p)
    print('%d problems' % len(problems))
    sys.exit(1 if problems else 0)
