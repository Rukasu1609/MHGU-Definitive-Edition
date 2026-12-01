# Frenzy and Apex (4U) -> GU

Status: Phase 0 and 1a (research) done 2026-11-29; tools/frenzy_arc.py (list C arcs) built; Phase 1 (engine) next. Marks: C = read in code or data, S = strong,
G = guess. Addresses: 4U = MH4U v1.1 (dump/exefs_v11/mem.bin, base 0x100000), GU = MHGU v1.4 main offsets. W = the 4U
enemy work struct `[enemy + 0xe28]`; GU rec = the GU enemy record (module/game.h). Timers count frames at 60 fps.

## Scope (the maintainer's decisions, 2026-11-29)
- Frenzy for the species 4U can frenzy that exist in GU (list C, 29) or are already ported (list B, 8); Apex for all
  8 Apex monsters. The 14 frenzy species in neither GU nor the mod (Pink Rathian, Azure Rathalos, Blue Yian Kut-Ku,
  Purple Gypceros, Brute Tigrex, Great Jaggi, Emerald Congalala, Red Khezu, Ruby Basarios, Ash Kecha Wacha,
  Berserk Tetsucabra, Black Diablos, White Monoblos, Plum Daimyo Hermitaur) wait for their own ports. Black Diablos
  and Blue Yian Kut-Ku came with PR #60 (2026-11-30): the maintainer had them frenzy-capable too ("Black Diablos and
  Blue Yian Kut-Ku" below).
- Quests: every 4U frenzy / Apex quest whose bosses all exist in GU or the mod (53 ROM + 14 DLC; no Grudge Match),
  plus the frenzy states the ports' quests dropped (m00911, m01029, m10612, m10616, m10818, m10914, m10928; m10830
  is added).
- GU-native frenzied bosses keep GU's own ID: our quests with one load our copy of the species' arc (GU's arc + 4U's
  frenzy layer); GU's files and GU's own quests stay untouched. Apex monsters are 8 registry variants (4U gives them
  their own data) with a variant-read alias: each Apex class reads its parent's variant (Najarala's class reads
  Tidal's 1, the others 0), as em013_06_alias.c does for G-rank Crimson Fatalis, so no Apex runs another
  subspecies' code (Diablos' class reads its variant 233 times). GU's leftover "variant 3" Apex gates (Rajang slot
  133 0xdefd18, Najarala 0xf7ccf8 / 0xf8af48, Seregios 0xfdddf8, Deviljho's one `cmp #3`) test our Apex state
  instead, and every user of the full ID (rec+0xb5f0) in those classes is checked first. Wystones are ported.

## Which species (C)
- 4U gate 0x684970(mgr, em id), called only from the spawn setup 0x93f6e4: a species switch passing 59 ids, 51
  species + the Apex ids 112 Rajang, 113 Deviljho, 114 Zinogre, 115 Gravios, 119 Diablos, 120 Tidal Najarala,
  121 Tigrex, 122 Seregios. Not eligible: Gold Rathian, Silver Rathalos, Savage Deviljho (43), Furious Rajang (45),
  Raging Brachydios, Molten Tigrex, the Magalas, every Elder Dragon, Dah'ren Mohran, small monsters.
- The 4U models agree: the MRL material animations Normal_to_VirusLv1 / VirusLv1_to_Normal (frenzy) and the VirusLv2
  set (Apex, with Lv1 <-> Lv2) exist exactly for the gate's species, except Furious Rajang (has them, fails the gate;
  0x93f6e4 also resets em 45's state to 0).
- List B (ported): 41 Black Gravios, 49 Stygian Zinogre, 92 Tigerstripe Zamtrios, 93 Tidal Najarala, 94 Desert Seltas,
  95 Desert Seltas Queen, 96 Shrouded Nerscylla, 101 Monoblos. List C (GU): 1 Rathian, 2 Rathalos, 7 Yian Kut-Ku,
  9 Gypceros, 11 Tigrex, 13 Gendrome, 14 Iodrome, 16 Velocidrome, 17 Congalala, 19 Rajang, 20 Kecha Wacha,
  21 Tetsucabra, 22 Zamtrios, 23 Najarala, 25 Seltas, 26 Seltas Queen, 27 Nerscylla, 30 Yian Garuga, 36 Khezu,
  38 Basarios, 40 Gravios, 42 Deviljho, 44 Brachydios, 47 Lagombi, 48 Zinogre, 88 Seregios, 99 Diablos,
  105 Cephadrome, 107 Daimyo Hermitaur.

## 4U: the state
Field names are the game's own debug property names (registration 0x92a31c..0x92a478, C):

| field | name | meaning |
|---|---|---|
| W+0x53a u8 | mVirusMonster | frenzied |
| W+0x53b u8 | mPreVirusMonster | frenzy pending (start action due) |
| W+0x53c f32 | mVirusWaitTimer | time until the frenzy |
| W+0x540 f32 | mAntiVirusWaitTimer | no-overcome window (60 s from each start) |
| W+0x548 f32 | mVirusChangeTimer | cooldown after an overcome |
| W+0x7983 u8 | mVirusType | spawn state 0..24 |
| W+0x7ae0 f32 | mPerfectVirusWaitTimer | time until Apex ("Perfect Virus") |
| W+0x7e80 bit 0x20 | | Apex now |

Also W+0x544 (frenzied at spawn or overcome once), W+0x545 (Apex once), W+0x790c (material animation state),
W+0x790d (virus pose byte), W+0x7af3 / 0x7af4 / 0x7af6 (times overcome / threshold / counter), W+0x7ae6 / 0x7ae8 /
0x7aea (the same for Apex weakening).

The spawn state comes only from the quest spawn record byte +0xF: written at 0x91e410 through 0x6b6f90 (states 20 /
21 reroll from tables 0xe080b8 = 9..19 / 0xe06eb8 = 10..13, 0). The setup 0x93f6e4 runs only if W+0x797f is 0 or 7
(G: a quest-set monster type) and the gate passes (C). Nothing else frenzies a monster: no spreading from Gore
Magala, no random frenzy (C). Quests use states 1, 2, 3 (frenzy), 9, 22, 24 (Apex); 4, 5, 10..21 and 23 are unused.

| state | at spawn | then |
|---|---|---|
| 0, 6, 7, 8 | none | none |
| 1 | frenzied | cyclic frenzy |
| 2 / 3 | timer 5..8 min (30 s ticks, 10 % each after 300 s, else 480 s) / 480 s | frenzy at the timer or HP < 75 % |
| 4 / 5 | 7..10 min (15 % per tick after 420 s, else 600 s) / 600 s | same, HP < 50 % |
| 9 | Apex | cyclic Apex |
| 10..13 / 14..17 / 18, 19 | Apex countdown 60 / 120 / 180 / 300 s | Apex at the countdown or HP <= 90 % / 75 % / 50 % |
| 22 | countdown 600 s | Apex at 600 s or HP <= 75 % |
| 23 | countdown 120 s + frenzy at 7200 f | Apex countdown runs only while frenzied |
| 24 | countdown 60 s | Apex at 60 s |

Timer records: 0x68e524(mgr, state, rand, again), 10-byte rows {u16 step_s, u8 chance %, u8, u16 after_s, u16
max_s, u16 hp %}; table A 0xf3a2b8 (first frenzy, states 2..5), table B 0xf3a2fe (re-frenzy: 50 % per 30 s after
60 s, else 300 s) (C).

## 4U: the cycle (C)
1. Arming (per frame 0x93f51c): the timer or the HP rule sets W+0x53b.
2. Start: the AI picker 0x945e60 (GU 0x8282c) asks 0x94b848; when pending, able to act, in combat and a hunter in
   range, 0x93d584(this, 16) requests action kind 16 from the class table `[W+0xb04] + 0x40`. The class action
   (per-species table below) sets W+0x53a = 1 and calls 0x9482d4 (W+0x540 = 60 s).
3. Overcome: the status evaluator 0x92712c (GU 0x9a34c) feeds the per-hit build-up s16 W+0x4ee into 0x93732c: the
   counter W+0x7af6 grows; it decays 1 per 900 f after 600 f without a hit. At the threshold (0x948174: per-em s16
   table 0xffecb8, alternatives 0xfff186 / 0xffedae, + 180 per earlier overcome), with W+0x540 <= 0 and no other
   block, reaction 8 runs: the class plays its overcome reaction (category 10, e.g. 10/217, 10/225) and calls
   0x937664: flag off, counter 0, W+0x548 = 60 s cooldown, the subquest counter, SE 0xef, table B timer.
4. Re-frenzy after the cooldown and the table B timer. No timer ends a frenzy: only an overcome, death or capture.
- Open: what W+0x4ee holds per hit (damage-derived or fixed); it decides how long frenzies last.

## 4U: what frenzy changes (C unless marked)
Frenzy and Apex share every effect: (W+0x53a or Apex) and a flag of the per-species frenzy block, a 40-byte block
at etd header word 32 (S for the location; read by 0x91b9d8 into W+0x7904):
`{u32 flags; f32 +4 (no reader found); s32 +8 tired s; f32 +0xc stamina x; s32 +0x10 hitzone add; f32 +0x14 rate x;
ptr +0x18 move speed table; f32 +0x1c move speed cap; ptr +0x20 attack speed table; f32 +0x24 speed cap}`.

| flag | effect |
|---|---|
| 0x1 | attacks marked 0x40000000 in attackdata become 0x8000000 = infecting (attackEx 0x933144 = GU 0x7dc2c; S for the meaning) |
| 0x2 | hit mode 2 when it hits another monster (G) |
| 0x4 | default target kind 0 -> 4 (setTarget 0x916bcc = GU 0xc6e14; meaning G) |
| 0x8 / 0x10 | motion speed: per action start a weighted random pick from the speed tables (e.g. 0.80..1.35), capped |
| 0x20 | tired state shorter by +8 s (-20 for most) |
| 0x40 | stamina change x (+0xc) |
| 0x80 | the attack's 3-bit power class +1 (S: stronger knockback) |
| 0x100 | hitzone values += (+0x10) |
| 0x200 | two rates x (+0x14) (G: reaction chances to items) |

- Rage lasts 3600 f instead of 2700 f while frenzied or Apex (0x93ef30 = GU 0xc992c; S for "rage").
- No attack-power multiplier was found.
- Look: uEnemy_vt92 0x94b154 plays the material animations by name (state W+0x790c: Normal, Virus, PerVirus, the six
  transitions; name table 0xe0e9bc); the vein meshes are emd visibility rows, condition 10 = frenzied or Apex
  (0x948378). Class code posts some effects with a frenzy mask (Nerscylla uShell001 15 / 96; Najarala and Monoblos
  mask 2).
- AI: EMC **op 0x80** = frenzy test (4U 0x953500), **op 0x91** = Apex test; op 0x87 is a target-in-area test (4U
  0x953818, the same in GU), not frenzy. 4U and GU share the EMC language (GU's first 146 ops = 4U's).

## 4U: hunter side, Wystones, rewards (C for the code, S for the readings)
- Hunter work pw = [player + 0xa29c]: virus_total +0x29a, virus_timer +0x29c, clear gauge +0x2a0 / max +0x2a2,
  berserk timer +0x2a4, +0x2a8 / 0x2ac / 0x2b0 timers, two AntiVirus item slots (type / level / timer / cooldown)
  +0x2c0..0x2d0.
- Infection 0xb24414: seeded by an infecting hit, the gauge fills over time; at 100 the hunter is infected for
  3600 f (2880 f with the skill check 0xd04f5c(player, 5)). The hunter's own damage drains the clear gauge
  (0xb40ad4 from the damage calc 0xbeaf94); at 0: overcome, 3600 f bonus (S: the affinity bonus), gauge max +20.
- AntiVirus items (S: Wystones): type 3 = damage x1.2 against a frenzied / Apex monster (0xb46f90), types 4 / 5 = no
  Apex hardness bounce (0xb485f8).
- Reward group 1 (frenzy crystals) at kill / capture (0x6aaaa8 -> 0x6a8920(mgr, em, 1, 2)) when the monster is an
  Apex species, was frenzied at spawn or overcome once (W+0x544), or is frenzied now. GU has Frenzy Shard 2134,
  Frenzy Crystal 2135, Vile Frenzy Crystal 2136; 4U's Pure Frenzy Crystal 1645 has no GU item: the mod appends it (3070).
- Subquests: quest conditions at questmgr+0xad68 (12 B: u32 flags, u16 em, u16 count); flag 0x4000 = suppress the
  frenzy N times (0x6b6e70: count - 1 when not 0, done when it was or reaches 0), 0x8000 = weaken the Apex N times
  (0x6b87ec). GU's subquest type byte indexes 4U's flag words (table 0x162a760: 8 = 0x204, 9 = 0x2004 = topple while
  mounted, C), so 4U 0x2004 = GU type 9 as is; 0x4000 has none: our type 14 (module/frenzy.c subq_overcome: GU's own
  done path and LDN message 0x5a).

## 4U: Apex (C)
- Own em ids and arcs (full copies of the base's, AI table byte-identical: Apex AI = the shared table's op 0x91
  blocks), own em_data, the base's class and frenzy block. Apex-species gate 0x68cac0.
- Becoming Apex: AI request 0x94ca24 -> action kind 21 (`[W+0xb04] + 0x54`); the class action sets bit 0x20
  (0x939c00), W+0x540 = 60 s (0x94c980), W+0x545 = 1.
- While Apex: the frenzy effects, rage 3600 f, Lv2 look, and **hardness**: a hit on a hitzone record with flag 4
  bounces (0xbe9c64 / 0x68eb10) unless the hunter has a type 4 / 5 Wystone active.
- Weakening (cyclic): the same per-hit build-up into W+0x7aea; threshold per em (0xffeea4 / 0xfff27c) + 140 per
  earlier weakening; then reaction 8, bit cleared, normal for 130 s minus a player-count term (table 0x10b87d0, bss,
  G) minus 15 s per earlier weakening (at least 60 s), SE 0x1ae, the 0x8000 subquest counter; then Apex again.
- Open: status immunities, capture rules, W+0x7ad8.

## GU side
- **Hunter virus**: GU marks infecting attacks per attack record: byte +0x13 bit 3; attackEx 0x7dc2c -> 0x168be8
  copies it to the attack slot +0x48 bit 27 (= 4U's 0x8000000) (C). Only Gore, Chaotic Gore and Shagaru set it (9 of
  69 records each, C). GU's reader of that bit, the gauge and the overcome are not yet traced (Phase 1a).
- **No monster frenzy state** in GU (no W+0x53a counterpart, C as far as read). GU's op 0x80 handler (0xc9b58) always
  takes the ELSE branch (C). GU's own EMC tables keep 4U's op 0x80 blocks for 22 of the 29 GU species (same counts as
  4U); Congalala, Tetsucabra, Basarios, Gravios and Diablos have none, Zamtrios 4 of 5 (C, counted per table). GU's
  tables hold no Apex op 0x91 blocks for the Apex species (C).
- **Apex leftovers**: 4U's Apex bit = GU rec+0x5e08 & 0x20 (test helper 0xa1fc8 = 4U 0x936418, C), never set in GU
  (S); 50 tests: framework (AI 0x82cd4, damage 0x97ddc, 0x87c94, 0xbd260, 0xc0a14.., sound 0x4e4224) and the classes
  of Rajang, Deviljho, Najarala, Seregios only, gated on "variant 3 and bit 0x20" (C). Tigrex, Zinogre, Gravios and
  Diablos lost theirs (C).
