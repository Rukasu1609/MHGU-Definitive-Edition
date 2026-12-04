"""item_box_scan.py : the static scans behind notes/item-box.md (GU main 1.4, read-only).

  python3 tools/study/item_box_scan.py callers     every bl / blx to each sItemBox method, by calling function
  python3 tools/study/item_box_scan.py formula     the callers of 0x525878 (box upgrades) outside sEquipBox and sItemBox
  python3 tools/study/item_box_scan.py offsets     movw / mov / add / cmp with the box's sizes and offsets, by function
  python3 tools/study/item_box_scan.py caps        #99 / #100 / #98 / #1000 / #999 in the sItemBox methods

Inputs: the GU disassembly index of tools/gulib/asm.py (dump/gu_main, made by tools/setup.py). Function starts are
tools/sym.py func_start's. Only the instruction shapes named are found: an offset built by arithmetic or held in a
literal pool, or a call through a pointer, is not.
"""
import collections, os, re, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import paths  # noqa: E402
sys.path.insert(0, paths.GU_PY)
import asm, sym  # noqa: E402

METHODS = [0x198da8, 0x198f04, 0x198f44, 0x198f90, 0x198fe8, 0x199048, 0x1990dc, 0x199390, 0x19945c, 0x19956c,
           0x1995b4, 0x1996d4, 0x19974c, 0x199830, 0x199934, 0x1999b4, 0x199a58, 0x199ae4, 0x199d6c, 0x199e00,
           0x199e98, 0x19a4dc, 0x19a4ec, 0x19a55c, 0x19a5d4, 0x19a7f8, 0x19a84c, 0x19a8d8, 0x19aa88, 0x19aab0,
           0x19aac4, 0x19aaec, 0x19ab48, 0x19aba8, 0x19abc4, 0x19abe0, 0x19b110, 0x19b1f4]
ITEMBOX = (0x198da8, 0x19b394)     # sItemBox's methods (vt5 0x19b384 ends the block)
EQUIPBOX = (0x140f60, 0x14b69c)    # sEquipBox's
OFFSETS = {0x240a, 0x47fa, 0x59f2, 0x59d8, 0x62f0, 0x23f0, 0x47e0, 0x72e4, 0x8fc, 0x8fb, 0x8fd}
SHAPE = re.compile(r'^(movw|mov|add|sub|cmp)$')
IMM = re.compile(r'#(0x[0-9a-f]+|\d+)$')


def func(a):
    return sym.func_start('gu', a)[0]


def grouped(sites):
    fs = collections.OrderedDict()
    for a in sorted(sites):
        fs.setdefault(func(a), []).append(a)
    return ' '.join('%x(%s)' % (f, ','.join('%x' % a for a in v)) for f, v in fs.items())


def imm_sites(lo, hi, values):
    out = collections.defaultdict(list)
    for a in range(lo, hi, 4):
        m, o = asm.INS.get(a, ('', ''))
        k = IMM.search(o.split('@')[0].strip())
        if SHAPE.match(m) and k:
            v = int(k.group(1), 0)
            if v in values: out[v].append(a)
    return out


def main(what):
    calls = asm.callers()
    if what == 'callers':
        for m in METHODS:
            print('%x: %s' % (m, grouped(calls.get(m, [])) or '-'))
    elif what == 'formula':
        other = [a for a in calls.get(0x525878, []) if not (EQUIPBOX[0] <= a < EQUIPBOX[1] or ITEMBOX[0] <= a < ITEMBOX[1])]
        print('%d calls of 0x525878, %d outside sEquipBox / sItemBox: %s' % (len(calls.get(0x525878, [])), len(other),
                                                                          grouped(other) or '-'))
    elif what == 'offsets':
        hits = imm_sites(0, max(asm.INS) + 4, OFFSETS)
        for v in sorted(hits):
            print('#0x%x: %s' % (v, grouped(hits[v])))
    elif what == 'caps':
        hits = imm_sites(ITEMBOX[0], ITEMBOX[1], {98, 99, 100, 999, 1000})
        for v in sorted(hits):
            print('#%d: %s' % (v, ' '.join('%x' % a for a in hits[v])))
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '')
