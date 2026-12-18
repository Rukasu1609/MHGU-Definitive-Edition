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

Section AR4U: u32 n, n x {u16 em_id, u8 where (GU stage number of a native map, or the alias's folder,
port_stages[].folder), u8 from, u8 to, u8 state (bit 0 normal, bit 1 weakened, bits 2 / 3 the same for a move that
passes the area (run_traces transit), STATE_HUNGER 0x10 a direct hunger move), u8 flags (1 own point / 2 route exit,
4 entry point, FLAG_WALKOVER 8: 4U crosses by its walk-over), u8 steps (the route's step count, for the log), u8 cond
(NO_COND or the class condition), u8 way (WAY_*), u16 arrival yaw (NO_YAW = none), u32 cond mask, f32 exit[3],
f32 entry[3]} = 40 B (ENTRY). Ways: 0 GU's, 1 dig where it stands, 2 dig at the exit, 3 walk to the exit then fly
over 4U's plane, 4 leap from the exit, 5 leave where it stands (no walk; with FLAG_WALKOVER: fly / leap off over 4U's
plane to the fly-in point), 6 instant area change (no action, no walk), 7 walk to the exit (or none), then 4U's own
flight up and out by the class's scripts (WAY_FLY_UP; section AR4K: u32 n, n x {u16 em_id, u8 where, u8 from, u8 to,
u8 kind-7 script, u8 kind-9 script, u8 the stage number of the script's case in GU's table} = 8 B).
"""
import os, struct, sys, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import paths, emc, emdata4u, routes4u

TAG, KIND_POINT, KIND_ROUTE, FLAG_ENTRY, NO_COND = 'AR4U', 1, 2, 4, 0xff
ENTRY = struct.Struct('<HBBBBBBBBHI3f3f')      # byte 9 = way (dig_way, 2026-12-08); u16 at 10 = arrival yaw (2026-12-08)
# Arrival yaw (AR4U bytes 10..11, C unless marked): 4U's route end 0x930264 (head not 250 / 252 / 254, stage not 13)
# puts the monster on the entry own point (0x936894, route w8) and stores the route's u16 +10 (w10) raw to W+0x1ac
# (0x9302c4..0x9302cc); 0x918a30 (the area change) does not write W+0x1ac. W+0x1ac is a u16 binary angle (65536 = one
# turn): read with uxth into the sin / cos helper 0x568bf0 (0x91931c..0x919328) and compared with uxth(atan2 + 0x8000)
# (0x9186ec..0x91870c). Its sense = GU's rec+0x54 (atan2(dx, dz) * 32768 / pi, build_heavens_mount's face): S, the
# non-zero w10 of the ports' cross-area routes point toward the next area's origin from the entry point in that sense
# (62 of 86 within 33 degrees). w10 = 0 (175 of 261 such routes) is stored as it is (4U faces angle 0 there). An entry
# whose point is not a route end (fly-in, Desert Seltas' arrival own point 0, warp) has none: NO_YAW.
NO_YAW = 0xffff
assert ENTRY.size == 40
KNOWN = {0x2a: 'stage', 0x07: 'area', 0x49: 'next', 0x40: 'reason', 0x0c: 'posture'}   # switches known for a hop
POSTURES = (0, 4)      # op 0x0c = the monster's state (GU rec+0x1ba, 4U W+0x1c8: the same handler, C): 0 on the
                       # ground, 4 burrowed (Monoblos' notes); a move started in another state keeps GU's own way
MAX_TRACES = 6000
EM_SWITCH = {'em031', 'em082'}   # species whose op-0x46 switches (the em number) take their own case (_Runner)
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
CLASS_CONST = {'em001': {'6f:09': 0, '6f:0d': 0}, 'em003': {'6f:09': 0, '6f:0d': 0}, 'em002': {'6f:09': 1, '6f:0d': 0},
               'em004': {'6f:09': 1, '6f:0d': 0}}
# op 0x6f k 13 of the same handler (4U 0x6ec00c's jump table -> 0x6ec2f0, C): 1 only while the global word at
# [0x6ec330] + 0xad50 is 821 (the slot-66 code 0x6ec5c0 tests the same word; S: the running 4U quest's number), else
# 0. It appears only under these classes' stage-18 cases (the night Dunes, C: every script read), where it picks the
# night routing: 0 for every quest the mod ports (2026-12-08, maps/4u/dunes_night)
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
# Classes that dive BEFORE their walk (2026-12-07, Tigerstripe's user test: quest 11493, 6-7 minutes running into a
# wall on the Dunes' 10 -> 7): 4U em092's leave from areas 4 and 10 runs ACT 1/51 (its dive, `00 01 33`) and only
# then `06 n 00`, so it travels that route under the sand (C: every start / run trace of those hops, 1/51 before the
# route; area 7's leave runs the route first, then 1/51 = walk then dive). GU's type 3 walks to the target ON the
# ground before its dive, and a point 4U reaches under the sand can lie behind a wall up there. A hop-state whose last
# target follows such a dive keeps 4U's entry point only, no walk: module/area4u.c then turns the walk-and-dive type 3
# into the dive in place (4), as 4U starts it. Deviation (S): the swim under the sand to the route's end is not shown
# (GU's dive in place leaves at once).
DIVE_FIRST = {'em092': {(1, 51)}}
# 4U's way (2026-12-08, the night Dunes' proof: side-session notes dunes-night-way-diggers.md / -walkers.md, C unless
# marked): a route step's byte +8 is the group-2 script (op 06 0x9411a8 -> 0x93d584(this, 2, n)) the class runs on the
# way TO that step (from the step before it, or from where it stands at the start step); for these classes the scripts
# below dig in, then travel burrowed to the step and on (step 0, route end 0x930264 -> entry own point 0x936894):
#   Diablos class em099 / em100 / em101 / em119: s1 (turn, ONE walk 2/24, g1 s11 dig in 6/0 / 6/20, burrowed 6/18 +
#     6/42), s0 (g1 s42: dig in 6/21 / 6/22 if still on the surface, 6/18 6/42), normal and weakened;
#   Cephadrome em105: s0 = s1 (weakened 2/6 2/7 first, then the leap 5/44 into the sand, swim 5/26 + 5/43);
#   Seltas Queen em026 / Desert Seltas Queen em095: s0 (walk 2/0, 1/26, dig in 6/0, 6/1, 6/2); weakened also s1
#     (2/24 2/28 1/26 dig in 6/0; normal s1 = a surface walk only);
#   Daimyo Hermitaur em107: s1 (2/46 turn, dig in 6/0, 6/1, burrowed 6/4 to the step); s0 / s2 / s3 walk.
#   Gravios class em041 / em115 (2026-12-08, audit-ways-other-maps.md 2.9, its 4U st15 sub hops): s0 (on the ground
#     6/0, then 6/2 `5d` 6/3 burrowed to the step; s1 = the surface walk 2/3 2/14). S: that 6/0 digs (no posture
#     write read; the script's burrowed branch and GU's same-id dig kind say so).
# Not digging (C): the Queen's s2 / s4 (burrowed: surface 6/3; else a surface walk) and s3 (surface, walk).
# dig_way: the highest step whose script digs; it digs after reaching the step above it (WAY_DIG_AT: that step's own
# point is the exit), or where it stands when that is the route's first step (WAY_DIG_START). S: a route started at a
# lower step (the visibility start 0x92ef9c) digs at its start in 4U, ours walks to the dig step.
WAY_GU, WAY_DIG_START, WAY_DIG_AT = 0, 1, 2
WAY_FLY_IN = 3             # module/area4u.c: 4U's walk-over fly-in (tools/flyin4u.py): entry = its fly-in own point
WAY_JUMP_AT = 4            # module/area4u.c: leaps (GU's take-off) from the step its route's jump script starts at
# Jumps (2026-12-08, audit-ways-heavens-mount.md, C): the Zinogre class em048 / em049 / em114 (uEm048) g2 s3 = turn
# 2/33, then the jump 3/7 (0x8421cc: motion 40, 41 with forward offset and up speed; no walk-over, W+0x1f0 untouched)
# toward the step; the route end then puts it at the entry own point. 4U jumps from the step above it (C).
# Kecha Wacha class em020 / em090 (uEm020; 2026-12-12, user test log 11-25-52: Ash walked its last leg into a wall on
# the Steppe, 4 -> 9, "exit not reached on foot"): g2 s1 / s7 / s8 (always the leg to step 0) = `5d`, land first if
# hanging / in the air (3/15, 3/12), turn 2/1, then 3/11 (s7: 3/2). C: category 3 = 0x73d038, its table 0x73d064,
# 3/11 -> 0x73a0cc(this, 0), 3/2 -> 0x73a0cc(this, 2): a motion, then a rise to a target height (own-point y + a
# constant, per-stage cases for stage 2 / 3 / 15 hops), not a walk. S: it is his leap up and away (the motion itself
# not looked at). GU's Kecha take-off (kind 7 = 2/1 + 3/26) is used in its place from the step above, as for Zinogre.
JUMP_STEP_SCRIPTS = {'em048': {3}, 'em049': {3}, 'em114': {3}, 'em020': {1, 7}, 'em090': {1, 8}}
JUMP_TYPES = (1, 5, 0, 6)  # GU move types with take-off kind scripts
# Step scripts GU's kind 1 does not walk as 4U does (2026-12-18, community report: Great Jaggi runs against the rock
# at the Steppe's hole, 4 -> 9; C unless marked): 4U em015 walks every leg to an own point at the hole (stage 1:
# area 4 route 7 -> 9, area 9 route 0, area 3 route 2 and area 8 route 3 -> 4) with g2 s4 = turn 2/11, then walk 2/15
# (run 2/22 when weakened); 2/15 = 0x717d8c(10), 2/22 = 0x71860c(2) set W+0x978 = 1 and W+0x55a = 1 every frame, and
# W+0x978 = 1 makes 0x915b3c skip the stage collision 0x955ad8 (GU's twin 0xa62d4: rec+0x918 skips 0xa71ac), so he
# passes the rock into the hole. The port walks every leg with his kind 1 (g2 s0: 2/43 / 2/45, collision on). Here:
# 4U g2 script -> the group-1 script of the built table that runs it as kind 1 on such a leg (AR4W step byte 18,
# module/area4u.c area4u_kind1; monsters/4u/great_jaggi/tools/build_em093_arc.py appends it and asserts the index)
STEP_KIND1 = {'em015': {4: 85}}
_DIABLOS = ({0, 1}, {0, 1})
DIG_STEP_SCRIPTS = {'em099': _DIABLOS, 'em100': _DIABLOS, 'em101': _DIABLOS, 'em119': _DIABLOS,
                    'em102': _DIABLOS,      # White Monoblos: em102.arc ships em101_cmd (one table, C)
                    'em105': ({0, 1}, {0, 1}), 'em026': ({0}, {0, 1}), 'em095': ({0}, {0, 1}), 'em107': ({1}, {1}),
                    'em041': ({0}, {0}), 'em115': ({0}, {0}),
                    'em108': ({1}, {1})}    # Plum Daimyo Hermitaur: em108.arc ships em107_cmd (one table, C)
DIG_TYPES = (3, 4, 9)      # GU move types with dig kind scripts (a species whose area_act_tbl types have none: GU's)
# Desert Seltas em094 (2026-12-08, side-session recipe desert-seltas-dig-recipe.md, C): every route of his on stages
# 1 / 2 / 17 / 18 is an in-area walk (head 252), then g1 s34 digs in, `05 ff` changes the area, and the arrival script
# g20 s0 (event bit 16 of 0x918a30) runs `01 00 05 08 00` (target = his own point 0 of the new area), 6/2 under
# ground there and 6/1 out. So each of his hop-states enters at own point 0 of the next area (FLAG_ENTRY); his walk
# exit stays the in-area route's step 0 (target()). His dig itself is his own area-move record (section AATO, core
# module/area_kinds.c, monsters/4u/desert_seltas/tools/build_seltas_arc.py area_kinds), not dig_way.
ENTRY_OWN_POINT_0 = {'em094'}


def dig_way(em, r, weak):
    """(way, own point of the step it digs / jumps after or None) of route r for 4U em (normal / weakened)"""
    jump = [i for i, g in enumerate(r['g2']) if g in JUMP_STEP_SCRIPTS.get(em, ())]
    if jump and r['head'] < 250:
        k = max(jump)
        assert k < len(r['g2']) - 1, (em, r, 'a jump script at the first step')
        return (WAY_JUMP_AT, r['steps'][k + 1][0])
    dig = DIG_STEP_SCRIPTS.get(em, ((), ()))[weak]
    ks = [i for i, g in enumerate(r['g2']) if g in dig]
    if not ks or r['head'] >= 250: return (WAY_GU, None)
    k = max(ks)
    return (WAY_DIG_START, None) if k == len(r['g2']) - 1 else (WAY_DIG_AT, r['steps'][k + 1][0])
_G = {}


def _groups(em):
    if em not in _G:
        _G[em] = [[routes4u.tree(routes4u.tokens(s)) for s in g] for g in emc.parse(routes4u.emc_of(em))[1]]
    return _G[em]


class _Runner:
    """symbolic run of em's scripts: known switches take their case, other conditions branch (the same condition
    takes the same branch within one trace), calls (0x14 g1 script, 0x20 g0 selector) are followed"""
    def __init__(self, em, ctx):
        self.G, self.ctx, self.out = _groups(em), ctx, []
        # op 0x46 = the species' em number (C; tools/spots4u.py and emc.em_only read it so). Kushala Daora's class
        # switches on it at its root (g0 s0: CASE 31 -> its own flow, ELSE -> `20 01`, Rusted's root g0 s1); the run
        # followed both species' selectors, and em082's start phase on stage 19 passed MAX_TRACES with traces 4U never
        # runs for it. For the species in EM_SWITCH the switch takes its case, as stage / area do. The other species
        # keep the old reading (both branches; tools/flyin4u.py _flies drops the other species' traces afterwards), so
        # no shipped section changes: widening the set needs a before / after comparison of every entry's sections.
        self.const = dict(CLASS_CONST.get(em, {}), **({'46': int(em[2:])} if em in EM_SWITCH else {}))
        self.dives = DIVE_FIRST.get(em, set())
        self.b05 = set()          # ids of `05 00` blocks' bodies (flyin4u: an action inside one runs after `05 00`)
        self.em = em
        self.gates = _gates(em, ctx['phase'])

    def _sky(self, trace):
        """True when the trace's last target is an own point of the area in the sky (SKY_Y)"""
        last = next((e for e in reversed(trace) if e[0] in ('point', 'route')), None)
        if not last or last[0] != 'point': return False
        P = _own_points(self.em, self.ctx['stage']).get(self.ctx['area'], [])
        return last[1] < len(P) and P[last[1]][1] >= SKY_Y

    def _gate_ahead(self, stack):
        """a gate of the phase may still come from stack on (_gates): False = the trace can only end dropped (_done)"""
        while stack is not None:
            r = self.gates.get(id(stack[0]))
            if r is not None and r[stack[1]]: return True
            stack = stack[2]
        return False

    def run(self, start):
        self._exec((self.G[start[0]][start[1]], 0, None), {}, (), frozenset(), 0)
        assert self.out, 'no trace passes the move gate'
        return self.out

    # The stack is a linked list of frames (items, next index, frame below): a branch shares the frames below it, so a
    # step needs no copy of the stack (the copying took most of a Heaven's Mount pack step). gate: the trace passed its
    # phase's gate ('gate', op). A branch with no gate passed and none ahead (_gate_ahead) is not followed: its traces
    # would all be dropped (Heaven's Mount: 45.7 M traces followed for 14397 kept).
    def _exec(self, stack, assign, trace, seen, n, gate=False):
        if len(self.out) >= MAX_TRACES: raise AssertionError('more than %d traces' % MAX_TRACES)
        while stack is not None:
            items, i, below = stack
            if i >= len(items):
                stack = below
                continue
            stack = (items, i + 1, below)
            it = items[i]
            n += 1
            assert n <= 4000, 'trace loops'
            if it[0] == 'BLOCK':
                b = _block(it)
                op, cs, switch, key, vals, els = b.op, b.cs, b.switch, b.key, b.vals, b.els
                if (op in KNOWN or key in self.const) and switch:
                    v = self.const[key] if key in self.const else self.ctx[KNOWN[op]]
                    body = b.cases.get('CASE %d' % v)
                    stack = (body if body is not None else els, 0, stack)
                    continue
                if op == OP_HEIGHT and switch and b.cond == b'\x00' and self._sky(trace):  # SKY_Y: no CASE holds
                    assert max(vals) * 100 < SKY_Y - SKY_FLOOR, (self.em, 'op 0x73 case', vals)
                    trace += (('?', key, 'ELSE'), ('?ne', key, vals))
                    stack = (els, 0, stack)
                    continue
                if op == 0x35 and not switch and self.ctx['reason'] == 1:     # weakened: HP is low (COND_HP, C)
                    trace += (('?', '35', 'IF'),)
                    stack = (cs[0][1], 0, stack)
                    continue
                if op in (0x3f, 0x61, 0x54) and not switch:
                    t = (op == 0x3f and self.ctx['phase'] == 'start') or (op == 0x61 and self.ctx['phase'] == 'run')
                    if t: trace += (('gate', op),); gate = True
                    stack = (cs[0][1] if t else els, 0, stack)
                    continue
                if op == 0x05: self.b05.update(b.if_ids)
                alts = b.alts
                st = assign.get(key)
                if st is not None:
                    if not switch:
                        alts = [x for x in alts if x[0] == st[1]]
                    elif st[0] == 'eq':
                        alts = [x for x in alts if x[0] == 'CASE %d' % st[1]] or \
                               [x for x in alts if x[0] in ('ELSE', 'none')]
                    else:
                        alts = [x for x in alts if not (x[0].startswith('CASE') and int(x[0].split()[1]) in st[1])]
                ahead = gate or self._gate_ahead(stack)
                for l, s in alts:
                    if not ahead and not self._gate_ahead((s, 0, None)): continue
                    a2 = dict(assign)
                    if not switch: a2[key] = ('if', l)
                    elif l.startswith('CASE'): a2[key] = ('eq', int(l.split()[1]))
                    else: a2[key] = ('ne', (st[1] if st and st[0] == 'ne' else set()) | vals)
                    ne = (('?ne', key, vals),) if switch and not l.startswith('CASE') else ()
                    self._exec((s, 0, stack), a2, trace + (('?', key, l),) + ne, seen, n, gate)
                return
            op, a = it
            if op == 0xff:
                continue
            if op == 0x14:
                if ('g1', a[0]) in seen: continue
                seen = seen | {('g1', a[0])}
                stack = (self.G[1][a[0]], 0, stack)
                continue
            if op == 0x20:
                if ('g0', a[0]) in seen:
                    self._done(trace, gate); return
                if not gate and not self._gate_ahead((self.G[0][a[0]], 0, None)): return
                self._exec((self.G[0][a[0]], 0, None), assign, trace, seen | {('g0', a[0])}, n, gate)
                return
            if op == 0x01 and a[:3] == bytes([0, 5, 8]): trace += (('point', a[3]),)
            elif op == 0x06: trace += (('route', a[0]),)
            elif op == 0x03: trace += (('dest', a[0], a[1] if len(a) > 1 else None),)
            elif op == 0x00:
                if tuple(a[:2]) in self.dives: trace += (('dive',),)
                f, in05 = stack, False
                while f is not None and not in05:
                    in05, f = id(f[0]) in self.b05, f[2]
                trace += (('act', a[0], a[1], in05),)            # flyin4u (in a `05` body)
        self._done(trace, gate)

    def _done(self, trace, gate):
        # a trace that never passed its phase's gate (`3f IF` start / `61 IF` run) starts or runs no area move in 4U
        # (another state of the class: em122's `6f 00 CASE 1 -> 20 17`, em095's `6f 0f CASE 2 -> 14 2e`): left out
        if gate: self.out.append(trace)


