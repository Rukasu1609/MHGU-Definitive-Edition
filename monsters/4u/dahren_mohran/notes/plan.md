# Dah'ren Mohran (4U em046) as a GU port: state and plan

## Four points of issue #98 (2026-12-22, no version bump)
Marks C / S / G. Tested in game: the sand and the HUD map; not yet: the rock in the camp and the faint.
- **Inhale sand stayed at his head after the beam.** em046_001 (7.21, frame 200) has two emitters that repeat until
  they are stopped (C, its EFL). 4U stops it in the effect's own update (0x1b4f50 -> 0x831e00: only while 7.21 runs
  before frame 1500, else 0x1b65e4 finishes it, C); the port posted it and never stopped it. Now `inhale_fx`
  (em092_slots.c). Log `7.21 inhale em046_001 finished`.
- **The rock in the ship showed inside the camp.** Camp and ship share one coordinate space; 4U draws an effect model
  only in its parent shell's area (0x34a490 / 0x34a3bc, C). Now `model_draw` (em092_shell020.c). Log `rock20 N hidden`.
- **HUD map after the move to area 2.** GU opens on the whole map, which has one picture per stage (area 1's ship);
  4U has one view and two ship pictures (C; layer 02 in area 2: S). Now `hud_map` (em092_area.c) switches to the area
  map in area 2 with GU's own switch 0x61da9c. The map button still switches back. Log `HUD map: area 2's area map`.
- **After a faint the hunter left the camp by himself.** GU's cart ride (0x2c25a0) moves him 5.0 forward a frame for
  180 frames; the camp's exit begins 480 ahead of the arrival. 4U has the same ride (0xb5ee10) but its placement
  leaves it out on stages 6, 14 and 21 (0xb6bc28, C). Now hook `dah_cart` (0x2c249c, em092_rope.c). Log `no cart ride`.
- OPEN: from area 2 of stage 6, 4U returns a fainted hunter to area 2's deck, not to the camp (0xd00ac0; 0x6c2b94 =
  (9960, 230, 300), angle 49152, C). GU returns him to the camp, from where the exit leads to area 2. Not changed.

## Prowler on the sand (0.2.22, 2026-12-17, Discord report "prowler can walk on sand"): built, NOT played. Marks C / S / G.
- The hunter's rope and deck reactions skip a local Prowler (`wystone_is_prowler`): its own kind-1 switch vt+0x318 =
  0x1207e6c has real actions at 386 / 387, the IDs the rope and the crawl use (C).
- The maintainer's rule: the Prowler burrows with GU's own burrow and pops back out on the deck where the rope lands
  the hunter. GU's burrow is the support moves' (Parting Gift 23, Emergency Retreat 24, Burrowing Blow 50: GU text
  otomo\support\spt_act_base, name = 2 x ID). Traced with rea-gu (C unless marked):
  - 1/217 = 0x12118ac(pl, 0, 0): the dig (motion 8, flags 0x80200000 / 0x200, +0x2749 bit 0x40); at its end 1/221.
    The support moves enter it as 0x12118ac(pl, 0, 1) and go on by vt+0x304 (the move): 23 / 24 -> 1/222 (0x12124d0,
    the heal), 50 -> 0x10/91 (Burrowing Blow's attack).
  - 1/221 = 0x1211c0c(pl, 2): the pop-out (motion 0x6a, camera shake 0x11e1fe8; Emergency Retreat's heal and Parting
    Gift's item at its start); at its end 1/217 again while vt+0x624 holds (S: it is the pop-out, not an underground
    loop).
  - vt+0x624 = 0x11e51bc: non-zero on ground a Prowler cannot stand on (floor word 2 +0x1068 bit 0x8 or 0x40000000,
    and two more tests); the fall 1/207 (0x12120e4) then starts 1/217 instead of the landing: GU's own forced burrow.
    The sand bit 0x800 is not among them, so GU itself lets the Prowler walk there.
- Built (em092_rope.c prowler_frame): the hunter's trigger (area 1, grounded, sand bit, HP > 0, not fainted, <= 3 in
  20 s) -> 1/217 with GU's action message; when GU chains it to 1/221 the rope's exit request to area 0; on the first
  grounded frame in area 0 (<= 600 frames) 1/221 again: the pop-out on the deck. Log `rope: Prowler ...`, with every
  (kind, action) change of the Prowler in areas 0 / 1. G: whether GU's area change keeps or ends 1/221 in area 1.

## Shadow back (0.2.21, 2026-12-15): built, NOT played. Marks C / S / G.
- **0.2.20's no-cast rule reverted** (user: "Schatten müssen bleiben"). The black under the sand is his body seen
  through a hole in area 1's floor that only the painted ship shadow (blended) covers (C, study-black-body-sand.md),
  not his live shadow (the black stayed in 0.2.20, user, C). His model is 0.2.19's again: drawMode 45 x 0xEFDF,
  8 x 0xEEDB, proxies 0xE4C0 (mod4u2gu convert(drawmode_4u=True); the cast=False opt-in removed, nothing used it).
  The floor hole is filled in great_desert 0.1.5. The 1x dust of 0.2.20 stays.

## No live shadow + dust at 1x (0.2.20, 2026-12-14 night): built, NOT played. Marks C / S / G.
- **Black spots in the shadows on the Great Desert (study-black-spots-shadow.md).** The ship's "normal" shadow is a
  painted decal (4U area 1 mesh 6, its alpha = the ship's sun silhouette, C); the ship casts no live shadow (C). The
  black spots are live shadow-map shadows of the characters, which come out black on this sand (C for the parts, S
  for the whole). 4U's own rule: its drawn meshes 0xEDD7 / 0xECD3 have the caster bits 0x8 / 0x200 OFF, only the
  low-detail proxies 0xE6C8 cast (C). Now mod4u2gu convert(drawmode_4u=True, cast=False) keeps 4U's word on the
  drawn meshes (45 x 0xEDD7, 8 x 0xECD3), proxies stay GU's 0xE4C0 (asserted: no drawn word with a caster bit). So
  he casts no live shadow at all (sand, deck, hunters); whether his body loses visible self-shadow: G. Default
  conversion unchanged (cast=True), other monsters byte-same. Not covered: the hunter's / Delex' live shadows on this
  sand stay black (same cause) - asked the user.
- **Pull / deck-fall dust at 1x (C, pixels).** intensity_only dropped: qe007_000 / cm007_002 / qe007_005 = 4U colour x
  soil, the project's dust rule (Nerscylla / Desert Seltas / Berserk DUST_1X); the 0.2.19 bake drew them too bright.
- Static arc data only: same on every machine and emulator, nothing online.

## Ship sails, 4U dust, 4U drawMode test (0.2.19, 2026-12-14 night): built, NOT played. Marks C / S / G.
- **Sails (C).** 4U's ship model m06a01d-s00 has 17 mesh groups: 0 = hull, 1..16 = a 16-frame sail flip-book; 4U's
  mType-2 KowareObj update (0x1d1584) shows group (n mod 16) + 1 with n = (int)timer / 2, timer += game delta, and
  bits 17..20 = n mod 4. GU's KowareObj update has no mType branch, so all 16 were drawn at once. em092_ship.c
  ship_sails() writes the top model's (KowareObj +0x154) group word +0x110 every frame on the desert alias, timer
  from GU's [[0x2126764]+0x68], 0 per quest run. The word: GU's uModel mesh pick 0x895580 draws a mesh only when bit
  (group) of model +0x110.. is set (C, read 2026-12-14; getter 0x89079c, setter 0x8907c0, all-on 0x890770). Visual
  only, local timer as 4U: no net data. Area 2's static ship has no flip-book in 4U either. Log: `ship sails:`.
- **Pull / deck-fall dust as 4U (C for the data and the route).** 4U: the hunter's pl_qe MEF records 6 / 5 / 53
  (rope) and 7 / 11 (deck fall), joint 0 on the ground, 53 rot 180 + (0, 0, 40) x1.2 every 26, 7 x1.6. GU's hunter
  PSL post 0x2ae6b0 (hunter vtable slot 75) only knows the hunter's own PELs (kind 1 +0x1358, 2 +0x3304, 5 +0x330c),
  so a PSL slot cannot name Dah'ren's records (C). Now: build_em092_arc.py HUNTER_DUST puts 4U's qe007_000 /
  cm007_002 / qe007_005 into his arc (PEL 4627..4631, world records; the ship area's soil and 4U's Intensity baked,
  efl4u2gu intensity_only), em092_dust.c posts them at each hunter's joint 0 on the ground under it (ray 0x183ad0,
  4U's ground-set bit rule, his yaw + the record rotation, the record scale in the request) when the hunter's motion
  (0x53a058) passes 4U's frames; the rope / deck PSLs now have no entries (GU's slots as GU has them). Every machine
  posts for each hunter copy (as GU's PSL player). Not changed: GU's own sink motion co_1 6 still posts GU 207 / 206
  (GU's own PSL, also used off this map), GU's co_2 51 / co_1 7 of the deck reaction keep GU's posts. Without a live
  Dah'ren nothing is posted (logged). The arc check: only the PEL (+5 records in lists 1 / 2) changed, 3 EFLs and 1
  texture are new, every other entry byte-identical.
- **drawMode test (C for what GU reads, S for the bit meanings).** GU 0x895580 tests (drawMode | count << 16) &
  pass mask (draw context +0x16a); 0x895528 names passes 0x1 / 0x4 / 0x8 / 0x100 / 0x200 (C). From GU's own models
  (S): 0x8 + 0x200 = shadow casters, 0x20 = an edge / outline pass (Capcom's crack-fill edge meshes carry 0x20 only).
  mod4u2gu convert(drawmode_4u=True) keeps 4U's word per mesh with GU's shadow bits: 0xEDD7 -> 0xEFDF (45 body
  meshes), 0xECD3 -> 0xEEDB (8 pop pieces, also 0x4 / 0x100 off as 4U), proxies 0xE4C0 (8); 61 bytes of the model
  differ, all drawMode words (asserted). Other ports unchanged (default off; Shrouded Nerscylla's arc rebuilt
  byte-identical). Question to the user: are the black outlines of the underground parts gone?

## Ship fight "nach mh4u Vorlage" (0.2.16, 2026-12-14, user-approved A-D): built, NOT played
Base: the study of the user's test (three faults) and the 4U rope-line study. Marks C / S / G.
- **B. Camera at the sink: draw-only (C).** Before: dah_rope_sink_c wrote the sunk y into GU's one position +0x44
  and left it there until the next action call; GU's camera reads hunter +0x40 (0x239d8, 0x25e94), so the look-at
  went 250 under the sand and turning the camera showed the underside of the map. 4U sinks only the drawn model
  (h+0xd14) and its camera update 0xc009ac reads the logic W+0x10 (C), so the camera stays at sand level. Now
  draw_at (em092_rope.c) runs GU 0x27c354's own drawn-offset branch (0x27c3a8..0x27c404, read again: save +0x44,
  0x53a850, vt+0x4c, vt+0x268, vt+0x50, write the saved y to +0x44 / +0xa4 / +0xe4) with the sunk y, for the rope's
  sink and the faint on the sand, and skips GU's body (entry hook returns 1). The old notes "the camera follows /
  goes down with him (S)" below are contradicted by 4U code. Test log: `rope: camera test: look-at y A, hunter
  logic y B` (every 30 frames while sinking) and `rope: sink drawn: .. drawn y -N, logic y 0 stays`.
  Visible: the hunter sinks out of view below a camera that stays at the sand (4U's). S: the model stays drawn sunk
  although +0xa4 / +0xe4 are restored (GU's own branch does that for its own offset; not seen in game).
- **C. Deck reactions on ship hits: built (actions + motions + fall dust); early roll-out built for 6/9 and 6/83
  (0.2.17) and for 6/79 / 6/84 (4U 0/121, its own action, 0.2.22); deck side camera built (0.2.17). Not played.**
  - Log check first: no `rope: deck react` line exists in any log on this VM (the logs of 2026-12-12 / 12-14 have no
    Dah'ren fight), so GU's reader handing the ship's reactType to the hunter is NOT proven (S). Built as approved;
    the next log shows it (`deck: reactType A -> B`).
  - Tool `tools/deck_em092.py` (build step `deck`): 4U co_0 100 / 101 / 102 / 105 -> romfs `mhgu_de/em092_deck.lmt`
    (GU's slots empty, skeleton checked, 4U's group-2 events read from the LMT and asserted) and `em092_deck.psl`:
    4U MEF 7 @ 1 / 11 @ 32 of co_0 100 and 7 @ 36 of 101 as GU 207 / 208 / 207 (the rope's twins; GU's PSL has no
    scale, 4U's x1.6 of MEF 7 is lost). The module puts them into GU's co_0 PSL entries 100 / 101, which GU keeps
    without posts (asserted) and never plays (its LMT slots are empty).
  - Module `em092_deck.c`: hook `dah_deck_act` at 0x2ba46c (GU kind-64 default case; GU's table 0x2b9ac0 sends 9, 10,
    11, 23, 24, 79, 83, 84 .. there, read again, C; r5 = &hunter+0x250a, C) runs 4U 0xb49d3c (6/9, 79, 83, 84) and
    0xb4a210 (6/11, 23, 24; its end call 0xb2a3e4(h, 0, 10, 0) read again, C) and exits to GU's common tail
    0x2b9d14. Trigger `dah_deck_frame` (local hunter, area 1, from dah_rope_frame): 4U's reader 0xb3b124 (mark 1 / 2)
    and switch 0xb188d0 with its gate 0xb34ba4, start through GU's 0x2831e0 (GU's action message: the copies on the
    other machines run the same steps). The ship's 19 / 20 hold counts as reactType 5 (`dah_ship_hold`, 4U 0x1cef5c).
    Not written: 0xb6d490's bit (its GU place is G).
  - Early roll-out (4U 0xb49ffc: local, after 46 units, stamina >= 150 + command 67 -> 0/120, or 0/121 for v 3 / 7 /
    8): BUILT 2026-12-14 night (0.2.17) for 6/9 and 6/83. Found (C): 0xb1f528 = GU 0x2a5cbc, a stamina test (W+0x354 =
    GU hunter +0x13e0, wystone.c; called a stick test until 0.2.22); command 67 =
    any of the ten low bits of the held word W+0x3a0 (0xb1d0b4); that word comes from 4U's pad table 0xfb8260
    (0x694ccc): Y 0x200, X 0x100, R 0x80, B 0x40, A 0x20, L 0x8, ZR / ZL as R / L in key setting 0, 0x2 = L3 (no 3DS
    button); D-pad / Start / Select outside. GU's held word = hunter +0x13f4 (0x2a79cc from [0x188c670]+0x6b9c), GU
    table 0x162aa24: Y 0x10, X 0x20, R 0x40, B 0x80, A 0x100, ZL 0x200, L 0x400, ZR 0x800 -> mask 0xff0 (C; that the
    native pad word is the one the table reads: S). Cross-check (C): 4U R / GU R both -> dash 0/31, 4U B / GU B both
    -> 3/7. Buttons: Switch A B X Y L R ZL ZR = Xbox A B X Y LB RB LT RT. 4U 0/120 = 0xb59420(h, 3) = GU 1/119 (GU
    table 0x2cbffc: 116..119 -> 0x2d7c38(pl, 0..3), motion 111; the older note "variant 3 removed" was wrong), started
    via 0x2831e0. Mark 2 while in GU 1/119 -> 6/24 (now reachable). 4U 0/121 (0xb596e8(h, 0), its only caller the
    group-0 case 0xb1421c, C): BUILT 2026-12-17 (0.2.22; Discord report: holding on the tilted deck did not stop the
    slide) as GU kind-1 387 (free: table 0x2cbffc entry 387 = default, C), run from the rope's kind-1 hook: get up
    co_0 102, then crawl back co_2 53 (GU's own: 32 frames and the same bones, S) along 0xb2a9b8(h, -1) (C: (0, 0, f)
    turned by the hunter's angles, times the step, added to the position; not on the sand, W+0x478 & 0x800) while a
    button stays held and stamina > 0, stamina cost 0xb46b9c(h, -3) = GU 0x2a5ce4 (S), quest SE 36 pl_zusa_l every 40
    (GU's own request, C); then 6/35 (= 0xb49d3c(h, 1), C) while reactType is 2 / 6 / 7, else neutral 0xb1d7b4(h, 0,
    6, 0, 0). 6/85 (variant 1 of 0xb596e8) has no caller. Not written: 0xb6d490(h, 0x100000) (as elsewhere).
  - Deck camera (4U 0xc04714 + 0xc02b08, C): BUILT 2026-12-14 night (0.2.17), em092_deck.c dah_deck_cam, display
    only, local hunter. 4U: started by the ship kobj (mType 2) at the start of 17 / 21 (point (1400, 600, 0)) or
    18 / 22 ((-1400, 600, 0)), world coordinates, when the local hunter's W+0x473 == kobj +0x4d (GU +0x1063 / +0x188,
    0x501e60, C) and the area matches; eye blends over 30 from the eye at the start to the point, fov (+0x3c, copied
    by 0xc46540, C) to 50, look-at = hunter + camera height; 150 frames, then the flag clears (no blend-out code).
    GU (C): fov = camera +0x3c in degrees (0x1c358 -> perspective 0x7c617c), eye +0x40.., look-at +0x60..; in the hook
    0x25434 the eye offsets s0 / s12 / s14 are set so the eye is 4U's blended eye, +0x3c is written (GU writes it each
    frame before the hook at 0x250a4 / 0x25304, so it returns by itself). S: look-at is GU's own; the start is caught
    as an action change or a status change into 3 / 4 of the ship kobj; 4U's W+0x4a3 case (state 0xd05d2c) not ported.
- **D. The rope line: built.** 4U 0x3281c8 re-read whole (C): every hunter in motion 0x264..0x267 gets a code-made
  model qe000_000 with mesh group 34 alone (a 6-unit-wide cylinder z 0..1000), at joint 0, scale (1, 1, dist x
  0.001; literal 0.001 / 45 / 1923 decoded from the words), angles (atan2(-dy, horiz), atan2(dx, dz), 0), order 4, to
  (slot 1 / 3: +137, else -137, 45, 1923); killed in any other motion.
  - Tool `tools/ropeline_em092.py` (step `ropeline`): mesh 34 alone through `efl4u2gu.convert_model(keep={34},
    tex_map=...)` (new optional arguments, the default output unchanged) -> romfs `mhgu_de/em092_rope_line.mod` (1 mesh,
    218 vertices) + `.mrl` + `em092_rope_line_0/1.tex` (4U's qe atlas, renamed so GU's own qe files are not touched).
    Fill (127, 127, 127) as Gogmazios' qe000_000.
  - Module `em092_ropeline.c`, from dah_gong_tick (every machine, every hunter slot): rModel DTI 0x21251c8 (C, its
    ctor 0xb49cd4 names "rModel"), load by path; unit = GU's code-made model (gong / tar coat recipe, line 19, S: 4U's
    own line-20 sMhEffect class has no traced GU twin); scale +0x60.. read by GU's world matrix 0x8a8448 (C); euler
    setter 0x8a7dc4 with order +0x38 = 4 (C twin of 4U 0x6d4708); drawn while the local player is in area 1.
    Twin of 4U's motion test: our rope action's steps lie / pull / pull end / climb (S). No new net data.
  - Not seen in game: whether GU loads a loose model + its MRL + textures by path (S: the same sResource path as the
    rope's LMT), and whether the 4U material draws in GU's effect template as in the 4U picture (G until seen).

Package `monsters/4u/dahren_mohran` 0.2.7 (2026-12-10, unreleased: stays 0.x; versions: package.toml). **Not played.** Data side + its own class em092 (module code
2026-12-10, built, not played: "Module work" below).
Built with `python monsters/4u/dahren_mohran/build.py` (steps dt, bgm, arc, name, items, gear, armor, notes, quest, pack).
Its map: `maps/4u/great_desert` (4U m06 as an alias of GU stage 26, folder m33; `maps/4u/great_desert/notes/plan.md`).
The 4U class study: `notes/study-4u.md`. Marks: C = confirmed in code / data, S = strong, G = guess.

## Supply box as in 4U, subquests back (0.2.15, 2026-12-14, user rule "supply box as in 4U"): built, NOT played
- Box: `quest4u.box_4u` (start box + 4U's trigger records -> questData +0x58..+0x63, C in quest4u). The audit had
  found: 4U delivers a restock after the subquest (kind 3 -> GU group 4), but the builder dropped every subquest, so
  GU's group 4 could never come (GU type 4 needs a subquest, C).
- Why they were dropped (old docstring): the horn / blowhole needed "the own class's part codes" (module work), Delex
  has no GU monster. That module work is done since the class port: `module/em092_slots.c` break_install puts em046's
  own dtbparts break records in (C): part 0 = horn -> GU break group 1, part 2 -> group 3. GU's type-8 code is read as
  break group digits (0x3a6f54; Gogmazios' rule, S: confirmed in game on its own records 2026-10-20).
- Restored (GU type 8 {0x5c, code}): m00608 / m10325 / m10707 "break the horn" (4U 0x204 part 0) -> code 1 (q648,
  q10345, q10676); m02607 / m60206 "wound the blowhole" (part 2) -> code 3 (q649, q11150). Part 2 = blowhole: by 4U's
  text + part code (S). Sub money: hub = the Kushala templates' own type-8 money (q10331 1200 / 120 / 70, q10756
  2100 / 210 / 100, q11413 5100 / 510 / 160); village 6 = GU q620's (1200 / 120 / 40; village 6 hunt with a type-8
  subquest, class 0: no village 6 class-3 quest has one, G for the class). 4U's own sub money is not used. Sub reward
  row (GU slot 4) = 4U's (row A here, Azure Rathalos' rule).
- Still dropped: m01012 (q1072) "slay 5 Delex": Delex cannot spawn in GU (the core drops its records), so it could never
  be cleared; its delivery after the subquest is NOT written (logged). m10717 / m62206: no subquest, no group 4.
- Ballista Binder (4U 781, 1 per box) -> GU One-shot Binder (1731), a logged substitute of `quest4u.supp_4u` (GU puts it
  in its own fortress boxes, S); before it was left out. Torch: none in his boxes.
- Needs an in-game test: horn break / blowhole wound completes the subquest and the restock arrives (village 6 + hub).

## G event quests and G gear (0.2.14, 2026-12-14, the user: "a G-rank Dah'ren event quest, with his G weapons and armor"): built, NOT played
**Quests (C).** Source: the user's 4U DLC extdata, in a local folder ($EXTDATA_4U, quest1..5; the old
`dump/4u/extdata_4u` junction is dangling and was left alone). Found with `tools/extdata4u.py list <that folder>`: of 120
event quests exactly three have boss em 46 on stage 6 (Great Desert): m60011 "Sand Blasted" (star 3, low rank, file
quest1), **m60206 "Desert Strike"** (star 10, quest1) and **m62206 "Bonus: Into Eternity!"** (star 10, quest5). The
two star-10 (= G) ones are built:
| GU | 4U | board | template | gate |
|---|---|---|---|---|
| 11150 | m60206 Desert Strike | hub G4 (questData star 14, class 5) | q11413 (GU hub G4 Kushala Daora) | none (hub) |
| 11151 | m62206 Bonus: Into Eternity! | hub G4 (star 14, class 5) | q11413 | none (hub) |
- Placement: 4U event quests of G rank go to hub G4, as Stygian Zinogre's m60205 and Dalamadur's m60209 / m60213 (C:
  their builders). GU has no event-quest board for ports; hub quests have no gate (tools/quest_gates.py rule).
- IDs 11150 / 11151 (C, scratch `freeids.py`): no q%07d.arc, no loose questData, no quest_group entry in the v1.4 RomFS,
  not in the catalog 0x1595e98, in no ../*/allocations.toml, map / shared / bundle package or built quest arc; the next
  free 111NN after Rusted Kushala Daora's 11148 / 11149, on the G4 board through star byte 14 as those (the core's
  quest_award_star moves the clear award to G star 14: log `award count: quest 11150 counts as G star 14`).
- Save (C, module/quest.c quest_group_append + module/modsave.c "quest bits by quest ID"): the appended list is every
  entry's quests in registry order; Dah'ren is the last entry with quests (module/out/modsave_quests.h: 648..10677 at
  1700..1705), the two new ones come after it at 1706 / 1707, so no quest's index moves; the mod save keeps ported
  quest bits by quest ID anyway.
- Builder: build_em092_quest.py QUESTS k = 6 / 7, the same rules as its other six (4U money, rows by value, 4U box,
  4U reward rows, 4U spawn point, subquest dropped). quest_4u(): ROM first, else extdata4u.quest(num, $EXTDATA_4U or
  dump/4u/extdata_4u). The six older quests rebuilt byte-identical (diff of romfs before / after).
- What "Bonus" is (C, the two decrypted files compared byte by byte, nothing printed): same fee / reward /
  sub-reward money, minutes, supply box and size as m60206; LOWER HP, attack and other rows (stat rows map to GU
  rows 65 / 107 / 74 vs 72 / 115 / 75, all exact); no subquest (m60206 has wound / sever code 2 = the blowhole,
  dropped here as in every Dah'ren quest); reward row A adds Instructor's Ticket (4U 1880; among all event quests only
  m62204 / m62205 / m62206 give it, C); row B has other items. Why 4U calls it "Bonus" beyond that: not read (G: a
  bonus download pack).
- Left out (logged): Instructor's Ticket (1880) and Immenseness Ticket S (1724, m60206 row B): no GU item, their chance
  goes to the row's most likely item (quest4u.rem_4u); Ballista Binder in the box (as the six). m60011 (low rank): not
  asked for, not built.
- Chinese text: lang/zh_TW / zh_CN [quests] 11150.* / 11151.*, ours (G); 4U's subquest line "Wound ... blowhole" is
  kept as text on 11150 as on 649 (the subquest itself is dropped: the same deviation).

**G gear (C, scratch `audit_g.py`: every 4U create and upgrade recipe holding one of his materials 650..659, 879,
1493..1497 or 4U 1791 / 1792, at 4U rarity 8+; names and IDs only printed).** Nothing of his own is missing: the
package already had all his G weapons since 0.1.0 / 0.2.0 (tools/gear_weapons_em092.py): SnS Orochi / Yaegaki,
Hammer Fugaku / Nadeshiko, HBG Utsurowazaru / Eigoh, LS Nenekirimaru / Onamuchi, SA Futara / Yamatsumi, GL Iwato /
Amatsuhiko, Bow Amenokago / Tamanoya, CB Kyusen / Watatsumi (16 G upgrades of 4U rarity 8+ on his 11 lines), and his G
armor Grand Gloaming / Dayspring (gear_em092.py, 4U 608..627, rarity 10). Their materials (D.Mohran Rockskin /
Heavyscale / Allbrace, Brutal Biter, Earth Dragonsphire) are in both new quests' reward rows (C) and his G carves.
Not added (the same list as before, C):
- other monsters' gear naming one of his items: GS / SnS / Hammer Black Belt, LS Chainslaughter (GU ships them), Lance
  Caduceus, Bow Golden Ray, God's Peer / Hermit feet, Hawk X / Lecturer's X heads, Wroth arms;
- **Grand Yamato / Mutsu** (4U head 824..827, body 828..831, arms / waist 812..815, legs 820..823): its recipes take
  4U 1791 "Mohran Rockskin" / 1792 "Mohran Allbrace" (other items than his D.Mohran Rockskin 1493 / Allbrace 1496; arms
  and legs also Earth Dragonsphire, so the old note "no Dah'ren material" was wrong for those two parts). 1791 / 1792
  are in no reward row of the 4U ROM quests or of the 120 event quests (C), and not in his carve tables (C: the carve
  build maps only his 16 materials and asserts on any other). Their 4U source was not found (time-boxed: the 4U
  exe holds u16 1791 next to 1792 only at the recipe rows 0xf46cd4.. and 5 other places 0xe5595e / 0xee7d42 /
  0xf0b95a / 0xf14fac / 0xfb8ac6, not read). OPEN: without a source the set cannot be earned, so it stays out.

## Deck reactions and the faint on the sand (2026-12-13, the user: "Ja, beides bauen"): B built, A NOT built; NOT played
No version bump, no data change. Module code: `em092_rope.c` (dah_faint_c, faint_draw, dah_rope_stage, one log
block in dah_rope_frame), `em092_gong.c` (one call), `em092.h`; core: one new hook `dah_faint` at 0x2c312c
(`module/build.py`, comment in `module/core.toml`). Marks C / S / G. Scratch tools (read-only): scratchpad `dah7\`
`g.py` (a GU address range), `jt.py` (a GU relative jump table: case -> target), `w4.py` / `wg.py` (words of the
4U / GU image by address, find a word), `mot.py` (frame counts of hunter motions in both games' archives).
- **(A) Hunter reactions on the deck: NOT built. GU has neither the actions nor their motions (C).**
  - 4U, read whole (C). The switch sits in the hunter's damage / reaction function 0xb18618 (one caller, the
    hunter's frame 0xb14960), after its other cases (action group 8 -> out; a pending hit P2+0x490; on a monster;
    P2+0x7fd; 0xb4446c) and behind the gate 0xb34ba4: not while the quest is ending (0x6b4014(sQuest, 0)), not in
    group 9, not in group 0 action 108, P2+0x7f1 != 0, not airborne (W+0x370 != 2), and for the local hunter
    (0xd04fbc = GU 0x27bcd0) HP > 0. No test of super armor, skills, carrying or the deck guns there. The reader
    0xb3b124 sets P2+0x7f1 when the reactType under the hunter (P2+0x7f4, from the KowareObj whose id is W+0x473)
    changes: 2 when the old value was 6 / 7, else 1 for a new value != 0, 0 for 0; it reads nothing while he is on
    a monster, has no KowareObj under him, or is airborne with the value 7. Gate closed: the pending mark is kept
    for the values 2 / 4 / 5 / 6 / 7 and dropped for the others (0xb18ab4).
  - **Correction of the earlier note: the actions are in group 6, not group 0.** The start is 0xb22de8(h, direction,
    front id, back id, 0, 0, 0): r1 = 0 is the direction, and its case 0 starts 0xb23c98(h, 6, id, 12 or 13). So:
    values 0 / 1 / 3 / 4 / 5 with mark 1 -> **6/11**; with mark 2 -> **6/23**, or **6/24** when the hunter is in
    group 0 action 120 / 121 (0xd06078); values 2 / 6 -> **6/9**, or **6/83** when he is already down
    (0xd05da4(h, 4): group 6 action 4..8 / 25 / 36 / 67 / 81 / 102 / 103); value 7 -> **6/79**, or **6/84** when
    already down. Then 0xb3ca18(h, 0), P2+0x190 = 0, P2+0x194 = 0.0 (2 / 6 / 7 also P2+0x188 = 0).
  - What they are (C, group-6 table 0xb10f5c): 9 / 79 / 83 / 84 = 0xb49d3c(h, 0 / 3 / 6 / 7), 11 / 23 / 24 =
    0xb4a210(h, 0 / 1 / 2). 0xb49d3c: yaw = the KowareObj's angle P2+0x7f2 + 0x8000; motion 0x233 (co_2 51; the
    already-down forms 83 / 84 play co_0 100 first, then 0x233 from frame 20) for the timer of table 0x100c850
    (variant 0 / 3: 60, 6: 30, 7: 20, counted by speed); then co_0 101 (the hold) for the table's second value
    (1000); the local hunter leaves it early through 0xb1f528(h, 150) + 0xb248a4(h, 67) after 46 units -> action
    0/120 (0/121 for variants 3 / 7 / 8); then co_0 102, then 0x107 (co_1 7), then neutral 0xb1d7b4(h, 0, 6, 0, 0).
    0xb4a210: 6/11 = co_0 105, 6/23 = co_0 102 then 0x107, 6/24 = 0x107 alone, then 0xb2a3e4(h, 0, 10, 0).
  - GU (C): the action kind is 1 << 4U's group (dispatcher 0x282dc8); kind 64's handler 0x2b99d4 is the twin of
    0xb10edc (the same `== 8` first test; its "already down" test 0x2f59fc(pl, 4) lists 4..8 / 25 / 36 / 67 / 81:
    the numbers are 4U's up to there, 4U's 102 / 103 are GU's 117 / 118). Its jump table (0x2b9ac0, 143 cases) sends
    **9, 10, 11, 23, 24, 35, 48..52, 74..79, 83, 84, 85** (and 93 / 95 / 96 / 112 / 131..136) to the default
    0x2ba46c = no handler: exactly 4U's deck actions (every case of 0xb49d3c and 0xb4a210) and the rope 48..52 were
    taken out of GU. The motions: GU's player\quest\com.arc has **no co_0 100 / 101 / 102 / 105** (empty slots;
    4U: 67 / 201 / 25 / 75 frames); co_1 7 is there (93 frames in both, same bones), co_2 51 is there with 141
    frames against 4U's 139. GU's reader exists (0x2e959c: KowareObj id hunter +0x1063, reactType -> +0x2ef8, its
    angle -> +0x2efa), without 4U's change mark; +0x2ef8 has one reader (0x2e98a8, `== 8`).
  - So none of the seven actions has a GU twin, and nothing was started in their place (rule: no stand-in). The
    earlier match pair 0xb18618 = GU 0x2f760c (rated W) is wrong: 0x2f760c is another function (read).
  - What a port needs (the rope's way, not started): (1) a tool step shipping 4U's co_0 100 / 101 / 102 / 105 as
    an own motion list into GU's empty co_0 slots (as `tools/rope_em092.py`; check their event groups first);
    (2) two module-run actions on free numbers of GU's kind 64 or kind 1 with the steps above, started only for
    the local hunter through 0x2831e0 (GU's action message carries it; the step byte +5 runs the copies);
    (3) the change mark kept by the module per hunter from +0x2ef8; (4) the hold's value 5 (GU clears KowareObj
    +0x168 at the action's end, 4U's end case of 19 / 20 writes 5 again: em092_ship.c); (5) GU twins, NOT traced:
    0xb22734, 0xb3a624, 0xb6d468, 0xb6d490, vt+0xc8(h, 0), the early-out inputs 0xb1f528 / 0xb248a4, vt+0x98,
    h+0xd38 = 0.7, 0xb2a3e4, 0xb3ca18, GU's kind-1 actions 120 / 121, and GU's twin of 0xb18618 itself (where in
    the hunter's frame the switch runs). One test round first: the new log line below shows whether GU's reader
    hands our ship's reactType to the hunter at all.
  - Built for that: a read-only log, local hunter, each change (<= 40 lines):
    `rope: deck react: reactType under the local hunter A -> B (ground KowareObj id .., its yaw ..)`.
  - How found: 0xb188d0's function start, its literal / jump tables as words; callers of 0xb22de8 with their
    immediates (`tools/xref.py 4u calls`) showed r1 = 0 on every reaction; the group-6 table; GU's hunter vtable
    slots (search of the word 0x2cbfcc) -> the dispatcher 0x282dc8 -> kind 64's table; the archives by frame count.
- **(B) Faint on the sand: built (C for 4U and the GU places; S / G marked).**
  - 4U (C), 0xb214f4 read again: after the snap (grounded W+0x370 != 2, not on a monster, y - ground <= 30; not in
    6/48..52) and the sand bit W+0x478 & 0x800: action group 8 -> 0xb2172c: h+0xd14 below -250 -> -250, nothing
    else; otherwise h+0xd14 -= 2 x speed, W.y -= 2 x speed, W.z += 10 x speed (literals -250, 2.0, 10.0; speed =
    h+0x14). No stage test (the floor bit alone), no local-hunter test, any action of group 8. The offset is cleared
    at the next action change (0xb1cb18). The local hunter with HP <= 0 on the sand and not yet in group 8 gets the
    normal faint 0xb23098(h, 0, 0); while the quest is ending, HP 1 and the rope. What the cart does with it: 4U's
    faint handler 0xb5cea4 was read for its first 200 lines only (no action change there); the cart flow itself
    was not read (S: the next action clears the offset, as every action change does).
  - GU (C): faint start 0x2c22f0(pl, id, flags) = 4U 0xb23098 by its body -> kind 0x100; the dispatcher sends kind
    0x100 to vt+0x330 = 0x2c312c (16 vtables carry it), which runs every frame of a faint before GU's move.
  - Built: hook `dah_faint` at 0x2c312c's entry (off the Great Desert: one alias test, then GU's handler) runs
    0xb2172c's body with 4U's conditions from the last frame's ground function (area 1, not airborne, y - ground <=
    30, not on the monster, floor word 2 & 0x800). The drawn offset has ONE place, `dah_rope_sink_c` (hook
    0x27c354, now also for kind 0x100): y = sand height + amount after GU's snap; the handler's next call puts y
    back before GU's move. Reset: at a new action number, outside area 1, and when the faint kind is left
    (`dah_rope_stage`, from the stage tick `dah_gong_tick`, which runs without the monster too): amount 0, and
    the y back if the hook's value is still in place. So GU's cart flow and the camp (area 0) never get a sunk
    hunter. Also: a hunter in the faint kind no longer gets the rope (4U 0xb21664; before, only HP <= 0 kept it off).
  - Multiplayer: nothing is sent and no action is started. Every machine runs GU's faint handler for every hunter
    object it has, from GU's own action message; the amount is counted per machine from that object's own step,
    and only the drawn y and the z drift of that machine's object change. S: a copy's floor word is fresh (GU's
    ground function runs for copies); if not, that machine logs `rope: faint: other hunter .. without the sand
    bit: no sink` and shows the copy unsunk. The z drift is written for every hunter object, as 4U does (no local
    test): G that GU's position sync and the copy's own drift agree (the cart places the hunter anyway).
  - Not ported: W.y -= 2 x speed (GU's snap lifts it; <= 2 units). Not checked: GU's 11 actions of kind 0x100
    against 4U's 5 (which of them play on the sand), wall sweep of the drift (4U writes z after its move too).
  - VISIBLE, new: a hunter who faints on the sand beside the ship sinks into it (gone after about 1.5 to 2 s) and
    slides toward the stern while sinking; the camera follows (S). Nothing changes on the deck or in other quests.
  - Log: `rope: faint sink: local|other hunter .. kind 100 action N on the sand at (..)`, `rope: faint sink
    drawn: .. y A -> B` (1st and 60th draw), `rope: faint sink end: .. sunk by N of 4U's 250 (reason)`.
- Checks after the build: ci_compile `201 C files compile`; check_repo `792 file(s) ok`; fncheck `0 MISSING`;
  hookcheck `0 PROBLEM, 4 WARNING` (the four old ones; `dah_faint 2c312c replay uPlayerQuest_vt204`); alloc `35
  monster(s), OK`; test_save `all ok`; module 1415728 bytes.

## Full 4U review, 2026-12-13 (the user: "check Dah'ren once more, widely, against MH4U"): built, NOT played
No version bump, no new hook, no data change. Module code only: `em092_act7a.c` (dah_bfded0_quake), `em092_act7b.c`
(dah_8315a0_quake). Marks C / S / G as everywhere. Scratch tools (read-only): scratchpad `dah6\cond.py` (a 4U address
range as a condensed list of calls with their immediates; values can be stale across branches, check the raw asm),
`lit.py` (literal words), `quakeids.py` (every 4U caller of the shake requests with its id), `aiops.py` (the port's
AI table against 4U's, token by token, and GU's handler per op).
1. **Frames / timings of the action handlers: SAME as 4U (C).** Every handler of categories 7 (0x82bd90..0x82ec18),
   6 (0x82f0f8..0x831270 and the dispatcher's inline cases), 0 / 1 / 2 / 3, 11.0, 13.3 / 13.4 was read again in 4U
   (condensed listing + raw asm at each doubt) next to `em092_act7a.c` / `_act7b.c` / `_act6.c` / `_move.c`: motion
   ids, blend, start frames, attack windows, ship actions and ship hits, rock frames, speeds, clamps, timers, loop
   ends. No difference found. NOT compared: the curve tables' values, the bodies of slots 39 / 40 / 47, the shells'
   own timings (uShell005 / 012 / 016 / 020), category 10 reactions.
2. **AI table and conditions: SAME as 4U (C).** `aiops.py`: the port's command table equals 4U em046_cmd token by
   token except the three known conversions (`2a 01 06` -> `2a 01 1a`; `03 01 02` / `06 ff 00` in g0 s1 / s7 ->
   the op-0x6f blocks + `01 00 05 08 00` + `14 1b`). Every op the table uses has a real GU handler (jump table
   0x837ac; none on the no-op 0x8470c). g2 s0 keeps its raw `5d` (GU handler 0x84488, not 4U's): never reached,
   its converted copy is g1 s27 (G that nothing in GU enters group 2 by itself). Conditions 0..15 (4U 0x8352b0)
   against em092_cond: same, value by value. Slot 46 (0x833590): 7.26 / 7.28 -> 7.29 / 7.31 at 0x69ae70 >= 5: same
   (C, the comment's "G" is too modest).
3. **Hunter reactions on the deck: MISSING in GU, OPEN (needs a decision; nothing built).** (Read whole and
   corrected in the section above: the actions are group 6, not group 0, and GU has none of them.) 4U (C): the hunter's
   0xb3b124 reads the reactType of the KowareObj he stands on (0x6c5564(stage, area, id h+0x473)) into P2+0x7f4,
   sets P2+0x7f1 at each change (1 = new value, 2 = coming from 6 / 7), and the hunter's 0xb188d0 (gate 0xb34ba4)
   starts an action from it: values 0 / 1 / 3 / 4 / 5 with +0x7f1 == 1 -> action 0/11, with +0x7f1 == 2 -> 0/23
   (0/24 by 0xd06078); values 2 / 6 -> 0/9 (0/83 by 0xd05da4(4)); value 7 -> 0/79 (0/84). The ship's actions 19 /
   20 carry reactType 5, 17 / 18 carry 7 (em092_ship.c). GU (C): the reader exists (0x2e959c, the twin: same tests,
   0x501e60 = the word +0x168, into hunter +0x2ef8 / +0x2ef9 / +0x2ed5), but the only reader of +0x2ef8 in the
   hunter's code is one `== 8` test (0x2e98a4): GU has no twin of the 0xb188d0 switch, so no stagger / fall on the
   deck. Porting it = a new hunter hook + the GU numbers of 4U's hunter actions 0/11, 0/79, 0/84, 0/9, 0/83 (not
   traced) + the hold's 5 (GU clears +0x168 at the action's end, em092_ship.c). How found: `#0x7f4]` users in
   mh4u.asm; GU `#0x2ef8` users in main.asm.
4. **Camera shakes: frames / ids same as 4U (C); ONE FAULT FIXED.** 4U's shake id is type (id & 31, table 0xe047de)
   + flags (0xbfe9dc: id & 0xe0): 0x80 = no distance falloff (0xbfdd5c), 0x40 = the second, sideways wave
   (0xbfde24). GU's update 0x1d1ac has the same two blocks behind request flags 0x800 / 0x400 (C, same code shape),
   and its setter 0x1ce9c DROPS every id above 29 (0x1ceb8). The port passed 4U's raw 70 / 69 (motion 4 = the
   surfacing, frames 610 / 940 / 970 / 1000) and 198 (motion 532 frame 90): never played. Now type + flags: 70 ->
   type 6 + 0x400, 69 -> type 5 + 0x400 (0x800 comes from GU for a request without position), 198 -> the same
   positionless form after GU's area test 0xb7080 (4U: 0x80 = no falloff also with a position). S: GU's type
   numbers mean 4U's (as for the plain ids). CHANGED EFFECT: five camera shakes that were missing now play.
   Log: `dahport: <self> quake 4U id 70 -> GU type 6 flags 400` (12 lines). Tremors (6.8 / 4.0 in 7.9 / 7.10): same
   as 4U (item 1). Every machine posts its own shake from the synced motion frame; nothing is sent.
5. **Ship tools.** Ballista bolt start on a tilted deck: 4U's NOT FOUND (two routes, time box: GU's bolt 0x469020
   has no pairs.tsv twin and its constants 75 / 130 are in no 4U literal pool together; the third roll reader
   0x1d4c98 is a hunter-sized class's slot 8, vtable 0xe5c6b0, class not named, and turns a point about the ship
   by the roll: S that 4U does roll such points, G what it is). OPEN, unchanged: GU's bolt starts at the rolled
   ballista position with an unrolled offset. Cannon (SIS kind 4), Dragonator, gong: not read again; state =
   the earlier studies below (Dragonator has no roll reader in 4U, C; gong em092_gong.c; cannon prompt GU's own).
6. **Faint on the sand: 4U sinks the hunter, the port does not. OPEN (decision), nothing built.** 4U 0xb2172c (C):
   grounded on the sand bit while the action group is 8 (the faint): h+0xd14 -= 2 x speed down to -250 (drawn
   offset), W.y -= 2 x speed, z += 10 x speed. Before that, HP <= 0 on the sand starts the normal faint (0xb21690
   -> 0xb23098). Port: GU's own faint, drawn on the sand. Recipe: in dah_rope_sink_c for a hunter with HP <= 0,
   area 1, floor word & 0x800, not airborne (S for "group 8": GU has several faint actions, 0x2f0e4c); open is
   where y goes back before GU's move (the rope's action does that; a faint has no code of ours) and GU's cart
   flow after it. A new visible behaviour: the user decides.
