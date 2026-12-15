"""build_em007_05_arc.py : build nativeNX/arc/enemy/em007_05.arc (White Monoblos = GU Diablos variant 5, ID 0x507) + its
data file section FILE.

  build_em007_05_arc.py      build, verify, then write (paths in monsters/white_monoblos/):
      romfs/nativeNX/arc/enemy/em007_05.arc
      tools/em007_05_manifest.json         (51 manifest fields, file IDs, sources)
      gen/FILE.sec                         (data file section FILE: manifest + file table, tools/portdata.py)

4U runs White Monoblos (em102) on Monoblos' class uEm101 and files (C, 2026-12-14, notes/plan.md 1): em102.arc ships
em101_cmd, motions, camera, MEF, every EFL, sound call and bank byte for byte as em101.arc; his attackdata, hitsize,
bodydata, hit zones and parts rows equal Monoblos' (4U em_data). His own: the model (MOD + MRL; 20 of 22 meshes equal,
material order swapped), 7 textures (lighter albedos, other specular masks in the normal maps' alpha), his tuning (HP,
rage) and his AI table's case 102 (g0 s4). So, as Black Diablos on GU Diablos (build_em007_02_arc.py):
  own (converted from MH4U em102.arc with Monoblos' converter, monsters/monoblos/tools/build_em007_01_arc.py):
      mod\\em007_05 (+ _tail) MOD + MRL    Monoblos' model() on 4U em102's model: his own geometry, MRL from GU
                                           templates, his texture paths
      mod\\em007_05_NN_BM (+A), _NM_*     his own albedos (BC3) + the specular map from his own 4U mask (normal map
                                           alpha for mask type 2, Monoblos' rule), normal maps (BC5)
      dt_tune\\em007_05_dttune             4U em102 on GU's balance: Monoblos' rule (GU's retunes of 4U Diablos carried
                                           over: HP 6000 x 4500 / 4300 = 6279) with his 4U AI distance rows and his
                                           4U weak threshold (etd word 24, weak_threshold, 0.2.3)
      cmd_tbl\\em007_05_cmdtbl             Monoblos' cmdtbl() of em101_cmd with the op-0x46 case 102 (EM_CASE)
      hagi\\hagi_s0..s4_em007_05           carves: 4U G tables in s4, GU's filler in s0..s3 (tools/hagi_em007_05.py)
  shared, Monoblos' (his file IDs, served from the core's monoblos.bin, and GU em007_00's): parts states (his mesh
      groups are Monoblos', asserted), motions (banks 0..4), PEL u / PSLs with his 4U effects and frenzy aura, attack /
      hit / body / camera data, area files (maps/everwood_wmonoblos serves its copies on its stage: [port_routes]),
      everything else. The arc carries copies of every Monoblos arc file the shared fields name (his built
      em007_01.arc minus his model, dttune, cmdtbl and carves), so the package needs only the core's data files.
Inputs: monsters/monoblos/romfs/nativeNX/arc/enemy/em007_01.arc + tools/em007_01_manifest.json (python3
monsters/monoblos/build.py arc first), dump/romfs/data/em102.arc, dump/converted/em101/dt_em099_gu_ranges (Monoblos'
dt step) and dump/converted/em102/dt_* (build.py step dt).
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(HERE)                         # monsters/white_monoblos
ROOT = os.path.dirname(os.path.dirname(MON))
MB_DIR = os.path.join(ROOT, 'monsters', 'monoblos')
sys.path.insert(0, os.path.join(ROOT, 'tools'))     # core converters + paths.py
sys.path.insert(0, os.path.join(MB_DIR, 'tools'))
import paths
sys.path.insert(0, paths.GU_PY)
from romfs import RomFS
import alloc, arcpack, mod as modlib, portdata, tex
import build_em007_01_arc as MB                     # Monoblos' converter (model, cmdtbl, dttune)

NAME = 'white_monoblos'
ALLOC = alloc.monster(NAME)
FILE_ID_BASE, FILE_ID_LAST = ALLOC['file_ids']      # IDs served by the module (allocations.toml)
SRC_4U = os.path.join(ROOT, 'dump/romfs/data/em102.arc')
MB_ARC = os.path.join(MB_DIR, 'romfs/nativeNX/arc/enemy/em007_01.arc')
MB_JSON = os.path.join(MB_DIR, 'tools/em007_01_manifest.json')
OUT_ARC = os.path.join(MON, 'romfs/nativeNX/arc/enemy/em007_05.arc')
OUT_JSON = os.path.join(HERE, 'em007_05_manifest.json')
T = MB.T
P1 = MB.P                                           # Monoblos' own paths 'enemy\\em007\\em007_01\\'
P = 'enemy\\em007\\em007_05\\'                      # ours
OWN_ORDER = [0, 1, 33, 37, 46, 47, 48, 49, 50]      # IDs are given in this order (append only)
DT_DIR = os.path.join(ROOT, 'dump/converted/em102')            # build.py step dt
DT_MB = os.path.join(ROOT, 'dump/converted/em101')             # Monoblos' dt step (4U em099 on GU's ranges)
MODELS = (('em101', 'em007_01', 0), ('em101_tail', 'em007_01_tail', 1))   # em102's model under Monoblos' names


def ours(path):
    """Monoblos' path of a converted file -> ours (same length: the MRL's texture strings are replaced in place)"""
    assert 'em007_01' in path, path
    return path.replace('em007_01', 'em007_05')


def model_files(rom, notes):
    """his 4U em102 model and textures through Monoblos' model(): em102.arc's entries under em101's names (4U names
    em102's own files em102_*, the shared ones em101_*), then every em007_01 path -> em007_05"""
    _, src = arcpack.read(open(SRC_4U, 'rb').read())
    S = {}
    for p, t, d in src:                         # his MRLs name his textures by path (same length: in place)
        S[(p.replace('em102', 'em101'), t)] = d.replace(b'em102', b'em101') if t == T['MRL'] else d
    own4 = sorted(p.split('\\')[-1] for p, t, d in src if 'em102' in p and t in (T['MOD'], T['MRL'], T['TEX']))
    notes.append('4U em102 own model files: %s' % own4)
    out, gu_tex, m4 = [], {}, None
    mnotes = []
    for src_name, dst_name, field in MODELS:
        # his normal-mapped materials on GU Diablos' own body material (Capcom's conversion of the same 4U material,
        # tools/mrl_build.py 'diablos_body'): Rathian's 'solid_nm' with his flat 255 4U mask drew an oily sheen
        # (user test 2026-12-14). Look change, White Monoblos only; Monoblos keeps 'solid_nm'
        files, m = MB.model(S, rom, src_name, dst_name, gu_tex, mnotes, nm_key='diablos_body')
        m4 = m4 or m
        for p, t, d in files:
            if t == T['MRL']:
                n = d.count(b'em007_01')
                d = d.replace(b'em007_01', b'em007_05')
                mnotes.append('%s MRL: %d texture path(s) renamed' % (dst_name, n))
            assert b'em007_01' not in d, (p, 'names a Monoblos path')
            out.append((ours(p), t, d))
    notes += [n.replace('em007_01', 'em007_05') for n in mnotes]
    return out, m4