class _Block:
    """what _Runner._exec reads of a BLOCK item, worked out once per item (the items are _G's, kept for the run)"""
    def __init__(self, it):
        self.it, self.op, self.cond, self.cs = it, it[1], it[2], it[3]
        cs = self.cs
        self.switch = any(l.startswith('CASE') for l, _ in cs)
        self.key = '%02x%s' % (self.op, (':' + self.cond.hex()) if self.cond else '')
        self.vals = frozenset(int(l.split()[1]) for l, _ in cs if l.startswith('CASE'))
        self.els = next((s for l, s in cs if l == 'ELSE'), [])
        self.cases = {}
        for l, s in cs:
            if l.startswith('CASE'): self.cases.setdefault(l, s)
        self.if_ids = [id(s) for l, s in cs if l == 'IF']
        alts = [(l, s) for l, s in cs if not (l == 'IF' and self.switch and not s)]
        if self.switch and not any(l == 'ELSE' for l, _ in alts): alts.append(('none', []))
        if not self.switch and not any(l == 'ELSE' for l, _ in alts): alts.append(('ELSE', []))
        self.alts = alts
_BLOCKS = {}


def _block(it):
    b = _BLOCKS.get(id(it))
    if b is None or b.it is not it:
        b = _BLOCKS[id(it)] = _Block(it)
    return b


_GATES = {}


def _gates(em, phase):
    """{id(item list): [i -> a gate of the phase (`3f IF` start / `61 IF` run: the trace's _done keeps it) may come
    from item i of the list on]} for every item list of em's scripts. Every block body and called script counts,
    whatever its condition or whether it was called before: never False where _Runner could still pass a gate"""
    if (em, phase) in _GATES: return _GATES[em, phase]
    G = _groups(em)
    lists, todo = {}, [l for g in G for l in g]
    while todo:
        L = todo.pop()
        if id(L) in lists: continue
        lists[id(L)] = L
        todo += [b for it in L if it[0] == 'BLOCK' for _, b in it[3]]
    has = dict.fromkeys(lists, False)     # the list holds a gate or leads to one

    def item(it):
        if it[0] == 'BLOCK':
            b = _block(it)
            if b.op in (0x3f, 0x61, 0x54) and not b.switch:    # as _Runner._exec: IF when it is the phase's gate
                if (b.op == 0x3f and phase == 'start') or (b.op == 0x61 and phase == 'run'): return True
                return has.get(id(b.els), False)
            return any(has[id(x)] for _, x in b.cs)
        op, a = it
        if op in (0x14, 0x20):
            g = G[1 if op == 0x14 else 0]
            return a[0] < len(g) and has[id(g[a[0]])]
        return False
    while True:
        new = {k: any(item(it) for it in L) for k, L in lists.items()}
        if new == has: break
        has = new
    out = {}
    for k, L in lists.items():
        r = [False] * (len(L) + 1)
        for i in range(len(L) - 1, -1, -1):
            r[i] = r[i + 1] or item(L[i])
        out[k] = r
    _GATES[em, phase] = out
    return out


_RUNS = {}


def _traces(em, ctx):
    """_Runner(em, ctx).run(START), kept per (em, ctx): a run reads only those and fixed tables, and a package's
    section build asks for the same run from many places (the Heaven's Mount's pack step: 3622 runs, 1528 distinct)"""
    k = (em,) + tuple(sorted(ctx.items()))
    if k not in _RUNS:
        _RUNS[k] = _Runner(em, ctx).run(START)
    return _RUNS[k]


def run_traces(em, stage, a, b, weak, posture=0, conds=False, transit=False, reason=None, acts=False):
    """every target sequence of the hop: a start trace followed by a run trace (the run goes on from the target the
    start set; a condition both test may take different branches here, which can only add alternatives), each as the
    tuple of its target events ((kind, n), ...), with conds also its conditions ('?', key, label); transit = a move
    that began in another area and passes area a: 4U runs only the run script there (C: g0 s0's `61 IF` is true while
    W+0x1ee is set, and the area change 0x918a30 keeps the move when its destination W+0x202 lies further on,
    0x918c60), so the start phase gives no target; reason: the move reason W+0x1f3 (default 1 weakened / 0); acts:
    also its actions ('act', cat, num, inside a `05 00` body) (tools/flyin4u.py)"""
    keep = ('point', 'route', '?', '?ne', 'dive') if conds else ('point', 'route')
    if acts: keep += ('act',)
    ph = {'start': {()}} if transit else {}
    for phase in ('run',) if transit else ('start', 'run'):
        ctx = dict(stage=stage, area=a, next=b, reason=(1 if weak else 0) if reason is None else reason, phase=phase,
                   posture=posture)
        ph[phase] = {tuple(e for e in t if e[0] in keep) for t in _traces(em, ctx)}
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
            head, sp = d[rp + 12 * i], struct.unpack_from('<I', d, rp + 12 * i + 4)[0]
            w8, w10 = struct.unpack_from('<HH', d, rp + 12 * i + 8)
            steps, g2 = [], []
            while struct.unpack_from('<H', d, sp)[0] != 0xffff:
                pt, _, rad = struct.unpack_from('<HHf', d, sp)
                steps.append((pt, rad))
                g2.append(d[sp + 8])        # the step's group-2 script (dig_way)
                sp += 12
            rs.append(dict(head=head, next=w8 >> 8, entry=w8 & 0xff, yaw=w10, steps=steps, g2=g2))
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


# Opt-in (Great Jaggi, 2026-12-15): classes whose run script, under a class condition, names a route of the area whose
# head is ANOTHER area than the hop's next one (4U em015 stage 1 area 2, hop to 3: `6f 00` CASE 1 -> route 1, head 4;
# C, scratch gjb/hop.py; uEm015 slot 51 case 0 = W+0x1c9 == 1, its meaning not read: G). Such a trace gives no target
# here (the hop-state then splits by that condition, or is left to GU when nothing separates it) instead of the assert.
# Every other class keeps the assert (none of them reaches it: their builds run).
OTHER_HEAD_NONE = {'em015'}


def target(em, stage, a, b, ev, R, weak=0):
    """one target event of a hop a -> b as (kind, exit own point of area a, (next area, entry own point) or None,
    steps, (way, dig own point) of dig_way): a point; a route of the area = its step 0, where 4U leaves (C: the walk 0x954058 counts the step index
    down, 0x9541dc, and the leave 0x927958 needs index 0 and step 0's radius; the list is stored exit-first; until
    2026-12-06 the last step was taken here), with the entry when its head is the next area (head 252 / 254 / 250: a
    walk inside the area before the class's own leave, no entry)"""
    k, n = ev
    if k == 'point':
        return (KIND_POINT, n, None, 0, (WAY_GU, None))
    rs = R.get(a, [])
    if n == 255:
        r = next((x for x in rs if x['head'] == b), None)
        if r is None: return None       # 0x9459c4 finds no route for the next area: W+0xb58 = 0, no route (C)
    else:
        assert n < len(rs), (em, stage, a, b, 'route', n, 'not in the emd')
        r = rs[n]
    assert r['steps'], (em, stage, a, b, 'route without steps')
    if r['head'] >= 250:
        return (KIND_ROUTE, r['steps'][0][0], None, len(r['steps']), (WAY_GU, None))
    if em in OTHER_HEAD_NONE and r['head'] != b:
        return None                     # opt-in (OTHER_HEAD_NONE): a route to another area, no target of this hop
    assert r['head'] == r['next'] == b, (em, stage, a, b, 'route to', r)
    return (KIND_ROUTE, r['steps'][0][0], (r['next'], r['entry'], r['yaw']), len(r['steps']), dig_way(em, r, weak))


# A point the monster flies up to (2026-12-08, round 2, checklist W4; C): the Rath class's stage-17 area-5 start
# selector (Pink Rathian, 6f:0c CASE 1) walks in-area route 0 (pt 1 -> pt 0), takes off there (3/1), then sets own
# point 9 (y 20000, in the sky) and only then `05 00` 3/1 3/17 3/12 3/9 (some traces 3/17 3/96 first: up toward point
# 9). A target set after the class's take-off action is reached in the air, not on foot: the walk before the leave is
# the target before it (TAKEOFF: the class's take-off actions, C for the order in every trace; S that 3/1 is the
# take-off: the same action GU's Rath kind 7 starts with, gu-types-exit-arrival.md).
TAKEOFF = {'em001': {(3, 1)}, 'em002': {(3, 1)}, 'em003': {(3, 1)}, 'em004': {(3, 1)}}
# A point the monster rises to (2026-12-13, Purple Gypceros "ran against the wall again" on the Sunken Hollow 3 -> 2,
# user log 12-25-30: 17 s at (-391, 4138) before the plain wall at z 4248, 4U's "own point 1" 2978 behind it and 1480
# higher). The Gypceros class's leave script g1 s59 (called by g1 s42, 4U em009_cmd = em010's, C), stage 2 area 3:
#   `51` (floor id) not 3 -> `06 00 00` = in-area route 0 (own points 5 -> 4 -> 3, all on the lower floor, radius 500);
#   `01 00 05 08 02` (own point 2 = (-58, 1240, 4025): 1392 above the lower floor, no floor at that height: a point
#   in the air), 3/60, 3/54; `01 00 05 08 01` (own point 1 = (-130, 1240, 7116), over the ledge floor 3 behind the
#   wall), 3/4, 3/8, 3/28.
# 3/54 is the class's rise to its target's height: 4U 0x6f89e4(this, 7, 1) (its stub 0x6f82b8; mode table 0x6f8b94,
# mode 7 -> 0x6f8c88: ends when its y W+412 reaches W+540, the y of the target vector W+536 the route step test reads
# too, C), GU's twin d5ad4c(this, 7, 1) from the category-3 table d5cdec entry 54 (flight motion 0x101, until rec+0x44
# reaches rec+0x1d4, C; the same script bytes and numbers in GU's em009_00_cmdtbl g1 s59 case 254, C; S that 4U's
# table gives 54 the same stub: 4U's dispatcher not read). 3/28 = the same function, mode 0: up to the area's height
# limit, the fly-out. So 4U walks route 0 to own point 3 and FLIES from there: own points 2 and 1 are reached in the
# air, never on foot; the plain wall at z 4237..4354 stands between them at every height up to 1300 (S: it does not
# hold the flight; the flag these actions set, 4U W+0x7948 = GU rec+0x5c8c, was not read further). A point followed by
# such a rise (before the next target), and every point after one, is no walk target: the walk ends at the target
# before them (none: where it stands).
FLY_TO = {'em009': {(3, 54)}, 'em010': {(3, 54)}}
# (Seregios' 3/9 is NOT a FLY_TO: on Heaven's Mount it follows a walk 2/23 after the point, and FLY_TO would drop
# those walked points too; its sky points are handled by SKY_Y below.)
# A point in the sky (2026-12-13, the area-walls audit, notes/area-walls-audit.md; C unless marked). The Seregios
# class's leave on the Dunes (4U stage 17 / 18, g1 s74, area 5 -> 4; Seregios em088 on the night Dunes, Apex Seregios
# em122 on the day Dunes) sets own point 0 = (5182, 20000, 5432), then `73 00` CASE 12 -> own point 8 = (8090,
# 20000, 2400) and the flight 3/9; ELSE -> route 0 (own points 3 -> 2 on the ground), 3/1, own point 0, 3/33 3/20,
# own point 8, (3/33 3/21), 3/9. leave4u took own point 8 as the walk target: the monster walked toward x / z (8090,
# 2400), where area 5 has no floor at all (the test folder's m32 / GU's m05 collision), i.e. into the area's edge.
# 3/9 = 0x8a37d4 (the class's flight: its action start arms the walk-over W+0x1f0, its step end flies on until the
# destination is reached, tools/flyin4u.py; it reaches 4U's passed-target test 0x92dd04: it flies TO the point), so
# own point 8 is reached in the air. Op 0x73 (4U op table 0x94fac0 -> 0x9530f8: `73 00` = switch kind 19,
# 0x92b50c -> 0x92b8e4: |y of target slot 0 - the monster's y|; CASE v holds when that is at most 100 * v, 0x92bbf8 /
# 0x92bd14, the same scale as kind 7) asked with own point 0 at y 20000 as the target cannot take CASE 12 (1200)
# while the monster stands on any floor of these maps (the highest floor of every map the mod routes on: 8565,
# GU m11 area 7; S that it stands on a floor when its leave starts): _Runner takes ELSE for it. A point at or above
# SKY_Y is never a walk target (finals): no floor there (C for the data).
SKY_Y, SKY_FLOOR = 15000.0, 9000.0
OP_HEIGHT = 0x73
_OWN = {}


