# The Equipment Box: GU's code and a 4000-entry box

Goal (the maintainer's): twice GU's entries on PC and emulators (MHGU Recomp, Ryujinx, Eden), 2000 + 400 per box
upgrade or story flag (4000 at most; GU: 1000 + 200 per step = 2000). A real Switch keeps GU's 2000 (about 160 KiB
free in its save for everything the mod writes). GU's save keeps exactly its 2000 entries; entries 2000..3999 go to
a mod file per character. This note is the static inventory (phase 0), the design checked against it, the counts,
the risks and the open items. Nothing is built.

GU = MHGU 1.4 main offsets. C = read in code, S = strong inference, G = guess. Scans:
`tools/study/equip_box_scan.py` (`formula`, `lr`, `offsets`, `bounds`, `kinds`, `loaders`; its docstring names what
it cannot see).

## The object: sEquipBox

- Singleton at `[0x1856fe8]` (GOT 0x1839394; 224 functions load it, `equip_box_scan.py loaders`) (C). Vtable
  0x173e3d0 (slot 0 dtor 0x141494, slot 1 deleting dtor 0x14153c, slot 5 0x14b69c returns the global) (C).
- newInstance 0x140afc (in the dti record after the vtable): the class's allocator from 0x7aa47c(dti), vtable
  +0x20 `alloc(0x3fbf4, align 16)` (0x140b20 / 0x140b24 movw / movt), then the ctor 0x14133c (C). The boot creates it
  too: 0x3d8ad4 at 0x3d9270 / 0x3d9278 (`0x3fbf4`), 0x140b38(size, 16) (the same allocator), ctor 0x14133c, stored at
  [r4 + 0x64] (C; the Item Box's boot creation is the line before, 0x3d925c). The dti record's class size: 0x14b790
  (movw / movt 0x3fbf4) (C).
- Which heap the class allocator draws from, and its free bytes: not known (G). The object is 261,108 B.
- Entry: 44 B, a C++ object: +0 vtable (ctor 0xdaba4), +4..+0x27 the 36-B record of GU's file (u16 type / level, u16
  ID, u16 look, 3 x u16 jewels, 24 B of type data; MHGU_Editor docs/07-equipment.md), +0x28 a pointer the ctor zeroes
  and 0xddd48 (the loader's per-entry fix-up) reads (C). Clear 0xdac14 (keeps +4 bit 15), copy 0xdadf0 (C). An entry
  is never block-copied: GU copies with 0xdadf0 and loads field by field (C: no 0x157c0 / 0x11940 size outside the
  ctor / dtor, `offsets`).

| Offset | Size | What | Who uses it |
|---|---|---|---|
| +0x1c | 2000 x 44 (0x157c0) | **A: the hunter's equipment box**, entry k at +0x1c + 44k | every method; get_entry 0x143894 / 0x14394c return `&A[k]` |
| +0x157dc | 1000 x 44 (0xabe0) | B: the Palico equipment box (types 22..24; GU's file 0x17C2E) | the same methods with kind 1 |
| +0x203bc | 2000 x 44 | C: the sort's output (entries built by the sort, then copied back) | sort 0x142268 / 0x149374, 0x1424ec, 0x149658, resets, UI 0x5b6c78 0x5b7088 0x663bac 0x6e0c44 (C) |
| +0x35b7c | 2000 x 8 {u32, u32 box index} | D: the listed order (index 0xffff = none; 0x143994(box, i) returns D[i]'s index) | sort, filters, UI 0x5b7088; 0x143994 has 10 callers in the box screens (C) |
| +0x399fc | 2000 x u8 | F: per-entry flags for the menus (greyed or not, set by 0x149e6c's modes) | 0x149e6c (27 sites), UI 0x5b6c78 0x5b7088 0x5b7744 0x5b91e0 0x660c80 0x6620bc 0x708258 0x723ea0 (C) |
| +0x3a1cc | 2000 x 8 {u16 index (0xffff), u32} | E: an index list of 0x1488bc / 0x1488e8 / 0x148910 (callers in uUI 0x6e026c 0x6e1368 0x720ff8 0x72ab38 0x72bdb4; S: per hunter entry) | ctor, resets, those three |
| +0x3de4c | 0x200 | not read at these offsets (the scan's four hits there are My Sets fields reached from a lower base, S) | - |
| +0x3e04c | 40 x 136 (5440) | My Sets (box indexes at record +0x2a, u16, 0xffff = none) | 23 functions (157 sites) |
| +0x3f58c | 24 x 68 (1632) | Palico sets (3 x u16 Palico box index at +0x2a) | 17 functions (58 sites) |
| +0x3fbec, +0x3fbf0 | 4 + 4 | tail words (0x3fbf0 zeroed by the ctor) | 0x148c8c, 0x149658, 0x149a60, 0x149e6c |

Ctor 0x14133c (C): entry ctors over A (count 0x157c0 in r5, `movw/movt` at 0x14134c), B (0xabe0 at 0x141380) and C
(the same r5), the global set (0x1413c8), clears of A (2000 at 0x1413c0) and B (1000), E (16000 B at 0x141418), the
tail word, My Sets + Palico sets (memclr 0x1ba0 from +0x3e04c), then C cleared and D set to {0, 0xffff} (2000 at
0x141458). Dtor 0x141494 / 0x14153c: entry dtors (0xdad24) over C (from +0x35b50 down, -0x157c0), B (-0xabe0) and A
(-0x157c0) (C).

## The size: two boxes, one formula

GU computes both boxes' sizes inline, with the same call: 0x525878(sUserInfo) = popcount of bits 0..2 of sUserInfo
+0x3614 (8 instructions, a leaf), f = bit 21 + bit 22 of sUserInfo +0x958 (C):

- kind 0, the hunter box: `1000 + 200 x (p + f)` (1000..2000)
- kind 1, the Palico box: `300 + 100 x p + 200 x f` (300..1000) (C: 0x1418e0(box, kind) is exactly these two)

The 143 calls of 0x525878 in sEquipBox (45 functions) by box (C, `equip_box_scan.py formula`, a constant propagation
over each function's branches):

| Kind | Calls | Note |
|---|---|---|
| 0 (multiplier 200, base 1000) | 62 | e.g. 0x140f60 (the planned example) |
| 1 (multiplier 100, base 300) | 39 | 0x141600, 0x141df0, 0x144880, 0x144a48, 0x145e6c, 0x149658, 0x149e6c (18) .. |
| shared | 27 in 20 functions | one call serves both boxes: the multiplier register is picked by a `kind` branch before it (100 or 200), always a callee-saved register (r4..r11) at the call: 0x1418e0 (capacity), 0x143894 (get_entry, 97 caller functions), 0x141944, 0x141a00, 0x1431f8, 0x1432b8, 0x143390 (2), 0x14360c, 0x1437e0, 0x1440c8, 0x144190, 0x14426c (3), 0x1444b4, 0x1446b8, 0x14864c, 0x148c8c (2), 0x148e24, 0x148f00 (2), 0x1491e4, 0x149e6c (3) |
| dead | 15 | the result is overwritten before use (a loop's hoisted first call) |

Every function with a kind-0 or shared call holds `#1000`, every one with a kind-1 or shared call `#300` (C, the
scan checks it). The flags always get 200 (C). The other 59 calls of 0x525878 are sItemBox's (C); nothing else calls
it, and no other code computes either box's size: everything else asks 0x1418e0 (21 functions) or 0x143894 (C,
`kinds`).

**So the planned hook does not work as planned**: returning `5 + 2p + f` whenever lr is inside sEquipBox gives the
Palico box `300 + 100 x (5 + 2p + f) + 200f = 800 + 200p + 300f` (up to 2300 against its 1000 entries: a write past
B into C). Corrected design below ("The size hook").

## The bounds

`equip_box_scan.py bounds` (#2000 in sEquipBox, its global's loaders and the save area; C for the immediates):

| Site | Function | What | 4000? |
|---|---|---|---|
| 0x1413c0, 0x141458 | ctor 0x14133c | clear A; init C + D | yes (and the 0x157c0 count 0x14134c, shared by A and C) |
| 0x1417f8, 0x14186c | 0x141600 (new character, from 0x5217d0) | clear A; init C + D | yes |
| 0x141d38, 0x141dac | 0x141d30 (a reset, from 0x681f50) | clear A; init C + D | yes |
| 0x141ef8 | 0x141df0 (from 0x681f50) | init C + D | yes |
| 0x142288, 0x142460, 0x1424d4 | sort 0x142268 (kind 0 via 0x14935c) | init C + D, the list's bounds | yes |
| 0x142528, 0x1428e4 | 0x1424ec (15 caller functions) | D / C bounds | yes |
| 0x145798 | 0x1456bc | a scan bound | yes (S) |
| 0x148888, 0x148b0c | 0x148880, 0x148910 | E's bounds | yes (S) |
| 0x149384, 0x14954c | 0x149374 (the Palico sort, kind 1 of 0x14935c) | C / D, the Palico box sorted through the same scratch | can stay (it lists at most 1000) |
| 0x14966c, 0x149938, 0x1499d0, 0x149a20 | 0x149658 (from 0x6640c4) | C / D bounds | yes (S: it mixes both kinds) |
| 0x149ac0 | 0x149a90 | D bound | yes |
| 0x14b0bc, 0x14b1d0 | loader 0x14b0b0 / saver 0x14b1c4 | GU's file: 2000 x 36 B | **no** (GU's format) |
| 0x3e8768 | 0x3e8254 (the save-area strip, one caller 0x692940) | strips removed items from every entry (0x3e8be4 / 0x3e8ea0 per entry) | yes |
| 0x3e9054, 0x3e905c, 0x3e9088 | 0x3e8ea0 (12 calls, all from 0x3e8254) | find a weapon (type 8, ID 1) to replace the worn one; 2000 = not found | yes (all three together) |
| #16000 at 0x141418, 0x141850, 0x141d90, 0x14893c | ctor, 0x141600, 0x141d30, 0x148910 | E's byte size | yes (32000) |
| 0x157c0 / -0x157c0 at 0x14134c, 0x1414a4, 0x141500, 0x14154c; 0x1414e4 / 0x141590 / 0x141504 / 0x1415ac | ctor / dtors | entry ctor / dtor loops over A and C | yes |

Not the box: the other 81 `#2000` in main's text (network, timers, sound: none loads sEquipBox), `ldr [pc, #0x7d0]`
(pc offsets), 0x2c7b8's state numbers (C). No 1999 / 0x7cf, 88000 or 72000 immediate outside the ctor / dtor (C).
No list buffer of 2000 in the menus: they size by 0x1418e0 or work through D (C for the immediate shapes).

## Growing to 4000 in place

A must stay contiguous at +0x1c (every method and get_entry compute `this + 0x1c + 44k`). C, D, F and E are per
hunter entry and must grow too. Proposed layout (S, arithmetic: GU's A + B + C are 5000 entries of 44 B, so A at
4000 + B at 1000 end exactly where D starts):

| Region | GU | New | Sites to change (`offsets`) |
|---|---|---|---|
| A hunter box | +0x1c, 2000 | +0x1c, 4000 (to +0x2af9c) | none (the bounds above) |
| B Palico box | +0x157dc | +0x2af9c (to +0x35b7c) | 69 sites in 45 functions |
| D list | +0x35b7c, 2000 x 8 | +0x35b7c, 4000 x 8 (to +0x3d87c) | none (32 sites keep their offsets) |
| gap, My Sets, Palico sets, tail | +0x3de4c.. | unchanged | none (157 + 58 + 5 + 4 sites) |
| C sort output | +0x203bc | +0x3fbf4, 4000 x 44 | 29 sites in 14 functions (4 in the UI) |
| F flags | +0x399fc | +0x6ab74, 4000 | 36 sites in 9 functions (8 in the UI) |
| E pairs | +0x3a1cc | +0x6bb14, 4000 x 8 | 13 sites in 6 functions |
| object size | 0x3fbf4 | 0x73814 (473,108 B, +212,000) | 0x140b20, 0x3d9270, 0x14b790 (each movw / movt) |

Shapes: movw / movt pairs, `add #a; add #b` splits and `add #0xNN000; ldr [r, #x]` (C, the scan); most sites are two
words. Not every new offset encodes in GU's shape (B's 0x2af9c needs `add #0x2b000; sub #0x64` where GU has two
adds; an `ldrh` offset holds 8 bits only): phase 1 checks each site (the build asserts every word). Scan hits to
look at before patching (G: not this object): 0x5219fc (0x1869f = 99999), 0x664848 (0x18290), 0x6f2784 / 0x6f2804
(0x1c080), 0x14b3cc / 0x14b530 (the MHX import 0x14b2c8, sPastEquipBox's layout).

The alternative (C, D, F, E kept, A moved to a tail) would repoint every `this + 0x1c` / `+0x20` of every method: far
more sites, and `add rX, rY, #28` is too common to scan for. Shifting everything after A would also move My Sets and
the Palico sets (215 more sites).

**Heap**: +212,000 B from the class allocator, where the Item Box grew by 18 KB. Whether that heap has the room is
not known (G); a failed allocation at boot is fatal. Options: measure it in phase 1 (a test build logging the
allocator's free bytes at 0x3d927c), or give sEquipBox the module's own static block (a hook at 0x140b38, the boot
alloc: GU never frees the singleton before the game ends, S) at the cost of 462 KiB of module BSS (the module's own
memory limit on Switch not known, G).

## The size hook (corrected)

One entry hook at 0x525878 (`movw r1, #0x3614; ldr r0, [r0, r1]`: both displaceable, no branch into 0x52587c in
main's text, no PLUGIN_CHECKED range, no hook there yet: C, build.py's own checks run by hand). With the gate on,
by the return address (`equip_box_scan.py lr`):

- one of the 62 kind-0 returns: return `5 + 2p + f`, so the caller's `1000 + 200 x (r + f)` = `2000 + 400 x (p + f)`;
- one of the 27 shared returns: the hook reads the register the table names (r4..r11, untouched by the trampoline
  until the C call): 200 = the hunter box, return `5 + 2p + f`; 100 = the Palico box, GU's p. That needs a naked
  `_c` that hands r4..r11 to C (precedent: wystone.c `wystone_dmg_m_c` reads r6 / r9 the same way) (C);
- anything else (kind 1, dead calls, sItemBox, gate off): GU's function (return 0).

The table is the build's: the scan's classification as asserted words (each return address with its instruction
and, for shared sites, the register), so a different main refuses to build.

Cost: every one of the 202 calls now runs the trampoline, the item box's 4600-slot loops and the equipment box's
4000-entry loops included (both recompute the size on every pass, C). Native and JIT are fine; MHGU Recomp runs the
module's code in its interpreter (S, notes on issue 30): measure the box screens and the sort with
`MHGU_INTERP_STATS=1` in phase 1. Patching the immediates instead (as the Item Box does) cannot be gated: the Switch
needs GU's size at run time.

## GU's save of the box

- Pack 0x3e0ea4 -> 0x3e75f8 -> saver 0x14b1c4(box, stream): 2000 x (2, 2, 2, 6, 24 B raw: 0x3df378) from each
  entry's +4, then the Palico box 1000 x the same, My Sets 5440 B raw, Palico sets 1632 B raw (C). File offsets
  0x62EE / 0x17C2E / 0x208CE / 0x21E0E (notes/mod-save-format.md, MHGU_Editor docs/11-save-map.md).
- Parse 0x3e0db8 -> 0x3e77b0 -> loader 0x14b0b0(box, stream), its only caller (C): the same fields read raw
  (0x3df2a8) into each entry, then 0xddd48(entry) per entry (C). GU's loader reads 2000 and leaves A[2000..] as they
  were (the last character's) (C).
- 44 B <-> 36 B: the entry's +4..+0x27 are the file's 36 B, field by field; +0 (vtable) and +0x28 (pointer) are never
  saved (C).
- Hook points, as the Item Box's (module/itembox.c): the loader's entry 0x14b0b0 (clear A[2000..3999] with GU's
  clear 0xdac14, lay the mod file's entries field by field into +4 and run 0xddd48 on each: never a raw 44-B copy,
  the vtable and +0x28 are live); the new-character init 0x141600 entry (one caller 0x5217d0: A[2000..] cleared, the
  live box claimed); pack (existing save_pack hook): the live box's A[2000..3999] snapshotted for the slot packed
  when the live box is that slot's character (savefile.c's `s_box_owner` already decides exactly this). All three
  sites: displaceable, no plugin range, no branch into +4 (C).

## Box indexes elsewhere

| Where | Width | What | Effect of 4000 |
|---|---|---|---|
| Worn gear, sPlayer +0x84 (7 x u16; file 0x23B39) | u16, 0xffff none | read by sPlayer's loader 0x2755f0 (from 0x3e77b0): `0x143894(box, 0, index)` then **0xdadf0(dst, result) with no null check** (C) | fits; vanilla GU meeting an index >= its size crashes there (S): the split must never leave one in GU's slot |
| sPlayer +0x94 (7 x 44 B) | copies | the worn entries (C) | none |
| My Sets (memory +0x3e04c, file 0x208CE), record +0x2a | u16, 0xffff none | read through 0x143894 (C for the field, S for the path) | fits; split to none past 1999 |
| Palico sets, Palico gear indexes | u16 | the Palico box (kind 1) | none |
| Slot header copies (file 0x10C + 44k), the own Guild Card snapshot (7 x 44 B), Hunters for Hire (card copies, 7 x 44 B), the Melding Pot orders (3 x 36-B talismans) | copies | no index (notes/mod-save-format.md, docs/11-save-map.md) | none |
| D, E, the cursor (0x553a74: u8 cols / rows, u16 page and total, Item Box note) | u32 / u16 | 40 pages of 100 | fits (C for the widths) |
| 11-bit fields in the box's users | - | the only `ubfx #.., #11` hits (0x6eb958, 0x700d74, 0x73fca8) read entry +0 bits 5..15 (level and look level), not an index (C) | none |
| Multiplayer | ? | not traced. A partner cannot resolve another player's box index, so equipment travels as copies (S by design); whether an index rides along unread is not known (G) | an index > 1999 in a packet would reach a Switch / vanilla partner only if one is sent |

## The platform gate

- GU imports (strings in main): CreateFile, DeleteFile, RenameFile, Get/SetFileSize, GetEntryType, the directory
  calls, Open / Read / Write / Flush / CloseFile, MountSaveData, **CommitSaveData**, EnsureSaveData, Unmount; no
  free-space query (C). Stubs: savefile.c's FN list (C) plus CommitSaveData = 0x13f0db4 (S: called with "savedata"
  only after GU's write, 0x877ea4, and from the other writers 0x878070 / 0x878414 / 0x878f64 / 0x8790a4; the read
  0x8778cc never calls it), Unmount = 0x13f0da8 (S: 0x877ff8 at the end of the write, 0x877ba4 of the read).
- Probe: at savefile.c's read hook (0x877b60, still mounted, before any character is parsed), CreateFile("savedata:\
  <probe>", 1 MiB) then DeleteFile, never committed. A Switch save has about 160 KiB free (10 MiB save, GU's two files
  10,318,200 B: NEWSAVE A2, measured), less the mod's files: CreateFile must refuse (S); the result expected there is
  fs module 2 in the UsableSpaceNotEnough range (2002-0030..0045; G: not seen on hardware; GU's own commit path tests
  description 31 at 0x877ed8, C). Emulators store the save in a host folder without the size limit: the create
  succeeds (S for Ryujinx / Eden / Recomp, not checked on each). The gate must be known before the first character
  parse and kept for the session.
- Commit: the planned own commit after GU's fits the flow (S): GU commits at 0x877ea4 and unmounts at 0x877ff8 when
  its mount count [r4 + 0xf1c] drops to 0; a hook between them (e.g. 0x877fe0, displaceable) can write the file and
  call 0x13f0db4 while still mounted. But see "Risks": a second commit opens a window that can lose pieces; with the
  gate on (no enforced journal) the file can go into GU's own commit, as the 32-KiB mod file does today.

## Design as verified

1. Size: one entry hook at 0x525878, by return address: kind 0 -> `5 + 2p + f`, shared -> by the multiplier
   register (200 / 100), else GU's value; gate off -> GU's value everywhere. (Corrected: the Palico box shares the
   formula and 27 calls.)
2. Memory: the relayout above on every platform (C, F, E to a new tail, B after A, D grown in place), ctor / dtor /
   resets / sort bounds to 4000, the object 0x73814. Entries past the size stay empty with the gate off (S: every
   writer searches within the size).
3. Gate: the probe as planned.
4. Storage: a per-character file of 2000 x 36 B (72,000 B + header), GU's field order, linked to the mod file's link
   ID and generation; never overwritten when the gate is off or the file was unreadable this session.
5. Uninstall: worn gear and My Sets past 1999 get the added-weapon fallback in the split (a vanilla empty entry, else
   none / the starter weapon; My Sets: none). Required, not optional: vanilla GU's player loader dereferences the
   worn index unchecked.

## Counts

- Hooks: 4 new (0x525878 size; 0x14b0b0 loader; 0x141600 new character; the file write, at GU's write 0x877c58 if in
  GU's commit, else after the commit, e.g. 0x877fe0), plus the probe in the existing read hook and the snapshot in
  the existing pack hook; maybe 0x140b38 (static block).
- Patch words (S, before the encoding check): about 147 offset sites (B 69, C 29, F 36, E 13), mostly two words,
  so about 290; about 35 for the bounds, the ctor / dtor counts and the save-area strip; 6 for the size. About 330
  words (the Item Box: 142).
- Menus with direct array access to repoint: 0x5b6c78, 0x5b7088, 0x5b7744, 0x5b91e0, 0x660c80, 0x6620bc, 0x663bac,
  0x6e0c44, 0x708258, 0x723ea0 (C / F only); no fixed 2000 buffer in a menu (C for the shapes scanned).
- Tables: 89 return addresses (62 + 27 with a register).

## Risks

1. The heap (+212,000 B) (G). The largest unknown; a boot crash if it does not fit.
2. Offsets the scans cannot see: a pointer into C / D / F / E kept by a menu object, an offset held in a literal
   pool, computed by a multiply, or an `ldrh` / `strh` split (G). A missed site reads stale data or writes into the
   wrong array.
3. Interpreter cost of a hook on every size computation, the item box's included (S).
4. A second commit: between GU's commit and the file's, a piece moved from an index < 2000 to >= 2000 exists in
   neither committed file (lost if the game stops then). With the file in GU's commit (gate on only) the window does
   not exist on a host-folder save; Recomp's commit semantics are not known (G).
5. Third-party plugins reading sEquipBox past A at GU's offsets (the Palico box, My Sets via B / C / F) (G); a
   relayout breaks them, unlike the Item Box (whose readers only indexed the box).
6. The probe's result on hardware (G) and on each emulator (S).
7. Multiplayer with a box index > 1999 (G, not traced).

## Open items

- Phase 1 first: the heap's room (or the static block decision), then the encodings of every new offset.
- The sites marked "(S)" in the bounds table (0x145798, E's functions, 0x149658): confirm per hunter entry.
- 0x141d30 / 0x141df0 (callers 0x681f50): what reset they are (G).
- Multiplayer packets: whether any carries a box index.
- sPastEquipBox 0x6a8a10 / the MHX import 0x14b2c8 (from 0x6a96c0): fills the hunter box from an MHX save with its
  own 1000 / 300 constants; bounded by its own counts, untouched by the design (S).
- The installer's reader (installer/vendor/mhgu-save, tools/modsave.py) needs the new file too.

## Go / no-go

Go, with the corrections: the size hook must tell the two boxes apart (return-address table plus the multiplier
register at the 27 shared calls), and the memory growth is a relayout of five regions (about 330 words), not one
array. The one condition before building: the heap must hold +212,000 B, or the object moves to a module block.
