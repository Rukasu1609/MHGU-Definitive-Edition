"""equip_box_scan.py : the static scans behind notes/equip-box.md (GU main 1.4, read-only).

  python3 tools/study/equip_box_scan.py formula    every call of 0x525878 (box upgrades) in sEquipBox, by box kind:
                                                   0 = hunter box (x200 + 1000), 1 = Palico box (x100 + 300), shared
                                                   (the multiplier register picked by a kind branch, named), dead (r0
                                                   overwritten before use); and the counts
  python3 tools/study/equip_box_scan.py lr         the same as the return-address table a hook at 0x525878 would use
  python3 tools/study/equip_box_scan.py offsets    offsets into the object past the hunter box (>= 0x157dc), built by
                                                   movw / movt, add + add or add + load / store, by region and function,
                                                   in sEquipBox's methods and in every function that loads its global
  python3 tools/study/equip_box_scan.py bounds     #2000 / #16000 / #44000 in sEquipBox, its global's loaders and the
                                                   save-area functions (0x3e0000..0x3ea000)
  python3 tools/study/equip_box_scan.py kinds      the box-kind argument (r1) at every call of the kind methods
                                                   (0x1418e0 capacity, 0x143894 entry, 0x14394c page entry, 0x14935c
                                                   sort), by calling function
  python3 tools/study/equip_box_scan.py loaders    the functions that load sEquipBox's global (GOT 0x1839394)

Inputs: the GU disassembly index of tools/gulib/asm.py (dump/gu_main, made by tools/setup.py). Function bounds are
asm.starts' (call targets and code pointers), a function ending at the next start. The kind analysis is a forward
constant propagation over each function's branches (jump tables of `add pc` included), tracking only mov / movw
immediates, register copies, adds and the 0x525878 result; registers r0-r3, r12 die at a call. Only the instruction
shapes named are found: an offset held in a literal pool, computed by a multiply, or a pointer into the object kept
by another object, is not.
"""
import bisect, collections, os, re, struct, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import paths  # noqa: E402
sys.path.insert(0, paths.GU_PY)
import asm  # noqa: E402

POPCOUNT = 0x525878                 # popcount of sUserInfo +0x3614 bits 0..2 (box upgrades)
EQUIPBOX = (0x140af0, 0x14b900)     # sEquipBox's methods (newInstance 0x140afc .. the dti functions)
GOT = 0x1839394                     # GOT slot of the global [0x1856fe8]
OBJ_END = 0x3fbf4                   # GU's object size
REGIONS = [                         # GU's layout past the hunter box (+0x1c, 2000 x 44)
    (0x157dc, 'B Palico box 1000 x 44'), (0x203bc, 'C sort output 2000 x 44'), (0x35b7c, 'D list 2000 x 8'),
    (0x399fc, 'F flags 2000 x u8'), (0x3a1cc, 'E pairs 2000 x 8'), (0x3de4c, 'gap 0x200'),
    (0x3e04c, 'My Sets 40 x 136'), (0x3f58c, 'Palico sets 24 x 68'), (0x3fbec, 'tail'), (OBJ_END, 'past the end')]
KIND_METHODS = {0x1418e0: 'capacity', 0x143894: 'entry', 0x14394c: 'page entry', 0x14935c: 'sort'}
CONDS = ('eq', 'ne', 'hs', 'lo', 'mi', 'pl', 'vs', 'vc', 'hi', 'ls', 'ge', 'lt', 'gt', 'le')
CONDABLE = ('mov', 'movw', 'add', 'sub', 'b', 'bx', 'pop', 'ldr', 'str', 'orr', 'and', 'bl', 'ldrh', 'strh', 'ldrb',
            'strb', 'cmp', 'cmn', 'tst', 'movt', 'mvn', 'lsl', 'lsr', 'asr')
TOP = 'T'
REGN = {'ip': 'r12', 'lr': 'r14', 'sp': 'r13', 'pc': 'r15', 'fp': 'r11'}


def rn(x):
    return REGN.get(x.strip(), x.strip())


def imm_of(o):
    k = re.search(r'#(-?0x[0-9a-f]+|-?\d+)\]?!?$', o.split('@')[0].strip())
    return int(k.group(1), 0) if k else None


def split_cond(m):
    for c in CONDS:
        if m.endswith(c) and m[:-len(c)] in CONDABLE: return m[:-len(c)], c
    return m, None