def _own_points(em, stage):
    if (em, stage) not in _OWN: _OWN[em, stage] = own_points(em, stage)
    return _OWN[em, stage]
# 4U's flight after that walk (2026-12-13, the user: "Fliegen wie in 4U"; C unless marked). 4U's leave of the class:
# g0 s0 `54 IF` -> g1 s42 = g1 s45 (in the air: lands, 3/1; on the ground nothing), g1 s59 (above), g1 s69 (on the
# ground the take-off 3/60, else op `39`), then `05 00` (0x94fcdc: the walk-over flags and target kind 9 = the next
# area's fly-in point, tools/flyin4u.py) and g1 s0 = 3/28 3/4 3/19 3/13. 4U's category-3 table 0x6f7ce8 (dispatcher
# 0x6f7ccc on W+0x1cb) and GU's d5ce14 (d5cdec) give the same stubs: 60 -> 0x6f6f84(this, 2) / d59a90(this, 2) (the
# take-off: motions 0x165, 0x166 in GU's), 54 -> 0x6f89e4(this, 7, 1) / d5ad4c(this, 7, 1) (rises, motion 0x101, until
# its y reaches the target's), 4 -> 0x6f833c(this, 1) / GU's inline d5d17c (turns to the target in the air, 0x76cc4),
# 8 -> 0x6f75f0(this, 1) / d5a040(this, 1) (flies to the target, ends within 128 of it, 0x78c34), 28 -> 0x6f89e4(this,
# 0, 1) / d5ad4c(this, 0, 1) (rises to the area's height limit - 1000; 4U stage 2 area 3: 10000, the f32 at +12 of
# its 24-B whole-map record, 0x6c2888). GU's bodies read, 4U's by their place and arguments (S for the bodies).
# So from route 0's end: take-off, up to y 1240 (own point 2), turn, flight to own point 1 (3092 away, in the tunnel
# behind the wall), up to 9000 there, then the fly-out over 4U's half-way plane.
# GU's engine runs the leave as kind scripts of the species' area_act_tbl record (0x95abc: kind 7 "fly up" = g1 s86 =
# g1 s69 + 3/28, then its own target = the next area's entry point at the height limit; phase 64, 0x963d8: kind 9
# "fly move" = g1 s87 = 3/4 3/19 3/13), and GU's em009_00_cmdtbl still holds g1 s59 (its stage-2 case as 254) and
# g1 s0 byte for byte (asserted in kind_records), reached from no GU root. WAY_FLY_UP: the hop keeps its flying type
# in spite of the map's walk_areas (the map's [stage] fly_up_4u lists the hops; only where every 4U trace runs a
# FLY_TO action), walks 4U's route as before (AR4W), and section AR4K gives the two kind scripts for the move:
# kind 7 = g1 s59 (run with the stage number its case has in GU's table, the map's ai_stage), kind 9 = g1 s0 after
# the core has put GU's own target back (4U's `05 00`: s59's `01 00 05 08 n` overwrite target slot 0). On the ground
# s45 does nothing and s69 runs op `39` (a no-op in GU's interpreter, handler 0x8470c), so the actions played are
# 4U's chain: 3/60 3/54 3/4 3/8 3/28, then 3/28 3/4 3/19 3/13. The entry = 4U's fly-in point of the next area (its
# origin where the class has none: area 2, which 4U only passes), as the WAY_FLY_IN entries.
WAY_FLY_UP = 7
FLY_UP_SCRIPTS = {'em009': (59, 0), 'em010': (59, 0)}      # (kind 7, kind 9) group-1 scripts, 4U's = GU's numbers
FLY_UP_CHAIN = (45, 59, 69)                                 # g1 s42's calls before `05 00` + g1 s0
TAG_KIND = 'AR4K'
KIND_ENTRY = struct.Struct('<HBBBBBB')                      # em_id, where, from, to, kind-7 script, kind-9 script,
assert KIND_ENTRY.size == 8                                 # the stage number its case has in GU's table


def fly_up_hops(where):
    """[stage] fly_up_4u of the map alias at `where`: the hops (a, b) flown as 4U flies them after its walk, in spite
    of walk_areas (the user's decision per hop); an empty set elsewhere"""
    for name, (w, _) in MAP_ALIASES.items():
        if w == where:
            return {tuple(h) for h in paths.package_toml(name).get('stage', {}).get('fly_up_4u', [])}
    return set()


def flies_up(em, stage, a, b, weak):
    """True when every 4U trace of the hop-state (on the ground, not passing) runs one of the class's FLY_TO actions"""
    fly = FLY_TO.get(em)
    if not fly: return False
    ts = run_traces(em, stage, a, b, weak, 0, conds=True, acts=True)
    return bool(ts) and all(any(e[0] == 'act' and (e[1], e[2]) in fly for e in t) for t in ts)


def _case(items, op, label):
    """the body of `label` in the one top-level switch of `op` in items (None: no such switch or case)"""
    bl = [it for it in items if it[0] == 'BLOCK' and it[1] == op]
    if len(bl) != 1: return None
    return next((s for l, s in bl[0][3] if l == label), None)


def kind_records(em_id, where, em, stage, recs):
    """AR4K entries of the WAY_FLY_UP entries in recs: [(em_id, where, a, b, kind-7 script, kind-9 script, GU's stage
    number of the case)]. Asserted: 4U's g1 s42 calls FLY_UP_CHAIN, then its stage case is `05 00` + g1 s<kind 9>;
    GU's em009_00_cmdtbl (the table GU's Gypceros runs; Purple Gypceros' own differs from it in g0 s1 only,
    monsters/4u/purple_gypceros/tools/ai_em009_01.py) holds the kind-7 script's stage / area case and the kind-9 script
    as 4U's, the stage under the map's ai_stage number"""
    hops = sorted({(r[2], r[3]) for r in recs if len(r) > 11 and r[11] == WAY_FLY_UP})
    if not hops: return []
    import actions
    k7, k9 = FLY_UP_SCRIPTS[em]
    name = next(n for n, (w, _) in MAP_ALIASES.items() if w == where)
    ai = paths.package_toml(name)['stage']['ai_stage']
    g4 = _groups(em)
    gu = [[routes4u.tree(routes4u.tokens(s)) for s in g] for g in emc.parse(actions.table(9))[1]]
    s42 = g4[1][42]
    assert [tuple(it[1]) for it in s42[:3]] == [(n,) for n in FLY_UP_CHAIN] and all(it[0] == 0x14 for it in s42[:3]), \
        (em, 'g1 s42 calls changed')
    body = _case(s42, 0x2a, 'CASE %d' % stage)
    assert body and len(body) == 1 and body[0][0] == 'BLOCK' and body[0][1] == 0x05 and \
        [(it[0], tuple(it[1])) for it in dict(body[0][3])['IF']] == [(0x14, (k9,))], (em, 'g1 s42 stage case changed')
    assert g4[1][k9] == gu[1][k9] and [tuple(it[1][:2]) for it in g4[1][k9] if it[0] == 0] == \
        [(3, 28), (3, 4), (3, 19), (3, 13)], (em, 'g1 s%d: GU\'s differs from 4U\'s' % k9)
    out = []
    for a, b in hops:
        c4 = _case(_case(g4[1][k7], 0x2a, 'CASE %d' % stage) or [], 0x07, 'CASE %d' % a)
        cg = _case(_case(gu[1][k7], 0x2a, 'CASE %d' % ai) or [], 0x07, 'CASE %d' % a)
        assert c4 and c4 == cg, (em, a, 'g1 s%d: GU\'s case %d differs from 4U\'s stage-%d case' % (k7, ai, stage))
        assert [tuple(it[1][:2]) for it in c4 if it[0] == 0] == [(3, 60), (3, 54), (3, 4), (3, 8), (3, 28)], (em, a)
        out.append((em_id, where, a, b, k7, k9, ai))
    return out


def kind_section(kinds):
    """the AR4K section bytes of kind_records()"""
    return struct.pack('<I', len(kinds)) + b''.join(KIND_ENTRY.pack(*k) for k in kinds)


def _flown(t, pos, up, fly):
    """pos (the indices of trace t's target events) without the trailing own points the monster reaches in the air:
    set after a TAKEOFF / FLY_TO action (since the target before), or followed by a FLY_TO action before the next
    target"""
    is_act = lambda e, s: e[0] == 'act' and (e[1], e[2]) in s
    tg = [i for i, e in enumerate(t) if e[0] in ('point', 'route')]
    while pos and t[pos[-1]][0] == 'point':
        i = pos[-1]
        nxt = next((j for j in tg if j > i), len(t))
        before = t[(pos[-2] if len(pos) > 1 else -1) + 1:i]
        if any(is_act(e, up | fly) for e in before) or any(is_act(e, fly) for e in t[i + 1:nxt]):
            pos = pos[:-1]
            if not fly: break   # TAKEOFF alone (the Rath class, as before): only the last point
        else:
            break
    return pos


def walk_pos(em, stage, a, t, pos, posture=0):
    """pos (trace t's target event indices) without the trailing own points the monster does not walk to: reached in
    the air (_flown: TAKEOFF / FLY_TO, on the ground only) or in the sky (SKY_Y)"""
    up, fly = TAKEOFF.get(em, set()), FLY_TO.get(em, set())
    if (up or fly) and posture == 0:
        pos = _flown(t, pos, up, fly)   # flies up to that point: the walk ends at the target before the take-off
    sky = _own_points(em, stage).get(a, [])
    while pos and t[pos[-1]][0] == 'point' and t[pos[-1]][1] < len(sky) and sky[t[pos[-1]][1]][1] >= SKY_Y:
        pos = pos[:-1]                  # SKY_Y: a point in the sky is no walk target
    return pos


def finals(em, stage, a, b, weak, posture, R, transit=False, reason=None):
    """[(target or None, {condition key: set of labels})] over every trace of the hop-state (its last target event,
    or the one before it when the last is set after a TAKEOFF action; FLY_TO: the last one walked to), the start and
    run traces paired only where they answer each condition the same way"""
    out, up, fly = [], TAKEOFF.get(em, set()), FLY_TO.get(em, set())
    for t in run_traces(em, stage, a, b, weak, posture, conds=True, transit=transit, reason=reason,
                        acts=bool(up or fly)):
        pos = [i for i, e in enumerate(t) if e[0] in ('point', 'route')]
        pos = walk_pos(em, stage, a, t, pos, posture)
        t = tuple(e for e in t if e[0] != 'act')
        ev = [e for e in t if e[0] in ('point', 'route')][:len(pos)]
        c, ne = {}, {}
        for e in t:
            if e[0] == '?': c.setdefault(e[1], set()).add(e[2])
            if e[0] == '?ne': ne.setdefault(e[1], set()).update(e[2])
        if any(len({l for l in ls if l.startswith('CASE')}) > 1 or {'IF', 'ELSE'} <= ls for ls in c.values()):
            continue        # a start and a run trace that answer one condition two ways: not one think's path
        if any(int(l.split()[1]) in ne.get(k, ()) for k, ls in c.items() for l in ls if l.startswith('CASE')):
            continue        # the same with a switch's ELSE (its value none of that switch's cases) and a CASE of one
                            # of them (since 2026-12-06: the Rath class's `6f 0c` CASE 1 in one phase, ELSE in the other)
        tg = target(em, stage, a, b, ev[-1], R, weak) if ev else None
        if tg and posture == 0 and ('dive',) in t[:t.index(ev[-1])]:
            tg = (tg[0], None, tg[2], tg[3], tg[4])     # DIVE_FIRST: dived before this target -> its entry only, no walk
        out.append((tg, c))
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
    nested = _split_floor_near(by) or _split_floor(by)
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


class FlyIn(tuple):
    """a hop-state's 4U fly-in entry (next area, fly-in own point n or None = the area's origin), .xyz its position"""
    def __new__(cls, b, n, xyz):
        o = tuple.__new__(cls, (b, n))
        o.xyz = xyz
        return o


def walk_areas(where):
    """[stage] walk_areas of the map alias at `where` (an area move out of or into one walks: no flight under its rock,
    module/stage_alias.c stage_walk_c), an empty set elsewhere"""
    for name, (w, _) in MAP_ALIASES.items():
        if w == where:
            return set(paths.package_toml(name).get('stage', {}).get('walk_areas', []))
    return set()


# Leaving where it stands (2026-12-08, round 2: checklist L1, D1, W3; side-session notes leave4u-round2.md; C unless
# marked). A hop-state whose every 4U trace sets no walk target (no own point, no route) and runs the class's take-off /
# leap after `05 00` leaves from where the monster stands: `05 00` sets W+0x1ee / W+0x1ef and the kind-9 target (the
# fly-in own point, flyin4u), the arming action sets W+0x1f0, and the walk-over 0x927748 (W+0x1ee, W+0x1ef, W+0x1f0
# all 1, target kind not 8, area != W+0x201) moves it at the half-way plane. Such entries carry WAY_IN_PLACE and
# FLAG_WALKOVER (no exit, entry = the fly-in own point); the existing WAY_FLY_IN entries without an exit are the same
# move and are written so too (way 3 now always has an exit = the walk before the take-off).
WAY_IN_PLACE = 5
WAY_WARP = 6               # op 06 finds no route for the hop: 0x9411a8 -> 0x9412e8 -> 0x941300 0x918a30(this, 2): the
                           # area changes at once, no action, no walk-over, no position write (W+0x198 kept, C;
                           # 4U's areas have their own local frames, S: own points of every area lie around 0, 0, 0)
FLAG_WALKOVER = 8          # AR4U flags bit 3: 4U crosses by its walk-over (4U's half-way plane, entry = fly-in point)
# Gore Magala (uEm028, em097): its stage scripts run 3/0 after `05 00`; 3/0 (cat-3 table 0x7ad290 on W+0x1cb, num 0 ->
# 0x7a9d38(this, 0, 0)) ends by 0x94ef9c(this, 3, 1) (r2 0) or (this, 3, 16) (0x7a9ff8..0x7aa028: the next action),
# and slot 47 0x7bb010 stores 1 to W+0x1f0 for cat 3 num 1 / 16 (0x7bb114 -> 0x7bb21c -> 0x7bb244). So 3/0 leads into
# an arming flight (C; that 0x94ef9c queues the next action: S, it stores cat / num to W+0x1d0 / W+0x1d1).
CHAIN_ARM = {'em097': {(3, 0)}}
LEAPERS = ('uEm017', 'uEm019')   # Congalala, Rajang: leaps (passing: whether the leap repeats is not read, D1)


_FLIES = {}


def flies_in(em, stage, a, b, weak, transit=False, reason=None):
    """tools/flyin4u.flies_in with CHAIN_ARM's actions counted as arming (cached)"""
    key = (em, stage, a, b, weak, transit, reason)
    if key not in _FLIES: _FLIES[key] = _flies_in(*key)
    return _FLIES[key]


