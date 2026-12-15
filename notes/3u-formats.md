# MH3U inputs and formats, against 4U

What a 3U port starts from. Every line is marked: (C) confirmed on the EUR ROM, (S) strong, (G) guess.

## The ROM
- (C) MH3U EUR, decrypted CCI (`dump/3u/3ds/base/*.3ds`): product CTR-P-AMHP, title 00040000000b1d00. `tools/ctr.py`
  reads it as is. No update was ever released, so code and RomFS both come from the base ROM.
- (C) Code: compressed `.code` in the ExeFS, ARMv6K like 4U. Segments: text 0x100000 (0x9ff5d0 bytes), rodata
  0xb00000 (0x834f0), data 0xb84000 (0x1351a8). `tools/setup.py 3u_exefs 3u_asm` writes `dump/3u/3ds/exefs/mem.bin`
  (flat from 0x100000), `dump/3u/3ds/mh3u.elf` and `dump/3u/3ds/mh3u.asm`; `tools/dis4u.py --3u ADDR` reads it.
- (C) Ghidra: `dump/3u/3ds/ghidra` (project `mh3u`, program `mh3u.elf`), seeded with the 19,835 `push {.., lr}` of
  `mh3u.asm` (`tools/ghidra_names.py project`, 558 s): 25,873 functions. No names or types are applied to it yet.
  The analysis logs 1,371 "function body repair failed due to overlap" errors (4U's: none): some 3U seeds start
  inside another function, so a seed is not always a function start there. The MCP server rea-3u-3ds reads it.

## RomFS layout (6,141 files, `dump/3u/3ds/romfs/`)
- (C) Not 4U's `data/` + `loc/` split: `arc/enemy/emNNN.arc` (em001..em085), `arc/stage`, `arc/player` (2,061),
  `arc/weapon`, `arc/sound`, `arc/ID` (per-language text arcs, `_eng/_fre/_ger/_ita/_spa`), `quest/{eu,btl,support}`,
  `sound/{bgm,call}`.
- (C) No `em_data.arc`: each monster's data is inside its own arc as separate files (EMS status, EMG, EML landing,
  EMM map positions, EMT turn positions, EAR area routes, HTD hit data, HTS hit sizes, BDD, ESQ).
