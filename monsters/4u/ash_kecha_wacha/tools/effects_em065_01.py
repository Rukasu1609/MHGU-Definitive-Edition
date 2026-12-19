"""effects_em065_01.py : Ash Kecha Wacha's own MOTION effects for build_em065_01_arc.py (Emerald Congalala's
effects_em021_01.py route): its PEL u list 1 (manifest field 17, built by shots_em065_01.py + frenzy_arc) gets its 4U
motion records, its PSLs of motion banks 0 / 2 / 5 (fields 18 / 20 / 23) = GU's with its 4U slots, and its tied SE list
(field 15) = GU's + the ties of the slots it replaces. C = read in code / data, S = strong, G = guess.
4U = MH4U v1.1, GU = MHGU 1.4.

4U (C, em090.arc against em020.arc, 2026-12-10): 4U em090's motion banks are em020's but for the effect events (event
group 2) of six motions; every other motion names the same MEF ids in both. In those six Ash posts its own records of
its MEF em090_0 (em090's EFLs, which all differ from em020's: Ash's are the fire versions):
  bank 2 anims 77 / 78 / 80 (0x24d / 0x24e / 0x250, the shots) and 117 (0x275): Kecha posts 3 (em020_005, joint 131)
    and 10 (em020_004 element 1, the water at the mouth) (117: 7 / 10); Ash posts 3 (em090_005, 4 posts), 11 / 12
    (em090_012, joint 131) and its mouth fire 20..51 (em090_004 elements 0 / 1 on joint 131, one post each);
  bank 5 anim 40: Kecha 12 (em020_014, joint 52), Ash 10 (em090_014, joint 52, same placement);
  bank 0 anim 40 (Ash only): 61 = qe006_001 (common dust, kind 1 group 6) on joint 0 at frame 82;
  bank 3 anim 100: Ash 500 (qe006_001, joint 2) at 11, Kecha none.
GU (C): Kecha's PSLs (em065_00_0 / _2 / _3 / _5) are Capcom's conversion with GU ids: in anims 77 / 78 / 80 / 117
PEL u list-1 slots 200 (em065_00_004, joint 131, the rebuild of 4U 3: same first frame 15 in anim 77, S) and 210 /
210 / 211 (em065_00_003 mask 1, joint 131, the rebuild of 4U 10: 112..155 against 117..160 in anim 77, S); in bank 5
anim 40 slot 301 (em076_00_004 on joint 51: Capcom's stand-in for 4U 12, the other two slots 290 / 300 = 4U 8 / 9,
same placement, C); bank 3 anim 100 already has PEL c 50 (cm202_020) at 10 (Ash's 500 at 11: nothing to add); bank 0
has no entry 40 (GU's bank ends at 38).
Built (the motions where Ash's 4U events differ from Kecha's follow Ash's 4U events; every other motion keeps GU's
Kecha effects, the rule "GU effects on the same animation"):
  - PEL u list 1 + Ash's records 3, 10, 11, 12, 20..51 (efl4u2gu.pel_record, motion=True, mef_rotation=True: the
    MEF flag rules every port uses) on its 4U EFLs em090_004 / _005 / _012 / _014 under their 4U paths (converted);
  - bank 2 anims 77 / 78 / 80 / 117: GU's slots 200 / 210 / 211 out (Kecha's mouth water, which 4U Ash does not post
    there), Ash's slots in at 4U's frames; GU's kind-3 slots (common effects, 4U 102 / 302 in both) kept;
  - bank 5 anim 40: slot 301 out, Ash's 10 in at 4U's frames;
  - bank 0 anim 40: a new entry, 4U 61 as PEL c 60 (cm202_001) at frame 82: GU's environment effect for 4U's
    qe006_001 (S: Capcom converted Kecha's 20 qe006_001 posts to PEL c 60 ten times, 50 five times, 90 / 350 / 3000
    once each; the user's rule: dust from GU);
  - tied SE: GU ties request 202 to list-1 id 210 and 205 to 211 (C, GU em065_00u's tied SE list), the shot / breath
    sounds of these motions (4U plays them from the shells' code; GU moved them onto the mouth effect). With 210 / 211
    out of the four motions, Ash's tied SE list ties 202 to every element-0 fire record (one per spit: 20 21 22 /
    30 31 32 / 40 41 42 / 50) and 205 to every element-1 one (25 26 27 / 35 36 37 / 45 46 47 / 51), as GU posts
    210 / 211 once per spit (C: three posts in each of anims 77 / 78 / 80; tying only the first record left spits 2
    and 3 silent, a player's report 2026-12-17); the sounds start 3..5 frames from GU's frame (4U's timing).
Checked (C, 2026-12-10): outside these motions the only shared id whose em090 record differs is 4 (em090_006, ground
dust on common textures) in bank 2 anim 67; GU's own dust (PEL u 230) stays there (dust from GU). notes/plan.md item 7.
"""
import os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import efl4u2gu as E   # noqa: E402
import lmt             # noqa: E402

