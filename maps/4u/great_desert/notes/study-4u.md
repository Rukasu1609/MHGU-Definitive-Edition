# Great Desert (4U stage m06): map study

This is a study of 4U's Dah'ren Mohran stage for the MHGU port, against GU stage 26 (the Fortress). It was written 2026-12-09 and is read-only research.

Ratings:
- **C** = checked in code or data.
- **S** = strong guess.
- **G** = guess.

Each claim has a "How found" line. The monster side is in monsters/4u/dahren_mohran/notes/study-4u.md.

## 0. Dead ends (read first)

- **"Scroll" is collision that moves with a scheduled model, not moving sand.**
  - uScrollCollision* (DTIs 0x110cb90 / 0x110cbd0 / 0x1116038 / 0x10e8010) is also used by the m19 rail cart (KowareObj code 0x1cf1d8 / 0x1d1258 / 0x1d1318).
  - On m06 it makes the ship deck's floor and walls follow the ship's tilt.
  - The sand "flowing past" is probably a material / UV animation (G, not traced).
- **The quest header does not hold the ship's HP.** +0x74 is a points value (reader 0x6b1874: value x 3 into sQuest+0xe420).
- **Grepping for `cmp #6` on the stage id** finds 43 sites. Most are not ship-related. The useful ones are listed in section 5.

## 1. Files and areas (C)

- Files: loc/data/m06.arc, m06a00.arc, m06a01.arc, m06a02.arc; *_map.arc per language; snake/ variants; sound streams str_m06 (m06_a00d / a01d / a02d + rain).
- How found: dump/4u/base_list.txt; scratch ext.py extracted them; tools/sdl.py and tools/sis.py dump.
- There are three areas (from the SIS area info):

| area | what | SIS points (kind) | exits |
|---|---|---|---|
| 0 (a00) | camp on land / dock | 0 / 1 / 2 camp (bed, box, ...) | to area 1 and area 2 |
| 1 (a01) | the Dragonship, first part of the fight, deck tilts | 2 x kind 3 ballista (+-280, 250, -130); kind 6 at (0, 290, 550); kind 5 Dragonator at (0, 510, -1422); 2 x kind 4 at (+-257, 250, 415) | back to area 0 |
| 2 (a02) | the Dragonship in the second part, the ship at x = about 9958, a second ship / ruin model turning | same set as area 1, offset +9958 in x | back to area 0 |

- In GU's numbering, kind 3 = ballista, 5 = Dragonator, 6 = the st008 cannon (tools/sis.py doc).
- Kind 4 is not in GU's list: probably 4U's pair of side cannons (taihou) (G).
- Area 1 vs area 2: area 2 has no tilting KowareObj ship. a02d-a02 at (18026, 1324, 891) turns a full circle in 5000 frames. Area 2 also has extra "-shell" collisions (g00 / w00) (C).
  - The format strings %s%s-w00-shell / -g00-shell sit at 0xe08834 with no direct refs. The collision path is built in sStage 0x6c4140.
  - Use: probably a collision that only shells hit (G).
- Quests on m06 (C):
  - caravan m00608 "Shipping Out";
  - guild m01012, m02607, m10325, m10707, m10717.
  - em046 always starts in list 0 at (3600, 0, 6000).
  - Fail text: "Reward or Dragonship Integrity hits 0, or time expires".
  - Objective 0x101 = slay or repel.

## 2. The scroll / tilting-ship mechanic (C unless marked)

- The ship is a KowareObj with mType 2 in sdl m06a01d-s00. Model m06a01d-s00 has 14 actions with IDs 15-28. Each action has:
  - startFrame / moveFrame;
  - quakeType 3 / 6 (screen shake);
  - reactType 0 / 1 / 5 / 7 (how players on deck react: stagger, fall);
  - vec 90 / 270 (which side it tilts to).
- The tilt is mRot keys about z (0.1745 rad = 10 deg at frame 100).
- The ship pieces c00..c08 are parented to it.
- Three ScrollCollisionSbc objects (Owner 113) ride on the ship: a-g00-s00 (SbcType 17, floor), a-w00-s00 (SbcType 34, wall), a-cam (256, camera); group 2.
- **Driver:** Dah'ren itself. Helper 0x832d00 calls 0x6c5e28(stage, mType 2, idx, 0), which plays ship action idx. It is called from attacks 7.0 / 7.4 / 7.6 / 7.19 / 7.22 (8 / 9), from 7.7 (12 / 13) and from 6.29-6.39 (10 / 11 / 14 / 15).
  - So the ship rocks only when the monster hits it or rams it. There is no free physics.
- The gong also reads the ship's roll: 0x6c4064(stage, 2) -> +0x30 -> +0xce0.

## 3. Dragonship integrity (mostly OPEN)

- **Where 4U keeps it: OPEN.**
  - Not in the quest file (section 0).
  - Leads not yet traced:
    - the stage-6 compares in uShell023 slot 23 0xc7678c (G: the shell that hits the ship) and uShell058 0xc97530 / 0xc97ec0;
    - the stage functions 0x6c18e4 / 0x6c2030 / 0x6c2bb4 / 0x6c5698 / 0x6c6d04;
    - the HUD string "Dragonship Integrity" in the UI tables.
- **What damages it (S):** Dah'ren's rock volleys hitting the ship. The sound names prove a rock-on-ship hit exists (iwa_sentai_hit) next to rock-on-sand (iwa_sabaku_hit). Rams and body slams also push ship actions (section 2).
- **Fail condition (C):** the quest text says the quest fails when Dragonship Integrity hits 0. The code site is OPEN.
- **HUD: OPEN** in 4U. In GU the fortress gauge exists and reads sQuest+0x1772 / +0x1774 (C, map below).

