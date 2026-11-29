"""se4u.py : the 4U sounds the core plays that GU has no request for (module/se4u.c), as GU loose files of our own
request + bank + waves: module/out/<FILES>, shipped in core at romfs/nativeNX/mhgu_de/ (module/build.py, release.py).

  se4u.py [OUTDIR]    build FILES into OUTDIR (default module/out); module/build.py calls build(OUT)

4U (C unless marked): the quest bank is the loose request + bank loc\\sound\\se\\common\\snd_common (.srq / .sbk),
its waves sound\\se\\common\\wave\\<name> in the weapon / ot_etc arcs. A request's group is w7 >> 16 and its note
w0 byte 2, which picks the group entry whose key range {lo, hi, root} holds it (295 of the request's 297 entries name
a group with an entry keyed to their note). 4U requests these from its sound manager's bank +0xa0 (S: that +0xa0
holds this request, its writer not read) through 0x2fff1c (at the unit's joint, area-gated) / 0x2faea8 (2D):
  239 overcome (0x937c10, joint 1)       group 2 note 0x15  ef_em_virus_cancel
  430 Apex weakening (0x937990, joint 1)  group 33 note 3   anti_em_parfectbody
  431 Wystone ready (0xb18560, 2D)        group 2 note 0x16  ef_virus_kaifuku
  432 Apex start roar (0x7082a0, joint 2) group 33 note 4   em_parfectbody
GU's quest bank sound\\se\\com\\snd_com_qst (415 requests, the manager's +0xd8, file ID 0xe234) lacks 430..432 and
group 33, and its 239 plays ef_virus_kaifuku (its group 2 note 0x19): GU has no ef_em_virus_cancel. So all four are
4U's, under our own paths (GU's files untouched): request + bank mhgu_de\\se4u, waves mhgu_de\\se4u_<name>.

Conversion: snd4u2gu.py's rules (waves bit for bit, bank entries, request words) with what GU's quest bank shows
against 4U's (247 requests with the same ID and sound, 20 shared groups; C as counted): records keep the low 11 flag
bits and carry the category (4U flags >> 11 & 15) in x's top byte without GU's monster-bank 0x0800; request w5 kept
(the monster category map does not apply), w9 / w10 - 2 dB (170 / 157 of 247), w17 low half 3 (the dominant value),
w18 0x10000 where 4U has 0 (GU's 239: G for the others), tail word 27 = -1 (all 415). The bank keeps 4U's trailer.
"""
import os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import paths
import arcpack, ctr
import snd4u2gu as S

SRQ = '/loc/sound/se/common/snd_common.srq'
SBK = '/loc/sound/se/common/snd_common.sbk'
WAVE_ARC = '/data/ot_etc_4.arc'
P4_WAVE = 'sound\\se\\common\\wave\\'
PATH = 'mhgu_de\\se4u'                        # module/se4u.c SE4U_PATH
SES = (239, 430, 431, 432)                    # module/se4u.c s_joint
WAVES = ('ef_em_virus_cancel', 'ef_virus_kaifuku', 'anti_em_parfectbody', 'em_parfectbody')
FILES = ['se4u.srqr', 'se4u.sbkr'] + ['se4u_%s.adpcm' % w for w in WAVES]


def wave_path(p4):
    assert p4.startswith(P4_WAVE), p4
    return PATH + '_' + p4[len(P4_WAVE):]


def group_entry(b4, gid, note):
    """index of group gid's entry whose key range holds note"""
    rec = [r for r in b4['recs'] if r[0] == gid]
    assert len(rec) == 1, gid
    _, f, start, _ = rec[0]
    for k in range(start, start + (f & 0x7FF) // 2):
        lo, hi = b4['ents'][k][2][12], b4['ents'][k][2][13]
        if lo <= note <= hi: return k
    raise AssertionError('group %d has no entry for note %#x' % (gid, note))


def bank(b4, picks):
    """picks: {gid: [4U entry index]} -> GU SBKR of those groups (ascending), 4U's trailer kept"""
    recs, ents = [], []
    for gid in sorted(picks):
        f, x = [(r[1], r[3]) for r in b4['recs'] if r[0] == gid][0]
        recs.append(struct.pack('<HHII', gid, 2 * len(picks[gid]), len(ents), ((f >> 11) & 0xF) << 24 | x))
        for k in picks[gid]:
            p4, typ, a = b4['ents'][k]
            assert typ == S.T4['WAVE'], hex(typ)
            ents.append(wave_path(p4).encode('ascii') + b'\0' + struct.pack('<I', S.TG['WAVE']) + S.bank_ent_gu(a))
    return struct.pack('<4s4I', b'SBKR', 4, len(recs), len(ents), b4['x']) + b''.join(recs + ents) + b4['tail_raw']


def request(r4):
    by_id = {w[0] & 0xFFFF: w for w in r4['ents']}
    out = []
    for se in SES:
        w = by_id[se]
        assert w[21] == 0, se                                       # its own (only) bank
        g = list(struct.unpack('<33I', S.req_ent_gu(w)))
        g[5] = w[5]
        g[17] = (g[17] & 0xFFFF0000) | 3
        if g[18] == 0: g[18] = 0x10000
        g[27] = 0xFFFFFFFF
        out.append(struct.pack('<33I', *g))
    return S.req_build({'ents': []}, {}, [PATH], extra=out)[0]


def entries():
    """[(file name, data)] in FILES order"""
    n, _ = ctr.main_ncch(paths.ROM_4U)
    fs = n.romfs_reader()
    r4, b4 = S.req4_parse(fs.read(SRQ)), S.bank_parse(fs.read(SBK))
    by_id = {w[0] & 0xFFFF: w for w in r4['ents']}
    picks, names = {}, {}
    for se in SES:
        w = by_id[se]
        k = group_entry(b4, w[7] >> 16, (w[0] >> 16) & 0xFF)
        picks.setdefault(w[7] >> 16, []).append(k)
        names[se] = b4['ents'][k][0]
    assert names == {239: P4_WAVE + 'ef_em_virus_cancel', 430: P4_WAVE + 'anti_em_parfectbody',
                     431: P4_WAVE + 'ef_virus_kaifuku', 432: P4_WAVE + 'em_parfectbody'}, names
    src = {p: d for p, t, d in arcpack.read(fs.read(WAVE_ARC))[1] if t == S.T4['WAVE']}
    out = [('se4u.srqr', request(r4)), ('se4u.sbkr', bank(b4, picks))]
    for w in WAVES:
        out.append(('se4u_%s.adpcm' % w, S.gu_wave(S.madp_parse(src[P4_WAVE + w]))))
    verify(out, src)
    return out


def verify(out, src):
    d = dict(out)
    g = S.reqgu_parse(d['se4u.srqr'])
    assert [w[0] & 0xFFFF for w in g['ents']] == list(SES)
    b = S.bank_parse(d['se4u.sbkr'])
    assert sorted(p for p, _, _ in b['ents']) == sorted(PATH + '_' + w for w in WAVES)
    for w in WAVES:
        m, gw = S.madp_parse(src[P4_WAVE + w]), S.gu_wave_parse(d['se4u_%s.adpcm' % w])
        assert gw['data'] == m['data'] and gw['samples'] == m['samples'] and gw['rate'] == m['rate'], w


def build(out_dir):
    for name, data in entries():
        with open(os.path.join(out_dir, name), 'wb') as f:
            f.write(data)


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(HERE), 'module', 'out')
    os.makedirs(out, exist_ok=True)
    build(out)
    print('%d files -> %s (verified)' % (len(FILES), out))
