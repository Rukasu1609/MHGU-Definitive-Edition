# Plum Daimyo Hermitaur: port plan and state

4U Plum Daimyo Hermitaur (em 108) as GU Daimyo Hermitaur variant 1 (ID 0x113, class uEm019_00, arc em019_01).
C = read in code / data, S = strong, G = guess. The 4U study: notes/study-4u.md (2026-12-09). Template package:
monsters/4u/ash_kecha_wacha (its builders, renamed). Scratch scripts of this round (numbers only):
the session scratchpad (outside the repo, not kept): plumbuild\.

## 2026-12-15 AI audit (0.1.3, PR 89 Nachtrag 3, not played)
tools/ai_em019_01.py (docstring, C unless marked): g0 s3 takes 4U's lead block back (condition 7 -> g1 s109: GU's slot
133 answers condition 7 with 4U's own test, stage 248 / area 3 / low HP, so on his Dunes it is never true, as in 4U);
his 4U patrol g0 s1 on the Dunes (route walks -> GU's engine patrol, 1/4 before a walk kept; the sleep spot walk 2/46
1/20 = GU's sleep kind). Checked: frenzy rows (1/29, core) and the slam record 50 (module) are built. New assert:
every action 4U starts on the Dunes is reached here, but 1/29 (core) and 2/33 (weakened arrival walk: GU's walk-in
runs his kind 1, which is also his leave walk; NOT BUILT, open). BUILT in 0.1.4 (PR 89 Nachtrag 4): the core's hook
arrival_walkin @0x8d22c (module/area_kinds.c, section AARV) gives GU's walk-in (op 0xa1, kind 1 asked at 0x8d228) his
own script, 4U's g20 s0 (burrowed 7/9, else weakened 2/33 / 2/1; 4U's own-point targets dropped, GU's walk-in target
stands: S), so the leave keeps kind 1. Op 0x8c the 4U way too (module/emc4u.c, OP8C: g18 s3 `8c -> 6/6`).

## 2026-12-14 supply box as in 4U (0.1.2, not played)
User rule "supply box as in 4U": 11146 / 11147 take 4U's box via quest4u.box_4u (C: 4U's start box with its 4 Maps
and 4 Cool Drinks, its deliveries from 4U's trigger records at quest +0x0C / +0x14, questData +0x58..+0x63 always
written) instead of GU hub q11111's box (supp_tpl, gone). Torch is left out (GU has none).

## Looks + AI pass (2026-12-10, not played)
- Shell and body against 4U em108 (render on its 4U mesh, scratch looksai\plum_4u_vs_ours.png): colours and atlas equal.
- One clear error fixed: em108_02_NM_MIRROR (128 x 256, twice the shell albedo) was written whole and lay squeezed on
  the shell; now its right half (tex.nm_mirror_4u_to_gu). Nothing else changed.
- AI: its only op-0x2a stage case (g1 s40: 250) is GU's; area moves: leave4u PORTS (0x113, 5, em108, 17) = 4U 17 ->
  GU 5 (it moved in test 1).

## Area moves: map 5 fixed (2026-12-10 night, 0.1.1, not played)
- Same cause as Ash Kecha Wacha's (its plan, "Area moves: the cause", C): map 5's area_link is GU Daimyo's single
  kind-7 record, and routes_seltas.area_link_file wrote only the way to sleep area 3 into it: row 3 = {3: 0} (no way
  out of area 3 at all), row 1 = {1: 0, 3: 1}, row 2 = {1: 1, 2: 0, 3: 2}, row 4 = {3: 1, 4: 0}, row 7 = {1: 2, 2: 1,
  3: 3, 7: 0}. Moves along those ways worked (it moved in test 1), every other pick (area_select: 1 -> 2 / 4, 2 -> 7,
  3 -> 1 / 4, 4 -> 1 ...) failed GU's setup, and after the first failure GU stopped all its area moves (enemy+0x1404
  bit 23). Now the full 4U hops (1 {2, 3, 4: 1, 7: 2}, 2 {1, 7: 1}, 3 {1, 4: 1}, 4 {1, 3: 1}, 7 {2: 1}); map 22
  (kind 3) was right. Only area_link changed in em019_01.arc (entry compare).
