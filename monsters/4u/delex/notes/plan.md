# Delex (4U em062): port plan

The first SMALL monster ported in this repo. Wanted by the user with Dah'ren Mohran (2026-12-11: "the little sand
sharks"): in 4U every one of Dah'ren's six quests has 2 Delex spawn points in area 1, in the sand beside the ship,
count 255 (they keep coming back; monsters/4u/dahren_mohran/notes/plan.md, Test 4 item 7, C). GU has no Delex (its 36
small monsters, tools/gulib/monster-index.csv, C).
C = read in code / data, S = strong inference, G = guess. GU = MHGU 1.4 main offsets, 4U = MH4U v1.1 (EUR) code.bin.

## Deck leap log (2026-12-15, LOG ONLY, user: "ja bau Logzeilen ein"; side-session study-delex-attack.md section 4)
4U's ship Delex never chase or bite the hunter: they hurt only while leaping across the deck (7/7..7/10, 4U
0x8739e8, C). To prove that sequence in the next test, log lines only (no write, no behaviour change, 120 lines for
all Delex): `delex: .. deck leap 7/N r1 R start: at .., destination .., attack slot 0 serial ..` (step 0, after
attackEx), `.. attack slot 0 CONNECTED (hit byte ..)` (once per action, slot rec+0x998 byte +6 != 255: S for a
monster slot, C for shells), `.. attackFlag (in range) ..` (step 1), and `delex: .. 3/5 step 2: ..` / `.. 3/2 start
(landed on the deck): floor F, ground y G, AI condition 3 (sand) 0/1` (ems049_move.c / ems049_act.c). If the floor
stays 0x800 on the deck, 3/5 never chains 3/2 and s11 never takes 7/7: then the GU ground word (this+0x1068, S) is
the bug, not the attack. The data file and the arc are unchanged.

## 3/6, the leap off the deck (0.5.3, 2026-12-14, the user: "nach mh4u Vorlage"): built, NOT played
- Cause (C, study-ship-fight): the ship pack (kind 4, ems049_pack_cb.c) waits in step 2 "leave" until EVERY member is
  in the sand (class 4). 4U's AI reaches the deck zone point with 7/8 (or 7/10) and chains into 3/6 (0x873ad4). The
  port ended 3/6 at once (dlx_not_ported) -> the Delex stayed on the deck in class 0, 7/8 ended at once in a loop
  (its attack window never ran), and the pack never left "leave".
- Now (C): 3/6 = 4U uEnemy 0x910cf8 ported literally (ems049_move.c dlx_h_910cf8; tools/dis4u.py 910cf8 re-read):
  jump (motion 13, velocity (0, 25.75, 20) by the yaw, acc y -0.75), motion 14 at 0.9 after restApply 150, motion
  15 with the pitch-up, 50 above a non-sand floor -> 3/2, else into the sand (setTargetMode 4), then yaw 0x8000,
  velocity z 5 and a 120-unit wait -> 0x911ad0. Log `delex: .. 3/6 step N: ..` (120 lines).
- S risk left: the deck walls (SbcType 34) might stop the 7/8 leap before its zone point; then the log shows 7/8
  again and again without 3/6 lines. No detour built for that.

## Status
| part | state |
|---|---|
| IDs | allocations.toml `[[monster]] delex` (phase 2, 2026-12-11): em_id 0x1031, registry 171, donor 100 (Zamite 0x102c), name 278, save lease, notes = false, file_ids 0x11040..0x1107f |
| (a) assets | phase 1 DONE (not played): arc `ems049_00` = 4U model, textures, skeleton (12 bones, 4U IDs), motion lists 0 / 2 / 3; phase 2: data file FILE (manifest fields 0 / 4 / 6 / 7 -> IDs 0x11040..0x11043, the rest -1) + TXTA name |
| (b) class | shell uEms049_00 (module/ems049.c), registered by the core since phase 2 (registry 171 -> g_ems049_dti); no behaviour |
| core | phase 2 DONE in code (not played): module/small_port.c (below), port_installed knows `ems` arcs, tools/alloc.py / actions.py / module/build.py know small IDs |
| spawn | phase 2: the 2 x 6 set records are in Dah'ren's quests (Dah'ren 0.2.8); the core DROPS them (switch SMALL_PORT_SPAWN off) until phase 3 |
| arc data | phase 3a DONE (2026-12-11, not played, package 0.2.0): every manifest field a class reads, see "Phase 3a" |
| behaviour | phase 4 BEGUN (2026-12-11, package 0.2.1, not played): handler map checked by hand ("Phase 4" below, it replaces phase 3b's); class has the dispatcher (module/ems049_act.c), 3/2 and 12/0; every other handler ends at once and logs `delex: action N/M: 4U handler X not ported`; SMALL_PORT_SPAWN stays off |
| phase 5 | BEGUN (2026-12-12, package 0.2.2, not played): step 1 (GU twins of the 4U calls) done, see "Phase 5"; the twins are FN defines in module/ems049.h, not called yet; SMALL_PORT_SPAWN stays off |
| phase 6 | 2026-12-13, package 0.3.0, not played, SMALL_PORT_SPAWN still off: the class slots, every action of categories 0 / 3 / 6 / 7, reactions / death, the map points ("Phase 6"). Left before the spawn goes on: the pack (own 4U code, 1 to 2 days), the shell of 7/2; then sand height on m33, a death check in game |
| phase 7 | 2026-12-13, package 0.5.0, built, not played: the sand spit of 7/2 (uShellDlx001) and SMALL_PORT_SPAWN ON ("Phase 7" below) |
| multiplayer | 2026-12-13, read in both games, built, not played: a set-list Delex is each machine's own monster in 4U and in GU; nothing of it is shipped ("Multiplayer" below) |
| Notes, icon | 2026-12-18, built, not played (a community report: no Delex in the Monster List): Notes entry 151 (tools/notes_delex.py) and its own 4U icon, cell 228 = 4U cmn_micon 63. GU lists small monsters in the same 123-entry list, in their type's group before the large ones (record +12 = 2, no capture, no sizes, no tips page; C); Delex's record is GU Cephalos' (type 2 Piscine Wyvern, threat 2; G for 4U's own threat), listed after it; text 4U emExp[62] (C), Chinese in lang/ (HN_MonsterListMsg.249, without the name, still a placeholder). GU opens a small entry by story progress (C); a small port has no quests, so 151 opens with Dah'ren Mohran's entry 145, whose eight quests all spawn Delex (unlock kind 4, module/notes.c NOTES_WITH_ENTRY; S). 151 / text 249 come after Great Jaggi's 150 / 248 (shipped): tools/alloc.py takes a late entry, tools/notes4u.py orders texts by Notes entry, module/gear.c appends a TXTA whose base is past the later packages' in a second pass |

## Test 10 fixes (2026-12-13 late, package 0.5.1, built, not played)
User (Ryujinx, a Dah'ren quest, area 1, ship pack kind 4 / variant 1): "they never attack" and "the sand effects
while swimming are missing". Log 20:42 (Test 10 build: `rkport: Polar` / `quake 4U id` lines present, Nachtrag 1's
`rope: faint sink` absent; that build has no AI-condition or pack-lookup logger, so their absence proves nothing).
**1. No attacks: the AI never saw the pack (C).**
- The only actions: 6/32, then 6/5, 6/0, 6/6, 6/7, 6/9 in a loop = em062_cmd g0 s10 line for line (`00 06 05`, `14
  0d` = g1 s13 -> 6/0 while condition 1, `00 06 06`, `00 06 07`, `00 06 09`; scratch EMC dump with GU's op lengths).
  g0 s0 reaches s10 only through the else of its first block `0e 00` (op 0x0e "this monster has a pack record": 4U
  0x94fffc = 0x6834b4 + 0x683590, record -> the if body, none -> `0e 02` `20 0a`). With a record a variant-1 Delex
  runs s11 (op 0x29 = W+0x797e -> `20 0b`).
- GU's op 0x0e (0x86668) asks GU's manager through the wrappers 0x492d0 (kind of ID + variant -> 0x62e24) and
  0x492a8 (record of kind + group -> 0x62ca4); GU's manager has no Delex pack (the port keeps its own records,
  ems049_pack.c), so the answer was "none" while the port's pack ran beside the AI.
- Fixed (entry hooks dlx_pack_kind @0x492d0 / dlx_pack_find @0x492a8, ems049_pack.c "GU's pack lookups"): Delex's ID
  gets a private kind 0xd0 | 4U kind, and that kind a view of the port's record in GU's layout for the fields GU's
  13 callers read (each read in both games, C): op 0x19 target pair 4U +0x13 / +0x14 -> GU +0xf / +0x10, op 0x26
  state 4U +0xc -> GU +0x9 (4U 0x950fc0 / GU 0x87214..), op 0x3e step 4U +0xf -> GU +0xc (4U 0x951be0 / GU 0x87bcc),
  the target point code 0xc56e8 area +0x14 / home +0x30 / radius +0x40. Ops 0x12 / 0x15 / 0x25 / 0x27 / 0x32 / 0x45
  call the wrappers too but are not in em062's table.
- s11 in 4U (C, EMC): pack home as target, then by the step: 0 lane / 3 far point: swim (6/31, 6/29); 1: on sand
  (condition 3) its own map point 0..3 beside the deck (`1b 00 05 08 n`, n = condition 5 = the zone), 6/30, then the
  jump out 3/5; off the sand the leap 7/7; 2: on sand 6/33, else 7/8. No spit in s11 (7/2 is in the variant-0
  scripts). So a ship-pack Delex attacks only while the pack's step is 1 / 2 (20 % of the rolls, every 480 frames).
- Kind 5 sub 8 (`1b 00 05 08 n`): 4U resolves it to the species' map point n (0x93aab4 -> 0x93b2a0 -> 0x689f7c, the
  same lookup as 0x936894); GU's resolver reads map_info (Zamite's placeholder) and falls back to the monster's own
  place. ems049_move.c dlx_set_target_c (from the core's set_target hook 0xc6e14, Gogmazios' em089_act.c) writes the
  point and makes the call kind 6 sub 254.
