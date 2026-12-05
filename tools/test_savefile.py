"""test_savefile.py : module/savefile.c (the mod's file per character, the Item Box's slots 2300..) without the game.

Compiles savefile.c, modsave.c and util.c with the module's flags (module/build.py CFLAGS) and a stub for itembox.c
(the live box's slots 2300..), runs the hooks as ARM code under unicorn with GU modelled around them: a pack copies
the live character into its slot (0x3e75f8), a parse puts the slot (merged) into the live character and lays the
extension the loader hook would (save_parsed_ext), a save writes `system` then `system_backup` (the image as it is
after the write hook), a boot reads `system`. nn::fs is a dict that outlives the sessions and can refuse a write.
Each scenario then loads the characters again and checks the stacks past slot 2299 (notes/item-box.md, "Full" paths;
notes/mod-save-format.md, In the module). Exit 1 on any failure.

  python3 tools/test_savefile.py
"""
import os, struct, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'module'))
import build  # noqa: E402  (module/build.py: CFLAGS, modsave_quests_h)
import modsave as M  # noqa: E402
from test_save import run, STACK, RET  # noqa: E402
from test_modsave import synthetic  # noqa: E402
from unicorn import Uc, UcError, UC_ARCH_ARM, UC_MODE_ARM, UC_HOOK_INTR, UC_HOOK_CODE  # noqa: E402
from unicorn import arm_const as A  # noqa: E402

STUB = '''#include <stdint.h>
#include "modsave.h"
uint32_t g_main_base = 0x40000000u;
uint8_t g_live_ext[MS_EXT_BYTES];
const uint8_t *itembox_ext_live(void) { return g_live_ext; }
void itembox_loaded(void) {}
void equipbox_loaded(void) {}
'''
MAINB = 0x40000000
FS = {0x13f04b4: 'open', 0x13f04a8: 'create', 0x13f043c: 'size', 0x13f0448: 'read', 0x13f0454: 'write',
      0x13f0460: 'flush', 0x13f046c: 'close', 0x13f0424: 'delete'}     # savefile.c's nn::fs imports
IMAGE_SIZE = 0x4EB898
IMG, MGR, ST, REGS = 0x30000000, 0x2F000000, 0x2F010000, 0x2F020000
SLOT_OFF = [0x1000 + k * 0x120000 for k in range(3)]
Z = bytes(M.EXT_BYTES)


def build_elf(out):
    with open(os.path.join(out, 'modsave_quests.h'), 'w', encoding='utf-8') as f:
        f.write(build.modsave_quests_h())
    with open(os.path.join(out, 'stub.c'), 'w', encoding='utf-8') as f:
        f.write(STUB)
    with open(os.path.join(out, 'alloc.h'), 'w', encoding='utf-8') as f:     # port.h's, unused here
        f.write('#pragma once\n#define PORT_MONSTER_COUNT 10u\n#define PORT_TOUR_COUNT 0u\n#define PORT_STAGE_COUNT 0u\n')
    objs = []
    for src in (os.path.join(ROOT, 'module', 'savefile.c'), os.path.join(ROOT, 'module', 'modsave.c'),
                os.path.join(ROOT, 'module', 'util.c'), os.path.join(out, 'stub.c')):
        o = os.path.join(out, os.path.basename(src) + '.o')
        run('clang', *build.CFLAGS, '-Wno-unused-but-set-global', '-I', out, '-I', os.path.join(ROOT, 'module'),
            '-c', src, '-o', o)
        objs.append(o)
    elf = os.path.join(out, 'test_savefile.elf')
    run('ld.lld', '-static', '-e', '0', '--image-base=0x10000', '-o', elf, *objs)
    syms = {p[2]: int(p[0], 16) for p in (l.split() for l in run('llvm-nm', elf).splitlines()) if len(p) == 3}
    return open(elf, 'rb').read(), syms


