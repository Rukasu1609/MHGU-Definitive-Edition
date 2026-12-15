"""build_delex_arc.py : Delex (4U em062) small-monster arc ems049_00 + its manifest and data file section FILE
(notes/plan.md).

  build_delex_arc.py            build, verify, then write (paths in monsters/4u/delex/):
      romfs/nativeNX/arc/enemy/ems049_00.arc   GU path of small em 0x31 (registry.md: kind 48, 'ems%03d_%02d', C)
      tools/ems049_00_manifest.json            51 manifest fields, file IDs, sources, notes
      gen/FILE.sec                             manifest + file table (tools/portdata.py)

Pattern: Dah'ren Mohran's build_em092_arc.py (a 4U monster GU lacks, data on a GU donor class). C = read in code /
data, S = strong, G = guess.
  own (4U em062, dump/4u/romfs/data/em062.arc, C: one MOD + MRL + BM texture, LMT banks 0 / 2 / 3, MEF em062_0, sound
  call / bank / request + 31 waves, the AI table em062_cmd; its emd / etd are em_data.arc's):
      mod\\ems049_00 (MOD + MRL + textures, Dah'ren's model()), mot\\ems049_00_0 / 2 / 3 (4U LMT 67, unchanged)
      XFS            the donor's states, every model group visible (4U em062 has no visibility rows: emd +0x88 = 0, C)
      cmd_tbl        4U em062_cmd (emc.to_gu). No op 0x46. Its only op-0x2a stage case is 4U stage 2 (g0 s6, C); 4U
                     runs the else body on the Great Desert (stage 6), and GU's stage byte on Dah'ren's alias is the
                     host's 26, so GU runs the same else body: no stage rewrite (C)
      attackdata     emdata4u.attackdata_small (GU's small-monster rule, checked on the donor's own 4U pair below)
      hitsize, bodydata, cambodydata   emdata4u as for every port (equal to GU for the donor's 4U pair, C below)
      dtbase / dttune  tools/dt_convert.py em062 on ems044_00 --sensor (build.py step dt)
      effects        efl4u2gu.effect_set: MEF em062_0 (19 records; kind-1 groups 6 / 8 / 14 = qe006 / qe008 / qe014,
                     the converter's group rule (C for 6 / 13 on em089, S here); record 1004 (kind 0, group 0) has
                     no family the converter knows: left out, logged), PSL per motion list, the Great Desert ship
                     area colour (Dah'ren's area_soil: the same map). No own EFL in em062.arc (C). The 13 records
                     with 4U's ground flag (ids 0..12) are world records: module/ems049_fx.c posts them on the sand
                     at 4U's point (its k_ground table is asserted against the MEF here; 2026-12-13).
      sound          call / 31 waves / bank / request (snd4u2gu.monster_entries; GU small paths sound\\call\\ems,
                     sound\\se\\ems as the donor's, C); arc order by snd4u2gu.sound_order (bank after its waves)
      hagi s0..s4    4U carve point 0 of em062 (hagi4u): low / high Sharp Fang + Monster Guts, G Crushing Fang +
                     Monster Guts; all GU items (C, same English names: Dah'ren's OTHER_4U_GU)
  donor (Zamite ems044_00 = 4U em072, registry 100, allocations.toml donor_index): renamed placeholders under
      ems049_00 paths (dtbparts, area_link / eat / map_info / select / patrol: Zamite's own area data, G until the
      class uses own data), its pts c / u, pel c and shell arc under their own paths and file IDs (KEPT), the rest of
      its chain (effect resources, common sound bank) as is. Fields 8 / 22 (motion list 4 / its PSL): -1, 4U em062
      has no list 4 (C).
  the spit's shell (2026-12-13, tools/shots_delex.py, module/ems049_shot.c): its four code-posted effects as PEL
      records 4700..4703 (4U common qe014 files, converted like the MEF ones) and its shell family
      shell\\em\\ems49_00_shell00\\ems49_00_00 (GU Kushala's family 00 renamed, HDS / HTS from 4U uShell001 record 78);
      the family's def is the extra 'shell00' (no manifest field; its file ID follows the fields').
File IDs: fields 0 / 4 / 6 / 7 keep phase 2's 0x11040..0x11043; the others follow in OWN_ORDER, then the extras.
"""
import contextlib, json, os, re, struct, sys, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/4u/delex
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import paths
sys.path.insert(0, paths.GU_PY)
from romfs import RomFS
sys.path.insert(0, os.path.join(ROOT, 'monsters', '4u', 'dahren_mohran', 'tools'))
import build_em092_arc as DM                        # noqa: E402  (model(), area_soil())
sys.path.insert(0, os.path.join(ROOT, 'monsters', '4u', 'dalamadur', 'tools'))
import build_dalamadur_arc as DA                    # noqa: E402  (manifest readers, pel_slot_end, FIELD_KIND)
import alloc, arcpack, efl4u2gu, emc, emdata4u, hagi4u, mod as modlib, portdata, snd4u2gu, tex   # noqa: E402
sys.path.insert(0, HERE)
import shots_delex                                  # noqa: E402  (the spit's shell: effects, family, 4U asserts)

