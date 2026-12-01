"""tune_em003_01.py : Red Khezu's 4U values in the dttune blocks tools/dt_convert.py does not convert (it leaves GU's
there), for build_em003_01_arc.py (Blue Yian Kut-Ku's unconverted_blocks rule; the phase-1 study 2026-11-29, notes/plan.md).

GU em003_00_dttune holds both blocks in 4U's layout (C, scratch rk/tune.py):
  etd word 24 at 0x3fa: u16 150 + 5 pairs of u8 (GU 0xbeecc, role G; Black Gravios' UNCONV_AT). 4U Khezu 20/25 18/23 18/23
    16/18 16/18, Red 16/22 16/22 12/15 12/16 12/16; GU retuned Khezu's 16 to 14 in the fourth and fifth pair. A value GU
    kept from 4U Khezu takes Red's, a retuned one is scaled by Red / Khezu (rounded): the user's "MHGU level" rule.
  the per-action list after etd word 33's focus records at 0x302: {u8 7, u8 action, s16 value} closed by ff ff ff 00 (C:
    the stamina change when that action starts, -3..-15: GU's loader puts it at [[obj+0x94]+8], which the action start
    0x755b4 walks, adding value x a factor to the stamina; 4U 0x9263a4 walks [0x93863c()+0x30]+8 the same way, S that it
    is this etd block; notes/plan.md "AI answers of the class", 3/77's stamina). GU holds 4U Khezu's 36 entries plus
    7/79, 7/82, 7/87 (its own additions: 39 + the end mark = 160 bytes); Red's 4U list has 39 entries of his own
    actions (7/47, 7/60, 7/14, 7/75, 7/76, 7/65 in place of Khezu's, higher values) and fits the same 160 bytes: it
    replaces GU's list whole, as 4U has it (GU's three additions are Khezu's, and his 4U list has none of them: S).
Not ported (G, notes/plan.md): etd word 32 (a float 2.5 -> 2.0, two u16 sub-lists) and emd word 32 (a colour word
0x969696ff -> 0xff5028ff): no GU counterpart found, readers unknown.
"""
import os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import dt_convert, emdata4u

W24_AT = 0x3fa                   # GU em003_00_dttune: etd word 24's block
LIST_AT, LIST_BYTES = 0x302, 160  # the per-action list (39 entries + ff ff ff 00)
LIST_4U = 0x10ec                 # 4U em036 / em037 etd: the list's start (after word 33's focus records, C)


def act_list(d, at):
    """[(action, value)] of a {7, num, s16} list at `at`, and its end (the ff ff ff 00 mark's offset)"""
    out, q = [], at
    while d[q] == 7:
        out.append((d[q + 1], struct.unpack_from('<h', d, q + 2)[0]))
        q += 4
    assert d[q:q + 4] == b'\xff\xff\xff\x00', ('action list end', hex(q))
    return out, q


def unconverted_blocks(data, notes):
    out = bytearray(data)
    e6, e7 = emdata4u.load_4u('em036')['etd'], emdata4u.load_4u('em037')['etd']
    # etd word 24
    p6, p7 = dt_convert.block_at(e6, 'etd', 24), dt_convert.block_at(e7, 'etd', 24)
    a, b, g = e6[p6:p6 + 12], e7[p7:p7 + 12], out[W24_AT:W24_AT + 12]
    assert g[:2] == a[:2] == b[:2] == b'\x96\x00', ('etd word 24 header', g.hex(), a.hex())
    kept = scaled = 0
    for i in range(2, 12):
        out[W24_AT + i] = b[i] if g[i] == a[i] else int(g[i] * b[i] / a[i] + 0.5)
        kept, scaled = kept + (g[i] == a[i]), scaled + (g[i] != a[i])
    # the per-action list
    l6, end6 = act_list(e6, LIST_4U)
    l7, end7 = act_list(e7, LIST_4U)
    gl, gend = act_list(out, LIST_AT)
    assert gl[:len(l6)] == l6 and [n for n, v in gl[len(l6):]] == [79, 82, 87], ('GU list is no longer 4U Khezu\'s + 3', gl)
    assert gend + 4 - LIST_AT == LIST_BYTES and 4 * len(l7) + 4 <= LIST_BYTES, (len(l7), gend)
    out[LIST_AT:LIST_AT + LIST_BYTES] = (b''.join(struct.pack('<BBh', 7, n, v) for n, v in l7) +
                                        b'\xff\xff\xff\x00').ljust(LIST_BYTES, b'\0')
    notes.append('dt_tune: etd word 24 at %#x = %s (%d values Red\'s, %d scaled from GU\'s retune); the per-action list '
                 'at %#x = his 4U list (%d entries, GU\'s Khezu list + 7/79 7/82 7/87 replaced)' % (
                     W24_AT, list(out[W24_AT:W24_AT + 12]), kept, scaled, LIST_AT, len(l7)))
    return bytes(out)


def dtbase(data, notes):
    """4U em036's and em037's dtbase conversions are equal (C): GU's file as it is"""
    return data
