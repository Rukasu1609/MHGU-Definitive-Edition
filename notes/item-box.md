# The Item Box: GU's code and the 4600-slot box

Goal (the maintainer's): twice GU's slots, 2000 + 600 per box upgrade + 400 per flag (4600 at most; GU: 1000 + 300
+ 200 = 2300). Stacks stay at 99 everywhere, as GU has them (the maintainer dropped an earlier 999-stack plan). GU's
save keeps a vanilla box (slots 0..2299, added IDs emptied as today), slots 2300.. go to the mod's file. This note is
the static inventory, the design it leads to and what is built ("Built").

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
register for `smlabb` (C: a scan of 0x198da8..0x19b394 finds exactly 30 `mov rX, #200` too, one per copy).
Immediates: 300 -> 600 (`0xf4b` -> `0xf96`), 200 -> 400 (`0x0c8` -> `0xe19`), 1000 -> 2000 (`0xffa` -> `0xe7d`) all
encode: the build patches the 28 copies outside the sort ("Built").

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
>= 99). All kept. Totals capped at 999 (GU's, kept): 0x1997c0 / 0x1997d4, 0x1998cc / 0x199910, 0x19af6c /
0x19af80, 0x5b8da4.

**Not stack caps** (C unless marked): the save's count width (0x19a520 / 0x19a598: `0x3df1b8(stream, 99)` = 7 bits:
the format, keep); purchase quantities clamped to 99 (uUICrossCoin 0x70d5c8, uUICrossTicket 0x70e210, uUITradeCenter
0x7a64c4 / 0x7a693c, Palico forge 0x742b68 / 0x7442e8, the shop's 100-step buy loop 0x72e860); pouch room `99 -
0x525e38(..)` (uUICrossTicket 0x70e4f4, uUIRoomService 0x78df94.. x20, S: 0x525e38 is a pouch count); chunked adds of
99 (uUIOtomoArms 0x742694, 0x7430d8, 0x743b3c: `0x1990dc(box, id, 99)` while more than 99 are left); state / message numbers 98 / 99 (0x71b448, 0x71b984), item IDs (0x72fb30, 0x3e8ec8, 0x72b6d8).

**The save** (C): 0x19a55c writes 2300 x (id: `0x3df1b8(stream, 0xbaf)` = 12 bits, count: 7 bits) then the
loadouts raw; 0x19a4ec reads the same. 0x3df1b8(stream, max) = the smallest width whose all-ones value is >= max;
0x3df300(stream, value, width) writes the low `width` bits LSB first: a wider value is cut. The loader stores what
it reads, no clamp. Both run from GU's pack 0x3e0ea4 / parse 0x3e0db8 on the global box (the loaded character), the
points module/savefile.c hooks. With stacks of 99 no count reaches the cut, so the saver needs no clamp (S: every
writer of a count is a method capped at 99, GU's loader or the mod file's record, both 7 bits).

## The box screens

- Grid: 10 x 10 slots per page (C: the callers of 0x198f04 set their cursor up with 0x553a74(cursor, 0x198f04(), 10,
  10, 0, 0): uUIItemBox +0x174 at 7 sites, uUIItemShop +0x60, uUICrossCoin +0x88). 0x553a74 stores cols / rows as u8,
  page and page count (`ceil(slots / 100)`) and the total as u16: 46 pages fit (C). GU shows 10..23 pages; the design
  gives 20..46.
- A cell draws an icon and its colour only, no count (C, 0x5b8014). The selected stack's count is drawn by 0x5b8f38
  (element 6: row 2 the count, colour 3 at >= 99; row 3 the total, 999 at most, colour 3 without room) and 0x5b87fc
  (element 11: row 11 min(count, 99), colour 3 at 99; row 12 the total, 999 at most). Numbers go through 0x56fde0:
  `snprintf(buf, 64, format, value)`, the format a system message (table 1, entry 3 / 5 / 0 / 2 by style): no digit
  limit in code (C).
- Page tabs / page number: not found statically (cUIOItemBox does not read the page count; G: a generic widget of
  the cursor class).

## The full box everywhere

Built in (module/build.py, after WORD_PATCHES; off with `FULL_ITEM_BOX_OFF` in GOG_DEFINES): every limited box opens
the house's full box. C unless marked:

- The interact handler 0x297f24 switches on the action kind (record +0x11) of the point the hunter stands at (0x5083f0,
  the area's rAreaConnect list: 0x30-byte records, type byte +0x20). Type 8 -> kind 3: `0x55e854(ui, _, 0, 0, 0)`;
  type 0xf -> kind 4: 0x28dfcc(pl, 0), 0x2831e0(pl, 2, 0x3ef, 0), then `0x55e854(ui, 1, 0, 0, 1)`, the mode from
  `mov r1, #1` at 0x298298. The patch makes it 0; nothing else in case 4 changes.
- The type-0xf points: one per village main area, v00..v07 area 0 (rAreaConnect file IDs `0xe427 + 3 x village +
  area`, loaded at 0x506ce8); the type-8 points are in the a01 areas. v03a02 and v06a02 have neither.
- 0x55e854 refuses both kinds the same way (0x1b844 != 0, or a box already open at ui+0x160).
- Mode (uUIItemBox +0x3c): mode 0 shows the nine rows (eight while Provision Division is locked), mode 1 maps its
  five rows to actions 0, 1, 2, 3, 8 (table 0x16502f4): Store, Take, Item Sets, Combine/Manage, Provision Division.
  The four added: Change Appearance, Manage Equipment, Equipment Sets, Change Style/Arts. GU refuses all four (SE 3)
  in mode 0 for a Prowler (player +0x13cc bit 2, set at creation for weapon type 15; 0x714180).
- Mode 0 only, besides the rows: the notice flag 0x5aab8c / 0x5ab320 (set while a sub-screen is open, cleared when it
  closes; 0x65ed60 holds kind-7 popups meanwhile), and each frame +0x146e = 0 on the hunters 0x259058 / 0x259124
  return, as about ten other menus do (0x16031c, 0x2f6bd0, 0x4ad3b4, 0x4af658, ...).
- Online (the maintainer, with the same patch as a cheat): it works; a partner sees changed gear only after a map
  change. Why, from the code (C unless marked):
  - Sending: GU's box and equipment screens, after a change, call `if (0x227ba8(net) == 1) 0x22e474(net)` (net+0x63e
    online -> net+0x1625a = 1; net = [0x1838d7c]); the session update (0x227434, in 0x225fa0) then clears it and
    calls 0x227d68(net, 0, -1) while the village state (+0x1e0 of [0x1838fc0]) is 1, 7 or 8 (1 and 7 = walking,
    0x509644). 0x227d68 sends netPlData (message 0xf, 0x202640 / 0x202764; Prowler 0x10) built from the hunter's
    equipment (0x26e600), then the Palico's data. The box's mode plays no part.
  - Receiving: 0x202894 (Prowler 0x2036d0) copies the packet's equipment into the member's stored slot (0x274400:
    sPlayer +0x1b5c + member x 0x560) and recomputes the hunter's stats (0x26fc24). A remote hunter points at that
    slot (0x275a68, kind 1: +0x13c4), but its model is built at creation only (0x276478).
  - Creation: sPlayer's update 0x274710 creates a member's hunter from the stored slot when its slot is empty and the
    member is present (net+0xa90 + 4 x member == 1). The one deletion in the dispatcher 0x22d8f4 is the member
    leaving (0x22e380: state 2, the hunter killed), so no message lets a sender refresh its model on a vanilla
    partner short of leaving (S).
  - GU's in-place rebuild 0x27697c(sPlayer, hunter, equipment) (kill, store, re-create with 0x275a68, copy the state
    0x27c734) handles members (kind 1) but has no network caller (its callers rebuild the local or village hunters).
  - The box holds the village in state 0xc (its constructor 0x712584 requests it at 0x7126a8; it asks for 0 when
    it closes, 0x713cec), so GU sends a change made in the box only once the box has closed.
  - A member's hunter shows new pieces without being re-created: the equipment's set-entry functions mark the
    wearer's change mask (+0x2480, bit k = worn entry k; 0x2861c4 from 0x26ea6c / 0x26ec58), and the base hunter
    update uPlayerBase_vt9 0x27b9c8 (each class's slot 9 calls it or its parent's, S) applies the mask (0x2861f0):
    a piece goes to 0x2899c4 (0x287454, a Prowler's 0x2836e4), which hands the part's model to its part loader
    (0x2899fc: refused unless the loader is idle, state <= 1 at +0x1378 of the loaders at +0x2384); the loaders
    (0x288954) request the files (0x27b34c), keep the old model until the new one is loaded and swap it in. A weapon
    of another type goes to vt+0x160 = 0x27c718 = 0x27697c instead: GU re-creates even its own hunter then. A
    member's packet is a raw copy (0x274400 -> 0x26e600), so no bit is set. A re-created hunter shows once all
    its parts are loaded (the maintainer: the member vanishes, then reappears).
  - Built (itembox.c, off with `GEAR_REFRESH_OFF`):
    - Receiving: hooks on 0x202894 / 0x2036d0. In a lobby (village +0x3d1), the worn entries 0..5 whose travelling
      bytes (4..0x27 of the entries at +0x18 + 0x2c x k) differ from the member's slot: with the same weapon type,
      all part loaders idle and not a Prowler, their bits go in the hunter's change mask and GU swaps the pieces in
      place; else 0x27697c re-creates the hunter from the packet, before GU's handler stores it. A partner without
      the mod still sees the old gear until a map change. Logs: `net gear: member m's pieces x change in place`,
      `net gear: member m's hunter rebuilt with the gear just received (pieces x)`. Rebuild confirmed on
      Recomp + the Steam Deck's Ryujinx over LDN (2026-12-15: three rebuilds, the new gear shown); the in-place
      swap is untested.
    - Sending: the net manager gets a copy of its vtable (as items.c's rGUIMessage; mid hook at the constructor
      0x2259ac's vptr store 0x2259c4, the destructor 0x225e58 stores GU's again) whose slot 7 runs GU's update
      0x225fa0, then GU's own send statement (0x227470..0x227480: clear the flag, 0x227d68(net, 0, -1); 0x227d68
      ignores r0) when the flag is set in state 0xc: a change made in the box goes out at once. A word patch in
      0x225fa0's state mask (0x227450, 0x182) would have kept that ~7 KB per-frame update in MHGU Recomp's
      interpreter.
  - Logs: `NET_GEAR_LOG` adds a hook on the send (itembox.c) and logs each packet: `net gear: player data sent
    (reply asked r, to member m, village state s)` and `net gear: hunter|Prowler data from member m received
    (weapon type t)`.
  - MHGU Recomp: 0x202894, 0x2036d0 (one call per packet) and the constructor 0x2259ac (once) run interpreted.