- The same record of GU's own Daimyo Hermitaur on the Dunes at night (maps/4u/dunes_night, em019_00_m32) had the same
  error: fixed there (dunes_night 0.2.2).
- Quests 11146 / 11147: user test 2 (00:03:01, quest 11146) has no `pdport:` line and no area-move line (Plum moves
  were logged only on alias maps then; now every ported monster's move start is logged: `port: map area move ...`,
  and a failed setup: `port: area move of em 113 (quest Q) FAILED at its setup (...)`; that FAILED line was removed
  again on 2026-12-15 before the PR).
- Sound: it plays GU's em019_00 sound files unchanged (call / request / bank shared), so a missing roar cannot come
  from its data (C: every id of GU's call is in GU's request). Cause not found; the bgm play line now also logs its
  quests (core bgm.c).

## State (2026-12-10)
- Data side built: `python monsters/4u/plum_daimyo_hermitaur/build.py` (dt, arc, name, items, gear, armor, weapons,
  gearw, notes, quest, pack) runs clean; tools/alloc.py, check_repo.py --all, actions.py check, translate.py check
  (zh_TW / zh_CN 0 missing) and module/build.py (data files 908400 of 1572864 bytes) pass.
- Module work 1..5 BUILT 2026-12-10 (module/em019_01.c, module/frenzy.c rows, tools/frenzy4u.py species; module
  build, hookcheck 0 problems; not played). Before that Plum fought with Daimyo Hermitaur's GU code paths for variant
  1 (study item 1: GU already gives variant 1 the 4U Plum branches at its speed, jump, homing and turn-pick sites, C).
- Not played, no render: the look (section "Look") is checked by numbers and one atlas preview only.

