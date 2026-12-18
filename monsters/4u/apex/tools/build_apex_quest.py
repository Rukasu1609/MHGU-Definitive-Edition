"""build_apex_quest.py : 4U's Apex quests for MHGU, in the apex package (allocations.toml: each quest in the `quests` of
its first Apex boss' entry, the other Apex bosses as guest_in; quest_append). Built by the frenzy package's quest builder
(shared/4u/frenzy/tools/build_frenzy_quest.py build: placement, template, rows, intruders, board icons, subquests, texts),
with this package's QUESTS and the Apex additions below.

  build_apex_quest.py [--hp-table N] [--out DIR] [--only ID]

Writes (default DIR = monsters/4u/apex/romfs) the quest arc, loose questData / questLink and the 7 GMDs per quest, and
prints the module/frenzy.c s_quests rows (`apex row`; the frenzy builder's own `frenzy row` lines name the parent). Marks: C = read in data / code, S = strong, G = guess.

An entry holds one stage_alias; a quest on another map takes it from the entry's quest_maps (11394: Apex Tigrex on
Sunken Hollow, allocations.toml). An `owner` (QUESTS) names an entry that holds the quest without an Apex of it.
Apex bosses (C, tools/alloc.py variant_alias / standin_id): a boss record names the Apex's parent (its entry's
standin_id, GU's own ID of the species: board icon, loader, records of the species), swapped to the Apex ID at spawn
(module/main.c standin_swap: the quest's owner entry, or a guest_in entry of the same package). An objective or subquest
on an Apex names the Apex ID (it dies as that ID: the quest-end tally compares the killed ID, module/main.c, as the
ports' builders do), patched into the questData after the frenzy builder (apex_targets). The 4U Apex ems (112..122)
read as their base ems for the boss list (BASE_4U): 4U names every Apex like its base (C, emName), so they take the
base species' GU ID, rows and the base's plain 4U quest as the ratio reference.
Placement (the maintainer's rule; notes/frenzy-apex.md "Frenzy quests"): every Apex quest is 4U's G3 (4U star 10,
guild 110NN, DLC 602NN) or its caravan 10-star (1028), harder than every plain 4U quest of the species (the ratios
below are all >= 1 but for the Arena challenges), so it goes to the top of GU's quests of the species: Hub G4 (113NN
IDs with questData G4, as 11377: no free 114NN ID), 1028 to the village 10-star G class (5), single player as 4U's
caravan. Rows: base = GU's G4 record of the species (single vs single, multi vs multi; GU's highest HP of that tier,
no Hyper), the 4U ratio over the species' strongest plain single 4U G quest (REF_4U; the caravan quest over the plain
caravan 10-star one), never below the base. Zinogre and Gravios have no single G4 record in GU (only multi / intruder:
C): GU's G4 single rows of Rajang / Diablos q11409 (74 / 97 / 87), above their G3 singles 71 (rows_from). GU's village
G class holds no Diablos / Seregios record but Hyper q1030 (C): 1028's rows from GU's two-boss village G hunt q1044
(40 / 98 / 83), their record bytes from the nearest record of the species (GUApex.base_record).
Subquests (4U 0x204 wound / sever -> GU type 8, PART_CODE below; 0x2004 topple while mounted -> GU 9; 2 deliver -> GU 5;
1 hunt -> GU 1): none uses 4U's 0x8000 "weaken the Apex N times" (C: the 15 quests' +0xDC).
"""
import argparse, os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/apex
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, os.path.join(ROOT, 'shared', '4u', 'frenzy', 'tools'))
import paths                        # noqa: E402
sys.path.insert(0, paths.GU_PY)
import alloc, gear4u, portdata, quest4u, quest_gates, tour4u   # noqa: E402
import build_frenzy_quest as F      # noqa: E402
from items4u import EXE, text_4u    # noqa: E402
from romfs import RomFS             # noqa: E402
from items_apex import SPECIES, Items   # noqa: E402

