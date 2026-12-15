"""leavecheck.py : which 4U route steps of the ported monsters / maps are not walks, and does the port know it?

4U walks a monster to its area exit step by step (emd word 19 routes, tools/leave4u.py); each step runs one script of
AI group 2. Most are walks (category-2 actions). A script that digs, leaps or flies instead is a leg the monster does
NOT walk in 4U: the port must name it (leave4u.DIG_STEP_SCRIPTS / JUMP_STEP_SCRIPTS), or GU's route follower walks
that leg on foot and can end at a wall or a cliff (Ash Kecha Wacha on the Ancestral Steppe 4 -> 9, user test
2026-12-12: 4U leaps there, 3/11).

A step script is flagged when it runs an action outside category 2 at its top level (no condition around it), or
holds no category-2 action at all, and neither table names it. REVIEWED lists the flagged scripts somebody read, with
what they are; everything else is printed as OPEN and makes the exit code 1.

Own points (2026-12-13, the area-walls audit; notes/area-walls-audit.md): an own point in a 4U leave script
(`01 00 05 08 n`) only sets the target, the ACTIONS after it say how it is reached (porting guide, "How a monster
leaves an area"). For every own point the port walks to (the walk target leave4u.finals picks, and the AR4W
pre-points, leave4u.pre_points) every 4U trace is read from the point to the next target op: the first action that
goes to the target must be a walk. Reading the actions (C for the calls; S that they are the class's moves):
  * the action's code = the class's action dispatcher (vtable slot 44 on W+0x1ca / +0x1cb, tools/disp4u.py) down to
    the category's own dispatcher, then that dispatcher's jump-table case (inline code) or the function it calls;
  * it GOES TO THE TARGET when that code reaches 4U's passed-target test 0x92dd04 within two calls (the walks 2/27 /
    2/32 and the flight 3/8 of the Gypceros class do, its turn 2/7, take-off 3/60 and rise 3/54 do not; the same test
    the walk actions end by, leave4u.pre_points);
  * a WALK = such an action of category 2 (the classes' ground moves; S: no category-2 mover of a class read here
    flies or leaps); any other category's goer (3/8 fly, Rajang's 3/1 / 3/58 leap ...) reaches the point in the air.
A trace whose first goer after the point is no walk, or that has none at all, is not walked, unless the trace takes
a `16 00` CASE between the point and its first goer (4U 0x9505e8 -> 0x92b50c kind 22: the ground distance to the
target is within the class's range, C: it is already there and walks nothing). A 4U em whose class em_class()
does not know (no DTI name found) takes category 2 = walk (S) and is printed so. Points flagged and read are in
REVIEWED_POINTS; the others print as OPEN and make the exit code 1.

  leavecheck.py            every data entry of leave4u.PORTS and the alias maps (route steps and own points; the
                           Battlequarters too)
  leavecheck.py NAME ...   only those entries
  leavecheck.py --steps    route steps only (fast)
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import leave4u   # noqa: E402

# (4U em, group-2 script): what it is, how sure (C code / S strong / G guess), what the port does with that leg
REVIEWED = {
    ('em021', 0): 'Tetsucabra class: 6/80 6/81 on every step (S: its hops, its only way to move along a route; the '
                  'actions themselves not read); GU walks the steps with its own walk kind, then digs (types 3 / 4)',
    ('em091', 0): 'as em021 (Berserk Tetsucabra, the same class)',
    ('em036', 0): 'Khezu class: 3/27, then 3/95 or 3/83, no category-2 action (S: its crawl is category 3)',
    ('em037', 0): 'as em036 (Red Khezu)',
    ('em092', 0): 'Zamtrios class: 6/19 `5d` 6/10 on one-step routes (S: under the ice / sand to the step); left '
                  "to GU's own way (its dig types)",
    ('em093', 0): 'Najarala class: 6/2 `5d` 6/3 on one-step routes (S: burrowed to the step); left to GU\'s own way',
    ('em042', 1): 'Deviljho class: posture 0 -> 6/0 only, one-step routes (S: digs where it stands); GU\'s own way',
    ('em043', 1): 'as em042',
    ('em113', 1): 'as em042 (Apex Deviljho)',
    ('em027', 10): 'Nerscylla class: 7/60 -> 7/61 on the first leg of 7 -> 10 (C, 4U 0x7a42c4 / 0x7a45ac: her zig-zag '
                   'dash on the ground toward the step: start motion, then up to 5 side-changing runs with attacks '
                   '44 and 45 / 46, the speed scaled while group-1 script 96 runs, 0x7a971c). A ground move along '
                   "the same leg: GU's follower walks it (the gait differs, the path does not; not ported, told to "
                   'the user 2026-12-13)',
    ('em096', 10): 'as em027 (Shrouded Nerscylla, the same class)',
}


def _top_actions(items, groups):
    """(top-level actions, every action) of a script as (category, number) pairs; a call (op 0x14 n = group-1 script
    n) is followed, at the depth of the call"""
    top, every, seen = set(), set(), set()

    def walk(its, depth):
        for it in its:
            if isinstance(it, list) and it[0] == 'BLOCK':
                for _, sub in it[3]: walk(sub, depth + 1)
            elif it[0] == 0 and len(it[1]) >= 2:
                every.add((it[1][0], it[1][1]))
                if not depth: top.add((it[1][0], it[1][1]))
            elif it[0] == 0x14 and it[1] and (it[1][0], depth) not in seen and it[1][0] < len(groups[1]):
                seen.add((it[1][0], depth))
                walk(groups[1][it[1][0]], depth)
    walk(items, 0)
    return top, every


def check(names):
    found = {}
    for name in names:
        for em_id, where, em, stage in leave4u.places(name):
            if stage == leave4u.STAGE13: continue  # the Everwood: group-18 step scripts (leave4u.records13 asserts no dig)
            routes, groups = leave4u.emd_routes(em, stage), leave4u._groups(em)
            dig = leave4u.DIG_STEP_SCRIPTS.get(em, ((), ()))
            for a, rs in sorted(routes.items()):
                for r in rs:
                    if r['head'] >= 250: continue          # an in-area walk, not a route to an exit
                    for k, g in enumerate(r['g2']):
                        if g in dig[0] or g in dig[1] or g in leave4u.JUMP_STEP_SCRIPTS.get(em, ()): continue
                        if g >= len(groups[2]):
                            top, every = {('?', g)}, set()
                        else:
                            top, every = _top_actions(groups[2][g], groups)
                        odd = {x for x in top if x[0] != 2}
                        if not odd and any(x[0] == 2 for x in every): continue
                        found.setdefault((em, g), []).append((name, em_id, where, stage, a, r['head'], k,
                                                              len(r['g2']), sorted(odd or every)))
    return found


PASSED_TARGET = 0x92dd04       # 4U: the walk / flight actions' passed-target test (C, see the docstring)
SLOT_ACTION = 44               # 4U class vtable slot of the action dispatcher (notes/api-map.md, C)
_CODE = {}


# 4U em -> its class's DTI name beyond tools/flyin4u.EM_CLASS (S, as there: the base species' em number, the
# subspecies run the same scripts; the names as the ports' notes use them). Tetsucabra (em021 / em091: no DTI name
# found, maps/4u/sunken_hollow package.toml), Zamtrios / Najarala (em092 / em093), Gravios (em041 / em115) and Gendrome
# (em013) are not resolved: category 2 = walk for them (S), printed as a note.
MORE_CLASSES = {'em097': 'uEm028', 'em020': 'uEm020', 'em090': 'uEm020', 'em026': 'uEm026', 'em095': 'uEm026',
                'em027': 'uEm027', 'em096': 'uEm027', 'em042': 'uEm042', 'em043': 'uEm042', 'em113': 'uEm042',
                'em048': 'uEm048', 'em049': 'uEm048', 'em114': 'uEm048', 'em099': 'uEm099', 'em100': 'uEm099',
                'em119': 'uEm099', 'em101': 'uEm101', 'em105': 'uEm105', 'em107': 'uEm107', 'em108': 'uEm107'}


def em_class(em):
    """the 4U class (DTI name) that runs em's actions, or None (tools/flyin4u.EM_CLASS + MORE_CLASSES)"""
    import flyin4u
    return dict(flyin4u.EM_CLASS, **MORE_CLASSES).get(em)


