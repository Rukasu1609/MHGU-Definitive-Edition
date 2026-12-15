"""routes_everwood.py : the area data of the GU monster files the Everwood quest's boss reads (package.toml [routes]
/ [port_routes]), rebuilt for the built chain (build_everwood.BUILD_QUEST) as Heaven's Mount's (tools/routes_hm.py
writers = monsters/4u/desert_seltas/tools/routes_seltas.py), shipped in map_com m35.arc at alloc.route_path.

  routes_everwood.py          dry run: build every copy in memory, run the checks, print the report (writes nothing)

4U's stage-13 area behaviour of Seregios / Apex Seregios (4U em088 / em122, class uEm088; all C unless marked):
  - areas: the chain's areas 1..4 (4U's runtime hop table for stage 13, 0x68cbc4 -> 0x1004b5c: rows 1..5 =
    |a - b|, a straight line; no per-stage hop rows in either em's emd, word 14 has no stage-13 entry)
  - stay timers: emd word 17 on stage 13 is keyed by PIECE (0x68d85c reads the area's piece through 0x69dbf0):
    pieces 2 / 3 / 4 / 6 / 11 / 12; em122's = em088's (asserted)
  - next area: AI table g0 s24, `2a CASE 13`: 50 % `03 02 06`, 50 % `03 02 01` (one hop toward area 6 / area 1;
    op 03 kind 2 stops after the first hop on stage 13: 0x92b22c returns 1), each with `49` "next is 0xff" -> the other
    one. So: middle areas 50 / 50 one hop forward / back; area 1 forward (a hop toward 1 from 1 is 0xff: 0x93629c);
    the last area back (S: a hop toward 6 from the chain's last area finds no area; 0x947658 returns 0xff on a stage-13
    failure, C, and the chain's 5th entry is empty for this quest, C)
  - sleep / eating area: from the quest record, not from the class: uEm088 slot 66 (0x8b53fc) on stage 13 reads
    the monster's slot entry of the record (+0xD0, 7 B per monster, 0x6b3c08): byte 1 = sleep (0x94c21c, the call
    in the sleep branch where stage 5 gives 8), byte 0 = eat (0x94865c, where stage 5 gives 6); m01001: eat 1,
    sleep 2 (S that they are area numbers, not pieces: the other stages' branches pass area numbers to the same calls)
"""
import os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(PKG)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import paths                                         # noqa: E402
sys.path.insert(1, paths.GU_PY)
sys.path.insert(0, os.path.join(ROOT, 'maps', '4u', 'heavens_mount', 'tools'))
import alloc, routes_hm, xfs                         # noqa: E402
import build_everwood as B                           # noqa: E402

routes = routes_hm.routes
TOML = B.PKGT                                        # the map package built (build_everwood --map)
ROUTES = TOML.get('routes', {})
PORT_ROUTES = TOML.get('port_routes', {})
M4U = {'em077_00': 'em088', 'em011_00': 'em034'}     # the [routes] monster's 4U data class
M4U.update(TOML.get('routes_4u', {}))                # a map whose boss is a port on a GU stand-in's files: the
                                                     # boss's 4U data (everwood_wmonoblos: GU Diablos <- em102)
# chance of the hop FORWARD (toward area 6) of a middle area, from the class's 4U AI stage-13 case (C): em088 g0 s24
# `2a CASE 13`: `4a 0x32` = 50 % `03 02 06`, else `03 02 01`; em034 (Kirin, run with Oroshi Kirin em035 by uEm034)
# g0 s16 `2a CASE 13`: `4a 0x46` = 70 % `03 02 06`, else `03 02 01`, each with `49` "next is 0xff" -> the other (S:
# 0x46 read as Seregios' 0x32 = its percent, the same op and layout); em102 (White Monoblos, run by uEm101 with
# Monoblos' table em101_cmd) g0 s8 `2a CASE 13`: `4a 0x46` `03 02 06`, `4a 0x1e` `03 02 01` (C: the bytes; 70 / 30 S
# by the same reading; 4U Diablos em099 g0 s1 has 0x32 / 0x32 there)
FORWARD = {'em088': 0.5, 'em034': 0.7, 'em102': 0.7}
WHERE = {'em088': 's24', 'em034': 's16', 'em102': 's8'}   # the AI script of that case
# pieces of a chain without a 4U stay timer (emd word 17 on stage 13): 4U's lookup 0x68d85c returns 0 there and
# its caller skips the timed move (C, see plan()); per class the pieces that may lack one (asserted)
NO_TIMER = {'em034': [5],            # Kirin: piece 5 = area 4 of m01010's chain (C)
            'em102': [4]}            # White Monoblos: piece 4 = area 1 of m01021's chain (C: timers only for 11 / 12)