def ops_of(o):
    return [x.strip() for x in o.split(',')] if o else []


def fbounds(f):
    st = asm.starts()
    i = bisect.bisect_right(st, f)
    return f, (st[i] if i < len(st) else f + 0x4000)


def func(a):
    return asm.func_start(a)


def written(m, o):
    base, _ = split_cond(m)
    ops = ops_of(o)
    if base in ('cmp', 'cmn', 'tst', 'teq', 'str', 'strh', 'strb', 'strd', 'b', 'bx', 'push', 'vpush', 'vstr', 'vpop'):
        return []
    if base == 'pop': return [rn(r) for r in re.findall(r'(r\d+|lr|pc|ip|fp)', o)]
    if ops and re.match(r'^(r\d+|ip|lr|fp)$', ops[0]): return [rn(ops[0])]
    return []


def jump_table(a, f0, f1):
    """`cmp rX, #n ... add rY, pc, #k; ldr; add pc, ..`: the n + 1 targets of the offset table at rY"""
    n = tb = None
    for b in range(a - 4, a - 40, -4):
        m, o = asm.INS.get(b, ('', ''))
        if m == 'add' and ', pc, #' in o and tb is None: tb = b + 8 + imm_of(o)
        if m == 'cmp' and imm_of(o) is not None:
            n = imm_of(o)
            break
    if n is None or tb is None: return []
    ts = [(tb + struct.unpack_from('<i', asm.MEM, tb + 4 * i)[0]) & 0xffffffff for i in range(n + 1)]
    return [t for t in ts if f0 <= t < f1]


def propagate(f):
    """{address: {register: frozenset of constants / 'P' (0x525878's result, through adds) | TOP}} on entry"""
    f0, f1 = fbounds(f)
    succ = {}
    for a in range(f0, f1, 4):
        m, o = asm.INS.get(a, ('?', ''))
        base, c = split_cond(m)
        s = []
        t = asm.target(a) if base == 'b' else None
        if t is not None and f0 <= t < f1: s.append(t)
        end = c is None and (base in ('b', 'bx') or base == 'pop' and 'pc' in o) or m == 'ldr' and o.startswith('pc')
        if base == 'add' and o.startswith('pc,'):
            end = True
            s += jump_table(a, f0, f1)
        if not end and a + 4 < f1: s.append(a + 4)
        succ[a] = s

    def val(S, x):
        if x.startswith('#'):
            i = imm_of(x)
            return frozenset([i]) if i is not None else TOP
        return S.get(rn(x), TOP)

    def join(x, y):
        out = {}
        for k in set(x) | set(y):
            p, q = x.get(k, TOP), y.get(k, TOP)
            out[k] = TOP if TOP in (p, q) or len(p | q) > 4 else p | q
        return out

    IN, work, n = {f0: {}}, [f0], collections.Counter()
    while work:
        a = work.pop()
        S = dict(IN[a])
        m, o = asm.INS.get(a, ('?', ''))
        base, c = split_cond(m)
        ops = ops_of(o)
        if base in ('mov', 'movw') and len(ops) == 2 and 'lsl' not in o:
            new = {rn(ops[0]): val(S, ops[1])}
        elif base == 'add' and len(ops) == 3 and 'lsl' not in o:
            x, y = val(S, ops[1]), val(S, ops[2])
            if TOP not in (x, y) and ('P' in x or 'P' in y): new = {rn(ops[0]): frozenset(['P'])}
            elif TOP not in (x, y) and len(x) * len(y) <= 4: new = {rn(ops[0]): frozenset(p + q for p in x for q in y)}
            elif x != TOP and 'P' in x or y != TOP and 'P' in y: new = {rn(ops[0]): frozenset(['P'])}
            else: new = {rn(ops[0]): TOP}
        elif base in ('bl', 'blx'):
            new = {r: TOP for r in ('r0', 'r1', 'r2', 'r3', 'r12', 'r14')}
            if asm.target(a) == POPCOUNT: new['r0'] = frozenset(['P'])
        else:
            new = {r: TOP for r in written(m, o)}
        for r, v in new.items():
            old = S.get(r, TOP)
            S[r] = (TOP if TOP in (old, v) else old | v) if c is not None else v
        for b in succ.get(a, []):
            if b not in IN:
                IN[b] = S
                work.append(b)
            else:
                j = join(IN[b], S)
                if j != IN[b] and n[b] < 50:
                    IN[b], n[b] = j, n[b] + 1
                    work.append(b)
    return IN


