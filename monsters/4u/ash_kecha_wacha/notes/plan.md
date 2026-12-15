# Ash Kecha Wacha port: plan (from 2026-12-10, part of the Dah'ren + 3 subspecies work)

C = read in code / data, S = strong, G = guess. The 4U facts behind this file: notes/study-4u.md (2026-12-09).

## 2026-12-15 AI audit (0.1.7, PR 89 Nachtrag 3, not played)
tools/ai_em065_01.py (docstring, C unless marked): g0 s1 is 4U's em-90 patrol on his maps (GU 11 / 13): 4U's route
patrols = GU's engine patrol in place, his other areas and the else arm go to g0 s14 as in 4U (points around him, 2/0
2/1 2/5, 3/55 3/56 3/80, and through g1 s70 / s44 3/69 3/66 3/54). Until 0.1.6 GU's engine patrol ran everywhere, so
those never played. GU had already renumbered g0 s14 / g1 s44's stage cases for its maps (S: GU meant them to run).
Arrival: GU's, his 4U arrival actions are reached (assert). New assert: every action 4U starts on his maps is reached
here, but the frenzy start 1/9 / 1/14 (core).

## State (2026-12-10)
- Data side done and building: `python monsters/4u/ash_kecha_wacha/build.py` (11 steps, all ok), `tools/alloc.py` OK,
  `tools/check_repo.py --all` OK, `tools/actions.py check` OK, `tools/translate.py check` 0 missing / 0 glyphs,
  `module/build.py` builds (data pool 880240 of 1572864 bytes).
- `tools/release.py check` says "not releasable" only because the OTHER packages' data files are older than `lang/`
  (this port added lang keys). Their keys did not change: `tools/portdata.py pack <each>` (or a full build) clears it.
  Not done here (other packages' files are not this port's).
- Module pass 2026-12-10: frenzy rows, class start row and look row BUILT (module/frenzy.c, tools/frenzy4u.py);
  shots, sound 206, frenzy aura and the bodydata record stay OPEN (reasons in "Module work"). No C file of its own.
  Later 2026-12-10: shots, sound 206, frenzy aura, motion effects (item 7) and the bodydata BUILT (below); not played.
  Not played.

