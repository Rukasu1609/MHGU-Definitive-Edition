"""effects_em001_01.py : Pink Rathian's motion bank 4 (manifest field 8) = GU em001_00_4 + six animations GU's Rathian
lacks, and its PSL (field 22) = GU's + their entries, for build_em001_01_arc.py (the phase-1 study 2026-12-01,
notes/plan.md "Motions and effects"; Red Khezu's effects_em003_01.py way).

Why (C): GU em001_00's banks hold 4U em001's slot counts (bank 4: 99 slots both), but bank 4 lacks 8 of 4U em001_4's
animations: 0x412, 0x413, 0x431..0x434, 0x43e, 0x43f (4U em003 ships em001's banks byte for byte). GU's handlers of her
own actions still ask for six of them: 7/80, 7/83, 7/88, 7/89 (d01444, modes 3..6: 0x431..0x434) and 7/113 / 7/114
(d067a4: 0x43e, 0x43f, 0x432, 0x434); without them those actions end at once (motion ffff). 0x412 / 0x413 serve only
Gold Rathian's 7/66 / 7/74 / 7/90 / 7/91 and GU-only actions: left out.
Tracks: GU's Gold Rathian (em001_02_4) holds all six with 4U's frames, loop and track keys (asserted): Capcom's GU
conversion, finer than 4U's (prompt point 12: GU's version where GU has the same motion). So her six = 4U's animations
(4U event blocks) spliced into GU Rathian's bank (lmt.splice), then GU Gold's tracks (lmt.with_tracks).
Effects (PSL, 4U's timing from the event group 2, the run lengths one frame short as GU's, efl4u2gu.build_psl):
  0x432 / 0x434: 4U em001_1 4011 / 4010 (grp 1 file 15 at joint 145, the same record as 4U 2010) at frame 14 and
    em001_1 4505 (grp 6 file 0 at joint 0) at frames 120 / 160 / 200;
  0x43e / 0x43f: em001_0 500 / 501 (grp 6 file 3 at joints 91 / 81) at frames 10 / 13;
  0x431 / 0x433: no 4U event (4U shows nothing there). GU's Gold posts GU's ground dust there (PEL c list-1 record 6,
    cm202_021 of the shared em001_00c, at frame 114: C). The user's rules (phase 3, 2026-12-01): dust is an environment
    effect and comes from GU, and where GU has the same animation GU's effects are used: her entries for these two =
    GU Gold's byte for byte (GOLD_PSL, asserted: PEL c list-1 records only, all in the shared em001_00c).
  -> GU PEL c list-1 records (PSL kind 3, shared em001_00c): 500 -> 2, 501 -> 3, 4505 -> 6 (Capcom's own maps: GU
  Rathian's PSL for 500 / 501, GU Gold's for 4505, C), 4010 / 4011 -> 6 (GU Rathian's PSL maps the identical 4U record
  2010 to 6, cm202_021 at joint 2: S). GU Gold's own entries for these motions use its PEL u records 531 / 532 (GU's
  common dust cm202_031 / 030) at frame 6 and 6 at frames 157 / 200 (GU's retiming), and none for 0x43e / 0x43f: not
  taken (4U's timing, prompt point 29; 531 / 532 are in Gold's own PEL u em001_02u only, not in GU Rathian's
  em001_00u her arc shares, and 551 / 552 of its entries are in no PEL of either arc). Her four posts there are GU's
  dust records already (record 6 / 2 / 3 of em001_00c).
Sound (C): motion sounds are the sound call's records keyed bank * 1000 + slot (tools/snd4u2gu.py); GU's shared call
sound\\call\\em\\em001 (field 12, Rathian's and Gold's) has records 4049..4052 / 4062 / 4063 (Capcom's, edited from 4U's
as every other key), and every request id they name is in GU em001_00's request (field 13): they play.
"""
import os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, os.path.join(ROOT, 'monsters', 'red_khezu', 'tools'))
import paths
sys.path.insert(0, paths.GU_PY)
import arcpack, efl4u2gu, lmt
from effects_em003_01 import call_ids, call_records, psl_build, psl_entries   # Red Khezu's PSL / sound call readers

