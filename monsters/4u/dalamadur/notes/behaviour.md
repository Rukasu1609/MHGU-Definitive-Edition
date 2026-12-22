# Dalamadur behaviour port (goals D2-D8)

4U = MH4U v1.1, GU = MHGU 1.4. Released as Dalamadur 1.0.0 / core 1.5.0 (with Gogmazios 1.1.1: the body data capsule
fix). Facts are read in code unless marked "inferred" (strong reading, not proven) or "guess". Framework:
notes/port.md (GU action model), Gogmazios' em089_act.c (the model). Analysis tools in dump/scratch/dalamadur-session/:
d4.py (4U disassembly with literals, jump tables, names.txt), rxgen.py (reaction tables), callees.py / fnlist.py
(inventories), workread.py (readers of a work-struct field), callee-map.md (4U -> GU table for the 66 real callees,
with confidence).

Class ranges: head uEm024 0x76c700..0x776290 (0x75db78..0x76c6ff is uEm023, 0x776290.. uEm025); tail uEm083
..0x8a3160 (then uEm088).

## Files (monsters/4u/dalamadur/module)
| file | 4U source | content |
|---|---|---|
| em090.h | - | fields, framework API, the 4U -> GU mappings used by both halves |
| dala.c | slot 89 0x76c700 / 0x89fab8 | framework (begin / chain / end / AI gate), partner, shared HP, paint, attack kind, death sync |
| em090_act.c | uEm024 slots 44 / 47 / 51 / 40 (part) | head: cat 0 / 1 / 2, action start (warp, meteors stub, rage end, HP floor), AI conditions, timers |
| em090_act7.c | 0x771e60.. | head category 7 |
| em091_act.c | uEm083 slots 44 / 47 / 51 / 40 | tail: every action, follow table, action start, AI conditions, rage copy |
| dala_react.c | 0x772838 / 0x8a1bf8 + cat 11 | reactions through GU's sequence player 0xa134c, tables converted |
| dala_parts.c | slot 48 0x773304 / 0x8a1fec | hitzones, rec+0x3b4 flags, body attacks per motion, shakes, visibility rows, tail sever |
| dala_walk.c | slot 48 set rule + 0x94cd6c | walk pieces as sCollision ground (as em084 / em012) |
| dala_stage.c | 0x6c3400 / 0x6c3b94 / 0x7731a4 | arena breaks through GU's KowareObj command 0, stage-8 rage hold |
| dala_meteor.c / .h | 0x77274c / 0x772ac4 / slot 40, uShell029 | meteor machine and the GU meteor shell class |
| dala_shell001.c / dala_shell003.c | uShell001 / uShell003 | fireball impacts, impact blasts |
| dala_efx.c / .h | 0x76d77c / 0x89ffe0 / 0x8a27d0 / 0xc7cf18 / 0xc0819c | code-posted effects (PEL ids 2800..2911) |
| dala_break.c | 0x944e80 (break adder 0x9453b0), emd word 32 | dtbparts break records (both halves), break-count log |
| dala_psl.c | cMhMotionEffect 0x39170c (GU slot 75 0x70028) | log of the motion (PSL) effect posts and their stop; render-flag mask bits |
| dala_head25.c | head slot 77 0x774aa8, 0x689c08 | heat zone pulse + core hooks dala_heat_zone / dala_map_pos, 10/114 attack |
| dala_mat.c | head slot 39 0x76d668, slot 50 0x7746f0 | material animations (breath / usually / anger / death) |
| dala_join.c | - | the tail's bone 0 = the head's every frame |
| dala_carve.c | 0x926044, slot 48 0x773cc8 | carve records and points, carcass lock |
| dala_shah.c | 0x7753f4 / 0x7756d4 / 0x775f2c | Shah crimson parts and fire zones |
| dala_look.c | 0x9104b8 | look system |
| dala_ai.c | - | AI conditions, AI log |

GU vtable slots overridden by both halves: 1, 5, 38 (hit landed), 75 (PSL post), 118 (spawn), 119 (state), 125
(actions), 129 (action start), 130 (parts), 133 (AI conditions), 140 (= 4U 57), 143 (= 4U 60), 168 (walk), 175 (= 4U
82), 171 / 172 (= 4U 78 / 79), 209 (hit candidate), 240 (paint), 247 (end = 4U slot 89), 253 (AI gate), 264 (carve).

## Mappings (beyond game.h)
| 4U | GU | what | basis |
|---|---|---|---|
| 0x941dbc / 0x94a50c | 0xb0a30 / 0xb0a6c | at frame (impl r2 = 0 / 1) | code (same thunks into 0x727d0) |
| 0x93906c | 0xb0a60 | motionCheck with impl r2 = 1 | code |
| 0x920058 | GU 0xaff48 (inlined: setMotionEx unless the motion plays) | | code |
| 0x92b178 | 0x76a58 (setAction mode 1) | 4U tail follow chain; port uses setActionNext (MP replay) | code / design |
| 0x914dfc | 0x7df94 = attackEx(slot, idx, 0) | | code |
| 0x9197c0 | 0xa134c | reaction-sequence player; ops 3 (timer) and 0x3a identical | code |
| W+468 | rec+0x1bc | per-action timer (op 3 writes it in both players) | code |
| W+0x150 + W+0x198 | rec+0x0 + rec+0x40 | warp pair (GU 0xe2fd28 / 0xe30164 write both) | code |
| W+0x3f8 | rec+0x380 | HP floor ratio of setHP 0x9a764 | code (GU) / inferred (pairing) |
| W+0x42c | rec+0x3b4 | detached / state bits (bit 0 tail severed, 0x91a884 = GU 0xa3cb0) | inferred |
| W+0x530 / 0x93399c / 0x91ad80 | rec+0x518 / 0xbce6c / 0xbd128 | rage byte / set / calm | code / code / inferred |
| 0x91b268 | 0xbd114 (rec+0x521 = 2) | stage-8 hold while k00 stands | code |
| 0x91b158 | 0xbcb9c(this, 1) | battle state engaged at spawn | inferred |
| 0x92213c | 0xbd650 (rec+0x5d02 = 1, +0x5d00 = v) | cond-0 visibility (group 23) | inferred |
| 0x910c6c | 0xc24d8(this, joint, id, 0) | camera shake at a joint | code (Gogmazios) |
| 0x922cd8 / 0x93c6c8 | 0x7fcbc / 0xc0410 | rec+0x36b = 1 / rec+0x3a2 = 2 per frame in the moves | code (game.h) |
| 0xb052c4 | 0x72708 | timer up (work+4 action time, work+8 placement time) | inferred |
| 0x6c3400 / 0x6c3b94 | KowareObj command 0 (0x514f9c) / action byte +0x185 | arena break / broken | code |
| 0x68fd44 | module registry (dala_register_half) | partner lookup | design |
| 0x910650 | slot 240 base 0xc0908 on both halves | paint | code |
| 0x911cc8 + 40 * i + 0x19 | k_atk_kind[] (dala.c) | attack kind noted at work+0x58 / +0x5c | data |
| 0x661d18 | request 0x48c4f0 (shell 0x122) | tremor (tail 7.0): not wired yet | code |
| 0x9175a8 / 0x955478 | 0x76e8c / 0x7b5f8 (groundSnap) | | code |
| 0x2fcc50 | 0x4efd74 | sound ids 215 / 216, Shah only | code |
| 0xb054e0 | layer1SetWeight 0x726dc | | code |
| W+356 / W+412 | rec+0x14 / rec+0x44 | | code |

