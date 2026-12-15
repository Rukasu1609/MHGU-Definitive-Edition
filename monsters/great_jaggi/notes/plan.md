# Great Jaggi: port plan and state (0.2.0, unreleased, not played)

C = read in code / data, S = strong, G = guess.

## Built (2026-12-14 night)
- IDs (allocations.toml great_jaggi): em 0x5d, registry 176, donor 70 / stand-in Great Maccao 0x55, files
  0x11180..0x111bf, items 3177..3182, notes 150, name 283, quests 235 / 745 / 10136 / 10452, BGM 0x912.
- Arc em093_00 (build_em093_arc.py): 4U model, motions, AI (stage cases mapped), effects, sound, data, carves.
- Data file: name, 6 materials + break rewards, Hunter's Notes, quest gates; zh_TW / zh_CN texts (lang/).
- Theme: 4U bgm_mid01 (bgm_em093.py; registration in code still open, see below).
- Quests (build_em093_quest.py): 235 village 2 (m00208), 745 village 7 with Gendrome (m00713), 10136 hub 1 (m10110),
  10452 hub 4 two Great Jaggi (m10415). Supply boxes 4U's. Brute Tigrex's builder runs them; it got the opt-in subquest
  kind 'slay' (Brute + Molten outputs byte-identical after it).
- Ran on GU's Great Maccao class until 0.2.0 (now his own class em093, below).

## Built (2026-12-15 night)
- Weapons (tools/gear_weapons_em093.py, build.py steps weapons + gearw): 8 lines, 21 weapons, the lines GU lacks
  (list in its docstring): GS Rugged -> Chieftain's; SnS Deadly Knife -> + -> Natch -> Acclimated -> Rebellious; LBG
  Jaggid Fire -> Bandit Fire -> Bandit's Rage -> Merciless Rage; LS Lupine Katana; SA Barbarian Axe -> Bold -> Outcast;
  GL Jaggid Gunlance -> + -> Hurricane; DB Jaggid Shotels -> Leader's; HH Hunter's Horn+. GU names checked in all five
  languages (no clash). Natch Knife, Merciless Rage and Jaggid Gunlance+ also keep their own 4U create recipe (shared
  tools/weapons4u.py opt-in `create_too`; the other 24 ports' weapon sections byte-identical after it, C).
  Models: GS 7, SnS 4 / 51, LBG 4, SA 21, GL 5, DB 13 converted with their 4U sounds; LS 24 / HH 26 = GU's own arcs.
  SUBSTITUTES (G, rule missing-materials-substitute): Tough Bird Wyv Hide -> Velocidrome Hide+ (Acclimated Knife),
  Congalala Claw -> Congalala Claw+ (Deadly Knife, Bandit Fire), Congalala Pelt -> Congalala Pelt+ (Hurricane
  Gunlance), Kecha Pelt -> Kecha Pelt+ (Chieftain's Grt Swd), Kecha Longbone -> Kecha Leadbone (Leader's Shotels).
  A.Rathalos Carapace (Rebellious Knife) = Azure Rathalos' port item. SA phial type 5 values 14 / 16 / 20 (G, GU's
  early type-5 axes). Raw / element on GU's balance (weapons4u.gu_scale). zh_TW / zh_CN names: own translations (S).