## Looks + AI pass (2026-12-10, not played)
- Normal map (C by correlation): em090_01_NM_MIRROR (256 x 512, twice the albedo) was written whole and lay squeezed
  over the fur; now its right half (tex.nm_mirror_4u_to_gu, Capcom's rule from GU Teostra / Kushala).
- Red frenzy eyes (C, 4U class code): uEm020 writes cond 7 at 0x73cfa0..0x73d008: not frenzied 32 / 64 (tired,
  0x92e998), frenzied (0x93731c) 128 / 256 -> groups 51 / 52 = the red twins of 14 / 15. The old note "51 stays hidden"
  was wrong. module/frenzy.c s_eye_swap: while frenzied the eye GU's states chose (14 / 15) is swapped for 51 / 52;
  frenzy_frame puts it back before the next parts states (S for that order: its group-50 check). s_look row now 0 / 0.
- Motion EFLs em090_004 / _005 / _012 and its frenzy aura (em090_017 / _018 / _102) now intensity='hue' (the plain
  bake clamped them pale: 40 / 8 / 28 and 48 / 4 / 8 bytes differ). frenzy_arc.add_aura(intensity=...) opt-in; other
  ports keep the default.
- Look compared with 4U em090 (render on its 4U mesh): colours, atlas and parts equal; body02 ('solid_sphere', spec
  0.5) and diffuse 1.0 (Capcom's own Kecha conversion) left as they are.
- AI: every op-0x2a stage case of its table is GU's (11 / 13 / 250 / 254, same as GU em065_00, scanned); area moves:
  leave4u PORTS (0x141, 11, em090, 1) / (0x141, 13, em090, 3) = routes_native.MAPS. No area change in test 1: still
  NOT FOUND; map_info block 11 has area 3 in its mask with 4U's timers 120 / 120 / 270 s, area_select rows present.
  A 4U-correct stay of 270 s fits the ~5 min fight. Next: ask whether it stays > 5 min; else a log at 0xc87a8.
  FOUND 2026-12-10 night: see "Area moves: the cause" below.

## Area moves: the "invisible wall" (2026-12-12, user test 4, 0.1.3, not played)
- User: Ash ran against an invisible wall at an area change several times, then flew off. Log
  Ryujinx_2026.1008.52_2026-12-12_11-25-52 (quest 11143, Steppe): 3 -> 2 fine; 2 -> 4 the first try ended without a
  result after 24 s; 4 -> 9: "route step 1 reached", then "its exit not reached on foot (900 frames without progress,
  dx -34 dz 314 to its edge): type 0, flies as in GU".
- Cause (C, 4U data + code): every route of the Kecha Wacha class (em020 / em090) runs group-2 script 1 (7 on two
  em020 routes, 8 on two em090 routes) on its LAST leg, the one to step 0: `5d`, land first if hanging (3/15, 3/12),
  turn 2/1, then 3/11 (script 7: 3/2). 4U category 3 = 0x73d038 (table 0x73d064): 3/11 -> 0x73a0cc(this, 0), 3/2 ->
  0x73a0cc(this, 2): a motion, then a rise to a target height (own-point y + a constant, cases per stage / hop). Not a
  walk. The port walked that leg on foot (GU's route follower): on the Steppe 4 -> 9 it ends at a rock face.
  S: 3/11 is his leap up and away (the motion itself not looked at).
- Fix: tools/leave4u.py JUMP_STEP_SCRIPTS += em020 {1, 7}, em090 {1, 8} (WAY_JUMP_AT, as the Zinogre class): he walks
  4U's steps up to the one before the leap and leaves from there with GU's own Kecha take-off (kind 7, 2/1 + 3/26:
  GU has no twin of the 3/11 leave). Core module/area4u.c: a WAY_JUMP_AT move of a flying species keeps type 1
  (kind 7); type 5 needs a kind-15 script, which Kecha's area_act_tbl record lacks (C: kinds 96..106, no 15).
  Under a rock ceiling (Sunken Hollow, GU's Kecha there) the map's walk rule still turns it into a walk to that step.
- New: tools/leavecheck.py lists every route step of every port / alias map that 4U does not walk and the port does
  not name. After this fix: 1 OPEN class (Nerscylla em027 / em096, script 10 -> g1 s96 with 7/60 on the first leg of
  7 -> 10, Dunes / Dunes night: not read yet), the rest reviewed (Tetsucabra's hops, Khezu, one-step dig routes).
  7/60 read in part (2026-12-12 night; how: class uEm027 category switch near 0x7a7204 -> cat 7 = 0x7a61b0 -> 7/60 =
  0x7a42c4(this, 0)): C: three phases on the action step byte: 0 = a motion (0x94e350), 1 = turn to a stored yaw
  (0x9175a8) until the motion ends, then a second motion and two 0x933144 calls (ids 44 and 45 / 46, picked by bit
  13 of a flag word, not identified), 2 = wait (0x941dbc), then chain to 7/61 (mode 0; 7/65 / 7/67 for other modes). S: a web move
  that carries her over a gap, not a walk. 7/61 and the two 0x933144 objects not read: nothing built, round 2.
  Round 2 (2026-12-13), the S above was WRONG. C: 0x933144 is attackEx (hit slots 0 / 1 with attacks 44 and 45 / 46),
  no object. 7/61 = 0x7a45ac: a loop of two side-changing run motions (a counter at work+0xbb, up to 5), each aimed
  by 0x7a9898 (the yaw to the target point work+536, offset to one side by the counter's parity) and moved by
  0x7a971c (a forward speed vector turned by that yaw; scaled by 0x911cb4 while group-1 script 96 runs with a byte
  == 100: 4U's own case for this route leg). So it is her zig-zag dash ON THE GROUND toward the route step, not a
  gap move. The port's leg is walked by GU's follower along the same ground: the gait differs, the path does not.
  Not ported (a route leg that runs a class action is a mechanism the core does not have); tools/leavecheck.py
  REVIEWED em027 / em096 script 10. leavecheck now exits 0.
- New log line (core, log only): "area4u: ... its exit, but GU's follower is not walking its path (hold bit, state):
  not ended here" when a walk reaches its exit and GU's follower cannot be told (it was silent before).
- Not solved (the user decides): Purple Gypceros on the Sunken Hollow 3 -> 8 (log 19-10-30: "exit not reached on foot,
  dx -248 dz -2979" + "no climb for em 109 ... a wall with attribute 8000408 (a ledge / climbing wall), area 3"): 4U's
  route crosses a ledge (bits 27 / 10, no bit 26), which 4U's Gypceros climbs with its ledge move (4U 0x7013f0 = GU
  0xd58838, C: stage_alias.c). Our map rule "only Khezu climbs" (no_climb_walls, 2026-12-01) also closes ledge hops,
  so he stands in front of it. Opening ledge hops (bits 10 / 27 on walls without bit 26) for every monster would be
  4U's rule, but changes the user's rule: asked in the report.
  The user (2026-12-12 night): "Ja, wie in 4U". Built in the core, narrow: a no_climb_walls wall is open only on a
  running area move's walk to 4U's own exit point (module/area4u.c area4u_route_walk: move runs, phase 0, a walking
  move type, the picked AR4U entry has AR_EXIT), for every monster on a map with a climb rule; in a fight the rule
  stands, bit-26 walls stay closed, ceilings and wall walks stay Khezu's. 3 -> 8 has no route steps (tools/leave4u
  walk_records: none for it): the exit is 4U's own point (-130, 1240, 7116), 1480 above area 3's floor (-242), so
  this is a tall ledge, the one the user saw him fail at on 2026-12-01 ("climb, stuck, fall, play dead", with GU's
  route then). S that GU's ledge move d58838 carries him up now that the walk aims at 4U's point; G until played.
  New log line "port: <map> ledge open for em .. on 4U's route out of area ..".
- Downward shots through the vine floor missing (user): the log's 60 "akport:" lines are handlers a / b / d only;
  handler c (GU 0xf56aa0, motion 0x24d) never shows. Not found yet. em065_01.c now logs each handler's first three
  passes with its action, outside the 60-line budget, so the next test tells whether c runs at all.
  Round 2 (2026-12-13), read, nothing built: "never shows" proves nothing: the log holds exactly 60 akport lines (30 d
  + 27 b + 3 a), the budget was simply used up. C: handler c = actions 7/59 (mode 0: three balls, 4U uShell012 31 =
  GU 0x118 kinds 3 / 4 / 5; the frames were not read) and 7/65 (mode 1: uShell003 155 = GU 0x117)
  (tools/disp4u.py 0x7441cc 0x1cb; cat-7 dispatcher 0x7441cc on W+0x1cb). It sets posture 6 (hanging), motion 0x24d,
  aim vector (0, -0.75, 0): the downward volley. The AI starts 7/59 only from g1 s17, called only in g0 s7 under
  class condition 1 == 2 (4U 0x7469b0 = GU 0xf4d1f0, equal in both, C): posture 6 AND the motion is one of 0x243,
  0x244, 0x24d, 0x510, 0x511, 0x51d, 0x521, 0x524 (S: the hang from a ceiling; value 1 = the other hang, whose
  selector g0 s8 has no 7/59). GU's table and the port's hold the same calls (scratch aicall.py). GU's handler
  0xf56aa0 and the hook at 0xf56b40 re-read: r9 only feeds the gates 0xf56bdc / 0xf56bec / 0xf56c8c, ids 0x117 /
  0x118 are in ak_fid: the hook is right (C). So either he never reached that hang in the test (S), or the log was
  full. The next test's "akport: handler c runs" line decides; if it is missing, ask the user where in 4U he hangs
  for it (area) and compare that area's hang points.

## Area moves: the cause (2026-12-10 night, 0.1.1, not played)
- User test 2 (log Ryujinx_2026.1008.52_2026-12-10_20-47-56, quest 11143 from 00:04:02, area 3, killed with damage
  cheats): again no area change, no move line.
- Cause (C, GU code + its data): map 11's area_link is GU Kecha Wacha's single record of kind 7 (normal + hunger +
  sleep). tools routes_seltas.area_link_file wrote the SLEEP WAY into every record with bit 4, so this record named
  only the areas on each area's way to sleep area 9 (row 3 = {2: 1, 4: 2, 9: 3}; 8 and every way back missing).
  GU's next-hop 0xb31a0 (row of the record by reason: 0x7618 normal / 0x761c hunger / 0x7620 sleep; 0x69a33c reads
  row[from][to]) returns 255 when the destination is not 1 hop away and a neighbour's row lacks it. The setup 0x8f004
  then fails (0x8f260 / 0x8f1b0): enemy+0x1404 |= bit 23, and the area decision 0xb8568 returns at 0xb85b0..0xb85bc
  (+0x1406 bit 7) for good (cleared only by the reset 0xb8c54, mask 0x68828). From area 3 4U picks 8 at 70 % (area 3
  routing: 2 30 % / 8 70 %): one failed pick and Ash never moves again, not even weakened / hungry. Every GU kind-7
  record is a full hop table (C: no GU kind-7 record has a one-way pair; GU's kind-6 records do use the sparse form).
- Fix (C): area_link_file keeps the full 4U hops in a record that serves normal moves too (kind bit 1); only a record
  without bit 1 gets the sleep way. Map 11 now: 2 {3: 1, 4: 1, 8: 2, 9: 2}, 3 {2: 1, 8: 1, 4: 2, 9: 3}, 4 {2, 8, 9: 1,
  3: 2}, 8 {3, 4: 1, 2, 9: 2}, 9 {4: 1, 2, 8: 2, 3: 3} = 4U's links (routes4u em090: 2-3, 2-4, 3-8, 4-8, 4-9). Map 13
  (separate kinds 1 / 2 / 4) was right. Only area_link changed in em065_01.arc (entry compare).
- Check (scratch hopcheck.py, GU's 0xb31a0 simulated over every built package: normal moves to every area_select
  destination, hunger to every eat area, sleep to every sleep area): Ash, Plum and the Dunes-night Daimyo were the
  broken ones; now none, except GU Gypceros on the Sunken Hollow (em009_00_m31, map 13: area 4's row has no way out;
  another cause, not this package; a follow-up).
- New log lines (core, log only): `port: map area move (quest Q) of em 141: area A -> N, destination D, type T,
  reason R` at every move start of a ported monster, and `port: area move of em 141 (quest Q) FAILED at its setup
  (...)` when GU's setup finds no next area (after that GU makes no more area moves for it). (2026-12-15, before
  the PR: the FAILED line and its two log-only hooks, and the `akport: handler c runs` line, were removed again; the
  move-start line stays.)

## Test 1 (final1, user, 2026-12-10, log Ryujinx_2026.1008.52_2026-12-10_18-29-08, quest 11143)
- **White shots: FIXED (not played).** Cause (C, tools/fxsheet.py on the built arc): the shot EFLs em090_000 / _009 /
  _011 were converted with the plain Intensity bake (efl4u2gu intensity_word: RGB x 2, clamped per channel). 4U's
  orange units at Intensity 1 (ffa84c, ffc165, fec580, d0cb95 ...) came out ffff98, ffffca, ffffff, ffffff: pale /
  white. 4U clamps colour x texture per pixel, so its balls stay orange wherever the texture is below half. Fix:
  tools/shots_em065_01.py converts them with intensity='hue' (new opt-in in tools/efl4u2gu.py: RGB x min(2, 255 /
  brightest channel), no channel clamps, 4U's hue kept): ffa84c stays ffa84c, e0b450 -> ffcd5b. Only these 3 EFLs
  changed in em065_01.arc (byte compare). Other ports' conversions unchanged (default path untouched). The motion
  effects (tools/effects_em065_01.py) still use the plain bake: not checked against 4U here (follow-up if the user
  sees pale fire there).
- **No area change: NOT FOUND (time-boxed).** Log: no `area4u:` line for em 0x141 (its AR4U has the hops 3 -> 2 / 3
  -> 8), so GU's engine never started a move. Checked equal in shape to GU Kecha Wacha's and to Plum's (which moved
  in the same test): map_info block 11 (areas 2/3/4/8/9, timers set for every area, area 3 = 120 / 120 / 270 s),
  area_select rows of area 3 (Status 4 / 2 / 0), area_link kind 7, the AI table (g0 s0 GU's; g0 s2 = 4U em-90 body,
  asserted). Area 3 is not a GU Kecha Wacha area on map 11 (GU: 2/4/8/9). The fight lasted about 5 minutes
  (shots 12:50..16:22, kill 17:47); area 3's longest 4U stay is 270 s, so a 4U-correct stay is possible. Open: ask
  the user where it stood, whether it limped, and whether damage cheats were on; then a log line at the stay-timer
  set-up (0xc87a8) if needed.
- **Sound (A, all ports): NOT FOUND.** Its request / bank / waves are consistent (every bank wave in the arc, request
  bank indexes valid, levels as GU's); the log shows GU asking for the music (Find_loop 0x909, Rajang 0x17, stage
  0xb) with loaded STQRs.
  Test 2 (2026-12-10 night): still NOT FOUND. Checked (C, scratch sndids.py): every request id its sound call
  (GU's em065, 180 records, 85 ids) names is in its request (276 entries, no duplicates), every own-bank group its
  request names is in its bank; its request 0x10fce loaded in the log. Ryujinx's "Unmap of memory pool failed" lines
  come every minute from the village on (not ours). New: the bgm play line now also in its quests (core bgm.c),
  with "NO STQR" when the music's slot is empty.
  Test 3 (2026-12-11, final1): "no roar" (Rusted Kushala Daora the same). CAUSE (S, 0.1.2): the arc order. Its bank
  sat at arc index 29, before 169 of the 175 waves it names (GU's em065_00\wav\*; only its 6 own 4U waves came
  before it); every GU enemy arc and every other port puts a bank after all its waves, and GU's bank ready check
  (0x876774) drops a wave that is not loaded yet (monsters/4u/rusted_kushala_daora/notes/plan.md Deviation 2 has the
  whole trace). So its roar (requests 151..153 = bank group 10 'em065_vo_bind', posted by GU's shared call in motions
  0x013 of bank 0 and 15 of bank 5, C) and nearly every other sound of it stayed silent. Request data = GU em065_00's
  but 200..206 (C); memory not the cause (its own waves 0.62 MB). Fix: tools/snd4u2gu.py sound_order in
  build_em065_01_arc.py (files byte-equal, only the order). Log lines "sound: ash_kecha_wacha ..." (core se4u.c).
  Not played.

## Look, round 2 (2026-12-13, 0.1.4, built, NOT played)
User test 2026-12-12 (pictures 3 / 4 = port, 5 = 4U): "the reddish tone is missing, the black marks in the fur look odd".
- Compared with 4U (C): the port's albedo colours = 4U em090_01_BM (equal); em090's material constants = em020's in 4U
  (so Capcom's Kecha Wacha conversion applies: diffuse 1.0, specular 0.3 / 30); the only material animation is the
  15-frame albedo darkening shared with em020, which GU's Kecha Wacha does not have either; the additive `m00_add`
  layer covers only groups 12 / 13 (the ear emblem, 42 / 40 vertices): it does not wash out the body (a guess of
  mine, disproved).
- The "black marks" (S): the fur tufts are cards of the alpha-tested material `far`, cut by the albedo's alpha. 4U's
  mask has one texel per hair tooth; at GU's resolution that shows as blocky dark / white bars. Fix (0.1.4,
  build_em065_01_arc.py fur_mask_hd): em090_01_BM is built 1024 x 1024 = its own 4U colours enlarged (bicubic) +, on
  the tuft islands both 4U masks share (em090 alpha byte-equal to em020's there, asserted but for the texels where
  one of Ash's own plate masks touches an island: 26 of 8598, left out), GU em065_00_BM's alpha (Capcom's 1024
  version of that mask, IoU of the cut texels 0.7+, asserted). A changed look, told to the user: finer tuft edges,
  no colour change.
- The missing reddish tone: NOT found, nothing changed. No data difference to 4U was found (above); S: GU's lighting
  on the white fur with Capcom's Kecha material. Making him darker / redder would be a look change beyond 4U's data:
  only with the user's word. User, 2026-12-13: "Nein, so lassen" = his colours stay as they are, closed.
- How found: scratch matdump.py (materials 4U / GU / port side by side), animdump.py (material animations),
  meshdump.py (groups per material), ashmask.py (the three masks as one picture).

## The user's rule on looks (2026-12-10)
"Ash must look exactly like in MH4U: its own 4U model shape, skeleton and 4U colours. Sharper textures via GU detail
(the Emerald way) are fine ONLY where the result still looks like 4U; where GU's atlas/detail would change the look,
keep Ash's own 4U textures."
Applied: its atlas is NOT GU Kecha Wacha's (below), so this version uses Ash's own 4U textures throughout; no GU
detail is laid on it.

## Identification (C)
- 4U em 90, run by Kecha Wacha's class uEm020; em090.arc ships em020's AI table byte for byte (study item 1).
- GU: Kecha Wacha class uEm065_00, variant 1 = ID 0x141; GU pair 0x41 -> registry 53 (donor_index 53).
- package.toml: class Fanged Beast, 0.1.0, requires_core 4.2.0, requires ["frenzy"] (its 4U quests spawn it and
  partners frenzied), [size] = 4U em90's size row (equal to em20's, C).

## IDs (allocations.toml)
- registry_index 167, name_entry 274, notes_entry 142, items 3122..3126 (3111..3115 before the 2026-12-12 rebase on 5.0.0, where main took 3101..3111) (final: the four are numbered in build
  order, Ash first, Dah'ren Mohran last; issue text updated 2026-12-10).
- ui_icon 221, file_ids 0x10fc0..0x10fff (25 used 2026-12-10: 16 own fields, 4 shell defs 0x10fd0..0x10fd3, then 15 / 18 / 20
  / 23 / 30 at 0x10fd4..0x10fd8), icon_4u 99 (C: rendered 4U cmn_micon: 99 = the
  grey-blue Kecha Wacha, 22 = Kecha Wacha, 100 = Berserk), armor_models 426 / 427, weapon models w00 103, w03 89,
  w06 55, w07 86, w08 83, w13 19.
- Quests: 1071, 11143, 11144, 11145 (pool extended; each checked free: no q%07d.arc, no loose questData, no
  quest_group entry, not in the event catalog, not in any sibling allocations.toml).
- standin_id 0x41 (Kecha Wacha), standin_alt [0x22, 11143, 11144] (Giadrome where a real Kecha Wacha stands: 11143's
  intruder, 11144's partner).
- When the IDs change: lang keys of [text] carry the text-table IDs (armorSeriesData.13470.., weapon..MsgData..,
  itemData.6222.., HN_MonsterListMsg.240); re-run `translate.py check` and move the keys by hand.

## Model and textures (tools/build_em065_01_arc.py)
- 4U em090 MOD converted (tools/mod4u2gu.py); skeleton = GU em065_00's (40 bones, same ids / parents, bind positions
  equal, C).
- Atlas check (C, 2026-12-10, scratch analysis): GU em065_00_BM (1024) matches 4U em020_01_BM's layout (r 0.92 at 256);
  Ash's em090_01_BM against GU r 0.50, against em020 r 0.49; 466 of 1023 8-texel windows are Ash's own painting and
  several islands are moved (ears, spots). So GU's detail would change the look -> Ash's own textures (user's rule).
- Textures: Monoblos' textures() (albedo BC3 + specular '+A' from the 4U mask, normal map BC5). body01 (mask type 2 =
  normal-map alpha) and body02 (type 1 = BM alpha) share em090_01_BM: two specular maps, '+A' and '+A2' (C).
- Materials: the four GU Kecha Wacha has (far, body -> body01, eye, m02_add) take GU em065_00's own materials (its
  shading, as Emerald's model); the two Ash-only ones by templates: body02 (E0 with a sphere map) 'solid_sphere',
  m00_add 'add'. Every 4U material animation converted (body01, far, body02: 2 each). (S: that the GU materials shade
  the 4U textures like 4U; a screenshot tells.)
- Parts states: GU em065_00's (19). Its 4U visibility rows pair the meshes as GU's states do (6/9, 7/8; 102) (C).
  Groups 50 / 51 / 52 (in 4U em020 too, dropped from GU's model; 4U shows 50 only under cond 10 = the frenzy look and
  51 / 52 under cond-7 bits 128 / 256) are hidden in every state (Monoblos' rule, C for the rows).

## Motions, data (C unless marked)
- Bank 0: GU em065_00_0 (39 slots) grown to 41 with 4U em090_0's slot 40 (93 frames): only Ash's table starts it
  (2/20; GU's handler 0xf4eea0 requests motion 40, study item 4). Banks 2 / 3 / 5 shared (4U em090 = em020).
- dttune: GU's + the 31 bytes where 4U em020 -> em090 conversions differ (Emerald's rule), base HP 3500 (Kecha 3800).
  Where GU retuned such a byte too (0xdc..0xe2, 6 bytes, u8 chances), GU's value x em090 / em020 (G: a ratio rule for
  retunes; the bytes' meaning not read). dtbase equal (asserted).
- attackdata / hitsize / cambodydata of em090 = em020's (asserted): GU's shared. bodydata differs (1204 vs 1160 B, one
  more record): GU's shared, OPEN.
- Carves (tools/hagi_em065_01.py): 4U has G tables only -> hagi s4 (class 5); s0..s3 GU's filler.
- Break rewards (tools/items_em065_01.py): 4U rank 3 only; groups 0 / 2 / 3 / 4 -> GU conds 10 / 20 / 30 / 40 (S: by
  GU em065_00's bui conds and order).

## AI table (tools/ai_em065_01.py, C)
- 4U switches on em in g0 s0, g0 s2, g1 s85. GU kept g0 s2 / g1 s85 as variant switches (g1 s85 arms = 4U's, asserted)
  and dropped g0 s0's.
- g0 s2: 4U's em-90 body; GU's addition (`4b 00 00 13 00 -> g0 s20`, for both variants) left out (Emerald's rule).
- DEVIATION from the task's "g0 s0 -> s18": g0 s0 stays GU's. 4U's em-90 arm `20 12` starts g0 s18, 4U's area routing
  script in 4U's area language (ops 0x03 / 0x40 / 0x4a ...). GU replaced that whole mechanism with its engine area move
  (g0 s13 = `94 00 00 95 00 00`, reading the area files); 4U's 0x03 area op does nothing in GU (porting guide,
  Tigerstripe, C there). Sending Ash to s18 would leave it without area moves (S). Its 4U routing is therefore carried
  by its own area files (next section), read from s18, and by the core's AR4U / SP4U sections.

## Areas (C unless marked)
- Own area_link / area_eat / map_info / area_select (fields 40..43): GU em065_00's with maps 11 (4U stage 1) and 13
  (4U stage 3) from 4U em090 (tools/routes_native.py), routing read from g0 s18 only (routes4u's own pick takes Kecha
  Wacha's s13 on stage 3, study item 5).
  - Map 11: areas 2, 3, 4, 8, 9 (area 3 included, as in 4U), sleep 9, eat 2, its 4U stay timers.
  - Map 13: areas 1, 2, 4, 5, 7, sleep 7, eat 2, its 4U stay timers.
  - Every 4U hop has GU points for Kecha Wacha's move types: none blocked, no detour.
- area_eat: GU's record of the species kept on both maps (it has one).
- Core tool entries: tools/leave4u.py PORTS (0x141 on maps 11 / 13 from em090 stages 1 / 3), tools/spots4u.py ACTS
  'em090' = em020's acts (one table): SP4U 4 spots (eat area 2 on both maps, sleep 9 / 7; map 13 has two sleep
  routes).

## Quests (tools/build_em065_01_quest.py docstring for every source)
- 1071 = m01020 caravan 10 -> village 10 (star 10, class 5), Ancestral Steppe, frenzied, sub "Suppress its Frenzy".
- 11143 = m10804 G1 -> hub G1 (star 11), Ancestral Steppe, intruders Kecha Wacha / Rajang, sub wound ears.
- 11144 = m10817 G1 -> hub G1 (star 11), Primal Forest, Kecha Wacha + Ash, sub Large Beast Tear.
- 11145 = m10832 G1 -> hub G1 (star 11), Primal Forest, hunt all: Iodrome + Ash, then Najarala; sub capture Iodrome
  (GU subquest type 2 for capture: S).
- Stars: GU's lowest G Kecha Wacha hunts q11107 / q11127 are hub G1, 4U Kecha Wacha's lowest G is G1 (C).
- Left out (no GU item): Torch in supplies, Power / Spd Nectars, Ioprey Piel, Tough Bird Wyv Hide (their chance goes
  to the most likely item, the builder's rule). No Arena / event quests. It intrudes in no 4U quest (C).

## Gear (tools/gear_em065_01.py, tools/gear_weapons_em065_01.py)
- Kecha Z armor on GU Kecha X 811 / 812 records (defense 76 -> 103, 41 -> 62 by gu_scale), models 426 / 427 from the
  4U pieces (--opaque-tint --alpha-test-4u). 13 weapons in 6 lines on the GU weapons that carry the 4U parent's name.
- PACKAGE-SPLIT substitutes: P.Rathian Shard -> Rathian Shard, B.Gravios Crown -> Gravios Crown (G: the closest GU
  item; the real ones live in other packages). Fan Club gear left out.

## Chinese (lang/zh_TW.toml, zh_CN.toml, by hand; translate.py apply NOT run)
- Name 白猿狐 = official: Monster Hunter Stories 2's Chinese release names Ash Kecha Wacha 白猿狐 (monstie 70 in the
  3dmgame / gamersky Stories 2 guides; silver-grey, fire). Found by a web search 2026-12-10; the task's fallback 灰迅猴
  was not needed.
- 138 keys per language: this project's translations (unofficial) in GU's own terms (奇猿狐, 牙獸種, 狂龍病毒, GU's
  Kecha X piece names with Z, GU's Kecha item name patterns 白猿狐的豪剛毛 ...). Weapon names are this project's (no
  Chinese release names them). Glyph check: 0 characters GU's font lacks.

## Module work (not written; addresses from notes/study-4u.md, C unless marked)
1. Shots: GU's Kecha Wacha handlers post their shells only for variant 0 -> Ash shoots nothing. 4U 0x73f524 (motion
   0x24e) -> GU 0xf538a4 (branch at 0xf539e4); 4U 0x73f8a4 (0x250) -> GU 0xf53b4c (0xf53c9c / 0xf53d28); 4U 0x742a88
   (0x24d) -> GU 0xf56aa0 (0xf56bdc); 4U 0x741050 (0x272 / 0x273, Ash-only 7/72 / 7/73) -> GU 0xf5513c (S). 4U posts
   uShell003 kind 155 (Kecha 46) and uShell012 sub 31 / 32 (Kecha 0 / 5): Ash's own shell family copies + the core
   shellswap (Berserk's rule: full 4U behaviour, not GU shells with a 4U look).
   Module pass 2026-12-10: NOT BUILT (OPEN, data first). The gate is steerable (C, GU disassembly): 0xf539e4 `ldrb r0,
   [r9]; cmp r5, #0`, then `cmp r0, #0; bne` (skip) on both paths (0x117 kind 2 via 0x3faf28, 0x119 via 0x40d370,
   request 0x48c4f0 at 0xf53af0); a hook there with r0 = 0 and MID_EXIT 0xf539e8 would let Ash post GU's Kecha
   shells. That alone = GU shells with Ash's look (half done, the user's 2026-12-07 rule). Full 4U needs data first:
   Ash's own family copies of GU 0x117 / 0x119 / 0x116 with its records 26 / 27 status (+0x0c 1 -> 5, +0x0d 4 -> 0),
   its em090_000 / 009 / 011 EFLs on its own PEL (not converted), a tools/shots_em065_01.py like Red Khezu's; and the
   content of uShell003 kind 155 (OPEN). Then the four gates + shellswap port entry.
   BUILT 2026-12-10 (not played): what Ash's shots are in 4U (C, 4U tables): uShell012 sub 31 / 32 = records 26 / 27
   (Kecha 0 / 4) and uShell003 154 / 155 (Kecha 26 / 46) differ from Kecha's only in the element word +0x0c: 0x0401
   (water + waterblight) -> 0x0005 (fire element, no blight) for the balls, 0x0201 (fireblight) for the splash / the
   mode-1 hit; flight effects em090_000 / em090_009, impact em090_011 (Kecha em020_000 / _009 / _011), all mask -1;
   speed, life 180, sounds 202..205 shared. So issue #31's "it spits fire" is right (C): fire balls whose splash
   inflicts fireblight. uShell003 155 / 154: no effect, sound 205 / none, window 10 + 10 (154), as 46 / 26.
   - data: tools/shots_em065_01.py: copies of GU families 0x116 / 0x117 / 0x118 / 0x119 under em065_01 paths (same-
     length renames), each def on its PEL u, HDS element words by Capcom's own rule (read on GU's families: 4U 0x0401
     -> GU 0x0211 = Kecha's, 4U 0x0201 -> 0x0205 and 0x0005 -> 0x0005 = Rathian's em001_00): shell00 entry 0, shell13
     / shell23 entry 0 -> 0x0005, shell01 entries 1 / 2 -> 0x0205; def file IDs 0x10fd0..0x10fd3 (after the 16 own
     fields). Its PEL u effect\pel\em\em065_01u (field 17) = GU em065_00u with list-2 records 0 / 10 / 1 / 2 / 11 / 12
     on its converted 4U EFLs em090_000 / _009 / _011, mask -1, GU's colour override (RGB lerp 0.4 to black) off: 4U
     posts them uncoloured (ids, joints, offsets, scale: GU's).
   - module: monsters/4u/ash_kecha_wacha/module/em065_01.c: hooks em065_01_shot_a..d at each handler's variant load
     (0xf53950, 0xf53bf8, 0xf56b40, 0xf55634: `mov rX, r4; ldrb r0, [rX, r0]!`) point it at a zero byte for Ash (the
     variant pointer rX is read only by the post gates 0xf539e4, 0xf53c9c / 0xf53d28, 0xf56bdc, 0xf556fc: C, every
     use listed), so GU posts Kecha's shells; em065_01_shellswap (core module/shellswap.c, any for 0x116..0x119)
     gives every such request owned by Ash its copy. 0xf5513c's gate (0xf556fc) is the same shape as the others (C,
     read 2026-12-10). How found: tools/dis4u.py / a4u.py on the four 4U handlers, GU main.asm by hand.
   - New visible things: Ash's 4U fire balls / fire splash (em090_000 / _009 / _011) instead of nothing; the hit
     inflicts fire / fireblight (4U's) instead of nothing.
   - AI (issue #31 "mask more often when not enraged"): the table carries 4U's em-90 arms of g0 s2 (Ash's selectors
     g0 s16 / s17 against Kecha's s3 / s4, picked by the state cases 0x1002 / 0x1000 / default; GU's variant-1 bodies
     = 4U's, C). READ 2026-12-10: the weights do NOT make the difference. The "mask" moves = the actions 4U slot 47
     sets the Ash flag for (1/6, 8, 13, 14; 2/2, 3, 4, 6, 7, 20; 3/57, 61; 7/7, 18, 19, 21, 22, 24, 25, 29, 30, 56,
     59, 60, 65; 10/171, 173, 190); their share of the actions a selector starts (weights followed into every
     group-1 script, condition cases counted alike: S as a measure) is Kecha s3 67.2 % / Ash s16 67.6 %, Kecha s4
     68.5 % / Ash s17 68.7 %. Ash's selectors move part of 2/2 to its own 2/20 (motion 40): s16 2/2 12.2 % + 2/20
     15.1 % against Kecha s3 2/2 26 %; s17 12.7 % + 18.7 % against s4 28 %. What makes Ash mask more when calm is the
     class (C): for em 90 only, 4U slot 47 sets the flag at the start of those moves and slot 48 then treats the flag
     like rage (state word 0 instead of 0x8000, 0x745a3c); GU keeps both for variant 1 with the same lists (slot 129
     0xf4cdf0: cat 1 0x6140, cat 2 0x1000dc, cat 3 57 / 61, cat 10 171 / 173 / 190, and the cat-7 jump table
     0xf4ce9c, decoded now: 7, 18, 19, 21, 22, 24, 25, 29, 30, 56, 59, 60, 65 = 4U's; slot 130 0xf4d9d8). The built
     table carries 4U's weights (C): its g0 s16 / s17 are 4U's bytes and the action distribution they give through
     its group 1 equals 4U em 90's exactly (g1 s54 differs from 4U's em-90 bytes but starts the same actions). How
     found: scratch ai3.py (emc tokens, em_only per em, weighted walk), GU 0xf4cdf0 / 0xf4ce9c / 0xf4d9d0 by hand.
2. Sound 206 at joint 131 in those four handlers (4U 0x312484 -> GU twin 0x4efb98, module/se4u.c): GU dropped it.
   Needs Ash's own sound bank snd_em090 in the arc first (5 waves differ from em020's).
   Module pass 2026-12-10: NOT BUILT (OPEN). 4U em090's request has id 206 (Ash only; em020's request lacks it, C);
   GU em065_00's request (275 entries, which Ash's arc uses) has no 206 (C): it needs Ash's own request + bank
   (Rusted Kushala's way, data side) before a se4u call can play it.
   BUILT 2026-12-10 (not played): tools/sound_em065_01.py: its own request + bank (field 13, sound\se\em\em065_01\
   snd_em065_01 = GU em065_00's under its path), its 6 own 4U waves (breath_pre_atk, breath_att, shell_seq,
   shell_impact, breath_atk_fail, kachikachi_pre_atk; lossless) at 4U em090's bank level byte, bank group 20 + the
   kachikachi entry, requests 200..205 with 4U em090's differences to em020, request 206 (4U's, -2 dB Capcom re-level,
   G). The post: em065_01.c, in the same four hooks: 4U's frame tables (C, 4U 0xe0a290 {66, 85, 91}, 0xe0a2a0 {13, 28,
   46, 54}, 0xe0a2c8 {10, 57, 66, 84}, 0xe0a2b8 {5, 15, 27}) on GU's counter byte [+0x1428]+0x1a2 (4U +0x145), GU's
   frame test 0xb0a30, sound 206 at joint 131 (shell_snd_joint_pos = GU 0x4efb98). New audible things: the kachikachi
   sound before its shots; its own 4U shot / breath waves (GU played Kecha's GU recordings). Not carried (G): 4U
   requests 1000..1009 / 1021..1026 (only in em090's request; no post found).
3. Frenzy rows (module/frenzy.c s_quests), printed by the quest builder: {1071, 0x141, 1, 0}, {11143, 0x41, 1, 3},
   {11143, 0x17, 1, 4}, {11144, 0x41, 1, 0}, {11144, 0x141, 1, 0}, {11145, 0x141, 1, 0}, {11145, 0x44, 1, 0}; plus the
   class start row for 0x141 (Ash's frenzy look: group 50 under cond 10).
   BUILT 2026-12-10: the 7 rows; START_ROW(0x141, em020) (4U's 10/217 handler: Kecha's 0x744984 -> tools disp4u
   0xfd93ec for every em, C); tools/frenzy4u.py SPECIES 0x141 (90, 0xfd93ec); look row { 0x141, 0, 51 } (4U em090
   ties only group 50 to condition 10; 51 / 52 are condition-7 bits 128 / 256, C via emdata4u.part_rows: 51 stays
   hidden while frenzied, 50 shows).
   Frenzy aura BUILT 2026-12-10 (not played): its PEL u (field 17) + tools/frenzy_arc.add_aura('em065_01', 90): its
   own 4U em090_0 records 1013 / 1014 (em090_017 elements 0 / 1, joint 4, every 40 / 30 f), 1015 (element 2, joint 3,
   40 f), 1018 (em090_018, joint 3, 50 f), 1019 / 1026 (qe013_009), 1031 (em090_102) as list-2 ids +3000; s_aura row
   { 0x141, 4, { 40, 30, 40, 50 } } in module/frenzy.c (C, build log). New visible thing: its 4U frenzy aura.
4. Ash flag [+0xcac0]+3 (4U slot 75 / 48 / 47 twins, GU 0xf58b2c / 0xf4d94c / 0xf4c7ec): GU kept it for variant 1 (C);
   the cat-7 list of 0xf4c7ec against 4U's: DONE 2026-12-10 (C): jump table 0xf4ce9c = 4U's 13 actions (item 1, AI).
5. Motion 40: data only (bank 0 above); nothing in code.
6. Capture subquest of 11145 (GU type 2, S): check in game.
7. Effects: own MEF em090_0, 16 EFLs, ef_em090 model (study item 4) not in this version; GU Kecha Wacha's effects are
   used. Per the user's rule (GU effects for moves GU has, own effects for its own) a later step.
   2026-12-10: the effects its CODE posts are carried: the shot flights / impact (em090_000 / _009 / _011, item 1) and
   the frenzy aura (em090_017 / _018 / _102, item 3), with ef_em090 and their textures (converted by the build).
   Its MOTION effects BUILT 2026-12-10 (not played; tools/effects_em065_01.py, Emerald Congalala's route):
   - 4U (C): em090's motion banks are em020's but for the effect events of six motions: bank 2 anims 77 / 78 / 80
     (0x24d / 0x24e / 0x250, the shots) and 117 (0x275): Kecha posts 3 (em020_005) + 10 (em020_004 element 1, the
     water at the mouth), Ash posts 3 (em090_005, 4 posts), 11 / 12 (em090_012) and its mouth fire 20..51 (em090_004
     elements 0 / 1, joint 131, one post each); bank 5 anim 40: Kecha 12 (em020_014), Ash 10 (em090_014, same
     placement); bank 0 anim 40 (Ash only): 61 = qe006_001 (common dust) at frame 82; bank 3 anim 100: 500
     (qe006_001), where GU's Kecha PSL already has PEL c 50 at frame 10 (nothing added). Every em090 EFL differs
     from em020's (Ash's fire versions).
   - GU (C / S): Kecha's PSLs carry GU ids: anims 77 / 78 / 80 / 117 slots 200 (em065_00_004, joint 131 = the rebuild
     of 4U 3: same first frame, S) and 210 / 210 / 211 (em065_00_003 mask 1, joint 131 = the rebuild of 4U 10: 112..155
     against 117..160, S); bank 5 anim 40 slot 301 (em076_00_004 on joint 51: Capcom's stand-in for 4U 12; 290 / 300 =
     4U 8 / 9, C).
   - Built: PEL u list 1 + its records 3, 10, 11, 12, 20..51 (efl4u2gu.pel_record motion / mef_rotation) on its 4U
     EFLs em090_004 / _005 / _012 / _014 (converted, 4U paths); own PSLs of banks 0 / 2 / 5 (fields 18 / 20 / 23):
     in those motions GU's Kecha slots 200 / 210 / 211 (and 301) out, its 4U slots in at 4U's frames, GU's kind-3
     common slots kept; bank 0 anim 40 a new entry with 4U 61 as GU's PEL c 60 (cm202_001; S by vote: Capcom
     converted Kecha's 20 qe006_001 posts to PEL c 60 ten times, 50 five times, 90 / 350 / 3000 once each; dust from
     GU, the user's rule). Every other motion keeps GU's Kecha effects (GU effects on the same animation).
   - Sound: GU ties request 202 to list-1 id 210 and 205 to 211 (C, GU's tied SE list): the shot / breath sounds of
     those motions ride the mouth effect in GU (4U plays them from the shells). With 210 / 211 out, its own tied SE
     list (field 15) ties 202 to its first element-0 fire record of each motion (20 / 30 / 40 / 50) and 205 to its
     first element-1 one (25 / 35 / 45 / 51) (G: which record; the sounds start 3..5 frames from GU's frame).
   - IDs: the five new own files (15, 18, 20, 23 and bodydata 30) take 0x10fd4..0x10fd8, AFTER the shell defs, so
     the module's shell def IDs 0x10fd0..0x10fd3 stay (builder OWN_LATE).
   - NEW VISIBLE: its 4U mouth fire (em090_004) in its four shot motions, its em090_005 / em090_012 there, its
     em090_014 in bank 5 anim 40, GU's dust cm202_001 at frame 82 of motion 40. GONE: Kecha's GU mouth water
     (em065_00_003 / _004) in those four motions and em076_00_004 in bank 5 anim 40 (4U Ash posts none of them).
     AUDIBLE: 202 / 205 now start with its fire (3..5 frames from GU's timing).
   - CHECKED 2026-12-10 later, nothing to build (C): in every motion of banks 0 / 2 / 3 / 5 outside the six above,
     the only posted MEF id whose em090 record differs from em020's is id 4, in one motion (bank 2 anim 67 = 0x243,
     frame 73, joint 0, 300 below): em090_006 against em020_006, 96 % the same words, both on the common dust textures
     cm000 / qe001 with white (area-colour) units = ground dust. GU already plays its own dust there (PEL u 230 =
     em076_00_008, frame 74): dust stays GU's (the user's rule). The other differing ids (3, 8, 9, 10, 11, 12, 1009,
     1013..1032) are posted only in the six motions above or by code (shots, aura). Sounds: the 16 requests only in
     em090's request (1000..1004, 1006..1009, 1021..1026) have no player (C: the shared call sound\call\em\em020 posts
     547 times, none of them; LMT event groups 0 / 1 / 3 are empty in every em090 motion; S: no immediate of them in
     the class code 0x739000..0x747020). Their ids are in many 4U monsters' requests (em001 / 011 / 014 / 019 / ...):
     a request template, not Ash's. Not added. How found: scratch five/ashmap.py (MEF / LMT / GU PSL by motion).
   - How found: scratch mef.py / ev.py / ev2.py (MEF and lmt_events of em090 against em020, per bank and anim),
     gpsl.py (GU PSL slots, PEL u / c lists), pts.py (GU tied SE rows), qe6.py (Capcom's qe006_001 conversions).

## 2026-12-14 night: ear flame always on + body01 own albedo (0.1.6, not played)
- Ear / mask flame (groups 12 / 13, 'XfB_0__m00_add'): GU's parts picker (slot 132 0xf4cfe8) shows it only in rage
  (state 17 = both off otherwise), 4U also while the Ash flag is set (C, study-ash-look.md). The user's order: always
  on. Data only: parts states 3 / 8 show 12, state 12 shows 13, state 17 no longer names 12 / 13 (keeps the ear
  state's); rage 16 / 18 GU's (build_em065_01_arc.py ear_flame, asserted). Not 4U-exact in calm moments outside the
  Ash flag (user's wish).
- Black saw-tooth shapes (user pictures 21-23): body01 (opaque, no alpha test) maps fur strips whose alpha is cut
  for the 'far' cards (C); GU draws those alpha-0 texels black on the opaque material (S, Dah'ren test 9 (A)).
  body01 now has its own albedo em065_01_01_BM_op (same colours, alpha 255; textures() opaque); far / body02 / flame
  keep the shared masked one. Arc diff (C): MRL, XFS changed, one texture added, nothing else.

## 2026-12-14 supply box as in 4U (0.1.5)
All four quests take their 4U quest's box (quest4u.box_4u: start box + deliveries by 4U's trigger records, questData
+0x58..+0x63); the hub quests 11143..11145 no longer take GU's q11109 / q11107 boxes. 1071 unchanged (its 4U start box
is the Map alone). Torch has no GU item: left out (logged).

## Open (a test or a later step tells)
- In game: the look (GU materials on 4U textures), parts states, motion 40, area moves on maps 11 / 13 (area 3).
- bodydata: BUILT 2026-12-10 (not played; build_em065_01_arc.py body_data, field 30 own, ID 0x10fd8). 4U em090's =
  em020's 25 records + ONE record in front (bone 100, sphere r 200, row 0 / part 0, +12 0x8000) (C). GU's em065_00
  file = 4U em020's with Capcom's retunes of records 3, 4, 22 (+10 0x0204), 24. Built = GU's 25 records with 4U's
  front record at index 0 (bone B 0xffff as GU writes on every shape 0 / 1 record), so GU's retunes stay.
  - Index use (C): GU reads body records only by walking the list: the getter 0x710b0 (enemy+0x75cc) has seven
    callers (0x16ae14 / 0x16c1bc / 0x17cff0 / 0x17ea80 / 0x17f7e0 / 0x1057c40 / 0x1130b28), each walks from the first
    record to the 0xffff end; +0x75cc is touched elsewhere only by the loader 0x6dbe4 and the free 0x6f094; no read in
    uEm065's code. Part / hitzone are record fields (+8 / +6), not indexes. So the shift by one is harmless, and 4U's
    order (its record first) is kept for the walks.
  - +12 kept at 4U's 0x8000, NOT Plum's gu_form bit move (C): records are skipped while (state & +12) != 0 (4U
    0x91a884 from 0xbbea90, GU uEnemy slot 220 0xa3cb0 from 0x17d07c: the same test), and both games' Kecha class
    write the state 0x8000 while calm, 0 in rage or an Ash-flag move (4U slot 48 0x745a4c / 0x745b04, GU 0xf4da2c /
    0xf4d9ec). Kecha's own records have +12 0, so the 0x8000 rule cannot be checked on a Capcom Kecha record; Plum's
    bit-0 form belongs to Daimyo's class.
  - Play effect: while Ash wears the mask (rage or a mask move) a sphere of r 200 on bone 100 is hittable (hitzone
    row 0, part 0) and pushes, as in 4U; while calm it is off. Not a visible thing.
  - How found: scratch bdd.py (gu_form of em020 / em090 against GU's file), GU main.asm by hand (getter callers,
    slot 220 of vtable 0x17e17ec = 0xa3cb0), 4U 0x91a884 / 0x7459d0.
- In game: shots (fire balls, fireblight), sound 206 / its own waves, frenzy aura (items 1..3, built 2026-12-10).
- In game: its motion effects (item 7: mouth fire in the four shot motions, Kecha's mouth water gone, 202 / 205 on
  its fire records), the bodydata front record (on while masked).
- AI: "mask more often when not enraged" (issue #31): READ (item 1): the weights equal Kecha's in mask share; the
  class's Ash flag does it, carried by GU's variant-1 code (C).
- dttune 0xdc..0xe2 ratio rule (G).
- GU detail on the islands that still match GU's atlas (possible later, only if it keeps the 4U look).
- release.py check: repack the other packages (above).

## How each was found
- Atlas: decoded the three BMs, correlation at 256 and per 8-texel window (scratch tex.py / tex2.py); visual check of
  the rendered atlases.
- AI: emc.parse / em_only of GU em065_00_cmdtbl and 4U em020_cmd, scripts compared per em / variant.
- Dttune: build.py dt (both conversions with --keep-ranges), byte compare with GU's file.
- Parts: emdata4u.part_rows of em090 / em020 against GU's parsed XFS states and the MOD's groups.
- Areas: routes_native plan output (in the manifest notes), leave4u / spots4u tables.
- Chinese name: web search (moegirl / 3dmgame / gamersky Stories 2 guides); GU terms from GU's chT / chS resident text.