## Multiplayer
- Every handler runs on every machine (GU replays actions); AI, HP writes only on the controller.
- Tail follow: GU setActionNext starts the action on the controller and queues a local replay elsewhere.
- Arena breaks: every machine breaks its own kobj at the 4U frame; GU's command returns when the action already plays
  and broadcasts it when online, so one break per machine.
- Shared HP: the head's controller applies both halves' HP losses to both (dala_hp_sync); others never write HP.
- Walk pieces / visibility: every machine computes them from the replayed motion, placement, ranks and rage.
- Meteors: 4U posts them on every machine (no controller gate, local shell manager), kept. W+0x1d2 = GU this+0x73e8,
  the action's random u16 (setAction draws it and the action packet carries it; GU 0x76560 / packet +0x73ee), so every
  machine computes the same pattern.
- Remote hunters on the body get 4U's partner window (-300 - 50 g on em024 / em083).

## Head-tail join
4U motion 1 has a bone-0 track (-2282.1, 1644.4, -1488.2 + rotation), motion 101 none: the tail's root is joined to
the head. 4U's tail motions are authored in the head's bone-0 frame. dala_join.c (class-study.md "Where the body is
cut") copies the head's bone 0 to the tail's every frame. Log "dalaport: join copy|world head mot .. tail mot .. j0
head .. tail .. gap N" (gap ~0 = no lag). Verified in game: gap 0, tail motion frame = head's or one behind.

The tail runs its own AI and motions while the head does something else (head 1/53 with tail 7/1); both share bone
0. This is 4U's two-half design, not a bug.

## Targeting (head sensor)
op01 00 00 00 00 -> 0x862cc -> setTarget 0xc6e14 -> 0xc5b14 takes only hunters set in the noticed mask ai+0x24d, which
the sensor 0xc3144 sets (area match, then 0xc3d08: eye near radius > distance, or the vision cone). The eye record
(dttune +0x78, index ai+0x249, GU 0x71144) was Kushala's (bone 3, near 400); on Dalamadur bone 3 is a head-chain
segment, so the head never got a target. 4U etd word 9 = the sensor table: em024 / em083 / em110 / em111 all {bone 0,
50000, 50000, 10000, 10000, angles 0x8000 / 0x4000}: 4U Dalamadur notices the hunter anywhere. GU record = 4U record +
two u16 0 after the bone (64 records of the shared monsters: bone 63 / range 61 equal). tools/dt_convert.py RECORDS,
opt-in `build ... --sensor` (Dalamadur's dt step; Gogmazios' files unchanged: it keeps Kushala's eye). The tail root
has no op01; GU's generic targeting gives it a target. Verified in game.

## Sound
GU's own arcs (em024_00 / em001_00 / em071_00) store waves -> bank -> request. A request before its bank and waves
gives no sound at all. build_dalamadur_arc.py ranks waves 4, bank 5, request 6 after everything else. Verified in
game.

## Height and ground snap
Both objects stand at (0, 0, 0) (4U: spawn point (0, 0, 0), build_dalamadur_quest.py). GU's ground probe 0xbdf1c /
adjust 0xbe010 move enemies onto the ground unless rec+0x5cd5 is set; Ahtal-Ka / Ahtal-Neset set it every frame in
slot 119. Port: REC_NO_GROUND every frame (dala_state_frame) + y = 0 at both spawn setups. Without it the head / torso
stood too high, and the body dropped low on the peak after an arena break (GU dropping the object when the surface
under the origin broke, inferred) with one- or two-frame animation glitches during arena breaks. Log "dalaport: obj
head|tail at x y z action .. motion .. mode .." on every move over 10 units (should stay 0 0 0). Verified in game.

## Skin and materials
- Cause of the patterned skin (verified by A/B in game): build_speartip.py filter_4u_only had switched off GU's monster
  light EM02-InfiniteLight (4U's arena has only EM01 / EM03). With it on, the skin is right; the arena keeps it on.
- Material changes made while the cause was unknown, kept: solid_sphere fSpecularColor (0.7, 0.3, 0.3) (em019's red
  tint) -> (0.5, 0.5, 0.5) (a real fix); 'solid' / 'solid_at' fReflectiveColor 0 (4U em024 / em110 have no
  environment map on any material, bMaterialStdEnvMap 0; GU's 'solid' template (em030) reflects a cube map at 0.1);
  solid_sphere only when iMaterialStdSpecularColorType == 2; tSpecularMap = BM for every material, no '+A' textures
  packed (as Capcom's GU Kushala: same 4U ints, same dark albedo).
- Body sheen: 4U 'E1' bodies with an extend map (body1 / body2, Shah also body4_nm / body5_nm) -> template 'solid_e1'
  = Capcom's GU Kushala em024_00_tail mat 0 (same 4U preset: tSphereMap = the 4U extend map, tSpecularMap = the BM,
  Capcom's specular / reflection kept). 'alpha' (alpha-tested, also E1 + extend map) keeps solid_at: no alpha-tested
  Capcom E1 template picked yet. Built, not verified in game.
- Material animations (dala_mat.c; head spawn 0x76d668 + 0x7746f0, 4U 0xcfba14 / 0x636b64 = GU 0xb0bb0c / 0xb0cab0):
  materials of type 1 (m01 eyes) "breath" / "anger" / "death", type 2 (m02 inner) "usually" / "anger" ("anger" when
  enraged, "death" when dead). The GU counterpart of 0x1a4814 is unknown.

## Meteors (dala_meteor.c / .h)
- Set-up 0x77274c (dala_meteor_set), reset 0x772ac4, the slot-40 machine (dala_meteor_frame; pattern / centre tables
  recovered by emulating static init 0xd25968). Kind 7 falls round a fixed 4U centre (table 0xfdc964).
- uShell029 as GU class uShellDala029 (init 0xc7cedc, frame 0xc7d268, kill 0xc7da24; a copy of the request
  0x48c4f0; lifetime 180, fall speed 90 / 70, map segment test, sounds 204 / 205 / 210 / 213).
- Pace: every Dalamadur shell steps by its own +28 (1.0 per 60 Hz tick; the monster's 0.5, Gogmazios' finding). 4U's
  code puts the shells on the monster's clock (line 18, every line scale 1.0, global step in 60-fps frames; inferred)
  = 100 % (kind 4: 9300 in 2.19 s, about 2 s from sky to impact as in 4U footage). Shipped at 75 % (a guess between
  50 and 100 from 4U memory): switch DALA_METEOR_PACE_PCT, meteor shell only. The 4U monster's own pace was not traced
  to the frame (its motions play at 60 / s in the port). Ruled out: a real-time clock (quest countdown x 30 / target
  fps) made them 2x slower.
- Blast placement: world-position posts (dala_efx_post_at) leave req+0xd0 empty, GU fills the owner's model, and the
  place-once record lands at the head's origin (inferred). So the blast (dala_shell003.c) and the fireball impacts
  (dala_shell001.c) post on their own shell (4U posts from the shell). Gogmazios' em089_efx.c world posts may share
  the bug (not changed).
- Impact effect lifetime: the blast's effect is attached to the blast shell (it reads its target every frame), and
  the shell dies with its 14-frame attack window (0.225 s), which stopped the effect. 4U's kill 0xc5598c releases the
  effect through 0xc470dc, which calls the effect's own end (vt+0x70 / +0x40 by its mode +0x118) rather than deleting
  it with the shell. dala_shell003.c s003_slot_kill / s003_dying: stop, attack slots off, base kill once the effect
  is dead (forced after 300 frames). Log "dalaport: blast N: effect ended F frames after the window". Also covers the
  burn steps' 112 / 159 blasts (em024_001). The meteor's own attached effect (2900) has the same deferred kill
  (shell_slot_kill).
- Reset at death: 4U resets the machine in head slot 52 0x773128, called by the base death path 0x9263a4 (0x926f04)
  -> dala_meteor_reset + work+0x3c = 0 at the category-11 action start. Verified in game.
- Placeholder hit data: Kushala's shell family (file 0x8a02, row 175), powers 80 / 100 instead of 60 / 45. A proper
  family needs HDS from 4U 0x102dff0 + 40 i (i 2..5) and HTS volume 2 at 0x102df8c (sphere, bone 1001, r 270).
- The attached effect (0xc0a2f8 group 35 / Shah 81, element 3) = PEL 2900 (item 3); the shell waits for it to end
  before it dies (Gogmazios' deferred kill, forced after 300 frames).
- Stubbed: the impact blast variants (0x663220 -> uShell003 type 3, subtypes 113 / 126 / 160 / 162); the mining point
  (kinds 3 / 6 -> uShell038 0x6626e8: a 4U gathering node via 0x9357ec for 1800 frames; no GU runtime gather-node API
  found). Not wired: 0x772ac4's other caller 0x773128 (head vtable 0xe66cf0), Shah's effect expiry loop 0x76de94.
- Open: meteor kinds 0 / 1 start-up.

## Other shells
uShell016 (0x6620c4, subtypes 21 / 39 Shah; Gogmazios' em089_shell016.c), uShell005 tremor (0x661d18 -> GU
0x48c4f0), 0x77250c's shell (via 0x661bec, kinds 24 / 25, Shah 88 / 89), uShell003 (impact blasts, tail),
uShell015. Shah fireballs: kind 88 (raging) -> burn sequence, 89 -> blast 161 only (4U data).

## Death, carcass and carving
- Category-11 tables: GU's end with op 7 before 0xff (Kushala 11/0 0x17bb4e8 {0x312, op 7, 0xff}; Gogmazios never
  reached 12/255 without it); 4U's are {motion, 0xff}. op 7 is added to T_fdcaa4 / T_ff5e18 (dala_react.c); without it
  the head stays in 11/0.
- Death trigger (both games): only the damage update starts a death (GU 0x97ddc controller-only: rec+0x5d66 test
  0x98be4, HP <= 0 0x98cbc, rec+0x3ae = 1 0x99134, chooser 0x9b2bc -> 0x76afc 11/n; 4U 0x920a24 / W+0x426 /
  0x92c0a4); dala_hp_sync's setHP(0) never runs it. How 4U kills em083 itself is not found (pool HP = 0 on both
  halves 0x9201cc). Port: dala_death_sync (dala.c, head slot 119): once one half is in 11 / 12-255, the other's
  controller sets HP 0, floor off, rec+0x5d66 = 1 (GU's own death path), fallback 0x76afc(11, 0) after 60 frames.
  Logs: "dalaport: death head|tail 11/N motion ..", "death sync ..", "death head|tail reached 12/255". The tail has
  been seen dying only through the 60-frame fallback; "reached 12/255" is logged from the head's slot 119, which may
  not run for a corpse.
- Carcass: 12/255 is the body going away, not the carcass. GU's reaction player end (0xa16d4) runs a step machine on
  rec+0x550 in 11/0: step 0 (0xa1734) carcass timer rec+0x1bc + vt slot 264 (base 0xac6c4) -> 0xaba9c carve point ->
  rec+0x5d38; step 1 = the carcass; 1->2 releases (0xac898); 2->3 motion fade; 3->4 = 12/255.
- Carve records: from the dtbparts carve records (obj+0x6c, count +0x8e, 12 B {kind, carves, u16, f32 radius, u8,
  joint, u8, u8}). Kushala's placeholders {0, 4, 600, joint 255} put the point at the object position (0, 0, 0) inside
  the spire. 4U (table 0x1003bec, 0x926044): head 4 carves r 1200 joint 5, tail 4 / 1700 / joint 101, severed tail 1
  / 350 / 255. dala_carve.c installs them + slot 264 per half. Logs: "carve records ..", "carve head|tail point ..",
  "carcass head|tail ..".
- Carve point height: the point's y is the stage floor under the joint (deviation: 4U's W+0x624 for an origin-held
  object is unknown). mapSegment takes (end, start): the working callers pass the lower point first.
- Head point: joint 5 rows * (80, 150, 200) + row 3 (4U slot 48 0x773cc8; placed once, the dead head is frozen; y =
  floor).
- Tail point: 0xaba9c takes x / z from 0xc1708(this, joint), the instance's own joint (0xabbb0), so the tail's point
  sits at its rest-pose joint 101. dala_carve.c moves the created point (manager *0x1889ec0 +0x24, 128 x 128 B, handle
  s16 +0x4c) to the head's joint 101 x / z. Log: "carve tail point N: moved, GU x / z .. -> ..".
- Carcass lock (dala_carcass_lock): snapshots the joint locals, look angles and object transform at the first carcass
  frame and writes them back every frame after (slot 168); the jump log reports > 20 once the pose is locked.
- Slope fit: GU's slope fit (dtbase +0x7c) kept from the donor Kushala (joints 101 and 140; 101 is an ancestor of
  102..107 -> 5, set up by 0xc1d88, eased by 0xa8724 `angle += (target - angle) >> 3`, applied by the joint callback
  0xab1a0) moved the corpse's head (~600 with a 7/8 ratio a frame). 4U Dalamadur has none: emd word 40 = 0 in all four
  halves; word 40 is the slope fit (4U em001 word 40 == GU em001_00 +0x7c). tools/dt_convert.py ABSENT drops it.
- Severed tail position: spawnCutPart 0xc2330 with a NULL position uses the object position + 20, the piece settles
  there (ground +-350, 0x74388) and the severed tail's carve point uses it (0xabbc8). The port passes the floor under
  joint 157 (else 156 .. 140), dala_parts.c.

## Post-death effects and PSL end mode
- The death motion 0x33d slot 7 = MEF 253 (em024_012 element 1 = the three blue-violet billboards, joint 6 + (0, 600,
  500), scale 7, frames 35-72, MEF slot mode 1). Placed once at frame 35, its EFL loops, so it outlived the frozen
  motion as a fire at the dead head's mouth.
- 4U: MEF byte 1 = slot mode; 0x391b50 tracks mode-1 posts in 4 slots, 0x39170c clears their active flags each frame,
  0x391a18 re-sets them while the event bit is on, 0x390b40 kills (0xc470dc) a mode-1 effect left inactive = it dies
  at its range end.
- GU: the PSL player 0x31d218 / 0x31d530 hands each post &ctl[slot] (effect +0x194) and pulses bit 2 on the run's
  falling edge (slot 8 0x31d200), 4 on a motion change, 8 on a wrap; a frozen motion returns early; 0x329668 latches
  them (+0x198 / +0x199 / +0x19a); 0x329dbc: record +0x3a end mode 0 stops on 4 / 8 only, end mode 1 on 2 / 4 (a
  finished one goes to state 3, run as state 0: replayed until the stop, inferred).
- Corpus (72 GU enemy arcs, inferred rule): runs > 5 frames end mode 1 in 2130 / 2213, 1-frame runs end mode 0 in
  6795 / 6859; Dalamadur's slot-1 records are exactly its multi-frame runs.
- Fix: build_dalamadur_arc.py pel_slot_end: list-1 records of MEF slot mode 1 (_0 and _1: LMT events name both, 4U
  0x391a18) -> end mode 1 (41 records em090_00u, 53 em090_01u; only the PEL entries change, 1 byte per record). This
  also ends the breath / beam effects at their range end instead of the motion end (4U behaviour). Verified in log:
  MEF 253 posted at 0x33d frame 35, stop latch at 73, dead by 105; record +0x36 = 3 (a follow mode, 0x32a548; inferred
  to follow joint 6). 4U shows a blue-violet glow at the mouth for ~1 s that follows the head: to confirm at a kill.
- The permanent beam after death: the beam ends on "owner motion changed" or life (drained by the owner's motion step);
  the death plays 0x329 (cat-11 table) and the dead body stops -> the beam ends on owner category 11 (deviation).
- dala_psl.c (slot 75 = PSL post 0x70028) logs "psl post" (deaths, end-mode-1 posts) and "psl fx" (state / stop
  latches, end).
- Gogmazios has the same latent issue (12 slot-mode-1 MEF ids with end mode 0; not changed, tools/efl4u2gu.py
  proposal).

## Code-posted effects (dala_efx.c)
Build: build_dalamadur_arc.py effects() adds the records, efl4u2gu.py pel_record takes per-record `follow` /
`colour`. 4U names the file with no MEF record: the flat table 0xef895c[group][element] (0xc0a2f8 / 0xc088d8 requests)
or uEffect002's id table 0xfd0b94 {u8 group, u8 element} (28 -> cm000_002; the table also gives Gogmazios' /
Zamtrios' known ids). PEL ids (both PELs, the tails post their head's, manifest field 17 shared):

| id | EFL | joint | offset | scale | k | 4U |
|---|---|---|---|---|---|---|
| 2800 / 2801 | cm000_002 | 200 / 5 | (3850, -945, -805) / (0, 500, 1000) | 8 | 2 | head spawn 0x76d77c, offsets from static init 0xd25968 |
| 2802 | cm000_002 | 142 | (970, -110, 865) | 8 | 2 | tail spawn 0x89ffe0, static init 0xd2a860 |
| 2900 | em024_003 / em110_003 | -1 (shell) | 0 | 1 | -1 | uShell029 init 0xc7cf18, table 0x102e124 |
| 2910 / 2911 | qe013_002, colour (120, 85, 80) / (143, 76, 58) | 157 | (0, 0, -950) | 4.5 | -1 | tail 10/114 0x8a27d0, 0xc48378 by em 83 / 111 |
| 2930 | em024_005 | shell | | | | meteor blast (uShell003 126) |
| 2960 / 2961 | em024_016 / em110_016 | 4 / 101 | (0, -500, 1100) / (500, 1300, -700) | | | heat aura uMhEftCtrl004 |
| 2970..2975 | em110_200 / 203 / 204 | world | | | | Shah fire zones |

- All with the follow tail (PEL_TAIL_PREV: a guess for joints, shown by test only for shells).
- The tail smoke keeps 4U's local-player-area gate and is stopped after 120 frames (qe013_002 loops in GU, Gogmazios'
  deviation). 4U's 0x94e39c(this, 0, 0, &point) before the tail smoke (point (1784, 232, 2397) / placement 1 (-1080,
  641, 3750)) is not ported.
