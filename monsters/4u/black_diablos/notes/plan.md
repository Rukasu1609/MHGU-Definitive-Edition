# Black Diablos: 4U em100 -> MHGU em007_02 (0x207)

Built on v3.1.1 (core 3.2.0 follows 3.1.1). One PR with Blue Yian Kut-Ku (monsters/4u/blue_yian_kut_ku). Facts are read
in code or data unless marked "inferred" or "guess". The repo tools are named where used.

## IDs
Draft PR #58 (frenzy + Apex) claims quests 11375..11377 (its frenzy quests and Tigerstripe's 11376), file IDs
0x10ac0..0x10cbf (8 Apex entries), registry indexes 151..158 and item 3063. This port therefore uses:
- quests 11378 / 11379 / 11380 (free 113NN: no file, no quest_group entry, not in the catalog, not in main's or #58's
  allocations). Earlier builds used 11375 / 11376 / 11377 for the same three quests;
- file IDs 0x10cc0..0x10cff (Blue Yian Kut-Ku 0x10d00..0x10d3f).
Registry index, Notes entry and appended item IDs follow the [[monster]] order (alloc.py) and stay 151 / 3063..3065 on
main: they move with whichever PR is merged second.

## Identification
- 4U em numbers (4U emName, items4u.msg4u): 99 Diablos, 100 Black Diablos, 101 Monoblos, 102 White Monoblos, 119
  'Diablos' again. Monoblos' plan.md has the same.
- 4U class (tools/a4u.py by_name): no DTI uEm100. Black Diablos runs in uEm099 with Diablos (DTI 0x10b7dd8, vtable
  0xe6a438, slot-44 action dispatch 0x8d41b8: monsters/4u/monoblos/notes/plan.md Phase 0). Monoblos has his own class
  uEm101; Black Diablos does not.
- GU (registry pairs 0x1597ea4): Diablos 0x7 index 114, Bloodbath 0x407 index 115; GU arcs em007_00 / em007_04; no
  Black Diablos name, arc or registry entry. GU's uEm007_00 is GU's port of 4U uEm099 (Monoblos' plan.md: GU kept 4U
  Diablos' animation numbering and many of uEm099's handlers).
- GU variant (tools/variants_gu.py uEm007_00, 236 compares): every variant read compares with 4 (Bloodbath) or 0; GU
  tests no other variant. Upstream: 0x107 = Monoblos. A scan of every variant load in GU main followed by a compare
  finds compares with 2 only in shared AI-condition code tied to other em numbers (0xb21f8: em 2 / Rathalos), none for
  em 7 (inferred). So 0x207 (variant 2).
- 4U species tests (tools/xref.py 4u em 100 / em 99): no compare of the em byte with 100 anywhere. 4U tells Diablos
  and Black Diablos apart by `em == 99` at 0x8cc7f0 (fn 0x8cc724), 0x8d44b8 (fn 0x8d41b8 = slot-44 dispatch) and
  0x8cce90 (fn 0x8ccd94, base not shown to be W); the shared 0x392fb4 (fn 0x392508, a table of many ems) too. In each
  Black Diablos takes the not-Diablos branch. Each branch is resolved under "4U differences" below.
- Motions (Monoblos' plan.md Phase 1): Black Diablos ships em099's banks (no own animation); GU em007_00 keeps 4U
  em099's numbering in banks 0..3.

## 4U differences and GU's class
### Files
em100.arc has 96 entries, 84 byte-equal to em099.arc's (motions, camera, effects, sounds, sound call, attack / hit /
body data). His own: em100_cmd, model em100 (MOD + MRL), textures em100_01..03 BM + NM_MIRROR, em100_04_BM, tail
em100_tail (MOD + MRL). emdata4u: attackdata, hitsize, bodydata of em099 / em100 equal; etd differs in 10 words, emd in
length (9736 / 9728) from 0x934 on; part rows (visibility, emd +0x88) equal to em099's (horn 102 / 2 rank 1 and 103 /
3 rank 2 at part 6, back 104 / 6 at part 0, eyelid 1, tail 101 / 4, eye 5, frenzy 50 / 51). So: his model, textures,
AI table and tuning are his; everything else is GU Diablos' (Black Gravios' layout).