NAME, EM4, EM4U = 'delex', 'em062', 62
EM = 0x31                                           # allocations.toml [[monster]] delex em_id 0x1031
GU = 'ems%03d_00' % EM
P = 'enemy\\ems%03d\\%s\\' % (EM, GU)
P4 = 'enemy\\%s\\' % EM4
SRC = os.path.join(ROOT, 'dump/4u/romfs/data/%s.arc' % EM4)
DONOR, DONOR_INDEX, DONOR_4U = 'ems044_00', 100, 'em072'   # Zamite; GU's conversion of 4U em072 (bodydata equal, C)
BANKS = (0, 2, 3)
T = DM.T
DT_DIR = os.path.join(ROOT, 'dump/converted/em062/dt_em062')
RENAMED = [34, 40, 41, 42, 43, 44]
HAGI = [46, 47, 48, 49, 50]
KEPT = [14, 15, 16, 25]
OWN_ORDER = [0, 4, 6, 7, 3, 37, 12, 13, 17, 18, 20, 21, 26, 28, 30, 31, 32, 33] + RENAMED + HAGI
# 4U carve items -> GU items of the same English name (C: monsters/4u/dahren_mohran/tools/items_em092.py OTHER_4U_GU)
CARVE_4U_GU = {317: 436,     # Sharp Fang
               810: 2094,    # Monster Guts
               1619: 437}    # Crushing Fang
RANK_FIELD = {1: 47, 2: 48, 3: 50}                  # 4U rank (low, high, G) -> s1, s2, s4 (hagi4u docstring)
EFX_GROUPS = {6: 'effect\\efl\\qe\\qe006\\qe006_%03d', 8: 'effect\\efl\\qe\\qe008\\qe008_%03d',
              14: 'effect\\efl\\qe\\qe014\\qe014_%03d'}


@contextlib.contextmanager
def with_paths():
    """Dah'ren's model() names its files from its module globals (P, GU, EM4, P4): this package's, for the call"""
    keys = ('P', 'GU', 'EM4', 'P4')
    old = {k: getattr(DM, k) for k in keys}
    for k, v in zip(keys, (P, GU, EM4, P4)): setattr(DM, k, v)
    try:
        yield
    finally:
        for k, v in old.items(): setattr(DM, k, v)


def check_donor_pair(D):
    """the small-monster data rules on the donor's own 4U pair (Zamite = 4U em072): GU's files == ours (C)"""
    d4 = emdata4u.load_4u(DONOR_4U)
    assert emdata4u.attackdata_small(d4['etd']) == D[('enemy\\hit_data\\%s_attackdata' % DONOR, 0x70BB64BA)]
    assert emdata4u.hitsize(d4['etd']) == D[('enemy\\hit_data\\%s_hitsize' % DONOR, 0x5653C1B0)]
    assert emdata4u.bodydata(d4['emd'], 8) == D[('enemy\\body_data\\%s_bodydata' % DONOR, T['BDD'])]
    assert emdata4u.bodydata(d4['emd'], 9) == D[('enemy\\cam_body_data\\%s_cambodydata' % DONOR, T['BDD'])]