def _flies_in(em, stage, a, b, weak, transit, reason):
    import flyin4u
    arm = flyin4u.ARM.get(flyin4u.EM_CLASS.get(em), set()) | CHAIN_ARM.get(em, set())
    if not arm: return False
    res = set()
    for t in run_traces(em, stage, a, b, weak, 0, conds=True, transit=transit, reason=reason, acts=True):
        f = flyin4u._flies(t, arm, int(em[2:]))
        if f is not None: res.add(f)
    return True if res == {True} else None if True in res else False


def warps(em, stage, a, b, weak, R, transit=False):
    """1 when every 4U trace of the hop-state ends in `06 ff 00` and area a has no route whose head is b (0x9459c4
    finds none: W+0xb58 = 0 -> the instant change 0x941300, WAY_WARP)"""
    ts = run_traces(em, stage, a, b, weak, 0, transit=transit)
    return bool(ts) and all(t and t[-1] == ('route', 255) for t in ts) and \
        not any(r['head'] == b for r in R.get(a, []))


def kind9_into(em, stage, a, weak):
    """1 when every 4U one-hop move into area a (x -> a, not passing) flies in by the walk-over: a move that passes a
    then still holds target kind 9 (W+0x278), which 0x918a30 aims at the next hop's fly-in point (0x918c8c..0x918cb0)"""
    ins = [x for x, y in hops(em, stage) if y == a]
    return bool(ins) and all(flies_in(em, stage, x, a, weak) is True for x in ins)


def fly_in(em, stage, a, b, weak, P, gu=(), walk=(), transit=False, reason=None):
    """4U's fly-in of hop-state a -> b (tools/flyin4u.py): None when 4U does not fly it in over the walk-over (or not in
    every trace: a str then), a str why ours leaves it to GU (GU's move type gu (main, for a passing move also sub)
    does not fly: not MOVE_FREE; a or b in walk_areas; the fly-in own point past area b's list), else FlyIn (entry =
    the fly-in own point of area b, or b's origin when its table has none)"""
    import flyin4u
    f = flies_in(em, stage, a, b, weak, transit, reason)
    if f is False: return None
    if f is None: return 'some 4U traces fly in, some do not'
    if any(t not in MOVE_FREE for t in gu): return 'GU move type %s walks' % '/'.join(map(str, gu))
    if a in walk or b in walk: return 'walk_areas: GU walks'
    pt = flyin4u.point(em, stage, b, P)
    if pt is None: return 'fly-in point past the own points of area %d' % b
    return FlyIn(b, pt[0], pt[1])


def records(em_id, where, em, stage, notes, skip=()):
    """AR4U entries of 4U em on stage for GU em_id at `where`: [(em_id, where, a, b, state, flags, steps, cond, mask,
    exit, entry)] (normal / weakened / passing merged: state bit 0 normal, 1 weakened, 2 / 3 the same for a move that
    passes area a, module/area4u.c), every left-out hop-state named in notes"""
    P, R = own_points(em, stage), emd_routes(em, stage)
    merged, alt, gu, conds, unreach, nodig, here = {}, [], [], set(), [], [], []
    jumps = em in JUMP_STEP_SCRIPTS and (not em_id or any(t in JUMP_TYPES for t in gu_types(em_id)))
    digs = em in DIG_STEP_SCRIPTS and (not em_id or any(t in DIG_TYPES for t in gu_types(em_id)))   # em_id 0: points only
    hs = [((a, b, weak, tr), v) for tr in (0, 1) for (a, b, weak), v in hop_states(em, stage, bool(tr)).items()]
    types, walk, flys, nofly = (gu_types(em_id) if em_id else None), walk_areas(where), [], []
    ups, upped = (fly_up_hops(where) if em in FLY_UP_SCRIPTS and em_id else set()), []
    for (a, b, weak, tr), v in sorted(hs):
        name = '%d->%d %s%s' % (a, b, 'weak' if weak else 'normal', ' passing' if tr else '')
        if (a, b) in skip: continue
        up = not tr and (a, b) in ups       # WAY_FLY_UP: flown as 4U flies it after its walk (a passing move runs
                                            # only g1 s0 in 4U: its entries stay as they are)
        fly = None if up else fly_in(em, stage, a, b, weak, P, (types[weak], types[2 + weak]) if tr and types else
                                     (types[weak],) if types else (), walk, bool(tr))   # 4U's walk-over fly-in (flyin4u)
        if up:
            import flyin4u
            assert flies_up(em, stage, a, b, weak) and flies_in(em, stage, a, b, weak) is True, (
                em, stage, a, b, weak, 'fly_up_4u: 4U does not fly up and out here in every trace')
            assert types[weak] in (0, 1), (em_id, 'fly_up_4u: GU move type %d has no take-off' % types[weak])
            assert v is not None and all(ent is None and (t is None or (t[0] == KIND_ROUTE and t[4][0] == WAY_GU))
                                         for t, ent, _, _ in v), (em, stage, a, b, weak, v)
            pt = flyin4u.point(em, stage, b, P)
            assert pt is not None, (em, stage, b, 'fly-in point past the own points')
            v = [(t, FlyIn(b, pt[0], pt[1]), k, m) for t, _, k, m in v]
            upped.append(name)
        if isinstance(fly, str): nofly.append('%s (%s)' % (name, fly))
        if isinstance(fly, FlyIn):
            if v is None or all(t is None and ent is None for t, ent, _, _ in v):
                v = [(None, None, None, 0)]      # no 4U walk GU can follow: the fly-in entry only (GU's take-off)
            if any(ent or (t and t[4][0] != WAY_GU) for t, ent, _, _ in v):
                nofly.append('%s (a 4U route entry / dig / jump)' % name)
            else:
                flys.append(name)
                v = [(t, fly, k, m) for t, _, k, m in v]
        if v is None:
            alt.append(name)
            continue
        force = None
        if all(t is None and ent is None for t, ent, _, _ in v):
            ip = leave_here(em, stage, a, b, weak, bool(tr), P, R)     # in place / warp (round 2), else GU's way
            if isinstance(ip, str) or ip is None:
                gu.append(name + (' (%s)' % ip if ip else ''))
                continue
            force, ent0, why = ip
            v = [(None, ent0, None, 0)]
            here.append('%s (%s)' % (name, why))
        for t, ent, k, m in v:
            kind, ex, steps, (way, dpt) = (t[0], t[1], t[3], t[4]) if t else (0, None, 0, (WAY_GU, None))
            if way == WAY_JUMP_AT and not jumps:
                nodig.append(name + ' (jump)')
                way = WAY_GU
            if way not in (WAY_GU, WAY_JUMP_AT) and not digs:
                nodig.append(name)      # 4U digs, GU's species has no dig move type: GU's way
                way = WAY_GU
            if way in (WAY_DIG_AT, WAY_JUMP_AT) and ex is not None: ex = dpt
            if em in ENTRY_OWN_POINT_0: ent = (b, 0, NO_YAW)    # his arrival script's own point 0 (ENTRY_OWN_POINT_0)
            if isinstance(ent, FlyIn): way = WAY_FLY_IN
            if force is not None: way = force
            if up: way = WAY_FLY_UP
            exit_ = entry = (0.0, 0.0, 0.0)
            if ex is not None and ex >= len(P.get(a, [])):
                # a class script shared by several species (the Rath class's condition 9: Rathalos' area-6 point 7,
                # which Rathian's data lacks): a branch this species' data cannot take, left out
                assert k is not None, (em, stage, a, 'own point', ex, 'not in word 18')
                unreach.append('%s: point %d (condition %d)' % (name, ex, k))
                continue
            if ex is not None:
                exit_ = P[a][ex][:3]
            if ent and not isinstance(ent, FlyIn) and ent[1] >= len(P.get(b, [])):
                # the route's entry point past the next area's list (the Seltas Queen's stage-1 route 4 -> 2: point 9
                # of 9): 4U would read past the list there, GU's entry stays
                unreach.append('%s: entry point %d past the %d of area %d' % (name, ent[1], len(P.get(b, [])), b))
                ent = None
            if isinstance(ent, FlyIn):
                entry = ent.xyz
            elif ent:
                assert ent[0] == b, (em, stage, a, b, 'entry', ent)
                entry = P[b][ent[1]][:3]
            if k is not None: conds.add(k)
            flags = (kind if ex is not None else 0) | (FLAG_ENTRY if ent else 0)
            way, flags = in_place_way(way, flags, ex is None, isinstance(ent, FlyIn))
            yaw = ent[2] if ent and not isinstance(ent, FlyIn) else NO_YAW     # a route end's w10 (NO_YAW above)
            # own points walked before the route (walk_records): hop-states that walk different ones stay apart
            pre = (pre_points(em, stage, a, b, weak, NO_COND if k is None else k, m)
                   if flags & 3 == KIND_ROUTE and not tr else ())   # by the entry's condition (Nachtrag 5)
            if pre is None:                         # picked by a condition (AR4V, Nachtrag 6): apart from a passing
                v = pre_variants(em, stage, a, b, weak, NO_COND if k is None else k, m)    # move, which walks none
                pre = (-1, zlib.crc32(repr(v).encode())) if not isinstance(v, str) else ()   # a sortable mark
            pre = pre or ()
            key = (a, b, flags, steps, NO_COND if k is None else k, m, exit_, entry, way, yaw, pre)
            merged[key] = merged.get(key, 0) | (1 << (weak + 2 * tr))
    out = [(em_id, where, a, b, st, fl, steps, k, m, ex, en, way, yaw) for (a, b, fl, steps, k, m, ex, en, way, yaw, _),
           st in sorted(merged.items())]
    for i, r in enumerate(out):     # module/area4u.c find() takes the first entry that holds: conditions first
        assert r[7] != NO_COND or not any(q[2:4] == r[2:4] and q[4] & r[4] and q[7] != NO_COND for q in out[i + 1:]), (
            em, stage, r[2], r[3], 'an entry without a condition stands before a conditional one')
    n = lambda f: len({(r[2], r[3], w) for r in out if f(r) for w in range(4) if r[4] >> w & 1})
    notes.append('4U area moves of em%03x at %d from 4U %s stage %d: %d hop-states with a 4U walk before the leave, %d '
                 'with a 4U entry point, %d of them by class condition %s (op 0x6f); GU\'s own way (4U none): %s; two '
                 'or more 4U targets by another condition (left to GU): %s; branches to an own point the species\' '
                 'data lacks (left out): %s; 4U digs or jumps (dig_way): %d hop-states (dig at the start %d, dig at a step %d), GU\'s species '
                 'cannot (its way kept): %s; 4U flies in over the walk-over (WAY_FLY_IN, tools/flyin4u.py): %d '
                 'hop-states (%s); 4U flies in, left to GU: %s; leaves where it stands / warps (WAY_IN_PLACE / '
                 'WAY_WARP, round 2): %s' % (
                     em_id, where, em, stage, n(lambda r: r[5] & 3), n(lambda r: r[5] & FLAG_ENTRY),
                     n(lambda r: r[7] != NO_COND), sorted(conds) or 'none', ', '.join(gu) or 'none',
                     ', '.join(alt) or 'none', ', '.join(unreach) or 'none',
                     n(lambda r: r[11] in (WAY_DIG_START, WAY_DIG_AT, WAY_JUMP_AT)),
                     n(lambda r: r[11] == WAY_DIG_START), n(lambda r: r[11] == WAY_DIG_AT), ', '.join(nodig) or 'none',
                     len(flys), ', '.join(flys) or 'none', ', '.join(nofly) or 'none', ', '.join(here) or 'none'))
    if upped:
        notes.append('4U flies up after its walk, flown so in spite of walk_areas (WAY_FLY_UP, the map\'s fly_up_4u; '
                     'kind scripts in AR4K): %s' % ', '.join(upped))
    return out


def in_place_way(way, flags, no_exit, walkover):
    """(way, flags) as written: a fly-in with no 4U walk before it leaves where it stands (WAY_IN_PLACE); every
    WAY_IN_PLACE entry with a fly-in point crosses by 4U's walk-over (FLAG_WALKOVER)"""
    if way == WAY_FLY_IN and no_exit: way = WAY_IN_PLACE
    if way == WAY_IN_PLACE and walkover: flags |= FLAG_WALKOVER
    return way, flags


def leave_here(em, stage, a, b, weak, transit, P, R):
    """for a hop-state with no 4U walk target: (WAY_WARP, None, why) when 4U changes the area at once (warps), else
    (WAY_IN_PLACE, FlyIn, why) when 4U flies / leaps off where it stands by its walk-over (not passing: flies_in;
    passing: the class flies (not a leaper) and every hop into area a flies in, so target kind 9 is re-aimed at area
    b's fly-in point, kind9_into); a str why not built; None = nothing found (GU's own way)"""
    import flyin4u
    if warps(em, stage, a, b, weak, R, transit):
        return (WAY_WARP, None, 'no route to %d: instant change 0x941300' % b)
    cls = flyin4u.EM_CLASS.get(em)
    if transit:
        if not (flyin4u.ARM.get(cls) or CHAIN_ARM.get(em)): return None
        if cls in LEAPERS: return 'passing leap: whether 4U leaps again is not read'
        if not kind9_into(em, stage, a, weak): return 'passing: not every move into %d flies in' % a
        why = 'passing: keeps flying, kind 9 re-aimed (0x918c8c)'
    else:
        f = flies_in(em, stage, a, b, weak)
        if f is None: return 'some 4U traces fly off, some do not'
        if not f: return None
        why = 'takes off / leaps where it stands'
    pt = flyin4u.point(em, stage, b, P)
    if pt is None: return 'fly-in point past the own points of area %d' % b
    return (WAY_IN_PLACE, FlyIn(b, pt[0], pt[1]), why)


TAG_STOP = 'AR4S'
STOP = struct.Struct('<HBBHHB3xI')
assert STOP.size == 16
STOP_REASONS = (1, 3, 4)   # GU move reasons (+0x73f5) = 4U's W+0x1f3: 1 weakened, 3 / 4 hunger (stage_alias.c move_log)


def _by_kind(em, stage, kind, hl=None):
    """({(reason, cond k, mask): [start areas]}, [left to GU]): the moves of 4U em on stage whose start selector sets
    the destination by `03 kind Z` alone (op 03, 0x9361e4), per GU move reason and start area, from the start
    selector's traces (run from g0 s0, reason known): every trace that sets a destination sets it by that kind -> one
    entry; that kind in some traces only -> split by one class condition as the AR4U targets are (_split), else left to
    GU (named); hl: the hops when the emd has none (stage 13: st13_hops)"""
    first = {}
    for a, b in hops(em, stage) if hl is None else hl:
        first.setdefault(a, b)
    out, other = {}, []
    for reason in STOP_REASONS:
        for a, b in sorted(first.items()):
            ctx = dict(stage=stage, area=a, next=b, reason=reason, phase='start', posture=0)
            fs = []
            for t in _traces(em, ctx):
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


TAG_DEST = 'AR4R'
DEST_ANY = 0xf0          # a 4U destination Z at or above this is no area (253 = the class's sleep / eating area): GU's
DEST_REASONS = (1,)      # weakened only: run with reason 4 the selectors of most classes take their normal routing
                         # (`40 ELSE`: random neighbours, e.g. Great Jaggi stage 1 from 2 -> 3 / 8), so what GU's
                         # hunger moves (3 / 4) are in 4U's W+0x1f3 is not settled here (G): they keep GU's eating area


