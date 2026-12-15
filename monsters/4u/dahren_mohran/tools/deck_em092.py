"""deck_em092.py : the hunter's four deck-reaction motions of 4U (co_0 100 / 101 / 102 / 105: fall start, lying
hold, get up, stagger; 4U 0xb49d3c / 0xb4a210, notes/plan.md "Ship fight") as a small motion list of their own, plus
their fall dust as a small PSL, read at run time by module/em092_deck.c.

  python3 monsters/4u/dahren_mohran/tools/deck_em092.py

In: 4U pl_base_0.arc player\\mot\\co\\co_0, animations 100, 101, 102, 105 (C); GU player\\quest\\com.arc co_0 (its
slots 100 / 101 / 102 / 105 are EMPTY, asserted).
Out (assets package; never in git):
  monsters/4u/dahren_mohran/romfs/nativeNX/mhgu_de/em092_deck.lmt: LMT v67 of 4 slots, slot k = 4U co_0 SRC[k]. The module
    points GU's empty co_0 slots 100 / 101 / 102 / 105 of the loaded hunter bank at them (GU's arc unchanged).
  .../em092_deck.psl: GU PSL v2 of 4 entries, since 2026-12-14 night ALL EMPTY (offset 0): 4U's own fall dust (MEF 7 =
    qe007_000 x1.6, 11 = qe007_005, the events below) is posted by module/em092_dust.c from Dah'ren's arc
    (build_em092_arc.py HUNTER_DUST; its rows asserted here against POSTS_4U), because GU tinted its twins dark on the
    Fortress alias and a hunter PSL slot cannot name Dah'ren's records. Before, it held GU's twins (user rule then:
    dust from GU; approved GU 207 / 208, 2026-12-14):
      4U co_0 100: MEF 7 (qe007_000, x1.6) @ 1 -> GU 207, MEF 11 (qe007_005, rot 0) @ 32 -> GU 208;
      4U co_0 101: MEF 7 @ 36 -> GU 207; 102 / 105: none.
    The twins are the rope's (rope_em092.py: 4U qe007_000 = GU 207 by the sink's pair, C; qe007_005 -> 208, S). GU's
    PSL has no scale: 4U's x1.6 of MEF 7 is lost. GU's own co_0 PSL keeps entries 100 / 101 WITHOUT posts (asserted):
    the module puts ours there (GU never plays those motions: its LMT slots are empty, asserted).
Checks (asserted): GU's four LMT slots are empty; the skeleton as rope_em092.py (co_0 pairs with equal frames have
equal bones; the four motions' bones exist in GU); 4U's group-2 events are the ones above (read from the LMT); groups
0 / 1 / 3 are empty; frames 67 / 201 / 25 / 75.
"""
import os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, HERE)
import lmt
import rope_em092 as R            # SRC_4U, GU_COM, LMT_TYPE, PSL_TYPE, KIND, tracks, no_effects, psl_parse, psl_posts
from arc import arc_entries, arc_read

BANK = 'player\\mot\\co\\co_0'
PSL_CO0 = 'effect\\psl\\player\\mot\\co\\co_0'
SRC = [100, 101, 102, 105]        # 4U co_0 -> GU co_0 same index (module/em092_deck.c k_slots)
OUT = os.path.join(ROOT, 'monsters', '4u', 'dahren_mohran', 'romfs', 'nativeNX', 'mhgu_de', 'em092_deck.lmt')
OUT_PSL = OUT[:-4] + '.psl'
GU_DUST = {7: 207, 11: 208}       # 4U MEF id -> GU PEL id (docstring)
# 4U group-2 posts per slot k: {4U MEF id: [frames]} (C, read and asserted below)
POSTS_4U = [{7: [1], 11: [32]}, {7: [36]}, {}, {}]
FRAMES = [67, 201, 25, 75]


def bank(path):
    d = open(path, 'rb').read()
    for e in arc_entries(d):
        if e[0] == BANK and e[1] == R.LMT_TYPE: return arc_read(d, e)
    sys.exit('%s: no %s' % (path, BANK))


def mef_posts(d, o):
    """4U group 2 of one animation: {MEF id: [frames]} (id list = 8 u16 at the group head, runs of (bits, frames))"""
    ev = struct.unpack_from('<I', d, o + 0x34)[0]
    ids = struct.unpack_from('<8H', d, ev + 0x48 * 2)
    for g in (0, 1, 3):
        cnt, ptr = struct.unpack_from('<II', d, ev + 0x48 * g + 0x40)
        assert cnt == 1 and struct.unpack_from('<I', d, ptr)[0] == 0, ('group %d has events' % g)
    cnt, ptr = struct.unpack_from('<II', d, ev + 0x48 * 2 + 0x40)
    f, got, prev = 0, {}, 0
    for j in range(cnt):
        bits, n = struct.unpack_from('<II', d, ptr + 8 * j)
        for b in range(8):
            if bits >> b & 1 and not prev >> b & 1: got.setdefault(ids[b], []).append(f)   # the event's first frame
        prev, f = bits, f + n
    return got