def data_files(mod4, notes):
    d4 = emdata4u.load_4u(EM4)
    ids = {i for i in range(256) if mod4['remap'][i] != 255}
    out = {26: ('enemy\\hit_data\\%s_attackdata' % GU, 0x70BB64BA, emdata4u.attackdata_small(d4['etd'])),
           28: ('enemy\\hit_data\\%s_hitsize' % GU, 0x5653C1B0, emdata4u.hitsize(d4['etd'])),
           30: ('enemy\\body_data\\%s_bodydata' % GU, T['BDD'], emdata4u.bodydata(d4['emd'], 8)),
           31: ('enemy\\cam_body_data\\%s_cambodydata' % GU, T['BDD'], emdata4u.bodydata(d4['emd'], 9))}
    bad = sorted({b for b in DA.hts_bones(out[28][2])} - ids - {255})
    assert not bad, 'hitsize names bones missing from the model: %s' % bad
    for k in (30, 31):
        b = out[k][2]
        n = struct.unpack_from('<I', b, 8)[0]
        bad = {struct.unpack_from('<H', b, 16 + 44 * i + o)[0] for i in range(n) for o in (0, 2)} - ids - {0xFFFF, 0}
        assert not bad, 'field %d names bones missing from the model: %s' % (k, sorted(bad))
    for k, kind, typ in ((32, 'dtbase', T['DTB']), (33, 'dttune', 0x48E8AC29)):
        pre = os.path.join(DT_DIR, '%s.bin' % kind)
        assert os.path.exists(pre), 'run build.py step dt first (%s)' % pre
        out[k] = ('enemy\\%s\\%s_%s' % ('dt_base' if k == 32 else 'dt_tune', GU, kind), typ, open(pre, 'rb').read())
    notes.append('data: %d attack records (small rule), %d hitsize groups, bodydata %d / cambodydata %d records' % (
        struct.unpack_from('<I', out[26][2], 8)[0], struct.unpack_from('<I', out[28][2], 8)[0],
        struct.unpack_from('<I', out[30][2], 8)[0], struct.unpack_from('<I', out[31][2], 8)[0]))
    return out


def visibility_xfs(emd, donor_xfs, groups, notes):
    assert struct.unpack_from('<I', emd, 0x88)[0] == 0, '4U visibility rows appeared: use emdata4u.part_rows'
    r, states = emdata4u.parse_xfs_states(donor_xfs)
    data, nobj = emdata4u.xfs_states([[(g, True) for g in groups]] * len(states))
    head = bytearray(donor_xfs[:r])
    struct.pack_into('<I', head, 8, nobj)
    notes.append('XFS: %d states, every group visible %s (no 4U rows)' % (len(states), groups))
    return bytes(head) + data


def cmd_table(S, img, notes):
    lens = img[emc.LEN_TABLE:emc.LEN_TABLE + emc.LEN_COUNT]
    g = emc.to_gu(S[(P4 + 'data\\%s_cmd' % EM4, T['EMC'])])
    ver, groups = emc.parse(g)
    cases = [t for gr in groups for s in gr for t in emc.tokens(s, lens) if t[0] == 0x2a and len(t) == 3]
    assert [bytes(t) for t in cases] == [b'\x2a\x01\x02'], cases     # the docstring's single stage-2 case
    assert not any(t[0] == 0x46 for gr in groups for s in gr for t in emc.tokens(s, lens)), 'op 0x46'
    notes.append('command table: %d groups, 4U em062_cmd as is (stage case 2 only: the else body runs on 26)' %
                 len(groups))
    return g