def dests(em, stage, notes=None):
    """[(reason, start areas, cond k, mask, Z)] (Nachtrag 5, 2026-12-16): the weakened / hunger moves whose 4U start
    selector names the destination area Z itself (`03 kind Z`, Z < DEST_ANY, the last op 03 of the trace: a later one
    replaces the first, 0x93623c / 0x936264 / 0x93629c write W+0x202 each time, C), where GU takes the map_info sleep /
    eating area. C (the script): Great Jaggi em015 stage 1, g0 s6 `40 CASE 1` -> `03 02 fd`, then g1 s33 `2a CASE 1`
    `07 CASE 2 / 3 / 8 / 9` -> `03 01 04`: weakened he goes to area 4, not to his sleep area 9; from 4 the `03 02 fd`
    stays (the sleep area, stopping at the first stay area on the way: AR4S). S: that the weakened move 0x93e0ac runs
    this selector (the same reading as stops() / directs()). Per GU move reason (DEST_REASONS) and start area (as
    _by_kind); traces that name different areas split by one class condition (_split), else left to GU (named). Only
    for a move that starts in that area (module/area4u.c area4u_direct_c: not for a move passing it)"""
    first = {}
    for a, b in hops(em, stage):
        first.setdefault(a, b)
    out, other = {}, []
    for reason in DEST_REASONS:
        for a, b in sorted(first.items()):
            ctx = dict(stage=stage, area=a, next=b, reason=reason, phase='start', posture=0)
            fs = []
            for t in _traces(em, ctx):
                ds = [e_ for e_ in t if e_[0] == 'dest']
                if not ds: continue
                z = ds[-1][2]
                c = {}
                for e_ in t:
                    if e_[0] == '?': c.setdefault(e_[1], set()).add(e_[2])
                fs.append((z if z is not None and z < DEST_ANY else None, c))
            zs = {z for z, _ in fs}
            if not fs or zs == {None}: continue
            if len(zs) == 1:
                z = zs.pop()
                if z != a: out.setdefault((reason, NO_COND, 0, z), []).append(a)
                continue
            sp = _split(fs)
            if sp is None:
                other.append('reason %d from %d (%s)' % (reason, a, sorted(zs, key=lambda x: -1 if x is None else x)))
                continue
            for z, k, m in sp:
                if z is not None and z != a: out.setdefault((reason, k, m, z), []).append(a)
    if notes is not None:
        notes.append('4U destinations of %s stage %d named by the start selector (AR4R): %s; by another condition '
                     '(left to GU): %s' % (em, stage, ', '.join(
                         'reason %d from %s -> %d%s' % (r, sorted(v), z, '' if k == NO_COND else
                                                        ' (condition %d mask %x)' % (k, m))
                         for (r, k, m, z), v in sorted(out.items())) or 'none', ', '.join(other) or 'none'))
    return [(r, sorted(v), k, m, z) for (r, k, m, z), v in sorted(out.items())]


def dest_section(recs):
    """the AR4R section bytes: as AR4S (stop_section), the u16 at 6 = the destination area Z (module/area4u.c
    area4u_direct_c)"""
    b = struct.pack('<I', len(recs))
    for em_id, where, reason, starts, k, m, z in recs:
        assert k not in (COND_FLOOR, COND_NEAR), (em_id, where, 'op 0x51 / 0x18 split: AR4U only (it reads the exit)')
        assert 0 < z < 16, (em_id, where, z)
        b += STOP.pack(em_id, where, reason, sum(1 << x for x in starts), z, k, m)
    return b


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
    walk, flys, nofly = walk_areas(where), [], []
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
                fly = fly_in(em, stage, a, z, weak, P, (sub if far else types[1 if weak else 0],), walk,
                             reason=reason)     # 4U flies in over the walk-over (flyin4u)
                if isinstance(fly, str): nofly.append('%d->%d reason %d (%s)' % (a, z, reason, fly))
                if isinstance(fly, FlyIn):
                    if v is None or all(t is None for t, _, _ in v): v = [(None, None, 0)]
                    if under or any(t and (t[2] or t[4][0] != WAY_GU) for t, _, _ in v):
                        nofly.append('%d->%d reason %d (a 4U route entry / dig / jump)' % (a, z, reason))
                        fly = None
                    else:
                        flys.append('%d->%d reason %d' % (a, z, reason))
                if v is None:
                    if far and sub not in MOVE_FREE: fine = False
                    gu.append('%d->%d reason %d: two or more 4U targets (GU\'s way)' % (a, z, reason))
                    continue
                for t, ck, cm in v:
                    ent = (z, 0, NO_YAW) if em in ENTRY_OWN_POINT_0 else (t[2] if t else None) or under
                    ex = t[1] if t else None
                    way = t[4][0] if t else WAY_GU
                    if isinstance(fly, FlyIn): ent, way = fly, WAY_FLY_IN
                    if way == WAY_JUMP_AT and not any(x in JUMP_TYPES for x in types): way = WAY_GU
                    if way in (WAY_DIG_START, WAY_DIG_AT) and not (em in DIG_STEP_SCRIPTS and
                                                                   any(x in DIG_TYPES for x in types)): way = WAY_GU
                    if way in (WAY_DIG_AT, WAY_JUMP_AT) and ex is not None: ex = t[4][1]
                    if ex is not None and ex >= len(P.get(a, [])): ex = None
                    if ent and not isinstance(ent, FlyIn) and ent[1] >= len(P.get(z, [])): ent = None
                    if far and sub not in MOVE_FREE and (ex is None or not ent): fine = False
                    if ex is None and not ent: continue
                    flags = (t[0] if ex is not None else 0) | (FLAG_ENTRY if ent else 0)
                    way, flags = in_place_way(way, flags, ex is None, isinstance(ent, FlyIn))
                    rs.append((em_id, where, a, z, st, flags, t[3] if t else 0, NO_COND if ck is None else ck, cm,
                               P[a][ex][:3] if ex is not None else (0.0, 0.0, 0.0),
                               ent.xyz if isinstance(ent, FlyIn) else P[z][ent[1]][:3] if ent else (0.0, 0.0, 0.0),
                               way, ent[2] if ent and not isinstance(ent, FlyIn) else NO_YAW))
            if fine:
                ok.append(a)
                recs += rs
            else:
                gu.append('from %d reason %d: GU\'s sub move type %d needs the map\'s points and 4U gives none for '
                          'a hop (GU passes the areas on the way)' % (a, reason, sub))
        if ok: dl.append((em_id, where, reason, ok, k, m))
    notes.append('4U direct moves of em%03x at %d from 4U %s stage %d: %s; AR4U entries %d; left to GU: %s; 4U flies '
                 'in over the walk-over (WAY_FLY_IN, tools/flyin4u.py; a start area left to GU drops its own): %s; 4U '
                 'flies in, left to GU: %s' % (
        em_id, where, em, stage, ', '.join('reason %d from %s' % (r, s_) for _, _, r, s_, _, _ in dl) or 'none',
        len(recs), '; '.join(gu) or 'none', ', '.join(flys) or 'none', ', '.join(nofly) or 'none'))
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


def _split_floor(by):
    """4U's `51` floor switch alone (2026-12-13, the Gypceros class in the Sunken Hollow's area 3: on floor 3, the
    ledge, no walk; else route 0): [(target on floor v, COND_FLOOR, 1 << v), (the other, NO_COND, 0)] in that order,
    or None when the two targets are not split exactly so"""
    if len(by) != 2 or not all('51' in c for cs in by.values() for c in cs):
        return None
    labels = lambda cs: {l for c in cs for l in c['51']}
    floor_t = [(t, labels(cs)) for t, cs in by.items() if labels(cs) != {'ELSE'}]
    else_t = [t for t, cs in by.items() if labels(cs) == {'ELSE'}]
    if len(floor_t) != 1 or len(else_t) != 1 or len(floor_t[0][1]) != 1 or \
            not next(iter(floor_t[0][1])).startswith('CASE'):
        return None
    fv = int(next(iter(floor_t[0][1])).split()[1])
    assert fv < 31, fv
    return [(floor_t[0][0], COND_FLOOR, 1 << fv), (else_t[0], None, 0)]


def section(recs):
    """the AR4U section bytes of records()"""
    b = struct.pack('<I', len(recs))
    for r in recs:
        em_id, where, a, b_, st, fl, steps, k, m, ex, en = r[:11]
        b += ENTRY.pack(em_id, where, a, b_, st, fl, steps, k, r[11] if len(r) > 11 else WAY_GU,
                        r[12] if len(r) > 12 else NO_YAW, m, *ex, *en)
    return b


# 4U's route steps (2026-12-08, route-steps-build.md in the side-session notes; C unless marked): a route walk goes
# step by step, not straight to step 0. Start (0x92ef9c, after op 06's 0x9459c4): the first step in list order
# (exit first) whose byte +0xa is not 1 ("never a start") and that the monster sees: GU-twin ray 0x2b9904 from its
# position to the step's own point, both raised 300 (0 in postures 1 / 2 / 5 / 6), kind 3 when byte +0xa is 2, else
# 2; no hit (or the same point) = start there; none: step 0. Each pass of a step's g2 script ends in 0x954058: pass
# counter W+0xb4d + 1, at 10 the step counts as reached; else reached when the ground-plane distance (y term 0.0) to
# the target is at most the step's radius (+4); reached: the next lower step whose tag (+0xb) is 0 or the reached
# step's tag (0x954198..0x95424c; none: the next lower one), at step 0 the route end 0x930264. Section AR4W carries,
# per AR4U entry that walks a route (flags exit kind 2, way not WAY_DIG_START: that one digs where it stands), every
# step of that route, exit first, and the index of the step that is the entry's exit (0, or for WAY_DIG_AT /
# WAY_JUMP_AT the step its dig / jump script starts at): u32 n, n x {u16 em_id, u8 where, u8 from, u8 to, u8 state,
# u8 cond, u8 count, u8 exit step, u8 way, u8 pre, u8 walk flags, u32 mask} (16 B, the AR4U entry's own values; count =
# route steps + pre, pre = own points walked before the route, the last pre steps, start flag PRE_POINT, walk_records;
# walk flags: WALK_PASSES_4U or 0) + count x {f32 x, y, z (own point), f32 radius, u8 start flag (+0xa), u8 tag (+0xb),
# 2 pad} (20 B). module/area4u.c area4u_follow.
TAG_WALK = 'AR4W'
WALK_HEAD = struct.Struct('<HBBBBBBBBBBI')     # byte 10 = pre-points (round 2, W5): the last n steps of the record;
                                               # byte 11 = walk flags (was a pad byte, 0 in every record before)
# Walk flag WALK_PASSES_4U (2026-12-15, Oroshi Kirin 0.7.2; side-session study-kirin-bush.md; C unless marked): 4U
# gives a route step up after 10 passes of its step script whatever the progress (0x954058: W+0xb4d + 1, `cmp r0, #10`
# / `bhs 0x954198`; the count is cleared at the next step, 0x9541ac); a pass of the stage-13 step scripts (group 18:
# s3 = (`1d 00 0e` else 2/43) then 2/42, s0..s2 / s4 then 2/41) ends at the run's passed-target test 0x92dd04: the
# distance the run had to its target at its start, less the frame steps W+0x3a0 (= position - last position,
# 0x90eb4c) along its heading. module/area4u.c counts such passes on a record with this flag (area4u_follow,
# PASSES_4U there) instead of its "no progress for STEP_STALL frames" give-up. Set by records13 for the ems in
# PASSES_4U_EMS only (Oroshi Kirin first: the bush of area 3 is out of reach of his body, 47 s there in the 12-15
# test); the other stage-13 records and every other map keep 0 (byte-identical sections).
WALK_PASSES_4U = 1
PASSES_4U_EMS = {0x10b}
WALK_STEP = struct.Struct('<4fBBBx')          # byte 18: STEP_KIND1's script (0 = GU's kind 1)
WALK_HEAD_FIELDS = 12
assert WALK_HEAD.size == 16 and WALK_STEP.size == 20


def route_step_flags(em, stage):
    """{area: [[(start flag +0xa, tag +0xb) per step] per route]} in emd_routes' order (emd word 19, the same walk)"""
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
            sp, fl = struct.unpack_from('<I', d, rp + 12 * i + 4)[0], []
            while struct.unpack_from('<H', d, sp)[0] != 0xffff:
                fl.append((d[sp + 10], d[sp + 11]))
                sp += 12
            rs.append(fl)
        out[area] = rs
        p += 8
    return out


def way_step(em, r, weak):
    """the index of the step dig_way's point belongs to (WAY_JUMP_AT / WAY_DIG_AT: the step after the highest jump /
    dig script), else None; the same rule as dig_way, asserted against it"""
    way, pt = dig_way(em, r, weak)
    if way not in (WAY_DIG_AT, WAY_JUMP_AT): return None
    jump = [i for i, g in enumerate(r['g2']) if g in JUMP_STEP_SCRIPTS.get(em, ())]
    if way == WAY_JUMP_AT:
        k = max(jump) + 1
    else:
        k = max(i for i, g in enumerate(r['g2']) if g in DIG_STEP_SCRIPTS.get(em, ((), ()))[weak]) + 1
    assert r['steps'][k][0] == pt, (em, r, weak, k, pt)
    return k


# Own points before the route (2026-12-08, round 2, checklist W5; C unless marked): a start selector may walk the
# monster to its own point(s) first (`01 00 05 08 n`, then walk actions toward it) and only then set the route (op 06:
# 0x9411a8 loads the step script and starts it, 0x941278 / 0x941294, so the route walk follows the point walk; S that
# the g0 think does not run again until the route ends). pre_points gives those own points, in walk order, when every
# start trace of the hop-state walks the same ones (a point counts as walked when an action follows it before the next
# target op; a point overwritten at once is not walked, S); AR4W then carries them as its LAST steps (start flag
# PRE_POINT, radius 0 = no 4U radius: 4U's walk actions end by their own passed-target test 0x92dd04, not read), the
# first to walk at the highest index, and head byte 10 = their count; the route's own steps keep indices 0..n-1.
PRE_POINT = 3


def _holds(t, k, m):
    """False when start trace t takes a branch of the entry's own condition (k, mask m) that the entry does not hold
    (op 0x6f class condition k: its CASE v needs mask bit v; COND_HP: `35 IF` needs bit 1, ELSE bit 0); True for every
    other trace (no condition, a trace that does not test it, or a floor / near condition: not filtered)"""
    if k == NO_COND or k in (COND_FLOOR, COND_NEAR): return True
    key = '35' if k == COND_HP else '6f:%02x' % k
    for e in t:
        if e[0] != '?' or e[1] != key: continue
        if k == COND_HP:
            if not m >> (1 if e[2] == 'IF' else 0) & 1: return False
        elif e[2].startswith('CASE') and not m >> int(e[2].split()[1]) & 1:
            return False
    return True


def pre_points(em, stage, a, b, weak, k=NO_COND, m=0):
    """the own points 4U em walks to before its route on hop a -> b (normal / weakened), in walk order, or None when the
    start traces disagree (a condition or chance picks them: left out, named). k / m: the AR4U entry's own condition
    (Nachtrag 5): only the traces that take its branch count (_holds; C: Berserk Tetsucabra's 3 -> 2 / 3 -> 8 under
    `35`, whose points differ by HP alone, so each COND_HP entry has one list); a filter that leaves no trace counts
    every trace, as before"""
    res, every = set(), set()
    for t in _start_traces(em, stage, a, b, weak):
        p = _pre_of(t)
        every.add(p)
        if _holds(t, k, m): res.add(p)
    res = res or every
    return next(iter(res)) if len(res) == 1 else None


def _start_traces(em, stage, a, b, weak):
    """the start traces 4U runs for hop a -> b (normal / weakened). A trace that takes the ELSE of `05 00` is left out
    (Nachtrag 6, 2026-12-16; C, tools/flyin4u.py: 4U's op 0x05 handler 0x94fcdc has no skip, the ELSE is only GU's
    length table's block reading); before, such a trace made the Ash Kecha Wacha's 2 <-> 5 on stage 3 look as if a
    condition picked its own point (point 6 / 15 inside the `05 00` body in every trace 4U runs)"""
    ctx = dict(stage=stage, area=a, next=b, reason=1 if weak else 0, phase='start', posture=0)
    return [t for t in _traces(em, ctx) if not any(e[0] == '?' and e[1] == '05' and e[2] != 'IF' for e in t)]