# 4U Apex em -> (4U base em, Apex GU ID) (items_apex.SPECIES, allocations.toml em_id)
APEX_4U = {apex: (base, alloc.monster(entry)['em_id']) for entry, (base, apex, *_) in SPECIES.items()}
BASE_4U = {apex: base for apex, (base, _) in APEX_4U.items()}
F.STAGE_GU = {**F.STAGE_GU, 17: 5, 18: 5, 19: 26, 13: 24}   # 4U Dunes (day, night) -> GU Dunes (GU has no night
# Dunes; the ports' STAGE_GU), Battlequarters -> the Fortress 26, its alias (maps/4u/battlequarters, the owner's stage_alias),
# Everwood -> the Ruined Pinnacle 24, its alias (maps/4u/everwood: GU area k = 4U m01001's area k, the chain position, C:
# 4U 0x69dbf0 maps a stage-13 quest area to the piece of chain entry k, maps/4u/everwood/notes/plan.md 2)
F.MAP_4U = {**F.MAP_4U, 19: 'battlequarters', 13: 'everwood'}
# GU break codes of 4U's 0x204 parts on the Apex ems (4U subquest text vs GU's subquest texts of the species)
F.PART_CODE = {**F.PART_CODE,
    (114, 3): 3,    # Zinogre front leg (S: GU 13 = head + front legs, the frenzy builder's (48, 3))
    (121, 7): 7,    # Tigrex tail (C: q10602 "Sever a Tigrex's tail")
    (119, 7): 7,    # Diablos tail (S: GU's sever code 7, as Tigrex's / Zinogre's q10609; no GU Diablos sever subquest)
    (115, 4): 3,    # Gravios chest (S: Black Gravios' m10923 "Wound the chest" -> 3, GU group 3 = cond 40)
    (115, 2): 1,    # Gravios head (C: q11309 "Wound Gravios's head")
    (122, 4): 3,    # Seregios leg claw (C: q11463 "Wound Seregios's legs")
    (122, 2): 1,    # Seregios horn (C: q10306 "Break Seregios's horn")
    (112, 2): 1,    # Rajang horns (C: q10631 "Break Rajang's horns")
    (112, 3): 2,    # Rajang tail (C: q10618 "Wound Rajang's tail")
    (121, 2): 1,    # Tigrex head (C: q608 / q11462 "Wound the Tigrex's head", the frenzy builder's (11, 2))
}
# the species' strongest plain single 4U G quest (C: every 4U quest of the species without a frenzy state, ROM and
# DLC): its HP / attack rows are the ratio's denominator
REF_4U = {19: 60204, 42: 60226, 48: 10903, 40: 10904, 99: 10920, 11: 60229, 88: 10901}
REF_CARAVAN = {99: 1024, 88: 1011}                  # the plain caravan 10-star ones (1028)
G4_SINGLE = 11409       # GU's G4 single rows for a species with no G4 single record (Rajang's 74 / 97 / 87 = Diablos')

