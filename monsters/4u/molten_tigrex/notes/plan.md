# Molten Tigrex (4U em080) -> MHGU: plan, findings, open points

C = read in 4U / GU code or data, S = strong (inferred), G = guess. Built 2026-12-14 (0.1.0), not played.
Scrimas asked (issue #37) to leave the Tigrex subspecies to his bigger project; the user decided to build it anyway.


## 2026-12-15 AI audit (0.1.5, PR 89 Nachtrag 3, not played)
tools/ai_em032_02.py: g8 s0 = 4U's (`0a CASE 0 -> 1/0` while no hunter is noticed; GU cut it, its class still plays
1/0, C). New assert: every action 4U em080 starts on Tower Summit is reached, but 1/50 (no GU way: Tigrex's class has
1/0..1/33 only, C) and the area leave 3/12 3/14 (GU's engine area move, kept).

## 1. Identity
- GU Tigrex variant 2, em 0x220, on GU's class uEm032_00 (C: GU's AI table keeps 4U em080's cases as variant-2
  cases; GU e23764 still computes his 4U look bits for variant 2). Registry 175, donor 27, stand-in 0x20.
- Fixed size 2313.9, no crowns (4U size table: -1, -1, -1, C): package.toml [size] one value.
- Normal Tigrex / Brute / Apex Tigrex untouched: every hook is gated on the full ID 0x220.

## 2. AI (tools/ai_em032_02.py, C unless marked)
- 4U em080_cmd = em011_cmd with groups 10 / 18 / 21 emptied and a Molten-only g17 s0.
- GU's table reduced to variant 2 = 4U em080_cmd reduced to em 80 except GU's general edits; kept as GU's.
- Restored: g0 s0's two arms to his own idle g0 s22 (GU sends variant 2 to its engine patrol g0 s1).
- g0 s22's stage case 7 (GU's 0x11) -> 249 = Tower Summit's ai_stage (maps/4u/tower_summit, allocations.toml
  ai_stage_maps): on the summit he idles as 4U's case 7 says.
- Groups 10 / 18 emptied (no frenzy in 4U). g17 s0 taken over, its Apex block reduced to its else (he is never Apex).
- Group 17 = his heat-state ("Gekkou") entrance (0.1.3, C): 4U's anger code 0x933b30 / 0x93674c sets rage-flag bit
  16 instead of bit 4 when the Gekkou meter is full and his Gekkou data (etd word 34) exists; bit 16 -> group 17
  (4U 0x91fed4, GU 0x7f740 `tst r0, #16; mov r1, #17`). It never ran before 0.1.3: the data was missing (section 4).
- 0.1.4 (2026-12-14 late night, not played): GU's own scripts beyond 4U's numbers (g0 s50..52, g1 s88..169) emptied
  (C, tools/ai_em032_02.py docstring): GU's code picks g1 scripts by number only through area_act_tbl (0xb4e58 ->
  0x69c1c8; all 88 writers of the mini script `14 n ff` at enemy+0xba34 take its result); Tigrex's record gives
  s150..s164 (kept). The rest is reached only through GU's hyper op 0x9b (body runs while enemy+0xb720 != 0, set
  only by 0xca720) or g0 s6's Grimclaw case (`92 01 04` -> g0 s50); the three hyper blocks (g0 s6, g1 s19, g1 s20)
  are reduced to their else, every emptied script is asserted unreached. The 2/20 seen in a log comes only from those
  unreachable scripts: its start there is G. 1/17 and 3/22 are not missing (C): 4U em080's root never does `20 01`,
  3/22 is only in 4U g20 s0's stage-13 case.

## 3. Look (tools/build_em032_02_arc.py, recolour_em032_02.py)
- GU Tigrex's model (4U em080's body = em011's, vertex for vertex, C), albedo in his 4U colours on GU's detail.
- His 16 4U glow meshes (material XfBA_AW_0__m01_angry, texture em080_02_BM, BSAddAlpha) in new GU groups 16..27,
  with his 4U material animations Normal / Angry / Gekkou (module plays them by anger state as 4U 0x7158e4, C).
