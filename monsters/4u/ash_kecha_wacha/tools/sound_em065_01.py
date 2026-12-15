"""sound_em065_01.py : Ash Kecha Wacha's own sound request + bank for build_em065_01_arc.py (manifest field 13), the way
Rusted Kushala Daora's builder makes its own (monsters/4u/rusted_kushala_daora/tools/build_em024_01_arc.py sound()).
C = read in code / data, S = strong, G = guess.

4U (C, em090.arc against em020.arc):
  - its bank snd_em090 = em020's bank entry for entry, but group 20 (the shot sounds) has one more entry at its end:
    em090_se_kachikachi_pre_atk (group 20 index 6; the later groups start one entry later), and the wave folder;
  - its waves = em020's but 6: breath_pre_atk, breath_att, shell_seq, shell_impact, breath_atk_fail (its shot and
    breath sounds) and the new kachikachi_pre_atk;
  - its request = em020's but levels on 200..205 (w9 / w10 dB, w11 on 202 / 204, w16 on 200) and the request ids
    206 (group 20 index 6: the kachikachi wave at -8 dB) and 1000..1009 / 1021..1026 (not carried, below);
  - its sound call is em020's file (em090.arc ships sound\\call\\em\\em020), so the call posts the same requests for
    both; 206 is posted by code only: the four shot handlers (4U 0x73f524 / 0x73f8a4 / 0x742a88 / 0x741050) at joint 131
    for em 90 (module/em065_01.c).
GU (C): Kecha Wacha's request em065_00 (275 entries) has no 206 and its bank group 20 ends at breath_atk_fail. GU's
call is not a conversion of 4U's (Rusted's lesson), so Ash keeps GU's call (shared) and gets:
  - request + bank = GU em065_00's under sound\\se\\em\\em065_01\\snd_em065_01 (same-length path swap);
  - its 6 own 4U waves (lossless MADP -> GU ADPCM, tools/snd4u2gu.py) under ...\\em065_01\\wav\\em065_01_se_*; the bank
    entries of those waves take 4U em090's level byte 5 (the rest of the 76 bytes equal 4U's, asserted): GU retuned
    byte 5 for its own recordings (shell_seq 0x62 -> 0x5f, shell_impact 0x62 -> 0x87), Ash plays 4U's waves at 4U's
    setting (Rusted's rule);
  - group 20 grows by the kachikachi entry (4U em090's entry, converted: tools/snd4u2gu.py bank_ent_gu), the later
    groups' first-entry indexes + 1;
  - requests 200..205: where 4U em090 differs from em020, GU's level + that dB difference (w9 / w10), and the other
    words 4U em090's where GU kept em020's value (w11 202 / 204, w16 200);
  - request 206 = 4U em090's converted (snd4u2gu.req_ent_gu: Capcom's -2 dB re-level, G for this entry) in id order.
Not carried (G): requests 1000..1009 / 1021..1026 (em020's request has none; nothing found that posts them: the call is
em020's, no 4U code post of them was searched)."""
import os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import snd4u2gu as S4

T4, TG = S4.T4, S4.TG
PG0 = 'sound\\se\\em\\em065_00\\snd_em065_00'          # GU Kecha Wacha's request + bank (manifest field 13)
PG = 'sound\\se\\em\\em065_01\\snd_em065_01'           # ours (same length: a same-size string swap)
PG0_WAV, PG_WAV = 'sound\\se\\em\\em065_00\\wav\\em065_se_', 'sound\\se\\em\\em065_01\\wav\\em065_01_se_'
P4_BANK, P0_BANK = 'sound\\se\\em\\em090\\snd_em090', 'sound\\se\\em\\em020\\snd_em020'
P4_WAV, P0_WAV = 'sound\\se\\em\\em090\\wave\\em090_se_', 'sound\\se\\em\\em020\\wave\\em020_se_'
OWN = ['breath_atk_fail', 'breath_att', 'breath_pre_atk', 'kachikachi_pre_atk', 'shell_impact', 'shell_seq']
NEW_WAVE = 'kachikachi_pre_atk'
GROUP = 20                       # the shot sounds' group (request 202 w7 >> 16 = 20, w0 byte 2 = index in the group)
REQ_206 = 206


def req_gu_build(hdr, ents, strs):
    """GU SRQR bytes from its header (hash kept), 132-byte entries and string table (snd4u2gu.req_build's layout)"""
    n = len(ents)
    stab = 0x34 + 132 * n
    blob = b''.join(s.encode('ascii') + b'\0' for s in strs)
    offs, o = [], stab + 4 * len(strs)
    for s in strs:
        offs.append(o); o += len(s) + 1
    end = (stab + 4 * len(strs) + len(blob) + 15) // 16 * 16
    h = struct.pack('<4s7I5I', b'SRQR', 5, n, 0, 0, 0, 0, struct.unpack_from('<I', hdr, 0x1c)[0], stab, end, end, end,
                    end)
    body = h + b''.join(ents) + struct.pack('<%dI' % len(strs), *offs) + blob
    return body + bytes(end - len(body))