- **Other leftovers**: Khezu slot 132 0xd216a4 still runs Virus_* material states on its work+0x49 byte (C);
  Congalala slot 118 looks up a 'Virus' animation; GU Tigrex's MRL keeps a 1-frame 'Virus' entry no code plays.
- **Multiplayer**: GU syncs enemies by the action message (pack 0xcb330, unpack 0xcc154) with a 20-byte class block
  (slots 171 / 172; Gogmazios and Shah Dalamadur use it); bytes 16..19 are free in most of the 29 classes, not in
  Brachydios (C). rec+0x5e08 is not synced (C). 4U synced W+0x53a in its enemy state (vt268, bit 0x100000, C).
- **Models**: 4U's frenzy layer fits GU's models of all 29 species as is (identical skeletons by bone id, same frame,
  overlay meshes within 0.6 units of GU's surface except Yian Garuga and Brachydios; C): overlay meshes (group 50 / 51,
  21 species; 15 use a 64x64 vein texture GU lacks, Daimyo needs 4U's atlas part) + 15-frame colour-constant body
  material animations (all 29). Keep 4U's depth-bias render state on the overlays.
  - Yian Garuga: GU reshaped the head (4U body vertices on bones 6 / 10 up to 21 units from GU's surface, the rest
    within 1; C): the 27 vein vertices more than 0.6 units off go onto GU's group-0 surface (frenzy_arc.py SNAP; edge
    lengths 0.29..2.12 x 4U's: look at it in game). Brachydios: its 6 far vertices are as far from 4U's own body (C),
    kept. Rajang: GU's AABB max y differs (127.22 / 126.31), the position frame (min corner, cube side) is the same.
  - 11 species have frenzy entries on 4U materials GU renamed or merged: frenzy_arc.py MATERIAL_MAP (picked by name,
    checked by geometry). Zinogre's m03_body / m04_head and Diablos' / Lagombi's merged materials carry the same
    entries (asserted).
  - Rathalos' 4U effects are Rathian's family (MEF em001_0, EFL em001), the Gendrome's and Iodrome's the
    Velocidrome's (em016) (C, their arcs): frenzy_arc.py EFFECT_FAMILY.
  - The MRL texture-swap track (kind 3, Rajang's texture entries) has no variable word: tools/mrl_anim.py (C).
- **Ports**: all 8 keep their group-50 meshes, hidden by the base parts state; the MRL Virus entries are kept except
  in Black Gravios and Tigerstripe Zamtrios (their builders convert no MRL animations); Shrouded Nerscylla's GU slot
  132 re-hides group 50 every frame (C).

## Phase 1a findings (2026-11-29)
- **Overcome value** (C): 4U 0x930518 (type 0x10) adds to W+0x4ee only while the monster is frenzied or Apex; the
  hunter damage calc 0xbe9c64 gives `0.035 x final damage + MV x k x Wystone bonus`, at least 1 per melee hit and 2
  per ranged / shell hit; no Wystone = bonus 0 (about 5600..7600 damage per overcome). The Apex weaken counter takes
  the same value. 0x69ae70 = the quest rank class (GU 0x3a8d68): G rank (> 4) uses the alt threshold table. Open (G):
  a 0x40000 quest-flag table, rank class 2.
- **GU hunter virus** (C): GU kept the whole hunter side (player +0x2984..0x29a4; infection 0x2f4648, overcome by
  attack 0x2f58b4, tick 0x2a49c0, hit seed 0x2f38f8); no AntiVirus slots. Timer expiry without an overcome: HP drain,
  the infection ends; an infected hunter takes +0.25 x v from a virus hit. GU attack records keep 4U's "can infect"
  mark (byte 0x13 bit 6) on 28 of the 29 species; Deviljho's GU records have none (52 of 90 in 4U). GU attackEx has
  no promotion: one hook sets bit 3 (the Magalas' infecting bit) when bit 6 is set and the monster is frenzied / Apex.
  Open: the writer of the hit's virus value (player +0x3246).
- **Actions** (S): frenzy start = a short roar / threat motion + the state writes; Apex start = the same roar helper
  with another argument; overcome = a topple script. Every resolved motion exists in GU's arcs (no motion
  conversion). 4U uEm015 is Great Maccao's pair; the dromes run uEm016. Per GU class (case numbers only): runs as is
  12 (Gypceros, 3 dromes, Kecha Wacha, Zamtrios, Seltas, Seltas Queen, Khezu, Brachydios, Lagombi, Daimyo), partial 4
  (Tigrex, Najarala, Nerscylla, Zinogre), needs action code 7 (Rathian, Rathalos, Kut-Ku, Congalala, Rajang,
  Deviljho, Diablos), open 6 (Tetsucabra, Garuga, Basarios, Gravios, Seregios, Cephadrome); every Apex start needs
  code. Design: one core frenzy / Apex-start action driven by a per-species {motion, roar variant, pose} row.
- **Wystones** (C, 4U item table 0xf029e4): types 1 Brace, 2 Element, 3 Force, 4 Drive, 5 Proto Drive; items Lv1
  1237..1240, Lv2 1813..1816, Proto 1725; active 110 / 80 / 70 / 65 / 80 s, recharge 90 / 90 / 110 / 130 / 60 s (the
  maintainer's numbers). One level shared by both slots (save +0xd80 level, +0xd82 types); at quest start each stone
  becomes a fixed item slot (count 99), pouch copies removed. Every type speeds the overcome / weaken (Lv1 0.16,
  Lv2 0.28; two stones: the better one). Brace x0.75 damage taken, Force x1.2 damage dealt, Element x1.2 element vs
  frenzied and opens element / status on Apex (S), Drive alone stops the Apex bounce. Not found yet: the Wyceum menu
  and the unlocks (caravan "Forge Ahead", villager requests "Improve the Wyceum", "In the Name of Science!", per the
  maintainer's play notes).
- **Play-note claims** (the maintainer, a Reddit megathread): only Apex parts with hitzone flag 4 bounce, shots too
  (C); not seen in the code read: frenzied (non-Apex) parts bouncing, Brace against the Magalas, an 80 % physical
  reduction on Apex (may be Apex hitzone data); not traced: traps, flash, dung on Apex.
- **Sounds** (C, tools/se4u.py): 4U's overcome SE 239 plays ef_em_virus_cancel, which GU lacks (GU's request 239 is
  ef_virus_kaifuku = 4U's SE 431, the Wystone "ready"; the earlier reading "239 = GU's 239" was wrong). 239, 430 (Apex
  weakening, anti_em_parfectbody), 431 (Wystone ready) and 432 (Apex start, em_parfectbody) ship converted from 4U's
  snd_common in the core (mhgu_de\se4u, module/se4u.c). Frenzy EFL ids not traced.

## Per species (4U class actions, AI blocks)
frz = frenzy-start actions, ovc = overcome reactions, apx = Apex action (R1's heuristic over the class action starts;
"?" = category not resolved); op 0x80 blocks 4U / GU table.

| em | species | 4U class | frz | ovc | apx | 0x80 4U / GU |
|---|---|---|---|---|---|---|
| 1, 2 | Rathian, Rathalos | uEm001 | 1/32 1/34 | 10/217 10/225 | | 6 / 6 |
| 7 | Yian Kut-Ku | uEm007 | ?/35 ?/37 | ?/217 | | 2 / 2 |
| 9 | Gypceros | uEm009 | 1/35 1/38 | 10/217 10/225 | | 5 / 5 |
| 11 | Tigrex | uEm011 | 1/19 1/50 | 10/217 10/225 | 1/52 | 9 / 9 |
| 13, 14, 16 | Gendrome, Iodrome, Velocidrome | uEm015 / uEm016 | ?/28.. | ?/217 | | 5 / 5 |
| 17 | Congalala | uEm017 | 1/69 1/72 | 10/217 10/100 | | 4 / 0 |
| 19 | Rajang | uEm019 | 1/91 1/93 | 10/217 | 1/95 | 2 / 2 |
| 20 | Kecha Wacha | uEm020 | 1/10 1/14 | 10/217 10/227 | | 12 / 12 |
| 21 | Tetsucabra | not found | | | | 4 / 0 |
| 22, 92 | Zamtrios, Tigerstripe | uEm022 | 1/70 1/77 | 10/217 | | 5 / 4 |
| 23, 93 | Najarala, Tidal | uEm023 | ?/21 ?/23 | ?/217 | ?/25 | 0 / 0 |
| 25, 94 | Seltas, Desert | uEm025 | 1/39 1/41 | 10/217 | | 4 / 4 |
| 26, 95 | Seltas Queen, Desert Queen | uEm026 | 1/44 1/46 | 10/217 | | 8 / 8 |
| 27, 96 | Nerscylla, Shrouded | uEm027 | ?/32 ?/40 | ?/217 | | 0 / 0 |
| 30 | Yian Garuga | uEm030 | 1/20 1/22 | 10/217 | | 1 / 1 |
| 36 | Khezu | uEm036 | 1/38 1/40 | 10/225 10/160 | | 5 / 5 |
| 38, 40, 41 | Basarios, Gravios, Black Gravios | uEm038 | 1/39 1/41 | 10/217 10/225 | 1/43 | 27 / 0 |
| 42 | Deviljho | uEm042 | ?/51 ?/53 | ?/217 ?/225 | ?/55 | 1 / 1 |
| 44 | Brachydios | uEm044 | ?/17 ?/20 | ?/217 ?/225 | | 3 / 3 |
| 47 | Lagombi | uEm047 | ?/31 ?/33 | ?/217 | | 2 / 2 |
| 48, 49 | Zinogre, Stygian | uEm048 | 1/36 1/39 | ?/217 ?/225 | 1/41 1/43 | 1 / 1 |
| 88 | Seregios | uEm088 | 1/32 1/34 | 10/217 10/225 | 1/36 | 1 / 1 |
| 99, 101 | Diablos, Monoblos | uEm099 / uEm101 | ?/21 ?/23 | ?/217 ?/225 | ?/25 | 1 / 0 |
| 105 | Cephadrome | uEm105 | ?/20 ?/26 | ?/217 ?/227 | | 10 / 10 |
| 107 | Daimyo Hermitaur | uEm107 | 1/24 1/29 | 10/217 10/225 | | 25 / 25 |

Correction for older notes: the Stygian Zinogre notes' 4U "rest state" (1/36 1/39 1/41 1/43, W+0x53a / 0x544 /
0x545) is his frenzy and Apex start (C, the debug names above).

## Op 0x87 (fixed in Phase 2)
The Desert Seltas and Shrouded Nerscylla arc builders treated EMC op 0x87 as the frenzy test and kept only its ELSE
bodies. C: 4U's block-op dispatch sends op 0x80 (table 0x94fac0 = ops 0x6f..0x80) to 0x953500, which calls 0x93731c
= (s8) W+0x53a, and op 0x87 (table 0x94fb24 = ops 0x82..0x89) to 0x953818, a target test on W+0x278 / 0x27c. Both
blocks now stay whole (Desert Seltas 0.1.22, Shrouded 0.1.19). Scripts changed: Desert Seltas g0 s2, the Queen g0
s8, Shrouded g0 s2 (C: the old else-only transform of each new script gives the old one back).

## Shipping (the maintainer, 2026-11-29)
The 29 GU-native frenzy arcs (em0NN_15.arc) ship in one optional "frenzy" package; the frenzy quests require it,
as monsters require their map packages. Core stays small.
The GU-native frenzy quests live in that package too (the maintainer, 2026-11-29), which then becomes a normal
installable package with its own card; port quests with a GU-native frenzied partner require it (Phase 4).
- shared/frenzy (package.toml kind "utility", build.py step `arcs`: tools/frenzy_arc.py per species into
  shared/frenzy/romfs/nativeNX/arc/enemy/emNNN_15.arc, ~450 MB). tools/release.py zips it as shared-frenzy-<v>.zip;
  the installer reads the kind as Utility (installer/core/src/manifest.rs): installed only with a package whose
  `requires` names it (tools/alloc.py accepts map and shared packages there).
- Port packages whose quests have a frenzied GU-native boss require "frenzy" (Stygian, Black Gravios, Desert Seltas).
  Without its arc such a quest stays unavailable (port.c port_quest_present -> frenzy_quest_ready, as a missing map
  keeps a monster's quests off the board), and the arc request keeps GU's arc (no missing file is opened: a guest
  without the package in a host's quest).

## Engine findings from Tests 1-3 (2026-11-29, GU Tigrex in 10629)
- Recomp's interpreter has no NEON widening ops: a vectorised s16 sum crashed Test 1. module/build.py now fails the
  build on any (llvm-objdump scan of the final ELF).
- Hits: 0x170968 dispatches a hit by the attack's kind byte +0x6d to one handler per source, each calling 0x9d6f8
  once: 0x171b70 other, 0x1733b8 monster, 0x174208 gunner, 0x175300 Palico, 0x17777c blademaster (C). All five are
  marked; a saved lr can't tell them apart (the maintainer's cheat cave returns through 0x11f1ee8).
- Eye / vein overlay: GU's 0x6f5a4 re-applies the parts state after an earlier show; shown at 0xae41c, after it (C,
  Test 3: red eyes).
- Speed: GU's setAction 0x76154 recomputes the speed (slot 218) at 0x7689c on every action start; the call at 0x75c94
  is one branch only (the first hook never fired). The factor goes in at 0x768f4, before slot 125 sets the first
  motion (C).
- Start chains: 4U's first frenzy (W+0x544 / +0x545 clear) runs Tigrex 1/18 (motion 0x16, then pose 2 and 300 f with
  cond-0 2: the lie-down) -> 1/19 (frenzy on, 0x15, MEF 1016 + 1019) -> 1/29 (roar 0x1a); later frenzies and a
  frenzied spawn run 1/50 (roar 0x1a, MEF 1026 at frame 132) (C). Pose byte W+0x790d: 4 at a frenzied spawn, 0 at
  the overcome, 2 / 3 / 7 / 8 post MEF 1018 alone on the 1013 timer (4U 0x91a18c, C).
- Start burst: 1019 and 1026 are kind-1 MEF records of group 13 = qe013_009, 1016 = qe013_007 (C), shipped in the
  arc like the Gogmazios port's qe013 files. The start sting 0x2fd110 only requests sounds (SE 0xe7, request 0x13 /
  Apex 0x14): no screen filter found. The yellow flash is most likely qe013_009 (S).
- Confirmed in game (Test 3): eyes / veins, aura, skin tint, topple, re-frenzy.

## Phase 2 (list B) state
- Every port's arc carries the aura and start records (frenzy_arc.add_aura); Black Gravios and Tigerstripe also get
  the Lv1 tint entries (the other 6 had them).
- Engine rows merged: SPECIES (frenzy4u.py), s_aura, s_quests for the ports' own bosses and their GU-native partners
  (10778 em057 2, 1024 em077 1, 10780 em005 2, 11140 em076 1, 11373 em017 1).
- Rows by boss slot (C): a row may name the GU boss slot (frenzy.h `slot` = slot + 1; 3..5 = intruders): the monster
  whose spawn serial (rec+0x1b6) is that slot's (quest +0x12d4 + 16 i, 0x3aa104), GU's own slot -> monster link
  (0x5e438). Intruders spawn in slots 2..4 (serial 60 + slot, 0x3a16fc), so their rows need no other hook.