- Heat aura: uMhEftCtrl004 0x326a6c posts em024_016 / em110_016 (group 35 / 81 element 14) with element mask 8 / 16
  at joint 4 offset (0, -500, 1100) or joint 101 offset (500, 1300, -700); sibling 0x326c40 reads work+0x54. Posted
  as PEL 2960 / 2961 (dala_efx_heat). Head slot 30 (0x76c77c) drops the work+0x68 effect controller once its unit is
  no longer alive; dala_efx_heat does the same for its handle.
- Open: the scale 8 of cm000_002 vs the model scale (Gogmazios' uEffect002 came out 2.5x too big through the monster:
  check in game); the radial blur 0xc0819c (1.3-1.11 / 2.x, joint 5: logged, no calibrated GU blur, as Gogmazios'
  roar).

### Walk arrows (cm000_002, uEffect002 28)
- 4U (slot 77 ends): head (work+0x60 / +0x64) shown when 0x19fbf0 ([0xfb5edc]+0x2b test) is 0, the action is
  1/{0,3,6,9,50,53,60,61,63,71,84} or 7/{0..4,60,61,86} AND head part 0 ranks >= 1; tail (work+4) the same without
  the part test, actions 1/{0,3,6,50}, 7/{0..3,60,61}; the head's work+0x68 controller follows the action test. 4U's
  walk rule adds joint 5 (the head) only once part 0 is broken, the same condition as the head arrows.