def dead(s):
    """r0 (the call's result) overwritten before any read on the straight path after the call"""
    for b in range(s + 4, s + 64, 4):
        m, o = asm.INS.get(b, ('?', ''))
        base, c = split_cond(m)
        ops = ops_of(o)
        w = written(m, o)
        reads = ops[1:] if w else ops
        if any(re.search(r'\br0\b', x) for x in reads): return False
        if base in ('b', 'bx', 'pop', 'bl', 'blx'): return base in ('bl', 'blx')
        if 'r0' in w and c is None: return True
    return False


def classify():
    """[(call site, function, kind, multiplier register or '', the multiply)] for every call in sEquipBox"""
    out, cache = [], {}
    for s in sorted(a for a in asm.callers().get(POPCOUNT, []) if EQUIPBOX[0] <= a < EQUIPBOX[1]):
        f = func(s)
        IN = cache.setdefault(f, propagate(f))
        hit = None
        for b in range(s + 4, s + 96, 4):
            m, o = asm.INS.get(b, ('?', ''))
            base, _ = split_cond(m)
            ops = ops_of(o)
            if base not in ('smlabb', 'smulbb', 'mla', 'mul') or b not in IN: continue
            x, y = IN[b].get(rn(ops[1]), TOP), IN[b].get(rn(ops[2]), TOP)
            if x != TOP and 'P' in x: reg, mult = ops[2], y
            elif y != TOP and 'P' in y: reg, mult = ops[1], x
            else: continue
            hit = (b, m, o, reg, mult)
            break
        if hit is None:
            out.append((s, f, 'dead' if dead(s) else '?', '', None))
            continue
        b, m, o, reg, mult = hit
        kinds = '?' if mult == TOP else ''.join(sorted({200: '0', 100: '1'}.get(v, '?') for v in mult))
        kind = {'0': '0', '1': '1', '01': 'shared'}.get(kinds, '?')
        out.append((s, f, kind, reg if kind == 'shared' else '', '%x %s %s' % (b, m, o)))
    return out


def has_imm(f, v):
    f0, f1 = fbounds(f)
    return any(imm_of(asm.INS.get(a, ('', ''))[1]) == v for a in range(f0, f1, 4) if '#' in asm.INS.get(a, ('', ''))[1])


def got_loaders():
    """functions loading GOT slot 0x1839394 (`ldr rY, [pc, #lit]` then `ldr rX, [pc, rY]`)"""
    out = set()
    for a, (m, o) in asm.INS.items():
        mm = re.match(r'^(\w+), \[pc, (\w+)\]$', o) if m == 'ldr' else None
        if not mm: continue
        for b in range(a - 4, a - 64, -4):
            m2, o2 = asm.INS.get(b, ('', ''))
            if m2 == 'ldr' and o2.startswith(mm.group(2) + ', [pc, #'):
                if (a + 8 + asm.pcrel_value(b)) & 0xffffffff == GOT: out.add(func(a))
                break
    return out


def region(v):
    i = bisect.bisect_right([r[0] for r in REGIONS], v) - 1
    return REGIONS[i][1] if i >= 0 else 'hunter box'


def big_offsets(lo, hi, keep):
    """(site, value, shape) of constants in [0x157dc, OBJ_END] built in functions keep() accepts"""
    out = []
    for a in range(lo, hi, 4):
        m, o = asm.INS.get(a, ('', ''))
        ops = ops_of(o)
        v = shape = None
        if m == 'movw' and len(ops) == 2:
            for b in range(a + 4, a + 40, 4):
                m2, o2 = asm.INS.get(b, ('', ''))
                if m2 == 'movt' and o2.startswith(ops[0] + ','):
                    v, shape = imm_of(o2) << 16 | imm_of(o), 'movw/movt'
                    break
                if o2.startswith(ops[0] + ','): break
        elif m in ('add', 'sub') and len(ops) == 3 and ops[2].startswith('#'):
            i1 = imm_of(o) * (1 if m == 'add' else -1)
            for b in range(a + 4, a + 24, 4):
                m2, o2 = asm.INS.get(b, ('', ''))
                ops2 = ops_of(o2)
                if m2 in ('add', 'sub') and len(ops2) == 3 and ops2[1] == ops[0] and ops2[2].startswith('#'):
                    v, shape = i1 + imm_of(o2) * (1 if m2 == 'add' else -1), 'add+add'
                    break
                mm = re.search(r'\[%s, #(-?0x[0-9a-f]+|-?\d+)\]' % ops[0], o2)
                if m2[:3] in ('ldr', 'str') and mm and abs(i1) >= 0x10000:
                    v, shape = i1 + int(mm.group(1), 0), 'add+mem'
                    break
                if ops2 and ops2[0] == ops[0]: break
        if v is not None and 0x157dc <= v <= OBJ_END and keep(func(a)): out.append((a, v, shape))
    return out