### 4U species tests
1. 0x8cc7f0 (spawn setup): em 99 / 119 only -> size check 0x923fc8 -> setAttackId(1). GU's twin is slot 118's `em 7
   and variant 0` block (0xd34e0c..0xd34e84, size 0xbecf0 -> 0xb1a14(1)); variant 2 skips it as em 100 skips 4U's:
   nothing to do. GU's same block also sets +0x1b0 = 0.3 when byte +0x5cb6 == 100 (GU only).
2. 0x8d44b8 (dispatcher tail): both branches store the same value: no difference.
3. 0x8cce90 in 1/5 (0x8ccd94, eating, motions 0x12 / 0x13 / 0x14): 0x93bac0(this, 1, 30) for em 99, 20 for him = the
   eating cost Black Gravios has (its plan.md). GU's 1/5 d3a994 calls 0x9cf7c(this, 1) at d3aa28 (step 2): hooks
   before / after that call, as em005_01_eat_pre / _post.
4. Shared 0x392fb4 (fn 0x392508, a table of ems by kind, em 99 only, kind 2): 0x392508 loads the effect file of a 4U
   story cutscene for one actor; case 52 = d1308_em099, the cutscene of 4U quest 1024 "Harebrained Hell Hunters". No
   4U cutscene casts em 100 and GU has no such loader (monsters/4u/blue_yian_kut_ku/notes/plan.md Phase 1 has the whole
   trace): no deviation.

### GU's variant tests (tools/variants_gu.py uEm007_00)
All compare with 4 (Bloodbath) except four `== 0`:
- slot 118 (above): stays.
- slot 119 d359c0 / d35aa8 (horns: d35d1c >= 2 sets rec+0x3b4 bit 1; 4U has no species test there);
- slot 86 d48404 (shell family preload 112; variant 4 gets 113 / 114, others none);
- slot 132 d39fd8 (parts states: others leave at once, as for Monoblos).
Slots 86, 119 and 132 take variant 0's branch for him (G Crimson's em013_06_alias.c way: the load's offset pointed at
a zero byte; r5 / r8 are only re-read as the variant there). GU's em-7 compares outside the class (0x73ad0 / 0x73e0c,
a hit kind 2 path) take him as Diablos.