- Intruder states (4U, C): 10805 Apex Rajang 20 (Desert Seltas ships it as GU Rajang: Phase 5); 10821 (Tigerstripe:
  Plum Daimyo Hermitaur / Pink Rathian / Rajang, all 1); 10822 (Lagombi 1, Red Khezu 1, Rajang 1); 10902 (Cephadrome 1, Daimyo 1,
  Tigerstripe 1); 10923 (Iodrome 1, Azure Rathalos 1, Apex Seregios 20: Phase 5); 10930 (Congalala 1, Rathian 1,
  Rajang 1); 10830 (Plum Daimyo Hermitaur 50, Rathian 40, Rajang 10: all 1). Restored (2026-11-29, tools/quest4u.py
  intruders_gu, frenzy.c rows by slot): 11368 Lagombi / Rajang, 11370 Cephadrome / Daimyo, 11430 Iodrome, 11427
  Congalala / Rathian / Rajang, 11376 Rathian / Rajang (GU q11308 slot 2 / q11303 slot 3 rows; 30 % -> 15 %), with
  4U's weights, chance and timing. Board icons (quest4u.board_icons, C): GU's intruder icon 106 once, after the boss
  icons and our OUTBREAK icon (4U's DANGER 84 place), on every port / frenzy quest with intruders.
  Left out: Red Khezu and Azure Rathalos (not in GU), Apex Seregios (state 20 rerolls to 9..19, all Apex: Phase 5),
  Tigerstripe in 11370 (another package's monster: a cross-package guest, alloc.py / main.c). GU's pick (0x3ab588, C)
  spreads the weight of a left-out entry over the others in proportion (4U: that share brings none).
- Frenzy crystals (C): frenzy.c frenzy_tally (GU 0x3a6108 = 4U 0x6aaaa8) adds a break-list entry with cond 240 for a
  monster killed / captured while frenzied or after its first frenzy; frenzy_crystal_group (0x354484) answers the
  species' 4U break group 1 at the quest's rank (frenzy4u.py CRYSTAL_GU; Pure Frenzy Crystal 1645 = the appended
  item 3070, in the frenzy package's own data file frenzy.bin, shipped in core: shared/frenzy/tools/items_frenzy.py,
  notes/items-append.md).
  An Apex ID (variant 3) rolls its 4U Apex em's own group 1 instead, the Zenith Wyvern Gems 3079 / 3080 (apex package,
  monsters/apex/notes/plan.md "Rewards").
- Done in Phase 3 (engine): s_start rows for all 37 species (4U group-16 picks, C), overcome scripts (state class 0 =
  10/217; the runner mode is the state class, C; 4 port script addresses corrected), per-species show / hide groups
  under 4U cond 10 (s_look), Stygian's sz_rest_w4u reads the engine (frenzy_flag).
- Frenzy-only meshes (Phase 3C): 25 species get 4U's cond-10 eye / add / light meshes (the frenzy eye = a copy of the
  normal eye with shifted UVs, C), 19 on GU's own material; Zinogre's light_01 in group 51. Tigrex has none: his Test 3
  "red eyes" were the vein glow beside them (S). Yian Garuga's eye 4U 12 = GU 11 (mesh match, S).
- Open: overcome scripts for the dromes, Najarala, Tidal, Lagombi (script types 9 / 38 / 52 not decoded); the
  airborne / hanging overcomes (10/226, 10/227) and Zamtrios' ice form; the roar's attack and plain roar effect; GU
  Congalala's group-51 vein mesh draws in 4U under state bit 4096 (cond 7), not cond 10, but the engine shows it while
  frenzied; m10830 (Tigerstripe "Suppress its Frenzy" quest, rank
  as 11493).