7. **Back, mining, breaks: state confirmed, no change.** Break handler 4U slot 64 0x8335f4 read again: parts 0 / 1 /
   2 / 6 and their bits same (C); part 6's 0x10 / 0x20 choice is 0x6b3910 = quest id > 62000 (C): all six quests
   come from 4U ids below that (m00608, m02607, m01012, m10325, m10707, m10717), so 0x10 is right. Condition 15
   (hunter on the back) same (item 2). Still open from before: part 0 "broken" = rank != 0 (G), walk gate W+0x143
   (not applied), mining outcrop pick by GU's RNG per machine (may differ between machines), subquests dropped.
Checks after the build: ci_compile `201 C files compile`; check_repo `792 file(s) ok`; fncheck `0 MISSING`;
hookcheck `0 PROBLEM, 4 WARNING`; alloc `35 monster(s), OK`; module 1412788 bytes.

## Rope: ninth search (2026-12-13, the rope LINE): NOT FOUND, nothing built
Stopped at the time box. What draws the thin line from the stern to the hunter in 4U is still unknown; no code,
no look change. Trace used: `rope_trace_20261213_105113.txt` (user, Citra, 4 rope runs). Scripts: scratch `rope9\`
(lits.py, act.py, meshbb.py, eflsweep.py, FINDINGS.txt), outside the repo. Closed leads and how:
- **Stern base points have one reader (C).** Word search of the 4U image for the float literals of 0xb15e28:
  2051.0 exists only at 0xb15f54; -152 / 181 / -242 elsewhere only in unrelated pools. No drawer knows the points.
- **Nobody outside the hunter asks "is he on the rope" for drawing (C).** The action index is read as
  `add r, W, #768; ldrh [r, #114]`; every such load followed by a compare with 48..52: the helper 0xd058ec
  (group 6, index 48..52) has two callers, 0x941408 (a monster's target test) and 0xc065c0 (camera);
  0xd05020(h, group, index) has no caller with 6 / 48..52.
- **Vtable 0xe7af14 (the nine objects the trace saw replaced) = per-model-part draw state (S).** Their first words
  are property lists (0x3001 / 0x3003 / 0x3005 / 0x311a + pointers), one per hunter model part, rebuilt when he
  is re-placed. Not a rope. The trace's UNITS census did not run ("no list links found in the hunter object"),
  so the trace says nothing about objects the hunter does not point to.
- **0x3278f0 re-read whole (C).** Effect (1, 169) is ON only while ground flag W+0x478 bit 0x800 is clear; the
  trace has 0x800 from the landing until 6/50. Joints 16 / 19 are the FEET (pl_qe MEF ids 0..3 = footstep dust on
  16 / 19): sand at the feet on deck. Its third handle (+0x6c, effect 171) is for weapon type 13 only. The class
  is one of uMhEftCtrl000..010 (vtable 0xe5fcf0, update 0x328100 -> 0x3278f0).
- **The four actions call nothing that draws (C).** Every call in 0xb4dff0..0xb4e750 classified: 0xb22734 (state
  byte + P2+0xf0 flags), 0xb6d468 / 0xb6d478 (floats P2+0x1b8 / +0x300), 0xb3a624 (P2+0x17c |= 1; its readers
  are hunter flag tests), 0xbe28e8(sQuest+0xe220, 21 / 37 / 38) (builds a 312-byte record after "quest not over"
  tests: a hint / message, S), 0xb0c838 (motion blend), 0x6b3cb8 (a quest value == 100).
- **No rope mesh (C).** Per-mesh boxes of m06a01d c00..c08 / s00 (119 meshes of s00): no thin long mesh behind
  the stern, no bones in any of them. The m06 arcs hold one stage effect list (m06com_000).
- **No rope effect list found (S).** Sweep of all 2295 4U effect lists (unit type = low byte of entry word 1):
  1129 Polyline units, none in the m06 arcs; the core / player lists with Polylines use only the generic
  cm000 / qe000 / qe001 textures. pl_qe has 33 records, none line-like (5 / 6 / 53 = qe007_002 / _000 / _005).
- Not read: callers of the prim-line API (cPrim / sLtPrimitive, no entry identified), the other uMhEftCtrl
  classes (vtables 0xe5fc18, 0xe5fc84, 0xe5fd5c ...), a unit census taken from the unit manager.
- **What settles it:** one sharp 4U picture (Citra, internal resolution 3x or more) of the lie phase, about 2 s
  after the hunter appears behind the stern, with the whole rope from his hands to the stern in view (a second
  one in the pull helps). It tells a 1-pixel line (prim call) from a textured band (effect) from a model, and both
  end points; the earlier three screenshots are no longer on this machine.

## Test 9b, the deck guns on the roll (user, 2026-12-13: "bases, ballistas and cannons stay rigid"): built, NOT played
No version bump, no new hook, module code only (`module/em092_ship.c`: deck_ballistas, new deck_pieces).
- **What the player sees (C from the data):** (a) each ballista = GU's uShellSt004 with the 4U model `ballista1`
  (the 300 x 150 x 300 base) and its turret, a child model with `ballista2` (the bow), on the SIS kind-3 points
  (+-280, 250, -124 / -137), yaw 0x4000 / 0xc000 (looking out over the rails); (b) the two cannons = the ship
  scheduler's uStageSets c01 / c02 at the local points (+-355, 50, 400) (S that these are the cannons: model boxes
  313 x 157 x 197, next to the cannon prompts SIS kind 4); (c) c00, c03..c08 = cabin front, gong frame, stern
  pieces at the local origin. No GU st008 cannon stands on this map (SIS kind 6 is the gong, map plan); the ammo
  pile has no mesh (icon 0); the Dragonator spear has no roll reader in 4U (its gimmick 0x33bdf8 asks 0x6c4064
  for mType 0x18, not the ship: C) and stays as it is.
