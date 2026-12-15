# Palico gear (GU tables, the forge, the ported sets)

The ported Palico gear: 4U's sets and weapons of Dalamadur (High Rank and G), Monoblos and Gogmazios, in the palico
package (allocations.toml `[[shared]] palico_gear`, `shared/4u/palico/tools/gear_palico.py`). Its port rules are in that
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

- List builder 0x73f0e4: walks the create rows of the weapon (this+0xd60, mode this+0x3e = 0) or armor (this+0xd64,
  mode 1 head, 2 body) table up to the loaded count and lists, in row order, the rows whose listed bit is set, as u16
  row indexes at this+0x74 (0x41e bytes cleared to 0xff: 527 entries; it stops once the count this+0x5c passes 526, C).
  The list's only readers are the page fills (weapons 0x73f3e0, armor 0x73f5fc: 8 entries at this+0x74 + 16 x page,
  bounded by the count; a row without a recipe for the part is skipped and its slot stays blank) and the pager widget
  at this+0x744, which gets the count (0x73f2d8, C). GU's unlock pass lists a part only with a recipe (0x73ec34, C),
  so a GU-made save lists at most 501 head and 523 body rows. A save with every bit set (a save editor's) lists all
  526 armor rows, which fill the list: GU then shows blank slots for its body-only sets under Head, and only the first
  ported row fits. The module replaces the builder (module/gear.c ot_forge_list) with the same walk into its own list
  of 544 entries, the rows a kind's listed bits hold, and points both page fills at it (ot_forge_wpage / apage).
- Listed bits: 0x524b04(user, kind, row) reads user + 0x27a8 + 204 x kind, kind 0 weapon, 1 head, 2 body (C: GU's saves
  set 508 rows in kind 0 and 526 in kinds 1 and 2; 3 x 204 B end at the next array 0x2a0c, S); each kind holds three
  68-byte arrays (0x27a8, 0x27ec, 0x2830): 544 rows. The forge sets them as it builds its list (0x73e858): a row not
  listed yet that passes the unlock check 0x740448 gets its listed bit, and the first time also 0x27ec and 0x2830 (C).
  0x2830 is the NEW mark, by create row (the list entry's +0x10d6), cleared when the row is picked (0x73f8a4, C). GU's
  save keeps 0x27a8 and 0x2830 of each kind (serializer 0x51d764, loader 0x51e27c), at slot 0x4447 + 136 x kind; 0x27ec
  is not saved (C). The ported rows (armor 526..529, weapons 508..511) fit in GU's arrays; room is left for 14 more
  armor and 32 more weapon rows before the mod's store would be needed (module/gear.c LISTED_BITS for hunter armor).
- Counts written in the forge code: `movw #0x20e` at 0x73f12c and 0x73f1cc is the list's bound, not a table count.
  0x3e8db4 and 0x4e6528 (`movw #0x1fd`) return fixed prize gear IDs; the `movw #0x20f` / `#0x20e` / `#0x20d`
  arguments of 0x55bc4c are text lookups.

## Models

- GU's Palico models are remakes of 4U's, not conversions (C: on the 80 same-number pairs of each kind no material
  name is shared; 72 of 80 bodies have another skeleton): they give no 4U -> GU material pairs, so the ports take
  their materials from the player armor index (tools/armor4u2gu.py). The skeletons agree: 4U's bone IDs, parents and
  rest positions are a subset of GU's (GU adds the feet, 11 and 13; rest positions differ by 0.01).
- GU keeps 4U's model numbers (armor +6, weapon +4), and dropped 63 (Dalamadur), 92 (Monoblos) and 94 (Gogmazios):
  no otomo/mod/063, 092 or 094 folder, so the ports use 4U's numbers.
- 4U draws a whole base cat under every piece: data/otomo001..006.arc, one per coat (C: mesh groups 0..10 body and
  head regions, 20..22 ears, 30..65 eyes, 70..72 tails, 100 a proxy). Two u16 tables right after the helm records
  hide parts of it per model: 0xf5af60 (helm) and 0xf5b044 (body), models 0..113, 0x3fff for model 0 (no piece) in
  both (C: the layout; S: the meaning). Bits 0..10 = groups 0..10, bit 11 the ears, bit 12 the tail, bit 13 the eyes.
- GU has no base cat (C: otomo/mod/skin/NNN.arc holds a coat's texture and MRL, no model). Each helm draws the face
  and each body the fur with coat-tinted materials (type 2, common\o_skin000_BM); model 000 "(None)" is the bare cat
  (h: the face, b: the fur). Ears, eyes and tail are separate models (otomo/mod/ear, eye, tail) shown per the piece's
  XFS (InfoType 1 helm / 2 body, 32 entries of mDispFlag0 / 1; the entries are per ear or tail type, S: model 110's
  and bodies 12, 27, ... differ only in entries 0..4, GU's five ear and five tail models). mDispFlag0 bit 0 = ears,
  bit 2 = tail, mDispFlag1 bit 1 = eyes (S: on the models both games have, Capcom's flags follow 4U's masks: ears on
  49 of 49 helms, eyes on 19 of 20, tail on 15 of 15 bodies with no false positive).
- The 4U base mesh does not fit GU's coats (C: 4U's and GU's coat textures are laid out differently, no
  correlation), so a ported helm carries 000/h's face and a ported body 000/b's fur, less what 4U's mask hides
  (tools/palico4u2gu.py docstring). Checked with headless Blender renders of each set beside 4U's base cat with its
  masks: the same fur shows; GU's coat and tail models are GU's.
- 4U keeps a weapon's sounds in its o_weNNN.arc (otm_wpNNN up / down waves, SBK, SRQ); GU puts them in
  otomo/wp_se/NNN.arc (neko_wpNNN waves, the hit waves of a material class, SBKR, SRQR; the rules and the rebuild of
  GU's own arcs: tools/palico4u2gu.py docstring, `soundtest`). A ported weapon's arc is its pair weapon's (Akantor 019,
  Diablos 009: shared/4u/palico/build.py SOUNDS) with 4U's two waves. GU ships a placeholder wp_se/063.arc (generic
  swing sounds, no waves of its own, played by no GU weapon): the palico package's 063 replaces it, 092 and 094 are
  new.

## Save

Ported Palico gear lives in the mod's own save file, as the hunter's does (notes/mod-save-format.md): the split takes
the Palico box's added pieces (kind 9 records), sets the Palicoes' and the Palico sets' references to them to none,
zeroes them on the card and in a Prowler slot's header copies, and clears the Palico Smithy bits past GU's rows. GU
alone then shows each such part as its empty piece. The merge puts the pieces back and the references follow a piece
that had to move to another Palico box entry.
