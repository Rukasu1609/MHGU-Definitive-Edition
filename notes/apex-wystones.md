# Apex and Wystones (4U) -> GU: Phase 5 design

Status: design for the maintainer's approval (2026-11-29). Nothing built. Builds on notes/frenzy-apex.md (read it
first: the 4U state fields, the frenzy engine module/frenzy.c, the 17 Apex quests). Marks: C = read in code or data,
S = strong, G = guess. Addresses: 4U = MH4U v1.1 (dump/exefs_v11/mem.bin, base 0x100000), GU = MHGU v1.4 main
offsets. W = the 4U enemy work `[enemy + 0xe28]`; rec = the GU enemy record.

## A. Apex

### A1. The 8 species (C unless marked)

| Apex | 4U em | 4U base em | 4U class | GU em (ID) | GU registry variants now | 4U base HP Apex / base |
|---|---|---|---|---|---|---|
| Rajang | 112 | 19 | uEm019 | 23 (0x17) | 0, 5 | 5000 / 4500 |
| Deviljho | 113 | 42 | uEm042 | 43 (0x2b) | 0, 5 (Savage) | 6600 / 6600 |
| Zinogre | 114 | 48 | uEm048 | 57 (0x39) | 0, 4 (Thunderlord) | 5300 / 5300 |
| Gravios | 115 | 40 | uEm038 | 5 (0x05) | 0 | 4800 / 4400 |
| Diablos | 119 | 99 | uEm099 | 7 (0x07) | 0, 4 (Bloodbath) | 4000 / 4300 |
| Tidal Najarala | 120 | 93 | uEm023 | 68 (0x44) | 0, 1 (ours, Tidal) | 4850 / 4850 |
| Tigrex | 121 | 11 | uEm011 | 32 (0x20) | 0, 4 (Grimclaw) | 5200 / 5000 |
| Seregios | 122 | 88 | uEm088 | 77 (0x4d) | 0 | 4700 / 4200 |

GU registry: the pair table 0x1597ea4 (scan, C). **Variant 3 is free for all 8**, and it is the variant GU's leftover
Apex gates test (A3): Apex IDs 0x317, 0x32b, 0x339, 0x305, 0x307, 0x344, 0x320, 0x34d (proposal).
HP = 4U etd +0x10 (C); the Apex Diablos really has less base HP than Diablos (C).

**Names**: 4U names every Apex like its base (emName 112..122 = the base's string, C, as Savage Deviljho). So no new
monsterName entry is needed: each Apex uses its base's GU name entry. Only 2 entries are left in the pool (109, 222),
so this matters. Hunter's Notes: none (as G-rank Crimson Fatalis, `notes = false`; S: 4U gives them no own page).

**4U data per Apex** (C, byte diff of em_data.arc Apex vs base):
- AI table: byte-identical to the base's (Tidal's and Apex Tidal's table is em120_cmd in both arcs). Apex AI = the
  shared table's op 0x91 blocks. Naive count of `91 00` block starts (S, not tokenised): Rajang 1 in 1 script,
  Deviljho 7 / 7, Zinogre 9 / 9, Gravios 18 / 11, Diablos 41 / 23, Tidal 5 / 3, Tigrex 13 / 12, Seregios 5 / 3. GU's
  tables hold no op 0x91 block for these species (frenzy-apex.md, C).
- etd: HP (+0x10) and one 12-byte record at etd header word 24 (S: a per-em tuning block; meaning open) differ; Tidal
  also differs in 4 more regions (73 bytes), Seregios in word 10's region (20 bytes). Everything else is the base's.
- emd: 5..92 bytes differ, all in the last sections (header words 43..45; S: the hitzone / part tables). Apex Gravios'
  emd is identical to Gravios'. So the hardness hitzones (flag 4) are probably in the base data already and only read
  while Apex (S; Phase 5a decodes the record).
- Frenzy block (etd word 32): the base's (frenzy-apex.md, C). Lv2 look: the MRL VirusLv2 entries
  (frenzy_arc.py --lv2). Apex EFLs: MEF ids 1027, 1028, 1030 are group 120, in the Apex arcs, not the base's (C,
  monsters/tidal_najarala/notes/plan.md).

### A2. 4U Apex mechanics (C unless marked)
- **Spawn states** (frenzy-apex.md): 9 = Apex at spawn, cyclic; 10..19 = countdown 60 / 120 / 180 / 300 s or an HP
  rule; 20 / 21 = rerolled at spawn from tables 0xe080b8 (9..19) / 0xe06eb8 (10..13, 0); 22 = 600 s or HP <= 75 %;
  23 = needs frenzy first; 24 = 60 s. Our 17 quests use 9 and 22 (1028, 60246); the intruders of the port quests use
  20 (10805 Apex Rajang, 10923 Apex Seregios).
- **Becoming Apex**: AI request 0x94ca24 -> action kind 21 (`[W+0xb04] + 0x54`). The class runs its roar helper with
  argument 5. Tigrex (0x708140(5), C): roar motion 0x1a (setMotionEx flags 0x11), both roar flags, at the frame test
  0x941dbc: 0x939c00(this, 0x20) = Apex bit on, 0x94c980 = W+0x540 window (60 s; other values only for 4U quests
  22005 / 22006 / 61110 / 61206 / 61207, none ours), sound 0x2fff1c(mgr, 432, 2, this, area), MEF 1028 through
  0x390f9c (its timer W+0xc78). Argument 3 (the later frenzy) posts 1026 and the sting 0x2fd110 instead. The other
  7 classes: the apx column of frenzy-apex.md (Rajang 1/95, Gravios 1/43, Deviljho ?/55, Zinogre 1/41 1/43,
  Seregios 1/36, Najarala ?/25, Diablos ?/25; S that each is the roar helper with argument 5).
- **While Apex**: the frenzy effects (block flags), rage 3600 f, Lv2 material state, **hardness** (hits on flag-4
  hitzone records bounce: 0xbe9c64 / 0x68ea10, unless a type 4 / 5 Wystone is active, 0xb485f8).
- **Weakening** (cyclic): the per-hit value (the overcome value, A4) into W+0x7aea; threshold 0x94c878: rank class
  (0x69ae70) 2 -> 115 flat; else table 0xffeea4[em], or 0xfff27c[em] when the quest predicate 0x6b3970 holds (and
  0x6a22fc / 0x6ae2ec do not; meanings open, G: event / special quests); + 140 per earlier weakening.
  Values (default / alt): Rajang 155 / 155, Deviljho 165 / 100, Zinogre 225 / 140, Gravios 255 / 255, Diablos
  185 / 185, Tidal 235 / 235, Tigrex 215 / 235, Seregios 175 / 175 (the frenzy overcome table for comparison: 195..265).
  Then reaction 8 (the topple), bit cleared, normal for 130 s - a player-count term (table 0x10b87d0, bss, G) - 15 s
  per earlier weakening (at least 60 s), SE 0x1ae, the 0x8000 subquest counter; then Apex again (state 9 cyclic).
- **Apex states in W**: +0x7ae0 mPerfectVirusWaitTimer, +0x7e80 bit 0x20 Apex now, +0x545 Apex once, +0x7ae6 /
  0x7ae8 / 0x7aea times / threshold / counter.

### A3. GU side (C)
- **Apex bit**: 4U's bit = GU rec+0x5e08 & 0x20. The test helper 0xa1fc8(rec, mask) is a generic status-bit test
  (93 callers, masks 1, 2, 4, 8, 9, 12, 16, 24, 29, 32, 127, 253). **Mask 0x20 = Apex: 47 sites**, never true in GU:
  - framework (12): 0x82a68 (AI, uEnemy slot 255), 0x85c44, 0x87cc0, 0x998f0 / 0x9999c / 0x99a70 (status), 0xbd370,
    0xc0a64 / 0xc0b20 / 0xc0bdc / 0xc0c98, 0x4e44f4 (sound);
  - Rajang uEm023_00 (3): 0xde5784 (slot 130), 0xde5bcc (slot 132), 0xdefd30 (slot 133);
  - Deviljho uEm043_00 (13): 0xe75f80 0xe75fa8 0xe75fcc 0xe76130 (slot 127, action remap: Apex picks action 21 /
    142), 0xe7a7fc 0xe7aafc 0xe7b1c8 0xe7bcc4 0xe7bd84 0xe7e0cc (slot 119), 0xe82214 (slot 130), 0xe83490 0xe834d0;
    most are "variant != 5 (Savage) and Apex", so they need no variant;
  - Najarala uEm068_00 (4): 0xf7cd0c (slot 127), 0xf7dfdc (slot 119), 0xf7fe5c (slot 247), 0xf8af5c (slot 130);
  - Seregios uEm077_00 (15): 0xfdd414 (slot 118), 0xfdde0c (slot 129), 0xfe116c (slot 130), 0xfe4258 0xfe43a4
    0xfebc94 0xfece38 0xfed208 0xfedddc 0xfee384 0xfee3e8 0xfee4cc 0xfeeb3c 0xfeef98 0xfef1e8 (slot 19).
  Tigrex, Zinogre, Gravios, Diablos: none (their Apex code is gone).
- **Variant-3 gates** (`ldrb +0xb5f5; cmp #3`, then the mask-0x20 test): Rajang 0xde5774, 0xdefd20; Deviljho 0xe82204;
  Najarala 0xf7ccfc, 0xf7dfcc (its else tests variant 1 = Tidal), 0xf8af4c; Seregios 0xfdddfc, 0xfe115c, 0xfebcd0.
  9 sites.
- **AI**: GU's EMC op 0x91 exists (GU's first 146 ops = 4U's) and its tables hold no 0x91 block; S: its handler tests
  rec+0x5e08 & 0x20 like 4U's (to confirm in 5a: the handler next to frenzy_op80 0xc9b58).
- **Arcs**: GU's arcs of the 8 species carry no VirusLv2 MRL entries (S, by frenzy_arc.py: only Tigrex keeps a
  1-frame 'Virus' entry); the Lv2 layer comes from 4U (frenzy_arc.py --lv2) as the Lv1 one does.
