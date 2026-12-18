"""test_modsave.py : module/modsave.c and the installer's installer/core/src/modsave.rs against their reference
tools/modsave.py, without the game.

Compiles modsave.c with the module's flags (module/build.py CFLAGS), runs ms_split, ms_merge and ms_restore as ARM
code under unicorn on a synthetic slot and on every slot of the GU `system` files given, and checks that:
- C's file equals Python's, byte for byte, and so does the cleaned slot;
- merging C's file back gives the slot as it was (byte for byte, the link record aside), exactly;
- ms_restore puts the slot back as the merge found it;
- ms_ext gives the extension record alone (none without one) and refuses the broken files the merge refuses;
- a file cut short, a wrong check word and a full journal are refused, the slot untouched;
- the installer's Rust code (mhgu-de-cli modsave, built with cargo when it is there) writes the same file and cleaned
  slot, merges it back exactly, and makes the same careful merge;
- Palico gear (the Palico box, the Palicoes' and the Palico sets' references, the card, a Prowler's header copy, the
  Palico Smithy) goes like the hunter's, and a careful merge moves the Palicoes' references with their piece;
- the equipment pair (ms_eq_split, ms_eq_merge, ms_eq_pick and Rust's): the same pair file and cleaned slot (worn gear
  and My Sets past 1999, each worn weapon fallback; My Sets 40.. in the file), the main split on top of it as Python's,
  both merged back give the slot, the entries and the sets, a short journal is refused, GU's change wins, and every
  pick case of tools/modsave.py.
Also refuses ARMv8 CRC instructions in modsave.c's code. Exit 1 on any failure.

  python3 tools/test_modsave.py [SYSTEM ...]
"""
import os, struct, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'module'))
import build  # noqa: E402  (module/build.py: CFLAGS)
import modsave as M  # noqa: E402
from test_save import run, emulator, STACK, RET  # noqa: E402
from unicorn import arm_const as A  # noqa: E402

SLOT, FILE, QTAB, JRN, ASIDE, OUT, EXT, EXT_OUT = (0x20000000, 0x21000000, 0x21100000, 0x21200000, 0x21300000,
                                                 0x21400000, 0x21500000, 0x21600000)
EQF, ENTS, ENTS_OUT, F0, F1 = 0x21700000, 0x21800000, 0x21900000, 0x21A00000, 0x21B00000
JCAP, ACAP = 0x10000, 0x2000


def build_elf(out):
    o = os.path.join(out, 'modsave.o')
    run('clang', *build.CFLAGS, '-I', os.path.join(ROOT, 'module'), '-c', os.path.join(ROOT, 'module', 'modsave.c'),
        '-o', o)
    if 'crc32' in run('llvm-objdump', '-d', o):
        sys.exit('FAIL modsave.c uses ARMv8 CRC instructions')
    elf = os.path.join(out, 'modsave.elf')
    run('ld.lld', '-static', '-e', '0', '--image-base=0x10000', '-o', elf, o)   # fails on any memcpy / memset call
    syms = {}
    for line in run('llvm-nm', elf).splitlines():
        p = line.split()
        if len(p) == 3: syms[p[2]] = int(p[0], 16)
    return open(elf, 'rb').read(), syms


def call(uc, addr, *args):
    """AAPCS: r0-r3, then the stack"""
    sp = STACK - 0x1000
    for i, a in enumerate(args[:4]):
        uc.reg_write((A.UC_ARM_REG_R0, A.UC_ARM_REG_R1, A.UC_ARM_REG_R2, A.UC_ARM_REG_R3)[i], a & 0xFFFFFFFF)
    if args[4:]:
        uc.mem_write(sp, b''.join(struct.pack('<I', a & 0xFFFFFFFF) for a in args[4:]))
    uc.reg_write(A.UC_ARM_REG_SP, sp)
    uc.reg_write(A.UC_ARM_REG_LR, RET)
    uc.emu_start(addr, RET, count=2_000_000_000)
    r = uc.reg_read(A.UC_ARM_REG_R0)
    return r - (1 << 32) if r & 0x80000000 else r


