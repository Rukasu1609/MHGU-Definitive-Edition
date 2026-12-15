# Dah'ren Mohran (4U em046): class study

This is a study of 4U's uEm046 for the MHGU port. It was written 2026-12-09 and is read-only research: no code has been built yet.

Ratings:
- **C** = checked in code or data.
- **S** = strong guess (code shape and names agree, but the semantics were not traced).
- **G** = guess.

Each claim has a "How found" line. Tools used:
- dump/4u/mh4u.asm and tools/dis4u.py / a4u.py;
- tools/emdata4u.py, tools/emc.py, tools/sdl.py, tools/sis.py;
- scratch scripts (vt.py, acts.py, hsum.py, data.py, q.py) in the session scratchpad. The scratchpad is not kept.

## 0. Dead ends (read first)

- **xref.py "calls" in a loop over many addresses** times out. Grep dump/4u/mh4u.asm for `bl\s*0xADDR` instead.
- **Quest header +0x74 is not ship HP.** The values are 840 / 1730 / 600 / 1200 / 1440 / 1560.
  - Its only reader, 0x6b1874 (in function 0x6b13f8), stores value x 3 into sQuest+0xe420 and adds it to a reward / points total (C).
  - So the Dragonship integrity value is NOT in the quest file. See the map study, section 3.
- **"Scroll" is not sand.** uScrollCollision* is collision that moves with a scheduled model: the tilting ship. The same class runs the m19 rail cart. See the map study, section 2.
- **0x835cf8 is em046 code, not player code.** gogmazios/notes/stage.md line 349 and the Gogmazios checklist line 1358 call it player code; that is wrong. The uShell020 / "bgm_Eiyu" branch belongs to Dah'ren.
  - How found: 0x835cf8 lies inside the em046 range 0x829840..0x835f00, and its four callers are em046 handlers.
- **emd break list (emd word 33) is 0**, unlike em089. Breaks come from etd part rows plus the slot-64 handler.

## 1. Class and vtable (C)

- uEm046: DTI 0x10b7198, parent uEnemy 0x10b8770, size 0x8d90, vtable 0xe6815c.
- Code 0x829840..0x835f00. Neighbours: uEm044 ends at 0x829820, uEm047 starts at 0x83a07c.
- Ctor 0x835dfc: calls base ctor 0x955ff4. The extension block W = this+0x8c88 (the same pointer the code reads as [this+0xe28] base area). The ctor sets W+0..0xb to 6 x u16 -1 (record IDs), W+12.. to 6 x 0xff, and fields +0x12 / +0x14 / +0x15 / +0x18 / +0x1c / +0x54..0x5c.
- How found: tools/a4u.py dtis / vtables (95 entries read by hand because vtable_entries stops at the first 0), then disassembly.

Overridden slots, with the GU slot from notes/enemy-class.md:

| 4U slot | addr | GU slot | em089 has it | what (rating) |
|---|---|---|---|---|
| 1 | 0x835ebc | - | yes | dtor (C) |
| 4 | 0x83181c | - | yes | per-frame body (S) |
| 5 | 0xd01a28 | - | yes | getDTI (C) |
| 6 / 9 / 16 | thunks | - | yes | (C) |
| 35 | 0x835cf4 -> 0x94e6c0 | 141 | yes | (C) |
| 36 | 0x835b74 | ? | yes | |
| 39 | 0x82b4f0 | 118 | yes | spawn / init; posts uShell020 (C) |
| 40 | 0x82b85c | 119 | yes | per-frame state, see 1.1 (C) |
| 44 | 0x833164 | 125 | yes | action dispatch (C) |
| 46 | 0x833590 | 127 | yes | |
| 47 | 0x834ae8 | 129 | yes | |
| 48 | 0x833954 | 130 | yes | |
| 50 | 0x8351f8 | 132 | yes | |
| 51 | 0x8352b0 | 133 | yes | AI condition switch, 16 cases (C shape) |
| 55 | 0x8338d4 | ? | **no** | end / repel, see 1.1 (S) |
| 56 | 0x8351b8 | ? | yes | |
| 57 | 0x8346c0 | ? | yes | joint-bound records (mining points), see 4 (S) |
| 58 | 0x833764 | ? | yes | |
| 60 | 0x835ab8 | ? | yes | |
| 64 | 0x8335f4 | ? | yes | on part break (C) |
| 67 | 0x835af0 | ? | **no** | |
| 82 | 0x8332b8 | ? | **no** | |
| 86 | 0x835b48 | ? | **no** | |

