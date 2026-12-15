"""react_delex.py : Delex's 4U reaction tables (categories 10 and 11) for module/ems049_react.c.

  react_delex.py list     every case of both halves with its table in readable form (stdout)
  react_delex.py          writes monsters/4u/delex/module/ems049_react.inc (tables + case lists, included by
                          ems049_react.c); refuses any op, movement type or end it does not know

4U v1.1 (read 2026-12-13, C): slot 44 0x871b0c sends category 10 to 0x87081c and 11 to 0x871c94. Both pick a table by
the number W+0x1cb in two halves, by the spawn byte 3 W+0x797e (1 or 2 = "V12", anything else = "V0"), and tail-call
the reaction player 0x9197c0(this, table, flag) = GU 0xa134c (Gogmazios em089_react.c, C). Number 7 calls the hit
direction 0x938620 first and does not use its result. Numbers without a case end the action (vt+0x164); category 11
has a default table. The case lists below were resolved by running the two compare trees for every number 0..255 in a
scratch emulator and are the same numbers notes/plan.md "Phase 4" lists.

Tables: 8-byte ops {u32 op, u32 arg}. Ops used by these 45 tables, each read in both interpreters (4U 0x93188c, GU
0x9ef3c; 0 / 1 / 3 / 0x16 / 0xfe-with-data: Dah'ren em092_react.c; 4 / 5 / 0xb / 0xd / 0x1f / 0x20 / 0x21 / 0x22:
notes/plan.md "Phase 4"):
  0 / 1    24-byte motion descriptor (blend / start s32 in 4U, float in GU)
  3 4 5 0xb 0xd 0x21 0x22   a plain value
  0x11     a pointer stored at W+0x5a4 / rec+0x564: {u8 kind, u32 value, table}; while the player waits for a motion,
           4U 0x94a39c / GU 0xa14a4 test it by the kind and switch to that table. Every Delex record is {5, 0x800,
           table}, and kind 5 does nothing in both games (4U jump table 0x94a3c4 entry 5 = the exit 0x94a48c; GU
           0xa14c0 entry 5 = the exit 0xa1a40) (C): the record is written with a null table.
  0x16     pointer to a float (vertSet)
  0x1f     pointer to 9 floats + byte +0x24 (40 bytes, copied as is); 0xff09b8 / 0xff09e0 / 0xff0a08 are filled by
           4U's static initializer (INIT below)
  0x20     pointer to 3 words (the angles)
  0xfd     ends the table: by the number, setAction(10, next) (4U 0x932cd0 -> 0x92b178, GU 0x9fe7c -> 0x76a58): 29 ->
           30, 33 -> 34, 38 -> 39, 52 -> 53, 57 -> 58, 63 -> 64, 99 -> 100, 125 -> 126, 131 -> 132 in BOTH games (C)
  0xfe     ends the table. With data {u8 cat, u8 num}: setActionNext (C both). Without: by the number (4U 0x932634,
           GU 0xa0070): 30 -> 10/68, 31 -> 42, 32 -> 43, 34 -> 72, 35 -> 44, 36 -> 45 in both games (C); 53 / 54 / 55
           -> 68 / 42 / 43 in 4U but 229 / 230 / 231 in GU (C): for those three numbers the table is written with
           explicit data {10, 4U's number}, so the Delex continues as in 4U.
  0xff     end
Movement types in the descriptors: 0 none, 2 / 7 = 6 floats (some in 4U .bss, INIT below), 6 = a curve {key, value},
negative key ends (Dah'ren em092_react.c).
Category 11 (death): 4U's tables end without op 7. notes/porting-guide.md "Death needs the GU end": a GU death table
ends with op 7 then 0xff, else the dead monster never reaches 12/255. So op 7 is put before the 0xff of the
category-11 tables: GU's need, NOT in 4U's data (S: seen in game for large monsters only; untested for a small one).
"""
import os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import paths   # noqa: E402

OUT = os.path.join(os.path.dirname(HERE), 'module', 'ems049_react.inc')
BASE4 = 0x100000
_MEM = None

