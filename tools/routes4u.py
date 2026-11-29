"""routes4u.py : a 4U monster's own area data for one stage (static RE, MH4U v1.1, 2026-11-03).

  routes4u.py EMNNN STAGE        print what the tables say (4U data class, e.g. em036 = Khezu, stage 2 = m02)

4U keeps a monster's area behaviour per stage in two places (C unless marked):
- em_data.arc emd (rEnemyData; the record the code reads is the file from +8, 0xf3a024 / writer 0x68959c):
    word 14: list {u8 stage, 3 pad, u32 offset} closed by stage 0xff (lookup 0x68cbc4) -> per area a row pointer (0 =
             the monster never enters it) -> one s8 per target area: the hop distance, -1 = unreachable (route step
             0x947658 -> 0x68eb34). Rows are 12 B for 11 areas.
    word 15: same list form -> the areas it stays in, bytes closed by 0xff (0x935b18 / 0x92b22c: area-move targets
             must be in it); missing on some monsters (word 0).
    word 16: {u8 stage, u8 area, u8 state} closed by 0xff (0x92e218: listed (stage, area, W+0x5f5) -> predicate 0;
             only Khezu (2/2/2, 2/3/3) and Gypceros (2/3/3) on stage 2; S: no take-off there, the cave areas).
    word 17: list form -> 8-B records {u8 area, pad, u16 x3} closed by 0xff: per-area stay timers in frames (GU's
             map_info triples are these / 60, S: same values on GU's own maps).
    word 18: per stage / area points (`01 00 05 08 n`, 0x689f7c), not read here.
- EMC (cmdtbl of dump/romfs/data/emNNN.arc): `2a CASE stage > 07 CASE area` blocks with `03 01 Z` = go toward area Z
  (4U op 0x03 = 0x9361e4, kind 1 0x936264: destination Z, next hop by the word-14 table; kind 2 the same with checks;
  kind 6 direct; 0xfd = the target the move logic set in +0x1f4), switched on `22` (the area it came from, 0xff =
  none) and `4a` (random pick, the case value is the weight in %). The normal mode is the `40 ELSE` branch.
Sleep / eating areas are code constants of each class (vtable slot 66: stage -> area for 0x93e0ac, the weakened move,
and for 0x942358, the hunger move); they live in the stage packages' [behaviour] with their addresses.

EMC instruction lengths: GU's table (main 0x1732c8c, 167 entries, monsters/tigerstripe_zamtrios/notes/area-move.md);
the 4U interpreter (0x94f488) uses the same op ids and lengths for the ops read here (C on every script parsed).
"""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths                                         # noqa: E402
sys.path.insert(0, paths.GU_PY)
import arcpack, emc, emdata4u                        # noqa: E402

T_EMC = 0x3aabba02
N_AREAS = 11                                         # rows of the word-14 tables (12 B: 11 areas + pad, C)
_LENS = None


def lens():
    global _LENS
    if _LENS is None:
        _LENS = list(open(paths.GU_MAIN, 'rb').read()[0x1732c8c:0x1732c8c + 167])
    return _LENS


def tokens(s):
    """(op, kind, args): kind '' (plain), 'IF', 'CASE', 'ELSE', 'END'"""
    L, i, out = lens(), 0, []
    while i < len(s):
        op = s[i]
        if op == 0xff: out.append((op, '', b'')); i += 1; continue
        if op >= len(L): break
        n = L[op]
        if n < 0x80:
            out.append((op, '', s[i + 1:i + 1 + n])); i += 1 + n; continue
        sub = s[i + 1]
        if sub == 0x00: out.append((op, 'IF', s[i + 2:i + 2 + (n & 15)])); i += 2 + (n & 15)
        elif sub == 0x01:
            w = {0x80: 1, 0x90: 2, 0xa0: 3, 0xb0: 4}.get(n & 0xf0, 1)
            out.append((op, 'CASE', s[i + 2:i + 2 + w])); i += 2 + w
        elif sub == 0x02: out.append((op, 'ELSE', b'')); i += 2
        elif sub == 0xff: out.append((op, 'END', b'')); i += 2
        else: i += 2
    return out


def tree(toks):
    """items: (op, args) or ['BLOCK', op, cond_args, [(label, items)]] with label 'IF' / 'CASE n' / 'ELSE'"""
    stack, blocks = [[]], []
    for op, kind, args in toks:
        if kind == 'IF':
            b = ['BLOCK', op, args, [('IF', [])]]
            stack[-1].append(b); blocks.append(b); stack.append(b[3][-1][1])
        elif kind in ('CASE', 'ELSE') and blocks:
            stack.pop(); b = blocks[-1]
            b[3].append(('ELSE' if kind == 'ELSE' else 'CASE %d' % int.from_bytes(args, 'little'), []))
            stack.append(b[3][-1][1])
        elif kind == 'END' and blocks:
            blocks.pop(); stack.pop()
        elif kind == '':
            stack[-1].append((op, args))
    return stack[0]


