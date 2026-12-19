"""shots_em065_01.py : the data of Ash Kecha Wacha's own 4U shots for build_em065_01_arc.py: its PEL u (GU em065_00u
with the shot records on its 4U EFLs) and its copies of GU Kecha Wacha's four shell families, which the module swaps in
for its requests (module/em065_01.c, core module/shellswap.c). C = read in code / data, S = strong, G = guess.

4U (C, notes/study-4u.md, uEm020 shot handlers 0x73f524 / 0x73f8a4 / 0x742a88 / 0x741050): Ash and Kecha Wacha share
the shot code; only the kinds differ (species test cmp #20 at 0x73f778 / 0x73f7f8):
  - mode 0: uShell012 sub 31 (Kecha 0), the 7/72 / 7/73 shot sub 32 (Kecha 5): life 180, scale 1.0, start sound 202,
    flight loop 203 every 18 f, impact 204; flight effects (group 66, 0) / (66, 7) = em090_000 / em090_009 (Kecha
    (31, 0) / (31, 7) = em020_000 / _009), impact (66, 9) = em090_011 (Kecha em020_011), all element mask -1; hit
    records 26 / 27 (Kecha 0 / 4); its map-hit child uShell003 154 (Kecha 26);
  - mode 1: uShell003 155 (Kecha 46): no effect, sound 205;
  - records 26 / 27 differ from 0 / 4 only at +0x0c / +0x0d: 0x0401 -> 0x0005 (fire element, no blight; Kecha: water
    element bit 0x01 + waterblight); 154 / 155 differ from 26 / 46 only there: 0x0401 -> 0x0201 (fireblight).
  So Ash's shots are fire: fire balls, and the splash / hit they leave inflicts fireblight (Kecha's: water, waterblight).
GU (C): its class posts Kecha's families 0x116 shell00 (the 7/72 / 7/73 ball), 0x117 shell01 (kind 1 = the map-hit
splash, kinds 2 / 3 = the mode-1 hit), 0x118 shell13 and 0x119 shell23 (the mode-0 balls) for variant 0 only. Capcom's
conversion of the element word, read on GU's own families: 4U 0x0401 -> GU 0x0211 (+0x0c 0x11, +0x0d 0x02: Kecha's
entries), 4U 0x0201 -> GU 0x0205 and 4U 0x0005 -> GU 0x0005 (Rathian: em001_00 shell01 entry 7, its fireballs).
Ash's copies (FAMILIES): every file GU's bytes under its paths (same-length renames em065_00 -> em065_01), the def on
its PEL u, the hit data entries that convert 4U's Kecha records with Ash's element word:
  shell00 entry 0 (4U 4 -> 27): 0x0211 -> 0x0005; shell01 entry 1 (26 -> 154), entry 2 (46 -> 155): 0x0211 -> 0x0205;
  shell13 / shell23 entry 0 (0 -> 26): 0x0211 -> 0x0005. Shell01 entry 0 (GU's own kind 0) stays.
Its PEL u = GU em065_00u with list-2 records 0 (em065_00_000, mode-0 flight), 10 (em065_00_006, 7/72 flight), 1 / 2 /
11 / 12 (em065_00_001 masks 1 / 2, the impacts) on its 4U EFLs em090_000 / em090_009 / em090_011 (converted, element
mask -1 as 4U posts them); the ids stay GU's (GU's PTS u ties the shot sounds to them, Red Khezu's lesson), every other
byte of the records GU's (joint, offsets, scale: Capcom's placement of Kecha's posts). New visible thing: Ash's 4U fire
ball / fire splash effects where GU shows Kecha's water ones."""
import os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import efl4u2gu as E

CODE_4U = os.path.join(ROOT, 'dump', '4u', 'exefs_v11', 'code.bin')      # MH4U v1.1 code, loaded at 0x100000
CODE_4U_BASE = 0x100000
U012 = (0x1028958, 0x1028904)    # uShell012 (records, volumes); record of a sub: u32 table 0x10290b0[sub]
U012_RECT = 0x10290b0
U003 = (0x101f230, 0x101efbc)    # uShell003, record = subtype
T_PEL, T_HDS, T_SHELL = E.T['PEL'], 0x4EB68CEE, 0x4AA69872
PEL_GU, PEL_U = 'effect\\pel\\em\\em065_00u', 'effect\\pel\\em\\em065_01u'
# GU shell id: (family, {HDS entry: (4U Kecha record, 4U Ash record, GU word Kecha, GU word Ash)})
FAMILIES = {
    0x116: ('00', {0: (('u012', 5), ('u012', 32), 0x0211, 0x0005)}),
    0x117: ('01', {1: (('u003', 26), ('u003', 154), 0x0211, 0x0205), 2: (('u003', 46), ('u003', 155), 0x0211, 0x0205)}),
    0x118: ('13', {0: (('u012', 0), ('u012', 31), 0x0211, 0x0005)}),
    0x119: ('23', {0: (('u012', 0), ('u012', 31), 0x0211, 0x0005)}),
}
# GU em065_00u list 2: id -> (GU EFL, GU mask, Ash's 4U EFL)
PEL_SHOTS = {0: ('em065_00_000', -1, 'em090_000'), 10: ('em065_00_006', -1, 'em090_009'),
             1: ('em065_00_001', 1, 'em090_011'), 2: ('em065_00_001', 2, 'em090_011'),
             11: ('em065_00_001', 2, 'em090_011'), 12: ('em065_00_001', 1, 'em090_011')}