# 4U's static initializer 0xd2936c..0xd294c0 (C: every vstr / vstmia of it run in a scratch emulator): float words it
# writes over .data zeros (0xff09b8.., the op-0x1f data) and into .bss (0x10b76c8.., movement data)
INIT = {
    0xff09bc: 0x41f4999a, 0xff09c8: 0xbf133333, 0xff09d4: 0x40800000,           # 30.575, -0.575, 4.0
    0xff09e4: 0x41f4999a, 0xff09f0: 0xbf133333, 0xff09fc: 0x40200000,           # 30.575, -0.575, 2.5
    0xff0a10: 0xc1200000, 0xff0a28: 0x40a00000,                                 # -10.0, 5.0
    0x10b76cc: 0x41f00000,                                                      # 30.0
    0x10b76e4: 0x42040000, 0x10b76f0: 0xc0400000,                               # 33.0, -3.0
    0x10b76fc: 0x422f0000, 0x10b7708: 0xbfa00000,                               # 43.75, -1.25
    0x10b7714: 0x41880000,                                                      # 17.0
}
BSS = (0x10b76c8, 0x10b7728)     # the initializer's .bss block: unwritten words are 0

# category 10: number -> (table, flag); 'dir' numbers call 0x938620 first (result unused)
C10_V0 = {0: (0xff0a30, 0), 82: (0xff0a30, 0), 7: (0xff0a30, 0), 1: (0xff0a88, 1), 3: (0xff0b48, 4),
          8: (0xff0b60, 1), 110: (0xff0b60, 1), 10: (0xff0c20, 4), 112: (0xff0c20, 4), 29: (0xff0d68, 0),
          30: (0xff0d78, 0), 34: (0xff0d78, 0), 53: (0xff0d78, 0), 31: (0xff0db8, 0), 32: (0xff0dc8, 0),
          33: (0xff0dd8, 1), 35: (0xff0e50, 1), 36: (0xff0ec8, 1),
          42: (0xff0f40, 0), 43: (0xff0f40, 0), 44: (0xff0f40, 0), 45: (0xff0f40, 0), 68: (0xff0f40, 0),
          69: (0xff0f40, 0), 70: (0xff0f40, 0), 72: (0xff0f40, 0),
          52: (0xff0f90, 4), 54: (0xff1050, 4), 55: (0xff1110, 4), 83: (0xff11d0, 1), 89: (0xff1248, 0),
          90: (0xff12b0, 1), 92: (0xff1370, 4), 119: (0xff14b8, 0)}
C10_V12 = {0: (0xff0a78, 0), 82: (0xff0a78, 0), 7: (0xff0a78, 0), 1: (0xff0b00, 1), 3: (0xff0b48, 4),
           8: (0xff0bd8, 1), 110: (0xff0bd8, 1), 10: (0xff0cb8, 4), 112: (0xff0cb8, 4), 29: (0xff0d68, 0),
           30: (0xff0d78, 0), 31: (0xff0db8, 0), 32: (0xff0dc8, 0), 33: (0xff0e10, 1), 34: (0xff0d98, 4),
           35: (0xff0e88, 1), 36: (0xff0f00, 1),
           42: (0xff0f80, 0), 43: (0xff0f80, 0), 44: (0xff0f80, 0), 45: (0xff0f80, 0), 68: (0xff0f80, 0),
           69: (0xff0f80, 0), 70: (0xff0f80, 0), 72: (0xff0f80, 0),
           52: (0xff0fe8, 4), 53: (0xff0d88, 4), 54: (0xff10a8, 4), 55: (0xff1168, 4), 83: (0xff1208, 1),
           89: (0xff1298, 0), 90: (0xff1328, 1), 92: (0xff1408, 4), 119: (0xff1508, 0)}