### Action numbers
Dispatch emulation (d099.pkl / dgu007.pkl from the Monoblos study): GU's uEm007_00 dispatch keeps 4U uEm099's
numbering. Every (cat, num) his table names reaches GU's twin handler with 4U's parameters (7/22..25 =
0x8ce0a8(0, 0, 1..4) -> d3feb8(0, 0, 1..4); 7/19 7/20 7/33..38 7/43 = 0x8cf7d8 / 0x8cf4c4 -> d42c8c / d425a8, same
r1..r3), except 1/20, 1/23 and 2/17, which GU ends at once (0xca10c).
- 1/20 / 1/23 sit only in 4U's rest group 16 (GU's group 16 is empty).
- 2/17 (0x8cbbc4, motions 0x20f -> 0x27 -> 0x18: a charge start that dives into the sand, then 0x8d607c's sand
  bursts) is in his g1 s58 (from his main selector g0 s4), followed by his burrowed scripts s66 / s69 / s71 / s74. GU
  dropped it from Diablos (GU emptied em099's s49 / s54, the scripts with 2/17 / 2/18). Ported in C: slot-125 hook for
  his ID; 0x8d6740 returns 0 for em 100.

### AI table
em100_cmd: groups 25 / 82 / 4 / 1 / 1 / 2 / 1 / 0 / 2 / 1 / 0 / 1 / 1 / 1 / 0 / 0 / 1 / 0 / 4 / 0 / 1 / 0 / 0 (GU's
Diablos 27 / 141 / ... / g7 2 / g10 3 / g16 0). Selectors s0..s14 his (s5 / s6 and s15..s24 empty); of group 1, 54
scripts equal em099's, 8 equal up to call numbers, 48 his own. 4U-only ops only in g0 s1 (area move), g0 s2 (patrol),
g1 s12 (stage switch).

Build (Tidal Najarala's cmdtbl):
- his table, em-only 100;
- GU's g0 s0 / s1 / s2 / g20 s0 (variant-2 bodies, i.e. the op-0x92 else bodies);
- g1 s12 his with stage cases 13 -> 250 (GU's), 17 / 18 -> 5;
- group 16 GU's (empty);
- group 7 `a6 ff` x 2 (GU's empty form: 4U em100 has no group 7; GU's holds GU-only moves 7/95 7/103 7/200 ...;
  Monoblos took GU's). Open: which event picks group 7 (the log names `script g7`);
- GU's extra entries appended (g0 s25 / s26, g1 s82..s140 with area_act_tbl 121..127, g10).

His scripts that no script calls (g1 s45..49 s51 s52 s54 s57 s59 s61: 7/22..25, 7/33..38, 6/23, 6/29) are started by
4U's route ops 0x36 / 0x4d (4U interpreter 0x94f488 cases 0x36 -> 0x9399c8 = the area's route list from 0x68d85c,
0x4d -> 0x93d0d0 = a route point's script A / B by distance): 4U's script-driven area travel, which GU replaced by its
engine (g0 s1 / s2 GU's). His travel moves between areas are GU Diablos' (deviation, as in every earlier port).

### Implementation
Eating cost, parts / horn / preload aliases and 2/17: module/em007_02.c (hookcheck 0 PROBLEM).

### Verified in game
A log of hunts on 11378 (twice) and 11379: 271 actions; 133 action starts come from his scripts, each byte-equal to
4U em100's (the whole table compared: only g0 s0 / s1 / s2, g1 s12 and g20 s0 differ, i.e. GU's area-travel and stage
adaptations, as built). His 2/17 charge dive ran once through its port (log line "4U action 2/17 (charge dive) runs
its port of 4U 0x8cbbc4"). Idle and travel use GU's appended scripts g1 s121 / s122 / s126 / s127 (engine travel, as
every port); 0/x, 10/x, 11/0 and chained follow-ups start outside the AI. Eating not yet observed.

## 4U quests
Every spawn list and the intruder list of quest00 / 01.arc (no 4U DLC extdata here).

| 4U | board | stage | monsters | intruders | GU |
|---|---|---|---|---|---|
| m10921 "Showdown at Midnight" | guild 9 (G2) | 18 Dunes (night) | Black Diablos | Rathian 40 %, Diablos 30 %, Brute Tigrex 30 % (30 %, from minute 10, first 10 %) | hub 11378 |
| m10926 "Locked Horns" | guild 9 (G2) | 17 Dunes (day) | Diablos + Black Diablos (both targets) | none | hub 11379 |
| m11011 "Advanced: The Scathing Shore" | guild 10 (G3) | 18 Dunes (night) | waves Seregios, Black Diablos, Rajang | none | hub 11380 |
| m22004 "Grudge Match: Dual Devils" | Arena | 11 Arena | Diablos + Black Diablos | - | not ported (no Arena Grudge Match quests) |

- No caravan quest, so no village quest. No Everwood quest (4U map 13): none of the four.
- Stage: GU has one Dunes (5), the day map: night quests get Cool Drinks instead of Hot Drinks (Shrouded Nerscylla's
  rule).
- Ranks: GU's Diablos G quests (q11403, q11406, q11448) are all G4, so the porting guide's rank rule gives G4. No 114NN ID is free
  (every 11401..11499 is GU's or a port's). Decision: G4 with 113NN IDs and a core change (next section).

## G4 with 113NN IDs
Found by a scan of every GU function that splits a number into decimal digits (the divide-by-100 / 10000 / 100000 /
1000000 magics: 37 functions, 24 of them compute (x / 100) % 100, all in 0x3ae634..0x3c2038), each read for what it
decides, plus a comparison of GU's G3 and G4 hub quests' questData bytes (55 / 81 files of the v1.4 RomFS).
- GU puts a quest on its board, star tab, star list and Hunt of the Day by the questData star +0x12 (record +14:
  builder 0x3bab98 -> board_put 0x3bb318). Money, HR points, carve ranks and monster strength come from the file.
- The ID's digits only give the hub and the rank class (is_G 0x3b9e50, the loader filter 0x3b8090, the guild card G
  counter 0x38e84c, the G progress check 0x38f278, the Hunt of the Day filter 0x3bbbbc): 113NN and 114NN are both hub
  G.
- The one place where ID star 13 and 14 differ: the clear-award counter 0x3b85d8 (called from 0x6c02c8 after the save
  update). It counts each G star's uncleared quests with r9 = (id / 100) % 100 for the "all G★N cleared" awards (save
  +0xc70 via 0x3f1950; that these are the guild card awards is inferred).
- Core hook quest_award_star (module/quest.c, site 0x3b87ec, `rsb r9, r2, r1, lsr #5`): for an installed ported hub G
  quest whose record star (11..14) differs from its ID's, regs[R2] = r0 - star, so the re-run rsb gives r9 = the board
  star. Logged once per quest.
- 6- or 7-digit IDs do not work: GU's own 1xxxxx quests take another kind, icon and load path (0x3b598c kind 6,
  0x3c131c); 7-digit 1xxxxxx are download quests.
- In the v1.4 RomFS no regular GU quest has an ID star other than its file star (0 of 864): only code reading supports
  the mix. Verified in game: the quest on the G★4 board, "award count: quest 11375 counts as G star 14 (ID star 13)"
  logged after a clear (under its earlier number), no crash.
- The hook also moves shipped Tigerstripe Zamtrios' 11493 (ID star 14, file star 13, on the G★3 board) from GU's G★4
  award count to G★3, the board it is on. It is the only other ported hub quest with a mismatch (checked over the
  official zips); to state in the issue / PR.
- Still to verify: the three on the G★4 tab, unlocked with it; a clear runs 0x3b85d8 (log line "award count") without
  a crash; an online join loads the quest.

### Quest files (build_em007_02_quest.py)
G4 templates without Hyper records, entry level 8 as GU's Diablos G4 quests:
- 11378 = q11406 (GU's own Diablos G4 hunt, 74 / 97 / 87; intruders q11403's Diablos intruder 62 / 97 / 87);
- 11379 = q11467 (G4 two-target, 57 / 97 / 87 for both; inferred);
- 11380 = q11485 (G4 hunt-all, 55 / 98 / 87 for all three).
Box q11445 (G4 hunt on the Dunes); the hunt-all keeps q11363's (G3 hunt-all on the Dunes: GU has none at G4; GU's G3
and G4 Dunes boxes share base items and delivery groups). Sub money: q11406 (horn) / q11464 (back), GU's own Diablos G4
wound subquests of the same part.
Byte 9 / 10 (size table / stamina) per species come from GU's records of the same board family and rank tier
(species_bytes): 11380's Seregios is 37 / 3 as every GU hub G Seregios record (not 18 / 1, GU's High Rank value).

