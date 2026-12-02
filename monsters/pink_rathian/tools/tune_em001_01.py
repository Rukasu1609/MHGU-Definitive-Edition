"""tune_em001_01.py : Pink Rathian's 4U values in the dttune blocks tools/dt_convert.py does not convert (it leaves GU's
there), for build_em001_01_arc.py (Blue Yian Kut-Ku's unconverted_blocks rule; the phase-1 study 2026-12-01,
notes/plan.md "Tuning").

4U em003's etd differs from em001's (Rathian) in words 4 / 5 / 7 / 10 / 14 / 16 / 20 / 24 / 33 (C); dt_convert carries
4 / 5 / 7 / 10 / 14 / 20 (the arc step's dt_merge), these here are the rest. GU keeps each per variant in its own dttune
(C: GU em001_00 holds 4U em001's values, em001_02 4U em005's, Gold Rathian), so they sit at fixed GU offsets:
  etd word 16, its first u32 (the tired time: 4800 Rathian, 3300 Pink, 3000 Gold) -> u16 at 0x22a (Gold's 0x27a);
  etd word 24 (u16 150 + 5 pairs of u8, role G; Black Gravios' UNCONV_AT) -> 0x3b4 (Gold's 0x404). GU retuned
    Rathian's third pair (4U 14/18, GU 16/22): a value GU kept from 4U Rathian takes Pink's, a retuned one is scaled
    by Pink / Rathian (rounded), the user's "MHGU level" rule (Red Khezu's tune_em003_01.py);
  etd word 33 past its two focus records (dt_convert's FOCUS), u16 +172 (800 Rathian, 1000 Pink and Gold) -> 0x3b2,
    and +408 / +412 / +414 / +416 (1500, 1080, 1080, 1800 Rathian; 1500, 1500, 1500, 2100 Pink and Gold) -> the u16s
    at 0x3d2..0x3d8 (Gold's 0x402 / 0x422..); their role is not known (S that they are these words: the GU values equal
    4U's per variant, Rathian and Gold).
Each GU value is asserted to be 4U Rathian's before Pink's is written.
Not ported: emd word 25 (2 -> 4, Gold 6) and emd word 32 (four colour words): no GU counterpart found, readers unknown
(G; Red Khezu had the same unknown).
"""
import os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import dt_convert, emdata4u

TIRED_AT = 0x22a                 # GU em001_00_dttune: etd word 16's first value (u16)
W24_AT = 0x3b4                   # etd word 24's block
W33_AT = {172: 0x3b2, 408: 0x3d2, 412: 0x3d4, 414: 0x3d6, 416: 0x3d8}   # etd word 33 + 4U offset -> GU u16


def unconverted_blocks(data, notes):
    out = bytearray(data)
    e1, e3 = emdata4u.load_4u('em001')['etd'], emdata4u.load_4u('em003')['etd']
    # etd word 16: the tired time
    p1, p3 = dt_convert.block_at(e1, 'etd', 16), dt_convert.block_at(e3, 'etd', 16)
    t1, t3 = struct.unpack_from('<I', e1, p1)[0], struct.unpack_from('<I', e3, p3)[0]
    assert struct.unpack_from('<H', out, TIRED_AT)[0] == t1 == 4800 and t3 == 3300, ('etd word 16', t1, t3)
    assert e1[p1 + 4:p1 + 16] == e3[p3 + 4:p3 + 16], 'etd word 16 differs past its first value'
    struct.pack_into('<H', out, TIRED_AT, t3)
    # etd word 24
    p1, p3 = dt_convert.block_at(e1, 'etd', 24), dt_convert.block_at(e3, 'etd', 24)
    a, b, g = e1[p1:p1 + 12], e3[p3:p3 + 12], out[W24_AT:W24_AT + 12]
    assert g[:2] == a[:2] == b[:2] == b'\x96\x00', ('etd word 24 header', g.hex(), a.hex())
    kept = scaled = 0
    for i in range(2, 12):
        out[W24_AT + i] = b[i] if g[i] == a[i] else int(g[i] * b[i] / a[i] + 0.5)
        kept, scaled = kept + (g[i] == a[i]), scaled + (g[i] != a[i])
    # etd word 33 past the focus records
    p1, p3 = dt_convert.block_at(e1, 'etd', 33), dt_convert.block_at(e3, 'etd', 33)
    w33 = {}
    for o, at in W33_AT.items():
        v1, v3 = struct.unpack_from('<H', e1, p1 + o)[0], struct.unpack_from('<H', e3, p3 + o)[0]
        assert struct.unpack_from('<H', out, at)[0] == v1, ('etd word 33 +%d' % o, v1)
        struct.pack_into('<H', out, at, v3)
        w33[hex(at)] = (v1, v3)
    notes.append('dt_tune: tired time (etd word 16) at %#x %d -> %d; etd word 24 at %#x = %s (%d values Pink\'s, %d '
                 'scaled from GU\'s retune); etd word 33 values %s' % (
                     TIRED_AT, t1, t3, W24_AT, list(out[W24_AT:W24_AT + 12]), kept, scaled, w33))
    return bytes(out)