EFL_GU = 'effect\\em\\em065\\'
EFL_4U = 'effect\\efl\\em\\em090\\'


def src(fam): return 'shell\\em\\em065_00_shell%s\\em065_00_%s' % (fam, fam)
def dst(fam): return 'shell\\em\\em065_01_shell%s\\em065_01_%s' % (fam, fam)


def rec_4u(code, which):
    kind, sub = which
    if kind == 'u012':
        i = struct.unpack_from('<I', code, U012_RECT + 4 * sub - CODE_4U_BASE)[0]
        o = U012[0] + 40 * i - CODE_4U_BASE
    else:
        o = U003[0] + 40 * sub - CODE_4U_BASE
    return code[o:o + 40]


def check_4u(code, notes):
    """the 4U facts the copies rest on (docstring)"""
    sub2rec = {s: struct.unpack_from('<I', code, U012_RECT + 4 * s - CODE_4U_BASE)[0] for s in (0, 5, 31, 32)}
    assert sub2rec == {0: 0, 5: 4, 31: 26, 32: 27}, ('4U uShell012 sub -> record', sub2rec)
    for fid, (fam, ent) in FAMILIES.items():
        for k, (rk, ra, _, _) in ent.items():
            a, b = rec_4u(code, rk), rec_4u(code, ra)
            diff = [i for i in range(40) if a[i] != b[i]]
            assert diff and set(diff) <= {0x0c, 0x0d}, ('4U Kecha / Ash records differ elsewhere', rk, ra, diff)
            wk, wa = struct.unpack_from('<H', a, 0x0c)[0], struct.unpack_from('<H', b, 0x0c)[0]
            assert wk == 0x0401 and wa == {'u012': 0x0005, 'u003': 0x0201}[ra[0]], (rk, ra, hex(wk), hex(wa))
    notes.append('shots (4U): uShell012 sub 31 / 32 = records 26 / 27 (Kecha 0 / 4), uShell003 154 / 155 (Kecha 26 / '
                 '46): element word 0x0401 -> 0x0005 (fire) / 0x0201 (fireblight), nothing else differs')


def families(G, code, notes):
    """[(path, type, data)] of the four family copies (GU's entry order, each def last), [(GU shell id, def path)]"""
    check_4u(code, notes)
    out, defs = [], []
    for sid, (fam, ent) in sorted(FAMILIES.items()):
        S0, S1 = src(fam), dst(fam)
        assert len(S0) == len(S1) and len(PEL_GU) == len(PEL_U)
        fs = [(p, t, d) for (p, t), d in G.items() if p.startswith(S0)]
        order = [(p, t) for p, t in G if p.startswith(S0)]
        fs = sorted(fs, key=lambda e: order.index((e[0], e[1])))
        assert fs[-1][:2] == (S0, T_SHELL) and sum(t == T_SHELL for _, t, _ in fs) == 1, ('def not last', fam)
        did = []
        for p, t, d in fs:
            if t == T_SHELL:
                assert d.count(PEL_GU.encode()) == 1, 'def PEL path'
                d = d.replace(S0.encode(), S1.encode()).replace(PEL_GU.encode(), PEL_U.encode())
                left = set(re.findall(rb'[ -~]*em065_00[ -~]*', d))
                assert left <= {b'effect\\pel\\em\\em065_00c', b'sound\\pts\\em\\em065_00c',
                                b'sound\\pts\\em\\em065_00u'}, left        # PEL c and the tied sounds: GU's (shared)
            elif t == T_HDS:
                n = struct.unpack_from('<I', d, 8)[0]
                assert d[:4] == b'HDS\0' and len(d) == 16 + 56 * n
                h = bytearray(d)
                for k, (_, _, wg, wa) in ent.items():
                    o = 16 + 56 * k + 0x0c
                    assert struct.unpack_from('<H', h, o)[0] == wg, ('GU %s HDS %d word' % (fam, k), h[o:o + 2].hex())
                    struct.pack_into('<H', h, o, wa)
                    did.append('HDS %d %#06x -> %#06x' % (k, wg, wa))
                d = bytes(h)
            else:
                assert b'em065' not in d and b'shell\\' not in d, p
            out.append((S1 + p[len(S0):], t, d))
        defs.append((sid, S1))
        notes.append('shots: family %#x %s = GU %s (%d files) on %s, %s' % (sid, S1, S0, len(fs), PEL_U, did))
    return out, defs