class Game:
    """one session of the game: the module's statics fresh, the disk shared"""
    def __init__(self, elf, syms, disk):
        self.syms, self.disk, self.fail, self.log, self.handles, self.tick = syms, disk, set(), [], {}, 0
        uc = self.uc = Uc(UC_ARCH_ARM, UC_MODE_ARM)
        uc.ctl_set_cpu_model(A.UC_CPU_ARM_MAX)
        phoff, phentsize, phnum = struct.unpack_from('<I', elf, 0x1C)[0], *struct.unpack_from('<HH', elf, 0x2A)
        for i in range(phnum):
            typ, off, vaddr, _, filesz, memsz = struct.unpack_from('<6I', elf, phoff + i * phentsize)
            if typ != 1 or not memsz: continue                            # PT_LOAD
            for page in range(vaddr & ~0xFFF, (vaddr + memsz + 0xFFF) & ~0xFFF, 0x1000):
                try: uc.mem_map(page, 0x1000)
                except UcError: pass                                      # shared with the segment before
            uc.mem_write(vaddr, elf[off:off + filesz])
        for base, size in ((STACK - 0x100000, 0x100000), (RET, 0x1000), (MAINB + 0x13f0000, 0x1000), (MGR, 0x40000),
                           (IMG, (IMAGE_SIZE + 0xFFF) & ~0xFFF)):
            uc.mem_map(base, size)
        for a in FS: uc.mem_write(MAINB + a, struct.pack('<I', 0xE12FFF1E))   # bx lr, after on_fs
        uc.reg_write(A.UC_ARM_REG_C1_C0_2, uc.reg_read(A.UC_ARM_REG_C1_C0_2) | (0xF << 20))
        uc.reg_write(A.UC_ARM_REG_FPEXC, 0x40000000)
        uc.hook_add(UC_HOOK_INTR, self.on_svc)
        uc.hook_add(UC_HOOK_CODE, self.on_fs, begin=MAINB + 0x13f0000, end=MAINB + 0x13f0FFF)
        uc.mem_write(IMG, bytes(disk['system']) if 'system' in disk else b''.join(
            struct.pack('<I', o) for o in [0, 0, 0, 0] + SLOT_OFF))      # a new image: the slot offsets at +0x10
        self.live = None
        if 'system' in disk:                                              # GU's read at boot
            self.mgr('system')
            self.hook('save_read_c', R4=MGR)

    def on_svc(self, uc, intno, _):
        imm = struct.unpack('<I', uc.mem_read(uc.reg_read(A.UC_ARM_REG_PC) - 4, 4))[0] & 0xFFFFFF
        if imm == 0x27:                                                   # logf
            p, n = uc.reg_read(A.UC_ARM_REG_R0), uc.reg_read(A.UC_ARM_REG_R1)
            self.log.append(bytes(uc.mem_read(p, n)).decode('utf-8', 'replace'))
        elif imm == 0x1E:                                                 # systick
            self.tick += 1000
            uc.reg_write(A.UC_ARM_REG_R0, self.tick); uc.reg_write(A.UC_ARM_REG_R1, 0)
        else:
            raise RuntimeError('svc %#x' % imm)

    def cstr(self, p):
        b = bytes(self.uc.mem_read(p, 64))
        return b[:b.index(0)].decode()

    def on_fs(self, uc, addr, size, _):
        r = [uc.reg_read(x) for x in (A.UC_ARM_REG_R0, A.UC_ARM_REG_R1, A.UC_ARM_REG_R2, A.UC_ARM_REG_R3)]
        stk = struct.unpack('<2I', uc.mem_read(uc.reg_read(A.UC_ARM_REG_SP), 8))
        op, ret, off = FS[addr - MAINB], 0, r[2] | r[3] << 32
        if op == 'open':
            p = self.cstr(r[1])
            if p not in self.disk: ret = 0x202
            else:
                self.handles[len(self.handles) + 1] = p
                uc.mem_write(r[0], struct.pack('<I', len(self.handles)))
        elif op == 'create':
            p = self.cstr(r[0])
            if p in self.fail: ret = 1
            else: self.disk[p] = bytearray(off)
        elif op == 'size':
            uc.mem_write(r[0], struct.pack('<q', len(self.disk[self.handles[r[1]]])))
        elif op == 'read':
            d = self.disk[self.handles[r[1]]][off:off + stk[1]]
            uc.mem_write(stk[0], bytes(d)); uc.mem_write(r[0], struct.pack('<I', len(d)))
        elif op == 'write':
            p = self.handles[r[0]]
            if p in self.fail: ret = 0x1234
            else: self.disk[p][off:off + stk[1]] = bytes(uc.mem_read(stk[0], stk[1]))
        elif op == 'delete':
            self.disk.pop(self.cstr(r[0]), None)
        uc.reg_write(A.UC_ARM_REG_R0, ret)

    def call(self, name, *args):
        for i, a in enumerate(args): self.uc.reg_write(A.UC_ARM_REG_R0 + i, a)
        self.uc.reg_write(A.UC_ARM_REG_SP, STACK - 0x100)
        self.uc.reg_write(A.UC_ARM_REG_LR, RET)
        self.uc.emu_start(self.syms[name], RET, count=2_000_000_000)
        return self.uc.reg_read(A.UC_ARM_REG_R0)

    def hook(self, name, R1=0, R4=0):
        self.uc.mem_write(REGS, struct.pack('<8I', 0, R1, 0, 0, R4, 0, 0, 0))
        return self.call(name, REGS)

    def mgr(self, name):
        for o, v in ((0xCC4, 1), (0x4C, 0xC), (0x48, IMAGE_SIZE), (0x44, IMG), (0x24, 0)):
            self.uc.mem_write(MGR + o, struct.pack('<I', v))
        self.uc.mem_write(MGR + 0xE98, name.encode() + b'\0')

    def ext(self): return bytes(self.uc.mem_read(self.syms['g_live_ext'], M.EXT_BYTES))
    def set_ext(self, b): self.uc.mem_write(self.syms['g_live_ext'], b)
    def stream(self, k): self.uc.mem_write(ST, struct.pack('<4I', 0, 0, IMG + SLOT_OFF[k], IMG))

    # GU, modelled
    def parse(self, k):
        self.stream(k)
        self.hook('save_parse_c', R1=ST)
        self.live = bytearray(self.uc.mem_read(IMG + SLOT_OFF[k], M.SLOT_SIZE))
        p = self.call('save_parsed_ext')
        self.set_ext(bytes(self.uc.mem_read(p, M.EXT_BYTES)) if p else Z)
        self.hook('save_parsed_c')
        return self

    def new_character(self, slot):                                       # 0x5217d0 -> itembox.c item_box_new_c
        self.call('save_box_new')
        self.set_ext(Z)
        self.live = bytearray(slot)

    def pack(self, k):
        self.stream(k)
        self.hook('save_pack_c', R1=ST)
        self.uc.mem_write(IMG + SLOT_OFF[k], bytes(self.live))
        self.uc.mem_write(IMG + 4 + k, b'\1')

    def write(self, name):
        self.mgr(name)
        self.hook('save_write_c', R4=MGR)
        self.disk[name] = bytearray(self.uc.mem_read(IMG, IMAGE_SIZE))

    def save(self):
        self.write('system')
        self.write('system_backup')