How found: compared vtable 0xe6815c with uEnemy's and em089's vtables.

### 1.1 Notable slot bodies

**Slot 40 (0x82b85c), C:**
- HP ratio = W+1000 / W+1004 (current / max).
  - At 0.3 or less it sets rec+0x15 = 1 and the quest state sQuest+0xad2a = 1.
  - Above 0.3 it clears both.
  - sQuest+0xad2a is the state in which 4U draws the **repel** reward list (tools/quest4u.py rem_4u docstring).
  - So: below 30 % HP the quest counts as "repelled" if it ends (S for the meaning, C for the code).
- On stage 6 with mode byte W+0x14c == 1, it asks virtual +0x84 (returns 4 or 8) and calls 0x91ab1c(this, 3, 600.0, 1080.0). Purpose OPEN.
- In mode 2 and action 7.21, a 0x91ab1c(this, 2, 1500.0, 0) check sets W+0x7a44 = 2.
- The byte W+0x14c (values 1 / 2 / 9) is also read by generic enemy code (0x7456ec, 0x72bfc0), so it is a common mode byte, not em046-only (C).

**Slot 55 (0x8338d4), C:**
- Calls 0x6c6d24(stage). On stage 6 that tests stage+0xcc0 bit 0 and +0x2f7c == 0, then calls 0xaf7ef8(..,4) and 0x2b16ac(stage,2,0), and sets this+0x1c bit 0.
- In mode 2 it plays motion 50 and stores a float at W+1016.
- Probably the leave / repel exit that tells the stage the fight is over (G).

## 2. Action dispatch (slot 44 = 0x833164) and the action list (C)

- The action is (category W+0x1ca, number W+0x1cb); the step byte is W+0x144.
- How found: scratch acts.py (the em089_actions method, retargeted to range 0x829840..0x83a000) -> acts.txt. hsum.py then listed every handler's calls (motions via 0x94e350 / 0x9190c4, shells via the 0x660e88 wrappers, ship actions via 0x832d00).

**Motions** (bank 0 = 1-20 and 50-56, bank 2 = 513-571, bank 3 = 769-777 and 818-828; lengths 61..2021 frames):
- Bank 3 is not set directly by any handler: camera / cutscene (G).

**Cat 0:** 0x82a224, motions 1 / 50: idle / swim (S).

**Cat 1:**
- 1.1 / 1.2: 0x82baf8, motion 564.
- 1.3: 0x82bc74, motion 50.
- 1.4 and up: sub-dispatcher 0x831e4c, motions 50 52 54 55 564 568.
- 1.0 / 1.5 / 1.6: base.
- Turns and moves (S).

**Cat 2 (dispatcher 0x83144c):**
- 2.0 / 2.2: 0x82a3a4 / 0x82a88c, motion 51.
- 2.1 / 2.3: 0x82a60c / 0x82ab0c, motion 53.
- Sand swim left / right (G).

**Cat 3:** 3.0-3.4 = 0x829884 (r1 = 0..4), motions 4 / 8: surface / dive variants (G).

**Cat 6 (sub-dispatcher 0x832358): state and scripted moves**