# his 4U weak threshold (0.2.3, 2026-12-14 night; study-wmono-sleep.md): 4U em102 etd word 24 = a 12-byte block
# {u16, 5 x (u8 weak %, u8)}; the weakened move 0x93e0ac compares the HP ratio with its weak byte (C). GU keeps the same
# block at dttune obj+0xb4: 0x817a4 (op 0x35 / weak test) -> 0xbeecc = [enemy+0x75ec] + 0x64 (0x71078) + 0x50 -> the
# signed byte at block + 2 + 2 * tbl[tier - 2], tbl = (1, 1, 2, 3, 4) (tier 0x49938, outside 2..6: entry 0), / 100
# (C, read 2026-12-14). dt_convert maps no word 24 (only its ABSENT gate), so the donor's (GU Diablos') bytes stood:
# 18 / 16 / 16 / 13 / 13 % against his 4U 18 / 18 / 18 / 9 / 9 (he turned weak at 13 % instead of 9 % in G rank).
# Only the five weak bytes are written; the u16 at +0 (read by 0xa3828 into rec+0x5d6c) and the second byte of each
# pair (0xbee80 returns the pair) stay GU's: not traced, so not changed. White only: Monoblos' file is not touched.
WEAK_WORD, WEAK_FIELD = 24, 0xB4
WEAK_4U = (18, 18, 18, 9, 9)