# 4U number -> GU quest, the GU board (star; village: rank class), map package, rows per boss in spawn order
# (build_frenzy_quest.build's spec: 'ref' 4U quest | 'partner' boss | 'none'), rows_from, tpl
QUESTS = {
    1028: dict(quest=1065, star=10, rank=5, rows={0: ('ref', 1024), 1: ('ref', 1011)}, rows_from={0: 1044, 1: 1044}),
    # Apex Diablos + Apex Seregios (state 22 both) on the Arena, Apex Deviljho intruder (state 9, 100 % from minute 0)
    11017: dict(quest=11391, star=14, map='heavens_mount', rows={0: ('ref', 10903)}, rows_from={0: G4_SINGLE}),
    11019: dict(quest=11392, star=14, map='battlequarters', rows={0: ('ref', 60229)}),
    11020: dict(quest=11393, star=14, map='dunes_night', rows={0: ('ref', 10920)}),
    11021: dict(quest=11381, star=14, rows={0: ('ref', 10904)}, rows_from={0: G4_SINGLE}),
    11027: dict(quest=11382, star=14, rows={0: ('ref', 10901)}),
    11028: dict(quest=11383, star=14, map='battlequarters', rows={0: ('ref', 10901)}),
    11031: dict(quest=11384, star=14, rows={0: ('ref', 60204)}),
    11032: dict(quest=11385, star=14, map='battlequarters', rows={0: ('ref', 60204)}),
    11037: dict(quest=11386, star=14, tpl=11480, rows={0: ('ref', 11016), 1: ('wave', 0), 2: ('wave', 0),
                                                       3: ('wave', 0), 4: ('wave', 0)}),
    # 4 waves on the Arena (4U lists 1 / 2 / 1 / 1: frenzied Tigrex; frenzied Zinogre + Brachydios; Gore Magala; Apex
    # Seregios), hunt all: GU type 5 with the boss spawn type (issue #53), template GU's G4 Arena hunt-all q11480.
    # 4U gives every boss one row set (C: HP row 37 and other row 87 for all five, attack 117 / 107 / 107 / 117 / 117),
    # so GU's do too (the maintainer, 2026-11-29): the Tigrex over 4U's G3 Arena multi m11016 (multi vs multi), every
    # other boss the Tigrex's rows with its 4U attack ratio to him ('wave': no floor at the species' own G4 record)
    60225: dict(quest=11387, star=14, rows={0: ('ref', 10904)}, rows_from={0: G4_SINGLE}),
    60244: dict(quest=11388, star=14, rows={0: ('ref', 60204)}),
    60246: dict(quest=11389, star=14, rows={0: ('ref', 10920)}),
    # 60247: its only plain 4U Deviljho G reference (60226) is a two-boss quest (ratio 1.92 / 1.75 -> 112 / 120); the
    # maintainer chose (2026-11-29, option B of a G4 comparison) 4U 60247's ratio over a standard 4U Apex G3 quest (1.09 /
    # 1.37) applied to our Apex single G4 level (85 / 107): 90 / 116, Alatreon-level HP, Teostra / Nakarkos attack
    60247: dict(quest=11390, star=14, rows={0: ('rows', 90, 116)}),
    11018: dict(quest=11394, star=14, map='sunken_hollow', rows={0: ('ref', 60229)}),
    # Apex Tigrex on Sunken Hollow (2026-11-29, once PR #60 brought the map): as 11019 (11392), base GU's G4 single
    # Tigrex (11405, 84 / 97 / 87). apex_tigrex's stage_alias is Battlequarters (11392): this quest's map comes from
    # its quest_maps row (allocations.toml; module/port.c port_quest_stage)
    1001: dict(quest=1073, star=10, rank=5, map='everwood', rows={0: ('ref', 1011)}),
    # Apex Seregios on Everwood (2026-12-14): 4U caravan m01001 -> village 10* G class (5), single player, as 1028 /
    # 1065; ratio over the plain caravan 10-star Seregios m01011 (REF_CARAVAN). GU's village G class has no Seregios
    # record (C, GUApex.base_record), so the base is the species' nearest record (see the build log for its rows)
}
F.QUESTS = QUESTS
GATED = {1073}          # village quests with the GU gate (main; tools/quest_gates.py)


class GUApex(F.GU):
    def base_record(self, gid, star, tiers):
        """GU's base record (the frenzy builder's); a species with no record of any boss tier at that star (the
        village G class: Diablos, Seregios) takes its nearest record (record bytes only: its quest names rows_from)"""
        found = super().base_record(gid, star, tiers)
        if found or tiers == ('intruder',): return found
        return self.nearest_record(gid, star)