ROUTE_TYPES = {'area_link': 0x4bf84f6f, 'area_select': 0x15e98d21, 'area_eat': 0x56d892d0, 'map_info': 0x197e4d7a}
REC_SLOTS = 0xD0                                     # quest record: 7-B monster entries (session +0xE1AC, 0x6b3c08)

# 4U's stage-13 hop (Nachtrag 5, 2026-12-16; side study study-kirin-destination.md; C unless marked). Op `03 02 x`
# (0x93629c) takes the next hop from 0x947658 -> 0x68eb34(session, table 0x1004b5c = |a - b|, cur, x, rnd, em
# W+0x1c0); on stage 13 (0x68ec20) the candidates are cur + 1 .. 6 (x > cur) or cur .. 1 (x <= cur), nearest first,
# and each one is tested by 0x6a6ca8(session, area, em): stage 13 only, area < 7, the area's piece (session +0xE1CC
# + 4 * area, the record's chain +0xF3 copied to +0xE1CF; piece 9 after a kind-1 entry or from area 6 on), then bit
# `piece` of the em's u16 PIECE MASK [0xfbf5c8 + 30 * em]. No allowed candidate -> 255; a hop that is 255 or the
# area itself -> W+0x201 = 255, and the AI's `49 CASE ff` then takes the other branch. The function is run here
# (unicorn, as tools/leave4u.py st13_memory runs 4U code) with the real record bytes, and its result is checked
# against the same rule read in Python (hop13_model). Masks (C): em034 / em035 {2, 3, 4, 7, 11}, em088 / em122 {2,
# 3, 4, 11, 12}, em101 / em102 {11, 12}. So Oroshi Kirin never enters area 4 of m01010 (piece 5) and White Monoblos
# never area 1 of m01021 (piece 4); before Nachtrag 5 plan() gave every neighbour its FORWARD share.
# the rows the side studies emulated (study-kirin-destination.md, study-white-monoblos-areamove.md; hop.py / hop2.py):
# {quest: route = {area: [(dest, %)]}, stay = [areas]}; plan() must give exactly these (asserted)
EXPECT = {1010: dict(route={1: [(2, 100)], 2: [(1, 30), (3, 70)], 3: [(2, 100)], 4: [(3, 100)]}, stay=[1, 2, 3]),
          1021: dict(route={1: [(2, 100)], 2: [(3, 100)], 3: [(2, 30), (4, 70)], 4: [(3, 100)]}, stay=[2, 3, 4]),
          1001: dict(route={1: [(2, 100)], 2: [(1, 50), (3, 50)], 3: [(2, 50), (4, 50)], 4: [(3, 100)]},
                     stay=[1, 2, 3, 4])}
HOP13_FN, HOP13_CHECK = 0x68eb34, 0x6a6ca8
HOP13_LIT = dict(obj=0x68ed1c, glob=0x68ed20, sess=0x68ed24, glob2=0x6a6d24, table=0x68cc10)   # literal pool words
PIECE_MASK, PIECE_MASK_STRIDE = 0xfbf5c8, 30
HOP13_RAND = 0x2ff2b4      # the random pick among equal candidates: one candidate at most on stage 13 (asserted)
HOP13_NAREAS = 0xd00a2c    # the area count (replaced by 7 - cur / cur on stage 13): returned as 11
SESS_CHAIN = 0xE1CF        # session copy of record +0xF3 (0x6c2130)
STAGE_WORD = 0xc8c         # global +0xc8c & 0xff = the stage
_EMU = {}


def em_number(cls):
    """'em035' -> 35 (the 4U em id at W+0x1c0 = the emNNN file number, C: hop.py runs)"""
    return int(cls[2:])


def piece_mask(em):
    m = open(B.MEM4U, 'rb').read()
    return struct.unpack_from('<H', m, PIECE_MASK + PIECE_MASK_STRIDE * em - 0x100000)[0]


def area_piece(chain, a):
    """0x6a6ca8's piece of area a: chain = record +0xF3.. (4 B per entry {kind, piece, in, out}, entry 0 = area 1)"""
    if a >= 6: return 9
    piece = chain[4 * (a - 1) + 1]
    if a != 1 and chain[4 * (a - 2)] == 1: return 9
    return piece


def area_allowed(a, em, chain):
    """0x6a6ca8 on stage 13: may em hop into area a of the chain"""
    return a < 7 and bool(piece_mask(em) >> area_piece(chain, a) & 1)