BS = '\\'
T_PEL, T_EFL, T_PSL, T_LMT, T_MEF, T_PTS = E.T['PEL'], E.T['EFL'], 0x254309C9, 0x76820D81, E.T['MEF'], 0x4541367C
PEL_U = BS.join(['effect', 'pel', 'em', 'em065_01u'])
MEF_4U = BS.join(['effect', 'mef', 'em', 'em090_0'])
MEF_KECHA = BS.join(['effect', 'mef', 'em', 'em020_0'])
LMT_4U = BS.join(['enemy', 'em090', 'mot', 'em090_%d'])
LMT_KECHA = BS.join(['enemy', 'em020', 'mot', 'em020_%d'])
EFL_4U = BS.join(['effect', 'efl', 'em', 'em090', 'em090_%03d'])
PSL_GU = BS.join(['effect', 'psl', 'enemy', 'em065', 'em065_00', 'mot', 'em065_00_%d'])
PSL_OURS = BS.join(['effect', 'psl', 'enemy', 'em065', 'em065_01', 'mot', 'em065_01_%d'])
PTS_GU, PTS_OURS = BS.join(['sound', 'pts', 'em', 'em065_00u']), BS.join(['sound', 'pts', 'em', 'em065_01u'])
PSL_FIELD = {0: 18, 2: 20, 5: 23}                # manifest fields 18..23 = PSLs of banks 0..5
LMT_FIELD = {0: 4, 2: 6, 5: 9}                   # fields 4..9 = motion lists 0..5
PTS_FIELD = 15
KIND_U1, KIND_C1 = 4, 3                          # PSL kinds: PEL u list 1 / PEL c list 1 (C, GU's own PSLs)
ENTRY_DATA = 0x144
# its MEF records that go into PEL u list 1 (all on its own em090 EFLs, kind 5 group 90)
ASH_IDS = (3, 10, 11, 12) + tuple(range(20, 23)) + tuple(range(25, 28)) + tuple(range(30, 33)) + \
    tuple(range(35, 38)) + tuple(range(40, 43)) + tuple(range(45, 48)) + (50, 51)
# (bank, anim): (4U em020 ids, 4U em090 ids, GU slot ids taken out) (C for the 4U id sets, S for GU's slots)
MOTIONS = {(2, 77): ({3, 10, 11, 1100}, {3, 11, 20, 21, 22, 25, 26, 27, 1100}, {200, 210, 211}),
           (2, 78): ({3, 10, 11, 102, 302, 1100}, {3, 12, 30, 31, 32, 35, 36, 37, 102, 302, 1100}, {200, 210, 211}),
           (2, 80): ({3, 10, 11, 1100}, {3, 11, 40, 41, 42, 45, 46, 47, 1100}, {200, 210, 211}),
           (2, 117): ({7, 10}, {3, 12, 50, 51}, {200, 210, 211}),
           (5, 40): ({8, 9, 12}, {8, 9, 10}, {301})}
