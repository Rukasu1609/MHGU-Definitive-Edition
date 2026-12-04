# The mod's save files (core 3.0.0)

Everything the mod adds to a character lives in a file of its own, `mhgu_de_<slot>.bin` (slot 1..3), next to GU's
`system` and `system_backup` in the game's save. GU's files then hold vanilla data only, so removing the mod, an
older core or a save editor can never meet an added ID there. The reference is `tools/modsave.py`; the module
(module/modsave.c) and the installer (installer/core/src/modsave.rs) follow it byte for byte, and
`tools/test_modsave.py` compares all three.

Offsets are relative to a character's base in GU's file
(MHGU_Editor docs/11-save-map.md: the character's bytes, 0x11F8C4 of them, start at 0x24 + u32 [0x34 + 4 x slot]).

## What is added

GU v1.4's own table counts decide, whatever packages are installed (a monster removed by hand leaves its things
behind, and they are added too):

| Kind | Added |
|---|---|
| Item | ID 2977 and up (2977..2990 the DUMMY materials, 2991.. appended), 2889..2899 (DUMMY decorations) |
| Armor (box entry types 1..5, layered looks) | ID 1287 and up (armorSeriesData) |
| Weapon (box types 7..21 = class 0..14) | ID at or past GU's count of the class: 137 129 132 127 109 0 110 127 110 115 108 126 112 83 81 |
| Quest | the renamed GU slots (allocations.toml `quest_slots`, at their quest_group index) and the appended block from index 1509 |
| Smithy and other bit maps | bits at or past GU's count (table below) |

## Where the split looks

| Offset | What | Record | GU's slot gets |
|---|---|---|---|
| 0x278, 0x27BF | item box (2300) and pouch (32), 19-bit stacks | item | the stack emptied |
| 0x278 | the mod's item box (4600 stacks of up to 999, notes/item-box.md), when it holds more than GU's slot can (below) | box (then no item records for the box) | the vanilla view: added IDs emptied, counts min(count, 99) |
| 0x17CF | 24 item loadouts, 32 x {u16 ID, u16 count} at +42 | item (store 2, index 32 k + j) | the entry zeroed |
| 0x62EE | equipment box, 2000 x 36 B | gear (an added piece) / bytes (a vanilla piece with added jewels or look) | zeroed / the piece without them (jewels kept packed, own look) |
| 0x23B39 | worn gear, 7 box indexes | bytes | an added armor piece: none (0xFFFF); an added weapon: a vanilla weapon of the box, same class first, else a starter weapon (class 1, ID 1) in the first entry that was empty |
| 0x240, 0x23B47 | the current weapon class (slot header, player record) | bytes | the replacement weapon's class |
| 0x10C + 44 k + 4 | the slot header's copies of the worn pieces (the slot select, per MHGU_Editor) | bytes | the replacement's entry, zero, or the piece without its added jewels |
| 0x208C8 | My Sets, 40 x 0x88: box indexes at +0x30, jewel copies at +0x3E | bytes | an added piece's index none, its jewel copies zero; added jewels out |
| 0xC7211 | the own Guild Card's equipment snapshot, 7 x 44 B (shown to other players) | bytes | an added piece zeroed; added jewels and looks out |
| 0xC7AD5 | the card's quest history, 10 x 160 B (+0x06 quest ID) | bytes | a record of one of the mod's quests zeroed (GU is expected to show an all-zero record as empty; not verified) |
| 0x11D05A, 0x11D05E | the Item Register touch panels, 2 + 4 u16 item IDs | bytes | zero |
| 0x227A7 + 420 k + 4 | the Melding Pot orders' talismans, 3 x 36 B | bytes | without added jewels |
| 0x5EA6, 0x5FB8, 0x60CA | hunts, captures (u16) and sizes (2 x u16) of GU's dummy entries 105..111 (the six oldest monsters' numbers) | region | zero |
| 0x50BE + 16 | the reserved block (3444 B, copied raw by GU, never read by it, see notes/save-store.md): the MH4S store, the extra items-obtained bits | region (runs of non-zero bytes) | zero |
| 0x2C77, 0x2D77, 0x2E77 | quests cleared, seen, failed (0x100 B each, bit = list index) | quests (by quest ID) | the bits cleared |
| bit maps below | | bits (runs) | cleared |

