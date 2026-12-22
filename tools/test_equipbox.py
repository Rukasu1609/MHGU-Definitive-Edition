"""test_equipbox.py : GU's own sEquipBox methods with the 4000-entry words (module/build.py equip_box_patches), the
size calls' trampolines (equip_size_asm) and the loader hook (equipbox.c) under unicorn, without the game
(notes/equip-box.md "Built").

MHGU 1.4 main (mem.bin, flat, at 0: unrelocated pointers are valid there) with the patched words runs on a fake
sEquipBox and sUserInfo. equipbox.c and the trampolines are compiled with the module's flags (main at 0: the module's
main references resolve there) and entered where the game's hook window entries would jump (each size call, the
loader's entry); savefile.c is a stub (save_equip_big = the gate, save_parsed_eq = the pair's entries). Checked, the
4000-entry box (gate on) and the 2000-entry one (gate off) each against a model of GU's rules: the ctor (every entry
of A, B and C constructed, D and E initialised, no write past the object), both boxes' size for every upgrade / flag
count, the entry getter at the size's edges, E's getter, the dtor (every entry's dtor once), the new-character clear,
the loader (entries 0..1999 and the Palico box from GU's stream, 2000..3999 from the pair or empty, GU's per-entry
step on each). GU unpatched runs the same models with GU's 2000 first (so they are GU's rules). Exit 1 on any failure.

  python3 tools/test_equipbox.py
"""
import os, random, struct, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'module'))
import paths  # noqa: E402
import build  # noqa: E402  (module/build.py: equip_box_patches, equip_size_asm, trampoline, CFLAGS)
from test_save import run  # noqa: E402
from unicorn import Uc, UcError, UC_ARCH_ARM, UC_MODE_ARM, UC_HOOK_CODE, UC_HOOK_INTR, UC_HOOK_MEM_WRITE  # noqa: E402
from unicorn import UC_HOOK_MEM_UNMAPPED  # noqa: E402
from unicorn import arm_const as A  # noqa: E402

IMG_END = 0x2147000
OBJ, USER, STREAM, ALLOC, STUB, STACK, RET = 0x30000000, 0x31000000, 0x32000000, 0x33000000, 0x36000000, 0x3F000000, 0x3D000000
ELF_BASE = 0x34000000
PLT = (0x13EF000, 0x13F1000)
G_USER, G_BOX = 0x1897F78, 0x1856FE8
CTOR, DTOR, NEWCHAR, LOADER, SIZE, ENTRY, E_GET = 0x14133C, 0x141494, 0x141600, 0x14B0B0, 0x1418E0, 0x143894, 0x1488E8
STUBS = {0x887810: 'base ctor', 0x88784C: 'base dtor', 0xDAD24: 'entry dtor', 0xDDD48: 'entry step',
         0x3DF2A8: 'stream read', 0x141B70: 'My Sets names'}   # the last: 0x141600's My Sets reset (text lookups)
N, PN = 4000, 1000
LAYOUT = {   # (A, B, C, D, F, E, size) of each build
    'GU': (0x1C, 0x157DC, 0x203BC, 0x35B7C, 0x399FC, 0x3A1CC, 0x3FBF4),
    '4000': (0x1C, 0x2AF9C, 0x3FBF4, 0x35B7C, 0x6AB80, 0x6BB28, 0x73828)}

STUB_C = '''#include <stdint.h>
uint32_t g_main_base = 0;
uint32_t g_big;
const uint8_t *g_eq;
int save_equip_big(void) { return (int)g_big; }
const uint8_t *save_parsed_eq(void) { return g_eq; }
uint8_t g_eq_buf[72000];
int gear_tree_entry(uint32_t e) { (void)e; return 0; }
'''


