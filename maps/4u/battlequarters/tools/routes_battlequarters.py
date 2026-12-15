"""routes_battlequarters.py : the Battlequarters' own area data of the monsters of its quests (package.toml
[stage_area3] routes / port_routes; every build uses it since 2026-12-15), as the night Dunes' /
the Sunken Hollow's: each listed GU area file with map-26 records from the monster's 4U stage-19 data, shipped in map_com
m28.arc at alloc.route_path (module/build.py map_routes hashes the same paths, module/port.c route_c serves them while
a quest on the alias runs).

  routes_battlequarters.py         dry run: build every copy in memory, run every check, print the report (writes
                                   nothing; exit 1 when a check fails)

Called by tools/stage4u2gu.py build_map_com (switch on). Notes: maps/4u/battlequarters/notes/README.md "The monsters'
moves 2 <-> 3". C unless marked.

4U (MH4U v1.1; tools/routes4u.py, tools/leave4u.py): on stage 19 the four classes of the map's quests (em031 / em082
Kushala Daora and Rusted, em019 / em112 Rajang and Apex, em011 / em121 Tigrex and Apex, em088 / em122 Seregios and
Apex) have the areas 2 and 3 (emd word 14, one hop apart), stay timers for both (word 17) and one routing case per
area: 2 -> 3, 3 -> 2 (their AI tables' stage-19 case). No class names a sleep or an eating area for stage 19 (vtable
slot 66, by address in the toml's [behaviour]).

The alias's numbers: 4U area 2 is alias area 3 and 4U area 3 (the arena) alias area 2. Everything here is read in
4U's numbers and turned into the alias's by ONE table, package.toml [stage_area3] areas_4u (leave4u.gu_area, the same
function the AR4U / AR4W / AR4S / AR4D / SP4U sections go through).

GU (C): no GU monster has a map-26 record in its area files and GU's resident area_link has none for map 26
(enemy+0x762c = 0: the move setup 0x8f3a4 and the direct-exit test 0xb317c would read through a null pointer), so
  - [stage_area3] links / ceiling_areas = [] are REQUIRED with these files (module/stage_alias.c stage_direct /
    stage_ceiling answer in the record's place; checked here);
  - area_link / area_select: the species' records of its first map as record shapes (G: GU never ran it on map 26),
    every value from the 4U data: area_link = the hop table of its two areas in every kind of the record set (no
    sleep way: no sleep area), area_select = tools/routes4u.py select_4u;
  - map_info block 26 (zero in GU's files): areas, stay timers = 4U's frames / 60, eat / sleep masks 0 (GU's own
    form for a monster without either: Kirin's blocks of maps 1 / 3 / 24); no area_eat record (no eating area).
  - Points: the Fortress has no monster point at all. The four species' move types are 0 / 1 (take off) and 6 (leap),
    which need a landing point in the next area and, type 1, a leave point: each hop-state must have its 4U entry
    point, and for type 1 its 4U exit or 4U's leave where it stands, in the map's AR4U entries (leave4u.records):
    checked here, a hop without them is BLOCKED and this tool fails (no invented points).
"""
import copy, glob, os, re, struct, sys, tomllib

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)                          # maps/4u/battlequarters
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(PKG)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import paths                                         # noqa: E402
sys.path.insert(1, paths.GU_PY)
import alloc, arcpack, emc, leave4u, routes4u, routes_hm, sis, xfs   # noqa: E402
sys.path.insert(0, os.path.join(ROOT, 'monsters', '4u', 'desert_seltas', 'tools'))
import routes_seltas as RS                           # noqa: E402