- **Ballistas: cause found (C in 4U, S in GU).** The rotation ORDER. Both games keep it in the u16 +0x38 of every
  object, default 4 (4U 0x6d4f64, GU 0x8a76f0): the z angle first, about the object's own axis. 4U's ballista setup
  writes order 0 into the base and the turret (0x33c6c0 / 0x33c6c8): x, yaw, then z about the world axis = the
  ship's roll axis; its turret formula (0x33b20c..) is the same "yaw, then roll". GU's st004 leaves the default
  (no store in its setup / move; constructor not read: the old value is logged). The module's z angle therefore
  turned each ballista about its own forward axis; with yaw +-90 deg that is a tilt about the world x axis, not the
  ship's roll: position followed, the tilt did not. Built: order 0 on the area-1 st004 shells, as 4U. The turret
  needs nothing: it is the shell's child (GU 0x8a8448 multiplies the parent's whole matrix in) with angles (pitch,
  0, 0), which gives 4U's pitch-yaw-roll and puts its local point (0, 105, 75) where 4U's formula does. The
  earlier "drawn" log line measured the matrix' x row, which says nothing at yaw +-90: replaced.
- **Cannons / ship pieces: no cause found by reading; 4U's link state is now enforced and logged.** 4U moves them
  by the parent link only (mpParent = the ship model, no code). GU has the same fields and the same update (parent
  +0x30, joint +0x34 < 0, hand-down mode u16 +0x3a: 3 = whole matrix, 0 = position only with the axes reset,
  0x8a8684 / 0x8a87ac), so a linked piece with mode 3 turns in GU's own code. Not readable: whether GU's scheduler
  fills +0x30 from our mpParent track and which mode the pieces carry (mode 0 would be exactly "follows but stays
  upright"; no link = 250 too low). Built: every frame each uStageSet of the ship's scheduler (KowareObj +0x158)
  is checked for parent = ship model, joint -1, mode 3; the found state is logged once per piece and anything else
  is set to that state. If the log says "linked as in 4U" for c01 / c02 and the user still sees rigid cannons, the
  cause is not in the link: then compare `ship piece N drawn` with the picture.
- **Hunter / shots / collision (read, not changed).** GU's hunter takes the ballista by the prompt's record index
  (0x2aa10c), and at the mount copies the shell's position (0x2d9874) = the rolled one; the shell finds its
  hunter by xz distance from its own position (0x493c24; the roll shifts x by 9 at most). The bolt (0x469020)
  starts at the shell's position + a forward 75 turned by the hunter's yaw + a fixed height, with angles (pitch,
  hunter yaw, 0): its start follows the rolled position, but the offset and the flight are not rolled (up to about
  25 units beside the drawn bow at 14 deg; 4U's bolt start not read). Cannon use (SIS kind 4) is GU's fixed prompt
  point; not traced. The guns have no collision of their own (GU st004: one ground query at setup, S; pieces:
  none): what blocks the hunter is the ship's wall file, which GU moves with the ship model.
- **Guests:** nothing is sent. Every machine sets the order / link on its own objects and takes the roll from its
  own ship model, which follows GU's synced KowareObj action.
- **Also seen, not built:** a third 4U reader of the ship roll, 0x1d4c98 (a virtual of a class on the hunter's
  base vtable, 0xe5c6d0: turns a point +0xe80 about the ship model by the roll into +0xea8, angle to +0xec0):
  class and use not identified.
- **Log:** `deck ballista N: .. rotation order was K -> 0`; per 4 degrees `deck ballista N drawn: ship roll R; base
  up roll U, up z Z, ..; turret parent = base, up roll ..` (U must equal R, Z near 0; the old fault reads U 0,
  Z = sin R x 1000); `ship piece N: .. parent .. joint .. mode .. -> linked as in 4U / NOT 4U's link state: set
  now` (once per piece), `ship piece N drawn: ship roll R; piece up roll U ..` (the two cannons).
  2026-12-15 (before the PR, user: test and measurement logs out): the measurement lines of tests 5 / 9 / 9b
  (`deck ballistas: ship roll drawn ..`, `deck ballista N drawn ..`, `ship piece N drawn ..`, `ship kobj status ..
  action ..`) and the rope's `camera test` line are removed; the once-per-piece link line, the link fix, the
  ballista roll and dah_ship_roll (drawn roll, else the KowareObj field) are unchanged.
- How found: the SIS yaw of the two ballistas (0x4000 / 0xc000) against GU's euler cases (0x8a7dc4, six orders),
  then 4U's `strh .., #56` stores near the gimmick code (`tools/xref.py 4u field 0x38`).

## Test 9, three faults of the look (user's pictures 3 / 4, 2026-12-13): built, NOT played
No version bump. Scripts and pictures of the search: the session's scratch folder (not kept).
- **(A) Black patches on his skin. Cause in the data (C), GU's shader step not read (S).** The patch at the jaw has
  the shape of an alpha-0 island of 4U `em046_01_BM` (u 0.43..0.50, rows 55..120 of 512). Found by drawing the UVs
  of every mesh over the BM's alpha: the opaque body1 meshes 44 / 45 / 46 map that island. 01_BM is shared with the
  alpha-tested material `XfBAN__E0__m00_Alpha` (its cut-outs: 5,717 texels at 0, all others 255); 02_BM (body2, env,
  pop2_02) carries `env`'s type-1 mask in its alpha (27 % of body2's mapped texels are 0): the black texel specks on
  his back in picture 3. 4U never reads that alpha for body1 / body2 (C: BSSolid, w7 0x84800000 = no alpha test,
  specular mask type 2 = in the normal map). GU draws these texels black on the `solid_nm` template; which shader
  step does it was NOT read (GU's own Diablos body has 38 % alpha-0 texels on the same template and is not black,
  so "alpha 0 = black" is not the whole rule: S).
  Built (`tools/build_em092_arc.py`, `textures(..., opaque)`): a 4U BSSolid material without alpha test and with mask
  type 2 gets its own albedo copy `<BM>_op` with alpha 255 when its BM has an alpha-0 texel (01_BM, 02_BM); the
  shared BM stays for the Alpha / env materials. Visible: the patches should show his skin colour (the BM's RGB
  there is normal skin, 127 / 87 / 74 at the jaw). If body1 / body2 look different as a whole after this (gloss),
  that is this change: say so.
- **(B) The hunter lies ON the sand in the rope action. Ported (C).** 4U 6/48 step 1 (0xb4e0c0): `h+0xd14 -= 2 x
  speed` down to -250, W.y the same, z += 5 x speed. h+0xd10.. is uMHchar's model offset (drawn pos = h+0xd00 +
  h+0xd10: 0xb05934, 0xb07a94), and 4U's snap 0xb21584 lifts W.y each frame: drawn y = ground + h+0xd14, 240 down
  at the timer's end. GU's hunter has no such offset (S; only uEnemyCharacter +0x1370 / +0x1380). GU's frame order
  read from slot 9 0x29b65c: actions 0x2cbb5c -> move 0x2e9720 -> ground function 0x2e846c (snap 0x2e8768) ->
  vt+0xc8 0x27c354 (drawn matrix). New core hook `dah_rope_sink` at 0x27c354 (unavoidable: the y must be written
  after GU's snap and before the matrix): in the sink step y = sand height 0 + sunk amount; the action's next call
  puts y back first. Lie / pull at y -242 are drawn at sand height in 4U too (same snap; the trace alternates -242
  / 0): unchanged. Guests: every machine runs the action for every hunter from GU's action message, and the amount
  counts by that copy's own step, so no extra message. Visible: the hunter goes down into the sand over 2 s (gone
  after about 1.5 s); the follow camera goes down with him (S: as 4U's footage). Log: `rope: sink drawn` (first
  and 60th call, "local" / "other" hunter), `rope: sink end`. Not ported: the same sink of 4U's faint on the sand
  (0xb2172c).