DIR = {7}
# category 11 (0x871c94; literals 0x871e54..0x871e68): number -> (table, flag), None = every other number
C11_V0 = {None: (0xff1520, 0), 1: (0xff1530, 1), 3: (0xff15a8, 4), 38: (0xff1668, 4)}
C11_V12 = {None: (0xff1520, 0), 1: (0xff1568, 1), 3: (0xff1600, 4), 38: (0xff1668, 4)}
C11_LIT = {0x871e54: 0xff1530, 0x871e58: 0xff15a8, 0x871e5c: 0xff1520, 0x871e60: 0xff1568, 0x871e64: 0xff1600,
           0x871e68: 0xff1668}

FD_NEXT = {29: 30, 33: 34, 38: 39, 52: 53, 57: 58, 63: 64, 99: 100, 125: 126, 131: 132}    # same in GU (C)
FE0_SAME = {30: 68, 31: 42, 32: 43, 34: 72, 35: 44, 36: 45}                                # same in GU (C)
FE0_4U = {53: 68, 54: 42, 55: 43}                                                          # GU: 229 / 230 / 231
PLAIN = (0x03, 0x04, 0x05, 0x0b, 0x0d, 0x21, 0x22)
MV_WORDS = {0: 0, 2: 6, 7: 6}


def mem():
    global _MEM
    if _MEM is None: _MEM = open(os.path.join(paths.DUMP_4U, 'exefs_v11', 'mem.bin'), 'rb').read()
    return _MEM


def u32(a):
    if a in INIT: return INIT[a]
    if BSS[0] <= a < BSS[1]: return 0
    return struct.unpack_from('<I', mem(), a - BASE4)[0]


def u16(a): return struct.unpack_from('<H', mem(), a - BASE4)[0]
def u8(a): return mem()[a - BASE4]
def fl(w): return struct.unpack('<f', struct.pack('<I', w))[0]


def cf(w):
    """a float word as a C literal that gives back the same bits"""
    v = fl(w)
    if v != v or v in (float('inf'), float('-inf')): raise SystemExit('float word %08x' % w)
    s = repr(struct.unpack('<f', struct.pack('<f', v))[0])
    for digits in range(1, 10):
        t = '%.*g' % (digits, v)
        if struct.pack('<f', float(t)) == struct.pack('<I', w): s = t; break
    if 'e' not in s and '.' not in s: s += '.0'
    return s + 'f'


def table(a):
    """[(op, arg)] up to and with the ending op (0xff, 0xfd or 0xfe)"""
    out = []
    for k in range(64):
        op, arg = u32(a + 8 * k), u32(a + 8 * k + 4)
        out.append((op, arg))
        if op in (0xff, 0xfd, 0xfe): return out
    raise SystemExit('table %x: no end' % a)


def desc(a):
    d = dict(motion=u16(a), pad=u16(a + 2), blend=struct.unpack('<i', struct.pack('<I', u32(a + 4)))[0],
             start=struct.unpack('<i', struct.pack('<I', u32(a + 8)))[0], flags=u32(a + 12), kind=u16(a + 16),
             move=u8(a + 18), b13=u8(a + 19), mv=u32(a + 20))
    if d['move'] == 6:
        if not d['mv']: raise SystemExit('descriptor %x: curve without data' % a)
        keys = []
        for k in range(32):
            w = (u32(d['mv'] + 8 * k), u32(d['mv'] + 8 * k + 4))
            keys += w
            if fl(w[0]) < 0.0: break
        else: raise SystemExit('descriptor %x: curve %x without end' % (a, d['mv']))
        d['mvdata'] = keys
    elif d['move'] in MV_WORDS:
        d['mvdata'] = [u32(d['mv'] + 4 * i) for i in range(MV_WORDS[d['move']])] if d['mv'] else []
    else:
        raise SystemExit('descriptor %x: movement type %d not known' % (a, d['move']))
    return d