| action | handler | motions | notes |
|---|---|---|---|
| 6.1 / 2 / 3 / 5 / 37 | 0x82f0f8 | - | waits |
| 6.6 / 6.25 | 0x82f428 | 2 | |
| 6.7 | 0x82f570 | 7 / 9 | SE 44 |
| 6.8 / 6.17 | 0x82f7bc | 1 | |
| 6.9 / 6.22 / 6.24 | 0x82f9d4 | 1 | message 11 via 0x5aa0f0 |
| 6.10 / 6.28 | 0x82fb78 | 1 | |
| 6.15 / 6.23 | 0x8300dc | 1 | |
| 6.18 | 0x830264 | 3 | |
| 6.20 / 6.21 | 0x830430 | - | |
| 6.29 / 6.38 | 0x830554 | 12 / 13 | ship actions 10 / 11 |
| 6.30 / 6.39 | 0x830864 | - | gets ship object 0x6c6618(stage, 2); ship actions 14 / 15 |
| 6.31 / 6.32 | 0x830b40 | 14 / 15 | |
| 6.33 / 6.34 | 0x830d50 | 16 / 17 | |
| 6.35 | 0x830f44 | 2 7 9 549 | |
| 6.40 / 6.41 | 0x831270 | 6 / 19 | SE 24 |

6.0 / 6.11-14 / 6.16 / 6.19 / 6.36 are base functions.

**Cat 7 (dispatcher 0x82ec18): attacks**

| action | handler | motions | notes |
|---|---|---|---|
| 7.0 / 7.15 / 13.7 | 0x82bd90 | 519 | ship 8 / 9, SE 19 |
| 7.1 / 7.16 | 0x82c0f8 | 521 / 527 | |
| 7.2 / 7.12 | 0x82c2f8 | 563 | |
| 7.3 | 0x82c494 | 569 | |
| 7.4 | 0x82c63c | 536 | ship 8 / 9 |
| 7.5 | 0x82c81c | 514 / 528 | |
| 7.6 | 0x82c93c | 516 / 532 | ship 9 |
| 7.7 | 0x82cea4 | 522 / 534 / 535 | see 7.7 below |
| 7.8 / 11 / 24 / 25 / 30 | 0x82d1d8 | 544 / 545 (r1 0..4) | 3 x uShell012 = rock volley on the ship; re-arms uShell020; rank check |
| 7.9 / 7.13 | 0x82d908 | 562 | uShell005 (tremor); SE 206 at a position |
| 7.10 / 7.14 | 0x82dc74 | 566 | uShell005 |
| 7.19 / 7.20 | 0x82e060 | 538 / 539 | ship 8 / 9; SE 41 / 42 / 36 / 43 |
| 7.21 | 0x82e2f4 | 567 | 2 x uShell016 |
| 7.22 / 7.23 | 0x82e5d0 | 540 | ship 8 / 9 |
| 7.26 | 0x82e6e8 | - | quest rank; uShell020 re-armed |
| 7.29 | 0x82eda4 | 565 / 571 | uShell020 |

7.7 in detail (C):
- Dah'ren is placed at (+-8000, 0, 100), yaw 0xC000 or 0x4000: alongside the ship, facing it.
- At frame 340 it calls 0x5aa0c0: clears the gong flags +0xdd2a / +0xdd2b / +0xdd94 and sends message 13. SE 28.
- At frame 346 it calls 0x6a633c (+0xdd2b = 1). SE 34.
- Both run only if [0xfbeffc]+0xad64 bit 0x800 is set.
- At motion 534 frame 350 it plays ship action 12 or 13 (by side).
- Then it moves to -2200, which is also emd word 31 (-2200.0).
- Reading: this is the ram / climb-alongside move that the gong answers (G).

**Other categories:**
- Cat 10 (0x8320ec): maps sub-numbers 7 / 10 / 17 / 20 / 106 / 107 / 114 / 116 / 136-141 / 175 / 176 / 180 / 183 / 210 to base routine 0x9197c0 with fixed IDs. These are the common reactions: flinch, trap, fall (S).
- Cat 11.0 / 13.4: 0x82a0e4, motion 821.
- Cat 13.3: 0x829e9c, motions 1 / 56.

