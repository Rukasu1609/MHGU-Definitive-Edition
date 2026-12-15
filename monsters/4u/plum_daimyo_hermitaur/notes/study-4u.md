# Plum Daimyo Hermitaur: 4U study (2026-12-09, read-only)

Work list for porting 4U Plum Daimyo Hermitaur (em 108) into GU's Daimyo Hermitaur class as variant 1 (ID 0x113).
C = read in code / data, S = strong inference, G = guess. 4U = MH4U v1.1 (dump/4u/mh4u.asm), GU = MHGU 1.4 main.
Structure and methods as monsters/4u/ash_kecha_wacha/notes/study-4u.md. Scratch scripts (numbers only):
the session scratchpad (outside the repo, not kept): plum\ (cls, h, g.sh, ggrep, vreads, vgu, dt,
arcsum, mot2, emcsw2, reach, who, path, s3, cond, loot .py).

## 0. Identity
- 4U: Plum = em 108 ('Plum D.Hermitaur'), Daimyo = em 107; no uEm108 class exists, uEm107 (DTI 0x10b84f0, vtable
  0xe6aa48, code about 0x8faa30..0x9048f8; uEm116's code follows) runs both (C: a4u.dtis() has uEm107 only, the string
  'uEm108' is absent from the exe; every em-108 compare sits in uEm107's code). In the class range the only em numbers
  compared on self are 107 and 108 (plus 0 / 1 / 2 / 100 on other units) (C).
- GU: Daimyo 0x13 = em019_00 (+ em019_04 = Stonefist, variant 4); GU ships no em019_01 (C, RomFS list). GU's class
  is uEm019_00: tools/gu_enemy.py MISSES it (its DTI is not found by that scan); ctor 0xdb7070 (calls uFestaEnemy
  0xc9cf0), object vtable 0x17b44e8 (C, GOT at 0xdb7088). Slots: 125 = 0xdc3900 (dispatcher, = 4U slot 44 0x903010),
  130 = 0xdb83ec (= 4U slot 48 0x9034c0), 132 = 0xdb997c (parts states), 133 = 0xdb9434 (AI conditions 0..7). uEm020_00
  (Shogun Ceanataur, ctor 0xdc6f6c) derives from it with its own slots (C). To run tools/variants_gu.py on it, inject
  the class (scratch vgu.py).
- GU's translation of 4U's species tests (C, read at the sites in 1): "em 107 or 108" -> em byte (+0xb5f4) == 19 and
  small flag (+0xb5f7) == 0; "em 107" -> that and variant (+0xb5f5) == 0. GU's other variant tests are `== 4`
  (Stonefist): variant 1 takes variant 0's way there.
- allocations.toml: no Plum entry; 0x113 unused; registry_index pool is now [137, 170], 166 the last used (C).
- How found: `tools/xref.py 4u em 108` / `em 107` (52 / 63 compares), a4u.dtis() / vtables(), match4u pairs, GU
  main.asm by hand.

## 1. 4U em-108 places and their GU twins
All 52 compares of 108 sit next to a 107 compare and take the same branch as 107 (family tests: `cmp 107; cmpne 108`,
or `cmp 107; beq X; cmp 108; beq X`), with ONE exception (8fcf4c below). The species-specific places are the 107-only
tests (Plum takes the else) plus that one (C, scratch cls.py + a scan for 107 compares not paired with 108):

| 4U site (fn) | what Plum does differently | GU twin | GU |
|---|---|---|---|
| 0x8fbd6c (0x8fb998, move kinds 6 / 7 via thunks 0x8fb908 ff.) | motion speed 1.0 (Daimyo 0.7, 0x8fc020 / 0x8fc024) | 0xdbbed0 (match4u W) 0xdbc498: variant 0 + em 19 -> 0.7; 0xdbc618: variant 1 -> 1.0 | kept (C) |
| 0x8ff4cc (0x8ff3f0, jump action; motion 0x218) | after 0x218: motion 0x219 at stage 3 directly (Daimyo: 0x217 at speed 1.3, stage 2) | 0xdc0b94 (motions 0x218 / 0x217 / 0x219 / 0x21a): 0xdc0c54 "em 19 + variant 0" -> 0x217, else 0xdc0e84 (0x219) | kept (C) |
| 0x8ff5d0 (same fn, `cmpeq 107` after the family test) | in stage 3 an extra homing step (0x91ab1c(this, 9, ..), floats 24 / 40) before the landing; Daimyo goes straight to 0x8ff6cc | 0xdc0d38: variant != 0 -> the 0x784c8 (0x12f) steps; variant 0 Daimyo -> 0xdc0e14 | kept (C); Stonefist takes Plum's way too (C) |
| 0x903990 (slot 48 0x9034c0, motion 0x21a, frame 30) | attack(0, 50, 16) (Daimyo attack 37) | slot 130 0xdb83ec, 0xdb8898..0xdb88d4: variant 4 -> 0x40d, else 37 | DROPPED: variant 1 hits with record 37; GU's attackdata record 50 is all zero (C) |
| 0x8fdf70 / 0x8fdfd8 (0x8fdbd8, turn-pick) | next action 2/49 or 2/50 (Daimyo: 2/34 / 2/35 unless mode 2) | 0xdbf168 (match4u W), 0xdbf4a4 / 0xdbf4e8: em 19 + variant 0 -> 34 / 35, else 49 / 50 | kept (C) |
| 0x8fcf4c (0x8fce5c, eating action, step 2; the only `cmp 108` with its own target) | eating cost 0x93bac0(this, 1, 20) (Daimyo 30) | 0xdba428 step: 0x9cf7c(this, 1) at 0xdba494 (cost from [this+0x75f0]+196, shared record) | DROPPED (data-driven, Black Diablos' lesson); twin S (motion order differs: GU 0x30b then 16, 4U [0x8fd008] then 16); GU's record value OPEN |

- Outside uEm107: 0xbe9c64 and 0xbee32c compare 107 / 108 as a family (same branch) (C): nothing to port.
- GU variant tests that change variant 1 against variant 0 (C, scratch vreads.py over 0xdb7070..0xdc6f6c, every
  `movw #0xb5f5`): the four "kept" rows above, plus
  - 0xdbccd4 (0xdbcc00 = 4U 0x900bf8, uShell016 post): GU posts the G kind only for variant 0 at rank >= 5, so
    variant 1 always gets the low-rank kind (see 3);
  - slot 132 0xdb99f8: variant != 0 takes the other parts-state path (0xdb9a00, record +0x12 thresholds; Stonefist's,
    S) instead of variant 0's 0xdb9b90 (see 4).
  Every other variant read is `== 4` (Stonefist) or a family test; tools/variants_gu.py misses the variant-1 test at
  0xdbc618 (the register is reused) and reports 0 shell posts (GU posts these shells through 0x3faf28 / 0x3fc428, not
  0x48c4f0).
- How found: cls.py; `tools/dis4u.py` at each site; `tools/match4u.py 4u ADDR`; GU motion / attack constants with
  ggrep.py; floats read with h.py.

## 2. AI table (EMC)
- em108.arc's `enemy\em108\data\em108_cmd` is BYTE-EQUAL to em107.arc's em107_cmd (C, mot2.py). So 4U Plum's AI is
  Daimyo's table, branching on the species in one script only: g0 s3 (op 0x46 cases 0x6c / 0x6b) (C, emcsw2.py).
- GU em019_00_cmdtbl kept those branches as variant switches (op 0x92 01 01 = variant 1) with one change (C, s3.py):
  4U Plum's first block is `29 01 64 -> 20 13; else 6a 01 06 -> 20 14 (g0 s20), else 20 06`; GU variant 1 has
  `29 01 64 -> 20 13; else 20 06`: the rank case (op 0x6a, 6) -> g0 s20 is DROPPED. Daimyo's `6a 01 05` is kept. Plum's
  two quests have quest rank byte 0x8b = 5 (C, quest01.arc m10820 / m10829), so with ">= 6" (Stygian's reading of
  op 0x6a) s20 never ran in its 4U quests (S); g0 s20 itself is byte-equal in GU and reaches the same actions as
  s6 / s19 (C, who.py). Also GU removed the common lead block `29 01 64 6f 00 07 ... 14 6d` (both species) and added
  `92 02 -> 20 15/16/17` (GU's own scripts 21..23) for other variants.
- Actions only Plum's branches reach in 4U: 6/8, 7/25, 7/36; Daimyo-only 2/8, 2/9 (C, reach.py). In GU variant 1
  still reaches 6/8, 7/25, 7/36 (g0 s6 / s19, g1 s87, s116..120) (C). GU variant 1 also reaches 2/8 / 2/9 through GU's
  root g0 s25 -> g1 s147 (C, path.py); which variants GU's code sends to g0 s25: OPEN (not searched).
- Conditions (`6f 00 n`): 4U uses 5, 6, 7 (7 only in the removed g0 s3 lead block, 5 only in g16 s0); GU uses 6 only
  (C, cond.py). No species test found in 4U slot 51 0x9040bc (no em compare there, xref) nor a variant read in GU slot
  133 0xdb9434 (C).
- GU motions: banks 0 / 2 / 3 of em019_00 have every 4U em107 slot with the same frame counts (GU adds bank-2 slots 1,
  7, 50); motion 0x219 (bank 2 slot 25) is present (C, mot2.py).
- How found: emcsw2 / s3 / reach / who / path / cond (aiclosure.tokens, emc.em_only), quest01.arc bytes.

## 3. Shells / projectiles / statuses
- 4U uEm107 posts two shells, neither behind a species test (C): slot 48 0x9035d0..0x903608 -> 0x661d18 (uShell005,
  r3 = 31, s0 0.8); 0x900bf8 -> 0x6620c4 (uShell016, kind 22, or 23 at quest rank >= 5 / W+0x797e == 1). So Plum
  fires exactly Daimyo's shells, and at G (its quests) kind 23.
- GU em019_00.arc: shell\em\em019_00_shell01 (1 kind) and _shell02 (kinds 0 / 1) (C). GU twins: 0xdb9034 posts
  via 0x3faf28 (= 4U 0x661d18, match4u) with a variant-4 branch only (variant 1 = Daimyo) (C); 0xdbcc00 posts via
  0x3fc428 (= 4U 0x6620c4) with field +8 = 1 only for variant 0 and rank >= 5 (0xdbccdc / 0xdbccf4), else 0 (C). The
  pairing 4U kind 22 / 23 <-> shell02 kind 0 / 1 is S. -> Plum at G would get the low-rank kind in GU: hook 0xdbccd4
  (treat variant 1 as 0) (S).
- Statuses: 4U attackdata of em107 and em108 is byte-equal (C), so Plum's hits carry Daimyo's statuses; only the
  0x21a slam uses record 50 instead of 37. 4U records 37 / 50 differ only at byte 26 (0x10 -> 0x12, meaning OPEN). GU
  em019_00_attackdata: 58 records, record 50 empty; most records differ from the 4U conversion (GU retunes), so record
  50 must be added in GU's form (from 4U 50 with GU 37's retune pattern) (S).
- No Plum-only effects or sounds exist (4); no blast / own element.

## 4. Its shell (the skull it wears), parts, model
- Model: own MOD em108 (22 meshes, 40 bones, 3 materials, 6092 verts) vs em107 (22 / 40 / 3, 5390); same group ids
  (0..4, 50, 100..104) but other vertex counts per group (group 0: 4605 vs 3834; groups 3 / 4: 10 / 11 vs 79 / 8;
  100..104 larger) and other bounds (y max 494 vs 609, z min -950 vs -887): a different shell shape, NOT a recolour
  (Black Diablos' recolour rule does not apply as is) (C). Which skull it represents: G (look at footage / the model).
  GU's em019_00 MOD (26 meshes, 41 bones, 2 materials; no material 'virus' group 50) is Daimyo's (C).
- MRL em108: the same three materials (body, bone, virus) as em107's, order swapped, own textures em108_01 / 02 /
  02_NM / 03; no material animation records in either (C, mrl.py dump).
- Parts / break states: emd part rows (emdata4u.part_rows) equal em107's (C). Hurt volumes differ: bodydata 23 vs 22
  records, cambody 12 vs 11; the extra / changed records are on bones 0 / 61 / 71 / 142 (142 = the shell bone, S)
  (C for the counts). 4U parts code: slots 39 / 40 (0x8fca40 / 0x8fcc64) test the family only (C).
- GU slot 132 (0xdb997c): variant 0 -> 0xdb9b90 (part 5 -> states 1 / 2, part 6 -> 3 / 4, ...); every other variant
  -> 0xdb9a00 (other record offsets: Stonefist's, S) (C for the branch). Plum must take variant 0's path (hook at
  0xdb99f8 or own slot-132 logic from its 4U rows) (S). Slot 118 0xdb70fc also tests variant 4 only (C).
- How found: mod.parse group / material / vertex sums; emdata4u.bodydata / part_rows; GU 0xdb997c by hand.

## 5. em108.arc summary (100 entries) (C)
- 93 entries are em107.arc's paths with the same bytes: motions (enemy\em107\mot\em107_0/2/3, cam), all 25 EFLs,
  the MEF, effect base files, sound call, both sound banks and 53 waves. Own: em108_cmd (= em107_cmd's bytes), MOD,
  MRL, 4 textures. -> No Plum-only motions, effects, sounds or material animations: GU em019_00's motions / effects
  / sounds serve it; only the look (model + textures) and the class-code points of 1 differ.
- How found: arcsum.py, mot2.py.

## 6. Area data (Dunes)
- GU em019_00 area_link / area_eat / area_select cover maps 5, 6, 22, 23, 24; map_info exists (C, xfs parse). Map 5 =
  Dunes: no own area files needed for the hop table.
- 4U em108 = em107 on stages 17 and 18: hop table (emd word 14), stay list (word 15) and stay timers (word 17) are
  equal (C, routes_seltas.emd_stage); the routing script is the same table (2); sleep / eat (slot 66 0x904578, family
  test at 0x90459c): stage 17 / 18 sleep area 3, eat area 3 (C; maps/4u/dunes_night/package.toml has the same).
- GU map 5 vs 4U stage 17 (routes4u.gu_against_4u, both species alike): every hop agrees; map_info differs: GU stay
  areas [1, 2, 3, 4, 7] (4U also 5), GU timers 60/40/180 s (areas 1, 4) and 90/30/300 s (7) vs 4U 90/40/210, 90/30/180,
  120/40/300 s; areas 2 / 3 equal (C). A faithful Plum needs its own map_info block for map 5 (4U values); routes_native
  / the dunes_night generator already build em019_00's map-5 files from 4U stage 18 (= 17) (S).
- emd header words 14 / 15 / 17 etc. do differ between em107 and em108 for OTHER stages (C: block diff), irrelevant
  for Dunes-only quests.
- How found: em019_00.arc entries + tools/xfs.py, routes_seltas.emd_stage, routes4u.gu_against_4u.

## 7. Data: HP, hitzones, breaks, carves (C unless marked)
- etd: base HP u16 +0x10 3300 (Daimyo) -> 3500 (Plum). Hitzone tables (words 7 / 8, 10-byte rows): columns 3 / 5 / 6
  change in rows 0..5 (e.g. row 0 30 / 20 / 35 -> 20 / 35 / 25): fire-like column down, thunder-like up (S for the
  column roles; 4U Plum is weak to thunder). Word 10: third float 1500 -> 1700 (meaning OPEN). Word 24 (trap times,
  BD lesson): last pair 18 / 23 -> 16 / 21 (dt_convert keeps GU's here: port by hand). Word 4: a 10 -> 0. Word 45:
  [10, 20, 35] -> [10, 35, 25] (OPEN). attackdata and hitsize equal em107's.
- emd: header words 1, 4, 7, 9, 12, 18, 19, 23, 32, 41, 44, 46 differ besides the stage tables and bodydata: OPEN.
- Breaks: em108 break base 1176, 4 groups, rank 3 (G) only: items 3 / 3 / 4 / 3 (em107: base 1160, 4 groups at ranks
  2 and 3). Carves: points 0..3 and shiny set 0 have G tables only. (loot.py; its rank-3 groups 4..7 are the next
  base's: read groups 0..3.) Which 4U groups map to GU's bui conditions: OPEN.
- How found: dt.py (emdata4u), loot.py (hagi4u / items4u).

## 8. Blockers / core needs
- Registry index: pool [137, 170], 166 used (Ash Kecha Wacha may take the next) (C).
- Hooks in uEm019_00 (variant 1): attack 37 -> 50 at 0xdb88cc (+ add attackdata record 50); eating cost (0x9cf7c at
  0xdba494, 4U 20); slot 132 path (0xdb99f8); G shell kind (0xdbccd4). The kept branches need nothing (1).
- Data: own MOD / MRL / textures (look route = user decision), bodydata / cambody, etd HP / hitzones / word 24 by hand,
  map_info block for map 5, breaks / carves (G only), monsterName (core 3.3.0 append), save lease.
- AI: GU's table serves variant 1 as is (the rank-6 g0 s20 case never ran in its 4U quests, S); g0 s25 -> 2/8 / 2/9
  for variant 1 OPEN.
- Quests: m10820 'Hit List' (Plum only) and m10829 'Claw Clash' (Plum + Daimyo), both 4U stage 17 (+0xC4 low byte),
  quest rank 5 (G), guild -> hub G. Also: 4U m10821 (= Tigerstripe's GU 11493) has Plum as intruder, weight 50 (C,
  allocations.toml comment): a guest_add candidate once the port exists (memory: ported monsters as intruders).

## Open
- GU's eating-cost record value for em019_00; byte 26 of attack records 37 / 50; etd word 10 / 45 and the other emd
  words; which variants reach GU g0 s25; shell02 kind 0 / 1 = 4U kind 22 / 23 (S); break group -> GU cond map; which
  skull Plum's model shows.
