# Appending items past GU's 2991 (core)

The DUMMY materials 2977..2990 are used up (Gogmazios, Tigerstripe Zamtrios) and Dalamadur needs ~30 items.
Decision: every new item is APPENDED from 2991 upward, not placed in GU's other DUMMY slots. GU = MHGU 1.4 main
offsets. Facts below are read in code / data unless marked "probably" (strong inference). Site scan script:
dump/scratch/dalamadur-session/sites.py.

## The table
- rItemData (table\itemData, loc/arc/resident.arc): f32 21.3, u32 2991, 44-B file records, 56-B memory records. It
  is a standard generated table class (gu_class('rItemData', 0x41aa6666) -> load 0x192340, alloc 0x1848f8,
  free 0x184934, ctor 0x184960, parse 0x185694, element 0x38, exit 0x19237c), so module/gear.c tbl_append grows it
  from a TBLA block like the gear tables. The exit 0x19237c is already items.c's hook: it appends first, then
  applies the DUMMY patches.
- Text: itemData_<lang> GMD (name 2k, description 2k + 1): TXTA append (gear.c gmd_append).
- No other table in resident / resident_<lang> / blacksmith / facility arcs has 2991 entries (probably: a scan of
  54 arcs).

## Code that knows the count: 44 `movw rX, #0xbad / #0xbae / #0xbaf` sites (no literal-pool copies)
| class | sites | action |
|---|---|---|
| bound (`id - 1 <= 2989`, or a loop over all IDs) | 0x1943d8 (obtained set), 0x19440c (obtained clear), 0x6f3df8, 0x6f90f4, 0x6fa504, 0x6fa7ec, 0x6fba28, 0x6fcebc, 0x6fcf98, 0x6fcfb0, 0x6fd020, 0x6fd0e0 (#0xbae: `id - 1 < 2990`), 0x6fd19c, 0x7054e8, 0x709438, 0x7094ec, 0x7094f4, 0x72f2b0, 0x72f890, 0x72fa24, 0x72fbf4, 0x744394 (loop 0x744370 over every ID: category-49 items obtained), 0x78d9e4 (`r1 - 81 <= 2989`, r1 = item + 80) | raise by the appended count |
| per-item buffer | 0x199ae4 item box sort/merge: u32[2991] on its stack at sp+8 (frame 708 + 11264, `__aeabi_memclr8` 0x2ebc at 0x199b78, loop end 0x199c08), indexed by the box's IDs without a bound, then a bubble sort reading each ID's record (null past the table): replaced, see below. 0x3839bc: heap byte buffer of 2991 (alloc size 0x383f38, count stored at +0x168 by 0x383fd8, reuse check 0x383f14 / 0x383f78 #0xbae, 0x383f88, memset 0x383f9c) | resize together |
| keep | 0x19a504, 0x19a578, 0x19e0c0, 0x19e198 (0x3df1b8(stream, 2991) = the bit width of the saved IDs, 12 bits while IDs < 4096, probably); 0x198838 (MHX save import: 1949 old IDs mapped by 0x6aa9b8, 0xbaf = no match, probably); 0x385288, 0x3887c8, 0x388868, 0x388908, 0x3889a8, 0x389dd4, 0x38a040, 0x38a094, 0x38a344 (static u16 item lists terminated by 0xbaf) | sentinels: never change |
- Other `0x2ebc` hits (0x7008f0, 0x701210, 0x701ed8, 0x70b380, 0x70b4b8, 0x8622c8, 0x863280, 0x86ba34..bc) are
  probably struct field offsets next to 0x2eb8 / 0x2ec4.

## Save (MHGU_Editor docs/11-save-map.md)
- Items obtained: sItem +0x9c, 94 x u32 = bits 0..3007; the Combination List order follows at +0x214. Setter
  0x1943d4 / clear 0x194408 (both bound to 1..2990), test 0x19443c (no bound). IDs 2991..3007 fit the map; IDs from
  3008 go to the extension below through hooks on all three.
- Extension: sUserInfo (global 0x1897f78) +0x3684..+0x43f8 is reserved: zeroed by the initialiser 0x51cb08, copied
  by the saver / loader, read by nothing else (D in the editor's map). The mod's bits for IDs 3008.. live at its
  start.
- Item box slots store 12-bit IDs (<= 4095); the pouch and lists store u16.
- Without the mod a save holding appended IDs meets unknown items (behaviour not checked: release-note warning).

## Implementation (core; nothing changes while no monster appends items)
- allocations.toml: a monster appends `[monster.append] items = n`; its `items` range must be [2991 + the earlier
  monsters' appended count, + n - 1] (tools/alloc.py checks). alloc.h: PORT_ITEM_COUNT = 2991 + all appended.
- Records: the monster's TBLA block for `table\itemData` (class tuple from gu_class above, 44-B file records,
  base = 2991 + earlier appends); items.c item_data_loaded_c runs gear_tables_loaded on the item table before the
  DUMMY patches. Texts: TXTA `itemData` (2 strings per item, base 2 x that count).
- module/build.py item_patches(): every bound site + the 0x3839bc buffer raised by n; each original word asserted.
  Hooks obtained_set / _clear / _test (REPLACE) at 0x1943d4 / 0x194408 / 0x19443c (items.c): IDs < 3008 GU's map,
  IDs from 3008 sUserInfo +0x3700 (512 B = IDs 3008..7103).
- Item box sort 0x199ae4 (Y in the item box; 4 other callers): REPLACE hook item_box_sort (items.c), the same merge
  (stacks of 99, then the rest, per ID) and order (record +0x10 ascending, count descending, stable) on static
  buffers for every 12-bit ID; stacks of IDs past the table follow in ID order, kept. Ruled out: raising its frame,
  clear size and loop end by n (the earlier approach). An ID past the table still wrote past the array, onto the
  saved registers (seen in game: a box holding a WIP branch's materials 3048..3054 with 3048 items froze on Y, then
  crashed in the caller 0x71693c on `this` + 5), and an odd n left the array 4-aligned for `__aeabi_memclr8`.
  Since the 4600-slot Item Box (notes/item-box.md) the hook is always installed, appended items or not.
- Equipment box sort 0x142268: one key per box entry from the gear record (0x13c208: null past a table's live
  count, read as key 0), then a quicksort 0x149560 of (key, index) pairs: no per-ID array, nothing to patch.
- Checked: simulated n = 30 gives 31 patch words; the real build (n = 0) installs no item hook or patch.
- Shared packages: a [[shared]] entry with `items` + `[shared.append] items` (the frenzy package's Pure Frenzy
  Crystal 3070) has a data file of its own, nativeNX/mhgu_de/<name>.bin (shared/<game>/<name>/gen, header em_id 0),
  loaded by port.c as data index PORT_N + k. Order (tools/alloc.py data_entries, port.c port_data_order): its records
  come right after those of its `append_after` monster, before any later monster's, in every appended table and in
  TBLA / TXTA application, so a monster added later appends after it and no shipped ID moves. The file ships in core
  like the monsters' (release.py: the item bases chain through every data file, so all are present whatever packages
  are installed). The installer's save cleaning is per monster package only: removing the frenzy package keeps the
  item (its record stays in core).

## Categories (material categories and armor provisions)
- itemData mCategoryValue (file +0x1b, memory +0x24) and mCategoryType[8] (file +0x1c, memory +0x26; field names from
  GU main's reflection strings at 0x1557ba1). mCategoryValue is the points a material adds to a provision (scrap 1,
  scale 2, Hyper 3, plate / gem 9); mCategoryType lists the categories the material counts as. Every GU material in
  no category has value 0 (1112 of 2990 items).
- rItemCategoryTypeData (loc/arc/village/common.arc table\itemCategoryTypeData): 338 records of 7 B {u32 id, u8 icon,
  u8 colour, u8 rank 0 Low / 1 High / 2 G}, a monster's three in a row whether used or not (Gravios' Low holds no
  item). Class (weapons4u.gu_class): load 0x191e68, alloc 0x186194, free 0x1861d0, ctor 0x1861fc, parse 0x186460,
  element 12 (rank at +0xa), exit 0x191ea4. Names itemCategoryTypeData_<lang> (village/common_<lang>.arc), one per
  record: the bare monster name ("Rathalos"; chT / chS "<monster>素材").
- Use: armor recipe provisions only, armorCreateA0x +26 {u16 category, u8 points}, e.g. "Rathalos (G) 10 points";
  no weapon create record has one. 18 monsters' categories and Hyper are named by a recipe; most (Valstrax, Nakarkos)
  by none.
- Lists: 0x194fc4 (tail-called by the item manager setup 0x197990, after its category table load) scans every item
  record up to the table's live count (appended items included) for each category 1..337 (`movw #0x152`, 0x1951e0),
  collects the IDs in a 128-entry u32 stack buffer (sp+20..+532, no bound check: a category must hold fewer than 128
  items; GU's largest, Hyper G, holds 115), then stores a u16 list at mgr+0x414+8g, count +0x418+8g.
- Readers, all in the smithy: 0x6fcc7c (a provision's choice list: the obtained items of the category with their box
  counts), 0x700494 / 0x700b90 / 0x701c58 / 0x702230 / 0x70ab80 (the provision shown once any of its items was
  obtained, 0x19443c). Each first checks `id - 1 <= 336` (0x6fcc40, 0x700478, 0x700b78, 0x701c3c, 0x702218, 0x70ab68);
  the category record through 0x194fbc (its rank byte), also at 0x6f55e0 / 0x6fa5f0.
- Ported (tools/items4u.py category_types; the maintainer's decisions of 2026-12-14): a subspecies' materials and
  scraps (Monoblos' too) count as their base species' at their rank (G from the rarity byte 7, else High), with GU's
  family category on the materials where the base's carry one (Rath; GU's scraps carry none); the DUMMY-slot items of
  Gogmazios and Tigerstripe through their ITEM record (items.c). Gogmazios and Dalamadur (Shah's materials too) have
  their own categories, appended 338..343 (allocations.toml item_categories, items4u.category_sections, gear.c
  gear_item_category). The Apex and frenzy items have none.
- The own categories are data only: no recipe names them, and the lists stop at 337. A recipe that needs one also
  needs the builder's bound raised, lists past the manager's array (a hook storing them elsewhere) and the 6 smithy
  bounds; every GU function a patch touches then runs in Recomp's interpreter (the smithy slowdowns of #30), so that
  step waits for such a recipe and a Recomp measurement.