**Helper 0x832d00(this, idx), C:**
- Calls 0x6c5e28(stage, mType 2, idx, 0). That plays action idx on the ship KowareObj (m06a01d-s00, 14 actions with IDs 15-28: tilt left / right, quake).
- Then SE 206.
- Every "ship N" above goes through this helper.
- **Dah'ren pushes the ship's animation directly**; the ship has no physics of its own.

## 3. Shells it posts (C for the classes and callers)

Factory 0x660e88, by wrapper:

| wrapper | case | class | posted by | use |
|---|---|---|---|---|
| 0x661d18 | 5 | uShell005 | 7.9 / 7.10 | tremor / ground impact (S) |
| 0x661f6c | 12 | vtable 0xe6d7cc, ctor 0xc636d8, no DTI name | 7.8 group | thrown rock, x3 per volley (S); em046.arc has em046_missle |
| 0x6620c4 | 16 | uShell016 | 7.21 | x2 (G: sand spray) |
| 0x6621a0 | 20 | uShell020 | 0x835cf8, kind 0, u32 101 | see below |

uShell020:
- Posted twice in G rank (rank class 0x69ae70 >= 5), once otherwise. Pointers go to W+0x20 / +0x24.
- Posted on spawn (slot 39 0x82b5c0) and re-armed from 0x82ee1c, 0x832068, 0x832b64.
- Its per-frame code (0xc74b78 / 0xc75500) uses the body records (0x5ba754), the stage object 0x6c4064 and sin / cos. It also has the "bgm_Eiyu" branch.
- Meaning OPEN; see section 9.

## 4. Body records and mining points (S)

- Slot 57 area (about 0x834428), every frame: 6 records (IDs at W+0..) are moved onto joints, using the species row +0x24 table {joint, offset}.
  - Calls 0x930894 and 0x938ecc; the latter writes record +0x34 (position) and +0x2f (area) (C).
- 0x5ab3bc tests record +0x19, the same state field the gathering points use. So these are the **mining outcrops on the back**, the ones players mine during the fight (S).
- Record +8 is live while part 6 has rank < 2; record +10 is gated by r8.
- Part breaks (slot 64 0x8335f4 / slot 57):
  - part 5 -> mesh group switch 0x93415c(2,2);
  - part 4 -> 0x93415c(6,6);
  - otherwise 0x936ea8 (C).
