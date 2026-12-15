"""rope_em092.py : the hunter's four rope motions of 4U's Great Desert (the pull-back from the sand, notes/plan.md
"Rope: seventh search") as a small motion list of their own, read at run time by module/em092_rope.c.

  python3 monsters/4u/dahren_mohran/tools/rope_em092.py

In: 4U pl_base_0.arc (dump/4u/romfs/loc/data) player\\mot\\co\\co_2, animations 100..103 (4U motions 0x264..0x267: lie on
the rope, the pull's end, the pull, the climb; C, the trace and 0xb4e340 / 0xb4e13c / 0xb4e550).
Out: monsters/4u/dahren_mohran/romfs/nativeNX/mhgu_de/em092_rope.lmt (its assets package; never in git): an LMT v67 of 4
slots, slot k = 4U co_2 animation 100 + k. GU loads it by path (sResource, rMotionList: the file's own load 0xb49e78
relocates it) and the module points GU's empty co_2 slots 100..103 of the loaded hunter bank at its four animations
(nothing of GU's player\\quest\\com.arc changes).

Checks (asserted, C): GU's co_2 slots 100..103 are empty; the hunter skeleton is the same in both games (every
animation pair of co_0..co_2 with equal frame counts has the same bone set: 192 pairs, 0 differ; the four rope motions
use bones 0..19 without 13, plus 255 = the root, all present in GU's hunter motions).
Events: group 2 (the hunter's motion effects: 4U MEF ids 6 / 5 at frames 20 / 54 of 100, 53 active 70..297 of 100,
0..245 of 101, 0..71 of 102) is emptied to GU's "no event" form ({0, frames}, count 1, as 279 of GU's own group-2
lists): GU plays a hunter's motion effects from its PSL files, not from the LMT (C: the sequencer 0x31d218). Groups
0 / 1 / 3 stay 4U's (asserted: single "no event" entries in all four).

Effects (2026-12-14 night, the user: "the dust at the pull is dark, in 4U pale sand"): 4U's own files now, posted by
the module (module/em092_dust.c, its table k_dust asserted here against POSTS and against 4U's events read from the
LMT) from Dah'ren's arc (build_em092_arc.py HUNTER_DUST: a hunter PSL slot can only name the hunter's own PELs, GU
0x2ae6b0, C). The second file em092_rope.psl (GU's rProofEffectMotSequenceList, 'PSL' v2) is kept, but with NO
entries (all four offsets 0, the form its fourth entry always had): the module's install then puts nothing into GU's
co_2 PSL slots 100..103, which stay empty as GU has them. Until then it carried GU's own dust (user rule then: sand
and dust from GU), the twins of 4U's, which GU tints with the Fortress alias' dark stone colour:
  4U 6 (qe007_000) -> GU 207 and 4U 5 (cm007_002) -> GU 206: the sink 0x106 = GU co_1 6 carries 4U 6 @ 2 / 5 @ 34
    and GU 207 @ 1 / 206 @ 30 (C: both files, asserted below);
  4U 53 (qe007_005, rot 180, posted every 26 frames while active: 0x390bc4, C) -> GU 208 (cm001_002, rot 180): GU
    co_1 30 carries 208 where 4U's co_1 30 carries its 18 (also qe007_005, rot 180) (S); posted at the same frames
    as 4U's repeats.
"""
import os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import lmt, paths
from arc import arc_entries, arc_read