- The lead "AI condition 0 / W+0x7993" is NOT a cause: em062's table never asks condition 0 (C, EMC dump: ops 0x6f
  ask 1 / 2 / 3 / 4 / 5 / 6 / 9 only). W+0x7993 stays unmapped.
**2. Sand effects (S for the cause, C for 4U).**
- 4U: Delex's own code (0x8702c4..0x877dc4) posts no effect (its call list has no effect post; the two blx are vt+
  0x164); all its effects are LMT event group 2 -> MEF em062_0 posts (0x391b50). MEF 0..12 carry the ground flag:
  every frame at x, z = joint (-1: its place) + the offset turned with it, y = its ground (0xc4838c), ground set by
  0xc09908's bit rule. Swim motions with posts: 0x001 id 12 (6/32, 6/5), 0x007 id 8 (6/0), 0x005 id 6 at frame 25
  (6/6), 0x008 id 2 at 15 (6/7), 0x00c id 1 (6/5); 0x009 (6/9, the long swim) has none in 4U either.
- Port until now: those records kept GU's tail at the joint / its place -> under the sand where the swimming body is
  (S: the old build logged no effect post).
- Fixed: module/ems049_fx.c (Stygian Zinogre's k_gjoint way, em057_01_efx.c, tested there): the builder makes ids
  0..12 world records (efl4u2gu effect_set `world`; ground_rows() asserts k_ground against the MEF every build); the
  PSL post entry 0x70028 (Stygian's hook em057_01_psl_c calls dlx_psl_c first) posts them through GU's point post
  0x53b500 at 4U's point with rotation (its angles + the record's; offset Ry Rx Rz, S on the order) and the ground
  set (ray 0x183ad0 + 4U's bit rule), and slot 119 moves them every frame (0x32a45c / 0x8a7dc4). Other Delex PSL
  posts get the ground set only. No new effect file, no new effect: the same 4U records, now on the sand.
- Not ported: MEF flag 0x20 (size scale; G: a set-list Delex is size 1.0), record 6's flag 0x200000, record 5's
  local flag and slot mode 2. Record 12 has b0 = 1: tools/gate4u.py (scratch PORTS entry em062 / uEm062) reads bit 1
  `always` in 6/2 6/14 6/16 6/19 6/22 6/24 6/25 6/26 6/27 6/41 and `never` in 0/0 0/1 0/2 0/7 6/13 6/32; GU plays it
  whenever motion 0x001 runs (6/32 spawn, 6/5 too). GATED AS 4U since 0.5.2 (2026-12-14, the user: "remove it if 4U
  has none there"): 4U's queue 0x391a60 posts a b0 = 1 record only while bit 1 of this+0xca8 is set that frame (C);
  the handlers that set it every frame are 0x874148 (6/2 6/14 6/16 6/19 6/24 6/25 6/27), 0x875310 (6/15 6/22),
  0x875be4 (6/26), 0x876adc (6/41) (C, read in the 4U code); the spawn 6/32 (0x8751dc..0x8752f8) and 6/5 (0x8748d4)
  have no store to +0xca8 (C). dlx_psl_c skips record 12 outside that list (k_bit1, stateless) with GU's "no effect"
  result; log `delex: record 12 skipped in action 6/32 ...` (8 lines). So: no sand splash when a Delex appears (and in
  6/5), unchanged in the 11 actions above. No arc change.
**Log lines to look for:** `delex: pack lookups now answered by the port's pack`, `delex: pack asked by AI 0x0e`,
`AI 0x3e pack step` (each step change), `delex: ship pack roll ... deck`, `delex: .. target = its map point`,
actions 3/5, 7/7, 7/8, 6/30, 6/33; `delex: sand post N (joint J) ... at x y z (joint y .., the monster at y ..)`,
`delex: ground word`.

## Phase 7 (2026-12-13, package 0.5.0, built, not played): the sand spit, and the spawn switched on
- **Spawn on**: module/small_port.c `#define SMALL_PORT_SPAWN 1` (the user: "build the Delex into the fight"). The
  core no longer drops Delex's set records while its arc is installed: the two points per set of Dah'ren's six quests
  spawn (variant byte b = 1 -> pack kind 4, the ship pack, group 1; count 255 -> GU 99, respawning by Zamite's
  resident times, G). Taking the line out drops the records again. Rows "spawn" and "phase 6" of the table above
  describe the state before this.
- **The spit (C, 4U read with tools/dis4u.py; module/ems049_shot.c has every address)**: action 7/2 (0x873630) at
  motion frame 42 posts 0x661bec(mgr, this, {joint 100, offset (0, -50, 120), pitch to target slot 0}, kind 84,
  group 0xffff) = a uShell001 of kind 84. Ctor 0xc4fd84: x angle = the owner's + the pitch (the pitch alone in state
  class 5), y = the owner's yaw, area = the owner's. Init 0xc4c54c: position = joint 100 + the offset through the
  joint's matrix, velocity (0, 0, 50), acceleration (0, -1, 0), life 72, attack record 78 / volume 47 (31, 2), no
  start sound. Frame 0xc4d940 (general path): the attack connected -> impact "hunter" where it is; else move and a
  map segment test (mask 48): a hit with bits 0x22 = wall, else ground. Impact: sound 202; effect at scale 1.5: wall
  and hunter qe014_007, ground qe014_006 turned to the ground's normal, ground with attribute bits 6 qe014_002; no
  follow-up shell, no camera shake. Flight effect qe014_005 at 1.5 on the shell.
- **Built**: class uShellDlx001 on the core shell framework (the pattern of Red Khezu's uShellRk001 / Dalamadur's
  dala_shell001.c, the same 4U class); tools/shots_delex.py writes the shell family `shell\em\ems49_00_shell00\
  ems49_00_00` (GU Kushala's family 00 renamed, row 175, file id 0x1105d, HDS entry 0 = 4U record 78 / volume 47)
  and the four PEL records 4700 (flight) / 4701 (wall, hunter) / 4702 (ground) / 4703 (ground, bits 6), converted
  from 4U's common files; its check_4u asserts the per-kind 4U tables every build. dlx_h_873630 calls
  dlx_shot_post(self, pitch).
- **Deviations / open**: the kill waits for the flight effect (GU's effect reads its unit every frame; 4U leaves it
  to itself); the impact effects' ground-kind element set 0xc094e8 is not ported (logged once); the hit normal is
  checked for unit length (S: GU's segment test hands on the ray's info record), else the ground effect lies flat.
- Log lines: `delex: spit post kind 84 pitch .. -> ..`, `delex: spit N at x y z v .. angles .. area .. hit .. efx
  ..`, `delex: spit N impact wall|ground|hunter at .. attr .. efx ..`.

## Multiplayer (2026-12-13; C = read in code, S = strong, G = guess; built, not played, no two-player test yet)
The question: 4U has pack messages, the user's rule is "everything in sync online" - who decides for a Delex, and
what travels? Read with tools/dis4u.py (4U), a scratch reader over dump/gu_main/main.asm (GU), tools/xref.py
`gu field` / `gu calls`, and two scratch readers (GU's flag table from dump/gu_main/mem.bin; 4U's emd word).

**1. How GU controls a small monster (C).**
- One rule for large and small: the owner pick 0xb167c (first update 0xad890 for a small one, spawn reset 0xb9ae4;
  the same test in the take-over 0xb16e0 and the message's 0xb161c, Dalamadur notes/class-study.md) reads bit 3 of the monster's flag word rec+0x1a8 (= this+0x15e8). Bit set:
  owner this+0x7424 = the session's index +0xd57 (0x49638), controlled this+0x7420 = (owner == the local index
  +0xd56, 0x49694): ONE machine thinks (gate 0x82538), every machine runs the actions, the controller ships them
  (setAction 0x762a8 -> 0xcafe8(this, 1, 0), sent only with the bit: 0x765c4). Bit clear: owner = the local index
  and controlled = 1 on EVERY machine, and setAction sends nothing: the monster is each machine's own.
- Who gets the bit (spawn reset 0xb8c54 at 0xb9a54..0xb9a88, unless this+0x1404 bit 0x800): the spawn byte 2
  (rec+0x5cb7) is 0, or the flag word has bits 0x2001. The flag word comes from the registry's flag table
  (0xa4c88 <- 0x6b3fc, table 0x159f4dc = the core's reg_flags): every large GU monster has bit 0, NO small GU
  monster has 0x2001 (all 43 small entries read, scratch flags.py).
- The spawn byte 2 of a set-list monster is the set record's byte a: ESD record +6 -> runtime group record +0xf
  (0x5ff44 / 0x5ff54) -> spawn bytes +2 (0x5fac8) -> rec+0x5cb7 (0x6fc00). GU's set lists hold a = 1 / 3 / 5 only
  (21951 / 435 / 665 of 23051 records, build_seltas_quest.py), never 0.
- So every set-list small monster of GU (Jaggi, Maccao, Zamite ...) is NOT shipped: each machine spawns, moves,
  hits and kills its own. GU ships a small monster only with byte 0 (other spawn paths: 0x5ebfc / 0x5ec50 / 0x5f310
  / 0x5ee48 fill the byte from their caller, not read further).
- GU's own pack manager (records mgr+0x25c0, 0x62ca4 / 0x62e24): its records travel by record messages from the
  machine that runs the record: sender 0x66910(mgr, record, msg, arg), online only (0x49624) and only for a kind
  whose descriptor lacks flag 2 (0x62fec); its four send sites pass 1 (in 0x64e30), 2 (0x64f90), 5 (0x63830) and
  6 (the claim 0x656b4) (C; that 1 / 2 / 5 are state / target pair / owner as in 4U is S: same numbers, bodies not
  compared); the reader / record maker is 0x63020 (S: phase 5's note, not read again). The same scheme as 4U's
  (0x683a5c / 0x6835e8 / 0x683610). GU's manager still makes its own kind-1 record for a linked Delex (0x62e24 answers 1 for 0x1031), as
  for every small monster without a kind; the port does not read or write it.

**2. 4U, the same questions (C unless marked).**
- The same bit: W+0x1b4 bit 3, set by the spawn reset 0x91c468..0x91c490 when W+0x797f is 0 / 5 / 7 or the flag
  word has bit 0. Without it 0x91c560 makes the local index the owner (W+0x1da) and W+0x1d9 = 1 on every machine,
  and the hand-over 0x912504 returns at once (0x91252c). W+0x1b4 = the first word of the monster's emd row
  (0x936088 <- 0x91df20 <- 0x688854): em062's is 0 (em_data.arc, word at +8; em046's is 0x400c0001; S that +8 is
  the row's start: the values match GU's table pattern). W+0x797f = the set record's byte a (S: by GU's chain above
  and the same record order; 4U's copy was not read).
- Both Delex points of m01012 / m02607 are a = 1 (above, "The pack"): in 4U these Delex are each machine's own
  monsters. Nothing of their actions, positions, HP or deaths is shipped.
- The pack record does travel for the kinds 3 / 4 / 5 (descriptor flags 0 -> 0x6835e8 = 1): the machine that runs
  the record (+2 == 1; at creation 0x6857a4 the first present player) decides and sends 1 state (through 0x6870e0),
  2 target pair + step (0x683b0c), 3 area (0x683bcc), 4 home point (0x683c38), 5 owner (0x683cb8), 6 claim
  (0x683d48), 7, 8; 0x683610 applies them elsewhere; a record this machine does not run only notes the wished
  state (0x68c4d8).
- BUT the kind 4 (variant 1, the ship pack: the only kind a ported quest spawns) never uses that: its frame
  callback 0x68cc7c has no test of +2, sets the home only through 0x68d25c (no message) and draws lanes / deck /
  far point from 0x2b568c([0xfb6b7c], 1), a 16-bit generator on the machine's own seed [sMain+34] (S that the seed
  is not kept equal: nothing sends it). The kind 5's callback only names a leader. So in 4U the ship pack is per
  machine; what the machines share is the side of the ship, because 0x68ed2c reads Dah'ren Mohran's position.

**3. Every decision point of the port (who decides; what a second player sees).**
| point | decides | in sync? |
|---|---|---|
| spawn / respawn of a set record (GU's group code 0x5fa14, core hook small_spawn) | each machine, GU's own way for set lists | no, as GU's and 4U's set-list monsters |
| AI think, AI-13 pack query (hook dlx_pack_ai13), target choice, the leap point (seeded by the action serial) | each machine (controlled = 1 everywhere) | no, as 4U |
| actions, positions, HP, flinch, death, carves | each machine | no, as 4U; GU sends nothing for a monster without the bit |
| pack kind 4: lane / deck / far point rolls (cb4_frame), the leader, ranks, "may attack" | each machine | no, as 4U (C: no owner test, no message) |
| pack kind 4: the side of the ship (pk_68ed2c) | derived from Dah'ren's position, which GU ships | YES |
| pack kind 5: the leader | each machine | no, as 4U |
| pack kind 3 (variant 0): state calm / roused / moving, home zone, target pair, the death claim | each machine | **NOT as 4U**: there the record's owner decides and the guests follow its messages 1 / 2 / 3 / 6. No ported quest has a variant-0 Delex (m01011's map is not ported) |
| the spit: post (7/2 frame 42), flight, wall / ground / hunter impact, effects, sound 202 | each machine, for its own Delex | no; nothing to ship (4U's post and class have no net test, C) |
| slots: 39 spawn set-up, 40 state frame, 47 action start, 48 joint angle, 51 AI conditions, 54 entry, 75 joint 200 | each machine; 48 / 75 / the part flag are presentation from the machine's own state | no, as 4U |
| 0x8719ec (forced 3/0) tests W+0x1d9 = EN_CONTROLLED | 1 on every machine | as 4U |
What a guest sees in a Dah'ren quest: his own Delex beside the ship, on the same side as the host's (Dah'ren's
side is shared), but not the same animals: other lanes, other jumps onto the deck, other spits; a Delex the host
kills still swims for the guest; each hunter carves his own. That is what 4U does with these Delex and what GU
does with every set-list small monster.

**4. What was built (2026-12-13).**
- The death claim (slot 47, variant 0) called GU's 0x656b4 with the port's own record: GU's body reads the area at
  +0x14 (ours: +0x18) and tail-calls GU's pack sender 0x66910, which online would have shipped a message 6 made
  from our record's bytes to the other machines' GU managers (C). Now pk_683a00 (4U's 0x683a00 on our record, no
  message). The macro dlxPackClaim is gone.
- W+0x797d -> rec+0x5cb5 (C: 4U 0x91c4fc and GU 0xb9ac4 test it at the same place of the spawn reset; GU's first
  update writes 0, picks the owner, writes 1): "set up". The three member tests (0x690048, 0x68bcd8, 0x68cd08)
  read it now; the stub "read as 1" is gone. (The older guess above, "W+0x797d is very likely byte a", is wrong:
  byte a is W+0x797f.)
- The record's owner byte +3 / +0x10 = GU's local index 0x49694() (4U [sMain+47]; C: both owner picks compare it).
- Log lines (below). No hook, no packet, no change to looks or IDs.

**5. Open / not built.**
- Shipping the Delex (one controller, the same animals for everyone) would need the set byte a = 0. GU's code path
  exists (0xb9a68) but no GU set list uses it, 4U gives these Delex a = 1, and the pack would then need a carrier
  GU does not have (a local monster sends nothing; GU's pack messages carry GU's record layout and kinds 1..).
  Not built: a deviation from 4U on an untested GU path. The user / maintainer decide.
- Kind 3 online (table above): no carrier.
- Pack stubs left: 0x91e594 (the base's range resolver; its other 4U caller is 0x92ed9c, no GU twin compared;
  kind 3 only), the spawn table 0x10b04f0 (GU's twin would be its runtime group records 0x5fa14.., not mapped;
  for the kind 4 it only changes when the record appears and the member counts +0x11 / +0x12), W+0x480 (kind 3's
  "scared" test 0x68be48, no GU field found), 0x6c1a9c area links (kind 3).

**6. Log lines for a two-player test (both machines' logs).**
- `delex: ems049 X net: set byte a 1, network bit 0, controlled .. owner .. -> this machine's own ...` at each
  spawn set-up, and `delex: ems049 X net at frame 30: network bit 0, controlled 1 owner N, local player N, set up 1`
  : on BOTH machines controlled must be 1 and owner = that machine's own player number. A line with
  `SHIPPED by GU` or `network bit 1` means the set record has a = 0: report it.
- `delex: pack record K made: kind 4 group 1 ... run by this machine (player N)` and `delex: pack driver runs on
  this machine (player N) ...` on both machines.
- No `stub ... W+0x797d` line any more. Still expected once: `0x6c1a9c`, `0x91e594`, `0x68e280` only with a
  variant-0 Delex.
- To watch: both players' Delex keep to the side of the ship Dah'ren is not on; nobody is hit by a Delex he
  cannot see (G: GU applies a monster's hit on the hunter's own machine, as for its own small monsters; not read).

## Phase 3a (2026-12-11): the complete arc (tools/build_delex_arc.py; C unless marked)
- Donor = Zamite ems044_00 = GU's conversion of 4U em072 (its bodydata / cambodydata / hitsize equal 4U em072's, C).
  The builder re-checks the small rules on that pair every build (check_donor_pair).
- attackdata: 4U small etd files have no word 29; GU's small rule (vote over 16 GU / 4U small pairs found by equal
  bodydata): records up to AND including the first u16-0xFFFF record, byte 28 = 8 (large: 6), 0xFE on empty / end
  records -> new tools/emdata4u.attackdata_small (no shipped output changes: a new function). Delex: 7 records.
- hitsize / bodydata / cambodydata: emdata4u as is (5 groups, 3 / 1 records). dtbase / dttune: dt_convert em062 on
  ems044_00 --sensor (build.py step dt).
- XFS: 4U em062 has no visibility rows (emd +0x88 = 0): Zamite's 2 states, groups 0 / 100 visible.
- cmd_tbl: 4U em062_cmd as is. One op-0x2a case = 4U stage 2 (g0 s6); 4U runs the else body (`20 0a`) on the Great
  Desert (6), GU on the alias host 26 too: no rewrite. 48 native pairs -> actions.toml (names empty).
- effects: MEF em062_0, 19 records, kind-1 groups 6 / 8 / 14 -> qe006 / qe008 / qe014 (the converter's group rule,
  C for 6 / 13 on em089, S here) = 18 PEL records, PSL for lists 0 / 2 / 3, Great Desert ship soil. OPEN: record 1004
  (kind 0, group 0 file 1: no family known, left out); id 5 slot mode 2 (repeat interval, not mapped); ids 0..12 carry
  4U's ground flag (placed on the ground in 4U; here on their joint: needs a ground hook like Desert Seltas'
  seltas_fx.c). No new effect files: all are 4U common qe effects (sand splash / dust family, G by name).
- sound: call + 31 waves + bank + request (own bank only, no common-bank entries), paths sound\call\ems /
  sound\se\ems as GU's small arcs; arc order by snd4u2gu.sound_order (asserted: bank after its waves).
- carves: 4U carve point 0 of em062 (C): low / high Sharp Fang 70 % + Monster Guts 30 %, G Crushing Fang 70 % +
  Monster Guts 30 %; all GU items (436 / 2094 / 437, same English names). Fields 46 / 49 GU's filler.
  S: a small monster has one carve point (points 1.. read other monsters' tables).
- placeholders (G): dtbparts, area_link / eat / map_info / select / patrol = Zamite's, renamed. Fields 8 / 22: -1 (no
  4U list 4). Kept donor files: pts c / u, pel c, shell arc. File IDs 0x11040..0x1105c (29), phase 2's four unmoved.

## Phase 5 (2026-12-12, begun): corrections to phase 4 and the GU twins (C unless marked)
**Corrections (C).** Delex's vtable 0xe69084 has 97 slots like its neighbours: uEm061's ends where it starts (uEm061
slot 44 = 0x86fcfc at 0xe68fb0), and the next class's begins at 0xe69208 (its slots 1 / 4 / 6 / 9 / 16 = 0x878e1c /
0x878240 / 0x878dd4 / 0x878dcc / 0x878dc8, its slot 44 = 0x878a2c). So phase 4's "slots 98 / 101 / 103 / 106 / 113"
are NOT Delex's, and its code range "0x86fcfc.." began in uEm061. Delex's own slots: 1 0x876ea4, 6 0x873130 (`b`
0x94cec4 = `bx lr`: nothing), 39, 40, 44, 46, 47, 48, 50, 51, 54, 75, 87; slot 4 = 0x927a10 (a base function, no own
code). The call closure from these slots (direct calls, tail branches, jump tables; scratch closure.py) covers
0x8702c4..0x878fe8 and has 81 outside targets. Not Delex's (dropped from phase 4's list of 29): 0x662664 (uEm063
0x877dc4), 0x68fbd0, 0x9124f0, 0x917b98, 0x91dcc4, 0x923bdc, 0x940550 (uEm061 / uEm063), the five "pre-class
helpers" 0x86e2c8 / 0x86e404 / 0x86e62c / 0x86ed54 / 0x86ee5c (uEm061's, reached only from its slot 44 0x86fcfc;
their GU twins 0x10eaf8c / 0x10ed8e4 / 0x10ec6ac are a GU small class: useful as field evidence), 0x15f83b4 (outside
the code). New in the closure, missing from phase 4's list: 0x91adb4 (9), 0x922288 (8), 0x932ee4 (2), 0x956180 (2).

