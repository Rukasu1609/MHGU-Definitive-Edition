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
  An Apex ID (variant 3) rolls its 4U Apex em's own group 1 instead, the Zenith Wyvern Gems 3071 / 3072 (apex package,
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
  Tigrex 9, wound head; 89/111/87, 4U 1.09 / 1.44 over m60229 on q11405). No intruders in the three (C). 11394 sits
  in apex_tidal_najarala's quests for its stage_alias [13, 31] (an entry holds one alias, apex_tigrex's is
  Battlequarters), Apex Tigrex as guest_in (monsters/apex/notes/plan.md). Routes (C, static): every frenzied boss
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

1. Wystones (village): Item Box -> "Manage Wystones" (the tenth entry, the list scrolls by one): B cycles a slot
   (no stone, Brace Lv1 / Lv2, Force, Element, Drive), A goes back. In a quest the two stones sit at the END of the item
   bar (4U's icons, grey while active / recharging); use one like a whetstone. Look / listen: icons, the swipe and
   activation sounds, the chime when ready.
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
   3071 / 3072, Twisted Stouthorn 3073 from Apex Diablos' horn.
4. Port quests whose frenzy came back: 11376 (Tigerstripe, 4U m10830), 11380 (Black Diablos m11011: frenzied
   Seregios, Black Diablos, Rajang), 11453 (Tidal: Apex Tidal while the apex package is installed), 11138 (Desert
   Seltas: Apex Rajang intruder), 11430 (Apex Seregios intruder).
5. Sunken Hollow: 525 (village ★5, Gendrome + Khezu frenzied), 11315 (G3, Nerscylla + Tetsucabra frenzied), 11394
   (G4, Apex Tigrex). The map's routes must hold for frenzied GU monsters (route_c by file ID).
6. LDN: one frenzy quest and one Apex quest with the second instance as guest (the log must have no "with no quest"
   line; frenzy state and weakening must match on both).
7. Blue Yian Kut-Ku's frenzy only shows with TEST_FRENZY (11255); not part of this run unless wanted.