def _pre_of(t):
    """the own points start trace t walks before its route: a point counts when an action follows it"""
    ev = [e for e in t if e[0] in ('point', 'route', 'act')]
    rts = [i for i, e in enumerate(ev) if e[0] == 'route']
    last = rts[-1] if rts else len(ev)
    return tuple(e[1] for i, e in enumerate(ev[:last]) if e[0] == 'point' and i + 1 < len(ev) and ev[i + 1][0] == 'act')


# Own points picked by a condition (Nachtrag 6, 2026-12-16; the user: build them as in 4U; C unless marked). Where the
# start traces of a hop-state walk different own points before the route (pre_points None), 4U's start selector picks
# them by conditions it tests when the move starts, on the machine that controls the monster (4U's interpreter
# 0x94f488 runs behind 0x935900, W+0x1d9 == 1; GU's 0x82f80 behind 0x82538, enemy+0x7420). pre_variants() finds the
# conditions that decide (the fewest keys such that any two traces with different points take different branches of
# a kept key) and gives one alternative per trace: its literals on those keys and its points. Section AR4V (module/
# area4u.c step_walk_set) carries them per AR4W record, whose pre steps then hold the union of the alternatives'
# points. Literals (each answered from GU's own fields when the move starts, as the existing AR4U conditions are):
#   V_CLASS  op 0x6f k: class condition k (GU 0x81ff8, as AR4U's cond), mask bit v = value v allowed;
#   V_HP     op 0x35: HP at or below the weakened threshold (GU 0x817a4, COND_HP), bit 1 = IF, bit 0 = ELSE;
#   V_FLOOR  op 0x51: the floor id (GU enemy+0x1065, COND_FLOOR), mask bit v;
#   V_NEAR   op `16 00 s` (4U 0x9505e8 -> 0x92b50c(this, args, 22, mode 5, s); GU's twin 0x8e144 mode 5 at 0x8e358):
#            the 3D distance from the monster (W+0x198 / GU rec+0x40) to target slot s (W+0x218 + 16 s / GU
#            [+0x1428]+0x1d0 + 16 s); CASE v holds when 100 * v >= that distance (0x92bbf8 scales mode 5's case by 100,
#            0x92bd14 compares); slot s holds the own point the trace's last `01 00 05 08 n` set (the literal carries
#            that point); bit 1 = the case holds, bit 0 = not (only a block with one CASE value: asserted);
#   V_FACE   op `1d 00 s m` (4U 0x950958, GU 0x86ccc): |u16(atan2(dx, dz) * 65536 / 2pi + 0.5 - yaw)| folded to
#            0..32768 at most m << 8 -> the IF body runs (4U 0x950a24..0x950a34, GU 0x86da4..0x86dd8; GU's scale literal
#            0x86e44 = 10430.378 = 65536 / 2pi), dx / dz from the monster to slot s; bit 1 = IF, bit 0 = ELSE.
# A hop-state whose deciding keys include another op (0x4a chance, 0x75, 0x1c, 0x46 ...) is not built and named.
TAG_PRE = 'AR4V'
V_CLASS, V_HP, V_FLOOR, V_NEAR, V_FACE = 1, 2, 3, 4, 5
PRE_HEAD = struct.Struct('<H6BI3fB3x')         # em, where, from, to, state, cond, way, mask, exit xyz, alternatives
PRE_ALT = struct.Struct('<BB6B')               # literals, points, the points' AR4W step indices in walk order
PRE_LIT = struct.Struct('<BBBxI3f')            # kind, a (k / case value / m), b, mask, point xyz (V_NEAR / V_FACE)
PRE_MAX = 6
PRE_LIST = 16                                  # own points before the route a step walk holds (module/area4u.c)
assert PRE_HEAD.size == 28 and PRE_ALT.size == 8 and PRE_LIT.size == 20


def _cond_events(t):
    """{key: (label, the block's case values when the label is not a CASE, the own point target slot 0 held then)}"""
    out, last, prev = {}, None, None
    for e in t:
        if e[0] == 'point': last = e[1]
        elif e[0] == '?':
            out[e[1]] = (e[2], frozenset(), last)
            prev = e[1]
        elif e[0] == '?ne' and e[1] == prev:
            out[prev] = (out[prev][0], e[2], out[prev][2])
    return out


def _evaluable(key):
    return key.startswith('6f:') or key in ('35', '51') or key == '16:00' or (key.startswith('1d:00') and len(key) == 7)


def _conflict(c1, c2, ks):
    return any(k in c2 and c1[k][0] != c2[k][0] for k in ks if k in c1)


def pre_variants(em, stage, a, b, weak, k=NO_COND, m=0):
    """[(literals, points)] for a hop-state whose start traces walk different own points (see above), or a string
    naming why it cannot be built. literals: ((kind, a, b, mask, own point or None), ...)"""
    ts = [t for t in _start_traces(em, stage, a, b, weak)]
    held = [t for t in ts if _holds(t, k, m)] or ts
    rows = {}
    for t in held:
        ce = _cond_events(t)
        rows.setdefault((tuple(sorted(ce.items())), _pre_of(t)), (ce, _pre_of(t)))
    rows = list(rows.values())
    keys = sorted({x for c, _ in rows for x in c})
    ok = lambda ks: all(p1 == p2 or _conflict(c1, c2, ks) for i, (c1, p1) in enumerate(rows) for c2, p2 in rows[i + 1:])
    if not ok(set(keys)): return 'traces with different points take the same branches'
    ks = set(keys)
    for x in sorted(keys, key=lambda x: (_evaluable(x), x)):      # drop the keys GU cannot answer first
        if ok(ks - {x}): ks.discard(x)
    if not all(_evaluable(x) for x in ks): return 'decided by %s' % ', '.join(sorted(x for x in ks if not _evaluable(x)))
    vals = {}
    for c, _ in rows:
        for x, (l, ne, _) in c.items():
            vals.setdefault(x, set()).update(ne | ({int(l.split()[1])} if l.startswith('CASE') else set()))
    alts = []
    for c, pts in rows:
        lits = []
        for x in sorted(ks & set(c)):
            l, ne, pt = c[x]
            if x.startswith('6f:') or x == '51':
                mask = 1 << int(l.split()[1]) if l.startswith('CASE') else ~sum(1 << v for v in vals[x] if v < 32) & 0xffffffff
                lits.append((V_CLASS if x != '51' else V_FLOOR, int(x[3:], 16) if x != '51' else 0, 0, mask, None))
            elif x == '35':
                lits.append((V_HP, 0, 0, 2 if l == 'IF' else 1, None))
            else:
                assert pt is not None, (em, stage, a, b, x, 'no own point in target slot 0')
                if x == '16:00':
                    assert len(vals[x]) == 1, (em, stage, a, b, x, vals[x], 'one CASE value only')
                    lits.append((V_NEAR, next(iter(vals[x])), 0, 2 if l.startswith('CASE') else 1, pt))
                else:
                    lits.append((V_FACE, int(x[5:7], 16), 0, 2 if l == 'IF' else 1, pt))
        if (tuple(lits), pts) not in alts: alts.append((tuple(lits), pts))
    for i, (l1, p1) in enumerate(alts):                 # alternatives with other points exclude each other (asserted)
        for l2, p2 in alts[i + 1:]:
            if p1 != p2:
                assert any(x[0] == y[0] and x[1] == y[1] and x[4] == y[4] and not x[3] & y[3] for x in l1 for y in l2), (
                    em, stage, a, b, l1, l2)
    return alts


def walk_records(em, stage, recs, notes, variants=None):
    """AR4W records for the AR4U entries recs (records() + direct_records() of 4U em on stage): [(head tuple, [step
    tuples])]; an entry whose route cannot be told apart from another of the area (same length, exit and entry, other
    steps) is left out and named in notes; own points 4U walks before the route (pre_points) are appended; with a list
    variants, the hop-states whose points a condition picks get them too and their AR4V records go to that list"""
    P, R, F = own_points(em, stage), emd_routes(em, stage), route_step_flags(em, stage)
    out, odd, pres, nopre, vpres = [], [], [], [], []
    for rec in recs:
        em_id, where, a, b, st, fl, count, k, m, ex, en = rec[:11]
        way = rec[11] if len(rec) > 11 else WAY_GU
        if fl & 3 != KIND_ROUTE or way == WAY_DIG_START: continue
        weaks = {w for w in (0, 1) if st & ((1 << w) | (4 << w))} | ({0} if st & STATE_HUNGER else set())
        found = []
        for i, r in enumerate(R.get(a, [])):
            if len(r['steps']) != count or not (r['head'] == b or r['head'] >= 250): continue
            if fl & FLAG_ENTRY and r['head'] == b and em not in ENTRY_OWN_POINT_0 and \
                    (r['entry'] >= len(P.get(b, [])) or tuple(P[b][r['entry']][:3]) != tuple(en)):
                continue
            if way in (WAY_DIG_AT, WAY_JUMP_AT):
                es = {way_step(em, r, w) for w in weaks}
                if len(es) != 1 or None in es: continue
                e = es.pop()
            else:
                e = 0
            if r['steps'][e][0] >= len(P.get(a, [])) or tuple(P[a][r['steps'][e][0]][:3]) != tuple(ex): continue
            k1 = STEP_KIND1.get(em, {})
            steps = [(P[a][pt][:3], rad) + F[a][i][j] + ((k1[r['g2'][j]],) if r['g2'][j] in k1 else ())
                     for j, (pt, rad) in enumerate(r['steps']) if pt < len(P.get(a, []))]
            if len(steps) != count: continue        # a step past the area's own points: 4U would read past its list
            found.append((e, tuple(steps)))
        if len(set(found)) != 1:
            odd.append('%d->%d state %x: %d routes' % (a, b, st, len(set(found))))
            continue
        e, steps = found[0]
        pre, own = (), {w for w in (0, 1) if st & (1 << w)}   # a passing / hunger move runs no start selector here
        var = None
        if own and not st & STATE_HUNGER:
            ps = {pre_points(em, stage, a, b, w, k, m) for w in own}
            if None in ps and variants is not None:     # picked by a condition: AR4V (pre_variants, Nachtrag 6)
                vs = {repr(pre_variants(em, stage, a, b, w, k, m)) for w in own}
                var = pre_variants(em, stage, a, b, min(own), k, m)
                why = 'normal and weakened differ' if len(vs) != 1 else var if isinstance(var, str) else \
                    'merged with a passing move' if st & 12 else 'more than %d points' % PRE_MAX if any(
                        len(p) > PRE_MAX for _, p in var) else 'point past the list' if any(
                        n >= len(P.get(a, [])) for _, p in var for n in p) else None
                if why:
                    nopre.append('%d->%d state %x (%s)' % (a, b, st, why))
                    var = None
                else:
                    pre = tuple(dict.fromkeys(n for _, p in var for n in p))   # their union, first seen first
                    vpres.append('%d->%d state %x: %s' % (a, b, st, '; '.join('%s -> %s' % (
                        ' and '.join(_lit_text(x) for x in l) or 'else', list(p)) for l, p in var)))
                    ps = set()
            if not ps:
                pass
            elif len(ps) != 1 or None in ps:
                nopre.append('%d->%d state %x (%s)' % (a, b, st, 'a condition or chance picks the point' if None in ps
                                                       else 'normal and weakened differ'))
            else:
                pre = ps.pop()
                if pre and st & 12:                  # records() keeps them apart; asserted here
                    nopre.append('%d->%d state %x: merged with a passing move' % (a, b, st))
                    pre = ()
                if any(n >= len(P.get(a, [])) for n in pre):
                    nopre.append('%d->%d state %x: point past the list' % (a, b, st))
                    pre = ()
        if pre and not var:
            pres.append('%d->%d state %x: own point(s) %s' % (a, b, st, list(pre)))
        n0 = len(steps)
        assert len(pre) <= PRE_LIST, (em, stage, a, b, pre, 'module/area4u.c PRE_LIST')
        steps = list(steps) + [(P[a][n][:3], 0.0, PRE_POINT, 0) for n in reversed(pre)]
        out.append(((em_id, where, a, b, st, k, len(steps), e, way, len(pre), m), steps))
        if var:                                     # AR4V: the alternatives as step indices of this record
            at = {n: n0 + len(pre) - 1 - i for i, n in enumerate(pre)}
            variants.append(((em_id, where, a, b, st, k, way, m, tuple(steps[e][0])),
                             [(l, [at[n] for n in p], [P[a][x[4]][:3] if x[4] is not None else (0.0, 0.0, 0.0)
                                                       for x in l]) for l, p in var]))
    notes.append('4U route steps of %s stage %d: %d AR4W records (walks step by step from 4U\'s start step); left out '
                 '(route not told apart): %s; own points walked before the route (AR4W pre-points, W5): %s; own '
                 'points picked by a condition (AR4V, Nachtrag 6): %s; not built '
                 '(the start traces walk different points, or the entry is merged with a passing move): %s' % (
                     em, stage, len(out), ', '.join(odd) or 'none', '; '.join(pres) or 'none',
                     ' | '.join(vpres) or 'none', ', '.join(nopre) or 'none'))
    return out


def _lit_text(x):
    kind, a, _, mask, pt = x
    if kind == V_CLASS: return 'class condition %d in %s' % (a, _bits(mask))
    if kind == V_FLOOR: return 'floor in %s' % _bits(mask)
    if kind == V_HP: return 'HP low' if mask == 2 else 'HP not low'
    if kind == V_NEAR: return '%s %d of own point %d' % ('within' if mask == 2 else 'farther than', 100 * a, pt)
    return '%sfacing own point %d (%d)' % ('' if mask == 2 else 'not ', pt, a << 8)


def _bits(mask):
    return '{%s}' % ', '.join(str(v) for v in range(32) if mask >> v & 1) if mask < 1 << 16 else \
        'not {%s}' % ', '.join(str(v) for v in range(32) if not mask >> v & 1)


# 4U's own points by number for a port's 4U scripts in GU's language (Nachtrag 6, 2026-12-16; module/area4u.c
# area4u_point, C): `01 00 05 08 n` -> `01 00 05 08 (n | 0x80)` (tools/ai4u.py arrival_g20), answered from section
# OP4U: u32 n, n x {u16 em_id, u8 where, u8 area, u8 count, 3 pad} + count x {f32 x, y, z, radius} (emd word 18 and its
# extras, routes4u.emd_points: 4U's point n = list position n). Written for the data entries in OWN_POINTS only.
TAG_OWN = 'OP4U'
OWN_POINTS = set()                             # filled below the ports' list (OWN_POINTS_FOR)
OWN_HEAD = struct.Struct('<HBBB3x')
OWN_MAX = 0x7f
OWN_READ = 24             # points per area written: the list, then 4U's reads past it (routes4u.emd_points_4u)


def own_point_records(em_id, where, e4, stage):
    """[(head, [(x, y, z, r)])] of 4U em e4's own points on stage (GU area numbers of `where`)"""
    g = gu_area(where)
    out = []
    for a, pts in sorted(routes4u.emd_points_4u(e4, stage, OWN_READ).items()):
        assert len(pts) <= OWN_MAX, (e4, stage, a, len(pts))
        out.append(((em_id, where, g(a), len(pts)), pts))
    return out


def own_point_records13(em_id, where):
    """the same on the Everwood (4U stage 13): 0x689f7c reads stage 13's points from the fixed table (its `ldreq` of
    0x68a068's word, not the class's emd, C) = ST13_POINTS after the stage-13 initializer (st13_memory), by the
    piece each GU area of the map holds (st13_chain); read on past a list as 4U reads it; radius RADIUS_NONE (4U
    reads the position only, C)"""
    m = st13_memory()
    u = lambda f, a: struct.unpack_from(f, m, a - 0x100000)
    lists, p = {}, ST13_POINTS
    while m[p - 0x100000] != 0xff:
        pc, n, _, pp = u('<BBHI', p)
        lists[pc] = (pp, n)
        p += 16
    _, pieces, _ = st13_chain(where)
    out = []
    for a, pc in sorted(pieces.items()):
        if pc not in lists: continue
        pp, n = lists[pc]
        pts = [u('<3f', pp + 12 * i) + (routes4u.RADIUS_NONE,) for i in range(max(n, OWN_READ))]
        out.append(((em_id, where, a, len(pts)), pts))
    return out