def show(a):
    s = []
    for op, arg in table(a):
        if op in (0, 1):
            d = desc(arg)
            s.append('op%x(m%03x b%d s%d f%x k%d mv%d%s)' % (op, d['motion'], d['blend'], d['start'], d['flags'], d['kind'],
                     d['move'], ' ' + '/'.join('%g' % fl(x) for x in d['mvdata']) if d['mvdata'] else ''))
        elif op == 0xff: s.append('end')
        elif op == 0x16: s.append('op16(%g)' % fl(u32(arg)))
        elif op == 0x1f: s.append('op1f(%s | %02x)' % ('/'.join('%g' % fl(u32(arg + 4 * i)) for i in range(9)), u8(arg + 0x24)))
        elif op == 0x20: s.append('op20(%x %x %x)' % tuple(u32(arg + 4 * i) for i in range(3)))
        elif op == 0x11: s.append('op11(kind %d, %x, table %x)' % (u8(arg), u32(arg + 4), u32(arg + 8)))
        elif op == 0xfe and arg: s.append('opfe(%d/%d)' % (u8(arg), u8(arg + 1)))
        else: s.append('op%x(%x)' % (op, arg))
    return ' '.join(s)


def main_list():
    for name, cases in (('10 V0', C10_V0), ('10 V12', C10_V12), ('11 V0', C11_V0), ('11 V12', C11_V12)):
        for n in sorted(cases, key=lambda x: -1 if x is None else x):
            t, flag = cases[n]
            print('%s %4s%s flag %d  %x: %s' % (name, 'rest' if n is None else n, ' dir' if n in DIR else '', flag, t, show(t)))


def check():
    for lit, t in C11_LIT.items():
        if u32(lit) != t: raise SystemExit('literal %x is %x, not %x' % (lit, u32(lit), t))