def _calls(fn, depth, seen):
    import dis4u
    if fn in seen or depth < 0: return seen
    seen.add(fn)
    a = fn
    for k in range(1500):
        mn, op = dis4u.INS(a)
        if k and mn.startswith('push') and 'lr' in op: break
        m = re.match(r'#?(0x[0-9a-f]+)', op)
        if m and (mn.startswith('bl') or mn == 'b'):
            t = int(m.group(1), 16)
            if mn != 'b' or not fn <= t < fn + 6000: _calls(t, depth - 1, seen)
        a += 4
    return seen


def act_code(cls, cat, num):
    """(address of the action's own code, the functions it reaches within two calls) in 4U class cls"""
    key = (cls, cat, num)
    if key in _CODE: return _CODE[key]
    import a4u, disp4u, dis4u
    dti = next(k for k, v in a4u.dtis().items() if v[0] == cls)
    vt = next(iter(a4u.vtables(dti)))
    f = {0x1ca: cat, 0x1cb: num, 0x144: 0}
    r = disp4u.run(a4u.u(vt + 4 * SLOT_ACTION), dict(f))
    out = (None, set())
    if r and isinstance(r[0], int):
        sub, e, a = r[0], None, r[0]
        for _ in range(40):                    # the category dispatcher's jump table: `ldr pc, [pc, rN, lsl #2]`
            mn, op = dis4u.INS(a)
            if mn.startswith('ldr') and op.startswith('pc, [pc, r') and 'lsl #2' in op:
                e = a4u.u(a + 8 + 4 * num)
                break
            a += 4
        if e is not None and sub < e < sub + 0x4000:      # an inline case: its calls until it leaves the dispatcher
            seen, a = set(), e
            for _ in range(80):
                mn, op = dis4u.INS(a)
                m = re.match(r'#?(0x[0-9a-f]+)', op)
                if m and mn.startswith('bl'):
                    _calls(int(m.group(1), 16), 1, seen)
                elif m and mn == 'b':
                    t = int(m.group(1), 16)
                    if not sub <= t < sub + 0x4000:
                        _calls(t, 1, seen)
                        break
                    if t < a: break
                    a = t
                    continue
                elif mn == 'pop' and 'pc' in op:
                    break
                a += 4
            out = (e, seen)
        else:
            r2 = disp4u.run(sub, dict(f))
            fn = r2[0] if r2 and isinstance(r2[0], int) else sub
            out = (fn, _calls(fn, 2, set()))
    _CODE[key] = out
    return out


