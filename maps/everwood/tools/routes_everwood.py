"""routes_everwood.py : the area data of the GU monster files the Everwood quest's boss reads (package.toml [routes]
/ [port_routes]), rebuilt for the built chain (build_everwood.BUILD_QUEST) as Heaven's Mount's (tools/routes_hm.py
writers = monsters/desert_seltas/tools/routes_seltas.py), shipped in map_com m35.arc at alloc.route_path.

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
ROOT = os.path.dirname(os.path.dirname(PKG))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import paths                                         # noqa: E402
sys.path.insert(1, paths.GU_PY)
sys.path.insert(0, os.path.join(ROOT, 'maps', 'heavens_mount', 'tools'))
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


def sleep_eat(q=None):
    """(sleep, eat) areas of the quest's first monster from its 4U record"""
    m = open(B.MEM4U, 'rb').read()
    r = m[B.CHAIN_REC[q or B.BUILD_QUEST] - 0x100000:][:0x107]
    return [r[REC_SLOTS + 1]], [r[REC_SLOTS]]


def plan(cls):
    """routes_seltas' map plan for the chain (module docstring)"""
    na = B.NA
    areas = list(range(1, na))
    links = {a: [b for b in (a - 1, a + 1) if 1 <= b < na] for a in areas}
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
        nxt = [b for b in (a + 1, a - 1) if 1 <= b < na]
        route[a] = {None: [(1.0 / len(nxt), b) for b in nxt] if fw == 0.5 or len(nxt) == 1 else
                    [(fw, a + 1), (1.0 - fw, a - 1)]}
    sleep, eat = sleep_eat()
    assert set(sleep) | set(eat) <= set(areas), (sleep, eat, areas)
    return [dict(stage=B.A4, map=B.STAGE, areas=areas, adj=links, links=links,
                 hops={a: routes.hops(links, a) for a in areas}, dist=None, route=route,
                 timers={a: t4['timers'].get(pieces[a], (0, 0, 0)) for a in areas},
                 where='4U g0 %s stage-13 case: one hop forward / back, %d / %d' % (
                     WHERE[cls], round(100 * fw), 100 - round(100 * fw)),
                 stay=areas, sleep=sleep,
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
        P = plan(cls)
        notes = []
        new = {}
        for kind, fn in routes_hm.FILES.items():
            if em in KIND1_ONLY and kind == 'area_eat':      # GU Kirin has no eating row on any map: GU's file kept
                new[kind] = files[kind]
                notes.append('area_eat: GU\'s file kept (the species has no eating row)')
                continue
            fn = area_link_kind1 if kind == 'area_link' and em in KIND1_ONLY else fn
            new[kind] = fn(files[kind], rom, P, notes) if kind == 'map_info' else \
                fn(files[kind], rom, P, notes, routes_hm.DONOR)
        changed = sorted(k for k in ROUTE_TYPES if new[k] != files[k])
        if changed != sorted(kinds):
            fails.append('%s: [routes] %s, files that differ from GU\'s %s' % (em, sorted(kinds), changed))
        for k in kinds:
            out.append((alloc.route_path(em, k, B.FOLDER), ROUTE_TYPES[k], new[k]))
        p = P[0]
        rep.setdefault('routes', {})[em] = dict(monster_4u=cls, areas=p['areas'], links=p['links'], route=p['route'],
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