def hop13_model(cur, dest, em, chain):
    """0x68eb34's stage-13 branch read in Python (only a cross-check of the emulation)"""
    ok = lambda a: area_allowed(a, em, chain)
    row = lambda b: abs(cur - b) if 1 <= b <= 5 else -1          # 0x1004b5c row cur (rows 1..5, -1 outside)
    if row(dest) in (0, 1):
        return dest if ok(dest) else 255
    for a in (range(cur + 1, 7) if dest > cur else range(cur - 1, 0, -1)):
        if row(a) != -1 and ok(a): return a
    return 255


def hop13(cur, dest, em, rec):
    """0x68eb34(session, 0x1004b5c, cur, dest, 0, em) emulated on stage 13 with the quest record `rec`'s chain"""
    from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_HOOK_CODE
    from unicorn import arm_const as A
    if 'uc' not in _EMU:
        m = open(B.MEM4U, 'rb').read()
        L = lambda a: struct.unpack_from('<I', m, a - 0x100000)[0]
        lit = {k: L(v) for k, v in HOP13_LIT.items()}
        assert lit['glob'] == lit['glob2'] and L(HOP13_CHECK + 0x80) == PIECE_MASK, 'hop literals moved'
        uc = Uc(UC_ARCH_ARM, UC_MODE_ARM)
        uc.mem_map(0x100000, 0x1100000)
        uc.mem_write(0x100000, m)
        glob, sess, obj, stack, stop = 0x4000000, 0x4040000, 0x4080000, 0x2000000, 0x3000000
        for a in (stack, 0x4000000): uc.mem_map(a, 0x100000)
        uc.mem_map(stop, 0x10000)
        uc.reg_write(A.UC_ARM_REG_C1_C0_2, uc.reg_read(A.UC_ARM_REG_C1_C0_2) | (0xf << 20))   # VFP on
        uc.reg_write(A.UC_ARM_REG_FPEXC, 0x40000000)
        for k, v in (('glob', glob), ('sess', sess), ('obj', obj)): uc.mem_write(lit[k], struct.pack('<I', v))
        uc.mem_write(glob + STAGE_WORD, struct.pack('<I', B.A4))
        seen = []

        def hook(u, addr, n, _):
            if addr in (HOP13_NAREAS, HOP13_RAND):
                seen.append(addr)
                if addr == HOP13_NAREAS: u.reg_write(A.UC_ARM_REG_R0, 11)
                else: u.reg_write(A.UC_ARM_REG_R1, 0)
                u.reg_write(A.UC_ARM_REG_PC, u.reg_read(A.UC_ARM_REG_LR))
        uc.hook_add(UC_HOOK_CODE, hook)
        _EMU.update(uc=uc, A=A, sess=sess, table=lit['table'], stack=stack, stop=stop, seen=seen)
    e = _EMU
    uc, A = e['uc'], e['A']
    uc.mem_write(e['sess'] + SESS_CHAIN, bytes(rec[0xF3:0xF3 + 20]))
    sp = e['stack'] + 0x80000
    uc.mem_write(sp, struct.pack('<II', 0, em))
    for r, v in ((A.UC_ARM_REG_R0, e['sess']), (A.UC_ARM_REG_R1, e['table']), (A.UC_ARM_REG_R2, cur),
                 (A.UC_ARM_REG_R3, dest), (A.UC_ARM_REG_SP, sp), (A.UC_ARM_REG_LR, e['stop'])):
        uc.reg_write(r, v)
    del e['seen'][:]
    uc.emu_start(HOP13_FN, e['stop'], count=100000)
    assert uc.reg_read(A.UC_ARM_REG_PC) == e['stop'], 'hop13 did not return'
    assert e['seen'].count(HOP13_RAND) <= 1, 'more than one random pick'
    got = uc.reg_read(A.UC_ARM_REG_R0) & 0xff
    want = hop13_model(cur, dest, em, rec[0xF3:])
    assert got == want, ('hop13: emulation and model differ', cur, dest, em, got, want)
    return got


def next_hop(cur, dest, em, rec):
    """op `03 02 dest` on stage 13: the hop, 255 when none or the area itself (0x93629c)"""
    h = hop13(cur, dest, em, rec)
    return 255 if h in (255, cur) else h


def sleep_eat(q=None):
    """(sleep, eat) areas of the quest's first monster from its 4U record"""
    m = open(B.MEM4U, 'rb').read()
    r = m[B.CHAIN_REC[q or B.BUILD_QUEST] - 0x100000:][:0x107]
    return [r[REC_SLOTS + 1]], [r[REC_SLOTS]]


