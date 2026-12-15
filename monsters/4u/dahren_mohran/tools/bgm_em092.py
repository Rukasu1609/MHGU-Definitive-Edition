"""bgm_em092.py : Dah'ren Mohran's themes (4U stage music of the Great Desert) -> GU Opus streams + its own battle STQR.

  bgm_em092.py      write monsters/4u/dahren_mohran/romfs/nativeNX/sound/bgm/battle/wav/bgm_em092_DahrenN.opus (N = 1..3)
                    and dump/converted/em046/bgm_em092.stqr (packed into em092_00 as sound\\bgm\\battle\\bgm_em092 by
                    build_em092_arc.py, extra file 'bgm_stqr')

4U (C, 2026-12-10): sound\\bgm\\stage\\bgm_st_06.stq holds 3 streams and 14 sequences; sequences 0..10 are empty,
11 -> stream 0 wav\\bgm_em046 (-4.0 dB), 12 -> stream 1 bgm_em046_2 (-2.5 dB), 13 -> stream 2 bgm_Eiyu (-1.0 dB).
Which sequence 4U plays when (phase, ship state, the Eiyu "hero" track) is module work (notes/plan.md Module work, BGM:
OPEN); until the own class picks them, GU's Lao-Shan Lung class plays GU's stage-26 music. GU level = 4U level + the
median delta of the battle-theme anchors (tools/snd_bgm.py levels), as Dalamadur's. Conversion: snd_bgm.convert_track.
Sequence IDs = allocations.toml bgm_ids (0x90c / 0x90d / 0x90e) in that order.
"""
import os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import alloc, snd_bgm

STAGE = os.path.join(ROOT, 'dump/4u/romfs/sound/bgm/stage')       # extracted 4U files
STQR = os.path.join(ROOT, 'dump/converted/em046/bgm_em092.stqr')
SEQ_4U = (11, 12, 13)                                            # bgm_st_06.stq sequences (docstring)
TRACKS = [   # (4U file, GU stream path)
    ('bgm_em046.mca', 'sound\\bgm\\battle\\wav\\bgm_em092_Dahren1'),
    ('bgm_em046_2.mca', 'sound\\bgm\\battle\\wav\\bgm_em092_Dahren2'),
    ('bgm_Eiyu.mca', 'sound\\bgm\\battle\\wav\\bgm_em092_Dahren3'),
]


def stq4u(d):
    """4U STRQ bytes: (stream count, {sequence id: (stream index, dB)}) (maps/4u/heavens_mount build_heavens_mount.stq4u)"""
    ns, nq = struct.unpack_from('<II', d, 8)
    out = {}
    for o in range(0x18 + 36 * ns, 0x18 + 36 * ns + 100 * nq, 100):
        out[struct.unpack_from('<I', d, o)[0]] = (struct.unpack_from('<I', d, o + 92)[0],
                                                  struct.unpack_from('<f', d, o + 36)[0])
    return ns, out


def main():
    ids = tuple(alloc.monster('dahren_mohran')['bgm_ids'])
    assert len(ids) == len(TRACKS), 'allocations.toml bgm_ids'
    stq = open(os.path.join(STAGE, 'bgm_st_06.stq'), 'rb').read()
    ns, seq = stq4u(stq)
    assert ns == 3 and [seq[s][0] for s in SEQ_4U] == [0, 1, 2], (ns, seq)
    for k, (src, _) in enumerate(TRACKS):
        assert ('sound\\bgm\\stage\\wav\\' + src[:-4]).encode() in stq, (k, src)
    log = []
    med, _ = snd_bgm.levels(log)
    new = []
    for (src, path), s4, rid in zip(TRACKS, SEQ_4U, ids):
        db_4u = seq[s4][1]
        log.append('%s <- 4U %s (sequence %d, %.1f dB)' % (path, src, s4, db_4u))
        opus, n, ls, le, _ = snd_bgm.convert_track(open(os.path.join(STAGE, 'wav', src), 'rb').read(), log)
        out = os.path.join(MON, 'romfs/nativeNX', path.replace('\\', '/') + '.opus')
        os.makedirs(os.path.dirname(out), exist_ok=True)
        open(out, 'wb').write(opus)
        new.append((path, len(opus), n, ls, le, rid, db_4u + med))
    os.makedirs(os.path.dirname(STQR), exist_ok=True)
    snd_bgm.build_battle_stqr(new, log, STQR, 'em092')
    for l in log: print(l)


if __name__ == '__main__':
    main()
