"""route4u.py : 4U's route walk inside an area, EMC op `06 a b`, for the walks the ports' built tables keep (PR 89
Nachtrag 10, 2026-12-16; the user's rule: everything as in 4U, never leave out a 4U move). C unless marked;
side-session notes nachtrag10-progress.md.

  route4u.py [NAME | all]      readable table of a data entry's walks, then check() (exit 1 on a problem)

4U's side (MH4U v1.1, read in the 4U code): op 06 a b (0x9411a8) saves the caller's script (W+0xb50 / b51 / b54 = the
bytes after the op), takes route a of the area (emd word 19, tools/leave4u.py emd_routes: head byte, 12-B steps {u16
own point (word 18), pad, f32 radius, u8 step script (+8), pad, u8 start flag (+0xa), u8 tag (+0xb)}) through
setTarget kind 8 (0x916bcc -> 0x9459c4, start step 0x92ef9c) and runs the step's group-2 script (0x93d584(this, 2, step
+8); 18 on stage 13). Each pass of that script ends at 0x954058: 10 passes or the ground-plane distance within the
step's radius = reached, then the next lower step of its tag (0x954198..0x95424c), at step 0 the route end 0x930264:
for an in-area head (250 / 252 / 254) setTarget(6, 254) and back to the caller after the `06` (0x918454 -> 0x918500).
Another head changes the area: those walks are the area moves of tools/leave4u.py (AR4U / AR4W, module/area4u.c), not
this file's.

GU's side: op 0x06 is GU's no-op (0x8470c); module/route4u.c runs 4U's walk for the records of section RT4U only, at
the caller script that holds the `06` (WALKS below: the entry, its 4U stage, the GU stage number its table's op-0x2a
case uses there, the caller scripts). The records come from the BUILT table: every `06 a b` of a caller script, reduced
to the place's stage, inside an op-0x07 area case; each must be an in-area route of 4U's emd (asserted: a leave route
here would be a move nobody walks), b = 0, not stage 13, and every step script it names must be in the built table's
group 2 as 4U's own (the same tokens; a native may carry the port's own action number).

Section RT4U: u32 n, n x {u16 em ID, u8 where (leave4u.places), u8 GU area (0xff = the place mark), u8 route a, u8 head,
u8 steps, u8 caller group, u8 caller script, 3 pad} + steps x {f32 x, y, z (own point), f32 radius, u8 start flag, u8
tag, u8 step script, u8 own point} (12 B + 20 B each). The mark makes every `06` of that entry and place that has no
record a logged miss in the core (never a silent GU no-op).
"""
import os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import paths                                              # noqa: E402
sys.path.insert(0, paths.GU_PY)
import emc, leave4u, routes4u                             # noqa: E402

TAG = 'RT4U'
HEAD = struct.Struct('<HBBBBBBB3x')
STEP = struct.Struct('<4fBBBB')
MARK = 0xff
OP_ROUTE, OP_AREA, OP_STAGE = 0x06, 0x07, 0x2a
IN_AREA = (252, 254)               # in-area heads (0x930264: 250 / 252 / 254; 250's step 0 takes a class radius,
                                   # 0x954174, not built: asserted absent)