- Port: dala_efx_arrows_frame (both halves, slot 119; log "dalaport: arrows") follows the 4U rule;
  dala_efx_body_walk stops them on every walk-set change (0 = stopped). The 0x19fbf0 draw test has no GU counterpart
  (always drawn). 4U slot 41 also hides them; its caller is not traced.

## Render flag this+0xca8
The motion-effect component this+0xc78 reads it (+0x30) and posts a MEF record with byte 0 = b only while bit b is set
(notes/porting-guide.md "MEF byte 0 gates the post"). Slot 77's table 0x775030 (by motion and highest broken piece)
and the attacks' 0x800 / 0x1000 / 0x4000 (7.40 picks by the ground probe 0x2b9fa8) decide which crag and charge
records play: dala_psl.c mask_bits through the core gate module/b0gate.c.

## Head category 7 (em090_act7.c)
Translated in full, spot-checked against 0x76ec80. Stubs (logged): the shell post 0x77250c (via 0x661bec, kinds 24 /
25, Shah 88 / 89), the quake post 0x6620c4 (subtype 21, Shah 39). Own translation without GU twin: the aim weight
0x948800 (layer-1 weight of 7.21 / 7.23 / 7.40 / 7.87, target slot rec+464, atan2 as em089_aim.c). The cond-7 state
word is 4U W+0x7a14.

