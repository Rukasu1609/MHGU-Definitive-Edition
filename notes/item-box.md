# The Item Box: GU's code and what a 4600-slot, 999-stack box needs (phase 0)

Goal (the maintainer's): stacks of 999 instead of 99; twice GU's slots, 2000 + 600 per box upgrade + 400 per flag
(4600 at most; GU: 1000 + 300 + 200 = 2300); GU's save keeps a vanilla box (slots 0..2299, counts <= 99, added IDs
emptied as today), the rest goes to the mod's file. This note is the static inventory and the design it leads to.

GU = MHGU 1.4 main offsets. C = read in code, S = strong inference, G = guess. Scans: `tools/study/item_box_scan.py`
(callers of every method, the box-size formula, sizes and offsets, the caps in the methods; its docstring names what
it cannot see).

## The object: sItemBox

- Singleton at `[0x1858438]` (GOT 0x183a81c; 154 functions load it, 371 loads) (C). newInstance 0x198bb0 (in the dti
  record that follows the vtable): `alloc(0x72e4, align 16)` (0x198bd4), base ctor 0x887810, vtable 0x173f5b4, sets
  the global, clears +0x1a..+0x59f2 (0x59d8 bytes) and +0x62f0..+0x72e4 (0xff4) (C). The dti record's class size is a
  second `movw r3, #0x72e4` at 0x19b478 (C). Dtor 0x198cc8 / 0x198d24 free [+0x62f0] and clear the global (C).
- Not sItem: the items-obtained bits (`sItem +0x9c`, notes/items-append.md) are in another singleton, sItem
  (newInstance 0x192fdc, `alloc(0x23d8)`, ctor 0x193050) (C).

| Offset | Size | What | Who uses it |
|---|---|---|---|
| +0x1a | 2300 x {u16 id, s16 count} (0x23f0) | the box; slot k at +0x1a + 4k | methods, the save, direct readers below |
| +0x240a | 2300 x 4 | the sort's output, same layout | the sort 0x199ae4 writes, 0x199d6c copies it back to +0x1a, 0x5b8014 draws page 0 of it (C; a sort preview, S) |
| +0x47fa | 2300 x u16 | the sort's scratch (GU's sort sets it to 0xffff) | only the sort (C: no other movw / mov / add / load / store with this offset) |
| +0x59f2 | 2300 x u8 | per-slot flag for the menus (greyed or not: 0x5b8014 passes it to the icon colour 0x560d3c) | set by 0x199e98 (modes below) and 0x19a4dc(box, slot, v); read by 0x5b8014, 0x71693c (x2), 0x71bbe4, 0x71c02c (C) |
| +0x62ee | 2 | padding | - |
| +0x62f0 | 4 | heap copy of the box (0x23f0 bytes) | 0x19aa88 takes it, 0x19aab0 restores it, 0x19aac4 frees it; 0x19a8d8 (trial add) uses it inside (C) |
| +0x62f4 | 24 x 170 | the item loadouts (name 42 B, then 32 x {u16 id, u16 count} at +0x2a) | streamed raw by the saver / loader (0xff0 bytes), loadout methods 0x19a7f8.. (C) |

0x199e98(box, mode, arg) flag modes (C): 0 all 0, 1 all 1, 2 item record +4 (with arg: only IDs of a list built
from the 0x1938bc records whose +8 or +0xc equals arg), 3 only slot arg, 4 count > 0, 5 the pouch holds the ID
(0x19c58c), 6 slots that could swap with slot arg.

## Methods (the object's API)

Every loop over "the slots" recomputes `1000 + 300 x 0x525878(sUserInfo) + 200 x (bit 21 + bit 22 of sUserInfo
+0x958)` on each pass (0x525878 = popcount of bits 0..2 of sUserInfo +0x3614, sUserInfo = [0x1897f78]) (C).