def pel_u(G, S4, notes):
    """[(path, type, data)] in load order: the converted 4U EFLs + their resources, then its PEL u (docstring)"""
    pel = G[(PEL_GU, T_PEL)]
    lists = E.pel_lists(pel)
    rebuilt = pel[:8] + b''.join(struct.pack('<I', n) + b for n, b in lists)
    assert rebuilt == pel, 'GU em065_00u rebuild'
    n2, body = lists[2]
    out2, i, seen = bytearray(), 0, {}
    for _ in range(n2):
        L = body[i]
        path = bytes(body[i + 1:i + 1 + L])
        mid = bytes(body[i + 1 + L:i + 3 + L])
        blk = bytearray(body[i + 3 + L:i + 3 + L + 160])
        rid = struct.unpack_from('<H', blk, 0x30)[0]
        if rid in PEL_SHOTS:
            gefl, gmask, efl4 = PEL_SHOTS[rid]
            assert path == (EFL_GU + gefl).encode() and struct.unpack_from('<i', blk, 0x48)[0] == gmask, \
                ('GU em065_00u record %d' % rid, path, struct.unpack_from('<i', blk, 0x48)[0])
            # GU's override on Kecha's records: RGB lerp (mode 3) 0.4 towards black (+0x60 000000ff, +0x68 0.4); 4U
            # posts these EFLs with no colour (no code colour, no EFL colour block: efl4u2gu.pel_colour None) -> off
            assert (blk[E.PEL_COLOUR_ON], blk[E.PEL_COLOUR_MODE], bytes(blk[0x60:0x64]),
                    struct.unpack_from('<f', blk, 0x68)[0]) == (1, 3, b'\0\0\0\xff',
                                                               struct.unpack('<f', struct.pack('<f', 0.4))[0]), \
                ('GU record %d colour' % rid, bytes(blk[0x5c:0x78]).hex())
            blk[E.PEL_COLOUR_ON] = 0
            struct.pack_into('<i', blk, 0x48, -1)
            path = (EFL_4U + efl4).encode()
            seen[rid] = efl4
        out2 += bytes([len(path)]) + path + mid + bytes(blk)
        i += 3 + L + 160
    assert i == len(body) and sorted(seen) == sorted(PEL_SHOTS), seen
    new_pel = pel[:8] + b''.join(struct.pack('<I', n) + b for n, b in lists[:2]) + struct.pack('<I', n2) + bytes(out2)
    assert E.pel_lists(new_pel)[:2] == lists[:2]
    # the EFLs, converted as the frenzy aura's (tools/frenzy_arc.py aura), and what they name
    new, need = {}, set()
    for efl4 in sorted(set(seen.values())):
        p = EFL_4U + efl4
        d4 = S4[(p, E.T['EFL'])]
        # 'hue' (test 1, 2026-12-10, user: the shots are white): the plain Intensity bake clamped the orange colours of
        # these fire balls to ffff98 .. ffffff; the hue bake keeps 4U's orange (efl4u2gu.intensity_word)
        new[p] = E.convert_efl(d4, intensity='hue')
        assert not E.check_efl(new[p])[1], p
        need |= set(E.efl_paths(d4))
    conv, log = {'TEX': {}, 'EAN': {}, 'MRL': {}, 'MOD': {}}, []
    E.resources(S4, need, conv, log, {}, new)
    assert not [l for l in log if 'MISSING' in l or 'NOT converted' in l], log
    res = [(p, E.T[k], conv[k][p]) for k in ('TEX', 'EAN', 'MRL', 'MOD') for p in sorted(conv[k])]
    notes.append('shots: PEL u %s = GU em065_00u, list-2 records %s on its 4U EFLs (mask -1); %d resources converted' % (
        PEL_U, sorted(seen.items()), len(res)))
    return res + [(p, E.T['EFL'], d) for p, d in new.items()] + [(PEL_U, T_PEL, new_pel)]


def code_4u():
    return open(CODE_4U, 'rb').read()