def ground_rows():
    """module/ems049_fx.c k_ground as [(id, flags, joint, off x, y, z, rot x, y, z)] (asserted against the MEF)"""
    src = open(os.path.join(MON, 'module', 'ems049_fx.c'), encoding='utf-8').read()
    body = re.search(r'\} k_ground\[\] = \{(.*?)\n\};', src, re.S).group(1)
    rows = re.findall(r'\{(\d+), (0x[0-9a-f]+), (-?\d+), \{(-?\d+), (-?\d+), (-?\d+)\}, \{(-?\d+), (-?\d+), (-?\d+)\}\}',
                      body)
    return [(int(r[0]), int(r[1], 16)) + tuple(int(v) for v in r[2:]) for r in rows]


def effects(notes):
    S = efl4u2gu.sources(SRC, [])
    mef_path = 'effect\\mef\\em\\%s_0' % EM4
    mef = efl4u2gu.mef_records(S[(mef_path, T['MEF'])])
    pel = 'effect\\pel\\em\\%su' % GU
    psl = 'effect\\psl\\enemy\\ems%03d\\%s\\mot\\%s_%%d' % (EM, GU, GU)
    ground = [r for r in mef if r['flags'] & efl4u2gu.MEF_GROUND]
    want = [(r['id'], r['flags'], r['joint']) + tuple(round(v) for v in r['pos'] + r['rot']) for r in ground]
    assert all(v == round(v) for r in ground for v in r['pos'] + r['rot']), 'a ground record k_ground cannot hold'
    assert ground_rows() == want, ('k_ground (module/ems049_fx.c) differs from the MEF ground records', want)
    spec = dict(arc=SRC, stage_unpacked=[], mef=mef_path, em_efl='effect\\efl\\em\\%s\\none_' % EM4,
                groups=EFX_GROUPS, extra=shots_delex.effect_records(S, {r['id'] for r in mef}),
                lmts=[(P4 + 'mot\\%s_%d' % (EM4, b), psl % b) for b in BANKS], pel=pel,
                soil=DM.area_soil(notes), list2=None,
                world={r['id'] for r in ground})   # 2026-12-13: posted on the sand by module/ems049_fx.c
    log = []
    out = efl4u2gu.effect_set(spec, log)
    notes.append('effects: %d entries, %d MEF records' % (len(out), len(mef)))
    notes.extend('  code post %d: %s scale %g (%s); 4U uShell001 kind %d %s' % (
        rid, shots_delex.CODE_FX_EFL[rid], shots_delex.SCALE, how, shots_delex.KIND, src)
        for rid, _, _, how, src in shots_delex.CODE_FX)
    notes.extend('  ' + l for l in log if not l.startswith('EFL '))
    slot2 = [r['id'] for r in mef if r['slot'] == 2]
    notes.append('MEF slot mode 2 (repeat interval, not mapped: the tail\'s end mode): ids %s' % slot2)
    notes.append('MEF ground-flag records (4U: placed on the ground every frame): world records (no joint, offset or '
                 'rotation), posted and moved by module/ems049_fx.c at 4U\'s point: %s' % [r['id'] for r in ground])
    out[(pel, efl4u2gu.T['PEL'])], ids = DA.pel_slot_end(out[(pel, efl4u2gu.T['PEL'])],
                                                         {r['id'] for r in mef if r['slot'] == 1})
    fields = {17: (pel, efl4u2gu.T['PEL'])}
    fields.update({18 + b: (psl % b, efl4u2gu.T['PSL']) for b in BANKS})
    return [(p, t, d) for (p, t), d in out.items()], fields