def _stage_blocks(items, stage, path):
    for it in items:
        if it[0] != 'BLOCK': continue
        for lab, sub in it[3]:
            p = path + [(it[1], lab)]
            if it[1] == 0x2a and lab == 'CASE %d' % stage: yield p, sub
            else: yield from _stage_blocks(sub, stage, p)


def _dests(items, w=1.0):
    out = []
    for it in items:
        if it[0] == 'BLOCK':
            cs = [(lab, sub) for lab, sub in it[3] if sub or lab != 'IF']
            if it[1] == 0x4a:
                tot = sum(int(lab.split()[1]) for lab, _ in cs if lab.startswith('CASE')) or 1
                for lab, sub in cs:
                    if lab.startswith('CASE'): out += _dests(sub, w * int(lab.split()[1]) / tot)
            else:
                for lab, sub in cs: out += _dests(sub, w / max(len(cs), 1))
        elif it[0] == 0x03 and len(it[1]) >= 2 and it[1][0] in (1, 2) and it[1][1] < N_AREAS:
            out.append((w, it[1][1]))
    return out


def _by_back(items):
    for it in items:
        if it[0] == 'BLOCK' and it[1] == 0x22:
            res = {}
            for lab, sub in it[3]:
                if lab == 'IF' and not sub: continue
                res.setdefault(None if lab == 'ELSE' else int(lab.split()[1]), []).extend(_dests(sub))
            return res
    return {None: _dests(items)}


def emc_of(em):
    ents = arcpack.read(open(os.path.join(paths.DUMP, 'romfs', 'data', '%s.arc' % em), 'rb').read())[1]
    return [d for p, t, d in ents if t == T_EMC][0]


def routing(em, stage):
    """(where, {area: {back area (0xff = none, None = any other): [(weight, destination)]}}) of the stage's routing
    script: the one with the most areas, the normal mode (`40 ELSE`) first, the weakened (`40 CASE`) last"""
    best = None
    for gi, g in enumerate(emc.parse(emc_of(em))[1]):
        for si, s in enumerate(g):
            for path, sub in _stage_blocks(tree(tokens(s)), stage, []):
                areas = {}
                for it in sub:
                    if it[0] == 'BLOCK' and it[1] == 0x07:
                        for lab, items in it[3]:
                            if lab.startswith('CASE'):
                                r = _by_back(items)
                                if any(r.values()): areas[int(lab.split()[1])] = r
                if not areas: continue
                score = (any(o == 0x40 and l == 'ELSE' for o, l in path),
                         not any(o == 0x40 and l != 'ELSE' for o, l in path), len(areas))
                if best is None or score > best[0]:
                    best = (score, 'g%d s%d' % (gi, si), areas)
    return (best[1], best[2]) if best else (None, {})


def _stage_list(d, word):
    p = struct.unpack_from('<I', d, 4 * word)[0]; out = {}
    while p and p + 8 <= len(d) and d[p] != 0xff:
        if d[p + 1:p + 4] != b'\0\0\0': return {}
        out[d[p]] = struct.unpack_from('<I', d, p + 4)[0]; p += 8
    return out


def emd_stage(em, stage):
    """{'dist': {area: [s8 per target]}, 'stay': [areas], 'timers': {area: (f1, f2, f3) frames}, 'no_takeoff':
    [areas]} of the 4U data class `em` on `stage` (empty parts where the emd has none)"""
    d = emdata4u.load_4u(em)['emd']
    out = {'dist': {}, 'stay': [], 'timers': {}, 'no_takeoff': []}
    o = _stage_list(d, 14).get(stage)
    if o:
        for a in range(N_AREAS):
            r = struct.unpack_from('<I', d, o + 4 * a)[0]
            if r: out['dist'][a] = list(struct.unpack_from('<%db' % N_AREAS, d, r))
    p = _stage_list(d, 15).get(stage)
    while p and d[p] != 0xff: out['stay'].append(d[p]); p += 1
    p = struct.unpack_from('<I', d, 4 * 16)[0]
    if p and d[:4] != d[p:p + 4]:
        while d[p] != 0xff:
            if d[p] == stage: out['no_takeoff'].append(d[p + 1])
            p += 3
    p = _stage_list(d, 17).get(stage)
    while p and d[p] != 0xff:
        out['timers'][d[p]] = struct.unpack_from('<3H', d, p + 2); p += 8
    return out


if __name__ == '__main__':
    em, stage = sys.argv[1], int(sys.argv[2])
    e = emd_stage(em, stage)
    print('%s stage %d: areas %s, neighbours %s' % (em, stage, sorted(e['dist']),
          {a: [b for b, v in enumerate(r) if v == 1] for a, r in sorted(e['dist'].items())}))
    print('  stay %s, no take-off %s' % (e['stay'], e['no_takeoff']))
    print('  timers (s) %s' % {a: tuple(x // 60 for x in t) for a, t in sorted(e['timers'].items())})
    where, r = routing(em, stage)
    print('  routing (%s):' % where)
    for a in sorted(r):
        print('    area %2d: %s' % (a, {k: [(round(w * 100), z) for w, z in v] for k, v in r[a].items()}))