def imports(img):
    """main's PLT stubs (add r12, pc, ..; add r12, r12, ..; ldr pc, [r12, #..]!) -> the imported name"""
    mod0 = struct.unpack_from('<I', img, 4)[0]
    dyn, d = mod0 + struct.unpack_from('<i', img, mod0 + 4)[0], {}
    while struct.unpack_from('<i', img, dyn)[0]:
        d.setdefault(*struct.unpack_from('<iI', img, dyn))
        dyn += 8
    got = {}
    for off in range(0, d[2], 8):                                         # DT_PLTRELSZ, DT_JMPREL, DT_SYMTAB, DT_STRTAB
        r_off, info = struct.unpack_from('<II', img, d[23] + off)
        st = d[5] + struct.unpack_from('<I', img, d[6] + 16 * (info >> 8))[0]
        got[r_off] = img[st:img.index(b'\0', st)].decode()
    rot = lambda w: ((w & 0xFF) >> 2 * (w >> 8 & 15) | (w & 0xFF) << (32 - 2 * (w >> 8 & 15))) & 0xFFFFFFFF
    out = {}
    for a in range(PLT[0], PLT[1], 4):
        w = struct.unpack_from('<3I', img, a)
        if w[0] >> 16 != 0xE28F or w[2] >> 12 != 0xE5BCF: continue
        out[a] = got.get(a + 8 + rot(w[0]) + rot(w[1]) + (w[2] & 0xFFF), '?')
    return out


def build_elf(img, out):
    with open(os.path.join(out, 'stub.c'), 'w', encoding='utf-8') as f:
        f.write(STUB_C)
    with open(os.path.join(out, 'alloc.h'), 'w', encoding='utf-8') as f:     # port.h's, unused here
        f.write('#pragma once\n#define PORT_MONSTER_COUNT 10u\n#define PORT_TOUR_COUNT 0u\n#define PORT_STAGE_COUNT 0u\n')
    with open(os.path.join(out, 'tramps.S'), 'w', encoding='utf-8') as f:
        f.write('    .syntax unified\n    .arm\n    .text\n' + build.trampoline(img, 'equip_box_load', LOADER) + '\n' +
                build.equip_size_asm())
    objs = []
    for src in (os.path.join(ROOT, 'module', 'equipbox.c'), os.path.join(ROOT, 'module', 'util.c'),
                os.path.join(out, 'stub.c'), os.path.join(out, 'tramps.S')):
        o = os.path.join(out, os.path.basename(src) + '.o')
        run('clang', *build.CFLAGS, '-I', out, '-I', os.path.join(ROOT, 'module'), '-c', src, '-o', o)
        objs.append(o)
    elf = os.path.join(out, 'test_equipbox.elf')
    run('ld.lld', '-static', '-e', '0', '--image-base=0x%x' % ELF_BASE,
        '--defsym=__module_start=0x%x' % build.MAIN_GAP, '-o', elf, *objs)   # main's references -> main at 0
    syms = {p[2]: int(p[0], 16) for p in (l.split() for l in run('llvm-nm', elf).splitlines()) if len(p) == 3}
    return open(elf, 'rb').read(), syms