G_STEP = 2                         # 4U's step-script group off stage 13 (0x941268)
MAX_STEPS = 16                     # module/route4u.c MAX_STEPS
# entry -> ({4U stage: GU stage number of its table's op-0x2a cases there}, [caller (group, script)]): the walks built
WALKS = {
    # Apex Deviljho's arrival from area 4 into 3 on the Primal Forest (4U stage 3): 4U em113 g20 s0 `06 03 00`, route 3
    # = own point 12, radius 600, step script g2 s4 (2/35, weakened 2/34 else 2/33), then `88` (build_apex_arc.py)
    'apex_deviljho': ({3: 13}, [(20, 0)]),
    # Monoblos' think on the Dunes (4U stages 17 / 18 = GU 5 / 248): 4U em101 g0 s1, weakened in area 5 `06 01 00`
    # (prog 0 in all his quests, spots4u.used_prog), then `6b`, 1/7; in area 7 under `41 00 14` route 2 (17) / 3 (18),
    # then 1/25 (monsters/4u/monoblos/tools/build_em007_01_arc.py g0s1_4u)
    'monoblos': ({17: 5, 18: 248}, [(0, 1)]),
    # Nachtrag 11 (2026-12-16; C, the audit of every built table's `06` reached from g0 s0 / group 2+ / the area
    # kinds): the in-area walks of group-1 scripts the built tables keep as 4U's.
    # Pink Rathian / Azure Rathalos: g1 s14 (4U em003 / em004 g1 s14, reached by g0 s25 here), the Rath class's
    # walk to an own point by condition 9 and the area (step scripts g2 s1); stage map = ai_em001_01.py STAGES, 4U
    # stage 18 (Dunes night) = GU 248 as Monoblos'
    'pink_rathian': ({2: 254, 5: 182, 17: 5, 18: 248}, [(1, 14)]),
    'azure_rathalos': ({5: 182, 15: 12}, [(1, 14)]),
    # Ash Kecha Wacha: g1 s70 (reached here by his area kinds), its in-area routes by area and condition (step
    # scripts g2 s2 / s3 / s5 / s6); stage map = build_em065_01_quest.py STAGE_GU
    'ash_kecha_wacha': ({1: 11, 3: 13}, [(1, 70)]),
    # Great Jaggi: g1 s14 and g1 s41 (reached here), their in-area routes by area; stage map = build_em093_arc.py
    # STAGE_CASE (4U 13 = GU 250 is no place of his: no stage-13 walk)
    'great_jaggi': ({1: 11, 2: 254, 17: 5}, [(1, 14), (1, 41)]),
    # Stygian Zinogre (PR 89 update, 2026-12-16): his 4U patrol g0 s2 (4U em048 for em 49), weakened `35`: own point
    # 10..13, `06 n 00`, then 1/14 (monsters/4u/stygian_zinogre/tools/build_em057_01_arc.py g0s2_4u); stage map = its
    # STAGES (4U 4 / 5 / 15 = GU 14 / 182 / 12)
    'stygian_zinogre': ({4: 14, 5: 182, 15: 12}, [(0, 2)]),
}
# entry -> 4U stages of WALKS whose callers hold no `06` of a 4U route there (the place keeps its mark only: a `06`
# there would be a logged miss in the core)
NO_WALK = {'pink_rathian': {5}, 'azure_rathalos': {5}}


def _arms(toks, lens, ctx, out):
    """(area, `06` token) of every route op in toks, area = the enclosing op-0x07 case (None outside)"""
    import ai4u
    i = 0
    while i < len(toks):
        t = toks[i]
        if t[0] == OP_ROUTE: out.append((ctx, t))
        if len(t) >= 2 and ai4u.is_block(t[0], lens) and t[1] == 0x00:
            al, j = ai4u.arms(toks, i, lens)
            for key, a, b in al:
                _arms(toks[a:b], lens, key if t[0] == OP_AREA and isinstance(key, int) else ctx, out)
            i = j + 1
            continue
        i += 1
    return out


def built_groups(em_id):
    import actions
    return emc.parse(actions.table(em_id))[1]


def _same_script(a, b, lens):
    """4U's step script a and the built b: the same tokens, a native (`00 c n`) may carry another number"""
    ta, tb = emc.tokens(a, lens), emc.tokens(b, lens)
    return len(ta) == len(tb) and all(x == y or (x[0] == 0 and y[0] == 0 and len(x) == len(y) == 3 and x[1] == y[1])
                                      for x, y in zip(ta, tb))