## Look system (dala_look.c)
- 4U per-frame 0x9104b8 (from the base update 0x94d5f4, after slot 75) = GU 0xa79f8 (from 0xae218, after slot 168;
  same order of calls). GU keeps the fields on the object, 4U in the record: W+0x79d0 mode -> this+0x7548 (0 off, 2
  skip, 3 = the tables below), W+0x79d1 fixed-origin flag -> 0x7549, W+0x79e8 fixed origin -> 0x7550, W+0x79d8 look
  point -> 0x7560 (4U 0x93e974(this, 0, 0) = GU 0xc2884, same call site), W+0x79f8 yaw reference -> 0x7570 (else rec
  yaw: 4U W+0x1ac, GU rec+0x54), apply 0x9342b8 = GU 0xa7bac: step tables W+0x79fc (angle >= 0) -> 0x752c, W+0x7a08 (<
  0) -> 0x7538 (6 u16 each), current angles W+0x79be -> 0x7520, rate W+0x79cc -> 0x7544.
- Joint list: the 4U list is emd file word 35 (row +0x84 = file + 8 + 0x84; 0x18-B records {s32 joint (-1 end), u8
  kind +4 (1 = look), +8 table index, +0xc limit}): joints 103..107 (kind 1, index 0..4, limit 364) + joint 5 (index 5,
  limit 728). GU = the dtbparts object (this+0x75f0) +0x68, count u8 +0x8d (16-B records); GU record = the first 16 B
  of the 4U 0x18-B record (34 / 40 shared monsters byte-identical). Installed from 4U (Kushala's before); joints
  re-registered for GU's joint callback (0xa7ff8) after the install; head only (em083 has no look joint).
- The base resets mode / flag / rate (0.015) every frame (4U 0x90eb88, GU 0xa5198), so mode 3 holds only while a
  handler writes it (inside the handlers' frame windows).
- Values: set 0 (0x76ec80: 7.0-7.4, 7.86): flag 1, rate 0.005, origin (-6500, 0, 1657), yaw 0x43ce, + [182, 364, 546,
  728, 910, 1092], - [8192, 182 x 5]; set 1 (0x76fce8: 7.41-7.46, 7.88): flag 1, rate unchanged, origin (2283.16, 0,
  3886.47), yaw 0x8555, + [3641, 91, 91, 91, 2185, 5461], - [0 x 6].
- MP: target slot 0 per machine (a guess; compare the "look mode" log lines of two LDN logs).
- Open: tail target = head (0x9554c8 mode 4): the look target (W+0x77e7).
- Built, not verified in game.

## Shah (dala_shah.c)
- Persistent effect states work+0x6c..+0x70 / 120.. (0x7753f4 reset, 0x775f2c expiry), net bytes 4U slots 78 / 79 ->
  GU 171 / 172. Shah hitzones are ported (dala_parts.c).
- Crimson bytes re-rolled by the controller at the motion end of 2.x / 7.65 / 7.68 / 7.80 (0x7753f4: count table calm
  / enraged, part weights by mode), sent in the action message (GU slots 171 / 172 after GU's base bytes 0 / 1).
- Zones k 0..2 armed by 0x7756d4 (7.x frames) for 1200 frames on every machine; effects em110_200 / 203 / 204 (PEL
  2970..2975, world-space files; uEffect003's fade replaced by stop + kill after 40 / 20 frames). Zone 1 needs part 0
  (4U 0x76f898).
- The hunter side (0x687280: box + floor 2 / 6 / 5) counts as heat for GU's heat tick through dala_heat_zone (GU's
  Teostra tick values, not 4U's own -2 damage / effect 114 / sound 36: deviation).
- Not ported: slot 36's event 48 (all five on, placement 2).
- Verified in game: fire on the ground in the Shah fight.

## AI
- Conditions 3 (head) / 4 (tail): 0x93e074 -> 0x9463d0 probes the collision between the monster and target slot 0
  (0x2b9fa8) and returns a ground / attribute class 0..10 of the target (7 = then a player / Palico state test).
  dala_ai.c answers them with the target floor class via GU 0x979cc (= 4U 0x9463d0) and the 4U floor tables. The full
  mapping needs Speartip's SBC attribute values. At full HP / placement 0 the head's table plays 1/53 whatever cond 3
  says.
- GU has no EMC op 0x46 (4U 0x951ff0, switch on the em number W+0x1c0); GU 0x8470c skips the token, so each case body
  ran in turn: the head root g0 s0 called the Shah and the rank selector on every pass (two picks; regular HR quests
  reached the Shah-only 7/86 / 7/87 / 7/88). Fix: build_dalamadur_arc.py emc_em_switch rewrites the 7 blocks as op
  0x6f condition 70, answered by dala_cond_em (24 / 110 from the variant).
- Interpreter ops 00 / 02 / 0a / 11 / 14 / 1c / 20 / 6a / 6f match 4U. Never reachable in either game: 1/52, 1/54,
  1/63, 1/66, 1/70, 1/74..1/78, 7/3, 7/4, 7/25, 7/45. Logs: "ai .. start / think / tally" (dala_ai.c).
- HP bands: the head root picks the selector by HP band (em024_cmd, decoded with tools/emc.py; g0 s1..s7 High Rank,
  s8..s14 G rank: bands >= 90 / 84 / 62 / 56 / 44 / 17 / below %). Below 17 % (band 6) only 4U's desperation
  selectors run (head g0 s7 / s14: ground 1/53 only, peak 7/40 / 7/42 / 7/43 / 7/44 / 7/46, 1/2, 1/65 (+7/88 Shah /
  G); tail ground 1/0, peak 1/2 at 99 %). About two thirds of the moves live only in bands 0..5 (inferred faithful).
  No cooldown or last-action memory in the table. AI tests need a full-HP or TEST_HP_PCT=60 build.
- Placements: once cond 4 holds (W_T_MODE >= 2700 in placement 0, 5400 in 1 / 2) a selector switches on the
  placement: from 0, bands 1..2 call g1 s52 (1.50 = wait, then 2.0 to placement 1, always), bands 0 / 3 / 4 call s9
  (1.50 30 % / 1.53 70 %; 10 / 90 enraged); bands 5..6 (below 44 %) have no path into placement 1 (only s16 = 1.53 ->
  placement 2, s17 / s10). So placement 1 cannot occur below 44 % HP in 4U either; it is seen with TEST_HP_PCT 62..90
  after 45 s in placement 0. Waits (1/53, 2/3) can be cut by reactions (10/7, 10/114); the move starts when the tail's
  AI picks its follow (tail 1/50), 4U's two-half design.
- Placement timer: W_T_MODE (cond 4; 4U 0x773f34 clears it only when W+0x1c9 changes, same rule as the port) advances
  through GU 0x72708 -> 0x53aa70 = t += this+28 * s0. Every GU caller loads s0 = 1.0 first; em090_state_frame passes
  1.0 (both timers; the tail's cond 5 reads the head's W_T_ACT too). Without it the timer ran at whatever float s0 held
  (one G quest log: placement 0 for 199 s instead of 45 s).
- Open (a guess): in the Shah test s48 (7/43, 7/46), 1/65 and s57 (7/88) never ran (< 1 % by chance); the tally log
  will show whether those picks are replaced before their first frame.

## Damage, rage and reactions (dala_react.c)
- One attack damages one half only (4U 0xbf4d28): GU's Nakarkos rule, hit +0xb5 bit 0x20 set after the hit call
  (slot 38) and refused by slot 209 (vt+0x344, the per-enemy candidate test 0x81a14 <- 0x16b450).
- 2026-12-22, #96: his own attacks no longer hit his other half (the head's mouth beam damaged the tail). 4U: the
  tail's spawn link to its head (0x89ff90 -> 0x9554c8, W+0x78e7 = 4, W+0x78e8 = head) makes the attack loop's owner
  test 0xb6fca8 skip the other half, for body attacks and shells, both ways (C). GU's twin 0x16938c reads rec+0x5c2f /
  0x5c30, which the port doesn't set; slot 209 (dala_hit_ok) compares the owner instead, on every machine. That the
  beam is what hit in the report's video is inferred from its timing. Log "own attack". Tested in game: 13 hits refused.
- Rage, 4U (common-branches.md): end of the 4U damage function 0x920104: r9 = the hit's rage damage -> 0x933b30(this,
  r9) (rage meter W+0x528 += n with the params of 0x93863c()+0x28, default threshold 600; skipped while the stage-8
  hold W+0x539 is set) and, when enraged, 0x93674c. Then tail 83 / 111: the meter's delta of this hit (W+0x528 after -
  before) -> mgr+0x334 (0x68e08c add), W+0x528 = 0, 0x92b2d0(this, 4); head 24 / 110: 0x933b30(this, 0x68e26c(mgr) =
  mgr+0x334 read-and-clear). So the tail never enrages by itself: its rage damage fills the head's meter (the tail
  copies the head's rage byte, em091_state_frame).
- Rage, GU: meter = rec+0x510 (u16; calm 0xbd128 clears it), rage byte rec+0x518, setRage 0xbce6c, rage add =
  0xbcc04(this, n) (= 0x933b30: hold rec+0x521, HP ratio table, at the threshold request 4 in rec+0x362 = 4U
  W+0x3d8). Port: core hook dala_dmg_end at GU 0x98e44 (after the rage add 0x98e20, before the reaction dispatcher
  0x9a828, r0 = this): the tail's meter rec+0x510 goes into the head's rage add, then 0 and request bit 4 cleared
  (0x92b2d0). Log "dalaport: rage tail".
- Shared reactions (4U 0x948b9c): 4U posts kinds 1 / 3 / 14 / 31 / 45 / 46 (part W+0x42a, 14: W+0x42b) to mgr+0x32c /
  +0x32e and both halves run the kind next frame through the dispatcher's switch. GU kinds = 4U's (1 = death in both;
  others one call each, inferred), kind rec+0x3ae, parts rec+0x3b2 / 0x3b3. Port: a half's update ending with 3 / 14 /
  31 / 45 / 46 posts; the partner's next update takes it when its own kind is 0 (its no-damage path rewrites the
  kind, so only the hook point is safe; death stays with dala_death_sync). Log "shared reaction".
- KO forwarding (4U 0x921d1c, 0x92712c; field +72 -> 0x935194 = stun add with params +0x48): not ported (a guess:
  low impact, the tail takes little KO). GU stun add = 0xa3300(this, n) (meter rec+0x5d8e, threshold +0x5d90, returns
  1 at KO); its KO trigger (r10 in the 0x9a4xx status function) is not traced.
- Built, not verified in game.

### Class slots (head vtable address point 0xe66c20, tail 0xe69fac)
- 4U slot 60 (break flinch: part -> 1 plays the break reaction 0x94b9e0) = GU slot 143 (0x9b030 -> 0x9e83c):
  dala_break_flinch, both halves (parts 0..4 by the head's counts, 7 by the tail's).
- 4U slot 57 (second-part filter for reaction 14) = GU slot 140 (0x989f4): dala_part_ok.
- Head slot 64 (on-break: W+0x42c bits 0x800..0x8000 by part rank): dala_parts.c per frame (GU slot 214 is a
  predicate, not on-break).
- Head slot 77 (0x774aa8, per frame) = dala_head25.c; head slot 50 (0x7746f0, material animation states) =
  dala_mat.c.
- Slot 82 (head 0x773174: placement 2 and arena class 3; tail 0x8a1fd0: placement 2; base 1 in both games) = GU slot
  175, the tail call of 0x8187c (= 4U 0x954778, asked at HP <= 0 for reaction kind 38): dala_death_kind_ok.
- Slots 78 / 79 = GU 171 / 172 (Shah).
- Open: slot 36 (head 0x776074, tail 0x8a3048; after the base 0x94dd8c(this, event): event 26 -> idle motion 1 / 101
  and end, event 48 -> placement 2, motion 41 / 141 (head also 0xd12024(work+108, 1)) and end); GU twin not found (GU
  141 / 142 are stubs).
- Slots 1 / 4 / 6 / 9 / 16: dtor and thunks to the base.

## Heat zone and map icons (dala_head25.c)
- W+0x7e64 = 2 per frame from head slot 77 0x774aa8 while enraged (zone 0, joint 4 + (0, -500, 1100) r 1250: around
  the torso) or in motion 3 / motion 0x204 from frame 400 (zone 1, joint 101 + (500, 1300, -700) r 1700), counted
  down by the base update. Core hook dala_heat_zone on GU 0x6a160 (Teostra's test) returns 1 inside it.
- The 10/114 attack window of slot 77 (motion 0x304: frame 1 attack 10 param 2, frame 60 reset) is ported there too.
- Map icons: core hook dala_map_pos on GU 0xc09c8 (position getter, the icon loop's call at 0x61a10c) -> joint 107
  (head) / 154 (tail); size class stays 18 (4U 22 / 23 may have no GU icon frame).

## Parts, breaks and tail sever
- Break records (dala_break.c): the 4U part table (emd word 32, 32-B records) -> GU dtbparts records {part, LR, HR, s8
  group}, installed once into the dtbparts object all four arcs share (enemy+0x75f0: records +0x64, count +0x8c; break
  counts per part at rec+0x3bc + 12 * part, getter 0x9d428 = the partRank the rows / hitzones use). GU 0x99f98's
  negative group = 4U's 0x80 "all records of the group" (claws), in both games; 4U group 8 (no reward) left out (GU
  would read past its cond table and re-fire); GU group = 4U group + 1. Logs "dalaport: break records" / "head breaks
  ..." / "tail breaks ...". Head parts 0..4 (cond-6 rows: levels 1..4 on part 0, 3 on parts 1 / 2, 1..2 on parts 3 /
  4), tail parts 5..7.
- Break visuals follow GU's per-part counts (converted dttune) through the rows.
- Tail sever (dala_parts.c tail_sever): GU sever count of part 7 -> spawnCutPart(0, joint 157) + detached bit 1. 4U
  etd per-part table: part 7 is the only two-level part, 2nd HP 1000.

## Walkable body, camera and head push
Details in gu-walkable.md (6c..6e).
- Body data: tools/emdata4u.py read off2.z wrongly, so head part 0 took no damage; fixed. Push left on as in 4U; 4U's
  ground rule in GU's hunter ground function.
- Junction back / tail: the pieces are still entries (teleport flag 1): 4U's strip query only sets the height. As
  moving entries GU filed them in its moving tree and tried to carry the hunter (contact flipped every 1..2 frames).
- Ledge: GU picks a plain fall for a moving hunter whose drop is <= 300 (0x2e8a84 -> 0x2a01d8), else action 4/1
  (inferred: the ledge jump), and its ray saw the pieces' steep side. 4U counts a strip only inside a window (local: y
  - 60 - 50 g on the body, -30 off it; g = 2 at 30 fps) and the stage otherwise, so its hunter leaves the side over the
  floor with a ledge jump. Port: pieces off for every hunter's ray, 4U's windows in dala_ground_c (local per 4U frame of
  hunter time), the height also into the ray's slot GU's landing reads. Verified in game (ledge jump, wall grab).