# GU PEL u slots that stay: bank 5 anim 40's 290 / 300 = 4U 8 / 9, which both post (same placement, C)
KEPT = {(5, 40): {290, 300}}
OWN_MOTION = (0, 40)                            # bank 0 anim 40 (Ash only): 4U 61 at frame 82
OWN_MOTION_4U, OWN_MOTION_GU = 61, 60            # 4U qe006_001 -> GU PEL c 60 (Capcom's most common conversion, S)
QE006_001 = (1, 6, 1)                            # MEF kind, group, file of 4U's common dust
# GU's tied SE rows of the slots taken out (C) and the Ash fire records that carry them, one per spit (docstring)
PTS_TIES = {202: (210, (20, 21, 22, 30, 31, 32, 40, 41, 42, 50)), 205: (211, (25, 26, 27, 35, 36, 37, 45, 46, 47, 51))}
PTS_OBJ, PTS_UID, PTS_REQ = 60, 17, 33           # Emerald's effects_em021_01.py pts_rows layout (C there)


# ---- PSL / PEL / tied-SE helpers (Emerald Congalala's effects_em021_01.py, Red Khezu's PSL reader)
def psl_entries(d):
    assert d[:4] == b'PSL\0' and struct.unpack_from('<H', d, 4)[0] == 2, 'not a PSL v2'
    n = struct.unpack_from('<H', d, 6)[0]
    out = []
    for o in struct.unpack_from('<%dI' % n, d, 8):
        if not o:
            out.append(None); continue
        head = bytearray(d[o:o + 16])
        da = struct.unpack_from('<I', head, 8)[0]
        head[8:12] = bytes(4)
        nr, ra = struct.unpack_from('<II', d, da + ENTRY_DATA)
        out.append((bytes(head), d[da:da + ENTRY_DATA], [struct.unpack_from('<II', d, ra + 8 * k) for k in range(nr)]))
    return out


def psl_build(entries):
    n = len(entries)
    pos = (8 + 4 * n + 15) & ~15
    offs, blob = [], bytearray()
    for e in entries:
        if not e:
            offs.append(0); continue
        head, data, runs = e
        ent_at = pos + len(blob)
        data_at = ent_at + 16
        ev_at = data_at + len(data) + 8
        h = bytearray(head)
        struct.pack_into('<I', h, 8, data_at)
        blob += h + data + struct.pack('<II', len(runs), ev_at) + b''.join(struct.pack('<II', b, f) for b, f in runs)
        while len(blob) % 16: blob += b'\0'
        offs.append(ent_at)
    head = b'PSL\0' + struct.pack('<HH', 2, n) + struct.pack('<%dI' % n, *offs)
    return head + b'\0' * (pos - len(head)) + bytes(blob)


def expand(runs):
    out = []
    for b, f in runs: out += [b] * f
    return out


def compress(bits):
    runs = []
    for b in bits:
        if runs and runs[-1][0] == b: runs[-1][1] += 1
        else: runs.append([b, 1])
    return [tuple(r) for r in runs]


def slots(data):
    mask = struct.unpack_from('<I', data, 0)[0]
    return mask, list(struct.unpack_from('<32H', data, 4)), list(struct.unpack_from('<32I', data, 68))


def pack_slots(data, mask, ids, kinds):
    d = bytearray(data)
    struct.pack_into('<I', d, 0, mask)
    struct.pack_into('<32H', d, 4, *ids)
    struct.pack_into('<32I', d, 68, *kinds)
    return bytes(d)


def lmt_frames(d, i):
    o = lmt.anims(d)[i]
    assert o, ('no animation', i)
    return struct.unpack_from('<I', d, o + 8)[0]


def pts_rows(d):
    root = 0x18 + struct.unpack_from('<I', d, 0x14)[0]
    at = root + 8 + 8 + 6 + 4 + 8 + 5
    n = struct.unpack_from('<I', d, at)[0]
    first = at + 4
    assert first + PTS_OBJ * n == len(d) and struct.unpack_from('<I', d, 8)[0] == n + 2
    objs = [d[first + PTS_OBJ * k:first + PTS_OBJ * (k + 1)] for k in range(n)]
    assert all(struct.unpack_from('<HHI', o, 0)[1:] == (2 + k, 56) for k, o in enumerate(objs))
    return root, at, objs


def pts_row(o): return o[12], struct.unpack_from('<H', o, PTS_UID)[0], struct.unpack_from('<H', o, PTS_REQ)[0]


def pel_records(n, body):
    out, i = [], 0
    for _ in range(n):
        L = body[i]
        out.append(body[i:i + 1 + L + 162])
        i += 1 + L + 162
    assert i == len(body)
    return out