| Method | Does | Bound | Callers (functions) |
|---|---|---|---|
| 0x198da8(box, mode) | mode != 1: clear +0x1a..+0x47fa (0x47e0, both arrays); mode 1: remove items of rarity byte +0xd >= 3 and sum their value (cap 9999999), mark the rest obtained; then rename the 24 loadouts | formula | 0x5217d0 (sUserInfo: new character) |
| 0x198f04() | the slot count | formula | 17: uUIItemBox (0x7130b0, 0x71475c, 0x7148b0, 0x7178a8, 0x71ae78, 0x71afac, 0x71b08c), uUIItemShop 0x72e294, uUICrossCoin 0x70c7bc, cUIOResultRem 0x6233c4, uUIOtomoArms 0x741efc 0x742020 0x74219c 0x742348 0x742414 0x742e4c 0x7437bc |
| 0x198f44(box, id) | last slot holding id, else 0xffff | 2300 fixed (#0x8fb / #0x8fd, start +0x2406) | 0x18e250 (cMixListBox), 0x54fed0 |
| 0x198f90(box, id) | first slot holding id | 2300 fixed (0x198fa0) | 0x18bc70 (cMixBox) |
| 0x198fe8(box, id) | the slot of id with the smallest count | 2300 fixed (0x198ffc, start +0x2408) | 0x70c344 (uUICave), 0x71b190 |
| 0x199048(box, id) | total count of id | formula | 23 functions (smithy, combine, exchanges, Item Box, shop, result) |
| 0x1990dc(box, id, n, &slot) | add n: room = 99 if an empty slot exists, else sum of (99 - count) of id's stacks, at most 99; n > room -> 5; fills stacks < 99, the rest to the first empty slot; 0 new slot, 1 stacked, 5 no room, 7 id 0 or n 0 | formula, 99 | 29 functions |
| 0x199390(box, id) | that room (0..99) | formula, 99 | 30 functions |
| 0x19945c(box, id, n, &slot, &left) | add min(n, room) through 0x1990dc on the global box; 8 = no room; left = n - added | formula, 99 | 13 functions |
| 0x19956c(box, slot, n) | count -= n, id 0 at 0 | none | cMixBox 0x18bdd0, 0x71693c, 0x71c02c |
| 0x1995b4(box, id, n) | remove n of id across stacks | formula | 9 functions |
| 0x1996d4(box, id) | holds id | formula | sItem 0x194754 (x5) |
| 0x19974c(box, id) | total, 999 at most (999 for items whose record +0x17 is set) | formula, 999 | 13 functions |
| 0x199830(box, id) | room summed over stacks and empty slots, 999 at most; 0 for ID 93 and record +0x17 items | formula, 99, 999 | 21 functions |
| 0x199934(box) | empty slots | formula | 9 functions |
| 0x1999b4(box, id, n) | 1 if n does not fit in id's stacks | formula, 99 | smithy, Melding Pot |
| 0x199a58(box) | sum of counts of IDs with 0x550148(id) == 1 | formula | 0x550110 |
| 0x199ae4(box) | the sort (stacks merged to 99s, ordered) into +0x240a | formula, 99 | 0x5217d0, 0x71693c, 0x71b190, 0x71bbe4 (x2), 0x71c02c, 0x7437bc |
| 0x199d6c(box) | +0x240a -> +0x1a | formula | 0x718cf4, 0x7437bc |
| 0x199e00(box, a, b) | swap two slots | none (a formula call whose result is unused) | 0x71bbe4 |
| 0x199e98 / 0x19a4dc | flags, above | formula / none | 13 functions / 0x742348, 0x7437bc |
| 0x19a4ec / 0x19a55c (box, stream) | load / save, below | 2300 fixed | 0x3e77b0 / 0x3e75f8 |
| 0x19a5d4(box, past) | MHX import: 1400 slots of sPastItemBox (`mItemBox[i]`), 8 loadouts | 1400 | 0x6a96c0 |
| 0x19a8d8(box) | trial add: copy the box (0x23f0), add one of each item of an equipment-box list, restore; 1 = all fit | formula via 0x1990dc | 0x6f5940 (smithy), 0x721a30 |
| 0x19aa88 / 0x19aab0 / 0x19aac4 | copy / restore / free the box copy (0x23f0) | 0x23f0 | sEquipBox 0x140f60 0x146424 0x1474fc, uUIRoomService 0x78ded0 0x78e868 |
| 0x19abe0(box, ..) | apply a loadout: pouch to box (0x19945c), then per item an inline copy of 0x19974c over the box (0x19af2c..0x19afc8, formula + 999), take with 0x1995b4 | formula, 999 | 0x7192f8 |
| 0x19a7f8, 0x19a84c, 0x19aaec, 0x19ab48, 0x19aba8, 0x19abc4, 0x19b110, 0x19b1f4, 0x19b360 | loadouts only (+0x62f4) | - | loadout UI (0x718f44..0x72884c, 0x729008, 0x7290c4), 0x3e9314 |

## Who else touches the box

Direct readers (array indexed outside the methods; all by a slot index < the slot count, as u16) (C):

| Function | Reads |
|---|---|
| cUIOItemBox 0x5b68fc, 0x5b6bc0, 0x5b8014, 0x5b87fc | id / count of the cursor's slot (`page x cols x rows + row x cols + col`, cursor at +0x58: +0x14 col, +0x15 row, +0x16 cols, +0x17 rows, u16 +0x18 page); 0x5b8014 draws the page's 100 icons from +0x1a + 400 x page (or the sorted copy +0x240a, page 0), flags +0x59f2 + 100 x page |
| uUIItemBox area 0x71693c, 0x718ab0, 0x71b190, 0x71c02c | ids by slot; flags (0x71693c, 0x71bbe4, 0x71c02c) |
| uUICave 0x70c344 | the count of the slot 0x198fe8 found (0x70c420) |
| uUIOtomoArms 0x74219c | ids by slot |
| cMixBox vt6 0x18bbec | returns `&box[slot]` (`[global] + 4 x slot + 0x1a`) |
| 0x3e8254 (save area, one caller 0x692940) | empties IDs 2905, 2921, 2922, 2923 in 50 entries (S: the pouch) and in all 2300 slots (fixed loop 0x3e8a10) |
| uUINyanjiro 0x667d34, 0x667e7c (ctors), 0x667f58 (dtor), 0x6684a0, 0x668680, 0x668b8c, 0x668da8, 0x668fb0 (vt9) | the whole box as a 0x23f0 block: two heap copies (+0x2b8, +0x2bc), and box := copy again and again (it restores the box, re-adds its staged items with 0x19945c to measure room, restores again; the dtor writes +0x2b8 back) |

Everything else goes through methods (C: the 154 global loaders were scanned for box-field halfword accesses, the
trailing offsets and calls): Smithy (uUIBlackSmith 0x6f5940..0x70ac34: add, room, room sum, empty count, needs-new-slot,
totals, trial add), Melding Pot (uUIAlchemy), combine (cMixBox, cMixListBox, cUIOMix: find, room, subtract, add),
shop (uUIItemShop: slot count, totals, room sum, flags), trade (uUITradeCenter, cUIOTradeCenterBox), coin / ticket
exchanges (uUICrossCoin, uUICrossTicket), quest rewards and the box-full rest (uUIResult 0x388ee8 0x38a2dc, sResult
0x3c6a88 0x3c6e50, cUIOResultRem 0x6233c4 0x623d50, uUIGuestHunterResult 0x710a64, sQuest 0x3af058 0x3af2cc),
pouch to box (sItemPouch 0x19c2a0), Palico forge (uUIOtomoArms), Meownster results (cMonNyanProcResultBox), Kitchen
(uUIKitchen), NPC requests (sNpcTalk 0x246b1c, 0x2480b8, uLobbyNpc008 0x6d19e8), Hunter's Notes (cUIOHNActivityMemo:
totals), equipment-box trial adds (sEquipBox), room service (uUIRoomService: copy / restore), item helpers near
cMessageCase (0x54fe48..0x550440: wrappers of total, find last, remove, category sum, room + add, room sum). Item
loadout fill / register: the loadout methods; the box only through 0x19abe0.