def served(em):
    """the 4U classes a [routes] copy of GU monster em serves: its own data class and every [port_routes] port on it"""
    return [M4U[em]] + sorted({s['monster_4u'] for s in PORT_ROUTES.values() if s['routes'] == em} - {M4U[em]})


def plan(cls, ems=None):
    """routes_seltas' map plan for the chain (module docstring); ems = the 4U ems the copy serves (their piece masks
    must agree)"""
    na = B.NA
    areas = list(range(1, na))
    links = {a: [b for b in (a - 1, a + 1) if 1 <= b < na] for a in areas}
    ems = ems or [cls]
    masks = {c: piece_mask(em_number(c)) for c in ems}
    assert len(set(masks.values())) == 1, (cls, 'the 4U piece masks of the copy\'s monsters differ', masks)
    em = em_number(cls)
    rec = open(B.MEM4U, 'rb').read()[B.CHAIN_REC[B.BUILD_QUEST] - 0x100000:][:0x107]
    # areas 4U may hop into (0x6a6ca8 true): the stay areas; the others keep one safety row (below)
    allowed = [a for a in areas if area_allowed(a, em, rec[0xF3:])]
    t4 = routes.emd_stage(cls, B.A4)
    assert not t4['dist'] and not t4['stay'], (cls, 'stage-13 hop rows in the emd: read them')
    pieces = {a: B.AREAS[a][1] for a in areas}
    # a piece without a word-17 entry: 4U's lookup 0x68d85c returns 0 and its caller 0x939a50 then skips the timed
    # move (0x939a54 .. 0x939a80 -> 0x939be8, C); GU's timer 0 = its 432000-frame default (routes_hm.pass_through,
    # 0xc87a8 C), i.e. no timed move either (S). Kirin (em034) has none for piece 5, area 4 of m01010's chain (C)
    missing = [a for a in areas if pieces[a] not in t4['timers']]
    assert not missing or [pieces[a] for a in missing] == NO_TIMER.get(cls), (cls, 'no 4U stay timer', missing)
    route = {}
    fw = FORWARD[cls]
    for a in areas:
        # the AI case: fw `03 02 06`, else `03 02 01`, each `49 CASE ff` -> the other branch (C); the hops emulated
        f, b = next_hop(a, 6, em, rec), next_hop(a, 1, em, rec)
        for c in ems[1:]:
            assert (next_hop(a, 6, em_number(c), rec), next_hop(a, 1, em_number(c), rec)) == (f, b), (cls, c, a)
        if f != 255 and b != 255:
            route[a] = {None: [(fw, f), (1.0 - fw, b)]}
        elif f != 255 or b != 255:
            route[a] = {None: [(1.0, f if f != 255 else b)]}
        else:
            raise SystemExit('routes_everwood: %s area %d: no 4U hop either way (report it, no GU fallback)' % (cls, a))
        # an area 4U never enters keeps one row only (a safety row: GU's area_select must not find none if he ever
        # stood there, e.g. a host's late sync); 4U's own hop from there is what the emulation gives
        assert a in allowed or len(route[a][None]) == 1, (cls, a, route[a])
    dests = {z for r in route.values() for _, z in r[None]}
    assert dests <= set(allowed), (cls, 'a 4U destination 0x6a6ca8 forbids', dests, allowed)
    stay = [a for a in areas if a in allowed]
    want = EXPECT.get(B.BUILD_QUEST, {})
    got = {a: sorted((z, round(100 * w)) for w, z in route[a][None]) for a in areas}
    assert all(got[a] == sorted(r) for a, r in want.get('route', {}).items()) and \
        want.get('stay', stay) == stay, (B.BUILD_QUEST, 'stage-13 rows differ from the studied 4U run', got, stay)
    sleep, eat = sleep_eat()
    assert set(sleep) | set(eat) <= set(stay), (sleep, eat, stay)
    return [dict(stage=B.A4, map=B.STAGE, areas=areas, adj=links, links=links,
                 hops={a: routes.hops(links, a) for a in areas}, dist=None, route=route,
                 timers={a: t4['timers'].get(pieces[a], (0, 0, 0)) for a in areas},
                 where='4U g0 %s stage-13 case: one hop forward / back, %d / %d, hops 0x68eb34 emulated (piece '
                       'mask %s)' % (WHERE[cls], round(100 * fw), 100 - round(100 * fw),
                                     [p for p in range(16) if masks[cls] >> p & 1]),
                 stay=stay, sleep=sleep,
                 eat=eat, bridged={})]