## IDs (allocations.toml, C: tools/alloc.py OK)
registry_index 168, em_id 0x113, donor_index 17 (GU em019_00), standin_id 0x13, standin_alt 0x413 (Stonefist, the
same class) in 11146 / 11147 (a real Daimyo Hermitaur stands in both), file_ids 0x11000..0x1103f (16 used:
0x11000..0x1100f), name_entry 275, notes_entry 143, ui_icon 222, icon_4u 116 (C: rendered tools/ui_icons.icon_4u, 115 =
the red Daimyo, 116 = the purple one), items 3127 Hermitaur Purpshell / 3128 Hermitaur Purpclaw (after Ash's 3126; 3116 / 3117 before the 2026-12-12 rebase),
armor_models 404 / 405, weapon_models w00 113, w03 96, w04 60, w07 96, w09 100, w10 92, w12 83, w13 39, quests 11146 /
11147. [size] = 4U table 0xf32008 row em 108 (495.0, 0.97, 1.17, 1.23) (C; em 107's 0.90 / 1.15).

## Choices
### Look (the user's rule 2026-12-10: 4U shape, skeleton, colours, its own shell; GU detail only where it still looks 4U)
- Model: 4U em108 MOD converted (tools/mod4u2gu.py): its own shell shape (Plum carries another skull, study item 4).
  Skeleton = GU em019_00's 40 bones with the same parents and bind positions (asserted; GU's extra bone 200, a child of
  142, is named by none of the shared hit / body data, C). C.
- Body material ('XfB__E0__m00_body' -> GU em019_00 mat 0): albedo 1024 x 512 = its 4U colours (em108_01_BM) x GU
  Daimyo's painted detail, its own 4U picture where it paints what em107 does not (tools/recolour_em019_01.py; 347 of
  2048 8-texel windows: the white stripes). Why it fits: GU's em019_00_BM top half is 4U em107_01's layout at 2x
  (luminance r 0.971, C), and em108_01 is em107_01's atlas repainted (r 0.68: same islands). Specular = GU's top half of
  em019_00_BM+A (4U em107 / em108 body masks r 0.95, C). Sphere map = its own em108_03 (GU's env_BM is em107_03
  converted, r 0.995; Plum's differs, mean diff 36, C).
- Shell material ('XfB_N__E0__m00_bone' -> GU mat 1): its OWN 4U textures (em108_02_BM, _02_NM_MIRROR, specular from
  4U's mask in the normal map's alpha), no GU detail: em108_02 is another painting (r 0.15 against em107_02 and against
  GU's shell quarter, C). Sharpness = 4U's (128 x 128 / 256 x 128).
- Frenzy overlay 'XfB_0__m01_virus' (group 50; GU's model has no group 50): kept on the 'add' template, hidden in every
  parts state (module work 5 shows it).
- 4U's body material animation (15 frames, lilac flash on fAlbedoColor / fSpecularColor; the same in 4U em107, GU
  dropped it) converted, as Ash Kecha Wacha's. Its trigger is 4U's (not read): tell the user if it shows.
- Armor Hermitaur Z (404 / 405) with --opaque-tint, helm XFS from GU Hermitaur X 402 / 403 (series 819 / 820 bytes
  11..12, C).

### Data (manifest fields; own files)
- 0 / 3 model + parts states: GU em019_00's 8 states, group 50 off (4U em108 visibility rows = em107's, asserted).
- 26 attackdata: GU's, record 50 filled = GU record 37 with 4U's converted byte 25 (0x12; record 37 0x10; 4U records
  37 / 50 differ only there, C; meaning of byte 25 not read). GU's record 50 is empty. Only module work 1 posts it.
- 30 / 31 bodydata / cambodydata: 4U em108's in GU's form (gu_form: GU's files are 4U em107's converted with bone B
  0xffff on shapes 0 / 1, bit 15 of +12 moved to bit 0, cambody without the claw records on bones 61 / 71; asserted
  byte for byte on em107). 22 / 9 records vs GU's 21 / 8: its own shell capsules on bone 142 (C: 4U em108 differs from
  em107 in records 5..11 + one extra). S that GU reads them as 4U does (the format is GU's own, GU's are em107's).
- 33 dttune: GU's file + 46 bytes where the em107 / em108 conversions differ (Emerald's rule; base HP 3300 -> 3500 at
  0x38, hitzone columns of rows 0..5 at 0x8e..0xc9). GU's file is 24 bytes longer (one record more at 0x3fa, after every
  difference, asserted). GU's hitzone row at 0xd4 is all 100 (GU replaced 4U's row): kept, the 3 differing bytes
  0xd9 / 0xdb / 0xdc not taken (DEVIATION, S: GU neutralised the row for both). etd word 24 at 0x330 (GU's generic row,
  S for the place): GU's value where GU kept em107's, GU x em108 / em107 where GU retuned it: last pair 15 / 20 -> 13 / 18.
  dtbase = GU's (conversions equal, asserted).
- 37 AI table: GU's reduced to variant 1; g0 s3 = 4U's em-108 body with 4U's lead block (back since 0.1.3: GU's slot 133
  answers condition 7 with 4U's test, C, section 2026-12-15 above), GU's added block
  left out (Ash / Emerald rule), the rank-6 case back (never matches at G rank 5). tools/ai_em019_01.py asserts every
  step. All other scripts GU's (the 27 GU changes are shared ones).
- 40..43 area files: GU em019_00's with map 5 (Dunes = 4U stage 17) from 4U em108's data (tools/routes_native.py):
  areas 1 2 3 4 7, sleep 3 / eat 3 (uEm107 slot 66 0x904578 family test, C), stay timers 4U's, routing g0 s11. 4U stay
  area 5 has no hop row / timer: not one of its areas here (C, routes_native note).
- 46..50 carves: 4U G tables in s4 (body: Purpshell 51, Purpclaw 10, Fine Black Pearl 12, Monster Hardbone 22,
  Carapaceon Brains+ 5; shiny: Purpshell 20, Crab Pearl+ 55, Fine Black Pearl 15, Black Pearl 10), GU's filler in
  s0..s3 (C). 4U point 1 / shiny set 1 are the next monsters' rows (C).
- Shared GU em019_00 (file IDs kept): motions 0 / 2 / 3, camera, effects, sounds, shells, hitsize, dtbase, dtbparts,
  action tune, doumouka, patrol (4U em108.arc ships 93 of its 100 files from em107.arc, asserted).