def main(what):
    if what in ('formula', 'lr'):
        r = classify()
        if what == 'lr':
            for k in ('0', 'shared'):
                print('kind %s: %s' % (k, ' '.join('%x%s' % (s + 4, ':' + reg if reg else '') for s, f, kk, reg, _ in r
                                                   if kk == k)))
            return
        for s, f, k, reg, mul in r:
            print('%x  in %x  kind %-6s %-4s %s' % (s, f, k, reg, mul or ''))
        cnt = collections.Counter(k for _, _, k, _, _ in r)
        print('%d calls in %d functions: %s' % (len(r), len({f for _, f, _, _, _ in r}), dict(cnt)))
        f0 = sorted({f for _, f, k, _, _ in r if k in ('0', 'shared') and not has_imm(f, 1000)})
        f1 = sorted({f for _, f, k, _, _ in r if k in ('1', 'shared') and not has_imm(f, 300)})
        print('kind 0 / shared functions without #1000: %s; kind 1 / shared without #300: %s' %
              (' '.join('%x' % f for f in f0) or '-', ' '.join('%x' % f for f in f1) or '-'))
        other = [a for a in asm.callers().get(POPCOUNT, []) if not EQUIPBOX[0] <= a < EQUIPBOX[1]]
        print('calls outside sEquipBox: %d (%s)' % (len(other), ' '.join(sorted({'%x' % func(a) for a in other}))))
    elif what == 'offsets':
        ld = got_loaders()
        hits = big_offsets(0, max(asm.INS) + 4, lambda f: f in ld or EQUIPBOX[0] <= f < EQUIPBOX[1])
        by = collections.defaultdict(lambda: collections.defaultdict(list))
        for a, v, shape in hits: by[region(v)][func(a)].append('%x=%x' % (a, v))
        for name, _ in [(n, 0) for _, n in REGIONS]:
            if name not in by: continue
            sites = sum(len(x) for x in by[name].values())
            print('%s: %d sites in %d functions' % (name, sites, len(by[name])))
            for f in sorted(by[name]): print('   %x: %s' % (f, ' '.join(by[name][f])))
        print('%d sites in all' % len(hits))
    elif what == 'bounds':
        ld = got_loaders()
        for v in (2000, 16000, 44000):
            sites = [a for a, (m, o) in asm.INS.items() if '#' in o and '[' not in o and imm_of(o) == v and
                     (EQUIPBOX[0] <= a < EQUIPBOX[1] or func(a) in ld or 0x3e0000 <= a < 0x3ea000)]
            print('#%d: %s' % (v, ' '.join('%x(%x: %s %s)' % (a, func(a), asm.INS[a][0], asm.INS[a][1]) for a in sorted(sites))))
    elif what == 'kinds':
        c = asm.callers()
        for m, name in KIND_METHODS.items():
            by = collections.defaultdict(list)
            for a in c.get(m, []):
                k = '?'
                for b in range(a - 4, a - 48, -4):
                    mm, o = asm.INS.get(b, ('', ''))
                    if o.startswith('r1,') or o.startswith('r1 '):
                        k = str(imm_of(o)) if mm == 'mov' and imm_of(o) is not None else 'reg'
                        break
                    if mm in ('bl', 'blx', 'b', 'bx', 'pop'): break
                by[k].append(func(a))
            print('%x %s: %s' % (m, name, '; '.join('r1=%s: %s' % (k, ' '.join(sorted({'%x' % f for f in v})))
                                                  for k, v in sorted(by.items()))))
    elif what == 'loaders':
        ld = sorted(got_loaders())
        print('%d functions: %s' % (len(ld), ' '.join('%x' % f for f in ld)))
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '')