KIND1_ONLY = {'em011_00'}   # GU Kirin's area_link holds kind-1 records only, on every map (1, 3, 24; C, 2026-12-14):
                            # no sleep-way (kind 4) or hunger record, so routes_seltas.area_link_file's check does not
                            # fit it; its own map-24 record takes the chain's full hops (area_link_kind1)


def area_link_kind1(data, rom, P, notes, donor):
    """area_link of a species whose map record is kind 1 only (KIND1_ONLY): every row the chain's full hops (none ->
    255, self 0); rows of areas outside the chain: 0 to itself, 255 elsewhere (routes_seltas.area_link_file's rule
    for the normal-move rows). GU's record count and kinds are kept (no sleep-way record added: GU Kirin has none)"""
    for p in P:
        root, mine, src = routes._with_map(data, rom, 'area_link', p['map'], donor)
        assert src == 'its own' and [o['mKind'] for o in mine] == [1], (src, [o['mKind'] for o in mine])
        for o in mine:
            for r, row in enumerate(o['mAreaSelDataArray']['mpArray']):
                way = p['hops'].get(r, {r: 0})
                for c in range(1, 13):
                    row['A%02d' % c] = way.get(c, 255) if r in p['areas'] else (0 if c == r else 255)
        data = xfs.build(data, root)
        notes.append('area_link map %d (%s, kind 1 only): its 4U hops over the links %s' % (p['map'], src, p['links']))
    return data


def routes_entries(rep):
    """[(path, type, data)]: each [routes] kind of each monster at alloc.route_path, checked"""
    from romfs import RomFS
    import routes_heavens_mount as rhm
    rom = RomFS(paths.GU_ROMFS)
    out, fails = [], []
    for em, kinds in sorted(ROUTES.items()):
        cls = M4U[em]
        ents = rhm.gu_ents(rom, em)
        files = {k: ents[('enemy\\%s\\%s' % (k, em), ROUTE_TYPES[k])] for k in ROUTE_TYPES}
        P = plan(cls, served(em))
        notes = []
        new = {}
        for kind, fn in routes_hm.FILES.items():
            if em in KIND1_ONLY and kind == 'area_eat':      # GU Kirin has no eating row on any map: GU's file kept
                new[kind] = files[kind]
                notes.append('area_eat: GU\'s file kept (the species has no eating row)')
                continue
            fn = area_link_kind1 if kind == 'area_link' and em in KIND1_ONLY else fn
            # map_info's area mask = the areas he stays in (0x6a6ca8 allows); area_link / area_select keep every
            # chain area so the safety row of a forbidden area still has its hop
            new[kind] = fn(files[kind], rom, [dict(p, areas=p['stay']) for p in P], notes) if kind == 'map_info' \
                else fn(files[kind], rom, P, notes, routes_hm.DONOR)
        changed = sorted(k for k in ROUTE_TYPES if new[k] != files[k])
        if changed != sorted(kinds):
            fails.append('%s: [routes] %s, files that differ from GU\'s %s' % (em, sorted(kinds), changed))
        for k in kinds:
            out.append((alloc.route_path(em, k, B.FOLDER), ROUTE_TYPES[k], new[k]))
        p = P[0]
        rep.setdefault('routes', {})[em] = dict(monster_4u=cls, areas=p['areas'], stay=p['stay'], links=p['links'],
                                                route=p['route'],
                                                timers_s={a: tuple(round(x / 60) for x in t)
                                                          for a, t in p['timers'].items()},
                                                sleep=p['sleep'], eat=p['eat'], notes=notes)
    for em, spec in sorted(PORT_ROUTES.items()):     # a port reading a [routes] copy: its 4U data must be the same
        a, b = routes.emd_stage(spec['monster_4u'], B.A4), routes.emd_stage(M4U[spec['routes']], B.A4)
        if a != b and not spec.get('own'):
            fails.append('%s: 4U %s stage-13 data differ from %s\'s: own = true' % (em, spec['monster_4u'],
                                                                                  M4U[spec['routes']]))
    if fails:
        raise SystemExit('routes_everwood: %d check(s) failed:\n  %s' % (len(fails), '\n  '.join(fails)))
    return out


def main():
    import json
    rep = {}
    out = routes_entries(rep)
    print(json.dumps(rep, indent=1, default=str))
    print('ok: %d route files (dry run, nothing written)' % len(out))


if __name__ == '__main__':
    main()