- AR4U / SP4U / AR4W (pack): tools/leave4u.py PORTS + DIG_STEP_SCRIPTS 'em108' (= em107's ({1}, {1})) and
  tools/spots4u.py ACTS 'em108' (= em107's 1/12, 1/20): em108.arc ships em107_cmd (C). 40 hop-states with a 4U walk,
  32 with a 4U dig at a step, none left to GU.

### Items and gear
- Materials 3127 Purpshell / 3128 Purpclaw (no GU item of these names, C). Break rewards G (BUI4): 4U groups 0 general,
  2 shell, 3 claws -> GU Daimyo's conds 10 / 20 / 30 (S for the part pairing, C for the conds); 4U group 1 (Frenzy
  crystals) left out (no GU part).
- Armor Hermitaur Z: template GU Hermitaur X 819 / 820, defense by the 4U X -> GU X ratio (86 -> 119, 46 -> 71), level
  rows GU X's 6 with Hyper Hermitaur Cortex -> Hermitaur Purpshell (Ash / Emerald rule, S).
- Weapons: 8 lines, 14 weapons (tools/gear_weapons_em019_01.py docstring): stand-ins = the GU weapon carrying the 4U
  parent's name, or its stem where GU lacks the "+" / level form (Lance 37 Bone Claw Lance, LS 54 Daimyo Cutter, Bow
  11 Daimyo's Warbow; S). Recipe items of other ports via OTHER_PORTS (Tidal, Desert Seltas Queen, Tigerstripe,
  Shrouded, Black Diablos, Monoblos); Cephalos Purpscale -> Cephalos Shard, Ceanataur Terraclaw -> Ceanataur Hardclaw
  (G). GS ice is hidden in 4U (negative value): shown, weapons4u's rule. Raw / element on GU's balance (weapons4u).
  DEVIATION: the Hammer Carmine Axe (4U 169, a Ceanataur line with one Purpshell) left out.