def sound(rom, notes):
    spec = dict(name=EM4, src=SRC, p4_wave='sound\\se\\em\\%s\\wave\\' % EM4, pg_wave='sound\\se\\ems\\%s\\wav\\' % GU,
                p4_bank='sound\\se\\em\\%s\\snd_%s' % (EM4, EM4), pg_bank='sound\\se\\ems\\%s\\snd_%s' % (GU, GU),
                p4_call='sound\\call\\em\\%s' % EM4, pg_call='sound\\call\\ems\\ems%03d' % EM,
                donor_arc='/nativeNX/arc/enemy/%s.arc' % DONOR, donor_name='GU Zamite', donor_extra=False)
    log = []
    out = snd4u2gu.monster_entries(spec, rom=rom, log=log)
    snd4u2gu.verify(out, spec)
    notes.extend(log)
    return out, {12: (spec['pg_call'], snd4u2gu.TG['CALL']), 13: (spec['pg_bank'], snd4u2gu.TG['REQ'])}


def carves(exe):
    """{field: hagi bytes}: 4U carve point 0 of em062 per rank (hagi4u), the other ranks GU's filler"""
    rec = hagi4u.carve_record_4u(exe, EM4U, 0)
    out = {f: hagi4u.filler() for f in HAGI}
    for rank, a in zip((1, 2, 3), hagi4u.record_4u(exe, rec)[:3]):
        t = hagi4u.table_4u(exe, a)
        assert t and all(k in CARVE_4U_GU for _, _, k in t), (rank, t)
        out[RANK_FIELD[rank]] = hagi4u.hagi([[(n, c, CARVE_4U_GU[k]) for n, c, k in t]], {})
    return out