TOML = tomllib.load(open(os.path.join(PKG, 'package.toml'), 'rb'))
A3 = TOML.get('stage_area3', {})
ROUTES = A3.get('routes', {})
PORT_ROUTES = A3.get('port_routes', {})
M4U = A3.get('monsters_4u', {})
BEHAVIOUR = A3.get('behaviour', {})
NAME, FOLDER, MAP, STAGE = TOML['name'], TOML['folder'], TOML['gu_stage'], TOML['stage_4u']
N_AREAS_4U = 4                                       # 4U m19: camp + 3 areas
SIS_4U = os.path.join(paths.DUMP_4U, 'm19_unpacked', 'm19', 'stage', 'm19d', 'm19a%02dd', 'm19a%02dd-info.065375d5')
ROUTE_TYPES = {'area_link': 0x4bf84f6f, 'area_select': 0x15e98d21, 'map_info': 0x197e4d7a}
KINDS = ('area_link', 'map_info', 'area_select')     # no area_eat (no eating area); area_patrol stays GU's
QUEST_GLOB = ('*', '*', 'romfs', 'nativeNX', 'loc', 'arc', 'quest', 'q*.arc')
T_QD, T_SET = 0x1bbfd18e, 0x2553701d                 # questData, setEmMain
NEVER_MOVES = {'gogmazios': 'em089'}                 # entries on the map without 4U stage-19 area data (checked)
WAY_IN_PLACE = leave4u.WAY_IN_PLACE
assert MAP == 26 and STAGE == 19


def G(a):
    """the alias's number of 4U area a (package.toml [stage_area3] areas_4u through leave4u.gu_area)"""
    return leave4u.gu_area(FOLDER)(a)


def alias_graph():
    """the alias's exits {area: sorted neighbours} (areas 1..): 4U m19's SIS exits, made two-way, in alias numbers"""
    g = {}
    for a in range(N_AREAS_4U):
        recs = sis.parse(open(SIS_4U % (a, a), 'rb').read())['sec'][1]
        g[a] = sorted({r[17] for r in recs if r[17] != 0xff} - {a})
    for a in list(g):
        for b in g[a]:
            if a not in g[b]: g[b] = sorted(g[b] + [a])
    return {G(a): sorted(G(b) for b in ns if b) for a, ns in g.items() if a}


def gu_ents(rom, em):
    return {(p, t): d for p, t, d in arcpack.read(rom.read('/nativeNX/arc/enemy/%s.arc' % em))[1]}


def scripts_4u(cls):
    """4U class cls's AI scripts reduced to its em (emc.em_only: op 0x46, the em number switch)"""
    ents = arcpack.read(open(os.path.join(paths.DUMP_4U, 'romfs', 'data', '%s.arc' % cls), 'rb').read())[1]
    cmd = [d for p, t, d in ents if re.search(r'\\data\\em\d{3}_cmd$', p)]
    assert len(cmd) == 1, (cls, 'em_cmd')
    lens = open(paths.GU_MAIN, 'rb').read()[emc.LEN_TABLE:emc.LEN_TABLE + emc.LEN_COUNT]
    return [[emc.em_only(s, int(cls[2:]), lens) for s in g] for g in emc.parse(cmd[0])[1]]


def plan(cls, beh):
    """4U class cls on stage 19 as a routes_seltas map plan in the ALIAS's area numbers (dist4 / areas4 stay 4U's)"""
    e = routes4u.emd_stage(cls, STAGE)
    areas4 = sorted(a for a in e['dist'] if 0 < a < N_AREAS_4U and e['dist'][a][a] == 0)
    assert areas4, (cls, 'no 4U stage-19 area data')
    assert not e['stay'] or sorted(e['stay']) == areas4, (cls, 'stay list differs from the hop rows', e['stay'])
    assert not e['no_takeoff'], (cls, 'a no-take-off ledge on stage 19', e['no_takeoff'])
    assert sorted(e['timers']) == areas4 and all(all(t) for t in e['timers'].values()), (cls, e['timers'])
    adj4 = {a: [b for b in areas4 if b != a and e['dist'][a][b] == 1] for a in areas4}
    where, route4 = RS.routing(scripts_4u(cls), STAGE, cls)
    assert sorted(route4) == areas4, (cls, 'routing cases', sorted(route4), areas4)
    for a, cs in route4.items():
        assert all(z in areas4 for c in cs.values() for _, z in c), (cls, a, cs, 'a destination outside its areas')
    back = lambda b: b if b in (None, 0xff) else G(b)
    links = {G(a): sorted(G(b) for b in adj4[a]) for a in areas4}
    assert not beh['sleep'] and not beh['eat'], (cls, 'a sleep / eating area: this tool writes none')
    return dict(stage=STAGE, map=MAP, areas=sorted(G(a) for a in areas4), areas4=areas4, adj=links, links=links,
                hops={a: RS.hops(links, a) for a in links}, dist4=e['dist'], where=where,
                route={G(a): {back(b): [(w, G(z)) for w, z in c] for b, c in cs.items()} for a, cs in route4.items()},
                timers={G(a): t for a, t in e['timers'].items()}, stay=sorted(G(a) for a in e['stay']),
                sleep=[], eat=[])