| Bit map | Offset | Added from bit |
|---|---|---|
| items obtained | 0x22497 (3008 bits) | 2977 |
| Smithy armor listed, part p | 0x3907 + 576 p (2304 bits) | 4 x armorCreate count: 2252, 2216, 2152, 2068, 2192 |
| Smithy armor NEW, part p | 0x3907 + 576 p + 288 | the larger of 1287 and the listed bound (gear.c reads it by armor ID, MHGU_Editor names it by record: no vanilla mark is ever touched) |
| Smithy weapon listed, type t | 0x36AF + 40 t (160 bits) | weaponCreate count: 95 82 84 86 84 0 98 82 81 80 90 86 75 66 63 |
| Smithy weapon NEW, type t | 0x36AF + 40 t + 20 | the weapon count of the class |
| Smithy weapons by ID, type t | 0x45DF + 128 t (1024 bits) | the weapon count of the class |
| Smithy armor by ID | 0x4D5F (5248 bits) | 1287 |
| Smithy decorations listed / NEW | 0x31A7 / 0x31CB (288 bits) | 275 |
| Hunter's Notes large monsters / NEW | 0x32B7 / 0x32C7 (128 bits) | 123 |
| Meownster hunts per rank | 0x11CFD4 + 12 k (96 bits) | 89 |

Not split (other players' data, or nothing of the mod can be there today): stored Guild Cards and the inbox (0x2C6BD,
0xC9BA5) and Hunters for Hire (0x11B693), which come from other players; the Palico box (no added Palico gear yet);
the card's weapon-usage and per-class counters (no class-5 column); the shared blocks outside the slots.

## The file

Little-endian, created once at 32 KiB (`FILE_SIZE`) and never grown; only the bytes in use are written.

| Offset | Size | |
|---|---|---|
| 0 | 4 | "MHDE" |
| 4 | 2 | format version: 1, or 2 when the file holds a box record |
| 6 | 2 | flags, 0 |
| 8 | 4 | bytes used, header included |
| 12 | 4 | FNV-1a 32 of bytes 0..11 and 16..used (no CRC: see notes/save-store.md), inverted (xor 0xFFFFFFFF) in version 2 |
| 16 | 4 | link ID |
| 20 | 4 | generation, + 1 at each write |
| 24 | 4 | FNV-1a 32 of GU's slot as the split left it (all 0x11F8C4 bytes) |
| 28 | 4 | 0 |
| 32 | | records: {u8 kind, u8 flags, u16 payload length, payload} |

