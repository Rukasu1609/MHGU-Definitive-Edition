# Ash Kecha Wacha: 4U study (2026-12-09, read-only)

Work list for porting 4U Ash Kecha Wacha (em 90) into GU's Kecha Wacha class uEm065_00 as variant 1 (ID 0x141).
C = read in code / data, S = strong inference, G = guess. 4U = MH4U v1.1 (dump/4u/mh4u.asm), GU = MHGU 1.4 main.
The 2026-11-01 progress note (abandoned attempt) was used as hints only; where it was wrong it is said so below.
Scratch scripts: the session scratchpad (outside the repo, not kept): ash\ (emcsw2, reach, cond,
stg, shells, shk, arcsum, motcmp, area, dt, loot .py; numbers only).

## 0. Identity
- 4U: Ash = em 90, run by uEm020 (DTI 0x10b62dc, vtable 0xe66794; class code about 0x739000..0x747020; Berserk's
  uEm022 starts 0x747024) with Kecha (em 20). em090.arc ships Kecha's AI table (`enemy\em020\data\em020_cmd`, same
  bytes as in em020.arc) and Kecha's sound call (`sound\call\em\em020`, same bytes) (C).
- GU: Kecha 0x41 = em065_00 (only arc of em065 in the RomFS: no GU variant ships) (C). GU class uEm065_00, vtable
  0x17e17ec, slot 125 = 0xf588b8 (category switch at 0xf588cc), slot 133 = 0xf4d1f0 (AI conditions) (C).
- allocations.toml: no Ash entry; em_id 0x141 not used (C); registry_index pool [137, 166] is FULL (166 = Berserk
  Tetsucabra) (C) -> see 7.
- How found: tools/a4u.py dtis() / raw vtable words; tools/match4u.py (pairs built 2026-12-09 into dump/match4u);
  GU RomFS file list; grep allocations.toml.

## 1. 4U species tests of em 90 and their GU twins
4U compares with W+0x1c0 == 90 (xref): 10 in uEm020, plus em-20 tests whose else-branch is Ash (C). GU twins by
tools/match4u.py and by motion ids / callees (C unless marked).

| 4U fn (where) | what Ash does differently in 4U | GU twin | GU |
|---|---|---|---|
| 0x73cd1c x2 (0x73ce84, 0x73ceec; motions 0x275 / 0x279; called by slot 48) | action number 72 / 73 counts as "in window" (flag 2) without the frame test | 0xf4c170 (0xf4c300 / 0xf4c330: variant 1 and (+0x73e1 & 0xfe) == 72) | kept (C) |
| slot 75 0x7454dc (0x745508) | Ash flag [this+0x8d88]+0x14 == 1 acts like rage (W+0x530): timer [+0x8d88]+40 set to 1.0 unless motion 19 / 40 / 0x50f | slot 168 0xf58b2c (variant via [+0xcac0] - 0x14cb = +0xb5f5; flag = [+0xcac0]+3) | kept (C); tools/variants_gu.py MISSES this read (offset arithmetic) |
| slot 48 0x7459d0 (0x745a1c) | rage or Ash flag -> skips the reset (+0x42c = 0x8000, 0x936ea8(0), 0x73cd1c) | slot 130 0xf4d4b8 -> 0xf4d94c (0xf4d9bc: variant 1 and (0x8172c or flag+3)) | kept (C) |
| slot 47 0x746058 (0x746094, 0x746804) | at every action start: clear Ash flag; set it for 1/6, 8, 13, 14; 2/2, 3, 4, 6, 7, 20; 3/57, 61; 7/7, 18, 19, 21, 22, 24, 25, 29, 30, 56, 59, 60, 65; 10/171, 173, 190 | 0xf4c7ec (+0xf4c638 slot 129: clear [+0xcac0]+3 for variant 1; 0xf4cdf0 switch) | kept: cat 1 mask 0x6140, cat 2 mask 0x1000dc, cat 3 57 / 61, cat 10 171 / 173 / 190 = 4U's (C); cat 7 jump table not decoded (S) |
| 0x73f524 (0x73f5e8; motion 0x24e) | sound 206 at joint 131 at four frames (table 0x73f82c, counter W+0x145); shots: uShell003 kind 155 (Kecha 46) and uShell012 sub 31 (Kecha 0) at frames 108 / 130 / 150 | 0xf538a4 | counter kept, sound DROPPED, every shell post skipped for variant != 0 (0xf539e4 ldrb variant; bne 0xf53af4) (C) |
| 0x73f8a4 (0x73f964; motion 0x250) | same pattern: sound 206 at joint 131; uShell003 155 / uShell012 31 | 0xf53b4c | counter kept (0xf53bfc), sound DROPPED, posts only for variant 0 (0xf53c9c / 0xf53d28) (C) |
| 0x742a88 (0x742b58; motion 0x24d) | same: sound 206; uShell003 155 / uShell012 31 (Kecha 46 / 0) | 0xf56aa0 | counter kept (0xf56b44), sound DROPPED, posts variant 0 only (0xf56bdc) (C) |
| 0x741050 (0x741690; motions 0x272 / 0x273; Ash-only actions 7/72 / 7/73) | sound 206 series; uShell003 155 / uShell012 sub 32 (Kecha 46 / 5); then 0x94ef9c(7, 74) for mode 1 | 0xf5513c (variants_gu lists it under 0xf52100: reads 0xf55638 / 0xf556fc) | counter kept, sound DROPPED, posts (0x116 / 0x117) variant 0 only (S: same shape as above, read to 0xf558c0) |
- CORRECTION of the old note: "effect 206" is not an effect. 4U 0x312484 is the sound request at a point (module/se4u.c:
  GU twin 0x4efb98; berserk notes), r1 = 206 = a sound id, position = joint 131 (0x93093c(this, 131)) (C for the call,
  S for "sound").