def own_point_section(recs):
    b = struct.pack('<I', len(recs))
    for head, pts in recs:
        b += OWN_HEAD.pack(*head) + b''.join(struct.pack('<4f', *p) for p in pts)
    return b


def pre_section(variants):
    """the AR4V section bytes of walk_records()' variants"""
    b = struct.pack('<I', len(variants))
    for (em_id, where, a, bb, st, k, way, m, ex), alts in variants:
        b += PRE_HEAD.pack(em_id, where, a, bb, st, k, way, m, *ex, len(alts))
        for lits, idx, xyz in alts:
            b += PRE_ALT.pack(len(lits), len(idx), *(list(idx) + [0] * (PRE_MAX - len(idx))))
            for (kind, x, y, mask, _), p in zip(lits, xyz):
                b += PRE_LIT.pack(kind, x, y, mask, *p)
    return b


def walk_section(walks):
    """the AR4W section bytes of walk_records()"""
    b = struct.pack('<I', len(walks))
    for head, steps in walks:
        if len(head) == WALK_HEAD_FIELDS - 1:      # no walk flags given: 0 (every record but records13's)
            head = head[:10] + (0,) + head[10:]
        b += WALK_HEAD.pack(*head)
        for st in steps:
            b += WALK_STEP.pack(*st[0], *st[1:4], st[4] if len(st) > 4 else 0)
    return b


# The Everwood, 4U stage 13 (2026-12-15; side-session studies study-kirin-areamove.md and
# study-white-monoblos-areamove.md; C unless marked). 4U never reads the emd for stage 13's points and routes: they
# are global tables keyed by the PIECE an area of the quest's chain is built from (maps/4u/everwood/tools/
# build_everwood.py CHAINS: chain area k = GU area k of the map's folder, piece = entry[1]):
#   - routes: op 06's lookup 0x68ef40 `cmp stage, #13` -> the table 0x1004b88 (literal 0x68eff4): per piece 8 B {u8
#     piece, s8 count, u16, u32 routes}, routes 12 B as the emd's word 19 (emd_routes); in every piece route 0 has head
#     251 and entry 7 (the walk to the piece's "bush"), route 1 head 251 entry 255 (one step to own point 1);
#   - own points: 0x689f7c `cmp stage, #13` -> 0x1004b78 -> the list 0x1004c38 (16 B per piece {u8 piece, u8 n, u16,
#     u32 points}); the points live in BSS and are written by the static initializer 0xd3dcbc..0xd3ef08 (a leaf with
#     constants only): it is run here (unicorn, as tools/dt_map.py runs GU code), its numbers stay in gen/;
#   - op 06 n (0x9459c4): 254 = route 0, 253 = route 1 (`addeq r0, r0, #12`), 255 = the route whose head is the next
#     area (none on 13: every head is 250..252), else route n;
#   - the route's step scripts come from group 18 on stage 13 (0x941260), not group 2; the leave traces do not follow
#     them: em102's g18 s3 (route 1's step) calls g1 s62, his burrowing (st13_digs, Nachtrag 14, C);
#   - route end 0x930264, stage-13 branch 0x9302fc: head 251 is a cross-area route here (on the other stages an in-area
#     walk): entry byte != 255 -> own point (entry) of the next area's piece, yaw W+0x1ac = u16 [0xffec04 + 2 *
#     piece]; entry 255 -> own point v of the next area, v = the quest record's monster entry (+0xD0 + 7 * slot) byte
#     [area + 1] (0x94c65c, 1..3 kept, else 0), yaw u16 [0xffec1e + 8 * piece + 2 * v]; then the area change 0x918a30;
#   - hops: the chain's straight line (0x68cbc4 -> 0x1004b5c rows = |a - b|), one hop per move (op 03 kind 2 stops after
#     the first hop: 0x92b22c returns 1 on stage 13, so every area is a stay area, routes_everwood.py).
# Pieces 1 / 5 / 9 / 10 share one point buffer the initializer never writes (all zero, S: no writer found): a
# route there starts and ends at the area's centre (0, 0, 0), as 4U's data says.
STAGE13 = 13
ST13_MAPS = {35: 'everwood', 36: 'everwood_kirin', 37: 'everwood_wmonoblos'}   # map folder -> package (chain_4u)
ST13_ROUTES, ST13_POINTS = 0x1004b88, 0x1004c38
ST13_INIT = (0xd3dcbc, 0xd3f000)
ST13_YAW7, ST13_YAWV = 0xffec04, 0xffec1e
ST13_SKIP = 0x5bfabc       # the one call out of the initializer (an exit-time registration, S): returned at once
ST13_REC_SLOT = 0          # the quest record's monster entry of the chain's boss (+0xD0 entry 0, C for m01021)
ST13_WHOLE_AREA = 10000.0  # an exit step radius this large covers the whole area (records13: GU's arrival instead)
WAY_WALK = 8               # module/area4u.c: 4U walks out (no dig): a dig move type of GU's species turns into its walk
                           # type 2 (GU's walk-out 0x8f460 asks only kinds 1 / 10 of the area_act_tbl record)
_ST13 = {}
ST13_STEP_GROUP = 18       # 0x941260: a stage-13 route step's script group
ST13_DIG_ACTS = {(6, 0), (6, 17)}   # Monoblos class uEm101: the burrowing (lie down burrowed: posture 4 at its end)


def st13_digs(em, n):
    """True when em's stage-13 step script g18 s<n> (with the group-1 scripts it calls) starts a burrowing action"""
    G = emc.parse(routes4u.emc_of(em))[1]
    seen, todo = set(), [(ST13_STEP_GROUP, n)]
    while todo:
        g, k = todo.pop()
        if (g, k) in seen or k >= len(G[g]): continue
        seen.add((g, k))
        for t in routes4u.tokens(G[g][k]):
            if t[0] == 0x00 and len(t[2]) == 2 and (t[2][0], t[2][1]) in ST13_DIG_ACTS: return True
            if t[0] == 0x14 and len(t[2]) == 1: todo.append((1, t[2][0]))
    return False


def _mem4u():
    if 'mem' not in _ST13:
        with open(os.path.join(paths.DUMP_4U, 'exefs_v11', 'mem.bin'), 'rb') as f: _ST13['mem'] = f.read()
    return _ST13['mem']


def st13_memory():
    """4U's memory after the stage-13 static initializer has run (bytes from 0x100000), cached"""
    if 'run' in _ST13: return _ST13['run']
    from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_HOOK_CODE
    from unicorn import arm_const as A
    m = _mem4u()
    base, size, stack, stop = 0x100000, 0x1100000, 0x2000000, 0x3000000
    uc = Uc(UC_ARCH_ARM, UC_MODE_ARM)
    uc.mem_map(base, size)
    uc.mem_write(base, m)
    uc.mem_map(stack, 0x100000)
    uc.mem_map(stop, 0x10000)
    uc.reg_write(A.UC_ARM_REG_C1_C0_2, uc.reg_read(A.UC_ARM_REG_C1_C0_2) | (0xf << 20))   # VFP on
    uc.reg_write(A.UC_ARM_REG_FPEXC, 0x40000000)
    uc.reg_write(A.UC_ARM_REG_SP, stack + 0x80000)
    uc.reg_write(A.UC_ARM_REG_LR, stop)
    out = []

    def hook(u, addr, n, _):
        if addr == ST13_SKIP:
            u.reg_write(A.UC_ARM_REG_PC, u.reg_read(A.UC_ARM_REG_LR))
        elif not ST13_INIT[0] <= addr < ST13_INIT[1] and addr != stop:
            out.append(addr)
            u.emu_stop()
    uc.hook_add(UC_HOOK_CODE, hook)
    uc.emu_start(ST13_INIT[0], stop, count=200000)
    assert not out and uc.reg_read(A.UC_ARM_REG_PC) == stop, ('stage-13 initializer left its code', out)
    _ST13['run'] = bytes(uc.mem_read(base, size))
    return _ST13['run']


def st13_tables():
    """({piece: [(x, y, z)]}, {piece: [route]}) of 4U stage 13 (the tables above; route as emd_routes' dict + 'flags'
    = [(start flag +0xa, tag +0xb)] per step)"""
    if 'tab' in _ST13: return _ST13['tab']
    m = st13_memory()
    u = lambda f, a: struct.unpack_from(f, m, a - 0x100000)
    pts, routes = {}, {}
    p = ST13_POINTS
    while m[p - 0x100000] != 0xff:
        pc, n, _, pp = u('<BBHI', p)
        pts[pc] = [u('<3f', pp + 12 * i) for i in range(n)]
        p += 16
    p = ST13_ROUTES
    while m[p - 0x100000] != 0xff:
        pc, cnt, _, rp = u('<BbHI', p)
        rs = []
        for i in range(cnt):
            r = rp + 12 * i
            sp = u('<I', r + 4)[0]
            w8, w10 = u('<HH', r + 8)
            steps, g18, fl = [], [], []
            while u('<H', sp)[0] != 0xffff:
                pt, _, rad = u('<HHf', sp)
                steps.append((pt, rad))
                g18.append(m[sp + 8 - 0x100000])
                fl.append((m[sp + 10 - 0x100000], m[sp + 11 - 0x100000]))
                sp += 12
            rs.append(dict(head=m[r - 0x100000], next=w8 >> 8, entry=w8 & 0xff, yaw=w10, steps=steps, g2=g18,
                           flags=fl))
        routes[pc] = rs
        p += 8
    _ST13['tab'] = (pts, routes)
    return _ST13['tab']


def st13_chain(where):
    """(4U quest, {GU area: piece}) of the Everwood map package at folder `where` (its chain_4u, else m01001)"""
    sys.path.insert(0, os.path.join(paths.map_dir('everwood'), 'tools'))
    import build_everwood
    q = paths.package_toml(ST13_MAPS[where]).get('chain_4u', 1001)
    return q, {a: e[1] for a, e in build_everwood.chain_areas(q) if a}, build_everwood.CHAIN_REC[q]


def st13_hops(pieces):
    areas = sorted(pieces)
    return [(a, b) for a in areas for b in areas if abs(a - b) == 1]


def records13(em_id, where, em, notes):
    """(AR4U entries, AR4W records, AR4S stops) of 4U em on the Everwood map at folder `where` (stage 13, above): per
    hop and state the target every 4U trace ends in (no target and a take-off: WAY_IN_PLACE; a route: its step 0 =
    exit, the route-end rule's entry and yaw, its steps for AR4W); a hop-state whose traces disagree is left to GU"""
    q, pieces, rec = st13_chain(where)
    P, R = st13_tables()
    mem = st13_memory()
    u16 = lambda a: struct.unpack_from('<H', mem, a - 0x100000)[0]
    types = gu_types(em_id)
    digs = any(t in DIG_TYPES for t in types)
    out, walks, left, done = [], [], [], []
    for a, b in st13_hops(pieces):
        for weak in (0, 1):
            for tr in (0, 1):
                name = '%d->%d %s%s' % (a, b, 'weak' if weak else 'normal', ' passing' if tr else '')
                ts = run_traces(em, STAGE13, a, b, weak, 0, conds=True, transit=bool(tr), acts=True)
                ends = {tuple(e for e in t if e[0] in ('point', 'route'))[-1:] for t in ts}
                if len(ends) != 1:
                    left.append('%s (%d different targets)' % (name, len(ends)))
                    continue
                end = next(iter(ends))
                if not end:     # no walk target: leaves where it stands (a take-off in every trace, else GU's)
                    if not all(any(e[0] == 'act' and e[1] == 3 for e in t) for t in ts):
                        left.append('%s (no target, no take-off)' % name)
                        continue
                    out.append((em_id, where, a, b, (1 << weak) << 2 * tr, 0, 0, NO_COND, 0, (0.0, 0.0, 0.0),
                                (0.0, 0.0, 0.0), WAY_IN_PLACE, NO_YAW))
                    done.append(name + ' (takes off where it stands)')
                    continue
                k, n = end[0]
                assert k == 'route' and n in (253, 254), (em, name, end, 'stage 13: only routes 0 / 1 are built')
                assert not any(e[0] == 'point' for t in ts for e in t), (em, name, 'an own point before the route')
                assert not any(e[0] == 'act' and e[1] == 6 for t in ts for e in t), (em, name, 'a dig action')
                r = R[pieces[a]][0 if n == 254 else 1]
                assert r['head'] == 251 and r['steps'], (em, name, r)
                pa, pb = P[pieces[a]], P[pieces[b]]
                if r['entry'] != 255:
                    ent, yaw = r['entry'], u16(ST13_YAW7 + 2 * pieces[b])
                else:
                    v = _mem4u()[rec + 0xD0 + 7 * ST13_REC_SLOT + b + 1 - 0x100000]
                    v = v if 1 <= v <= 3 else 0
                    ent, yaw = v, u16(ST13_YAWV + 8 * pieces[b] + 2 * v)
                assert ent < len(pb) and all(s < len(pa) for s, _ in r['steps']), (em, name, 'point past the list')
                # Nachtrag 14 (2026-12-16, the user in 4U: "he digs in like Monoblos", C): the step's script is group
                # 18's (0x941260); a dig species' g18 s<step> calls its burrowing (em102 g18 s3 = `14 3e` = g1 s62:
                # 6/17 or 6/0, nothing when already burrowed), so with the one step reached where he stands (radius
                # 20000) 4U digs in there and changes area burrowed: GU's type 9 from where he stands (WAY_DIG_START,
                # normal Monoblos' way), arriving burrowed at own point v (g20 s0 surfacing, AATO kind 5)
                way = (WAY_DIG_START if st13_digs(em, r['g2'][0]) else WAY_WALK) if digs else WAY_GU
                st = (1 << weak) << 2 * tr
                out.append((em_id, where, a, b, st, KIND_ROUTE | FLAG_ENTRY, len(r['steps']), NO_COND, 0,
                            tuple(pa[r['steps'][0][0]]), tuple(pb[ent]), way, yaw))
                # an exit step whose 4U radius covers the whole area (White Monoblos' route 1: one step, radius
                # 20000, C) counts as reached in 4U once his walk action's pass ends (S, study-white-monoblos-areamove:
                # 4U counts passes, GU has none); module/area4u.c would take it as reached at once (he would leave
                # where he stands), so such a step gets radius 0: GU's own follower walks to it (own point 1) and
                # arrives with GU's radius (S: the closest GU has to "one walk toward the point, then the change")
                steps = [(tuple(pa[s]), 0.0 if j == 0 and rad >= ST13_WHOLE_AREA else rad) + r['flags'][j]
                         for j, (s, rad) in enumerate(r['steps'])]
                wf = WALK_PASSES_4U if em_id in PASSES_4U_EMS else 0
                walks.append(((em_id, where, a, b, st, NO_COND, len(r['steps']), 0, way, 0, wf, 0), steps))
                done.append('%s (route %d, %d steps, entry point %d, yaw %d%s)' % (
                    name, 254 - n, len(r['steps']), ent, yaw, ', exit radius %g -> GU\'s arrival' % r['steps'][0][1]
                    if steps[0][1] != r['steps'][0][1] else ''))
    # the same entry for several states: merged as records() does (state bits or'ed)
    merged, wm = {}, {}
    for e in out:
        key = e[:4] + e[5:]
        merged[key] = merged.get(key, 0) | e[4]
    recs = [k[:4] + (st,) + k[4:] for k, st in sorted(merged.items())]
    for h, s in walks:
        key = (h[:4] + h[5:], tuple(s))
        wm[key] = wm.get(key, 0) | h[4]
    wr = [(k[0][:4] + (st,) + k[0][4:], list(k[1])) for k, st in sorted(wm.items())]
    cuts, other = _by_kind(em, STAGE13, 2, st13_hops(pieces))
    stay = sorted(pieces)
    stops_ = [(em_id, where, r_, sorted(v), k_, m_, stay) for (r_, k_, m_), v in sorted(cuts.items())]
    notes.append('4U area moves of em%03x at %d (Everwood, 4U %s stage 13, quest m%05d, pieces %s): built %s; left to '
                 'GU: %s; GU move types %s%s; moves that stop after one hop (op 03 kind 2, every area a stay area): %s; '
                 'kind 2 by another condition (left to GU): %s' % (
                     em_id, where, em, q, pieces, ', '.join(done) or 'none', ', '.join(left) or 'none', types,
                     ' (a dig type: digs where it stands if its step script burrows (WAY_DIG_START), else walks out '
                     '(WAY_WALK))' if digs else '', _fmt(cuts), ', '.join(other) or 'none'))
    return recs, wr, stops_