# 4U m19's areas a00 / a01 / a03 are the Battlequarters alias' 0 / 1 / 2 (maps/4u/battlequarters/package.toml maprec; the
# Gogmazios builder's BQ_AREA: 4U area byte 3 = alias area 2); the other stages keep 4U's numbers
AREA_4U = {19: {3: 2}}
_spawns = F.spawns_4u
F.spawns_4u = lambda q: [(BASE_4U.get(s[0], s[0]), s[1], AREA_4U.get(q[0xC4], {}).get(s[2], s[2])) + s[3:]
                         for s in _spawns(q)]
_CUR = {}               # the quest being built: parent GU ID -> Apex ID (its Apex bosses and intruders)


def apex_targets(qd):
    """objectives (+0x1F, +0x24) and the subquest (+0x29) on an Apex boss: the parent's ID -> the Apex ID; on the
    Battlequarters alias (stage 26) the start area 0, as Gogmazios' quests there (C: his 11491 / 11492, tested; the
    G4 templates start at 1); an Everwood quest too: GU's start byte 1 (High / G templates: random start, S from GU's
    quests, every Low Rank one 0) could pick one of the host's own areas 5..9, which no exit of Everwood reaches
    (maps/4u/everwood/notes/plan.md 7)"""
    qd = bytearray(qd)
    if qd[0x14] == 26: qd[0x15] = 0
    if any(s['quest'] == struct.unpack_from('<I', qd, 0x0C)[0] and s.get('map') == 'everwood' for s in QUESTS.values()):
        qd[0x15] = 0
    for o in (0x1F, 0x24, 0x29):
        t, gid, n = struct.unpack_from('<BHH', qd, o)
        if t in (1, 2, 8, quest4u.SUBQ_FRENZY) and gid in _CUR:
            struct.pack_into('<BHH', qd, o, t, _CUR[gid], n)
    return bytes(qd)


class _Quest4u:
    """quest4u for build_frenzy_quest.build, its questData through apex_targets before assembly"""
    def __getattr__(self, name):
        return getattr(quest4u, name)

    def assemble(self, res, link, gmds, qd, sid):
        qd = apex_targets(qd)
        if qd[0x14] == 26:
            # the Battlequarters alias: the template's questPlus has fortress HP 0, which fails a stage-26 quest at once
            # (playtest 2: 11392); Gogmazios' Battlequarters questPlus instead, under the quest's own name (no cache
            # clash: no GU quest arc names questPlus_13NN, C)
            name = '%04d' % (int(sid) % 10000)
            plus = [(p, d) for p, t, d in res if t == quest4u.T_PLUS]
            assert len(plus) == 1 and link[-20:] == quest4u.ref(quest4u.T_PLUS, plus[0][0].split('_')[-1]), sid
            res = [(p, t, d) for p, t, d in res if t != quest4u.T_PLUS]
            res.append(('quest\\plus\\questPlus_' + name, quest4u.T_PLUS, quest4u.battlequarters_plus(plus[0][1])))
            link = link[:-20] + quest4u.ref(quest4u.T_PLUS, name)
        return quest4u.assemble(res, link, gmds, qd, sid)


F.quest4u = _Quest4u()


def owners():
    """{GU quest: (owner entry, [guest entries])} from allocations.toml"""
    out = {}
    for m in alloc.monsters():
        if alloc.package(m) != 'apex': continue
        for q in m.get('quests', []): out.setdefault(q, [None, []])[0] = m['name']
        for q in m.get('guest_in', []): out.setdefault(q, [None, []])[1].append(m['name'])
    # an Apex guest in another package's quest (Apex Diablos in Brute Tigrex's 11152): that owner's builder builds it
    return {q: v for q, v in out.items() if v[0] is not None}