def _arr(root):
    a = root['RouteFindDataResource']['mpArray']
    return a if isinstance(a, list) else [a]


def _clone(data):
    """(root, its records, the species' records of its first map as map-26 records, that map): GU's own shapes"""
    assert xfs.build(data, xfs.parse(data)) == data, 'XFS round trip'
    root = xfs.parse(data)
    arr = _arr(root)
    assert not any(o['mMapNo'] == MAP for o in arr), 'GU has map-26 records here: read them first'
    first = arr[0]['mMapNo']
    return root, arr, [dict(copy.deepcopy(o), mMapNo=MAP) for o in arr if o['mMapNo'] == first], first


def _put(data, root, arr, mine):
    at = sum(1 for o in arr if o['mMapNo'] < MAP)
    root['RouteFindDataResource']['mpArray'] = arr[:at] + mine + arr[at:]
    out = xfs.build(data, root)
    assert xfs.build(out, xfs.parse(out)) == out
    assert [o for o in _arr(xfs.parse(out)) if o['mMapNo'] != MAP] == _arr(xfs.parse(data)), 'another map changed'
    return out


def area_link_file(data, p, notes):
    root, arr, mine, first = _clone(data)
    assert any(o['mKind'] & 1 for o in mine) and any(o['mKind'] & 4 for o in mine), [o['mKind'] for o in mine]
    for o in mine:                                   # every kind the full hop table (no sleep area: no sleep way; a
        rows = o['mAreaSelDataArray']['mpArray']     # row without a way would end all its moves, routes_seltas)
        assert len(rows) > max(p['areas']), (len(rows), p['areas'])
        for r, row in enumerate(rows):
            for c in range(1, 13):
                row['A%02d' % c] = p['hops'][r].get(c, 255) if r in p['hops'] else (0 if c == r else 255)
    notes.append('area_link map %d (record shapes of its map %d, kinds %s): hops %s' % (
        MAP, first, sorted(o['mKind'] for o in mine), p['hops']))
    return _put(data, root, arr, mine)


def area_select_file(data, p, notes):
    root, arr, mine, first = _clone(data)
    e0 = mine[0]['mAreaSelDataArray']['mpArray']
    e0 = copy.deepcopy(e0[0] if isinstance(e0, list) else e0)
    recs, log = [], {}
    for a in p['areas']:
        rows = routes4u.select_4u(p['route'][a], e0, p['areas'], a)
        o = copy.deepcopy(mine[0])
        o['mAreaNo'] = a
        o['mAreaSelDataArray']['mpArray'] = rows if len(rows) > 1 else rows[0]
        recs.append(o)
        log[a] = [(x['Status'], x['BackArea'], [(x['Next%dArea' % i], x['Next%dRand' % i]) for i in range(1, 5)
                                                if x['Next%dArea' % i] != 255]) for x in rows]
    notes.append('area_select map %d (record shape of its map %d) from its 4U routing (%s): %s' % (
        MAP, first, p['where'], log))
    return _put(data, root, arr, recs)


def check_steps(cls, p, link):
    """asserted: GU's next area over the built area_link rows (routes4u.step_gu) = 4U's over its emd word-14 rows
    (step_4u), in the alias's numbers, for every routing move"""
    rows = routes4u.link_hops(link, MAP, 1)
    back = {G(a): a for a in p['areas4']}
    n = 0
    for a in p['areas']:
        for cs in p['route'][a].values():
            for _, z in cs:
                s4 = {G(x) for x in routes4u.step_4u(p['dist4'], back[a], back[z])}
                sg = routes4u.step_gu(rows, a, z)
                assert s4 == sg, (cls, 'move %d -> %d: 4U next %s, GU %s' % (a, z, sorted(s4), sorted(sg)))
                n += 1
    return n


