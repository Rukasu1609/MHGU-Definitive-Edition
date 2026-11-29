"""quest_gates.py : what a ported village quest with GU monsters waits for (data file section QGAT, read by
module/quest.c quest_unlocked_c). The user (2026-11-08, for Sunken Hollow): such a quest appears only once the player
has met each of its GU monsters in GU itself, intruders too, so a ported quest never comes before GU's first meeting
with that monster (its intro cutscene). The user (2026-11-10): not tied to a quest clear (GU plays the cutscene only to
a hunter who has not seen it yet, however often the quest was cleared without it), but to GU's own "seen" flag; a
monster without a cutscene counts once it has been slain or captured; hub quests have no gate (they open with their
hub star, as GU's own: GU plays these cutscenes in village quests only); Harvest Tours open at once. Brought over from
the Sunken Hollow work (its notes, sections 20 / 21) for the first monster package that needs it, Blue Yian Kut-Ku's
village quest (the user, 2026-11-28: "Ja, mit Sperre").

  quest_gates.py show EM [EM ...]      the conditions of each GU monster (em IDs, hex or decimal)
  import quest_gates
  quest_gates.gates([em, ...])         -> [(kind, value), ...]: every condition must hold
  quest_gates.section({quest: conds})  -> portdata.Section('QGAT')

The condition of a GU monster (GU 1.4, C unless marked):
  - With a boss demo (its intro cutscene): KIND_DEMO, value k = the demo's index in table 0x15a06fc, met once the
    demo has played. The table holds 107 x 12 B {u8 kind, u8 event, u8, u8 area, u8, u8 at load, u16, u32 quest}. A
    kind-1 entry is a boss demo: event N = nativeNX/arc/ev/N.arc (%03d), path builder 0x15339c category 68 kind 0,
    loaded by 0x14fd80. The demo manager [0x18570d0] (124 B, made at boot with the other game singletons, sUserInfo
    among them: 0x3d8b10 -> 0x14c370) plays it (loops 0x14c7b8 / 0x14cad8) when the running quest [[0x188ad90]+0xe0]
    is the entry's quest, the hunter is in its area, [[0x18843f0]+0x63e] is 0 (0x227ba8) and bit k of the manager's
    words +0x64.. is clear. After it played, 0x14e4b8 sets bit k (when 0x3ae3b4 answers 1). The bits are saved with
    the character (0x14c5c8 in the save writer 0x3e75f8) and loaded with it (0x14c628 in 0x6aa2ac: words +0x64,
    +0x68, +0x6c, so only k < DEMO_SAVED). So bit k means: this cutscene has been seen, whatever was cleared before.
    The event's monster is the MonsterUnitConductor of its scheduler (tools/sdl.py) with mZakoFlg 0: mGenus = em
    number, mSpecies = variant. Events 082 / 083 sit in Congalala's 713 and Gravios' 906 but show Valstrax, so those
    two are not their bosses' demos. A monster with several demos waits for every one of them.
  - Without a demo: KIND_HUNT, value = the monster's GU registry index, met once it has been slain or captured, in
    any quest, alone or with others (the user, 2026-11-10). sUserInfo [0x1897f78] +0x72c holds u16 hunts[137] and at
    +0x112 from there u16 captures[137] by registry index (module/save.c), added at quest end (0x526d94 / 0x526e00,
    called by the quest-end writer 0x38d990).
QGAT: u32 count, then per quest 8 + 8 * CONDS bytes {u32 quest ID, u32 n, CONDS x {u32 kind, u32 value}}.
"""
import os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import paths
sys.path.insert(0, paths.GU_PY)
import alloc, arcpack, portdata, sdl  # noqa: E402
from gmd import gmd_strings    # noqa: E402
from romfs import RomFS        # noqa: E402

DEMO_TABLE, DEMO_COUNT, DEMO_KIND = 0x15A06FC, 107, 1
DEMO_SAVED = 96                             # demo bits the character load restores (0x14c628; module/quest.c)
KIND_DEMO, KIND_HUNT = 1, 2                 # QGAT condition kinds (module/quest.c QG_DEMO / QG_HUNT)
QUEST_ARCS = '/nativeNX/loc/arc/quest/'
T_QD, T_GMD = 0x1BBFD18E, 0x242BB29A        # questData, GMD (tools/quest4u.py)
CONDS = 8                                   # QGAT conditions per quest (module/quest.c QGAT_CONDS)
_cache = {}


def _romfs():
    if 'r' not in _cache: _cache['r'] = RomFS(paths.GU_ROMFS)
    return _cache['r']


