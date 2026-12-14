# Palico gear (GU tables, the forge, the ported sets)

The ported Palico gear: 4U's sets and weapons of Dalamadur (High Rank and G), Monoblos and Gogmazios, in the palico
package (allocations.toml `[[shared]] palico_gear`, `shared/palico/tools/gear_palico.py`). Its port rules are in that
tool's docstring. C = confirmed, S = strong, G = guess.

## GU tables

| Table | File | Records | Record |
|---|---|---|---|
| otArmorData | loc/arc/resident.arc, v5.0 | 527 sets (0..526) | 33 B |
| otWeaponData | loc/arc/resident.arc, v3.0 | 509 weapons | 31 B |
| otArmorCreate | arc/facility/blacksmith.arc, v1.21 | 526 rows | 36 B |
| otWeaponCreate | arc/facility/blacksmith.arc, v1.21 | 508 rows | 36 B |

- A set is head and body in one record (C: reflection names of cOtArmorBase at GU main 0x15545cf: mModelID,
  mHead/TorsoDefense and resistances, mSeType, mBaseColHelm / Body). otArmorData: +0 u32 ID, +4 u16 sort (a
  permutation of 0..526, C), +6 u8 model (4U's number: 498 of 503 named sets have otomo/mod/<model>/{h,b}.arc, C),
  +7 rarity - 1 (Low 0..2, High 3..6, G 7..9 by recipe scrap tier, C), +8 u32 price, +12 / +13 1 and 1, +14 u16 head
  defense, +16 5 x s8 head resistances (F W T I D), +21 u16 torso defense, +23 5 x s8 torso resistances, +28 u16 sound
  type (S, mSeType), +30 1, +31 / +32 default colours (S, mBaseColHelm / Body).
- otWeaponData (C: cOtWeaponBase names): +0 u32 ID, +4 u16 model (otomo/mod/<model>/w.arc, 499 of 509), +6 0 cut / 1
  blunt (4U: 1 cut / 0 blunt), +7 sharpness colour, +8 element, +9 mSpType (independent of cut / blunt and +20: no 4U
  source, G), +10 u16 attack, +12 s8 affinity, +13 element value, +15 u16 boomerang attack, +17 s8 boomerang
  affinity, +18 boomerang element value, +20 4U record +12 (equal on every pair, C), +21 4U record +13 on 95 of 120
  pairs (multiples of 5, a defense bonus: G), +22 rarity - 1, +23 u16 sort (a permutation, C), +25 u32 price, +29 sound
  bank otomo/wp_se/<n>.arc (= the model on 422 of 499, C).
- Create rows (rOtEquipCreate, both files): +0 u32 set / weapon ID, +4 u16 unlock (2 = listed once any of +6 / +8 /
  +10 is obtained: a monster set's scrap and two of its materials of the rank, C), +12 3 x {u16 item, u16 count} the
  head (weapon) recipe, +24 the same for the body (zero for weapons).
- Texts: otArmorData_<lang> (internal name otArmorData) 4 strings per set: head name, body name, head description,
  body description; otWeaponData_<lang> 2 per weapon (resident_<lang>.arc).
- Classes (weapons4u.gu_class, the shared generated loader): rOtArmorData load 0x12de0c (exit 0x12de48),
  rOtWeaponData 0x12e2e0 (0x12e31c), rOtEquipCreate 0x4c57f8 (0x4c5834, both create files); module/gear.c appends at
  those exits. Getters 0x12dff8 (armor), 0x12e4cc (weapon), 0x4c59e8 (create) answer null past the loaded count (C);
  their only callers are the equipment manager (0x13c3e0, 0x13c898) and the forge (0x73e85c..0x73fb54).

## The forge

- List builder 0x73f0e4: walks the create rows of the armor (this+0xd60) or weapon (this+0xd64) table up to the loaded
  count and lists the rows whose listed bit is set, as u16 row indexes at this+116 (0x41e bytes cleared to 0xff: 527
  entries; it stops once the count passes 526, C). GU has 23 armor rows that are DUMMY or blank and never listed, so
  503 + the 4 ported rows fit.
- Listed bits: 0x524b04(user, kind, row) reads user + 0x27a8 + 204 x kind, kind = category - 22 (0 head, 1 body,
  2 weapon: 3 x 204 B end at the next array 0x2a0c, S); each kind holds three 68-byte arrays (0x27a8, 0x27ec, 0x2830):
  544 rows. The ported rows (armor 526..529, weapons 508..511) fit in GU's arrays; room is left for 14 more armor and
  32 more weapon rows before the mod's store would be needed (module/gear.c LISTED_BITS for hunter armor).
- Counts written in the forge code: `movw #0x20e` at 0x73f12c and 0x73f1cc is the list's bound, not a table count.
  0x3e8db4 and 0x4e6528 (`movw #0x1fd`) return fixed prize gear IDs; the `movw #0x20f` / `#0x20e` / `#0x20d`
  arguments of 0x55bc4c are text lookups.

## Models and sounds

- GU keeps 4U's Palico model numbers (C: armor +6, weapon +4 as above; the MHGU-Modding wiki's Palico-IDs page). GU
  dropped models 63 (Dalamadur), 92 (Monoblos) and 94 (Gogmazios): no otomo/mod/063, 092 or 094 folder, so the ports
  use 4U's numbers.
- 4U keeps a weapon's sounds in its o_weNNN.arc (otm_wpNNN up / down waves, SBK, SRQ); GU puts them in
  otomo/wp_se/NNN.arc (neko_wpNNN waves, SBKR, SRQR). GU still ships wp_se/063.arc (generic swing sounds, used by no GU
  weapon); 092 and 094 are missing.

## Still to do

The sets and weapons are data only. Before they can ship: the model arcs otomo/mod/{063,092,094}/{h,b,w}.arc (a
converter on tools/armor4u2gu.py's rules with a Palico template index from Capcom's same-number pairs), the sound
banks wp_se/092 and 094 (tools/wsnd4u2gu.py with a Palico template), and the save split for Palico gear (the Palico
box, types 22..24; Palico sets; each Palico's worn gear; the forge bits past GU's rows: notes/mod-save-format.md).