- **(C) Dark shape on the sand along his body. It is his own sand band (C in the data; S that it is the shape).**
  Material `XfBA1__m01_sand` (meshes 34 / 35, 4U BSBlendAlpha, emission 0.4, texture 04_BM), on during "sand_on"
  (the log has sand_on at both rope drops). 4U fades it by vertex alpha (normal w): mesh 34 has 150 of 203 vertices
  at 0, 47 at 127; every triangle has a 0 corner. GU's monster vertex format 0x14D40022 has no vertex alpha, so the
  strip was drawn whole with a hard rim. A true fade was NOT built (needs a GU vertex format with colour on a
  monster model and a material that reads it: not found, cannot be tested here; Gogmazios' triangle classes cannot
  do it, all triangles are gradients). Built: `SAND_ALPHA = 0.0` in `build_em092_arc.py`: the band is not drawn
  (constants + both animations). DEVIATION, visible: no sand band at his waterline at all; GU's own sand effects
  are untouched. `SAND_ALPHA = 1.0` gives the old state back. Options left: (1) leave it off, (2) research vertex
  colour on GU monster meshes (em082_04's 32-byte format 0xda55a023) + one test round, (3) a constant low alpha
  (keeps the hard rim, weaker).

## Test 9 (final1, user, 2026-12-13; logs 13-23-50 / 13-36-45, quest 10676) and its fixes (built, NOT played)
User: (1) some attacks do not hit, (2) the ship sometimes tips back too late, (3) the guns partly stay put when the
ship tilts, (4) check the whole fight against 4U. No version bump (the coordinator's).
- **(1) Hits: cause found, fixed in the data (C).** `tools/build_em092_arc.py` built his attack volumes with
  `emdata4u.hitsize(etd)` = 4U's 40-byte records copied as they are. GU reads a capsule's far end at record +0x20
  (0x16dddc: +0xc radius, +0x10 / +0x14 / +0x18 near end, +0x20 / +0x24 / +0x28 far end), 4U at +0x1c: the far end
  became (y, z, 0) and the capsule pointed the wrong way. 220 of his 229 volumes (41 of 42 groups) are capsules with
  a far end, so nearly every attack's shape was wrong. Now `off2_gu=True`, as Monoblos and Desert Seltas. The shells'
  volumes (uShell005 / 012 / 016 / 020: one sphere each, no far end, counted) are not affected.
  Checked besides (C): every 4U arm call in his code (58 sites 0x82bb5c..0x8342f4, calls of 0x914dfc / 0x933144 with
  their slot / record / third value, `tools/xref.py 4u calls`) has its `dah_attack` twin with the same three
  numbers (em092_move.c, em092_act6.c, em092_act7a.c, em092_act7b.c, em092_slots_48.c); 7.0's frames 10 / 320 / 370
  re-read (literals 0x82c0e0..). The attack records themselves are converted one to one (field 26). When a volume
  is live comes from the motions' own events (converted with the LMT), not from the handlers.
  Not checked: the hunter side on a tilted deck (GU's hunter-vs-attack test was not read); frames of the other
  handlers were not read a second time. Guest machine: every machine tests its own hunter against the same volumes
  (data file), nothing to sync.
  How found: memory of the hitsize far-end bug (Gogmazios / Dalamadur), then `rg off2_gu`: every newer port passes
  it, this one did not; the count by a script over the 4U etd (header words 27 / 28).
- **(2) Ship back to level: cause found, fixed (C).** 4U 6/30 (0x830864) asks 0x6c6618(stage, 2) at its start and,
  if the ship is busy, sends ship command 14 / 15 (actions 23 / 24 = back to level) when he has swum away past
  x +-1600. Busy (0x1cc320) = status 6 or the word +0x18c in 4..6 / 10. That word is the action record's reactType
  (scheduler mActList: 19 / 20 carry 5, 17 / 18 carry 7), stored at the action's start (0x1cd410 / 0x1cdfac), cleared
  at its end (0x1ce718), and the end case of 19 / 20 (0x1cef5c / 0x1cef88) writes 5 again together with status 8 and
  the 1200 timer. So in 4U the timer is only the fallback: he levels the ship himself as he leaves. GU's update
  clears the word at the end (0x513950) and has no end case, so in the hold `dah_ship_obj` said "not busy" and 6/30
  never sent the return (log 13-36-45: 6/30 at 02:50 and 03:00, no `ship action 14`; level at 03:04 by the timer,
  22 s after the ram instead of about 8 s). Now the hold (GU status 2, action 19 / 20) counts as busy; new log line
  `6/30 swim away: ship busy ..`. Time base (C from the log): action 19 = 129 frames, 18 = 299, 28 = 200 at 60
  calls a second = the scheduler's moveFrame 130 / 300 / 200; nothing is doubled; 17 / 18 / 21 / 22 return at
  their own end as in 4U. Not built: writing the word itself (kobj +0x168 = 5) in the hold. GU's hunter reads it
  (0x501e60 from 0x2ae1cc / 0x2e95f4, twin of 4U 0xb3b124 -> hunter deck states, 0xb188d0) and a one-frame gap
  between GU's clear and our write would start the hunter's deck reaction twice. Guest machine: the answer comes
  from the KowareObj's synced action / status; only the controlling machine plays the return (as before).
- **(3) Guns on the roll: no cause found by reading; nothing changed in what is drawn; measuring log added.**
  Read (C unless marked): the ship model object (scheduler entry 113) has mOffset (0, 250, 0) and keys mRot z only;
  GU's KowareObj move 0x512eb0 puts the model at base + offset and turns it there, so the pivot is (0, 250, 0), the
  same pivot 4U's ballista formula uses (0x33b1c8: x = cos r L, y = base y + sin r L): a ballista at deck height
  stays rigid on the deck. The turret is a child of the shell (0x4942dc -> 0x45884 stores parent +0x30 / joint
  +0x34; local position (0, 105, 75) = 4U's own offset 0x33b3b4 / 0x33b3b8) and gets its angles from the shell's
  move every frame. The ship's pieces c00..c08 (c01 / c02 at (+-355, 50, 400): the cannons, S) are uStageSets with
  mpParent = the ship model in 4U and in our converted scheduler; GU's uStageSet reads the same +0x30 (0x51b224),
  and the base matrix update every unit shares (0x8a8384, from vt+0x4c 0x94e224: at 0x8a8464 a live parent's whole
  matrix is multiplied in; a parent whose state is not 1 / 2 is dropped for good) turns a child with its parent.
  No stock GU scheduler has a uStageSet with a parent (708 scanned): that our link is resolved and kept is S, not
  seen. The log has both ballistas' written positions following the roll. What "partly stay" is could not be
  told from logs or code: ask the user which piece (base, bow, cannon) and when. The new lines
  `deck ballista N drawn: ..` give, per 2-degree step, the shell's and the turret's drawn matrices (roll, position)
  next to the written values: a piece that stays shows roll 0 there.
- **(4) Whole fight:** done this round: the arm-call audit of (1), the ship's hold / return of (2), the ship time
  base. Not done (time): a second read of every handler's frames, the AI timelines, the hunter's deck reactions
  (4U reactType 5 / 7 -> hunter states, 0xb188d0: GU twin not traced), quakeType camera shakes.

## Round 2 (2026-12-13): rope line, the tracer's second version (no package change)
- `New Project\Rope Trace\rope_trace.py` (outside the repo) now also logs which game objects exist only while the rope
  runs (class Census in the file): it finds the hunter's list links and the list manager at run time (from the
  hunter object and 4U's static pointers 0xfb0000..0xfc2000, no address of mine), takes every object list at the
  drop and logs `UNITS NEW / GONE` (address, vtable, first 0x60 bytes) every second and at each action / motion
  change, plus `PTR` lines for words of the hunter object / work / P2 that became object pointers. Tested only
  against a simulated memory (scratch ropetest\fake.py: list links, manager, new object and pointer all found);
  NOT run against 4U yet. The user records one new trace (Anleitung.txt, new section).
- Reading the result: a vtable that appears with 6/52 and goes with 6/50 names the rope's class (read its draw
  function next); nothing new at all = the line is drawn by code without an object (then: breakpoints, not polling).
- Not done this round (too large to finish safely, nothing built): Delex phases 5..8, phase-2 checks, ship tilt /
  cannons / walls 10 / 11 / 12 / 21 / 22. Survey for the maps (C, tools/quest4u.py fields +0xC0 / +0xC4 over
  quest00 / 01.arc): Tower Summit = 4U stage 7, 10 quests, of the ported monsters only 10723 (Pink Rathian's) and
  10724 (Azure Rathalos'), both already listed as "no map"; Everwood = 4U stage 13, 13 fixed quests (714, 906,
  1001, 1010, 1015, 1021 White Monoblos, 1024, 1250, 1251, 1350, 1450, 1550, 1650) + the expedition files 45000..;
  the earlier analysis file everwood-4u-analysis.md is not on this machine.

## Test 7 follow-up on upstream 5.0.0 (0.2.13, 2026-12-12 evening, built, NOT played)
- The package now builds on upstream 5.0.0 (worktree MH4U-final1-500); items moved to 3134..3149 (upstream took the
  old numbers), core 5.1.0.
- Rope, em092_rope.c (the aborted helper's half-done state finished by hand; what each line rests on is in the file's
  head comment): the phases count by the hunter's own step, not by frames (C for the cause: a 60-fps patch ran the
  frame counts twice as fast); the pull ends at 4U's clamp and goes straight into the climb; the climb runs at the
  stern edge's height (before: under the deck, unseen); every placement writes the wall sweep's start too (GU sweeps from
  +0x1000 to the position; without it the sweep to the stern hit the hull and the hunter stayed where he sank, C:
  the file's "Old position" note).
  All G until played: whether the three look right in game.
- The rope LINE (the thin line to the stern) is still missing. Search so far, so the next one can skip it: the pull /
  climb actions 6/48..6/52 (4U 0xb214f4, 0xb15e28) start no effect and no model (C: read whole); MEF ids 5 / 6 / 53
  seen in the old trace are generic dust (C, earlier notes). Not found in 4U: who draws the line (S: a stage object
  or a hunter-side line primitive, not an effect file). Next step: extend the Citra tracer (New Project\Rope Trace)
  to log draw-side calls during 0x266, then one new trace by the user. Nothing built, nothing invented.
- The trace file rope_trace_20261212_111211.txt and log 13-44-54 named in the handover were not on the machine
  (only rope_trace_20261212_094025.txt in the old session's scratch folder).

## Test 6 (final1, user, 2026-12-12 13-24-20 log; 0.2.11, quest 10676, area 1 only) and its fix (0.2.12, NOT played)
- **Rope never started (C).** The sand flag works (log: floor word 2 1 -> 800 when the hunter jumped off at
  (-1034, 308, -370), first grounded sand frame at (-1493, 0, -509) = the first touch, the trigger ran there), but
  every check said "no rope: HP 0" while the hunter stood alive with full HP. Cause: H_HP read the float +0x1464,
  which is not HP: 0x27c9d8 returns "locked" while +0x1464 > 0 (or +0x1470 != 0) and GU's HP change 0x2f4930 then
  skips the change = a damage-lock timer, normally 0. GU's current HP is s16 +0x13d6 (C): 0x2f0c9c loads it, Guts
  writes 1 there, <= 0 goes to the faint path 0x2f0e4c; 0x2f4978 shows red HP +0x13da with +0x13d6 behind it. The
  user's HP cheats (Cheats\FB08F1D20FD1204F.txt "HP Max 150" / "HP Cap Max 150" / "HP Always Regen") write
  [[main+0x2126F48]+0x58] +0x13d6 / +0x13d8 / +0x13da = 150, never +0x1464: the cheat was not the cause, and with
  it on the new read sees 150 (alive, the right direction). Fix: s16 +0x13d6 <= 0 = 4U's faint case; the "no rope"
  and trigger lines log the HP read (+ ground, kind, action).
- Other trigger fields re-checked (C): ground y +0x10f0 = the ground query's result stored by 0x2e85b4; air
  +0x2505 == 2 tested by 0x2e85c8 and 0x2f0e98; local hunter 0x276278 = players +0x1c[own index 0x3f8398]; floor
  word 2 +0x1068 proven by the test-6 log (1 deck / 0x800 sand). On a monster: Dalamadur's hook (weak, S).
- The hunter then walked over the sand to x -19451 (stays there: the map's edge, G) because nothing sank him; with
  the rope he starts sinking at the first touch.
- Other log points: no area 2 in this run. Ship: ram action 19 at frame ~1815 (status 6 -> 7 -> 2), roll to 9776
  mdeg (~10 deg), held 1187 frames, then 4U's return action 23 (status 4 -> 6 -> 7 -> 2), roll back through -4031
  to 33 mdeg in 129 frames (C: the ship comes back level). Ballistas: drawn roll and KowareObj field agree on every
  line, ballista 0 rises 250 -> 298 at 10 deg = 250 + sin r x 280 (our formula); whether that sits on the planks
  is visual only (ask the user / a screenshot). Ryujinx errors only the usual AudioRenderer unmap lines; one cheat
  ("Game Speed x2 (Hold L) SlowMo") failed to compile (Ryujinx, not ours).

## Test 5 (final1, user, 2026-12-12; logs 12-20-56 = 0.2.9 full fight, 12-34-08 = 0.2.10 abandoned after 30 s; quest 10676) and its fixes (0.2.11, NOT played)
User: area 2 broken, falling off the ship = still walking on the dunes (no sink, no rope), the ballistas crooked at a
ram (screenshot: deck heavily rolled, starboard ballista near the mast flat / through the planks; the ship stays tilted).
- **Area 2 (C for 4U, S that it is the idle).** Log: after the move (00:10:54..58, route end / transfer / hunter moved
  all fine) Dah'ren stays in 0/7 at (-11500, 1, -23) for 50 s, only the gong-2 reaction 10/140 in between. Cause: the
  think's state bytes. 4U ops 5a / 5b (0x9527c0 / 0x9527fc) use W+0xb15 + index, GU's (0x84430 / 0x84450) this+0x7305 +
  index; the getter / setter pair 4U 0x944dbc / 0x944d98 = GU 0xb17d8 / 0xb17f4 -> 4U W+0xb15 / +0xb16 = GU +0x7305 /
  +0x7306 (C). 4U slot 55 (0x8338d4) calls its base 0x92b4ec, which sets both to 0 (C); GU's base 0xca1d4 (-> 0xa4b10)
  does not. Area 1's timeline (cmd g0 s1) leaves state 0x7b; area 2's (g0 s2: `5b 00 00`, cases 0..7, 0x14..0x16)
  has no 0x7b -> its else `00 00 ff` = GU 0/7 forever. Fix: em092_slot261 zeroes +0x7305 / +0x7306 after the base,
  with a log line; dah_log_action logs area + both state bytes. Also mapped: slot 40's arrow choice now reads +0x7305
  (was a private copy, always 0: the climb arrows can now appear as in 4U, told to the user) and 13.7 writes 20 there.
  Other area-2 differences seen (no fix this round): area 2's sand group word 2 = 0x2000 (m06a02d-a-g00) is unread
  (no 4U reader traced, G: a second sand flag); deck walls / ballistas are area-1 only in 4U too (C).
- **Rope (S cause, C/S fix).** The trigger asked for GU action kind 1 (+0x2506) and a ground below 40; a hunter knocked
  off (damage action) or with the weapon drawn never matched, the log has only the two load lines. 4U 0xb214f4 ->
  0xb21658 (C): grounded (W+0x370 != 2, y - ground <= 30), not on a monster (P2+0x9a8), not in 6/48..52, W+0x478 & 0x800,
  any action group (group 8 = faint goes elsewhere). W+0x478 = the floor polygon's group word 2 (trace: 1 on the deck,
  0x800 on the sand). GU twin: ground query 0x18192c called by 0x2e85a0 with hit block hunter+0x1060; 0x1819b8 copies
  0x1815a4's unpack (+8 = word 2 via 0xc1c2fc(., 1)) into it -> hunter+0x1068 (C/S: chain read, not seen at runtime).
  m33 a01 -a-g00 / -shell keep word 2 = 0x800 (C); no GU floor has 0x800 in word 2 (scan, C). Now: area 1, word 2 &
  0x800, air != 2, y - ground <= 30, HP > 0, not on Dalamadur's monster test, port guard 3 / 20 s. Logs: each change
  of the floor word under the hunter (40 lines), the reason when it does not start. Not ported: 4U's model sink offset
  (h+0xd14, no GU twin found) -> the visible sinking may be missing (open).
- **Ballistas (S).** Ship model and st004 shell both get their angles through GU's euler 0x8a7dc4 (order u16 +0x38;
  0 = x, y, then z in world, row x = (cy cz, cy sz, -sy)). GU's KowareObj move 0x512eb0 writes the model angles from
  obj +0x1030 / +0x1038 only in some of its states, so the field the ballistas copied need not be the drawn roll (S,
  the screenshot). Now the roll is read from the ship model's drawn world matrix (+0xb0, atan2(row x .y, row x .x)),
  the field is the fallback; both logged per 2-degree step with ballista 0's position. 4U 0x33b044 (read): position
  from +0xc80.. then, in stage 6 phase 1, x = cos r * L, y = base + sin r * L with r = the ship's +0xce0 (object of
  0x6c4064(stage, 2)) and its own +0xc80 / +0xc84 (L, base); angles (sp+64, own yaw, r) through 0x6d4708 (order
  +0x38) = the roll goes into z, as ours. Not settled (G): the pivot (4U
  ship KowareObj mBasePos (0,0,0) vs our base y), the shell's order value; the next log's two rolls decide.
  "Ship stays tilted": the 4U holds (19 / 20 = 1200 frames, 17 / 18 / 21 / 22 return at their end, C) are already
  ported (ship_level); a log line per ship status / action change with the frame count now shows the real hold.
- Not solvable without the user: a 4U runtime trace of area 2 (which states g0 s2 walks) would confirm the reset is
  all that area 2 needs; the sinking offset needs 4U footage or a trace of h+0xd14.

## Deck walls, ballistas, target slots, time-out (0.2.7, 2026-12-10 night, built, NOT played)
Full notes in module/em092_ship.c (walls, ballistas, time-out) and module/em092_area.c (target slots).
- **Deck walls per tilt (BUILT, C both sides):** 4U 0x1d0624 (from the mType-2 KowareObj update 0x1cc350: every frame
  at 0x1ce19c unless status +0xb1 == 5, and at 0x1ccde0 / 0x1cd9ec) switches ids {10, 11, 12, 21, 22} (0xe0ea50 + 420)
  through 0x6c675c(stage, area +0xa8, id, on) -> 0x177c5c. GU's twins: 0x4ffdc4(stage *0x18977a0, area, id, on) ->
  0xc46cfc(collision manager, object, id, on); GU's own KowareObjs use them (init 0x51346c / 0x513484, ids 50..52).
  The earlier "no GU twin" was wrong: the signature scan missed it, GU's own caller list found it. GU's KowareObj
  update 0x513260 (= 4U 0x1cc350) has no mType-2 case, and GU's collision setup enables every part (0xc1b424; query
  0xc1d694 skips enable 0), so all five wall sets were on at once. dah_ship_stage (from dah_gong_tick, every machine,
  every frame) now does 4U's per-frame call. Why the hunter got off the ship with all five on: still unknown (G: over
  a low wall of another tilt); ask the user where. Log: `deck walls: kobj .. area 1 action N status S -> wall part M
  on, the other four off`.
- **Ballistas ride the roll (BUILT, C for 4U, C/S for GU):** 4U type 0 (0x33b044, area 1, local hunter's area 1):
  x = cos r * base x, y = base y + sin r * base x, z = base z, angle z = r; the turret (+0xca8) the same r. GU: the
  st004 shells (vtable 0x1764e10) in the stage gimmick manager +0x318 (spawn order, 0x5027f0); its move 0x493968
  builds rotation from +0xfe8..+0xff0 and matrices from +0x40 every frame, nothing rewrites +0x40 / +0xff0 after setup
  0x493f00, the turret +0x15ac is attached to the shell (S). Here per frame: +0x40 / +0x44 and +0xff0 as 4U, base from
  the first sight per quest run; only area-1 shells, only while the local hunter is in area 1. S: a frame late if
  the tick runs after the shell's move. VISIBLE: the ballistas tilt with the deck. Not checked: the hunter's place
  while working a ballista on a tilted deck. Cannons: 4U kind-4 cannons have no gimmick of their own (part of the ship
  model, S); GU st008 is not spawned on m33 (kind 6 -> 11 for the gong). Log: `deck ballista N: shell .. area 1 at
  (x, y, z) rides the ship roll`.
- **Target slots after the area change (BUILT, C):** 4U 0x918a30 calls 0x93aab4(this, 0, slot fields) for slots 0 / 1
  after the move = the slot worked out again by its kind in the new area. GU 0xc4ba8 = 0x93aab4 (same shape; its
  callers 0xc6ce8 / 0xc6e14 pass rec+464+16i, +560+i, +562+i, +564+i, +566+i, +568+4i, +576+2i); GU's transfer
  0xb5d6c does not call it. route_end now calls it for both slots after 0xb5d6c. Our target `01 00 05 08 00` (kind 5
  sub 8) resolves by the monster's area (0xc5724) -> area 2's own point 0. Log: `target slot i (kind K sub S) worked
  out again in area 2: (old) -> (new)`.
- **Time-out with the repel flag (TRACED, nothing to change, C):** 4U state 2 of 0x6bb458: countdown +0x803c <= 0 ->
  +0xad2a != 0 or +0xdd30 != 0 -> 0x6aba40 (complete: +0xad25 = 4, +0xad24 = 3, 0x6b47e0) else 0x6a63d8(q, 1, t)
  (failed by time). GU 0x3a0280 -> 0x3a0700: +0x52 != 0 or record +0x10c bit 0x20 or +0x59 -> 0x3a072c (complete,
  0x3a24ac) else 0x3a0830 -> 0x3a038c(q, t, 1). Same outcome for the repel flag. Open: 4U +0xdd30 (no reader traced),
  whether the Kushala templates set GU's bit 0x20 (the log line shows it). Log: `quest time-out: repel flag quest+0x52
  X ... -> GU 0x3a0700 takes the complete / failed-by-time path`.
- **Rope pull-back from the sand: NOT FOUND (second try).** 0x2b16ac(sGame, area, variant)'s callers: 0x6a1de4 (area
  0, cart / faint with 0xaf7ef8(., 2)), 0xb55b1c (faint actions via 0xb127d0), 0xb5fb14 (area 0, per-weapon action
  tables: S farcaster / return), 0x6aed18 (area 1), 0x6a3394 (area 3), 0xb32f18 (area 6), 0x6c6d24 (area 2, Dah'ren).
  0xb3d390's only other caller 0xaf7ef8. Peeked 0xb92e74, 0xb989e0, 0xb9eaac, 0xba3484, 0x5edfa0, 0x5f22fc, 0xc775d8:
  nothing fall / sand related. Side finding (C): 4U 0x6c2b94 (used by 0x2b3304 when sGame+0xcc0 bit 4, the camp
  return / cart placement) has a fixed point + yaw 0xc000 for stage 6 area 2. A 4U video is the next step.
- **Rope pull-back: third search (2026-12-11, with the user's video description: falls off -> sinks ~2 s -> appears
  behind the ship, other camera -> hangs on a rope, pulls hand over hand -> appears in the cabin). Trigger NOT FOUND
  (time box 1.5 h); nothing built (no 4U trace = no GU build).** New, checked:
  - Files (C): no rope model / motion / camera of its own anywhere in 4U's RomFS (all 87k arc entry names searched:
    rope / nawa / tuna / wire). m06a01d has only the texture m06a01d_nawa (part of the ship model, S). Events
    e0601 (hunter + npc001 + camera + scheduler) / e0602 (camera only) are story events picked at quest start by the
    event manager 0x19d208 (called from quest init 0x6aa304; table 0xfb5f40 -> rows 0xf01e44, e0601 = row 46): S, not
    the rope. quest_cam (core_quest, 13 cameras, handle sQuest+0xdc8c) is played by hunter handlers 0xb5cea4 (id 8),
    0xb5ee10 / 0xb5efb8 (11), 0xb5f424 / 0xb5f594 (12) through 0xc037bc: not traced which is which.
  - Hunter motions (C): banks player\mot\co\co_0/1/2/4 + lco_0..3 (bank table 0xef50e0, lco_0..3 always loaded by
    0x2ca0c8, "p" variants on a condition). GU keeps co_0/1/2/6 only; 4U indices GU lacks: many in every bank, no
    single "rope" candidate (needs the action first).
  - m06a01d area info (C): two exits to area 0 at the stern (x -110 / 110, y 250, z 1870, r 120, h 400 = the cabin
    doors) + one sphere record (600, 2000, -500, 920; reader unknown). The sand plane (-a-g00) and the deck (-g00-s00)
    both carry 0x2000000 (C).
  - Hunter ground state (C): 0xb3b124 sets hunter work +0x7f4 / +0x7fc from the KowareObj he stands on (+0x473 ->
    0x6c5564 status, 0x6c5090 "moving") or from the area object list (+0x475 -> 0x6c62a0); values 4 / 5 = damage
    ground (0xb55880, hit 36), 6 / 7 = deck tilt. Nothing for "on the sand" found there.
  - Stage-6 compares (43 sites, list in scratch): read now 0xb930d8 (stages 6 / 14 / 21 group, cart / Felyne side),
    0xb98a80, 0xc76c98 / 0xc979a8 / 0xc97fa4 (some class's +0x130 kinds), 0xd00ad4 (stage 6 area 2 -> 2), 0x6c5698
    (camp-exit flag), 0x6bcab0 (per-stage value): none is a sink / rope path. Not read: 0x1d07d8, 0x1d4ce0,
    0x2fc3b8, 0x2fc82c, 0x3279xx..0x33cc1c (gimmicks), 0x5a66a8, 0x72bf9c, 0x732e68, 0x732f14, 0x7456c8.
  - 0xb5fb14 (hunter vtable slot, ptrs 0xe6bd64 / 0xe6ee4c..): 110-case command switch; case 25 = sGame+0xcc0 |= 3 +
    0x2b16ac(sGame, 0, 0) (to the camp): who sends command 25 is not traced (G: a candidate for the rope's end).
  Next: who sends 0xb5fb14 command 25; the unread compare sites; hunter set-action 0xb1c6f0 group 9 / 10 / 11 entries
  (0xb1c6f0(p, group, index, flags), 71 direct callers) reached only on stage 6.
- **Rope pull-back: fourth search (2026-12-11, time box 1.5 h). Trigger NOT FOUND; nothing built.** Closed leads:
  - Command 25 (C): 0xb5fb14 is uPlayer vtable slot +0x90 (vtable 0xe6bcd4). The event manager (0x19fa68 / 0x1a0474)
    sends each event actor the event's byte +0x1c = byte 1 of the event record (table 0xfb5f40, 12-byte records:
    u8, u8 command, u16 event id, ptr sub-list, ptr file row). Command 25 = record 0xfb6060 = demo d0602 (hunter
    pl000_00..03 + em046), queued at quest start by 0x1a0740 when a quest monster is em 46 (first sight, seen-flag
    0x1a01b8) and by 0x19db60 for one quest id. So case 25 = the hunter's start place for Dah'ren's intro demo
    (camp, area 0), NOT the rope. Command 24 = d0601.
  - Stage-6 sites (C): 0x1d07d8 tests a byte +0x4d (not the stage); 0x1d4ce0 = uMhNpcQCap (the captain NPC, vtable
    0xe5c630) following the ship in area 1; 0x2fc3b8 / 0x2fc82c = distance checks in 0x2fb3dc; 0x5a66a8 = stage group
    6 / 14 / 21 (system side); 0x72bf9c / 0x7456c8 = a monster field +0x1c8 == 6; 0x732e68 / 0x732f14 = rank
    0x69ae70 >= 6. None is a sink / rope path. Gimmick range 0x3279xx..0x33cc1c still not read.
  - Quest cameras (C): hunter action group byte +0x371 / index +0x372 (group table 0xb670e0, 14 groups). Group 8
    (0xb669d4) idx 0..2 = faint (0xb5cea4, camera 8, faint count +0x262); group 9 (0xb6a5f8, 10 actions) idx 0
    0xb5ee10 (camera 11) / idx 1 0xb5efb8 / idx 4, 5 (camera 12) = faint -> cart chain, entered from 0xb6bc50 only
    when the stage is NOT 6 / 14 / 21 (there the faint plays knock-down 0xb402f0). Camera 10 = quest-end poses
    (0x25a398 from 0x6aa0ec); ids 4 / 5 / 6 / 7 / 18 / 19 from monster code (death / capture). No rope camera.
  - Sand floor (C): m06a01d-a-g00 has one part (id 0) and one group, attribute word equal to every floor group of
    m06 areas 0 / 1 / 2 and the deck; the per-area floor-object lookup 0x6c62a0 only takes part ids >= 20, so no
    floor-attribute route. Hunter ground-state switch 0xb188d0 (kinds 0..7): no sink kind.
  - Hunter action setters outside hunter code (0xb1c6f0 / 0xb23c98 / 0xb1d7b4): only weapon code 0xc9....0xcc....
    and 0x9a2a3c (group 2 reaction); none from stage, gimmick or Dah'ren code.
  Next (G): the drop from Dah'ren's back (hunter on-monster flag +0x9a8, 80 readers; area-2 riding 0xb6c6b8) or the
  gimmick range; a 4U video frame of the sink / rope (motion, camera) would narrow it most.
- **Rope pull-back: fifth search (2026-12-12, with 3 screenshots from 4U footage, time box 1.5 h). Trigger NOT
  FOUND; nothing built.** Screenshots (S): camera under the sand = the normal follow camera with the hunter below
  y 0 (no special camera); then the hunter lies flat behind the stern on a thin line to the stern centre, then hangs
  upright and climbs to the lit cabin door = the stern exits to area 0 (x +-110, y 250, z 1870), so the end is
  most likely the normal area exit (G). Closed leads (C):
  - Ship getter: stage object list 0x6c4064(mgr, kind) (list +0x3f4, kind byte +0x4e, model +0x30, ship = kind 2,
    yaw at ship +0xce0). Kind-2 callers: only 0x1d4cfc (captain NPC) and uStageGimmick 0x33b1b0 / 0x33bbc0. The
    only code reading ship +0xce0 is these three; no hunter code reads the ship's yaw.
  - Gimmick range = uStageGimmick (DTI 0x10bc938, size 0xce8, vtable 0xe60250, update 0x33c4e0 switches kind
    byte +0xc79): kind 0 0x33b044 (follows the ship, child +0xca8, effect 46), kind 1 0x33b968 (ship-bound
    rotating part, 7-state timer), kind 2 0x33c7c8 (effects + sound), kind 3 0x33bdf8 (plays KowareObj actions,
    0x6c4064(24)). None touches a hunter: not the rope.
  - 0x3278f0 (stage 6 areas 1 / 2, stage 19 area 3): two effects (group 1, id 169) on hunter joints 16 / 19, off
    while hunter motion (+0x244) is 0x267 or 0x0f. These are likely the two thin orange vertical lines in the
    screenshots (G): a stage effect that is always on, not part of the rope.
  - Hunter motion ids = bank << 8 | index (bank = table 0xef50e0 slot; 0x5xx = the weapon bank). co_4 (bank 4,
    GU lacks it) is used only by action group 12 (0xb21380, 8 actions 0xb350d8..0xb35b5c -> 0x6aa0dc) = quest-end
    poses, not the rope.
  - m06a01d collision: sand -a-g00 is a flat plane at y 0 (+-20000); the ship has its own -a-g00-s00 / -a-w00-s00;
    -a-cam is a plane at y 0. The texture m06a01d_nawa is in 8 models (c01..c08, s00) = the ship's rigging, no
    rope of its own. No DTI class with rope / line / fishing in its name except generic particle generators
    (cParticleGeneratorPolyline / Texline): the drawn line is probably an effect or prim line (G).
  - Hunter stage reads 0xb00000..0xb80000 (32 sites): stage 19 area 0 checks (many), 6/14/21 faint, 17/18, 20;
    0xb2185c (landing) only skips the high-fall landing on stage 6. Negative y literals in hunter code: no
    sink / kill height found (0xb5ff10..0xb62dd4 are fixed place tables).
  Next (G): hunter code that tests "on the ground but not on a KowareObj" in stage 6 area 1 (readers of hunter
  +0x473 / +0x475, ~60 sites), or effects with a polyline between the stern and a hunter joint (the rope line).
- **Rope pull-back: sixth search (2026-12-12, all readers of +0x473 / +0x475, time box 2 h). Trigger NOT FOUND;
  nothing built.** The fields sit in the ground record at [character +0xe30] +0x46c..+0x490 (shared by hunters
  and monsters; +0x9 = area, +0x473 = KowareObj id stood on, +0x475 = floor part id, +0x468 = ground y; a second
  record at +0x49c.., +0x4a3 used when 0xd05d2c is true). Found 74 direct sites (`#0x473]` / `#0x475]`) plus 8
  via base +1136 then `[rX, #3]`. Every one (C):
  - Writers: only clears 0xb8cf30 / 0xbc13c8 / 0xd2f750 (other classes' inits, same layout); the hunter's record
    is filled by whole-record copies in the collision code (not a per-field store). No stage / Dah'ren writer.
  - Net sync (0x660e88 packets kinds 6 / 22 via 0x6633d4 / 0x663474 / 0x662274 / 0x661ce0): 0x69ea34, 0x6a1f60
    (after the cart), 0x6bc954, 0x6bc9dc, 0xb2817c (4), 0xb32748 (4), 0xb43acc (9), 0xb5bb64 (3), 0xb5df7c;
    record copies 0xc5904c, 0xc5d3e4, 0x97bf0c, 0x37f430 (cat / camera follow copy).
  - Ground state: 0xb3b124 and its twin 0xb6c140 (+0x7f4 / +0x7f5 / +0x7fc / +0x7f1, as in search 3); 0xb1b7d0
    (0x6c5e88 -> +0x7fd); 0xb36c4c (floor part >= 20 -> 0x6c62a0 value, a speed / slope factor).
  - 0xb46cec = "on a KowareObj, not on a monster, action group 0, y <= ground y": only from the tutorial / scripted
    quest machines 0x6aed18 (quest ids 11..24, 100..102, 1250 / 1251) and 0x6a3394. 0xaf82c0 (floor part in the
    stage list +0x74c, from 0xb8b9f8): a ground-kind test, no action.
  - KowareObj update 0x1cc350 (mType 2, the ship): 0x1cd184 / 0x1cd204 / 0x1cd2dc = local hunter on this object ->
    camera shake 0xc04714 only.
  - Stage 19 area 3 KowareObj 1 (not stage 6): 0x3e0350, 0x3dea7c, 0x3e2f20, 0x6a4c2c, 0x6b70cc, 0xb3e54c,
    0xb4f6b0, 0xc544d0.
  - Monster AI target checks (hunter floor part vs own +0x5f5 / emd +0x27a / 0x27c): 0x715aac, 0x77586c, 0x7d3a74,
    0x7d3c44, 0x8d5dc4, 0x8e0804, 0x8e48f0, 0x8eadc0, 0x8ec43c, 0x8ed2c8, 0x8ed5d4, 0x91e594, 0x9463d0,
    0x947d44, 0x978c04, 0x98897c, 0x98c528. 0xbc3224 = another class's 8-byte list (+0x475 / +0x47d / +0x485).
  None has a "not on the ship while it moves" state, a ~60-frame timer, a forced drag / lie / climb action, a line
  effect or a behind-the-stern position update. The rope is not reached through the ground record. Left (G): the
  hunter's below-sand handling (y < 0 on the -a-g00 plane with 0x2000000) inside the collision / move code, or
  the KowareObj "carry" list the ship keeps of riders; a real 4U trace (breakpoint on hunter +0x244 motion changes
  while sinking, in an emulator with a debugger) would end the search fastest.
- **Rope: runtime trace tool (2026-12-12, not run yet).** `New Project\Rope Trace\` (rope_trace.py, Start-Rope-Trace.bat,
  Anleitung.txt; outside the repo): polls 4U in the user's Citra through its UDP RPC (read only) and logs every change
  of the local hunter's motion (h+0x244), action group / index (W+0x371 / +0x372), W+0x370, ground record
  (+0x468..+0x490), P2 [h+0xa29c] +0x7f0..+0x7fd / +0x9a8, sGame area / next area / +0xcc0 / +0x2f7c, quest id and
  quest_cam words, position (100 ms or on jumps), plus a 3 s every-poll snapshot and 25 s of raw word diffs after the
  hunter's y drops below the sand. Pointer chain (C): sGame *0xfb6b7c, players *0xfb83e8 (+0xa98 slots, +0xaa8
  count), local = 0xd04fbc's rule (sGame+0x2b / +0x2f vs W+0x30 / +0x33), W = [h+0xe30] (y = W+0x14, 0xb46cec),
  motion = vtable +0x84 = 0xb08c5c (h+0x244); sQuest *0xfbeffc (S, 0xb5b2a0 -> 0x6bc954), quest id +0xad50 (S,
  0x6aed18). The log names the rope's motion / action ids; read them in 4U code next.
- **Rope: seventh search (runtime trace, 2026-12-12). FOUND (C); NOT BUILT: GU lacks the four rope motions.** Trace
  `rope_trace_20261212_111211.txt` (user, Citra, 4U v1.1, stage 6 quest 0xeb2e, 4 drops; drop 2 was a 70 ms graze on
  the ship's edge that 4U cancelled itself). Drops 1 / 3 / 4 run the same sequence, to the frame (C, trace):
  1. Off the ship (jump / knock-down: group 2 idx 0, motion 0x00e / 0x00f, W+0x370 = 2), landing on the sand: ground
     record W+0x473 / +0x475 1 -> 0 and W+0x478 0x1 -> 0x800 (= "on the sand"), then action **6/48**, motion
     **0x106** (co_1 idx 6), 1.68 s; the hunter keeps sliding on y 0 (sinks visually, see below).
  2. **6/52**, motion **0x264** (co_2 idx 100), 3.19 s: placed at once at (-152, -242, 2548) in area-1 space =
     behind the stern (lies on the sand on the rope; the polled y alternates -242 / 0 = the action's placement vs
     the ground snap).
  3. **6/51**, motion **0x266** (co_2 idx 102), 3.40 s: z 2548 -> 2070 at about 140 units/s, x fixed (pulled in).
  4. **6/50**, motion **0x267** (co_2 idx 103): placed on the stern ledge (-152, 86.1, 2000.6), W+0x475 back to 1,
     gflags 0x1; 2.0 s later nextArea 0 + areaFlags 1 + areaWait 1 (the normal area exit), 0.14 s later group 0 /
     motion 0x001, then 0x042 (co_0 idx 66, the exit walk), 0.86 s after the exit area = 0 at (0, 4, 150) = camp.
  quest_cam words never changed (no quest camera). Total sand -> camp: about 11.1 s.
  4U places (all C unless marked), found trace field -> code: W+0x371 = 6 -> group table 0xb670e0 entry 6 = thunk
  0xb67140 -> group-6 handler 0xb10edc, its 117-case switch on W+0x372 (table 0xb10f5c): 48 -> 0xb4dff0, 52 ->
  0xb4e340, 51 -> 0xb4e13c, 50 -> 0xb4e550. Trigger: all setters of 6/48 (scan of every call to 0xb1c6f0 / 0xb23c98 /
  0xb1d7b4 with r1 / r2 immediates, 783 sites) = only 0xb216e8 in the hunter's ground snap **0xb214f4** (called from
  0xb14fb8 / 0xb6c788): grounded (y - ground y <= 30), not in the air (W+0x370 != 2), not on a monster (P2+0x9a8),
  not already in 6/48..52, ground flags W+0x478 bit 0x800 -> W+0x376 = 1, 0xb1c6f0(p, 6, 48, 0), W+0x6fa = 0. HP
  (W+0x34c) <= 0 on the local hunter: quest over (0x6b4014(sQuest, 0)) -> HP 1 and sink, else 0xb23098 = the normal
  faint (S). No stage test: the sand's ground flag alone starts it. Where bit 0x800 comes from (the collision
  attribute unpack 0x2b95a4 stores bit 11 of the attribute word as a byte; the word +0x478 itself not traced): G.
  - 6/48 0xb4dff0: step 0 motion 0x106 (0xb0c700), P2+0xec |= 0x20000, yaw W+0x24 = P2+0xb0 = 0x8000, P2+0x38 =
    120.0, 0xb3a624(p, 1); step 1: model sink h+0xd14 -= 2 x speed per frame down to -250, z += 5 x speed (drift
    toward the stern); 0xb0709c(p, P2+0x38) true -> 0xb23c98(p, 6, 52, 0x2000).
  - 6/52 0xb4e340: motion 0x264, P2+0xec |= 0x20000, yaw = table 0xf31d64[W+0x33] (0x8000, 0x8000, 0x7000, 0x9000 per
    hunter slot), vt+0xc8(p, 0), W+0x39c = 1.3, rope offset P2+0x18 / +0x1c = 0, **P2+0x20 = -500**, h+0xd14 = 0,
    placement 0xb15e28, W+0x6e8 = position; camera request 0xc049f4(*0x105729c, p, 4) (local hunter only: camera
    angles, cases 4 / 5 / 6 here, 7 in 6/50, S); motion end 0xb08fdc -> 6/51.
  - Placement **0xb15e28** = the "ship follow": area 1's space rides with the ship, so it is a fixed point: base point
    per hunter slot (0xb34f78 = W+0x33): slots 0 / 2 (-152, -242, 2048), slots 1 / 3 (181, -242, 2051) + rotY(W+0x24)
    of (P2+0x18, +0x1c, +0x20) (0xaad5b0). Matches the trace's (-152, -242, 2548) exactly.
  - 6/51 0xb4e13c: motion 0x266, action link 0xb6b01c(p, 0xf306d6, 60) (record {6, 50, 12, 0x8000}: the way on to 6/50,
    S), same yaw / P2+0xec / vt+0xc8, W+0x39c = 1.0, 0xbe28e8(sQuest+0xe220, 21 / 37 / 38, 1) (G: quest checks);
    step 1: P2+0x20 += 2 x speed per frame, at > 30 clamp + motion 0x265 (co_2 idx 101; not seen in the trace),
    placement 0xb15e28 each frame.
  - 6/50 0xb4e550: motion 0x267, P2+0xb0 = yaw, position += rotY((0, 180, 60)), y = ground query 0x2ba360 (the stern
    ledge), W+0x6e8 = position, camera case 7; motion end -> W+5 = 2, 0xb1d7b4(p, 0, 6, 0, 0.0) (-> 0xb402f0, back
    to neutral, S). The area change itself is GU-like: the hunter walks into the stern exit to area 0 (m06a01d exits
    x +-110, z 1870, r 120) and 4U's normal exit runs (S: the trace shows nextArea 0 / flags 1 while 0x267 still
    plays, no code in 6/50 writes sGame+0xc94).
  - Rope line (G): no line / effect call in the four actions. The motions carry hunter-effect events (group 2):
    co_2 idx 100 MEF ids 6 / 5 at frame 1 and 53 (0x35) at frame 228; idx 101 / 102 id 53. The rope is probably one
    of these motion effects (S); 4U's sound list has pl_rope_kisimi (rope creak, pl_base_0.arc). The stage effect
    0x3278f0 (group 1 id 169 on joints 16 / 19) is OFF on the sand and during 0x267: not the rope (C).
  GU side (C unless marked): GU player\quest\com.arc co_1 idx 6 has 4U's frame count (123; neighbours 53 / 93 equal
  too, S: same motion); **co_2 idx 100..103 are EMPTY in GU** (220 slots, 100..103 = 0). No other GU co_0/1/2/6 entry
  matches them (frame counts 299 / 247 / 73 / 155 only by chance, track data differs). So GU cannot show the
  lying drag, the pull or the climb with its own motions. Not built (rule: no invented look). Ways (user decides):
  (a) add 4U's four motions into GU's empty co_2 slots 100..103 (tools/lmt.py splice; means shipping a changed
  player\quest\com.arc, a GU base file every hunter uses: no repo step does that yet) and run the four steps from
  the module on the Great Desert only (trigger = GU twin of 0xb214f4's test: grounded in area 1 on the sand plane,
  not on the ship; placement = 0xb15e28's points; exit = GU's own area exit at the stern); (b) a GU stand-in look
  (would be invented: only with the user's yes). Next GU work either way: GU's twin of 0xb214f4 (hunter ground
  snap) and how the module can hold a hunter in a module-driven action (GU player action switch 0x2cbfcc).
  How found: the trace's W+0x371 / +0x372 / h+0x244 changes -> group table -> switch table -> the four action
  functions; the setter scan for (6, 48) -> 0xb214f4; the trace's jump position (-152, -242, 2548) -> the float
  literals of 0xb15e28; h+0x244 bank / index -> bank table 0xef50e0 -> co_1 / co_2 in 4U pl_base_0.arc vs GU
  player\quest\com.arc. Scripts: scratchpad rope5\ (seq.py, setters.py, elf.py; outside the repo).
- **Rope: built (2026-12-12, Dah'ren 0.2.9, user's choice "4U motions"; NOT played).** module/em092_rope.c (header has
  every address), tools/rope_em092.py (step `rope`), hook dah_rope_act (core module/build.py).
  - Motions in, without changing GU's com.arc (C for the GU facts): GU's hunter banks are model+0xf04 + 4 x slot
    (0x957400), slots 0/1/2/6 = co_0/1/2/6 (file IDs 990 + slot, 0x29a498), motion ID = slot x 1000 + index (0x281998;
    every co_1 ID GU sets is a filled co_1 slot). Skeleton: 4U and GU hunter bones match (every co_0..2 pair with equal
    frames has the same bone set; the rope motions use bones 0..19 without 13 + root, all in GU). The step writes 4U co_2
    100..103 into romfs mhgu_de/em092_rope.lmt (Dah'ren's assets package; group-2 effect events emptied to GU's
    {0, frames} form); at run time the module loads it by path (sResource vt[0x30], rMotionList DTI 0x2125210; its load
    0xb49e78 relocates in place, data at +0x64) and points the hunter's loaded co_2 slots 100..103 (empty in GU) at it,
    only on the Great Desert, our list kept for good. Other players: every machine with the mod fills its own bank.
  - Action: GU kind-1 action 386 (free: 0x2cbfcc's default) started with 0x2831e0(pl, 1, 386, 0) (GU's own change and
    net message); the hook at 0x2cbfcc runs the phases on the step byte +5: sink (GU 1006 = 4U 0x106, yaw 0x8000, timer
    120, z drift 5 x speed), lie (2100, slot base point + rotY(slot yaw) (0, 0, -500)), pull (2102, +2 x speed to 30,
    then 2101), climb (2103, +rotY((0, 180, 60)), GU's exit request to area 0 after 60 frames, at its end back to
    neutral 0x2b6e94). Speed 2.33 per frame (S: the trace's pull and sink times at 30 fps).
  - Trigger (S, GU twin of 0xb214f4): local hunter, area 1, kind 1, HP +0x1464 > 0, ground +0x10f0 < 40 and
    y - ground <= 30 (our sand plane has the deck's attribute word: no twin of 4U's bit 0x800). Port-only guard: at
    most 3 starts per 20 s.
  - C / S / G: 4U sequence, placement, motions C (trace + code); GU motion banks, action switch, load C; sink twin 1006 S;
    trigger S; speed S; exit timing S. Not ported (GU twins not traced): camera cases 4..7, the sink's model offset
    h+0xd14, vt+0xc8(p, 0) / P2+0xec 0x20000 (ground and hit off, S), MEF 6 / 5 / 53, pl_rope_kisimi (GU has the wave,
    no request found). Risk named in the test text: GU's ground function may set the hunter airborne at y -242 (its
    query looks up to y + 100 only) and end the rope (log: "rope: action left").
  - Checks: build, hookcheck, ci_compile, fncheck, check_repo --all, alloc, test_save, translate check, release check
    all clean; final1 rebuilt (3046 files, 41 data files).
- **Rope: camera, effects, creak (2026-12-12, Dah'ren 0.2.10, user: "Erst Kamera + Effekte"; NOT played).**
  - Camera (C unless marked). 4U 0xc049f4(cam, p, case), local hunter only, r4 = cam+0xe40: case 4 (6/52 entry
    0xb4e4ac): pitch +0xf8 = 0, yaw +0xfc = W+0x24 + 0x8000, flag +0x104; case 5 (6/52 step 1, every frame with
    0xb0a448(p, 2, 0, 116.0) = frame > 116, S on mode 2): same angles + look-at +0xe8 = rotY(yaw)(0, 150, 60) + joint 0
    (0xb054ac(p, 0)), flags +0x105 / +0x104; case 6 (frame-116 crossing) nothing; case 7 (6/50 entry) +0x106 = 1, no
    reader found in the camera code (G: no effect). 4U's update 0xc009ac: +0x104 -> target angles smoothed at speed 3
    (0xd0cc50), +0x105 -> the point replaces hunter + offsets + height; flags cleared only by the camera reset of an
    area change (0xbff28c / 0xc06a14, S). Found by: pairs.tsv 0xc049f4 -> GU 0x19f8c, then GU's camera update
    0x24e54 (from 0x22348): 4U +0xe40+0x48 / +0x4c = cam+0xe88 = GU +0x9e8 / +0x9ec (GU 0x228c4 writes them in 4U's
    cases 0 / 1 / 3 with 4U's values; GU has no cases 4..7), GU smooths them at 0x25308 with 0x1c3cc speed 3; the
    look-at is s6 / s2 / s4 (0x253e4..0x253f0), the eye s0 / s8 / s10 from it at 0x25434..0x2543c, cam+0x85c = its
    hunter. Built: core hook dah_rope_cam at 0x25434 (two vadd displaced): while on, the angles are written each
    frame (S: applied from the next frame) and s6 / s2 / s4 = the point. Off at an area change, leaving the map, or
    120 frames after the action (port guard).
  - Effects (C unless marked). 4U MEF list pl_qe (core_quest.arc, ids < 2000 = list 0, 0x390b40 S): 5 = cm007_002,
    6 = qe007_000, 53 = qe007_005 (slot mode 2, interval 26, rot 180, scale 1.2; reposted every 26 frames while
    active, 0x390bc4 S); all generic dust. Events: 100: 6 @ 20, 5 @ 54, 53 active 70..297; 101: 53 0..245; 102: 53
    0..71; 103 none. GU plays hunter motion effects from PSL files, not the LMT: co_k PSL = file ID 0x8d7 + k, DTI
    0x188a074 (0x29af34 -> 0x152960), sequencer 0x31d218 reads [res+0x64] table[idx] live (0x324aa8), loader
    0x324b48. Twins: the sink (4U 0x106 = GU co_1 6) has 4U 6 @ 2 / 5 @ 34 and GU 207 @ 1 / 206 @ 30 (C, asserted in
    the tool); 53 -> GU 208 (cm001_002 rot 180, GU co_1 30 where 4U co_1 30 has its 18 = qe007_005 rot 180, S). User
    rule: sand and dust from GU, so no 4U effect files. Built: tools/rope_em092.py writes em092_rope.psl (4 entries,
    kind 1, 1-frame posts at 4U's frames), em092_rope.c rope_effects() loads it by path and puts its entries into GU's
    co_2 PSL slots 100..103 (empty) at each rope start.
  - Creak (S / G). 4U snd_common group 0 entry 21 pl_rope_kisimi = request 34 (note 0x15); GU's snd_com_qst request
    34 is the same (group 0, note 0x15, entry 21 = the same wave, S). 4U's request of 34: NOT found (rope actions
    0xb4dff0..0xb4e750 call no sound function, the motions' sound groups are empty, no mov #34 before a call of
    0x2fff1c / 0x2faea8 / 0x2fce0c / 0x312xxx, 0xb15c94's 24 callers pass other ids). Built as G: se4u_play(pl, 34)
    (se4u.c, GU's own request at the hunter's joint 0) at the pull's start and at the pull end.
  - Trigger: 4U's bit is +0x478 & 0x800 of the hunter (0xb2165c); 4U's unpack 0x2b95a4 reads the group words through
    0xcd3a14(.., 0 / 1 / 3); the sand plane m06a01d-a-g00 has group words 0x2000000 / 0 / 0x800. GU's twin unpack
    0x1815a4 reads one word (+4) with another layout; which GU hunter field carries 0x800 was not found in the time
    box. The stand-in (ground < 40) stays.
  - Checks: build, hookcheck, ci_compile, fncheck, check_repo --all, alloc, test_save, translate check, release check
    clean; final1 rebuilt (3047 files, 41 data files + em092_rope.lmt / .psl).

## Area 2 (0.2.6 + great_desert 0.1.4, 2026-12-10 night, built, NOT played)
Test 4's "not round": at the end of the area-1 timeline he stood in 0/7 (log from 00:18:44) because GU runs 4U's
ops 03 / 06 as no-ops. Traced in 4U (C unless marked; full notes in module/em092_area.c and tools/build_em092_arc.py
area_moves):
- `03 01 02` (op 3 kind 1, 0x9361e4 -> 0x936264): destination W+0x202 = 2, next W+0x201 = 2 (0x947658).
- `06 ff 00` (0x9411a8): the route whose head is the next area (0x916bcc). em046 stage 6 has ONE route: area 1 ->
  2, one step = own point 0 of area 1 (3000, 0, -1000), radius 500, its script g2 s0; entry = own point 0 of area 2
  (-11500, 2, 52), yaw 16384 (leave4u.emd_routes). The interpreter jumps into g2 s0 (0x93d584), target slot 0 = the
  step, W+0x1ee = 1. g2 s0: 6.6 / 6.20, then 6.11 + 6.17 + 6.24 (QDialog 11) or 6.26, then `5d`, then 6.17.
- `5d` (second jump table 0x94fa14 -> 0x95283c): W+0xb4f = 1. Per frame 0x927748 -> 0x92792c: controlling machine
  (W+0x1d9), route on, b4f set, ground distance to the step <= 500 -> 0x930264: his position = the entry point, yaw
  w10, 0x918a30(this, 0) = the area change, ending in slot 55 (= GU 261, built in 0.2.2).
- slot 55 -> 0x6c6d24: every machine moves ITS hunter to area 2 (0xb3d390(hunter, 4) + 0x2b16ac(sGame, 2, 0)),
  unless an area change is pending or area_change_wait_flag is set; no test of where the hunter is.
Built:
- AI table (build_em092_arc.py area_moves, asserted against 4U's tokens and route): in g0 s1 and s7 (s7 = the spawn-
  byte-3 variant, not on our quests) `03 01 02` / `06 ff 00` and in g2 s0 `5d` -> empty op-0x6f blocks with port
  conditions 80 / 81 / 82 (`6f 00 id 6f 02 6f ff`: case-less blocks are GU's own, e.g. em001's `11 00 00` / `11 02`,
  C); after op 6 GU's `01 00 05 08 00` (own point 0 = 4U's step) + `14 27` (g2 s0 appended as g1 s27: nothing follows
  op 6, so call-and-return = 4U's jump).
- module em092_area.c: conditions 80 / 81 / 82 = the ops' jobs; per frame (slot 119) the route end on the controlling
  machine: rec+0x40 = the entry point, rec+0x54 = 16384, +0x73f8 / +0x73f6 / +0x73f9 = 2, GU's transfer 0xb5d6c(this,
  0) (= 4U 0x918a30, pairs S), which calls slot 261. Slot 261 marks the local hunter's move; per frame it is asked
  through GU's own request (*0x188ca48 +0x4a = 2, +0x51 = 0, *0x18977a0 +0x1a4 |= 2, GU's exit code 0x500244 = 4U
  0x2b16ac) once GU's own exit gates pass (0x3a5ed0(quest, 5, 1), quest +0x55 <= 12, local hunter, 0x2f722c bit 1;
  S stand-ins for area_change_wait_flag); a pending change -> none (4U, C).
- map (great_desert 0.1.4): area 2 gets an arrival from area 1, variant 0, on its reference point (4U's fallback
  0x2efaa8 for a02d, which has no arrival).
- Music needs nothing new: dah_bgm.c already picks bgm_em046_2 / Eiyu by the hunter's area 2 (C, 4U 0x30e16c).
Deviations / OPEN: 4U's 0xb3d390(hunter, 4) (hunter work +0xa = 4, action 196) has no GU twin found: GU's own area
change (fade) stands in. Target slots are not reset at the change (GU 0xb5d6c does not, G: the running 6.17 swims
its last <= 500 units toward the area-1 point, then 6.9; FIXED in 0.2.7, see the top section). Multiplayer: whether a guest's copy changes area / runs slot
261 is not traced. Quest end (OPEN, not traced this round; the time-out traced in 0.2.7, top section): ship integrity 0 = GU's fail (C, 0x3a027c); slay works in
area 2 (HP floor -1.0, slot 55, C); the time-out with the repel flag (4U sQuest+0xad2a / GU +0x52): 4U readers found
(0x6a8bc0 reward factor, 0x6a3938, 0x69acbc, 0xaccfb0 == 3) but not the end path. GU's quest update 0x3a0700:
+0x52 != 0 -> 0x3a072c (0x3a5bbc, the clear path, S), 0 -> 0x3a0830 (S; that this branch is the time-out: G). Area-2 timeline (g0 s2, C): states 0..7 / 0x14..0x16, state 0x16 loops on his x (cond 3: > 6200
-> 2.4, the motion 54 / 55 attack, else own point 3 + g0 s3 / g0 s4); its else is 0/255 (4U cat 0 returns, he idles
until the think changes it, as in 4U).
Log lines (grep `dahport`): `4U op 03 01 02`, `4U op 06 ff 00: route area 1 -> 2`, `4U op 5d`, `route end: area 1
-> 2 at (...)`, `now in area 2`, `area transfer to 2`, `area 2 entry: motion 50`, `hunter move: local hunter area N ->
2 requested` or `hunter move to area 2 waits: <gate>`.

## Test 4 (final1, user, 2026-12-10 20:47 log; 0.2.4 / great_desert 0.1.3, quest 10676) and its fixes (0.2.5, not played)
He fought 11 min without a crash (86 actions; 6/3 x21, 10/10 x11). The user's points, cause and state:
- **Deck stays tilted (FIXED, C):** the ship's actions 17 / 18 / 21 / 22 tilt and HOLD, 19 / 20 tilt +-10 deg and
  hold, 23..28 are the returns (keys of m06a01d-s00). Nobody commands 25..28: 4U's KowareObj update (0x1cc350, from
  vt9 0x1d1468) plays them at an action's end (jump table 0x1ce9d0: 17 -> 27, 18 -> 28, 21 -> 25, 22 -> 26 through
  0x1cf55c = host plays with r3 1; 19 / 20 -> status 8, timer 1200.0 (0x1cf0f0), then 23 / 24). GU's update has no
  such cases (log: status 2 act 18 a minute later). em092_ship.c ship_level does it per frame on the controlling
  machine. Log: `ship back to level: kobj .. action N ended -> action M`. VISIBLE: the deck rolls back to level.
- **em046_015 floating (FIXED, C for 4U):** its request flags 0x2121 set effect +0x274 bit 0 (0xc0b714, bit 0x20), and
  4U's effect update (0xc49a84..0xc49af4) then takes the owner's ground height W+0x624 as its y (x / z = joint 0). GU's
  twin of that flag was not found, so record 4625 is a world record now and sand_fx moves it every frame (joint 0 x /
  z, y = rec+0x5b4, turn = his yaw: G). Log line shows ground / joint / his y. Placement only, no look change.
- **Stubs (item 5):** uShell020's landing shake 0xbfded0(*0x105729c, 6) = dah_bfded0_quake (PORTED; VISIBLE: a camera
  shake when the back rock lands). 0x6c6e0c(stage, 2) = the ship KowareObj's status in 3..8 / 10 (0x1cf538, C) ->
  dah_ship_moving: a landed rock breaks (HP 0) while the deck moves (PORTED; VISIBLE: rocks on the deck break when it
  tilts). 0x6c3000(stage, station, 0 / 1) (C): bits of sStage+0x1c -> 0x6c297c -> sStage+0x14, the per-SIS-id enable
  mask: a rock on a station switches that deck gimmick's prompt off; a tilted deck (bit 0x40) switches SIS ids 1 / 3
  off. GU's m33 gimmicks are its st003 / st004 shells and GU's interaction records have no per-id mask (none found):
  NOT PORTED. W+0x62a (slot 40): skips 4U's own stage-collision step (plan e, unchanged, G for GU). W+0x28d (slot 47,
  every action): no reader traced this round (unchanged).
- **Collision / sand (item 1): NOT FIXED, traced (C):** 4U m06a01's static wall file -a-w00 has 6 parts: id 0 = the
  outer bound (+-20000) and ids 10 / 11 / 12 / 21 / 22 = walls around the ship (x +-1016, y up to about 690, z -1795..
  828); 4U's KowareObj per frame (mType 2, 0x1ce19c -> 0x1d0624) enables exactly one of them by the tilt state (action
  15 / 16 / 23..28 -> 10, 19 -> 11, 18 / 21 -> 12, 20 -> 21, 17 / 22 -> 22) through 0x6c675c -> 0x177c5c (part id at
  the part record +0x44, enable byte +0xc of its runtime state). The sand plane -a-g00 (y 0, +-20000) has the same
  attribute word as the deck floor (0x2000000): no kill plane, warp, damage or fall action for the sand found in 4U
  (player stage-6 sites 0xb6bc30 = faint, 0xb6c6b8 = monster-back walking). GU's twin of 0x177c5c not found (no pair;
  signature scan empty), so the wall toggle is not built. (WRONG, 0.2.7: GU 0xc46cfc / 0x4ffdc4 are the twins; BUILT,
  see the top section.) How the hunter left the ship in GU is not known (ask the
  user where: bow / stern, from the back, over the rail).
- **Deck cannons (item 3): NOT FIXED, traced (C/S):** 4U's stage gimmick type 0 (update 0x33b044, dispatch 0x33c4e0
  on +0xc79) on stage 6 area 1 reads the ship's roll (0x6c4064(stage, 2) -> +0x30 -> +0xce0) and turns its own
  position about the roll axis and adds the roll to its angles (0x33b1a4..0x33b208), as the gong's bachi does (type 1,
  0x33b968). S: type 0 = the ballistas (the m06d model list starts ballista .. ballista3). GU's ballistas on m33 are
  GU's st004 shells, which do not do this; making them follow needs a hook in GU's st004 update (not found this
  round). Not built. (0.2.7: BUILT without a hook, the shell's position / z angle written per frame; top section.)
- **"Not round" (item 6): main cause FOUND (C for the cause, S for the meaning of op 5f):** in area 1 his HP stops at
  the floor 0.2 (slot 39, 4U 0x82b544, C); the timeline g0 s1 (op 5b states) reaches state 0x46, whose op-5f case 30
  sends it to state 0x7b; 0x7b has no case, so the else body runs: `03 01 02` + `06 ff 00` = 4U's area move to area 2.
  GU's interpreter runs ops 3 and 6 as no-ops (op table 0x837ac -> 0x8470c, module/area4u.c, C there), so the think
  returns nothing and he idles in 0/7 for the rest of the quest (log: 0/7 from 00:18:44, broken only by the gong).
  The second section of the fight (area 2, bgm_em046_2, the Eiyu finale) never starts. BUILT in 0.2.6 the 4U way
  (his own route through port conditions, not GU's area-move opcodes): "Area 2" above.
- **Pulled back after a fall into the sand (user's 4U memory: a rope pulls the hunter back into the cabin / camp):
  NOT FOUND (time box).** Searched: the sand plane's attribute (same as the deck floor, C), the 35 places in 4U's code
  that test stage 6 (none read so far is a fall / camp-return path: 0xb6bc30 = faint, 0xb6c6b8 = walking on a
  monster's back, 0xb2185c = a landing action, 0xb0e0d8 = input, 0x6c1ff4 = arrival, 0x2fb3dc = distance checks).
  Not yet looked at: 0x5edfa0, 0x5f22fc, 0x6c2bb4, 0xb92e74, 0xb989e0, 0xb9eaac, 0xba3484, 0xc775d8, 0x98cabc,
  0x82ba2c, and 4U's area-1 info file (an event zone in the sand?). GU way to check once found: GU's own area change
  to the camp (the farcaster / cart path). A 4U video time of the pull-back would narrow it (motion, camera, fade).
- **Delex (item 7, user's 4U memory: sand fish swim with him and jump over the deck): NOT BUILT, GU has none (C).**
  4U: every one of the 6 quests has 2 Delex spawn points, area 1, count 255 (they keep coming back), both out in the
  sand beside the ship (x -1903 / -1518), first small set (C, 4U quest files). Delex = 4U em 62, class uEm062 (code
  0x871000..0x879400, about 8,500 lines, 26 own vtable slots), file /data/em062.arc (about 350 KB). Its code calls
  nothing of the stage / ship (no stage-id test, no 0x6c.... call, C), so the jumps over the deck are its own leap
  from the sand toward a hunter (S); whether a leap hurts a hunter: not traced. GU's monster list has no Delex (36
  small monsters, tools/gulib/monster-index.csv, C), so our quests leave the 2 spawn points out (logged at build).
  A port = a new small-monster class (code, model, motions, AI, effects, sounds, carves, Notes entry, an id): about
  the size of a large-monster port; no small monster has been ported in this repo yet. Started 2026-12-11 as its own
  package monsters/4u/delex (notes/plan.md there: phase 1 = assets + class shell, IDs reserved, not in the core, not in
  the quests yet). Phase 2 (2026-12-11, Dah'ren 0.2.8): Delex is a [[monster]] (small ID 0x1031, registry 171) and
  the six quests' small sets hold its 2 area-1 points (build_em092_quest.py DELEX_4U), but the core DROPS those records
  while Delex cannot spawn (module/small_port.c, switch SMALL_PORT_SPAWN off until its behaviour exists, phase 3): no
  arc request, no spawn, so the quests play as before.
- Still not 4U (honest list, as of Test 4; 0.2.6 built area 2, 0.2.7 the deck walls per tilt and the ballistas' roll):
  no Delex (C); rope pull-back from the sand built in 0.2.9 without 4U's camera, rope effects and creak (not played); tilt gimmick prompts not switched off (4U's setter of bit 0x40 not found; a rock's station block is built in 0.2.22, em092_shell020.c); 6/3 waits: 21 of 86 actions, each g0 s1 state
  writes `01 00 05 08 n` + 6.3 (4U's own pattern, C: the table) so their count is 4U's, their length is 4U's
  0x82f0f8 (not compared frame by frame, S); 10/10 x11 = GU's flinch reaction at the HP floor (S: 4U's own reaction
  table fe982c, same call); attacks seen: 7.0 / 1 / 5 / 15 / 16 / 20 / 22 / 24 / 25; never: area 2's scripts g0 s2 /
  s3 (7.2, 7.9 and their group-1 calls, the Eiyu music) because area 2 is never reached (C); 7.4 / 7.6 / 7.7 / 7.20 /
  7.22 are in g0 s1 / s6 / s7 at states or random arms the 11 minutes did not reach (S, not traced arm by arm);
  W+0x28d / W+0x62a unmapped (G);
  em046_015's turn (G); 4U's host gate = EN_CONTROLLED (G).

## Test 3 (final1, user, 2026-12-10 20:21 log; 0.2.3) and its fix (0.2.4, not played)
- He fights now (7/24 rock throw, 6/3, theme 90c). Crash 63 ms after "action 6/29 (run)" (swim past the ship): invalid
  access, LR = em092_state_frame after its inlined arrows()' dah_prologue call. Cause (C, the built code: `ldr r0,
  [rec, #0x1428]; ldrb r0, [r0, #0x1a1]`): arrows()' 6.29 case wrote STEP(rec), and STEP takes the monster (REC(self)
  inside), so it read a record word as a pointer. Fixed to STEP(self); every macro built on REC(self) scanned across
  the module (none other gets a record). The user had game-speed cheats (x3 / x6) on earlier: sound reports may come
  from them.

## Test 2 (final1, user, 2026-12-10 19:16 log; 0.2.2 / great_desert 0.1.2, quest 10677) and its fixes (0.2.3, not played)
- **Never fought** (action 0/7 at (3600, 0, 6000) for the whole quest). Cause (C): the cmd table's root g0 s0 is a
  stage switch (op 0x2a, value = vt slot 39 = this+0x1053) with only 4U's case 6; on the alias GU's stage byte is the
  host's 26, so the else body `00 00 07` ran forever. Fix: build_em092_arc.py stage_cases writes the table's only
  op-0x2a case as 26 (every Dah'ren quest runs on the alias; no GU table has a 4U-stage-6 number, so no core
  ai_stage_maps). Second cause (C): area_patrol was Lao-Shan's Fortress points (area 1 19 / area 2 9) while the think
  targets own points `01 00 05 08 n` up to 66 (area 1) / 3 (area 2); patrol_file writes 4U em046's stage-6 emd word 18
  points (67 / 4), map 26, key 127; radius 100 = GU template (G: em046's stage-6 entries have no extras list).
- **Gong bachi floating** beside the ship: both code-made bachi models were drawn in every area (areas 1 / 2 share one
  coordinate space). em092_gong.c bachi_draw: draw bit +0xc bit 11 only while the local player's area is the bachi's
  (GU uShellSt008 model rule 0x498f44, C; 4U stage gimmick per area, S).
- Spear, cannonballs, mining icon: map / Gogmazios fixes (maps/4u/great_desert/notes/plan.md "Test 2").
- Back mining records 14..19 were not the ship's mining icon: they follow his joints (log: area 1, at his body).

## Test 1 (final1, user, 2026-12-10; the log shows 0.2.1 / great_desert 0.1.1, the build BEFORE Nachtrag 2)
- Quest 10676 started twice: ended after about 50 s and 5 s with GU's failure / abandon jingle (bgm kind 12 id 0xc);
  no `dahport: bgm theme` line (GU never picked a battle theme: Dah'ren not yet engaged). Likely abandoned: ask.
- Sound / music (user: "almost no monster has sound or music"): its request, banks and waves checked consistent
  (every bank wave in the arc, request bank indexes valid, levels sane); its files 10f07 (call) / 10f08 (request)
  loaded in the log. Cause not found; nothing changed here.
- Test 2 sound (2026-12-10 night, quest 10676 at 00:09:21; user: "sometimes the roar, sometimes the music"): cause
  still NOT FOUND. Checked (C, scratch sndids.py): every request id of its call (94 records, 49 ids) is in its request
  (170 entries, no duplicates), every bank group its request names is in its bank. The log shows its theme picked
  (90c at 00:09:54) and the STQR lookup redirected to its own STQR. Its arc also carries GU Lao-Shan's em012_00 bank
  with its waves (178 waves, about 4.3 MB, not named by its request): its arc's wave bytes (5,644,120) are a little
  over GU's largest monster arc's (em084_00, 5,635,104: +9 KB); Dalamadur's shipped arcs carry 5.77..5.82 MB, so
  size alone is unlikely the cause (S). Not changed. A follow-up could drop the unused bank (needs a check that nothing else loads it).

## User rules this package follows (2026-12-10)
1. Look exactly as in 4U: its own 4U model, skeleton, textures and colours; GU detail only where it still looks 4U
   (none added).
2. No new or changed effects unless 4U has them. Effects added: only its own 4U MEF set (em046_0, 53 records: its
   em046 EFLs and qe013). No GU effect, no invented one. Sand / dust of the map: the map package's rule (GU's).
3. No invented detours or substitute moves. What cannot be done yet is listed below with its reason.
4. The deck tilts as in 4U (Dah'ren drives the tilt); the gong is rebuilt as in 4U; HP <= 30 % sets the repel flag.
   All three are module work (below): the data for them is in place.

## IDs (allocations.toml `dahren_mohran`, C: checked free 2026-12-10)
- em 0x5c (92: no GU pair, no GU code compare, no worktree claim), registry 170, donor Lao-Shan Lung (index 116,
  em 0xc = the quests' stand-in), map icon class 12, file IDs 0x10f00..0x10f7f (60 used: 0x10f00..0x10f3b; 0x10f3b = shell family, 2026-12-10), name
  entry 277, UI icon 219, 4U board icon 47, Notes entry 145, items 3134..3149 (3123..3138 before the 2026-12-12 rebase), BGM 0x90c / 0x90d / 0x90e, armor
  models 191 / 192 / 55 / 56 / 342 / 343.
- Quests: 648 / 649 (village 6), 1072 (village 10), 10345 (hub 3), 10676 / 10677 (hub 7; IDs 106NN: no 107NN is free).

## What the build makes
| Part | Source | State |
|---|---|---|
| Model + materials | 4U em046 MOD / MRL, own textures (BC3 + '+A' specular from the 4U mask, BC5 normal maps) | done (C) |
| Materials | body1-3 / pop2 outcrops -> solid_nm, env -> solid_e1, Alpha -> tar, sand -> blend (2 anims) | done |
| Motions / camera | 4U em046_0 / 2 / 3 (LMT 67 as is), e046_cam (lcm4u2gu) | done |
| AI table | 4U em046_cmd (emc.to_gu; no op 0x46 in it) | done |
| Parts visibility | XFS: 4U spawn state (state word 0) in every donor state | done, see OPEN 6 |
| Attack / hit / body data | 4U etd / emd (65 attacks, 43 hit groups, 68 / 47 body records) | done |
| dtbase / dttune | dt_convert em046 on em012_00 (--sensor) | done |
| Effects | 4U MEF em046_0 -> PEL u (24 slot-mode-1 records end mode 1), PSL per bank; area colour 4U m06a01d soil | done |
| Sounds | 4U call / bank / request / 51 waves (snd4u2gu) | done |
| BGM | 4U bgm_em046 / _2 / Eiyu -> opus + own battle STQR (extra file of the arc) | done; who plays which: module |
| Walk collision | 17 4U walk sets -> 27 SBC files (joint x variant), attribute 0x41; set table in the manifest json | done, unused until module |
| Carves | 4U body table + back mining tables (GU kind 4 sets 1 / 2 / 3 = 4U kinds 2 / 3 / 4), low / high / G | done (0.2.2) |
| Breaks | 4U groups 0 horn, 1 / 2 back, 3 braces; low / high / G (BUI1 / 2 / 4); conds 20..50 | done (conds G) |
| Items | 16 materials (4U 650..659, 879, 1493..1497) | done |
| Armor | Gloaming / Dayspring (low), Arch (high), Yamato / Mutsu (high), Grand (G): 4 pairs + model arcs | done |
| Weapons | 11 lines / 39 weapons in 8 GU classes, own models (tools/gear_weapons_em092.py) | done (not played) |
| Notes | emExp[46], elder list, threat 7, after Lao-Shan Lung | done |
| Quests | 6 (table above), 4U boxes, rewards, own stat rows, questPlus Fortress HP 1000 / 1000 (4U's ship) | done |
| Chinese text | all keys (name, items, armor, weapons, Notes, quests), by hand in lang/*.toml | done (ours, G) |

## Deviations (with reasons)
- **Class:** its own class uEm092_00 (2026-12-10; `gu_class` removed from package.toml): a port of 4U uEm046 (below).
  Lao-Shan Lung stays the quests' stand-in id (em 0xc) and the dt donor only.
- **Subquests:** (until 0.2.14) dropped in all six quests. 4U's "break the horn" (m00608 / m10325 / m10707) and "wound
  the blowhole" (m02607) needed the own class's part codes; m01012's "slay 5 Delex" has no GU Delex. Since 0.2.15
  (2026-12-14) horn / blowhole are back as GU type 8 (top: "Supply box as in 4U"); only the Delex one stays dropped.
- **Delex** (small monster of every quest): GU has none; its 2 points are in the quests since 0.2.8 as the port
  monsters/4u/delex, dropped by the core until Delex can spawn (phase 3).
- **Ballista Binder** (4U supply item): GU has no item of that name. Since 0.2.15 (2026-12-14) GU item 1731 "One-shot
  Binder" stands in for it (x1 per box, quest4u.supp_4u's logged substitute; before: left out of the boxes). The boxes hold 4U's Ballista Ammo (GU
  1730), no Cannon Ammo (4U's boxes have none either, C); 4U m06's gathering lists give Cannon Ammo (GU 2115).
- **Armor names:** 4U names each piece per gender (Gloaming M / Adamance F, Dayspring / Epoch, Yamato / Hyuga, Mutsu /
  Amagi). GU has one piece per class: the male name is kept.
- **Hub 7 IDs:** 10676 / 10677 show on the hub 7 board (star byte 7), but GU's clear-award counter reads the ID's star
  (6): quest_award_star covers G only. Black Diablos / Emerald / Tigerstripe needed no more than that hook because their
  mismatches are all G stars (11..14, AWARD_G_FIRST / LAST in module/quest.c); a hub High mismatch has no data-only
  fix (no 107NN ID free, 2026-12-10). Effect: the two quests count for the "all hub 6★ cleared" award instead of 7★.
  OPEN for the core / maintainer: widen the hook's star range to hub High after reading how 0x3b85d8 counts High
  stars (not read).
  BUILT 2026-12-10 (core, module/quest.c quest_award_star, not played): 0x3b85d8's hub path takes the class from the
  ID's thousands digit (0 for 10NNN, 1 for 11NNN) and the star only from r9 (r12 = r9 at 0x3b882c, rank ranges at
  [sp+0x18..0x28], per-star slots from 0x3b8b70: `cmp star - 1, #6`, C), so the same r9 rewrite moves 10676 / 10677
  to star 7. The hook now moves a ported quest within its class only (10NNN: stars 1..7, 11NNN: 11..14) when its
  questData star differs; all other ported 10NNN quests' questData stars equal their ID stars (compared 2026-12-10),
  so only these two change; every G case is as before. Log: `award count: quest 10676 counts as hub star 7`.
- **Village 6 rank:** GU's template q633 has class byte 3; the carve / break rank GU picks for village 6 is not traced
  (4U's quests are low rank). OPEN: check in game which carve table a village-6 Dah'ren gives.

## Module work: state 2026-12-10 (built, compile + build checks pass, NOT played)
Files (monsters/4u/dahren_mohran/module/): em092.h (contract: fields, macros, who implements what), dah.c (framework),
em092.c (class, DTI uEm092_00, vtable, slots 118 / 119 / 125 / 129 / 133 / 168 / 247 / 253), em092_act.c (4U slot 44
0x833164), em092_move.c (cat 0 / 1 / 2 / 3, 11.0, 13.3 / 13.4, 0x835cf8), em092_walk.c (walk sets), em092_act6.c (cat 6
0x832358), em092_act7a.c (cat 7 dispatcher 0x82ec18 + 0x82bd90..0x82d1d8, ship hit 0x831d48), em092_act7b.c
(0x82d908..0x82eda4), em092_react.c (cat 10 0x8320ec, cat 11 0xfe99a4 in GU reaction format), em092_slots.c /
em092_slots_48.c (4U slots 39 / 40 / 46 / 47 / 48 / 50 / 51 / 60 / 64 polled / 82, mining records, visibility rows,
repel), em092_ship.c (ship actions, gong state, ship damage), em092_gong.c (the Great Desert's Hunting Gong: prompt,
strike, hit, SE, bachi), em092_shell*.c (uShell005 / 012 / 016 / 020 on the core
shell framework, family em092_00_shell00 = arc extra 0x10f3b), dah_bgm.c (3 themes; core port_bgm got an optional
third id). How found: the class disassembly 0x829840..0x835f00 read handler by handler (tools/dis4u.py), GU pairs from
dump/match4u/pairs.tsv (W pairs re-read), GU bodies in dump/gu_main/main.asm. Every function has its 4U address and
C / S / G in its comment.

Built (C unless marked): action dispatch and every 4U handler of cats 0 / 1 / 2 / 3 / 6 / 7 / 10 / 11 / 13 at 4U
frames, motions and attack data indexes (the attack list below); sand swim / surface / dive with the 4U curve tables;
4U AI conditions 0..15; spawn (HP floor, 6.16 start on desert area 1, status timer table 0xfe95c4, sand material
animations); per frame (repel <= 30 %, sand bit, rage hold in area 1); action start (incl. Eiyu flag, rank-up 175 /
176, 7.26 / 7.28 -> 7.29 / 7.31 at quest rank >= 5 (S for GU's rank numbering)); the walk-set selector 0x832d7c /
0x8349c8 every frame (27 SBC pieces, joints 2, 4, 14..21, 100, 101, 140..144); mining records on joints (emd word 11);
part-break bits polled (GU has no on-break slot; part 0 "broken" = rank != 0, G) and 4U's 32 visibility rows every
frame (back rocks / outcrops by the 4U state word); ship actions through GU KowareObj play 0x515328 (idx + 9, S: GU
has no 4U command path); ship damage {30, 60, 120, 20} -> GU FortHp 0x3aec00 as em012 does; gong state module-owned
(dah_gong_*), with a strike entry for the map side; the four shells (tremor, thrown rock with its 4U impact sounds,
sand spray capsules + SE 213, back rock A -> B / launch / land / HP); music: area 1 bgm_em046, area 2 bgm_em046_2,
area 2 after 10/136 bgm_Eiyu (4U selector 0x30e16c, C).

Second module pass (2026-12-10, package 0.2.1, built + all checks pass, NOT played):
- **Deck tilt (item 1):** dah_ship_act already played the area-1 ship KowareObj (m26a01d-k01, mType 2) through GU's
  play 0x515328 (idx + 9, actions 17..24 of 15..28); re-checked: 0x515328 treats only actions 29..39 specially
  (0x515354, C), stores status / action and sends GU's own net message when online (0x515418, C), so the model and its
  3 ScrollCollisionSbc (Owner = the model object) move with GU's own code (the map plan's verdict, S until a test).
  Host gate: EN_CONTROLLED (G, as before).
- **Ship integrity / gauge / fail (item 3, C):** 4U's quest setup stores 1000 into sQuest+0xad4c for EVERY quest
  (0x69c3ac / 0x69c3d0, r4 = sQuest+0xad00): the six quests' questPlus FortHp S / L = 1000 / 1000 (build_em092_quest.py
  SHIP_HP_4U, tools/quest4u.py battlequarters_plus(fort_hp)). GU deducts on m33: its quest setup 0x3acbb8 sets the
  siege phase +0x1776 = 1 when the stage byte is 26 (the alias keeps 26), and only em012 (0xd7b14c -> 0x3ae894)
  changes it, so 0x3aec00 lowers FortHpS for every ship hit. Gauge: 0x3ae904 shows it on stage 26 with phase != 0;
  percent = cur / questPlus max (0x3ae93c). HUD lines: GU's 0x3aeab8 posts QuestDialog 98 at 50 / 30 / 10 % and 99
  at 0 (4U: QDialog 17 at the same 500 / 300 / 100 of 1000) - GU's own texts and gauge (they say "Fortress"). The
  gauge's label (QuestMsg 10 / 12, "Front / Main Barricade Integrity") says 4U's "Dragonship Integrity" on the desert
  since 0.2.22 (QDialog 17's subject, tools/label_em092.py; em092_ship.c dah_label_tick); the dialog lines stay GU's. Fail: 0x3a027c (quest per frame) branches on FortHpS == 0 in phase 1 / 2 (C; the in-game Fortress test
  2026-10-18 showed FortHp 0 fails at once).
- **SE 62 (C / S):** 4U 0x831d48 plays request 62 through 0x3127f4(mgr, 62, pos, area) = the stage request mgr+0xa4,
  queue kind 4, area test 0x2fa04c. GU 0x4ef334(mgr, id, pos, area) is the same body on GU's stage request mgr+0xdc
  (kind 5, area test 0x4df890); both games' KowareObj SoundControl use it (4U 0x1cc58c / 0x1cd654 / 0x1d0810, GU
  0x51xxxx), GU's siege shells too (S for the pair). Now played at 4U's points (area 1 (0, 0, 0), area 2 (9960, 0, 0)):
  the area bank's own SE 62 (4U m06's, shipped by the map). AUDIBLE NEW: the ship-damage sound on every ship hit.
- **Back walking (OPEN a, built):** tools/walk_em092.py writes section WALK (27 pieces in walk-file order, asserted
  against em092_walk.c k_joint / k_set; build step walksec). Dalamadur's hooks (dala_walk.c) now serve both monsters,
  as 4U's walk slots serve every monster (0x681e44): pieces off for GU's hunter / camera rays (dah_walk_enable_all),
  4U's strip query includes Dah'ren (dah_walk_strip_query), remote window 120 for him (4U 0x68225c: em024 / em083 get
  300, others 120, C). Weak calls: a build without this package is unchanged.
- **Code-posted effects (OPEN b, BUILT 2026-12-10; PEL now 78 records x 2 lists with the ring and arrows):**
  build_em092_arc.py CODE_FX appends 7 PEL records (ids 4600..4606, 60 records x 2 lists then) from em046's OWN EFLs
  at 4U's request masks (see the mask correction below) (new optional 'mask' key in efl4u2gu.pel_record):
  em046_005 rock flight trail (on the rock), em046_006 rock impact (world), em046_010 / em046_033 back-rock landing (on
  the rock, mask 0x2101), em046_012 back-rock break (world, mask 0x100), em046_001 (7.21 frame 200, on him, once),
  em046_021 (7.21 frame 1480, joint 4, once; request bytes +0x58..+0x5a not traced: G). VISIBLE NEW: these seven 4U
  effects.
  2026-12-10 later: uEffect002 26 / 32 (7.21 sand jet) BUILT: the id table 0xfd0b94 is {u8 group, u8 element} per id
  (C: 28 -> (0, 2) cm000_002 and 27 -> (55, 1) em046_001 match what was known), 26 -> (55, 0), 32 -> (55, 2); group 55's
  name list 0xef895c[55] = 0xef6e80 gives em046_000 / em046_002 (em046's own files, C). Found by reading the table as
  halfwords and checking ids 27 / 28 against the known ones. Placement = uEffect002's shell branch 0x1b5ba0 (capsule
  start +0x120, start -> point pitch / yaw every frame; its only id tests are 50 / 54, C), the same uShell016 class
  as Gogmazios' beam (S). PEL world records 4607 / 4608, posted on the capsule's first frame, moved every frame with GU's
  live-effect setters, finished at the shell's end (em092_shell016.c s016_jet). VISIBLE NEW: em046_000 + em046_002
  along the 7.21 capsule. S: scale 1.0 as 4U's request, without the monster's model scale (check in game).
  Climb arrows: GU has no own equivalent (no GU monster with a climbable back; GU's RomFS holds no cm000_00x effect
  names, searched in every arc header); 4U's are the common cm000_002 (uEffect002 28), which Dalamadur's port already
  ships the same way (build_dalamadur_arc.py 2800..2802). Left out (rule): the user decides.
  2026-12-10 MASK CORRECTION (C): 4U's element mask is the request word +0x10 (0xc07528 passes it to 0xafd76c ->
  effect +0x1c8), not +0xc (a flags word: 0xc08654 tests 0x100 = post outside the player's area). The landing and
  break posts carry +0x10 = -1: 4602 / 4603 / 4604 now post every element (they had 0x2101 / 0x100 = some elements
  only). VISIBLE CHANGE: the full 4U landing / break effects. Found by following the request into 0xc07528 / 0xc08654.
  Climb arrows BUILT 2026-12-10 (user decision: 4U's cm000_002 as Dalamadur's): 15 PEL records 4610..4624 (one per
  k_arrow row of em092_slots.c, read by the build: cm000_002 from 4U's common arcs, element 2 = mask 4 as 4U's post
  0x82b6fc / 0xc0a9d4(.., 28, .., s0 1.75, .., mask 4) (C), scale 1.75, following the row's joint at its offset).
  4U posts three effects at spawn and toggles their draw bit by state (0x835594, C); GU has no mapped draw-bit call, so
  the module posts a row's record when 4U would show it and kills it when 4U hides it (same frames; G1 whether the
  restart shows). Copied into Dah'ren's arc, not shared: Dalamadur's arc is not loaded in his quests and a PEL record
  finds its EFL only in a loaded arc. VISIBLE NEW: the 4U climb arrows on his back / fins.
  Back rock (uShell020) BUILT 2026-12-10 (not played): model + hurt volume together.
  - Model: 0xc0a360 {255, group 55, model 0, scale 1, parent = the shell, joint 255 = its own matrix, +0x3c 8 = dies
    with it} = table 0xef8c4c -> effect\base\em\em046\em046_missle (C). Converted with efl4u2gu 'models' +
    'model_renderer' (stage material, the tar-coat lesson), code-made uBaseModel (bachi / tar-coat pattern) posed every
    frame at the shell's position and angles (quaternion qy qx qz from 0xd076b0's order, checked numerically), killed
    with the shell. G: 4U's launch sets the shell's unit scale (1.5, 1.0, 1.5); whether the effect model takes it is not
    traced, the model stays at 1.0. VISIBLE NEW: the rock on his back and in flight.
  - Hurt volume: bodydata 00 / 01 in the shell family = 4U records 0x102c52c (capsule r 240, (0, +-300, 0)) /
    0x102c584 (r 200, (0, 0, 0) -> (0, -260, 0)) (build_em092_arc.py SHELL_BDD, def slots 0 / 1 named, 110 files).
    Init: 0x4a2240(this, 0, 0) (4U flag 0); launch: 0x4a2240(this, 1, flag | 1) with +0x30 / +0x34 / +0x38 kept (4U
    swaps only the record and sets +0x236 bit 0, C). Damage: 4U's writer pair 0xbedc78 / 0xbedcd4 = GU 0x16d484 /
    0x16d4c0 (same bodies: +0x34 += the attacker's damage for kind 2, C) -> 4U +0x234 = GU shell +0x154c (s16). Tail
    0xc74220 as 4U: +0x151e != 255 -> HP -= it, cleared; HP <= 0 -> +0x151d = 0, break effect em046_012 + SE 208. No
    drop (C). Found by matching the writer functions by their stores (+5 / +0xc / +0x10 / +0x30.. / +0x3c).
    G: whether GU's hunters' attacks reach a shell hurt volume (Berserk's boulder uses the same route, not played).
- **Gong (item 2): BUILT 2026-12-10 (not played)**, em092_gong.c (full 4U trace in its header, C unless marked):
  4U SIS kind 6 (area 1 (0, 290, 550) w 150 h 300, area 2 (9958, 290, 550) w 150 h 150) -> interaction kind 12 (table
  0xfb8ab8) -> 0xd059d8 case 4 (gate 0xb1a9f0 = !0x6bc638) -> player action 144 -> 0xb5b2a0(player, 1) (motion 0x20f,
  strike 0x6bc954 on the first frame). uShell022 kind 1 = move 0xc76304 (jump table 0xc75434): at 98 units one hit
  (attack type 33, map-wide volume) and every 6 units effect group 99 + once SE 55 at (26, 797, 1323) / (9931, 791,
  1323). The hit: 0x9214b0 -> reaction kind 24 when emd word 12 bit 0x80000 (em046 0xc0402: set, C) and not in
  10/138..141; dispatcher case 24 (GU 0x9aeb0 the same): 10/138..141 by rec+0x5d2d and the state. Bachi 0x33b968:
  wait 90, pull 6, jiggle, strike, hold 12, return 60 (constants decoded), turned with the ship's roll in area 1.
  GU build: kind-11 records at 4U's points (the map writes SIS kind 11 instead of 6: GU's kind 6 was a st008 cannon on
  the gong's spot), routed in Gogmazios' stage_cannon.c ready / fire hooks (weak), tick from stage_doors.c's
  0x503c7c hook, cleanup at 0x4ff074; the hit = rec+0x3ae = 24 in dala_react.c's dala_dmg_end hook (controller); SE
  55 = the map's own area request; bachi = code-made uBaseModel (shipped 4U model), ship roll = GU KowareObj obj
  +0x154 -> +0x1038 (S: the paired KowareObj move 4U 0x1d1468 / GU 0x512eb0). Re-arm 180 s (dah_gong_rearm).
  DEVIATIONS, APPROVED by the user 2026-12-10 ("Ja, in Ordnung"; keep): GU's Dragonator-switch prompt and press motion 0x7df (GU's twin 0x2d9374 of 4U's
  0xb5b2a0; 4U uses 0x20f for every press type, S); QDialog 13 "gong ready" has no GU line (logged).
  Ring effect BUILT 2026-12-10: group 99 file 0 = table 0xef895c[99] -> 0xef7e7c[0] = effect\efl\st\m06com\m06com_000
  (4U m06's own stage file, in dump/4u/m06_unpacked/m06, C), request +0x10 = -1 (all elements). Converted into Dah'ren's
  arc (efl4u2gu stage_unpacked 'm06_unpacked/m06', new: a 'mNN_unpacked/<arc>' source form) as PEL world record 4609,
  posted every 6 units at 4U's point through the live Dah'ren (dah_walk_owner, efx_world). DEVIATION: 4U posts it
  from the stage side; the map package ships no PEL code could post and a PEL record finds its EFL only in a loaded
  arc, so it rides in his arc (no Dah'ren alive = no ring). VISIBLE NEW: the 4U gong ring. The window is the shell's
  life (C): 0xc754d0 ends it at timer >= 0x102c754[kind 1] = 118.0 -> hit at 98, rings at ~104 / 110 / 116.
  Found by: SIS dump of 4U m06 (kinds 3 / 4 / 5 / 6), 4U interaction table, uShell022's kind jump table, the
  bachi's literal pool, GU dispatcher case 24 read directly.

OPEN (module):
- a. **Hunters on the back:** BUILT 2026-12-10 (above); expect Dalamadur's test-1..3 issues to be checked again here.
- b. **Code-posted effects:** BUILT 2026-12-10, not played (above): uEffect002 26 / 32, climb arrows, back rock model
  + hurt volume, gong ring; masks of 4602..4604 corrected.
- c. **Ship:** DONE 2026-12-10 except: host gate of 4U 0x244754 = EN_CONTROLLED (G); 4U skips the loss while
  sQuest+0xad50 == 100 (not mapped); ship stations 0x6c3000 of a landed rock (traced, not portable: Test 4 above);
  0x6c6e0c ported 2026-12-10 (Test 4).
- d. **Gong:** BUILT 2026-12-10, not played (above), ring effect too.
- e. **Stubbed 4U calls: worked through 2026-12-10 (built, compile + checks pass, NOT played).** Per item, 4U meaning,
  GU route, how found:
  - 0xc08290(mgr, 5, this) at spawn (C): creates effect controller kind 5 = uMhEffCtrl000 (0xc09688 kind 0; ctor
    0x324128, vtable 0xe5fad0; per frame slot 19 0x323df0 -> case 5 0x32402c). It keeps em046_015 (group 55 element 12,
    tables 0xef895c -> 0xef6e80) on joint 0 while 0x83376c is true (motion in a 31-motion list and joint 0 y >= ground
    y - 1000) and 0x19fbf0([0xfb5edc]) is false (G: an event-camera test, taken as false); finishes it otherwise.
    BUILT: PEL record 4625 (follow, joint 0, mask -1), em092_slots.c sand_fx. VISIBLE NEW: em046_015 while he is
    surfaced (no MEF record posts it; this controller is its only poster in 4U). Found: vtable of the created object,
    its case table, the request fields.
  - 0x93d8f4 at 10/141 (C): camera event 7 with list entry 11 / 9 by x sign, in the player's area. BUILT: GU 0xaa810
    (a, 0, 255, 1, 0.0) as the other camera-7 sites (S for s0 = 0: 4U leaves s0 unset there).
  - 0x949a74(this, 4 / 5) on 10/114 / 10/116 (C): count-255 records of the part: em046_007 at the record joint +
    (0, 200, -200) (kind-1 records), break sound, reward flag W+0x7987 bit (group 3 = braces). GU pair 0x9d4f4 (C: three
    pairs of Capcom callers, 4U 0x72c47c / GU 0xdd27b4, 0x7386c8 / 0xde5508, 0x8ec9cc / 0xe02cd4). BUILT: em046's own
    dtbparts break records installed (em092_slots.c break_install, Dalamadur's route: {part, LR, HR, GU group = 4U + 1}:
    0/1/1, 2/1/3, 5/255/4, 4/255/4, 6/2/2; 4U group 8 (part 1) left out) + 0x9d4f4 + em046_007 as world record 4626
    (sever_fx). CHANGE: break rewards now follow em046's part -> group table instead of Lao-Shan's placeholder records;
    part 1 has no record now (no GU break sound for it). VISIBLE NEW: em046_007 on a brace sever. Not ported: 4U's own
    sounds 201 / 210..212 of that post (GU's break sound plays instead, S).
  - 0x93e74c(this, part) part heal (C: part flinch HP W+0x430 + 6k = dttune row x quest factor 0x92c81c(this, 2)+12):
    BUILT as GU 0x99db8(this, part, 0) (S: GU's reset-all 0x9d270 calls it with 0 after rank = 0).
  - Slot 48: 0x832d7c = em092_walk.c walk_kind (already ported). 0x8332d8 BUILT (C): W+0x420 = GU rec+0x3a8 through the
    pairs 0x922f9c / 0x92e87c / 0x937150 = GU 0x9ce28 / 0x9ce40 / 0x9ce0c; in 7.6 clear all, set 0x40000 in motions 517
    / 529..533 inside motionCheckB(2, 558, 0); else reset, clear 0x40000 in area 1 (bit meaning G). 0x82affc NOT
    PORTED: it writes [W+0x2ad8]+0x120, a uMhDynamicSbc made by 0x9311f0 only when the em resource set (0x6850f8) has an
    SBC entry; em046.arc has no SBC, so it is a no-op in 4U (S). Motion quakes BUILT (C): the whole table 0x833984..
    0x834424 (em092_slots_48.c quakes: 28 joint shakes, 9 positionless shakes, 4 attack activations 58 / 36 + 59 / 58
    in motions 819 / 820 / 823, rumble windows on W+0x18). AUDIBLE / VISIBLE NEW: those camera shakes; the attacks are
    4U's hit timing in those motions.
  - Radial blur 0xc0819c: left out as Gogmazios / Dalamadur / Stygian (GU has no runtime radial-blur creator). Player
    effect: no screen blur at 1.1 / 1.2 frame 360.
  - W+0x7a44 BUILT (C): = GU rec+0x5d34 (4U 0x920104 / GU 0x97ddc (pairs W) take damage off the s16 W+0x7a40 / rec+0x5d30
    only while it is 0; 4U 0x917168 / GU 0xc0488 count it down per frame). Slot 40 sets 2 as in 4U.
  - W+0x62a NOT PORTED: 4U uEnemy vt9 0x94cd6c (GU 0xad7b4) -> 0x94d26c skips the stage-collision step 0x90e440 /
    0xbdc430 / 0x90e3f0 while it is set (C). GU's vt9 has no byte there; this+0x7426 skips 0xb16e0, job not traced (G).
    Player effect: GU's own collision step keeps running on him (as before this round).
  - W+0xcdb (7.10 frame 72 = 40) NOT PORTED: no 4U reader found by immediate or the nearby word / array forms. Effect
    unknown (none seen).
  - 0x926044 kinds 0 / 1 at the 11.0 / 13.4 end BUILT (C): em046's point records 0x100440c kind 0 {4 carves, radius
    1000, joint 5}, kind 1 {4, 1300, joint 2}, body table both; installed as the dtbparts carve records (carve_install)
    and made with GU 0xaba9c(this, k, 1, 0) (dah_carve_points); freed with the monster object (port-only). GU's own
    death end (slot 264) now takes record 0 = 4U's reaction-player point (0x9197c0 -> 0x919c8c, C for the call, the
    gates before it S). DEVIATION: 4U's flag 4 (height window 600) has no GU flag (300). OPEN (check in game): the
    carve count at the head (4U makes point 0 twice if both posts run, S).
  - Hunter byte +0x9a8 (cond 15) BUILT (2026-12-10, C for 4U's read): Dalamadur 1.0.10's dala_walk.c exports
    dala_walk_hunter_on(hunter) = its 4U-window state (s_on for the local hunter, s_walker[].on for remote ones; 0
    while no walkable body lives); em092_cond 15 = 0 when the target hunter is on the body, else 1, as 4U. Weak call:
    without the Dalamadur package the answer stays 1 (logged once), as before. Not played.
  - 7.7 / 7.27's window 100..340 (4U 0x93010c, W+0x7a3d = 2) BUILT (2026-12-10 final pass, C): it was still a stub in
    em092_act7a.c although em092_act7b.c had mapped W+0x7a3d = GU rec+0x5d2d; now written there too, so a gong strike
    during that window gives 10/139 / 10/141 (gong reaction pick, em092_gong.c) as in 4U. Not played.
  - 4U slots 36 / 55 / 56 / 58 / 67 / 86: no GU slot pairing (unchanged). 55 (area 2 entry: motion 50, vertSet 0,
    W+0x3f8 = -1), 67 (13.5 / 13.6 by area), 86 (= action 6.14 test); 56 / 58 constant (prologue / return 1).
- f. **Story / prologue (C/S, 2026-12-10):** sQuest+0xad20 is the scripted tutorial step, not the story progress: every
  writer traced (em092.h): zeroed per quest, set only by step machines of scripted quests. On the six ported quests it
  is 0 in 4U, so DAH_STORY 0 is 4U's value and AI conditions 10..13 are false as in 4U. dah_prologue() = 0 (S).
- g. 13.3 / 11.0 step 2 never end in 4U either (literal); mining outcrop pick uses GU's RNG per machine (MP layout may
  differ); camera shake ids of 0xbfded0 -> GU 0x19148 assumed equal (S).

Original plan (2026-12-10, before the module work): every hook with its 4U and GU addresses. 4U = MH4U v1.1 code
(dump/4u/exefs_v11/code.bin, base 0x100000); GU = MHGU 1.4.

1. **Class and AI driver.** 4U uEm046: DTI 0x10b7198, parent uEnemy 0x10b8770, size 0x8d90, vtable 0xe6815c, ctor
   0x835dfc, code 0x829840..0x835f00, extension block W = this+0x8c88 (study 1). Slots: spawn 39 0x82b4f0 (GU 118),
   per frame 40 0x82b85c (GU 119), action dispatch 44 0x833164 (GU 125; action W+0x1ca / +0x1cb, step W+0x144),
   AI conditions 51 0x8352b0 (GU 133, 16 cases), end / repel 55 0x8338d4, mining records 57 0x8346c0, part break 64
   0x8335f4, others 36 / 46 / 47 / 48 / 50 / 56 / 58 / 60 / 67 / 82 / 86 (not read). GU: a new class registered as
   `em092_register_class()` / `g_em092_dti` (module/build.py convention), its DTI in the registry at index 170; remove
   `gu_class` from package.toml then. Pattern: Gogmazios' / Dalamadur's own classes.
2. **Sand swimming.** 4U cat 2 (dispatcher 0x83144c: 2.0 / 2.2 motion 51, 2.1 / 2.3 motion 53) and cat 3 surface /
   dive (0x829884, motions 4 / 8); cat 0 idle / swim 0x82a224 (motions 1 / 50). Placed alongside the ship at
   (+-8000, 0, 100) (7.7). GU: Dalamadur's walk-set code (monsters/4u/dalamadur/module/dala_walk.c) for the body
   collision; the swim path itself is the class's own movement (no GU sand-swim class: Lao-Shan walks, C).
3. **Walkable back.** 4U emd word 10 = 17 walk sets (study 5); converted per (joint, variant) to SBC files with
   attribute 0x41 (tools/build_em092_arc.py walk; `walk_sets` in tools/em092_00_manifest.json = set -> files). The class
   registers / moves / enables the set of the current state (Dalamadur's dala_walk.c registers by file ID). Which 4U
   state picks which set: OPEN (read 4U's walk-set selector).
4. **Ship ram + deck tilt.** 4U helper 0x832d00(this, idx) -> 0x6c5e28(stage, mType 2, idx, 0) + SE 206; ship actions
   8 / 9 (7.0 / 7.4 / 7.6 / 7.15 / 7.19 / 7.20 / 7.22 / 7.23), 10 / 11 (6.29 / 6.38), 12 / 13 (7.7 at motion 534 frame
   350), 14 / 15 (6.30 / 6.39 via ship object 0x6c6618(stage, 2)). GU: play the KowareObj of area 1, mId 1 (GU
   KowareObj play 0x515328 / command path 0x514f9c, as the Battlequarters' stage_doors.c), maps/4u/great_desert plan
   "Tilt driver". The deck collision follows (uScrollCollisionSbc 0x9c3fac / 0xc4754c, map plan).
5. **Gong.** 4U 7.7 (handler 0x82cea4, motions 522 / 534 / 535): at frame 340 0x5aa0c0 clears sQuest+0xdd2a /
   +0xdd2b / +0xdc94 and sends message 13 (SE 28); at frame 346 0x6a633c sets +0xdd2b = 1 (SE 34); both only if
   [0xfbeffc]+0xad64 bit 0x800. Strike 0x6bc954(sQuest, hunter) sets +0xdd2a, stores the timer at +0xdc94, calls
   0x663474. Gimmick model / position: maps/4u/great_desert plan "Gong". GU: own flags in the module (GU's sQuest has no
   such bytes: a module-owned state), the gong gimmick on m33 areas 1 / 2.
6. **Ship damage + gauge.** GU 0x3aec00(quest, dmg) lowers FortHp sQuest+0x1772 / +0x1774 (its one caller 0xd79014 is
   em012's, damage = float at record+20); HUD getters 0x3ae940 / 0x3ae9b0 (UI 0x615458 / 0x61bb9c). 4U: where the ship
   loses integrity is OPEN (study 9: not the quest header; trace from SE iwa_sentai_hit). The quests set FortHp
   600 / 600 (questPlus). (Original plan; built later: 1000 / 1000 = 4U's, module C, "Module work" above.)
7. **Repel flag.** 4U slot 40: HP ratio W+1000 / W+1004 <= 0.3 sets rec+0x15 and sQuest+0xad2a = 1 (the repel reward
   list), above clears both. GU: the reward rows carry 4U's repel list as a condition-4 group (quest4u.rem_4u); the
   class must raise GU's repel state the same way (GU's own elder repel path: Lao-Shan's, as reference).
8. **Shells.** 4U factory 0x660e88: uShell005 (wrapper 0x661d18, 7.9 / 7.10 / 7.13 / 7.14: tremor), case 12 rock
   (0x661f6c, vtable 0xe6d7cc, ctor 0xc636d8; 3 per volley in 7.8 / 7.11 / 7.24 / 7.25 / 7.30; model
   effect\base\em\em046\em046_missle in the arc), uShell016 (0x6620c4, 7.21, x2), uShell020 (0x6621a0, posted on spawn
   slot 39 0x82b5c0, re-armed 0x82ee1c / 0x832068 / 0x832b64, twice in G; per frame 0xc74b78 / 0xc75500, its
   "bgm_Eiyu" branch 0x835cf8). uShell023 / 058: named in the map study, not traced. GU: a shell family as Dalamadur's
   (build_dalamadur_arc.py shell_family: HDS / HTS from the 4U records); the donor's em012 shell arc is kept until then.
9. **Back mining points.** 4U slot 57 (about 0x834428): 6 records moved onto joints by the species row +0x24 table,
   0x930894 / 0x938ecc (record +0x34 position, +0x2f area); 0x5ab3bc tests record +0x19 (gathering state). The carve
   file holds the mining table under GU kind 4 set 1 (hagi_em092.py). GU: gathering points on joints (GU's own moving
   gather points: OPEN which GU code can move them).
   2026-12-10 later (0.2.2, not played): ALL 6 records built. Why 2 were missing (C): the creator 0x82ada4 makes
   records 0..3 from point 2, record 4 from point 4 (base 0x434) and record 5 from point 3 (base 0x430): kinds 3 / 4
   have their own 4U tables, which the carve file lacked. Now: hagi_em092.py puts them under GU kind 4 sets 2 / 3
   (header bytes 21 / 22; three 4U items needed GU ids: 317 -> 436 Sharp Fang, 810 -> 2094 Monster Guts, 1619 -> 437
   Crushing Fang, same English names); em092_slots_48.c point_new reads the set per kind. The usable flag (C): 4U
   0x8344c4 gives record 4 only when part 6's rank >= 2 and record 5 only in motion 822, or 820 from frame 240
   (0x91ab1c(this, 2, 0, 240, 0)); 4U's +0x78 "blocked" = GU's point +0x70 bit 2 (GU's gather test 0x319244 /
   0x31926c refuses it; GU's own users 0xd262c8 / 0xd264f0 / 0xd7b5c8 / 0xed3db0), set / cleared per frame in slot
   130. VISIBLE NEW: two more mining spots on his back (record 4 after part 6 is broken, record 5 only in those
   motions), with their own 4U item lists.
10. **Breaks / parts.** 4U slot 64 0x8335f4: part 5 -> mesh switch 0x93415c(2, 2), part 4 -> 0x93415c(6, 6), else
    0x936ea8. Break conds 20 / 30 / 40 / 50 = 4U groups 0..3 (items_em092.py). XFS: the class drives the 4U state
    word (OPEN 6).
11. **Cannons / ballista / Dragonator hits.** Map side: SIS kinds 3 / 6 (ballista / cannon), Dragonator SIS 5 (4U
    0x6bc9dc sets +0xdd29 bit 0, reuse 600 s). The class takes their hits like Lao-Shan's (GU's siege damage path on
    em012: reference); the Fortress gimmick filter for m33 (map plan) comes first.
12. **Phase / area change.** 4U g0 s1 of em046_cmd is the fight's timeline (ops 5a / 5b label states, timers); areas 1
    and 2 of m06 (camp exit by phase: map plan 7). The class changes area as 4U's script says; GU's area change for a
    siege monster: Lao-Shan's as reference.
    2026-12-10 later (0.2.2, not played): 4U slot 55 0x8338d4 (after each area transfer, tail call of 0x918a30) =
    GU slot 261 (0xb5d6c's only call through vt+0x414, S) built in em092_slots.c: GU's base 0xca1d4 kept, then 4U's
    body: on the desert the camp-exit flag (4U sStage+0x1c bit 0 via 0x6c6d24) and in area 2 setTargetMode(0),
    motion 50, vertSet(0), HP floor -1.0. The flag drives hook dah_camp_exit (module/build.py 0x50012c, MID_EXIT
    0x500198): on m33's camp only the exit to his section (area 1 before his first move, area 2 after). 0.2.6: his
    area move itself and 0x6c6d24's move of the hunters to area 2 are built (em092_area.c, "Area 2" above); GU twins
    of area_change_wait_flag / 0xb3d390 still not found (GU's exit gates stand in, S).
13. **Sound / effects / BGM.** Its own call / bank (in the arc); effects posted by motion (PSL) work without code; code
    posts (shell impacts, the rock volley's trail) need the class. BGM: sequences 0x90c (phase 1), 0x90d (phase 2),
    0x90e (Eiyu, the finale) from the arc's extra file 'bgm_stqr' (Dalamadur's dala_bgm.c pattern); 4U's switch points
    (the Eiyu branch 0x835cf8) OPEN.
14. **Material animations.** The sand material's 2 4U animations are converted, none autoplays: the class plays them.

## Attack list (the basis for the W-list)
From 4U slot 44's dispatcher (study 2, C for handler / motions / shells). The attack records: its 65 4U attackdata
records are converted one to one (field 26); which record each move starts: traced and built 2026-12-10 (each
handler's comment in em092_act7a.c / em092_act7b.c, C). Corrections from the module work (C): 7.17 = 0x82c81c(1), 7.27
= 0x82cea4(1), 7.31 = 0x82eda4(1); 7.18 / 7.28 have no handler; 7.22 / 7.23 use motions 540 / 541; 7.7's gong calls
are at frames 100 / 340 and prologue-only; 7.26 / 7.29 / 6.36 / 1.6 post or re-arm uShell020 (not an Eiyu branch).

| 4U action | handler | motions | shell / ship | what (rating) |
|---|---|---|---|---|
| 7.0 / 7.15 / 13.7 | 0x82bd90 | 519 | ship 8 / 9, SE 19 | ram / body hit that rocks the ship (S) |
| 7.1 / 7.16 | 0x82c0f8 | 521 / 527 | - | (G) |
| 7.2 / 7.12 | 0x82c2f8 | 563 | - | (G) |
| 7.3 | 0x82c494 | 569 | - | (G) |
| 7.4 | 0x82c63c | 536 | ship 8 / 9 | (G) |
| 7.5 | 0x82c81c | 514 / 528 | - | (G) |
| 7.6 | 0x82c93c | 516 / 532 | ship 9 | (G) |
| 7.7 | 0x82cea4 | 522 / 534 / 535 | ship 12 / 13, gong flags | alongside the ship, climb / ram (G) |
| 7.8 / 7.11 / 7.24 / 7.25 / 7.30 | 0x82d1d8 | 544 / 545 | 3 x rock (case 12), uShell020 | rock volley on the ship (S) |
| 7.9 / 7.13 | 0x82d908 | 562 | uShell005, SE 206 | tremor (S) |
| 7.10 / 7.14 | 0x82dc74 | 566 | uShell005 | tremor (S) |
| 7.19 / 7.20 | 0x82e060 | 538 / 539 | ship 8 / 9, SE 41 / 42 / 36 / 43 | (G) |
| 7.21 | 0x82e2f4 | 567 | 2 x uShell016 | sand spray (G) |
| 7.22 / 7.23 | 0x82e5d0 | 540 | ship 8 / 9 | (G) |
| 7.26 | 0x82e6e8 | - | uShell020 re-armed | rank check (C) |
| 7.29 | 0x82eda4 | 565 / 571 | uShell020 | (G) |
| 6.29 / 6.38 | 0x830554 | 12 / 13 | ship 10 / 11 | scripted (G) |
| 6.30 / 6.39 | 0x830864 | - | ship 14 / 15 | scripted (G) |

## OPEN
1. Module work: built 2026-12-10, not played; its own OPEN list a..g above.
2. Weapons (2026-12-10, tools/gear_weapons_em092.py docstring, build.py steps weapons / gearw; not played): 11 own
   lines, 39 weapons: SnS 2 lines (models 59 / 66), Hammer, HBG, LS 2 lines (6 / 51), SA 2 lines (4 / 49), GL, Bow, CB;
   water element; stand-ins = GU's Lao-Shan weapons (GL: Akantor Gunlance). 4U materials GU lacks: Conqueror's Seal (G)
   -> Hero's Seal, Silver Guild Ticket -> Bronze Guild Ticket (G, for review). Left out: Black Belt lines (GU ships
   them) and other monsters' lines that only use one Dah'ren material (list in the tool's docstring).
3. Chinese (2026-12-10): every key by hand in lang/zh_TW.toml / zh_CN.toml, translate.py check 0 missing / 0 glyphs.
   Name 豪山龍 / 豪山龙: the 4G kanji alias of ダレン・モーラン (community, zh.moegirl.org.cn; Jhen Mohran = 峯山龍 the
   same way); no Chinese release names it (searched), so community, not official. The old 岩山龍 had no source. Delex =
   德爾克斯 / 德尔克斯 and all gear / item names are ours (G); characters GU's fonts lack were swapped (e.g. 峯 -> 峰).
4. Hub 7 clear-award star (deviation above): BUILT 2026-12-10 in the core hook (above); check the hub 7★ award in play.
5. Village 6 carve rank (deviation above).
6. Spawn visibility: with state word 0 the back rocks (groups 8-14, body3) and outcrops (30-36, pop2_01) and group
   21 are hidden; 4U's class sets its state word at spawn (value not read). Until the class (or the 4U spawn word)
   is known, those meshes do not show: a LOOK deviation for the interim. 2026-12-10: the class applies 4U's 32
   visibility rows every frame from its state word (em092_slots_48.c), as 4U does (C); not seen in game yet.
7. Done 2026-12-10 (C): walk set selector 0x832d7c / 0x8349c8, mining record creator 0x82ada4, uShell020 = the rock on
   the back that is thrown onto the ship, ship integrity sQuest+0xad4c (0x6b36d0). See Module work.
8. Icon 47: done (C, 2026-12-10): the board value is 4U's (all six quests), and the rendered 4U cmn_micon cell 47
   (tools/ui_icons.py icon_4u) is the crimson Mohran with the beige spiral horn; 46 / 48 are other monsters.