## Slot count, bounds and caps

**The formula**: all 202 calls of 0x525878 are in sEquipBox (0x140f60..0x14b69c, its own 1000 + 200 x ..) or in
the sItemBox methods (C, `item_box_scan.py formula`); no other code computes the item box's size: the menus call
0x198f04 (C). The sItemBox copies: `add r0, r0, #1000` at 30 sites (0x198e74 .. 0x19afc0, two in the sort), each
with a `mov rX, #300` within 12 instructions of a 0x525878 call (C, `item_box_scan.py caps`) and a 200 in a
register for `smlabb` (S: read at 0x198dd8, 0x19afb8 and a few others, not at all 30).
Immediates: 300 -> 600 (`0xf4b` -> `0xf96`), 200 -> 400 (`0x0c8` -> `0xe19`), 1000 -> 2000 (`0xffa` -> `0xe7d`) all
encode. Of these, only the copies in 0x198da8 (0x198dd8 `e3a080c8`, 0x198e54 `e3a01f4b`, 0x198e74 `e2800ffa`) and
0x19abe0 (0x19af98 `e3a01f4b`, 0x19afb8 `e3a020c8`, 0x19afc0 `e2800ffa`) stay GU code in the design below.

**2300 / 0x8fc that belong to the box** (C): the find methods 0x198f44 / 0x198f90 / 0x198fe8, the loader / saver
loops 0x19a4f8 / 0x19a568, the strip loop 0x3e8a10; as sizes: 0x23f0 (copies: 0x19a8e4 0x19a8f4 0x19aa44
0x19aa90 0x19aa9c 0x19aab4, and 23 words in uUINyanjiro: 0x667dd8 0x667de8 0x667e0c 0x667e18 0x667ef4 0x667f04
0x667f28 0x667f34 0x667fa8 0x6684b4 0x66851c 0x6685d8 0x668654 0x6686e8 0x668a28 0x668c28 0x668c6c 0x668f20
0x668f88 0x6691e4 0x669234 0x66a254 0x66a278, allocations and memcpy sizes), 0x47e0 (0x198e88), 0x59d8 (ctor).
Not the box: 0x8fc / 0x23f0 at 0x249004, 0x5a6cb4, 0xbe1f0c, uPlayerBase 0x27a858 / 0x27c180 (field offsets of other
objects), sPastEquipBox 0x6a8a10 (its own 1000 / 300 constants), 0xbb76a0 / 0xbb2b0c / 0xde8d30.

