"""tune_em009_01.py : Purple Gypceros' 4U values in the dttune block tools/dt_convert.py does not convert (it leaves GU's
there), for build_em009_01_arc.py (Blue Yian Kut-Ku's unconverted_blocks rule; the phase-1 study 2026-11-29, notes/plan.md).

4U em009 and em010 differ in 1 emd byte and 10 etd bytes (C, raw diff): emd +0x11 (1 -> 2, dtbase 0x1a) and etd words 5
(part 7 durability 130 -> 150), 7 (hitzone row 6) and 8 (alternative hitzone row 0) are converted by dt_convert and carried
by build_em009_01_arc.py's dt_merge. The one left is etd word 24 (u16 150 + 5 pairs of u8; GU 0xbeecc, role G; Black
Gravios' UNCONV_AT), at GU em009_00_dttune 0x396 (C, scratch rk/tune.py): 4U Gypceros 25/30 20/25 18/22 15/20 15/20, his
20/25 20/25 15/18 15/20 15/20, GU 25/30 20/25 20/25 15/20 15/20 (GU retuned the third pair). A value GU kept from 4U
Gypceros takes his, a retuned one is scaled by his / Gypceros' (rounded): the user's "MHGU level" rule.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import dt_convert, emdata4u

W24_AT = 0x396                   # GU em009_00_dttune: etd word 24's block


def unconverted_blocks(data, notes):
    out = bytearray(data)
    e9, e10 = emdata4u.load_4u('em009')['etd'], emdata4u.load_4u('em010')['etd']
    p9, p10 = dt_convert.block_at(e9, 'etd', 24), dt_convert.block_at(e10, 'etd', 24)
    a, b, g = e9[p9:p9 + 12], e10[p10:p10 + 12], out[W24_AT:W24_AT + 12]
    assert g[:2] == a[:2] == b[:2] == b'\x96\x00', ('etd word 24 header', g.hex(), a.hex())
    kept = scaled = 0
    for i in range(2, 12):
        out[W24_AT + i] = b[i] if g[i] == a[i] else int(g[i] * b[i] / a[i] + 0.5)
        kept, scaled = kept + (g[i] == a[i]), scaled + (g[i] != a[i])
    notes.append('dt_tune: etd word 24 at %#x = %s (%d values his, %d scaled from GU\'s retune)' % (
        W24_AT, list(out[W24_AT:W24_AT + 12]), kept, scaled))
    return bytes(out)


def dtbase(data, notes):
    """the one dtbase difference (0x1a, emd +0x11) is converted and carried by dt_merge"""
    return data