def main_c():
    check()
    out = ['/* ems049_react.inc: GENERATED by monsters/4u/delex/tools/react_delex.py from 4U v1.1 (tables 0xff0a30..0xff1668,',
           ' * names = 4U addresses) -- do not edit; the tool\'s docstring has every op and its evidence. */']
    # every (table, ending) to write: {name: (address, fe0 number or None, death)}
    tabs, lists = {}, []
    for lname, cases, death in (('C10_V0', C10_V0, 0), ('C10_V12', C10_V12, 0), ('C11_V0', C11_V0, 1), ('C11_V12', C11_V12, 1)):
        rows = []
        for n in sorted(cases, key=lambda x: 256 if x is None else x):
            t, flag = cases[n]
            ops = table(t)
            end_op, end_arg = ops[-1]
            name, fe0 = 'T_%x' % t, None
            if death:
                if end_op != 0xff: raise SystemExit('death table %x does not end with 0xff' % t)
                name += '_death'
            elif end_op == 0xfd:
                if end_arg or n not in FD_NEXT: raise SystemExit('table %x: op 0xfd under number %s' % (t, n))
            elif end_op == 0xfe and not end_arg:
                if n in FE0_4U: name, fe0 = '%s_n%d' % (name, n), n
                elif n not in FE0_SAME: raise SystemExit('table %x: op 0xfe without data under number %s' % (t, n))
            tabs[name] = (t, fe0, death)
            rows.append((255 if n is None else n, flag, 1 if n in DIR else 0, name))
        lists.append((lname, rows))
    descs, mvs, f16, x1f, x20, r11, afe = {}, {}, {}, {}, {}, {}, {}
    for name, (t, fe0, death) in tabs.items():
        for op, arg in table(t):
            if op in (0, 1): descs[arg] = desc(arg)
            elif op in PLAIN or op in (0xff, 0xfd): pass
            elif op == 0x16: f16[arg] = u32(arg)
            elif op == 0x1f: x1f[arg] = [u32(arg + 4 * i) for i in range(10)]
            elif op == 0x20: x20[arg] = [u32(arg + 4 * i) for i in range(3)]
            elif op == 0x11:
                if u8(arg) != 5: raise SystemExit('table %x: op 0x11 record %x of kind %d' % (t, arg, u8(arg)))
                r11[arg] = (u32(arg), u32(arg + 4), u32(arg + 8))
            elif op == 0xfe:
                if arg: afe[arg] = (u8(arg), u8(arg + 1))
            else: raise SystemExit('table %x: op 0x%x not known' % (t, op))
    for a, d in sorted(descs.items()):
        if d['mv'] and d['mv'] not in mvs: mvs[d['mv']] = (d['move'], d['mvdata'])
    out.append('/* movement data: 6 floats (types 2 / 7), or a curve {key, value} (type 6) */')
    for a, (move, v) in sorted(mvs.items()):
        out.append('static const float MV_%x[%d] = {%s};' % (a, len(v), ', '.join(cf(x) for x in v)))
    out.append('/* op 0x16 heights, op 0x1f velocity blocks (9 floats + the byte word), op 0x20 angles, op 0x11 records */')
    for a, w in sorted(f16.items()): out.append('static const float F_%x = %s;' % (a, cf(w)))
    for a, v in sorted(x1f.items()):
        out.append('static const rx_1f V_%x = {{%s}, 0x%08x};' % (a, ', '.join(cf(x) for x in v[:9]), v[9]))
    for a, v in sorted(x20.items()): out.append('static const uint32_t G_%x[3] = {%s};' % (a, ', '.join('0x%x' % x for x in v)))
    for a, v in sorted(r11.items()):
        out.append('static const rx_11 R_%x = {0x%x, 0x%x, 0};   /* 4U table 0x%x: never used, kind 5 */' % (a, v[0], v[1], v[2]))
    for a, v in sorted(afe.items()): out.append('static const uint8_t A_%x[4] = {%d, %d, 0xff, 0xff};' % (a, v[0], v[1]))
    for n, nxt in sorted(FE0_4U.items()): out.append('static const uint8_t A_next%d[4] = {10, %d, 0xff, 0xff};   /* 4U 0x932634 */' % (n, nxt))
    out.append('/* motion descriptors (4U s32 blend / start as float) */')
    for a, d in sorted(descs.items()):
        out.append('static const rx_desc D_%x = {0x%03x, %d, %d.0f, %d.0f, 0x%x, %d, %d, %d, %s};' % (
            a, d['motion'], d['pad'], d['blend'], d['start'], d['flags'], d['kind'], d['move'], d['b13'],
            ('MV_%x' % d['mv']) if d['mv'] else '0'))
    out.append('/* tables */')
    for name, (t, fe0, death) in sorted(tabs.items()):
        ops = []
        for op, arg in table(t):
            if op in (0, 1): ops.append('{0x%x, &D_%x}' % (op, arg))
            elif op == 0x16: ops.append('{0x16, &F_%x}' % arg)
            elif op == 0x1f: ops.append('{0x1f, &V_%x}' % arg)
            elif op == 0x20: ops.append('{0x20, G_%x}' % arg)
            elif op == 0x11: ops.append('{0x11, &R_%x}' % arg)
            elif op == 0xfe: ops.append('{0xfe, %s}' % (('A_%x' % arg) if arg else ('A_next%d' % fe0) if fe0 else 'I(0)'))
            elif op == 0xff and death: ops += ['{0x7, I(0)}', '{0xff, I(0)}']
            else: ops.append('{0x%x, I(0x%x)}' % (op, arg))
        line, rows = 'static const rx_op %s[] = {' % name, []
        for i, o in enumerate(ops):                    # wrapped at 118 columns
            o += ', ' if i + 1 < len(ops) else '};'
            if len(line) + len(o.rstrip()) > 118: rows.append(line.rstrip()); line = '    '
            line += o
        out += rows + [line]
    out.append('/* case lists: {number (255 = every other number), flag, hit-direction call, table} */')
    for lname, rows in lists:
        out.append('static const rx_case %s[] = {' % lname)
        out += ['    {%d, %d, %d, %s},' % r for r in rows]
        out.append('};')
    with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(out) + '\n')
    print('wrote %s: %d tables, %d descriptors' % (os.path.relpath(OUT, ROOT), len(tabs), len(descs)))


if __name__ == '__main__':
    {'list': main_list, 'c': main_c}[sys.argv[1] if len(sys.argv) > 1 else 'c']()