class Game:
    def __init__(self, img, label, elf=None, syms=None):
        self.label, self.lay, self.syms = label, LAYOUT[label], syms or {}
        uc = self.uc = Uc(UC_ARCH_ARM, UC_MODE_ARM)
        uc.ctl_set_cpu_model(A.UC_CPU_ARM_MAX)
        uc.mem_map(0, IMG_END)
        uc.mem_write(0, img)
        for base, size in ((OBJ, 0x80000), (USER, 0x10000), (STREAM, 0x100000), (ALLOC, 0x1000), (STUB, 0x1000),
                           (STACK - 0x100000, 0x100000), (RET, 0x1000)):
            uc.mem_map(base, size)
        uc.mem_write(STUB, struct.pack('<I', 0xE12FFF1E))                 # bx lr: the allocator's free
        uc.mem_write(ALLOC, struct.pack('<I', ALLOC + 0x100))
        uc.mem_write(ALLOC + 0x100 + 0x34, struct.pack('<I', STUB))
        uc.mem_write(G_USER, struct.pack('<I', USER))
        uc.mem_write(G_BOX, struct.pack('<I', OBJ))
        uc.reg_write(A.UC_ARM_REG_C1_C0_2, uc.reg_read(A.UC_ARM_REG_C1_C0_2) | (0xF << 20))
        uc.reg_write(A.UC_ARM_REG_FPEXC, 0x40000000)
        if elf:                                                           # equipbox.c and the trampolines
            phoff, phentsize, phnum = struct.unpack_from('<I', elf, 0x1C)[0], *struct.unpack_from('<HH', elf, 0x2A)
            for i in range(phnum):
                typ, off, vaddr, _, filesz, memsz = struct.unpack_from('<6I', elf, phoff + i * phentsize)
                if typ != 1 or not memsz: continue
                for page in range(vaddr & ~0xFFF, (vaddr + memsz + 0xFFF) & ~0xFFF, 0x1000):
                    try: uc.mem_map(page, 0x1000)
                    except UcError: pass
                uc.mem_write(vaddr, elf[off:off + filesz])
            jumps = {s: syms['eqsize_%x_tramp' % s] for s, _ in build.EQUIP_SIZE_CALLS}
            jumps[LOADER] = syms['equip_box_load_tramp']
            for s, t in jumps.items():                                    # the hook window entries' jumps
                uc.hook_add(UC_HOOK_CODE, lambda uc, a, size, t: uc.reg_write(A.UC_ARM_REG_PC, t), t, begin=s, end=s)
        self.log, self.calls, self.writes, self.stream = [], {}, [], b''
        for a in STUBS:
            uc.hook_add(UC_HOOK_CODE, self.on_stub, begin=a, end=a)
        uc.hook_add(UC_HOOK_CODE, lambda uc, a, size, _: uc.reg_write(A.UC_ARM_REG_R0, ALLOC) or
                    uc.reg_write(A.UC_ARM_REG_PC, uc.reg_read(A.UC_ARM_REG_LR)), begin=0x7AA47C, end=0x7AA47C)
        self.imports = imports(img)
        uc.hook_add(UC_HOOK_CODE, self.on_import, begin=PLT[0], end=PLT[1])
        uc.hook_add(UC_HOOK_INTR, self.on_svc)
        uc.hook_add(UC_HOOK_MEM_WRITE, lambda uc, acc, a, size, v, _: self.writes.append(a - OBJ),
                    begin=OBJ, end=OBJ + 0x80000)
        uc.hook_add(UC_HOOK_MEM_UNMAPPED, lambda uc, acc, a, size, v, _: sys.exit('%s: unmapped %#x at pc %#x' % (
            label, a, uc.reg_read(A.UC_ARM_REG_PC))) or False)

    def on_stub(self, uc, addr, size, _):
        r0, r1, r2 = (uc.reg_read(r) for r in (A.UC_ARM_REG_R0, A.UC_ARM_REG_R1, A.UC_ARM_REG_R2))
        self.calls.setdefault(STUBS[addr], []).append(r0)
        if addr == 0x3DF2A8:                                              # (stream, dst, n): the next n bytes
            uc.mem_write(r1, self.stream[:r2])
            self.stream = self.stream[r2:]
        uc.reg_write(A.UC_ARM_REG_PC, uc.reg_read(A.UC_ARM_REG_LR))

    def on_import(self, uc, addr, size, _):                               # the C library calls GU's code makes
        name = self.imports.get(addr)
        if name is None: return
        r0, r1, r2 = (uc.reg_read(r) for r in (A.UC_ARM_REG_R0, A.UC_ARM_REG_R1, A.UC_ARM_REG_R2))
        if name.startswith('__aeabi_memclr'): uc.mem_write(r0, bytes(r1))
        elif name.startswith('__aeabi_memset'): uc.mem_write(r0, bytes([r2 & 0xFF]) * r1)
        elif name == 'memset': uc.mem_write(r0, bytes([r1 & 0xFF]) * r2)
        elif name.startswith('__aeabi_memcpy') or name.startswith('__aeabi_memmove') or name in ('memcpy', 'memmove'):
            uc.mem_write(r0, bytes(uc.mem_read(r1, r2)))
        else: sys.exit('%s: import %s called (lr %#x)' % (self.label, name, uc.reg_read(A.UC_ARM_REG_LR)))
        uc.reg_write(A.UC_ARM_REG_PC, uc.reg_read(A.UC_ARM_REG_LR))

    def on_svc(self, uc, intno, _):
        imm = struct.unpack('<I', uc.mem_read(uc.reg_read(A.UC_ARM_REG_PC) - 4, 4))[0] & 0xFFFFFF
        if imm != 0x27: raise RuntimeError('svc %#x' % imm)
        p, n = uc.reg_read(A.UC_ARM_REG_R0), uc.reg_read(A.UC_ARM_REG_R1)
        self.log.append(bytes(uc.mem_read(p, n)).decode('utf-8', 'replace'))

    def call(self, addr, *args):
        uc = self.uc
        for i, a in enumerate(args):
            uc.reg_write(A.UC_ARM_REG_R0 + i, a & 0xFFFFFFFF)
        uc.reg_write(A.UC_ARM_REG_SP, STACK - 0x1000)
        uc.reg_write(A.UC_ARM_REG_LR, RET)
        uc.emu_start(addr, RET, count=200_000_000)
        return uc.reg_read(A.UC_ARM_REG_R0)

    def set(self, sym, v): self.uc.mem_write(self.syms[sym], struct.pack('<I', v))
    def u32(self, a): return struct.unpack('<I', bytes(self.uc.mem_read(a, 4)))[0]
    def read(self, off, n): return bytes(self.uc.mem_read(OBJ + off, n))

    def user(self, upgrades, flags):
        self.uc.mem_write(USER + 0x3614, struct.pack('<I', (1 << upgrades) - 1))
        self.uc.mem_write(USER + 0x958, struct.pack('<I', (1 << 21 if flags > 0 else 0) | (1 << 22 if flags > 1 else 0)))


