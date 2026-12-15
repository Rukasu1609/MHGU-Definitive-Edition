"""react_jaggi.py : Great Jaggi's 4U reaction tables (categories 10 and 11) for module/em093_react.c.

  react_jaggi.py list     every case with its table in readable form (stdout)
  react_jaggi.py          writes monsters/4u/great_jaggi/module/em093_react.inc (tables + case lists, included by
                          em093_react.c); refuses any op, movement type or end it does not know

4U v1.1 (read 2026-12-15, C): uEm015's slot 44 0x71b534 (jump table 0x71b550) sends category 10 to 0x71b07c and 11
to 0x71b5d0. Both pick a table by the number W+0x1cb with a compare tree (10: 0x71b08c..0x71b244 plus the jump table
0x71b204 for 180..189; 11: 0x71b5d4..0x71b60c) and tail-call the reaction player 0x9197c0(this, table, flag) = GU
0xa134c (Gogmazios em089_react.c, C). Category 10 number 7 calls the hit direction 0x938620 (GU 0x9e994, S in
tools/match4u.py, C in Dalamadur dala_react.c) and plays 0xfd6170 for 0, 0xfd6180 for 1 and returns for any other
value (0x71b4bc); numbers without a case end the action (vt+0x164, 0x71b248). Category 11 has a default table.
Literal pool 0x71b4c0..0x71b530 (10) and 0x71b814..0x71b828 (11), checked by check() below.

Tables: 8-byte ops {u32 op, u32 arg}, the op set of monsters/4u/delex/tools/react_delex.py (its docstring has every op
and its evidence in both interpreters, 4U 0x93188c / GU 0x9ef3c); this tool refuses any other op.
Category 11 is not only the death here: 11/16 (motions 0x306 / 0x307), 11/18 (0x30e, the sleep: slot 47 starts the
snore timer for it) and 11/38 end with 0xff and no op 7 in 4U, while the death tables (other numbers, 0, 1, 7, 41)
already carry op 7 before 0xff (C, `list`), which is what GU's death needs (notes/porting-guide.md "Death needs the GU
end"). So nothing is added: every table is 4U's data as is (Delex's added op 7 would end the sleep as a death).
"""
import os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import paths   # noqa: E402

OUT = os.path.join(os.path.dirname(HERE), 'module', 'em093_react.inc')
BASE4 = 0x100000
_MEM = None

# category 10: number -> (table, flag)
C10 = {148: (0xfd6180, 0), 29: (0xfd61d0, 0), 30: (0xfd61e0, 0), 68: (0xfd61f0, 0), 69: (0xfd61f0, 0),
       31: (0xfd6200, 0), 27: (0xfd6220, 0), 210: (0xfd6260, 0), 82: (0xfd6250, 0), 180: (0xfd6250, 0),
       32: (0xfd6230, 0), 43: (0xfd6240, 0), 97: (0xfd62b8, 0), 99: (0xfd62f0, 0), 100: (0xfd6300, 0),
       101: (0xfd6310, 0), 102: (0xfd6310, 0), 110: (0xfd6320, 0), 42: (0xfd6210, 0), 112: (0xfd6210, 0),
       96: (0xfd62a8, 0), 103: (0xfd62a8, 0), 98: (0xfd62c8, 1), 104: (0xfd62c8, 1), 155: (0xfd6348, 0),
       187: (0xfd6358, 0), 188: (0xfd6380, 0), 189: (0xfd6390, 0), 190: (0xfd63a8, 0), 161: (0xfd63c0, 0),
       167: (0xfd63d8, 1), 169: (0xfd6430, 0), 197: (0xfd6430, 0), 171: (0xfd6440, 0), 173: (0xfd6440, 0),
       8: (0xfd6190, 1), 20: (0xfd6190, 1), 21: (0xfd6190, 1), 37: (0xfd6190, 1), 83: (0xfd6190, 1),
       181: (0xfd6190, 1), 217: (0xfd6190, 1), 225: (0xfd6190, 1)}
C10_DIR = {0: 0xfd6170, 1: 0xfd6180}          # number 7 by the hit direction (other values: 4U returns)
# category 11: number -> (table, flag); None = every other number
C11 = {None: (0xfd6458, 0), 0: (0xfd6458, 1), 1: (0xfd6458, 1), 7: (0xfd64a0, 0), 16: (0xfd64b8, 0),
       18: (0xfd64d0, 0), 38: (0xfd64f8, 0), 41: (0xfd64e0, 0)}