def gu_quests():
    """{quest ID: (questData bytes, English title)} of every GU quest arc (its last questData, as the game's
    0x3ba6dc reads it)"""
    if 'q' not in _cache:
        R, out = _romfs(), {}
        for p in sorted(f for f in R.files if f.startswith(QUEST_ARCS) and f.endswith('.arc')):
            ents = arcpack.read(R.read(p))[1]
            qd = [d for _, t, d in ents if t == T_QD]
            if not qd: continue
            qid = struct.unpack_from('<I', qd[-1], 0xC)[0]
            eng = [d for n, t, d in ents if t == T_GMD and n.startswith('eng\\')]
            out[qid] = (qd[-1], gmd_strings(eng[0])[0] if eng else '')
        _cache['q'] = out
    return _cache['q']


def event_monster(n):
    """em ID (variant << 8 | number) the boss demo ev/N.arc shows, or None"""
    p = '/nativeNX/arc/ev/%03d.arc' % n
    R = _romfs()
    if p not in R.files: return None
    found = set()
    for _, t, d in arcpack.read(R.read(p))[1]:
        if t != sdl.T_SDL: continue
        s = sdl.parse(d)
        for _, _, _, tr in sdl.objects(s):
            if not {'mZakoFlg', 'mGenus', 'mSpecies'} <= set(tr): continue
            if sdl.values(s, tr['mZakoFlg'])[0]: continue           # a small monster of the scene
            found.add(sdl.values(s, tr['mSpecies'])[0] << 8 | sdl.values(s, tr['mGenus'])[0])
    assert len(found) <= 1, (n, found)
    return found.pop() if found else None


def demo_entries():
    """{em ID: [(table index k, quest ID), ...]}: the boss demos (kind-1 entries of 0x15a06fc) that show the monster"""
    if 'd' not in _cache:
        mem, qs, out = open(paths.GU_MAIN, 'rb').read(), gu_quests(), {}
        for k in range(DEMO_COUNT):
            e = mem[DEMO_TABLE + 12 * k:DEMO_TABLE + 12 * k + 12]
            q = struct.unpack_from('<I', e, 8)[0]
            if e[0] != DEMO_KIND or q not in qs: continue
            em = event_monster(e[1])
            if em is not None: out.setdefault(em, []).append((k, q))
        _cache['d'] = out
    return _cache['d']


def registry_index(em):
    """GU's registry index of a GU monster (the index of its hunt / capture counts)"""
    mem = open(paths.GU_MAIN, 'rb').read()
    for i in range(alloc.GU_COUNT):
        e, index = struct.unpack_from('<II', mem, alloc.GU_PAIRS + 8 * i)
        if e == em: return index
    sys.exit('quest_gates: em %#x is no GU monster' % em)


def gate(em):
    """[(kind, value), ...] for one GU monster: each of its demos seen, or (no demo) slain or captured once"""
    d = demo_entries().get(em)
    if d:
        assert all(k < DEMO_SAVED for k, _ in d), (em, d)
        return [(KIND_DEMO, k) for k, _ in sorted(d)]
    return [(KIND_HUNT, registry_index(em))]


def gates(ems):
    """the conditions of a quest whose boss records hold `ems` (each monster once, in order)"""
    out = []
    for em in dict.fromkeys(ems):
        for g in gate(em):
            if g not in out: out.append(g)
    assert len(out) <= CONDS, (ems, out)
    return out


def section(by_quest):
    """QGAT from {quest ID: conditions}"""
    s = portdata.Section('QGAT')
    s.u32(len(by_quest))
    for q, conds in sorted(by_quest.items()):
        assert len(conds) <= CONDS, (q, conds)
        s.u32(q, len(conds))
        for kind, value in conds + [(0, 0)] * (CONDS - len(conds)): s.u32(kind, value)
    return s


def title(q):
    return gu_quests().get(q, (b'', '?'))[1]


def describe(cond):
    """a condition in words (reports)"""
    kind, value = cond
    if kind == KIND_DEMO:
        q = struct.unpack_from('<I', open(paths.GU_MAIN, 'rb').read(), DEMO_TABLE + 12 * value + 8)[0]
        return 'intro cutscene %d seen (it plays in GU quest %d %s)' % (value, q, title(q))
    return 'slain or captured once (GU registry index %d)' % value


if __name__ == '__main__':
    if sys.argv[1:2] != ['show'] or len(sys.argv) < 3: sys.exit(__doc__)
    for a in sys.argv[2:]:
        em = int(a, 0)
        for c in gate(em):
            print('em %#06x: %s' % (em, describe(c)))