- Area moves: tools/leave4u.py PORTS great_jaggi (Steppe 11, Sunken Hollow 31, Dunes 5): AR4U / AR4W / AR4S from his
  4U data; tools/spots4u.py ACTS em015 (sleep 1/3, eat 1/4, C) -> SP4U: Steppe area 9 sleep point 1 / eat point 2
  (prog 1: sleep point 0), Sunken Hollow area 7 sleep / area 4 eat, Dunes area 5 sleep / area 4 eat. Arc fields
  40..43: Great Maccao's files with maps 11 / 5 from his 4U data (tools/routes_native.py). leave4u opt-in
  OTHER_HEAD_NONE: under his class condition `6f 00` = 1 (uEm015 slot 51 case 0: W+0x1c9 == 1, meaning not read, S: a
  move toward the sleep area) 4U's run script names the route to another area (Steppe: to 4, Dunes: to 5); that
  branch gives no target (GU's way for it).
- Hops GU's Steppe has no points for and 4U gives no walk target (left out, the user decides, no detour): 3 -> 9, 8 ->
  9 (these two moves are missing; to solve with the user).
- Phase 3 started: module/em093.c / em093.h = class skeleton (ctor, delete, DTI, slot 125 logs the 4U handler, slot
  133 conditions 0 / 4 read, 2 / 5 return 0 with a log) and the full 4U slot 44 dispatch table (tools/disp4u.py
  emulation over every category / number, C). Not registered: package.toml keeps gu_class until the handlers exist.
- Phase 3 handlers (2026-12-15, C unless the file says S): cat 0 / 2 / 3 em093_move.c, cat 1 / 12 / 13 em093_cat1.c,
  cat 7 em093_atk.c, cat 10 / 11 em093_react.c + em093_react.inc (tools/react_jaggi.py, 4U data unchanged),
  dispatcher em093_act.c (no 4U handler -> end, cat 17 -> GU base). Slots: 129 (4U 47, incl. the pack call 2 x Jaggi
  0x1022 + 2 x Jaggia 0x1023 through GU's spawner 0x6a4d8, controlling machine only), 143 (60), 171 / 172 (78 / 79),
  4U 77 snore from 119. em_id stays 0x5d (S: 0x35 would enter GU's pack descriptor of Capcom's class).

## Built (2026-12-15 day, 0.2.0: his own class runs him)
- package.toml `code = "em093"`: module/build.py registers uEm093_00 (em093_register_class) for registry 176.
- module/em093_slots.c (C unless marked): GU 130 = 4U 48 (camera quakes on 4U motion frames 7 / 14 / 32 / 35 / 38 /
  517 / 524 / 531 / 773); GU 137 = 4U 54 (a later spawn's entry 12/1 at his 4U own points: Steppe area 4 points 2 -> 3,
  Dunes area 4 points 3 -> 15, Sunken Hollow area 4 19 -> 20, Everwood 7 -> 8, else the origin; pairs S); GU 144 = 4U
  61 (sum of the 8 part ranks % 3 == 0 or == 1; pairs S); 4U 66's mode byte at GU's move start (REC_MODE = 1 on the
  weakened move to the sleep area 9 / 7 / 5, else 0; S for the moment, the writes C); condition 2 (wall 400 ahead,
  GU 0x1835b8, attribute bits 0x10400), condition 5 (frenzy field 0x544, core frenzy.c); his battle theme (module/bgm.c
  port_bgm_register, sequence 0x912, STQR file 0x1119f). 1/14's 0x939090 = GU 0xc2660 (C).
- 4U slot 36 is not ported: event 2 places him at (926, -61, 1293) in 13/0 (a scripted event); GU has no slot for 4U 36
  (Dah'ren: GU 243's base is `bx lr`) and none of his quests has that event (S).
- Area moves in GU's language (build_em093_arc.py area_scripts, Desert Seltas' pattern): g0 s0 `61` -> `9e 00 00`, `54`
  body empty; g0 s5 patrol 0x36 / 0x4d -> 0x96 / 0x97; g0 s6 -> `94 00 00 95 00 00`; g20 s0 -> GU's `88 a0 00 00 a1
  00`. His own area-move kinds (section AATO, types kept = Maccao's walkers 2): wait g1 s81 `1/1` (S), move g1 s82 = 4U
  g2 s0 (0x5d dropped, its 0x40 reason switch -> his condition 0x40 = this+0x73f5), sleep g1 s83 `6b, 1/3`, meat g1
  s84 = 4U g1 s41 without its route switch; Maccao's kinds 11 / 18 / 19 -> s81 (not reached by him, S).
- Field 44: Maccao's records + his 4U own points as key-127 records on maps 11 (4U stage 1) / 5 (4U stage 17).
- 4U-only ops left only in scripts no GU root reaches (4U's routing g1 s6 / s32 / s33 / s42 / s53 / s55 / s63, groups
  2 / 18) and Everwood's 0x8a / 0x8b in g0 s5's stage-250 case (no quest of his there).

## Open
1. Logged stubs left (all reached only outside his four quests): frenzy actions 1/42..45 (W+0x790d pose, W+0x53a,
   0x9482d4, sound events 0x402 / 1016 / 1019, 0x2fd110) and frenzy-overcome 10/217 / 10/225 (0x937664 + sound 0x407 /
   0x408): his quests have no frenzy state; 13/0's 0x933e60 + W+0x78b3: only 4U slot 36's event starts 13/0; W+0x76e8
   (no GU field, kept in the class, nothing reads it).
2. Area moves: Sunken Hollow's area files DONE 2026-12-15 (0.3.0; maps/sunken_hollow 0.4.12 [port_routes] em093_00:
   own copies from Great Maccao's GU files with his 4U stage-2 plan, areas 1 2 4 6 7, sleep 7 / eat 4, his own walk
   points in area_patrol; Gendrome's move types = Maccao's, every link's points there, C) for his quests 236 / 351;
   Everwood (4U 13) not done.
   His 4U patrol routes (emd word 19) have no GU form: GU's patrol op 0x96 (0x8a7fc) works from his map_info (this+
   0x7624, maps 11 / 5 built by routes_native) and GU's route follower, not from 4U's routes (S; which area_patrol
   records it reads, if any, not traced). Kind 1's `3f` is 4U's: GU clears this+0x73f3 at op 0x95, so the weakened-move case
   reason 6 (2/0x2b) is not taken during GU's walk (S). The sleep / eat calls of g0 s5 (g1 s14 / s41) run without
   4U's route walk to the spot (route op 0x06 = GU no-op): GU's own spot walk (spots4u) brings him there on its moves.
   Area-Move-Checklist.md: open.
3. (DONE 2026-12-15, kept for the scan) Weapons (the lines GU lacks: DB Jaggid Shotels, GL Jaggid Gunlance, SA Barbarian Axe line, GS Rugged / Chieftain's,
   LBG Jaggid Fire line, HBG Cahoe line check, LS Lupine Katana, SnS Deadly / Natch / Acclimated / Rebellious Knife).
   4U item 328 Tough Bird Wyv Hide is not in GU: needs a GU substitute in recipes (note it where used).
   Scan (C, 2026-12-14, scratch gjb/wscan.py: every 4U weapon whose create / upgrade recipe holds 4U 328..334; GU
   names checked in GU's English weapon texts, gjb/wgu.py), lines GU lacks, with their 4U parent:
     GS   21 Rugged Great Sword (create; parent 2 Iron Sword+) -> 22 Chieftain's Grt Swd (model 7)
     SnS  5 Deadly Knife -> 6 Deadly Knife+ (model 4; parent 4 Commander's Dagger = GU's); 7 Natch Knife (create) -> 8
          Acclimated Knife -> 9 Rebellious Knife (model 51)
     LBG  12 Jaggid Fire -> 13 Bandit Fire -> 14 Bandit's Rage -> 100 Merciless Rage (create too) (model 4)
     LS   34 Lupine Katana (create; parent 33 Canine Katana = GU's) (model 24)
     SA   35 Barbarian Axe (create; parent 2 Bone Axe+) -> 36 Bold Barbarian Axe -> 37 Barbarian Outcast (model 21)
     GL   36 Jaggid Gunlance (parent 35 Great Bone Gunlance) -> 37 Jaggid Gunlance+ (create) -> 38 Hurricane Gunlance
          (model 5)
     DB   25 Jaggid Shotels (create; parent 2 Matched Slicers+) -> 26 Leader's Shotels (model 13)
     HH   33 Hunter's Horn+ (create; parent 32 Hunter's Horn = GU's) (model 26)
   Rows that are other classes' rows read past a table's end (S, Molten's note on the same effect): GS 231..237, HBG
   154..156 (Cahoe / Giant Pan / Romea Crossbow), GL 209, LBG 175. Not his (another monster's line with one Great Jaggi
   part, S): Chrome Razor, Velocidrome Fang+, Arzuros Gun, Shotgun (Azure), Rouge Shooter / +, Royal Inundation, Iron
   Gospel, Canine Katana, Hunter's Bow III, War Drum (GU has it).
4. Armor: no 4U Jaggi set (user default); GU's Jaggi set stays. Comparison: notes/armor.md.
5. Questions for the user: the Harvest Tours, a 4U Jaggi armor set, em ID 0x35 vs 0x5d. Intruder-only quests DONE
   2026-12-15 (user: build them; tools/build_em093_quest.py docstring "Intruder quests"): 236 village 2 + 351 village
   3 (Sunken Hollow), 845 village 8 (Dunes, with Gendrome + Pink Rathian), 10137 hub 1 (Steppe). m00210 (deliver 4
   Sulfur Crystals) NOT built: no GU item, and the Sunken Hollow drops it (C). Open (S): Seltas in a Low Rank quest
   (GU has him only in High Rank; its carve file has a Low Rank table); 10137's Gargwa Eggs come only from the Gargwa
   (GU has no egg gathering point on the Steppe).
6. Rewards: 4U 328 Tough Bird Wyv Hide has no GU item; the quest builder gives its 10 % to the most likely item
   (Brute's rule, logged) in his quests' rows 0x1c / 0x20.
7. Small things: MEF slot-mode-2 records 1013 / 1014 / 1015 / 1018 not mapped; PSL anim 7 slot 0 MEF 1100 has no PEL
   record; action names in actions.toml empty.