- Ground attributes: the ground query 0x18192c writes the hit polygon's attributes into hunter+0x1060 / +0x10a0; with
  the pieces off for it, over the lake they were the lake's (acid / hot-spring damage on the body). dala_walk.c
  report() runs the query again from the strip's height with the pieces on, so the body's piece fills them (log line
  if that second query misses).
- Camera: GU tilts its pitch by the slope under the hunter (0x238e0, 0x23d80: pitch = T (1 - |u| / 8192) + u, no stick
  effect at T = 45 deg) and that ray met the walk pieces (inferred cause). Pieces off for it; the walk pieces are also
  off for the camera's sweep. Verified in game. Ruled out: skipping the camera's push out of the cambodydata capsules
  (0x17fa4c -> 0x17f750) via rec+0x528 (not 4U's, did not help).
- Head push: 4U's head push volumes (emd word 8): record 2 (push only, snout, r 230) and 3 / 4 (push + hurt, head
  sides, r 340), always on; 57 (snout tip) only while walkable; the upper head (records 0 / 1 / 5) is hurt only. GU's
  push pass 0x17c9d0 -> 0x17cf40 tests the area, rec+0x528, vt+0x88 and (player vt+0x270) enemy vt+0x164. Known
  issue, left as is: the hunter passes through the head entering by the front (the mouth); hits land.