- Outside the class (not Ash-specific, S): 0x306a68 (shared, em 20 and 90 take the same branch: 0x954e48), 0x949634
  (posture lists with 90 and 20 both), 0x392508 (MEF queue code: a case for em 20 ONLY at 0x39265c, Ash does not get
  it; what it posts: OPEN, read only to the callback [0x3932bc]+4).
- 0x744a88 / 0x7465c4: em switches on ANOTHER unit's number (lists 83..98 / 25..195), not self tests (S).
- How found: `tools/xref.py 4u em 90` and `em 20`; grep `cmp .*#90` (86 hits, 0x1c0 load within 12 lines);
  `tools/dis4u.py -f`; `tools/match4u.py 4u ADDR`; `tools/variants_gu.py uEm065_00`; GU main.asm by hand;
  `tools/xref.py gu field 0xcac0` for the GU flag.

## 2. AI table (EMC)
- 4U: Ash has no table of its own: em090.arc's EMC is `em020_cmd`, byte-equal to em020.arc's (C). Groups 23
  [19, 96, 9, ...]; GU em065_00_cmdtbl 21 groups [21, 118, ...]; 124 scripts byte-equal, 17 differ (C).
- 4U em switches (op 0x46) and GU variant switches (op 0x92), all of them (C):
  - g0 s0 (area move): 4U `46` em 20 -> `20 0d` (g0 s13), else (Ash) -> `20 12` (g0 s18). GU: no switch, `9e 00 00`
    then always `20 0d`; GU's g0 s13 = `94 00 00 95 00 00` (GU area opcodes). GU's g0 s18 still holds Ash's 4U
    script with stages renumbered 1 -> 11, 3 -> 13 (blocks byte-equal to 4U's otherwise) but nothing in the table
    reaches it (a root) (C); whether GU class code picks g0 s18 by number: OPEN (not searched).
  - g0 s2: three `46 01 5a` (em 90) cases -> `20 11` / `20 10` / `20 10` (Ash's selectors g0 s17 / s16), kept in GU as
    `92 01 01` cases; GU changed one Kecha else-branch (`20 03` -> `4b 00 00 13 00`) (C).
  - g1 s85: em 20 -> `00 02 02` (2/2), else (Ash) `1d 00 00 55`: kept as `92 01 00` (C).
- Actions only Ash's branches reach (closure from the roots, em_only filter; same set in 4U and GU): 2/20, 2/22, 7/67,
  7/72, 7/75; scripts only Ash: g0 s16, s17 (s18 in 4U), g1 s86..s89, s91..s95 (C). Kecha-only: 1/82 script, g0 s3 /
  s4 (and s13 in 4U).
- GU handlers exist for all of them (category switch 0xf588cc: cat 2 = 0xf4efe8, cat 7 = 0xf5768c) (C): 2/20 -> 0xf4eea0
  (r1 0; starts motion 40 at 0xf4eeec), 2/22 -> 0xf4ec64(6), 7/67 -> 0xf53770(2), 7/72 / 7/73 -> 0xf5513c(1 / 2, 1),
  7/75 -> 0xf54b38(4). In 4U 2/20 / 2/21 = 0x7436fc cases 20 / 21 -> 0x73cbb8 (motion 40, then 7/71) (C).
- Conditions (`6f 00 n` = class slot 51 / 133): 4U slot 51 0x7469b0 answers 0..7, GU slot 133 0xf4d1f0 0..6 (C);
  condition 7 (4U W+0x544 != 0) is used only in 4U g16 s0 (with 1/9, 1/14, which GU's table dropped) - Kecha and Ash
  alike, not an Ash issue (C). No condition tests the species (C: no em test in 0x7469b0).
- How found: scratch emcsw2.py / reach.py / cond.py (aiclosure.tokens, emc.em_only), `tools/aiclosure.py
  dump/4u/romfs/data/em020.arc dump/4u/romfs/data/em090.arc gu:em065_00`, GU jump tables resolved by hand (jt.py).

## 3. Shells / projectiles
- 4U posts (C): 0x663220 -> 0x661c5c -> 0x660e88(family 3) = uShell003 {byte 1, kind}; 0x661f6c -> 0x660e88(12) =
  uShell012 subtype. Kecha: uShell003 46, uShell012 0 / 5. Ash: uShell003 155, uShell012 31 (0x24d / 0x24e / 0x250)
  and 32 (0x272 / 0x273).
- uShell012 tables (addresses from monsters/4u/red_khezu/tools/shots_em003_01.py) (C): sub 0 / 5: flight fx (31, 0) /
  (31, 7) = em020_000 / em020_009, impact (31, 9) = em020_011, records 0 / 4; sub 31 / 32: (66, 0) / (66, 7) =
  em090_000 / em090_009, impact (66, 9) = em090_011, records 26 / 27; all life 180, start sound 202, hit sound 204.
  Records 0 vs 26 and 4 vs 27 differ only at +0x0c (1 -> 5) and +0x0d (4 -> 0): the status bytes (G: water vs mud).
- uShell003 kind 46 / 155: the blast tables Red Khezu reads (0x101dfcc fx, 0x1021a08 scale) give "none" for both, and
  kind 155 is past uShell001's tables: what 46 / 155 carry (hit record, visuals): OPEN.
- GU: shell rows (table 0x48c388) 0x116 = em065_00_shell00 (EmBase00, 1 kind), 0x117 = shell01 (EmBase01, 4 kinds),
  0x118 = shell13 (6 kinds), 0x119 = shell23 (C). Kecha's posts: 0xf538a4 0x117 (4U uShell003 46 branch) / 0x119
  (4U uShell012 0 branch); 0xf53b4c 0x404e14-family + 0x117; 0xf5513c 0x116 + 0x117 (C for the ids, S for the
  4U <-> GU pairing).
- GU posts NOTHING for variant 1 in all four shot handlers (1 above). Ash's shots need the core shellswap pattern
  (module/shellswap.c): copies of GU families 0x117 / 0x119 (and 0x116 for 7/72) with Ash's hit records 26 / 27
  status, Ash's em090 EFLs on its PEL, posted from hooks at those four handlers for variant 1 (S).
- 4U sound 206 at joint 131 in each shot move: dropped by GU (C), to be posted by the module (core se4u.c) (S).
- How found: `tools/dis4u.py -f 0x663220 / 0x661c5c / 0x661f6c`; shk.py (Red Khezu's check_4u addresses), shells.py
  (shell table row -> file path via file-ID table and em065_00.arc path hashes).

## 4. Effects, sounds, model, motions (em090.arc, 100 entries; em020.arc 98) (C)
- Own files: 96 (61 byte-equal to em020's twin after renaming em020 -> em090; 33 differ); shared paths: em020_cmd,
  e020_cam, sound call em020, snd_common.
- Model: own MOD (34 meshes / 40 bones / 6 materials / 5735 verts vs em020 31 / 40 / 4 / 5648); groups 0, 12, 13,
  103 etc. differ in vertex counts; one more texture (em090_03_BM). NOT a pure recolour (Black Diablos' rule does not
  apply as is) (C); the look route (4U model vs GU model recolour) is a user decision (memory: Emerald's 4U shape).
- MRL: two CBMaterialConstant materials (em020: one) -> GU constant template (Desert Seltas lesson); whether they
  carry material animation tracks: OPEN (mrl.py dump lists no 'anim' lines; check before opting in).
- Motions: banks 0 / 2 / 3 / 5 (LMT). Bank 0: Ash 41 slots, slot 40 used only by Ash; banks 2 / 3 / 5: same slots and
  frame counts as em020. GU em065_00 bank 0 has 39 slots: slot 40 absent, yet GU 2/20 (0xf4eea0) requests motion 40
  -> the variant's bank 0 must carry 4U slot 40 (tools/lmt.py grow / splice) (C).
- Effects: own MEF em090_0, own effect model ef_em090 (+ texture), 16 own EFLs em090_000..014, 017, 018, 102 (all
  differ from em020's). MEF group detail: OPEN here (old note: groups 90 / 0 / 6 / 8 / 13; not re-verified).
- Sound: own bank snd_em090 (both types), own waves; 5 waves differ from em020's: se_breath_pre_atk, se_breath_att,
  se_shell_seq, se_shell_impact, se_breath_atk_fail (its shots); call file = Kecha's (C).
- How found: arcsum.py, motcmp.py, `tools/mod.py` parse, `tools/mrl.py dump`.

## 5. Area data
- GU em065_00 manifest fields 40..44 exist (area_link, area_eat, map_info, area_select, area_patrol) and cover GU maps
  11 (Ancestral Steppe) and 13 (Primal Forest) (C; stage map 1 -> 11, 3 -> 13 from GU's own g0 s18 renumbering, C).
- 4U Ash differs from Kecha (C, routes4u.gu_against_4u with em090 vs GU em065_00):
  - Stage 1 / map 11: Ash's routing (g0 s18 stage 1) uses area 3 (2 -> 3, 3 -> 2/4/8, 8 -> 3) and stays there
    (emd timers area 3: 120 / 120 / 270 s); GU's map 11 links have no area 3 and map_info stay areas are [2, 4, 8, 9].
    Kecha's 4U stage-1 routing (g0 s13) is only 3 lines (areas 4 / 2 / 8). Stage-1 timers differ (Ash 2: 45/45/120,
    4: 120/90/180; Kecha 2: 90/60/270, 4: 45/45/120).
  - Stage 3 / map 13: Ash's g0 s18 stage-3 block differs from Kecha's s13 (weights / back-area cases); Ash's timers
    1: 60/45/150, 2: 45/90/120, 4: 180/60/270 (Kecha 1: 60/45/120, 2: 180/60/270, 4: 45/45/120); GU retuned all
    (90/50/180 ...). Common: 5 -> 7 has no GU normal link; sleep 1 -> 7 GU via 4, 4U via 2 or 4.
  - Sleep / eat (4U uEm020 slot 66 0x746cd4, no species test): stage 1 sleep 9, stage 3 sleep 7, hunger area 2 on
    both (C for the constants; "sleep" / "eat" roles by the Berserk pattern, S).
  -> Ash needs its own area_link / map_info / area_select records for maps 11 / 13 (Red Khezu pattern:
     routes4u.select_file) (S).
- tools/routes4u.py routing() does NOT follow the 4U em switch in g0 s0: it printed s18 for stage 1 and s13 (Kecha's)
  for stage 3 for BOTH em020 and em090. Use the s18 blocks for Ash (scratch stg.py) (C).
- leave4u / spots4u need an allocations entry name: not run, OPEN until the entry exists.
- How found: area.py (manifest of index 53 -> file IDs -> em065_00.arc), `tools/routes4u.py em090 1|3`, stg.py.

## 6. Data: hitzones, parts, breaks, carves
- emd / etd (C, emdata4u): attackdata equal to em020's, hitsize equal, cambody equal; bodydata differs (1204 vs 1160 B,
  one more record; old note: record 0 + bone B -> 0xFFFF, not re-checked). etd: base HP u16 +0x10 3800 -> 3500
  (S: HP); etd words 7 and 8 (10-byte rows, S: the two hitzone tables) differ in 15 / 14 bytes; words 1 / 4 differ
  only in the header. emd: 15 header blocks differ (routing, timers, points etc.).
- Parts visibility rows (emd +0x88): row 5 group 104 (Kecha) -> 102 (Ash); rows of groups 8 / 9 swap their modes (C).
- Breaks: 4U em 90 has break rewards at rank 3 (G) only, ranks 0..2 empty (C, items4u layout). Which 4U groups map to
  GU conds (old note: 0 / 2 / 3 / 4 -> 10 / 20 / 30 / 40): OPEN, read GU em065_00's bui conds before building.
- Carves: points 0..3 and shiny set 0 have G tables only (low / high absent) (C).
- How found: dt.py, loot.py (hagi4u / items4u readers).

## 7. Blockers and core changes
- registry_index pool [137, 166] full -> raise the pool's upper bound (allocations.toml comment: no code limit below 256,
  REG_COUNT counts) = a core / maintainer change (C for "full").
- Save: lease (no free save index; the old note's `save_shared` core change is not in this core) (C).
- Name: monsterName entries appended past 268 (core 3.3.0) (C from allocations comments).
- Shells: shellswap core exists; Ash needs new family copies + hooks in 4 GU handlers (S).
- Area: own area files for maps 11 / 13; GU's g0 s0 has no Ash branch, so only data steer its moves (S).
- Motion 40 in bank 0 (2/20) (C). Sound 206 posts (C).
- Quests (m01020, m10804, m10817, m10832) were not re-read here; placement per memory "quests only as in 4U".

## Open
- uShell003 kinds 46 / 155 contents; 0x392508's em-20-only post; GU class picking g0 s18 by number; cat-7 action list
  of GU 0xf4c7ec; MEF group detail; MRL constant tracks; break group -> cond map; leave / spots tools.