def weak_threshold(dtt, notes):
    """dtt with 4U em102's five weak bytes (etd word 24) in the obj+0xb4 block, located by GU's own loader (gu_schema,
    emulated) and checked after: the whole file read, only that block's five bytes changed"""
    import emdata4u, gu_schema, dt_convert
    u = emdata4u.load_4u('em102')['etd']
    p = dt_convert.block_at(u, 'etd', WEAK_WORD)
    assert p is not None and tuple(u[p + 2:p + 12:2]) == WEAK_4U, '4U em102 etd word 24 changed'
    s0 = gu_schema.schema(dtt, 'dttune')
    assert s0['read'] == len(dtt), ('GU loader did not read the whole dttune', s0['read'], len(dtt))
    k = [i for i, own in s0['owner'].items() if own == (('obj', 0), WEAK_FIELD)]
    assert len(k) == 1, ('obj+0xb4 block', k)
    k = k[0]
    assert s0['blocks'][k][1] == 12, ('obj+0xb4 block size', s0['blocks'][k][1])
    fo = [(o, n) for o, n, dst in s0['fields'] if dst[0] == 'heap%d' % k]
    assert len(fo) == 1 and fo[0][1] == 12, ('obj+0xb4 block not one 12-byte read', fo)
    off = fo[0][0]
    assert dtt[off:off + 12] == s0['mem'][('heap', k)][:12]
    before = tuple(dtt[off + 2:off + 12:2])
    out = bytearray(dtt)
    for i, v in enumerate(WEAK_4U):
        out[off + 2 + 2 * i] = v
    out = bytes(out)
    s1 = gu_schema.schema(out, 'dttune')
    assert s1['read'] == len(out) and s1['fields'] == s0['fields'] and len(s1['blocks']) == len(s0['blocks'])
    assert tuple(s1['mem'][('heap', k)][2:12:2]) == WEAK_4U
    assert all(s1['mem'][('heap', i)] == s0['mem'][('heap', i)] for i in range(len(s0['blocks'])) if i != k)
    assert s1['mem'][('obj', 0)][:0x200] == s0['mem'][('obj', 0)][:0x200], 'dttune object fields changed'
    diff = [i for i in range(len(out)) if out[i] != dtt[i]]
    assert set(diff) <= {off + 2 + 2 * i for i in range(5)}, diff
    notes.append('dttune: his 4U weak threshold (em102 etd word 24) %s %% -> obj+0xb4 block at file offset %#x (was '
                 'GU Diablos\' %s); u16 / second bytes GU\'s' % ('/'.join(map(str, WEAK_4U)), off,
                                                                 '/'.join(map(str, before))))
    return out, off