- MHGU Recomp: 0x297f24 runs interpreted (one function, on the interact press only).

## Conflicts with the mod

- module/items.c item_box_sort (REPLACE 0x199ae4, then installed only with appended items): 2300 slots, the sorted
  copy at +0x240a, +0x47fa filled with 0xffff. Built: always installed, see "Built".
- module/modsave.c, tools/modsave.py and the installer: BOX_N 2300 and 19-bit stacks read from GU's packed slot.
  Slots 2300.. are not in GU's packed bytes at all: they come from the live object at pack time and go back after
  the loader (the extension record, notes/mod-save-format.md). The file is fixed at 32 KiB (`FILE_SIZE`); the record
  takes 5,469 bytes at most with its header.
- No hook or patch sat in the sItemBox methods besides 0x199ae4, nor in cUIOItemBox, uUINyanjiro or the uUIItemBox
  sites (C, build.py and module/ sources searched); PLUGIN_CHECKED has nothing in these ranges (C: the build checks
  every patched word against it). 0x6fcebc (WishFinder) is an item-ID bound in the smithy, not the box. Whether
  third-party plugins read the box directly (2300 slots, +0x240a, +0x59f2) is not known (G).

## Design: grow the box in place

The 4600-slot array is exactly the box plus the sorted copy (4600 x 4 = 0x47e0, +0x1a..+0x47fa), and 4600 u8 flags
are exactly the sort scratch (+0x47fa..+0x59f2, 0x11f8) (C, arithmetic). So: the box grows over the sorted copy, the
flags move into the unused scratch, the sorted copy moves to a new tail of a larger object. Every GU or plugin reader
that indexes the box by slot then works for all 4600 slots unchanged, slots 0..2299 stay where they were, and GU's
reset (0x47e0) and ctor (0x59d8) clears already cover the new box and flags.