def entries(n, rng):
    """n random 36-B file entries, about a third empty"""
    out = bytearray(36 * n)
    for k in range(n):
        if rng.random() < 0.66:
            out[36 * k:36 * k + 36] = bytes([rng.randrange(1, 22)]) + bytes(rng.randrange(256) for _ in range(35))
    return bytes(out)


def run_box(g, big, rng):
    """the models on one build; big: the gate (the 4000 build only)"""
    bad = []
    Ao, Bo, Co, Do, Fo, Eo, size = g.lay
    na = 2000 if g.label == 'GU' else N
    lab = '%s%s' % (g.label, ' gate on' if big else ' gate off' if g.syms else '')
    if g.syms: g.set('g_big', big)
    # ctor on zeros: entries constructed, D and E initialised, nothing written past the object
    g.uc.mem_write(OBJ, bytes(0x80000))
    g.writes.clear()
    g.call(CTOR, OBJ)
    vt = g.u32(OBJ + Ao)
    if any(g.u32(OBJ + Ao + 44 * k) != vt for k in range(na)) or any(g.u32(OBJ + Bo + 44 * k) != vt for k in range(PN)) or \
            any(g.u32(OBJ + Co + 44 * k) != vt for k in range(na)) or not vt:
        bad.append('%s: ctor: an entry of A, B or C without its vtable' % lab)
    if any(struct.unpack_from('<II', g.read(Do + 8 * k, 8)) != (0, 0xFFFF) for k in range(na)):
        bad.append('%s: ctor: D not {0, 0xffff} for %d entries' % (lab, na))
    if any(struct.unpack_from('<HHI', g.read(Eo + 8 * k, 8))[0::2] != (0xFFFF, 0) for k in range(na)):
        bad.append('%s: ctor: E not {0xffff, 0} for %d entries' % (lab, na))
    if max(g.writes) >= size: bad.append('%s: ctor wrote at +%#x, past the object (%#x)' % (lab, max(g.writes), size))
    # both boxes' size, the entry getter at the edges
    for up in range(4):
        for fl in range(3):
            g.user(up, fl)
            want = {0: (2000 + 400 * (up + fl)) if big else 1000 + 200 * (up + fl), 1: 300 + 100 * up + 200 * fl}
            for kind, w in want.items():
                got = g.call(SIZE, OBJ, kind)
                if got != w: bad.append('%s: size of box %d = %d, model %d (upgrades %d, flags %d)' % (lab, kind, got, w, up, fl))
                base = Ao if kind == 0 else Bo
                for idx, model in ((w - 1, OBJ + base + 44 * (w - 1)), (w, 0), (0xFFFF, 0)):
                    got = g.call(ENTRY, OBJ, kind, idx)
                    if got != model: bad.append('%s: entry %d of box %d = %#x, model %#x (size %d)' % (lab, idx, kind, got, model, w))
    # E's getter over the whole list and past it
    ev = [rng.randrange(0x10000) for _ in range(na)]
    for k, v in enumerate(ev): g.uc.mem_write(OBJ + Eo + 8 * k, struct.pack('<H', v))
    for k in (0, na // 2, na - 1, na, na + 15):
        got = g.call(E_GET, OBJ, k) & 0xFFFF
        if got != (ev[k] if k < na else 0xFFFF): bad.append('%s: E getter %d = %#x' % (lab, k, got))
    # the loader: GU's stream (2000 hunter entries, the Palico box, My Sets, Palico sets), the pair past 1999
    g.call(CTOR, OBJ)
    junk = bytes(rng.randrange(256) for _ in range(44))
    for k in range(2000, na): g.uc.mem_write(OBJ + Ao + 44 * k + 4, junk[4:40])   # the last character's
    hunter, palico, sets = entries(2000, rng), entries(PN, rng), bytes(rng.randrange(256) for _ in range(5440 + 1632))
    pair = entries(2000, rng) if big else None
    if g.syms:
        g.uc.mem_write(g.syms['g_eq_buf'], pair or bytes(72000))
        g.set('g_eq', g.syms['g_eq_buf'] if pair else 0)
    before = [g.read(Ao + 44 * k, 44) for k in range(na)]
    g.stream, g.calls = hunter + palico + sets, {}
    g.call(LOADER, OBJ, STREAM)
    step = g.calls.get('entry step', [])
    if step != ([OBJ + Ao + 44 * k for k in range(2000, na)] if g.syms else []) + \
            [OBJ + Ao + 44 * k for k in range(2000)] + [OBJ + Bo + 44 * k for k in range(PN)]:   # the hook's first
        bad.append('%s: loader: GU\'s per-entry step not once per entry (%d calls)' % (lab, len(step)))
    for k in range(na):
        e = g.read(Ao + 44 * k, 44)
        want = hunter[36 * k:36 * k + 36] if k < 2000 else (pair[36 * (k - 2000):36 * (k - 1999)] if pair else bytes(36))
        if e[4:40] != want or e[:4] != before[k][:4] or e[40:] != before[k][40:]:
            bad.append('%s: loader: entry %d' % (lab, k)); break
    if any(g.read(Bo + 44 * k + 4, 36) != palico[36 * k:36 * k + 36] for k in range(PN)):
        bad.append('%s: loader: the Palico box' % lab)
    if g.read(0x3E04C, len(sets)) != sets: bad.append('%s: loader: My Sets / Palico sets' % lab)
    # the new-character init (mode 0): GU's clear (0xdac14) of every entry of both boxes
    g.writes.clear()
    g.call(NEWCHAR, OBJ, 0)
    for what, base, n in (('hunter', Ao, na), ('Palico', Bo, PN)):
        for k in range(n):
            e = g.read(base + 44 * k, 44)
            if e[6:10] != bytes(4) or e[12:38] != bytes(26) or struct.unpack_from('<H', e, 4)[0] & 0x7FFF:
                bad.append('%s: new character: %s entry %d not cleared' % (lab, what, k)); break
    if max(g.writes) >= size: bad.append('%s: new character wrote past the object' % lab)
    # the dtor: every entry's dtor once (C, B, A)
    g.call(CTOR, OBJ)
    g.calls = {}
    g.call(DTOR, OBJ)
    got = sorted(g.calls.get('entry dtor', []))
    want = sorted([OBJ + Co + 44 * k for k in range(na)] + [OBJ + Bo + 44 * k for k in range(PN)] +
                  [OBJ + Ao + 44 * k for k in range(na)])
    if got != want: bad.append('%s: dtor: %d entry dtors, model %d' % (lab, len(got), len(want)))
    return bad


def main():
    img = bytearray(open(paths.GU_MAIN, 'rb').read()[:IMG_END].ljust(IMG_END, b'\0'))
    rng = random.Random(1)
    bad = run_box(Game(bytes(img), 'GU'), 0, rng)
    print('%s GU 2000 against the models' % ('ok' if not bad else 'FAIL'))
    words = build.equip_box_patches(bytes(img))
    with tempfile.TemporaryDirectory() as t:
        elf, syms = build_elf(bytes(img), t)
    for site, old, new in words:
        img[site:site + 4] = struct.pack('<I', new)
    b2 = []
    for big in (1, 0):
        g = Game(bytes(img), '4000', elf, syms)
        b2 += run_box(g, big, rng)
    print('%s 4000 (%d words, %d size calls; gate on and off) against the models' % (
        'ok' if not b2 else 'FAIL', len(words), len(build.EQUIP_SIZE_CALLS)))
    for b in (bad + b2)[:40]: print('FAIL ' + b)
    return 1 if bad or b2 else 0


if __name__ == '__main__':
    sys.exit(main())
