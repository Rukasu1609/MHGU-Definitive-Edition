"""effects_em003_01.py : Red Khezu's own motions and their effects for build_em003_01_arc.py: motion bank 2 (manifest field 6)
= GU em003_00_2 + his six 4U animations, and its PSL (field 20) = GU's + their entries (the phase-1 study 2026-11-29,
notes/plan.md "Motions and effects").

Why (C): GU em003_00's bank 2 has 76 slots, 4U em036_2 (shared by Khezu and Red Khezu in 4U) 91; the only non-empty 4U
animations GU lacks are 0x252, 0x254, 0x255, 0x257, 0x259 and 0x25a, exactly his own moves, which GU's handlers still ask
for (7/75 d1d280 0x257, 7/83 d1efec 0x252 and d1f1e4 / d1f1fc 0x25a / 0x259, 7/86 d1f3ec 0x254 / 0x255). Without them
these actions end at once (motion ffff). The other banks hold every 4U animation. So bank 2 = GU's list grown to 91 slots
(tools/lmt.py grow) with the six 4U animations spliced into their own slots (lmt.splice; 4U LMT v67 = GU's format).
Effects: his 4U MEF em037_1 records 2000..2003 (b0 1 / 1 / 2 / 2: em036_004 / em036_006 on joint 2) are Khezu's head
electricity; GU's PEL u list 1 has their conversions, 201 / 200 (em003_00_004 / _006, joint 2) and 211 / 210, which
GU's own PSL entries of Khezu's twin motions (0x203 0x229 0x233 0x240 0x243) post, both b0 pairs at once (GU has no b0
gate in its PSLs). His three animations with events get PSL entries from their 4U group-2 events with 2000 -> 201, 2001 ->
200, 2002 -> 211, 2003 -> 210 (kind 4 = PEL u list 1, C: GU's PSL kinds); the run lengths end one frame early as GU's
(efl4u2gu.build_psl). Left out (logged): 4U's common record 1100 (GU has it in PEL c list 2 only, which no PSL kind
names, and GU's own 0x240 entry drops it the same way, C) and em036_0's 507 (em036_006 at joint -1, one frame at the
end of 0x254: no GU record of that file there, S). Sound of the six (phase 3, C): motion sounds are not LMT events but
the sound call's records keyed bank * 1000 + motion (tools/snd4u2gu.py), and GU's em003 sound call (manifest field 12,
shared) keeps 4U em036's records 2082 / 2084 / 2085 / 2087 / 2089 / 2090 byte for byte (13 / 10 / 0 / 10 / 0 / 0
events); every request id they name (their 0x163 commands' first value, S) is in GU's em003_00 request, so they play.
"""
import os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import paths
sys.path.insert(0, paths.GU_PY)
import arcpack, efl4u2gu, lmt

BS = '\\'
SRC_4U = os.path.join(ROOT, 'dump', 'romfs', 'data', 'em037.arc')
LMT_4U = BS.join(['enemy', 'em036', 'mot', 'em036_2'])
OWN_ANIMS = (0x52, 0x54, 0x55, 0x57, 0x59, 0x5a)            # bank-2 slots (motions 0x252 ..)
BANK, LMT_FIELD, PSL_FIELD = 2, 6, 20                        # manifest fields 4..9 = motion lists 0..5, 18..23 = PSLs
LMT_OURS = BS.join(['enemy', 'em003', 'em003_01', 'mot', 'em003_01_2'])
PSL_OURS = BS.join(['effect', 'psl', 'enemy', 'em003', 'em003_01', 'mot', 'em003_01_2'])
T_LMT, T_PSL = 0x76820D81, 0x254309C9
MEF_TO_PEL = {2000: 201, 2001: 200, 2002: 211, 2003: 210}   # his em037_1 records -> GU PEL u list-1 records (docstring)
DROPPED = {1100: 'common record, PEL c list 2 only (GU drops it in 0x240 too)',
           507: 'em036_006 at joint -1, no GU record of it there'}
