"""test_itembox.py : GU's own sItemBox methods with the 4600-slot words (module/build.py item_box_patches) under
unicorn, without the game (notes/item-box.md "Built").

MHGU 1.4 main (mem.bin, flat, at 0: unrelocated pointers are valid there) runs each method on random boxes of a fake
sItemBox, with a fake sUserInfo for each slot count (box upgrades 0..3, flags 0..2) and the item record / obtained
calls stubbed. Every method is checked against a model of GU's rules (stacks of 99) with the doubled slot count, and
the same models are checked against unpatched GU with GU's count first (so they are GU's rules). Also: no method
writes outside the box (+0x1a..+0x47fa), the flags (+0x47fa, one byte per slot) and the sorted copy (+0x72e4); a box
whose first 2300 slots are full takes a new item in slot 2300. Exit 1 on any failure.

  python3 tools/test_itembox.py [ROUNDS]
"""
import os, random, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'module'))
import paths  # noqa: E402
import build  # noqa: E402  (module/build.py: item_box_patches)
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_HOOK_CODE, UC_HOOK_MEM_WRITE, UC_HOOK_MEM_UNMAPPED  # noqa: E402
from unicorn import arm_const as A  # noqa: E402

IMG_END = 0x2147000
OBJ, USER, MGR, REC, STACK, RET = 0x30000000, 0x31000000, 0x32000000, 0x33000000, 0x3F000000, 0x3D000000
G_USER, G_MGR, G_BOX = 0x1897F78, 0x18583A8, 0x1858438
ITEM_RECORD, OBTAINED_SET = 0x194228, 0x1943D4
BOX, FLAGS, SORTED, OBJ_SIZE = 0x1A, 0x47FA, 0x72E4, 0xBAC4
GU_BOX, GU_FLAGS, GU_SORTED = 2300, 0x59F2, 0x240A


class Game:
    def __init__(self, img, slots_max, flags, sorted_):
        self.n, self.flags, self.sorted = slots_max, flags, sorted_
        uc = self.uc = Uc(UC_ARCH_ARM, UC_MODE_ARM)
        uc.mem_map(0, IMG_END)
        uc.mem_write(0, img)
        for base in (OBJ, USER, MGR, REC, STACK - 0x100000, RET):
            uc.mem_map(base, 0x100000)
        uc.mem_write(G_USER, struct.pack('<I', USER))
        uc.mem_write(G_MGR, struct.pack('<I', MGR))
        uc.mem_write(G_BOX, struct.pack('<I', OBJ))
        self.bad_writes = []
        uc.hook_add(UC_HOOK_CODE, self.on_stub, begin=ITEM_RECORD, end=ITEM_RECORD)
        uc.hook_add(UC_HOOK_CODE, self.on_stub, begin=OBTAINED_SET, end=OBTAINED_SET)
        uc.hook_add(UC_HOOK_MEM_WRITE, self.on_write, begin=OBJ, end=OBJ + 0x100000)
        uc.hook_add(UC_HOOK_MEM_UNMAPPED, lambda uc, acc, a, size, v, _: sys.exit('unmapped %#x at pc %#x' % (
            a, uc.reg_read(A.UC_ARM_REG_PC))) or False)

    def on_stub(self, uc, addr, size, _):
        uc.reg_write(A.UC_ARM_REG_R0, REC if addr == ITEM_RECORD else 0)   # one record of zeros for every ID
        uc.reg_write(A.UC_ARM_REG_PC, uc.reg_read(A.UC_ARM_REG_LR))

    def on_write(self, uc, acc, a, size, v, _):
        o = a - OBJ
        ok = (BOX <= o < BOX + 4 * self.n or self.flags <= o < self.flags + self.n or
              self.sorted <= o < self.sorted + 4 * self.n)
        if not ok: self.bad_writes.append((o, uc.reg_read(A.UC_ARM_REG_PC)))

    def user(self, upgrades, flags):
        self.uc.mem_write(USER + 0x3614, struct.pack('<I', (1 << upgrades) - 1))
        self.uc.mem_write(USER + 0x958, struct.pack('<I', (1 << 21 if flags > 0 else 0) | (1 << 22 if flags > 1 else 0)))

    def call(self, addr, *args):
        uc, sp = self.uc, STACK - 0x1000
        for i, a in enumerate(args[:4]):
            uc.reg_write((A.UC_ARM_REG_R0, A.UC_ARM_REG_R1, A.UC_ARM_REG_R2, A.UC_ARM_REG_R3)[i], a & 0xFFFFFFFF)
        uc.mem_write(sp, b''.join(struct.pack('<I', a & 0xFFFFFFFF) for a in args[4:]) or b'\0' * 4)
        uc.reg_write(A.UC_ARM_REG_SP, sp)
        uc.reg_write(A.UC_ARM_REG_LR, RET)
        uc.emu_start(addr, RET, count=200_000_000)
        return uc.reg_read(A.UC_ARM_REG_R0)

    def put(self, box):
        self.uc.mem_write(OBJ + BOX, b''.join(struct.pack('<Hh', i, c) for i, c in box))

    def box(self):
        b = bytes(self.uc.mem_read(OBJ + BOX, 4 * self.n))
        return [struct.unpack_from('<Hh', b, 4 * k) for k in range(self.n)]

    def u32(self, a):
        return struct.unpack('<I', bytes(self.uc.mem_read(a, 4)))[0]