BS = '\\'
SRC_4U = os.path.join(ROOT, 'dump', 'romfs', 'data', 'em003.arc')
LMT_4U = BS.join(['enemy', 'em001', 'mot', 'em001_4'])         # em003.arc ships em001's banks
GU_GOLD = '/nativeNX/arc/enemy/em001_02.arc'
LMT_GOLD = BS.join(['enemy', 'em001', 'em001_02', 'mot', 'em001_02_4'])
OWN_ANIMS = (0x31, 0x32, 0x33, 0x34, 0x3e, 0x3f)               # bank-4 slots (motions 0x431 ..)
GOLD_PSL = (0x31, 0x33)                                        # GU Gold's PSL entries taken byte for byte (GU's dust)
PSL_GOLD = BS.join(['effect', 'psl', 'enemy', 'em001', 'em001_02', 'mot', 'em001_02_4'])
BANK, LMT_FIELD, PSL_FIELD = 4, 8, 22                          # manifest fields 4..9 = motion lists 0..5, 18..23 = PSLs
CALL_FIELD, REQ_FIELD = 12, 13                                 # sound call, request (GU em001_00's, shared)
CALL_4U = BS.join(['sound', 'call', 'em', 'em001'])
LMT_OURS = BS.join(['enemy', 'em001', 'em001_01', 'mot', 'em001_01_4'])
PSL_OURS = BS.join(['effect', 'psl', 'enemy', 'em001', 'em001_01', 'mot', 'em001_01_4'])
T_LMT, T_PSL, T_CALL = 0x76820D81, 0x254309C9, 0x10EBE843
KIND_C1 = 3                                                    # PSL kind: PEL c list 1 (S: GU Rathian's own entries)
MEF_TO_PEL = {500: 2, 501: 3, 4505: 6, 4010: 6, 4011: 6}       # 4U MEF id -> GU em001_00c list-1 record (docstring)
CHECK_PEL = {2: 'effect\\cm\\cm202_002', 3: 'effect\\cm\\cm202_002', 6: 'effect\\cm\\cm202_021'}


def own_entry(anim, log):
    """the PSL entry of one of her 4U animations (lmt_events form), None without effects"""
    i, frames, remap, evs = anim
    mask, ids, kinds = 0, [0] * 32, [0] * 32
    for k, r in enumerate(remap or []):
        if not r: continue
        assert r in MEF_TO_PEL, ('4U id with no rule', hex(0x400 + i), r)
        mask |= 1 << k
        ids[k], kinds[k] = MEF_TO_PEL[r], KIND_C1
    if not mask or not evs: return None
    runs = [[b & mask, f] for b, f in evs]
    if sum(f for b, f in runs) == frames:                       # GU's runs total frames - 1 (build_psl)
        runs[-1][1] -= 1
        if runs[-1][1] <= 0: runs.pop()
    merged = []
    for b, f in runs:
        if merged and merged[-1][0] == b: merged[-1][1] += f
        else: merged.append([b, f])
    data = struct.pack('<I32H32I32I', mask, *ids, *kinds, *([0] * 32))
    head = struct.pack('<IHBBII', frames, 0, 32, 0, 0, 0)
    log.append('effects: motion %#x: PSL %s (4U %s)' % (0x400 + i, [(k, ids[k]) for k in range(32) if mask >> k & 1],
                                                        [r for r in remap if r]))
    return head, data, [tuple(r) for r in merged]


def pel_check(gfile):
    """her PEL c records exist in GU's shared em001_00c list 1 with the EFLs named above"""
    n, body = efl4u2gu.pel_lists(gfile(16))[1]
    at, recs = 0, {}
    for _ in range(n):
        ln = body[at]
        path = body[at + 1:at + 1 + ln].decode('ascii')
        rid = struct.unpack_from('<H', body, at + 1 + ln + 2 + 0x30)[0]
        recs[rid] = path
        at += 1 + ln + 2 + 160
    assert all(recs.get(k) == v for k, v in CHECK_PEL.items()), ('GU em001_00c list 1 changed', CHECK_PEL)