SRC_4U = os.path.join(paths.DUMP_4U, 'romfs', 'loc', 'data', 'pl_base_0.arc')
GU_COM = os.path.join(paths.GU_ROMFS, 'nativeNX', 'arc', 'player', 'quest', 'com.arc')
OUT = os.path.join(ROOT, 'monsters', '4u', 'dahren_mohran', 'romfs', 'nativeNX', 'mhgu_de', 'em092_rope.lmt')
OUT_PSL = OUT[:-4] + '.psl'
BANK = 'player\\mot\\co\\co_2'
FIRST, COUNT = 100, 4          # 4U co_2 100..103 -> GU co_2 100..103 (module/em092_rope.c ROPE_SLOT0)
LMT_TYPE = 0x76820d81          # rMotionList in both arcs
PSL_TYPE = 0x254309c9          # rProofEffectMotSequenceList (GU)
PSL_CO1 = 'effect\\psl\\player\\mot\\co\\co_1'
KIND = 1                       # GU's kind for the hunter's PSL effects (every co_k entry)
GU_DUST = {6: 207, 5: 206, 53: 208}   # 4U MEF id -> GU PEL id (the twins, docstring)
REPEAT = 26                    # 4U MEF 53: slot mode 2, interval 26 (pl_qe record, C)
# per rope motion k: [(4U id, first frame, last frame or None for one post)] (4U's group-2 events, C)
POSTS = [[(6, 20, None), (5, 54, None), (53, 70, 297)], [(53, 0, 245)], [(53, 0, 71)], []]


def bank(path):
    d = open(path, 'rb').read()
    for e in arc_entries(d):
        if e[0] == BANK and e[1] == LMT_TYPE: return arc_read(d, e)
    sys.exit('%s: no %s' % (path, BANK))


def tracks(d, o):
    tr, tc = struct.unpack_from('<II', d, o)
    return [struct.unpack_from('<BBBB', d, tr + 0x24 * k) for k in range(tc)]


def check_skeleton(u, g):
    """the GU hunter's bones = 4U's for these motions (C, by the motions both games share)"""
    gb = set()
    ga = lmt.anims(g)
    for o in ga:
        if o: gb |= {t[3] for t in tracks(g, o)}
    ua = lmt.anims(u)
    same = differ = 0
    for i in range(min(len(ua), len(ga))):
        if ua[i] and ga[i] and struct.unpack_from('<I', u, ua[i] + 8)[0] == struct.unpack_from('<I', g, ga[i] + 8)[0]:
            if sorted(t[3] for t in tracks(u, ua[i])) == sorted(t[3] for t in tracks(g, ga[i])): same += 1
            else: differ += 1
    assert differ == 0 and same > 0, ('co_2 pairs with other bones', same, differ)
    for k in range(COUNT):
        bones = {t[3] for t in tracks(u, ua[FIRST + k])}
        assert bones <= gb, ('4U rope motion %d has bones GU lacks' % (FIRST + k), sorted(bones - gb))
    return same


def no_effects(d):
    """group 2 of every animation -> GU's empty form; groups 0 / 1 / 3 must be empty already"""
    out = bytearray(d)
    for o in lmt.anims(d):
        if not o: continue
        frames = struct.unpack_from('<I', out, o + 8)[0]
        ev = struct.unpack_from('<I', out, o + 0x34)[0]
        assert ev, 'no event block'
        for g in (0, 1, 3):
            cnt, ptr = struct.unpack_from('<II', out, ev + 0x48 * g + 0x40)
            assert cnt == 1 and struct.unpack_from('<I', out, ptr)[0] == 0, ('group %d has events' % g)
        cnt, ptr = struct.unpack_from('<II', out, ev + 0x48 * 2 + 0x40)
        assert cnt >= 1 and ptr
        struct.pack_into('<II', out, ptr, 0, frames)
        struct.pack_into('<I', out, ev + 0x48 * 2 + 0x40, 1)
    return bytes(out)


def psl_parse(d):
    """GU PSL -> [None | (frames, [(slot, id, kind)], [(bits, frames)])] (C: loader 0x324b48)"""
    n = struct.unpack_from('<H', d, 6)[0]
    out = []
    for i in range(n):
        o = struct.unpack_from('<I', d, 8 + 4 * i)[0]
        if not o:
            out.append(None); continue
        frames, _, _, _, da, _ = struct.unpack_from('<IHBBII', d, o)
        mask = struct.unpack_from('<I', d, da)[0]
        ids = struct.unpack_from('<32H', d, da + 4)
        kinds = struct.unpack_from('<32I', d, da + 0x44)
        cnt, ev = struct.unpack_from('<II', d, da + 0x144)
        out.append((frames, [(k, ids[k], kinds[k]) for k in range(32) if mask >> k & 1],
                    [struct.unpack_from('<II', d, ev + 8 * j) for j in range(cnt)]))
    return out


