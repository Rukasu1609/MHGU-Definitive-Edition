# Oroshi Kirin: port plan and state (2026-12-14: 0.5.0 BUILT, not played; round 3 = section 10, round 4 = 11 + 12, round 5 = 13)

**Roadmap / claim (GitHub, read only, 2026-12-14):** Oroshi Kirin IS on the upstream README "Coming next" list
(Scrimas/MHGU-Definitive-Edition main). No issue or PR claims it: the port-request issues (#14 .. #83) name it only in
SirHosen's wish list #22 (closed, "I'm only suggesting it"). Nobody works on it.

4U Oroshi Kirin (em 35) as GU Kirin variant 1 (ID 0x10b, GU class uEm011_00, arc em011_01): the plan of Rusted Kushala
Daora (monsters/4u/rusted_kushala_daora: a 4U subspecies on GU's own class). C = read in 4U / GU code or data, S = strong
inference, G = guess. 4U = MH4U v1.1 EUR (dump/4u/mh4u.asm), GU = MHGU 1.4 main. Scratch scripts of this round (numbers
only, no game data): the session scratchpad (outside the repo, not kept): oroshi\ (q35.py, raw.py,
arcs.py, ai2.py, loot.py, gun.py, gear2.py, gear3.py, q1010.py).

## State
- 2026-12-19 (0.8.0, not played): community report "the two rows of ice after the rearing attack don't do any damage,
  I can stand in the middle of them". Cause (C): the burst's hit uShell003 108 is a CAPSULE, not a sphere (4U volume
  0x5a of 0x101efbc: type 1, bone 255, r280, local (0, 0, 210) .. (0, 0, 1000)), and 4U gives the shell the monster's
  angles (0x7edfd4 W+424 -> 0x663c58 request +0xc -> uShell003 ctor 0xc55b88 -> shell +0x110). Ours set the angles to 0
  (section 13 item 1's "a sphere on bone 255 ignores them" was wrong), so the capsule pointed to world +z whatever his
  facing (GU turns bone-255 volumes by the shell's angles, Tidal Najarala's jet, 0x16f4cc). em011_01_shell.c now keeps
  the request's angles; the arc is unchanged.
- 2026-12-19 (0.8.0, not played): the 7/57 frost patch's effect on hunters, open since 0.5.0, found and ported: 4U's
  hunter per-frame function 0xb2f73c (block 0xb30530..0xb306ec, local hunter only) asks 0x689b94 -> 0xd01724 ->
  0xd10680 whether a patch (70 frames in, same area) holds the hunter within 600 units; 60 frames inside -> Snowman
  (status S+0x224 = 1, duration 1800, action 6/0), unless skill 251 Negate Mud/Snow (4U text, C) or already snowed.
  The patch itself has no hit in 4U either. GU's hunter has no such block; em011_01_shell.c ok_patch_hunter_tick runs
  it once per frame from his slot 130 with GU's snow fields and GU's own snow guards (its header has the addresses).
  Not ported: 0xd01724's monster byte W+0x143 (not traced).
  Test 1 (quest 11297, Recomp): "snowed" logged twice, but the hunter only fell: GU's (64, 0) is a fall, not 4U's
  (6, 0). Now GU's own snowman start, as its neutral picker (0x2adce8): (64, 39) with pl+0x13cc bit 0 (0x27bcd0),
  else (64, 40); kind-64 table 0x2b9ac0 sends both to the snow handler 0x2bf3ac (C). The ice spikes' fall in the same
  test is their data: 4U uShell039 record 0 = attack type 2, power 50, the type Capcom kept for Kirin's lightning
  (4U uShell003 106 = GU em011_00 HDS entry 4 in bytes 0..0x0c, C). The quest was silent: GU's Kirin has no theme
  and the Sanctuary none (Tower Summit 0.2.0 + core: the map's 4U theme).
- 2026-12-15 (0.7.1, not played): 4U's 7/62 arm of g1 s45 back in his AI table (GU's class already runs 7/62 -> 7/63;
  it needs quest rank 6, which none of his quests has in 4U or GU), GU's g1 s73 repeat guard out; section "0.7.1".
- 2026-12-14 night (0.6.3, not played, study-kirin-behaviour.md 1, C): GU slot 130 0xd710dc posts GU Kirin's
  lightning aura for every variant through slot 116 0xd76f94 (1001 calm every 40 frames, 1002 / 1003 enraged every 40
  / 45 frames -> PEL u list-2 records 0 / 61 / 60 = em011_00_003 / _005 / _004). Section 10's "GU posts no effect from
  code" missed these vt+0x1d0 calls. New hook em011_01_efx (slot 116 entry, Oroshi only) answers 0 for those three
  ids: the blue arcs (and em011_00_005's Polyline, S: likely the long white streaks) are gone; the 4U ice aura stays.
  The PEL list-2 records 0 / 60 / 61 stay in em011_01u: not proven unused otherwise (record 0 is also the target of
  other table ids, 0x16a358c; PSL / ids < 1000 not checked), and the hook alone stops the three posts.
- 2026-12-14 supply box as in 4U (0.6.1, user rule; not played): 1074 and the hub copy 11154 take 4U m01010's box
  (quest4u.box_4u). It is EMPTY in 4U (C), so both now have an empty box and questData +0x58..+0x63 zeros: the one Map
  of 1074 (rule 31) and 11154's q11316 hub box (4 Maps + group 1) are gone (no Map is added to an empty 4U box). GU
  shows the map anyway. The notes below about "one Map added" / "hub box with 4 Maps" are history.
- 2026-12-14 (0.6.0, not played): + hub G3 copy 11154 of 1074, **nicht in 4U, Zusatz (wie bei Monoblos, Wunsch des
  Nutzers)** (section 4).
- 2026-12-14 (second run): package 0.1.0 BUILT, not played. allocations.toml entry (section 8, plus item 3152 Kirin
  Frost Tail = 4U 633, a reward of m01010), core 5.1.0 part 8 (no code change), map package maps/4u/everwood_kirin 0.1.0
  (4U m01010's own Everwood chain, folder m36; build_everwood.py / routes_everwood.py take `--map`, everwood's output
  byte-identical, checked), zh texts (our name 霜麒麟, G). Steps (build.py): dt, arc, name, items, gear, armor, notes,
  quest, pack.
  - arc em011_01: GU's Kirin model + skeleton under em011_01 paths, the albedo recoloured from GU's by the 4U em035 /
    em034 colour difference (tools/recolour_em011_01.py, port prompt 25: a subspecies is its parent recoloured), own
    dttune (GU's + the 23 bytes where the em034 / em035 conversions differ, 0x91..0x182; S: hitzones / elements), own
    hagi (its 4U G carves); GU's cmdtbl, motions, effects and sounds shared from em011_00 (section 2).
  - items: Kirin Ice Peak 3150, Kirin Frostlash 3151, Kirin Frost Tail 3152 (4U 1455 / 1456 / 633). Horn break G Ice
    Peak (break group 0 = GU's cond 20, the horn). Icehorn (632) has no source: left out.
  - gear: Kirin Z (10 pieces) on GU's Kirin X template, model 379 from 378's XFS, recipes as 4U's with two substitutes
    (G): R.Basarios Fellwing -> Basarios Fellwing, Argent Stouthorn -> Diablos Hardhorn.
  - quest 1074 village 10 (G class 5), the Everwood (everwood_kirin, start in the camp), objective slay 1 (GU type 1),
    subquest topple while mounted (4U 0x2004 -> GU type 9), 50 min, money from GU q1011 (fee 1800, 4U 1600: GU's
    scale), the 4U supply box is empty (one Map added, GU's village rule), gate = Kirin's intro cutscene seen (q619).
    Rewards Power Nectar: Fire and Nectar: Fire+ have no GU item: left out.
  - routes on the chain: 4U em034 g0 s16 stage-13 case 70 % forward / 30 % back (C for the bytes, S for 0x46 = 70 %);
    stay timers 120 / 120 / 300..360 s of the pieces 7 / 2 / 4, none for piece 5 (area 4): GU timer 0 (C for 4U's
    skip, S for the sense); sleep area 2, eat area 1 (quest record); GU Kirin's area_link is kind 1 only and it has no
    eating row (C), so only area_link / map_info / area_select are rebuilt.
- 2026-12-14 (third run): 0.2.0 = + 4 G weapons (section 6), Palico check done (none), the ice effects traced in 4U
  but NOT built (section 10: they are code posts, GU has no twin to swap), the element traced (section 10: no change).
  Module rebuilt with BQ_AREA3 (exefs unchanged vs the test folder); all 45 other data files repacked with BQ_AREA3 =
  byte-identical to the test folder (battlequarters incl.); zh texts of the 4 weapons (lang/zh_TW / zh_CN, our names,
  G); checks alloc / translate / hookcheck / fncheck / ci_compile / check_repo --all / leavecheck ok, release check
  only BQ_AREA3 + everwood / everwood_kirin map UI. Test folder 3755 -> 3763 (8 weapon arcs new, oroshi_kirin.bin
  changed, none missing; assembled in scratch, compared, temp copy deleted).
- 2026-12-14 (fourth run): 0.3.0 = its 4U ice effects from module code + Kirin's lightning off for it (section 11);
  core 5.1.0 part 9 (five hooks). Not played.
- 2026-12-14 (fifth run): 0.5.0 = its own shells (section 13): the ice burst's hit uShell003 108 + 4 sounds, the
  ice strikes uShell039 (GU posted none for it), 7/57's ice patch uShell054. Not played.
- NOT done (OPEN): the
  lightning request of GU variant 1 (section 1), the ice element of its hits (section 10), 4U's idle walk 2/0
  (section 0.7.1), the in-quest map picture of everwood_kirin, 0x689b94's second caller 0x98d524 (State 0.8.0).
  (7/62: in since 0.7.1, section 0.7.1.)

## 0. Identity (C)
- 4U emName[34] = Kirin, emName[35] = Oroshi Kirin (items4u.msg4u('eng')['emName']). No class uEm035: uEm034 runs both
  (a4u.dtis(): uEm033, uEm034, uEm036 only).
- GU: Kirin = em011_00 (ID 0x0b, registry pair 0x0b -> index 10, read from 0x1597ea4); 0x10b is in no registry pair
  and in no worktree's allocations.toml. GU ships no em011_01 arc. Class uEm011_00 (vtable 0x17a6810, 27 own slots;
  tools/variants_gu.py uEm011_00).
- How found: xref.py 4u em 35 / em 34, a4u.dtis, match4u, variants_gu, the pair table read with struct.

## 1. 4U em-35 tests and their GU twins
`tools/xref.py 4u em 35`: 20 compares (C). Every one, with what Oroshi does differently:

| 4U site | Oroshi in 4U | GU twin | state |
|---|---|---|---|
| handlers 0x7e89b4, 0x7e8dd0, 0x7e8ea4 (6 tests), 0x7e90a4, 0x7e9294 (4), 0x7e9c34 (2) (no GU partner but 0x7e9c34 -> GU 0xd75170 W) | Kirin calls 0x7eaf58(this, kind 1..33, 0): it fills the request record at this+0x8d88 (+0x15 = 3, +0x18 = table 0x7eb200[kind], +0x21 kind, the target's position W+536 - own W+408 -> angle) = Kirin's lightning strike; Oroshi (em 35) SKIPS every one of these calls (C) | GU d74dc8 (8 tests), d74bf8 (3), d74548 (1): `variant == 0 -> skip`, variant != 0 -> writes GU's request record this+0xcac0 (+0x15 = 3 ...): the OPPOSITE sense of 4U (C for the branches) | **OFFEN**: what GU's 0xcac0 request does (a generic enemy record, readers b1d1c = 4U 0x9431f4's twin, 41a5fc, 4ed63c, cf0144 ...) and how GU's own Kirin makes its lightning (its shells em011_00_shell01 / shell11 are posted in d72410 / d73c48 / d73e20 / d743b8 / d748d4 / d75170). As read, variant 1 in GU would make a request Kirin does not make: not verified, needs the log |
| GU d72410 shell post d72ba8 | - | `variant != 0 -> skip` (variants_gu: "skipped when d729f8 cmp r0, #0; bne") | S: a Kirin-only shot GU skips for variant 1, the same direction as 4U |
| GU d74548 shell post d7485c | - | `variant == 0 -> skip` | S: a shot only variant 1 fires in GU. Which 4U action, and whether 4U Oroshi has it: OFFEN |
| 0x7ed1b8 (GU 0xd754f4 S) | em 35 (and r6 != 0): next action 7/79, else 7/51 | d756c8: `variant == 1 -> 7/79` | kept (C) |
| slot 77 0x7ede8c (GU slot 170 0xd70784 S) | em 34 / 35 cases | d707b4: variant 1 / 0 cases | kept (C for the test; bodies not compared) |
| uEnemy slot 94 0x9431f4 (GU uEnemy slot 282 0xb1d1c W) | em 35 (with 37, 39, 41, 43, 49, 80) takes the other branch at 0x94383c | GU's twin tests the em byte (b26c0 `cmp #21`, `#70`, `#44` ...): not compared yet | OFFEN |
| 0x689b94 (shared, no GU partner) | loops the monsters: an em 35 present and 0xd01724(pos, area) true -> 1. Callers 0x98d524 (hunter side, no GU partner; on 0 it stores a float at +0x88c of a hunter object) and 0xb2f73c (GU 0x29edf4 W) | none found | 0.8.0: 0x689b94 = "a frost patch holds this point"; 0xb2f73c's use (Snowman) ported (State). 0x98d524 (after 60 frames inside: action 3/151 through 0x977640, G: the Palico, its callees pair with GU 0x112xxxx) NOT ported |
| 0x7e8b80 | an em-35 compare whose base is not shown to be W | - | OFFEN |
| em-34 tests: 0x7e9a88 (4), slot 46 0x7ed440 (6, GU slot 127 0xd70328 S), slot 48 0x7ed7f0 (2, GU slot 130 0xd710dc W), 0x7ede8c | Kirin-only cases | not compared | OFFEN |

## 2. AI table (C)
- em035.arc's `_cmd` = em034.arc's byte for byte (arcs.py): ONE 4U table for both; it switches on the species with
  op 0x46 case 35 in g0 s2 and g1 s81.
- GU em011_00_cmdtbl kept both switches as op 0x92 (variant) case 1 at the same scripts (ai2.py). g1 s81: 4U em-35 body
  == GU variant-1 body, byte for byte. g0 s2: 4U em-35 body == GU variant-1 body except GU's one edit `01 00 00 00 00`
  dropped, the same edit GU made to the Kirin arm (em-34 body == variant-0 body with that edit). Other differences
  (g0 s0, 1, 6, 14, 16, 18..22, g1 s17, 45, 67, 73, g12 s0, g20 s0) are GU's area language, the same for both species.
- Result: GU's Kirin table runs Oroshi's 4U AI for variant 1. The port can share GU's cmdtbl (no own table), unlike
  Rusted. S (only the switch bodies were compared byte for byte; the reached actions per variant are not listed yet:
  `tools/aiclosure.py gu:em011_00` per variant is the next step).

## 3. Assets (C, arcs.py: em034.arc against em035.arc, paths with the em number folded)
- Same in both: AI table, motion banks 0 / 2 / 3 / 4, camera, the MEF em0xx_0 (2028 B), sound call, bank and every
  wave (the ice waves fx_ice*, fx_blizzard_loop01, se_ice_pre are in Kirin's 4U arc too).
- Oroshi's own: model MOD (107250 B, Kirin 106810), albedo em035_01_BM and normal map em035_01_NM_MIRROR (same sizes as
  Kirin's), effect model ef_em035 + textures em035_000..005, EFLs em035_000..006, 011, 200..202 (Kirin: 000..007, 010,
  200; 010 / 200 shared). Every em035 EFL uses its own textures (effect\base\em\em035\...), none of Kirin's.
- GU em011_00.arc: Kirin's model, 13 EFLs em011_00_000..012 (all lightning / generic cm textures, no ice), PEL c / u,
  4 PSLs, two shell families (shell01: 5 kinds, shell11: 34 kinds), and the 4U Oroshi waves already (wav\em035_vf_ice,
  _ice01, _ice02, _ice_brk, _ice_charge, _blizzard_loop01, em011_vf_ice_pre): GU kept Oroshi's sounds (C), not its
  effects or model.
- attackdata, hitsize, bodydata, cambodydata, part rows: em035 == em034 (emdata4u, C). etd differs in 24 bytes
  (offsets 245..356, 512..518, 630: hitzone / element rows, S), emd in 3 (1465..1467).
- 4U has no shell arc for Kirin (no shell file names em034 / em035 in any 4U data arc, C): Kirin's lightning is the
  request record of section 1, Oroshi's ice is effects + the shared attack data (S). How 4U gives Oroshi's hits ice
  and not thunder (the attack data is the same): OFFEN (S: a species test in shared hit code, 0x9431f4 is the first
  candidate).
- BGM: 4U has sound\bgm\battle\wav\bgm_em034.mca only (no em035, C): Oroshi plays Kirin's battle theme in 4U (S: by
  the shared class). GU has its own Kirin theme; GU's sSoundControl keys on the em number (11 for both variants, S).

## 4. Quests (C)
- Every 4U quest of quest00 / quest01.arc (507, scan of boss lists + intruder lists + objectives): Oroshi Kirin is boss
  in ONE: m01010 caravan 10 "Advanced: A Hero's Icy Test", objective slay (0x101) one Oroshi Kirin, spawn area 3, stats
  block (size 100 %, rows 34 / 60 / 108), stage byte 13 = **the Everwood** (4U m13; this worktree's maps/4u/everwood, the
  alias of GU's Ruined Pinnacle), fee / reward words 1600 / 15000 / 5000, icons +0xE8 = 37 (S: its icon_4u 37,
  not rendered yet), subquest word 0x2004 (not decoded). It intrudes nowhere. (Kirin: only m01650 "Research: Kirin".)
- Event quests: not checked (they need the 4U extdata and the user's OK, prompt point 34).
- Placement: caravan -> village (the user's rule). Caravan 10 "Advanced:" = 4U's G-level caravan -> village 10, G class 5
  (Ash Kecha Wacha's m01020 -> 1071, the same rule; S until its rank byte is read). Free ID: **1074** (no q0001074.arc,
  no questData_0001074 in the v1.4 RomFS, not in the catalog 0x1595e98, in no worktree's allocations.toml; quest_group
  not checked yet).
- It has no hub quest in 4U, so it gets none (prompt point 34: say so). Its G gear has a source (1074).
  **Changed 2026-12-14 (0.6.0), the user's wish:** one hub copy, see the next point.
- **Hub copy 11154: nicht in 4U, Zusatz (wie bei Monoblos, Wunsch des Nutzers).** NOT a 4U quest: 1074 again as a
  hub quest (multiplayer), the way Monoblos got 10784 / 10785 / 11452 (monsters/4u/monoblos/tools/build_em007_01_quest.py).
  Built by build_em011_01_quest.py (QUESTS k = 1, hub=True); 1074's files stayed byte-identical (checked).
  - Star: hub G3 (star byte 13, class 5). C: GU's only hub G Kirin quests are q11316 / q11317 / q11318, all G3
    (scan of every GU quest's boss records, scratch hubcopy\scan.py); Monoblos' rule = his GU species' hub rank.
  - ID 11154: no q%07d.arc, no loose questData in the v1.4 RomFS, in no ../*/allocations.toml or package.toml, not in
    the catalog 0x1595e98 (C, scratch hubcopy\free.py); a 111NN ID on the G3 board (no 113NN free; quest_award_star).
  - Template q11316 (GU's G3 Kirin hunt, already on stage 24 = the Everwood's host; type 1, no subquest): its money
    (fee 2700, reward 26100) and its hub box with 4 Maps and delivery groups (Monoblos' supp_tpl rule). Sub money of
    the type-9 subquest from q11344 (GU's first G3 quest with a type-9 subquest, also on stage 24, C): 3900 / 390 / 100.
  - Boss record: q11316's Kirin rows 71 / 92 / 86 (GU's hub rows are its multiplayer values, Monoblos' rule), stamina
    bytes 16 / 3 (GU Kirin's hub G records). His 4U ratio r = 1 (S): 4U has no Kirin quest at caravan 10 G to compare
    with (C: Kirin's only 4U quest m01650 is caravan 6). 1074 also takes its template's rows unchanged.
  - Same as 1074 (C, 4U m01010): Everwood chain everwood_kirin (allocations.toml quest_maps), camp start, 50 min, slay
    one, topple-while-mounted subquest, spawn area 3, 4U's small monsters, 4U's reward rows A / B (with the Icehorn
    stand-in, section 13), text in 5 languages + zh_TW / zh_CN (1074's, ours, G). No gate (a hub quest, GU's way).
  - Board: after GU's last Kirin quest q11317 (tools/board_order.py). Multiplayer: GU's own hub quest flow (questData,
    the map from quest_maps on every machine with the mod); nothing new runs per frame. Not played.
- Needs: the Everwood map package as `requires` (stage alias; its map UI is unfinished in this worktree).

## 5. Loot (C, hagi4u / items4u.breaks_em)
- Carves em 35: high body Kirin Hide+ 70 / Kirin Frost Tail 30; G body Kirin Finehide 70 / Kirin Frostlash 30; shiny
  high Kirin Hide+ 20 / Novacrystal 50 / Old Dragon Treasure 30, G Kirin Finehide 20 / Purecrystal 50 / Old Dragon
  Treasure 30. No low table. (Its carve point 1 tables are another monster's: Khezu's items.)
- Break group 0 (horn): high Kirin Icehorn 100 %, G Kirin Ice Peak 100 %. Its group 1 / 2 rows are the next monster's.
- New items (not in GU by English name, gun.py): Kirin Icehorn (4U 632), Kirin Frost Tail (633), Kirin Ice Peak (1455),
  Kirin Frostlash (1456). In GU already: Kirin Hide+ 1528, Kirin Finehide 1529, Kirin Thunderlash 1533, Kirin Azure
  Peak 1535, Purecrystal 333, Novacrystal 332, Old Dragon Treasure 2133. With the G quest only: Ice Peak + Frostlash
  (2 items, 3150 / 3151). Icehorn / Frost Tail only drop at High Rank (no quest).

## 6. Gear (C, the 4U create table 0xf3f000.. read for items 632 / 633 / 1455 / 1456)
- Armor Kirin Z (4U, rarity 10, G): Horn / Jacket / Longarms / Hoop / Leg Guards Z (726 / 730 / 714 / 714 / 722), Gunner
  Crest / Cape / Gloves / Shorts / Boots Z (+1); model 379 for both (4U record +0, unused in GU, C); colour 41 (= GU
  Kirin's); recipes: Kirin Ice Peak, Kirin Frostlash, Kirin Finehide, Kirin Azure Peak, Platinum Mane, Elder Dragon Blood,
  R.Basarios Fellwing, Argent Stouthorn, Garuga Lash, Cryo Sac (the non-Kirin names: not checked against GU yet).
  Template: GU Kirin X (series 934 / 935, model 378, G); GU has no "Kirin Z" (armorSeriesData_eng). XFS from 378.
- Armor Kirin U (High Rank, rarity 7): needs Icehorn / Frost Tail, which no ported quest drops: left out (say so).
- Weapons: 4U create rows of weapon types 7, 8, 11, 14, 17, 19 hold Icehorn / Frost Tail (High Rank lines); the G
  upgrades with Ice Peak / Frostlash (upgrade table weapons4u.UPGRADE_4U, read 2026-12-14, C): type 7 id 207, 8 / 212,
  11 / 138, 12 / 280, 13 / 374, 14 / 167 and 373, 17 / 191, 20 / 381 (4U weapon types, not GU classes; type 7 id 206
  and the type 11 / 12 / 20 rows with 632 are their High Rank parents). Each G line grows from a High Rank weapon
  forged with Icehorn (no source), so they need the `first_upgrade` rule (forged from their own upgrade materials) and
  their models / sounds checked (weapons4u spec, as Tidal's gear_weapons_em068_01.py).
  **Re-read 2026-12-14 (third run, C, every class's upgrade rows scanned for 632 / 633 / 1455 / 1456): the type / ID
  pairs above were partly wrong.** Seven 4U weapons hold its materials: GS 206 Frostsword (HR, Icehorn) -> 207 King
  Frostsword (G), SnS 212 Icemaster Kirin (G, parent 100 Kirin Ice Ultimus), LBG 78 Frigid Kirin (HR, Icehorn) -> 138
  Frigid Kirin King (G), SA 167 Bitterbeast Kirin (G, parent 72 Kirin Thunderbolt), DB 191 Ritual Eidolons (G, parent
  96 Ritual Hailscreamers). No 4U parent is a GU weapon (any language, C). BUILT (0.2.0, tools/gear_weapons_em011_01.py):
  GS / SnS / LBG / SA, each its own line forged from its 4U upgrade recipe (weapons4u first_upgrade), stand-in GU
  Kirin's weapon of the class (GS 63, SnS 60, LBG 6, SA 47; Rusted's rule), models 50 / 47 / 31 / 11 with their own
  4U sound sets converted, raw / element on GU's balance (gu_scale, prompt point 37), ice 5 on the three melee ones,
  Cosmicite Ore -> Meldspar Ore (the repo's substitute, S). LEFT OUT: DB Ritual Eidolons (ice + para): Ancient
  Dragonmoss x6 / Ancient Dragonwood x3, GU has neither and no port has a substitute (OFFEN: the user decides).
- Palico gear (C, 4U OtHelmName / OtArmorName / OtWeaponName, 2026-12-14): none named after Oroshi Kirin; only Kirin's
  F Kirin Horn / Vest / Rumblezap / Bolt (and S forms). Whether a 4U Palico recipe uses its materials is not checked
  (no 4U Palico recipe reader; Blue Kut-Ku's note).

## 7. Attack / shot list (the Grundregel), state of the study
Every 4U attack of the class is Kirin's (one class, one AI table, one attack data, C). What differs for Oroshi:
1. Lightning strikes (0x7eaf58 requests, 6 handlers): Oroshi has NONE in 4U (C). GU variant 1: GU's branches write a
   request for variant != 0 (C), meaning OFFEN -> "anders?" until the log shows what variant 1 does.
2. Next action 7/79 instead of 7/51 (0x7ed1b8): wie 4U (GU kept it, C).
3. Its ice (pillars / breath / aura: the em035 EFLs on the same MEF records): not in GU at all (GU's EFLs are
   lightning, C). Would need: its EFLs converted (tools/efl4u2gu.py) and its own PEL / PSL (Ash Kecha Wacha's
   effects_em065_01.py route). OFFEN.
4. Ice element of its hits / iceblight: how 4U switches the element is OFFEN (attack data is shared, C).
5. The hunter-side check 0x689b94: hunters done in 0.8.0 (State); 0x98d524 open.
Not one attack can be called "wie 4U" in play yet: nothing is built, nothing tested.

## 8. ID plan (checked free 2026-12-14 against this worktree's allocations.toml and every Workspace worktree's)
```toml
[[monster]]
name = "oroshi_kirin"                   # 4U em035, run by 4U's Kirin class uEm034 with Kirin (em034)
title = "Oroshi Kirin"
em_id = 0x10b                           # Kirin (em 0x0b) variant 1: GU's own class uEm011_00 runs it
registry_index = 172                    # after Delex's 171 (pool [137, 171] -> [137, 172])
donor_index = 10                        # Kirin em011_00 (GU pair 0x0b -> 10, C)
standin_id = 0x0b
file_ids = [0x11080, 0x110bf]           # after Delex's 0x11040..0x1107f
save = "lease"
name_entry = 279                        # appended after Delex's 278
ui_icon = 223                           # 216 is a gap left by an earlier entry: not taken
icon_4u = 37                            # m01010 +0xE8 (S: not rendered yet)
notes_entry = 146                       # after Dah'ren's 145
quests = [1074]                         # 4U m01010 caravan 10 -> village 10 (G class 5), the Everwood
quest_append = true
items = [3150, 3151]                    # Kirin Ice Peak, Kirin Frostlash (4U 1455 / 1456)
armor_models = [379]                    # 4U Kirin Z (Blademaster and Gunner share it)
```
plus the stage alias of the Everwood (as the Everwood quests of this worktree), [monster.append] counts once the gear
tools exist, and the pools: registry_index [137, 172], quests + 1074.

## 9. Next steps, in order
1. (done 2026-12-14) package, map package, zh texts, module with BQ_AREA3, checks, test folder (New Project\final1:
   3713 -> 3755 files, every other data file byte-identical).
2. The first in-game test (Changes.md "Test 10, Nachtrag 8"): its look, its moves, whether GU's variant 1 makes
   lightning (section 1: log), its area moves on everwood_kirin.
3. Ice effects: em035's EFLs through tools/efl4u2gu.py, own PEL / PSL (Ash Kecha Wacha's effects_em065_01.py route);
   name every effect to the user.
4. Read 4U uEm034's action table (tools/disp4u.py on slot 44) and GU uEm011_00's; settle section 1's OFFEN rows
   (GU's 0xcac0 request, d7485c's shot, the element; 0x9431f4).
5. Weapons (section 6), Palico check, 7/62.
6. The user decides: Kirin U (no source), event quests.

## 10. Round 3 (2026-12-14): ice effects and element, traced (C unless marked)
### Where 4U Oroshi's ice comes from
- Its motions post NO em035 file: em035.arc ships em034's MEF (em034_0, 28 records) and motions; the only em-group MEF
  records are 19 / 20 (em034_010) and 23 / 24 (em034_200), and em035.arc ships those two files under em034's paths
  (equal to Kirin's): the same effects for both species. GU converted them (S: 4U (4,10) 19 / 20 <-> GU 0x40a PEL u 231
  em011_00_012). Nothing to change there.
- Every em035 EFL is posted from uEm034's CODE through 4U's flat EFL table 0xef895c (group, element): group 45 =
  em034_000 / 001 / 002 / 004 / 005 / 006 / 007 / 010 / 200 (Kirin), group 46 = em034_010 / 200 / em035_000 / 001 / 002
  / 003 / 004 / 005 / 006 / 011 / 200 / 201 / 202 (Oroshi, elements 0..12). The sites (dump/4u/mh4u.asm):
  | site | action | Kirin (em 34) | Oroshi |
  |---|---|---|---|
  | 0x7e8b80 (0xc088d8 at 7e8c40 / 7e8cd0 / 7e8d1c / 7e8d68) | 1/6 (cat-1 sub-dispatcher 0x7ec4a0), motion 0x407 | 45/3 em034_004, 45/2 em034_002 (two frame tests 0x941dbc) | 46/5 em035_003 once at the start (target 255), then 46/6 em035_004 / 46/5 em035_003 on the frame tests |
  | slot 48 0x7ed7f0 (7edac0 / 7edb40) | per frame, timers W+0x7940 / +0x7944, record +0xd / +0x6 / +0xc (= GU's this+0xcac0 record, d710dc) | 45/2 em034_002, 45/1 em034_001 | 46/6 em035_004, 46/2 em035_000 |
  | 0x7edf2c (from 7e94c0 / 7e95ac / 7ea2c0) | 7/27 (handler 0x7e9404 with r1 = 0) and 7/63 (0x7ea274) | - | 46/8 em035_006 + 0x663c58(.., 108) (a hit object, S: its ice attack) |
  | 0x7ee2b0(this, 46, 7) (7e95d4 / 7e98f0 / 7ea370) | same | - | em035_005, a live effect kept at [r6]+0x54 and stopped by 0xc470dc |
  | 0x7e9404 r1 = 1 (7/29, 7/41..44, 7/62) | 0x663220(.., 106) + group-45 posts (7e96a8 / 7e9818) | Kirin's lightning | - |
  em035_001 / 002 / 011 / 200 / 201 / 202 were not found posted in uEm034 (other code, e.g. the 0x7eaf58 family or
  shared uEnemy code; OFFEN).
- (WRONG, corrected 0.6.3: slot 130 posts 1001 / 1002 / 1003 through slot 116 vt+0x1d0 -> 0x6ff74, see State)
  GU (C): GU's uEm011_00 posts no effect from code at all (no 0x6ff74 / 0x53b500 call in d6c000..d77000; 0x6ff44 is the
  action test); its lightning is shells (em011_00_shell01: kinds 0..4 -> PEL u list 2 ids 31 / 31 / 30 / 30 / 90 =
  em011_00_001 / 006; shell11: 34 kinds -> id 0 = em011_00_003; both defs name 'effect\pel\em\em011_00u' by path) and
  PSL list-1 slots only in bank 4 (0x402..0x404: 350..352 em011_00_000, 0x409: 261..265, 0x40a: 231). Capcom rebuilt
  Kirin's effects on cm textures: no GU EFL matches a 4U em034 file (texture sets, element counts differ), so no GU
  record is "the" twin of a 4U Kirin post.
- So the ice cannot be a file swap: GU has no slot where Oroshi's code posts happen. Building it = module code on GU's
  Kirin class for variant 1 (efx.h posts of PEL u list-2 records on its own em011_01u, at the 4U frames of each site
  above, the live em035_005 moved every frame and stopped as 4U, the slot-48 aura on its timers), plus its own PEL u
  (manifest field 17) with the converted em035 EFLs (efl4u2gu convert_efl + resources, Ash's add()). NOT BUILT
  (2026-12-14: the session's budget; nothing invented). Next: GU twins of 0x7e8b80 (1/6), 0x7ed7f0 (slot 48 -> GU
  d710dc's family) and 0x7e9404 r1 = 0 (GU's 7/27 handler); the 0x941dbc frame constants of each test.
### Element of its hits
- dttune: the 23 bytes em034 -> em035 (0x91..0x182) lie in the hitzone table (file +0x8c rows, porting guide's
  Nerscylla lesson): its hitzones, not its attack element (S; the earlier guess "element bytes" is withdrawn).
- 4U attackdata is shared (13 records, C) and byte 12 = 0x40 only on record 5 in both em034 and em035 (GU's attackdata
  the same, C): no species-switched element in the data. The 20 em-35 compares (section 1) hold no element switch
  (0x9431f4's 0x94383c list 35 / 37 / 39 / 41 / 43 / 49 / 80 is an elder-dragon list, C). Oroshi's ice hit is its
  own code-path hit object (0x7edf2c -> 0x663c58 with 108, S), whose element was not read. GU's Kirin shell hit data
  (em011_00_01_hitdata) is all 0x41 (thunder, C by Zinogre's 0x41 / Stygian's 0x21 pattern).
- Result: no element change made (nothing proven to change). The GU variant-1 request at 0xcac0 (d74548: variant != 0
  writes +0x15 / +0x18 / +0x20 / +0x21 = 6 / position; motion 0x404): its readers were not settled (time box), so it
  is NOT stopped. OFFEN, with the log of the first test. (0.3.0: cleared for Oroshi, section 11.)

## 11. Round 4 (2026-12-14): the ice effects BUILT (0.3.0, not played)
### Correction of section 10's table (C, read again)
- 0x7e9404's ice path is r1 = 1, not r1 = 0: `cmp r8, #0; beq 0x7e95ec` sends r1 = 0 to the lightning posts (0x663220
  106 + group 45). The cat-7 jump table 0x7ea3a8 (80 cases): 7/27 -> r1 = 0 (Kirin's lightning), 7/29 -> r1 = 1 r2 = 0,
  7/41..44 -> r1 = 1 r2 = 1..4, 7/62 -> r1 = 1 r2 = 5, 7/63 -> 0x7ea274. 0x7e9404 holds no species test: the AI picks
  the actions.
- 0x7e9404 r1 = 1: step 1 frame 143 0x7edf2c (ice attack), frame 30 0x7ee2b0(46, 7) (live, at rec+0x54); r2 != 0 at
  frame 170: r2 == 5 -> 7/63, else step 2 (motion 0x409, blend 14) + a new live effect; r2 == 0 ends at the motion end.
  Step 2: frame 143 0x7edf2c, frame 150 live finished (0xc470dc). 7/63: step 0 old live finished + new live; step 1
  frame 143 0x7edf2c, frame 150 finished. The live handle is only cleared when its effect is dead (0x7ed7c4).
  GU's Kirin table has no 7/62 (section 7), so the r2 = 5 path does not occur in GU. (0.7.1: GU's class has it, his
  own table picks it again; section 0.7.1.)
- 0x7edf2c: point = W+408 + (0, 0, 200) turned by the yaw W+0x1ac; 0x663c58(mgr, this, 108, point, angles W+424,
  area, 0xffff) -> 0x661c5c type 1 = **uShell003 subtype 108** (the hit object); then em035_006 at the point with the
  angles (u16 x 2 pi / 65536) through 0xc08628; then two sounds (0x312484, ids not ported).
- 1/6 (0x7e8b80, motion 0x407 blend 4): em 35: step 0 em035_003 joint 255; step 1 frame 60 em035_004 joint 0
  (Kirin: 53 em034_004 joint 255, 60 em034_002 joint 0). GU's 1/6 is 0xd71e54 (motion 0x407, frames 53 / 60 kept,
  posts gone, variant 0 sets work +0x4c = 80 at 60).
- Slot 48 0x7ed7f0 (GU slot 130 0xd710dc): rage = W+0x530 == 1 (0x954e48 = GU 0x8172c); timer A (W+0x7940) runs
  while enraged and not in 1/6, else 0; fires -> 26, Oroshi em035_004 joint 0 (Kirin em034_002); timer B (W+0x7944)
  while calm, held at 16 in motions 0x304 / 0x305 / 0x307 / 0x308 / 0x401 / 0x402 / 0x406 / 0x409 / 0x41e / 0x41f;
  fires -> 16, Oroshi em035_000 joint 0 (Kirin em034_000); no countdown in categories 11 / 14 / 12-255 (0x94d7a8).
  GU's slot 130 is restructured (other motion tests), so the port keeps 4U's set (S that GU's motion ids are 4U's:
  C for 0x407 and 0x409).
- GU twins (C: same steps at rec+0x1a1, same frame constants 143 / 30 / 150 / 170, posts gone): 0xd748d4 (0x7e9404),
  0xd758ec (0x7ea274).
### What 0.3.0 does (module/em011_01.c, hooks in module/build.py; all gated by the full ID 0x10b)
- Own PEL u em011_01u (field 17) = GU em011_00u's lists 1 and 2 + list-2 records 3500 em035_003 (joint -1, once),
  3501 em035_004 (joint 0, once), 3502 em035_000 (joint 0, once), 3503 em035_005 (joint 2, once, finished at 150),
  3504 em035_006 (world); the five 4U EFLs converted (efl4u2gu, Everwood soil median of 4U m13's areas).
- Posts at the 4U sites / frames above (entry hooks at the GU twins, the step byte and 0xb0a30 frame tests as GU's).
- Lightning: own bank-4 PSL (field 22) = GU's without PEL u slots 350 (anims 2 / 3), 350 / 351 / 352 (anim 4) and
  261..265 (anim 9): 4U's motions 0x402..0x404 / 0x409 carry no em effect event (C, 4U em034_4 LMT), so those GU slots
  are GU's own Kirin effects with no 4U event there (G that they are lightning: GU Kirin's file set; 261..265 sit on
  0x409, where 4U Kirin's 7/27 posts its group-45 lightning from code, S); every group-45 post of uEm034 is Kirin's
  (1/6, 7/27, slot 48; 0x7e3150 is no effect; C), 4U Oroshi's posts are group 46 only (C). GU's kind-3 (PEL c) slots
  stay (generic).
- CORRECTION of sections 1 / 7 / 10 (C, every 0x7eaf58 call site read): 4U Oroshi DOES write the strike request:
  7e92f4 (kind 6), 7e9a48 (9), 7e9bf8 (13), 7e93e0 (13 / 30), 7e9e24 (32 / 33) are em-35 branches (Kirin's are 7e7a98,
  7e7c34, 7e8e2c, 7e9058 ...); slot 77 0x7ede8c runs the processor 0x7ebaa8 with r1 = 1 for em 35, which posts
  uShell039 (0x7ec3ec), whose frame posts em035_001 (46/3, 0xc84df4): Oroshi's ICE STRIKES. GU (C): the same request
  for variant != 0 (d74548 / d74bf8 / d74dc8), processor 0xd707ec (= 0x7ebaa8, hookcheck W) via thunks d707d4 /
  d707e4 (r1 0 / 1): GU runs Oroshi's strikes with its own shells, so they work but look as GU's (S: Kirin's
  lightning look). Kept (the attack is 4U's); hook em011_01_strike only logs. Their 4U ice look = OPEN (uShell039).
- Multiplayer: from the synced action / step / motion frame / rage state on every machine; no random, no send.
### Still OPEN
- The ice attack's hit (uShell003 108, C): power 80, window 0 + 50, sphere r 280 (volume pointer 0x101efbc[+0x19]),
  arm 0x101ddcc 31 / 2, record byte 0x0c = 0x81 (S: ice, by the thunder 0x41 / dragon 0x21 pattern), effect table
  0x101dfcc[108] = none, sound 0x101e7c4[108] = 0x00ff. Porting it = an own shell family (def + HDS / HTS) and a shell
  class (core shell.c, Dalamadur's / Berserk's way) posted at the point: not done in this round's time box.
- Found (task 4, C): em035_001 is posted per frame (46/3, 0xc84df4) by **uShell039** (slot 23), which uEm034 posts
  from slot 77 0x7ede8c -> 0x7ebaa8(r1 = 1 for em 35; 0x7ec3ec); em035_201 (46/11, world, 0xc92dd0) and two posts
  with a variable element (0xc92a34 / 0xc92c20) by **uShell054** (slots 22..24), which 7/57 (0x7e9ee0, 0x7e9fc4) posts
  at the target (two kept at rec+0x4c / +0x50). Their elements, behaviour, hits and GU's twins (GU slot 170 d70784's
  variant-1 case, GU's 7/57) were not read: Oroshi's own shells, to port with full 4U behaviour (rule), not done.
  em035_002 / 011 / 200 / 202: probably the variable elements above (G), not settled.
- The two 0x312484 sounds of the ice attack; the ice element of every other hit (section 10).

## 12. User decision 2026-12-14 (gear): BUILT in the fourth run as 0.4.0 (not played)
User's rule: substitutes for 4U recipe items GU lacks are allowed, each written down here, in Changes.md and in
New Project\final1\Oroshi-Kirin-Issue.txt. 4U Kirin Icehorn has no source in any ported quest: pick one, write it down.

4U data found (C, 2026-12-14, scratch kw.py / ku.py / ig.py: 4U create rows + upgrade table children):
| Class | 4U line (ID, rarity) | model |
|---|---|---|
| GS | Emperor Frostsword 99 (R7, create) -> Frostsword 206 (R9) -> King Frostsword 207 (R10) | 50 |
| SnS | Kirin Ice Ultimus 100 (R7, create) -> Icemaster Kirin 212 (R10) | 47 |
| LBG | Frigid Bowgun 77 (R6, create) -> Frigid Kirin 78 (R7) -> Frigid Kirin King 138 (R10) | 31 |
| SA | Kirin Thunderbolt 72 (R7, create) -> Bitterbeast Kirin 167 (R10) | 11 |
| DB | Ritual Hailscreamers 96 (R7, create) -> Ritual Eidolons 191 (R10) | 28 |
| IG | Icephantom 93 (R10; its IG upgrade row has ID / level 0: a G weapon upgraded from an HR one) | 35 |
| Armor | Kirin U (R7, Horn / Crest 234, Jacket / Cape 235, Longarms / Gloves 230, Hoop / Shorts 229, Leg Guards / Boots 231) | 200 |
None of these names is a GU weapon or armor (C). Models 28 (DB), 35 (IG), 200 (armor) are free in GU and in every
worktree (C). The third run's "five G weapons" missed the High Rank create rows and the IG (its own upgrade table).

What 0.4.0 does:
- Item 3153 Kirin Icehorn (4U 632), appended (allocations items [3150, 3153]; 3153 in no worktree, C).
- **Icehorn source (stand-in, NOT 4U, G):** quest 1074's reward row 0x24 holds two 4U nectars GU lacks (Power Nectar:
  Fire 10 %, Nectar: Fire+ 6 %); until 0.3.0 their chance went to the row's most likely item. Now those two entries
  give Kirin Icehorn (4U's counts), so every other 4U item keeps its exact 4U chance (build_em011_01_quest.py
  ICEHORN_FOR). Why: no new quest (quests only as in 4U), no carve change, no 4U chance moved. The user may decide
  otherwise.
- Weapons: the whole lines above (gear_weapons_em011_01.py LINES; the 0.2.0 G weapons are now the ends of their lines,
  their GU IDs moved up inside Oroshi's own rows: not shipped, not played). Stand-ins: GU Kirin's weapon of each class
  (DB 36 "Kirin Bolts", IG 41 "Verdant Levin"). DB: ice + paralysis (STATUS 2 -> 7). IG: Impact kinsect -> Mauldrone
  12 (Tidal's rule); sound set: GU IG snd 002 (its 4U arc names set 2, C). Own 4U sharpness rows where GU has none
  (KIRX), as before.
- Armor Kirin U on GU Kirin Horn S / Crest S (486 / 487, model 199 -> helm XFS), defense by the template ratio
  (4U Kirin Horn S -> GU Kirin S), GU Kirin S's 9 level rows (armor spheres only, C).
- **Substitutes (recipe, 4U item -> GU item, why; all G):**
  - Icemaster Kirin: Cosmicite Ore -> Meldspar Ore (GU's top regular G ore, the repo's rule; 0.2.0).
  - Frostsword: Argent Stouthorn (4U White Monoblos' horn): **0.5.1 the real item** (White Monoblos' GU 3156,
    monsters/4u/white_monoblos/tools/items_em007_05.py, its materials passed to weapons4u in gear_weapons_em011_01.py
    spec(); C: 4U recipe name). 0.4.0 had Diablos Hardhorn. The Kirin Z armor still uses Diablos Hardhorn (not part
    of the 0.5.1 change; open for the user).
  - Ritual Hailscreamers: Dragonwood+ -> Elder Dragon Bone, Tsukami Fluid -> Elder Dragon Blood (Yama Tsukami's High
    Rank parts, 4U item texts; GU has no Yama Tsukami: GU's High Rank Elder Dragon materials).
  - Ritual Eidolons: Ancient Dragonmoss (4U price 9,500) -> Lrg ElderDragon Bone, Ancient Dragonwood (4U price 17,620,
    the rarer) -> Lrg Elder Dragon Gem (GU's common / rare G Elder Dragon materials, matched by 4U price).
  - Kirin U legs: R.Basarios Wing -> Basarios Wing (the parent species' part, Black Diablos' rule, as Kirin Z's
    R.Basarios Fellwing -> Basarios Fellwing).
- OPEN: the 4U IG line Verdant Levin 22 / Violindigo Hail 23 / Violazure Sleet 24 / Violverdant Glaze 25 (model 9; Frost
  Tail / Icehorn in its rows, but also the normal Kirin's Thundertail / Azure Horn; GU has Verdant Levin as a level of
  its IG 41): its upgrade links in 4U's IG table were not traced within the time box; not built (LEFT_OUT).
- Version 0.4.0; steps items / gear / armor / weapons / gearw / quest / pack.

## 13. Round 5 (2026-12-14): its own shells BUILT (0.5.0, not played)
Code: module/em011_01_shell.c (classes + posters), module/em011_01.h (ids), tools/shells_em011_01.py (family + effect
records; the 4U constants it copies are asserted against the 4U code at build time). Hooks em011_01_spost 0xd70b9c,
em011_01_sray 0xd70f8c, em011_01_patch 0xd76354 (mid, return 0; hookcheck ok). Family shell\em\em011_01_shell01 =
GU em011_00_shell01 (shell table row 126, param EmBase01, C) renamed, HDS / HTS from 4U records (hds_rule: the
element byte 0x81 copied; Kirin's lightning uShell003 106 is 0x41, so 0x81 = ice, S), extra file ID 0x1108a.
### Correction (C): GU posts NO strike shell for variant 1
GU's strike processor 0xd707ec (= 4U 0x7ebaa8) computes 4U's point for every kind on its r1 != 0 path and has no shell
request at all (its calls: 0x72128 countdown, sin / cos, 0x49b4c ground, 0x1838fc ray, 0x2329b8 / 0x7c6914 angles).
Sections 1 / 11 ("GU runs Oroshi's strikes with its own shells") were wrong: in 0.4.0 Oroshi's strikes did nothing.
Jump table at 0xd70a0c (C): kinds 0 / 1 / 9 -> d70b44 (request point + turned offset, ground), 2..5 / 7 / 8 -> d70a44
(target rec+464 + offset), 6 -> d70cb4 (target, no offset), 10 / 11 -> d70bd0 (own position), 12 -> d70ce0 / 13 ->
d70e70 (map ray, on a hit point + ground-normal angles, d70f8c; a miss goes to d70b9c without a post = 4U 0x7ec3f0),
14.. -> d70b9c (request point). Every point path meets at d70b9c (4U 0x7ec3c0, the post); this at sp+0x1c.
### What 0.5.0 does (C for the 4U side unless marked)
1. Ice burst hit (part 1): uShell003 108 at the burst point (4U 0x7edfec, before em035_006 as 4U): default uShell003
   path (no init / frame case for 108), window 0 + 50, power 80, ice 0x81, capsule r280 on bone 255 from local z 210 to
   1000, turned by the monster's angles (corrected in 0.8.0: 0.5.0 read a sphere and gave angles 0), arm (31, 2), no
   effect / sound of its own; ends when the attack slot is off or at age 200. Status bytes = 4U's (copied).
2. Burst sounds (part 5): 4 sounds, not 2: 256 and 261 at the point, 262 at point + 500, 263 at point + 1000 ahead
   (0x7ee0b4 / 0x7ee0e4 / 0x7ee128 / 0x7ee16c, offset 2.5 x the turned (0, 0, 200)). All in GU em011_00's request
   (own bank, C).
3. Ice strikes uShell039 (part 2): posted at d70b9c (subtype 0) / d70f8c (subtype 2, angles: radians x 10430.378 +
   0.5 as 4U). init em035_002 mask 1 (sub 0) / 2 (sub 2) at the point + sound 250; first hit at age 46 / 36 / 46
   (record 0: window 20 + 8, power 50, r160) + em035_001; at + 20 sound 252 + camera shake 7 (local area only); when
   the first window ends the second hit (record 1 below quest rank 4, record 2 from rank 4: differ only in byte 0x0b
   10 / 20; window 28 + 99, power 30, r200) with the window length held at 100; ends at age 360 (sub 0) / 106 (sub 2)
   or when the owner's request byte +0x14 = 1; kill: em035_011 + sound 254. Normal Kirin: untouched (every hook tests
   0x10b; GU's Kirin path never reaches d70b9c / d70f8c anyway, C).
4. Ice patch uShell054 (part 3): 7/57 (GU case 0xd761ac of the cat-7 dispatcher, motion 516; step 1 tests frame 27 and
   drops the result, C) posts it at frame 27 at the target (rec+464) with angles (0, yaw, 0), keeps two (4U request
   +0x4c / +0x50, here per monster): with two kept, the one with the larger clock is ended (+0x272) and replaced.
   The shell has NO hit (no 0x9ab120 in its code): ground snap (0x2bad24 = GU 0x183ad0), em035_202 + sound 212 at
   once, at 70 frames em035_200 + sound 217 (age back to 0), sound 213 every 60 frames from age 30, ends at age 420,
   at clock 1090 or when replaced; kill em035_201 + sound 216.
5. Effect map (group 46 elements, C): em035_001 / 002 / 011 = uShell039, em035_200 / 201 / 202 = uShell054. PEL u list 2
   ids 3505..3511 (world records at the shell's point; 4U posts some "on the shell" with request flags 0x100 / 0x500:
   the shells never move, so the place is the same, S; those flags not traced, G); the shell's kill finishes them
   (S: a 4U effect ends with its target).
Multiplayer: no net test in 4U's posters / classes (C); GU runs the processor and 7/57 on every machine, each posts its
own shells (the other ports' way).
### Still OPEN after round 5
- What the ice patch does to a hunter: Snowman after 60 frames inside (0.8.0, State).
- Ice element of the body hits (part 4, time-boxed again): 0x9431f4's em-35 lists at 0x943800 / 0x94383c are per-species
  case lists (reaction kinds), not an element switch (C); attackdata stays shared (record 5 byte 12 = 0x40 in both, C).
  Not found; nothing changed.
- 7/62 (not in GU's table), 0x689b94's caller 0x98d524, the IG line 22..25 (part 6 not reached), the map picture.

### 0.6.4 = TEST BUILD (2026-12-14 night, not played): the white streaks
Aura (0.6.3) and map ruled out (study-white-streaks-2.md, C). Suspect (S): em035_001 entry 1, the only line unit per
strike (Polyline, blend 0, colour alpha 0xb4, 13 frames). tools/build_em011_01_arc.py TEST_STRIKE_LINE_OFF = True sets
its two colour-word alphas to 0 (2 bytes, only em035_001 changes, asserted + arc diff). User test: streaks gone -> unit
proven, decide with a 4U clip; still there -> em035_001 e3 billboard sparks next. Must be decided before any release
(the switch removes a 4U unit: not 4U).

### 0.6.5 = TEST BUILD + DIAGNOSTIC (2026-12-14 night, not played) - TEST-ONLY, MUST COME OUT BEFORE ANY RELEASE
Study: side-session study-white-streaks-3.md. No log of a 0.6.4 hunt exists (C), so "unchanged in 0.6.4" is unproven.
- **Test A:** em035_001 entry 1 switched off by its ELEMENT MASK 0 (efl4u2gu.hide_grey_models' way) instead of alpha 0:
  alpha 0 is not a sure switch (the Polyline's own colour pair +0x178 / +0x17c, its multiply untraced in GU, S). The
  two alpha bytes are 4U's again (0xB4); only the element mask word differs from the normal build (asserted).
  TEST_STRIKE_LINE_OFF stays True for this test only.
- **Diagnostic (core, module/diag_efx.c, hooks diag_efxpost 0x40978 entry + diag_efxbind 0x326870 mid):** while quest
  1074 / 11154 runs, one log line per PEL post (quest time 0.1 s, caller, slot, list, id, request flags / position,
  unit + its vtable) and per record bind (the PEL's path, list, id, effect). Registers read in GU code (C, diag_efx.c
  header); the PEL path at rResource +0x8 as module/gear.c (the study's +0x0C corrected, S; the first line shows it).
  Per (PEL, list, id): first 20, then every 100th with a count; hard cap 4000 lines per quest run. Logging only, both
  hooks return 0; nothing online.
- **REMOVE BEFORE ANY RELEASE:** module/diag_efx.c, its two HOOKS rows and its entry in module/build.py's source list,
  core.toml part 17; and decide TEST_STRIKE_LINE_OFF (False = 4U's look) after the user's test. DONE in 0.6.9 (all
  removed, TEST_STRIKE_LINE_OFF = False).
- User test: Kirin, an ice-spike volley, stand near him calm and enraged; a screenshot when lines show + the in-game
  time; the log (and a short video if possible). Read: the posts / binds within ~1 s before each shot.

### 0.6.6 = TEST BUILD (2026-12-15, not played): GU Kirin's lightning off (user: "ja beides abschalten")
Study: side-session study-white-streaks-4.md (the 0.6.5 log). On every strike request our PEL u binds list 1 id 230
(em011_00_003, GU Kirin's blue horn charge flash, joint 2) and 352 (em011_00_000, GU's sky bolt: a 20 m Polyline,
joint 202): GU Kirin effects, 4U Oroshi posts no group-45 file (C). 352 is the top candidate for the white streaks (S).
The PSL strip (LIGHTNING_SLOTS) did not catch them: GU code posts them through unitEfxPost (caller not traced).
- tools/build_em011_01_arc.py KIRIN_LIGHTNING_OFF: list 1 records 350 / 351 / 352 (em011_00_000; GU masks 1 / 1 / 2)
  and 230 (em011_00_003; GU mask 2) get element mask 0, in OUR em011_01u only (GU's em011_00u is not in the arc and
  untouched). Record layout (C): the 160-B body is copied to the record object +0x20 (0x3235f0), id u16 +0x30 (object
  +80, 0x32682c), element mask +0x48 = the field a code post overrides with request bit 18 (copy loop 0x31c708,
  GU's post helper 0x179dc0 sets req +0x68). S that GU's Kirin posts do not set bit 18 (not traced); if one does, the
  effect would still draw.
- Arc diff (C): only effect\pel\em\em011_01u, 4 bytes (one per mask word); every other file byte-same.
- diag_efx log and TEST_STRIKE_LINE_OFF kept as in 0.6.5 (both out in 0.6.9).
- Not changed (report only): list 2 id 0 is em011_00_003 too (mask 1); it was not posted in the 0.6.5 log.
- User test: one ice-spike volley; are the white streaks gone? The log.

### 0.6.9 (2026-12-15, not played): the rage aura fixed the same way; the test switches out
User test of 0.6.8 (log 2026-12-15 12-36-07, "oroshi_kirin data 0.6.8 loaded"): "normale Aura passt nun, im Rage sind
die Striche wieder da" = the wrap bleed proven for entry 0; the enraged aura 3501 (em035_004) was posted in that hunt
(C, log). C = read, S = strong, G = guess.
- Fix (tools/build_em011_01_arc.py AURA_TEX_COLS): rows 125..127 x columns 64..128 of em035_000_BM_NOMIP alpha 0 too
  (RGB kept; with 0.6.8's columns 0..64: 3 x 129 = 387 texels). Entry 1 = (64, 0, 64 x 64); every unit using it
  (em035_002 e2 / e3, em035_003 e2 / e3, em035_004 e0 = rage aura, em035_005 e2, em035_201 e5, em035_202 e5; all
  +0x50 0x10c00 = random u / v flips, C) reads u 63..128 and v -1..64 by 0xa7e768's flip offsets, with bilinear
  columns 62..128 and the wrapped rows 126 / 127 (C); the top-half columns 62..65 / 126..128 are clear already (C),
  so only the wrapped rows bled. Row 125 is margin as in 0.6.8. aura_tex_users() recomputes that read box from every
  unit of the arc textured with it and asserts it lies inside the cleared texels and that no unit's own cell reaches
  rows 125..127 (all cells are in rows 0..63, C).
- Test switches out (agreed from the start, "kommt vor der Veröffentlichung wieder raus"): TEST_STRIKE_LINE_OFF =
  False (4U's strike line em035_001 e1 back; proven not the source); the core's diag_efx log removed (module/
  diag_efx.c, its two HOOKS rows and source entry in module/build.py, core.toml part 17). Kept: 0.6.6's GU-lightning
  masks (user-approved; the 0.6.8 log shows 352 still posted + bound with request flags 2, drawn by nothing, S) and
  0.6.8's calm-aura fix.
- Cleanup (same day, user: all test / log features out): the build switches TEST_STRIKE_LINE_OFF / TEST_AURA_OFF
  and their functions removed from tools/build_em011_01_arc.py (output unchanged), and the log-only hook
  em011_01_strike (0xd707ec, section 11) removed from module/em011_01.c and module/build.py.
- Report only, NOT changed: em035_202 e6 (rect 64, 96, 32 x 32 on a 512 x 256 texture, random flips) reads an opaque
  neighbour column (alpha up to 180) at its edge (C for the texel, S that it shows).
- User test: calm AND enraged Oroshi: no white rods? A picture and the log.

### 0.6.8 (2026-12-15, not played): calm ice aura ON again, its white streaks fixed in the texture
User test of 0.6.7 (log 2026-12-15 11-27-02): aura off -> no streaks: the aura em035_000 is their source. User: the
aura must stay on. Study: side-session kirin-aura-progress.md. C = read, S = strong, G = guess.
- Draw path (C): every GU Billboard here takes draw variant 0 (0xa7b5c0; 0x19 only with unit +0 bit 16, a5b880 -
  the old note "0x19" was wrong); both variants build the quad in 0xa7e768: the EAN frame's integer rect (x, y, w, h)
  goes to the vertices as texel corners: u x .. x + w, v y .. y + h; with particle +0x18 bit 26 (u flip) u = x + w - 1
  .. x - 1, with bit 27 (v flip) v = y + h - 1 .. y - 1 (a7e9a0..a7e9d8). Bits 26 / 27 = unit +0x50 bits 8 / 9, set
  at random by +0x50 bits 10 / 11 (0xa69d00, 0xa7d8cc). em035_000 = +0x50 0xc00 (4U's): random u and v flips.
- Texture (C): em035_000_BM_NOMIP 256 x 128 (ours = 4U's pixels): entry 0 (2, 0, 62 x 64) and entry 1 (64, 0, 64 x 64)
  are the mist puffs, rows 61..66 a clear gutter, rows 67..127 two shard pictures on an OPAQUE grey ground (alpha 255,
  RGB 161). A v-flipped puff samples row -1 / -2 at its edge = rows 127 / 126 under wrap: a full-alpha grey band.
- Shape (S, wrap + bilinear, the sampler state not read): flipped puffs a half-texel opaque band + one-texel ramp,
  the others a half-texel 50 % line; matches the measured rods (study-white-streaks-5.md, C: hard 1-px edge, plateau,
  ~7-px ramp, 10-11 px and ~4 px wide, flat cut ends, grey added). GU's own 1158 v-flip Billboards (enemy arcs, own
  EAN + TEX): 0 have opaque texels at those rows (Capcom keeps gutters) (C).
- Fix (tools/build_em011_01_arc.py AURA_TEX_WRAP_ROWS): rows 125..127 x columns 0..64 of that texture alpha 255 -> 0
  (195 texels, RGB kept). No unit of this arc draws the bottom half (all users of the texture use entry 0 or 1, C).
  TEST_AURA_OFF = False (aura on). Arc diff vs 0.6.7: that texture (only those texels) + PEL u (the aura mask back to
  0.6.6's). 0.6.6 masks, diag_efx and TEST_STRIKE_LINE_OFF unchanged (the latter two out in 0.6.9).
- NOT changed (report): entry 1's users em035_002 / 003 / 004 (enraged aura 3501) / 005 / 201 / 202 (columns
  64..128) have the same flips and edge; em035_202 e6 too (another texture). Fix = the same rows over columns 64..128.
- User test: calm Oroshi with the aura on: soft mist, no white rods? A picture and the log.

### 0.6.7 = TEST-ONLY BUILD (2026-12-15, not played): calm ice aura off for one run (user: "mach es zum testen aus")
Study: side-session kirin-aura-progress.md (10-08-49 log of 0.6.6): in hunt 1 our list-2 record 3502 (em035_000, the
calm aura B) is the only Oroshi effect alive; field by field it reads as 4U's (S). Decisive test: the aura off.
- tools/build_em011_01_arc.py TEST_AURA_OFF = True: OUR em011_01u list 2 record 3502 (path ...em035\em035_000,
  current element mask 0xFFFFFFFF = k -1, asserted) gets element mask 0, the same way as KIRIN_LIGHTNING_OFF.
- Arc diff: only effect\pel\em\em011_01u, the one mask word (4 bytes); every other file byte-same as 0.6.6.
- 0.6.6 masks, diag_efx log and TEST_STRIKE_LINE_OFF unchanged (the latter two out in 0.6.9).
- **REVERT AFTER THE TEST, WHATEVER THE RESULT:** TEST_AURA_OFF = False (the aura comes back; the user wants it).
  Streaks gone -> the aura is the source: read GU's Billboard vertex build (0xa7e768) next. Streaks still there ->
  not the aura; it stays as is.
- User test: hunt him, watch whether the white streaks still appear around him; the log.

## Attack list (the Grundregel, 2026-12-14; aiclosure em035.arc vs gu:em011_00: 86 actions)
- Every action both tables start (85): the same in both, from GU's own Kirin table under variant 1 (C for the table;
  S that variant 1 reaches them as 4U's em 35 does). "wie 4U" only after a test.
- 7/49, 7/53, 7/78 (g1 s81 em-35 / variant-1 cases): wie 4U (C, GU kept the em-35 case as variant 1).
- Next action 7/79 after 0x7ed1b8: wie 4U (C).
- 7/62 (g1 s45, both species in 4U): wie 4U since 0.7.1 (4U's arm back in his own table, GU's class runs 7/62 -> 7/63,
  C); it needs quest rank 6, which no quest of his has in 4U or GU (C), so it is not seen in play in either game.
- Strikes: 4U Oroshi HAS them as ice strikes (uShell039, C); GU posted nothing for variant 1 (section 13 correction);
  0.5.0: uShell039 ported at GU's computed points (C for 4U, not played).
- Ice effects (0.3.0, section 11): 1/6, the timed aura, 7/29 / 7/41..44 / 7/63 posted at 4U's frames (C for 4U, not
  played); the ice burst's HIT (uShell003 108) and its 4 sounds: 0.5.0 (section 13); 7/57's ice patch (uShell054,
  no hit of its own): 0.5.0; what the patch does to a hunter (Snowman): 0.8.0.
- Kirin's lightning slots on motions 0x402..0x404 / 0x409: out for Oroshi (0.3.0, S).
- Ice element of the hits: OFFEN (section 10: the dttune bytes are hitzones, S; no data switch found, C).

## How it was found (for the next port)
- Species tests: `tools/xref.py 4u em 35` / `em 34`; `tools/dis4u.py ADDR N` at each; `tools/match4u.py 4u ...`;
  `tools/variants_gu.py uEm011_00`; GU branches read in dump/gu_main/main.asm.
- Request record: 0x7eaf58's stores (+0x15, +0x18, +0x21, +0x28 position, +0x38 angle); GU field 0xcac0 by
  `tools/xref.py gu field 0xcac0`.
- AI: emc.parse of both tables, emc.em_only with op 0x46 (4U) / 0x92 (GU), GU's length table at 0x1732c8c.
- Quests: scan of every m*.arc entry of quest00 / quest01.arc: boss lists +0x28, intruder lists +0x30 (records of 0x2c),
  objectives +0xCC; stage +0xC4 (quest4u.py docstring).
- Loot: hagi4u.carve_record_4u / shiny_record_4u / record_4u / table_4u; items4u.breaks_em ranks 1..3.
- Gear: the 4U create table (gear4u CREATE_4U, 24-B rows: +4 type, +6 ID, +8 4 x {item, count}); armor_4u for rarity /
  defense / colour; +0 u16 = model.

## 0.7.0 (2026-12-15, not played): 4U's area moves and his own AI table
- Area moves on m36 (m01010, pieces: area 1 -> 7, 2 -> 2, 3 -> 4, 4 -> 5): 4U stage 13 keeps routes and own points in
  global per-piece tables, not in the emd (maps/4u/everwood/notes/plan.md section 4, C). His leave is route 0 of the
  piece (head 251, entry 7, C): walk 4U's steps (AR4W) to the piece's bush (the last step), arrive at own point 7 of
  the next piece (its bush) with 4U's facing 0xffec04[piece] (C). Piece 5 (area 4) has no bush: its own point 7 is
  (0, 0, 0) = the area centre (C; may look like a pop-in, 4U's own data). Hops 1 <-> 2, 2 <-> 3, 3 <-> 4, normal and
  weak, one hop per move (op 03 kind 2 on stage 13, C). Way = GU's walk (type 2, his own). tools/leave4u.py records13.
- His own AI table em011_01_cmdtbl (manifest field 37, tools/ai_em011_01.py; side notes study-kirin-areamove.md
  section 3): GU's em011_00_cmdtbl reduced to variant 1 with 4U Oroshi's g0 s22 (`0b 01 01`: 4U's weights, `14 30` =
  g1 s48 ice combo 2/9 7/31 2/9 7/29) and g0 s14 / s18 (`14 35` = g1 s53 hop series 2/9 2/4 2/3 2/4 2/6 7/19) back.
  Before, he ran GU Kirin's `14 0d` (lightning charge 7/17 / 7/18) and `14 0f` (hop series 2/32 2/33 2/35) there (C).
  Asserted: no reached script starts 7/17, 7/18, 2/32, 2/33 or 2/35. GU's framework edits stay GU's. GU Kirin's own
  table untouched. Its file ID comes after the shells' family (LATE_ORDER: no earlier ID moves). Reported only: g1
  s73's GU-only arm `6e CASE 0x51 -> 14 19` (op 6e not read, G); g1 s45's 4U 7/62 arm (GU has no 7/62, C).
  (Both settled in 0.7.1, next section; "GU has no 7/62" meant GU's AI table, not its class.)

## 0.7.1 (2026-12-15, not played): 7/62 and g1 s73 as in 4U
User order 2026-12-15: build 4U's 7/62. C unless marked.
- GU's class HAS 7/62: cat-7 dispatcher 0xd75bb0 (table 0xd75be0, num - 1, 79 entries) entry 62 -> 0xd76230 ->
  0xd748d4(r1 = 1, r2 = 5), the twin of 4U 0x7ea3a8 -> 0x7e9404(1, 5). 0xd748d4 step 1: frame 170 (0xd74a00), r2 == 5
  (0xd74a14) -> setAction 7/63 (0xd74a1c..0xd74b78 -> 0x76984), as 4U. Action start 0xd7049c (= 4U slot 47 0x7edc80,
  match4u S) table 0xd70580 (num - 29): 7/41..44 and 7/62 -> 0xd7061c (strike request +0x14 = 1, +0x18 / +0x1c /
  +0x15 / +0x16 / +0x20 = 0) = 4U 0x7eddac..0x7edde8. Our hooks em011_01_ice (r2 = 5: no step-2 live at 170) and
  em011_01_ice63 (old live finished, new live, frame 143 burst, 150 finished) already cover it. No code, no motion, no
  shell is missing: the motions are 7/29's (same handler, same steps; r2 only picks the 170 branch and the step-0 turn,
  0 for r2 = 5 in both games).
- What was missing: only the AI arm. tools/ai_em011_01.py now takes 4U's g1 s45 (`6a CASE 6 { 80 % 7/62, 20 % 7/29 }`
  in front of `6a CASE 4`, asserted to be the only difference). actions.toml lists 7/62.
- When it fires (C): op 0x6a = quest rank (4U 0x69ae70 = quest byte 0x8b; GU 0x84ec8 -> 0x49938 -> 0x3a8d68 = 0 / 1 /
  3 / 5 only); a case holds when its value <= the rank (GU evaluator type 26, 0x8e970: value > rank skips; Stygian's
  em057_01_ai.c reading). 4U Oroshi's quests: m01010 rank 2, event m60135 "Kirin Acquisition" rank 3 (the user's 120
  event quests; rank 6 only in m60230 / m60247 of those, m01028 / m11037 on the disc, none with em 35). So in 4U he
  never picks 7/62, and in GU (rank at most 5) neither: the arm is 4U's table and is never taken in play. At our G
  quests (rank 5) g1 s45 plays `6a CASE 4` (7/41..44 80 % / 7/29 20 %), the same in 4U at rank 5. Making him use 7/62
  at rank 5 would NOT be 4U: not done (a user decision).
- g1 s73: GU's `6e CASE 0x51 -> 14 19` out (4U = `60 03, 14 51`). Op 0x6e (GU 0x84f70) reads the s16 at this+0x73b2:
  op 0x14 (0x83ed8 -> 0x856a8..0x856f4) moves +0x73b0 there and writes the called number to +0x73b0, so it is the g1
  script called before the last call (C for the stores; S that nothing else writes them). GU's own repeat guard (after
  s81 -> s25 = 7/1 or 2/9 7/1 or 7/19, all also 4U actions), not a move; 4U has none, so it is gone.
- Asserted (ai_em011_01.py): every action that a 4U em035 script reachable from 4U's roots starts is reachable in his
  table, except 2/0: 4U's no-target idle g0 s1 -> g1 s71 (2/9, then 2/0 or 1/0 / 1/3 / 1/4 / 1/5) is GU's engine
  patrol `96 00 00`, `97 00` (Capcom's edit, both variants; GU's sleep / eating walks run there, Pink Rathian's note).
  OPEN, user decision: 4U's s71 on the Everwood would bring 2/0 back (Purple Gypceros' per-area way) but touches
  GU's patrol (sleep / eating walks). GU-only in his table (kept, GU framework): 2/44 (area kind script s83).
- Other GU edits in his table not in scope (reported, unchanged, GU's weights / framework): g0 s2, s6, s19, s20
  (weights), g1 s17 (2/13 / 2/14 swapped weights), g1 s67 (stage 0xfa = GU's number for 4U 13), g12 s0, g20 s0.
- Multiplayer: AI table data, the same on every machine; GU's own action message carries 7/62 / 7/63.

## 0.7.2 (2026-12-15, not played): the bush give-up, the calm walk and the blue charge line as in 4U
The user's decision "JA BAU ES SO" on four points of the 12-15 test (side-session studies study-kirin-bush.md,
study-kirin-bluecharge.md, study-kirin-areamove.md, study-kirin-wall*.md). C unless marked.
- **Bush give-up (core, module/area4u.c PASSES_4U).** Area 3 -> 4: he reached route step 1 at 10:53.7 and gave step 0
  (the bush (-1851, -4186)) up only at 11:40.8 = 47 s. The bush lies at the end of a gully his radius-190 body cannot
  enter under any wall rule (closest reachable 986, needed 400); 4U has the same walls and radius, so 4U cannot reach it
  either (S) and ends the step by its pass count: 0x954058 adds 1 to W+0xb4d at the end of each pass of the step script
  and takes the step as reached at 10 (`cmp r0, #10`, cleared at the next step 0x9541ac), whatever the progress. Ours
  restarted its "300 frames without a 150 gain" count on every gain. A pass of the stage-13 step scripts (group 18, s3:
  `1d 00 0e` else 2/43, then 2/42) ends at the run's passed-target test 0x92dd04: the distance to the target at the
  pass start less the frame steps W+0x3a0 (position - last position, 0x90eb4c) along the heading. GU has no passes, so
  area4u.c times a pass as that distance over the fastest ground speed of the walk (S: a body held by a wall ends its
  pass as a free one, W+0x3a0 being taken before the map-hit push: G, the order not read; 30 frames per pass before he
  has moved at all, G). The radius test (4U's 400) still ends a step at once. On the 10th pass at the exit step the
  follower says "arrived" and GU changes the area where he stands, as 4U's 0x954228 -> 0x930264 does (arrival at area
  4's centre (0, 0, 0): piece 5 has no bush, a pop-in as in 4U). Gated by the AR4W walk flag WALK_PASSES_4U, which
  tools/leave4u.py records13 sets for em 0x10b only (PASSES_4U_EMS); every other record keeps 0, so every other port's
  section bytes stay as they were (White Monoblos on m37 too). Expected now (S): about 10 x the run time of ~1000 units.
- **Calm walk alone (tools/ai_em011_01.py).** The 12-15 log: alone in area 4 he galloped (2/41 bursts) between GU move
  points (kind 5 sub 19) and stood 2-5 s = GU's engine patrol on an emptied area_patrol. 4U em035 g0 s1 on stage 13 =
  g1 s71: target kind 5 sub 2 / 3 / 1 / 0 (weights 15 / 45 / 20 / 20, params 10 / 15 / 10 / 10), 2/9, 2/0 (walk), then
  1/0 / 1/3 / 1/4 / 1/5. His g0 s1 now: stage case 250 (GU's number for 4U 13, g1 s67 `2a 01 fa` = 4U `2a 01 0d`;
  maps/4u/everwood_kirin [stage] ai_stage = 250, allocations.toml ai_stage_maps) -> weakened (op 0x35) GU's patrol body,
  else area 2 (his sleep area) GU's patrol body, any other area `14 47` (g1 s71); every other stage GU's body. Checked
  first: GU's g1 s71 = 4U's byte for byte; GU's target step 0xc4ba8 kind 5 sends subs 0..3 to 0xc5450 as 4U's 0x93aab4
  sends them to 0x93afdc (a point param x 100.0 from him at yaw + 0x4000 / - 0x4000 / + 0 / + 0x8000, both 100.0
  read); GU's class runs 2/0 (cat-2 dispatcher 0xd734a0 entry 0 = 0xd7359c, not its default). The reachability assert
  has no exception now (2/0 reached). g1 s67's case 250 also holds on the alias now: no script of his table and no
  area kind calls s67 (C), so nothing else changes. Multiplayer: AI table data and the core's stage case, the same on
  every machine; GU's action message carries 2/0.
- **Blue charge line (tools/build_em011_01_arc.py CHARGE_LINE).** em035_005 entry 1 (4U's ice-charge unit, a blue
  Polyline, posted at frame 30 of 7/41..44 / 7/29 / 7/62 -> 7/63) element mask -> 0 after effect_set; only that word of
  em035_005 changes (asserted). A look change the user chose (tell: one 4U unit goes). Belt: KIRIN_LIGHTNING_OFF +=
  200 / 201 / 261..265 (paths and GU masks asserted); 231 stays. Aura and everything else unchanged.
- **The neck in area 4 (TEST ONLY, not in the PR).** He stood at (36, 61, -890) for 23+ s running on the spot toward
  the hunter, 194 from the inner 0x2000051 wall set and >= 236 from any bit-2 wall (the third such stop, S: GU's
  map-hit holds him at the 0x51 set). The test folder's everwood_kirin has area 4's 0x2000051 / 0x2008051 wall groups
  removed (the outer bit-2 sets stay, so the hunter cannot leave): if he then gets through, the 0x51 set is proven.
  maps/4u/everwood/tools/build_everwood.py is not changed for it (the variant is made in the test folder only). Result
  (user test, 2026-12-15): without those walls hunters and Kirin both walk through the props, so they are real walls
  for everything; the test folder has the normal map again and the walls stay.

## Test probes (removed, 0.7.8)
The test builds of 0.7.2..0.7.7 carried two log-only probes in module/em011_01.c (`okprobe`: his action, position and
target in areas 3 / 4; `bushprobe`: the map-hit mask and the move flags during an area move in areas 2 / 3). They found
the bush-walk bug (GU's follower kept writing its own path point back as his target; fixed in core part 33). The user
played it on 2026-12-16: he walks to the bush and leaves there. Both probes are removed in 0.7.8; nothing else changed.