## Data conversion (dttune / dtbase)
Kushala's values kept although 4U's words are absent were dropped, with the loader's gates as GU's own files without
them (em012 / em084 / em087 ...): ailment buildups (+0x98..+0xb4), stamina (+0x94), +0xbc, +0xc8 / +0xcc and dtbase
joint points (+0xac); slope fit (+0x7c, above).
- Rage +0x8c[0:56] <- 4U etd word 14 (threshold 450, duration 4200, x1.0 / 1.3 / 1.0; was Kushala's 700 / 4800 / 1.1
  / 1.26 / 0.9).
- Focus +0xd4 / +0xd8 <- etd word 33 (head joint 5, tail 156, radius 1000; was Kushala's joints 2 / 0).
- Validation: dttune Teostra rebuilt from 4U 57.6 % -> 96.6 % equal to GU's, Kushala 99.5 % (unchanged).
- Kept: dtbase +0x94 (never null in GU), +0x84 (4U mapping not reproduced), +0x88, +0x90.

## Quest strength
HR and G feel alike, which is 4U's own data. Quest rows (4U's): 10792 HP row 40 (x1.30), attack 105 (x7.0), defence 82
(x0.80); 11494 HP 65 (x2.05), attack 107 (x7.6), defence 79 (x0.80). A log has HP 22880 = base 17600 x 1.30 for 10792
(11494 expected 36080 on its controller, inferred). The attack rows are nearly equal in 4U itself.