def check_moves(gu, em_id, cls, p, graph):
    """[(a, b, state)] BLOCKED: hop-states GU cannot make on the map (module docstring, Points)"""
    types, _ = routes_hm.gu_move(gu)
    g = leave4u.gu_area(FOLDER)
    recs = [r[:2] + (g(r[2]), g(r[3])) + r[4:] for r in leave4u.records(em_id, FOLDER, cls, STAGE, [])]
    blocked = []
    for a in p['areas']:
        for b in p['adj'][a]:
            if b not in graph.get(a, ()):
                blocked.append((a, b, 'no exit of the alias'))
                continue
            for w, t in enumerate(types[:2]):        # a direct exit: the main types (normal, weakened)
                rs = [r for r in recs if r[2] == a and r[3] == b and r[4] >> w & 1]
                ok = bool(rs) and t in (0, 1, 5, 6) and any(r[7] == leave4u.NO_COND for r in rs)
                for r in rs:
                    if not r[5] & leave4u.FLAG_ENTRY: ok = False
                    if t in (1, 5) and not r[5] & 3 and r[11] != WAY_IN_PLACE: ok = False
                if not ok: blocked.append((a, b, 'weakened' if w else 'normal', 'type %d' % t))
    return blocked, types


def build(rom, gu, em_id, cls, graph, notes):
    ents = gu_ents(rom, gu)
    files = {k: ents[('enemy\\%s\\%s' % (k, gu), ROUTE_TYPES[k])] for k in KINDS}
    p = plan(cls, BEHAVIOUR[gu])
    new = {'area_link': area_link_file(files['area_link'], p, notes),
           'area_select': area_select_file(files['area_select'], p, notes),
           'map_info': RS.map_info_file(files['map_info'], rom, [p], notes)}
    steps = check_steps(cls, p, new['area_link'])
    blocked, types = check_moves(gu, em_id, cls, p, graph)
    notes.append('%s as 4U %s: areas %s (4U %s), GU move types %s, %d routing steps = 4U\'s' % (
        gu, cls, p['areas'], p['areas4'], types, steps))
    return files, new, blocked, p


def check_stage(fails, rep):
    graph = alias_graph()
    pairs = sorted({tuple(sorted((a, b))) for a in graph for b in graph[a]})
    if sorted(tuple(sorted(x)) for x in A3.get('links', [])) != pairs:
        fails.append('[stage_area3] links %s != 4U m19 SIS exits made two-way, alias numbers %s' % (A3.get('links'),
                                                                                                 pairs))
    if A3.get('ceiling_areas') != []:
        fails.append('[stage_area3] ceiling_areas must be [] (GU has no resident record for map 26; no 4U ledge)')
    am = A3.get('areas_4u')
    if not am or sorted(am) != list(range(len(am))) or len(am) != A3.get('areas'):
        fails.append('[stage_area3] areas_4u %s: one 4U area per alias area' % am)
    rep['stage'] = dict(links=pairs, ceiling='none', areas_4u=am)
    return graph


def port_arcs():
    """{arc name: entry name} of the allocations.toml entries on this map (their stage_alias), without NEVER_MOVES"""
    out = {}
    for m in alloc.monsters(alloc.load()):
        if m.get('stage_alias') != [MAP, FOLDER]: continue
        if m['name'] in NEVER_MOVES:
            assert not routes4u.emd_stage(NEVER_MOVES[m['name']], STAGE)['dist'], (m['name'], 'has 4U stage-19 areas')
            continue
        out['em%03d_%02d' % (m['em_id'] & 0xff, m['em_id'] >> 8)] = m['name']
    return out


def check_spawns(fails, rep, areas_of):
    """the built quests on GU stage 26: every boss spawn area is one of its monster's areas here"""
    spawns = []
    for f in sorted(glob.glob(os.path.join(ROOT, *QUEST_GLOB))):
        ents = arcpack.read(open(f, 'rb').read())[1]
        qd = [d for p, t, d in ents if t == T_QD]
        if not qd or qd[0][0x14] != MAP: continue
        qid = struct.unpack_from('<I', qd[0], 12)[0]
        for p, t, d in ents:
            m = re.search(r'b_m%02dem(\d{3})_' % MAP, p)
            if t == T_SET and m:
                area = struct.unpack_from('<I', d, 12)[0]
                spawns.append((qid, 'em' + m.group(1), area))
                for em, areas in areas_of.items():
                    if em.startswith('em%s_' % m.group(1)) and area not in areas:
                        fails.append('quest %d: em%s spawns in area %d, outside %s\'s areas %s' % (
                            qid, m.group(1), area, em, areas))
    rep['spawns'] = sorted(set(spawns))


