"""effects_em002_01.py : Azure Rathalos' motion bank 4 (manifest field 8) = GU em002_00_4 + the one 4U animation GU's
Rathalos lacks that his actions ask for, for build_em002_01_arc.py (Pink Rathian's effects_em001_01.py way; scratchpad
ap/p2/az/mot.py, m407.py).

Why (C): GU em002_00's bank 4 holds 69 slots against 4U em002_4's 100 (em004.arc ships em002.arc's banks byte for
byte), and lacks 0x407, 0x40c..0x40f, 0x426, 0x427, 0x445 and 0x463 of 4U's (banks 0..3, em001_00's, lack nothing).
GU's handlers of the actions only he starts (variant 1 of species 2: 2/4, 3/27, 4/18, 4/19, 4/22, 7/12, 7/17, 7/78,
7/95, 7/105, 7/111, 7/112; GU's Rathalos never runs them) ask for one of them: 3/27 (cfa064: 0x101, then 0x407 at
cfa110) and 4/22 (cff4dc: 0x407 at cff51c), with no species or variant test; without it both end at once (motion ffff).
4U's 3/27 plays 0x101 then 0x407 too (0x6d7d74, literals 0x6d7ef8 / 0x6d7efc). The others: 2/4 (cf7168) takes
0x41f..0x422 for species 2 (0x40c..0x40f are Rathian's), 7/112 (d061b4) 0x444 / 0x416 for variant 1 (0x445 / 0x426
are Silver's and Dreadking's): all in GU's bank.
Tracks: GU's Silver Rathalos (em002_02_4) holds 0x407 with 4U's frames, loop and track keys (asserted by
lmt.with_tracks): Capcom's GU conversion, finer than 4U's (prompt point 12). So his 0x407 = 4U's animation (its 4U event
block) spliced into GU Rathalos' bank (lmt.splice), then GU Silver's tracks.
Effects: 4U's event block of 0x407 names no MEF record (C: one run of 139 frames, mask 0), so 4U shows nothing there.
GU's Silver and Dreadking post GU's ground dust cm202_021 (PEL c list-1 record 31, shared em002_00c) at frame 33 of
0x407 (C). The user's rules (phase 3, 2026-12-01): dust, sand and stones are environment effects and come from GU, and
where GU has the same animation GU's effects are used; so his PSL (field 22, his own) = GU Rathalos' PSL 4 + Silver's
slot-7 entry byte for byte (asserted: it names only PEL c list-1 records of the em002_00c his arc shares, which is
byte-equal in Silver's arc).
Sound (C): the sound call record 4007 (bank * 1000 + slot, tools/snd4u2gu.py) is in GU's shared call sound\\call\\em\\
em002 (field 12, Rathalos', Silver's and Dreadking's), and every request id it names is in GU em002_00's request
(field 13): it plays.
"""
import os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, os.path.join(ROOT, 'monsters', 'red_khezu', 'tools'))
import paths
sys.path.insert(0, paths.GU_PY)
import arcpack, efl4u2gu, lmt
from effects_em003_01 import call_records, psl_build, psl_entries   # Red Khezu's PSL / sound call readers

BS = '\\'
SRC_4U = os.path.join(ROOT, 'dump', 'romfs', 'data', 'em004.arc')
LMT_4U = BS.join(['enemy', 'em002', 'mot', 'em002_4'])         # em004.arc ships em002's banks
GU_SILVER = '/nativeNX/arc/enemy/em002_02.arc'
LMT_SILVER = BS.join(['enemy', 'em002', 'em002_02', 'mot', 'em002_02_4'])
OWN_ANIMS = (0x07,)                                            # bank-4 slots (motion 0x407)
GU_LACKS = [0x07, 0x0c, 0x0d, 0x0e, 0x0f, 0x26, 0x27, 0x45, 0x63]
BANK, LMT_FIELD, PSL_FIELD = 4, 8, 22                          # manifest fields 4..9 = motion lists 0..5, 18..23 = PSLs
CALL_FIELD, REQ_FIELD = 12, 13                                 # sound call, request (GU em002_00's, shared)
CALL_4U = BS.join(['sound', 'call', 'em', 'em001'])          # 4U's one call of the Rath class (em004.arc ships it)
LMT_OURS = BS.join(['enemy', 'em002', 'em002_01', 'mot', 'em002_01_4'])
PSL_OURS = BS.join(['effect', 'psl', 'enemy', 'em002', 'em002_01', 'mot', 'em002_01_4'])
PSL_SILVER = BS.join(['effect', 'psl', 'enemy', 'em002', 'em002_02', 'mot', 'em002_02_4'])
PEL_C = BS.join(['effect', 'pel', 'em', 'em002_00c'])
GU_RATHALOS = '/nativeNX/arc/enemy/em002_00.arc'
T_LMT, T_PSL, T_PEL = 0x76820D81, 0x254309C9, 0x5A525C16
KIND_C1 = 3                                                    # PSL kind: PEL c list 1 (Pink Rathian's effects_em001_01)


def call_events(r):
    """[(frame, command, request id or None)] of a sound call record (Red Khezu's call_ids layout): command 0x163 posts
    request values[0] (S); the record's other commands (0x15e here, 40 of the call's 1062 events) are left unread"""
    out = []
    for k in range(struct.unpack_from('<H', r, 4)[0]):
        fr, off = struct.unpack_from('<II', r, 16 + 8 * k)
        c = off + struct.unpack_from('<I', r, off + 4)[0]
        cmd, pc = struct.unpack_from('<HH', r, c)
        out.append((fr, cmd, struct.unpack_from('<H', r, c + 4 + 4 * pc)[0] if cmd == 0x163 and pc else None))
    return out


