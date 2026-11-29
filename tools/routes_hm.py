"""routes_hm.py : a GU-native monster's 4U Heaven's Mount area behaviour (4U stage 5, m05) on the mod's alias of it
(GU map 24, maps/heavens_mount) -> its GU area files (manifest fields 40 area_link, 41 area_eat, 42 map_info,
43 area_select), for the frenzy arcs (tools/frenzy_arc.py HEAVENS_MOUNT). Stygian Zinogre's heavens_mount_plan
(monsters/stygian_zinogre/tools/build_em057_01_arc.py, whose alias_graph is repeated here) for any 4U em; the readers
and writers are monsters/desert_seltas/tools/routes_seltas.py's (formats in its docstring, C).

Per species (C unless marked): areas = the rows of its 4U stage-5 hop table (emd word 14; the reader runs past the
stage's 9 areas into the next data, so rows from 9 up are not areas: they hold no 0 on the diagonal, and word 15's
stay list, where the species has one, is exactly the rows below 9, asserted), hops of 1 = its 4U neighbours; links =
the neighbours the alias has an exit for (alias_graph: the 4U SIS exits made two-way, the ones the alias' point_pos
gives monsters exit / entry points for); a 4U hop without one is walked over the links (DEVIATION, as Stygian's
7 -> 5: mostly flights); next areas = its AI table's stage-5 case (its em_cmd reduced to its em), stay timers = emd
word 17, sleep / eating areas = its class' slot 66 (frenzy_arc HEAVENS_MOUNT). A species GU gives no map-24 records
gets GU Rathalos' map-24 record shapes (DONOR: a GU species of that map, kinds 1 / 2 / 4 as GU Diablos' map-5 shapes
in routes_seltas; every value from the 4U data); area_eat keeps the species' own map-24 record where GU has one, else
takes its own eating row in the donor's record (routes_seltas.area_eat_file). area_patrol stays GU's.
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths, emc
sys.path.insert(1, paths.GU_PY)
import arcpack
sys.path.insert(0, os.path.join(paths.ROOT, 'monsters', 'desert_seltas', 'tools'))
import routes_seltas as routes

MAP, STAGE, N_AREAS = 24, 5, 9                     # GU map of the alias, 4U stage, 4U areas (camp + 8: C)
STAGE_ARC = os.path.join(paths.DUMP, 'romfs', 'loc', 'data', 'm05.arc')
T_SIS = 0x065375d5
DONOR = ('/nativeNX/arc/enemy/em002_00.arc', 'em002_00', 'GU Rathalos\'')
FILES = {'area_link': routes.area_link_file, 'area_eat': routes.area_eat_file, 'map_info': routes.map_info_file,
         'area_select': routes.area_select_file}


def alias_graph():
    """4U Heaven's Mount exits {area: sorted neighbours} (areas 1..), from the SIS exits of m05.arc (C), made two-way
    as the alias' point_pos gives them exit points"""
    import sis
    if not os.path.exists(STAGE_ARC):
        raise SystemExit('missing 4U stage arc %s' % STAGE_ARC)
    _, ents = arcpack.read(open(STAGE_ARC, 'rb').read())
    E = {p: d for p, t, d in ents if t == T_SIS}
    g = {}
    for a in range(N_AREAS):
        recs = sis.parse(E['stage\\m05d\\m05a%02dd\\m05a%02dd-info' % (a, a)])['sec'][1]
        g[a] = sorted({r[17] for r in recs} - {a})
    # some 4U exits are one-way for hunters (drops, e.g. 4 -> 3): monsters leave by flying / climbing, so the graph is
    # made two-way (S)
    for a in list(g):
        for b in g[a]:
            if a not in g[b]: g[b] = sorted(g[b] + [a])
    return {a: [b for b in ns if b] for a, ns in g.items() if a}


def plan(e4, scripts, sleep, eat):
    """routes_seltas' map plan of 4U em e4's stage 5 on the alias (scripts: its 4U em_cmd reduced to em e4)"""
    e = routes.emd_stage('em%03d' % e4, STAGE)
    areas = sorted(a for a in e['dist'] if 0 < a < N_AREAS)
    assert areas, ('no 4U stage-5 data', e4)
    assert not e['stay'] or sorted(e['stay']) == areas, ('stay list differs from the hop rows', e4, e['stay'], areas)
    assert set(sleep) | set(eat) <= set(areas), ('sleep / eat area not one of its areas', e4, sleep, eat, areas)
    adj = {a: [b for b, v in enumerate(e['dist'][a]) if v == 1 and b != a and b in areas] for a in areas}
    exits = alias_graph()
    links = {a: [b for b in adj[a] if b in exits[a]] for a in areas}
    assert all(set(routes.hops(links, a)) == set(areas) for a in areas), ('areas not connected on the alias', e4, links)
    where, route = routes.routing(scripts, STAGE)
    return [dict(stage=STAGE, map=MAP, areas=areas, adj=adj, links=links,
                 hops={a: routes.hops(links, a) for a in areas}, dist=e['dist'], route=route, timers=e['timers'],
                 where=where, stay=areas, sleep=sleep, eat=eat)]


def area_files(rom, e4, cmd, files, sleep, eat, notes):
    """{kind: data}: GU's area files of the species (files = {kind: data}, the four of FILES) with map 24 from 4U em
    e4's stage 5; cmd = its 4U em_cmd (EMC)"""
    lens = open(paths.GU_MAIN, 'rb').read()[emc.LEN_TABLE:emc.LEN_TABLE + emc.LEN_COUNT]
    scripts = [[emc.em_only(s, e4, lens) for s in g] for g in emc.parse(cmd)[1]]
    P = plan(e4, scripts, sleep, eat)
    p = P[0]
    walked = sorted((a, b) for a in p['areas'] for b in p['adj'][a] if b not in p['links'][a])
    notes.append('Heaven\'s Mount (map %d) from 4U em%03d stage %d: areas %s, links %s, 4U hops without an alias exit '
                 '(walked over the links) %s, routing %s, sleep %s, eat %s' % (
                     MAP, e4, STAGE, p['areas'], p['links'], walked or 'none', p['where'] or 'none (equal shares)',
                     sleep, eat))
    out = {}
    for kind, fn in FILES.items():
        out[kind] = fn(files[kind], rom, P, notes) if kind == 'map_info' else fn(files[kind], rom, P, notes, DONOR)
    return out
