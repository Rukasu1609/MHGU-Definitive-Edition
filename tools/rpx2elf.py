"""rpx2elf.py : a Wii U .rpx -> a plain big-endian PowerPC ELF that Ghidra and llvm-objdump read.

  rpx2elf.py IN.rpx OUT.elf

An .rpx is an ELF (type 0xfe01) whose sections are zlib-compressed (flag 0x08000000: u32 size, then a zlib stream). Its
code and data are already linked at their addresses, except the uses of the system libraries: the .fimport_* /
.dimport_* sections (0xc0000000 up) the Wii U loader patches in. Here every imported function gets a 4-byte stub (blr)
named after it right after .text, out of a call's reach otherwise, and its calls (R_PPC_REL24) branch there; data
imports keep their own addresses (R_PPC_ADDR32 / ADDR16_LO / ADDR16_HI / ADDR16_HA applied). The relocation, CRC and
file-info sections are left out: the output holds the loaded sections, the stubs and a symbol table of the imports.
"""
import struct, sys, zlib

ZLIB, IMPORTS, NOBITS = 0x08000000, 0x80000002, 8
BLR = 0x4E800020


def main(src, dst):
    d = open(src, 'rb').read()
    assert d[:4] == b'\x7fELF' and struct.unpack_from('>H', d, 16)[0] == 0xFE01, '%s: not an .rpx' % src
    entry, _, shoff = struct.unpack_from('>III', d, 0x18)
    shnum, shstrndx = struct.unpack_from('>HH', d, 0x30)
    S = [struct.unpack_from('>10I', d, shoff + 40 * i) for i in range(shnum)]   # name type flags addr off size ...
    raw = [b'' if s[1] == NOBITS else zlib.decompress(d[s[4] + 4:s[4] + s[5]]) if s[2] & ZLIB else d[s[4]:s[4] + s[5]]
           for s in S]
    name = lambda i: raw[shstrndx][S[i][0]:raw[shstrndx].index(b'\0', S[i][0])].decode()
    size = lambda i: S[i][5] if S[i][1] == NOBITS else len(raw[i])
    symtab = next(i for i, s in enumerate(S) if s[1] == 2)
    strtab = raw[S[symtab][6]]
    syms = [struct.unpack_from('>IIIBBH', raw[symtab], o) for o in range(0, len(raw[symtab]), 16)]
    sname = lambda s: strtab[s[0]:strtab.index(b'\0', s[0])]
    imported = lambda s: s[5] < shnum and S[s[5]][1] == IMPORTS

    text = next(i for i in range(shnum) if name(i) == '.text')
    stub0 = (S[text][3] + size(text) + 0x1F) & ~0x1F
    stubs = {k: None for k, s in enumerate(syms) if imported(s) and name(s[5]).startswith('.fimport_')}
    for n, k in enumerate(stubs): stubs[k] = stub0 + 4 * n
    keep = [i for i, s in enumerate(S) if s[3] and (s[1] in (1, NOBITS) and s[3] < 0xC0000000 or
                                                     s[1] == IMPORTS and name(i).startswith('.dimport_'))]
    mem = {i: bytearray(raw[i]) for i in keep}
    for r, s in enumerate(S):                          # the relocations of the imports (the rest is already applied)
        if s[1] != 4 or s[7] not in mem: continue
        buf, base = mem[s[7]], S[s[7]][3]
        for o in range(0, len(raw[r]), 12):
            off, info, add = struct.unpack_from('>IIi', raw[r], o)
            k, t, p = info >> 8, info & 0xFF, off - base
            if not imported(syms[k]): continue
            if t == 10:
                w = struct.unpack_from('>I', buf, p)[0]
                struct.pack_into('>I', buf, p, w & 0xFC000003 | (stubs[k] - off) & 0x03FFFFFC); continue
            v = (syms[k][1] + add) & 0xFFFFFFFF
            if t == 1: struct.pack_into('>I', buf, p, v)
            elif t in (4, 5, 6): struct.pack_into('>H', buf, p, {4: v, 5: v >> 16, 6: (v + 0x8000) >> 16}[t] & 0xFFFF)
            else: sys.exit('%s: relocation type %d on import %s not handled' % (src, t, sname(syms[k]).decode()))

    # output: the kept sections, .stubs, .symtab, .strtab, .shstrtab
    secs = [(name(i), S[i][1] if S[i][1] != IMPORTS else 1, S[i][2] & ~ZLIB, S[i][3], mem[i], size(i)) for i in keep]
    secs.insert(keep.index(text) + 1, ('.stubs', 1, 6, stub0, struct.pack('>I', BLR) * len(stubs), 4 * len(stubs)))
    t = keep.index(text)                               # section header index = list position + 1 (null header)
    index = {i: n + 1 + (n > t) for n, i in enumerate(keep)}
    stub_sec = t + 2
    st, strs = [b'\0' * 16], bytearray(b'\0')
    for k, s in enumerate(syms):
        if k in stubs: v, sz, sec = stubs[k], 4, stub_sec
        elif imported(s) and s[5] in index: v, sz, sec = s[1], s[2], index[s[5]]
        else: continue
        st.append(struct.pack('>IIIBBH', len(strs), v, sz, 0x12 if k in stubs else 0x11, 0, sec)); strs += sname(s) + b'\0'
    secs += [('.symtab', 2, 0, 0, b''.join(st), 16 * len(st)), ('.strtab', 3, 0, 0, bytes(strs), len(strs))]
    shstr = bytearray(b'\0')
    names = []
    for n, *_ in secs + [('.shstrtab',)]: names.append(len(shstr)); shstr += n.encode() + b'\0'
    secs.append(('.shstrtab', 3, 0, 0, bytes(shstr), len(shstr)))

    loaded = [n for n, s in enumerate(secs) if s[3]]
    off = 52 + 32 * len(loaded)
    out, hdrs, phdrs = bytearray(off), [b'\0' * 40], []
    for n, (nm, typ, flags, addr, data, sz) in enumerate(secs):
        off = (len(out) + 0x1F) & ~0x1F; out += b'\0' * (off - len(out)) + data
        link = len(secs) - 1 if typ == 2 else 0                       # .symtab -> .strtab (second last)
        hdrs.append(struct.pack('>10I', names[n], typ, flags, addr, off, sz, link, 1 if typ == 2 else 0,
                                0x20 if addr else 1, 16 if typ == 2 else 0))
        if addr:
            phdrs.append(struct.pack('>8I', 1, off, addr, addr, len(data), sz,
                                     4 | (1 if flags & 4 else 0) | (2 if flags & 1 else 0), 0x20))
    shoff = (len(out) + 3) & ~3; out += b'\0' * (shoff - len(out)) + b''.join(hdrs)
    out[:52] = b'\x7fELF\x01\x02\x01' + b'\0' * 9 + struct.pack('>HHIIIIIHHHHHH', 2, 20, 1, entry, 52, shoff, 0,
                                                                52, 32, len(phdrs), 40, len(hdrs), len(hdrs) - 1)
    out[52:52 + 32 * len(phdrs)] = b''.join(phdrs)
    open(dst, 'wb').write(out)
    print('%s: %d sections, %d import stubs at %#x, %d data imports' % (
        dst, len(secs), len(stubs), stub0, len(st) - 1 - len(stubs)))


if __name__ == '__main__':
    if len(sys.argv) != 3: sys.exit(__doc__)
    main(*sys.argv[1:])