def run(g, slots_of, rounds, rng, label):
    """the methods against the models; slots_of(upgrades, flags) = the slot count the methods should use"""
    bad = []
    n = g.n
    for r in range(rounds):
        up, fl = rng.randrange(4), rng.randrange(3)
        g.user(up, fl)
        S = slots_of(up, fl)
        got = g.call(0x198F04)
        if got != S: bad.append('%s: slot count %d, model %d (upgrades %d, flags %d)' % (label, got, S, up, fl)); continue
        # a box: some IDs in many stacks, empty slots here and there, stacks past S too (GU never reads them)
        ids = [rng.randrange(1, 40) for _ in range(8)]
        full = rng.random() < 0.3
        box = []
        for k in range(n):
            if k < S and (full or rng.random() < 0.7): box.append((rng.choice(ids), rng.randrange(1, 100)))
            elif k >= S and rng.random() < 0.1: box.append((rng.choice(ids), rng.randrange(1, 100)))
            else: box.append((0, 0))
        g.put(box)
        g.bad_writes.clear()
        id_ = rng.choice(ids + [77])
        live = box[:S]
        total = sum(c for i, c in live if i == id_)
        empty = sum(1 for i, _ in live if i == 0)
        room = 99 if empty else min(99, sum(99 - c for i, c in live if i == id_))
        for name, addr, args, model in (
                ('total', 0x199048, (OBJ, id_), total),
                ('empty', 0x199934, (OBJ,), empty),
                ('room', 0x199390, (OBJ, id_), room),
                ('last slot', 0x198F44, (OBJ, id_), max((k for k in range(n) if box[k][0] == id_), default=0xFFFF)),
                ('first slot', 0x198F90, (OBJ, id_), min((k for k in range(n) if box[k][0] == id_), default=0xFFFF))):
            got = g.call(addr, *args) & 0xFFFF
            if got != model: bad.append('%s: %s of %d = %d, model %d (slots %d)' % (label, name, id_, got, model, S))
        held = [k for k in range(n) if box[k][0] == id_]
        if held:   # 0x198fe8: from the last slot down, a strictly smaller count wins
            best = held[-1]
            for k in reversed(held):
                if box[k][1] < box[best][1]: best = k
            got = g.call(0x198FE8, OBJ, id_) & 0xFFFF
            if got != best: bad.append('%s: smallest stack of %d at %d, model %d' % (label, id_, got, best))
        # add: GU's rules (room, then 99s) seen as totals, caps and the slots it may touch
        add = rng.randrange(1, 120)
        code = g.call(0x1990DC, OBJ, id_, add, USER + 0x9000)
        after = g.box()
        want = 5 if add > room else (0, 1)
        if (code not in want) if isinstance(want, tuple) else code != want:
            bad.append('%s: add %d of %d returned %d (room %d)' % (label, add, id_, code, room))
        t2 = sum(c for i, c in after[:S] if i == id_)
        if t2 != total + (0 if code == 5 else add): bad.append('%s: add %d: total %d -> %d' % (label, add, total, t2))
        if after[S:] != box[S:]: bad.append('%s: add touched a slot past the count' % label)
        if any(c > 99 for _, c in after): bad.append('%s: add made a stack past 99' % label)
        # remove: as much as is there
        g.put(box)
        take = min(total, rng.randrange(1, 150))
        g.call(0x1995B4, OBJ, id_, take)
        after = g.box()
        if sum(c for i, c in after[:S] if i == id_) != total - take or after[S:] != box[S:]:
            bad.append('%s: remove %d of %d' % (label, take, id_))
        # flags: mode 0 = all clear, 1 = all set, 4 = count > 0, over the slot count
        g.put(box)
        for mode, model in ((0, [0] * S), (1, [1] * S), (4, [1 if c > 0 else 0 for _, c in live])):
            g.uc.mem_write(OBJ + g.flags, b'\x07' * n)
            g.call(0x199E98, OBJ, mode, 0)
            fl_ = list(g.uc.mem_read(OBJ + g.flags, n))
            if fl_[:S] != model or fl_[S:] != [7] * (n - S): bad.append('%s: flags mode %d' % (label, mode))
        # the sorted copy back into the box
        sc = [(rng.randrange(0, 40), rng.randrange(0, 100)) for _ in range(n)]
        g.uc.mem_write(OBJ + g.sorted, b''.join(struct.pack('<Hh', i, c) for i, c in sc))
        g.call(0x199D6C, OBJ)
        if g.box() != sc[:S] + box[S:]: bad.append('%s: sorted copy back' % label)
        for o, pc in g.bad_writes[:3]:
            bad.append('%s: a write at +%#x (pc %#x)' % (label, o, pc))
    return bad