## 4. Siege weapons and gimmicks (C unless marked)

- Map setup is aMap06 (vtable 0xe6527c), slot 10 = 0x656a04. It calls 0x6c3bb0(stage, 6, 1, 0). The model list is at 0xef57fc: ballista, ballista1, ballista2, ballista3, gekiryusou, bachi.
  - **Gong stick (bachi), type-1 gimmick via 0x6c53d4:** area 1 at (-88, 470, 1409), area 2 at (9872, 463, 1409).
    - Its update 0x33b968 is a swing state machine started by sQuest+0xdd2a == 1.
    - The player strikes through interaction 0x6bc954 (called from the player switch at 0xb5b468). That sets +0xdd2a = 1, stores the time at +0xdd94 and posts 0x663474(mgr, player, 1, ..).
    - Dah'ren's 7.7 clears these flags at frame 340 (0x5aa0c0) and sets +0xdd2b at 346 (0x6a633c), all gated by sQuest+0xad64 bit 0x800. So the gong is checked against Dah'ren's ram / board move (S).
  - **Dragonator (gekiryusou), type-2 gimmick via 0x6c1cc0:** area 1 at (0, 119, -1593), rot (-0.166, pi, 0); area 2 at (9686, 41, -913).
    - Switch 0x6bc9dc (player switch 0xb5b450) sets +0xdd29 bit 0. Reuse time fps * 600 (= 600 s).
    - The SE ship_pilebunker belongs to it (S).
  - **Ballistas:** SIS kind 3, two per ship area. GU's own ballista uses the same kind (C, tools/sis.py doc).
  - **Cannons:** SIS kind 4 x2 + kind 6 x1 per area (G: side cannons + bow cannon). The area SE has taihou (cannon).
- Area SE (C): ballista, taihou, dora (gong), ship_pilebunker, ship_damage, kouzan_funedamageL, m06_ship_tilt, hata (flags).

## 5. 4U stage-6 code paths (C for the addresses)

| addr | owner | what (rating) |
|---|---|---|
| 0x656a04 / 0x656834 | aMap06 slots 10 / 11 | setup / update (C) |
| 0x33b968 | gong gimmick update | (C) |
| 0x6bc954 / 0x6bc9dc | gong strike / Dragonator switch | (C) |
| 0x6c5e28 | play a KowareObj action by mType | (C) |
| 0x6c6618 / 0x6c4064 | get the stage object by mType (2 = ship) | (C) |
| 0x6c6d24 | stage-6 end hook, called from em046 slot 55 | (C shape, G meaning) |
| 0x6c18e4, 0x6c2030, 0x6c2bb4, 0x6c5698, 0x6c6d04 | sStage, stage == 6 branches | OPEN |
| 0xc7678c | uShell023 slot 23, stage == 6 | ship hit? (G) |
| 0xc97530 / 0xc97ec0 | uShell058, stage == 6 | OPEN |
| 0xb6bc30 / 0xb6c6b8 | player, stage == 6 | deck handling? (G) |
| 0x82ba2c | em046 slot 40, stage == 6 | (C) |

## 6. 4U pieces against GU Fortress (stage 26)

GU facts (C):
- questPlus FortHpS / L are copied to sQuest+0x1772 / +0x1774 (0x3acb98). +0x1776 = siege phase.
- 0x3aec00(quest, dmg) lowers them; its only caller is em012 0xd79014.
- The HUD gauge getters are 0x3ae940 / 0x3ae9b0.
- FortHp 0 on stage 26 fails the quest at once (in-game test, frenzy-apex.md).
- The Battlequarters package already aliases a 4U map onto stage 26 (module/stage_alias.c).

| 4U piece | GU status | note |
|---|---|---|
| map as a stage-26 alias (folder like m28) | **GU has it** | the Battlequarters pattern: kinds 49 / 54-58, stage_alias |
| Dragonship integrity value + fail at 0 | **GU has it** | FortHp in questPlus (tools/quest4u.py battlequarters_plus); fail is GU's own |
| integrity HUD gauge | **GU has it** (fortress gauge) | label / icon say "Fortress"; a text change may be needed |
| rock / ram damage to the ship | **needs new code** | call GU 0x3aec00(quest, dmg) from our em046 shells / attacks (GU calls it only from em012) |
| ballistas (SIS kind 3) | **GU has it** | same kind number |
| cannons (kind 6 = st008 cannon) | **GU has it** (S) | kind 4 has no GU twin: map it to kind 6, or drop it |
| Dragonator (kind 5) | **GU has it** | GU's own switch / timer |
| gong (bachi), swing, + the flags Dah'ren reads | **needs new code** | GU stage 26 has no gong gimmick known to us (OPEN: check GU's stage-26 gimmick list); the model is in m06 |
| tilting ship (KowareObj actions moved by the monster) | **needs new code** | GU KowareObj can play actions (the Battlequarters breakables), but the em046 -> ship call (0x6c5e28) needs a GU equivalent |
| floor / walls that move with the tilt (ScrollCollisionSbc) | **impossible without GU moving collision** | GU's stage-26 collision is static. Unless a GU class with moving SBC is found (the GU rail cart? none known), the deck stays flat for players while the model tilts. Probable deviation: tilt only the look + screen shake + player stagger, not the floor |
| sand flowing past | **GU has it** (S) | material animation, via tools/mrl_anim.py |
| area 2 turning ruin model | **GU has it** (S) | scheduler rotation keys, as Battlequarters' sky fix |
| "-shell" collisions in area 2 | **OPEN** | |
| mining points on the monster | **needs new code** | joint-bound gathering records (monster study section 4) |
| area streams / rain / BGM bgm_em046 / _2 / Eiyu | **GU has it** | as the other map packages (snd_area, music re-encode) |