| Kind | Payload |
|---|---|
| 1 item | u8 store (0 box, 1 pouch, 2 loadout), u16 index, u16 item ID, u8 count |
| 2 gear | u16 box index, the 36-B entry |
| 3 bytes | u32 offset, u16 n, the n original bytes, the n bytes GU's slot got |
| 4 region | u32 offset, u16 n, the n original bytes (GU's slot got zeros) |
| 5 bits | u32 offset, u16 first bit, u16 count: that run was all set (GU's slot got it clear) |
| 6 quests | u8 map (0 cleared, 1 seen, 2 failed), u16 n, n x u32 quest ID |
| 7 aside | a whole record (kind, flags, length, payload) the last merge found no place for |
| 8 box | the whole item box: u16 N (the last slot holding anything + 1, at most 4600), then N stacks as an LSB-first bit stream of 22 bits each (u12 item ID, u10 count), padded to a byte |

A kind this core doesn't know is kept and written back (as aside). Records are written in this order, and the budget
cuts the list there: the box, worn gear and its fallout (the starter weapon, the weapon class), the slot header's
copies, the card's equipment, the history, the Item Register, the Melding Pot, the tallies, My Sets, the reserved
block, the bit maps, quests, gear, then items. A record past the budget is not written and
its thing stays in GU's slot (logged): every record's change is independent of the others, and the worn gear comes
first, so a piece left in the box by the budget is just not worn.

## The item box

The split takes the whole box, 4600 x {u16 item ID, u16 count} (sItemBox +0x1a's layout, notes/item-box.md). A
caller without a live box (the installer, the module until the box's own hooks) gives the box GU's slot holds: its
2300 stacks, empty past them. The box record is written only when the box holds more than GU's slot can: a stack
above 99, or anything (ID or count) in slots 2300..4599. It then holds the whole box, the box's stacks get no item
records (the pouch's and the loadouts' still do), and GU's slot gets the vanilla view: slots 0..2299 with added IDs
emptied and counts min(count, 99). Otherwise the split is the one from before the record, byte for byte: an added ID's
stack is an item record, and the file stays version 1 (`tools/modsave.py test` and `tools/test_modsave.py` compare
the output against the earlier split's).

It comes first, so the budget never cuts it. Its worst case is 4 + 2 + 12,650 = 12,656 bytes (4600 stacks), which
leaves 32,768 - 32 - 12,656 = 20,080 bytes for everything else; a full first half of the box (2300 stacks) takes
6,331. What does not fit after it stays in GU's slot as before (the gear and the items last): with a full box, 20 KB is
still about 478 added pieces of gear with nothing else, or the 40 My Sets all rewritten (11,440 B) with the history,
the Melding Pot and the card beside them. `python3 tools/modsave.py test`, case "box first past the budget": a full
box and 1000 added pieces; the box and 206 pieces are written, 794 records stay in GU's slot.

The file is version 2 when it holds a box record, with its check word inverted: the releases before this record (core
and installer 3.0.0 to 4.0.0, installer 2.1.0) never read the version, so only a check word they cannot match makes
them refuse the file. An older core then logs it as damaged or of a newer format, leaves that character's file
untouched for the session and loads GU's slot alone (the vanilla box, none of the mod's things); an older installer
blocks that save. Nothing of the file is rewritten by either, and the next release with the record merges it back
(GU's slot then counts as changed without the mod). Keeping version 1 would not be safe: both older readers keep an
unknown kind as aside (the core up to 2 KB of asides per character, refusing the merge past that), but write it back
after every other record, where the budget can cut it, and a record cut there is gone. Only a character whose box
holds more than GU's slot can gets a version 2 file; every other file stays version 1 and is read by every release as
before.

## The link record

## The link record

GU's slot keeps 16 bytes of the reserved block (sUserInfo +0x3684, file 0x50BE): "MHDL", u32 link ID, u32
generation, u8 state, 3 x 0. State 1 = split (the file holds the rest), 2 = full (the last save could not write the
file: GU's slot holds everything, the file is stale and never merged on top).

## The merge

One algorithm for every case. Gear first, so that references follow a piece that had to move:

| Record | Goes back when | Otherwise |
|---|---|---|
| gear | its entry is empty, or already holds it | the first empty entry (the worn gear and My Sets follow it); else aside |
| bytes | GU's slot still holds the bytes it got (or already the original) | left as GU has it (the player changed it without the mod) |
| region | GU's slot is zero there (or already holds it) | left as GU has it |
| bits, quests | always (set) | a quest not in this release's list: aside |
| item | its slot is empty, or already holds it | the first empty slot of its store (a loadout entry: aside); else aside |
| box | per slot 0..2299: GU's slot holds the vanilla view of the record's stack, or the stack itself | GU's stack stays; the part GU's slot could not hold comes back (below) |

The box record is merged after the other records, over the box GU's slot then holds (with any item records placed):

- Slots 0..2299: where GU's stack is still the vanilla view of the record's stack (or that stack itself: a restored
  save), the record's stack comes back as it was. Where it differs (the player used or moved items without the mod),
  GU's stack stays, and only the record's hidden part comes back: the whole stack for an added ID, `count - 99` for a
  stack above 99, nothing for a stack that was vanilla anyway.
- Slots 2300..4599 come back to their own index (GU's slot has nothing there).
- Then each hidden part, in slot order, goes onto a stack of the same ID with room (stacks hold 999), else into the
  first empty slot of 0..4599, else aside as item records of at most 99 (store 0, its old slot), which a later merge
  places in GU's 2300 slots. Nothing is dropped.

The merge gives the whole box (4600 slots) besides the slot's bytes. GU's slot gets the box's slots 0..2299 with its
IDs as they are and counts up to 127 (all its 7 bits hold): what GU's loader can take, and with a box read from GU's
slot exactly what that slot held. A file without a box record (an older core's, or one whose box GU's slot could
hold) merges as before, its box's item records into GU's slot, and gives the box GU's slot then holds.

The exact case (GU's slot unchanged since the split: its hash matches) places every record where it was:
`merge(split(x)) == x` byte for byte, box included, tools/modsave.py test. A restored save that still holds added
things merges the same way: what is already there counts once.

## In the module (core 3.0.0)

- GU packs a character into its slot of the image (0x3e0ea4): the slot is marked. The image stays complete.
- GU's write (0x877c20, on the save thread, once `savedata` is mounted, 0x877c58): for a marked slot, the split is
  computed; its file is written when its content changed; then the slot is cleaned in place and its link record says
  "split". If the file can't be written whole, the slot stays complete and its link record says "full". GU then
  writes `system` (and next `system_backup`) and commits: the file is in the same commit.
- GU's read of `system` or `system_backup` (0x8778cc; GU writes both from the same buffer and reads the backup when
  `system` is damaged): each slot's file is read into a cache, which mirrors the file from then on (a write updates
  it).
- GU parses a slot (0x3e0db8): the file is merged into the slot's bytes first, and put back as read afterwards (a
  journal of the overwritten bytes), so a later write of that buffer is still clean.
- A slot whose file could not be read, checked (a damaged file, or one of a newer format: version 1 and 2 are read)
  or merged this session never gets its file overwritten: every save until the game closes leaves slot and file as
  they are.
- The item box: the split at GU's write takes the box GU packed into the slot (`ms_split` box 0), and the merge at
  the parse lays the merged box's slots 0..2299 into the slot GU then reads. The whole merged box (4600 slots) of
  the character being parsed is `save_parsed_box()` (module/savefile.c) from the parse's entry until 0x3e0e64, which
  covers GU's box loader 0x19a4ec; the box's own hooks give the split the live box instead. One 18,400-byte buffer
  serves every character: GU has one live box, and a parse never overlaps a write (the journal is shared the same
  way).
- The first split of a character from before 3.0.0 (no link, no file) first copies GU's `system` as it is on disk to
  `system_premigration`, once (an existing copy is kept). GU imports no free-space call, so the copy is tried:
  where the save's size is enforced (a Switch) creating it is expected to fail (not verified), and the split goes on without it.

## In the installer (2.1.0)

The release's manifest carries the quest list (schema 2 `save_format`, the core's list). Each character is read as
the game sees it (its file merged in when the game would merge it: linked and "split", or beside a restored backup
that still holds added things); migration steps and the cleaning of a monster that leaves work on that view. The view
carries the whole item box (4600 slots, counts up to 999) beside GU's bytes, whose 2300 box stacks show its slots
0..2299 (counts up to 127). A character is split with that whole box unless the installer's own item code changed
those 2300 stacks; then with the stacks, if they held the whole box, else the save is not written (what they cannot
show would be lost). A
character the installer changed, or whose GU bytes still hold the mod's things (a save from before 3.0.0, a "full"
one, a restored backup), is written split, the file padded to `FILE_SIZE` (the game writes into it and never grows
it), into every copy's folder, before GU's files; every copy of both is in the backup first. A character with
nothing to do keeps both files as they are. A file that is damaged or of a newer format blocks its save (never
overwritten). notes/installer.md "Saves".

## Tools

`python3 tools/test_modsave.py [SYSTEM ...]` runs the three implementations on a synthetic slot and on the saves given
(the installer's through `mhgu-de-cli modsave`, built with cargo). `python3 tools/modsave.py check SYSTEM` lists the
added things a GU file still holds; `unpack FILE` prints a mod file
as text and `pack TEXT OUT` turns that text back into a file; `split` and `merge` work on copies.