def psl_posts(e):
    """{GU id: [frames posted]} of one parsed entry"""
    f, got = 0, {}
    for bits, n in e[2]:
        for slot, gid, _ in e[1]:
            if bits >> slot & 1: got.setdefault(gid, []).extend(range(f, f + n))
        f += n
    return got


def events_4u(d, o):
    """4U group 2 of one animation: {MEF id: [(first frame, last frame)]} per active run (id list = 8 u16 at the group
    head, runs of (bits, frames); deck_em092.py mef_posts gives the first frames only)"""
    ev = struct.unpack_from('<I', d, o + 0x34)[0]
    ids = struct.unpack_from('<8H', d, ev + 0x48 * 2)
    cnt, ptr = struct.unpack_from('<II', d, ev + 0x48 * 2 + 0x40)
    f, got, prev, start = 0, {}, 0, {}
    for j in range(cnt):
        bits, n = struct.unpack_from('<II', d, ptr + 8 * j)
        for b in range(8):
            if bits >> b & 1 and not prev >> b & 1: start[b] = f
            if prev >> b & 1 and not bits >> b & 1: got.setdefault(ids[b], []).append((start.pop(b), f - 1))
        prev, f = bits, f + n
    for b, s in start.items(): got.setdefault(ids[b], []).append((s, f - 1))
    return got


def module_rows(mot_of):
    """em092_dust.c k_dust rows {GU motion: [(4U MEF id, first, last, every)]} for the motions in mot_of"""
    import re
    src = open(os.path.join(ROOT, 'monsters', '4u', 'dahren_mohran', 'module', 'em092_dust.c'), encoding='utf-8').read()
    body = re.search(r'k_dust\[\] = \{(.*?)\n\};', src, re.S).group(1)
    rows = {}
    for m in re.finditer(r'\{(\d+), (\d+)u, (\d+), (\d+), (\d+), (\d+), ', body):
        mef, _, mot, first, last, every = map(int, m.groups())
        if mot in mot_of: rows.setdefault(mot, []).append((mef, first, last, every))
    return rows


def check_module(u):
    """4U's group-2 events of co_2 100..103 = POSTS = em092_dust.c's rope rows (one post: first = last, every 1)"""
    ua = lmt.anims(u)
    for k in range(COUNT):
        got = events_4u(u, ua[FIRST + k])
        # slot mode 0 (one post): the run's first frame; slot mode 2 (MEF 53, every REPEAT): the whole run
        want = {mef: [] for mef, _, _ in POSTS[k]}
        for mef, first, last in POSTS[k]:
            want[mef].append(first if last is None else (first, last))
        seen = {mef: [rs[0] if last is None else (rs[0], rs[1]) for rs in got.get(mef, [])]
                for mef, _, last in POSTS[k]}
        assert seen == want and set(got) == set(want), ('4U co_2 %d events' % (FIRST + k), got, POSTS[k])
    rows = module_rows({2000 + FIRST + k for k in range(COUNT)})
    for k in range(COUNT):
        want = sorted((mef, first, first if last is None else last, 1 if last is None else REPEAT)
                      for mef, first, last in POSTS[k])
        assert sorted(rows.get(2000 + FIRST + k, [])) == want, ('em092_dust.c rope rows', k, rows, want)