KIND_U1 = 4                                                  # PSL kind: PEL u list 1 (C)
ENTRY_DATA = 0x144                                           # mask, ids[32], kinds[32], u32[32]


def psl_entries(d):
    """[(header 16 B, data 0x144 B, runs [(bits, frames)]) or None] of a PSL v2"""
    assert d[:4] == b'PSL\0' and struct.unpack_from('<H', d, 4)[0] == 2, 'not a PSL v2'
    n = struct.unpack_from('<H', d, 6)[0]
    out = []
    for o in struct.unpack_from('<%dI' % n, d, 8):
        if not o:
            out.append(None); continue
        head = bytearray(d[o:o + 16])
        da = struct.unpack_from('<I', head, 8)[0]
        head[8:12] = bytes(4)                                  # its data pointer (psl_build sets it)
        head = bytes(head)
        nr, ra = struct.unpack_from('<II', d, da + ENTRY_DATA)
        out.append((head, d[da:da + ENTRY_DATA], [struct.unpack_from('<II', d, ra + 8 * k) for k in range(nr)]))
    return out


def psl_build(entries):
    """a PSL v2 from psl_entries' form (efl4u2gu.build_psl's layout: entry header, data, run count + pointer, runs)"""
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


def own_entry(anim, log):
    """the PSL entry of one of his 4U animations (lmt_events form), None without effects"""
    i, frames, remap, evs = anim
    mask, ids, kinds = 0, [0] * 32, [0] * 32
    for k, r in enumerate(remap or []):
        if not r: continue
        if r in MEF_TO_PEL:
            mask |= 1 << k; ids[k] = MEF_TO_PEL[r]; kinds[k] = KIND_U1
        else:
            assert r in DROPPED, ('4U id with no rule', i, r)
            log.append('effects: motion %#x slot %d: 4U %d left out (%s)' % (0x200 + i, k, r, DROPPED[r]))
    if not mask or not evs: return None
    runs = [[b & mask, f] for b, f in evs]
    if sum(f for b, f in runs) == frames:                       # GU's runs total frames - 1 (build_psl)
        runs[-1][1] -= 1
        if runs[-1][1] <= 0: runs.pop()
    merged = []
    for b, f in runs:                                          # runs of bits left out merge with their neighbours
        if merged and merged[-1][0] == b: merged[-1][1] += f
        else: merged.append([b, f])
    data = struct.pack('<I32H32I32I', mask, *ids, *kinds, *([0] * 32))
    head = struct.pack('<IHBBII', frames, 0, 32, 0, 0, 0)
    return head, data, [tuple(r) for r in merged]


CALL_FIELD, REQ_FIELD = 12, 13                               # manifest: sound call, request (GU em003_00's, shared)
CALL_4U = BS.join(['sound', 'call', 'em', 'em036'])          # em037.arc ships em036's sound call


def call_records(d):
    """{key: record bytes} of a sound call (MSS: (u32 key, u32 offset) pairs at 0x410, keys bank * 1000 + motion)"""
    assert d[:4] == b'MSS\0', 'not a sound call'
    pairs, o = [], 0x410
    while o + 8 <= len(d):
        k, off = struct.unpack_from('<II', d, o)
        if not (k < 100000 and 0 < off < len(d)): break
        pairs.append((k, off)); o += 8
    ends = sorted({off for _, off in pairs} | {len(d)})
    return {k: d[off:ends[ends.index(off) + 1]] for k, off in pairs}


def call_ids(r):
    """the request ids of a sound call record: n x (u32 frame, u32 offset) at +16, event {u16 frame, u16 n, u32 offset}
    -> command {u16 0x163, u16 count, u32 types[count], u16 values[count]}, values[0] = the request id (S)"""
    out = []
    for k in range(struct.unpack_from('<H', r, 4)[0]):
        off = struct.unpack_from('<I', r, 16 + 8 * k + 4)[0]
        c = off + struct.unpack_from('<I', r, off + 4)[0]
        cmd, pc = struct.unpack_from('<HH', r, c)
        assert cmd == 0x163 and pc, ('sound call command', hex(cmd))
        out.append(struct.unpack_from('<H', r, c + 4 + 4 * pc)[0])
    return out