**Step 1: the 20 outside calls without a pair, each checked in both bodies.**
| 4U | uses | GU | how | certainty |
|---|---|---|---|---|
| 0x6834b4 | pack kind (mgr, em W+0x1c0, W+0x797e) | 0x62e24 (mgr, u16 ID) | same role; GU dropped the variant and renumbered the kinds (4U em 62 -> 3 / 4 / 5; GU kind 3 = 0x1022 / 0x1023, 4 = 0x102d, 5 = 0x1009; 0x1031 -> default 1) | C role, kinds OPEN |
| 0x683590 | pack record (kind, group W+0x79ba) | 0x62ca4 (mgr, kind, group) | 10 records x 0x50 matched on bytes 0 / 1; record +0x1c = leader | C |
| (literal) | the manager word | MAIN(0x1851fe0) | GOT 0x1838bc0, read at 0x10c881c and 0x65c2c | C |
| 0x683a00 | pack claim (rec, prio, owner) | 0x656b4 | same body, rec +0x18 -> +0x14, tail 0x683a5c(6, 0) -> 0x66910(6, 0) | C |
| 0x91adb4 | timer reached (s0) | 0xbf5a0 | same body: W+412 / 0x624 / 0x620 / 440*444 = rec+0x44 / 0x5b4 / 0x5b0 / 428*432 | C |
| 0x922090 | W+0x7984 = 1 + net flag | 0xbc800 | same body; em list 81 / 84..87 / 104 / 123 = GU this+0x15e9 bit 4; W+0x797f = rec+0x5cb7 | C |
| 0x9150fc | W+0x7984 = 2 | 0xbc874 | same body, same em-list rule | C |
| 0x932ed0 | get W+0x7984 | 0xbc89c | getter rec+0x5cbb | C |
| 0x91b0c8 | sub-state pair (a, b) | 0xba8e0 (a, b, 0) | same core: W+0x79af / 0x79b0 / 0x79b4 = rec+0x5cdc / 0x5cdd / 0x5ce0; GU adds r3 and a 6 / 1 case | S |
| 0x915d54 | W+0x5ec = 1 | 0xbd4a8 (rec+0x5ac = 1) | uEm061 0x86e404 and GU 0x10ed8e4 call it at the same place (after 0x922cd8 / 0x93c6c8 = 0x7fcbc / 0xc0410, as game.h) | C |
| 0x91b3cc | W+384 += W+356 * dt, W+0x1c7 = 1 | vertAccel(self, rec+0x14) | = 0x915d7c's body with s0 = W+356; W+352..376 = rec+0x10..0x28 (0x91b3f4 / 0x7bdd4); no own GU function found | C (literal) |
| 0x922f28 | vertical step with jerk: W+384 += W+356 dt + 0.5 W+372 dt^2, W+356 += W+372 dt | literal C on rec+0x5c / 0x14 / 0x24, dt this+28 | no GU function found | C (literal) |
| 0x922288 | curve(table, frame this+656) * motion speed this+668 | literal C: curve (em089_pile_port.c's 0xaac930) on this+0x500 * this+0x50c | game.h layer fields | C (literal) |
| 0xaacdd8 | squared x / z distance of two vec3 | literal C | math only | C |
| 0x2fe210 | __aeabi_uidiv | C `/` | runtime helper | C |
| 0x94cec4 | slot 6 (`bx lr`) | nothing | empty | C |
| 0x956180 | base dtor in slot 1 | uFestaEnemy_dtor (ems049.c) | as every port | S |
| 0x927a10 | vtable slot 4 (no call) | keep GU's base slot | no own code | S |
| 0x932ee4 | r1 == 0 -> W+0x1dc = 0 (every caller passes 0) | **none found** | W+0x1dc's GU field not known (the -0xe shift of 0x1c8 / 0x1c9 does not hold for 0x1d9) | OPEN |
| 0x942ca4 | leap path (floats + packed u32, through 0xaacf70 / 0xaacee4), once in 7/7-8-10 0x8739e8 | **none found** | math: port literally with its two helpers | OPEN (~1 h) |
| 0x910cf8 | uEnemy base handler for 3/6 (6 steps): the leap off the deck into the sand | ported literally (ems049_move.c dlx_h_910cf8, 2026-12-14, 0.5.3) | 7/8 and 7/10 chain into it (0x873ad4, ems049_move.c); the old "never picks 3/6" was wrong: the ship pack waited forever in "leave" | DONE (C) |
Pack kinds are the open point of step 2: GU's 0x62e24 gives Delex kind 1 (the default), 4U gives 3 / 4 / 5 by W+0x797e,
and the kinds index flag tables (4U 0x683608 `tst #2`, GU 0x6301c / 0x63d30 `tst #9`) and the record creator (4U
0x68334c -> 0x6884f8, GU 0x63020 from 0x65c04): which GU kind behaves like 4U's 3 / 4 / 5 must be read from those
tables before slots 39 / 40 can be ported.

## Phase 4 (2026-12-11, begun): the 4U handler map read by hand (C), what is built, what is left
Slot 44 0x871b0c: category = W+0x1ca, jump table 0x871b28 (13 entries); numbers W+0x1cb. 4U returns (no end) for
categories 1, 2, 4, 5, 8, 9 and numbers without a case (so the AI's 4/111, 5/8, 6/111 run nothing in 4U); the port
ends them (em092_act.c's rule).
- 0 -> 0x873134 (all numbers).
- 3 (table 0x871b78): 0 / 1 / 7 -> 0x872810(r1 = 0 / 1 / 2); 2 inline (PORTED: setTargetMode 0, motion 16 blend 2.0,
  end on motion end); 3 / 4 -> 0x872b84(0 / 1); 5 -> 0x872df4; 6 -> 0x910cf8 (uEnemy base, no GU pair found yet).
- 6 -> 0x870e84 (table 0x870eac, 42): 0 / 6 / 7 / 8 / 17 / 38 inline (0x870f54, 0x8710a8, 0x871168, 0x8711dc,
  0x871348, 0x871574); 1 / 28 -> 0x873e70(0 / 1); 2 / 14 / 16 / 19 / 24 / 25 / 27 -> 0x874148(0 / 1 / 2 / 3 / 4 / 5 /
  6); 3 / 10 / 11 -> 0x8745a4(0 / 1 / 2); 4 -> 0x874748; 5 / 18 -> 0x8748d4(0 / 1); 9 / 23 -> 0x8749bc(0 / 1); 12 ->
  0x874c48; 13 / 32 -> 0x8751dc(0 / 1); 15 / 22 -> 0x875310(0 / 1); 20 / 21 -> 0x87575c(0 / 1); 26 -> 0x875be4;
  29 / 30 -> 0x875d3c(0 / 1); 31 -> 0x876110; 33 -> 0x8763ec; 34 -> 0x8765b4; 35 / 36 -> 0x876718(0 / 1); 37 ->
  0x8768a4; 39 / 40 -> 0x8769f4(0 / 1); 41 -> 0x876adc. (Phase 3b's list missed 3, 5, 10, 18, 19, 21, 22, 27, 32, 34
  and had 0 / 6 / 7 / 8 / 17 on base handlers: they are inline.)
- 7 -> 0x870384 (table 0x8703a8, 11): 0 / 1 / 3 / 4 / 5 / 9 inline (0x8703d4, 0x870470, 0x870520, 0x870588,
  0x870640, 0x870798); 2 -> 0x873630; 6 -> 0x873890; 7 / 8 / 10 -> 0x8739e8(0 / 1 / 2).
- 10 -> 0x87081c: a compare tree on the number, two halves by W+0x797e (spawn byte 3, = 1 or 2 vs other); every case
  tail-calls the reaction player 0x9197c0(this, table, flag), 7 after the hit direction 0x938620; default vt+0x164.
  Numbers: 0 1 3 7 8 10 29 30 31 32..44 45 52..55 68 69 70 72 82 83 89 90 92 110 112 119.
- 11 -> 0x871c94: by W+0x797e (1 / 2 vs other) 0 -> 0xff1520 (flag 0), 1 -> 0xff1530 / 0xff1568 (1), 3 -> 0xff15a8 /
  0xff1600 (4), 38 -> 0xff1668 (4), others 0xff1520. None of these tables has op 7 (GU's death end, porting-guide
  "Death needs the GU end"): how a Delex dies in 4U is NOT traced yet (S: a different path than cat 11).
- 12 -> num 0 inline 0x871d68 (PORTED: setTargetMode 4, motion 17, vertSet(ground height 0x93e7b4); frames 0..18
  vertAccel 17.0, rising speed reset; motion end -> 0x911ad0 = GU slot 250). G: whether GU uses category 12 for its
  own purpose on a small monster is not checked.
- The category table ends at 12. Overridden slots (vtable 0xe69084, C): 1 0x876ea4, 6 0x873130, 39 0x871620, 40 0x8716dc,
  44 0x871b0c, 46 0x8722d8 (bx lr), 47 0x8722dc, 48 0x873378, 50 0x872454, 51 0x872458, 54 0x872674, 75 0x871e74,
  87 0x872140, 98 0x878e1c, 101 0x878240, 103 0x878dd4, 106 0x878dcc, 113 0x878dc8. Slots 39 / 40 / 0x8718a8 read the
  pack manager 0x6834b4 / 0x683590 (the herd leader, W+0x797e / +0x79ba / +0x7aaf / +0x7b3e / +0x7b3f): Delex swim as a
  group in 4U (S).
**Reactions (cat 10 / 11): 45 tables 0xff0a30..0xff1668.** The GU player 0xa134c has the same op numbers; checked in
both interpreters (4U 0x93188c tables 0x931914 / 0x9319a4, GU 0x9ef3c table 0x9effc, C): op 4 (value: setTargetMode /
rest), 5 (u32 -> float W+0x5a8 / rec+0x568), 0xb (s32 -> float W+0x5bc / rec+0x57c), 0xd (u32 -> 0x90f7cc / 0xbef30), 0x1f (6 floats +
byte +0x24 into the velocity, data copied as is), 0x20 (3 words into the angles), 0x21 / 0x22 (end flags 0x20 / 0x40).
OPEN before the tables can be converted: op 0x11 (a pointer stored at W+0x5a4 / rec+0x564; its data 0xff18fc.. is a
nested record {5, 0x800, table ...}: its reader is not traced in either game), op 0xfd (a switch on the action number
in both, 4U 0x932cd0 / GU 0x9fe7c: the case lists must be compared), movement types 2 / 7 with data in 4U .bss
0x10b76c8 / 0x10b76e0 / 0x10b76f8 / 0x10b7710 (their static initializer not found yet), type 6 curve 0xff0900 (floats,
as is). A generator like monsters/4u/desert_seltas/tools/react_seltas.py is the way (refuse unchecked ops).
**4U calls of the class (0x86fcfc..0x8790xx, 103 distinct targets outside it)**: 74 are named somewhere in the repo
(game.h, em092*, other ports: setMotion 86, setTargetMode 88, 0x9197c0 77, isMotionEnd 64, vertSet 46, 0x91150c 30,
0x911ad0 29, 0x92dc88 27, 0x91b3f4 25, 0x92dd04 23, 0x93e7b4 19 ...); 29 have no GU pair in the repo yet: 0x2fe210,
0x662664, 0x6834b4 (8), 0x683590 (8), 0x683a00, 0x68fbd0 (2), 0x86e2c8 / 0x86e404 / 0x86e62c / 0x86ed54 / 0x86ee5c
(code before the class: a helper object of em062?), 0x910cf8, 0x9124f0 (2), 0x9150fc (2), 0x915d54 (4), 0x917b98,
0x91b0c8 (5), 0x91b3cc (3), 0x91dcc4, 0x922090 (2), 0x922f28, 0x923bdc, 0x927a10, 0x932ed0 (3), 0x940550, 0x942ca4,
0x94cec4, 0xaacdd8 (12, a distance), 0x15f83b4.
**Left for the spawn to go on** (updated 2026-12-12, in this order; phase 5 did step 1 = the pair list, see
"Phase 5": open there 0x932ee4, 0x942ca4, 0x910cf8): (2) the pack kinds (Phase 5 end), then slots 39 / 40 (spawn,
per frame: pack leader, sand state; ~0.5 day); (3) 0x873134 cat 0 and the 6.x / 7.x handlers (~25 handlers, the bulk:
~2 days); (4) sand height on m33 + ground hook (~0.5 day); (5) the reaction tables, ops 0x11 / 0xfd, the .bss
initializer (~1 day); (6) death (~0.5 day); (7) slots 48 / 51 (~0.5 day); (8) effects / sounds per move (~0.5 day).
The older wording: the pair list above; slots 39 / 40 (spawn, per frame: the pack
leader, sand state); 0x873134 (cat 0, idle / swim); the 6.x swim / surface / jump handlers (0x873e70, 0x874148,
0x8745a4 ...), the sand height on m33 (W+0x1c8 / ground hook like seltas_fx.c); the reaction tables (above) and the
death path; slot 48 (attacks: attackdata from phase 3a), slot 51 (AI conditions); effects on the ground (MEF 1004, the
id-5 repeat); then SMALL_PORT_SPAWN on, a performance check with count 99 respawning, a test on quest 648 area 1.

## Phase 3b (superseded by "Phase 4" above): where to start (S: tools/disp4u resolution, not hand-checked)
DTI 0x10b7728 (size 0x8d90), vtable 0xe69084, slot 44 dispatch 0x871b0c; cat 6 sub-dispatcher 0x870e84, cat 7
0x870384 (the class code starts before 0x871000). Own handlers per (cat: nums): 3: 0x872810 (0, 1, 7), 0x872b84 (3),
0x872df4 (5); 6: 0x873e70 (1, 28), 0x874148 (2, 14, 16, 24, 25), 0x8745a4 (11), 0x874748 (4), 0x8749bc (9, 23),
0x874c48 (12), 0x8751dc (13), 0x875310 (15), 0x87575c (20), 0x875be4 (26), 0x875d3c (29, 30), 0x876110 (31),
0x8763ec (33), 0x876718 (35, 36), 0x8768a4 (37), 0x8769f4 (39), 0x876adc (41); 7: 0x873630 (2), 0x8739e8 (7, 8, 10).
Base (uEnemy) handlers: 6/0, 6/6 0x922288; 6/7, 6/8 0x916140; 6/17, 7/0, 7/1 0x91ab1c; 7/3, 7/9 0xb05df4; 7/4
0xaac930; 7/5 0x92dd04 (GU partners via dump/monster_fn_pairs.pkl). Not resolved: 4/111, 5/8, 6/111.
Each handler must be traced (motions, end conditions, the sand-swim state, the leap at a hunter / over the deck, hurt
or not) before the class (module/ems049.c) gets them; then SMALL_PORT_SPAWN on, test on quest 648 area 1.

## Phase 6 (2026-12-13, not played, SMALL_PORT_SPAWN still off): the class slots
module/ems049_slots.c (its head has the field table with the evidence of each pair). Read with tools/dis4u.py at the
vtable 0xe69084's slot addresses; GU slot numbers from monsters/4u/dahren_mohran/module/em092_slots.c's head; field pairs
by grep over the other ports' notes (`grep -rn "W+0x958" monsters/*/*/notes monsters/*/*/module`), not searched anew.
- **The own block is W itself**: 4U's ctor 0x876dec stores W = [this+0xe28] into this+0x8d88, so `[this+0x8d88] + k`
  is W + k for k < 0x30 (C). The earlier notes' "D" block is this; in the port it stays the private DLX_W block.
- Ported (C in 4U; GU side as marked in the file): slot 39 -> 118 (6/32 at spawn, 6/22 for flag 3), slot 40 -> 119
  ("may attack" byte, part flag 0x8000 by W+2, hide), slot 47 -> 129 (W+8 / W+12 timers: 7/5, 6/20, 6/21), slot 48 ->
  130 (the angle W+2: rise / swing by the two timers), slot 51 -> 133 (10 AI conditions), helpers 0x876c2c (pack
  state -> may attack), 0x8718a8 (swim speed 8 .. 17 by the leader's distance and side), 0x8719ec (part, see OPEN).
- **OPEN**, each logged once in game instead of guessed:
  - the pack: dlx_pack_rec() returns "none" (4U's own no-pack path: speed 12.5, no pack attack permission for
    variant 0). 4U kinds 3 / 4 / 5 for em 62 (0x6834b4, C) have no GU kind; the uEnemy base joins / makes the pack
    record around 0x91e7b0..0x91ea00 and the manager 0x684c18..0x690100 runs it (13 callers of 0x6834b4 there): its
    Delex part is not read. Without it a variant-0 Delex never gets W[0] = 1.
    What the pack is in 4U (C, read 2026-12-13 from the ELF with a scratch reader): 0x683608 -> pointer table
    0xf3db2c indexed by the kind -> a 0x24-byte descriptor per kind. Kinds 3 / 4 / 5 (0xf3e4d0 / 0xf3e4f4 / 0xf3e518)
    share the state list 0xf3e4a4 ({6, 0xf3e494}, {0x11, 0xf3e09c}, {0x12, 0xf3e30c}, end 0xff) and carry CODE
    pointers: 0x68cc2c, then 0x68cc7c (kind 3) / 0x68d1d0 (kind 4), then 0x68ed28; the list is followed by 0x68bba0,
    0x68bbe4, 0x68e778. So the Delex pack is its own code inside the manager (about 0x68bba0..0x68ee00, four of the
    13 callers of 0x6834b4 are in it), not a table GU could run under another kind: it must be ported (own estimate
    1 to 2 days) and GU's manager be given the kind (0x62e24 answers 1 for 0x1031 today). 0x683610 is the manager's
    network message reader (record fields +0x4c / +0x48 / +0x13 / +0x14 from a packet): the pack is synced online.
  - 7/2 spits: 4U makes a shell uShell001 kind 84 at motion frame 42 (0x661bec); Delex has no shell port yet, the
    move plays without the projectile (logged).
  - unmapped fields: W+0x79bc, W+0x7993. tools/xref.py finds no reader by its shapes; tools/fieldmap.py needs
    dump/apimap2.pkl, missing on this machine. (W+0x7a3e / 3f -> rec+0x5d2e / 2f by the constant offset of their
    neighbours, S. The 4U stage number W+0x14b: only "the Great Desert = 6" is answered, through the stage alias with
    folder 33; on any other map the stage tests log once.)
  - slot 87: read (file head), no GU slot known.
- **The pack, built 2026-12-13 afternoon (package 0.4.0, not played, spawn still off).** How it was found, so the
  next port skips the search: 4U table 0xf3db2c[kind] -> 0x18-byte descriptor {flags, zone-stage list, 3 words,
  pointer to three callbacks {create, frame, state}} (read from dump/4u/mh4u_v11.elf; mem.bin does not hold .data
  that high). Kind 3 = {0x68bba0, 0x68bbe4, 0x68e778}, 4 = {0x68cc2c, 0x68cc7c, 0x68ed28}, 5 = {0x68cc2c, 0x68d1d0,
  0x68ed28}; callers: 0x6857a4 (create), 0x68fe54 (per frame, from 0x68f4e0), 0x68c4d8 (state set). GU's manager
  (0x62ca4, 0x62e24, 0x63020 ..) has no callbacks, another record middle (+0x1c.. shifted) but the same tail
  (+0x49 / +0x4b), and no Delex kind: the port does NOT use it. module/ems049_pack.c = 4U's driver on own records
  (4U layout) and an own member list; ems049_pack_cb.c = the three kinds; ems049_ai13.c = AI command 0x13 (4U
  0x950348 = GU 0x86970, same body), which em062's table uses (g0 s3) and which would ask GU's manager: entry hook
  dlx_pack_ai13 @0x86970 for our class only. W+0x79bb / bc / bd = rec+0x5ce5 / 6 / 7 (C, from that body).
  What the packs do (C): kind 3 (variant 0): one attacker at a time; calm -> the home wanders zone to zone every
  180 frames; a member in combat rouses the pack; a large monster in the area = hold back 1800 frames; a dead member
  = 50 % per frame to go calm and "scared" (up to 7200 frames). Kind 4 (variant 1): side lane 480 frames, then 60 %
  another lane / 20 % onto the ship's deck / 20 % a far point; always on the side Dah'ren is not. Kind 5: leader only.
  Which kind Dah'ren's quests give (C, 4U quest files read through desert_seltas/tools build_seltas_quest.py
  quest_4u: set record +8 link, +9 area, +10 a, +11 b): both Delex points of m01012 / m02607 are {link 1, area 1,
  a 1, b 1} in all three sets -> spawn byte 3 = 1 -> pack kind 4, the ship pack, group 1. (m01011's Delex, another
  map: {20, 2, 1, 0} = kind 3.) Byte a = 1 everywhere: W+0x797d "== 1 counts as alive" is very likely this byte (S;
  GU rec+0x5cb5 by adjacency, not checked), so the stub's fixed 1 gives 4U's result on these quests.
  OPEN in the pack (updated 2026-12-13 evening, see "Multiplayer" above): per machine (the kind 4 is per machine
  in 4U too; only the kind 3's messages are missing); the spawn table (members that are listed but not on the map
  do not count); W+0x797d is rec+0x5cb5 now, W+0x480 read as 0; 0x91e594 (the base's range
  resolver, GU's would ask GU's manager), 0x6c1a9c area links; zone tables of 4U stages 17 / 18 not embedded; the
  other callers of GU's kind wrapper 0x492d0 (list in ems049_ai13.c) still ask GU's manager for a Delex; the member
  list is cleared in the deleting destructor only (a Delex destroyed another way would leave a stale pointer, G).
- Done later the same day (C unless marked):
  - slot 54 -> 137 (entry action 12/0; position / angles 0 on the Great Desert) and slot 75 -> 168 (joint 200 turned
    about x by the angle W+2).
  - 0x924040 = GU 0xa77b0 (bodies compared), so 0x8719ec (the forced 3/0) is complete.
  - 0x936894, the species' points: em062's emd word 18 holds one table, stage 6 area 1, eight points (read with
    tools/emdata4u.py load_4u; format in Gogmazios em089_act.c). They are in ems049_move.c dlx_936894. Points 6 / 7
    and 7/7's capsule all lie at y 242.7: the ship's deck (S). So 7/7, 7/10 and 6/15 / 6/22 no longer stub.
  - reactions and death (categories 10 / 11): tools/react_delex.py reads 4U's case code and tables and writes
    module/ems049_react.inc; module/ems049_react.c plays them through GU's reaction player 0xa134c. The tool's
    docstring has every op checked in both players. Two entries are not 4U data: op 7 at the end of the death tables
    (GU's death end, S, untested for a small monster) and explicit next actions for numbers 53 / 54 / 55 (4U's own
    targets 10/68, 10/42, 10/43; GU's player would go to 229 / 230 / 231).
  - categories 0 / 3 / 7 (ems049_move.c) and 6 (ems049_act6a.c, ems049_act6b.c): written by helpers from the 4U
    handlers; spot-checked against the disassembly: 0x873134, 0x873630, 0x8711dc, 0x8749bc (all equal).

## Phase 2 (2026-12-11): what was checked and built (C unless marked)
- **Small-only GU tables by em number** (module/small_port.c head has the addresses): resident small-monster records
  (em_resident_dtbase, 4 searchers; 0x69008 returns NULL for an unknown em and its 4 callers read through it = a
  crash once a Delex group times a respawn): searched as the donor Zamite's (hooks small_res_a..d; G: Zamite's times,
  4U has no such file). sSoundControl 0x4ed8b0 small table: 51 entries, em 0x31 inside (the common value). 0x4f1974
  small byte table: 49 entries, em 0x31 reads the next table's first byte = 0 (no offset, as most small ems). The other
  framework em compares with the small flag: single-em tests / bounded switches. questData +0xA5: quest-level stat rows,
  not per em (S, quest4u.py docstring). Preload: 0x3aad08 lists the ESL's distinct IDs (no bound in code; the quest
  builder asserts <= 6) -> 0x6a0988 -> arc request + registry CRO acquire 0x4ed9c (donor's CRO): no em table.
- **Guard**: a small port that cannot spawn (not installed, or SMALL_PORT_SPAWN off) gets no arc request (main.c
  em_arc_request_c returns at once; all four callers ignore the result) and no spawn (hook small_spawn @0x5fa14 returns
  0, GU's own "nothing spawned" for its 7 callers). So the Dah'ren quests load and run without Delex.
- **Names**: 4U emName[62] = "Delex" in all five 4U languages (German too); chT / chS: PLACEHOLDER "Delex" in
  lang/zh_TW.toml / zh_CN.toml (user / maintainer to choose; no Chinese release names it, none invented).
- Not done in phase 2: no ui_icon / icon_4u (donor's cell), no Notes entry, no 4U data (emd / etd), AI, effects,
  sounds, carves.

## Phase 3 (item 1 done as phase 3a above; 2 and 3 open)
1. Arc completeness before SMALL_PORT_SPAWN may go on: every field a small class reads (XFS, cmd_tbl, attack / hit /
   body data, dtbase / dttune / dtbparts on Zamite ems044_00, area files, sounds, effects, hagi); a spawned Delex with
   -1 fields would read no dtbase (the large ports' crash 0x71284).
2. 4U uEm062 behaviour (list below), the jump over the deck, reactions, death, carves (4U Delex materials vs GU items).
3. Then: SMALL_PORT_SPAWN on by default, a test in game (Dah'ren quest 648, area 1).

## How GU runs small monsters (C unless marked, 2026-12-11)
- **ID**: u16 `(small << 12) | (variant << 8) | em` (decoder 0x4ecf8, notes/registry.md). GU's small IDs: 0x1001..0x1030
  (with gaps) and the dummies 0x1064..0x106a, registry indexes 71..111 plus 0x1011 / 0x1016 at 135 / 136 (pairs
  0x1597ea4). Small em numbers are their own number space (small em 1 = Aptonoth, large em 1 = Rathian): GU code keeps
  them apart by bit 12 / the small flag +0xb5f7.
- **Registry**: the same tables as the large monsters (DTI 0x1731e2c, CRO 0x1732050, FILES 0x1732a68, FLAGS, ICON,
  u16), the same id <-> index search 0x50b64 / 0x50bdc. So the core's relocated registry (module/build.py REG_TABLES)
  serves a small entry unchanged: one more index, one more pair.
- **Class**: one class per small family, uEmsNNN_00 (names from 0x15529c8), each made by the same static setup as
  the large ones: MtDTI ctor 0x7aedcc(dti, name, DTI_uFestaEnemy (r4 = 0x18533f8, loaded at 0x4f16c), 0xcad0, ...)
  (0x4fc40.. for uEms001_00). No small base class: GU has no generic small-monster behaviour a new class could inherit,
  so Delex's behaviour is a port of 4U's uEm062, like Dah'ren's uEm046. Several indexes share a class (DTI table:
  the same DTI at 79 / 80 / 81 / 85, at 77 / 78, at 71 / 84 / 98).
- **Arc**: kind 48, path builder 0x15339c: `enemy\ems%03d_%02d` for a small ID -> `nativeNX/arc/enemy/ems049_00.arc`
  for 0x1031. Its layout is a large arc's (ems009_00.arc: mod / mot / sound / effect pel+psl / hit_data / body_data /
  dt_base / dt_tune / dtbparts / cmd_tbl / area_link / area_eat / map_info / area_select / area_patrol / hagi s0..s4),
  so the 51-field manifest (FILES) and the core's file_id hook work as for a large port.
- **Factory**: em_create 0x4ebcc -> setup 0x6fb14 (+0xb5f7 = small flag); quest spawns from 0x5d728 with serials
  0x2710 and up for small monsters (notes/enemy-class.md).
- **Quest sets**: small monsters come from the quest's emSetList (`quest\zako\emSetList\z_m..`, monsters/4u/desert_seltas/
  tools/build_seltas_quest.py esl_4u: {u16 ID, u8 count, ..., area, pos, angle}); 4U's count 255 = GU 99 (respawning).
- **Arc preload**: up to five distinct small IDs per quest are requested one by one, kind 48 through 0x15334c
  (callers 0x3b512c and 0x3a4694, list at +4, count +0x22), each with the registry CRO acquire 0x4ed9c (S: the list
  is the quest's small species; where it is filled is not traced). The large-monster prep 0x68a70 (core hook
  quest_prep) is not on this path.
- **Small-only tables** (open, phase 2): `enemy\resident\em_resident_dtbase` (resident.arc, small IDs only: `tst id,
  #0x1000`, notes/api-map.md), questData +0xA5 small-monster tables (tools/quest4u.py). Whether any of them is indexed
  by the small em number with a bound below 0x31 is NOT checked: the first thing of phase 2.

## Design: what a small port reuses, and what the core lacks
Reused as is: the registry relocation, the class pattern (em092.c), file IDs + manifest (FILE section), the data file,
names (TXTA monsterName), Notes, carves (hagi), sound / effect / data converters (Dah'ren's builder steps).
Missing in the core (the phase-1 list; phase 2 did 1..5 and 6 without Notes / icon, see "Phase 2" above; 4 took the
hook, plus no `requires`: Dah'ren needs no Delex, the core drops its records):
1. tools/alloc.py `check`: a [[monster]] em_id with bit 12 is a small ID (today it reads 0x1031 as "variant 0x10 of em
   0x31" and fails); its em byte must not be a GU small one (check_reserved has the rule); no mapicon_class needed
   (GU shows no small monster on the map, S).
2. module/port.c `port_installed`: the arc name is `ems%03d_%02d` for a small ID (today `em%03d_%02d` with variant 16).
3. module/build.py: `reg_mapicon` (by em number) left alone for a small ID; `notes.c GUEST_KEY` assert already wants
   em_id < 0x1000 only for guests.
4. Spawning without a stand-in: a large port's quest names a GU stand-in that the core swaps while the port is
   installed (main.c standin_swap). A small one has no GU stand-in; its ESL records must name Delex only when Delex is
   installed: either the Dah'ren quests' ESL carries the 2 points and a core hook drops small set records of a port
   that is not installed (the safe way: no missing-arc load), or the Dah'ren package `requires` delex (installer only:
   a hand install could still miss the arc). Proposal: the hook (ESL record filter), plus `requires`.
5. The preload list (five small species): make sure Delex is one of them (count the quest's species: Dah'ren's
   quests have few small monsters, S) and that the CRO acquire takes the donor's CRO name (reg_cro from donor_index).
6. Entry keys at activation: registry_index 171, name_entry 278 (appended), notes_entry 146 (if Delex gets a Notes
   entry: GU small monsters have Notes pages, S), donor_index = a GU small index whose class files fit (area files,
   dtbparts), save = "lease" (hunt counts: small kills are tallied too, notes/save-store.md), ui_icon + icon_4u (4U
   cmn_micon cell of Delex: not looked up), package class "Piscine Wyvern" (GU's own class name, checked by release.py).
   Chinese name: none known (4U had no Chinese release): ask the user / maintainer before the name step.

## Phase 2 (estimate: about the size of a large port's behaviour, 1.5 to 3 working days)
- 4U class uEm062: code 0x871000..0x879400 (~8,500 lines, 26 own vtable slots, dti.pkl size 0x8d90 parent uEnemy, C):
  its action dispatch (4U slot 44), think (AI table em062_cmd: tools/emc.py), sand swim, the leap out of the sand toward
  a hunter (over the deck: S, its code calls nothing of the stage / ship, C), whether a leap hurts (not traced), its
  reactions (flinch, death, carve state), slot 40 frame. tools/aiclosure.py on em062_cmd lists the native actions.
- Data: emd / etd of em062 are in em_data.arc (load_4u works, C): attackdata, hitsize, bodydata, XFS; dtbase / dttune
  on a GU small donor (tools/dt_convert.py: never run on a small class yet).
- Effects: its MEF em062_0 (common qe / cm effects; no own EFL in em062.arc, C), sounds (call / bank / request + 31
  waves, tools/snd4u2gu.py), carves (4U hagi of em062 -> hagi s0..s4, its materials: GU has Delex' items? to check).
- Spawn: core changes 1..5 above, the 2 ESL points in all six Dah'ren quests (build_em092_quest.py: zmap gets 62 ->
  0x1031), test in game.