## Look
Problem: the first builds looked oily. Analysis covered the lighting constants ($Globals fSpecularColor / fShininess)
of GU em007_00's, this port's and Monoblos' MRLs, the 4U CBMaterialStd constants of em099 / em100, the mean of every
specular map, the 4U specular mask sources (BM alpha / NM left-half alpha per iMaterialStdSpecularMaskType), and what
the material animations drive.
- His 4U body mask (em100_01_NM alpha) is 1.0 everywhere (Diablos' em099_01_NM: 0.21): his shell is the glossy one in
  4U too. 4U specular 0.5 for both; GU retuned Diablos to fSpecularColor 0.2 / fShininess 20.
- The original templates kept their own constants (solid_nm = Rathian's body: 0.4 / 16, the wing's tar template
  0.2,0.12,0.28 / 50): twice GU Diablos' intensity over a fully masked black shell = the oily look. The 4U material
  animations drive the albedo tint only (rage), not the lighting.
- Ruled out: GU em007_00's lighting constants with his 4U mask (0.2 x a full mask = 6x GU Diablos' mean shine), and
  4U Diablos' em099_01_NM_MIRROR mask (em100_01_NM_MIRROR is em099_01_NM_MIRROR's normal map byte for byte, RGB
  identical, with alpha 255). Both replaced by the approach below.
- Monoblos (shipped, the same templates: 0.4 / 16) is left as it is; a change there belongs in a later PR.