def rust_cli():
    """the installer's mhgu-de-cli, built (debug), or None without cargo"""
    inst = os.path.join(ROOT, 'installer')
    try:
        subprocess.run(['cargo', 'build', '--offline', '-q', '-p', 'mhgu-de-core', '--bin', 'mhgu-de-cli'], cwd=inst,
                       check=True)
    except (OSError, subprocess.CalledProcessError) as e:
        print('no Rust comparison (%s)' % e)
        return None
    exe = os.path.join(inst, 'target', 'debug', 'mhgu-de-cli' + ('.exe' if os.name == 'nt' else ''))
    return exe if os.path.exists(exe) else None


def rust(exe, tmp, *args):
    r = subprocess.run([exe, 'modsave'] + [a if isinstance(a, str) else str(a) for a in args], cwd=tmp,
                       capture_output=True, text=True)
    return r.returncode, r.stdout


def main(paths):
    with tempfile.TemporaryDirectory() as t:
        img, syms = build_elf(t)
    exe = rust_cli()
    rtmp = tempfile.mkdtemp(prefix='test_modsave_rs')
    uc, log = emulator(img)
    for base, size in ((SLOT, 0x120000 + 0x1000), (FILE, 0x10000), (QTAB, 0x10000), (JRN, JCAP), (ASIDE, ACAP),
                       (OUT, 0x1000), (EXT, M.EXT_BYTES), (EXT_OUT, M.EXT_BYTES), (EQF, M.EQ_FILE_SIZE),
                       (ENTS, M.EQ_DATA), (ENTS_OUT, M.EQ_DATA), (F0, M.EQ_FILE_SIZE), (F1, M.EQ_FILE_SIZE)):
        uc.mem_map(base, (size + 0xFFF) & ~0xFFF)
    quests = M.quest_bits()
    uc.mem_write(QTAB, b''.join(struct.pack('<II', i, q) for i, q in quests))
    import json
    with open(os.path.join(rtmp, 'quests.json'), 'w', encoding='utf-8') as f:
        json.dump([[i, q] for i, q in quests], f)
    bad = []

    def rust_one(name, slot, pf, ps, ext):
        """the installer's split and merge of `slot`, against Python's file `pf` and cleaned slot `ps`"""
        with open(os.path.join(rtmp, 'slot'), 'wb') as f:
            f.write(slot)
        with open(os.path.join(rtmp, 'ext'), 'wb') as f:
            f.write(ext or bytes(M.EXT_BYTES))
        r, _ = rust(exe, rtmp, 'split', 'slot', 'quests.json', 0xC0FFEE, 7, 'f0', 's0', '--compute', '--ext', 'ext')
        if pf is None:
            if r != 5: bad.append('%s: Python refused the split, Rust exited %d' % (name, r))
            return None
        r, _ = rust(exe, rtmp, 'split', 'slot', 'quests.json', 0xC0FFEE, 7, 'rf', 'rs', '--ext', 'ext')
        rf, rs = open(os.path.join(rtmp, 'rf'), 'rb').read(), open(os.path.join(rtmp, 'rs'), 'rb').read()
        f0, s0 = open(os.path.join(rtmp, 'f0'), 'rb').read(), open(os.path.join(rtmp, 's0'), 'rb').read()
        if r or rf != pf:
            d = next((i for i in range(min(len(rf), len(pf))) if rf[i] != pf[i]), min(len(rf), len(pf)))
            bad.append('%s: Rust file (%d B) != Python file (%d B), first difference at %d' % (name, len(rf), len(pf), d))
            return None
        if s0 != slot: bad.append('%s: Rust split without clean changed the slot' % name)
        if f0[:12] != pf[:12] or f0[16:24] != pf[16:24] or f0[32:] != pf[32:]:
            bad.append('%s: Rust compute-only file differs from the cleaning one' % name)
        if rs != bytes(ps):
            d = next(i for i in range(M.SLOT_SIZE) if rs[i] != ps[i])
            bad.append('%s: Rust cleaned slot != Python cleaned slot at %#x' % (name, d))
            return None
        r, out = rust(exe, rtmp, 'merge', 'rs', 'rf', 'quests.json', 'rm', 'rx')
        st = json.loads(out) if r == 0 else {}
        rm = open(os.path.join(rtmp, 'rm'), 'rb').read() if r == 0 else b''
        if r == 0 and open(os.path.join(rtmp, 'rx'), 'rb').read() != (ext or bytes(M.EXT_BYTES)):
            bad.append('%s: Rust merge: the extension does not come back' % name)
        lk = slice(M.RESERVED, M.RESERVED + M.LINK_N)
        if r or rm[:lk.start] + rm[lk.stop:] != slot[:lk.start] + slot[lk.stop:]:
            bad.append('%s: Rust merge(split) is not the slot (exit %d)' % (name, r))
        elif not st['exact'] or st['aside'] or st['kept'] or st['moved']:
            bad.append('%s: Rust merge not exact: %s' % (name, st))
        return st

    def rust_careful(name, van, cf, pv, pst):
        with open(os.path.join(rtmp, 'van'), 'wb') as f:
            f.write(bytes(van))
        with open(os.path.join(rtmp, 'cf'), 'wb') as f:
            f.write(cf)
        r, out = rust(exe, rtmp, 'merge', 'van', 'cf', 'quests.json', 'rv')
        if r or open(os.path.join(rtmp, 'rv'), 'rb').read() != bytes(pv):
            bad.append('%s: careful merge: Rust (%d) and Python differ' % (name, r))
            return
        st = json.loads(out)
        if (st['placed'], st['moved'], st['kept'], st['aside']) != (pst['placed'], pst['moved'], pst['kept'],
                                                                     len(pst['aside'])):
            bad.append('%s: careful merge counts: Rust %s, Python %s' % (name, st, pst))

    def one(name, slot, ext=None):
        slot = bytes(slot)
        # Python
        ps = bytearray(slot)
        pf, pleft = M.split(ps, quests, 0xC0FFEE, 7, ext=ext)
        # C: compute only, then clean
        uc.mem_write(SLOT, slot)
        if ext: uc.mem_write(EXT, ext)
        xa = EXT if ext else 0
        n0 = call(uc, syms['ms_split'], SLOT, xa, QTAB, len(quests), 0xC0FFEE, 7, 0, 0, FILE, M.FILE_SIZE, 0, OUT)
        f0 = bytes(uc.mem_read(FILE, max(n0, 0)))
        if bytes(uc.mem_read(SLOT, M.SLOT_SIZE)) != slot: bad.append('%s: ms_split without clean changed the slot' % name)
        n = call(uc, syms['ms_split'], SLOT, xa, QTAB, len(quests), 0xC0FFEE, 7, 0, 0, FILE, M.FILE_SIZE, 1, OUT)
        cf = bytes(uc.mem_read(FILE, max(n, 0)))
        cs = bytes(uc.mem_read(SLOT, M.SLOT_SIZE))
        if exe: rust_one(name, slot, pf, ps, ext)
        if pf is None:
            if n != -1: bad.append('%s: Python refused the split, C returned %d' % (name, n))
            return
        if cf != pf:
            d = next((i for i in range(min(len(cf), len(pf))) if cf[i] != pf[i]), min(len(cf), len(pf)))
            bad.append('%s: C file (%d B) != Python file (%d B), first difference at %d' % (name, len(cf), len(pf), d))
            return
        if f0[:12] != pf[:12] or f0[16:24] != pf[16:24] or f0[32:] != pf[32:]:   # the hash and its check word differ
            bad.append('%s: the compute-only file differs from the cleaning one' % name)
        if cs != bytes(ps):
            d = next(i for i in range(M.SLOT_SIZE) if cs[i] != ps[i])
            bad.append('%s: C cleaned slot != Python cleaned slot at %#x' % (name, d))
            return
        # merge C's file back
        uc.mem_write(FILE, cf)
        r = call(uc, syms['ms_merge'], SLOT, EXT_OUT, FILE, len(cf), QTAB, len(quests), JRN, JCAP, OUT, ASIDE, ACAP,
                 OUT + 4, OUT + 0x100)
        if bytes(uc.mem_read(EXT_OUT, M.EXT_BYTES)) != (ext or bytes(M.EXT_BYTES)):
            bad.append('%s: C merge: the extension does not come back' % name)
        uc.mem_write(EXT_OUT, b'\xff' * M.EXT_BYTES)                    # ms_ext: the record alone, without a merge
        xr = call(uc, syms['ms_ext'], FILE, len(cf), EXT_OUT)
        if xr != (1 if ext and any(ext) else 0) or bytes(uc.mem_read(EXT_OUT, M.EXT_BYTES)) != (ext or bytes(M.EXT_BYTES)):
            bad.append('%s: ms_ext returned %d or another extension' % (name, xr))
        jlen, alen = struct.unpack('<II', bytes(uc.mem_read(OUT, 8)))
        exact, placed, moved, kept, aside = struct.unpack('<5I', bytes(uc.mem_read(OUT + 0x100, 20)))
        ms = bytes(uc.mem_read(SLOT, M.SLOT_SIZE))
        lk = slice(M.RESERVED, M.RESERVED + M.LINK_N)
        if r != 0: bad.append('%s: ms_merge returned %d' % (name, r)); return
        if ms[:lk.start] + ms[lk.stop:] != slot[:lk.start] + slot[lk.stop:]:
            d = next(i for i in range(M.SLOT_SIZE) if ms[i] != slot[i] and not lk.start <= i < lk.stop)
            bad.append('%s: merge(split) differs at %#x' % (name, d))
        if not exact or aside or kept or moved:
            bad.append('%s: not exact: exact %d placed %d moved %d kept %d aside %d' % (name, exact, placed, moved,
                                                                                        kept, aside))
        call(uc, syms['ms_restore'], SLOT, JRN, jlen)
        if bytes(uc.mem_read(SLOT, M.SLOT_SIZE)) != cs: bad.append('%s: ms_restore did not give the clean slot' % name)
        # refusals: cut short, a wrong check word, a journal too small
        for what, f, jcap in (('cut short', cf[:-3], JCAP), ('check word', cf[:12] + b'\0\0\0\0' + cf[16:], JCAP),
                              ('small journal', cf, 64 if placed > 2 else 0)):
            if not jcap: continue
            uc.mem_write(SLOT, cs)
            uc.mem_write(FILE, f)
            r = call(uc, syms['ms_merge'], SLOT, EXT_OUT, FILE, len(f), QTAB, len(quests), JRN, jcap, OUT, ASIDE,
                     ACAP, OUT + 4, OUT + 0x100)
            if r == 0: bad.append('%s: %s merged' % (name, what))
            if bytes(uc.mem_read(SLOT, M.SLOT_SIZE)) != cs: bad.append('%s: %s changed the slot' % (name, what))
            if jcap == JCAP and call(uc, syms['ms_ext'], FILE, len(f), EXT_OUT) != -1:
                bad.append('%s: ms_ext took a file %s' % (name, what))
        # a careful merge: vanilla things took the places of the first added item stack and gear entry since the
        # split; Python and C must put the records in the same other places (and the worn gear must follow)
        van = bytearray(cs)
        recs = M.parse(cf)[1]
        it = next((p for k, fl, p in recs if k == M.K_ITEM and p[0] == 0), None)
        ge = next((p for k, fl, p in recs if k == M.K_GEAR), None)
        og = next((p for k, fl, p in recs if k == M.K_OTGEAR), None)
        if og:
            i = struct.unpack_from('<H', og, 0)[0]
            struct.pack_into('<HH', van, M.OT_BOX + M.ENTRY * i, 22, 2)
        if it:
            i = struct.unpack_from('<H', it, 1)[0]
            M.setbits(van, M.BOX, 19 * i, 12, 100); M.setbits(van, M.BOX, 19 * i + 12, 7, 1)
        if ge:
            i = struct.unpack_from('<H', ge, 0)[0]
            struct.pack_into('<HH', van, M.EQBOX + M.ENTRY * i, 1, 5)
        if it or ge or og:
            pv = bytearray(van)
            pst = M.merge(pv, cf, quests)
            uc.mem_write(SLOT, bytes(van))
            uc.mem_write(FILE, cf)
            r = call(uc, syms['ms_merge'], SLOT, EXT_OUT, FILE, len(cf), QTAB, len(quests), JRN, JCAP, OUT, ASIDE,
                     ACAP, OUT + 4, OUT + 0x100)
            cst = struct.unpack('<5I', bytes(uc.mem_read(OUT + 0x100, 20)))
            if r != 0 or bytes(uc.mem_read(SLOT, M.SLOT_SIZE)) != bytes(pv):
                bad.append('%s: careful merge: C (%d) and Python differ' % (name, r))
            elif (cst[1], cst[2], cst[3], cst[4]) != (pst['placed'], pst['moved'], pst['kept'], len(pst['aside'])):
                bad.append('%s: careful merge counts: C %s, Python %s' % (name, cst, pst))
            elif not pst['moved'] and not pst['aside']:              # aside: no free place (a full box)
                bad.append('%s: careful merge moved nothing' % name)
            if exe: rust_careful(name, van, cf, pv, pst)
        print('ok %s: %d bytes, %d placed%s' % (name, len(cf), placed, ', Rust the same' if exe else '') if not [b for b in bad if b.startswith(name)]
              else 'FAIL %s' % name)

    one('synthetic', synthetic(quests))
    ext = bytearray(M.EXT_BYTES)                     # the item box's slots 2300..: every 5th, an added ID last
    for i in range(0, M.EXT_N, 5): struct.pack_into('<HH', ext, 4 * i, 1 + i % 2900, 1 + i % 99)
    struct.pack_into('<HH', ext, 4 * (M.EXT_N - 1), 2981, 99)
    one('synthetic + extension', synthetic(quests), bytes(ext))
    h = synthetic(quests)                            # the worn added helm in the slot header's copy too
    h[M.WORN_CACHE + 48:M.WORN_CACHE + 48 + M.ENTRY] = h[M.EQBOX + M.ENTRY * 3:M.EQBOX + M.ENTRY * 4]
    one('an added helm in the header copy', h)
    one('Palico gear', M.palico_case(synthetic(quests)))   # worn, in a set, on the card, in a Prowler's header copy
    w = synthetic(quests)                            # the worn added weapon with nothing to replace it
    for j in range(M.EQBOX_N):
        if not any(w[M.EQBOX + M.ENTRY * j: M.EQBOX + M.ENTRY * (j + 1)]):
            struct.pack_into('<HH', w, M.EQBOX + M.ENTRY * j, 1, 10 + j % 50)
    one('no weapon to hold', w)
    one('no weapon to hold + extension', w, bytes(ext))
    def eq_one(name, slot, ents):
        """the pair file of `slot` by C and Rust against Python's, then the main split on the cleaned slot (one())"""
        ps = bytearray(slot)
        pf = M.eq_split(ps, ents, 0xC0FFEE, 3)
        full = ents + bytes(M.EQ_DATA - len(ents))   # C reads the whole payload: entries, then the sets
        uc.mem_write(SLOT, slot)
        uc.mem_write(ENTS, full)
        n0 = call(uc, syms['ms_eq_split'], SLOT, ENTS, 0xC0FFEE, 3, EQF, M.EQ_FILE_SIZE, 0)
        if bytes(uc.mem_read(EQF, max(n0, 0))) != pf: bad.append('%s: C compute-only pair file != Python\'s' % name)
        if bytes(uc.mem_read(SLOT, M.SLOT_SIZE)) != slot: bad.append('%s: ms_eq_split changed the slot' % name)
        n = call(uc, syms['ms_eq_split'], SLOT, ENTS, 0xC0FFEE, 3, EQF, M.EQ_FILE_SIZE, 1)
        cs = bytes(uc.mem_read(SLOT, M.SLOT_SIZE))
        if bytes(uc.mem_read(EQF, max(n, 0))) != pf: bad.append('%s: C pair file != Python\'s' % name); return
        if cs != bytes(ps):
            d = next(i for i in range(M.SLOT_SIZE) if cs[i] != ps[i])
            bad.append('%s: C cleaned slot != Python\'s at %#x' % (name, d))
            return
        r = call(uc, syms['ms_eq_merge'], SLOT, ENTS_OUT, EQF, n, 0, JRN, JCAP, OUT, OUT + 0x100)
        ms, lk = bytes(uc.mem_read(SLOT, M.SLOT_SIZE)), slice(M.RESERVED, M.RESERVED + M.LINK_N)
        if r or ms[:lk.start] + ms[lk.stop:] != slot[:lk.start] + slot[lk.stop:]:
            bad.append('%s: C eq merge(eq split) is not the slot (%d)' % (name, r))
        if bytes(uc.mem_read(ENTS_OUT, M.EQ_DATA)) != full:
            bad.append('%s: C eq merge: the entries or sets differ' % name)
        call(uc, syms['ms_restore'], SLOT, JRN, struct.unpack('<I', bytes(uc.mem_read(OUT, 4)))[0])
        if bytes(uc.mem_read(SLOT, M.SLOT_SIZE)) != cs: bad.append('%s: ms_restore after the eq merge' % name)
        placed = struct.unpack('<5I', bytes(uc.mem_read(OUT + 0x100, 20)))[1]
        if placed > 1:
            uc.mem_write(SLOT, cs)
            if call(uc, syms['ms_eq_merge'], SLOT, ENTS_OUT, EQF, n, 0, JRN, 16, OUT, OUT + 0x100) != -2 or \
                    bytes(uc.mem_read(SLOT, M.SLOT_SIZE)) != cs:
                bad.append('%s: a short journal merged or changed the slot' % name)
        if exe:
            with open(os.path.join(rtmp, 'slot'), 'wb') as f: f.write(slot)
            with open(os.path.join(rtmp, 'ents'), 'wb') as f: f.write(ents)
            rust(exe, rtmp, 'eq-split', 'slot', 'ents', 0xC0FFEE, 3, 'ef0', 'es0', '--compute')
            rust(exe, rtmp, 'eq-split', 'slot', 'ents', 0xC0FFEE, 3, 'ef', 'es')
            rd = lambda x: open(os.path.join(rtmp, x), 'rb').read()
            if rd('ef0') != pf or rd('es0') != slot: bad.append('%s: Rust compute-only eq split differs' % name)
            if rd('ef') != pf or rd('es') != bytes(ps): bad.append('%s: Rust eq split differs' % name)
            r, out = rust(exe, rtmp, 'eq-merge', 'es', 'ef', 'em', 'ee')
            if r or rd('em')[:lk.start] + rd('em')[lk.stop:] != slot[:lk.start] + slot[lk.stop:] or rd('ee') != full:
                bad.append('%s: Rust eq merge(eq split) differs (%d)' % (name, r))
        one('%s, then the main split' % name, bytes(ps))

    def eq_kept():
        """GU's slot changed where the pair left a replacement (a Switch or a vanilla session): GU's wins"""
        _, orig, ents, _ = M.eq_cases()[0]
        s = bytearray(orig)
        f = M.eq_split(s, ents, 7, 1)
        struct.pack_into('<H', s, M.WORN, M.NONE)
        want = bytearray(s)
        _, placed, kept = M.eq_merge(want, f)
        uc.mem_write(SLOT, bytes(s))
        uc.mem_write(EQF, f)
        r = call(uc, syms['ms_eq_merge'], SLOT, ENTS_OUT, EQF, len(f), 0, JRN, JCAP, OUT, OUT + 0x100)
        st = struct.unpack('<5I', bytes(uc.mem_read(OUT + 0x100, 20)))
        if r or bytes(uc.mem_read(SLOT, M.SLOT_SIZE)) != bytes(want) or (st[1], st[3]) != (placed, kept) or kept != 1:
            bad.append('eq: GU\'s changed worn weapon: C %s, Python placed %d kept %d' % (st, placed, kept))
        if exe:
            with open(os.path.join(rtmp, 'ks'), 'wb') as fh: fh.write(bytes(s))
            with open(os.path.join(rtmp, 'kf'), 'wb') as fh: fh.write(f)
            r, out = rust(exe, rtmp, 'eq-merge', 'ks', 'kf', 'km', 'ke')
            if r or open(os.path.join(rtmp, 'km'), 'rb').read() != bytes(want) or \
                    json.loads(out) != {'placed': placed, 'kept': kept}:
                bad.append('eq: GU\'s changed worn weapon: Rust differs')

    def eq_picks():
        for name, slot, files, want in M.eq_pick_cases():
            uc.mem_write(SLOT, slot)
            ptr = []
            for a, f in zip((F0, F1), files):
                if f is not None: uc.mem_write(a, f)
                ptr += [a if f is not None else 0, len(f) if f is not None else 0]
            r = call(uc, syms['ms_eq_pick'], SLOT, *ptr, OUT)
            to, seq, left = struct.unpack('<3I', bytes(uc.mem_read(OUT, 12)))
            c = (None if r < 0 else r, to, seq, bool(left), r == -2)
            if c != want: bad.append('eq pick, %s: C %s, expected %s' % (name, c, want))
            if exe:
                args = []
                for k, f in enumerate(files):
                    if f is not None:
                        with open(os.path.join(rtmp, 'pf%d' % k), 'wb') as fh: fh.write(f)
                    args.append('pf%d' % k if f is not None else '-')
                with open(os.path.join(rtmp, 'ps'), 'wb') as fh: fh.write(slot)
                r, out = rust(exe, rtmp, 'eq-pick', 'ps', *args)
                p = json.loads(out) if r == 0 else {}
                if (p.get('pick'), p.get('to'), p.get('seq'), p.get('leftover'), p.get('blocked')) != want:
                    bad.append('eq pick, %s: Rust %s, expected %s' % (name, p, want))
        print('ok eq pick: %d cases%s' % (len(M.eq_pick_cases()), ', Rust the same' if exe else '')
              if not [b for b in bad if b.startswith('eq pick')] else 'FAIL eq pick')

    for name, slot, ents, _ in M.eq_cases():
        eq_one(name, slot, ents)
    eq_kept()
    eq_picks()
    for p in paths:
        data = open(p, 'rb').read()
        for k, base in M.slots(data):
            one('%s slot %d' % (os.path.basename(p), k + 1), data[base:base + M.SLOT_SIZE])
    for b in bad: print('FAIL ' + b)
    if log: print('\n'.join(log[:20]))
    return 1 if bad else 0