LIT = {0x71b4c0: 0xfd6180, 0x71b4c4: 0xfd6170, 0x71b4c8: 0xfd61d0, 0x71b4cc: 0xfd61e0, 0x71b4d0: 0xfd61f0,
       0x71b4d4: 0xfd6200, 0x71b4d8: 0xfd6220, 0x71b4dc: 0xfd6260, 0x71b4e0: 0xfd6250, 0x71b4e4: 0xfd6230,
       0x71b4e8: 0xfd6240, 0x71b4ec: 0xfd62b8, 0x71b4f0: 0xfd62f0, 0x71b4f4: 0xfd6300, 0x71b4f8: 0xfd6310,
       0x71b4fc: 0xfd6320, 0x71b500: 0xfd6210, 0x71b504: 0xfd62a8, 0x71b508: 0xfd62c8, 0x71b50c: 0xfd6348,
       0x71b510: 0xfd6358, 0x71b514: 0xfd6380, 0x71b518: 0xfd6390, 0x71b51c: 0xfd63a8, 0x71b520: 0xfd63c0,
       0x71b524: 0xfd63d8, 0x71b528: 0xfd6430, 0x71b52c: 0xfd6440, 0x71b530: 0xfd6190,
       0x71b814: 0xfd6458, 0x71b818: 0xfd64a0, 0x71b81c: 0xfd64b8, 0x71b820: 0xfd64d0, 0x71b824: 0xfd64e0,
       0x71b828: 0xfd64f8}

# 4U's static initializer 0xd24fd8..0xd25068 (uEm015's, C: read 2026-12-15) writes the .bss movement data of these
# tables: 0x10b6160 = (0, 20.25, -12.5), (0, -1.25, 0); 0x10b6178 = (0, 45, 0), (0, -5, 0); 0x10b6190 is the
# class's DTI (0x5bfabc), not table data
INIT = {0x10b6160: 0x00000000, 0x10b6164: 0x41a20000, 0x10b6168: 0xc1480000,
        0x10b616c: 0x00000000, 0x10b6170: 0xbfa00000, 0x10b6174: 0x00000000,
        0x10b6178: 0x00000000, 0x10b617c: 0x42340000, 0x10b6180: 0x00000000,
        0x10b6184: 0x00000000, 0x10b6188: 0xc0a00000, 0x10b618c: 0x00000000}

FD_NEXT = {29: 30, 33: 34, 38: 39, 52: 53, 57: 58, 63: 64, 99: 100, 125: 126, 131: 132}    # same in GU (C, Delex)
FE0_SAME = {30: 68, 31: 42, 32: 43, 34: 72, 35: 44, 36: 45}                                # same in GU (C, Delex)
# op 0xfe without data under his numbers (4U 0x932634, GU jump table 0xa0094 of 0xa0070, both read 2026-12-15, C):
# 96 / 100..103 -> 10/97; 97 -> 10/104 when W+0x5e2 == 1 (GU: rec+0x5a2 != 0) else 10/98; 110 -> 112; 155 -> 187;
# 187 -> 188; 189 -> 167 and 190 -> 171, both after clearing a float (4U W+0x78b8, GU this+0x758c): the same targets
FE0_SAME.update({96: 97, 97: 98, 100: 97, 101: 97, 102: 97, 103: 97, 110: 112, 155: 187, 187: 188, 189: 167,
                 190: 171})
# plain-value ops: Delex's set, plus 6 (W+0x58c |= 2 + 0xb05184 / GU rec+0x54c |= 2 + 0xc0644: 4U 0x931c24, GU
# 0x9f5b8), 0x24 / 0x25 (W+0x58c bit 0x80 set / cleared and a byte 1 / 0: 4U 0x932270 / 0x932290, GU 0x9f960 /
# 0x9f978), 0x3a (W+0x5e4 = W+0x5e8 when > 0: 4U 0x931ba0, GU 0x9fbfc rec+0x5a4 / +0x5a8): their argument is not
# read in either game (C, both interpreters read 2026-12-15)
PLAIN = (0x03, 0x04, 0x05, 0x06, 0x0b, 0x0d, 0x21, 0x22, 0x24, 0x25, 0x3a)
# ops whose argument points at 3 words: 0xa {float, float, u32} (Dah'ren em092_react.c, C) and 0x2e {u32, float, u32}
# (the camera event, Desert Seltas react_seltas.py, C)
PTR3 = (0x0a, 0x2e)
MV_WORDS = {0: 0, 2: 6, 7: 6}


def mem():
    global _MEM
    if _MEM is None: _MEM = open(os.path.join(paths.DUMP_4U, 'exefs_v11', 'mem.bin'), 'rb').read()
    return _MEM


def u32(a):
    if a in INIT: return INIT[a]
    if a - BASE4 + 4 > len(mem()): raise SystemExit('word %x outside the file (.bss): not handled' % a)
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


def check():
    for lit, t in LIT.items():
        if u32(lit) != t: raise SystemExit('literal %x is %x, not %x' % (lit, u32(lit), t))