### Quests (hub G1, star 11; 4U has no caravan quest of it, C)
- 11146 = 4U m10820 "Hit List: Plum Daimyo Hermitaur", Dunes (stage 5): template q11109 re-staged 11 -> 5 (GU's G1
  Dunes quests are q11111 two-boss / q11120 type 3), fee 4U 800 (template money 1000, Stygian's rule), intruders
  Cephadrome 50 / Daimyo 40 / Rajang 10 (4U's, frenzy 1), sub "break its claw" -> GU type 8 code 2 (GU's Daimyo codes
  by GU texts: 1 shell, 2 claws, C).
- 11147 = 4U m10829 "Advanced: Claw Clash": template q11111 (GU's G1 Dunes hunt, fee 1300 = 4U's), Daimyo (area 7) +
  Plum (area 4) both frenzy 1, sub deliver 1 Crab Pearl+ (sub money q11107).
- Why G1: 4U Daimyo's lowest G quest m10801 is G1; GU's lowest G Daimyo hub quests q11111 / q11113 are G1 (C).
- 11146 / 11147: the next free 111NN after 11145, in no GU catalog / arc / loose file / quest group / other package (C).

### Names
- 4U emName[108] per language as 4U shows it ('Plum D.Hermitaur'; C: 4U shortens it in all five).
- Chinese: zh_CN 紫盾蟹 (community, zh.moegirl.org.cn; GU chS Daimyo = 大名盾蟹), zh_TW 紫大名蟹 (ours, G: GU chT 大名蟹
  + 紫); no Chinese release found that names it. Every other zh string is this project's translation.

## Module work (addresses C unless marked)
Built 2026-12-10 in module/em019_01.c (log prefix `pdport:`, every hook gated on ID 0x113, so Daimyo 0x13 and
Stonefist 0x413 run GU's code unchanged; not played):
- 1 slam: the pick at 0xdb88cc is a flag-conditional pair (`movweq / movne` after `cmp r0, #4`), which a hook cannot
  displace; the hook sits before it at 0xdb88b8 (past the frame-30 test), arms attackEx(this, 0, 50, 16) itself and
  leaves by MID_EXIT 0xdb88d8 (the block's pop) (C, GU disassembly).
- 2 eating cost: hooks 0xdba48c / 0xdba498 around 0x9cf7c(this, 1) put 20.0 at [this+0x75f0]+196 for that call
  only, then restore it (em009_01.c pattern).
- 3 parts path and 4 G shell kind: hooks 0xdb99b4 and 0xdbccd8 point the variant byte load at a zero byte for Plum
  (em013_06_alias.c pattern): slot 132 takes variant 0's path 0xdb9b90; 0xdbcc00 takes GU's rank >= 5 kind pick.
- 5 frenzy: the five s_quests rows above, START_ROW(0x113, em107) (4U em108's 10/217 handler: uEm107 slot 44 jump
  table case 10 -> 0x902010, tools disp4u: 0xffc9d4 for every em, C), tools/frenzy4u.py SPECIES 0x113 (108,
  0xffc9d4). No look row: Daimyo's default (overlay groups 50 / 51) as GU's Daimyo. The lilac body flash: 4U em108's
  MRL animations 'Normal_to_VirusLv1' / 'VirusLv1_to_Normal' (found by hashing the names against a 4U memory string
  scan; no 4U uEm107 call to the anim-find 0xcfba14), which frenzy.c plays by name at the frenzy start / end (C for
  frenzy.c, S that this is the flash). The frenzy aura: BUILT 2026-12-10 (below).
- Frenzy aura (BUILT 2026-12-10, not played): its own PEL u effect\pel\em\em019_01u (manifest field 17, the 17th own
  file = file ID 0x11010; build_em019_01_arc.py) = GU em019_00u + tools/frenzy_arc.add_aura('em019_01', 107):
  em108.arc ships Daimyo's em107_0 MEF (C), whose records 1013 / 1014 / 1015 (em107_006 elements 0 / 1 / 2, joint 1,
  every 40 / 30 / 30 f), 1018 (em107_005, every 40 f), 1019 / 1026 (qe013_009), 1031 (em107_102) go in as list-2 ids
  +3000 with their EFLs (4U paths) and resources; s_aura row { 0x113, 1, { 40, 30, 30, 40 } } in module/frenzy.c
  (the intervals / joint of those records, C from the build log). New visible thing: the 4U frenzy aura (4U's own
  effect files em107_005 / _006, qe013_009, em107_102) on a frenzied Plum. How found: em108.arc's MEF list (efl4u2gu.mef_records),
  the same route as Azure Rathalos / Emerald Congalala.
1. Slam: 4U slot 48 0x9034c0 posts attack(0, 50, 16) at motion 0x21a frame 30 for em 108 (0x903990; Daimyo 37). GU
   slot 130 0xdb83ec, 0xdb8898..0xdb88d4: variant 4 -> 0x40d, else 37; hook at 0xdb88cc: variant 1 -> 50 (record 50 is
   in our attackdata).
2. Eating cost: 4U 0x8fcf4c 0x93bac0(this, 1, 20) for em 108 (Daimyo 30). GU step 0xdba428, 0x9cf7c(this, 1) at
   0xdba494 reads [this+0x75f0]+196 (shared record): variant 1 -> 20 (twin S: motion order differs).
3. Parts states: slot 132 0xdb997c, variant != 0 branch 0xdb99f8 -> 0xdb9a00; variant 0 path 0xdb9b90: steer variant 1
   to variant 0's path (4U em108 runs Daimyo's parts code, C; GU's other branch is Stonefist's).
4. G shell kind: 0xdbcc00 (= 4U 0x900bf8, uShell016 post via 0x3fc428), field +8 = 1 only for variant 0 at rank >= 5
   (0xdbccd4 / 0xdbccdc / 0xdbccf4); 4U posts kind 22 / 23 for both species at G: let variant 1 through.
5. Frenzy: rows for module/frenzy.c s_quests: {11146, 0x11, 1, 3}, {11146, 0x13, 1, 4}, {11146, 0x17, 1, 5},
   {11147, 0x13, 1, 0}, {11147, 0x113, 1, 0}; Plum's own class start row (0x113); group 50 (virus overlay) shown when
   frenzied (as the other ports' frenzy look).
6. Shells, sounds, effects: none Plum-only in 4U (em108.arc 93 of 100 files = em107's, C): GU's shared ones serve.
   Shell01 post 0xdb9034 via 0x3faf28 is GU's variant-4 branch only (C): nothing to do for 1.
7. Slot 118 0xdb70fc tests variant 4 only (C): nothing to do.

## Open
- Frenzy aura: built 2026-12-10 (above); in game: does it show while frenzied, and only then.
- In game: slam damage 50, eat cost, parts states, G shell kind, the lilac flash at the frenzy start (log `pdport:`).
- Tigerstripe Zamtrios' 11493 (= 4U m10821) has Plum as intruder (weight 50, C): a guest_add / guest_in in the
  Tigerstripe package, not done here (not this package's file; the user decides).
- g0 s25 -> 2/8 / 2/9 reach for variant 1 (study item 2): not traced.
- The 16 high pairs 7/221 .. 7/255 of actions.toml (traced 2026-12-10, no change): real `00 07 nn` entries (GU's
  length table, not tokenizer leftovers), all in GU-added group-1 scripts s138..s168 (4U's group 1 has 138 scripts).
  4U never picks them: 4U em108_cmd (= em107_cmd) has no category-7 pair above 7/49 (C). In our table those scripts
  are reached only from two GU-added roots (C, call / jump closure): g0 s21 (GU jumps there only from g0 s3's
  variant else-branches `92 02 -> 20 15/16/17`, i.e. neither variant 0 nor 1; our variant-1 reduction has no jump to
  it, so never) and g0 s25 (no script of the table jumps there; entered only if GU code sets that root: who does,
  and for which variants, is not traced: the class code has no constant 25, GU's root setters 0x826e4 / 0x82938 /
  0x82a04 / 0x82ae8 / 0x82c60 take group / index from this+0x72fc / +0x72fd). From g0 s0..s20 (4U's roots) none of
  them is reachable (C). So: as 4U unless GU code enters g0 s25 for Plum (OPEN, same question as the line above). What
  the numbers mean (GU's class past its cat-7 jump table) is not read. A fix (empty s25 for Plum) would change an
  unknown GU path: not done.
- 4U class condition 7 (the lead block of g0 s3): READ 2026-12-15 in GU's twin (stage 248, area 3, low HP, a point).
- attackdata byte 25 (0x10 / 0x12) meaning not read.
- etd word 10 (AI ranges, kept GU's by --keep-ranges): third float 1500 (GU) vs 4U em108 1700; word 45 [10, 20, 35]
  vs [10, 35, 25] and word 4: GU's kept (S: GU retuned ranges), not compared further.
- Hitzone row 0xd4: GU's 100s kept over 4U's em108 values (above).
- The skull model identity (Plum's 4U shell is its own mesh; no GU shell / effect names it): look in game.
- In-game test: look (body detail, shell, flash), quests, carves, gear models (armor / weapon arcs built, not seen).

## How it was found
- IDs: tools/alloc.py free lists; quest IDs by a scan of the GU catalog 0x1595e98, the q arcs, loose questData,
  quest_group and every ../*/allocations.toml (scratch q.py / qsurvey.py).
- Look: texture correlations of GU em019_00_BM halves / quarters against 4U em107 / em108 maps at 4U size (scratch
  tex2..tex4.py), guard windows as Emerald's; a preview PNG (scratch recolour.png).
- Data: byte diffs of the dt conversions, difflib alignment of GU's dttune; emdata4u conversions of em107 / em108
  compared with GU's files (scratch dt*.py, bd*.py); attack records (scratch).
- AI: emc parse of em107_cmd / em108_cmd / GU em019_00_cmdtbl, em_only per variant (scratch ai.py).
- Loot / gear: hagi4u, items4u.breaks_em, gear4u recipes, weapons4u upgrade children (scratch loot.py, armor.py,
  weap.py, wl*.py); GU names from itemData / MsgData / armorSeriesData GMDs.
- Quests: DS.quest_4u / spawns_4u / tour4u readers; GU G1 survey of q11101..q11130 (scratch qs.py, qs2.py).
- Chinese name: web search (zh.moegirl.org.cn) + GU chT / chS GMDs.
