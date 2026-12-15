# Rusted Kushala Daora: 4U study (2026-12-09, read-only)

Work list for porting 4U Rusted Kushala Daora (em 82) into GU's Kushala Daora class uEm024_00 as variant 1 (ID 0x118).
C = read in code / data, S = strong inference, G = guess. 4U = MH4U v1.1 (dump/4u/mh4u.asm), GU = MHGU 1.4 main.
Structure and methods as monsters/4u/ash_kecha_wacha/notes/study-4u.md and plum_daimyo_hermitaur/notes/study-4u.md.
Scratch scripts (numbers only): the session scratchpad (outside the repo, not kept): rusted\
(x82 / x31 xref dumps, vreads, ggrep, gujt, emc3, cond, mot, mod2, arcsum, arc2, dt, loot, area, gustage, q .py).

## 0. Identity
- 4U: no uEm082 class exists (a4u.dtis(): uEm081, uEm083 only); uEm031 (DTI 0x10b6a80, vtable 0xe67538, class code
  about 0x7c6000..0x7d4ecc; uEm032 = Teostra follows) runs both em 31 and em 82 (C: every em-82 compare on self sits in
  uEm031's slots 39 / 48 / 82, the em-31 compare in slot 47).
- GU: Kushala 0x18 = em024_00 (registry index 23); the RomFS ships no other em024 arc (no GU Kushala variant) (C). GU
  class uEm024_00 (ctor 0xdf1fb8, vtable 0x17ba7a8, code up to 0xe0203c; tools/gu_enemy.py finds it). Slots: 118 =
  0xdf2180 (spawn setup, = 4U 39), 119 = 0xdf4710 (tick, = 4U 40), 125 = 0xdff868 (dispatcher), 129 = 0xdf248c (action
  start, = 4U 47), 130 = 0xdf313c (= 4U 48), 132 = 0xdffdd8 (parts states), 133 = 0xdf440c (AI conditions, = 4U 51),
  175 = 0xdffda4 (= 4U slot 82 0x7d1df0) (C, match4u + bodies).
- 0x118: not in GU's registry pairs (0x1597ea4, 137 x {u32 ID, u32 index}: only 0x18 -> 23), not in allocations.toml
  (C). registry_index pool [137, 170], 166 the last used; Ash / Plum may claim 167 / 168 first.
- How found: `tools/xref.py 4u em 82` (6 + 3 compares) / `em 31` (4), a4u.dtis() + raw vtable words, match4u, GU
  main.asm by hand (scratch ggrep.py over the class range), the pairs table read with struct.

## 1. 4U em-82 places and their GU twins
Every em-82 test in 4U (C). No other place in the 4U class tests the species; nothing else changes wind, shells or HP.

| 4U site | what Rusted does differently | GU twin | GU |
|---|---|---|---|
| slot 39 0x7cdbe0 (spawn) | em 82 AND quest 1002 (0x6b9194: sQuest+0xad50 == 1002): story flag +0x35 = 1, W+0x7814 \|= 2, 0x922f9c(this, 1024), 0x91b158(this, 1), then a hunter-related call 0x934498 | slot 118 0xdf2180: the flag (+0x35 -> GU +0x51) is only cleared; the whole block is gone | DROPPED (C) |
| slot 40 0x7cdd0c (tick) | flag +0x35 -> per-frame story script 0x7d3c44: phase byte W+0xb15 (1/2/3/4 by quest phase sQuest+0xad20 8/9/14/16 and hunter state +0x475 5/7), at HP <= 70 % (0x3f333333) phase 3; HP never below 50 % (clamp to max * 0.5); phase 16 -> action 13/2 | slot 119 0xdf4710 has no call (match4u: 0x7d3c44 has no partner) | DROPPED (C) |
| slot 40 0x7cdd28 | quests 11023 / 11024 / 11038 only (0x6a32ec): if event bit 0 (W+0x7987, set by 0x91dc0c at 10/114) -> +0x24 = 1 (horn state restored) | slot 119: no quest-ID test anywhere in the class (no 0x2b0f / 0x2b10 / 0x2b1e / 0x3ea constant) | DROPPED (C); quest-ID based, not em-based |
| slot 48 0x7d2d7c | when +0x24 == 1 (horn broken, S): W+0x7814 \|= 1, and for em 82 also \|= 2 | slot 130 0xdf366c: `variant == 1` -> W+0x5cfc \|= 2 | kept (C) but dead: GU's visibility goes through XFS states in slot 132 (below), nothing reads W+0x5cfc (S) |
| slot 82 0x7d1df0 | em 82: returns 0 while story flag +0x35 is set, else 1 (em 31: always 1) | slot 175 0xdffda4: `variant == 1` -> !flag +0x51, else 1 | kept (C); the flag is never set in GU, so it returns 1; role of the slot: OPEN |
| slot 47 0x7d3654 (10/114) | at reaction 10/114 on the ground: +0x24 = 1, wind level, 0x91dc0c(this, 0, 0), and 0xc07b6c(id 25, stage byte, colour): Kushala RGB 184/180/160, Rusted 90/55/38 (rust brown) | slot 129 10/114 at 0xdf2ac8 / 0xdf2d3c: +0x24 = 1, wind level, 0x9d4f4(this, 0); no colour call | colour call DROPPED for both species (C); role of 0xc07b6c (global [0x10572a4]): OPEN, G = a tinted dust / screen burst |

Outside the class (C): 0x93def0 (shared, GU 0xaa5b4 S): em 82 in quest 1002 passes 19 instead of 5 to 0xc037bc (OPEN);
0x934198 (shared, no GU partner): a timer at W+0x350 does not run for em 82 in quest 1002 (em 89 never); 0x392508:
story-cutscene effect loader, em 82 cases load effect\mef\event\d1901 / d1903 / d2002 _em082 (Blue Kut-Ku's plan.md
trace: GU has no such loader, no deviation); 0x86ec14 (uEm061 slot 40) tests 31 / 32 / 82 as a family; its GU twin
0x10eaf48 tests the em byte +0xb5f4 == 24, so variant 1 matches (S).

- "Rust" mechanics: in 4U code there is NO rust state, no shedding, no HP or phase threshold, no material / texture
  swap for em 82 outside quest 1002 (C: the table above is every em-82 test). Rusted stays rusted the whole fight;
  what changes is the horn break (10/114 -> +0x24), which on Rusted also swaps groups 9 / 10 (see 4).
- Wind: the wind level W+0x1c9 (0..3, 0x7d2438; with +0x24 the cap is 2) is the same code for both (C). GU: +0x1bb.
- How found: xref, `tools/dis4u.py -f`, `tools/sym.py 4u`, `tools/match4u.py 4u`, GU twins read by hand (ggrep),
  tools/variants_gu.py uEm024_00 (finds the two variant reads; 0 shell posts behind a variant test).

## 2. AI table (EMC)
- em082.arc ships its OWN `em082_cmd` (18048 B; em031_cmd 17456 B): group sizes [28, 129, ...] vs em031 [20, 129, ...];
  groups 1..22 byte-equal to em031's; all of g0 differs except s0 (C, scratch emc3.py).
- g0 s0 has the species switch (op 0x46: em 31 -> Kushala's flow, else `20 01` = Rusted's root g0 s1). GU kept it as
  `92 01 00` (variant 0) / else `20 01`, but GU's g0 s1 is GU's own area-move script (ops 4e / 96 / 97), so variant 1
  would loop area-move code and never fight: GU's table has none of Rusted's scripts (C).
- Rusted's g0: s1 root (cond 6: story flag; else its normal flow), s3 / s4 selectors (op 0x6a rank case 5: G -> s25 /
  s26 / s27, else s5 / s6 / s17), s7..s10 / s18 quest-1002 story scripts (ops 5b / 5a, conds 7 / 8), s11..s16 /
  s20..s24 attack chains, s19 area routing (stage 19: 2 <-> 3) (C for the structure; roles S).