def pel_id(rec): return struct.unpack_from('<H', rec, 1 + rec[0] + 2 + 0x30)[0]


# ---- 4U facts
def events_4u(lmt_d, a):
    """{MEF id: [frames with its bit]} of event group 2 of animation a"""
    ev = E.lmt_events(lmt_d)[a]
    assert ev and ev[2], ('no 4U events', a)
    _, frames, remap, runs = ev
    bits = expand(runs)
    out = {}
    for k, r in enumerate(remap):
        if r: out[r] = out.get(r, []) + [(k, [f for f, v in enumerate(bits) if v >> k & 1])]
    return frames, out


def check_4u(S, K, notes):
    """the 4U facts (docstring), asserted; returns Ash's MEF records by id"""
    m9 = {r['id']: r for r in E.mef_records(S[(MEF_4U, T_MEF)])}
    m0 = {r['id']: r for r in E.mef_records(K[(MEF_KECHA, T_MEF)])}
    for i in ASH_IDS:
        r = m9[i]
        assert r['kind'] == 5 and r['grp'] == 90 and r['file'] in (4, 5, 12, 14), ('em090_0 record', i)
    assert all(m9[i]['file'] == 4 and m9[i]['joint'] == 131 and m9[i]['k'] in (0, 1) for i in ASH_IDS if i >= 20)
    assert not set(range(20, 52)) & set(m0), 'em020_0 has a mouth-fire id now'
    r61 = m9[OWN_MOTION_4U]
    assert (r61['kind'], r61['grp'], r61['file'], r61['joint']) == QE006_001 + (0,) and OWN_MOTION_4U not in m0
    for b in (0, 2, 3, 5):                       # the motions whose events differ: exactly those of MOTIONS + bank 0 40
        e9, e0 = E.lmt_events(S[(LMT_4U % b, T_LMT)]), E.lmt_events(K[(LMT_KECHA % b, T_LMT)])
        diff = [a for a in range(max(len(e9), len(e0)))
                if (e9[a] if a < len(e9) else None) != (e0[a] if a < len(e0) else None)]
        want = sorted(a for bb, a in MOTIONS if bb == b) + ([40] if b == 0 else []) + ([100] if b == 3 else [])
        assert diff == want, ('4U em090 / em020 event differences moved', b, diff)
    for (b, a), (ids0, ids9, _) in MOTIONS.items():
        assert set(events_4u(K[(LMT_KECHA % b, T_LMT)], a)[1]) == ids0, ('em020', b, a)
        assert set(events_4u(S[(LMT_4U % b, T_LMT)], a)[1]) == ids9, ('em090', b, a)
    fr, ev = events_4u(S[(LMT_4U % 0, T_LMT)], 40)
    assert set(ev) == {OWN_MOTION_4U} and fr == 93
    fr, ev = events_4u(S[(LMT_4U % 3, T_LMT)], 100)
    assert set(ev) == {500} and (m9[500]['kind'], m9[500]['grp'], m9[500]['file']) == QE006_001
    notes.append('effects (4U): em090 motion events differ from em020\'s in bank 2 anims 77 / 78 / 80 / 117, bank 5 '
                 'anim 40, bank 0 anim 40 (Ash only) and bank 3 anim 100 (500 = qe006_001: GU has PEL c 50 there)')
    return m9