- (C) A monster arc holds no sound bank (4U's SNDB / SREQ); the sounds are under `arc/sound`.
- (C) Quests: `quest/eu/q_NNNNN.quest` (365 files and `quest.list`), magic `QTDS`, titles in the five languages
  near the start.

## Containers and file versions (u16 after the magic; Rathian em001 against 4U em001)
| kind | 3U | 4U | GU |
|---|---|---|---|
| ARC container | 0x10 | 0x13 | 0x11 |
| MOD model | 230 | 230 | |
| MRL materials | 32 | 32 | |
| TEX texture | 165 | 165 | |
| EAN | 2340 | 2340 | |
| LMT animation | 66 | 67 | |
| EFL effect | 1558 | 4356 | |
| EMC AI bytecode | 1537 | 2052 | |
| MSS | 1028 | 291 | |

- (C) `tools/arcpack.py` reads the 0x10 container (78 entries in em001).
- (S) The model, material and texture converters (`tools/mod4u2gu.py`, `mrl*.py`, `tex.py`) take 3U files with
  little change: same versions. Untried.
- (G) LMT 66 against 67 is a small step; EFL, EMC and MSS need their own readers.

## The Wii U version (`dump/3u/wiiu/`)
- (C) MH3U Wii U EUR, decrypted folders (`code/ content/ meta/`, as dumpling writes them): the game in `base/`, the
  v32 update in `update/` (its code, 25 `arc/ID` text arcs, 4 `arc/sound/se` arcs, the Japanese keyboard dictionary;
  every other file comes from `base/`). `nativeCafe/` has the 3DS RomFS layout: the same 85 `arc/enemy` arcs, the
  same entry names and types (em001: 78 entries in both).
- (C) Larger assets, same models (em001 against the 3DS em001; Rathian):

  | | 3DS | Wii U |
  |---|---|---|
  | body texture `em001_BM` | 512x512 | 2048x1024, 12 mips |
  | normal map `em001_NM_MIRROR` | 512x512 | 1024x1024 |
  | effect textures | 32x32 .. 256x256 | twice as wide and high |
  | textures of the arc, decompressed | 0.88 MB | 5.0 MB |
  | models (MOD), decompressed | 303 KB | 307 KB |
  | `sound/` | 536 MB, `.mca` | 1.8 GB, `.dspw` |
  | `arc/stage` | 145 MB | 428 MB |

- (C) Every file is big-endian: the ARC magic reads `\0CRA`, its entry table and the files inside are byte-swapped
  (TEX: `\0XET`, its header words the 3DS bit fields in big-endian order). MOD is version 230 and LMT 67 there
  (4U's LMT version); EAN, EFL, EMC and the other versions sit at another offset and are not compared yet.
- (S) The textures are in the Wii U's tiled (GX2) layout: they need an untiler before `tools/tex.py` can convert
  them. No big-endian reader or untiler is written yet: they come with the first 3U port.
- (C) Code: `update/code/MH3G_Cafe_EU.rpx` (v32), a PowerPC ELF with zlib-compressed sections, linked at 0x02000000
  (text, 0x11962fc bytes) and 0x10000000 (rodata, data); only the calls and data reads of the system libraries are
  left to the loader (7,189 calls, 14 data imports). `tools/rpx2elf.py` (`tools/setup.py 3u_wiiu_elf`) inflates it
  into `dump/3u/wiiu/mh3u_wiiu.elf` and points each imported call at a stub named after the function
  (`OSGetCurrentThread`, `GX2...`): 600 of them. No game function names (628 symbols, all imports).
- (C) Ghidra: `dump/3u/wiiu/ghidra` (project `mh3u_wiiu`), language `PowerPC:BE:32:default` (Ghidra's own pick,
  e500, has no FPU), seeded with every `stwu r1,-n(r1)` (or the `mflr r0` just before it): 50,270 seeds, 71,921
  functions after the auto-analysis (about 7 minutes, no error in the log). The MCP server rea-3u-wii reads it;
  rea-3u-3ds reads the 3DS project.
- (S) Ghidra has no Gekko / Broadway / Espresso language: the paired-single instructions (`psq_l`, `ps_*`) decode
  as bad data, so a function using them is cut there. Trace a behaviour in the 3DS code first; use the Wii U code to
  confirm it on the version the assets come from.

## Event (DLC) quests
- (C) A 3U save (`system`, `user1`, `user2`) is plain and holds no quest file: downloaded quests live in extdata.
- (C) The server copies (github.com/GrenderG/goshawk, `files/3ds/mh3gu_eu/`) use 4U's DLC scheme (download handler
  0x23929c: Blowfish on little-endian words, SHA-1 and size footers), keyed by the DLC server's login answer;
  goshawk's 3U key opens none of them, and Capcom's original key is not published, so they are not usable.
- (C) The game keeps the quests it downloaded in its extdata, decrypted. A 2017 EU extdata backup (`dump/3u/extdata/`:
  card1..3, cardbox, cec, phrase1..3, quest1..4, system) holds all 38 EU event quests (`q_20102..q_20324`,
  `q_61000..q_61009`) in plain `QTDS` form: `questN` = a 0x28-byte header, then slots of 0x2010 bytes (0x2000 of
  the downloaded buffer, then its file name, NUL-padded to 0x10); quest1 holds 20, quest2 8, quest3 none, quest4
  10. Names, lengths and size footers equal the server copies, and their texts have the ROM quests' layout.
- (S) The game changes the quest after its SHA-1 check: no stored copy matches its own SHA-1, and no single
  changed byte explains it, so some fields (more than one byte) are rewritten before saving. Compare with the ROM
  quests' fields before relying on any flag-like field of a DLC quest.