def req_gu_strings(d):
    n = struct.unpack_from('<I', d, 8)[0]
    stab = 0x34 + 132 * n
    first = struct.unpack_from('<I', d, stab)[0]
    k = (first - stab) // 4
    return [d[o:d.index(b'\0', o)].decode('ascii') for o in struct.unpack_from('<%dI' % k, d, stab)]


def files(S, S0, G, notes):
    """S / S0: 4U em090 / em020 arc {(path, type): bytes}, G: GU em065_00 arc. -> ([(path, type, data)] in load order:
    waves, bank, request), (path, type) of field 13"""
    # ---- 4U facts
    own = sorted(p[len(P4_WAV):] for (p, t), d in S.items() if t == T4['WAVE'] and p.startswith(P4_WAV) and
                 S0.get((P0_WAV + p[len(P4_WAV):], t)) != d)
    assert own == OWN, ('4U em090\'s own waves changed', own)
    b9, b0 = S4.bank_parse(S[(P4_BANK, T4['BANK'])]), S4.bank_parse(S0[(P0_BANK, T4['BANK'])])
    i9 = [i for i, (p, _, _) in enumerate(b9['ents']) if p == P4_WAV + NEW_WAVE]
    assert len(i9) == 1, 'em090 bank: kachikachi entry'
    k9 = i9[0]
    assert [(p.replace('em090', 'em020'), t) for p, t, _ in b9['ents'][:k9] + b9['ents'][k9 + 1:]] == \
        [(p, t) for p, t, _ in b0['ents']], 'em090\'s bank is no longer em020\'s + one entry'
    g20 = [r for r in b9['recs'] if r[0] == GROUP][0]
    assert g20[2] + (g20[1] & 0x7FF) // 2 - 1 == k9, 'kachikachi is not the last entry of group 20'
    r9 = {w[0] & 0xFFFF: w for w in S4.req4_parse(S[(P4_BANK, T4['REQ'])])['ents']}
    r0 = {w[0] & 0xFFFF: w for w in S4.req4_parse(S0[(P0_BANK, T4['REQ'])])['ents']}
    only9 = sorted(set(r9) - set(r0))
    assert only9 == [206] + list(range(1000, 1005)) + list(range(1006, 1010)) + list(range(1021, 1027)) and \
        not set(r0) - set(r9), ('em090\'s request ids changed', only9)
    w206 = r9[REQ_206]
    assert w206[21] == 0 and (w206[0] >> 16) & 0xFF == 6 and w206[7] >> 16 == GROUP, '206 = group 20 index 6'
    changed = sorted(k for k in set(r0) if r9[k][:22] != r0[k][:22])
    assert changed == [200, 201, 202, 204, 205], ('em090 - em020 request differences moved', changed)

    # ---- the bank: GU's, own waves renamed at 4U em090's level, the kachikachi entry at the end of group 20
    gbank = G[(PG0, TG['BANK'])]
    b = S4.bank_parse(gbank)

    def bank_bytes(recs, ents):
        out = [struct.pack('<4s4I', b['magic'], b['ver'], len(recs), len(ents), b['x'])]
        out += [struct.pack('<HHII', *r) for r in recs]
        out += [p.encode('ascii') + b'\0' + struct.pack('<I', t) + a for p, t, a in ents]
        return b''.join(out) + b['tail_raw']
    assert bank_bytes(b['recs'], b['ents']) == gbank
    gi = [i for i, r in enumerate(b['recs']) if r[0] == GROUP]
    assert len(gi) == 1
    gid, gf, gstart, gx = b['recs'][gi[0]]
    gcount = (gf & 0x7FF) // 2
    assert [p for p, _, _ in b['ents'][gstart:gstart + gcount]] == \
        ['sound\\se\\em\\em065_00\\wav\\em065_blank'] + [PG0_WAV + n for n in
                                                          ('breath_pre_atk', 'breath_att', 'shell_seq', 'shell_impact',
                                                           'breath_atk_fail')], 'GU bank group 20'
    p4 = {p[len(P4_WAV):]: S4.bank_ent_gu(a) for p, _, a in b9['ents'] if p.startswith(P4_WAV)}
    ents, set4u = [], []
    for i, (p, t, a) in enumerate(b['ents']):
        n = p[len(PG0_WAV):] if p.startswith(PG0_WAV) else None
        if n in own:
            assert a[:5] + a[6:] == p4[n][:5] + p4[n][6:], ('GU bank entry of %s differs from 4U beyond byte 5' % n)
            if a[5] != p4[n][5]: set4u.append((n, a[5], p4[n][5]))
            p, a = PG_WAV + n, p4[n]
        ents.append((p, t, a))
    at = gstart + gcount
    ents.insert(at, (PG_WAV + NEW_WAVE, TG['WAVE'], S4.bank_ent_gu(b9['ents'][k9][2])))
    recs = []
    for r in b['recs']:
        if r[0] == GROUP: r = (r[0], r[1] + 2, r[2], r[3])                 # count is bits 0..10 / 2
        elif r[2] >= at: r = (r[0], r[1], r[2] + 1, r[3])
        recs.append(r)
    bank = bank_bytes(recs, ents)
    nb = S4.bank_parse(bank)
    assert len(nb['ents']) == len(b['ents']) + 1 and nb['ents'][at][0] == PG_WAV + NEW_WAVE
    out = []
    for n in own:
        out.append((PG_WAV + n, TG['WAVE'], S4.gu_wave(S4.madp_parse(S[(P4_WAV + n, T4['WAVE'])]))))
    out.append((PG, TG['BANK'], bank))
    notes.append('sound: bank = GU em065_00\'s under %s, waves %s = its 4U ones (lossless), entry %d (group 20 index '
                 '%d) = 4U kachikachi_pre_atk; byte 5 (level) GU -> 4U em090: %s' % (PG, own, at, gcount, set4u))

    # ---- the request: GU's, our bank path, 4U em090's differences to em020 on 200..205, 206 added
    req = G[(PG0, TG['REQ'])]
    gp = S4.reqgu_parse(req)
    strs = req_gu_strings(req)
    assert strs[0] == PG0 and req_gu_build(gp['hdr'], [req[0x34 + 132 * i:0x34 + 132 * (i + 1)]
                                                       for i in range(len(gp['ents']))], strs) == req, 'GU SRQR rebuild'
    gents = [bytearray(req[0x34 + 132 * i:0x34 + 132 * (i + 1)]) for i in range(len(gp['ents']))]
    gidx = {struct.unpack_from('<I', e, 0)[0] & 0xFFFF: i for i, e in enumerate(gents)}
    assert REQ_206 not in gidx and all(k in gidx for k in changed), 'GU request ids'
    did = []
    for k in changed:
        e = gents[gidx[k]]
        w = struct.unpack_from('<22I', e, 0)
        c0 = struct.unpack('<22I', S4.req_ent_gu(r0[k], keep_volume=True)[:88])
        c9 = struct.unpack('<22I', S4.req_ent_gu(r9[k], keep_volume=True)[:88])
        for j in range(22):
            if c9[j] == c0[j]: continue
            if j in (9, 10):
                v = S4.u2f(w[j]) + S4.u2f(c9[j]) - S4.u2f(c0[j])
                struct.pack_into('<I', e, 4 * j, S4.f2u(v))
                did.append('%d w%d %g -> %g dB' % (k, j, S4.u2f(w[j]), v))
            else:
                assert w[j] == c0[j], ('GU request %d w%d is not 4U em020\'s: decide' % (k, j))
                struct.pack_into('<I', e, 4 * j, c9[j])
                did.append('%d w%d %#x -> %#x' % (k, j, w[j], c9[j]))
    new = S4.req_ent_gu(w206)
    ents_r = [bytes(e) for e in gents]
    pos = max(i for k, i in gidx.items() if k < REQ_206) + 1
    ents_r.insert(pos, new)
    ids = [struct.unpack_from('<I', e, 0)[0] & 0xFFFF for e in ents_r]
    assert ids[pos - 1] == 205 and ids[pos] == REQ_206
    out_req = req_gu_build(gp['hdr'], ents_r, [PG] + strs[1:])
    assert S4.reqgu_parse(out_req)['ents'][pos][:22] == struct.unpack('<22I', new[:88])
    out.append((PG, TG['REQ'], out_req))
    notes.append('sound: request = GU em065_00\'s under %s; 4U em090 - em020 on GU\'s: %s; 206 added at entry %d '
                 '(4U em090\'s, %g dB on 4U\'s %g: Capcom\'s re-level); not carried: 4U 1000..1009 / 1021..1026 (no '
                 'post found)' % (PG, did, pos, S4.u2f(struct.unpack_from('<I', new, 36)[0]), S4.u2f(w206[9])))
    return out, (PG, TG['REQ'])