# ---- builders
def ash_psl(bank, gu_psl, lmt_gu, S, notes):
    """GU's PSL of a bank with Ash's 4U slots in the motions of MOTIONS (docstring)"""
    ents = psl_entries(gu_psl)
    for (b, a), (_, ids9, out_ids) in sorted(MOTIONS.items()):
        if b != bank: continue
        frames, ev = events_4u(S[(LMT_4U % b, T_LMT)], a)
        assert frames == lmt_frames(lmt_gu, a), ('GU\'s animation length differs from 4U\'s', b, a)
        head, data, runs = ents[a]
        mask, ids, kinds = slots(data)
        gbits = expand(runs)
        gone = [k for k in range(32) if mask >> k & 1 and kinds[k] == KIND_U1 and ids[k] in out_ids]
        assert {ids[k] for k in gone} == out_ids, ('GU slots', b, a, [ids[k] for k in gone])
        assert all(kinds[k] in (KIND_U1, KIND_C1) for k in range(32) if mask >> k & 1)
        left = {ids[k] for k in range(32) if mask >> k & 1 and kinds[k] == KIND_U1 and k not in gone}
        assert left == KEPT.get((b, a), set()), ('GU PEL u slots left', b, a, left)
        for k in gone:
            mask &= ~(1 << k)
            ids[k], kinds[k] = 0, 0
            gbits = [v & ~(1 << k) for v in gbits]
        added = []
        mine = sorted((k4, r) for r, lst in ev.items() if r in ASH_IDS for k4, _ in lst)
        free = [k for k in range(32) if not mask >> k & 1]
        assert len(free) >= len(mine)
        on4 = expand(E.lmt_events(S[(LMT_4U % b, T_LMT)])[a][3])
        for (k4, r), kg in zip(mine, free):
            mask |= 1 << kg
            ids[kg], kinds[kg] = r, KIND_U1
            fs = [f for f in range(len(gbits)) if f < len(on4) and on4[f] >> k4 & 1]
            assert fs, ('4U slot past GU\'s last frame', b, a, r)
            for f in fs: gbits[f] |= 1 << kg
            added.append((r, fs[0]))
        ents[a] = (head, pack_slots(data, mask, ids, kinds), compress(gbits))
        notes.append('  PSL bank %d anim %d (%#x): GU slots %s out, Ash\'s 4U slots in (id, first frame) %s' % (
            b, a, 0x100 * b + a, sorted(out_ids), added))
    if bank == OWN_MOTION[0]:
        b, a = OWN_MOTION
        frames, ev = events_4u(S[(LMT_4U % b, T_LMT)], a)
        assert frames == lmt_frames(lmt_gu, a), ('its bank 0 anim 40 is not 4U\'s', frames)
        while len(ents) <= a: ents.append(None)
        assert ents[a] is None
        template = next(e for e in ents if e)[0]
        head = bytearray(template)
        struct.pack_into('<I', head, 0, frames)
        (k4, fs), = ev[OWN_MOTION_4U]
        gbits = [0] * (frames - 1)                # GU's runs total frames - 1
        for f in fs: gbits[f] |= 1
        ids, kinds = [0] * 32, [0] * 32
        ids[0], kinds[0] = OWN_MOTION_GU, KIND_C1
        ents[a] = (bytes(head), pack_slots(bytes(ENTRY_DATA), 1, ids, kinds), compress(gbits))
        notes.append('  PSL bank 0 anim 40: new entry, 4U %d (qe006_001) as PEL c %d at frames %s' % (
            OWN_MOTION_4U, OWN_MOTION_GU, fs))
    out = psl_build(ents)
    assert psl_entries(out) == ents, 'PSL round trip'
    return out


def ash_pts(gu, notes):
    """GU's tied SE list + rows tying 202 / 205 to Ash's fire records (docstring)"""
    root, at, objs = pts_rows(gu)
    new = []
    for req, (gid, mine) in sorted(PTS_TIES.items()):
        src = [o for o in objs if pts_row(o)[:2] == (1, gid)]
        assert len(src) == 1 and pts_row(src[0])[2] == req, ('GU tied SE row of list-1 id', gid)
        for i in mine:
            assert not [o for o in objs if pts_row(o)[:2] == (1, i)]
            o = bytearray(src[0])
            struct.pack_into('<H', o, 2, 2 + len(objs) + len(new))
            struct.pack_into('<H', o, PTS_UID, i)
            new.append(bytes(o))
    grow = PTS_OBJ * len(new)
    out = bytearray(gu) + b''.join(new)
    struct.pack_into('<I', out, 8, len(objs) + len(new) + 2)
    struct.pack_into('<I', out, at, len(objs) + len(new))
    for o in (root + 4, root + 8 + 8 + 6 + 4 + 4):                 # root size, mData object size
        struct.pack_into('<I', out, o, struct.unpack_from('<I', out, o)[0] + grow)
    _, _, objs2 = pts_rows(bytes(out))
    assert objs2[:len(objs)] == objs and len(objs2) == len(objs) + len(new)
    notes.append('  tied SE %s = GU em065_00u + rows %s' % (
        PTS_OURS, [(req, mine) for req, (_, mine) in sorted(PTS_TIES.items())]))
    return bytes(out)


