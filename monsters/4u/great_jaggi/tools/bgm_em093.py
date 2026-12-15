"""bgm_em093.py : Great Jaggi's battle theme (4U bgm_mid01, the medium monsters' theme) -> GU Opus stream + his own STQR.

  bgm_em093.py      write monsters/4u/great_jaggi/romfs/nativeNX/sound/bgm/battle/wav/bgm_em093_Jaggi1.opus and
                    dump/converted/em015/bgm_em093.stqr (packed into em093_00 as sound\\bgm\\battle\\bgm_em093 by
                    build_em093_arc.py, extra file 'bgm_stqr')

4U (C, 2026-12-14, plan-great-jaggi.md Part B): the battle-music selector 0x30e16c's jump table gives em 13 / 14 / 15 /
16 / 25 / 47 request 23 of sound\\bgm\\battle\\bgm_bat.stq = stream wav\\bgm_mid01 (-2.5 dB), on every stage except the
sound state's stage byte 7 / 11 / 12 (11 = the Arena; none of his ported quests). GU has no stream with 4U's intro +
loop (S strong: the 332 GU .opus headers compared), so it ships with him, as Dah'ren Mohran's themes. GU level = 4U
level + the median delta of the battle-theme anchors (tools/snd_bgm.py levels). Sequence ID = allocations.toml bgm_ids.
"""
import os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(MON)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import alloc, snd_bgm

BATTLE = os.path.join(ROOT, 'dump/4u/romfs/sound/bgm/battle')     # extracted 4U files
STQR = os.path.join(ROOT, 'dump/converted/em015/bgm_em093.stqr')
SEQ_4U = 23                                                      # bgm_bat.stq request of em 15 (docstring)
SRC, PATH = 'bgm_mid01.mca', 'sound\\bgm\\battle\\wav\\bgm_em093_Jaggi1'


def stq4u(d):
    """4U STRQ bytes: (stream names, {sequence id: (stream index, dB)})"""
    ns, nq = struct.unpack_from('<II', d, 8)
    names = []
    for i in range(ns):
        o = struct.unpack_from('<I', d, 0x18 + 36 * i)[0]
        names.append(d[o:d.index(b'\0', o)].decode('ascii'))
    out = {}
    for o in range(0x18 + 36 * ns, 0x18 + 36 * ns + 100 * nq, 100):
        out[struct.unpack_from('<I', d, o)[0]] = (struct.unpack_from('<I', d, o + 92)[0],
                                                  struct.unpack_from('<f', d, o + 36)[0])
    return names, out


def main():
    ids = tuple(alloc.monster('great_jaggi')['bgm_ids'])
    assert len(ids) == 1, 'allocations.toml bgm_ids'
    names, seq = stq4u(open(os.path.join(BATTLE, 'bgm_bat.stq'), 'rb').read())
    si, db_4u = seq[SEQ_4U]
    assert names[si].endswith('bgm_mid01'), ('4U request 23', names[si])
    log = []
    med, _ = snd_bgm.levels(log)
    log.append('%s <- 4U %s (sequence %d, %.1f dB)' % (PATH, SRC, SEQ_4U, db_4u))
    opus, n, ls, le, _ = snd_bgm.convert_track(open(os.path.join(BATTLE, 'wav', SRC), 'rb').read(), log)
    out = os.path.join(MON, 'romfs/nativeNX', PATH.replace('\\', '/') + '.opus')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'wb').write(opus)
    os.makedirs(os.path.dirname(STQR), exist_ok=True)
    snd_bgm.build_battle_stqr([(PATH, len(opus), n, ls, le, ids[0], db_4u + med)], log, STQR, 'em093')
    for l in log: print(l)


if __name__ == '__main__':
    main()