- Who creates the 6 records: OPEN (tried grepping writes to W+0..0xa in em046; only the ctor's -1 fill was found).

## 5. Data (emd / etd, C)

How found: tools/emdata4u.py load_4u / hw / part_rows on em046's emd and etd. Only numbers are given here.

- HP 16000 (etd +0x10). Size scale emd word 3 = 1.0.
- Walk sets: emd word 10 = 0x14dc, word 11 = 0x1524 (6 sets, the same shape the Dalamadur study used).
- Parts: etd word 5, 8 parts.
  - Stagger values 1800 / 1000 / 1200 / 2000 / 1500 / 1500 / 1200 / 1400.
  - Parts 4 and 5 are breakable (kind 1, -130 / -129, 800): the two dorsal fins / horn pieces (sound bank: tuno_broke, arm_parts_broke, partsbreak_senaka_stone) (S for which is which).
- Damage-kind list: [126, 127].
- Hitzones: 8 rows (etd words 7 / 8). Columns are cut / impact / shot / fire / water / thunder / ice / dragon.

  | row | values |
  |---|---|
  | 0 | 18/18/18, 0/3/0/15/15 |
  | 1 | 21/21/20, ice 8 |
  | 2 | 38/38/30, water 5 (enraged 30/30/24) |
  | 3 | 60/55/38, ice 22 |
  | 4 | 40/40/40 |
  | 5 | 90/80/60, water 10, ice 25, dragon 20 |
  | 6 | 38/38/30 (enraged 30/30/24) |
  | 7 | 50/45/40, ice 20, dragon 10 |

  Fire and thunder are 0 everywhere.
- 32 part rows (hit capsules) in the emd. Words 32 = 0x169c, 34 = 0x177c, 38 = 0x198c, 41 = 0x19cc: meanings OPEN.
- Carves / break rewards: taken by em number in common code 0x930bdc (porting-guide); not read yet. Use the same tools/hagi_em089.py path.
- Model: 42 bones, 61 meshes; 6 textures. Compared: em024 Dalamadur has 56 bones, em089 Gogmazios 52, GU em012 Lao-Shan 41.

## 6. AI cmd (EMC, C layout / S meaning)

How found: tools/emc.py on em046's cmd.

- 23 groups, counts [8, 27, 1, 0, 0, 0, 1, ...].
- g0 s1 (1631 bytes; s6 / s7 the same shape) is a scripted step program (ops 5a / 5b label states, 5f, 6f, timers 01 00 05 08 xx): **the fight's timeline** (S). It decides when he surfaces beside the ship, throws rocks or rams.
- g0 s2 selects by rank (op 6a).
- g1 holds 27 attack scripts. g2 s0 uses 6.11 / 6.17 / 6.24 / 6.26.
- Slot 51 (0x8352b0) answers 16 condition codes for the scripts: HP ratio, flags at W+0x1c9, W+0x198 timers, the sQuest+0xad64 bit 0x800, the part state (0x94741c).

## 7. Effects, sounds, music (C for the file list)

- em046.arc contains:
  - model, 6 textures, motions em046_0 / 2 / 3, e046_cam (camera), MEF em046_0, cmd;
  - EFL set ef_em046 (25 effect lists);
  - em046_missle (rock shell data).
- Sound bank names include ship_yure, rock_reload, iwa_sentai_hit (rock hits ship), iwa_sabaku_hit (rock hits sand), dig, moguru, deru, tuno_broke, arm_parts_broke, partsbreak_senaka_stone, fire, Big_Rock.
- BGM: sound/bgm/stage/bgm_st_06.stq -> bgm_em046, bgm_em046_2, bgm_Eiyu ("hero" theme, Dah'ren's finale track) (C).
- The area streams are the map's: str_m06 -> m06_a00d / a01d / a02d + rain.

## 8. Best GU donor class

**GU em012 Lao-Shan Lung** (siege monster on stage 26). Reasons:
- It is the only GU class wired to the fortress HP. GU 0x3aec00(quest, dmg) has one caller, 0xd79014, inside em012's code. Damage is the float at record+20 (C).
- GU's HUD fortress gauge already reads sQuest+0x1772 / +0x1774 (getters 0x3ae940 / 0x3ae9b0, UI 0x615458 / 0x61bb9c) (C).
- A long, walk-along-a-line monster with sCollision SBC walk (C: em012 / em084 / em087 use sCollision SBC).
- 41 bones vs 42: closest size of skeleton (C), though the motions need full retargeting anyway.

Combine it with the **Dalamadur port's 4U walk-set code** for the sand-swim paths (4U walk sets at emd word 10). Take the shell / effect patterns from the Gogmazios port (uShell020, the same family).

Rejected options:
- em089 Gogmazios: no fortress-HP hook.
- Cephadrome / Jhen-style sand swimmers: GU has no Jhen; Cephadrome is too small and has no siege hook.

## 9. OPEN

- **Who damages the Dragonship and where integrity lives** (see the map study, section 3).
  - Tried: quest header (+0x74 is points), uShell012 / 058 / 023 stage-6 compares (not traced).
  - Next: find writes reached from iwa_sentai_hit's SE id, or the HUD string "Dragonship Integrity" in the 4U UI tables.
- uShell020's purpose: a second "body" object? A hit volume on the ship side? The Eiyu BGM trigger?
- Creator of the 6 mining records.
- 0x91ab1c(this, 3, 600, 1080) in slot 40; slots 36 / 46 / 47 / 48 / 50 / 56 / 58 / 60 / 67 / 82 / 86 are not read.
- Carve / break tables.
- Which parts 4 / 5 are on the model.