def main(a):
    rounds = int(a[0]) if a else 40
    img = bytearray(open(paths.GU_MAIN, 'rb').read()[:IMG_END].ljust(IMG_END, b'\0'))
    rng = random.Random(1)
    bad = []
    # the models against GU's own methods, GU's count
    gu = Game(bytes(img), GU_BOX, GU_FLAGS, GU_SORTED)
    bad += run(gu, lambda u, f: 1000 + 300 * u + 200 * f, rounds, rng, 'GU')
    print('%s GU 2300 against the models' % ('ok' if not bad else 'FAIL'))
    words = build.item_box_patches(bytes(img))
    for site, old, new in words:
        img[site:site + 4] = struct.pack('<I', new)
    g = Game(bytes(img), 2 * GU_BOX, FLAGS, SORTED)
    b2 = run(g, lambda u, f: 2000 + 600 * u + 400 * f, rounds, rng, '4600')
    # the first 2300 slots full: a new ID lands in slot 2300
    g.user(1, 0)                                     # 2600 slots
    g.put([(1 + k % 30, 99) for k in range(GU_BOX)] + [(0, 0)] * GU_BOX)
    code = g.call(0x1990DC, OBJ, 35, 5, USER + 0x9000)
    if code != 0 or g.box()[GU_BOX] != (35, 5) or g.u32(USER + 0x9000) & 0xFFFF != GU_BOX:
        b2.append('4600: a full first 2300 slots: add returned %d, slot 2300 = %s' % (code, g.box()[GU_BOX]))
    print('%s 4600 (%d words) against the models' % ('ok' if not b2 else 'FAIL', len(words)))
    for b in (bad + b2)[:40]: print('FAIL ' + b)
    return 1 if bad or b2 else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