def rows_c(qid, num, em_gu, names4):
    """module/frenzy.c s_quests rows {quest, ID, state, slot}: every boss / intruder with a 4U state (+0xF); the ID is
    the Apex's or GU's own; slot = GU boss slot + 1 for an intruder (slots 2.., 4U's order), 0 (any) for a boss"""
    q4 = F.quest_4u(num)
    gid = lambda em: APEX_4U[em][1] if em in APEX_4U else em_gu[names4[em]]
    out = [(gid(s[0]), s[6], 0) for s in _spawns(q4) if s[6]]
    out += [(gid(e['em']), e['state'], slot + 1) for slot, e in zip(quest4u.INTRUDER_SLOTS, quest4u.intruders_4u(q4))
            if e['state']]
    return ['{ %d, 0x%x, %d, %d }' % (qid, i, st, sl) for i, st, sl in out]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--hp-table', type=int, help='boss vital (HP) table byte instead of the computed one (shorter tests)')
    ap.add_argument('--out', default=os.path.join(MON, 'romfs'))
    ap.add_argument('--only', type=int, help='build only this GU quest ID')
    a = ap.parse_args()
    R = RomFS(paths.GU_ROMFS)
    H, V = GUApex(R), GUApex(R, village=True)
    exe = open(EXE, 'rb').read()
    items_gu, items4u_eng = gear4u.gu_item_names(R, []), text_4u('eng')[0]
    fixed = Items(R, exe).fixed             # the appended items (gems, Twisted Stouthorn; Tidal's) by 4U ID
    gu_item = lambda k: fixed.get(k, items_gu.get(items4u_eng[k]))
    em_gu = tour4u.gu_ems(R)
    names4 = F.msg4u('eng')['emName']
    nando = F.nando_gu(R)
    own = owners()
    assert sorted(own) == sorted(s['quest'] for s in QUESTS.values()), 'allocations.toml apex quests against QUESTS'
    for k, (num, spec) in enumerate(QUESTS.items()):     # QUESTS order: a later quest never renames another's files
        qid = spec['quest']
        if a.only not in (None, qid): continue
        q4 = F.quest_4u(num)
        apex = [s[0] for s in _spawns(q4)] + [e['em'] for e in quest4u.intruders_4u(q4)]
        _CUR.clear()
        _CUR.update({em_gu[names4[em]]: APEX_4U[em][1] for em in apex if em in APEX_4U})
        assert own[qid][0] == spec.get('owner', own[qid][0]), (num, 'owner entry', own[qid][0])
        entries = ([] if 'owner' in spec else [own[qid][0]]) + own[qid][1]   # an explicit owner only holds the stage
        need = {alloc.monster(e)['em_id'] for e in entries}
        assert need == set(_CUR.values()), (num, 'owner + guest_in entries against the quest\'s Apex bosses', entries)
        assert all(alloc.monster(e)['standin_id'] == p for p, i in _CUR.items() for e in entries
                   if alloc.monster(e)['em_id'] == i), (num, 'standin_id = the parent')
        # setEmMain names: 50 + k keeps them apart from the frenzy package's (its k = 0..26)
        F.build(V if qid < 10000 else H, H, exe, nando, gu_item, items_gu['Map'], em_gu, a.out, 50 + k,
                dict(quest=qid, from_4u=num, map=spec.get('map')), a.hp_table)
        for r in rows_c(qid, num, em_gu, names4):
            print('quest %d: apex row %s,   /* 4U m%05d */' % (qid, r, num))
    if a.only is None or a.only in GATED:
        # the village gate (tools/quest_gates.py, the user's rule of 2026-11-10) of the quests in GATED: their bosses'
        # GU species (an Apex counts as its parent, standin_id) met in GU first. Only the quests added since the rule
        # reached this package: 1065 stays as shipped (open, maps/4u/everwood/notes/plan.md 7)
        for entry in sorted({own[q][0] for q in GATED}):
            g = {q: quest_gates.gates([alloc.monster(e)['standin_id'] for e in [own[q][0]] + own[q][1]])
                 for q in sorted(GATED) if own[q][0] == entry}
            for q, c in g.items(): print('quest %d gate: %s' % (q, [quest_gates.describe(x) for x in c] or 'none'))
            print('wrote', portdata.write_section(entry, quest_gates.section(g), 'quest'))


if __name__ == '__main__':
    main()