def place_walks(name, em_id, where, e4, stage, notes):
    """[(head fields, steps)] of one place: the mark first, then one record per (area, route, caller)"""
    stages, callers = WALKS[name]
    assert stage != leave4u.STAGE13, (name, 'a stage-13 walk: its step scripts are group 18 (0x941268), not built')
    L, g = routes4u.lens(), built_groups(em_id)
    v4 = emc.parse(routes4u.emc_of(e4))[1]
    R, F, P = leave4u.emd_routes(e4, stage), leave4u.route_step_flags(e4, stage), leave4u.own_points(e4, stage)
    ga = leave4u.gu_area(where)
    out, seen = [((em_id, where, MARK, 0, 0, 0, 0, 0), [])], set()
    for grp, scr in callers:
        view = emc.em_only(g[grp][scr], stages[stage], L, OP_STAGE)
        for area, t in _arms(emc.tokens(view, L), L, None, []):
            a, b = t[1], t[2]
            assert area is not None, (name, stage, grp, scr, t.hex(), '`06` outside an area case')
            assert b == 0, (name, stage, t.hex(), 'W+0xb4e set: not ported')
            if a >= len(R.get(area, [])):
                # 4U's emd has no route a in this area: 0x9459c4 finds none, 0x9411a8 -> 0x9412e8 warps only while an
                # area move is set (W+0x201 != 255), else the caller goes on (C; that no area move is set during these
                # in-area thinks: S) = GU's no-op 0x8470c; the core logs it as a marked miss (no record), never silent
                notes.append('%s 4U stage %d area %d: g%d s%d `06 %02x 00` names no route of 4U\'s emd (the area has '
                             '%d): 4U goes on (0x9412e8), as GU\'s no-op' % (name, stage, area, grp, scr, a,
                                                                           len(R.get(area, []))))
                continue
            r = R[area][a]
            assert r['head'] in IN_AREA, (name, stage, area, a, r['head'], 'not an in-area route: an area move')
            assert len(r['steps']) <= MAX_STEPS
            steps = []
            for k, ((pt, rad), g2, (start, tag)) in enumerate(zip(r['steps'], r['g2'], F[area][a])):
                u4 = emc.em_only(v4[G_STEP][g2], int(e4[2:]), L)
                assert g2 < len(g[G_STEP]) and _same_script(u4, g[G_STEP][g2], L), (
                    name, stage, area, a, k, 'step script g2 s%d is not 4U\'s in the built table' % g2)
                steps.append(tuple(P[area][pt]) + (rad, start, tag, g2, pt))
            key = (area, a, grp, scr)
            if key in seen: continue
            seen.add(key)
            out.append(((em_id, where, ga(area), a, r['head'], len(steps), grp, scr), steps))
            notes.append('%s 4U stage %d area %d: g%d s%d `06 %02x 00` -> route %d, head %d, %d steps, step scripts %s'
                         % (name, stage, area, grp, scr, a, a, r['head'], len(steps), [s[6] for s in steps]))
    assert len(out) > 1 or stage in NO_WALK.get(name, ()), (name, stage, 'no walk found: the caller has no `06` any more')
    return out


def records(name, notes=None):
    if name not in WALKS: return []
    notes = [] if notes is None else notes
    out = []
    for em_id, where, e4, stage in leave4u.places(name):
        if stage in WALKS[name][0]: out += place_walks(name, em_id, where, e4, stage, notes)
    return out


def section(name):
    """bytes of section RT4U of data entry `name`; b'' when it carries none"""
    recs = records(name)
    if not recs: return b''
    b = struct.pack('<I', len(recs))
    for h, steps in recs:
        b += HEAD.pack(*h)
        for s in steps: b += STEP.pack(*s)
    return b


def write_for(name):
    """gen RT4U.sec of data entry `name` (portdata.pack); an entry without walks carries none"""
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
    """problems: an entry of WALKS with no place of its stages; the records' asserts (place_walks) raise"""
    bad = []
    for name in names:
        if name in WALKS and not any(st in WALKS[name][0] for _, _, _, st in leave4u.places(name)):
            bad.append('%s: no place on the stages of WALKS' % name)
        records(name)
    return bad


def table(name):
    notes = []
    recs = records(name, notes)
    if not recs: return
    print('== %s' % name)
    for h, steps in recs:
        if h[2] == MARK:
            print('  em %x at %d: mark' % (h[0], h[1]))
            continue
        print('  em %x at %d area %d route %d head %d from g%d s%d' % (h[0], h[1], h[2], h[3], h[4], h[6], h[7]))
        for x, y, z, r, start, tag, g2, p in steps:
            print('      own point %2d (%9.1f %9.1f %9.1f) r %6.1f  start flag %d tag %d  step script g2 s%d' % (
                p, x, y, z, r, start, tag, g2))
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