def main_list():
    check()
    for n, t in sorted(C10_DIR.items()): print('10 7 dir %d flag 0  %x: %s' % (n, t, show(t)))
    for name, cases in (('10', C10), ('11', C11)):
        for n in sorted(cases, key=lambda x: -1 if x is None else x):
            t, flag = cases[n]
            print('%s %4s flag %d  %x: %s' % (name, 'rest' if n is None else n, flag, t, show(t)))


def main_c():
    check()
    out = ['/* em093_react.inc: GENERATED by monsters/4u/great_jaggi/tools/react_jaggi.py from 4U v1.1 (tables 0xfd6170..',
           ' * 0xfd64f8, names = 4U addresses) -- do not edit; the tool\'s docstring has the cases and their evidence. */']
    tabs, lists = {}, []
    c10 = dict(C10)
    rows10 = [(7, 0, 1, 'T_%x' % C10_DIR[0]), (7, 0, 2, 'T_%x' % C10_DIR[1])]
    for t in C10_DIR.values(): tabs['T_%x' % t] = (t, 0)
    for lname, cases, death in (('C10', c10, 0), ('C11', C11, 1)):
        rows = rows10 if lname == 'C10' else []
        for n in sorted(cases, key=lambda x: 256 if x is None else x):
            t, flag = cases[n]
            ops = table(t)
            end_op, end_arg = ops[-1]
            name = 'T_%x' % t
            if death:
                if end_op != 0xff: raise SystemExit('category-11 table %x does not end with 0xff' % t)
            elif end_op == 0xfd:
                if end_arg or n not in FD_NEXT: raise SystemExit('table %x: op 0xfd under number %s' % (t, n))
            elif end_op == 0xfe and not end_arg:
                if n not in FE0_SAME: raise SystemExit('table %x: op 0xfe without data under number %s' % (t, n))
            tabs[name] = (t, death)
            rows.append((255 if n is None else n, flag, 0, name))
        lists.append((lname, rows))
    # the two number-7 tables under 0xfe / 0xfd endings are checked as number 7 (none of those maps): refuse them
    for t in C10_DIR.values():
        e = table(t)[-1]
        if e[0] in (0xfd, 0xfe) and not e[1]: raise SystemExit('table %x (number 7): ending without data' % t)
    descs, mvs, f16, x1f, x20, r11, afe = {}, {}, {}, {}, {}, {}, {}
    for name, (t, death) in tabs.items():
        for op, arg in table(t):
            if op in (0, 1): descs[arg] = desc(arg)
            elif op in PLAIN or op in (0xff, 0xfd, 0x07): pass
            elif op == 0x16: f16[arg] = u32(arg)
            elif op == 0x1f: x1f[arg] = [u32(arg + 4 * i) for i in range(10)]
            elif op == 0x20 or op in PTR3: x20[arg] = [u32(arg + 4 * i) for i in range(3)]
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
    out.append('/* motion descriptors (4U s32 blend / start as float) */')
    for a, d in sorted(descs.items()):
        out.append('static const rx_desc D_%x = {0x%03x, %d, %d.0f, %d.0f, 0x%x, %d, %d, %d, %s};' % (
            a, d['motion'], d['pad'], d['blend'], d['start'], d['flags'], d['kind'], d['move'], d['b13'],
            ('MV_%x' % d['mv']) if d['mv'] else '0'))
    out.append('/* tables */')
    for name, (t, death) in sorted(tabs.items()):
        ops = []
        for op, arg in table(t):
            if op in (0, 1): ops.append('{0x%x, &D_%x}' % (op, arg))
            elif op == 0x16: ops.append('{0x16, &F_%x}' % arg)
            elif op == 0x1f: ops.append('{0x1f, &V_%x}' % arg)
            elif op == 0x20 or op in PTR3: ops.append('{0x%x, G_%x}' % (op, arg))
            elif op == 0x11: ops.append('{0x11, &R_%x}' % arg)
            elif op == 0xfe: ops.append('{0xfe, %s}' % (('A_%x' % arg) if arg else 'I(0)'))
            else: ops.append('{0x%x, I(0x%x)}' % (op, arg))
        line, rows = 'static const rx_op %s[] = {' % name, []
        for i, o in enumerate(ops):                    # wrapped at 118 columns
            o += ', ' if i + 1 < len(ops) else '};'
            if len(line) + len(o.rstrip()) > 118: rows.append(line.rstrip()); line = '    '
            line += o
        out += rows + [line]
    out.append('/* case lists: {number (255 = every other number), flag, hit direction + 1 (0 = no test), table} */')
    for lname, rows in lists:
        out.append('static const rx_case %s[] = {' % lname)
        out += ['    {%d, %d, %d, %s},' % r for r in rows]
        out.append('};')
    with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(out) + '\n')
    print('wrote %s: %d tables, %d descriptors' % (os.path.relpath(OUT, ROOT), len(tabs), len(descs)))


if __name__ == '__main__':
    {'list': main_list, 'c': main_c}[sys.argv[1] if len(sys.argv) > 1 else 'c']()