With stacks of 99, GU's methods keep all their rules and only the slot count changes. The formula is inline in every
method, as immediates (`mov rX, #300`, `mov rX, #200`, `add r0, r0, #1000`) that all encode doubled (600 `0xf96`,
400 `0xe19`, 2000 `0xe7d`): the methods are patched in place, and none is replaced but the sort (C).

**The mirror instead** (GU's 2300 array as a copy of slots 0..2299, the real box in the module) needs the methods
replaced, flag and sorted-copy room for 4600, a hook at every direct reader that can see a slot >= 2300
(cUIOItemBox x4 with the page draw, uUIItemBox x4, uUICave, uUIOtomoArms, cMixBox's entry pointer, the strip), a
rewrite of uUINyanjiro's whole-box copies (9 functions), and every write through those paths copied back.
Third-party code would read a correct prefix in both designs; in place it also sees slots 2300.. where it reads the
old sorted copy (a stale-data read, no crash: S).

What could still break it: an access to +0x240a / +0x47fa / +0x59f2 / +0x62f0 in a shape the scans do not see
(offset built by arithmetic or loaded from a literal pool), a 2300 / 0x23f0 held in a literal pool, and the page
widget. A scan of main's whole text for `movw` of these offsets and sizes, and of add / sub immediates 0x2400 /
0x4700 / 0x5900 / 0x6200 / 0x7200 in the box's users, found three things the first inventory missed: the boot's
creation of the object (0x3d925c: alloc 0x198c34, a second ctor 0x198c70 with its own clears), the flag method's
own +0x59f2 words, and 0x199d6c's +0x240a; nothing else (C).

## Built

module/build.py `ITEM_BOX_WORDS` and `item_box_patches` (every word asserted against GU's; tools/hookcheck.py checks
them against the hooks):

| Change | Words |
|---|---|
| object 0x72e4 -> 0xbac4 (the sorted copy's new tail at +0x72e4) | newInstance 0x198bd4, the boot's creation 0x3d925c, the dti size 0x19b478 |
| the ctors' clear of +0x62f0.. (0xff4 -> 0x57d4, to the new end) | 0x198c18, 0x198cb0 |
| sorted copy +0x240a -> +0x72e4 | 0x5b807c (the page-0 draw), 0x199d84 (0x199d6c copies it back) |
| flags +0x59f2 -> +0x47fa | 0x5b8084, 0x71bf8c, 0x71c694, 0x716a28, 0x717388, 0x19a4e0, and 0x199e98's nine (0x199eec .. 0x19a414) |
| whole-box copies 0x23f0 -> 0x47e0 | 0x19a8d8 x3, 0x19aa88 x2, 0x19aab0, uUINyanjiro x23 |
| strip loop 2300 -> 4600 | 0x3e8a10 |
| the finders' fixed 2300 | 0x198f44 (from slot 4599, counters 4599 / 4601), 0x198f90 (4600), 0x198fe8 (from slot 4599, counter 4600) |
| the formula doubled | every copy in 0x198da8..0x19b394 outside the sort: 28 of each immediate (84 words; the build asserts the counts) |

142 words in all. Hooks:

- `item_box_sort` (items.c, REPLACE 0x199ae4, now always installed): GU's merge into stacks of 99 and its order, for
  the character's slot count (0x198f04, doubled), into +0x72e4; +0x47fa is not touched (the flags live there).
- `item_box_load` (itembox.c, 0x19a4ec entry: GU's loader, one caller inside the character parse): slots 2300..4599
  cleared (else the last character's stay), then the mod file's extension laid there (savefile.c
  `save_parsed_ext`); GU reads slots 0..2299 next.
- `item_box_new` (itembox.c, 0x198da8 entry: GU's new-character init, one caller 0x5217d0): slots 2300.. cleared
  (mode 1 works on the box as it is, and GU's box never had them), the live box marked as the new character's.
- savefile.c: `save_pack` copies slots 2300.. of the live box for the slot packed when the live box is that slot's
  character (the slot parsed last, or a new character), else the slot's own file's (C: every pack serializes the
  live character, 0x3e0ea4 -> 0x3e75f8; the packers are 0x3e0980, the live character's save, from 0x3dfafc /
  0x3dfadc / 0x3e1208; 0x3e11a8, flag 1, from 0x2c7b8 (G: not identified); 0x3e798c, three slots after 0x5215b8 (S:
  new save data); 0x3e7f90 and 0x3e8254, each slot parsed then packed (S: the title's Game Settings));
  `save_write` passes them to the split (the extension record, first) and takes the slot packed last first;
  `save_parse` merges them out of the file; `save_parsed` calls `itembox_loaded` (the slot count and the stacks
  held, in the log).
- GU's loader and saver stay at 2300 (GU's save format), as does 0x19a5d4 (the MHX import, 1400 slots).

"Full" paths: slots 2300.. are never in GU's file. A slot left full (a second changed slot in one commit, a file
write that failed) names a file holding them as packed (link state 3: the file on disk when it holds the same, else
one written at GU's `system_backup` write; notes/mod-save-format.md "In the module"); they are lost only when that
write fails too (logged). A file this session could not read is left as it is, slots 2300.. out of that save (logged;
the live box keeps them). A slot that can't be split (an added weapon held, nothing to swap in) still gets a file
with the extension.

Test switch: `GOG_DEFINES="TEST_BOX_FILL" python3 module/build.py`: at each character load, every empty slot up to
the slot count gets 99 of a vanilla item (IDs 1..2888 with a record, no +0x17 flag, not 93), slots 2300.. included;
logged.

Checks without the game: `python3 tools/test_itembox.py` (GU's methods under unicorn on mem.bin with these words,
against models of GU's rules with the doubled count, the models checked against unpatched GU first; no write outside
the box, the flags and the sorted copy; a box whose first 2300 slots are full takes a new item in slot 2300);
`python3 tools/test_modsave.py` and `python3 tools/modsave.py test` (the extension record in the three
implementations); `python3 tools/test_savefile.py` (which slot gets which stacks past 2299: packs, new characters,
the full paths).

## Verified in game (MHGU Recomp, 2026-12-04, the maintainer's save, all box upgrades)

- 4600 slots, 46 pages; paging to page 46 and the cursor on slots 2300.. look right (the maintainer's check).
- With slots 0..2299 full (a save editor's fill), purchases went past slot 2299; the sort with 4600 slots kept every
  stack (log: 2298, then 2323 and 2326 stacks in and out).
- Save, back to the title, load: the 23 stacks past slot 2299 laid back from the mod's file (log: `23 stack(s) laid
  from the mod's file (last slot 2322)`); the second character's box showed none of them.
- Uninstall round trip: GU without the mod loaded the save with 23 pages and the first 2300 slots, was sorted and
  saved, and never touched the mod's files (same hashes); with the mod back, a careful merge placed every record
  (7 moved to empty slots, 0 aside) and the 23 stacks past slot 2299 came back.

## Open, and what a test must show

- The uUINyanjiro menu (staging, then the box after it closes); the smithy's and the Melding Pot's room checks with a
  box whose first 2300 slots are full.
- uUICave, uUINyanjiro, 0x199a58's category (0x550148) and 0x198da8 mode 1's caller path: what they are in game (G).
- Without the mod, GU sees slots 0..2299; slots 2300.. stay in the mod's file and come back when the mod is
  installed again (format version 2: a release before it refuses that file and never overwrites it).

## MHGU Recomp cost (2026-12-08)

The patched words put every sItemBox method in MHGU Recomp's interpreter. A smithy frame drop on Recomp (a report
on 4.1.0, absent on 3.x) measured with `MHGU_INTERP_STATS=1 MHGU_SLEEP_LIMITER_LOG=1` on the maintainer's save (4600
slots): 0x199048 (total count) ran ~78000 instructions a call (4600 slots x 17, a native call of 0x525878 on each),
up to 151 calls a second in the smithy, 556..563 frames per 5 s against 589..599 in town (C). `item_box_total`
(itembox.c) replaces it: the same sum, the slot count read once (~7 instructions a slot). After it: ~32000
instructions a call, the smithy at 596..601 frames (C). The Item Box screen's page draw 0x5b8014 (interpreted by its
two patched words) costs ~59000 instructions a call at 120 calls a second without losing frames (C).

## The Palico Board from the box (#91)

At an Item Box point (types 8 and 15, action kinds 3 and 4), A (the bottom button) opens the Palico Board, and the
top-left prompt shows it under GU's Item Box row (itembox.c `chest_board_press` / `chest_board_row`; CHEST_BOARD_OFF
turns both off). All confirmed in GU's code (C) unless marked.

- **The prompt.** uUILobbyHud_vt9 0x737120 sets its flags (0x737290 -> hud+0x44) and draws its rows (0x73768c) with
  0x738da8(row, button, 1, 2, LobbyMsg id). Rows are drawn only with bit 0x1000 (0x737704); the facility's with bit
  0x100 and the near point record (0x510584: village+0x2c0's, the type at +0x10). Types 8 and 15 take the switch's
  default case (0x737dfc): row 0, button 1, table 0x16504dc[type] = 24 "Item Box". GU's own two-row prompt (0x737f4c,
  rows 0 and 1, buttons 1 and 3) draws Target (message 44, button 10, when 0x51030c >= 2) on row 4 instead of row 1.
  The mod's row: row 1, button 2, message 32 "Palico Board" (in every language's LobbyMsg already), Target moved to
  row 4 the same way. Button 2 draws the bottom button: GU shows it as "Cancel" at the bench (S).
- **The press.** The village input mapper 0x28d1f0 turns pad 0x80 (A) into the player's action bit 2 (pl+0x1414,
  tested by 0x285e2c, cleared by 0x285e08); in the villages and the hub only the walk states' roll reads it
  (0x291ae8, 0x295dd8), and the maintainer confirms A does nothing there. The interact dispatcher 0x28dc90 runs before
  the movement states in each frame (0x28d84c -> 0x28d97c, then 0x293dd0); for B it requires village state 1 or 7 and
  0x55efe8(ui), 0x5584a0, 0x1a7f0 all 0. The entry hook takes A under the same conditions while the row shows, clears
  bit 2 and opens the board as GU's Palico Board point does (0x29835c..0x298390: pl+0x14a0 = [pl+0xfec],
  0x2831e0(pl, 2, 0x3ef, 0), 0x55ea1c(ui)). 0x55ea1c refuses while the net check 0x1b844 is busy or a board is open
  (ui+0x16c); the board sets village state 0xd and its close 0x745fa0 sets 0.
- **Recomp.** Two small per-frame GU functions run interpreted: 0x28dc90 and 0x737120.
- **Open.** Whether the board's 25 layouts (0x7456ec, each null-checked) load in the Gathering Hub: the test log
  says ("chest board: N of the board's 25 layouts loaded"). Online, a Palico change reaches the partner as GU's own
  board sends it (G).
