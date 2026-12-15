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
  inside another function, so a seed is not always a function start there. The MCP server rea-3u reads it.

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