# Who carries which moves (data entry -> [(GU em ID, where, 4U em, 4U stage)]): each port its own on every map its
# quests use (the area-move audit's 61 combinations, C by its quest list), the GU monsters on a map alias that map's
# package ([monsters_4u]: their 4U class). where = the alias's folder (31 Sunken Hollow, 30 Heaven's Mount, 32 the night
# Dunes: its quests since 2026-12-08, maps/4u/dunes_night) or GU's
# stage number of a native map (routes_native.MAPS: 4U 1 -> 11, 3 -> 13, 4 -> 14, 15 -> 12, 17 -> 5).
SH, HM, DN = 31, 30, 32
PORTS = {
    'red_khezu': [(0x103, SH, 'em037', 2), (0x103, 14, 'em037', 4)],
    'purple_gypceros': [(0x109, SH, 'em010', 2), (0x109, 13, 'em010', 3)],
    'pink_rathian': [(0x101, SH, 'em003', 2), (0x101, HM, 'em003', 5), (0x101, 5, 'em003', 17),
                     (0x101, DN, 'em003', 18)],
    'emerald_congalala': [(0x115, SH, 'em018', 2), (0x115, 11, 'em018', 1)],
    'desert_seltas': [(0x14c, SH, 'em094', 2), (0x14c, 5, 'em094', 17), (0x14c, 11, 'em094', 1),
                      (0x14c, DN, 'em094', 18)],
    'desert_seltas_queen': [(0x145, 5, 'em095', 17), (0x145, 11, 'em095', 1), (0x145, DN, 'em095', 18)],
    'apex_tigrex': [(0x320, SH, 'em121', 2)],
    'berserk_tetsucabra': [(0x142, SH, 'em091', 2), (0x142, 12, 'em091', 15)],
    'stygian_zinogre': [(0x139, HM, 'em049', 5), (0x139, 12, 'em049', 15), (0x139, 14, 'em049', 4)],
    'azure_rathalos': [(0x102, HM, 'em004', 5), (0x102, 12, 'em004', 15)],
    'apex_zinogre': [(0x339, HM, 'em114', 5)],
    'tigerstripe_zamtrios': [(0x143, 5, 'em092', 17), (0x143, DN, 'em092', 18)],   # DN: 11370's intruder (Nachtrag 5)
    'monoblos': [(0x107, 5, 'em101', 17), (0x107, DN, 'em101', 18)],
    'black_diablos': [(0x207, 5, 'em100', 17), (0x207, DN, 'em100', 18)],
    'shrouded_nerscylla': [(0x146, 5, 'em096', 17), (0x146, DN, 'em096', 18)],
    'apex_seregios': [(0x34d, 5, 'em122', 17), (0x34d, 35, 'em122', 13)],   # 35: the Everwood (m01001)
    'apex_diablos': [(0x307, 5, 'em119', 17), (0x307, DN, 'em119', 18)],
    'black_gravios': [(0x105, 12, 'em041', 15), (0x105, 13, 'em041', 3)],
    'blue_yian_kut_ku': [(0x108, 11, 'em008', 1)],
    'apex_rajang': [(0x317, 11, 'em112', 1)],
    'apex_gravios': [(0x305, 13, 'em115', 3)],
    'apex_deviljho': [(0x32b, 13, 'em113', 3)],
    'tidal_najarala': [(0x144, 14, 'em093', 4)],
    'ash_kecha_wacha': [(0x141, 11, 'em090', 1), (0x141, 13, 'em090', 3)],
    'plum_daimyo_hermitaur': [(0x113, 5, 'em108', 17)],
    'brute_tigrex': [(0x120, HM, 'em012', 5), (0x120, 12, 'em012', 15), (0x120, 13, 'em012', 3),
                     (0x120, 5, 'em012', 17), (0x120, DN, 'em012', 18)],   # DN: Black Diablos' 11378 (guest)
    # Great Jaggi (em 0x5d, 2026-12-15): his 4U stages 1 / 17 (his quests 235 / 10136 / 10452 Steppe, 745 Dunes) and 2
    # (Sunken Hollow: his 4U intruder quests 210 / 211 / 304, not built yet; the map's moves ready for them)
    'great_jaggi': [(0x5d, 11, 'em015', 1), (0x5d, SH, 'em015', 2), (0x5d, 5, 'em015', 17)],
    # the Everwood maps (stage 13, records13; 2026-12-15): Oroshi Kirin on m36 (m01010), White Monoblos on m37 (m01021)
    'oroshi_kirin': [(0x10b, 36, 'em035', STAGE13)],
    'white_monoblos': [(0x507, 37, 'em102', STAGE13)],
}
# The Battlequarters (4U m19 as alias folder 28 of GU's Fortress) with its fourth area (maps/4u/battlequarters/
# package.toml [stage_area3]; always built since 2026-12-15, before the build switch BQ_AREA3): the monsters of its
# quests move between its arena and that area (4U stage 19 areas 3 <-> 2). The MAP's data file carries the moves of
# the GU monsters ([stage_area3.monsters_4u]) AND of the ports of its quests ([stage_area3.port_routes]: the ports'
# own packages stay as they are).
BQ = 28
# The frenzy package's own moves (2026-12-18, community report: the frenzied Tigrex of the Steppe's frenzy quests 642 /
# 644 / 10793 climbs the wall in area 7 and never leaves). Its Tigrex is GU's em032 with GU's map-11 area files, so a
# weakened 7 -> 4 walks to GU's leave point #0 on the upper ledge (633, 3054, 2565), ~1250 above the floor, and GU's
# kind lookup 0xb4e58 swaps the walk for the vine-up kind 18 (0xb50d4, C), which fails; 4U em011 on stage 1 walks to
# its own point 3 on the lower floor at the 4 exit and flies (the maintainer's choice: 4U's route). Only the move
# sections (not places(): no 4U patrol / spots / route walks), and only for a monster with a frenzy state: the where
# byte carries WHERE_FRENZY (module/area4u.c where_ok), so GU's own Tigrex quests on the Steppe keep GU's moves.
FRENZY_MOVES = {'frenzy': [(0x20, 11, 'em011', 1)]}
WHERE_FRENZY = 0x80
MAP_ALIASES = {'sunken_hollow': (SH, 2), 'heavens_mount': (HM, 5), 'dunes_night': (DN, 18),
               'battlequarters': (BQ, 19)}
MOVE_TAGS = (TAG_KIND, TAG_WALK, TAG_STOP, TAG_DIRECT, TAG_DEST, TAG_PRE, TAG_OWN, TAG)
# the data entries whose 4U arrival scripts name own points (`01 00 05 08 n`, tools/ai4u.py arrival_g20; Nachtrag 6)
# ON THE 4U STAGES OF THEIR DATA ENTRY (ai4u.check_own_points asserts it). Not Shrouded Nerscylla (PR 89 Nachtrag 10,
# C): 4U em027_cmd em-96 g20 s0 = `88 14 2c`, and g1 s44 names own points only in its stage-2 / stage-3 cases (Sunken
# Hollow, Primal Forest); its stage-17 / 18 cases (her Dunes, the stages of her entry) are `14 15` (-> g1 s21) alone
OWN_POINTS_FOR = {'black_gravios', 'stygian_zinogre', 'apex_zinogre', 'apex_gravios',
                  'apex_seregios', 'oroshi_kirin', 'plum_daimyo_hermitaur', 'purple_gypceros'}
OWN_POINTS.update(OWN_POINTS_FOR)


def gu_area(where):
    """f(4U area) -> the GU area of it on map `where`. The same number everywhere but on an alias whose package
    names its areas' 4U areas ([stage_area3] areas_4u, alias area -> 4U area: the Battlequarters, whose 4U areas 2 and
    3 are the alias's 3 and 2). THE one place the 4U numbers of such a map turn into the alias's: write_for() below
    (AR4U / AR4K / AR4W / AR4S / AR4D), spots4u.records (SP4U) and the map's route tool go through it; everything
    before it (the 4U data, the scripts, the traces) is in 4U's numbers. 255 (none) and unlisted areas stay."""
    for name, (w, _) in MAP_ALIASES.items():
        am = paths.package_toml(name).get('stage_area3', {}).get('areas_4u') if w == where else None
        if am:
            assert sorted(am) == list(range(len(am))), (name, am)
            inv = {a4: a for a, a4 in enumerate(am)}
            return lambda a: inv.get(a, a)
    return lambda a: a


def places(name):
    """[(GU em ID, where, 4U em, 4U stage)] the data entry `name` carries"""
    if name in MAP_ALIASES:
        where, stage = MAP_ALIASES[name]
        t = paths.package_toml(name)
        m4 = dict(t.get('monsters_4u', {}))
        a3 = t.get('stage_area3', {})
        m4.update(a3.get('monsters_4u', {}))
        m4.update({em: p['monster_4u'] for em, p in a3.get('port_routes', {}).items()})
        return [(int(gu[2:5]) | int(gu[6:8]) << 8, where, e4, stage) for gu, e4 in sorted(m4.items())]
    return PORTS.get(name, [])


def write_for(name):
    """gen AR4U.sec of data entry `name` (portdata.pack calls it first); None when it carries none"""
    import portdata
    pl = places(name) or FRENZY_MOVES.get(name, [])
    if not pl:                             # none (a map without its switch): no section file of an earlier build stays
        for tag in MOVE_TAGS:
            stale = os.path.join(portdata.sec_dir(name), tag + '.sec')
            if os.path.exists(stale): os.remove(stale)
        return None
    notes, recs, cuts, dl, walks, kinds, zs, pvs = [], [], [], [], [], [], [], []
    for em_id, where, e4, stage in pl:
        if stage == STAGE13:                    # the Everwood: global piece tables, not the emd (records13)
            r, w, c = records13(em_id, where, e4, notes)
            recs += r
            walks += w
            cuts += c
            continue
        g = gu_area(where)
        if any(g(a) != a for a in range(16)):   # an alias with its own numbers: every record is built in 4U's and
            n0 = len(notes)                     # turned here, once (a point's position is its own area's, unchanged)
            r0 = records(em_id, where, e4, stage, notes)
            k0 = kind_records(em_id, where, e4, stage, r0)
            c0 = stops(e4, stage, notes)
            r, d = direct_records(em_id, where, e4, stage, gu_types(em_id), notes)
            v0 = []
            w0 = walk_records(e4, stage, r0 + r, notes, v0)
            assert not k0, (name, e4, 'fly-up kind records on a renumbered alias: not turned')
            turn = lambda x: x[:2] + (g(x[2]), g(x[3])) + x[4:]
            recs += [turn(x) for x in r0 + r]
            dl += [x[:3] + (sorted(g(a) for a in x[3]),) + x[4:] for x in d]
            walks += [(turn(h), s) for h, s in w0]
            pvs += [(turn(h), alts) for h, alts in v0]
            cuts += [(em_id, where, rs, sorted(g(a) for a in st), k, m, sorted(g(a) for a in sy))
                     for rs, st, k, m, sy in c0]
            zs += [(em_id, where, rs, sorted(g(a) for a in st), k, m, g(z)) for rs, st, k, m, z in dests(e4, stage, notes)]
            notes[n0:] = ['%s [4U area numbers; the alias\'s: %s]' % (
                n, ', '.join('4U %d = %d' % (a, g(a)) for a in range(16) if g(a) != a)) for n in notes[n0:]]
            continue
        r0 = records(em_id, where, e4, stage, notes)
        recs += r0
        kinds += kind_records(em_id, where, e4, stage, r0)  # AR4K: the kind scripts of the WAY_FLY_UP moves
        cuts += [(em_id, where) + c for c in stops(e4, stage, notes)]
        zs += [(em_id, where) + z for z in dests(e4, stage, notes)]      # AR4R (Nachtrag 5)
        r, d = direct_records(em_id, where, e4, stage, gu_types(em_id), notes)
        recs += r
        dl += d
        walks += walk_records(e4, stage, r0 + r, notes, pvs)    # AR4W: 4U's route steps of those entries (+ AR4V)
    if name in FRENZY_MOVES:               # every record's byte 2 is its where
        fz = lambda x: x[:1] + (x[1] | WHERE_FRENZY,) + x[2:]
        recs, kinds, cuts, zs, dl = ([fz(x) for x in xs] for xs in (recs, kinds, cuts, zs, dl))
        walks, pvs = ([(fz(h), s) for h, s in xs] for xs in (walks, pvs))
    for n in notes: print(n)
    sec = portdata.Section(TAG_OWN)        # only the entries whose 4U scripts name own points (OWN_POINTS)
    ops = [r for em_id, where, e4, stage in pl if name in OWN_POINTS
           for r in (own_point_records13(em_id, where) if stage == STAGE13 else
                     own_point_records(em_id, where, e4, stage))]
    sec.raw(own_point_section(ops))
    stale = os.path.join(portdata.sec_dir(name), TAG_OWN + '.sec')
    if ops: portdata.write_section(name, sec)
    elif os.path.exists(stale): os.remove(stale)
    sec = portdata.Section(TAG_PRE)        # only an entry with such a move carries it (the others' files unchanged)
    sec.raw(pre_section(pvs))
    stale = os.path.join(portdata.sec_dir(name), TAG_PRE + '.sec')
    if pvs: portdata.write_section(name, sec)
    elif os.path.exists(stale): os.remove(stale)
    sec = portdata.Section(TAG_KIND)       # only an entry with such a move carries it (the others' files unchanged)
    sec.raw(kind_section(kinds))
    stale = os.path.join(portdata.sec_dir(name), TAG_KIND + '.sec')
    if kinds: portdata.write_section(name, sec)
    elif os.path.exists(stale): os.remove(stale)
    sec = portdata.Section(TAG_WALK)
    sec.raw(walk_section(walks))
    portdata.write_section(name, sec)
    sec = portdata.Section(TAG_STOP)
    sec.raw(stop_section(cuts))
    portdata.write_section(name, sec)
    sec = portdata.Section(TAG_DIRECT)
    sec.raw(direct_section(dl))
    portdata.write_section(name, sec)
    sec = portdata.Section(TAG_DEST)       # only an entry with such a move carries it (the others' files unchanged)
    sec.raw(dest_section(zs))
    stale = os.path.join(portdata.sec_dir(name), TAG_DEST + '.sec')
    if zs: portdata.write_section(name, sec)
    elif os.path.exists(stale): os.remove(stale)
    sec = portdata.Section(TAG)
    sec.raw(section(recs))
    return portdata.write_section(name, sec)


if __name__ == '__main__':
    em, stage = sys.argv[1], int(sys.argv[2])
    for (a, b, weak), v in sorted(hop_states(em, stage).items()):
        print('%2d -> %2d %-6s %s' % (a, b, 'weak' if weak else 'normal', v))
