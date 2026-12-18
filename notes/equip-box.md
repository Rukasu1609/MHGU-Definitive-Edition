# The Equipment Box: GU's code and a 4000-entry box

Goal (the maintainer's): twice GU's entries on PC and emulators (MHGU Recomp, Ryujinx, Eden), 2000 + 400 per box
upgrade or story flag (4000 at most; GU: 1000 + 200 per step = 2000). A real Switch keeps GU's 2000 (about 160 KiB
free in its save for everything the mod writes). GU's save keeps exactly its 2000 entries; entries 2000..3999 go to
a mod file per character. This note is the static inventory (phase 0), the design checked against it, the counts,
the risks and the open items. Built so far: the heap lines and the gate probe (phase 1a), the save format and its
three implementations, no hook yet (phase 1, "Phase 1: the save format").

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
- The class allocator draws from the 500 MiB "Resource" MtScalableAllocator, shared with every resource (S
  statically, the phase 1a boot line confirms it: "The heap" below). The object is 261,108 B.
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

**Heap**: +212,000 B from the class allocator, where the Item Box grew by 18 KB; a failed allocation at boot is
fatal. The heap and what phase 1a logs about it: "The heap" below. The fallback is the module's own static block (a
hook at 0x140b38, the boot alloc: GU never frees the singleton before the game ends, S) at the cost of 462 KiB of
module BSS (the module's own memory limit on Switch not known, G).

## The heap (phase 1a)

- **Which heap** (S statically; the boot line names it, C once logged): a class's allocator is the 6-bit index at
  DTI +0x18 bits 23..28, looked up in the table [0x18a62e8] (GOT 0x183944c) by 0x7aa47c (C). The DTI ctor 0x7aedcc
  writes 0 there (sEquipBox's call 0x14b7b4: parent cSystem, size 0x3fbf4, C); then the boot's list 0x15004c (273
  calls `0x7aa394(map, class name, index)`) and the walk 0x7aa498 / 0x7aa588 give every DTI the index of its own
  entry or else of its nearest listed ancestor (C). sEquipBox has no entry, cSystem has 14 (C). The table: 0x151ccc
  creates seven MtScalableAllocators (index, name, size: 15 Unit 120 MiB, 16 Area 1 MiB, 3 Array/String 16 MiB,
  4 Collision 4 MiB, 18 Physics 14 MiB, 13 Resource 500 MiB, 17 Sound 20 MiB) and points 14 at 13, as it does 1, 11,
  19, 29 (cResource), 30, 31, 34 and 35 (0x1520ac..0x1520d0) (C). So sEquipBox, the other cSystem singletons and
  every resource share the 500 MiB "Resource" heap: its peak is a quest's resource load, not the boot (S).
- **The heap's structure** (C unless marked): MtScalableAllocator, vtable 0x177e9d4 (ctor 0x152134), one region
  [+0x58, +0x5c) set up by 0x7bbce0 (total at +0xc, units of 16 B). The allocation 0x7bc00c (vtable +0x24; +0x1c and
  +0x20 forward to it) picks one of up to 8 managers (+0x80 + 0x80k, count at +0x498, each with its own mutex) by a
  hash of the size, then tries every other one, and returns 0 when none has room (no abort in the allocator; GU's
  boot would then construct sEquipBox at 0). Free blocks sit in lists sorted by size, the tail the largest (insert
  0x7bd288): {head, tail, count, free units} at +0x70 (the region's) and at +0x50 of each manager; a block's size is
  its header +0x20 >> 1, in 16-B units. Free bytes = the units of all those lists (S: no other free store seen).
- **The heap's own counters**: MtAllocator's properties (0x7aa8dc / 0x7aab08) name +4 mUsedSize, +8 mMaxUsedSize,
  +0xc mTotalSize, +0x30 the name; "Avail" = total - used (0x7aae1c) (C). MtScalableAllocator's code stores only +0xc
  (S: no store to +4 / +8 found in 0x7bbaf8..0x7bd900): no peak kept, so the low-water mark needs a hook on every
  allocation (TEST_HEAP_LOG). The boot line prints both counters: 0 / 0 confirms it. Wrong (C, playtest below): the
  counters are kept (boot: used 64,067,600, peak 64,067,600; later peak 145,374,432), so the peak is GU's own.
- **What is logged** (module/equipbox.c):
  - Boot, hook `equip_box_boot` at 0x3d9284 (phase 1a; since phase 2 at 0x3d9280 with the object's own line, "Built")
    (the `str r0, [r4, #0x64]` after sEquipBox's ctor in sFestaMain's ctor,
    r0 = the object; always on): GU's own allocation call (vtable +0x20, the DTI's id) asks for 0x73814 B, the
    object at 4000 entries, next to everything GU holds then, and frees it at once:
    `mhgu-de: heap: boot: sEquipBox at <p> (261108 B) from allocator <i> (<heap>, vtable <vt>); a 473108-B block (the
    object at 4000 entries) fits next to it` (or `does NOT fit`), then
    `mhgu-de: heap: boot: "<name>" total <t> B, free <f> B in <n> blocks, largest <l> B (its own counters: used <u>,
    peak <m>)`. A heap that is no MtScalableAllocator gets a line without free bytes.
  - Character load (savefile.c save_parsed_c, after itembox_loaded): the same heap line with `character loaded`.
  - TEST_HEAP_LOG (test switch, install.sh): hook `heap_alloc` at 0x7bc00c samples the heap's free bytes before each
    of its allocations: `mhgu-de: heap: TEST_HEAP_LOG new low-water <f> B free (largest <l> B)` once per 4 MiB of
    new depth, and `... low-water so far <f> B free (largest then <l> B)` after each heap line. 0x7bc1ec (vtable
    +0x44, an allocation in a given manager) is not sampled (S: a few low points may be missed).
- **Decision rule** (the maintainer's): grow in GU's heap when (1) the boot line says `fits next to it` (C for that
  platform at boot: the real growth needs a 473,108-B block where GU allocates 261,108 B, the trial asks for the
  bigger block with the smaller one still held), and (2) the lowest free figure the run shows (the TEST_HEAP_LOG
  low-water, else the character-load line) stays above 212,000 B by a margin; 4 MiB (20 x the growth) is a
  suggestion, not a measured need (G). Else the object moves to module memory. A run with one quest on a large map
  before closing makes the low-water represent a quest's resource peak; start, load a character and close shows the
  town's. The relayout applies on every platform, so a Switch's room counts too: the same code builds the same
  heaps (S), which only a hardware log would confirm.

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
| Multiplayer | none sent | every game-data packet traced ("Multiplayer" below): worn gear travels as the 36-B records of the 7 copies, the Guild Card as its 6328-B card with 44-B copies, My Sets not at all (C per packet, S overall) | none: no box index > 1999 reaches a vanilla or Switch partner |

## Multiplayer

GU's game data goes through nFestaNetwork's RPC classes, each serialized by its property list: the generic writer
0x1e4d14 / reader 0x1e4f84 (vtable +0x18 / +0x1c of each class) call the class's createProperty (vtable +0x10) and
walk the list it builds (C for the walk; S that nothing outside the list is written). Every class's createProperty
was read (`net*` classes by DTI, their property names):

- **netPlData** (1472 B; the hunter's data in the lobby and the quest): its set 0x2025a8 copies the hunter's
  equipment struct (0x26e600 -> 0xe175c, the 7 entries and the 7 u16 box indexes at sub-struct +4, sPlayer +0x84)
  into the packet object, but its properties (0x201de8, parent 0x201498) are the character's look, names, food
  skills, per worn entry k = 0..6 the record fields +4..+0x24 (`pEquipData.mBasic`, `mEquipNoBase`,
  `mEquipNoCoordinate`, `mDeco[i]`, `mParam.mSyncParam.data[i]`), total attack and defence: no index (C).
- **netGuildCardData** (6352 B): no properties (0x221f34 is `bx lr`); its own writers 0x2221fc / 0x222280 copy 0x18b8
  = 6328 B, the card (C), whose equipment is 7 x 44-B entries at card +0x54 filled field by field by the builder
  0x1623b4 through 0xdf814 (C); no index in the card layout (MHGU_Editor docs/11-save-map.md, "Card layout").
- **netOtData, netNyanData, netUGCData**: Palico and Prowler gear records (the Palico box, kind 1); the UGC receiver
  0x21fae8 puts the received entries into a local struct with box index 0xffff (0x26e964, C).
- **netQuestArenaEquip**: `mEquipIdx` is one byte at +9 (C): the Arena's preset gear, no box index.
- Every other class: positions, actions, monster sync, items, chat, room data (`roomSettingInfoBin`, `ugcId`); no
  equipment or set field (C for the names). netPlActionLobbyGuestFirst registers none of its own (C).
- Not read: the nNetwork system RPCs (RpcNetSystem_*: session plumbing) and the session's search attributes (S: no
  game data).

Of the 123 calls of the index getter 0xe100c, none is in the network or Guild Card code (C). Verdict: no box index
travels; an index > 1999 cannot reach a vanilla or Switch partner (S overall, C per packet above). A partner sees
the copies only, as today.

## The platform gate

- GU imports (strings in main): CreateFile, DeleteFile, RenameFile, Get/SetFileSize, GetEntryType, the directory
  calls, Open / Read / Write / Flush / CloseFile, MountSaveData, **CommitSaveData**, EnsureSaveData, Unmount; no
  free-space query (C). Stubs: savefile.c's FN list (C) plus CommitSaveData = 0x13f0db4 (S: called with "savedata"
  only after GU's write, 0x877ea4, and from the other writers 0x878070 / 0x878414 / 0x878f64 / 0x8790a4; the read
  0x8778cc never calls it), Unmount = 0x13f0da8 (S: 0x877ff8 at the end of the write, 0x877ba4 of the read).
- Probe (built, phase 1a): savefile.c's read hook (0x877b60, still mounted, before any character is parsed), once
  per session at its first call: DeleteFile("savedata:\mhgu_de_gate") (a probe a crash left behind), CreateFile of
  it with 1 MiB, DeleteFile again if it was taken, never committed (GU's read commits nothing). Refused -> 2000
  entries, taken -> 4000, kept for the session (`save_equip_box_entries()`, 0 before the first read; nothing uses it
  yet). Log: `mhgu-de: equip box: a 1 MiB file in savedata taken (create 0, delete 0): 4000 entries this session`
  (`refused (create <result>, ...)`: 2000; `, a leftover probe deleted first` when one was there). A Switch save has about 160 KiB free (10 MiB save, GU's two files
  10,318,200 B: NEWSAVE A2, measured), less the mod's files: CreateFile must refuse (S); the result expected there is
  fs module 2 in the UsableSpaceNotEnough range (2002-0030..0045; G: not seen on hardware; GU's own commit path tests
  description 31 at 0x877ed8, C). Emulators store the save in a host folder without the size limit: the create
  succeeds (S for Ryujinx / Eden / Recomp, not checked on each). The gate must be known before the first character
  parse and kept for the session.
- Commit: GU commits at 0x877ea4 and unmounts at 0x877ff8 when its mount count [r4 + 0xf1c] drops to 0 (S). The
  pair (phase 1) is written and committed (0x13f0db4) before GU's write, at the existing write hook 0x877c58 (savedata
  mounted): its commit never holds GU's file, and a crash between the two commits leaves a file no GU save names
  (notes/mod-save-format.md, the crash table).

## Design as verified

1. Size: one entry hook at 0x525878, by return address: kind 0 -> `5 + 2p + f`, shared -> by the multiplier
   register (200 / 100), else GU's value; gate off -> GU's value everywhere. (Corrected: the Palico box shares the
   formula and 27 calls.)
2. Memory: the relayout above on every platform (C, F, E to a new tail, B after A, D grown in place), ctor / dtor /
   resets / sort bounds to 4000, the object 0x73814. Entries past the size stay empty with the gate off (S: every
   writer searches within the size).
3. Gate: the probe as planned.
4. Storage: two alternating files per character (the equipment pair, phase 1, notes/mod-save-format.md "The
   equipment pair"): entries 2000.. in GU's field order, named by GU's slot through the link record's spare bytes;
   never read, written or deleted with the gate off, never overwritten when it may be the one this session could not
   read.
5. Uninstall: no index past 1999 in GU's slot. Worn armor / talisman none, the worn weapon the added-weapon fallback
   (else none, which the loader takes as an empty entry), My Sets none; the originals in the pair file, not the main
   file. Required, not optional: vanilla GU's player loader copies from a null entry for an index past its box (C,
   0x2755f0 / 0x143894).

## Phase 1: the save format

Built (no hook yet): the equipment pair, notes/mod-save-format.md "The equipment pair" (the files, the link record's
name, the crash table, the uninstall rules, the installer's view):

- tools/modsave.py (the reference): `eq_split` (the pair file, the slot's indexes past 1999 replaced, the link record
  naming the pair), `eq_parse`, `eq_merge`, `eq_pick` (which file a load takes, where the next write goes, the
  leftover and blocked cases), `unpack` / `pack` of a pair file; `set_link` keeps the name; `test` runs the pair.
- module/modsave.c / .h: `ms_eq_split`, `ms_eq_parse`, `ms_eq_merge` (journaled, after the main merge's journal),
  `ms_eq_pick`; `ms_set_link` keeps the name.
- installer/core/src/modsave.rs: `eq_split`, `eq_parse`, `eq_merge`, `eq_pick`, `eq_name`; `set_link` keeps the name;
  mhgu-de-cli `modsave eq-split / eq-merge / eq-pick` for tools/test_modsave.py.
- The main file is unchanged (the existing regression hashes hold); writing the link record now keeps bytes 13..15
  when the slot is linked (always zero before).

Open for the runtime phase:

- The write hook (0x877c58), per marked slot with the gate on: note whether the slot was linked before the pair's
  split (D10's `system_premigration` copy tests "no link and no file", and the pair's split links the slot); the
  pair's split; the write to `to` with `seq` and its commit when changed or leftover (and never when blocked or the
  gate is off); then the main split as today. A character with only a pair has state "full" and no main file: the
  main step's "nothing added, no file" skip keeps it so.
- Memory: entries 2000.. as packed per slot (3 x 72,000 B, as the Item Box's slots 2300.. are kept per slot), or only
  the live character's with "a slot packed while the live box is another's keeps its pair"; the taken file per slot
  for the parse (up to 3 x 82,890 B) or read later. Module BSS beside the static block option ("Growing to 4000").
- The read hook: both pair files of each slot read and picked after GU's read of `system` / `system_backup`.
- The parse: the main merge, then `ms_eq_merge` with its journal right after the main one (one `ms_restore` in
  save_parsed), the entries to the loader hook 0x14b0b0 (A[2000..3999] cleared with 0xdac14, laid field by field,
  0xddd48 each). A restored worn index past 1999 needs the entries laid and the size at 4000 before sPlayer's loader
  0x2755f0 runs (0x143894 returns 0 past the size, C at 0x143904): the order inside 0x3e77b0 is to confirm.
- A blocked slot (a pair file that may be the named one can't be read): nothing merged or written that session;
  whether that character's box also stays at 2000 entries (else what is put past 1999 that session is saved
  nowhere) is a choice for the runtime phase.
- The installer (saves.rs): the view and the writes described in the format note, the backup of both files, and
  `installer_min` raised by the release that ships the 4000-entry box.

## Counts

- Hooks: 3 new (0x525878 size; 0x14b0b0 loader; 0x141600 new character), the pair's write and commit in the existing
  write hook 0x877c58, the probe in the existing read hook and the snapshot in the existing pack hook; maybe 0x140b38
  (static block).
- Patch words (S, before the encoding check): about 147 offset sites (B 69, C 29, F 36, E 13), mostly two words,
  so about 290; about 35 for the bounds, the ctor / dtor counts and the save-area strip; 6 for the size. About 330
  words (the Item Box: 142).
- Menus with direct array access to repoint: 0x5b6c78, 0x5b7088, 0x5b7744, 0x5b91e0, 0x660c80, 0x6620bc, 0x663bac,
  0x6e0c44, 0x708258, 0x723ea0 (C / F only); no fixed 2000 buffer in a menu (C for the shapes scanned).
- Tables: 89 return addresses (62 + 27 with a register).

## Risks

1. The heap (+212,000 B): measured by phase 1a's lines (not run yet); a boot crash if it does not fit.
2. Offsets the scans cannot see: a pointer into C / D / F / E kept by a menu object, an offset held in a literal
   pool, computed by a multiply, or an `ldrh` / `strh` split (G). A missed site reads stale data or writes into the
   wrong array.
3. Interpreter cost of a hook on every size computation, the item box's included (S).
4. A second commit: settled by the order (the pair's commit before GU's, GU's slot naming the pair it was saved with:
   every crash point falls back to a complete save, notes/mod-save-format.md). Assumes each commit is whole or nothing;
   Recomp's and each emulator's commit semantics are not known (G).
5. Third-party plugins reading sEquipBox past A at GU's offsets (the Palico box, My Sets via B / C / F) (G); a
   relayout breaks them, unlike the Item Box (whose readers only indexed the box).
6. The probe's result on hardware (G) and on each emulator (S).
7. Multiplayer with a box index > 1999: none is sent ("Multiplayer", S overall, C per packet).

## Open items

- Phase 1: the maintainer's diagnostic run (the heap lines, "The heap"), then the decision between GU's heap and
  module memory, then the encodings of every new offset.
- The sites marked "(S)" in the bounds table (0x145798, E's functions, 0x149658): confirm per hunter entry.
- 0x141d30 / 0x141df0 (callers 0x681f50): what reset they are (G).
- sPastEquipBox 0x6a8a10 / the MHX import 0x14b2c8 (from 0x6a96c0): fills the hunter box from an MHX save with its
  own 1000 / 300 constants; bounded by its own counts, untouched by the design (S).
- The installer's view of the pair (saves.rs): built, "Built (phase 3: the installer)".

## Go / no-go

Go, with the corrections: the size hook must tell the two boxes apart (return-address table plus the multiplier
register at the 27 shared calls), and the memory growth is a relayout of five regions (about 330 words), not one
array. The one condition before building: the heap must hold +212,000 B, or the object moves to a module block.

## Built (phase 2: the runtime)

**Memory** (module/build.py `EQUIP_BOX_PAIRS`, `EQUIP_BOX_BOUNDS`; C for every word, each asserted against GU's): the
object grows in place on every platform, 0x3fbf4 -> 0x73828 B (473,128 B, +212,020), still from GU's heap.

| Region | GU | Built |
|---|---|---|
| A hunter box | +0x1c, 2000 x 44 | +0x1c, 4000 x 44 (to +0x2af9c) |
| B Palico box | +0x157dc | +0x2af9c (to +0x35b7c) |
| D list | +0x35b7c, 2000 x 8 | +0x35b7c, 4000 x 8 (to +0x3d87c) |
| My Sets, Palico sets, tail | +0x3e04c.. +0x3fbf4 | unchanged |
| C sort copies | +0x203bc | +0x3fbf4, 4000 x 44 (to +0x6ab74) |
| F flags | +0x399fc | +0x6ab80, 4000 x 1 (12 B of padding before it: the offset's two adds encode) |
| E index list | +0x3a1cc, 16000 B | +0x6bb28, 32000 B (to the end) |

313 words: 142 two-word sites (B 61, C 23, F 36, E 13; the object size at 0x140b20, 0x3d9270, 0x14b790; the A / C
entry count 0x14134c and the dtors' -88000 counts and A's last entry), each as movw / movt or as two adds as GU has
them (`split_imm`: no site needed a sub), and 29 bounds: 24 x 2000 -> 4000, 4 x 16000 -> 32000 (E's bytes) and
0x1488f4 `cmp r3, #124` -> 249 in E's getter 0x1488e8 (index >> 4 <= 124: a bound the phase 0 scan missed, C). GU's
loader / saver keep 2000 (GU's file); the Palico sort 0x149374 keeps its 2000 (C's and D's first 2000 entries as scratch for the Palico box's 1000, its C base moved, C). The scan's "gap 0x200" at
+0x3de4c was wrong: E is 16000 B to +0x3e04c and the four "gap" hits are My Sets addresses with a negative load
offset (0x142854, 0x146d20, 0x147b90, 0x147e70, C). Phase 1's "(S)" bounds: 0x149658 runs over C / D, both branches: the hunter one indexes A (+0x1c, multiplier 200 at 0x1499a4), the Palico one skips D's 0xffff, which its own clear (0x14966c, now 4000) puts in every entry, so 4000 is right for both (C); 0x145798 is a 2000-count loop with a 44 B stride, which only the hunter box has (S).

**The size** (`EQUIP_SIZE_CALLS`, equipbox.c `equip_size_c`): each of the 71 live calls of 0x525878 for the hunter box
(44 kind 0) or for either box (27 shared, the multiplier register named) is redirected: the call's word becomes the
hook window jump into its own trampoline, which calls GU's function, then `equip_size_c(p, sUserInfo, multiplier)`
(`5 + 2p + f` when the multiplier is 200 and the live character's box has 4000 entries, else p) and returns to the
call + 4. The 18 dead calls and the Palico box's own 39 stay GU's. The gate per character: savefile.c
`save_equip_big()` = the platform gate at 4000 and the live character's pair not blocked.

Measured under unicorn (instructions per call, GU's function included; the window's `add pc` / `b` add 2 to both
modified rows):

| Call | GU | one entry hook at 0x525878 (A) | redirected calls (built) |
|---|---|---|---|
| hunter box size 0x1418e0(box, 0), 4000 entries | 30 | 134 | 64 |
| the same, 2000 entries (gate off) | 30 | 133 | 59 |
| Palico box size 0x1418e0(box, 1) (same call, multiplier 100) | 26 | 122 | 43 |
| sItemBox's slot count 0x198f04 (no box of ours) | 23 | 109 | 23 |

A costs every one of the 202 calls about 100 instructions, sItemBox's 4600-slot loops included (they recompute the
count per slot); the redirect costs nothing to the 131 calls that are not the box's and about 30 to the box's. Same
correctness (both tables are the scan's classification asserted by the build); the redirect needs no
return-address search and no naked wrapper, and it also covers the three shared calls where a hook after the call
cannot go (0x141930, 0x14a068, 0x14a314: a branch lands on the call + 8). Words: 71 window jumps (no other word)
against one hook and an 89-entry table.

**Hooks**: `equip_box_boot` moved to 0x3d9280, before the ctor: 0x140b38 is a tail call into the allocator with no
check, and the ctor 0x14133c (its base ctor 0x887810 first) writes through a 0 at once (C), so a failed allocation is a
boot crash; the hook logs it loudly just before (`could NOT be allocated ... a crash at boot`), else the object's line
and the heap line. `equip_box_load` at 0x14b0b0's entry: entries 2000..3999 cleared with GU's clear 0xdac14, given the
pair's 36 B in GU's loader's fields (2, 2, 2, 6, 24 B at +4; the vtable and +0x28 untouched) or zeros, and GU's
per-entry step 0xddd48 each. The order inside 0x3e77b0 (C): item box 0x19a4ec, 0x19e0ac, sUserInfo 0x51dbb4,
sEquipBox 0x14b0b0 (0x3e7800), 0x3f8de0, 0x1979b0, sPlayer 0x2755f0 (0x3e783c): the size formula is valid and the
entries are laid before sPlayer looks the worn gear up. No new-character hook: 0x141600 clears every hunter entry with
0xdac14 itself in both modes (its bound 0x1417f8 is now 4000), and the live box's claim is the item box's hook
(0x5217d0 calls 0x141600 then 0x198da8, unconditionally, C at 0x5219b4 / 0x5219cc).

**The pair in savefile.c** (gate on only; notes/mod-save-format.md "In the module"):

- Buffers: one block of 681,216 B from sEquipBox's heap (equipbox.c `equipbox_alloc`) at the first read whose probe
  says 4000: the taken file per slot and a spare (4 x 96 KiB), the entries per slot as packed and the parse's entries
  (4 x 72,000). No room: 2000 entries for the session, logged, the pair files untouched.
- Read (0x877b60): both files of each slot into the slot's buffer and the spare, `ms_eq_pick` on the slot as read,
  the taken one kept (`to`, `seq`, leftover). A file that exists but can't be read, or a pick of -2, blocks the slot's
  pair until the game closes.
- Pack: the live box's entries 2000.. (equipbox.c `equipbox_live`) for a slot of the live character (the item box's
  `s_box_owner` rule), else the slot's taken file's entries when its link is the slot's, else none.
- Write (0x877c58), for every marked slot first: the link before anything (D10's test, `linked_before`); the pair's
  split; the file not taken written (created once at 96 KiB) and committed alone (CommitSaveData 0x13f0db4, its PLT
  slot's import resolved, C) when its content (bytes 24..) differs from the taken file's or it is a leftover; the slot
  then gets the replacements and names the file holding its entries (the taken one when nothing was written or the
  write failed). Nothing past 1999 and no pair: nothing. Then the main files as before, so they stay in GU's commit.
- Parse: the main merge, then `ms_eq_merge` with its journal after the main one (one `ms_restore` at 0x3e0e64); its
  entries go to the loader hook (`save_parsed_eq`). A refused merge blocks the slot's pair.
- Blocked slot: neither merged nor written, the character's box at 2000 entries (`save_equip_big`), so nothing put past
  1999 that session is lost unsaved.

**Switches** (install.sh): `TEST_EQUIP_FILL` (each character load: every empty entry below the size gets a copy of the
box's first piece, GU's per-entry step run; the log counts those past 1999), `TEST_EQUIP_GATE_OFF` (no probe, 2000
entries: the Switch path on a PC).

**Log lines**: `equip box: entries 2000..3999 cleared, <n> laid from the pair (last <i>)` at each load; `equip box:
<size> entries (<pages> pages), <h> held, <p> past 1999, <b> past the size` after each parse; `save: slot <k>:
equipment pair read / merged / ... written and committed / NOT written / blocked`; the heap lines as before.

**Tests**: tools/test_equipbox.py (GU's ctor, dtor, both sizes for every upgrade / flag, the entry getter at the
edges, E's getter, the loader with the hook, the new-character clear: GU at 2000 against the models, then the
patched words with the trampolines and equipbox.c compiled, gate on and off); tools/test_savefile.py's pair scenarios
(the round trip with a worn index past 1999, the alternation, the unchanged save, a stop between the pair's commit and
GU's write, a slot packed under another character's box, a blocked pair, the gate off, no heap, D10 with a pair). Not
run by a test: the box screens (sort, filters, the menus' C / F reads): GU's sort needs the equipment data managers.

**Not built** in this phase: the installer's view and writes ("Built (phase 3: the installer)").

**Playtest risks**: (1) an offset site the scans could not see (a menu reading C / D / F through a pointer it kept, or
an offset computed by a multiply); (2) the heap at boot (now the real 473,128 B allocation; the boot line says it);
(3) a brand-new save: GU's first read finds no file, the probe still runs at that read (the hook runs at 0x8778cc's
common exit), so a first session gets 4000 entries only if that read reaches the hook (S); (4) Recomp's interpreter
cost of the box's size calls (about 30 instructions per call in the module); (5) third-party plugins reading sEquipBox
past A at GU's offsets.

## Playtest (2026-12-05, MHGU PC Recomp 0.21.4, TEST_HEAP_LOG + TEST_EQUIP_FILL)

The first start failed: Recomp refused the module ("no room for exefs/subsdk1 (0x2af000 bytes) in the code region",
exit 23). Its loader keeps room for GU's subsdk0 (0x5ce000) after main, so subsdk1 starts at 0x2d55000 and must end
by 0x3000000: 0x2ab000 B. The build before this work was 0x2a9000; this work added about 25 KiB. Fixed by moving
`em089_tar_dmg` to 0x2f1c64 (its hook entry shared gear_w02_msg's slot in the hook window, which took a second
256 KiB window): 0x26f000 (C).

Then, with the maintainer's save (two characters):

- Gate: the 1 MiB probe taken, 4000 entries; the pair's 681,216 B from the heap. Boot: the object at 473,128 B.
- Box: 40 pages of 40 (all upgrades), 4000 held after the fill (3354 copies, 2000 past 1999); page 40 drawn right.
- A weapon worn from entry 3972, then saves: the pair alternated _eq0 / _eq1 / _eq0 (sequences 1, 2, 3), each
  "written and committed" before GU's write; GU's slot holds entry 0 (a vanilla Great Sword) for the worn weapon and
  the pair's record (0x23b39: 3972) put it back at each load ("1 placed"); the second character got its own pair.
- GU's `system` and `system_backup` after the test (read offline): no worn or My Set index past 1999 in either slot,
  both naming the pair file the read took: what GU without the mod loads is valid.
- Heap: GU's counters peak at 145,374,432 B used of 524,288,000 (about 375 MB free at the deepest); the box takes
  0.9 MB of it. TEST_HEAP_LOG's walk of the free blocks once read 374,656 B free beside a 411 MB largest block, a
  reading that can't be (likely a walk while another thread changed the heap): use GU's counters, not that line.
- Not played: the gate off (tools/test_equipbox.py and test_savefile cover it).

Then a sort (most worn pieces and every My Set past 1999), save, restart: the slot select drew a head, hair and the
weapon only, and stayed there. Its preview reads the slot header's copies of the worn pieces (0x10C + 44 k + 4) from
`system` before any merge, and the split had zeroed the copies of the replaced armor and talisman; Recomp logged
"[equip] a hunter's piece of kind 0 (id 0, look 0) can't be on them ... nor an empty one of its kind: left off" six
times (C). GU's own save of a part not worn holds an empty piece of the part's kind (type code k, the rest zero: the
loader 0x2756cc, and vanilla GU's save in the round trip below). The copies patched that way by hand, the restart
loaded (C). The pair split then wrote that empty piece (4fc5a0e); it now leaves the armor and talisman copies as they
are (GU's own pieces: the slot select shows the real armor with the mod, and without it the armor that comes back with
the mod), and the main split gives an added armor or talisman piece's copy that empty piece instead of zero (the same
stall for a hunter saved wearing added armor).

Uninstall round trip (the mod folder moved out of `mods`, then back):

- Vanilla: the character loaded with no armor and a weapon below 2000, 20 pages; its save kept the link record and
  the pair's name (sequence 5), header copies (1, 0) .. (6, 0).
- The mod back: "careful" merge, the pair's 73 records placed (6 header copies kept as GU had them), the pieces past
  1999 worn again, 40 pages. Its save: the pair to _eq1 (sequence 6) committed before GU's write, GU's slot with no
  index past 1999 and the header copies as empty pieces of their kinds; the next read places all 82 records (C).
- After these changes, the maintainer's own saves (Recomp and Ryujinx): the probe taken on both (4000 entries), on
  Recomp three pieces moved past 1999, saved, the restart's slot select and load right, the pair merged (9 placed);
  no "[equip]" line (C).

## Built (phase 3: the installer)

installer/core/src/saves.rs (notes/mod-save-format.md "The installer's view", notes/installer.md "Saves"):

- The view (`open_view`): after the mod file, both pair files beside the opened file, `ms::eq_pick` on GU's slot as
  on disk, the taken file merged (`ms::eq_merge`) and its entries 2000..3999 kept per character (`SlotView.eq`). A
  file that can't be read, or a blocked pick, blocks the save (the damaged mod file's message).
- Every loop over the box runs over 4000 entries (`box_len`, `entry`, `set_entry`): the steps (`apply_step`), the
  cleaning (`clean_character`: the worn gear, the worn weapon's swap, My Sets, deletions) and the removal counts
  (`holds`).
- The write (`apply`): savefile.c `eq_write`'s rule before the main split: the file to `to` with `seq` when its
  content changed or `to` is a leftover, else the slot names the taken file; padded to `EQ_FILE_SIZE`, into every
  copy's folder before the mod file and GU's (`write_save`, put back as before when GU's write fails).
- Backups: both pair files of each slot (`snapshot_mod_files`).
- Switch saves: the installer reaches them only as an SD card's JKSV / Checkpoint backups (`Found.backup_tool`); those
  get no pair (the gate off): `need` and `holds` take the `Found` for that. The new backup folder carries the
  original's pair files unchanged.
- Tests (saves.rs): the view and a write to the file not taken, the cleaning past 1999 and the backup of both files,
  a blocked pair, a Switch backup without a pair, no pair file for a character with nothing past 1999.
- For the release that ships the box: `INSTALLER_MIN` (tools/release.py) set to its version.

## MHGU Recomp cost (2026-12-08)

Risk 3, measured with `MHGU_INTERP_STATS=1 MHGU_SLEEP_LIMITER_LOG=1` on the maintainer's save (4000 entries, see
notes/item-box.md for the smithy run): 0x142a38 (empty entries) ran ~252000 instructions a call (4000 entries, the
size trampoline on each), 18..38 calls a second in the smithy (C). `equip_box_empty` and `equip_box_first_empty`
(0x142938) replace the two scans with the size read once (equipbox.c); after them 0x142a38 costs ~18000 a call (C).
Still GU's, interpreted:
- 0x142de4 (count of an item's copies, through each gear's methods): ~270000 a call, 19..33 calls a second on the
  Equipment Box screen, no frames lost there (C).
- The Melding Pot's list builder 0x6e0c44 (uUIAlchemy vt10's, interpreted by its C-array words) and the sort
  0x142268 it calls: ~450000 + ~145000 instructions a call at 24 calls a second while scrolling, 563 frames per 5 s
  against ~600 (C). Its loop over the box does nothing for an entry whose type is not 6 but fetch it:
  `alchemy_skip` (equipbox.c, a hook at the loop's head 0x6e0fac) moves on to the next type-6 entry. After it:
  ~230000 a call, 595..597 frames, the same list (C). The sort stays GU's (one per call).

## 200 sets (#91)

My Sets go from 40 to 200 (25 pages of 8) where the equipment pair is kept (the platform gate on, the pair not
blocked); a Switch keeps 40: three characters' sets 40..199 (21,760 B each) do not fit the room its save has left.
C unless marked.

- **Layout.** A set is 136 B (+0 name, 42 B, the default message 148 through 0x55bc4c; +0x2a 7 x u16 box
  index, 0xffff none; +0x38 7 x 3 x u16 decoration copies; +0x64..+0x87 per-piece bytes). The 40 sets at +0x3e04c grow
  in place to 200 (+0x44a8c); the Palico sets (24 x 68), the tail words (+0x3fbec: the object 0x140d60 takes, +0x3fbf0:
  a count rounded to 100 by 0x149a60) and every region of the 4000-entry box after them (C, F, E) move up by
  `MYSET_SHIFT` 0x5654: the growth 0x5500 rounded up to the first value every add + add site encodes (0x44a8c and the
  like have no two-add split). The object: 0x73828 -> 0x78e7c B. Palico sets +0x44be0, tail +0x45240 / +0x45244, C
  +0x45248, F +0x701d4, E +0x7117c.
- **Sites** (module/build.py): the 75 table values past GU's end shift; 63 Palico-set and tail pairs (41 movw / movt, 22
  add + add, every one of `tools/study/equip_box_scan.py offsets`, each on its function's Palico branch: kind != 0 or a
  #23 / #24 bound; none an add + load, so no 8-bit offset limit); 29 bounds: 13 `cmp #39` -> 199, 7 `#40` -> 200, the
  sort's remap scratch (14 B a set: 560 -> 2800, 0x142560 / 0x14256c / 0x1427c4 / 0x142864), the two loops over every
  set by 136 B (0x141c84 new character, 0x143e6c the index swap: `cmp #5440; bne` -> `cmp #0x6a00; blo`, 27200 does
  not encode and each loop adds before it compares) and the ctor's clear of the sets (0x141438, 0x1ba0 -> 0x71f4).
  Kept: GU's loader / saver (5440 B: sets 0..39, GU's file), the MHX import (0x14b46c: 40 MHX sets), every Palico
  bound. "No set" is 0xff (0x148340, 0x1436c0): all 11 UI callers test `cmp #255`, 199 is below.
- **Nothing outside sEquipBox builds a set offset** (scan of the whole binary for 0x3c000..0x40000 immediates and
  literal pools); the rest of the game reaches sets through its methods: the save-area strip 0x3e8254 -> 0x143390 ->
  0x1436c0, the Melding Pot 0x6ddf38 -> 0x1436c0, sell / delete 0x70301c -> 0x147b80. Multiplayer, the Guild Card and
  the slot select carry no set.
- **The list.** 0x714be4 sets the hunter set list's cursor with 0x553a74(cursor, 40, 1 column, 8 rows), the 40 at
  0x714c38; 0x553a74 computes the pages (sdiv 0x553a98), a set's index is page x 8 + row (u16). The hook after it
  (`myset_count`, 0x714c3c) makes it 200 where save_equip_big() holds, else 40. The `moveq #39 / movne #40` pairs
  of 0x726408, 0x726f5c, 0x727744, 0x728014 are no count: an argument of 0x718a0c (stored at +0x364, handed to 0x65e794,
  S: the button guide), 39 when the set holds gear.
- **The save.** Sets 40..199 are in the equipment pair (notes/mod-save-format.md, version 2) in this layout. The loader
  hook (0x14b0b0) lays the stored ones and resets the rest with GU's 0x147250 (bound 199); the pack takes the live
  ones (equipbox_live). Their indexes may be past 1999: they never enter GU's slot.
- **MHGU Recomp.** 21 more sEquipBox functions run interpreted (~513 -> ~534 of 1024, S). 0x148340 ("which set holds
  entry i", 7 compares a set, now 200 sets) runs once per entry in the box list 0x5b7744 and the Melding Pot's
  builders: measure it with MHGU_INTERP_STATS (G: it may need a C replacement, the last matching set, 0xff none).
- **Open (test).** The page indicator at 25 pages; load / register / rename / delete / swap past set 40; the box sort,
  the Melding Pot and sell / delete with gear in those sets; default names past set 40 after a load; the pair round
  trip and an old 96 KiB pair file re-created; TEST_EQUIP_GATE_OFF: 40 sets.