def check_skeleton(u, g):
    ga, ua = lmt.anims(g), lmt.anims(u)
    gb = set()
    for o in ga:
        if o: gb |= {t[3] for t in R.tracks(g, o)}
    same = differ = 0
    for i in range(min(len(ua), len(ga))):
        if ua[i] and ga[i] and struct.unpack_from('<I', u, ua[i] + 8)[0] == struct.unpack_from('<I', g, ga[i] + 8)[0]:
            if sorted(t[3] for t in R.tracks(u, ua[i])) == sorted(t[3] for t in R.tracks(g, ga[i])): same += 1
            else: differ += 1
    assert differ == 0 and same > 0, ('co_0 pairs with other bones', same, differ)
    for i in SRC:
        bones = {t[3] for t in R.tracks(u, ua[i])}
        assert bones <= gb, ('4U co_0 %d has bones GU lacks' % i, sorted(bones - gb))
    return same


def check_gu_psl():
    """GU's co_0 PSL: entries 100 / 101 exist with no posts, 102 / 105 have none"""
    d = open(R.GU_COM, 'rb').read()
    e = [arc_read(d, x) for x in arc_entries(d) if x[0] == PSL_CO0 and x[1] == R.PSL_TYPE]
    assert len(e) == 1, 'GU co_0 PSL missing'
    p = R.psl_parse(e[0])
    assert len(p) > max(SRC), len(p)
    for i in SRC:
        assert p[i] is None or not R.psl_posts(p[i]), ('GU co_0 PSL %d has posts' % i, R.psl_posts(p[i]))
    return [i for i in SRC if p[i] is not None]


def check_module():
    """em092_dust.c's deck rows = POSTS_4U (one post each: first = last, every 1; GU motion = 4U co_0 index)"""
    rows = R.module_rows(set(SRC))
    for k, s in enumerate(SRC):
        want = sorted((mef, t, t, 1) for mef, fl in POSTS_4U[k].items() for t in fl)
        assert sorted(rows.get(s, [])) == want, ('em092_dust.c deck rows', s, rows, want)


def build_psl(frames, posts_of=None):
    """em092_deck.psl: entry k = deck motion k with the posts of posts_of[k] (default POSTS_4U as GU's dust at 4U's
    frames, 1-frame posts, the rope's layout); an empty dict = no entry (offset 0)"""
    entries = []
    for k, posts in enumerate(POSTS_4U if posts_of is None else posts_of):
        if not posts:
            entries.append(None); continue
        ids, at = [], {}
        for mef, fl in sorted(posts.items()):
            gid = GU_DUST[mef]
            if gid not in ids: ids.append(gid)
            for t in fl:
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
                           *([R.KIND] * len(ids) + [0] * (32 - len(ids))), *([0] * 32))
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


def main():
    u, g = bank(R.SRC_4U), bank(R.GU_COM)
    ga, ua = lmt.anims(g), lmt.anims(u)
    assert len(ga) > max(SRC) and not any(ga[i] for i in SRC), 'GU co_0 100 / 101 / 102 / 105 are not empty'
    assert all(ua[i] for i in SRC), '4U co_0 deck motions missing'
    got4u = [mef_posts(u, ua[i]) for i in SRC]
    assert got4u == POSTS_4U, ('4U group-2 events differ', got4u)
    pairs = check_skeleton(u, g)
    gu_entries = check_gu_psl()
    empty = b'LMT\0' + struct.pack('<HH', 67, len(SRC)) + bytes(4 * len(SRC))
    empty += bytes(-len(empty) % 16)
    out = lmt.splice(empty, u, [(s, k) for k, s in enumerate(SRC)])
    out = R.no_effects(out)
    fr = [struct.unpack_from('<I', out, o + 8)[0] for o in lmt.anims(out)]
    assert fr == FRAMES, fr
    old = build_psl(fr)                          # the GU-dust form until 2026-12-14 (kept as a check of the layout)
    posts = [R.psl_posts(e) if e else {} for e in R.psl_parse(old)]
    assert posts == [{207: [1], 208: [32]}, {207: [36]}, {}, {}], posts
    check_module()
    psl = build_psl(fr, [{}] * len(SRC))         # no posts: 4U's fall dust comes from em092_dust.c
    assert R.psl_parse(psl) == [None] * len(SRC)
    posts = 'none (4U MEF 7 / 11 posted by em092_dust.c)'
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'wb') as f:
        f.write(out)
    with open(OUT_PSL, 'wb') as f:
        f.write(psl)
    print('deck: 4U co_0 %s -> %s (%d bytes, frames %s, skeleton pairs %d equal, group-2 effects emptied)' % (
        SRC, os.path.relpath(OUT, ROOT), len(out), fr, pairs))
    print('deck: %s (%d bytes, GU dust posts %s; GU co_0 PSL entries %s exist without posts)' % (
        os.path.relpath(OUT_PSL, ROOT), len(psl), posts, gu_entries))


if __name__ == '__main__':
    main()
