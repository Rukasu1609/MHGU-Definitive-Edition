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
| Palico gear (Palico box types 22 weapon, 23 head, 24 body) | weapon ID 509 and up (otWeaponData), armor ID 527 and up (otArmorData) |
| Quest | the appended block from index 1509 (allocations.toml `quest_append`; until 2026-12-18 also renamed GU DUMMY slots, `quest_slots`) |
| Smithy and other bit maps | bits at or past GU's count (table below) |

## Where the split looks

| Offset | What | Record | GU's slot gets |
|---|---|---|---|
| 0x278, 0x27BF | item box (2300) and pouch (32), 19-bit stacks | item | the stack emptied |
| 0x17CF | 24 item loadouts, 32 x {u16 ID, u16 count} at +42 | item (store 2, index 32 k + j) | the entry zeroed |
| 0x62EE | equipment box, 2000 x 36 B | gear (an added piece) / bytes (a vanilla piece with added jewels or look) | zeroed / the piece without them (jewels kept packed, own look) |
| 0x23B39 | worn gear, 7 box indexes | bytes | an added armor piece: none (0xFFFF); an added weapon: a vanilla weapon of the box, same class first, else a starter weapon (class 1, ID 1) in the first entry that was empty |
| 0x240, 0x23B47 | the current weapon class (slot header, player record) | bytes | the replacement weapon's class |
| 0x10C + 44 k + 4 | the slot header's copies of the worn pieces (the slot select, per MHGU_Editor; filled from the active player data by the pack 0x3e0ea4, so a Prowler slot holds the Palico's pieces) | bytes | the replacement's entry; an added armor or talisman piece: an empty piece of the part's kind (type code k, the rest zero, as GU saves a part not worn: loader 0x2756cc; a zero copy left the slot select's hunter unfinished); an added Palico piece: its type (22..24), ID 0, the rest zero, the piece sOtomo's loader gives a part with no reference; else the piece without its added jewels |
| 0x208C8 | My Sets, 40 x 0x88: box indexes at +0x30, jewel copies at +0x3E | bytes | an added piece's index none, its jewel copies zero; added jewels out |
| 0xC7211 | the own Guild Card's equipment snapshot, 7 x 44 B (shown to other players) | bytes | an added piece zeroed; added jewels and looks out |
| 0xC7455 + 580 p + 44 k | the card's Palicoes (Prowler, buddy 1, buddy 2), 7 x 44-B equipment entries each | bytes | an added piece zeroed |
| 0x17C2E | the Palico box, 1000 x 36 B | Palico gear | zeroed |
| 0x23BB6 + 324 k + 0x100 | the Palicoes (84 x 324 B): 7 Palico box indexes (weapon, head, body, then 4 always none) | bytes | an added piece's index none (0xFFFF): sOtomo's loader (0x2633b4) gives the part's empty piece, type 22..24 with ID 0 (C) |
| 0x21E0E + 68 s + 0x2A | the Palico sets (24 x 68 B): 3 Palico box indexes | bytes | an added piece's index none |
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
| Smithy weapon upgrades listed, type t | 0x45DF + 128 t (1024 bits), bit = weaponProcess row (0x524b64 / 0x524b98, C) | the weapon count of the class (too low: GU's own rows past it move to the mod's file as well, and come back with it) |
| Smithy armor by ID | 0x4D5F (5248 bits) | 1287 |
| Smithy decorations listed / NEW | 0x31A7 / 0x31CB (288 bits) | 275 |
| Hunter's Notes large monsters / NEW | 0x32B7 / 0x32C7 (128 bits) | 123 |
| Meownster hunts per rank | 0x11CFD4 + 12 k (96 bits) | 89 |
| Palico Smithy listed / NEW, kind k (0 weapon, 1 head, 2 body) | 0x4447 + 136 k / + 68 (544 bits) | the create rows: 508 weapons, 526 armor (GU's saves set every bit below them, none past) |

Not split (other players' data, or nothing of the mod can be there today): stored Guild Cards and the inbox (0x2C6BD,
0xC9BA5) and Hunters for Hire (0x11B693), which come from other players; the Palicoes for hire (0x2A606, 24 x 324 B:
their references are always none); the card's weapon-usage and per-class counters (no class-5 column); the shared
blocks outside the slots (the DLC Palicoes among them).

## The file

Little-endian, created once at 32 KiB (`FILE_SIZE`) and never grown; only the bytes in use are written.

| Offset | Size | |
|---|---|---|
| 0 | 4 | "MHDE" |
| 4 | 2 | format version: 1, or 2 when the file holds the extension record (kind 8) |
| 6 | 2 | flags, 0 |
| 8 | 4 | bytes used, header included |
| 12 | 4 | FNV-1a 32 of bytes 0..11 and 16..used (no CRC: see notes/save-store.md); inverted (xor 0xFFFFFFFF) in a version 2 file, so a release from before version 2 refuses it as damaged and never overwrites it |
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
| 9 Palico gear | u16 Palico box index, the 36-B entry |
| 8 extension | the Item Box's slots 2300..4599 (notes/item-box.md): u16 N (the last stack holding anything + 1, at most 2300), then N stacks as GU's own 19-bit stream (u12 ID, u7 count, LSB first), padded to a byte: 5,465 bytes at most |

A kind this core doesn't know is kept and written back (as aside). The extension record comes first and only when
slots 2300.. hold anything: no GU byte holds those slots, so the budget never cuts it. Then the records are written
in this order, and the budget cuts the list there: worn gear and its fallout (the starter weapon, the weapon class), the slot header's copies, the
card's equipment (the hunter's, then the Palicoes'), the history, the Item Register, the Melding Pot, the tallies, My
Sets, the Palicoes' and the Palico sets' references, the reserved block, the bit maps, quests, gear, Palico gear, then
items. A record past the budget is not written and
its thing stays in GU's slot (logged): every record's change is independent of the others, and the worn gear comes
first, so a piece left in the box by the budget is just not worn.

A slot that can't be split (the hunter holds an added weapon, and the box has neither a vanilla weapon nor an empty
entry) still gets a file when slots 2300.. hold anything: the extension record and the asides alone, everything else
staying in GU's slot, link "split". Without the extension it is "full" as before.

## The link record

GU's slot keeps 16 bytes of the reserved block (sUserInfo +0x3684, file 0x50BE): "MHDL", u32 link ID, u32
generation, u8 state, u24 the equipment pair's name (the sequence of the pair file the slot was saved with, 0 = none:
"The equipment pair" below; zero before it, and a release before it writes zeros there). Writing the link record keeps
those three bytes when the slot is linked already. State 1 = split (the file holds the rest), 2 = full (the last save could not write the
file: GU's slot holds everything, the file is stale and never merged on top), 3 = full with the Item Box's slots
2300.. in a file: GU's slot holds everything else, and the file of the link and of exactly that generation holds
the extension as it was when the slot was packed (only that record is read from it; another generation: nothing).

## The merge

One algorithm for every case. Gear first, so that references follow a piece that had to move:

| Record | Goes back when | Otherwise |
|---|---|---|
| gear | its entry is empty, or already holds it | the first empty entry (the worn gear and My Sets follow it); else aside |
| Palico gear | the same in the Palico box | the first empty Palico box entry (the Palicoes and the Palico sets follow it); else aside |
| bytes | GU's slot still holds the bytes it got (or already the original) | left as GU has it (the player changed it without the mod) |
| region | GU's slot is zero there (or already holds it) | left as GU has it |
| bits, quests | always (set) | a quest not in this release's list: aside |
| item | its slot is empty, or already holds it | the first empty slot of its store (a loadout entry: aside); else aside |
| extension | always, each stack to its own slot (2300 + i): GU never sees those slots | a second one, or one whose N doesn't fit its length: aside |

The exact case (GU's slot unchanged since the split: its hash matches) places every record where it was:
`merge(split(x)) == x` byte for byte, tools/modsave.py test. A restored save that still holds added things
merges the same way: what is already there counts once.

## The equipment pair (entries 2000..3999, My Sets 40..199)

The equipment box holds 4000 entries on PC and emulators (notes/equip-box.md: the gate, 2000 on a Switch); GU's slot
keeps its 2000 (0x62EE). Entries 2000..3999 live in two files per character, `mhgu_de_<slot>_eq0.bin` and
`_eq1.bin`, written alternately, each in its own commit just before GU's save (not in GU's commit: no file of 72 KB
goes into a Switch's journal, and the pair never depends on the main file being written). The main file and its
records are unchanged. Since #91 the pair also keeps My Sets 40..199 (notes/equip-box.md "200 sets"): GU's slot keeps
sets 0..39.

| Offset | Size | |
|---|---|---|
| 0 | 4 | "MHEQ" |
| 4 | 2 | version: 2 with sets stored, else 1 (a file without sets is the same as before the sets); a reader refuses any other: never merged; overwritten only as the file not taken while the slot names a valid one, as a torn file is. A reader from before the sets refuses version 2 the same way: the slot's pair blocks, nothing is damaged |
| 6 | 2 | flags, 0 |
| 8 | 4 | bytes used, header included |
| 12 | 4 | FNV-1a 32 of bytes 0..11 and 16..used (plain: no reader before this magic exists to refuse it) |
| 16 | 4 | link ID (the character's, as in the main file) |
| 20 | 4 | sequence: the pair's own counter, + 1 at each pair write, named by GU's slot (24 bits) |
| 24 | 2 | N: the last entry holding any byte + 1 (0..2000) |
| 26 | 2 | S: the last of My Sets 40..199 not all zero + 1 (0..160; 0 in version 1) |
| 28 | 4 | 0 |
| 32 | 36 N | entries 2000..2000+N-1, each the 36 B of GU's own file layout (the saver 0x14b1c4: 2, 2, 2, 6, 24 B) |
| 32 + 36 N | 136 S | My Sets 40..40+S-1 in sEquipBox's layout (+0x2a 7 x u16 box index, +0x38 7 x 3 x u16 decoration copies: GU's file has the same bytes 6 later); a set all zero is not stored, the loader gives it GU's default. In practice S is 160 from the first save of a loaded character: GU's default (0x147250) names the set, so none stays all zero (Recomp, 2026-12-18: 21,792 B files) |
| 32 + 36 N + 136 S | | bytes records (kind 3 of the main file: u32 offset, u16 n, the n original bytes, the n bytes GU's slot got): the box indexes past 1999 GU's slot lost, below |

Each file is created at 104 KiB (`EQ_FILE_SIZE` 0x1A000; the largest is 104,650 B: 72,032 of entries, 21,760 of
sets, 10,858 of records) and only the bytes in use are written. A write never extends a file: one from before the sets
(96 KiB) is deleted and created again at the new size when it is the file to write (savefile.c write_path; it is
never the file taken). An empty pair (N = 0, no record) is 32 B: it is written when a character that had
a pair has nothing past 1999 any more.

**No index past 1999 in GU's slot.** Vanilla GU's player loader takes an index past its box as a null entry and
copies it (0x2755f0 -> 0x143894, which returns 0 past the size and for 0xFFFF; the loader tests 0xFFFF first and
copies an empty entry then, C), and a core from before the pair has a 2000-entry box. So the pair's split (run on the
slot as packed, before the main split) replaces every index past 1999 and keeps the originals in the pair file, never
in the main file (the main file may not be written at all: "full", one file per commit, and a release before the pair
would put its bytes records back):

| Where | GU's slot gets |
|---|---|
| worn armor and talisman (0x23B39 + 2k, k = 1..6) | none (0xFFFF) |
| the worn weapon (0x23B39) | as for an added weapon: a vanilla weapon below 2000 of its class, else of any class, else a starter weapon (class 1, ID 1) in the first empty entry below 2000 (a bytes record of that entry); with none of those (the first 2000 full, none a vanilla weapon), none: the loader takes 0xFFFF as an empty entry (C), where the main split's added-weapon case stays "full" |
| the weapon class (0x240, 0x23B47) | the replacement's class (unchanged for none) |
| the slot header's copy of the replaced weapon (0x10C + 4) | its replacement (the starter, or the vanilla weapon without added jewels); armor and talisman keep their copies: GU's own pieces, which the slot select draws before any merge (the main split cleans added ones) |
| My Sets (0x208C8 + 0x88 s + 0x30 + 2j) | none, and the decoration copies (+0x3E + 6j) zero |

One record per changed field, so each goes back alone. The pair's split makes the link record when the slot has
none (state "full", generation 0: a character whose only mod data is past 1999 has no main file; "full" keeps a stale
main file from ever being merged, here and in older releases) and writes the name. The main split then never sees an
index past 1999 (and never touches one: it tests `< 2000`); it keeps the name, and its slot hash includes it.

**The merge**, after the main merge (the main merge's `moved` never applies past 1999): each record goes back where
GU's slot still holds what the split gave it; where it holds something else (the player changed it on a Switch or
without the mod) GU's wins. The entries go to the box's own indexes 2000.., which GU never sees, the sets to sets
40..; a set's index below 2000 of a piece the main merge put back at another entry follows it, as the main merge's
own sets 0..39 do (only when that merge ran on this slot in the same parse).

**Which file**: the valid files of the slot's link; the one whose sequence GU's slot names; else the newest (no name:
a release before the pair saved the slot; a name no file has: an older GU save restored); none when the slot has no
link record (a new character over a deleted one's files: their link differs too). A name in no valid file while one
file can't be read (damaged, or a newer version: it may be the named one) blocks: that slot's pair is neither merged
nor written this session. The next write goes to the file not taken, with a sequence past every one seen (and the
name); it is written when its content differs from the file taken, or when the file it overwrites is newer than the
one taken (a leftover whose GU save never committed: overwritten at the next save even when nothing changed, so the
newest file is always one a GU save named).

**A save** (gate on, a slot packed): (a) the pair's split; when it is to be written, the file not taken gets it and is
committed; (b) GU writes `system` (and the main file in the same commit) and commits; (c) `system_backup` the same.
The slot names the new sequence from (a) on, in both GU files (same image).

| The game stops | On disk | The next load takes | |
|---|---|---|---|
| before or during (a) | the other file old or torn, both GU files name S | S (a torn file fails its check word) | the last complete save |
| between (a) and (b) | S + 1 written, never named | S; S + 1 is a leftover, the next save overwrites it | the last complete save |
| during (b) | GU's commit is whole or nothing | S or S + 1, as `system` names it | consistent |
| between (b) and (c) | `system` names S + 1, `system_backup` S | S + 1; `system_backup` (read when `system` is damaged) S, untouched until the next save's (a) | each GU file with its own pair |
| after (c) | both name S + 1 | S + 1 | the new save |
| the pair could not be written at (a) | GU's slot gets the replacements, keeps naming S | S | logged: entries changed since S are in no file (the live box keeps them for the next save); its records apply where they still match |

Around a save:

- The title's re-pack of all three slots (0x3e7f90 / 0x3e8254): a pair is written only when its content changed.
- The main file "full" (not written, or a second file in one commit): the pair does not depend on it; GU's slot has
  the replacements in every state.
- A Switch (gate off): the pair is never read, written or deleted; the name stays in the link record (written with
  the name kept), the replacements stay in GU's slot (a Switch never had an index past 1999); back on PC the named
  file is taken and each record goes back where GU's slot still holds the replacement.
- The mod removed: GU copies the reserved block raw, so the name survives vanilla saves; with the mod back, the named
  file. An older core writes zeros to the name: the newest file is taken, which is right because an older core can
  neither see nor move entries past 1999. Wrong only if a crash between (a) and (b) is followed by an older core's
  save before any save of this one (the leftover is then the newest).
- An older GU save restored next to newer pair files: exact when the save is one pair write back (two files); older,
  the newest (best effort: a piece moved since may show twice, none is lost; JKSV restores every file of the save, so
  this needs a hand-copied `system`).

**The installer's view** (installer/core/src/saves.rs `open_view`, `apply`): GU's slot with its main file merged as
before, then `eq_pick` on GU's slot as on disk with the two files beside the opened file (a file that can't be read,
or a blocked pick: the save is blocked, as for a damaged main file), the taken file merged into the view after the
main file. Its entries 2000..3999 are kept beside the view, and the steps, the cleaning and the removal counts run
over all 4000 entries as they ran over the first 2000. A character it writes gets the pair's split on the view first
(before the main split, with the main file's link ID); the pair's file goes to `to` with `seq` when its content
(bytes 24..) differs from the taken file's or `to` is a leftover, padded to `EQ_FILE_SIZE`, into every copy's folder
before the main file and GU's; otherwise the slot names the taken file. The taken file is never written; nothing past
1999 and no pair: no file. A character the installer has nothing to do for keeps every file as it is (a leftover
included: the game overwrites it at its next save). Both pair files of each slot go into the backup. A Switch's save
(an SD card's JKSV / Checkpoint backup, the only Switch saves the installer finds) has no pair, as the game there has
none: nothing of the pair is read or written, and the new backup folder holds the original's pair files as they were.
At removal the pair files stay (GU's slot only holds valid indexes). An installer before the pair never reads, writes
or deletes them; its writes zero the name (the newest is then taken), but its steps and cleaning miss entries 2000..:
the release with the 4000-entry box raises `installer_min`.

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
- A slot whose file could not be read, checked (a damaged file, or one of a newer format) or merged this session
  never gets its file overwritten: every save until the game closes leaves slot and file as they are.
- The first split of a character from before 3.0.0 (no link, no file) first copies GU's `system` as it is on disk to
  `system_premigration`, once (an existing copy is kept). GU imports no free-space call, so the copy is tried:
  where the save's size is enforced (a Switch) creating it is expected to fail (not verified), and the split goes on without it.
- The first save of a character whose box held weapons from before the trees (#108: each step of a ported line was a
  weapon of its own; the load turns them into their tree's level, module/gear.c gear_tree_entry) first copies the
  slot's file and the newer file of its equipment pair, as they are on disk, to `mhgu_de_<slot>_before_trees.bin` and
  `mhgu_de_<slot>_eq_before_trees.bin`, once (savefile.c trees_backup).
- The Item Box's slots 2300..4599 (module/itembox.c, notes/item-box.md): every pack serializes the live character
  (0x3e0ea4 -> 0x3e75f8, C), so the pack copies the live box's slots 2300.. for the slot packed, but only when the
  live box is that slot's character: the slot parsed last (every box load is a slot's parse: the loader 0x19a4ec has
  one caller, 0x3e77b0, called only from the parse 0x3e0db8, C), or a new character (GU's new-character init
  0x198da8, one caller 0x5217d0, entry hook: slots 2300.. cleared, the live box claimed by the next slot packed).
  Any other slot packed keeps what its own file holds for it (the slot, before GU packs it, linked to that file:
  "split", or state 3 of the file's generation), else none. The write gives them to the split, and takes the slot
  packed last first (one file per commit). The parse's merge hands the file's extension to sItemBox's loader (0x19a4ec
  entry hook), which clears slots 2300.. (the last character's) and lays it there before GU reads slots 0..2299.
- A slot left "full" (a second file in one commit, a file write that failed) with stacks in slots 2300.. gets state
  3: when its file on disk already holds the same extension, the link names that file's generation; otherwise the
  next write of the same image (GU's `system_backup`, its own commit) writes the slot's file (the full split of the
  slot as packed, extension included) and the link names that generation. The parse of a state 3 slot lays only
  that file's extension, nothing else (GU's slot holds the rest). The extension laid is the one packed with GU's
  slot, so nothing in it can be in slots 0..2299 too. Left: when that write fails too, or the game stops between
  GU's two writes, the slot names a generation no file has: slots 2300.. of that save are empty at the next load
  (logged at the save; never duplicated).
- A slot whose file was not read this session (left as it is) keeps its slots 2300.. out of that save: the log says
  how many stacks; the live box keeps them for a save that writes the file.
- The equipment pair (module/savefile.c, module/equipbox.c, notes/equip-box.md "Built"), only with the gate at 4000
  entries and its buffers allocated (681,216 B from sEquipBox's heap at the first read; no room: 2000 entries, no
  pair this session): GU's read takes both files of each slot and keeps the one `ms_eq_pick` takes for the slot as
  read; a file that exists but can't be read, or a blocked pick, blocks that slot's pair until the game closes
  (neither merged nor written, that character's box at 2000 entries). The pack copies the live box's entries 2000..
  for a slot of the live character (the item box's rule), else the slot's taken file's entries. GU's write runs the
  pair's step for every marked slot before any main file: the link record as it was before (D10's test), the pair's
  split, the file not taken written and committed alone when its content differs from the taken file's or it is a
  leftover, then the slot gets the replacements and names the file holding its entries (the old name when nothing was
  written or the write failed); the main files follow and stay in GU's commit. The parse merges the pair after the
  main file (its journal after the main one, one restore) and hands the entries to sEquipBox's loader hook. With the
  gate off nothing of the pair is opened, written or deleted.

## In the installer (2.1.0)

The release's manifest carries the quest list (schema 2 `save_format`, the core's list). Each character is read as
the game sees it (its file merged in when the game would merge it: linked and "split", or beside a restored backup
that still holds added things); migration steps and the cleaning of a monster that leaves work on that view. A
character the installer changed, or whose GU bytes still hold the mod's things (a save from before 3.0.0, a "full"
one, a restored backup), is written split, the file padded to `FILE_SIZE` (the game writes into it and never grows
it), into every copy's folder, before GU's files; every copy of both is in the backup first. A character with
nothing to do keeps both files as they are. A file that is damaged or of a newer format blocks its save (never
overwritten). notes/installer.md "Saves". The extension record (the Item Box's slots 2300..) is read with the merge
and written back with the split (a state 3 character: from its named file only, with no other merge); a migration step's item moves and the cleaning's item removals apply to its stacks
too (a removed stack leaves an empty slot: the game's sort closes it). The equipment pair: "The installer's view"
above.

## Tools

`python3 tools/test_modsave.py [SYSTEM ...]` runs the three implementations on a synthetic slot and on the saves given
(the installer's through `mhgu-de-cli modsave`, built with cargo). `python3 tools/test_savefile.py` runs savefile.c's
hooks with GU's pack, parse and writes modelled around them: the Item Box's slots 2300.. through another character's
load, a new character over a deleted one's file, the title's re-pack, the "full" paths and failed writes. `python3 tools/modsave.py check SYSTEM` lists the
added things a GU file still holds; `unpack FILE` prints a mod file (or a pair file)
as text and `pack TEXT OUT` turns that text back into a file; `split` and `merge` work on copies. The equipment pair:
`tools/modsave.py test` and `tools/test_modsave.py` (the three implementations) run the pair's split on slots with
worn gear and My Sets past 1999 (each worn weapon fallback), the main split on top of it, both merges back, GU's
change winning, and every case of the crash table and around it through `eq_pick`.
