"""tune_em002_01.py : Azure Rathalos' 4U values in the dttune blocks tools/dt_convert.py does not convert (it leaves
GU's there), for build_em002_01_arc.py (Blue Yian Kut-Ku's unconverted_blocks rule; Pink Rathian's tune_em001_01.py;
the phase-1 study 2026-12-01, notes/plan.md "Tuning").

4U em004's etd differs from em002's (Rathalos) in words 4 / 5 / 7 / 10 / 14 / 16 / 20 / 22 / 24 / 33 (C, 98 bytes);
dt_convert carries the others (the arc step's dt_merge), these here are the rest. GU keeps each per variant in its own
dttune, and em002_00's has em001_00's layout (C: both 1594 bytes, the same offsets hold 4U em002's values):
  etd word 16, its first u32 (the tired time: 4800 Rathalos, 3000 Azure) -> u16 at 0x22a;
  etd word 24 (u16 150 + 5 pairs of u8, the trap times, role G; Black Gravios' UNCONV_AT) -> 0x3b4. GU retuned
    Rathalos' last three pairs (4U 12/15 x3, GU 16/21, 13/17, 13/17): a value GU kept from 4U Rathalos takes Azure's,
    a retuned one is scaled by Azure / Rathalos (rounded), the user's "MHGU level" rule (Red Khezu's tune_em003_01.py);
  etd word 33 past its two focus records (dt_convert's FOCUS), u16 +172 (800 Rathalos, 1000 Azure) -> 0x3b2, and
    +408 / +412 / +414 / +416 (1500, 1080, 1080, 1800 Rathalos; 1500, 1500, 1500, 2100 Azure, = Silver's) -> the u16s
    at 0x3d2..0x3d8; their role is not known (S that they are these words: the GU values equal 4U's per variant).
Each GU value is asserted to be 4U Rathalos' before Azure's is written.
Not ported: emd word 25 (1 -> 3) and emd word 32 (four colour words, bytes 29..31 of 4 records): no GU counterpart
found, readers unknown (G; Red Khezu and Pink Rathian had the same unknown).
"""
import os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import dt_convert, emdata4u

TIRED_AT = 0x22a                 # GU em002_00_dttune: etd word 16's first value (u16)
W24_AT = 0x3b4                   # etd word 24's block
W33_AT = {172: 0x3b2, 408: 0x3d2, 412: 0x3d4, 414: 0x3d6, 416: 0x3d8}   # etd word 33 + 4U offset -> GU u16


def unconverted_blocks(data, notes):
    out = bytearray(data)
    e2, e4 = emdata4u.load_4u('em002')['etd'], emdata4u.load_4u('em004')['etd']
    # etd word 16: the tired time
    p2, p4 = dt_convert.block_at(e2, 'etd', 16), dt_convert.block_at(e4, 'etd', 16)
    t2, t4 = struct.unpack_from('<I', e2, p2)[0], struct.unpack_from('<I', e4, p4)[0]
    assert struct.unpack_from('<H', out, TIRED_AT)[0] == t2 == 4800 and t4 == 3000, ('etd word 16', t2, t4)
    assert e2[p2 + 4:p2 + 16] == e4[p4 + 4:p4 + 16], 'etd word 16 differs past its first value'
    struct.pack_into('<H', out, TIRED_AT, t4)
    # etd word 24
    p2, p4 = dt_convert.block_at(e2, 'etd', 24), dt_convert.block_at(e4, 'etd', 24)
    a, b, g = e2[p2:p2 + 12], e4[p4:p4 + 12], out[W24_AT:W24_AT + 12]
    assert g[:2] == a[:2] == b[:2] == b'\x96\x00', ('etd word 24 header', g.hex(), a.hex())
    kept = scaled = 0
    for i in range(2, 12):
        out[W24_AT + i] = b[i] if g[i] == a[i] else int(g[i] * b[i] / a[i] + 0.5)
        kept, scaled = kept + (g[i] == a[i]), scaled + (g[i] != a[i])
    # etd word 33 past the focus records
    p2, p4 = dt_convert.block_at(e2, 'etd', 33), dt_convert.block_at(e4, 'etd', 33)
    w33 = {}
    for o, at in W33_AT.items():
        v2, v4 = struct.unpack_from('<H', e2, p2 + o)[0], struct.unpack_from('<H', e4, p4 + o)[0]
        assert struct.unpack_from('<H', out, at)[0] == v2, ('etd word 33 +%d' % o, v2)
        struct.pack_into('<H', out, at, v4)
        w33[hex(at)] = (v2, v4)
    notes.append('dt_tune: tired time (etd word 16) at %#x %d -> %d; etd word 24 at %#x = %s (%d values Azure\'s, %d '
                 'scaled from GU\'s retune); etd word 33 values %s' % (
                     TIRED_AT, t2, t4, W24_AT, list(out[W24_AT:W24_AT + 12]), kept, scaled, w33))
    return bytes(out)
