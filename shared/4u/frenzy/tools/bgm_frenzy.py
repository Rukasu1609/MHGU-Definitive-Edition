"""bgm_frenzy.py : the frenzy / Apex music of 4U -> the frenzy package's own STQR (notes/frenzy-apex.md "Music").

  bgm_frenzy.py            convert, write the opus streams and the STQR into shared/4u/frenzy/romfs/nativeNX

4U (C, its ROM): bgm_com.stq sequence 14 = wav/bgm_VirusFind_loop (0.0 dB, priority 30), bgm_bat.stq 38 =
wav/bgm_Perfect (-3.1 dB, 73), bgm_com.stq 21 = wav/bgm_Perfect_loop (-1.5 dB, 35); 4U's sound control picks them
by the monsters' pose byte (scan 0x308744). bgm_com.stq 10 = wav/bgm_Find_loop (-1.0 dB, 30), 4U's spotted loop
(0x3056bc states 1 / 2 / 3 / 6), played instead of GU's for the frenzy / Apex quests' monsters (frenzy.c). Each one becomes a sequence of our STQR mhgu_de\\bgm_frenzy
(allocations.toml [[shared]] frenzy bgm_ids, in this order), loaded loose by module/frenzy.c and served by
module/bgm.c as a battle theme. Conversion and levels as tools/snd_bgm.py's (GU level = 4U dB + the median anchor
delta, 4U's loop points from the .mca). Priority byte +0x18: PRIORITY, above every GU battle theme's (GU bgm_bt: 0..110,
C), so a monster with GU's own theme does not win over them in GU's pick of the loudest entry (0x4e4224).
"""
import os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import alloc, snd_bgm

ROMFS = os.path.join(ROOT, 'shared', '4u', 'frenzy', 'romfs')
STQR = 'mhgu_de\\bgm_frenzy'                    # module/frenzy.c BGM_STQR
PRIORITY = 120
TRACKS = [   # (4U file, our stream path, 4U dB)
    ('sound/bgm/common/wav/bgm_VirusFind_loop.mca', 'sound\\bgm\\battle\\wav\\bgm_frenzy_VirusFind_loop', 0.0),
    ('sound/bgm/battle/wav/bgm_Perfect.mca', 'sound\\bgm\\battle\\wav\\bgm_frenzy_Perfect', -3.1),
    ('sound/bgm/common/wav/bgm_Perfect_loop.mca', 'sound\\bgm\\battle\\wav\\bgm_frenzy_Perfect_loop', -1.5),
    ('sound/bgm/common/wav/bgm_Find_loop.mca', 'sound\\bgm\\battle\\wav\\bgm_frenzy_Find_loop', -1.0),
]


def main():
    log = []
    ids = [e for e in alloc.shared() if e['name'] == 'frenzy'][0]['bgm_ids']
    assert len(ids) == len(TRACKS), 'allocations.toml frenzy bgm_ids: %d ids for %d tracks' % (len(ids), len(TRACKS))
    os.makedirs(snd_bgm.WORK, exist_ok=True)
    med, _ = snd_bgm.levels(log)
    srcs = snd_bgm.extract([t[0] for t in TRACKS])
    new = []
    for (src, path, db4), rid in zip(TRACKS, ids):
        log.append(path)
        opus, ns, ls, le, _ = snd_bgm.convert_track(srcs[src], log)
        snd_bgm.write(path + '.opus', opus, ROMFS)
        new.append((path, len(opus), ns, ls, le, rid, db4 + med))
    out = os.path.join(ROMFS, 'nativeNX', STQR.replace('\\', '/') + '.stqr')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    s = snd_bgm.stqr_parse(snd_bgm.build_battle_stqr(new, log, out, 'frenzy'))
    s['seqs'] = [q[:0x18] + bytes([PRIORITY]) + q[0x19:] for q in s['seqs']]
    open(out, 'wb').write(snd_bgm.stqr_build(s))
    log.append('  priority %d on every sequence' % PRIORITY)
    for line in log: print(line)


if __name__ == '__main__':
    main()