def add(ents, S, K, gfile, gpath, notes):
    """its arc entries with its motion effects in: PEL u list 1 grown (its converted EFLs + resources put before it,
    the ones the arc has already kept), its PSLs and tied SE list at the end; {manifest field: (path, type)}"""
    m9 = check_4u(S, K, notes)
    pel_at = [k for k, (p, t, _) in enumerate(ents) if (p, t) == (PEL_U, T_PEL)]
    assert len(pel_at) == 1
    pel = ents[pel_at[0]][2]
    lists = E.pel_lists(pel)
    have1 = {pel_id(r) for r in pel_records(*lists[1])}
    assert not have1 & set(ASH_IDS), 'GU\'s PEL u list 1 has one of its ids'
    body1, new_efl, need = lists[1][1], {}, set()
    for i in ASH_IDS:
        r = m9[i]
        path = EFL_4U % r['file']
        if path not in new_efl:
            d4 = S[(path, T_EFL)]
            # 'hue' (looks pass 2026-12-10): the plain Intensity bake clamped the fire colours of em090_004 / _005 / _012
            # per channel (40 / 8 / 28 bytes differ from the hue bake: paler than 4U), as its shots in test 1
            new_efl[path] = E.convert_efl(d4, intensity='hue')
            assert not E.check_efl(new_efl[path])[1], path
            need |= set(E.efl_paths(d4))
        body1 += E.pel_record(path, r, S, motion=True, mef_rotation=True)
    out = pel[:8] + struct.pack('<I', lists[0][0]) + lists[0][1] + struct.pack('<I', lists[1][0] + len(ASH_IDS)) + \
        body1 + struct.pack('<I', lists[2][0]) + lists[2][1]
    back = E.pel_lists(out)
    assert back[0] == lists[0] and back[2] == lists[2] and back[1][0] == lists[1][0] + len(ASH_IDS)
    conv, log = {'TEX': {}, 'EAN': {}, 'MRL': {}, 'MOD': {}}, []
    E.resources(S, need, conv, log, {}, new_efl)
    assert not [l for l in log if 'MISSING' in l or 'NOT converted' in l], log
    res = [(p, E.T[k], conv[k][p]) for k in ('TEX', 'EAN', 'MRL', 'MOD') for p in sorted(conv[k])]
    have = {(p, t) for p, t, _ in ents}
    put = [e for e in res + [(p, T_EFL, d) for p, d in new_efl.items()] if (e[0], e[1]) not in have]
    k = pel_at[0]
    ents = ents[:k] + put + [(PEL_U, T_PEL, out)] + ents[k + 1:]
    notes.append('effects: PEL u list 1 + its 4U motion records %s on %s; %d files added (%s), %d kept from the shots / '
                 'aura' % (list(ASH_IDS), sorted(p.split(BS)[-1] for p in new_efl), len(put),
                           sorted(p.split(BS)[-1] for p, _, _ in put), len(res) + len(new_efl) - len(put)))
    fields = {}
    lmt_own0 = [d for p, t, d in ents if t == T_LMT and p.endswith('em065_01_0')]
    assert len(lmt_own0) == 1
    for bank, f in sorted(PSL_FIELD.items()):
        assert gpath(f) == (PSL_GU % bank, T_PSL), ('field %d is no longer GU\'s bank-%d PSL' % (f, bank))
        lmt_gu = lmt_own0[0] if bank == 0 else gfile(LMT_FIELD[bank])
        ents.append((PSL_OURS % bank, T_PSL, ash_psl(bank, gfile(f), lmt_gu, S, notes)))
        fields[f] = (PSL_OURS % bank, T_PSL)
    assert gpath(PTS_FIELD) == (PTS_GU, T_PTS), 'field 15 is no longer GU em065_00u\'s tied SE list'
    ents.append((PTS_OURS, T_PTS, ash_pts(gfile(PTS_FIELD), notes)))
    fields[PTS_FIELD] = (PTS_OURS, T_PTS)
    return ents, fields