def goes(em, cat, num):
    """'walk' (a category-2 action that goes to the target), 'goer' (another category's action that goes to the
    target: it flies / leaps there), None (does not go to the target: turn, take-off, roar ...); for a class
    em_class() does not know: 'walk' for category 2 (S), else '?'"""
    cls = em_class(em)
    if cls is None: return 'walk' if cat == 2 else '?'
    if PASSED_TARGET not in act_code(cls, cat, num)[1]: return None
    return 'walk' if cat == 2 else 'goer'


def _verdict(em, t, i, nxt):
    """how trace t reaches its point event at index i (next target event at nxt): 'walk', 'near' (a `16 00` CASE
    first: already there), or the first goer's 'cat/num' / 'none'"""
    for e in t[i + 1:nxt]:
        if e[0] == '?' and e[1] == '16:00' and e[2].startswith('CASE'): return 'near'
        if e[0] == 'act':
            g = goes(em, e[1], e[2])
            if g == 'walk': return 'walk'
            if g is not None: return '%d/%d' % (e[1], e[2])
    return 'none'


def _consistent(t):
    """finals()' filter: a start and a run trace that answer one condition two ways are not one think's path"""
    c, ne = {}, {}
    for e in t:
        if e[0] == '?': c.setdefault(e[1], set()).add(e[2])
        if e[0] == '?ne': ne.setdefault(e[1], set()).update(e[2])
    if any(len({l for l in ls if l.startswith('CASE')}) > 1 or {'IF', 'ELSE'} <= ls for ls in c.values()): return False
    return not any(int(l.split()[1]) in ne.get(k, ()) for k, ls in c.items() for l in ls if l.startswith('CASE'))