## Smithy
- Core bug fixed: obtained_test_c (module/items.c) returned the raw bit, GU's 0x19443c returns 0 / 1 (`movwne r0, #1`)
  and its callers `cmp r0, #1` (smithy key material 0x6fa928, shop, Trader, Palico smithy ...). Gogmazios / Tigerstripe
  gear showed only because the save had listed it before the hook existed (inferred).
- Headroom (editor save map): the smithy "listed" bitmap holds 576 records per armor part; A00 is at 569 (7 left).
- 0x6fa928 lists a create entry when its condition (file +4 mDispFlag, 0 = always) holds and every mKey-2 material
  (here: the first) is obtained. Condition 0 and mKey [2,0,0,0] are set by weapons4u.py, GU's majority pattern, same
  as Gogmazios / Tigerstripe. Both games show a create recipe once every key-2 material was obtained (4U create table
  0xf51dfc, key bytes +20, filter 0x9be7bc / 0x9e6c3c, obtained bits 0xc1bef8). DB / HH / SA / LBG / Bow start with
  Dalamadur Talon or Pectus, so they are not forgeable until those drop (faithful). Shah material weapons are upgrades
  only (4U and GU list a child under its owned parent, no material gate: 4U 0xa02048 / 0xa4b488, GU 0x70ac34), so they
  show from the third weapon of each line.
- Quest 11494 is G (template q0011425), 4U m10709 is High Rank, so the G carve / break tables run (+ items only):
  Pectus, Talon, Tail Shell, Fanblade cannot drop there. Shattered Omen has no source at all. Open: the High Rank route
  (plan.md).
- Rewards: rows A / B from 4U m10709 (rem_m10709a / b; items_em090 OTHER_4U_GU +9 name-matched items), slots 2 / 3
  the template's, subquest row A.

## Weapon conversion (tools/weapon4u2gu.py)
- --alpha-test-4u: holes / shards came from GU templates that alpha-test an opaque 4U material against the BM alpha
  (the 4U specular mask).
- --anim-4u converts the 4U material animation when the template is not Capcom's exact pair and every track maps
  (mrl_anim.gu_entries): hbg024 / hbg047 / ham059 / ham107 MRLs changed (the HBG's additive strip had carried rod005's
  copied animation, v scroll -1 -> 0 / 500 f, instead of 4U's u scroll 0 -> 1 / 100 f; the hammers had u reversed).
  rod006 / rod040 come out byte-identical to their Capcom templates (a check of the converter). The 7 reflect-colour
  glows (swo / sou / gaxe) keep their template blocks (same 4U keys, inferred).
- --shield-bone0: GU's 2-bone shields bind every mesh to bone 0 (w01 16..33), set 0 never moves bone 1 (wg01_L); 4U's
  sld055 / sld105 blend bones 0 / 1 in every mesh with identical binds, which distorted them. Their vertices go on bone
  0 (rest shape unchanged; cause inferred, GU's draw of bone 1 not traced).

## Not ported
- Fields with no GU field: W+0x79a9, W+0x628, W+0x978, W+0x1b79.
- Gather point (no on-body gathering in GU).
- BGM phase 2 on the first break: the core's BGM hooks live in Gogmazios' em089_bgm.c; a per-package version (core
  module/bgm.c, table-driven like stage_alias.c) is a core restructure, to be proposed.

## Open
- Head hitbox sometimes off the model, at least on the peak (mode 2).
- Meteor kinds 0 / 1 start-up.
- cm000_002 scale vs the model; roar radial blur.
- Tail look target (0x9554c8 mode 4); slot 36.
- KO forwarding tail -> head.
- Head passable from the front.