def main():
    me = alloc.monster(NAME)
    assert me['em_id'] == 0x1000 | EM and me['donor_index'] == DONOR_INDEX, 'allocations.toml [[monster]] delex'
    img = open(paths.GU_MAIN, 'rb').read()
    rom = RomFS(paths.GU_ROMFS)
    _, dents = arcpack.read(rom.read('/nativeNX/arc/enemy/%s.arc' % DONOR))
    D = {(p, t): d for p, t, d in dents}
    dhash = {(DA.phash(p), t): (p, t) for p, t, _ in dents}
    dman = DA.manifest_of(img, DONOR_INDEX)
    dfield = {k: (fid,) + dhash[DA.fileid_entry(img, fid)] for k, fid in enumerate(dman) if fid >= 0}
    assert all(v == -1 for v in dman if v < 0), 'donor special fields'
    check_donor_pair(D)
    _, src = arcpack.read(open(SRC, 'rb').read())
    S = {(p, t): d for p, t, d in src}
    notes, own, ext = ['small-monster data rules checked on the donor\'s 4U pair (Zamite = %s)' % DONOR_4U], {}, []

    with with_paths():
        ents, mod4 = DM.model(S, rom, notes)
    ext += ents
    own[0] = (P + 'mod\\' + GU, T['MOD'])
    for b in BANKS:
        own[4 + b] = (P + 'mot\\%s_%d' % (GU, b), T['LMT'])
        ext.append(own[4 + b] + (S[(P4 + 'mot\\%s_%d' % (EM4, b), T['LMT'])],))
    own[37] = ('enemy\\cmd_tbl\\%s_cmdtbl' % GU, T['EMC']); ext.append(own[37] + (cmd_table(S, img, notes),))
    fx, fxf = effects(notes)
    ext += fx; own.update(fxf)
    snd, sndf = sound(rom, notes)
    ext += snd; own.update(sndf)
    groups = sorted({x['group'] for x in mod4['mesh_list']})
    emd = emdata4u.load_4u(EM4)['emd']
    own[3] = (P + 'mod\\' + GU, T['XFS'])
    ext.append(own[3] + (visibility_xfs(emd, D[dfield[3][1:]], groups, notes),))
    for k, (path, typ, d) in data_files(mod4, notes).items():
        own[k] = (path, typ); ext.append((path, typ, d))
    for k in RENAMED:
        _, path, typ = dfield[k]
        new = path.replace(DONOR, GU)
        assert new != path, path
        own[k] = (new, typ); ext.append((new, typ, D[(path, typ)]))
    notes.append('placeholders (donor %s, renamed, G): fields %s' % (DONOR, RENAMED))
    hg = carves(hagi4u.exe())
    for k in HAGI:
        _, path, typ = dfield[k]
        own[k] = (path.replace(DONOR, GU), typ); ext.append(own[k] + (hg[k],))
    notes.append('carves: 4U em062 carve point 0 (fields 47 / 48 / 50; 46 / 49 GU filler)')
    # ---- the spit's shell (shots_delex.py): its family (the def = the extra 'shell00'), the facts its module names
    code4 = shots_delex.code_4u()
    assert mod4['remap'][shots_delex.JOINT] != 255, 'the model has no joint %d (the spit\'s start)' % shots_delex.JOINT
    req = [d for p, t, d in snd if t == snd4u2gu.TG['REQ']]
    assert len(req) == 1 and shots_delex.SND_HIT in {e[0] & 0xFFFF for e in snd4u2gu.reqgu_parse(req[0])['ents']}, \
        'the spit\'s impact sound %d is not in Delex\'s request' % shots_delex.SND_HIT
    fam = shots_delex.shell_family(rom, code4, notes)
    sdef = [x for x in fam if x[1] == shots_delex.T_SHELL][0]
    extras = [('shell00', (sdef[0], sdef[1]), sdef[2])]
    ext += [x for x in fam if x[1] != shots_delex.T_SHELL]
    data = {}
    for path, typ, d in ext + [x[1] + (x[2],) for x in extras]:
        assert data.get((path, typ), d) == d, 'two different files at %s' % path
        data[(path, typ)] = d

    # ---- manifest: own fields in OWN_ORDER (phase 2's four first, IDs kept), then the extras; the donor's kept files
    base, last = me['file_ids']
    manifest, src_of, new_files, extra_ids = [-1] * 51, {}, [], {}
    assert set(own) <= set(OWN_ORDER), sorted(set(own) - set(OWN_ORDER))
    for k in [k for k in OWN_ORDER if k in own]:
        fid = base + len(new_files)
        new_files.append((fid,) + own[k]); manifest[k] = fid; src_of[k] = 'own'
    for name, key, _ in extras:
        fid = base + len(new_files)
        new_files.append((fid,) + key); extra_ids[name] = fid
    assert [manifest[k] for k in (0, 4, 6, 7)] == list(range(base, base + 4)), 'phase 2 file IDs moved'
    assert base + len(new_files) - 1 <= last, 'file IDs past the range (%d files)' % len(new_files)
    shot_c = open(os.path.join(MON, 'module', 'ems049_shot.c'), encoding='utf-8').read()
    assert extra_ids['shell00'] == shots_delex.SHELL_FILE_ID and \
        '#define DLX_SHELL_FILE 0x%xu' % extra_ids['shell00'] in shot_c, \
        'shell family def at 0x%x: set ems049_shot.c DLX_SHELL_FILE and shots_delex.SHELL_FILE_ID to it' % \
        extra_ids['shell00']
    for rid, name in zip([r[0] for r in shots_delex.CODE_FX], ('FLIGHT', 'WALL', 'GROUND', 'GROUND6')):
        assert 'DLX_EFX_%s = %d,' % (name, rid) in shot_c, 'ems049_shot.c DLX_EFX_%s != %d' % (name, rid)
    assert '#define DLX_SND_HIT    %du' % shots_delex.SND_HIT in shot_c and \
        '#define DLX_JOINT      %du' % shots_delex.JOINT in shot_c, 'ems049_shot.c DLX_SND_HIT / DLX_JOINT'
    for k in KEPT:
        manifest[k] = dfield[k][0]; src_of[k] = 'donor %s (original path + file ID)' % DONOR
    byid = {fid: (p, t) for fid, p, t in new_files}
    drop = {(dfield[k][1], dfield[k][2]) for k in dfield if k not in KEPT}
    drop |= {(p, t) for p, t, _ in dents if p.startswith('enemy\\ems044\\ems044_00\\mod\\') or
             p.startswith('enemy\\ems044\\ems044_00\\mot\\')}
    seen, ents = set(), []
    for key in [byid[manifest[k]] for k in range(51) if manifest[k] >= 0 and k not in KEPT] + \
            [(p, t) for p, t, _ in ext] + [x[1] for x in extras]:     # the family's def after its files
        if key in seen: continue
        seen.add(key); ents.append(key + (data[key],))
    rank = {T['TEX']: 0, T['MRL']: 1, T['MOD']: 2}
    ents.sort(key=lambda e: rank.get(e[1], 3))
    have = {(p, t) for p, t, _ in ents}
    ents += [(p, t, d) for p, t, d in dents if (p, t) not in drop and (p, t) not in have]
    ents = snd4u2gu.sound_order(ents)              # every bank after its waves, the request after its banks
    notes.append('arc: %d own files + %d donor chain files; sound in GU\'s arc order (sound_order)' % (
        len(have), len(ents) - len(have)))

    # ---- verify before writing anything
    arc = arcpack.build(ents)
    ver, back = arcpack.read(arc)
    assert ver == 0x11 and len(back) == len(ents)
    assert len({(p, t) for p, t, _ in back}) == len(back), 'duplicate entries'
    present = {(DA.phash(p), t) for p, t, _ in back}
    for k in range(51):
        fid = manifest[k]
        if fid < 0: continue
        ht = (DA.phash(byid[fid][0]), byid[fid][1]) if fid in byid else DA.fileid_entry(img, fid)
        assert ht in present, 'field %d (0x%x) not in the arc' % (k, fid)
    pos = {(p, t): i for i, (p, t, _) in enumerate(back)}
    for p, t, d in back:
        if t == T['MOD'] and p.startswith(P): modlib.parse(d)
        if t == T['TEX'] and p.startswith(P): tex.decode(d)
        if t == snd4u2gu.TG['BANK']:
            assert all(pos.get((w, wt), -1) < pos[(p, t)] for w, wt, _ in snd4u2gu.bank_parse(d)['ents']), p

    # ---- write
    out = os.path.join(MON, 'romfs/nativeNX/arc/enemy/%s.arc' % GU)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'wb').write(arc)
    fields = []
    for k in range(51):
        fid = manifest[k]
        if fid == -1:
            fields.append(dict(field=k, kind=DA.FIELD_KIND.get(k, ''), file_id=-1)); continue
        p, t = byid[fid] if fid in byid else dhash[DA.fileid_entry(img, fid)]
        fields.append(dict(field=k, kind=DA.FIELD_KIND.get(k, ''), file_id='0x%x' % fid, path=p, type='0x%08x' % t,
                           source=src_of.get(k, '')))
    json.dump(dict(monster='%s (Delex, 4U %s)' % (GU, EM4), entry=NAME, donor=DONOR, phase=3,
                   file_id_base='0x%x' % base, file_count=len(new_files), manifest=fields,
                   extra={k: '0x%x' % v for k, v in extra_ids.items()},
                   files=[dict(file_id='0x%x' % f, path=p, type='0x%08x' % t, path_hash='0x%08x' % DA.phash(p))
                          for f, p, t in new_files], notes=notes),
              open(os.path.join(HERE, '%s_manifest.json' % GU), 'w', encoding='utf-8'), indent=1)
    sec = portdata.Section('FILE')
    sec.u32(base, len(new_files), *[x & 0xFFFFFFFF for x in manifest])
    for fid, p, t in new_files:
        sec.u32(zlib.crc32(p.encode('ascii')) ^ 0xFFFFFFFF, t)
    print('wrote', portdata.write_section(NAME, sec))
    print('%s: %d entries, %.2f MB -> %s; own file IDs %d (0x%x..0x%x)' % (GU, len(back), len(arc) / 1e6, out,
                                                                          len(new_files), base, base + len(new_files) - 1))
    for n in notes: print('  ', n)


if __name__ == '__main__':
    main()