- Actions only em082_cmd starts (aiclosure): 1/31, 1/32, 3/7, 3/14, 3/32, 3/34, 3/36, 3/37, 7/18, 7/20, 7/60; GU's table
  lacks all 11 and 3/9 (C). GU's dispatcher has an own case for every one (not the default): cat 1 0xdf4da4 (31 ->
  0xdf52cc, 32 -> 0xdf5308), cat 3 0xdf9904 (7, 14, 32, 34, 36, 37 -> 0xdf9a30 .. 0xdf9c70), cat 7 0xdfdeb4 (18 ->
  0xdfe22c, 20 -> 0xdfe244, 60 -> 0xdfe2d8) (C, scratch gujt.py); 4U's handlers 0x7d0d08 / 0x7c78e0 / 0x7d1454 have them
  too (C). Never run by GU's own Kushala: test them first (Desert Seltas lesson).
- GU-only actions in GU's table (0/2, 1/13, 2/3, 2/13, 3/12, 7/66): Kushala's GU additions; 4U Rusted never used them.
- Conditions (`6f 00 n`): em031 / GU use 0, 1, 2, 3, 5, 9; em082 uses 0, 1, 2, 3, 5, 6, 7, 8 (C). 4U slot 51 0x7d3a74:
  6 = story flag == 0, 7 = hunter state +0x475, 8 = floor W+0x5f5. GU slot 133 0xdf440c keeps 6 (+0x51), 7, 8 (+0x1065)
  (C). Case 9 differs (4U: stage kind 5 + counter; GU: quest rank 5 + wind level), used only by Kushala's g0 s13..s15.