def sound_check(ents4, gfile, notes):
    """GU's shared sound call has records for his added motion, and GU em002_00's request every id they post"""
    import snd4u2gu
    call4 = [d for p, t, d in ents4 if p == CALL_4U and t == snd4u2gu.T4['CALL']]
    assert len(call4) == 1, '4U em004.arc sound call'
    c4, cg = call_records(call4[0]), call_records(gfile(CALL_FIELD))
    ids = {e[0] & 0xffff for e in snd4u2gu.reqgu_parse(gfile(REQ_FIELD))['ents']}
    keys = [BANK * 1000 + i for i in OWN_ANIMS]
    assert all(k in c4 and k in cg for k in keys), 'GU\'s sound call no longer has his motion\'s record'
    used = {k: call_events(cg[k]) for k in keys}
    posted = sorted({i for v in used.values() for _, cmd, i in v if i is not None})
    assert posted and all(i in ids for i in posted), ('request ids not in GU\'s request', used)
    notes.append('sound: GU\'s em002 sound call has record %s (Capcom\'s, Silver\'s and Dreadking\'s for 0x407), its '
                 'request posts %s all in GU em002_00\'s request; other commands %s' % (
                     keys, posted, sorted({hex(cmd) for v in used.values() for _, cmd, i in v if i is None})))


def effects(rom, gfile, notes):
    """([(path, type, data)], {manifest field: (path, type)}): his bank-4 motions (docstring)"""
    ents4 = arcpack.read(open(SRC_4U, 'rb').read())[1]
    A = {p: d for p, t, d in ents4 if t == T_LMT}
    sound_check(ents4, gfile, notes)
    src = A[LMT_4U]
    silver = {p: d for p, t, d in arcpack.read(rom.read(GU_SILVER))[1] if t == T_LMT}[LMT_SILVER]
    gu_lmt, gu_psl = gfile(LMT_FIELD), gfile(PSL_FIELD)
    s4, ga = lmt.anims(src), lmt.anims(gu_lmt)
    assert len(s4) == 100 and len(ga) == 69, (len(s4), len(ga))
    lacks = [i for i in range(len(s4)) if s4[i] and (i >= len(ga) or not ga[i])]
    assert lacks == GU_LACKS, ('GU em002_00_4 lacks other 4U animations now', [hex(0x400 + i) for i in lacks])
    ev = efl4u2gu.lmt_events(src)
    for i in OWN_ANIMS:
        frames, remap, runs = ev[i][1], ev[i][2], ev[i][3]
        assert not any(remap) and all(b == 0 for b, f in runs), ('4U %#x now names a MEF record' % (0x400 + i))
    ents = psl_entries(gu_psl)
    assert all(i < len(ents) and not ents[i] for i in OWN_ANIMS), 'GU\'s PSL has entries for his slots'
    sents = arcpack.read(rom.read(GU_SILVER))[1]
    sp = [d for p, t, d in sents if t == T_PSL and p == PSL_SILVER]
    assert len(sp) == 1, 'GU em002_02.arc: its bank-4 PSL'
    spe = psl_entries(sp[0])
    pel_c = [d for p, t, d in sents if t == T_PEL and p == PEL_C]
    pel_r = [d for p, t, d in arcpack.read(rom.read(GU_RATHALOS))[1] if t == T_PEL and p == PEL_C]
    assert len(pel_c) == len(pel_r) == 1 and pel_c == pel_r, 'em002_00c in Silver\'s arc is not GU Rathalos\''
    n, body = efl4u2gu.pel_lists(pel_c[0])[1]
    have, i = set(), 0
    for _ in range(n):
        L = body[i]
        have.add(struct.unpack_from('<H', body, i + 3 + L + 0x30)[0])
        i += 3 + L + 160
    taken = []
    for i in OWN_ANIMS:
        e = spe[i]
        assert e, 'GU Silver has no PSL entry for %#x' % (0x400 + i)
        mask = struct.unpack_from('<I', e[1], 0)[0]
        ids = struct.unpack_from('<32H', e[1], 4)
        kinds = struct.unpack_from('<32I', e[1], 68)
        used = [(ids[k], kinds[k]) for k in range(32) if mask >> k & 1]
        assert used and all(kd == KIND_C1 and r in have for r, kd in used), ('Silver PSL %#x' % (0x400 + i), used)
        ents[i] = e
        taken.append((hex(0x400 + i), [r for r, _ in used], e[2]))
    out_psl = psl_build(ents)
    assert psl_entries(out_psl) == ents, 'PSL round trip'
    out_lmt = lmt.splice(gu_lmt, src, [(i, i) for i in OWN_ANIMS])
    out_lmt = lmt.with_tracks(out_lmt, silver, [(i, i) for i in OWN_ANIMS])
    back = lmt.anims(out_lmt)
    assert all(back[i] for i in OWN_ANIMS) and len(back) == len(ga)
    notes.append('motions bank 4: GU em002_00_4 + 4U\'s animation %s (4U events: none) with GU em002_02_4\'s tracks; '
                 'PSL: GU em002_00\'s + GU Silver\'s entry (GU\'s ground dust: the environment rule) %s' % (
                     [hex(0x400 + i) for i in OWN_ANIMS], taken))
    return [(LMT_OURS, T_LMT, out_lmt), (PSL_OURS, T_PSL, out_psl)], {LMT_FIELD: (LMT_OURS, T_LMT),
                                                                    PSL_FIELD: (PSL_OURS, T_PSL)}