def routes_entries(rep):
    """[(path, type, data)] for map_com m28.arc; every check (raises with all failures)"""
    from romfs import RomFS
    fails, out, copies, areas_of = [], [], {}, {}
    rom = RomFS(paths.GU_ROMFS)
    graph = check_stage(fails, rep)
    if set(ROUTES) != set(M4U) or set(ROUTES) != set(BEHAVIOUR):
        fails.append('[stage_area3] routes / monsters_4u / behaviour name different monsters')
    em_id = lambda em: int(em[2:5]) | int(em[6:8]) << 8
    for em in sorted(ROUTES):
        notes = []
        files, new, blocked, p = build(rom, em, em_id(em), M4U[em], graph, notes)
        if blocked: fails.append('%s (4U %s): BLOCKED hops: %s' % (em, M4U[em], blocked))
        changed = sorted(k for k in KINDS if new[k] != files[k])
        if changed != sorted(ROUTES[em]):
            fails.append('%s: routes %s, files that differ from GU\'s %s' % (em, sorted(ROUTES[em]), changed))
        copies[em], areas_of[em] = new, p['areas']
        rep.setdefault('monsters', {})[em] = dict(monster_4u=M4U[em], kinds=changed, blocked=blocked, notes=notes)
        for kind in ROUTES[em]:
            out.append((alloc.route_path(em, kind, FOLDER), ROUTE_TYPES[kind], new[kind]))
    for em, spec in sorted(PORT_ROUTES.items()):
        gu, cls = spec['routes'], spec['monster_4u']
        if gu not in copies:
            fails.append('[stage_area3.port_routes] %s: its donor %s is no routes monster' % (em, gu))
            continue
        notes = []
        _, new, blocked, p = build(rom, gu, em_id(em), cls, graph, notes)
        if blocked: fails.append('%s (4U %s): BLOCKED hops: %s' % (em, cls, blocked))
        same = all(new[k] == copies[gu][k] for k in ROUTES[gu])
        if same == bool(spec.get('own')):
            fails.append('[stage_area3.port_routes] %s: own = %s, but its 4U %s files are %s %s\'s' % (
                em, spec.get('own', False), cls, 'the same as' if same else 'not', gu))
        areas_of[em] = p['areas']
        rep.setdefault('ports', {})[em] = dict(monster_4u=cls, donor=gu, own=not same, blocked=blocked, notes=notes)
        if spec.get('own'):
            for kind in ROUTES[gu]:
                out.append((alloc.route_path(em, kind, FOLDER), ROUTE_TYPES[kind], new[kind]))
    want = port_arcs()
    if sorted(want) != sorted(PORT_ROUTES):
        fails.append('entries on the map %s != [stage_area3.port_routes] %s' % (sorted(want), sorted(PORT_ROUTES)))
    check_spawns(fails, rep, areas_of)
    if fails:
        raise SystemExit('routes_battlequarters: %d check(s) failed:\n  %s' % (len(fails), '\n  '.join(fails)))
    rep['route_files'] = [p for p, t, d in out]
    return out


def route_source(path):
    """the 4U class a route copy (alloc.route_path: its last part is <em>_m28) was written from"""
    em = path.split(chr(92))[-1][:8]
    return M4U[em] if em in M4U else PORT_ROUTES[em]['monster_4u']


def main():
    import json
    rep = {}
    try:
        out = routes_entries(rep)
    except SystemExit as x:
        print(json.dumps(rep, indent=1, default=str))
        print(x)
        return 1
    print(json.dumps(rep, indent=1, default=str))
    print('ok: %d route files (dry run, nothing written)' % len(out))
    return 0


if __name__ == '__main__':
    sys.exit(main())