def main():
    img = open(paths.GU_MAIN, 'rb').read()
    rom = RomFS(paths.GU_ROMFS)
    notes = []
    mbj = json.load(open(MB_JSON, encoding='utf-8'))
    mman = [int(f['file_id'], 16) if f['file_id'] != -1 else -1 for f in mbj['manifest']]
    mpath = {f['field']: (f['path'], int(f['type'], 16)) for f in mbj['manifest'] if f['file_id'] != -1}
    assert mbj['id'] == '0x107' and len(mman) == 51, 'not Monoblos\' manifest'
    _, ments = arcpack.read(open(MB_ARC, 'rb').read())
    M = {(p, t): d for p, t, d in ments}

    # ---- our own files
    own, ents = {}, []
    files, m4 = model_files(rom, notes)
    ents += files
    for src_name, dst_name, field in MODELS:
        own[field] = (P + 'mod\\' + ours(dst_name), T['MOD'])
    groups = sorted({x['group'] for x in m4['mesh_list']})
    named = sorted({g for st in MB.PART_STATES for g, _ in st})
    assert groups == named, ('his mesh groups differ from Monoblos\' parts states', groups, named)
    notes.append('parts states: Monoblos\' (field 3 shared): his mesh groups %s are Monoblos\'' % groups)
    gman = MB.manifest_of(img, ALLOC['donor_index'])
    typ = MB.fileid_entry(img, gman[33])[1]
    conv = lambda d, base=DT_DIR: open(os.path.join(base, d, 'dttune.bin'), 'rb').read()
    gfile33 = rom_file(rom, img, gman[33])
    dtt = MB.dttune_gu(gfile33, conv('dt_em099_gu_ranges', DT_MB), conv('dt_em102_gu_ranges'), notes)
    dtt = MB.dttune_ai(dtt, conv('dt_em102_gu_ranges'), conv('dt_em102'), notes)
    mb_dtt = M[mpath[33]]
    weak_before = dtt
    dtt, weak_off = weak_threshold(dtt, notes)
    # Monoblos keeps GU's weak bytes (his file is only read here; asserted: still the bytes White had before)
    assert mb_dtt[weak_off:weak_off + 12] == weak_before[weak_off:weak_off + 12], 'Monoblos\' weak block differs'
    notes.append('dttune: %d bytes, %d differ from Monoblos\' (his 4U HP, rage, ...)' % (
        len(dtt), sum(a != b for a, b in zip(dtt, mb_dtt)) + abs(len(dtt) - len(mb_dtt))))
    notes = [n.replace('em101', 'em102') if n.startswith('dttune') else n for n in notes]
    ents.append(('enemy\\dt_tune\\em007_05_dttune', typ, dtt))
    own[33] = ('enemy\\dt_tune\\em007_05_dttune', typ)
    _, src = arcpack.read(open(SRC_4U, 'rb').read())
    cmd4 = [d for p, t, d in src if p == MB.P4 + 'data\\em101_cmd' and t == MB.EMC_TYPE]
    assert len(cmd4) == 1, 'em102.arc lacks em101_cmd'
    gu_cmd = [d for p, t, d in arcpack.read(rom.read(MB.GU_ARC))[1]
              if p == 'enemy\\cmd_tbl\\em007_00_cmdtbl' and t == MB.EMC_TYPE]
    MB.EM_CASE = 102
    cnotes = []
    cmd = MB.cmdtbl(cmd4[0], gu_cmd[0], img, MB.aat_scripts(rom, ALLOC['donor_index']), cnotes)
    notes += [n.replace('case 101', 'case 102') for n in cnotes]
    mb_cmd = M[mpath[37]]
    notes.append('AI table: %d bytes (Monoblos\' %d), %s' % (len(cmd), len(mb_cmd),
                                                           'equal' if cmd == mb_cmd else 'differs (his case 102)'))
    ents.append(('enemy\\cmd_tbl\\em007_05_cmdtbl', MB.EMC_TYPE, cmd))
    own[37] = ('enemy\\cmd_tbl\\em007_05_cmdtbl', MB.EMC_TYPE)
    sys.path.insert(0, HERE)
    import hagi_em007_05                 # carves: 4U G tables in s4, GU's filler in s0..s3
    for k, data in hagi_em007_05.files().items():
        path, typ = 'enemy\\hagi\\hagi_s%d_em007_05' % (k - 46), mpath[k][1]
        ents.append((path, typ, data))
        own[k] = (path, typ)
    notes.append('carves: 4U em102 G tables in hagi s4 (tools/hagi_em007_05.py)')

    # ---- the shared Monoblos arc files: everything but what ours replace and his model (MOD, MRL, textures)
    replaced = {mpath[k] for k in own if k in mpath}
    drop = replaced | {(p, t) for p, t, _ in ments if p.startswith(P1 + 'mod\\') and t != T['XFS']}
    while True:                                  # a file a kept one names by path stays
        kept = [(p, t, d) for p, t, d in ments if (p, t) not in drop]
        nm = {(p, t) for p, t in drop if any(p.encode('ascii') in kd for _, _, kd in kept)}
        if not nm: break
        for p, t in sorted(nm):
            notes.append('kept %s although replaced: named by %s' % (p, [kp for kp, _, kd in kept
                                                                         if p.encode('ascii') in kd][:4]))
        drop -= nm
    ents += kept
    notes.append('shared from Monoblos\' em007_01.arc: %d files kept, %d dropped (replaced or his model)' % (
        len(kept), len(drop)))

    # ---- manifest: own fields -> our IDs, the rest = Monoblos' IDs (his own from monoblos.bin, GU's)
    new_files, manifest, src_of = [], list(mman), {}
    for k in OWN_ORDER:
        fid = FILE_ID_BASE + len(new_files)
        assert fid <= FILE_ID_LAST, 'file IDs past the allocations.toml range: widen file_ids'
        new_files.append((fid,) + own[k])
        manifest[k] = fid
        src_of[k] = 'converted (4U em102)'
    for k in range(51):
        if k not in own and manifest[k] != -1: src_of[k] = 'shared (Monoblos\' manifest, its file ID)'

    # ---- verify before writing anything
    arc = arcpack.build(ents)
    ver, back = arcpack.read(arc)
    assert ver == 0x11 and len(back) == len(ents)
    assert len({(p, t) for p, t, _ in back}) == len(back), 'duplicate entries'
    present = {(p, t) for p, t, _ in back}
    for fid, p, t in new_files:
        assert (p, t) in present, p
    for k in range(51):
        if manifest[k] != -1 and k not in own:
            assert mpath[k] in present, (k, mpath[k])
    for p, t, d in back:
        if p.startswith(P) and t == T['MOD']: modlib.parse(d)
        if p.startswith(P) and t == T['TEX']: tex.decode(d)

    # ---- write
    os.makedirs(os.path.dirname(OUT_ARC), exist_ok=True)
    open(OUT_ARC, 'wb').write(arc)
    fields = []
    for k in range(51):
        fid = manifest[k]
        if fid == -1:
            fields.append(dict(field=k, file_id=-1)); continue
        p, t = new_files[fid - FILE_ID_BASE][1:] if k in own else mpath[k]
        fields.append(dict(field=k, file_id='0x%x' % fid, path=p, type='0x%08x' % t, source=src_of[k]))
    json.dump(dict(monster='em007_05 (White Monoblos)', id='0x%x' % ALLOC['em_id'],
                   registry_index=ALLOC['registry_index'], file_id_base='0x%x' % FILE_ID_BASE,
                   file_count=len(new_files), manifest=fields,
                   files=[dict(file_id='0x%x' % f, path=p, type='0x%08x' % t, path_hash='0x%08x' % MB.phash(p))
                          for f, p, t in new_files], notes=notes),
              open(OUT_JSON, 'w', encoding='utf-8', newline='\n'), indent=1)    # LF on every OS (.gitattributes)
    sec = portdata.Section('FILE')
    sec.u32(FILE_ID_BASE, len(new_files), *[x & 0xFFFFFFFF for x in manifest])
    for fid, p, t in new_files:
        sec.u32(MB.phash(p), t)
    print('wrote', portdata.write_section(NAME, sec))
    print('arc: %d entries, %.1f MB -> %s' % (len(ents), len(arc) / 1e6, OUT_ARC))
    print('own file IDs 0x%x..0x%x (%d)' % (FILE_ID_BASE, FILE_ID_BASE + len(new_files) - 1, len(new_files)))
    for n in notes: print(' ', n)


def rom_file(rom, img, fid):
    """GU em007_00's file of a file ID (Monoblos' gfile)"""
    want = MB.fileid_entry(img, fid)
    for p, t, d in arcpack.read(rom.read(MB.GU_ARC))[1]:
        if (MB.phash(p), t) == want: return d
    raise KeyError(hex(fid))


if __name__ == '__main__':
    main()
