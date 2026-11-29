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
  with 0x2b6e94(player, 0, action, 0, 0) (vt+0x68c; S). A stone's use (module/wystone.c): player+0x2520 = 0xfe00 |
  slot << 4 | type << 1 | level - 1 (GU's action variable message carries +0x2520: netPlActionVariableProcedure
  0x2092a8, S), action 90; hooks 0x2d6700 (jump), 0x2d67a8 (activate, no item use), 0x2d68cc (no frame-274 sound).
- How the item bar starts action 90: see "The item bar" below (the request handler 0x2e9d54 and vt+0x5b8, C).
- Damage taken 0x178b00 (4U 0xbe8dfc, W): wystone_brace at 0x1793f8 (both kind paths meet; r4 kind, r9 hunter,
  sp+0x44 the attacker, S).
- Damage dealt (C): the hunter handlers 0x176ad0 (melee) / 0x173a24 (shots): attack record r6 (+56 the motion value,
  +0x3a the kind, +0x40 the status bits, the hunter +0xc / +0x70), monster r9; raw = attack+56 x .. (blade helpers
  0x178030 / 0x178660 / 0x1784d8 fill sp+84 / 88, element 0x17885c sp+76), total raw + element at 0x1774f8 (s16 + s20)
  / 0x173f9c (s18 + s20): Force / Element / Drive and the Apex element rule hook there; statuses = monster vt+0x40c
  (uFestaEnemy 0x9d8b4) per attack+0x40 bit after the damage (hook 0x9d8c0).
- Timers: wystone_tick at 0x2a49e8 (0x2a49c0 = GU's hunter status update with the virus tick, r4 = player).
- Selection: module/wystone_ui.c's wystone_sel (a level per slot).
Open: the HUD, SE 431, Drive's attack +0x44 bit 0 condition and +0.05 branch, the overcome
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

Ours: a tenth entry (index = GU's count) in the village box. The 9 rows scroll by one while the cursor is on it (hooks:
wui_count 0x7145d4 and wui_menu_setup 0x5c3fac the counts, wui_row 0x5c20f8 our text / GU's shifted strings / the
highlight r9, wui_panel 0x5c2610 and wui_frame 0x5c5700 the row minus the scroll). Confirm opens a 2-row sub-list
(wui_open 0x71416c, MID_EXIT 0x714298; subtype 6, which GU's text switch skips; texts wui_subtext 0x5c25cc; update
wui_sub 0x7140fc in state 3 with +0x74 = 9, past GU's cases): A cycles the slot (no stone, Brace Lv1 / Lv2, Force,
Element, Drive; the other slot's type skipped), B goes back. Each change goes straight into sUserInfo +0x3694 /
+0x3695 (types) and +0x3696 / +0x3697 (levels), saved with the character; `wystone_sel(slot, &type, &level)` reads it.
Text: 4U's item names and plurals (C, 4U text); "Manage Wystones" / "No Wystone" and every Chinese string are ours.
Open: the help line on our entry (GU leaves the previous entry's help: a text setter for help+0x64 bypassing the
0x55bac0 lookup, G), the greyed rows (+0xa4.., by row, not by entry: with the scroll the greying of 0x713c68 moves one
entry down), left / right to change a slot (pad masks not traced). Untested in game.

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
Ours: virtual indices 50 / 51 (no pouch slot: never stolen, consumed or saved). wyb_slot 0x19b670 / wyb_find 0x19b6e4
give a static slot {mark, 1} (the use mark of wystone.c, so record, name and use know the stone); wyb_next 0x19bfcc
puts the stones after GU's last entry (where its step wraps); wyb_rec 0x192530 (the record getter behind 0x194228)
gives a mark a copy of the Whetstone's record (icon 42, count shown as GU shows the Whetstone's) in 4U's colour of the
stone (4U item table: Brace 7, Element 6, Force 1, Drive 5), grey (10, S) while the slot is active or recharging;
wyb_name 0x550744 4U's item name (wystone_ui.c); wyb_use 0x2eb9e0: our slot -> wystone_use, the handler returns at
0x2ecee0 when started; a stone not ready reads as no slot (GU's next command, no sound).
Icons (2026-11-29): 4U's stones use icons 104..107 (C), four shapes (a weapon piece and a swirled stone: Brace a
shield, Element a blade with a ring, Force a cleaver, Drive a blade with a star; the Proto Drive Wystone 1725 = 107),
grey art tinted by the record colour as GU's. 4U draws item icons from core_common.arc cmn_icon_GSM_NOMIP (256 x 512,
a byte = 4 bit grey + 4 bit alpha) at 16 units (0xc118f4: icon % 10 * 16, icon / 10 * 16) or 24 units (0xc117d8:
icon % 10 * 24, 208 + icon / 10 * 24); the 16-unit grid puts 104..107 on the weapon icon row, so the 16-unit stones
are the cells at (96.., 144) next to it (S: same shapes as the 24-unit ones). GU's item atlas is resident_eng.arc
HD_cmn_icon_GSM_NOMIP (rgba8 512 x 1024 = 2x the 256 x 512 units; HD UI v4: 1024 x 2048), rect 0x560918 kind 0 (16
units) / 1 (24 units): ids < 95 on a 10-column grid, 95..106 a position list; GU's 104 / 106 hold its own icons, no
Wystone shape. Ours (no GU icon or file replaced): the record keeps the Whetstone's icon 42, and hook wyb_icon
(0x54ea34, 0x54e96c before its rect call) points a stone's sprite at our item atlas (core files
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