def synthetic(quests):
    """one of each kind (tools/modsave.py test's slot, plus the worn weapon case with no vanilla weapon left)"""
    s = bytearray(M.SLOT_SIZE)
    M.setbits(s, M.BOX, 19 * 5, 12, 2980); M.setbits(s, M.BOX, 19 * 5 + 12, 7, 7)
    M.setbits(s, M.BOX, 19 * 6, 12, 100); M.setbits(s, M.BOX, 19 * 6 + 12, 7, 3)
    struct.pack_into('<HH', s, M.POUCH + 0, 0, 0)
    M.setbits(s, M.POUCH, 19 * 3, 12, 2891); M.setbits(s, M.POUCH, 19 * 3 + 12, 7, 1)
    struct.pack_into('<HH', s, M.LOADOUTS + M.LOADOUT_SZ * 2 + M.LOADOUT_ITEMS + 4 * 3, 2995, 2)
    struct.pack_into('<HH', s, M.EQBOX + M.ENTRY * 0, 7 + 2, 140)                    # an added hammer, worn
    struct.pack_into('<HHH3H', s, M.EQBOX + M.ENTRY * 1, 1, 10, 0, 2890, 300, 0)     # vanilla helm, an added jewel
    struct.pack_into('<HHH', s, M.EQBOX + M.ENTRY * 2, 2 | (3 << 10), 20, 1290)      # vanilla mail, an added look
    struct.pack_into('<HH', s, M.EQBOX + M.ENTRY * 3, 1, 1300)                       # an added helm, worn
    struct.pack_into('<7H', s, M.WORN, 0, 3, 2, M.NONE, M.NONE, M.NONE, M.NONE)
    for o in M.WEAPON_CLASS: s[o] = 2
    s[M.WORN_CACHE + 4:M.WORN_CACHE + 4 + M.ENTRY] = s[M.EQBOX:M.EQBOX + M.ENTRY]
    struct.pack_into('<HH', s, M.CARD_GEAR + 44, 1, 1301)
    struct.pack_into('<7H', s, M.MYSETS + M.MYSET * 4 + 0x30, 0, 3, M.NONE, M.NONE, M.NONE, M.NONE, M.NONE)
    struct.pack_into('<H', s, M.REGISTER[1][0] + 2, 2999)
    M.setbits(s, M.OBTAINED, 2980, 1, 1)
    s[M.RESERVED + 0x27C:M.RESERVED + 0x280] = b'MH4S'
    s[M.RESERVED + 0x10:M.RESERVED + 0x16] = bytes((3, 9, 0, 0, 5, 12))     # the Wystone picks, the Prowler's
    struct.pack_into('<H', s, M.TALLIES[0][0] + 2 * 106, 12)
    if quests:
        M.setbits(s, M.QUEST_MAPS[0], quests[0][0], 1, 1)
        struct.pack_into('<H', s, M.CARD_HISTORY + M.HISTORY * 2 + 6, quests[0][1])
    return s


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