def main():
    with tempfile.TemporaryDirectory() as t:
        elf, syms = build_elf(t)
    quests = M.quest_bits()
    bad = 0

    def ext(*stacks):
        b = bytearray(M.EXT_BYTES)
        for i, iid, c in stacks: struct.pack_into('<HH', b, 4 * i, iid, c)
        return bytes(b)

    def char(seed):
        s = synthetic(quests)
        M.setbits(s, M.BOX, 19 * 6 + 12, 7, seed)                       # which character
        return s

    def bump(g, n):                                                       # an added stack's count: the body changes
        M.setbits(g.live, M.BOX, 19 * 5 + 12, 7, n)

    def bumped(g): return M.getbits(g.live, M.BOX, 19 * 5 + 12, 7)

    def check(what, ok, g):
        nonlocal bad
        print('%s %s' % ('ok' if ok else 'FAIL', what))
        if not ok:
            bad += 1
            print('\n'.join('    ' + l for l in g.log[-10:]))

    E = [ext((0, 100 + k, 99), (5, 2981, 3 + k)) for k in range(3)]

    def world():
        """three characters, each saved on its own: character k's slots 2300.. = E[k]"""
        disk = {}
        g = Game(elf, syms, disk)
        for k in range(3):
            g.new_character(char(10 + k)); g.set_ext(E[k]); g.pack(k); g.save()
        return disk

    def load(disk, k): return Game(elf, syms, disk).parse(k)

    disk = world()
    g = load(disk, 1); g.parse(0); g.pack(0); g.save()
    check('another character loaded, then saved: its own', [load(disk, k).ext() for k in range(3)] == E, g)

    disk = world()
    g = load(disk, 0); g.pack(1); g.save()
    check("a slot packed while the live box is another's keeps its own file's", load(disk, 1).ext() == E[1] and
          load(disk, 0).ext() == E[0], g)

    disk = world()
    g = Game(elf, syms, disk)
    g.uc.mem_write(IMG + 4 + 2, b'\0'); g.save()                         # slot 3 deleted, its file left
    g = load(disk, 0)
    g.new_character(char(77)); g.set_ext(ext((3, 200, 5))); g.pack(2); g.save()
    check("a new character over a deleted one's file: its own, slot 1's untouched", load(disk, 2).ext() ==
          ext((3, 200, 5)) and load(disk, 0).ext() == E[0], g)
    g = Game(elf, syms, disk); g.new_character(char(78)); g.pack(2); g.save()
    check('a new character with nothing past 2299: none', load(disk, 2).ext() == Z, g)

    disk = world()
    g = load(disk, 0); g.pack(0); g.save()
    for k in range(3): g.parse(k); g.pack(k)                              # the title's Game Settings: 0x3e7f90
    g.save()
    check('back to the title, every slot parsed and packed, saved', [load(disk, k).ext() for k in range(3)] == E, g)

    disk = world()                                                        # a second file in one commit
    g = Game(elf, syms, disk)
    g.parse(0); bump(g, 50); g.pack(0)
    g.parse(1); bump(g, 51); g.pack(1)
    g.save()
    h = load(disk, 0)
    check('full (second file), extension as on disk: laid from that file, the slot as saved',
          h.ext() == E[0] and bumped(h) == 50, g)
    h.pack(0); h.save()
    h = load(disk, 0)
    check('... and split at its next save', h.ext() == E[0] and bumped(h) == 50, g)

    disk = world()
    g = Game(elf, syms, disk)
    g.parse(0); bump(g, 50); g.set_ext(ext((9, 300, 1))); g.pack(0)
    g.parse(1); bump(g, 51); g.pack(1)
    g.save()
    check('full (second file), extension changed: its file at the system_backup write',
          load(disk, 0).ext() == ext((9, 300, 1)) and load(disk, 1).ext() == E[1], g)

    for second in (True, False):
        disk = world()
        g = load(disk, 0); bump(g, 60); g.set_ext(ext((7, 123, 4))); g.pack(0)
        g.fail = {'savedata:\\mhgu_de_1.bin'}
        g.write('system')
        if second: g.fail = set()
        g.write('system_backup')
        h = load(disk, 0)
        check('file write failed, the system_backup write %s: %s' % (
              ('wrote it', 'the extension saved') if second else ('failed too', 'none (lost, logged), nothing stale')),
              h.ext() == (ext((7, 123, 4)) if second else Z) and bumped(h) == 60, g)
    disk = world()
    g = load(disk, 0); bump(g, 61); g.pack(0); g.fail = {'savedata:\\mhgu_de_1.bin'}; g.save()
    check('file write failed, extension as on disk: laid from that file', load(disk, 0).ext() == E[0], g)

    print('all ok' if not bad else '%d check(s) failed' % bad)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