## Black Diablos and Blue Yian Kut-Ku (PR #60's ports, the maintainer: add both, 2026-11-29)
Both are built on GU's own model (Black Diablos 0x207 = Diablos variant 2 on uEm007_00, 4U em100 on uEm099; Blue Yian
Kut-Ku 0x108 = Kut-Ku variant 1 on uEm008_00, 4U em008 on uEm007), so their frenzy layer is the frenzy package's GU
Diablos / Kut-Ku code run on their own 4U em (frenzy_model() in each arc builder: frenzy_arc.build with SPECIES /
EFFECT_FAMILY pointed at em100 / em008). C: em100's frenzy tint entries and frenzy-mesh textures (eye em100_01_BM,
glow em100_04_BM) differ from em099's; em008's tint equals em007's, his eye and veins draw on GU's body texture, so in
his colours. Aura and start records: 4U MEF em099_0 / em007_0 (shipped in em100.arc / em008.arc, C); Black Diablos
gets his own PEL u em007_02u (field 17, file ID 0x10ccd; it shared GU's em007_00u), Blue had his own (em008_01u).
- Engine rows (C unless marked): SPECIES 0x207 (100, 0xff8708), 0x108 (8, 0xfd3010) (uEm099 0x8d324c / uEm007
  0x6f4cbc 10/217 take no em test, disp4u.py); s_start = Diablos' / Kut-Ku's (em100_cmd group 16 = em099_cmd's,
  em008.arc ships em007_cmd; S: no em test in those actions); s_aura {0x207, 3, 40 20 30 40}, {0x108, 3, 40 20 30 40}
  (1015 on joint 4); s_look hide 5 / 4 (4U rows = em099's / em007's).
- 11380 (4U m11011): spawn byte +0xF Seregios 1, Black Diablos 1, Rajang 3 (C, the 4U quest file): s_quests rows, the
  OUTBREAK board icon, Black Diablos requires "frenzy" (Seregios / Rajang arcs). 11378 (m10921): only its Brute
  Tigrex intruder is frenzied, left out with him. Blue Yian Kut-Ku: no fixed 4U quest frenzies him (only Guild
  Quests); his layer shows with a test row (TEST_FRENZY's 10629 row style: a quest ID with 0x108 in s_quests).

## Frenzy quests (Phase 4a research + the maintainer's decisions, 2026-11-29)
Scan of all 620 4U quests (500 ROM, 120 DLC; table in dump/frenzy_quests.csv, gitignored; scripts were scratch):
46 frenzy quests in scope, 17 Apex (Phase 5), 28 with frenzy only on a random intruder, 35 out of scope. Preset-gear
flag = header +0xA2 bit 0x04 (S: the 14 Training quests, the 16 Grudge Matches, the 24 DLC 61xxx challenges, nothing
else). No 4U quest reward row holds a frenzy crystal (C): the crystals come only from reward group 1 at kill / capture.
Decisions:
- Left out: the preset-gear DLC challenges (61102, 61104, 61206, 61207), like the Grudge Matches; the 7 LR quests
  whose species has no GU LR quest (506, 514, 605, 610, 10320, 10321, 10324).
- Sunken Hollow (609, 10837, Apex 11018): held back until the map came (issue #59's PR #60), then built (2026-11-30,
  untested; the maintainer: in our frenzy / apex packages, although maps/sunken_hollow/notes/sunken-hollow.md lists
  them among its future quests): 525 = 4U m00609 (village 5 Low Rank, Gendrome 1 + Khezu 2, hunt all, wound
  Gendrome's head; rows 21/25/4 (4U 1.73 / 1.26 over m00408 on q522's) and 19/24/4 (Khezu: 4U ratio to the Gendrome,
  no GU village 5 record)), 11315 = 4U m10837 (G3, Nerscylla 1 + Tetsucabra 1, wound Tetsucabra's back = 3, C; rows
  61/94/86 and 58/97/86 on q11348's multi rows), both frenzy package with map = "sunken_hollow" (the package requires
  it; module/port.c port_tour_present keeps them off without the map); 11394 = 4U m11018 (apex package, G4, Apex
  Tigrex 9, wound head; 89/111/87, 4U 1.09 / 1.44 over m60229 on q11405). No intruders in the three (C). 11394 is
  apex_tigrex's, its map from allocations.toml quest_maps (module/port.c port_quest_stage; monsters/apex/notes/
  plan.md). Routes (C, static): every frenzied boss
  keeps GU's ID and registry manifest (the Apex shares its parent's area file IDs, emNNN_03_manifest.json fields
  40..44), the frenzy arc only replaces the arc file, and area files resolve by manifest file ID through 0x152960
  (port.c file_id_c -> route_c, by port_running_alias = the quest's map while its stage is 13), so they get the map's
  copies; frenzy_arc.py unchanged.
- Intruder-only frenzy: restored only in the port quests we ship (10805, 10821, 10822, 10902, 10923, 10930); no
  quest added for an intruder alone.
- 2628 (Caravaneer's finale: Furious Rajang + frenzied Zinogre + Shagaru Magala): a hard HR multi-boss quest.
- 62201 (Congalala, wound / break objective) and 62203 (Deviljho) bonus DLC quests: ported.
To build now (27, in the frenzy package): 513, 517, 603, 606, 615, 616, 620, 622, 908, 909, 910, 2628, 10319, 10322,
10323, 10522, 10528, 10529, 10530, 10618, 10827, 60001, 60121, 60142, 60242, 62201, 62203. Plus m10830 (Tigerstripe
package). Same species in two slots with different states: 513 (Khezu 1 / 2), 60001 (Rathalos 0 / 2): rows keyed by
slot. Heaven's Mount quests (506 out; 620, 622, 10323, 10528, 10529, 10530, 60001, 60142) require heavens_mount and
need area data for their GU-native bosses on m30. Subquest 0x2004 (610, 909, 60244) = topple while mounted = GU type 9 (C).

## Plan
0. Research (done): this file. 1a. Research: the per-hit overcome value, which frenzy / overcome / Apex actions and
motions GU's classes kept, GU's hunter-virus code, Wystones, the effect and sound ids. 1. Engine in core (state,
cycle, effects, AI op 0x80 / 0x91, infection, overcome, rewards, subquests, look, LDN sync); test vehicle
Tigerstripe Zamtrios m10830. 2. List B. 3. List C arcs and AI. 4. Frenzy quests. 5. Apex (variants + alias + the
variant-3 gates) and Wystones. 6. One playtest (solo and LDN).

## The final playtest (2026-11-30, after the rebase on PR #60)
One build of everything: core 3.2.0, all monster / map packages, frenzy 0.1.1, apex 0.0.2, no test switch (installed
to MHGU Recomp; LDN on two Ryujinx instances). Buttons in Xbox letters (Ryujinx positional map): confirm = B, back = A.
Play, close the game, and I read the log; only what a log cannot show is asked (looks, sounds, text on screen).

1. Wystones: the checklist in notes/apex-wystones.md "Playtest checklist" (ten Item Box rows, the picker, the
   item bar, use, recharge).
2. Frenzy, one quest per kind (the purple OUTBREAK icon on the board):
   - village Low Rank 431 (4U 513), village ★10 High Rank 1060 / 1061 / 1063 (4U 908 / 909 / 910: "suppress the
     frenzy N times", subquest type 14) and 1064 (4U 2628);
   - hub High Rank 10342 (Tigrex), Heaven's Mount 10343 (Zinogre: its 4U routes in the frenzy arc);
   - G rank 11257 (two Zamtrios), 11258 (Congalala tail), 11377 (Deviljho);
   - look: eyes / veins, aura, skin tint, the start sting (GU 231 + 4U jingle), the topple when overcome, frenzy
     crystals in the rewards (Pure Frenzy Crystal 3070 in G rank).
3. Apex (the red OUTBREAK icon): 11392 Apex Tigrex (Battlequarters, no GU gate), 11382 Apex Seregios and 11390 Apex
   Deviljho (GU-gated classes), 11393 Apex Diablos, 1065 (village ★10 G: Apex Diablos + Seregios, Apex Deviljho
   intruder). Look: the bounce on hard parts until weakened, weakening with Drive / overcome, Zenith Wyvern Gems
   3079 / 3080, Twisted Stouthorn 3081 from Apex Diablos' horn.
4. Port quests whose frenzy came back: 11376 (Tigerstripe, 4U m10830), 11380 (Black Diablos m11011: frenzied
   Seregios, Black Diablos, Rajang), 11453 (Tidal: Apex Tidal while the apex package is installed), 11138 (Desert
   Seltas: Apex Rajang intruder), 11430 (Apex Seregios intruder).
5. Sunken Hollow: 525 (village ★5, Gendrome + Khezu frenzied), 11315 (G3, Nerscylla + Tetsucabra frenzied), 11394
   (G4, Apex Tigrex). The map's routes must hold for frenzied GU monsters (route_c by file ID).
6. LDN: one frenzy quest and one Apex quest with the second instance as guest (the log must have no "with no quest"
   line; frenzy state and weakening must match on both).
7. Blue Yian Kut-Ku's frenzy only shows with TEST_FRENZY (11255); not part of this run unless wanted.
8. Phase B (after the first run; core + frenzy + apex rebuilt, see "Phase B" below). Log lines that prove it:
   - Apex Diablos (11393 / 1065) and Apex Tigrex (11392): look at the Apex tint: a faint magenta (Diablos) / red-orange
     (Tigrex) sheen on GU's own shininess, no longer a matte purple film; after a weakening the body is GU's own.
   - 1065 (state 22, countdown): at 600 s or 75 % HP the first Apex is a fake sleep: `start Apex first chain step 0
     ... pose 6`, `wait 300 f, pose 7`, then `step 1 ... pose 8`, `Apex (action)`, `start effect MEF 1027`,
     `se4u: SE 432`, `se4u: SE 20 jingle`, `step 2 ... pose 9`. A later Apex: `start Apex chain step 0 ... pose 9`.
     Listen: the lie-down plays bgm_Perfect_loop (`frenzy: bgm Perfect_loop (pose 7)`), from the rise on the Apex
     theme bgm_Perfect (`frenzy: bgm Perfect (pose 8 / 9)`, `bgm stqr` lookups of 907); after a weakening the
     normal theme returns (`frenzy: bgm none: the normal theme`).
   - 11392 (Apex Tigrex from spawn, pose 9): bgm_Perfect from the first notice (`frenzy: bgm Perfect`), the notice
     jingle 20 instead of GU's sting (`first notice: 4U jingle 20`).
   - A state-2 frenzy quest (e.g. 10342 Tigrex): during the fake sleep `frenzy: bgm VirusFind_loop (pose 2)`; listen
     for the change, then the normal theme again at the rise; the rise plays the frenzy sting (SE 231 + jingle 19).
     A frenzied monster noticed first (state 1, e.g. 1061): `first notice: 4U jingle 19`.
   - `frenzy: bgm STQR mhgu_de\bgm_frenzy -> <non-zero>` once per session (`NOT installed` = no frenzy package).
   - Overcome / weakening: the 4U overcome burst (MEF 1031) with the topple: `start effect MEF 1031 (PEL 4031) at the
     overcome -> <non-zero>` (`no PEL record` = not in the arc).
   - Eyes (notes "Phase B: eyes"): a frenzied / Apex monster's eye should be a bright red (Tetsucabra magenta) eye,
     as 4U's; Diablos also a dim red glow around it. Say what you see. `frenzy: <id> groups 50 / 51 shown, extra show .. hide .. (visibility word a after GU's
     parts states, b now; words x y)`: `shown` with bit 18 set in `now` (groups 50 / 51 = word 1 bits 18 / 19) proves
     the engine switched them on; `group 50 bit at the next update: 1 (kept through the frame)` says nothing cleared
     it before the draw; `0 (cleared again ...)` names the cause of missing eyes / veins.

## Playtest feedback: 4U frenzy / Apex behaviour, music, look (research)
Research of 2026-11-29 on the final playtest's feedback (Apex Diablos + Apex Seregios in 1065, frenzied Deviljho in
1061, Nerscylla + Tetsucabra in 11315). No code changed. Marks: C = read in 4U / GU code or data, S = strong, G = guess.

### 1. Frenzy at quest start
- 4U's spawn path (C): the constructors 0x955ee4 / 0x955ff4 / 0x956090 call the spawn-record reader 0x91e360 (r4 =
  record + 8): +0xA -> W+0x797f, +0xF -> 0x6b6f90 -> W+0x7983, then 0x93f6e4. Its gate is W+0x797f 0 or 7 and the
  species list 0x684970 (em ids of the 4U frenzy species); +0xA is 0 in every boss record of the 620 quests (C), so
  the gate always passes for a frenzy species.
- 0x93f6e4 (C): clears W+0x53b / 0x544 / 0x545 / 0x548, then by state: 1 -> **W+0x53a = 1 directly**, 0x9482d4 (the
  60-s window), W+0x544 = 1; 2..5 -> W+0x53a = 0, timer table A (0x68e524); 9 -> Apex bit, 0x94c980, W+0x545 = 1;
  10..19 / 22..24 -> the countdown W+0x7ae0. Tail: W+0x790d (pose) = 4 if frenzied else 0, 9 for an Apex species with
  the bit; W+0x790e = 0. Nothing at spawn sets W+0x53b, and 0x94b848 never asks for the start action while W+0x53a
  is 1 (C), so a state-1 monster is frenzied from its first frame and plays no start action, not even the 1/50 roar
  (the earlier note "a frenzied spawn runs 1/50" is wrong: 1/50 is only reached by a later re-frenzy).
- Arming 0x93f51c (C): state 1 re-arms only after an overcome (it needs W+0x544 = 1); states 2..5 arm W+0x53b at the
  timer or the HP rule, and the class's first chain (fake sleep, pose 1 -> 2, rise pose 3, roar pose 4) follows.
- Look at spawn (C, 0x94b154 = uEnemy vt92, every frame): frenzied and material state 0 -> Normal_to_VirusLv1 at once;
  the vein / eye groups (cond 10) show at once.
- What decides "almost every time normal" (C, the 4U data): the state byte. Of the 4U boss spawns in
  dump/frenzy_quests.csv, 61 are state 1, 45 state 2, 7 state 3. Most village / hub quests below G rank are state 2
  (513's second Khezu, 517, 603, 606, 615's Zamtrios, 622, 10319, 10322, 10323, 10528..10530, 10618, 60001, 60121,
  60142, 60242, 2628), so those start normal and frenzy with the fake sleep, as the maintainer remembers. The quests
  of this playtest are state 1 in 4U: 909 (Deviljho), 10837 (Nerscylla and Tetsucabra), also 908, 910, 616, 620,
  10827, 62201, 62203 and the G-rank port quests. Our spawn() is 4U's for state 1 (C). Unresolved: the maintainer's
  memory against the 4U code for these state-1 quests; ask whether he remembers 909 / 10837 themselves. If he wants
  them to start normal anyway, that is a deviation (state 1 -> 2 in their s_quests rows), not 4U.

### 2. Apex at quest start and the cycle
- Our rows read the right byte (C, spawn record +0xF checked against s_quests): 1028 -> 1065: Apex Diablos 22, Apex
  Seregios 22, Apex Deviljho intruder 9 (4U weight 100 %); 11019 -> 11392 Apex Tigrex 9; 11020 -> 11393 9; 11017,
  11021, 11027, 11028, 11031, 11032, 11018, 60225, 60244, 60247: 9; 60246 -> 11389: 22; 11037 wave 4 Apex Seregios 9.
  19 of the 23 Apex spawn records are state 9 (Apex from the first frame, pose 9), so "Apex from the start" is 4U for
  nearly every Apex quest. 1028 ("The Master's Test") is one of the exceptions in 4U itself: both bosses state 22
  (0x93f6e4 case 0x16: countdown 36000 f = 600 s, C), Apex at 600 s or HP <= 75 %. Our log matches that (Diablos Apex
  at 75 %). Seregios not going Apex is 4U only if he stayed above 75 % and under 600 s of countdown; the log of his
  countdown is needed (G: our attack-pick stand-in for "in combat, hunter in range" may never have come).
- The Apex start in 4U has two shapes (C for the writes, S for the order): Tigrex's class action handler 0x714eb4
  (category 1) has 1/50 = frenzy on + pose 4 (the later frenzy roar), 1/51 = pose 6, 1/52 = Apex on (W+0x545, bit
  0x20, 0x94c980) + pose 8, 1/53 = pose 9, 1/54 = W+0x545 + pose 9; its fake-sleep helper (the 1/18 code at 0x7086f0)
  has an Apex branch: at the end of the lie-down pose 7, a call to 0x310104 (sound control), then 1/52, which goes on
  to 1/53. So the first Apex of a countdown state is a fake sleep like the first frenzy (poses 6 -> 7 -> 8 -> 9),
  and pose 7 / 8 / 9 writes exist in exactly the 8 Apex classes (C: a scan of every W+0x790d store). Which action
  kind 21 picks first and later is not traced (S: like kind 16, the long chain while W+0x545 is clear, the roar alone
  after). Ours (C): one roar step for every Apex start (s_apex_start), no pose write at all.
- After a weakening (C, notes above): pose 0 (0x93797c), normal for 130 s minus the terms, then kind 21 again.

### 3. Music
4U files (C, 4U ROM sound/bgm): sound/bgm/battle/bgm_bat.stq sequence 38 = wav/bgm_Perfect (the Apex battle theme,
-3.1 dB, 68.4 s, loop from 3.8 s); sound/bgm/common/bgm_com.stq sequence 14 = wav/bgm_VirusFind_loop (0.0 dB, 9.1 s,
loop 4.6..9.1 s), sequence 21 = bgm_Perfect_loop (-1.5 dB, 6.7 s, loop from 4.1 s), sequence 10 = bgm_Find_loop (the
normal one). There is no frenzy battle theme in bgm_bat (C). Jingle-bank requests 19 / 20 are the short stings
module/se4u.c already plays.

Where 4U switches (C, sound control 0xfccd6c; the monster scan 0x308744, the BGM state machine 0x3056bc = GU
0x4e51c8): every frame the scan walks the monsters in the hunter's area that are in combat and fixes three slots
by the **pose byte W+0x790d**:
- +0x177f = a monster with pose 2 (the fake-sleep lie-down of the first frenzy) -> 0x3056bc plays com 14
  bgm_VirusFind_loop (kind 8, channel 2) instead of the battle theme; cleared when the pose leaves 2 (the rise sets
  3), then the battle theme comes back. This is "the OST changes during the fake sleep".
- +0x1785 = pose 7 (the Apex fake sleep) -> com 21 bgm_Perfect_loop.
- +0x1784 = pose 8 (slot + 2) / 9 (slot) -> bat 38 bgm_Perfect as the battle theme while it holds; pose 0 at a
  weakening clears it and the normal theme returns (state machine case 10 / the 0x1784 block).
- A frenzied monster (pose 4) gets the normal battle theme: the theme selector 0x30e16c has no frenzy test (C).
- First notice (C): jingle 19 instead of the normal jingle 9 when the noticed monster is frenzied (0x93731c), 20 when
  it is Apex once (W+0x545) and in the Apex slot (flags +0x1787 / +0x1837 / +0x1786, queued by 0x3056bc).
- Several monsters: the Apex slot wins over the battle theme; otherwise the monster whose sequence has the higher
  priority byte (+0x18) plays (0x308744's local max), as GU's 0x4e4224 (C).
- Also (C, 0x306a68): monster sound requests of kinds 5 / 7 / 12 take id + 500 while frenzied and id + 700 at pose
  9 (S: frenzied / Apex voice variants). Not ported.

GU side (C): 0x4e51c8's tail re-selects the battle theme of the playing monster every frame (0x4e60d4, our hooks
bgm_select_a..d) and, when (slot, id) differs from the playing one, stops it (0x4e3184) and starts the new one, so an
answer of module/bgm.c that changes mid-fight switches the music (Gogmazios' phase 2 works so). GU's discovery code
0x4e4224 keeps a 4U leftover: at a notice it stores entry state 6 instead of 5 when statusBit(0x20) is set
(0x4e44f4), and only state 5 runs the theme selection, so an Apex at its notice gets no theme pick (S: the state
machine handles no state 6). GU's own special-state theme is the Deviant one, chosen once by the variant byte (variant
4 -> bgm_Find_Named com 0xe, bgm_em_Named 0x1f6): GU reused 4U's com id 0xe (VirusFind) for it.
Conversion (C): tools/snd_bgm.py already converts 4U .mca (MADP DSP-ADPCM) to GU's Opus wrapper and appends sequences
to an STQR of our own (Gogmazios 0x900 / 0x901, Kushala 0x902 / 0x903, Crimson Fatalis 0x904, Sunken Hollow's map
theme 0x905: allocations.toml bgm_ids); module/bgm.c serves them (bgm_stqr_c). bgm_Perfect, bgm_Perfect_loop and
bgm_VirusFind_loop go the same way.

### 4. Look
- 4U's Apex arcs reference the base's model and textures (C: em119 / em121 / em122 carry enemy\emNNN\mod\ of their
  base em099 / em011 / em088 with the same bytes), so the Apex look is the base model with the Lv2 material entries
  (0x94b154: Apex bit -> Normal_to_VirusLv2 / VirusLv1_to_VirusLv2, frenzied -> ..._to_VirusLv1) and the same cond-10
  groups (vein, frenzy eye, add glow: 0x948378 shows them for frenzied or Apex). The Lv2 entries are the same in the
  Apex em's MRL as in the base's (C, em099 / em119).
- "Too purple" (C for the data, S for the cause): Lv1 entries animate only the albedo colour on most species; the Lv2
  entries of 7 of the 8 Apex species (all but Najarala; also Lv1 of Khezu, Gravios, Seregios and em019_00) also
  animate fMaterialStdSpecular: Diablos magenta at w 0.3, Tigrex red-orange at w 1.0, and the _to_Normal entries
  white at w 0.5 / 1.0. tools/mrl_anim.py TRACK_MAP writes that as GU $Globals.fSpecularColor = (r w, g w, b w, w),
  but GU's .w is the specular **exponent** (GU em007_00 body 0.2 grey at 20, em032_00 16, em077_00 50; C). So Apex
  Diablos gets a magenta sheen with exponent 0.3 over his whole body, and after a weakening a grey one at 0.5 instead
  of GU's 0.2 / 20. Frenzied Tigrex (Lv1: albedo only) looked fine for that reason. The Lv2 albedo is lighter than Lv1's
  on Diablos, so it is not the albedo.
- Red eye glow (G): Diablos' cond-10 meshes are the frenzy eye (4U mesh 12, 4U's eye texture on a copy of GU's eye
  material) and the m02_add glow (4U mesh 21, 102 vertices, add_const, BSAddAlpha): both are what 4U shows for
  frenzied and Apex alike (C). Neither has a material animation in 4U (C). What makes them "not good" is not traced:
  candidates are GU's bloom on an additive constant colour that the 3DS drew without HDR, and the copied GU eye
  material's own constants (emission / specular) on 4U's eye texels.

### 5. Frenzy vs Apex in 4U
| | frenzy | Apex |
|---|---|---|
| start | state 1: at spawn (pose 4); 2..5: timer / HP, fake sleep 1/18 (pose 1 -> 2) -> rise 1/19 (on, pose 3) -> roar 1/29 (pose 4) | state 9: at spawn (pose 9); 10..24: countdown / HP, then (S) the Apex fake sleep (pose 6 -> 7) -> 1/52 (on, pose 8) -> 1/53 (pose 9) |
| later starts | 1/50 roar (on, pose 4) after the cooldown + table B | (S) 1/54 / the roar helper (5): on, pose 9, after 130 s - terms |
| end | overcome: build-up threshold + 180 each; 60-s window first | weakening: threshold + 140 each, same window |
| after the end | normal look, normal theme; 60 s cooldown | pose 0, normal look and theme, hardness gone |
| look | Lv1 (Virus): albedo tint, veins / eye / glow | Lv2 (PerVirus): albedo + specular tint, same meshes |
| music | com 14 VirusFind_loop only while pose 2; jingle 19 at the start and at the first notice | com 21 Perfect_loop at pose 7; bat 38 bgm_Perfect while pose 8 / 9; jingle 20 |
| effects | speed, power, infection, stamina, rage 3600 f, aura | the same + hardness (bounce unless Drive / Brace Wystone) |
| sounds | voice ids + 500 (S) | voice ids + 700 at pose 9 (S) |

Where module/frenzy.c differs (C unless marked): no BGM handling at all (VirusFind at pose 2, Perfect at pose 8 / 9);
no first-notice jingle 19 / 20; the Apex start is one roar step for every start and writes no pose (4U: the fake-sleep
chain for the first Apex of a countdown state, poses 6..9, S); no +500 / +700 sound ids; the Lv2 specular conversion
above; GU's state-6 leftover at a notice of an Apex is not handled.

### Proposed fixes (1-3 done in Phase B, below; 4 open; 5 kept as 4U)
1. Pose bytes for Apex: apex_start() (and spawn for state 9, already) sets f->pose = 9; a weakening sets 0 (done).
   For the first Apex of a countdown state, a 4U chain per Apex class (1/51 fake sleep with pose 6 -> 7, 1/52 rise
   with Apex on + pose 8, 1/53 roar with pose 9) in s_apex_start as a `first` / `later` pair like s_start, after
   reading each class's 1/51..1/54 (module/frenzy.c s_apex_start, frenzy_act chain runner). Needs the kind-21 pick
   traced first (W+0x545 test, S).
2. Music (core module/bgm.c + frenzy.c): convert bgm_Perfect (bat 38, -3.1 dB), bgm_Perfect_loop (com 21, -1.5 dB) and
   bgm_VirusFind_loop (com 14, 0 dB) with tools/snd_bgm.py into an STQR of their own (new allocations.toml bgm_ids
   0x906..0x908; frenzy's in core or shared/frenzy, Perfect in the apex package), sequence priority byte +0x18 above
   GU's themes. In select_theme(): if any frenzy monster in the hunter's area is in combat with pose 7 / 8 / 9, answer
   its Perfect id (pose 7: Perfect_loop), else if one has pose 2, VirusFind_loop, else as now (needs a frenzy.c getter
   frenzy_pose(unit)). GU's per-frame re-selection then switches and switches back. Hook 0x4e44f4's statusBit(0x20)
   to answer 0 so an Apex notice runs the theme selection (entry state 5). Jingle 19 / 20 at a first notice: frenzy.c
   hook at GU's notice (0x4e4224 where it sets *puVar27 = 1, the seltas_mark / seltas_sting sites show how).
3. Lv2 / Lv1 specular (tools/mrl_anim.py TRACK_MAP, opt-in for the frenzy arcs so no other port's output changes):
   keep the GU material's exponent (its static fSpecularColor.w) and write the colour relative to it: GU rgb x (4U rgb
   x w) / (4U Normal rgb x w), so the _to_Normal entries give GU's own value back. Rebuild the frenzy and Apex arcs
   (frenzy_arc.py, build_apex_arc.py) and check with a preview before a test.
4. Eyes: look first (G): compare a GU-bloom render of the add glow and the frenzy eye with 4U captures; possible
   fixes are a lower constant colour on the add_const overlay or 4U's own eye constants on the frenzy eye material.
5. State 1 at quest start: no change by the 4U code; ask the maintainer (section 1).

## Phase B (2026-11-30): the playtest fixes (C / S / G as above)
1. Specular (fix 3): tools/mrl_anim.py specular_relative, used by tools/frenzy_arc.py only (gu_entries extra=, per GU
   material: its static $Globals.fSpecularColor and fShininess, the 4U material's static fMaterialStdSpecular rgb x w as
   the normal value). The track's fourth float lands on GU's fShininess (float 47, C: $Globals layout), so it now keeps
   GU's exponent. Shipped output: frenzy em003_15 (Khezu), em005_15 (Gravios), em019_15 (Daimyo), em077_15 (Seregios)
   and the Apex arcs em005/007/023/032/043/057/077_03 changed, only their MRL (C, arc entry compare); Apex Najarala
   em068_03, the other 25 frenzy arcs, Black Diablos and Blue Yian Kut-Ku byte-identical (C, sha256 before / after).
   4U Lv1 / Lv2 specular entries exist only on 4U em011, 019, 036, 040, 042, 048, 088, 099, 107 (C; no port's 4U em).
   Values, end key of Normal_to_VirusLv2 (rgb, exponent): Apex Diablos body / wing before (0.3, 0, 0.3), 0.3 -> after
   (0.12, 0, 0.12), 20; VirusLv2_to_Normal ends on (0.5 grey, 0.5) before, GU's own (0.2 grey, 20) after. Apex Tigrex
   body before (1, 0.15, 0), 1.0 -> after (0.26, 0.039, 0), 16 (GU 0.26 / 0.26 / 0.14); wing (0.1, 0.015, 0), 16.
2. Apex poses and the first Apex (fix 1, C unless marked): 4U's kind 21 is the EMC group 21 of the species' table with
   the group-16 class condition (S: the W+0x544 / +0x545 test): first -> the fake sleep, later -> the roar(5). Action
   numbers (first / later): Tigrex 1/51 / 1/54, Rajang 1/94 / 1/97, Najarala 1/24 / 1/27, Gravios 1/42 / 1/45, Deviljho
   1/54 / 1/57, Zinogre 1/40 / 1/43, Seregios 1/35 / 1/38, Diablos 1/24 / 1/29 (the 8 4U tables). Every class's
   fake-sleep, rise and roar helpers have an Apex argument (sleep(1), rise(1), roar(4), roar(5); the tail-call tables,
   C): sleep(1) = the frenzy sleep with pose 7 at its end (+ 0x310104) and next the Apex rise; rise(1) = the same motion,
   MEF 1027, SE 432 on joint 2, sting(1) (jingle 20), next the Apex roar; roar(4) = the roar, no MEF; Tigrex vt47:
   1/51 pose 6, 1/52 W+0x545 + Apex bit + 0x94c980 + pose 8, 1/53 pose 9, 1/54 W+0x545 + pose 9. module/frenzy.c plays
   the species' frenzy `first` rows with these Apex arguments (pose + 5) for a first Apex (no W+0x544 / +0x545) and
   s_apx_* (now pose 9) for a later one. State 9 stays Apex from spawn (pose 9). Also fixed on the way: the frenzy
   first rise now plays the start sting at its start (4U rise(0) calls 0x2fd110 there, C Tigrex, S the others); it
   was played only by the later roar.
3. Music (fix 2): shared/frenzy/tools/bgm_frenzy.py (frenzy step `bgm`) converts 4U com 14 VirusFind_loop, bat 38
   Perfect, com 21 Perfect_loop (tools/snd_bgm.py: 4U loop points, 4U dB + the anchor median -1.48 dB = -1.48 / -4.58 /
   -2.98 dB, priority 120 > GU's 110 maximum) into mhgu_de\bgm_frenzy.stqr + 3 opus streams, sequences 0x906 / 0x907 /
   0x908 (allocations.toml [[shared]] frenzy bgm_ids). One owner, the frenzy package, for all three: the apex package
   requires it, Apex is the frenzy engine's state, one STQR means one loader and one lookup, and the two Perfect
   streams are about 0.9 MB on a 450 MB package. Loaded loose by frenzy.c (rSoundStreamRequest DTI 0x2125d40, C: its
   ctor 0xb6d86c) at the first monster with a frenzy state, kept. module/bgm.c answers frenzy_bgm() first in its
   theme pick: pose 8 / 9 -> Perfect, 7 -> Perfect_loop, 2 -> VirusFind_loop, among our monsters alive, in the
   player's area (unit+0x1054 == playerArea() 0x4971c) and alert 1 / 2 (rec+0x2c0), C = GU 0x4e4224's own tests;
   pose 4 keeps the normal theme. bgm_stqr_c points the lookups of 0x906..0x908 at that STQR. GU's leftover: word patch
   0x4e44f4 `bl statusBit` -> `mov r0, #0` (state 5 for an Apex notice, so its theme is picked). First-notice
   jingle: hook frenzy_notice 0x4e4ef4 (r6 the unit, the store of the sting flag ctl+0x1b9d next): frenzied -> 19,
   Apex once at pose 8 / 9 -> 20 (4U 0x308744, C), GU's sting not raised. The switch back after a weakening (pose 0)
   or an overcome is GU's own per-frame re-selection (0x4e51c8's tail, C as for Gogmazios' phase 2); untested.
4. Voice ids +500 / +700 (S in the research, now C): 4U 0x306a68 takes the request's attribute (0xbcac58(.., 2)): 5 ->
   +500 while frenzied, 7 -> +700 at pose 9, 12 -> +700 at pose 9 else +500 while frenzied. 4U's monster requests
   carry the variants (em042 / 099 / 021 / 027 / 088 / 036: 105 / 107 / 112 -> 605 / 607 / 612, Tigrex also 1012),
   GU's converted requests of the same species have no 6xx ids at all (C: em007 / 043 / 066 / 070 / 077 / 003 / 032).
   Not ported: it needs the 4U request entries, banks and waves of every species converted into the frenzy / Apex
   arcs and the ports (tools/snd4u2gu.py can) plus a hook at GU's request-id resolver (its pair of 0x306a68 not
   traced). Its own phase if wanted.
5. State 1 and the eye glow: unchanged (the maintainer: state 1 stays as 4U).
6. Overcome effect: 4U's 27 frenzy classes post MEF 1031 at the start of their 10/217 right after 0x937664 (C, the
   literal's 27 class sites, e.g. Tigrex 0x7155f0, Diablos 0x8d5c78); 10/225 posts 1032 (a reaction the engine does
   not run). The Apex weakening runs the same 10/217 (0x937664's Apex branch, C), so the same 1031. tools/frenzy_arc.py
   aura() takes 1031 (OVERCOME_IDS -> PEL u list 2 record 4031) for every frenzy / Apex / port arc; frenzy.c posts it at
   its overcome action start (`frenzy: <id> start effect MEF 1031 (PEL 4031) at the overcome -> <effect>`).

### Phase B: eyes ("they don't glow red at all, but they should"; the maintainer's 4U screenshots: a bright red glowing eye)
Where 4U's red comes from (C, data): the frenzy eye mesh of group 50 (shown under cond 10, the normal eye's group hidden
on 18 species). Its material is the eye's own unlit CBMaterialStd (diffuse 0, emission 1: texel x 1, no light) and its
UVs sit on a red frenzy eye painted in the eye atlas: Brachydios em044 mesh 31 -> em044_01_BM (167, 13, 11), peaks 246;
Diablos em099 mesh 12 -> em099_01_BM (148, 24, 13), peaks 255 (the red eye at u 0.39, 1 - v 0.68; the normal eye's
pink one at the top); also Rathian (158, 22, 10), Basarios (233, 27, 7), Gravios (208, 9, 3), Yian Garuga (217, 26,
25), Cephadrome (244, 50, 14), Tetsucabra magenta (108, 10, 59), ... The add glows are dim red additive (Diablos
m02_add (26, 3, 10), peaks 81, constant 1.0; Brachydios' veins x 1.8). No vertex colours (36-byte skinned formats),
no material animation on these meshes, no red in the aura EFLs (their 8 emitters' colour words: brown, purple,
yellow, orange; 4U posts elements 0..2). "Light trail": no trail / ribbon record found in the frenzy MEF ids (G).
Correction: the earlier rows of this section sampled 4U textures at row v; both games sample the decoded image at row
1 - v4 = GU v (checked on Diablos' atlas: the mesh's u / 1 - v lands on the red eye; Tetsucabra's normal eye
then reads teal in both games), so the old "dark brown / grey frenzy eyes" were the wrong texels.
Ours (C, read from the built arcs at the converted meshes' own UVs): the same red: Brachydios em063_15 eye on GU's
own em063_00_BM (117, 6, 5), peaks 231, constant-output material; Diablos em007_15 eye_frenzy on 4U's texture
(88, 16, 6), peaks 255, GU's eye shader with fEmissionColor 1 (texel at least x 1); Tetsucabra (127, 3, 72). So the
materials and textures give a red eye; nothing to change there (C). If the maintainer sees none, the group-50 meshes
do not draw in game (or GU's normal eye covers them): GU's parts frame 0xae3e8 returns at once while a global flag
(+0x2a2c bit 2) is clear, frenzy_look sits after its 0x6f5a4, and the tail 0xa3fac writes no visibility (C); whether
another writer clears the bit before the draw is not known (G). Two log lines decide it: frenzy_look's `groups 50 / 51
shown ... now <word>` (bit 18 of the word = group 50) and frenzy_frame's `group 50 bit at the next update: 1 (kept
through the frame)` / `0 (cleared again ...)`. The ports' lit m01_add (Black Gravios, Shrouded) stay a separate
proposal (one 4U material for normal and frenzy meshes there).

Two more static checks (2026-11-30, no change made):
- Occlusion (C): 4U hides the normal eye under cond 10 (mode 0) where our s_look does (Rathian / Rathalos 9, Basarios 9,
  Diablos 5, Kut-Ku 4, Gypceros 7, the dromes 3, Garuga 11, Rajang 14, Zinogre 26, Lagombi 4, Brachydios 19,
  Tetsucabra / Zamtrios 1, Najarala 10, Seregios 2: each the GU group of the mesh coplanar with the frenzy eye). Gravios'
  4U row hides group 9, a 64-vertex body mesh, not his eye (group 19); Congalala, Kecha Wacha, Seltas, Seltas Queen and
  the Desert pair have no hide row: 4U draws their normal and frenzy eyes together, coplanar, as we do. In our
  GU-native arcs the frenzy eye lies ~4e-5 of the cube side (one s16 step) from GU's own eye (our quantization of 4U's
  positions vs GU's), in the ports at the same positions; both eye materials DSZTestWrite, the frenzy one drawn after
  (S: equal depth decided by GU's depth function, not traced; G that a near-coplanar pair z-fights). Not ported:
  4U hides nothing more than we do.
- The early return of the parts frame 0xae3e8 (C): the flag is the unit manager's (GOT 0x1838bc0 -> 0x1851fe0) +0x2a2c
  bit 1 (value 2), set by the scene state machine 0x5d74 at its step 15 (0x7244, with [r7+0xc8] = 15) and cleared by the
  manager resets 0x5b3e4 / 0x5b428 (bic 0x40000003) and inits 0x5a18c / 0x5a2e4: S a "quest running" flag. While clear,
  GU's own parts states are not applied either and the bits keep their last values: no selective undo of our show (S).

### Phase B: load time (the maintainer's rule; GU function sizes from dump/gu/ghidra/functions.tsv)
- frenzy_notice 0x4e4ef4 and the word patch 0x4e44f4 sit in sSoundControl's scan 0x4e4224 (3544 B), which runs every
  frame (S) and already had two hooks (seltas_mark, bgm_select_b): no new GU function touched; the hook's path runs
  only at a monster's first notice, the patch costs nothing. bgm.c's select / stqr hooks gain one call each
  (frenzy_bgm: a 16-entry loop only in a battle-theme pick; frenzy_bgm_stqr: one compare per sequence lookup). No hook
  added to a town-load path. frenzy_frame loads the STQR once per session, at the first frenzy monster.
- quest_award_star (module/quest.c, mid hook 0x3b87ec in the clear-award counter 0x3b85d8; functions.tsv splits it,
  its only caller 0x6c02c8 in 0x6c02a4, reached only by a tail call from 0x6bd0fc at its state +0x1e0 == 4, whose
  only caller is 0x6bcc1c; C): one call of 0x3b85d8 per pass of that state (S: once per town arrival, after the save
  update), and the hook runs once per listed quest in it, about 1000..1500 times per call (quest.c's own note), each a
  range compare for a GU ID. So: one pass per town load, ~1500 trampoline calls, and the whole 0x3b85d8 in Recomp's
  interpreter for that pass (S). Not changed.

## Playtest 2 (2026-11-30, build c1f0485): open issues (recorded, not worked on yet)
The maintainer's report (items as numbered in the checklist message) with what the log adds. Logs kept locally in
dump/playtest_logs/ (frenzy-apex-playtest1_2026-11-29.txt, frenzy-apex-playtest2_2026-11-30.txt).
- Fixed: load times are back to normal ("seems to be gone"); 10342 (frenzy fake sleep, VirusFind_loop, normal theme
  back, jingle 19, overcome MEF 1031): "all good"; the Apex sheen: "good".
- Wystone menu: ten rows shown and ours 7th, but the tenth row's TEXT is not drawn (the row can be hovered and
  confirmed; it is GU's last entry); log `menu_left patched: 32 -> 34 instances` each load, so the GUI patch runs.
  The picker shows its 5 rows, but only the first 4 can be chosen (the cursor / pick never reaches Drive).
- Wystones in quest (screenshot): a stone not selected on the bar draws no icon (empty slot); the stones always show
  GU's red "cannot use" cross; no visual cooldown on the icon while active / recharging (4U: a cooldown display of the
  duration); the use's effect is not drawn and the sounds are not 4U's. Log: the use works
  (`stone 3 Lv1 (slot 1) active 140 s`, `stone 1 Lv1 (slot 0) active 220 s`) but the durations are DOUBLE (Force 70 s,
  Brace 110 s): the quest clock unit read from the quest manager (+0x1c) is wrong by x2 (wystone.c, flagged as a guess).
- 11392 (Apex Tigrex, Battlequarters): the quest fails at once after entering (log: spawn Apex state 9, groups
  shown, then `320 gone` within a few lines, a quest photo requested); the quest shows "Fortress" instead of
  Battlequarters (its stage alias / board name).
- Apex aggro (11394 Apex Tigrex, "common to all Apex"): an Apex does not turn hostile on sight or when hit; it had to
  be flinched first. Then the Apex comes back late after a weakening (log: `weakened 1, normal for 130 s`; 11394's
  Apex due again at HP 7598 / 14819).
- Eyes: still no red eye on any frenzied / Apex monster. The log now shows the groups ARE on and stay on through the
  frame (`groups 50 / 51 shown ... now ffffffff`, `group 50 bit at the next update: 1 (kept through the frame)`; only
  the first update after spawn reads 0), so the cause is in the draw itself (the mesh / material / group mapping or
  occlusion), not in the visibility bits.
- Apex look: an Apex must show its species' Apex markers, e.g. Seregios' scales always in their enraged (flared)
  state; ours don't (4U: trace what the Apex state forces per class, likely the rage parts / material state).
- 1065 not played (the maintainer didn't know which quest item 5 meant); LDN not played.

## Playtest 2 research (2026-11-30; no code changed; C / S / G as above)
### Battlequarters quests: 11392 fails at once, "Fortress" on the boards
- Three Apex quests run on the Battlequarters alias (questData stage 26): 11383 (Apex Seregios), 11385 (Apex Rajang),
  11392 (Apex Tigrex) (C, built questData). The frenzy quest builder takes its G4 template's questPlus
  (questPlus_0000): fortress HP 0 / 0, no Dragonator (C, read from the built arcs). On stage 26 a fortress HP of 0
  fails the quest at once: the Gogmazios builder's bq_plus records it (in-game test 2026-10-18) and ships 600 / 600,
  Dragonator usable at once, reuse 600 s (monsters/gogmazios/tools/build_gog_quest.py). The log agrees: spawn, then
  `320 gone` a few lines after the quest photo (C).
- Their boss spawns in area 3 (C, built setEmMain): the builder copies 4U's area byte, but 4U m19's areas a00 / a01 /
  a03 are the alias' 0 / 1 / 2 (maps/battlequarters/package.toml maprec; Gogmazios' builder: 4U area byte 3 = alias
  area 2, BQ_AREA). Area 3 does not exist on the alias.
- The Battlequarters gimmick drivers (monsters/gogmazios/module/stage_*.c: 4U's Dragonator, doors / wall, cart loop,
  Demolisher, floor cannons) all test stage_alias_active(), which is true for Gogmazios' two quests only (C,
  monsters/gogmazios/module/stage.c). Without them GU's Fortress logic runs on the alias: 4 spears (4U has 2), the
  Dragonator waits for a siege phase that never comes, the cart runs GU's linear rail. 4U's own conditions: the
  Dragonator for every quest (0x6b0ce0, reuse 10 min), the doors / wall trigger for every quest (0x6b70cc: first large
  monster's HP <= 40 % after 10 min), the floor cannons only with em 89 in the quest (0x6aa2d0 / 0x6aa550) (C, as
  traced in those files' headers).
- "Fortress": the Battlequarters map has no board name (out/port_monsters.c: port_stages battlequarters board_name 0,
  C), so Gogmazios' quests show GU's "Fortress" too; Sunken Hollow carries its own ([[map]] + [map.append] stage_name,
  maps/sunken_hollow/tools/stage_name_sunken_hollow.py, 4U mapName). Speartip Crag has the same gap (board_name 0).

### Eyes and glows (frenzy layer)
- Visibility is not the cause (C): GU's draw reads the same words (rec+0x110) that Gogmazios' tar groups use and
  draw by; the log shows groups 50 / 51 on and the plain eye hidden on Apex Seregios (hide 2) and Apex Diablos (hide
  5). The overlay mesh records match GU's own (drawMode 0xEFFF, format 0x14D40022 as Capcom's add_const meshes, LOD
  255, unique mesh numbers, envelopes consistent) and every texture they name is in the arc (C).
- The frenzy eye's material (C): 4U draws it self-lit (CBMaterialStd diffuse 0, emission 1; Seregios 2.0, Kecha
  Wacha 0.6, specular 1 on Kecha Wacha and the Seltas Queen: every species' 4U eye). Ours copied GU's eye material of
  the species, whose constants are GU's eye's: on Diablos the same self-lit values (diffuse 0, emission 1, specular 0,
  so the red albedo bound as its specular map does nothing), on Yian Kut-Ku diffuse 1 / emission 0.5. Correction of an
  earlier reading here: the FLighting feature does not make GU's eyes lit, their constants do or don't. So the old
  Apex Diablos eye was a self-lit red eye if drawn: the material does not explain "no red eye" (playtest 3 asks what
  the eye looks like: red, the normal eye, or none).
- GU's atlas is not 4U's under several overlays (C, texels at the meshes' own UVs, ours vs 4U's, p90): Yian Kut-Ku's
  frenzy eye beige (210, 155, 140) vs 4U red (179, 10, 5); Khezu's overlay near-white (186, 184, 180) vs 4U dark
  purple (42, 27, 126) (an additive white sheet over 571 vertices); Deviljho's overlays black (6, 0, 0) vs 4U dark
  red (74, 14, 34). GU_ATLAS / ON_GU_MATERIAL chose GU's texture by correlation, which ignores brightness and hue.
  Matching: Seregios, Rajang, Seltas Queen, and every species already on 4U's own texture (Tigrex, Diablos).
- What 4U shows (C, 4U data): the red frenzy eyeball exists on the 18 species whose plain eye 4U hides (s_look) and
  on Congalala, Kecha Wacha, Seltas, Seltas Queen and the Desert pair (drawn beside the plain eye). Tigrex and
  Deviljho have none: their frenzy layer is a dim static additive glow (4U texel x 1.8 / x 1.0, no material animation
  on any 'vir' material). The bright red around Deviljho's eye in the maintainer's 4U shots matches his RAGE material
  m02_body_k (4U animates its constant alpha 0 -> 1 on rage; GU keeps the same mesh and does the same) (S). No eye
  trail found in 4U's frenzy MEF / EFL / material data (G: none found; 1020..1025 are the plain rage effects,
  0x91a704).

### Apex: aggro, re-Apex, look
- Aggro (C): GU's perception 0x7f0cc (4U 0x91f928) returns at once while statusBit(0xfd) holds (0x7f29c `mov r1,
  #0xfd`, `bl 0xa1fc8`); 4U's test (0x91f9f0) is `tst [W+0x7e80], #0xdd`, without the Apex bit 0x20, which frenzy.c
  sets every frame for GU's leftover Apex gates (GU itself never sets 0x20: its rec+0x5e08 writers OR only 2 / 8, S).
  So an Apex never looks or listens for hunters and skips the hit events (rec+0x362 bits) handled after that return;
  a reaction action is what brings it into combat (S). Frenzied state-1 monsters never set the bit (C). The
  perception runs on the controlling machine only (this+0x7420 gate, C).
- Re-Apex (C): 4U's countdown after a weakening is W+0x7ad6 = 130 s for the 8 species (table 0xffec86) minus 15 s per
  earlier weakening, at least 60 s (the rank-class factor table 0x10b87d0 is bss, read only: 0, S), x 60 units,
  counted by 0x93c9bc: frenzy.c does the same (the log's 130 s). The difference is the action request: 4U asks for the
  Apex action (list 21) at every think-list choice (0x945e60 -> 0x94ca24: countdown 0, able to act, W+0x34c == 1, a
  hunter in range), frenzy_pick only when GU picks an attack (`regs[R1] == 7`).
- Found on the way (C): GU's questRank 0x3a8d68 returns 0, 1, 3 or 5, so frenzy.c's `questRank(q) == 2` (4U's rank
  class 2: weaken threshold 115, Apex Seregios 180 s) never holds; which GU rank is 4U's class 2 is open (G).
- Apex look, shared (C): 4U's aura 0x919f38 has an Apex branch (0x91a1b0..0x91a440) frenzy_aura does not port: while
  Apex, MEF 1030 (the Apex em's own EFL em1NN_100, Gravios em115_101) on its own timer (record interval 18 units,
  Seregios 24) and 1013 every 40 units, no 1014 / 1015, each skipped in state class 4. build_apex_arc.py ships 1030.
- Per species (C; every 4U class function testing the Apex bit, and every cond-7 look-word writer, read):
  - Tigrex: 4U 0x711144 sets his look bit 1 (cond-7 rows: group 1 hidden, 2 shown) on rage OR 0x90f97c OR frenzied OR
    Apex; GU's twin 0xe23764 dropped the frenzy / Apex terms; GU applies it as applyPartsState(this, rageOn != 0)
    (0xe25578 / 0xe2558c in vt132 0xe25530). Frenzied GU Tigrex should show it too.
  - Seregios: no Apex hold of the flare in 4U's code (scale flare = scaleObj(this+0x8d88)+0xe4 from rageOn or two
    actions at vt77 0x8b4d1c, copied to the look bits at vt50 0x8b3bb0; per-region flares from motion flags vt91
    0x8b5f48; em122's motions = em088's; the rage countdown 0x936664 / build-up 0x93674c test no Apex). An Apex rage
    lasts 3600 f (0x93ef30) though, and 1030 adds the Apex aura: what the maintainer remembers may be those (G). The
    maintainer: his memory was wrong, 4U's code stands (no flare hold).
  - Zinogre: 4U 0x859920 shows group 51 (look bit 0x80) while frenzied or Apex only with the head (part 0) unbroken.
    That mesh is not in our arcs (C: tools/frenzy_arc.py FRENZY_GROUP takes cond-10 groups only and puts his 4U 52,
    light_01, into our 51), so frenzy_look's 51 is right as it is; the 4U 51 mesh is missing (a frenzy_arc.py change:
    take em048's cond-7 bit-128 group into a free GU group, shown by frenzy.c while ACTIVE and GU 0x9d428(self, 0) ==
    0, 4U 0x94741c's pair; S that GU's part 0 is his head). It is not his charge light (C, 4U em048 model): 51 and 52
    are both 11-vertex XfB__m02_light_01 meshes at the eyes, mirrored in x (52 at x 0.152..0.164, 51 at 0.178..0.189,
    the eye meshes 26 / 50 span 0.159..0.183): one frenzy eye light each side, the 51 one hidden once the head breaks;
    the charge lights are XfB__m01_light_02 (groups 12, 16, 23, 24, 25). tools/frenzy_arc.py's "charge light" comment
    is wrong. Stygian (em049: the same rows, the same class code 0x859920 with no em test) keeps both meshes in his port
    arc (em057_01 groups 51 and 52), so there frenzy_look's always-on 51 lacks only the head test.
  - Rajang: the golden fur follows rage only; the one Apex test only skips a second material block, kept in GU
    (0xde5bcc). Deviljho, Gravios, Diablos, Tidal Najarala: no cond-7 row tied to Apex; their Apex code is behaviour.

### Apex fixes (2026-11-30, from the research above)
- Aggro: module/build.py WORD_PATCHES 0x7f29c `mov r1, #0xfd` -> `#0xdd` (4U's mask). Log (controller, every change
  of an Apex row's alert): `frenzy: <id> alert <n> (Apex <0/1>)`.
- Re-Apex: frenzy_pick takes any EMC pick while the Apex is due and the alert is 1 (4U W+0x34c == 1), not only an
  attack pick; the 130 s stay (4U). Logs (units of 1/60 s summed from EN_DT, 130 s = 7800): `Apex due (pending) <n> f
  after the weakening` (or `the spawn`), `pick <c>/<n> passed over: alert <n>`, `pick <c>/<n> -> the Apex action, <n> f
  after it fell due`.
- Apex aura: frenzy_aura's Apex branch posts PEL 4030 (MEF 1030) every 18 f (Seregios 24, s_apex_start's column) and
  PEL 4013 every 40 f, neither in state class 4, no 4014 / 4015. Once per Apex phase: `aura Apex: PEL 4030 (4U MEF
  1030) every <n> f -> effect <x>` (0 = no record). PEL 4030 is in all 8 installed Apex arcs (C, checked).
- Tigrex look: hook frenzy_tigrex_look 0xe2557c, after the rageOn of GU's variant-0 parts states 0xe25570: the rage
  parts state while frenzied or Apex, as 4U 0x711144. It also changes the frenzied GU Tigrex (10342, 642, 644, 10793).
- Zinogre: 4U's group 51 (the light on his other eye, look bit 0x80 with the head intact) goes into our arcs as
  group 52 (tools/frenzy_arc.py HEAD_LIGHT), shown by frenzy.c s_head_light while part 0 is intact; Stygian's port
  arc has it as 51 already, now hidden once his head breaks.
- Not changed: Seregios (4U's code, the maintainer), the rank class 2 question (open).

Playtest checklist (Xbox letters, Ryujinx positional map: confirm = B, back = A). Play, close the game; I read the log
and ask only about looks.
1. 11394 Apex Tigrex (Sunken Hollow, G4): walk into its view without attacking: it must turn on you (`alert 1`, the
   notice jingle 20, bgm Perfect). On a second start hit it first before it has seen you: it must turn hostile at the
   hit, no flinch needed.
2. Same quest: weaken it (`weakened 1, normal for 130 s`), keep fighting near it: Apex again about 130 s later at its
   next action (`Apex due ... 7800 f after the weakening` or a bit less, then `-> the Apex action` a few hundred f
   after it fell due).
3. Look while Apex: the Apex aura (the Apex em's own particles, besides the frenzy aura) all the time, gone after the
   weakening, back with the Apex; Tigrex shows his enraged look (as when he enrages) for as long as he is Apex. Say
   what you see.
4. 10342 (frenzied Tigrex, hub High Rank): from the frenzy rise on, the enraged look while frenzied.
5. 11382 Apex Seregios: the aura; his scales flare only when he enrages (4U).

## Playtest 3 checklist (one build: Battlequarters quests, Apex, Wystones, frenzy eyes; Xbox letters, confirm = B,
back = A). Play, close the game; I read the log and ask only about looks.
1. 11392 Apex Tigrex (Battlequarters, hub G4): the quest no longer fails at once; the boards say "Battlequarters"
   (also on Gogmazios' 11491 / 11492); the Dragonator works from the start, no floor cannons (4U: only with
   Gogmazios); the boss is in the arena (area 2).
2. Apex (11394 Apex Tigrex, Sunken Hollow, and any other Apex): items 1-5 of "Apex fixes" above (aggro on sight and on
   the first hit, re-Apex about 130 s after a weakening, the Apex aura, Tigrex's enraged look while Apex).
3. Wystones: notes/apex-wystones.md's checklist (the tenth Item Box row's text, the picker's fifth row, icons on the
   bar and beside the selected one, the glow / darkening while active, recharge, 4U's effect and sounds, durations
   110 / 80 / 70 / 65 s).
4. Eyes, the look question of playtest 2: on Apex Diablos (11393) look at its eye up close: red, its normal eye, or
   no eye at all? Frenzied Khezu (431, village): a dark purple vein glow, no white sheet; frenzied Deviljho (1061,
   village): a dark red vein glow; frenzied Zinogre (646, village): both eyes lit, one going out when his head
   breaks.
5. Logs only (no question): `board pass: ... previous pass's fullest board slot ...` (the raised caps).

## Playtest 3 (2026-11-30, build 8fc539c): results
Log kept locally: dump/playtest_logs/frenzy-apex-playtest3_2026-11-30.txt. Played 11392, 11394, 11383.
- Battlequarters (11392 Apex Tigrex): the quest works ("all good"). Open, on every Apex there (11383 Apex Seregios
  too): no music while the monster has spotted the hunter but is not fighting yet (the log: 4U jingle 20 queued at
  the first notice as on Sunken Hollow, alert 2 then 1, `bgm Perfect` only once engaged; GU's map theme table gives
  the Fortress host stage 26 no theme); no Apex purple sheen although Apex from the start (the log: the Lv2 material
  animation posted as on Sunken Hollow); the Apex is slow there compared with other maps (no speed log in this build).
- Apex aggro / re-Apex / aura / Tigrex look (11394): "all good".
- Wystones: the bar display never ran: no `wystone: the bar drawn by ...` line, so none of the three icon hooks
  (0x650d04 / 0x651478 / 0x651b04) is the quest's item display; the stones still show GU's red cross, no state
  display, no per-second pulse / SE 425 / ready SE 431 (they hang off it). The use effect was posted once (`efx post id
  2900 on a unit -> c43cb90`). The maintainer's spec, again (2026-11-30, playtest 2 answer): "The icon glow while
  active, and disappear progressively when used. It then switches to the non-usable state, and the icon
  progressively appears again. Disappeared isn't fully disappeared but some sort of overlay on top that dims it" =
  4U's bar icon 0xb9ed80 (C): a glow over the part still to run and a dark overlay (alpha 200) over the part used,
  split at the timer's fraction; recharging = the non-usable state and the dark overlay over the part still to
  recharge. A partial overlay, not a whole-icon colour (what 0c14ad6 built).
- Eyes: Seregios' red frenzy eye shows (Apex Seregios 11383).
- Capacity: fullest board slot 14 with 111 quests (cap 255), hub 893 loaded (cap 1280).

### Playtest 3 research: Battlequarters (2026-11-30; no code changed)
- Music (C for GU, S for 4U): after the scan 0x4e4224 its caller (0x4e24f0..0x4e2560) takes the highest entry state
  and sets the music state ctl+0x1b92 (entry 2 -> 6, 3 -> 4, 4 -> 1, 5 -> 7, 6 -> 10). Alert 2 gives entry 3 / 4 at the
  first notice, 2 later; alert 1 gives 5. Music states 2 / 3 / 6 play GU's common "spotted" loop 0x15 bgm_Find_loop on
  channel 1 (0x4e53a8 / 0x4e5480 / 0x4e5584: only with ctl+0x24 != 0 and channel 1 idle, ctl+0x1ab0 == 0); the theme
  picker, and so frenzy_bgm, runs only at entry 5 / music 7 = alert 1, on every map. Nothing in the sound control
  tests stage 26 (arena mode ctl+0x1b90 = 2 only for 9 / 10 / 15; area stream id = area number). Why Find_loop is
  heard on Sunken Hollow and not on Battlequarters is open (G: channel 1 still busy with the alias' area stream, or
  ctl+0x24). 4U marks an Apex's music slot at alert 1 or 2 (S: Perfect from alert 2). GU itself promotes alert 2 to 1
  for its em types 12, 13, 33, 38, 50, 58, 72, 84, 87, 88 (0x4e4d38); a hook after 0x4e4d28 can do it for our monster
  at pose 8 / 9 (+ 7 / 2) without setting the notice flag +0x1b5c (frenzy_notice must still see the first notice).
  Battlequarters has no map theme (4U's default slot 1 = bgm_st_19, S).
- Sheen: the Lv2 animation runs the same on both maps (C). Lights (C, built filters): Battlequarters arena EM01 key
  1.0 (4U m19, direction y 0.6), EM02 0.4, EM03 hemisphere 0.6 top / 0.09 bottom (4U); Sunken Hollow 2.0 / 0.6 /
  0.05..0.455; AmbientLight + env cube still Fortress' (STAGE_LIGHTS off). Candidates: the weak key light under a strong
  flat fill drowns the specular (S); the arena shadows the Apex (G); the env cube (G). Raising 4U's own values is not
  faithful, and Gogmazios shares them: a look question first.
- Slow: no stage term in the speed slot 218 (0xc0528) or frenzy_speed_act (C); GU's seven stage-26 tests touch no
  movement (S). Candidates: frame pacing on the alias scene (G), GU's Fortress area files driving the Apex (no [routes]
  on Battlequarters, G), terrain (unlikely: the hunter would be slowed too), the siege flag quest+0x1776 (unlikely).
  One build settles it: mean EN_DT / REC_SPEED / action categories every 600 frames, bounded speed lines, quest+0x1776.
- The maintainer on the sheen (look question): "There was no purple, and I think some parts of the monsters were fully
  dark. I think the arena itself is fine, but unsure". Fully dark parts fit the shadow / weak key light candidates
  (lit by the fill only); no change this round.

### Playtest 3 fixes (2026-11-30)
- Music: hook frenzy_alert 0x4e4d2c (the scan past its alert load): alert 2 -> 1 for our monster at pose 8 / 9 / 7 / 2,
  the notice flag left to the scan, so the frenzy / Apex music starts at the first notice on every map (S, above).
- Diagnostics (bounded): `frenzy: <id> bgm state <ctl+0x1b92>, entry state <n> notice <n>, ctl+0x24 <n>, ch1 ...` on
  change (60 per monster); `frenzy: bgm play ...` (GU's stream requests, deduplicated, 60) while a frenzy monster
  lives; `frenzy: <id> 600 updates: mean dt, speed, action starts move / attack / other` (60 per monster);
  `frenzy: <id> action c/n: speed ... x factor ...` (first 30 per monster, every build now); `is boss slot <n> (quest
  siege phase <n>)` at the spawn. frenzy_bgm's last answer resets at a spawn, so each quest logs its first pick.

## Playtest 4 checklist (one build: Battlequarters music, diagnostics; Xbox letters, confirm = B, back = A)
Play, close the game; I read the log and ask only about sound and looks.
1. 11392 Apex Tigrex (Battlequarters, hub G4): enter the arena without attacking and let it spot you; keep away a few
   seconds. The Apex music (Perfect) starts right after the notice jingle, not only once it attacks. Then fight it for
   a few minutes (the speed lines come every ~10 s).
2. 11394 Apex Tigrex (Sunken Hollow, hub G4): the same, music from the first notice, a few minutes of fighting (the
   speed lines to compare with 1).
3. Questions after: did the music start at the notice on both maps; did the Apex on Battlequarters still feel slower;
   on Battlequarters, were the fully dark parts the ones facing away from the light or the whole monster in the
   arena's shadow?

## Playtest 4 (2026-11-30, build cd88934): results
Log kept locally: dump/playtest_logs/frenzy-apex-playtest4_2026-11-30.txt. Played 11392 (Battlequarters) and 11394
(Sunken Hollow), Wystones on both.
- Battlequarters: "not fixed, nothing is fixed. And the apex music started before even the fight was engaged (still
  spotted, but not engaged)". Sunken Hollow: "no regression". Wystones: "all good, the only thing that looks weird is
  the icon redrawn that updates its position every frame and therefore causes some flicker".
- The maintainer's answers (2026-11-30): slow = "the monsters only would be more logical" (the hunter did not seem
  slower, not compared); the dark parts: "only part of the monsters, and not always black"; the spotted loop: 4U's.
- Log, both maps alike (C): the notice -> jingle 20, GU music state 5 (entry state 1) for ~7.6 s with channel 1 idle
  (silence), then state 0 -> 7 and `bgm Perfect` while the record still said alert 2 (frenzy_alert's promotion); no
  spotted-loop request at all. Speed: mean dt 500/1000, speed 1000 -> 1300 -> 1400 / 1000 and a similar action mix
  on both maps; quest siege phase 1 on Battlequarters, 0 on Sunken Hollow.

### Playtest 4 research (C unless marked)
- GU (0x4e4224, caller 0x4e24f0, state machine 0x4e51c8): a first notice at alert 2 gives entry 4 -> music state 1:
  wait 708 (30ths of a second; state 2 starts bgm_Find_loop 0x15 on channel 1 once under 480, i.e. after 7.6 s), then
  state 3 (the loop while the entry holds); at alert 1 entry 3 -> state 4: wait 228, then the battle theme. Both waits
  cover GU's discovery sting (com 10 / 0xe on channel 4, ctl+0x1b9d), which frenzy_notice replaces by 4U's shorter
  jingle: the rest of the wait was silence on every map. An entry in state 1 blocks the mapping, so engaging during
  the wait cannot start the theme early.
- 4U (0x308744, 0x3056bc): the jingles play beside the music; state 1 starts com 10 bgm_Find_loop at once and holds
  6.5 s, state 4 waits 0.5 s (x the frame-rate constant +0x2c, 30 as GU's units, S). At alert 2 the scan drops the
  Apex slot +0x1784 while the Perfect has not started (+0x1834 == 0): an Apex watching the hunter gets the normal
  spotted loop, the Perfect only at alert 1 (pose 9 -> entry 6 -> state 10). frenzy_alert (playtest 3) was wrong.
- Wystones: part() re-centred each part every frame (PosY + the move flag), the cut moving with the timer. GU's
  vertex build 0xa4e7b4 anchors a sprite by its ControlPoint +0xa0 (bits 0..1 x, 2..3 y; setter 0xa4a9f4).
- Sheen (open): the Apex purple is the Lv2 specular colour term, so it depends on the lights and the env cube
  (Fortress' AmbientLight / env cube, 4U m19's weak key light). Next: an offline look at both.

### Playtest 4 fixes (2026-11-30)
- frenzy_alert removed. Hooks frenzy_wait_find 0x4e539c / frenzy_wait_fight 0x4e5520 (the state machine's stores of
  708 / 228, r1, r4 = ctl): where frenzy_notice replaced GU's sting for that unit, 4U's 195 / 15 (6.5 s / 0.5 s);
  log `frenzy: notice wait 708 -> 4U's 195`.
- 4U's spotted loop: shared/frenzy bgm_Find_loop (4U com 10, -1.0 dB) as sequence 0x909 of bgm_frenzy.stqr
  (allocations.toml frenzy bgm_ids); bgm.c bgm_play_c turns GU's kind-2 request of 0x15 for one of our monsters'
  units (frenzy_find_loop, sp4 = the unit key) into 0x909 (`frenzy: bgm play ch 1 kind 2 slot 0 id 909`).
- Wystones: each part anchored at the whole icon's top / bottom edge (ControlPoint 0 / 8 with GU's x bits; MT's enum
  naming, S), so its position changes only with the state; GU's ControlPoint restored with its other values.
- Slowness: `frenzy: <id> 600 updates in <ms> ms: ... ground <units>` (real time from svcGetSystemTick, util.h
  systick now shared with savefile.c; ground = the record's x / z path, steps over 300 skipped).

## Playtest 5 checklist (one build; Xbox letters, confirm = B, back = A)
Play, close the game; I read the log and ask only about sound and looks.
1. 11392 Apex Tigrex (Battlequarters, hub G4): let it spot you without attacking and keep away: 4U's Apex jingle and
   4U's spotted loop at once, no silence; the Apex theme (Perfect) only once it engages. Then fight a few minutes.
2. 11394 Apex Tigrex (Sunken Hollow, hub G4): the same; on a second try hit it before it sees you: the Apex theme
   right after the jingle.
3. Wystones: use one, watch the icon while active and recharging: no flicker, the two parts still line up.
4. Questions after: the spotted loop and the theme's start on both maps; the stone icon; on Battlequarters, did the
   Apex still feel slower, and did your hunter feel normal?

## Playtest 5 (2026-11-30, build 4c8b19d): results
Log kept locally: dump/playtest_logs/frenzy-apex-playtest5_2026-11-30.txt.
- Music "fixed" (log: `notice wait 708 -> 4U's 195`, `bgm play ch 1 kind 2 slot 0 id 909` at the notice, `bgm
  Perfect` at alert 1, both maps); Sunken Hollow "all good"; Wystones "all good" (no flicker). Slowness: "didn't notice
  a slowness"; the log agrees: 600 updates in ~5000 ms on both maps (the same frame rate), ground per window in the
  same range. Closed.
- Not fixed (not touched): the Apex sheen on Battlequarters and the partly black monsters.

### Sheen / black parts research (C for the data unless marked)
- 4U lights monsters with a camera light in every area checked (m19a03d, m02a04d): uCameraLight "CameraLight" mGroup
  0xF001 (bit 0 = the monsters' group 1), colour 1.0, balance -0.8 (a wrap: nearly every face the camera sees), plus
  CameraLight-PL (0xF00, 0.2) for the hunters. GU has no camera-light class (stage4u2gu STAGE_LIGHTS notes), so every
  ported map drops it; for the terrain its fill went into AmbientLight (issue 7), for monsters into nothing.
- Battlequarters arena (m26a02d-f as built): EM01 = 4U base01 1.0, balance 0, no mMode track; EM02 GU's 0.4 from below;
  EM03 = 4U hemisphere 0.6 top / 0.09 bottom; AmbientLight = the Fortress' (0.55, 0.73, 0.73, group 4: the terrain's).
  GU's own Fortress gives monsters EM01 1.5 (balance -0.2) and EM03 0.15 / 0.05. Sunken Hollow (as built): EM01 = 4U
  2.0, EM03 0.05 top / 0.455 bottom (a bright fill from below), and its GU host m13's mMode 3 on EM01 / EM02. So a
  Battlequarters monster gets a half-strength sun and nearly no fill on the faces away from it (S: the "black parts,
  not always": they follow the camera / sun angle), and no light near the view direction for the Lv2 specular colour
  (S: 4U's highlights that show the Apex sheen come from the camera light).
- GU uInfiniteLight_vt10 (0x923650, the light's shader constants): mMode at +0x44 picks the lighting technique (1, 2,
  3 = wrap by mBalance +0x38: L x (1 - |b| / 2), w = b + 1; else the default), mDir +0x50, mColor +0x3c0. A light with
  no mMode track keeps the class default (not traced, G).
- The maintainer (2026-11-30): add it back on all ported maps; apply.

### Camera light (2026-11-30; C unless marked)
- GU sides: uInfiniteLight's properties (0x9234c4 + uLight 0x9228b0): mGroup +0x34, mBalance +0x38, mMode +0x44,
  mColor +0x50, mDir +0x3c0; mAttr = the low byte of +0x30 (setter 0x92289c: bit 2 negates the colour, bit 4 makes vt10
  turn mDir by the camera's matrix; no GU stage filter sets it). The light collector 0xbd0dac takes a light for a model
  when light mGroup & the model's group mask != 0, its +0xe view mask matches and +0x30 bit 1 is set. uQuestCamera
  registers uCamera's properties (0x1c2c0 -> 0x898744): mCameraPos +0x40, mTargetPos +0x60, mCameraUp +0x50.
- Build (tools/stage4u2gu.py camera_light, in port_filter, so every ported map): where 4U's area filter has
  CameraLight, EM01-InfiniteLight is cloned as CAM01-InfiniteLight with 4U's Draw / mGroup 0xF001 / colour 1.0 / balance
  -0.8, ShadowGroup0 0, mMode 3 (GU's usual monster-light mode: 102 of GU's filters on EM01; 4U's own wrap not traced,
  S), mDir (0, 1, 0) until aimed. Terrain: unchanged (its 4U groups; the issue-7 ambient stays).
- Core (module/stage_alias.c stage_camlight, hook uInfiniteLight_vt10 0x923650): a light with mGroup 0xF001 gets mDir =
  the unit vector from the quest camera's target to its eye (the word at 0x184d750) before GU builds its constants;
  log `port: camera light <light> aimed from the eye (...) to the target (...)` once.
- Packages: battlequarters 1.1.0 and sunken_hollow 0.4.3 (unreleased) extended, heavens_mount 1.1.3, speartip_crag
  1.0.3; all four require core 3.2.0 (the aim).

## Playtest 6 checklist (one build; Xbox letters, confirm = B, back = A)
Play, close the game; I read the log and ask only about looks.
1. 11392 Apex Tigrex (Battlequarters): walk around it and look from several sides: the Apex purple / red sheen shows
   on the side you see, and no part of the monster turns black any more.
2. 11394 Apex Tigrex (Sunken Hollow): the same look check; the monster may be a little brighter than before (4U's
   camera light is on every ported map now).
3. Any quest on Heaven's Mount or Speartip Crag (e.g. a Gogmazios / Dalamadur / Stygian one): monsters look normal, the
   terrain looks as before (not brighter).
4. Questions after: the sheen and the dark parts on Battlequarters; is any monster now too bright or too glossy on
   one of the four maps?

## Playtest 6 (2026-11-30, build c7662c4): camera light REVERTED
Log kept locally: dump/playtest_logs/frenzy-apex-playtest6_2026-11-30.txt.
- The maintainer: Battlequarters not fixed, and Sunken Hollow became like it (black parts, no purple sheen);
  Dalamadur's checkered skin came back (the symptom Speartip Crag showed on 2026-10-21 while EM02 was off). No `port: camera light` line in the log: stage_camlight never ran (vt10 0x923650 is not
  what builds these lights' per-frame constants, or not for them), so CAM01 stayed a fixed light from (0, 1, 0).
- Reading (S): adding a light took a monster's light slot from GU's own (EM02 / EM01): a model takes a bounded set of
  lights from the collector 0xbd0dac. So the extra light itself is harmful, aimed or not; reverted (c7662c4's code and
  map data; the packages back to their previous versions).
- Open: Battlequarters' black parts / no sheen. The playtest-5 comparison stands (BQ: EM01 1.0, balance 0, no mMode;
  SH: EM01 2.0, mMode 3 from its host; GU's own stages: EM01 1.5..1.8, mMode 3 in most), and Sunken Hollow (before
  c7662c4) looked right with the same three lights. Next: trace the collector's slot limit and EM02's role first, then
  compare BQ's three lights with SH's, before any change.

### Playtest 6 research: Battlequarters' black parts / no sheen (2026-11-30; no code changed)
- uInfiniteLight_vt10 0x923650 (C): mMode +0x44 picks the light's shader function (+0x360, MT hash = jamcrc(name)
  top 20 bits): 0 / unset FInfiniteLight, 1 FInfiniteLightD, 2 FInfiniteLightS, 3 FInfiniteLightB. With the global
  flag (*0x1838d64)+0x318 set, GU draws every mode with B: mode 0 = colour x 1, w 1 (plain Lambert, mBalance unused);
  3 = colour x (1 - |b| / 2), w = b + 1. GU's own filters leave EM01 / EM02 at mode 0 in 96 of 196 (Fortress
  included), so mode 0 is normal GU; for Battlequarters' balances (EM01 0, EM02 -0.3) modes 0 and 3 differ little (S).
- uInfiniteLight properties (0x9234c4, C): ShadowGroup0 +0x3c, ShadowGroup1 +0x40 (constants +0x6c / +0x7c), mDir
  +0x3c0; uLight: mGroup +0x34, mBalance +0x38, mMode +0x44. EM01's ShadowGroup0 1.0 = the sun is masked by the
  shadow map.
- 0xbd0dac is the per-model AMBIENT, not the direct lights (C): hemisphere lights -> spherical-harmonic ambient, the
  first group-matching ambient light -> env cube / colour. The direct lights: 0xbd2adc -> gatherer 0xbd25bc (group,
  view mask, Draw, technique set), capped by a 4-bit count the draw call passes (`ubfx r3, r1, #25, #4` at every
  model caller), then sorted (shadow-casting lights first, then technique); the first gets the shadow pass. The cap's
  source word is not the MOD mesh word (that byte is 0xFF on GU's and our meshes alike): not traced. So playtest 6's
  "an added light takes a slot" stays S.
- Shadow (C): StableShadow's mpTargetLight = entry 1 = PL01 (the hunters' key light) on Battlequarters and Sunken
  Hollow. GU keeps EM01.mDir == PL01.mDir in 113 of its 120 filters (7 differ by 9..76 deg). Every ported map breaks it
  (EM01 = 4U's sun, PL01 = the GU host's): Battlequarters 54 / 61 deg, Sunken Hollow 7..84, Heaven's Mount 53..93,
  Speartip 44. So the monster's sun is masked by a shadow cast from another direction (S: the "parts, not always").
- 4U (C, m02 / m19 filters): both maps light monsters with the same CameraLight (1.0, balance -0.8) and have no
  StableShadow. Sunken Hollow's sun is 1.2..2.0 with a bright hemisphere bottom 0.28..0.54; Battlequarters' sun is
  1.0 with a hemisphere bottom of 0.09. Without the camera light, Battlequarters loses the most fill and the most
  specular facing the viewer (S: why only there: dark faces away from the sun, no Apex sheen).
- 4U's mDir points at the sun, as GU's (m19 MhFilter mSunPos (-24000, 24000, 25000) = base01's mDir): no sign flip.
- Playtest 6's aim hook: its two displaced instructions are safe (push, add r11); 0x184d750 is GU's camera MANAGER
  (Gogmazios' stage_gimmick.c), not the uCamera whose +0x40 / +0x60 it read (S: why it never logged).
- Candidates (none confirmed): (A) align the shadow with the sun as GU does: 4U's sun direction on PL01 too (no
  light added); (B) 4U's camera light through GU's own EM02 (same light count) with a camera-relative direction
  (uLight attr bit 0x10: vt10 turns mDir by the camera matrix, C; not traced further). Ask the maintainer before a build.

### Playtest 6 research, round 2 (2026-11-30, the maintainer: "trace more first"; no code changed)
- Shadow (C): uStableShadow_vt10 0x975758: with mTargetLightEnable +0x70 set and mpTargetLight +0x6c an infinite
  light, mLightDir +0x160 = the target's mDir +0x3c0 every update (uLightSpaceShadow_vt10 0x9731b4 the same). Our
  StableShadows target entry 1 = PL01, so the shadow comes from GU's hunter light while EM01 (ShadowGroup0 1.0) is
  4U's sun: candidate A stands.
- Direct-light cap (C): the gatherer's maximum is the model's mMaxLightNum (accessors 0x890814 / 0x890820: model
  +0x108 bits 25..28), passed by every model draw (e.g. 0x8935c4 / 0x893bdc). One spawner sets it from a global
  (0xa956a0: (*0x21268b4)+0x124 & 15); the monsters' value is not traced. Hemisphere lights do not use it (attr bit 1:
  they go to the ambient SH in 0xbd0dac; an infinite light with attr bit 1 is left out of the direct list, vt10).
  With playtest 6, a 3rd direct light for monsters is over the cap (S): candidate B must reuse EM02, not add a light.
- 4U's camera light (C): uCameraLight is a uInfiniteLight (same vt10 0x362878); its vt9 0x2be700 sets mDir every
  frame = normalize(eye +0x40 - target +0x60) of the current camera (*(0x105729c)+0x1c). Its balance is used by the
  3DS shader (not traced; GU's mode 3 = wrap by balance is the nearest, G).
- GU can do the same without a hook (C for the math): vt10 with mAttr bit 0x10 turns mDir by the current camera's
  vt19 matrix (camera = (*0x2126504)+0x54, the camera most GU code reads, eye at +0x40); uQuestCamera_vt19 0x1c33c =
  look-at 0x7c5e4c (eye +0x40, target +0x60, up +0x50), whose third column is normalize(eye - target), so mDir
  (0, 0, 1) with mAttr 0x10 = 4U's camera-light direction. GU's filters already put mAttr tracks on infinite lights (25
  objects, value 8), so the track is legal; the mAttr setter 0x92289c replaces +0x30's low byte (the class default is
  not traced; vt10 needs bits 1 / 2 / 4 clear for any normal light, S: default 0).
- Playtest 6's hook read 0x184d750 (a camera manager); the camera GU itself uses is (*0x2126504)+0x54 (S: why it never
  logged). Not needed any more with mAttr 0x10.
- Plan to propose (data only, no core code, no light added): A = PL01.mDir = 4U's sun (EM01's) so GU's shadow follows
  it (GU's own rule in 113 / 120 filters); B = where 4U's area has a CameraLight, EM02 becomes it: 4U's colour 1.0 /
  balance -0.8, mMode 3, mAttr 0x10, mDir (0, 0, 1), ShadowGroup0 0 (two direct lights as now; GU's ground fill from
  below goes, which 4U never had).
- The maintainer (2026-11-30): "A + B, all ported maps".

### Sun shadow + camera light (2026-11-30; data only, no core code, no light added)
- tools/stage4u2gu.py port_filter (every ported map: Battlequarters' alias, Sunken Hollow, Heaven's Mount, Speartip):
  sun_shadow = the StableShadow's target light (PL01) takes EM01's mDir (4U's sun); camera_light = where 4U's area
  has a CameraLight (every m02 / m05 / m08 / m19 area, C), EM02 takes its Draw / colour 1.0 / balance -0.8, mMode 3,
  mAttr 0x10, mDir (0, 0, 1), ShadowGroup0 0; missing mMode / mAttr tracks are copies of the filter's own uLight
  ones (property types 0xa / 6 on every light class, C) inserted by tools/sdl.py insert_track (track parents and
  classrefs renumbered).
- Packages: battlequarters 1.1.0 and sunken_hollow 0.4.3 (unreleased) extended, heavens_mount 1.1.3, speartip_crag
  1.0.3; core unchanged.

## Playtest 7 checklist (one build; Xbox letters, confirm = B, back = A)
Play, close the game; I read the log and ask only about looks.
1. 11392 Apex Tigrex (Battlequarters): walk around it, look from several sides: the Apex red / purple sheen on the side
   you see, no black parts.
2. 11394 Apex Tigrex (Sunken Hollow): still right (sheen, no black parts); the monster may be a little brighter.
3. A Dalamadur quest on Speartip Crag: no checkered skin; any quest on Heaven's Mount: monsters normal.
4. Hunters: lit as before (their key light now comes from 4U's sun side), shadows on the ground in the sun's direction.
5. Questions after: the sheen and the dark parts on Battlequarters; is any monster too bright or too glossy on one of
   the four maps; Dalamadur's skin.

## Playtest 7 (2026-11-30, build f4a25da): results
Log kept locally: dump/playtest_logs/frenzy-apex-playtest7_2026-11-30.txt.
- The maintainer: Battlequarters "still no purple, still some black" (same as before; only the Tigrex checked);
  Sunken Hollow's Tigrex fine; Dalamadur back to normal; hunters lit as before; Heaven's Mount not played.
- Log (C): both maps load our area arcs (Battlequarters kind 58 area 0 / 2 -> m28, Sunken Hollow areas 9 / 8 -> m31);
  the Apex material animation Normal_to_VirusLv2 on 2 of 5 materials on both. So Battlequarters loads our filter, and
  its monster looked the same through three different light changes (playtests 5, 6, 7) while Sunken Hollow reacted
  to each: the open question is whether Battlequarters' monsters receive the filter's EM lights at all (their light
  group mask / cap, or something else lighting them).

### Playtest 8: diagnostic build (read only, no look change)
- Hook frenzy_light_gather @0xbd2adc (the model light gather; r0 manager, r2 the model's mask +0x100, r3 its
  mMaxLightNum): each new (mask, cap) of the quest (`frenzy diag: light gather mask .. cap ..`, 16 at most).
- frenzy_frame_c every 600 updates, 3 times per monster: `frenzy diag: <id> light group mask .. cap ..` and every light
  of the manager's direct / hemisphere list (+0x30 / +0x34) and ambient list (+0x40 / +0x44): vtable, unit flags,
  mGroup ("ours" if it meets the monster's mask), view mask, attr, technique, ShadowGroup0 / 1, balance, mode, colour,
  +0x3c0 (direction, or the ambient light's cube) .
- Checklist: 11392 (Battlequarters) and 11394 (Sunken Hollow), each ~20 s in the monster's area with the monster in
  view, then close the game. Nothing to look at.

## Playtest 8 (2026-12-01, build f5a80b6, light diagnostic): results
Log kept locally: dump/playtest_logs/frenzy-apex-playtest8_2026-12-01.txt.
- The Apex Tigrex has light group mask 1 and mMaxLightNum 8 on both maps (C). Lights meeting its mask: Battlequarters
  arena EM01 (1.0, 4U's sun, shadowed), EM02 = 4U's camera light (1.0, balance -0.8, mode 3, attr 0x10, mDir (0, 0, 1)),
  EM03 hemisphere (0.6 top / 0.09-0.11 bottom); Sunken Hollow area 4: EM01 2.0, the same EM02, EM03 0.05 / 0.455.
  The ambient light (list +0x40) is group 4 on both, so the monster takes GU's default ambient / cube on both (C).
  The model's named draw attributes (+0x104 / +0x108 fields: light attr, cap, shadow receive, shader attributes) are
  equal; only runtime bits of +0x104 differ. So the monster gets the same light set on both maps: the black parts and
  the missing purple are not a missing light (C), and three light changes could not touch them.
- 4U's balance (C, 4U uLight_vt10 0x9575b4 building the 3DS light registers): k = 1 - |b| / 2, specular0 = specular1 =
  (1 - b) k / 2 x colour, diffuse = (1 + b) k / 2 x colour, ambient 0. 4U's camera light (b -0.8) = specular 0.54 /
  diffuse 0.06: a highlight from the viewer. GU's mode 3 passes the same k and w = b + 1, its fallback draws mode 1 / 2
  as w 2 / 0 with half colour: the same specular / diffuse split (S, shader not readable).
- Still open, not lights: whether "the purple" is the Apex aura (PEL 4030 = 4U MEF 1030, whose emitters include
  purple, line 639) or the skin's Lv2 specular, and whether the black parts are on the skin or particles over it.
  Battlequarters keeps the Fortress' fog (type 5 exponential, density 0.4 x 5.5, colour 0.22 / 0.25 / 0.38), Sunken
  Hollow a linear one; effects and monsters are fogged.
- The maintainer (2026-12-01): on Sunken Hollow the purple is both the aura particles and a shine on the skin; on
  Battlequarters the aura is there but the skin shine is gone, and the black parts are the skin itself (unlit).

### Cause (C) and fix (2026-12-01)
- The skin shine and the lit skin both come from EM01 (sun diffuse + specular), which is masked by the shadow map
  (ShadowGroup0 1.0). tools/stage4u2gu.py ALIAS_MODELS merged 4U's sky dome m19a03d-sky00 (area 1: m19a01d-sky00)
  into Battlequarters' main stage model: a closed 50-triangle box, +-35000 wide, 13644 high (C). Stage geometry casts
  into GU's StableShadow (mDClipEnable 0: casters outside the depth range still count, S). An offline ray cast through
  4U's meshes (from four arena points, toward 4U's sun, the Fortress' PL01 and straight up) hits the dome every time
  at 13300..21700 units, area 1 likewise; c04 (the open scenery ring) and the arena mesh do not close it (C). So the
  monsters on Battlequarters were always in shadow: no sun diffuse (dark parts), no sun specular (no shine), and
  no light change could reach them (playtests 5..8). 4U draws the dome as a uBaseModel (class 0x45a468ee, mDrawMode
  1, from m19a03d-f / m19a01d-sky; C); the other ported maps ship their skies and Sunken Hollow's closed backdrop
  spheres that way, and their monsters are lit (playtests 7 / 8).
- Fix: SKY_MODELS (tools/stage4u2gu.py): the dome is no longer merged; 4U's own sky object, with its 4U tracks, is
  copied into the area set scheduler (tools/sdl.py copy_object), its model shipped as a set prop. The arena's main
  model now ends at y 6327. The light diagnostic is removed (module back to f4a25da's). Battlequarters 1.1.0
  (unreleased) extended.

## Playtest 9 checklist (one build; Xbox letters, confirm = B, back = A)
Play, close the game; I read the log and ask only about looks.
1. 11392 Apex Tigrex (Battlequarters): the purple / red shine on the skin as on Sunken Hollow, no black body parts;
   walk around it in the sun.
2. The arena's sky looks as before (the dome still drawn), the ground shadows fall from the sun's side.
3. Any quest in Battlequarters' area 1 if convenient: its sky as before.
4. Questions after: the shine and the dark parts; the sky; Heaven's Mount if you play it (monsters normal?).