- 4U vertex format 0x866B6018 (the glow meshes) added to tools/mod4u2gu.py: the 4-weight layout + a second UV set.
  0.1.0 - 0.1.2 dropped uv2 (GU 0x14D40022 has one UV): the strip texture slid over the whole glow mesh (S).
- 0.1.3 (2026-12-14 night, USER "ja bau es alles wie in mh4u", not played): glow mask as in 4U. 4U 'XfBA_AW_0' =
  tAlbedoMap (uv: the strip his fUVTransform animation scrolls) x tExtendMap (uv2: body-atlas mask), both em080_02_BM.
  GU's 2-UV format decoded (C, tools/mod4u2gu.py UV2_GU: format low byte = input-layout record, 0x25 IASkinTBNLA4wt,
  40 B = the 28-B layout + UV_Unique 28 / UV_Secondary 32 / UV_Extend 36). GU's own rage vein 'XfBA_A0__m01_angry'
  (em032_00 mat 1) is the same scheme: FAlbedoTypeExtendModulate, tAlbedoMap on FUVPrimary (byte 20, scrolled by its
  fUVTransform track: FUVTransformPrimary = FUVTransformOffset), tAlbedoBlendMap on FUVExtend (byte 36, static) (C:
  switch values = (hash << 12) | record). Now: his glow meshes keep uv2 (frenzy_arc.overlay_mod uv2=, GU 0x64593025)
  and his material sits on GU's vein (mrl_build template 'vein'): tAlbedoMap + tAlbedoBlendMap = em032_02_02_BM,
  tSpecularMap none (GU's vein), his CB constants and his three animations unchanged (checked equal). Every other
  model is byte-identical (opt-ins; Apex + Stygian arcs rebuilt: identical). Look change (S: the mask), told the user.
- 0.1.4 check of "the glow is too dark" (no change): our uv2 is right (C: Capcom's GU vein stores 4U em011's uv2 as
  (u, 1 - v), median error 0.0005 against 0.066 unflipped, = mod4u2gu.encode_gu_uv2). 4U masks the same way (S,
  strong; the 3DS combiner itself not read): 4U Tigrex em011 / Brute em012 / Molten em080 all use one texture on
  tAlbedoMap + tExtendMap with BSAddAlpha, and Capcom's own em011 -> GU em032_00 conversion keeps that texture on
  both slots, the same uv2, emission 1.42 unchanged; strip x mask over the area = 5.6 / 255 in 4U em011, 5.2 in GU.
  His own: 3..21 / 255 per mesh (the mask is thin cracks, bright on 1..9 % of the area), x his 4U emission (Normal
  1.5 / 1.14 / 0.69, Angry / Gekkou 2 / 0 / 0, red only). Texture format and channel are right (alpha 255
  everywhere, grey RGB; 4U 5 mips, ours 9: only the far ones differ). So the brightness is 4U's formula; why it looks
  darker than in 4U is not found (G: GU's brighter lit body under an additive layer). Next: a 4U footage check.
- GU's own rage-vein layer (group 4) is always hidden for him: em080 has no such material (C).
- GU's slot 132 runs no parts states for variant 2 (C): module/em032_02.c applies all 4U em080 visibility rows every
  frame (breaks, tail, look bits; conditions read in 4U 0x948378, C, cond 0 mapping S).
- 2026-12-18 (no glow ever seen, calm or rage): after slot 132 GU applies the base parts state every frame for every
  variant (ae418 -> 0x6f5a4 -> 0x72d34 with this+0xb614 = 2, set at spawn by e2373c; C), and his XFS listed the glow
  groups hidden in every state, so they were cleared before every draw (log: bits 16..27 always 0). The XFS is now
  GU em032_00's unchanged (no state lists 16..27); 0x72d34 writes only the groups a state lists (C).
- 2026-12-22 (#100, untested in game): head break sound and subquest came before the wound showed. 4U em080's head
  breaks at count 3 (emd word 32; em011 / em012: 2) and his rows show the wound at 3 (C), but he shared GU Tigrex's
  dtbparts (count 2). Now his own dtbparts (file 0x11112, field 34) with 3 / 3, and list-2 record 1002 in his PEL u
  (GU posts the break effect and its sound by count; GU Tigrex's PEL only has count 2's 1001). So the head takes one
  flinch more to break, as in 4U. Log: "mtig: head break count 2 -> 3, wound shown".
- DEVIATION (G, look point): his fine relief (normal / specular) is GU Tigrex's.

## 4. Attacks, shells, effects, sounds
- 0.1.4 (2026-12-14 late night, not played): his 7/58 magma rock (C, 4U 0x709ee0..0x709f8c): at frame 70 one new
  group, joint 50, uShell003 sub 137 (a burst: no effect, no sound, HDS window 4 + 10, power 60, fire, volume 111 =
  bone 255 r350; module/em032_02_shell.c uShellMt003) and one aimed uShell001 kind 19 (= kind 3 with record 70 and
  its own effects). Posted from GU twin e2d8e8's 7/58 frame-70 step (hook em032_02_rock 0xe2dab8) the way GU's
  e2dc44 posts Tigrex's rock (C), as kind 18 of his own rock family em032_02_shell00 (shellswap row 189): GU kind 1
  (Capcom's port of 4U kind 3) with 4U record 70's hit, ef slots em080_002 / 004 / 003 (mask 1), GU kind 1's sound
  rows on his own PTS em032_02u. The flight is GU's kind-1 class (S); which ef slot is wall / ground is S. Posts go
  through GU's shell request like GU Tigrex's own rock (online sync as GU's).
- 2026-12-18: his 7/59 rock (the maintainer saw an attack without its rock): 4U 7/59 = 0x70d944 r1 2 (C) posts the
  same burst + kind-19 rock as 7/58 (frame 70 from joint 50 in motion 0x21a, else frame 68 from joint 40; the rock 4
  frames after the burst; group = holder +0x2c, made at the action start). GU's twin e3196c keeps the frames and the
  aim and posts nothing; module/em032_02.c rock59 posts both from slot 132 (S: as the blasts). 7/36 / 37 (r1 0 / 1)
  take the other branch (three 0x712e1c calls, GU's three e2dc44 posts; not touched).
- uShell041 (his blast shot): class and all 18 post sites ported (module/em032_02_shell.c, C per site); its family
  is a copy of GU em032_00_shell01 with 4U's hit record (tools/shells_em032_02.py).
- 4U 7/86, 7/87, 7/88 are Apex Tigrex's (C): 4U starts them only inside op 0x91 (Apex) blocks, which never run
  for Molten (Apex gate 0x68cac0: ids 112..122); for em 80 their handlers (0x709a48 r1 1, 0x70ab08 r1 1, 0x70913c
  r1 2) equal 7/6, 7/15, 7/0 frame for frame, since their only r1 branch (0x7160c0) returns at once unless em 121.
  GU's cat-7 dispatcher has no case (0xca10c) and our table never starts them: nothing to build, nothing missing
  (prep-molten-shots, 2026-12-14). (The log-only guard "mtig: Apex action 7/N started" and the "mtig: groups ..."
  visibility log were removed on 2026-12-15 before the PR; the group visibility itself is unchanged.)
- Effects (tools/effects_em032_02.py): his own 4U effect files where 4U em080 plays his own records; GU's effects stay
  on the shared common slots (roar, ground, GU-only dust). New effects: see the list in Changes.md (fire / claw
  effects, the shot's trail em080_020, Brute's em012 effects his 4U data also plays). Where his own claw effect
  replaces GU Tigrex's (5 slots) GU's is removed (REPLACE_GU_OWN, C: 4U Molten never plays Tigrex's em011 records).
- 0.1.1 (2026-12-14, USER "wie in mh4u", study-molten-effects.md, not played):
  - 4U's Intensity baked (efl4u2gu intensity=True): his fire / claws / aura / shot trail drew at 1/2 .. 1/4 of 4U's
    brightness (C). Skipped (1x): em012_000, em080_007 / 010 / 011 (soil dust only, C). The mixed files bake whole,
    so their dust units go x2 as 4U draws them (C). Model units (type 5) are not baked by the converter (OPEN, G).
    Traced 2026-12-14 night (study #3): 4U's model generator (factory 0xafe9e0 type 5 -> ctor 0x4120ec, vtable
    0xe63b80) copies unit +0x18 bits 12-15 into its draw state bits 26-29 (0x40bfdc..0x40c020, C) and its draw
    0x6272a4 -> 0x625428 writes them (& 3) into the combiner record's 2-bit scale (0x625738 / 0x625990, C; same field
    the particle path writes at 0x35bb58, S); but the other branch 0x626a10, picked by a model-instance flag
    ([+0x1bc] >> 16) & 0x208, reads no Intensity, and which branch his fire models take is not traced (G). Not baked.
  - solid_fill (127, 127, 127, 255): his BSSolid chunk / smoke models no longer drawn 2x white (C).
  - Dust option (a): GU's PEL c dust slots that are Capcom's GU versions of 4U Tigrex's own records (category C of
    the study's match table) are removed on 30 motions (DROP_GU_C); his own 4U dust plays there (or nothing where 4U
    shows nothing: b0-1 records). This overrides the GU-dust rule for Molten by the user's word. Slots whose GU dust
    also stands for a 4U common record (0x00c 20 / 21, 0x00d 21, 0x028 20, 0x044 1) stay (S).
  - em012_002's bytes now differ from Brute's arc under the same 4U path (Brute bakes nothing; no quest has both, S).
- Grey dust parts inside his own fire files stay (the user may decide).
- Sounds: his 3 own 4U waves + requests 207..210. OPEN: 207 (spark on his motions) is not posted yet (4U condition 66
  not understood).
- b0 gates for his records (module/b0gate.c port). 0.1.1: from 4U's sources (C): bit 2 every frame (4U slot 77
  0x7161a4, unconditional for em 80; records 3010..3042 are his normal effects), bit 1 in 7/7..12, 38, 58 (action
  table). 7/36 / 37 / 59 left out: there 4U gives bit 1 only under two tests not traced in GU, else bit 3 (S). Before,
  GU's one-number byte this+0xb5f8 could not hold both bits in one frame.
- Shiny drop: GU keeps it (e2412c, C).
- Gekkou state (anger 2): GU keeps 4U's spawn path (flag bit 16, GU cc53c, C); which quest field sets it is not
  traced and none of his quests is known to set it (OPEN, S).
- 0.1.3 (2026-12-14 night, study-molten-look-2.md 1, C): the Gekkou data was MISSING, so he never entered his heat
  state (no Gekkou glow groups 18 / 19 / 21..24, no Gekkou material, no blasts, no group-17 entrance). 4U em080 etd
  word 34 = 400 / 9000 frames, attack x1.4, x1.3, x0.9, HP curve 1..3 (em011 / em012: none). GU kept the whole
  machinery (setRage 0xbce6c, 0x7f740, meters 0xbcc04 / 0xbcfc0 / 0xc8ddc, multipliers 0xb0b84 / 0xc0528) reading
  dttune obj+0xDC, which GU's loader 0x586fc fills with 128 bytes before the obj+0xE0 scalars when header byte 52 is
  0; no GU dttune has it and dt_convert maps no word 34. build_em032_02_arc.py gekkou_block(): header byte 52 = 0,
  4U's 56 bytes + 72 zeros inserted there (+124 / +126 = GU's time path = 0, S harmless), verified by GU's own
  loader (tools/gu_schema.py, emulated): whole file read, block = word 34, every other field unchanged (+128).
  Module paths already wired (C): GU e23764 sets look bits 8 / 16 / 128 / 256 / 512 / 1024 under 0x81774 for
  variant 2 (k_vis rows), e23b38 writes the blast latch, glow_mat plays "Gekkou" ("mtig: glow material Gekkou").
  Gameplay as in 4U: attack x1.4 etc. while in it.
- 4U em080 bodydata differs from em011's (GU Tigrex's kept: OPEN); attackdata / hitsize / cambodydata equal (C).
- dt: 15 bytes where GU retuned Tigrex and em011 / em080 differ (dt_merge's clash), the maintainer's rule since 0.1.7
  (2026-12-17, build_em032_02_arc.py clash_fields): 4U em080 x GU / 4U em011 of the same field. Meat row 7 of obj+0x70
  / +0x74: GU's class reads row 7 only for variant 2 (C: e24fbc Gekkou, e25310 calm; Tigrex / Brute part 7 -> alt row
  3, e25250), GU's rows are fillers (100 in every column), so no ratio: both rows = 4U em080's. Rage attack multiplier
  (obj+0x8c +4) = 1.2 x 1.3 / 1.25 = 1.248 (was GU's 1.3). A new clash byte fails the build.
- Rage logs (0.1.7, module/em032_02.c (7)): "mtig: lv" (level, anger, Gekkou meter / 400, timer, flags, HP) on each
  level change and every 300 frames in rage; "mtig: lv2 act" per action in Gekkou (with AI group / script); 30 frames
  after a level change "mtig: mult x100" (attack, speed, damage rate) and "mtig: meat" (parts 0 / 3 / 7: N / R row).

- 2026-12-22 (#100, untested in game): battle music = Tower Summit's 4U theme (0x913), not GU Tigrex's. 4U 0x30e16c
  gives em 11 / 12 / 80 / 121 the stage's theme on stages 7 / 11 / 12 and Tigrex's own elsewhere (C); module/bgm.c
  map_theme does so for GU em type 0x20 on Tower Summit. Log: "port: tower_summit bgm theme .. -> 913".

## 5. Quests (tools/build_em032_02_quest.py: Brute's builder, his globals)
- 1080 = m01003 "Terrible Tyrant" -> village 10 High Rank (4U rank byte 2 = High, C), template q1003 re-staged to
  the Sanctuary, subquest break his claws. 4U's box has no Map (kept as 4U's). Gate: the rule gives none (no GU
  monster in the quest).
- 10683 = m10714 "Busted Hell Hunters" -> hub 7, template q10705, box q10764, sub wound the head.
- 11153 = m11025 "The Sky Is Falling" -> hub G4 (issue #93, 2026-12-17; was hub G1 with template q11107, its 4U star
  copied, below every GU G Tigrex quest): template q11405 (GU's G4 Tigrex hunt, Brute's 11152 template), its boss
  record (vital / attack / other 84 / 97 / 87, difficulty, size, stamina), fee, reward, HRP and sub money; checked
  2026-12-17 byte for byte against Brute's 11152: only stage, target, subquest target, box, the empty intruder slots
  (4U has none; intruder flag off), icons and text refs differ.
- All three on Tower Summit (maps/4u/tower_summit). Event m60130 left out on the user's decision (no event quests;
  Dah'ren Mohran's were the one exception). No Arena.
- 2026-12-14 supply box as in 4U (0.1.2): every quest takes its 4U quest's box through Brute's builder
  (quest4u.box_4u: start box + deliveries by 4U's trigger records, questData +0x58..+0x63); the GU boxes q10764 /
  q11125 and the waived map check are gone. 1080 unchanged (no Map, group 4 only); 10683 / 11153: 4U's items (no
  Maps: 4U's summit boxes have none, C), 11153 loses the template's timed group 1 (4U has no type-1 record).

## 6. Gear (tools/gear_em032_02.py, gear_weapons_em032_02.py)
- Excello (HR) / Excello Z (G), Blademaster + Gunner, 4U models 5 / 6 / 442 / 443, --opaque-tint.
- Skill: 4U Ferocity has no GU tree -> GU FastCharge (G, Red Khezu's choice).
- Weapons: GS 161; SnS 177, 178; Lance 139; HBG 33, 34, 100, 101; LBG 144; LS 149; SA 140 (phial value 45, G);
  GL 155; DB 12, 138, 139; HH 38, 117, 118.
- OPEN: Hammer 46 / 171 / 172 (model 026) and Bow 33 / 126 / 127 (model 033) do not convert (tools/weapon4u2gu.py):
  left out, no stand-in model.
- His GS / SnS / Lance / LS / SA / GL weapons use the Grave model arcs Brute Tigrex's package ships: install Brute
  Tigrex with him (`requires` takes maps / shared packages only).
- No material substitute needed (B.Gravios Pallium = Black Gravios' item; B.Tigrex items = Brute's).
- Brute Tigrex 0.1.1 now uses his real Molten items (its Yoldspar / Cosmicite substitutes stay).

## 7. Texts
- Chinese (zh_TW / zh_CN): ours (G), in GU's terms (熔岩轟龍 / 熔岩轰龙).

## 8. Test
- Not played. Look at: glow layer and its animation, breaks / tail cut visibility, the blast shot, the new effects,
  the three quests on Tower Summit.