### Current approach (0.2.3 and later): GU Diablos recoloured
- 4U em100's model is em099's (every mesh has a twin with equal positions, UVs, normals; the 1983-vertex body mesh
  reorders, group 6 repeats vertices), em100's normal maps are em099's RGB: in 4U he is Diablos with recoloured albedo
  maps. GU em007_00's model is 4U em099's (positions within 5e-5 on 23 of 28 meshes, 0.018 on GU's reshaped stumps);
  GU repainted it at 1024 and moved body02 into one atlas.
- The dark patch at his eye seen from a distance: his 4U eye quad sat on a 256 x 256 map whose eye area is near black
  (64-px mip mean 24 against GU Diablos' 69) under a type-1 eye material with a full specular mask, so from a distance
  a flat dark plate.
- Built as Capcom built him: GU em007_00's MOD / MRL / XFS / normal and specular maps under his paths, its two albedo
  maps recoloured. His eye is GU's eye mesh / material (64-px mip mean 36).
- Recolour (tools/recolour_gu.py, 0.2.5): the colour comes from his own 4U maps carried into GU's layout per triangle
  (6190 twins, 890 nearest), and GU's map gives only its luminance detail. The earlier ratio method
  (tools/recolour_em007_02.py: per channel (em100 + 6) / (em099 + 6), blurred, each channel within 0.7..1.45 of the
  light change; 3576 GU triangles matched by corner positions, 3504 by nearest corners) kept GU's hue under the
  chroma clip and left GU's sand yellow on his tail club.
- Arc order: textures must come before MRL / MOD (GU loads in order; otherwise he draws white). GU's entry order is
  kept and asserted.
- Lost on the way (inferred): his 4U material animations (2 per material, white and a (0.63, 0.58, 0.82) tint, a
  subset of 4U Diablos' 6; GU's Diablos MRL has none, GU dropped them); his 4U rage-glow quad (group 50, hidden at
  spawn anyway).
- Deviation from his 4U textures, by design decision; colours are 4U's.

## MHGU level
Found by byte diffs of GU em007_00, the dt_convert outputs of 4U em099 / em100 and the port's arc, labelled by GU's
loader map (tools/gu_schema.py), then a raw diff of the 4U etd files until every differing byte was explained.
- Already right: HP 4500 (4300 x GU / 4U), size, hitzones, parts and breaks, poison / sleep / para / KO / exhaust /
  mount / blast, rage block (his 4U), attack power (GU's attackdata: 4U em100's equals em099's).
- Fixed: etd word 24 (dttune +0x380, 12 B, u16 150 + 5 u8 pairs, GU 0xbeecc, role a guess), which dt_convert does not
  convert: GU retuned 4U Diablos' bytes 4..11, his 4U differs in bytes 8..11 -> 0c 0f 0b 0f (GU's x his / Diablos',
  Black Gravios' unconverted_blocks rule). Words 16 (tired time) and 26 (trap times) are equal in em099 / em100
  (asserted).
- Open, not balance: dttune +0x4cc (etd word 30, point records: GU's Diablos has a second record his 4U lacks), emd
  word 44's tail (AI-side lists).
- Brute Tigrex (4U em12): m10921's third intruder, a guest since 0.2.11 (2026-12-14, the user; not played): slot 4 names
  his stand-in Tigrex 0x20 with 4U's weight 30 (of 40 / 30 / 30, chance 30 % from minute 10, first check 10 %), area 7,
  4U's point and angle (C, 4U +0x30 list), the intruder rows of the other two (q11403 slot 3, the builder's rule) and
  Tigrex's size table / stamina bytes; swapped to 0x120 while his package is installed, else GU's Tigrex comes (the rule
  2026-11-29: GU stand-in as fallback); his 4U +0xF 1 = module/frenzy.c {11378, 0x120, 1, 5} (GU's Tigrex fallback is
  not frenzied). The night Dunes carry Tigrex's / Brute's stage-18 area data (maps/4u/dunes_night 0.2.4) and Brute's AI
  sees stage 248 there (allocations.toml ai_stage_maps). Brute's quest builder asserts it (GUEST_INTRUDER, tools/
  quest4u.py guest_intruder_check). Decoded before / after: only slot 4's record and setEmMain, the weights (57 / 43 ->
  40 / 30 / 30) and the questLink's slot-4 name changed.
- m10926 holds a real GU Diablos next to him: the name rule of Stygian / Zinogre applies.
- Board icon (+0xE8): 110 = cell 109 (Black Diablos; 109 Diablos, 111 Monoblos).
- Stat rows (+0x34): m10921 61 / 104 / 82; m10926 42 / 104 / 56 each; m11011 37 / 107 / 80 each.

## Materials, carves, breaks
- His own (GU has none of them): 4U 1542 B.Diablos Cortex, 1543 B.Diablos Chine, 1544 Blackcurl Stouthorn (all rarity
  8: G rank only). Allocated as 3063..3065.
- 4U carves: body G (Cortex 60, Chine 25, Blos Medulla 10, Lrg Wyvern Gem 5), tail G (Cortex 29, Diablos Tailcase+
  58, Medulla 8, Gem 5), shiny G (Large Wyvern Tear 60, Chine 38, Gem 2). He is G rank only in 4U.
- 4U breaks rank 3: group 0 general, 1 frenzy crystals (no GU part), 2 horn (Blackcurl Stouthorn 88, Diablos Hardhorn
  12), 3 back (Cortex 30 x2, Chine 70). Groups 4..7 of the same lookup are Monoblos' rows (the Diablos family table).
- Other items of his tables GU has by name: Blos Medulla, Lrg Wyvern Gem, Diablos Tailcase+, Diablos Hardhorn, Large
  Wyvern Tear, Vile Frenzy Crystal; Pure Frenzy Crystal is no GU item (frenzy group, left out as in earlier ports).

## Gear
Recipes of the 4U create / upgrade tables.
- Armor: 4U "Diablos Z" (Black Diablos' set: Helm Z 688, Mail Z 692, Vambraces Z 676, Coil Z 676, Greaves Z 684;
  Gunner = ID + 1). GU has Diablos and Diablos X sets only (every name to check in every language).
- Weapons with his materials (first read, to sort into his own lines vs one part in another monster's line): SA Axe of
  Thanatos -> Axe of Hades (143, 144), DB Diablos Sinidex -> Sinistrus Dextraos (180, 181), IG Thanatos Rod (82,
  created from his materials), LS 350 / 351, HH 387 / 388, SA 362 / 363, Bow Cera Cyclord (155), GL Blood Thunder
  (137, one Chine), CB Die Walkuere (40, one Cortex), DB Psammophages (152) / SA 334 (Tigerstripe's line). The scan's
  upgrade-table bounds are rough (some IDs past a class's table): to redo with the class counts.
- Built: armor Diablos Z (gear_em007_02.py, --opaque-tint), 14 weapons in 8 lines (gear_weapons_em007_02.py; its
  docstring has the lines and choices). check_names compares every GU level name (MsgData 6 i + 0 / 2 / 4): no clash
  for his.
- Palico gear (4U OtArmorName / OtHelmName / OtWeaponName): none named after him; 4U's Diablos Palico gear (F Diablos
  Helm / Mail / Hammer and their S forms) is Diablos', which GU has. Their recipes not checked.
- Music (every bgm_em*.mca of the 4U RomFS): no bgm_em099 / em100: neither Diablos nor he has a theme of his own.

## 2026-12-14 supply box as in 4U (0.2.12)
All three quests take their 4U quest's box (quest4u.box_4u: start box + deliveries by 4U's trigger records, questData
+0x58..+0x63) instead of GU's q11445 / q11363. quest4u.night_drinks stays (11378 / 11380): 4U's night boxes already
hold Hot Drinks, so it swaps 0 slots; 11379 (GU's day Dunes) keeps 4U m10926's Cool Drinks. Torch: left out (logged).

## Open questions (for the issue / PR)
- G4 IDs: none left; done with 113NN IDs + the core hook quest_award_star (above), to describe in the issue / PR.
- Name: monsterName's last dummy (222) is his; Blue Yian Kut-Ku proposes entry 249 (empty).
- m10921's Brute Tigrex intruder: in since 0.2.11 as Brute Tigrex's guest (above; until then left out, Rathian 57 /
  Diablos 43).
- 0.2.13 (Nachtrag 5, 2026-12-16, not played): routing reads 4U em100's class constants and em number (op 0x46) and
  takes `35` (HP low) as ELSE with the came-from switch kept (tools/routes4u.py resolve, C): area 4 of the Dunes is 4U's.