def build_psl(frames, posts_of=None):
    """em092_rope.psl: entry k = rope motion k with the posts of posts_of[k] (default POSTS: GU's dust at 4U's frames,
    1-frame posts as GU's co_1 6); an empty list = no entry (offset 0)"""
    entries = []
    for k, posts in enumerate(POSTS if posts_of is None else posts_of):
        if not posts:
            entries.append(None); continue
        ids, at = [], {}
        for mef, first, last in posts:
            gid = GU_DUST[mef]
            if gid not in ids: ids.append(gid)
            for t in ([first] if last is None else range(first, last + 1, REPEAT)):
                assert t < frames[k] - 1
                at[t] = at.get(t, 0) | 1 << ids.index(gid)
        runs, f = [], 0
        for t in sorted(at):
            if t > f: runs.append((0, t - f))
            runs.append((at[t], 1))
            f = t + 1
        if f < frames[k] - 1: runs.append((0, frames[k] - 1 - f))   # GU totals frames - 1 (every co_k entry)
        mask = (1 << len(ids)) - 1
        data = struct.pack('<I32H32I32I', mask, *(ids + [0] * (32 - len(ids))),
                           *([KIND] * len(ids) + [0] * (32 - len(ids))), *([0] * 32))
        entries.append((frames[k], data, runs))
    n = len(entries)
    pos = (8 + 4 * n + 15) & ~15
    offs, blob = [], bytearray()
    for e in entries:
        if not e:
            offs.append(0); continue
        fr, data, runs = e
        at = pos + len(blob)
        blob += struct.pack('<IHBBII', fr, 0, 32, 0, at + 16, 0)
        blob += data + struct.pack('<II', len(runs), at + 16 + len(data) + 8)
        blob += b''.join(struct.pack('<II', b, c) for b, c in runs)
        while len(blob) % 16: blob += b'\0'
        offs.append(at)
    head = b'PSL\0' + struct.pack('<HH', 2, n) + struct.pack('<%dI' % n, *offs)
    return head + bytes(pos - len(head)) + bytes(blob)


def check_twins():
    """GU's co_1 6 (= 4U's sink 0x106) posts 207 @ 1 and 206 @ 30; co_1 30 carries 208 (docstring)"""
    d = open(GU_COM, 'rb').read()
    e = [arc_read(d, x) for x in arc_entries(d) if x[0] == PSL_CO1 and x[1] == PSL_TYPE]
    assert len(e) == 1, 'GU co_1 PSL missing'
    p = psl_parse(e[0])
    sink, c30 = psl_posts(p[6]), psl_posts(p[30])
    assert p[6][0] == 123 and sink.get(207) == [1] and sink.get(206, [None])[0] == 30, ('GU co_1 6', sink)
    assert 208 in c30 and all(x[2] == KIND for x in p[6][1] + p[30][1]), ('GU co_1 30', c30)


def main():
    u, g = bank(SRC_4U), bank(GU_COM)
    ga, ua = lmt.anims(g), lmt.anims(u)
    assert len(ga) > FIRST + COUNT - 1 and not any(ga[FIRST:FIRST + COUNT]), 'GU co_2 100..103 are not empty'
    assert all(ua[FIRST:FIRST + COUNT]), '4U co_2 100..103 missing'
    pairs = check_skeleton(u, g)
    empty = b'LMT\0' + struct.pack('<HH', 67, COUNT) + bytes(4 * COUNT)
    empty += bytes(-len(empty) % 16)
    out = lmt.splice(empty, u, [(FIRST + k, k) for k in range(COUNT)])
    out = no_effects(out)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'wb') as f:
        f.write(out)
    fr = [struct.unpack_from('<I', out, o + 8)[0] for o in lmt.anims(out)]
    check_twins()
    old = build_psl(fr)                          # the GU-dust form until 2026-12-14 (kept as a check of the layout)
    got = [psl_posts(e) if e else {} for e in psl_parse(old)]
    assert got[0][207] == [20] and got[0][206] == [54] and got[0][208][0] == 70 and got[2][208] == [0, 26, 52], got
    check_module(u)
    psl = build_psl(fr, [[]] * COUNT)            # no posts: 4U's dust comes from em092_dust.c
    assert psl_parse(psl) == [None] * COUNT
    with open(OUT_PSL, 'wb') as f:
        f.write(psl)
    print('rope: %s (%d bytes, no posts; 4U dust rows of em092_dust.c = 4U events %s)' % (
        os.path.relpath(OUT_PSL, ROOT), len(psl), POSTS))
    print('rope: 4U co_2 %d..%d -> %s (%d bytes, frames %s, skeleton pairs %d equal, group-2 effects emptied)' % (
        FIRST, FIRST + COUNT - 1, os.path.relpath(OUT, ROOT), len(out), fr, pairs))


if __name__ == '__main__':
    main()