def sound_check(ents4, gfile, notes):
    """his six animations' sounds: GU's sound call keeps 4U's records of their keys, and GU's request has their ids"""
    import snd4u2gu
    call4 = [d for p, t, d in ents4 if p == CALL_4U and t == snd4u2gu.T4['CALL']]
    assert len(call4) == 1, '4U em037.arc sound call'
    c4, cg = call_records(call4[0]), call_records(gfile(CALL_FIELD))
    ids = {e[0] & 0xffff for e in snd4u2gu.reqgu_parse(gfile(REQ_FIELD))['ents']}
    keys = [BANK * 1000 + i for i in OWN_ANIMS]
    assert all(k in c4 and cg.get(k) == c4[k] for k in keys), 'GU sound call no longer has his motions\' 4U records'
    used = {k: call_ids(cg[k]) for k in keys}
    assert all(i in ids for v in used.values() for i in v), ('request ids not in GU\'s request', used)
    notes.append('sound: GU\'s sound call holds 4U\'s records of his motions %s byte for byte, request ids %s all in '
                 'GU\'s em003_00 request' % ([hex(0x200 + i) for i in OWN_ANIMS], {k: v for k, v in used.items() if v}))


def effects(G, gfile, gman, notes):
    """([(path, type, data)], {manifest field: (path, type)}): his bank-2 motions and PSL (docstring)"""
    ents4 = arcpack.read(open(SRC_4U, 'rb').read())[1]
    A = {p: d for p, t, d in ents4}
    sound_check(ents4, gfile, notes)
    src = A[LMT_4U]
    gu_lmt, gu_psl = gfile(LMT_FIELD), gfile(PSL_FIELD)
    n4 = len(lmt.anims(src))
    ga = lmt.anims(gu_lmt)
    assert len(ga) == 76 and n4 == 91, (len(ga), n4)
    assert [i for i in range(n4) if lmt.anims(src)[i] and not (i < len(ga) and ga[i])] == list(OWN_ANIMS), \
        'GU bank 2 lacks other 4U animations now'
    out_lmt = lmt.splice(lmt.grow(gu_lmt, n4), src, [(i, i) for i in OWN_ANIMS])
    ents = psl_entries(gu_psl)
    assert len(ents) == len(ga), (len(ents), len(ga))
    assert psl_entries(psl_build(ents)) == ents, 'PSL round trip'
    ents += [None] * (n4 - len(ents))
    ev = efl4u2gu.lmt_events(src)
    log = []
    for i in OWN_ANIMS:
        ents[i] = own_entry(ev[i], log) if ev[i] and ev[i][2] else None
    out_psl = psl_build(ents)
    back = psl_entries(out_psl)
    assert back[:len(ga)] == psl_entries(gu_psl) and len(back) == n4
    notes.append('motions bank 2: GU em003_00_2 grown to %d slots + his 4U animations %s; PSL: GU\'s %d entries + his %s'
                 % (n4, [hex(0x200 + i) for i in OWN_ANIMS], len(ga),
                    {hex(0x200 + i): [(k, struct.unpack_from('<32H', back[i][1], 4)[k]) for k in range(32)
                                       if struct.unpack_from('<I', back[i][1], 0)[0] >> k & 1]
                     for i in OWN_ANIMS if back[i]}))
    notes += log
    return [(LMT_OURS, T_LMT, out_lmt), (PSL_OURS, T_PSL, out_psl)], {LMT_FIELD: (LMT_OURS, T_LMT),
                                                                    PSL_FIELD: (PSL_OURS, T_PSL)}