- **Bounce**: GU's own sharpness bounce exists; GU's pair of 4U's flag-4 path (0xbe9c64 / 0x68ea10) is not traced
  (match4u has no pair). 5a: find GU's hitzone read in the hunter calc (the hit handlers 0x176ad0 / 0x173a24 that
  frenzy_hit marks) and its bounce decision (the Mind's Eye skill test sits there, S).

### A4. Proposed implementation
**State in the engine (module/frenzy.c)**: the Apex is a frenzy state of the same table (s_frz), plus:
- `apex` = 4U W+0x7e80 bit 0x20, written to GU's own rec+0x5e08 bit 0x20 (C location). That one write turns on the
  47 GU leftover sites (framework, AI op 0x91 if S holds, Rajang / Deviljho / Najarala / Seregios), so most Apex code
  comes free. Nothing else in GU sets that bit (S), so only our Apex monsters see it. It is not in GU's sync: our
  byte 19 of the action message gets bit 0x8 = Apex (frenzy_pack / frenzy_unpack, as frenzied).
- spawn states 9..24 (frenzy.c line 652's TODO): 9 at spawn; the countdown / HP rules for 10..19, 22..24; 20 / 21
  rerolled at spawn from 4U's tables (copied into frenzy_data.h by frenzy4u.py).
- the Apex start: our ACT_START with a per-species `apex` chain (one step: the roar motion of argument 5, the Apex bit at
  the frame, the 60-s window, MEF 1028, the Apex sting request 0x14 / SE 432 when the sound is found); Deviljho's GU
  slot 127 already remaps an Apex pick to 21 / 142 (C), check it does not fight our pick hook.
- weakening: the same per-hit value (frenzy_hit) into a second counter while Apex; thresholds 0xffeea4 / 0xfff27c
  (+140), the topple (our ACT_OVERCOME), then the 130-s rule (player count from GU's quest member count; table
  0x10b87d0 is bss: G, read who fills it in 5a), SE 0x1ae (a converted 4U sound: GU has 415 requests), table B, Apex
  again.
- hardness: one hook on GU's hitzone read (5a): a flag-4 record on an Apex monster forces the bounce unless the hunter's
  Wystone of type 4 / 5 is active.
- crystals: Apex species always add the crystal entry (4U 0x6aaaa8's Apex test, C), at G rank the Pure Frenzy Crystal
  row of the species' group 1.
- subquest 0x8000 "weaken the Apex N times": already designed (target | 0x8000 into subq_overcome). None of our 17
  quests uses it (C, dump/frenzy_quests.csv suppress column empty): build it only if a quest needs it.

**Variant alias** (the maintainer's design): each Apex record gets its parent's variant in the variant byte
rec+0xb5f5 (0 for 7, 1 for Apex Tidal) right after GU's setup 0x6fb14; the full ID rec+0xb5f0 and the index +0xb5f6
keep 0x3NN, so the registry, files and saves see the Apex. Then:
- the 9 variant-3 gates take a hook each: "full ID variant == 3" instead of the byte (not "Apex now": 4U tests em 120
  there, weakened or not, and lets the bit test choose; C for 0xf7dfcc's shape);
- every user of rec+0xb5f0 in the 8 classes and the framework paths they reach is listed in 5a (an ID compare to the
  base ID would fail for 0x3NN);
- Apex Tidal: every Tidal port hook that checks `EN_ID == 0x144` (module em068_01) must accept 0x344 too.

**Registry entries** (allocations.toml): 8 [[monster]] entries, registry_index 151..158 (the pool ends at 160: 2
left after this), em_id 0x3NN, donor = the base species, name_entry = the base's GU entry (needs alloc.py to accept a
GU entry outside the pool), save = "lease", no notes entry, file_ids 64 each, `gu_class` = the base's class. The
shared packages cannot own a registry index (allocations.toml rule), so one package **monsters/apex** holds all 8
entries (precedent: dalamadur + dalamadur_tail are two entries; check alloc.py for 8 in one package).

**Arcs** (per Apex, em0NN_03.arc in the apex package): GU's base arc + 4U's Lv1 and Lv2 frenzy layers
(frenzy_arc.py --lv2) + the Apex AI (GU's table with 4U's op 0x91 blocks grafted in where the GU script equals 4U's
around the block, as the op 0x87 fix did; a script that differs elsewhere is listed, not guessed) + 4U's Apex em_data
differences (HP, word-24 block, the hitzone sections, converted by emdata4u.py) + group 120 (MEF 1027 / 1028 / 1030,
efl4u2gu.py) + the weaken SE. Size: 8 arcs of about 15 MB each (the _15 frenzy arcs average ~15 MB, 450 MB for 29).
Alternative to save space: the Apex entry's manifest points at the frenzy package's em0NN_15 arc resources plus a
small Apex arc (AI, dttune, group 120 only); needs the apex package to require frenzy. Recommended: full arcs (one
load, no cross-package dependency).

**Quests** (17 in 4U):
- build now (14): 1028 (caravan, Arena: Apex Diablos + Apex Seregios state 22, Apex Deviljho intruder 100 %),
  11017 (Heaven's Mount: requires heavens_mount + area data for Zinogre on m30), 11019 / 11028 / 11032
  (Battlequarters: requires the battlequarters map), 11020, 11021, 11027, 11031, 11037 (Arena, 4 waves: Tigrex,
  Zinogre, Brachydios frenzied, Gore Magala, Apex Seregios), 60225, 60244 (subquest 0x2004 = GU type 9), 60246
  (state 22), 60247 (subquest deliver 826).
- later: 1001 (Everwood: GU has no Everwood: needs a map package), 11018 (Sunken Hollow, after its map package).
- 11022 is Tidal's shipped 11453 (hub G4): keep its ID in the Tidal package (IDs never move); its boss becomes Apex
  Tidal 0x344 when the apex package is installed, else it runs as today (plain Tidal with the stat step).
- ranks: 4U G★10 guild -> GU hub G4 (no free 114NN ID is left: 113NN IDs with questData G4, as 11377); caravan 1001 /
  1028 -> village ★10 (10NN); DLC events -> hub G4. IDs from the usual free check (no q%07d.arc, no quest_group entry,
  not in the catalog 0x1595e98). Stat rows by the multi-vs-multi rule; Apex rows as the Tidal note's r step.
- package: the 14 in monsters/apex (they need its registry entries), requiring frenzy (11037's frenzied bosses) and
  their maps. Board icons: base species' icons (4U shows the base's, S).
- the port quests' Apex intruders: 10805 (Desert Seltas: Apex Rajang 20) and 10923 (Apex Seregios 20) become real
  Apex rows (frenzy.c rows by slot); a cross-package guest (the apex package) as Tigerstripe in 11370: same rule.

## B. Wystones

### B1. 4U (C for the code, S for readings; numbers from frenzy-apex.md)
- Items (4U item table 0xf029e4): type 1 Brace, 2 Element, 3 Force, 4 Drive, 5 Proto Drive; Lv1 1237..1240, Lv2
  1813..1816, Proto 1725. Active 110 / 80 / 70 / 65 / 80 s, recharge 90 / 90 / 110 / 130 / 60 s.
- Hunter work pw = [player + 0xa29c]: two AntiVirus slots (type / level / timer / cooldown) +0x2c0..0x2d0; "two at
  once" = the two slots; one level for both (save +0xd80 level, +0xd82 types). At quest start each chosen stone becomes
  a fixed item-bar slot (count 99), pouch copies removed; use = activate (timer), then recharge.
- Effects: every type adds to the overcome / weaken value (0xbe9c64: MV x k x bonus, Lv1 0.16, Lv2 0.28; two stones:
  the better one); Brace x0.75 damage taken; Force x1.2 damage vs a frenzied / Apex monster (0xb46f90); Element x1.2
  element vs frenzied, opens element / status on Apex (S); Drive (4) / Proto Drive (5): no hardness bounce (0xb485f8).
- Not traced (5a): the use motion, the HUD, the Wyceum menu, recipes (which crystals, how many), the quests giving
  them, the unlocks (the maintainer's play notes: caravan 9★ "Forge Ahead", villager request "Improve the Wyceum"
  after Tiger Sharq + Spider Study, "In the Name of Science!" after Escaped Convicts + Lab Partners). Leads: writers
  of save +0xd80 / +0xd82 in dump/mh4u.asm; references to items 1237..1240 / 1725 / 1813..1816 in 4U's shop, combine
  and request tables; the quest titles in core_quest.arc.

### B2. GU mapping (proposal)
- **Items**: 9 appended items (Lv1 x4, Lv2 x4, Proto), the apex package's data file (as frenzy.bin); GU has no Wystone
  item (S). The level is the item: holding a Lv2 stone = Lv2, so **no save field** (4U's +0xd80 / +0xd82 become the
  pouch). Two at once = two different stones in the pouch.
- **Item bar, not consumed**: GU has non-consumed bar items (the Whetstone, Binoculars, BBQ Spit; S: an itemData
  flag). Wystones take that flag; the use runs our action: start the timer if not recharging (else GU's "cannot use"
  path), no count change. Recharge and active timers in a core per-hunter table (2 slots), cleared at quest end. 5a:
  GU's item-use dispatch (by item type / sub-type) and the non-consumed flag.
- **Effects**: damage taken x0.75 (GU's hunter damage-taken path, after defense: the place GU applies its own
  multipliers, 5a); raw x1.2 / element x1.2 vs a frenzied / Apex monster (the hunter calc behind 0x176ad0 / 0x173a24);
  Drive: the bounce hook of A4; every type: frenzy_hit's Wystone bonus term (`MV x k x bonus`, now 0).
- **HUD**: GU's buff icon row by the health bar (S) with a stone icon while active; recharge shown on the item bar
  slot (greyed). Smallest working version: the item bar's count digit shows the seconds left (G: feasibility in 5a).
- **LDN**: effects belong to each hunter and run locally; only the monster side (overcome / weaken counts) is synced already.
- **Crafting**: GU has no Wyceum. Closest: the Wycoon (Wycademy) item trades, or the Melding Pot, or an item
  combination recipe (Frenzy Crystal + X). Recommended: combination list rows (cheapest code: data only, if the list
  can be appended) or Wycoon trades; 4U amounts once traced.
- **Unlocks**: 4U unlocks by quests / villager requests GU does not have. Closest: GU's own key quests or a mod
  quest that rewards the first stones (Lv1 at the frenzy package's first quests, Lv2 / Proto at G rank), the recipes
  showing once the item is known (GU's combination list hides unknown items, S).

## C. Open questions for the maintainer (recommended answer first)
1. Apex IDs: variant 3 of each base (0x317 .. 0x34d), the variant GU's leftover gates test? **Yes.**
2. Names: each Apex shows its base's name (4U does the same) and gets no Hunter's Notes page? **Yes** (2 name entries
   left in the pool otherwise).
3. Package: one "apex" package (8 registry entries, 8 arcs, the 14 Apex quests, the Wystone items), requiring frenzy
   and the maps? **Yes.** Or Apex arcs / quests in the frenzy package (needs a shared package to own registry
   entries: an alloc.py rule change).
4. 11453 (Tidal's 4U m11022): stays in the Tidal package and spawns Apex Tidal when the apex package is installed,
   plain Tidal otherwise? **Yes.** Or move the quest (its ID stays) to the apex package.
5. Arcs: full Apex arcs (~15 MB each, ~120 MB) or a small Apex arc on top of the frenzy arc? **Full arcs.**
6. 1001 (Everwood) and 11018 (Sunken Hollow) wait for their map packages? **Yes** (as 609 / 10837).
7. Apex AI: graft 4U's op 0x91 blocks into GU's scripts, list scripts where GU differs around a block for review?
   **Yes** (not 4U's whole table: it would drop GU's own AI changes).
8. Wystone level = the item held (no save field), two at once = two stones in the pouch? **Yes.**
9. Crafting place in GU: item combination list, Wycoon trades, or Melding Pot? **Combination list** (data only),
   Wycoon if the list cannot grow.
10. Unlock in GU: first Lv1 stones as rewards of early frenzy quests (4U's own reward rows where they exist), Lv2 /
    Proto at G rank, recipes once you own one; no new villager request? **Yes.** The play notes' unlock quests have no
    GU place (no caravan, no requests); tell me if you want a mod quest named after "Forge Ahead".
11. Wystones usable on GU-native quests too (any frenzied / Apex monster), or only in the frenzy / apex packages'
    quests? **Everywhere** (they act only on frenzied / Apex monsters and on damage taken).
12. HUD: a buff icon + greyed bar slot while recharging is enough? **Yes.**

## D. Phase 5 plan
| step | what | size | parallel |
|---|---|---|---|
| 5a | static research: 7 Apex start chains (kind 21 per class), rec+0xb5f0 users in the 8 classes, GU op 0x91 handler, the 4U flag-4 record + GU's hitzone / bounce path, GU damage-taken / raw / element sites, GU item-use dispatch + non-consumed flag, 4U Wystone use / HUD / recipes / unlock writers, the weaken SE and group-120 effects per species | M | yes, with 5b |
| 5b | tools: frenzy_arc.py --lv2 for the 8, Apex AI graft (emc.py), Apex em_data diffs (emdata4u.py), group 120 EFLs, SE 0x1ae | M | yes |
| 5c | core: Apex states 9..24, the Apex bit, Apex start chain rows, weakening, hardness hook, LDN bit, crystals | M | after 5a's GU sites |
| 5d | alias + the 9 gate hooks + Tidal's 0x344 checks, registry entries / package monsters/apex / alloc | M | after 5b |
| 5e | quests: 14 + 11453 switch + the 2 port intruders | M | after 5d |
| 5f | Wystones: items, use action, timers, effects, HUD, crafting rows, rewards | L | after 5a; beside 5c..5e |
| 5g | the one playtest (solo + LDN): one Apex of each GU-gated class (Seregios, Deviljho) and one gate-less (Tigrex), weaken cycle, bounce + Drive, each Wystone, 11037 waves | - | last |

Needs a human: the Lv2 look and the Apex effects (visual), the Apex roar sound, HUD readability; the rest is read from
the log (gogreport.py-style lines for state, weaken counts, Wystone timers, bounces).

## Follow-ups noticed (not part of Phase 5)
- 0xa1fc8 is a generic status-bit test, not an Apex test (masks 1..253): frenzy.c's `statusBit` comment says "rec+0x5e08
  & bit" (correct); frenzy-apex.md "test helper 0xa1fc8 = 4U 0x936418" reads as Apex-only.
- frenzy-apex.md says the Apex weaken threshold uses "0xffeea4 / 0xfff27c" per em; the choice between them is the quest
  predicate 0x6b3970, and rank class 2 uses a flat 115 (0x94c878, C).

## The maintainer's account of 4U's Wystones (2026-11-29; replaces the item-pouch reading above)
- Not pouch items: chosen at the Wyceum (Dundorma) before a quest and linked to the hunter like equipment; not in the
  item pouch or box, cannot be stolen.
- Used like a Whetstone (unsheathe, kneel, one swipe; much shorter than the Whetstone), by every weapon class including
  bows / bowguns. Lasts its duration, then recharges before it can be used again; reusable during the quest.
- Effects only against frenzied / Apex monsters (not Gore / Shagaru / Chaotic Gore), and they knock the frenzy / Apex
  state out faster (Lv2 faster than Lv1; the buffs are the same at both levels):
  | stone | effect | duration | cooldown | unlock |
  | Brace | defense up | 110 s | 90 s | Lv1: caravan 9★ "Forge Ahead"; Lv2: request "In the Name of Science!" |
  | Force | attack x1.20 | 70 s | 110 s | Lv1: "Forge Ahead"; Lv2: "In the Name of Science!" |
  | Element | element x1.20, statuses work on Apex | 80 s | 90 s | Lv1: request "Improve the Wyceum"; Lv2: "In the Name of Science!" |
  | Drive | Mind's Eye (attack x1.16), lets you hit Apex | 65 s | 130 s | Lv1: "Improve the Wyceum"; Lv2: "In the Name of Science!" |
- "Improve the Wyceum" unlocks after the G-rank Guild Quests "Advanced: Tiger Sharq" and "Advanced: Spider Study";
  "In the Name of Science!" after "Advanced: Escaped Convicts" and "Advanced: Lab Partners", and it also unlocks
  carrying two Wystones at once. Two at once stack their buffs but don't knock the frenzy out any faster.

## The maintainer's Wystone decisions for GU (2026-11-29)
- Chosen like Hunter Arts: a Wystone selection beside GU's equipment / Hunter Arts setup, linked to the hunter like gear.
- Used from the item bar: the chosen stone(s) sit at the END of the item bar (not in the pouch, never consumed); using
  one plays the Whetstone motion (shortened), then the entry greys out while recharging.
- Unlocks: all unlocked from the start (every stone, both levels, two slots): no Forge Ahead / request mapping.

## Wystones in the module (2026-11-29; module/wystone.c)
4U facts traced (C unless marked; addresses 4U v1.1):
- Hunter work pw = [player + 0xa29c]: slot types u16 +0x2c0 / +0x2c2, levels +0x2c4 / +0x2c6 (both from one save
  level, 0xb3bc24), active timers f32 +0x2c8 / +0x2cc, recharge +0x2d0 / +0x2d4; pw+0x1f8 bit 0x100000 / 0x200000 =
  slot 0 / 1 active (timer > 0, 0xb22d28). Getters: Brace 0xb485b0, Element 0xb4820c, Force 0xb46f90, Drive / Proto
  0xb485f8.
- Durations (0xb3cbf4 table, frames): Brace 6600, Element 4800, Force 4200, Drive 3900, Proto 4800. Recharge
  (0xb184e8): 5400, 5400, 6600, 7800, 3600. At recharge end SE 431 (0xb18558). The maintainer's seconds match.
- Quest start 0xb3bc00: types 1..4 become fixed item-bar entries {item, 99} at [player+0xe30]+0x2d6 / +0x2da / +0x2de /
  +0x2e2 (Lv1 1237..1240, Lv2 1813..1816 by the level), pouch copies of those 8 items removed. Type 5 gets no entry
  and item 1725 is not removed: Proto Drive is a pouch item that only works when a slot holds type 5 (0xb3cacc
  maps 1725 to type 5); no writer of type 5 traced (G: not offered by the Wyceum).
- Use: action 0xb5acc4 = the Whetstone's motion 525 (the Whetstone action 0xb580dc plays it too), a jump from frame
  96 to 238 (the shortened swipe), at frame 260 0xb3cacc (unless 0x6b4014(mgr, 5)): item -> type, the slot with that
  type, active = the duration (no recharge test there; the item bar refuses a stone with either timer > 0, 0xb3e0d8).
- Effects, hunter damage calc 0xbe9c64 / damage taken 0xbe8dfc, each only when the monster is Apex (0x936418(m, 0x20))
  or frenzied (0x93731c = W+0x53a):
  - Brace: damage taken x0.75 (0xbe9550, attack kind != 29).
  - Force: raw factor s25 = 1.2 (0xbea590 / 0xbea804 / 0xbeaaf0, three hit branches); total = raw x .. x s25 +
    element (0xbeb6a8).
  - Element: element x1.2 (0xbeb1f0); **on an Apex without Element the element is 0** (0xbeb220) and the status
    blocks are skipped (0xbeb52c, 0xbeba2c, 0xbec6d8): "statuses work on Apex" = only with Element.
  - Drive / Proto: no Apex bounce (0xbea0dc, 0xbea51c, 0xbeacd4; ported, frenzy.c); a factor x1.16 (0xbea378, hits
    with attack +0x44 bit 0) and +0.05 to the same factor on another branch (0xbeab14, S: the shot branch).
  - Overcome / weaken bonus 0xb46708: the best active slot: Lv1 0.16, Lv2 0.28, **Proto 0.36**; value = 0.035 x
    damage + MV x k x bonus (0xbec478; MV = 0xbe9c64's r2, k = 0.5 for some attack kinds 0xbec44c, else 1; attack kinds
    25..29 get no bonus).
GU (C unless marked):
- The Whetstone action 0x2d6634 (4U 0xb580dc, W) = common action 90 (the player action switch 0x2cbfcc on
  player+0x250a, its case 0x2cce08; C): motion 0x1487, its own frame-96 -> 238 jump (Speed Sharpening), the item use at
  frame 260 (vt+0x360 with the item at player+0x2520, unless 0x3a5ed0(mgr, 5, 1)), sharpness / Protective Polish
  there too (0x2ad288, skill 89), a weapon-class sound at frame 274, idle 0x2b6e94 at the end. GU starts common actions
  as the item bar does it: the request handler 0x2e9d54 -> vt+0x5b8 = 0x2f80f8 -> 0x2ab670 (C, "3. Why a stone never
  activates"; 0x2b6e94 is "back to neutral", not an action start). A stone's use (module/wystone.c, 2026-11-30): the
  stone is an item of its own (3071..3078), the classifier hook wyb_classify (0x2f80f8's entry) answers kind 1 /
  action 90 while its slot is ready, GU's handler gates the use like a Whetstone's, writes player+0x2520 = the stone
  and starts action 90 with its own network message (+0x2520 travels with it: netPlActionVariableProcedure 0x2092a8,
  S); hooks 0x2d6700 (jump), 0x2d67a8 (activate, no item use), 0x2d68cc (no frame-274 sound) test "+0x2520 is a
  stone".
- How the item bar starts action 90: see "The item bar" below (the request handler 0x2e9d54 and vt+0x5b8, C).
- Damage taken 0x178b00 (4U 0xbe8dfc, W): wystone_brace at 0x1793f8 (both kind paths meet; r4 kind, r9 hunter,
  sp+0x44 the attacker, S).
- Damage dealt (C): the hunter handlers 0x176ad0 (melee) / 0x173a24 (shots): attack record r6 (+56 the motion value,
  +0x3a the kind, +0x40 the status bits, the hunter +0xc / +0x70), monster r9; raw = attack+56 x .. (blade helpers
  0x178030 / 0x178660 / 0x1784d8 fill sp+84 / 88, element 0x17885c sp+76), total raw + element at 0x1774f8 (s16 + s20)
  / 0x173f9c (s18 + s20): Force / Element / Drive and the Apex element rule hook there; statuses = monster vt+0x40c
  (uFestaEnemy 0x9d8b4) per attack+0x40 bit after the damage (hook 0x9d8c0).
- Timers (2026-11-30): no per-frame hook. The activation stores the quest time; active / recharging are computed when
  asked from the quest manager [0x188ad90]: seconds = (full - left) x limit x 60 / full, full = limit x
  (int)[[0x2126764]+56] x 60, limit +0xcc, left +0x1c (the intruder scheduler 0x3a0f64's own formula, C; that the
  clock stands still in the pause menu: S). 4U's timers count 60 units a second (0xb0709c subtracts the frame step;
  the tables / 60 = the maintainer's seconds), so FPS_4U is 60 (it was 30: playtest 2's doubled durations).
- Effect and sounds (2026-11-30, C): the activation ends in 0xb37294(pl, 0), and while a stone is active 4U's player
  update calls 0xb37294(pl, 1) every 60 units (0xb362ac): SE 425 and 0xc088d8 group 1 file 118 of the flat EFL table
  0xef895c = qe008_024 on the hunter, element mask 1 << the argument (0xb372d0: 0 the use, 1 the pulse). SE 431 (2D,
  local hunter) at a recharge end (0xb18560); nothing at the active end (0xb184b8..0xb18524). Ours (stone_fx): SE 425
  and PEL u list-2 record 2900 + element posted on the hunter (efx_on: its attach model vt+0x130) through a loaded
  monster with a frenzy state (frenzy.c frenzy_monster; none loaded: no effect, logged); the records are in the frenzy
  arcs and the Apex arcs built on them (tools/frenzy_arc.py WYSTONE_RECS: qe008_024 converted, follow tail, playing
  once per post). The pulses, SE 425 and SE 431 come from the quest item window's update (bar_frame from wyb_window,
  every HUD frame; S: the window is in every quest, a HUD hidden in a cutscene may pause them). 424 / 426 are no
  longer played (no 4U request found).
- Selection: module/wystone_ui.c's wystone_sel (a level per slot).
Open: the HUD, Drive's attack +0x44 bit 0 condition and +0.05 branch, the overcome
k = 0.5 cases (4U weapon / motion IDs), LDN sync of a remote hunter's stones beyond the marked action.

## Wystone selection UI (the maintainer, 2026-11-29)
Not inside GU's Hunter Arts screen: a new entry in the Item Box menu list (like "Change Style/Arts" / "Manage
Equipment"), e.g. "Manage Wystones", opening a selection of the equipped stone(s). Proto Drive is left out (not
choosable in 4U, C). A level per stone (the maintainer: each slot picks its own Lv1 / Lv2; 4U shared one level).

### The Item Box menu (2026-11-29; module/wystone_ui.c)
GU (C unless marked): uUIItemBox (ctor 0x712584, update vt9 0x713db8, state +0x40) owns a cUIOLeftMenu (object 0, a
cUIOListWindow). Type 0 (+0x98, 0x5c3fac from 0x713b74) is the village box (mode +0x3c = 0); type 1 is the 5-entry box
of mode 1 (entries mapped by 0x16502f4: 0, 1, 2, 3, 8). Type 0 has 9 rows, the GUI elements 3, 4, 5, 6, 9, 10, 11, 13,
31 (0x16328f0), texts Lb_ItemBoxMsg 1, 2, 3, 4, 8, 5, 7, 6, 225 (bytes 0x1632974), written each frame by the loop at
0x5c20b0 (`0x56fc58(menu, element, 1, 1, 22, string)`: slot 22 = Lb_ItemBoxMsg, 0x55bac0 -> 0xb84114 gives the char *,
0x547564 sets it, 0x545630 shows the element). Entries: 9, 8 while Provision Division is locked (0x191688), at
0x714598 (the cursor +0x12c, row = cursor+0xd) and 0x713b74 (menu +0x5c). Confirm (pad [0x188c670]+0x6bfc & 0x2000)
stores the entry at +0x74 (0x714170), cases 0..8 at 0x7141b4; Manage Equipment (case 5, 0x714b20) opens the sub-list:
sub-cursor +0x150, 0x5c4108(menu, subtype 3, 6 rows), state 3, update 0x718084 (+0x58 = 1 input, +0x84 the row; B =
0x4000 closes: 0x714598, state 1). Sub-list rows = the menu's elements 18, 19, 20, 21, 29, 30, texts per subtype 1..5
at 0x5c22d8 (Manage Equipment: 17, 18, 19, 222, 20, 21). The sub-list window (element 15, 0x5c2610) and the cursor frame
(cUIOListWindow 0x5c56e8) sit at the cursor row x the row spacing. The bottom help line: 0x714e34 -> 0x65e5bc(4, 1,
22, string) -> 0x6429a4 (cached by slot / string at help+0x54..0x5a), not for entries past 8.

Ours (2026-11-30): the 7th of ten rows, all on screen ("Wystone rework": "1. Ten rows at once"), only while the
frenzy package is installed (its first arc nativeNX/arc/enemy/em001_15.arc, checked once; the stones' items and use
come with it) and menu_left.gui has GU's layout (else GU's rows as shipped, no entry). Confirm opens a 2-row sub-list (wui_open
0x71416c, MID_EXIT 0x714298; subtype 6, which GU's text switch skips; texts wui_subtext 0x5c25cc; update wui_sub
0x7140fc in state 3 with +0x74 = 9, past GU's cases), one row per slot with its stone's item name. A on a slot opens
the picker in the same window (0x5c4108 with 5 rows, the cursor reset by 0x54edec): No Wystone, Brace, Force,
Element, Drive, each stone row showing its item name at the row's level, left / right (pad 0x80 / 0x20, stick
0x80000 / 0x20000: the cursor's direction table 0x162d0c0, S) Lv1 <-> Lv2; A picks (the other slot's type is refused,
a log line), B back to the slots, B there back to the top list. The bottom help line: the highlighted stone's item
description, our own text on the entry and on "No Wystone": GU's help object = object 4 of 0x55d2b4([0x1899458], 0)
(0x65e5bc, C), its text setter vt+0x64 (0x6429a4's, C), its cache +0x54 (u8) / +0x56 (u16) cleared so GU's next
help text goes through (S). Each change goes straight into sUserInfo +0x3694 / +0x3695 (types) and +0x3696 /
+0x3697 (levels), saved with the character; `wystone_sel(slot, &type, &level)` reads it. Text: the appended items'
itemData names / descriptions (items.c hands wystone_ui.c the loaded itemData GMD); "Manage Wystones", "No Wystone",
both help lines and every Chinese string are ours; the other slot's type is refused with GU's refusal SE 3 (a greyed
entry's, 0x7141a8). The greyed rows follow the entries (wui_grey). Untested in game.

## GU's leftover Apex content (comparison, 2026-11-29)
GU's variant-3 AI cases (Zinogre op 0x92 cases 3 in g0 s12 s13, g8 s0, g1 s18 s19 s20 s31 s57 s74 s80; Najarala g0
s18, g1 s18 s63) are 4U's op 0x46 em switch relabelled (Zinogre 114 -> 3, Najarala 120 -> 3) with every 4U Apex block
(op 0x91) cut to its ELSE body: GU's variant 3 runs exactly as variant 0 (Zinogre) / 1 (Najarala) in every script (C).
The other 6 tables hold no variant-3 case (Tigrex's and Diablos' else bodies are Brute / Bloodbath leftovers: keep the
alias at the parent's variant). No `_03` arcs, no VirusLv1 / Lv2 MRL entries, no Apex PEL 1027 / 1028 (GU's 1030 is its
own cm202_060), no variant-3 registry ID or names in GU (C). The only Apex leftovers with value are the class-code gates
(frenzy_gate_1..9) and the bit-0x20 tests, already used. Unlike G-rank Crimson Fatalis, nothing to reuse: the 4U graft
stays. To watch in the playtest: the slot-130 Apex flags, the slot-119 / 129 floats (Najarala 0.91 / 0.89, Seregios
0.90 / 0.85), Seregios' slot-19 turn constants, Najarala's slot-127 action remap vs our pick hook.

### The item bar (2026-11-29; module/wystone.c "The item bar")
GU (C unless marked): the bar's selection is the local player's u16 +0x3298, an index into the pouch manager's 50
slots {u16 item, s16 count} at mgr+26 (mgr = [0x183a828]; 0..23 the pouch, 32..49 more stacks, 24..31 only while
0x27c7ec(player, 1)). Slot getter 0x19b670(mgr, index, mode): 0 past 49. Step 0x19bfcc(mgr, index, back): forward
0..23, 32..39, 40..49, 24..31 (gated), wrapping to 0 (back table 0x1625bb0), skipping count < 1 and items 0x194250
refuses; callers the player's left / right 0x2f7f38, cUIOCPanelItemSelector vt39 0x650d20 (the neighbour chain),
cUIOFormItemWindow 0x562f60, the pouch add 0x19b7fc and removal 0x19d354 (both leave an index past 49 alone). Drawing:
icon cell record +0x18 and colour +0x19 (0x54e96c, called by the selectors' vt38), the name 0x550744 (record +0x08 x 2
-> itemData text, cached per panel), the count 0x55080c. Use: the request handler 0x2e9d54 (local players, 0x27bcd0),
commands 238 / 255: slot 0x287fec(player, +0x3298, 2) (0x2eb414) or by item 0x28802c (0x2eb9cc), both at 0x2eb9e0;
the item goes to vt+0x5b8 = 0x2f80f8 (items 56 Whetstone / 252 Alchemy Whetstone / 362 Whetfish: kind 1, action 90;
gunners only with skill 89), then +0x2520 = the item and the action. The handler's return value is unused (0x29be2c).
The radial / shortcut menu lists items by their ID (configured sets), not the selection: no stone there (S).
Ours (2026-11-30): the 8 stones are appended items 3071..3078 (Lv1 Brace, Element, Force, Drive, then Lv2), right
after the Pure Frenzy Crystal in the frenzy package's own block (allocations.toml [[shared]] frenzy items [3070, 3078],
frenzy.bin, shared/frenzy/tools/items_frenzy.py; the maintainer's choice: the unreleased Apex items moved to 3079..3081), each from GU's Whetstone record 56 (type,
carry, flags byte +9, category; icon 42) with 4U's rarity (5 / 6) and colour (7 / 6 / 1 / 5), price 0, 4U's names and
descriptions, our Chinese (lang/zh_*.toml itemData.6142..6157). GU's record getter, names and descriptions work
unhooked. Bar slots: the virtual indices 50 / 51 (no pouch slot: never stolen, consumed or saved) hold {stone, 1},
answered at the bar's own readers: wyb_slot 0x287fec (entry; the local player's slot by index, behind which GU calls
0x19b670: the request handler 0x2eb424 and the bar's 0x2d9818 / 0x120fb14; 0x2eb424 itself cannot carry a hook, its
next instruction is a branch), wyb_sel 0x650f04 and wyb_near 0x650fac (selector vt39: the selected entry, then its
neighbours; the L / S selectors' vt39 branch to it), wyb_hud 0x60f34c (HUD), wyb_form 0x563290 and wyb_form_near
0x563350 (form window), each MID_EXIT past its 0x19b670 call (GU reads the slot unchecked: never null). wyb_next 0x19bfcc puts the stones between GU's entries before 40 and
40 (forward: after GU's last entry before 40, then 40's; back from 40's first entry: the stones), by cyclic distance in
GU's order. The display (2026-11-30, after playtest 3; "Playtest 3 research: the item display"): wyb_window 0x562f34
in the quest item window cUIOFormItemWindow's vt19, after its 0x54e96c calls of its 6 entries (r4 the window; the
cUIOCPanelItemSelector hooks wyb_icon / _l / _s are gone: touch panels, never drawn in a quest). A stone entry's icon
and its second sprite `Txt_itemicon_a` (same atlas, hidden by GU for a stone) both take our atlas and the type's cell
and each draws one part of it, as 4U's bar icon 0xb9ed80 splits it (C): active, f = time left / duration: the top 2 +
22 f of the cell's 24 texels in the item colour (record +0x19 through 0x560d3c) mixed with the glow (255, 210, 0) by
alpha 80 + 50 (1 + cos(timer / 20)), the rest below at 55 / 255 of it (4U's black alpha 200 over the icon);
recharging, f = recharge left / recharge: the top 2 + 22 f at 55 / 255, the rest below plain; ready: plain, after
4U's white flash (alpha 20 a unit for 12.5 of 4U's 1/60 s units, then back down to 0 at 25: mixed towards white). A
part = its sprite's Size (cGUIObjTexture vt28 0xa4fbf4), rect (0x56eec8) and PosY (+0x84, +0x54 |= 0x20000 as
0x545cb0; the sprites are centred, ControlPoint 5) cut to it; GU's values of each sprite are saved at its first
stone and given back when its entry shows another item. GU's red cross (entry +0x18 through 0x56e530; 0x54eb44 shows
it for an item not in the pouch) only while recharging (the maintainer's "non-usable state"). bar_frame (the pulses,
SE 425, SE 431) runs from the same hook. The use: wyb_classify (above).
Icons (2026-11-29): 4U's stones use icons 104..107 (C), four shapes (a weapon piece and a swirled stone: Brace a
shield, Element a blade with a ring, Force a cleaver, Drive a blade with a star; the Proto Drive Wystone 1725 = 107),
grey art tinted by the record colour as GU's. 4U draws item icons from core_common.arc cmn_icon_GSM_NOMIP (256 x 512,
a byte = 4 bit grey + 4 bit alpha) at 16 units (0xc118f4: icon % 10 * 16, icon / 10 * 16) or 24 units (0xc117d8:
icon % 10 * 24, 208 + icon / 10 * 24); the 16-unit grid puts 104..107 on the weapon icon row, so the 16-unit stones
are the cells at (96.., 144) next to it (S: same shapes as the 24-unit ones). GU's item atlas is resident_eng.arc
HD_cmn_icon_GSM_NOMIP (rgba8 512 x 1024 = 2x the 256 x 512 units; HD UI v4: 1024 x 2048), rect 0x560918 kind 0 (16
units) / 1 (24 units): ids < 95 on a 10-column grid, 95..106 a position list; GU's 104 / 106 hold its own icons, no
Wystone shape. Ours (no GU icon or file replaced): the record keeps the Whetstone's icon 42, and hook wyb_window
(2026-11-30: 0x562f34, after the quest item window's 0x54e96c calls) points a stone's sprites at our item atlas (core files
nativeNX/mhgu_de/itemicon_sd / _hd.tex, tools/ui_icons.py ITEM_ATLASES, GU's / HD UI's size, 4U's art at its own
spots, 2x / 4x nearest) through icons.c's entry copy (icons_item_own) and sets the rect to 4U's spot of the type; any
other item drawn on that sprite gets its texture back. No atlas for the texture's size: the Whetstone's icon stays.
Untested in game.

## Playtest feedback: Wystone menu, item bar, use (research)
Research only (2026-11-29, nothing changed in code). GU = MHGU 1.4 main. C = read in code / data, S = strong, G =
guess. The maintainer's points: (1) the menu shows 9 of 10 rows, ours should be the 7th of 10 rows all visible; (2) A
cycling a slot is impractical and shows no description; (3) a stone never activates in a quest; (4) the stones sit at
the start of the item bar, not the end; (5) every loading screen got longer on this branch (MHGU Recomp).

### 3. Why a stone never activates (C)
- The log's 12 "use starts" with nothing after: `wystone_use` calls 0x2b6e94(pl, 0, 90, 0, 0), which is only
  `vt+0x68c` = 0x2b6f68 for the hunter classes (vtables 0x1746ff0 / 0x17491bc / 0x1749a88). 0x2b6f68 is GU's "back to
  neutral": r1 = weapon drawn (1) / sheathed (0) picks 0x2ded64 / 0x2de618, whose r2 / r3 are motion frame / blend
  numbers converted to floats (not an action), then it tail-calls 0x2831e0 -> vt+0x2f8(pl, 1, 0 or 24, flags) = the
  sheathed / drawn idle. The Whetstone's own end calls it so: 0x2d69e0 `0x2b6e94(pl, [pl+0x2505], 4, 0, 0)`. So our call
  set the idle, the action never became 90, `wystone_tick` saw action != 90 the next frame and cleared `using`, and
  the next press "started" again. The notes' reading "0x2b6e94(player, 0, action, 0, 0) starts a common action" was
  wrong.
- GU's item-bar use starts actions through the player request handler 0x2e9d54: the slot (0x287fec, 0x2eb414) ->
  vt+0x5b8 = 0x2f80f8(pl, &kind, &action, &flags, .., item) (item use classifier: items 56 / 252 / 362 -> case
  0x2f8a2c: kind 1, action 90, gunners only with skill 89) -> the state checks (+0x2506, the current action +0x250a,
  the input windows 0x2eb1f8..) -> 0x2ea230 `+0x2520 = the item`, +0x2500 |= 16 -> 0x2ea654 vt+0x2f8 = 0x2ab670(pl,
  kind, action, flags) (the real action start, with GU's network action message: 0x283090 inside it, S).
- 0x2f80f8 refuses an item before its switch when 0x28813c(pl, item) (the pouch count) < 1 or vt+0x5bc refuses it,
  and returns `*kind != 255`.
- The hook sites are right (C): the Whetstone action 0x2d6634 runs to 0x2d6a90 (literal pool 0x2d6a94..0x2d6abc):
  step 0 at 0x2d6658 (motion 0x1487), step 1 at 0x2d6700 (`mov r0, r4` = wystone_whet_jump), the frame-260 item use
  0x2d67a8 (`movw r0, #0x2520` just before vt+0x360 = wystone_whet_use), the frame-274 sound 0x2d68cc (`movw r0,
  #0x13c4` = wystone_whet_se), the end 0x2d69b4 / 0x2d69e0. functions.tsv has no entry there because Ghidra never made
  a function of it (reached only through the action switch's case, gap 0x2d5a24..0x2d6e20): the index, not the hooks.
- Fix (recommended): no own action start. Hook 0x2f80f8's entry (runs only when an item is used): a stone's item ID
  -> `*kind = 1, *action = 90`, return 1 if the slot is ready, else 0 (GU's "cannot use" path); skip the pouch-count,
  vt+0x5bc and skill-89 tests (every class uses stones, the maintainer's decision). GU's handler then gates the use
  by state like a Whetstone, writes the stone's ID to +0x2520 and starts action 90 with its own network message. The
  three whet hooks test "+0x2520 is a stone ID" instead of the 0xfe00 mark; `wyb_use`, `plAction` and the
  `using` / item restore in `wystone_tick` go. Minimal alternative (no handler gating, usable mid-attack): call
  0x2831e0(pl, 1, 90, 0) instead of 0x2b6e94 (S).

### 4. Why the stones are at the start of the bar (C for the order, S for what the maintainer saw)
- The local hunter's setup 0x29a498 (S: run at the quest start) sets the selection +0x3298 = 40 (0x29aac8) and fills the fixed quest entries: slots
  40 / 41 / 47 / 49 (0x19cd8c via 0x2f7e5c) and 42..46 (the weapon's items, 0x2f7e8c; item 74 = none); 48 is not
  written (S). The capacities (0x159f710: 50 / 32 / 40 by the mode of 0x3f8634 / 0x3f8678) make 0..31 the pouch and
  gunner pouch, 32..39 extra pouch slots of some modes.
- GU's step order is 0..23, 32..39, 40..49, 24..31, wrapping to 0. Seen from the start index 40 the bar runs 40..49
  (fixed items), 24..31, 0..23 (pouch), 32..39, then 40 again: its visible end is after 39, its start 40.
- `wyb_next` puts the stones at GU's wrap point (after 31, before 0): right after the fixed items and before the
  pouch, i.e. near the start of what the player scrolls through (and, with 40..49 / 24..31 empty, the first thing the
  step reaches).
- Fix: insert the stones between 39 and 40 (forward from GU's last entry before 40 -> stones -> 40; back from 40 ->
  stones). Same hook (0x19bfcc), other insertion point.

### 5. Load times: what each hook costs (S unless marked; counts are estimates, not measured)
On MHGU Recomp a function holding an IPS hook runs in the interpreter / JIT, and every call into it from native code
crosses into that engine; the cost scales with the call count, not with how little our C does (issue #30, 7137c04).
| hook | GU function | callers | runs | town load | per frame |
|---|---|---|---|---|---|
| wyb_rec | 0x192530 (36 B) | 9; its wrapper 0x194228 has 261 call sites (C) | every item record read: box sort, smithy / list builders, the obtained-flag loops over all IDs (22 bound sites, items-append.md), rewards | 10^4..10^6 (one all-items loop = ~3000) | dozens in item menus |
| wyb_slot | 0x19b670 | 37, plus 0x287fec (39) (C) | pouch scans of <= 50 slots | 10^2..10^4 | 10..50 in a quest (bar, HUD) |
| wyb_find | 0x19b6e4 | 8, incl. 0x28813c (pouch count, 21) and 0x28802c (C) | pouch count per item (lists, combine) | 10^2..10^3 | 0 |
| wyb_next | 0x19bfcc | 5 (C): bar left / right, selector vt39, form window, pouch add / removal | bar steps | ~0..10^2 | a few (neighbour chain) |
| wyb_name | 0x550744 | 7 | name changes (cached per panel) | 0 | ~0 |
| wyb_icon | 0x54e96c | 15 | every item icon drawn | 0 | 5..100 in item UIs |
| wui_frame | 0x5c56e8 | 12 | every list window's cursor | 0 | per open menu |
| wui_row / panel / subtext | 0x5c1fa4 (7840 B) | 1 | every left-menu frame | 0 | 1 per open left menu (big function in the JIT) |
| wui_menu_setup / count / open / sub | 0x5c3fac / 0x714598 / 0x713db8 | 9 / 3 / 1 | menu open / item box only | 0 | box only |
| wystone_tick | 0x2a49c0 (4024 B) | 17 | hunter status update | ~0 | 1 per hunter, town too |
| wyb_use | 0x2e9d54 (10192 B) | 1 | the input request handler | ~0 | 1 per frame (local player, town too) |
| whet_* / dmg / brace / status | 0x2d6634 / 0x176ad0 / 0x173a24 / 0x178b00 / 0x9d8b4 | | the action / hits | 0 | quest only |
- The load regression is most likely `wyb_rec` (the universal item record getter), then `wyb_slot` / `wyb_find`; the
  menu and tick hooks cost frames, not loads. Other hooks of this branch that may run at a load (not this
  research's area): `quest_award_star` 0x3b87ec sits in a loop of ~1500 quests per call (when it is called: not
  traced, G). Measure town -> town on the Recomp with MHGU_JIT=0 and MHGU_INTERP_STATS=1 against main.

### Recommended item bar (no hook in GU's generic item code)
1. The 8 stones as appended items (4 types x 2 levels: 4U items 1237..1240 / 1813..1816) with their own records
   through the item append system (TBLA / TXTA, items4u.append_sections): 4U's rarity and colour (7 / 6 / 1 / 5), name
   and description from 4U's itemName / itemExp (3 lines of ~28 characters, no markup: the shape of GU's item
   descriptions, C), our Chinese. GU's record getter, names and descriptions then work unhooked: `wyb_rec` and
   `wyb_name` go. Icon: the record's GU icon (e.g. the Whetstone's 42) unless the bar-only hook below draws 4U's.
2. Bar slots: keep the virtual indices 50 / 51 (never pouch slots: not stolen, consumed or saved) holding {stone ID,
   1}, but answer them at the bar's own call sites instead of in 0x19b670: 0x650f04 (selector vt39 0x650d20),
   0x60f34c (HUD 0x60ebc0), 0x563290 (form window 0x562f60), and 0x287fec's bar callers 0x2d9818 / 0x120fb14 /
   0x2eb414 (C: the readers of +0x3298 and their getter calls; 0x2f7f38 steps through 0x2880fc). `wyb_find` goes (the
   radial menu lists items by ID: no stone there, S).
3. Step: keep the 0x19bfcc hook (bar / pouch code only, cold at loads) with the insertion point of point 4.
4. Grey while active / recharging and 4U's icon: one hook at the selector's own icon call (its vt38 call of
   0x54e96c; site not traced, G) instead of inside 0x54e96c. Hook-free alternative for the grey: 8 more appended
   items (the same stones in colour 10) that the slot answer gives while the stone is not ready.
5. Use: point 3's 0x2f80f8 entry hook.
6. Timers: `wystone_tick` is cheap and not a load cost, but runs in town. Quest-only options: (a) drive the timers
   once per frame from a quest-only site that is already hooked (frenzy.c's `frenzy_frame`, uEnemy update; deduped by
   GU's frame counter; the timers pause while no monster is loaded: no effect matters then, but the recharge SE 431 is
   late; other agent's file); (b) store activation times and compute the remaining time when asked, the SE from the
   bar's update (local only). Recommended: (a), asked below.
Hooks left: 0x2f80f8 entry, 6 bar call sites, 0x19bfcc, one icon call site, the 3 whet sites; gone: wyb_rec,
wyb_slot, wyb_find, wyb_name, wyb_icon (moved), wyb_use, and the tick if (a).

### 1. Ten rows at once, ours 7th (C unless marked)
- The menu's GUI is menu_left.gui (eng\GUI\04_lobby\common\menu_left in village\common_<lang>.arc). Its row objects
  3, 4, 5, 6, 9, 10, 11, 13, 31 are Anm_mesM_00..08 (32 objects; 31 is the last, added for the ninth row: GU grew
  the GUI when it added Provision Division, S), the sub rows 18..21, 29, 30 are Anm_mesS_00..05; 9 separator
  instances Pol_line00..08 at 36 px steps. No tenth row object exists.
- The window background follows the count: 0x5c5500(list, count) -> 0x570468: size = base (+140) + (count - 1) x
  spacing (+144) on element +0x6c, and rows >= count are hidden (0x54533c). The row capacity 9 and the row table come
  from the cUIOLeftMenu init 0x5c1ce0 (0x5c1d48 `mov r1, #9`, table 0x16328f0 by literal 0x5c1f78, into 0x5c4cb4);
  0x5c519c copies the IDs.
- So ten visible rows need a tenth row object. HD UI v4 replaces village\common_eng.arc (C: the maintainer's
  install), so shipping a GUI file conflicts: the loaded copy must be patched (hook at the GUI resource load:
  clone Anm_mesM_08 with its animation / keyframes and a Pol_line09 one spacing lower, derived from the loaded file so
  HD UI's layout works too), in every language (the capacity 10 at 0x5c1d48 applies to every left menu, which then
  needs the object everywhere). Cost: high (MT GUI object insertion; tools/mapui4u2gu.py only edits params).
- With it: row tables 0x16328f0 / 0x1632974 repointed to our 10-entry copies (ours at row 6, after Manage Equipment
  = row 5; GU's rows 6..8 move to 7..9), our label as an appended Lb_ItemBoxMsg string (the GMD append of gear.c, S),
  the entry -> GU case remap in uUIItemBox only (confirm 0x71416c, greyed rows 0x713c68, help 0x714e34, count
  0x714598, Provision Division now row 9). The scroll hooks (wui_row, wui_panel, wui_frame, wui_menu_setup) go.
- Found no cheaper way: the 6 sub rows are all used by Manage Equipment's sub-list, a row can't be shared, and row
  positions come from the GUI's animations, not code (S).

### 2. A real selection list with descriptions
Options (cost):
- (a) Sub-list picker, recommended: A on a slot opens a second sub-list in GU's own style (Anm_mesS rows, max 6):
  No Wystone, Brace, Force, Element, Drive (5 rows; the level by left / right on the row, shown in its name), or the
  9 choices scrolled in 6 rows; the highlighted stone's description in the bottom help bar (0x65e5bc(mode, 1, slot,
  string) -> 0x6429a4; a raw-text set is needed, G). Texts: the appended items' itemData names / descriptions (no
  table of our own). The texts can be set from the box update (state 3, our case) since GU's sub-list text switch
  0x5c22d8 skips our subtype: `wui_subtext` in 0x5c1fa4 goes. Cost: low to medium, hooks in uUIItemBox only.
- (b) GU's item window (i_box.gui list + detail pane: icon, name, rarity, description) fed with the 8 items: the best
  look, but its data source (box slots) must be swapped while ours is open; not traced. Cost: high.
- (c) The Hunter Arts screen (menu_style.gui: slots + list + description): closest in function; many accessors,
  style-dependent slot counts, and the maintainer chose a separate entry. Cost: high.

### Questions for the maintainer (recommended answer first)
1. Stones as 8 appended items (IDs after 3073, never moving; package: the frenzy shared package, with the Pure Frenzy
   Crystal), plus 8 grey copies to avoid an icon hook? Recommended: 8 items, the grey through the bar's icon call.
2. Picker: 5 rows (type) with left / right for the level, or all 9 choices in a scrolling 6-row list?
3. Ten rows need the GUI object insertion (high cost). Go, or keep a scroll until it is done?
4. Timers from a quest-only site (they pause while no monster is loaded), or keep the per-frame hunter hook?
5. Icon: 4U's art through a bar-only hook, or a GU icon in the record (no hook)?

## Wystone rework (2026-11-30): what was built from the playtest research
Built: points 1 (ten rows at once, ours 7th; second round, the maintainer's go), 2 (the picker with levels and the
help line), 3 (the stones as appended items 3071..3078, the use through GU's item use), 4 (the stones between 39 and
40), 5 (no hook left in GU's generic item code, no per-frame timer hook). C = read in code / data, S = strong, G = guess.

### The hooks and what they cost (counts from dump/gu/ghidra/functions.tsv; runs per town load / frame: S)
| hook | GU function (size, callers) | runs | town load | per frame |
|---|---|---|---|---|
| wyb_classify | 0x2f80f8 item-use classifier (2120 B, 16) | an item use (bar, radial, shortcut) | 0 | 0, a use |
| wyb_slot | 0x287fec local slot by index (60 B, 39) | the request handler, the bar's 0x2d9818 / 0x120fb14 | ~0 | a few in a quest |
| wyb_sel | 0x650d20 selector vt39 (1100 B, 3) | the bar's neighbour chain | 0 | 1 per drawn bar |
| wyb_hud | 0x60ebc0 HUD (1996 B, 1) | the HUD's selected item | 0 | <= 1 in a quest |
| wyb_form | 0x562f60 form window (1556 B, 1) | the item form window | 0 | while it is open |
| wyb_next | 0x19bfcc bar step (464 B, 5) | left / right, the neighbour chain | ~0 | a few in a quest |
| wyb_window | 0x562e2c item window vt19 (296 B, 0: vtable) | the quest item window's update | 0 | 1 in a quest |
| wystone_whet_* | the Whetstone action (case of 0x2cbfcc) | action 90 only | 0 | during a use |
| wystone_dmg_m / _s, brace, status | 0x1769f8 / 0x17394c (132 B), 0x178b00 (408 B), 0x9d8b4 (80 B, 94) | hits / damage | 0 | per hit |
| gui_patch | 0xb7f988 rGUI_vt16, the .gui fixup (4720 B, 1) | each .gui load | one per GUI loaded (a name test) | 0 |
| wui_init | 0x5c1ce0 cUIOLeftMenu init | a left menu's creation | 0 | 0 |
| wui_row / wui_subtext | 0x5c1fa4 left-menu draw (7840 B, 1) | rows / sub-list texts | 0 | 1 per open left menu |
| wui_menu_setup / count / entry / restore_* / grey / open / sub | 0x5c3fac, 0x714598, 0x713b74.., 0x713db8 | the box | 0 | box only |
Gone: wyb_rec 0x192530, wyb_slot 0x19b670, wyb_find 0x19b6e4, wyb_name 0x550744, wyb_icon in 0x54e96c and in the
selectors' vt38 (0x650d04 / 0x651478 / 0x651b04, never ran in a quest), wyb_use in
0x2e9d54, wystone_tick in 0x2a49c0, and the scroll hooks wui_panel 0x5c2610 / wui_frame 0x5c5700 (ten rows now).

### 1. Ten rows at once: findings (C unless marked; GU's and HD UI v4's menu_left.gui have the same layout)
- The rGUI file is fixed up in memory by rGUI_vt16 0xb7f988 (vtable 0x1794c9c slot 16; the buffer = rGUI+0x64): the
  header's section offsets at file +0xa4..+0x120 become pointers, the counts sit at +0x18..+0x90 (+0x18 the next free
  instance ID, 0xf1 here). Its entry (push / sub) can carry a hook, once per GUI load; a patched copy goes in through
  the resource's own allocator vt+0x50 (0xb81274, align 16) and the old buffer out through vt+0x54 (0xb812a4), as
  rGUI_vt15 0xb7f77c frees it.
- Records and their index fields (all raw indexes / pool offsets before the fixup): animations +0xa4 (24 B: +4 objects
  u16 / sequences u16, +0xc first animation object, +0x10 name, +0x14 first sequence), sequences +0xa8 (12 B: id, 0,
  name), animation objects +0xac (36 B: id, param count, sibling, child, name, class hash, first param, first
  object-sequence, extra), object-sequences +0xb0 (16 B, one per animation object x sequence: byte 2 = param overrides,
  byte 3 = keyframe tracks, +8 first param, +0xc first track), params +0xb4 (20 B: +4 type, +0xc name, +0x10 value or
  pool offset: 2 floats +0x110, 3 bytes +0x10c, 4 vectors +0x114), tracks +0xb8 (24 B, keys at +0x108), instances
  +0xbc (36 B: id, 0, sibling, child, param count, name, class hash, first param, extra), flows +0xc0.., strings +0x104.
- The rows: instances Anm_mesM_00..08 (indexes 3, 4, 5, 6, 9, 10, 11, 13, 31; 22 params each, the last ones in the
  file: 0x435..0x44a), placed by their own PosY param (0, 36, .., 288), no keyframes. A tenth row = instance 32 cloned
  from 31 (its params appended after the last param: no existing index moves), PosY + 36 in a new float, 31's sibling
  -> 32, the next ID +1. That part is simple.
- The separator lines: Pol_line00..08 are animation objects of the animation 'line' (11 objects, 9 sequences), which
  the instance Anm_line (12) plays; Pol_lineN has one param override in sequences 0..N-1 (hidden there): sequence s =
  s + 1 lines. cUIOListWindow's setCount 0x5c5500 drives element +0x6c (12 here) with 0x570468 -> 0x5460ec ->
  0xa368dc(instance, base + (count - 1) x spacing): the sequence (or frame) for count rows (S). A tenth line = a new
  animation object (inserted after Pol_line08: every later animation object's index, the animations' first-object
  fields and the sibling / child indexes move), its 9 object-sequences, plus a tenth sequence of 'line' (every later
  sequence index moves, and every object of 'line' needs one more object-sequence: the object-sequence indexes of
  every later object move), with the new line hidden in sequences 0..8; the id GU's code would select for 10 rows is
  not known (G: by index in the animation).
- The window background: not located (G: the same count-driven mechanism on another instance; its size for 10 rows may
  be past the end of its animation).
- Code: the row capacity is the descriptor 0x5c4cb4(desc, 9, 0, 1, rows table 0x16328f0, 1, 12, table, 27) in the
  cUIOLeftMenu init 0x5c1ce0 (0x5c1d48), for every left menu; a hook at 0x5c1d7c (mov + bl) could give the village
  menu 10 rows and our tables. Then the entry remap in uUIItemBox (confirm 0x71416c, greyed rows 0x713c68, help
  0x714e34, count 0x714598, Provision Division) as planned.
- Built (2026-11-30, the maintainer's go; the line idea is the coordinator's):
  - gui_patch (rGUI_vt16's entry, once per .gui load: a name test on the last instance first): menu_left with GU's
    layout (32 instances, Anm_mesM_00 / 07 / 08 at 3 / 13 / 31, Anm_line at 12, 22 params each, PosY floats) gets
    instance 32 = a copy of Anm_mesM_08 at PosY + 36 (the 08 - 07 spacing) and instance 33 = a copy of Anm_line at
    PosY + 9 x 36: Anm_line plays 'line' sequence 0 (its SequenceId value 0xf4263 = line01, C), which shows Pol_line00
    alone, so the copy draws the line at the top of row 9; GU toggles Pol_line01..08 of Anm_line itself by code
    (cUIOListWindow setCount 0x5c5500: list+0x80 = local object indexes 3..10 (0x1632914), shown while index <
    count; C), so no tenth sequence or animation object is needed. Params go after the last param and instances
    after the last instance (no existing index moves), the two PosY floats and names at the file's end (pool / string
    offsets are unbounded), sibling links 31 -> 32 and 12 -> 33, the next ID + 2, every section offset past an
    insertion moved; the copy comes from the resource's allocator vt+0x50, the old buffer goes back through vt+0x54.
    Checked offline: the same patch in Python and the module's C (host build) give identical bytes on GU's 7
    languages and HD UI v4's English, and every index of the patched file stays in its table. Another layout: a log
    line, the file untouched, no entry.
  - The window background (C): list+0x6c = the descriptor's r3 = instance 1 Anm_Window_main (window_main.gui),
    setCount writes its +0xa4 (0xa368dc) = base + (count - 1) x 1.8, base its own value at init (0x546124), so it grows
    linearly with ten rows (S: window_main.gui has no keyframed geometry, 2 bool tracks only).
  - wui_init (0x5c1d7c): a menu whose GUI has 34 instances gets 10 rows (rows table + instance 32) and a 9-entry line
    table; wui_menu_setup puts list+0x60 back to GU's 8 lines, adds our entry to the village menu and shows instance
    33 with ten village rows only.
  - uUIItemBox: +0x70 keeps the ENTRY (wui_entry 0x714040: rows 0..5 -> 0..5, row 6 -> 9 = ours, rows 7..9 -> GU's
    6..8; wui_restore_a 0x713be8 / _b 0x7145dc map it back to the cursor row), so GU's confirm (0x714154), its refusal
    of greyed entries 4..7 (0x7141a8, SE 3) and its help line (0x714e34) see GU's entries; wui_grey (0x713cac) moves
    GU's greyed-row bytes menu+0xa4.. one row down from row 6 (ours enabled); wui_row writes our label on row 6, GU's
    labels one row lower and draws row 9's text and colour itself (the loop 0x5c20b0 stops at a fixed 9 rows,
    0x5c212c). With Provision Division locked: 9 entries, rows 0..8.
  - The refusal SE for the other slot's type: 3, GU's own for a greyed Item Box entry (0x7141a8 -> 0x714060, C).
- Open (S / G): that the menu's open animation leaves instance 33's visibility as wui_menu_setup set it; that
  cGUI+0x298 is the instance count (icons.c reads it so).

### Playtest checklist (Wystones; read the log, then ask only about visuals; Xbox letters on Ryujinx's / the
Recomp's positional map: confirm = B, back = A)
1. Village, Item Box: ten rows on screen, "Manage Wystones" the 7th (after Manage Equipment), separator lines under
   every row, the window tall enough (visual: ask); Equipment Set, Change Style/Arts and Provision Division one row
   lower, each opening its own screen; a greyed entry still greyed on its new row. Help line on ours: "Choose the
   Wystones you take on quests." Log (once per menu_left load): `wystone ui: menu_left patched: 32 -> 34 instances,
   1099 -> 1143 params, row 32 at y 324, line 33 at y 324, 29808 -> 30800 bytes` and `wystone ui: frenzy package
   installed ...`. The tenth row shows its label and row 0 its own (playtest 2: row 9's label went onto row 0).
2. B on it: two slot rows with item names ("Wystone Lv1: Brace" ..) or "No Wystone"; the help line shows the slot's
   description. Log: `wystone ui: open (slots t0 / t1)`.
3. B on a slot: five rows No Wystone, Brace, Force, Element, Drive; left / right on a stone row switches Lv1 / Lv2 in
   its name; the help line follows the cursor with the stone's description. B picks (log `wystone ui: slot k = type t
   level l`), picking the other slot's type plays GU's refusal sound and does nothing (log `... is the other slot's`), A returns to the slots, A
   again to the top list. Down from Element reaches Drive (playtest 2: it did not); each up / down press in the picker
   logs `wystone ui: picker row r: cursor rows 5, total 5, page 0 of 1, count 5` (if Drive is still out of reach,
   these lines say where).
4. Quest: the stones sit after the last pouch item, before the quest's fixed items (where the bar starts), with 4U's
   icons (not the Whetstone's) in the selected box and in the scroll list while cycling, no red cross while ready; the
   items next to them keep their own icons, sizes and marks. Log `wystone: hunter X: stones t0 Lvl0 / t1 Lvl1` and,
   the first time each stone is on screen, `wystone: item window entry k: stone t ready, 100% left` (k 0 = the
   selected box, 1..5 the scroll list).
5. Use a stone (every weapon class, also bow / bowguns) against a frenzied / Apex monster: the short Whetstone swipe,
   no Whetstone consumed, 4U's Wystone effect on the hunter and SE 425 (no other new sound). Log `wystone: hunter X
   stone t Lvl (slot k) active N s at T s` with N = 110 / 80 / 70 / 65 (Brace / Element / Force / Drive) and
   `mhgu-de: efx post id 2900 on a unit -> <not 0>`; without such a monster `wystone: no monster with a frenzy state
   loaded: no effect`. While active (log `wystone: item window entry k: stone t active, N% left` once the stone is on
   screen): the icon's top part glows yellow, pulsing about every 2 s, its bottom part dimmed; the dim part grows
   upwards as the time runs out; no red cross; every second SE 425 and the effect again (`se4u: SE 425 at unit`,
   `efx post id 2901` up to the efx log's cap); a second press does nothing. Ask: the glow / dimming and the effect's
   look.
6. After the active time the recharge (Brace 90 s, Element 90, Force 110, Drive 130; log `... stone t recharging, N%
   left`): the icon dimmed with the red cross, coming back from the bottom up; at the end SE 431, log `wystone: stone t
   (slot k) ready` and `... stone t ready, 100% left`, a short white flash on the icon, then plain, no cross. Scroll
   another item onto the stone's place: it shows whole, in its own colour.
7. Against a frenzied / Apex monster: `wystone: hit kind ..: raw x120% ..` (Force), `Brace: damage
   taken ..`, the overcome counter as before.
8. Without the frenzy package installed: GU's 9 rows, no entry (log `... missing: the Item Box entry hidden`, no
   `menu_left patched`). With another UI mod's menu layout: `menu_left has another layout ...`, GU's rows.
9. LDN (two instances): the other hunter's stone use plays the short swipe and 4U's effect on that hunter on this
   machine and logs its activation with its hunter address; nothing is consumed on either side.

## Playtest 2 research (2026-11-30, build c1f0485; no code changed; C / S / G as above)
1. The tenth row's text (C): wui_row (module/wystone_ui.c) takes the tenth row's element from `hi[0]` = r6, GU's fixed
   9-entry row table 0x16328f0 (GOT 0x5c20a4), not ours: entry [9] reads the next table 0x1632914, whose first word is
   3 = row 0's instance. So label 225 and row 9's colour land on row 0 every frame and instance 32 never gets a text
   (S: row 0 showed row 9's label and lit up with row 9's cursor). Fix: the element wui_init stores in s_rows[9]
   (s_gui_n - 2). Note: `grey[9]` (wui_row) and `g[9]` (wui_grey) are menu+0xad, also the sub-list's first row flag
   (0x5c4160 writes +0xad..+0xb2): harmless while row 9 exists only with Provision Division unlocked (S).
2. The picker's fifth row (not settled): GU's cursor has no 4-row clamp (setup 0x54edec: +0xe = +0x14 = n, +0x12 = 1;
   move 0x54ee98 wraps at vt+0x2c = 0x54f2e8 -> 0x557d58, +0x14 % +0xe else +0xe = 5; GU opens its own 5-row sub-list
   the same way at 0x7144bc; C). No code in 0x712000..0x72c000 writes the sub-cursor box+0x15d..0x164; the log has no
   `slot k = type 4` and no refusal line. Diagnostic: wui_sub logs the cursor fields after cursor_move on each change.
3. Item bar (C unless marked):
   - The quest bar is cUIOCPanelItemSelectorL / S with their own copies of the vt38 icon loop (L 0x651434, vtable
     0x17798cc; S 0x651ac0, vtable 0x1779988); wyb_icon hooks only the base copy 0x650d04, so the stone icon, its
     grey, SE 425 and SE 431 never run (log: no `(set 2)`, no 425 / 431). Their vt39 tail-call the base (0x651494 /
     0x651b20), which is why wyb_sel works. Fix: the same body at 0x651478 (L) / 0x651b04 (S) (`ldr r0, [r4, #0x9c]`
     after `bl 0x54e96c`, r4 = panel, r6 = entry offset).
   - A stone beside the selected one: the neighbour loop 0x650fac calls 0x19b670 with index 50 / 51, gets 0 and reads
     `ldrh r1, [r0]` at address 0 (Recomp returned item 0 = hidden; a null read elsewhere, S); the form window has the
     same at 0x563350. Fix: bar_call rows at 0x650fac (exit 0x650fb0) and 0x563350 (exit 0x563354).
   - The red cross: 0x54e96c shows sprite ent+0x18 in a quest when ent[0x1c] and (vt+0x5bc refuses or the pouch count
     0x19c21c(mgr, item) is 0), always 0 for a stone. Fix: wyb_icon sets it itself through 0x56e530(panel, ent+8,
     ent+0x18, show) (GU's own test 0x54eb44: ent+0x18 != [0x163e3d4]).
   - 4U's Wystone HUD (0xb8f58c) is a widget of three objects per slot: the stone icon while active (cell 66 + type -
     1), another object while recharging (no UV set), a fading flash when ready again (alpha from its +436 timer). It
     reads no timer ratio (C). The progress is on 4U's bar icon itself, 0xb9ed80 (found while building: see "The item
     bar").
4. Use effect (C): the activation ends in `b 0xb37294(pl, 0)`: effect 0xc088d8 group 1, file 118 of the table
   0xef895c = effect\efl\qe\qe008\qe008_024 on the hunter, element mask 1 << the argument (0xb372d0), + SE 425; the
   player update repeats it as 0xb37294(pl, 1) every 60 units while active (0xb362ac). Ours posted none.
5. Sounds: 4U plays SE 425 with the effect at the activation and every 60 units (1 s) while active, SE 431 (2D) when a
   stone is ready again, nothing at active -> recharge (0xb184b8..0xb18524) (C). All are in our bank (se4u.c). Ours
   play 426 / 424 at a use (no 4U request found for either, G) and AURA_SEC 2.0 (should be 1 s).
6. Durations x 2 (C): FPS_4U 30 in wystone.c; 4U's timers subtract the frame delta (0xb0709c, [obj+20]) at 60 units per
   second (the nine table values / 60 are the maintainer's seconds; frenzy.c already uses 60). The active and
   recharge times both halve. The quest clock itself is right: GU's 0x3a0f64 computes elapsed minutes the same way.
Built (2026-11-30): 1 (s_gui_n - 2), 2 (the diagnostic), 3 (the L / S icon hooks, the neighbour rows, the cross and the
state colours), 4 (records 2900 / 2901 through frenzy_monster; tools/frenzy_arc.py WYSTONE_RECS), 5 (425 at the use
and every second, 431, no 424 / 426), 6 (FPS_4U 60). See "Wystones in the module" and "The item bar".

## Playtest 3 research: the item display (2026-11-30; no code changed)
- What draws it (C): cUIOFormItemWindow (GUI/01_quest/hud/hud1_item.gui): its vt19 0x562e2c calls 0x562f60 every frame
  (the selected item via 0x19b670 at 0x563290 = wyb_form, neighbours by 0x19bfcc then 0x19b670 at 0x563350 =
  wyb_form_near; order: 1 forward of 0, 2 back of 0, 3 forward of 1, 4 back of 2, 5 forward of 3), then
  0x54e96c(entry, window, player) for its 6 cItemIconForHud entries at window+0x84 + 0x20 k (k 0 = the selected box,
  1..5 the scroll list; calls 0x562ee0..0x562f30). Entry +4 item, +8 instance, +0xc rect kind, +0x10 icon object,
  +0x14 a second object (`Txt_itemicon_a`, same atlas), +0x18 the cross (`_b`, rect (240, 848)-(288, 896), vertex
  colour (255, 10, 0)), +0x1c cross enable; objects (6, 7, 8), (15, 16, 17), (21, 22, 23), (27, 28, 29), (33, 34, 35),
  (39, 40, 41) from vt18 0x562c48 (table 0x162f1c8), = the .gui's item_wind animation objects. None of them has
  sequence overrides or key tracks: values we write stay. 0x54e96c shows `_a` only for items with record +0x14 or the
  skill items, so a stone's `_a` is hidden every frame. The cross (0x54eb44): 0x3f8634(mgr) == 1, +0x1c set, and vt+0x5bc
  refuses or the pouch count 0x19c21c is 0, always 0 for a stone. The cUIOCPanelItemSelector family (our wyb_icon /
  _l / _s) are the 3DS-era touch panels: never drawn in a quest (playtest 3).
- 4U's overlay (0xb9ed80, C unless marked): a vertical split of icon-shaped tints (both overlays draw the item cell, UV
  from 0xc0de18): active, f = time left / duration (0xb45014): the glow (255, 210, 0), alpha 80 + 50 (1 + cos(timer /
  20)) over the top 2 + 22 f of the cell's 24 texels, the black (alpha 200) over the rest (the bottom, growing upward);
  recharging, f = recharge left (0xb480cc): black over the top 2 + 22 f (the icon comes back from the bottom), the
  cannot-use object shown; ready: a white flash, alpha (25 - t) 20, then plain. Top / bottom from the UV (C), the
  screen anchor matching it (S).
- Plan: a hook after the six draws in vt19 (0x562f34 `ldr r0, [r4, #0x4c]`: r4 the window, r5 the player): the stone
  entries drawn as two parts, the icon object (one part) and `_a` re-textured to the same cell (the other), each with
  its own size / rect / position / colour (cGUIObjTexture vt28 0xa4fbf4 size, ui_rect 0x56eec8, PosY +0x84 with +0x54
  |= 0x20000 as 0x545cb0, ui_colour 0x56e6fc), the cross only while recharging, GU's values restored when the entry
  shows another item; bar_frame (the 1 s pulse SE 425 + PEL 2901, SE 431 at ready) driven from there. The dead
  wyb_icon / _l / _s hooks go.
- Built (2026-11-30, the maintainer's "Apply all"): as planned (module/wystone.c wyb_window; "The item bar" above),
  with 4U's ready flash (white, alpha 20 a unit up to 12.5 units, back down to 0 at 25). Log: per local slot, the
  first time and at each state change seen in the window, `wystone: item window entry k: stone t <state>, N% left`.
  Untested in game.

## Playtest 4 (2026-11-30, build cd88934)
- The maintainer: "All good, the only thing that looks weird is the icon redrawn that updates its position every
  frame and therefore causes some flicker". The item window display, states, pulse, sounds and use effect work
  (log: `wystone: item window entry ...`, SE 425 and PEL 2901 every second while active).
- Cause (C for the code, S for the flicker's mechanism): part() moved each part's centre every frame as the cut
  moved (PosY + GU's move flag), on top of the size change. Fix: each part anchored at the whole icon's top / bottom
  edge through GU's ControlPoint setter 0xa4a9f4 (the vertex build 0xa4e7b4 reads +0xa0 bits 0..3), so only its size
  and texture rect follow the timer; GU's ControlPoint (5, centred) restored with the rest when the entry shows
  another item. Checklist: notes/frenzy-apex.md "Playtest 5 checklist" item 3.