def sound_check(ents4, gfile, notes):
    """GU's shared sound call has records for her six motions, and GU em001_00's request every id they name"""
    import snd4u2gu
    call4 = [d for p, t, d in ents4 if p == CALL_4U and t == snd4u2gu.T4['CALL']]
    assert len(call4) == 1, '4U em003.arc sound call'
    c4, cg = call_records(call4[0]), call_records(gfile(CALL_FIELD))
    ids = {e[0] & 0xffff for e in snd4u2gu.reqgu_parse(gfile(REQ_FIELD))['ents']}
    keys = [BANK * 1000 + i for i in OWN_ANIMS]
    assert all(k in c4 and k in cg for k in keys), 'GU\'s sound call no longer has her motions\' records'
    used = {k: call_ids(cg[k]) for k in keys}
    assert all(i in ids for v in used.values() for i in v), ('request ids not in GU\'s request', used)
    notes.append('sound: GU\'s em001 sound call has records %s (Capcom\'s), their request ids all in GU em001_00\'s '
                 'request' % keys)


def effects(rom, gfile, notes):
    """([(path, type, data)], {manifest field: (path, type)}): her bank-4 motions and PSL (docstring)"""
    ents4 = arcpack.read(open(SRC_4U, 'rb').read())[1]
    A = {p: d for p, t, d in ents4 if t == T_LMT}
    sound_check(ents4, gfile, notes)
    pel_check(gfile)
    src = A[LMT_4U]
    gold = {p: d for p, t, d in arcpack.read(rom.read(GU_GOLD))[1] if t == T_LMT}[LMT_GOLD]
    gu_lmt, gu_psl = gfile(LMT_FIELD), gfile(PSL_FIELD)
    s4, ga = lmt.anims(src), lmt.anims(gu_lmt)
    assert len(ga) == len(s4) == 99, (len(ga), len(s4))
    lacks = [i for i in range(len(s4)) if s4[i] and not ga[i]]
    assert lacks == [0x12, 0x13] + list(OWN_ANIMS), ('GU em001_00_4 lacks other 4U animations now', lacks)
    out_lmt = lmt.splice(gu_lmt, src, [(i, i) for i in OWN_ANIMS])
    out_lmt = lmt.with_tracks(out_lmt, gold, [(i, i) for i in OWN_ANIMS])
    ents = psl_entries(gu_psl)
    assert psl_entries(psl_build(ents)) == ents, 'PSL round trip'
    assert not any(ents[i] for i in OWN_ANIMS if i < len(ents)), 'GU\'s PSL has entries for her slots'
    n0 = len(ents)
    ents += [None] * max(0, max(OWN_ANIMS) + 1 - len(ents))
    ev = efl4u2gu.lmt_events(src)
    log = []
    for i in OWN_ANIMS:
        ents[i] = own_entry(ev[i], log) if ev[i] and ev[i][2] else None
    gpsl = [d for p, t, d in arcpack.read(rom.read(GU_GOLD))[1] if t == T_PSL and p == PSL_GOLD]
    assert len(gpsl) == 1, 'GU em001_02.arc: its bank-4 PSL'
    ge = psl_entries(gpsl[0])
    for i in GOLD_PSL:
        assert ents[i] is None, ('4U posts something in %#x now' % (0x400 + i))
        e = ge[i]
        mask = struct.unpack_from('<I', e[1], 0)[0]
        ids = struct.unpack_from('<32H', e[1], 4)
        kinds = struct.unpack_from('<32I', e[1], 68)
        used = [(ids[k], kinds[k]) for k in range(32) if mask >> k & 1]
        assert used and all(kd == KIND_C1 and r in CHECK_PEL for r, kd in used), ('Gold PSL %#x' % (0x400 + i), used)
        ents[i] = e
        log.append('effects: motion %#x: GU Gold\'s PSL entry %s, runs %s (GU\'s dust, the environment rule)' % (
            0x400 + i, [r for r, _ in used], e[2]))
    out_psl = psl_build(ents)
    back, gu_ents = psl_entries(out_psl), psl_entries(gu_psl)
    assert len(back) == max(n0, max(OWN_ANIMS) + 1) and all(back[i] == gu_ents[i] for i in range(n0)
                                                             if i not in OWN_ANIMS), 'GU\'s PSL entries changed'
    notes.append('motions bank 4: GU em001_00_4 + 4U\'s animations %s (4U events) with GU em001_02_4\'s tracks; PSL: '
                 'GU\'s %d entries grown to %d with hers' % ([hex(0x400 + i) for i in OWN_ANIMS], n0, len(back)))
    notes.extend(log)
    return [(LMT_OURS, T_LMT, out_lmt), (PSL_OURS, T_PSL, out_psl)], {LMT_FIELD: (LMT_OURS, T_LMT),
                                                                    PSL_FIELD: (PSL_OURS, T_PSL)}