def point_walks(em, stage):
    """{(a, b, weak, passing, point, 'final' / 'pre'): {verdict: count}} over every 4U trace of every hop-state"""
    out = {}
    for a, b in leave4u.hops(em, stage):
        for tr in (0, 1):
            for weak in (0, 1):
                try:
                    ts = leave4u.run_traces(em, stage, a, b, weak, 0, conds=True, transit=bool(tr), acts=True)
                    pp = () if tr else (leave4u.pre_points(em, stage, a, b, weak) or ())   # the ones AR4W carries
                except AssertionError:
                    continue
                for t in ts:
                    if not _consistent(t): continue
                    tg = [j for j, e in enumerate(t) if e[0] in ('point', 'route')]
                    pos = leave4u.walk_pos(em, stage, a, t, tg)
                    picks = []
                    if pos and t[pos[-1]][0] == 'point': picks.append((pos[-1], 'final'))
                    rts = [j for j in tg if t[j][0] == 'route']
                    if rts and not tr:                     # own points walked before the route (pre_points)
                        for j in tg:
                            if j < rts[-1] and t[j][0] == 'point' and t[j][1] in pp:
                                k = next(x for x in range(j + 1, len(t)) if t[x][0] in ('point', 'route', 'act'))
                                if t[k][0] == 'act': picks.append((j, 'pre'))
                    for j, how in picks:
                        nxt = next((x for x in tg if x > j), len(t))
                        v = _verdict(em, t, j, nxt)
                        d = out.setdefault((a, b, weak, tr, t[j][1], how), {})
                        d[v] = d.get(v, 0) + 1
    return out


# (4U em, stage, a, b, own point): what the port does with an own point some 4U trace does not walk to
REVIEWED_POINTS = {}


def check_points(names):
    """[(place, key, verdicts)] of the points some trace does not walk to (and is not near), per 4U em / stage once"""
    done, found = set(), []
    for name in names:
        for em_id, where, em, stage in leave4u.places(name):
            if (em, stage) in done or stage == leave4u.STAGE13: continue   # the Everwood: no emd own points
            done.add((em, stage))
            for key, v in sorted(point_walks(em, stage).items()):
                bad = {k: n for k, n in v.items() if k not in ('walk', 'near')}
                if bad: found.append(((name, em, stage), key, v))
            if em_class(em) is None:
                print('note     %s (4U stage %d): class not resolved, category 2 taken as a walk (S)' % (em, stage))
    return found


def main(argv):
    steps_only = '--steps' in argv
    argv = [x for x in argv if x != '--steps']
    names = argv or sorted(set(leave4u.PORTS) | set(leave4u.MAP_ALIASES))
    found = check(names)
    bad = 0
    for (em, g), v in sorted(found.items()):
        why = REVIEWED.get((em, g))
        bad += why is None
        acts = ' '.join('%s/%s' % x for x in v[0][8])
        print('%s %s group 2 script %d (%s): %d route step(s) in %s' % (
            'reviewed' if why else 'OPEN    ', em, g, acts, len(v), ', '.join(sorted({x[0] for x in v}))))
        if why: print('         ' + why)
        else:
            for x in v[:6]:
                print('         %s em %x map %d (4U stage %d): area %d -> %d, step %d of %d' % (
                    x[0], x[1], x[2], x[3], x[4], x[5], x[6], x[7]))
    print('%d step script(s) not walked in 4U and not named by the port: %s' % (
        bad, 'read them (tools/leave4u.py tables) before a test' if bad else 'none open'))
    if steps_only: return 1 if bad else 0
    pbad = 0
    for (name, em, stage), (a, b, weak, tr, pt, how), v in check_points(names):
        why = REVIEWED_POINTS.get((em, stage, a, b, pt))
        pbad += why is None
        print('%s %s 4U stage %d (%s): %d -> %d %s%s, %s own point %d: %s' % (
            'reviewed' if why else 'OPEN    ', em, stage, name, a, b, 'weak' if weak else 'normal',
            ' passing' if tr else '', 'walk target' if how == 'final' else 'pre-point', pt,
            ', '.join('%s x%d' % kv for kv in sorted(v.items()))))
        if why: print('         ' + why)
    print('%d own point(s) the port walks to that 4U reaches otherwise in some trace, not reviewed: %s' % (
        pbad, 'read the actions after them (tools/leave4u.py FLY_TO / TAKEOFF) before a test' if pbad else 'none open'))
    return 1 if bad or pbad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