**Stack caps (99) in the box** (C): 0x1990dc (0x199144, 0x199180/84, 0x199194, 0x1991f4 `cmp #98` = "< 99",
0x19921c `cmp #100`, 0x199224/28), 0x199390 (0x1993ec, 0x199428/2c, 0x199448), 0x19945c (0x1994c0, 0x1994fc/500,
0x199510), 0x199830 (0x1998b4 room `99 - count`, 0x1998c4 empty slot), 0x1999b4 (0x199a30), the sort (0x199c0c,
0x199c20, 0x199c34), the display (0x5b8d18 / 0x5b8d34 show min(count, 99), 0x5b8d5c colour at 99, 0x5b9018 colour at
>= 99). 999 is not an ARM immediate: none of the compares can become 999 in place; the display needs a register
compare (`movw rX, #0x3e7`) or a small hook. Already 999 (totals, keep): 0x1997c0 / 0x1997d4, 0x1998cc / 0x199910,
0x19af6c / 0x19af80, 0x5b8da4.

**Not stack caps** (C unless marked): the save's count width (0x19a520 / 0x19a598: `0x3df1b8(stream, 99)` = 7 bits:
the format, keep); purchase quantities clamped to 99 (uUICrossCoin 0x70d5c8, uUICrossTicket 0x70e210, uUITradeCenter
0x7a64c4 / 0x7a693c, Palico forge 0x742b68 / 0x7442e8, the shop's 100-step buy loop 0x72e860); pouch room `99 -
0x525e38(..)` (uUICrossTicket 0x70e4f4, uUIRoomService 0x78df94.. x20, S: 0x525e38 is a pouch count); chunked adds of
99 (uUIOtomoArms 0x742694, 0x7430d8, 0x743b3c: `0x1990dc(box, id, 99)` while more than 99 are left: still right with
999 stacks); state / message numbers 98 / 99 (0x71b448, 0x71b984), item IDs (0x72fb30, 0x3e8ec8, 0x72b6d8).

**The save** (C): 0x19a55c writes 2300 x (id: `0x3df1b8(stream, 0xbaf)` = 12 bits, count: 7 bits) then the
loadouts raw; 0x19a4ec reads the same. 0x3df1b8(stream, max) = the smallest width whose all-ones value is >= max;
0x3df300(stream, value, width) writes the low `width` bits LSB first: a wider value is cut (999 would be saved as
999 & 127 = 103). The loader stores what it reads, no clamp (counts 100..127 would load as such). Both run from GU's
pack 0x3e0ea4 / parse 0x3e0db8 on the global box (the loaded character), the points module/savefile.c hooks.

## The box screens

- Grid: 10 x 10 slots per page (C: the callers of 0x198f04 set their cursor up with 0x553a74(cursor, 0x198f04(), 10,
  10, 0, 0): uUIItemBox +0x174 at 7 sites, uUIItemShop +0x60, uUICrossCoin +0x88). 0x553a74 stores cols / rows as u8,
  page and page count (`ceil(slots / 100)`) and the total as u16: 46 pages fit (C). GU shows 10..23 pages; the design
  gives 20..46.
- A cell draws an icon and its colour only, no count (C, 0x5b8014). The selected stack's count is drawn by 0x5b8f38
  (element 6: row 2 the count, colour 3 at >= 99; row 3 the total, 999 at most, colour 3 without room) and 0x5b87fc
  (element 11: row 11 min(count, 99), colour 3 at 99; row 12 the total, 999 at most). Numbers go through 0x56fde0:
  `snprintf(buf, 64, format, value)`, the format a system message (table 1, entry 3 / 5 / 0 / 2 by style): no digit
  limit in code (C). The totals already show 3 digits in the same panels, so a 3-digit count should fit (S, not seen).
- Page tabs / page number: not found statically (cUIOItemBox does not read the page count; G: a generic widget of
  the cursor class).

## Conflicts with the mod

- module/items.c item_box_sort (REPLACE 0x199ae4, installed only with appended items): BOX_CAP 2300, stacks of 99,
  writes +0x240a and fills +0x47fa with 0xffff. With the design below it is always installed, takes 4600 / 999, writes
  the sorted copy at its new offset and no longer touches +0x47fa (the new flags).
- module/modsave.c and tools/modsave.py / installer: BOX_N 2300 and 19-bit stacks read from GU's packed slot (counts
  <= 99 there by construction). The added part (slots 2300.., counts > 99) is not in GU's packed bytes at all: it has
  to come from the live object at pack time and go back after the loader. The file is fixed at 32 KiB
  (`FILE_SIZE`): a dense 4600 x 4-byte record is 18,400 bytes, per-stack item records (10 bytes) up to 46,000.
- No existing hook or patch sits in the sItemBox methods besides 0x199ae4, nor in cUIOItemBox, uUINyanjiro or the
  uUIItemBox sites below (C, build.py and module/ sources searched); PLUGIN_CHECKED has nothing in these ranges (C).
  0x6fcebc (WishFinder) is an item-ID bound in the smithy, not the box. Whether third-party plugins read the box
  directly (2300 slots, +0x240a, +0x59f2) is not known (G).

## Design: grow the box in place

The 4600-slot array is exactly the box plus the sorted copy (4600 x 4 = 0x47e0, +0x1a..+0x47fa), and 4600 u8 flags
are exactly the sort scratch (+0x47fa..+0x59f2, 0x11f8) (C, arithmetic). So: the box grows over the sorted copy, the
flags move into the unused scratch, the sorted copy moves to a new tail of a larger object. Every GU or plugin reader
that indexes the box by slot then works for all 4600 slots unchanged, slots 0..2299 stay where they were, and GU's
reset (0x47e0) and ctor (0x59d8) clears already cover the new box and flags.

| Change | Where | Words / hooks |
|---|---|---|
| object 0x72e4 -> 0xbac4 (old size + 0x47e0 for the sorted copy at +0x72e4) | 0x198bd4 `e30712e4` -> `e30b1ac4`, dti size 0x19b478 `e30732e4` -> `e30b3ac4` | 2 words |
| sorted copy +0x240a -> +0x72e4 | 0x5b807c `e302240a` -> `e30722e4` | 1 |
| flags +0x59f2 -> +0x47fa | 0x5b8084 `e30539f2`, 0x71bf8c, 0x71c694 (r3) -> `e30437fa`; 0x716a28, 0x717388 `e30529f2` (r2) -> `e30427fa`; 0x19a4e0 `e30519f2` (r1) -> `e30417fa` | 6 |
| whole-box copies 0x23f0 -> 0x47e0 | 0x19a8d8 x3, 0x19aa88 x2, 0x19aab0, uUINyanjiro x23 | 29 |
| strip loop 2300 -> 4600 | 0x3e8a10 `e30018fc` -> `e30111f8` | 1 |
| formula left in GU code | 0x198da8 and 0x19abe0, 3 each (above) | 6 |
| display 99 -> 999 | 0x5b8d18 / 0x5b8d34, 0x5b8d5c, 0x5b9018 | 2 words + 2 small hooks (or re-sequenced words) |
| REPLACE in C (the formula, 99 / 999 and fixed 2300 bounds) | 0x198f04, 0x198f44, 0x198f90, 0x198fe8, 0x199048, 0x1990dc, 0x199390, 0x19945c, 0x1995b4, 0x1996d4, 0x19974c, 0x199830, 0x199934, 0x1999b4, 0x199a58, 0x199d6c, 0x199e98, 0x199ae4 (the existing hook) | 18 hooks |
| save | 0x19a55c: GU's 2300 with counts min(count, 99), the full box kept for the mod's file; 0x19a4ec: GU's 2300, slots 2300..4599 cleared (else the last character's stay), then the mod's record laid over | 2 hooks |

About 47 patch words and 20 hooks (two display hooks more if they are not done as words). Untouched and right as
they are: 0x19956c, 0x199e00 (no loop), the loadout methods, 0x19a5d4 (1400 slots), the slot readers above.

**The mirror instead** (GU's 2300 array as a copy of slots 0..2299, the real box in the module) needs the same 18
replaced methods and the same flag / sorted-copy room for 4600, plus a hook at every direct reader that can see a
slot >= 2300 (cUIOItemBox x4 with the page draw, uUIItemBox x4, uUICave, uUIOtomoArms, cMixBox's entry pointer, the
strip) and a rewrite of uUINyanjiro's whole-box copies (9 functions), and every write through those paths would have
to be copied back: about 20 hooks more and a sync to keep right. Third-party code would read a correct prefix in both
designs; in place it also sees slots 2300.. where it reads the old sorted copy (a stale-data read, no crash: S).

**Go for 4600 slots** (S): the array fits without moving anything GU or a plugin indexes by slot; the size formula
lives only in sItemBox (C); slot indices and pages are u16 everywhere seen; the fixed 2300s are few and listed. What
could still break it: an access to +0x240a / +0x47fa / +0x59f2 / +0x62f0 in a shape the scans do not see (offset
built by arithmetic or loaded from a literal pool), a 2300 / 0x23f0 held in a literal pool, and the page widget.

## Open, and what a test must show

- The page tabs / number with 46 pages (and paging past page 23), and a 3-digit count in both detail panels.
- The Item Box sort with 4600 slots and 999 stacks; the uUINyanjiro menu (staging, then the box after it closes).
- Which screens other than cUIOItemBox show a box stack's count (move-quantity dialogs, shop sell lists) and whether
  they clamp at 99: not traced.
- uUICave, uUINyanjiro, 0x199a58's category (0x550148) and 0x198da8 mode 1's caller path: what they are in game (G).
- Without the mod, GU sees slots 0..2299 with at most 99 per stack; slots 2300.. and the counts past 99 stay in
  the mod's file and come back when the mod is installed again (decided; the record and its merge rules are the
  save phase's).