- -> The port needs its own cmdtbl: 4U em082_cmd with GU's adapted shared scripts and GU's area opcodes (emc.py build,
  as Tigerstripe / Dalamadur), and GU's g1 additions kept for the class's own picks (S).
- How found: tools/aiclosure.py em031 / em082 / gu:em024_00; scratch emc3.py / cond.py; jump tables decoded by hand.

## 3. Shells / breath / tornado
- 4U: no em-82 test near any shell post (C: 1 lists every em-82 compare), so Rusted fires Kushala's breath / wind / tornado
  shells unchanged. GU uEm024_00 posts its 8 shell posts with no variant test before them (C: variants_gu), so variant 1
  gets GU Kushala's shells. attackdata / hitsize of em082 = em031 (C): same statuses.
- The ice versions (sound names *_ice) are a stage switch in both species, not Rusted's.

## 4. Model, effects, sounds, motions (em082.arc 100 entries, em031.arc 98) (C)
- 84 entries equal to em031's (after em082 -> em031 renaming or under em031's own paths): motion banks em031_0..3 and
  e031_cam, MEF em031_0, sound call em031, all 18 em031 EFLs, effect model / textures. 13 differ: MOD, MRL, tail MOD /
  MRL, albedo, snd_em082 (both types), 5 waves (fs_rear, fs_front, mvmt, wing, whoosh). Own only: em082_01_NM_MIRROR
  (normal map; Kushala has two albedos 01 / 02 instead), EFLs em082_200 / em082_201.
- Model: own shape, not a recolour: 23 meshes vs 21, groups 0..10 + 100 / 101 vs 0..8 + 100 / 101, body / wing material
  names with 'N' (normal-mapped); same 49 bones. GU em024_00 MOD: 26 meshes, groups as em031 (C).
- Parts rows (emd +0x88): em031's 9 plus (9, cond 7, mode 0, bit 2) and (10, cond 7, mode 1, bit 2): groups 9 / 10 swap
  with W+0x7814 bit 2, like 2 / 3 with bit 1, both set by the horn break (+0x24) (C for rows, S for "horn"). GU slot 132
  0xdffdd8 applies XFS state 7 (+0x24) else 2, 3 / 4 or 8 / 9 by part-5 breaks, 10 / 5 by tail sever (C): give
  Rusted's XFS states 2 / 7 groups 9 / 10 (emdata4u.partsvis) and the horn works without code (S).
- Motions: no own banks; GU em024_00 banks 0..3 hold every 4U em031 slot (GU adds bank 0 65 / 66, bank 2 30; bank 0
  slot 17 43 -> 229 frames) (C, mot.py).
- em082_200 / 201: no code posts them (4U class posts 201 / 220 through 0x304c34, a sound call) (C); who uses them:
  OPEN (G: the story cutscenes d1901 / d1903 / d2002).
- MRL: em024 is in the guide's list of 4U files with constant-colour tracks: check em082's before opting in (OPEN).

## 5. Area data
- GU em024_00 area_link / area_select / map_info cover GU maps 3, 14, 23 only; area_eat 3 / 14; area_patrol empty (C).
  No block for map 20 (Polar Field) or 26 (Fortress / Battlequarters alias). GU's own Kushala quests: stages 103, 23,
  14 (C, gustage.py).
- GU Polar Field = stage 20 (stage-name table 0x1634f74: 20 -> string 23), area count 2 (camp + 1 arena) (C); GU uses
  it for em 0x26 and event quests. 4U em031 / em082 have no stage-20 hop, stay or timer data (C): one-area arena, no
  moves; spawn area 1 (m11023 / m11038). Only a map_info block for map 20 may be needed: OPEN (look at how GU's 0x26
  data covers it).
- Battlequarters (4U 19): em082 stays in areas 2 and 3 (60/60/180 s, 120/120/300 s), routing g0 s19 2 <-> 3; spawn in
  area 3 (m01002, m11024) (C). The BQ alias maps 4U areas 0 -> 0, 1 -> 1, 3 -> 2 and DROPS 4U area 2
  (gogmazios/notes/stage.md): Rusted's 4U area 2 does not exist on GU's stage 26 -> BLOCKER (stay in the arena only =
  deviation, or add 4U a02 to the map package: a maintainer / user decision; no invented detour).
- Sleep / weakened move (slot 66 0x7d41c0): stage 19 -> none unless the story flag (C); stage 20 none listed.

## 6. Data, quests (C unless marked)
- etd: HP 4200 -> 4000; hitzone words 7 / 8 all 8 rows differ (column 4 5 -> 15..40, column 6 15..35 -> 5, column 3
  -> 0; column roles S); word 24 (trap times) last pairs 8 / 6 -> 6 / 4 (port by hand: dt_convert keeps GU's); word 4
  differs (OPEN). emd header words 7, 14, 15, 17, 18, 19, 32, 34, 35, 36, 41, 43, 46 differ (stage tables etc.); attackdata,
  hitsize, bodydata, cambody equal.
- Breaks: em82 base 836: rank 2 (high) and rank 3 (G) groups 0..3 (rank 0 groups 2 / 3 too); carves: high + G tables, no
  low. Group -> GU cond map: OPEN.
- Quests (all four: only em 82, objective 0x101 = slay or repel; GU type 4 = flag 0x101 exists):
  m01002 'Kushala Kushowdown' stage 19, 50 min, +0x8b 2, +0xA0 0x10, no money, one 0x8003 row (6 items); the story
  scripts of 1 and 2 run only in it.
  m11024 'Operation Rust Remover' stage 19, 30 min, G (+0x8b 5), fee 3100 / reward 30300 / sub 10100, row A + a flag-4
  repel list (5), row B 7.
  m11023 / m11038 'Advanced: Winds of Discord' stage 20, 30 min, G: same monsters, stage, time, money, rewards (row A 7 +
  repel 5, row B 8) and texts except the German description / objective strings; differ in +0x8c (2 vs 0), +0xA2 (0 vs
  0x10) and the number (meaning OPEN; G: two board copies). m11023 sits in quest00.arc and quest01.arc byte-equal.
- Placement (memory rules): m01002 caravan -> village (story quest with GU's village gate rules), the three G quests ->
  hub G; elder board order: standin 0x18 -> board_order ELDER_TRIO rule (C).

## 7. Blockers / core needs
- Own cmdtbl (2): without it variant 1 never fights.
- Battlequarters area 2 missing in the alias (5); Polar Field map_info for map 20 (OPEN).
- Quest 1002 story mode (spawn flag, phase script, HP floor 50 %, Dragonator / hunter-state conditions, timer freeze,
  cutscenes) is all dropped by GU: a port of m01002 needs it in the module or a documented deviation (S).
- G-quest horn restore (slot 40, quest IDs 11023 / 11024 / 11038) dropped: module hook on slot 119 if wanted (S).
- XFS states with groups 9 / 10; own MOD / MRL / textures (own shape: 4U model route, user decision); bank sound
  snd_em082 + 5 waves; etd HP / hitzones / word 24 by hand; registry index, save lease, monsterName.
- No core change needed for wind pressure (class code, variant-blind) (C).

## Open
- 0xc07b6c's role (10/114 colour burst); slot 82 / 175 role; 0x93def0's 5 / 19; quest +0x8c / +0xA2 / +0xA0 0x10;
  em082_200 / 201 users; MRL constant tracks; break group -> GU cond map; etd word 4; hitzone column roles; map_info
  for map 20.
