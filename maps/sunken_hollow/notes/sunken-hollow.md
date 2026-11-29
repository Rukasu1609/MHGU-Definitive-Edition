# Sunken Hollow (4U stage 2, m02) as a GU stage alias, with 4U m10835 "Hunt-a-thon: Khezu"

Now (2026-11-11, package 0.4.0): a map package, maps/sunken_hollow, on core 3.0.0 with its three Harvest Tours:
section 22. Sections 1-21 are the history of the 1.x test builds (a [[stage]] entry with up to 48 quests in the core);
their paths (stages/sunken_hollow, tools/build_sunken_hollow*.py) are now maps/sunken_hollow/tools/.

Built 2026-11-01, not played yet. C = read in code / data, S = strong, G = guess. Tools: tools/build_sunken_hollow.py
(stage arcs, map_com, streams, monster routes), tools/build_sunken_hollow_ui.py (maps),
tools/build_sunken_hollow_quest.py (quest); build.sh steps `stage`, `stageui`, `quest`. Report:
dump/converted/sunken_hollow/sunken_hollow_report.json. Route = Heaven's Mount's
(monsters/stygian_zinogre/notes/heavens-mount.md; its builders' generic helpers are imported, its lighting / filter
rules apply unchanged).

## 1. A stage package (new in the core)
The first port without a monster of its own: its quest has GU monsters only (Khezu 0x03). The core
took stage aliases from a ported monster's entry, so it gained `[[stage]]` entries (allocations.toml, checked by
tools/alloc.py check_stages; generated into out/port_monsters.c by module/build.py stages_c):
- port.h `struct port_stage` (quests, alias, hold mask, map records for up to 13 areas, whole-map k, routes),
  `port_stage_installed` (its stage arc m<folder>d/m<folder>d.arc present), `port_stage_quest_owner`,
  `port_stage_running`.
- module/stage_alias.c: every hook reads one alias view (`alias_now`: the running quest's monster, else its stage
  package). Monster aliases behave as before (4 map records); a stage package's map records cover every area.
- module/quest.c: appended quest blocks follow `port_append_order` (alloc.append_order: each [[stage]] after its
  `append_after` monster), so no later entry moves a quest's list index (11134 = index 1527); quest_unlocked answers 1
  for an installed stage's quests.
- module/port.c `route_c` in the file_id hook (IDs below the port range): while a stage package's quest runs, a GU
  monster's area file (registry manifest fields 40 area_link, 43 area_select, 44 area_patrol, package.toml [routes])
  resolves to the alias's copy in its map_com arc (path alloc.route_path, hash crc32 ^ ~0 as GU's file-ID table, C);
  not loaded -> GU's own file (logged).
- tools/paths.py: a [[stage]] package lives in stages/<name> (romfs / gen as a monster package's). module/build.py
  install copies its romfs too. Not done: tools/release.py (stage zips), installer, CONTRIBUTING / ARCHITECTURE text.

## 2. Host: GU stage 13 (Primal Forest) -> folder m31
- 4U m02 has 11 areas (0xe087b4[2] = 11, C). GU 11-area stages: 6, 7, 11, 12, 13, 23 (0x162bbe8, C).
- History: built on 13, moved to 7 (Khezu has map-7 area data), back to 13 (user 2026-11-01): on stage 7 the hunters
  needed Hot Drinks in areas 3 / 7 / 9 = the Marshlands' cold areas (user: GU's Marshlands is cold there). 4U's
  Sunken Hollow is not cold (S: no Hot Drink in any of its 61 quests' supply boxes; Frozen Seaway 48 of 49). Where GU
  keeps the cold areas was not found: not in any file the alias keeps (filters, StageDataSet, SIS, collision, pec,
  shells, quest data: checked), no static stage x area table or immediate mask in main (searched) -> code by stage
  number (S). The Primal Forest has no hot / cold areas (user), so the alias inherits none.
- Gimmick flags u16[13] = 0x1911 (C): 0x400 / 0x800 / 0x1000 make 0x4913e4 load models 0xd409 / 0xd414 / 0xd415 by
  file ID for a shell, each null-checked (C); not traced (G). No night variant. GU ships no m13a01d-a-w00-shell (C).
- Whole map: dims[13] = 60000 -> wholemap_k 1.0. Ours is BC3 (tools/tex.py's BC1 has no punch-through alpha).

## 2b. Monster routes on the alias (package.toml [routes] / [behaviour], build_sunken_hollow.py route_file)
- GU monster area files per map (C, decoded on em003 / em009 / em021 / em032 / em070): area_select rows of three
  kinds, Status 0 = next areas, Status 2 = arrived from BackArea (next areas without it), Status 4 = weakened (rows
  only in some areas); area_link = hop tables; area_eat = per-map hunger thresholds (no areas); map_info = 86-B block
  per map: u16 word 0 = the areas the monster uses, word 1 = eat, word 2 = sleep, word 3 = prey areas, then a u16
  triple per AREA NUMBER (stay timers; CORRECTED 2026-11-03, section 17, C).
- Rebuilt for the 4U graph: Status 0 / 2 rows from the graph, Status 4 = first step toward the sleep area; map_info
  words 0 / 1 / 2 / 3 = all areas / eat / sleep / 0, a triple in every area (section 17; package.toml [behaviour]:
  sleep 9, eat 7; G, 4U keeps no per-monster area data, S). A monster without host-map records (Khezu: maps
  3 / 7 / 14 only) gets them cloned from its first map.
- route_c serves five fields (manifest 40 area_link, 41 area_eat, 42 map_info, 43 area_select, 44 area_patrol).
- Open: GU's point_pos vocabulary (flags 0x8001 / 0x400a / 0x4000 / 0x8000 / 0x1000 / 0x80 / 0x40 / 0x20 / 0x14 /
  0x10 per area) likely holds eat / sleep / roar positions; the alias writes only entry / exit points + one 0x34
  point (Heaven's Mount rule). Decode before the monsters can sleep / eat at a spot.

## 3. 4U stage-2 code (C unless marked)
- Stage init case 2 -> class 0x656040 / 0x655ff4. Its whole map: 0x655f98 calls 0x6c2ac8(obj, W 60000, records 0xded894,
  11) (literals 0x655fe0); KowareObj schedulers 0x6c2d4c(2, area 3, k 1..4); state table A = (3, 1..4, bits 0..3).
- Area 6 hunter gimmick: 0x6c80b4 (stage-2 branch 0x6c81b0, end of every area load) sets model groups / collision
  parts 40..45 of area 6 from the stage word +0x1c (0 at stage init, 0x6c5a80): parts 40 / 42 / 44 on, 41 / 43 / 45
  off. The word changes only through 0x6c722c from a hunter action (0x79ff1c.., ids 1..4). The model has groups 40 /
  42 / 44 only; collision parts 41 / 43 / 45 are dropped (HIDDEN_PARTS). DEVIATION: the hunter action (S: kicking down
  vines / a shortcut) has no GU counterpart, area 6 stays in its start state.
- No climb-type (1.0) exits in m02 (C), no weather filter -f01, no hidden mesh groups.

## 4. What was converted
| file | content |
|---|---|
| a00..a10 (GU m07 aNN) | main model <- 4U m02aNNd; sets: every 4U set scheduler (-a0N, -sky, a05 -nolight) in GU slots -a00..; -f: GU structure minus props, 4U lights / fog (Heaven's Mount rules); area SE = 4U |
| m31d.arc (GU m07d) | 4U m02a03d-k01..k04 (mId 1..4) -> m07a03d-k01..k04; STQR = 4U str_m02 (sequence = area, 6 -> a05d, 9 -> a08d; GU's stream-less 0x14 / 0x15 kept; 0x32 GU's) |
| map_com m31 (GU m07) | collision 4U (area 6 minus parts 41 / 43 / 45); SIS verbatim; item pops 4U m02d; PEL m07_000 / _100 emptied; whole-map offsets 4U; kod 4U (vital 100, G); relation of the 5 GU areas (2, 3, 4, 7, 9) from the 4U floors; point_pos 1..10 from the 4U SIS; way_point / area_patrol empty; GU cameras removed; route files of em003_00 (Khezu) |
| maps (5 languages) | every area at 2x with its 4U record (stage packages hold all 11); labels from the SIS exits (area 10 = glyphs '1' + '0'); whole map 4U m02d_ID, k 1.0, highlights area01..10 = 4U ui252 panes |

- Monster graph (SIS exits made two-way; area_select takes 4 next areas, the hunters' exits first: area 8 loses the
  added way back to 2): 1 [2 4 7 10], 2 [1 3 8 4], 3 [2 8], 4 [1 2 5 6], 5 [4 8], 6 [4 7 8], 7 [1 4 6], 8 [3 5 6 9],
  9 [8], 10 [1]. G: every area is open to both monsters (4U keeps no per-monster area data, S); area_select Status 0
  rows only (GU's Status 2 / 4 rows, e.g. the weakened move to a sleep area, have no 4U source: DEVIATION).

## 5. The quest (11134 = 4U m10835, Hub G1)
- The first choice (4U m00408 The Smell of Fear, caravan ★4: Congalala + Gendrome, as village ★4 430) was dropped by
  the user (2026-11-01): no Low Rank Congalala. ID 430 never shipped (removed from allocations.toml).
- Template q11127 (GU Hub G1 "hunt 2 Kecha Wacha"), stage 7, 50 min, 4U money 1700 / 16800 / 5600 (academy 8 % / 10 %
  as GU's G rule).
- 4U hunt-a-thon: one Khezu spawn record with count 99 (C; 1 in ordinary quests), objective record = deliver 1 Paw
  Pass Ticket, text "Hunt 2 Khezu before time expires or deliver a Paw P.Tkt". GU: hunt 2 Khezu on the template's two
  records. DEVIATION: the ticket alternative is left out (GU does have an item of that name: a GU "A or B" objective
  is not traced); the template's spawn rules, not an endless stream.
- Stat rows (G1 rule, stat_rows): 4U Khezu rows over the 4U G1 single hunt m10814: HP 0.526, attack 1.048 x GU q11107's
  record -> 30 / 84 / 84, size 100 %. GU has no G1 Khezu quest (its G Khezu quests are G2+, C).
- Subquest deliver 1 Large Wyvern Tear (GU type 5). Spawn area 7 (4U). Small monsters = 4U's lists (27 records), GU IDs
  by English name (S).
- Supply: m10835 is the only 4U quest read with a kind-2 supply table (24 slots, kind 1 empty, same address): taken as
  GU's first delivery group (G, supp_kind2). Torch / Flaming S left out; reward row B's Speed Nectar: Ice / Ice+ left
  out (no GU item, their chance goes to the row's most likely item).
- Board name: 4U's "S. Hollow" (mapName[2], 5 languages; first test showed GU's "Marshlands"). A stage package now has
  a data file too (gen/sunken_hollow.bin, data slot PORT_N + s in module/port.c; header em_id 0): its TXTA appends the
  questMessage string after every monster's (allocations.toml [[stage]] stage_name = true, index 121 =
  120 + alloc.stage_name_offset), module/stage_alias.c stage_name_swap answers for stage quests too. The file ships
  with the core's data files (module/build.py install).

## 6. Test: what to look for
- Log: `mh4uport: stage sunken_hollow installed`, `quest_group: .. + 19 appended`, `port: sunken_hollow stage path kind
  54/56/58/49/55 area N -> m31`, `area map record area N`, `whole map record -> k 1000/1000`, `stage: quest-start
  command 0 held for area-3 KowareObj` x4, Khezu's area changes (no route override yet, section 2).
- Visual: the quest on the Hub G1 board; every area = 4U Sunken Hollow geometry / sky / lighting; area 3's rocks
  standing; maps with labels; the second Khezu after / next to the first; Khezu changing areas along 4U exits.

## 7. Test 2026-11-01 (user, first run)
- OK: the quest runs, area changes work.
- Fixed after it: whole map's black surround (BC3), board name "Marshlands" -> "S. Hollow".
- Open: "animations / lighting missing?" — the 4U m02 arcs carry no effect schedulers (-col / -e0N are empty, no
  effect lists), material animations are converted; what is missing is to ask (area, what).

## 8. Quest plan (user 2026-11-01)
- Monsters asked: Congalala, Deviljho, Savage Deviljho, Gendrome, Gypceros, Kecha Wacha, Khezu, Nerscylla, Rajang,
  Rathian, Tetsucabra, Tigrex. 4U ROM quests on stage 2 with them: ~30 (scan of quest00 / quest01).
- Decisions: Deviljho / Savage Deviljho / Rajang dropped (no 4U Sunken Hollow quest in the ROM); Congalala's m00408
  raised to High Rank; 10418 (Emerald Congalala) and 10823 (Red Khezu) dropped (variants not in GU) -> no Rathian quest;
  every other matching quest goes in (ranks / stars mapped to GU's scheme, shown to the user before building).
- GU area data on map 13 (C): Congalala, Gendrome, Gypceros, Kecha Wacha, Nerscylla, Tigrex have it; Khezu, Tetsucabra
  get cloned records.

## 9. All 12 monsters (user 2026-11-01, second list)
- The user now wants every monster of the list on Sunken Hollow, Deviljho / Savage Deviljho / Rajang / Rathian too,
  with 4U EVENT quests turned into normal quests; still no monster GU lacks; two-target quests show two board icons
  (the builders write one icon per boss record).
- Routes: package.toml [routes] holds all 12 (em001 Rathian, em003 Khezu, em009 Gypceros, em015 Gendrome, em021
  Congalala, em023 Rajang, em032 Tigrex, em043_00 / _05 Deviljho / Savage, em065 Kecha Wacha, em066 Tetsucabra, em070
  Nerscylla), 5 files each (60 route entries). Khezu and Tetsucabra have no GU map-13 records: cloned (maps 3 / 1).
  [behaviour] (sleep 9 / eat 7) is the default, [behaviour.emNNN_VV] overrides per monster (still G: no 4U source).
- Event quests: in the user's 4U extdata (tools/extdata4u.py, dump/extdata_4u/), not in this dump yet.
- No extdata (user): the four monsters without a ROM Sunken Hollow quest get 4U quests of other stages moved here
  (DEVIATION: 4U text / rewards / stats, the stage is new). User left the choice open; picked one per rank:
  Rathian 417 (caravan 4, LR) / 10517 (hub 5, capture) / 10834 (G1); Deviljho 10702 (hub 7) / 1004 (caravan 10);
  Rajang 10706 (hub 7) / 1019 (caravan 10) / 11009 (G3). Savage Deviljho is not in 4U at all (4U names: Deviljho 42 /
  43, Apex 113): a GU Savage Deviljho quest copied onto the alias (GU text and balance).
- Core limit to lift before the build: PORT_QUESTS = 12 per entry (port.h, quests[] of port_stage): ~40 quests.

## 10. The 12 quests (built 2026-11-01, not played; user: 12 quests, High and G Rank only)
| GU | source | board / stars | bosses (GU) | template | rows | sub |
|---|---|---|---|---|---|---|
| 11134 | 4U m10835 Hunt-a-thon: Khezu | hub G1 | Khezu x 2 | q11127 | G1 rule 30/84/84 | deliver Large Wyvern Tear |
| 737 | 4U m00408 (caravan 4 LR, raised) | village 7 | Congalala + Gendrome | q735 | q735's 20/35/13 | wound Gendrome head (1) |
| 738 | 4U m00609 (raised) | village 7 | Gendrome + Khezu (goal Khezu) | q735 | 20/35/13 | wound Gendrome head |
| 739 | 4U m00610 (raised) | village 7 | Nerscylla + Gypceros | q735 | 20/35/13 | mount + topple once (GU type 9) |
| 10435 | 4U m10411 | hub 4 | Tetsucabra | q10414 | tpl 35/40/34 | wound hind leg (2) |
| 10436 | 4U m10412 | hub 4 | Kecha Wacha (capture) | q10410 | tpl 35/40/34 | wound ears (1) |
| 10547 | 4U m10517 Royal Rumble (P. Forest, moved) | hub 5 | Rathian (capture), area 9 | q10410 (star 5) | tpl | wound head (1) |
| 10784 | 4U m10702 (F. Seaway, moved) | hub 7 | Deviljho, area 6 | q10701 | GU q10770 66/95/87 | wound head (1) |
| 10785 | 4U m10706 (P. Forest, moved) | hub 7 | Rajang, area 5 | q10701 | GU q10771 66/95/87 | wound tail (2) |
| 11135 | 4U m10837 | hub G1 | Nerscylla + Tetsucabra | q11105 | 57/84/84 | wound Tetsucabra back (3) |
| 11251 | 4U m10918 | hub G2 | Tigrex | q11204 | 67/86/85 | slay 10 Bnahabra |
| 11452 | GU q1011025 "Meat is Murder" (event) | hub G4 | Savage Deviljho, area 6 | (copy) | GU's | GU's |
- Rules (build_sunken_hollow_quest.py build_4u / build_gu_copy): a single boss takes GU's own rows of that monster in a
  normal (type 0) single-target GU quest of the same board and stars, else the template's; multi-boss quests take the
  template's (GU's balance for that kind). Size from 4U. Money 4U, academy 10 % (village / hub HR) or 8 % (G). One board
  icon per boss (the icon of a GU quest naming it first). 4U frenzy spawn bytes dropped (DEVIATION). m00609's Khezu is
  4U's second wave (list 1): GU spawns it by the template's slot-2 rule (G).
- Moved quests (DEVIATION: 4U text names the old stage in places): spawn = a 4U Sunken Hollow spawn of that area,
  small monsters of m10411 (4U's own lists sit on the old stage). Savage Deviljho: GU text and balance, spawn area 6,
  small monsters of m10918.
- Raised quests reward GU's High Rank form of their materials (HR_NAMES / "X+"). Left out (no GU item): 4U Speed
  Nectar: Ice / Ice+, Stam Nectar: Water, Nectar: Water+, Strong Armor Sphere, Torch / Flaming / Thunder / Freeze S.
- Monsters on the alias: [behaviour] sleep 9 for all; eat 1 (Aptonoth herd) Rathian / Tigrex / Deviljho / Savage /
  Rajang, 2 (Altaroth) Kecha Wacha, 7 the others (G, GU's pattern; 4U source searched, not found: package.toml).

## 11. 2026-11-02
- Sleep areas by monster type (user's 4U guide: "Area 9 is where the majority of monsters travel to for a nap; Area 7
  mostly for Bird Wyverns; Mammals prefer sleeping in Area 2"): 7 = Gendrome, Gypceros; 2 = Congalala, Kecha Wacha,
  Rajang; 9 = the rest (package.toml [behaviour]). Feeding areas stay G.
- Stage packages hold up to 64 quests (port.h PORT_STAGE_QUESTS, tools/alloc.py STAGE_QUESTS; monster entries keep 12).
- m00609 (738) is a 4U "hunt all large monsters" quest (+0xA0 = 8): both bosses are GU objectives now (it named Khezu
  only).
- 4U ranks from the data (rewards with "+" materials, HP rows): caravan 1..6 Low Rank, 7..10 High; hub 1..3 Low, 4..7
  High, hub G1..G3 G. GU has no Low Rank Nerscylla, Kecha Wacha, Congalala (no LR quests, no LR materials, C).
- Area numbering check (user 2026-11-02): GU area N = 4U Sunken Hollow area N for every area-indexed file the alias
  ships (geometry, collision, SIS exits, maps, routes, quest spawns, small monsters, sleep / eat areas). Checked on the
  built files: every area_select step of the 12 monsters follows a 4U exit, every weakened (Status 4) path ends in the
  monster's sleep area. Host leftovers fixed: setItemData (the Primal Forest's second camp in area 10 and its area 2 /
  7 entries -> camp in area 0 only, from the 4U camp points), floorLvData (Primal Forest floor ids of areas 2 / 6 / 7
  -> no record). Still the host's: pec_m13d (per-area effect tint, cosmetic), snd_m13d, snd_fs_ase13, stage shells.
- Gathering points (build_sunken_hollow.py item_pop_set / item_pop_list): the IPL lists shipped 4U item IDs (wrong
  items in GU); now GU IDs by English name, 4U items GU lacks left out (share to the likeliest entry). 4U bug icon 13
  -> GU 21. Points stay 4U's (per area 0,2,3,2,4,1,2,4,5,6,1). Probably the same IPL bug in stygian_zinogre's Heaven's
  Mount (not checked there).
- Textures / sky: every texture an area MRL names exists, every scheduler resource resolves, sky sets present (C).

## 12. The 34 quests (built 2026-11-02, not played; superseded by section 13: 30 quests, other stars / IDs)
User: Low Rank too where GU has the monster in Low Rank, otherwise High / G. Low Rank: 4U box at start. High Rank (4U
Low Rank raised): only the Maps at start, the rest delivery group 1 (q11107's form), restock group 4. Capture fail on a
slain target is GU's own (0x3a7940, C). Multi-target: 0x1D = 1, every objective needed.
| GU | 4U | board / stars | target |
|---|---|---|---|
| 344 / 345 | m00303 / m00306 | village 3 | Tetsucabra / Gypceros |
| 346 | m00309 | village 3 | capture Gendrome (tpl q306) |
| 642 | m00609 | village 6 (LR, 4U ★6) | Gendrome + Khezu |
| 737 / 739 | m00408 / m00610 (raised) | village 7 | Congalala + Gendrome / Nerscylla + Gypceros |
| 740 / 741 | m00305 / m00401 (raised) | village 7 | Kecha Wacha / Nerscylla |
| 738 / 742 | m00612 / m00711 | village 7 | Tetsucabra / 2 Tetsucabra |
| 1057 | m01023 | village 10 | Gypceros |
| 10129 / 10130 | m10113 / m10114 | hub 1 | Tetsucabra / capture Gypceros |
| 10233 / 10234 | m10209 / m10217 | hub 2 | Gendrome / 2 Khezu |
| 10437 / 10438 / 10439 / 10440 | m10115 / m10201 / m10216 / m10320 (raised) | hub 4 | capture Kecha Wacha / Nerscylla / Gypceros + Nerscylla / Nerscylla + Kecha Wacha |
| 10435 / 10436 / 10441 | m10411 / m10412 / m10410 | hub 4 | Tetsucabra / capture Kecha Wacha / Gendrome + Tetsucabra |
| 10442 / 10443 / 10444 | m10420 / m10421 / m10423 | hub 4 | 2 Tetsucabra / 2 Gypceros / 2 Nerscylla |
| 10547 / 10784 / 10785 | m10517 / m10702 / m10706 (moved) | hub 5 / 7 / 7 | capture Rathian / Deviljho / Rajang |
| 11134 / 11135 / 11136 | m10835 / m10837 / m10813 | hub G1 | 2 Khezu / Nerscylla + Tetsucabra / 2 Tetsucabra |
| 11251 / 11368 | m10918 / m11018 | hub G2 / G3 | Tigrex |
| 11452 | GU q1011025 (event) | hub G4 | Savage Deviljho |
- tpl_auto takes a GU template of the same board and rank band (category byte 0x10: 0 hunt, 2 capture).
- Nerscylla "hide" subquests (4U m10216 / m10423) have no GU form: GU's spike subquest with GU q11209's text.

## 13. GU's stars and rows (user 2026-11-02; 30 quests, supersedes section 12's IDs)
- User: only quests 4U has on Sunken Hollow. Dropped: m10517 Rathian, m10702 Deviljho, m10706 Rajang (4U quests of
  other stages) and GU q1011025 Savage Deviljho. Their [routes] / [behaviour] entries in package.toml stay (unused).
- User: a monster only at the board / stars GU has it (e.g. Tigrex in G: G4 only), HP and attack from MHGU. Scan of
  GU questData (IDs < 90000, every boss record, C), where GU has these monsters:
  | monster | village | hub | G |
  |---|---|---|---|
  | Khezu | 3, 4, 5, 8, 9, 10 | 2, 5, 6, 7 | 2, 3, 4 |
  | Gendrome | 2..7, 9, 10 | 1..5 | 1, 2, 3 |
  | Gypceros | 3, 5..10 | 1, 2, 4..7 | 1, 2, 3 |
  | Congalala | 7, 8, 10 | 5 | 2, 3, 4 |
  | Kecha Wacha | 7..10 | 4..7 | 1, 2, 3 |
  | Tetsucabra | 3, 4, 5, 7..10 | 1, 2, 4, 5, 6 | 1, 2, 3 |
  | Nerscylla | 8, 9, 10 | 5 | 2, 3, 4 |
  | Tigrex | 6, 9, 10 | 3, 6, 7 | 4 |
- Moved (the quest ID's digits pick the board tab, so new IDs; none shipped; no RomFS file, no quest_group entry):
  m10835 Hunt-a-thon: Khezu G1 -> G2 11252; m00609 village 6 -> 5 (524); m00610 village 7 -> 8 (841); m00401
  village 7 -> 8 (842); m10201 / m10216 / m10320 / m10423 hub 4 -> 5 (10548..10551); m10837 G1 -> G2 11253; m10918
  G2 -> G4 11453; m11018 G3 -> G4 11497.
- Rows (gu_rows_at): this monster's records at that board / star and kind (one boss or several), else the star's
  usual rows of that kind (GU's rows are per-star tables: village 10 single hunts 37/66/19, C), else this monster's
  rows of the other kind. Hunt-a-thon: Khezu now goes through build_4u (the 4U-ratio stat_rows path removed).

## 14. Every 4U Sunken Hollow quest GU can hold (user 2026-11-02; 48 quests)
- User: every monster GU has goes in (Seltas too), only 4U variants GU lacks stay out. 4U has 61 Sunken Hollow
  quests (quest00 / quest01, +0xC4 = 2). Left out, a monster GU lacks: Great Jaggi (210, 211, 304), Emerald
  Congalala (702, 10409, 10418), Purple Gypceros (708, 10812), Desert Seltas (10812), Pink Rathian (10501, 10512),
  Red Khezu (10511, 10512, 10823), Berserk Tetsucabra (10803).
- Added (18): Harvest Tours 312 / 704 / 10102 / 10403 / 10808 (4U: one per board and rank, as GU's: village Low /
  High, hub Low / High / G), small-monster quests 307 / 10107 / 10108 / 10109 / 10405 / 10406, deliveries 311 / 313
  / 10104 / 10204 / 10417, Seltas 623 (village 6 Low Rank -> village 7 High: GU's only village 6 Seltas, q628, is
  High Rank) / 10414. IDs 347..350, 743 / 744, 10131..10135, 10235, 10445..10449, 11137.
- 4U intruders (header +0x30: u32 chance %, then a +0x28-style spawn record; chance 0 = none, m00313): GU's intruder
  is boss slot 2 with its setEmMain, +0xCC..+0xD3 = 64 00 64 00 00 00 64 00, board icon 106 (C: q329, q10413, q722).
  Built into every quest that has one, where GU has that monster at the board / star / rank (Seltas: no hub Low Rank
  -> left out of 10107; Kecha Wacha: no hub 2 -> 10204). DEVIATION: 4U's chance (30 / 50 / 55 %) is not written.
- Tours: objective type 7 count 1, category 3, icon 116; 4U supply kind 4 (the Paw Pass Tickets, one per hunter) goes
  into the box at the start as GU's (q301 / q10101); 4U's tours have no reward row B (pointer 0) -> GU's empty row.
- Rank byte +0x13 now written from the rank (rank_class: village Low 0, hub Low 1, High 3, G 5): m00609 (524,
  village 5) had High Rank 3 from its village 6 template (wrong gathering list / carves). Rows (gu_rows_at) and
  intruders only from GU quests of the same rank.
- Seltas: package.toml [routes] em076_00 (sleep 9, eat 7 = default), routes built (map_com m31.arc).
- Subquests without a GU form (10204's 4U Sulfur Crystal delivery) are left out with the "None" text of m00312.

## 15. First play test of the 48 quests: quest fixes (user 2026-11-02)
- Beast Not Quite Busted (11453 = 4U m10918): 4U's objective is "Hunt a Tigrex", Khezu its intruder (4U +0x30:
  50 %, area 3) (C). The built quest matches (objective 01 20 00 01 00, text "Hunt a Tigrex", Khezu in boss slot 2,
  icons Tigrex + 106). Every other quest's objectives / bosses / intruder checked against its 4U quest: all match.
- Harvest Tours first on their board: the star boards are filled by 0x3bb318 in quest list order (no sort; C), so the
  appended quests came after GU's. allocations.toml [[stage]] board_first (349, 744, 10131, 10445, 11137) ->
  port_stages[].board_first; module/quest.c board_first_c hooks the boards' common store 0x3bb914 and puts those IDs
  at position 0. The board arrays hold quest IDs (C: the duplicate scan compares IDs), so no list index moves.
- Loot per rank: a scan of GU's own quest rewards per rank byte (LR 0 / 1, HR 3, G 5) against ours flagged (C):
  Nerscylla's High Rank names were GU's G ones (Cortex / Scishorn / Hardclaw -> Carapace / Shear / Sharpclaw);
  m01023 (4U village 10 = 4U's G tier) gave G materials on GU's High Rank village 10; m10918 (G) gave Tigrex Claw+ /
  Fang+; raised quests kept Low Rank sacs / ores. Fixed by TIERS / tier_fn (each reward to its quest's rank form).
  Left as 4U has them (no GU form of that rank): Antidote Herb (HR), Aquaglow Jewel (10437), Rare Scarab (G 11252),
  Spider Web, Unknown Skull. Gathering: m13d_low / _high / _g by the rank byte (section 6); carves are GU's per rank.
- Safety (C, scans): no quest ID in GU's quest_group, no GU loose questData, none of another package; no resource
  path of our arcs with other content than in GU's 1854 quest arcs or the other packages' 20.

## 16. Map visuals from the 2026-11-02 play test (build_sunken_hollow.py, stage4u2gu hidden_4u)
- Area 6 had no sky: 4U m02a06d draws its sky (sky01, unlit) and distant cliffs inside the main model (meshes 22 / 27 /
  41..44, opaque XfB_W_0 / XfB_N_W_0, vertex alpha 0 everywhere). stage4u2gu hidden_4u dropped every mesh with alpha 0
  (a rule made for m05a03d's XfBAW mesh). Now only XfBA* (alpha-shader) materials are dropped (S: the opaque 4U
  shaders do not use vertex alpha). Scan: m02 is the only stage with opaque alpha-0 meshes, so m05 / m08 / m19 outputs
  are unchanged (C). Also brings back m02a03d-k01's flat mesh 1 (the rock base, 15 vertices).
- Camp overexposed (right during the first-entry cutscene): 4U m02a00d-f is the only m02 filter with ColorCorrectFilter
  mType 3 (factor 0.6; the others 2, 0.50..0.55). GU's stages use types 2 / 4 only (C: 186 correctors scanned). A 4U
  type outside {2, 4} keeps the host's corrector (m13a00d type 2, 0.52; gu_corrector). G: 4U's type 3 not traced.
- Ore outcrops sunk: GU draws its outcrop model at the IPS point. GU m13's mining points sit 4..33 below the g00
  surface over them (median 8), 4U m02's 26..70 (C). Mining points (kind 2) are raised to 8 below the g00 surface
  within 150 above them (item_pop_set): areas 2 +23, 3 +62, 4 +40, 7 +43, 8 +58, 9 +22 / +27 / +18. Area 8's
  points at y 1659 / 5403 have no g00 surface that close and stay 4U's (G: their ledges).
- "See-through crystals" near the area 2 -> 3 border: a ray cast of the 4U model + sets shows gaps with no geometry
  behind them at the tunnel, seen through the blended crystal rock m02a02d-a06 (rock05, texture alpha 34..255,
  BSBlendAlpha in 4U too) and blended floor / wall layers. 4U area 2 has no sky; 4U caps such holes with black shells
  elsewhere (m02a03d-sky00 black00, m02a08d black00, m02a09d kuro), GU always has a sky behind. Areas without a 4U sky
  dome (2, 3, 7, 8, 9, 10) get a closed black sphere (radius 60000, 4U black00 material of m02a03d-sky00, both
  windings) placed by a clone of the area's first set uBaseModel (backdrop_model / add_backdrop). DEVIATION / G: 4U's
  clear colour not traced; the crystal rock itself stays translucent (as its 4U material).
- Test: area 6 sky / distant cliffs; camp brightness vs the cutscene; ore outcrops in areas 2, 3, 4, 7, 8, 9 (area 8's
  high ledge points unchanged); area 2 -> 3 tunnel: black behind the crystal rock instead of the artefacts.
- Re-test (user, same day): ores "much better, some still a little too deep". The g00 rule above is replaced by the
  VISIBLE ground (item_pop_set / area_tris / ore_ground: model + set props, median over the point and a 60 ring of the
  nearest surface above). GU m13 (C): kind 2 -17..+24, median +5; kind 0 with ore icon 9 / 10 +59 / +60. A point more
  than 15 above its kind's GU median is raised to it, nothing lowered. Result (4U ground - y -> after, change vs the
  first fix): a2 pt2 +22 -> +5 (-6), a3 pt4 +44 -> +5 (-22: the g00 rule had put it 18 above the floor), a4 +48 -> +5
  (+3), a7 +48 -> +5 (0), a8 pt4 (y 1659) +50 -> +5 and a8 pt2 +44 -> +5 (new: the g00 rule found no floor), a8 pt4
  (y 4792) +74 -> +5 (+11), a9 pt2 +26 -> +5 (-1), a9 pt15 +46 -> +5 (+14), a9 pt3 +45 -> +5 (+22), a10 pt6 (kind 0,
  ore icon) +131 -> +60 (new); a9 pt16 x2 (kind 0, +60 / +49) and a3 pt5 (icon 0, -47) unchanged.
- Re-test: camp still "like a white veil" (screenshot: tent, ground, background milky), right in the first-entry
  cutscene. GU's event arcs (ev/stg*) hold cameras / models only, no filter (C), so the cutscene runs the same -f: the
  difference is camera-dependent (S). 4U's MhFilter is a screen gradient mTopPos 0 -> mBottomPos 256 (Btm alpha 0);
  GU m13a00d's MhFilter object has no mTopPos / mBottomPos tracks (C; m13a01d's has them, so does m13a00d's
  MhFilter_top, same class 0x60a943fd), so the port kept 4U's pale Top colours (Near 0.89 / 0.91 / 0.78, alpha 0.35)
  without the gradient. mhfilter_gradient: 4U's MhFilter onto MhFilter_top (all same-name tracks), GU's MhFilter off;
  only area 0 needs it (C). G: the default positions GU uses without the tracks and why the cutscene looked right.
  Also camp-only in 4U (kept): mLensFlare 1, the palest bloom colour (0.96 / 0.97 / 0.83), sun 1.5.
- Re-test: monsters do not change levels in areas 4 / 6 (web / ceiling). GU's level system (C, data of every GU
  stage): floorLvData lists per area the level floors; relation attribute 16 appears only between a non-level and a
  level floor (22 of 22 direct pairs; dir 0 up / 1 down; dy 350..1700); floors with a collision group word-2 bit 8
  are level floors in all 10 GU areas that have either. Before: floorLvData emptied, relation_pairs never writes 16,
  and the host ships relation files for areas 2 / 5 / 6 / 7 only (area 4 had none). Now (build_sunken_hollow.py
  level_floors / relation_4u / floor_lv_data; stage4u2gu relation_table takes optional pairs, default unchanged):
  level floors = 4U floors with a w2-bit-8 group (4U marks its webs / canopy that way, C): area 4 -> 9 / 10, 5 -> 1,
  6 -> 2 (floorLvData); attribute 16 between a level floor and a floor >= 350 below it under at least half of it:
  area 6 1 <-> 2 (GU's own m13a06 has the same 1 <-> 2 at dy 949), area 4 3 <-> 9, 2 <-> 10. Relation files added
  for areas 1, 3, 4, 8, 9 (GU's file-ID table 0x15a0ce0 holds relation\mNN\mNNaMM for areas 0..12 of every stage,
  C; S that the game then loads them). Areas 2 / 5 / 7 relation bytes unchanged. G: 4U's own level logic (its
  monsters' web moves) not traced in 4U code; whether a GU monster uses a 16 link depends on its own motions (Khezu /
  Nerscylla / Gendrome ... on GU maps). Test: hunter under area 6's canopy / area 4's webs with a monster on top;
  the log should show no missing relation file.
- Re-test: "some ores and some plants still too deep". All gathering points (not only ores) by GU's own distribution
  per class, measured as the HIGHEST visible ground under the point / on a ring of radius 30 (the uphill side; the
  ring-60 median had averaged slopes away), capped so the ground right under the point stays at most GU's highest
  own value below it (no floating off the downhill side): item_pop_set / gather_ground / GATHER_TARGET / FLOAT.
  Raised (uphill / centre before -> after): plants a2 pt1 (icon 0) +29 / +24 -> +3 / -2, a4 pt8 and pt14 (herbs)
  +95 / +94 and +104 / +104 -> +3, a7 pt1 (mushroom) +22 / +18 -> +3 / -2; ores a2 pt2 +117 / +84 -> +16 / -17 (cap;
  was raised 17, now 101), a3 pt4 -> +9 / -11 (55, was 39), a4 pt3 (58, was 43), a7 pt4 (42, was 43), a8 pt4 y 1659
  +99 / +50 -> +33 / -17 (cap; 67, was 45), a8 pt2 (42, was 39), a8 pt4 y 4792 (71, was 69), a9 pt2 (19, was 21), a9
  pt15 +94 / +46 -> +30 / -17 (cap; 63, was 41), a9 pt3 (55, was 40), a10 pt6 ore icon +146 -> +65 (81, was 71).
  Unchanged: every other point (bones, honey, area 1 / 4 / 6 / 8 plants, area 9 ore-icon points, bugs, webs).
- Re-test: area 1's map showed the camp label (left edge) in a black box. Cause: mu.camp_icon(), the 16 x 16 crop of
  4U's cmn_icon_GSM, is opaque everywhere (alpha 255 on all 256 pixels, 138 black, C); not the 4U map texture, not
  the map record (package.toml maprec unchanged, no core rebuild). build_sunken_hollow_ui.py camp_glyph: the black
  pixels connected to the crop's border get alpha 0, the tent keeps its black outline / eyes / door. Only area 1 has
  a camp exit (a01_ui_<lang>.arc changed). Follow-up: Heaven's Mount / Speartip / the Battlequarters use the same
  camp_icon (not changed here; G: how 4U draws that pane is not traced).
- (SUPERSEDED by the "4U gathering models" entry below: the m12 item model and the moved positions are gone) Re-test: "the area-2 ore is too high now"; user: Volcanic Hollow is practically the same area, read the heights
  from it? Yes (C): GU stage 12's g00 shares 98.7..100 % of 4U m02's vertices in areas 0 / 1 / 3 / 4 / 5 / 7 / 10
  (same numbers, same SIS exits), area 6 is a subset, 8 partly (72 / 83 %), 2 and 9 rebuilt. GU m12's IPS keeps 16
  of the 30 4U points at the same x / z AND height; they sit as deep as 4U's because GU's per-stage gathering model
  stage\mNNd\mNNd-item differs: m12's ore rock reaches y 170, m13's (our host) 103; only m12 has group 20 (spider
  web). Now: m31d.arc ships m12's item model under the host's path (item_model: MOD / MRL at m13d-item, its 19
  textures at their m12 paths); points GU shares keep 4U's (= GU's) height, points GU moved in identical areas take
  GU's position (a4 pt8 herb, a7 pt4 ore, a7 pt11 bones), the rest keep 4U's height unless beyond GU m12's own
  range (ore uphill > 67): a2 pt2 +38 (was +101 on the host model), a8 pt4 (y 4792) +20, a8 pt4 (y 1659) +4, a9 pt15
  ~0. All earlier raises (rounds 1..3) are replaced. Area 2's ore: same top height as before (+38 on a 67 taller
  rock), now 46 deep at its centre as GU's own ores: check in game.
- Monster paths ("Deviljho ran into the wall, probably 2 -> 3"): GU moves a monster by point_pos exit / entry records
  (+ group masks) and walks the way_point graph (straight line without one, C). Ours were the hunters' SIS points,
  mask 0xffffffff, no way points: area 2's exit to 3 was the hunters' tunnel mouth, 292 above the floor (C). Now
  (point_pos_m12): per transition of the 4U graph, GU m12's records when GU has both directions and all stand on 4U
  ground (floor distance on 4U's g00 within 60 of GU's on GU's), else the 4U-built ones; GU's special points
  (sleep / eat / roar vocabulary, other area 0) where valid; way_point = GU m12's in areas 0, 1, 3..7, 10, empty in 2,
  8, 9. Result: GU points for 1-2, 1-4, 2-1, 2-3, 3-2, 3-8, 4-1, 4-5, 4-6, 5-4, 6-4, 6-7, 7-6, 8-3; 4U-built for
  1-7, 1-10, 2-4, 2-8, 4-2, 5-8, 6-8, 7-1, 7-4, 8-5, 8-6, 8-9, 9-8, 10-1 (GU's Volcanic Hollow monsters never use
  1-7 / 1-10 / 2-4 / 5-8, and 2 / 8 / 9 differ). GU m12's monster graph (C): 1 [2 4], 2 [1 3 6 7 8], 3 [2 4 8 9], 4
  [1 3 5 6], 5 [4 8], 6 [2 4 7 8], 7 [2 6], 8 [2 3 6 9], 9 [3 8]; GU's own m12 routes exist only for Deviljho /
  Savage Deviljho (areas 1 2 3 8 9) and Tetsucabra (same areas) of our 13 monsters. Route files (area_select /
  area_link / map_info) unchanged: same 4U graph for all 13 monsters (4U keeps no per-monster area data, S);
  point_pos / way_point are shared by all monsters, GU's masks pick per monster group. G: whether the remaining
  4U-built transitions (2-4, 8-x, 9-8 ...) walk cleanly for large monsters; WAY format not decoded (no way points
  generated for 2 / 8 / 9).
- Own way points (user: generate them for 1-7, 1-10, 2-4, 2-8, 5-8, 6-8, 7-4, 8-9; area plan unchanged).
  Format: tools/waypoint.py (class rAIWayPoint, type 0x5f36b659 = ~crc32 & 0x7fffffff, C; layout from GU's writer
  0xb56630, C; parse -> build byte-identical on all 192 GU files and the quadtree rule reproduced, `python
  tools/waypoint.py selftest`). One navigation graph per area: nodes (id, position), symmetric links with cost =
  distance / 100 (S), a depth-3 xz quadtree; no reference to point_pos or masks (C: no such field), so the follower
  walks it towards a record's edge. Navigation (build_sunken_hollow.py navigation, tools/stagenav.py): 4U g00 floors
  (floor id 0 left out: m02a08d's sheet at y 6000) on a 100 grid, clearance to w00 walls 30..500 above; far point =
  the reached node nearest the passage (clearance >= 150; fallbacks reported), edge ~1800 back along the path
  (clearance >= 250), GU's 4-record form, mask 0x3fffff; chains Dijkstra (clearance 200, lowered to 100 / 50 where
  GU's own nodes stand narrower) and string-pulled; areas with GU m12 way points keep them (+ chains to them), 2 / 8
  / 9 / 10 get their own graph around a hub on the component holding the 4U hunter arrivals. Self-test on the built
  files: every way-point file passes the GU structure checks (ids, link values / costs, symmetry, depth, quadtree).
  Per transition (far / edge, path clearance): 1-7 (1700 3398 -4100) / (300 3384 -3700) 200 (passage is a climb
  up to y 5684: the far point is its foot); 1-10 / 200; 2-4 (1400 -97 1600) under the drop from area 4 / 200; 2-8
  (2100 -142 2300) / 200; 4-2 (-1900 1112 1200) rim of the drop to 2 / 200; 5-8 / 100 (edge = GU's node, clearance
  148); 6-8 / 50; 7-1 and 7-4: rims of the pits (exits at y -3100) / 200; 8-5 (8100 4295 -2000), 8700 from the 4U
  exit on a climb-only floor; 8-6, 8-9 / 200; 9-8: 4U's exit lies 6700 past the floor's end (hunters arrive from 8
  above): far at (0 121 -3600) / 200; 10-1 / 200 (narrow mouth: far 2000 short of it). 8-3 keeps GU's points
  (edge on a climb-only floor, no chain). G: whether GU's follower climbs between floors to reach an edge (relation
  tables); large monsters at the 50..150 clearances.
- (SUPERSEDED by "Gathering positions, final" below) 4U gathering models (user 2026-11-02: models / textures from 4U's Sunken Hollow, positions always 4U's, Volcanic
  Hollow only for the heights; replaces the m12-model entry above). 4U m02 ships stage\m02d\m02-item\m02-item (static,
  29 meshes, 18 textures, GU's group numbering: 1 / 2 kino, 3 / 4 ore, 5 / 6 tane, 7 / 8 kusa, 9 / 10 hati, 11 hone00,
  13..16 musi, 20 hone01 with the box of GU m12's spider web, C). Converted as a prop (stage4u2gu convert_prop) and
  shipped under the host's m13d-item path (item_model). Not in 4U: GU groups 12 (second bone variant) and 21 (bug spot):
  points asking for them show no model (G: GU's group choice per point not traced; open: borrow the host's meshes?).
  The 4U rock reaches y 169 (host's 103): 4U heights fit 4U's model. Points: all at 4U x / z / height (the three
  moved to GU m12's positions are back); a point deeper than GU m12's deepest own point of its class (same model on
  the same geometry: ore uphill 67, ore icon 144, plants 104) is raised to that depth, the ground under its centre
  kept at least as high as at GU m12's most raised point (ore 36): a2 pt2 +48 (uphill 117 / centre 84 -> 69 / 36),
  a8 pt4 (y 1659) +14, a8 pt4 (y 4792) +13, a9 pt15 +10, a10 pt6 +2; all others unchanged (10 of them are GU m12's
  same point at the same height).
- Gathering positions, final (user 2026-11-03: GU's models are fine, positions x / z and height must be 4U's; "some
  plants and ores are still not in the right place"). Audit of every point (4U m02d IPS vs our m31 vs GU m12, C): no
  host (Primal Forest) point left (IPS + the low / high / g IPL are 4U's), coordinates untouched (no axis / origin
  change), fixed points 1:1. Found: 4U's IPS also holds RANDOM GROUPS (section 2: per area 2..4 groups of 2..3
  positions, 28 B each; section 3: per group the types it may become, 6 B {chance %, item list, 2 bytes, kind, icon};
  per quest the point appears at one of the positions, S), more points than the fixed ones; the port had copied them
  unchanged: their bug entries kept 4U's icons 13 / 14 (GU's are other kinds; GU m12 has 21 / 22 at the same
  positions, C) and their heights were never checked. Now (random_groups): bug icons 13 -> 21, 14 -> 22 (6 entries,
  areas 2 / 5 / 6), every plant / ore position height-checked like the fixed points (raised: a3 group 1 +6, a4 group 3
  +5 / +1, a8 group 0 +35). Model: GU m12's m12d-item again (item_model); its common groups match 4U's
  m02-item in origin and size (max box offset 14.8, C, asserted), so no height offset; m12 adds GU groups 12 / 21.
  Fixed points: all at 4U x / z / height, raised only where deeper than GU m12's deepest own point: a2 pt2 +48, a8
  pt4 (y 1659) +14, a8 pt4 (y 4792) +13, a9 pt15 +10, a10 pt6 +2. "Wrong place" in a test can be a random group's
  other position (4U behaviour).

## 17. Play test 2026-11-03 (user): monsters stay in their area, no sleep, Khezu without limp / music, area 8 items
- Seen (log 19:49, quests 10129 Tetsucabra, 10233 Gendrome, 10234 two Khezu): Tetsucabra 8 -> 6, then never down from
  area 6's upper level; Gendrome (area 1) set off toward 2 before spotting the hunter, limped once, never left; both
  Khezu (areas 9 / 5) never limped, never left, no battle music; nobody slept or ate.
- Cause 1, stay timers (C): GU's per-map record this+0x7624 (map_info block at +8): 0xc8808 reads the u16 triple at
  record +16 + 6 * AREA (current area this+0x1054); each non-zero value * a float constant -> this+0x740c / 0x7410 /
  0x7408, a zero keeps the default 432000.0 (0xc87b0). GU fills a triple for every used area of a map (its files: the
  triples are by area number, zero for unused areas). Ours kept the template block's triples: only its own map's
  areas had values, so Khezu (map-3 block) had none in 2 / 4 / 5 / 9 / 10, Gendrome (map 13: 2 / 5 / 6 / 9) none in
  1, Tetsucabra (map 1) none in 1 / 5 / 6 / 10: exactly the areas they got stuck in. Fix: every area of the graph
  gets the monster's median triple over all its GU maps (stay_triple; G for the values, 4U has no such table, S).
- Cause 2, word order (C): word 1 (+10) = feeding areas (hunger move 0xb8034 picks a next area among them, the
  current one excluded); word 2 (+12) = sleep areas (0xc8890: a weakened monster in one keeps its timers; 0x8a8a8:
  sleep branch); word 3 (+14) = prey areas (0xb8140, only when non-zero). The build had written sleep into word 1 and
  eat into word 2 and kept the template's word 3. Now word 1 = eat, word 2 = sleep, word 3 = 0.
- Audit (all 48 quests, scratch audit.py): 10 monsters appear (Khezu, Gypceros, Gendrome, Congalala, Tigrex,
  Deviljho, Kecha Wacha, Tetsucabra, Nerscylla, Seltas, intruders included; Rathian / Rajang / Savage Deviljho have
  routes but no quest). Per monster: Status-0 row in every area, map_info word 0 and triple in every area, exit and
  entry point for its area_act_tbl Group (resident.arc enemy\area_act_tbl\enemy, 44-B entries by registry index
  0x1597ea4, Group +36: Khezu 0, Gendrome 3, Tetsucabra 2, Congalala 13, Nerscylla 16) on every Status-0 move.
  Found: 2 -> 8 and 7 -> 4 had no entry point (areas 8 / 4 have 5 neighbours, area_graph cut each list to 4, so the
  points of 8 <- 2 and 4 <- 7 were never written, while areas 2 / 7 could pick them: 0xb3e4c then keeps the old
  coordinates). Fix: area_graph keeps every neighbour (points, way points, hops); only the area_select rows take 4
  next areas. Navigation: 8 -> 2 far (-3200 2934 -3400) clearance 100, 4 -> 7 far (-1100 1075 -2500) clearance 200.
  Audit after the fix: 0 problems.
- Music (S): the map STQR holds only area streams (GU m13d too); the battle theme comes from GU's bgm_bt by GU's
  selector 0x4e60d4, which the alias does not touch. Not explained by data. Diagnostic: module/bgm.c logs, while a
  stage alias quest runs, "stage <name> bgm select entry em .." (30) and "stage <name> bgm play .. id .." (80).
- Open: Tetsucabra on area 6's upper level (relation 16 links 1 <-> 2 both ways; G: same stay-timer cause, it never
  had a reason to leave the level); area 8 gathering heights / a plant "in the water" (4U m02a08d has no water
  mesh; the 4U positions are kept: needs a screenshot with the point's spot).

## 18. MH4U's own monster data for Sunken Hollow (play test 2026-11-03 21:31; user: "4U must have this data")
- Test (log 21:31: 10234 two Khezu, 10129 Tetsucabra, 10233 Gendrome): Khezu on the ceiling in area 3, one attack,
  down again; it fled to 8 flying out of area 3 (a cave), then slept in 9; the second spawned in 3; no "!" jingle and
  no battle music with Khezu (log: no kind-6 / kind-2 sound request in the whole quest; Tetsucabra and Gendrome have
  both); crystals at the 2 -> 3 tunnel look see-through (screenshot).
- Earlier notes said 4U keeps no per-monster area data: WRONG. 4U keeps it per monster and stage (C, tools/routes4u.py):
  emd (em_data.arc) word 14 = hop table (areas it enters), 15 = stay areas, 16 = no-take-off areas (Khezu 2 / 3,
  Gypceros 3 on stage 2), 17 = stay timers (frames; GU's map_info triples are these / 60, S); EMC `2a CASE 2 > 07 CASE
  area` = its routing (`03 01 Z`, by the area it came from `22`, weights `4a`); sleep / eating areas = code constants
  of its class (vtable slot 66 -> 0x93e0ac weakened move = sleep, C; 0x942358 hunger move = eating, S). 4U data
  class per monster: package.toml [monsters_4u] (4U enemy index by name: Khezu 36, Gendrome 13, Tetsucabra 21 ...;
  classes by DTI name, Gendrome's drome class uEm016 and Tetsucabra's unnamed one S). 4U stage id of m02 = 2 (S).
- Stage-2 values (C unless marked): Rathian areas 1 2 4 5 7 8 9, sleep 7, eat 4; Khezu 1 2 3 6 7 8 9, sleep 3, eat 7;
  Gypceros 1..8, sleep 7, eat 8; Gendrome 1 2 3 4 9, sleep 9, eat 4 (S); Congalala 1 2 4 6 8, sleep 2, eat 2 / 4 / 8
  (its targets depend on area and origin); Rajang 2 4 7 8 9, sleep 9, eat 8; Tigrex 1 4 7 8 9, sleep 9, eat 4;
  Deviljho / Savage 1 2 3 8 9, sleep 9, eat 8; Kecha Wacha 1 4 6 7, sleep 6, eat 4; Tetsucabra 1 2 3 8 9, sleep 9, eat
  8 (S); Nerscylla 4 5 6, sleep 5, eat 4; Seltas 2 4 5 6 7 8, sleep 7, eat 4. The earlier "sleep 9 / eat 7" defaults
  (a guide's text) and the whole-map graph for every monster are replaced; Tetsucabra's 8 -> 6 of the first test was
  outside its 4U areas.
- Routes now (build_sunken_hollow.py monster_plan / select_rows / area_link_rows / map_info_file): per monster its 4U
  areas, its 4U routing as area_select (Status 0 = 4U's "came from nowhere" / default, Status 2 per origin, Status 4
  toward its sleep area), hop counts over its graph, map_info = its areas / eat / sleep / 4U timers. DEVIATION: 4U
  links that are no hunters' exit (Khezu / Gendrome 3 <-> 9, Gypceros 1 -> 3, Tigrex 1 / 4 -> 8, Rathian 4 -> 8,
  Rajang 7 -> 8: monster-only ways, positions not known) are walked over the hunters' exits (report monsters_4u;
  Gendrome and Tigrex cross area 8 / 2 as transit). Every area of the map has rows and timers (a monster GU puts
  outside its areas walks back). Audit (scratch audit.py, all 48 quests): every spawn inside its monster's 4U areas,
  every next area with exit and entry points for its group, 0 problems.
- GU reads two more things from the HOST map (resident.arc enemy\area_link\enemy, enemy+0x762c, C): mCeilingArea
  (+6; map 13 = areas 5 / 10, the Primal Forest's: why Khezu flew out of our area 3) and a hop table (0xb317c: "no
  direct exit" -> the area_act_tbl sub move type: Deviljho / Nerscylla types 2 vs 3). New core hooks (stage_alias.c,
  active only while a stage package's quest runs): stage_ceiling @0x8f3a4 = package.toml [stage] ceiling_areas [2, 3]
  (4U's no-take-off areas, asserted), stage_direct @0xb317c = [stage] links (the SIS exits, asserted).
- Khezu's sound (C): GU's sSoundControl has a Khezu-only case (0x4e4880, em-type switch 0x4e4d44) that clears its
  battle state unless the map is 9 / 10 / 15 (mask 0x8600, the arena-type maps) -> no discovery jingle, no battle
  music on any field map, GU's own design. 4U's battle-music selector 0x30e16c gives Khezu (em 36) the stage battle
  theme like Congalala / Kecha / Tetsucabra / Nerscylla / Gypceros / Rathian (Tigrex / Rajang / Deviljho: own themes,
  Gendrome / Seltas: bgm_bat 23). Hook stage_khezu_sound (MID_EXIT 0x4e4eb4, [stage] battle_sound_khezu) takes the
  default case on the alias. Expected: "!" jingle + battle music with Khezu (GU's map-13 theme until the next point).
- Sound inventory (4U m02 vs ours, C): area streams str_m02 (9 + rain) ported (section 4); per-area SE (waves, bank,
  request, emitters: wind / water / ambience of each area) ported by snd_area (report a00..a10 "sound"); dropped: the
  stage reverb snd_M02d (REV) and the call records pointing at it (GU keeps the host's), snd_m02 (CFL, not decoded),
  the rain stream (4U sequence 20, no GU request). New: the quest-start jingle (GU request 0x32 = camp jingle) is 4U's
  bgm_map_02 (bgm_st_02 request 10) at m31d\wav\m31cmpd, -1.5 dB + the level delta (was GU's m13cmpd).
- Battle theme (0.4.3, the maintainer 2026-11-29: the map's own theme for every monster without one, as 4U's stages;
  until 0.4.2 a 2026-11-04 rule of this port's had kept GU's): 4U's bgm_stage_02 (bgm_st_02 request 11, looping) as
  sequence 0x905 (allocations.toml [[map]] bgm_ids) of its own battle STQR sound\bgm\battle\bgm_m31 in m31d.arc,
  stream sound\bgm\battle\wav\bgm_stage_m31, Kushala's battle template, -2.5 dB (4U dB + the level delta). GU's
  selector 0x4e60d4 gives a monster without its own theme the stage's (0x4e63c4: stage 13 -> id 13, C); module/bgm.c
  map_theme runs it and swaps that answer for 0x905 while the alias runs, bgm_stqr_c serves 0x905 from our STQR. Log:
  "port: sunken_hollow bgm theme d -> 905", "port: sunken_hollow bgm stqr lookup id 905".
- Crystals (C, 4U MRL of m02a02d-a06): the rock05 material is BSBlendAlpha + DSZTestWrite, texture alpha 34..255,
  vertex alpha 0..255 (mesh 0, 75 vertices): translucent in 4U too; the port keeps 4U's states. Whether GU draws them
  lighter than 4U is not compared (no 4U capture).
- Test: Khezu "!" + music; Khezu walks out of 2 / 3, climbs in 3; monsters change areas along the routes above,
  sleep / eat in the listed areas; Deviljho's moves; log lines "port: sunken_hollow area move a -> b: direct exit".

## 19. Spawn order, small monsters, Khezu's ceiling (user test 2026-11-04, 4U compared by the user)
- User: both Khezu of 10234 (4U m10217) spawn at once in area 3; in 4U (played by the user) one Khezu in 3, it flees
  to 2 within ~20 s, the second comes later. Small monsters "do not fit at all". Khezu climbs the ceiling in 4U
  areas 2 and 4 (maybe more), in the port it even walks on walls.
- Spawn rounds (build_sunken_hollow_quest.py spawn_rounds_4u): GU setEmMain +8 = mRoundNo (C: cSetEmMainXML field
  names mRoundNo / mAngle / mPosX..Z; GU's two-boss quests set round 1 on the second, 44 of them, e.g. q10208, q625).
  4U: record byte +0xC = 1 only on the second record of 38 type-3 two-boss quests (C, all 4U quests); hunt-all (type
  8) quests put later waves in spawn list 1 (C). Round = rank of (list, +0xC) (S: 4U's reader not traced; matches the
  user's 4U play). Hunt-a-thons (one record, count 99): rounds 0, 1 (S). Now round 1: m10217 / m10420 / m10423 /
  m10813 (second of two), m10414 (second Seltas), m00609 (Khezu after Gendrome), the three Hunt-a-thons. Both at
  once as in 4U (+0xC 0, one list): m00408, m00610, m10837, m10216, m10320, m10410.
- Small monsters (esl_4u, replaces Stygian's sq.esl_gu for this package only; that shared writer is unchanged): GU
  record = 4U record field by field (S: value sets, see esl_4u), block k = area k + 1 with empty blocks 0 (C: all
  23051 GU records; 257 GU lists have gaps). The old writer put the AREA NUMBER into the count byte (area 1 -> 1, area
  10 -> 10), a / b fixed 1 / 0 and closed gaps (a list without area k shifted every later area down). Now 4U's count
  (255 -> 99), link, a, b. Species: every 4U species of the 48 quests has its GU form (4U "rock", em 84, m00313, is no
  monster). DEVIATION: 4U's second / third small-monster set (10 quests: m00303 m00306 m00309 m00401 m01023 m00307
  m00313 m10204 m10406 m10417) is not ported; GU's slots 2 / 3 belong to quests with a +0xA8 switch condition
  (q218 / q222 / q233 ...), 4U's switch condition is not traced.
- Khezu's ceiling in 4U (C, code): 0xc0b4c8 (stage, area) is a per-stage area table read by Khezu (0x7fedf4, sets
  enemy +0xca8 bit 31 for 1, bit 30 for 0 / 2) and Nerscylla (0x7a7a90); stage 2 = areas 4 / 5 / 6 -> 1 (Nerscylla's
  areas). Khezu's climb check 0x7fce48 compares a height value with 1200, lowered to 600 for stage 2 area 2 (and
  stage 4 area 5): 4U makes area 2's lower ceiling climbable for Khezu on purpose (S: the value read is a ceiling
  height; not traced further). 4U Khezu's stage-2 areas are 1 2 3 6 7 8 9 (emd, C): area 4 is not among them, so his
  climbing in 4U's area 4 is not on this map (or another numbering). Ours: GU sets its ceiling-area flag (enemy
  +0xba44 bit 6, 0x8f3c0) from mCeilingArea = [stage] ceiling_areas [2, 3] -> the same two of his areas. Open (G):
  how GU Khezu's ceiling / wall walking reads that flag or the collision; the wall walking needs the area it happened
  in.
- Test: 10234 one Khezu, the second after the first; Hunt-a-thons one at a time; small monsters per area as 4U.

## 20. In the core, each quest after its GU monsters' first GU quest (user 2026-11-08, package 0.2.0)
- User: the map and every quest with monsters become part of the core of the Shrouded Nerscylla + Tidal Najarala test
  core, in the ranks of GU's own quests (sections 13 / 14). A quest with a monster GU has appears only once the player
  has beaten that monster in GU's own quest, so GU's first meeting with it (the intro cutscene) is never taken away.
  All 48 quests go in: the 5 without a large monster (347 350 10133 10134 10235) never wait.
- Base (worktree Workspace/MH4U-sunkenhollow, branch wip/sunken-hollow-core, nothing committed): PR #17's tree
  f4373f1, then the Tidal + Nerscylla PR tree 643bc4e2 (412 files equal to MH4U-nerscylla), then 6bbdff4
  (cherry-pick -n) and the uncommitted Sunken Hollow state of 2026-11-04 (git apply of the main checkout's diff). Both
  sides changed 7 files (allocations.toml, module/build.py / gear.c / port.c / port.h, tools/alloc.py / portdata.py);
  the 4 conflicts were adjacent additions, resolved by keeping both.
- IDs: Monoblos took 1057 and Tidal Najarala 11453 first. Sunken Hollow's m01023 is now 1065 and m10918 is 11498 (the
  checked free runs 1056..1099 / 11497..11499, no GU file). append_after = shrouded_nerscylla: the block follows every
  monster's, so no quest index a save already holds moves.
- Rebuilt here: every one of the 451 files of the earlier build (main checkout, 2026-11-04) is byte-identical. The two
  renumbered quests equal their old files with the ID swapped back (questData +0xC and its 7 GMD names, questLink, GMDs,
  arc entries).
- GU's intro cutscenes (C, tools/quest_gates.py): table 0x15a06fc, 107 x 12 B {u8 kind, u8 event, u8, u8 area, u8,
  u8 at load, u16, u32 quest}. Kind 1 = boss demo, ev\%03d.arc (path builder 0x15339c category 68 kind 0, loader
  0x14fd80). The demo manager plays it in the running quest's area (0x14c7ec), once per save: bit k of the manager
  +0x64 is set after it played (0x14e4b8) and saved (0x14c5c8 / 0x14c628). The monster = the event scheduler's
  MonsterUnitConductor with mZakoFlg 0 (mGenus / mSpecies). Events 082 / 083 (in 713 / 906) are Valstrax's.
- Gates per monster (step gates, gates_sunken_hollow.py -> data file section QGAT; module/quest.c quest_unlocked_c,
  tested by tools/test_quest.py):
  | GU monster | gate (GU quest cleared) |
  |---|---|
  | Khezu | 323 The Shadow in the Mountains (village ★3, demo event 4) |
  | Gypceros | 339 Robbed Blind (village ★3, event 6) |
  | Gendrome | 212 Gendrome Roadblock (village ★2, event 9) |
  | Tetsucabra | 303 Tusked Tantrum (village ★3, event 38) |
  | Tigrex | 605 Tigrex by the Tail (village ★6, event 20) |
  | Congalala | 713 Research Team's First Rodeo or 10543 Pink Stink (no demo of its own) |
  | Kecha Wacha | 707 Enough Monkeying Around or 10408 Swing into Action (no demo) |
  | Nerscylla | 806 Primal Forest Arachnids or 10546 Web Sighting (no demo) |
  | Seltas | 703 Bug Appétit Encore or 10413 Bug Appétit (no demo) |
  | Deviljho | 1007 Deviljho Food Cake or 10610 Bedevil a Deviljho (no demo) |
  Without a demo: the first GU quest with the monster as the target (type 0 / 2, lowest stars, then ID), the village
  one or the hub one. Every boss record counts, the intruder too: Deviljho intrudes in the hub ★4 quests 10435, 10436,
  10445 and 10449, so these wait for hub ★6 (or village ★10). User 2026-11-08: Deviljho stays in them (as in 4U). Hub quests with a demo monster wait for its VILLAGE
  quest (the demos are village quests). Report: dump/converted/sunken_hollow/gates.json.
- Cleared check: GU's cleared map [0x1897f78]+0x42c at the quest's list index of [[0x188ad90]+0xb4], as 0x523da4. A
  gate the list does not hold counts as not cleared (0x523da4 would test bit 0). Log: "stage sunken_hollow quest N waits
  for GU quest G" / "... open: its GU quests are cleared", once per change.
- Hub loader cap (C): the loader step 0x3b7de8 stops quietly at 864 loaded questData. The hub has 814 GU + 31 of the
  monsters + Sunken Hollow's 31: module/build.py QUEST_LOAD_CAP 1024 (six immediates: allocation 0x3b7d58 / clear
  0x3b7d64, loader 0x3b7e70 / 0x3b7f84, release loops 0x3b6300 / 0x3b65f0). No other 864-based size found in main.
- Release: tools/release.py puts every [[stage]] package into the core zip (data file + RomFS; Scrimas on #14: the map
  as a shared resource, no zip of its own).
- Test folder: `New Project/Sunken Hollow Update` (core-1.8.0-sunkenhollow = the Nerscylla test core with the new
  exefs, sunken_hollow.bin and this package's RomFS; the monster packages 1:1 from the Nerscylla test folder).
- Test: the Sunken Hollow quests appear on their boards only with their gates cleared; log lines above; one quest per
  board (village / hub / G).

## 21. On the Desert Seltas core; GU's own "cutscene seen" bit (user 2026-11-10, package 0.3.0)
- User: build the update on the Desert Seltas test folder. Worktree `Workspace/MH4U-sunkenhollow-seltas`, branch
  wip/sunken-hollow-seltas, nothing committed: pr23-scrimas 42dc4c8, then the Desert Seltas working state of
  `Workspace/MH4U-seltas` (byte-equal copies, staged by path), then this package's own diff (tree 643bc4e2 -> section
  20's staged tree, 31 files, `git apply --3way`). #23 changed none of these 31 files since 643bc4e2. Conflicts in
  allocations.toml / module/build.py / module/port.c / tools/alloc.py, all adjacent additions: both kept.
  append_after = desert_seltas_queen (the block follows the Queen's quests). Rebuilt here: all 467 RomFS files and the
  old sunken_hollow.bin byte-identical to section 20's.
- User on the gates: not tied to a quest. GU plays a monster's cutscene to a hunter alone who has not seen it yet,
  however often its quest was cleared before (in multiplayer); use that flag. GU code (C, tools/quest_gates.py):
  - Every kind-1 entry k of table 0x15a06fc plays only in its own quest (loops 0x14c7b8 / 0x14cad8 compare the
    running quest [[0x188ad90]+0xe0], set from the questData, with the entry's quest, then the area), when
    [[0x18843f0]+0x63e] is 0 (0x227ba8; G: the "alone" test) and bit k of the demo manager's +0x64.. is clear.
    0x14e4b8 sets bit k after it played (when 0x3ae3b4 answers 1). Saved by 0x14c5c8 (save writer 0x3e75f8), loaded
    by 0x14c628 (0x6aa2ac: +0x64 / +0x68 / +0x6c from the save block +0x1c.., +0x74 from +0x28; +0x70 is not
    loaded there, so k < 96). The manager [0x18570d0] is made at boot with the other singletons (0x3d8b10 ->
    0x14c370; 124 B; destructors 0x14c484 / 0x14c4dc clear the pointer).
  - Every reader of the table that looks at kind-1 entries matches them by the running quest's ID (0x14c7b8,
    0x14cad8, 0x14cd64, 0x14cecc, 0x14fb50, 0x14fbec, 0x14fcbc; 0x14e534 clears bits by kind + quest), and
    [[0x188ad90]+0xe0] is the quest's own ID (questData +0xC for every GU quest). So a hub quest never plays a
    village quest's demo, alone or not (the user asked 2026-11-10).
  - The table names a village quest for each of this map's demo monsters (Khezu 4 / 323, Gypceros 6 / 339, Gendrome
    9 / 212, Tigrex 20 / 605, Tetsucabra 38 / 303); hub or permit quests only for others (10335, 11319, 11432 at
    load; the 40x01 deviant hunts). So these hub quests still wait for the village cutscene, as before.
- User's answers (2026-11-10): a monster without a cutscene counts once it has been slain or captured (any quest,
  alone or not): sUserInfo +0x72c hunts[] / +0x112 captures[] at its GU registry index (Congalala 121, Kecha Wacha
  53, Nerscylla 126, Seltas 61, Deviljho 34). The 5 Harvest Tours are open at once although each has an intruder
  (349 / 10131 Gendrome, 744 Seltas, 10445 Deviljho, 11137 Gypceros): main objective 7 (the Paw Pass Ticket the
  quest builder writes for 4U's tours; GU's 7 also covers its Hunt-a-thons, not ours), asserted = board_first.
- QGAT now {u32 quest, u32 n, 8 x {u32 kind, u32 value}}: kind 1 = demo k seen, kind 2 = registry index slain or
  captured; an unknown kind never holds, so the 11-08 data file (quest IDs in the kind field) keeps its quests hidden
  under this core, and this data file under the 11-08 core. 38 of 48 quests wait (gates.json). module/quest.c
  gu_demo_seen / gu_hunted; log "stage sunken_hollow quest N waits: GU intro cutscene K not seen yet", "... GU
  monster (registry index R) not slain or captured yet", "... open". tools/test_quest.py: 8 tests, all ok.
- How GU unlocks its own quests (C, read 2026-11-10 for the user's question "how does the base game do it"): the
  board asks 0x3b2174 -> 0x3d7e90, which runs the common script `script\check_quest_unlocked` (rCommonScript, type
  0x5f6a387f, in loc/arc/village/common.arc, also result.arc / title.arc). Format {f32 1.0, u32 n, n x {u32 index,
  u8 op, char a[] NUL, char b[] NUL}}; a rule = op 23, op 0e `[WORK0]` == quest (a run of IDs), 27, 26, conditions,
  a1 `[WORK1]` 1, 03. 1302 quest IDs have one. Conditions: op 41 N (a progress flag; S from the pattern: hub ★1 101,
  ★2 105, ★3 109, ★4 113, ★5 117, ★6 121, village flags such as 12 / 14 / 20 / 34 / 204), op 76 N (quest N cleared:
  e.g. 20002 after 323), `[HR]` compares, work variables. No condition reads a demo bit. GU's first hub quests of this
  map's demo monsters open with their hub star only (Khezu 10215 ★2: flag 105; Gypceros 10108 / Gendrome 10111 /
  Tetsucabra 10107 ★1: 101; Tigrex 10303 ★3: 109), all before their village demos, so GU itself does not keep the
  cutscene first in the hub; in the village the demo quest is the monster's first target quest.
- 0.3.1 (the user, 2026-11-10, after the two points above: "if the hub never shows the video, we need no rule
  there; having the monster in a vanilla quest is enough", then "für alle Monster"): the hub quests get no record and
  open with their hub star, as GU's own. gates_sunken_hollow.py asserts that GU has a hub quest with each of their
  monsters on the same star. Read from GU's unlock script: on each of those stars such a GU quest opens with the star
  alone, except Khezu on G4 (GU 11479 has its own flag 1392; GU offers Khezu from hub 2 on). 13 of 48 quests wait,
  all village: demos 4 / 6 / 9 / 38 (Tigrex has no village quest here), registry indexes 53 / 61 / 121 / 126
  (Deviljho only intrudes in hub quests). Module byte-identical to 0.3.0; sunken_hollow.bin 1112 B.
- Test folder `New Project/Sunken Hollow Update` (its 11-08 contents to the Recycle Bin): core-1.9.0-sunkenhollow =
  Desert Seltas' core-1.9.0-seltas with this exefs, sunken_hollow.bin 0.3.0 and the 467 files; the 9 monster
  folders 1:1 from `Desert Setlas + Desert Seltas Queen`; source snapshot MH4U-port-to-MHGU-1.9.0-sunkenhollow (the
  index, 448 files). Not played.

## 22. A map package on core 3.0.0 (2026-11-11, package 0.4.0; issue #14, the maintainer's PR #35)
The maintainer on #14 (2026-11-10): maps are packages now (maps/<map>/, copy speartip_crag), "core cannot contain
quests for non installed maps/monsters"; his PR #35 (core 3.0.0, section "For #14") replaces the `[[stage]]` entry: a
map package owns its stage alias (package.toml [stage] -> port_stages) and its Harvest Tours ([[tour]],
tools/tour4u.py, allocations.toml [[map]]). This branch is that PR (9b548b8) plus Sunken Hollow:
- **The map package** maps/sunken_hollow: package.toml kind = "map", gu_stage 13, folder 31, stage_4u 2, the same
  [stage] / [routes] / [behaviour] / [monsters_4u] as 0.3.1; build.py steps stage / ui / tours / stagename / pack. The
  83 map files of 0.3.1 (arcs, map_com, streams, area maps) come out byte-identical except map_com's gathering lists
  (below); the chT / chS area maps are GU's byte copies of the English ones (mapui4u2gu.zh_copies, 24 files).
- **Harvest Tours** (stars: GU's own precedent on the host; the maintainer decides, #14). GU's Primal Forest has three
  tours (C, GU questData +0x10 = 3 and +0x1F = 7 on stage 13): q722 Village 7*, q10402 Hub 4*, q11118 Hub G1*; 4U has
  a Sunken Hollow tour on each, built by tour4u on those templates:
  744 = 4U m704 (Seltas at minute 1, 100 %; subquest "Hunt a Seltas"; Deviljho twice at weight 0, left out: D7),
  10445 = 4U m10403 (50 %: Deviljho 55, Savage Deviljho 5, Gendrome 40, from minute 3 at 0 %), 11137 = 4U m10808
  (Gypceros at minute 1; subquest "Hunt a Gypceros"; Rajang at weight 0 left out). All 50 minutes. 4U's Low Rank tours
  m312 (Village 3*) and m10102 (Hub 1*) have no GU tour on the host and are left out; GU's own village 3* tours (q301,
  q302) have no intruder slot, so tour4u could not take one as m312's template anyway (C).
- **The other 45 quests** of 0.3.1, their unlock conditions (QGAT, tools/quest_gates.py), the hub cap 1024
  (QUEST_LOAD_CAP) and quest4u's supply-box kind 4 are not in this package: the maintainer decides where they go (#14,
  his D15). They stay in the 0.3.1 work (sections 20, 21). Quest 841 of that list is Heaven's Mount's Village 8* tour
  now (PR #35).
- **Core additions** PR #35 lacks, now fields of port_stage read through port_running_stage() (a map without them
  keeps GU's behaviour): routes (port.c route_c: GU monsters' area files -> the map's copies; its arguments untouched
  when a copy is not loaded), ceiling_areas (stage_ceiling_c), links (stage_direct_c), battle_sound_khezu
  (stage_khezu_sound_c), and area map records for up to 13 areas (PORT_STAGE_AREAS; 4 before). The 65 route records,
  the ceiling mask 0xc and the links table are the 0.3.1 build's, byte for byte.
- **The board name**: PR #35 takes a map's board name from a monster's [monster.append] stage_name (Stygian's for
  Heaven's Mount); no monster names Sunken Hollow yet, so the map has a data file of its own: allocations.toml [[map]]
  append = {stage_name = 1} (tools/alloc.py map_data), maps/sunken_hollow/gen/sunken_hollow.bin (TXTA questMessage 121
  = 4U's mapName[2] "S. Hollow"; em_id 0), shipped in the core zip with the monsters' (tools/release.py), loaded in data
  slot PORT_N + k (port.h PORT_DATA_N, port_data_names; gear.c appends its TXTA after the monsters'). Chinese 地底洞窟 (4G's
  kanji, as 天空山). When a monster of the map names it later, the [map.append] goes (tools/alloc.py refuses both).
- **Gathering** by the maintainer's rule (Phase 5 "Gathering"): 4U-only items -> the GU item of the same type, icon and
  colour, nearest rarity and price (build_sunken_hollow.py ITEM_SUBSTITUTES: Stam Nectar: Water / Stamina+ Nectar ->
  Heavy Jelly, Nectar: Water+ -> Water Ambrosia, Speed Nectar: Water+ -> Speed Jelly+, Glueglopper -> Blossom
  Cricket); Sulfur Crystal has none (GU's items of its icon and colour are account / special items) and is dropped,
  its share to the likeliest entry, as Gossamite Ore.
- **Texts**: the tours in GU's 7 languages; chT / chS = the maintainer's Heaven's Mount tour translations with the map's
  name (the same English template, checked by its hash), GU's own Chinese monster names for the small monsters and
  subquests (C: GU monsterName_chT / _chS).
- **Smaller**: paths.gen(map), portdata.pack / version for a map, translate.needed reads map_data, tools/alloc.py
  accepts a map required by a bundle only (the Harvest Tours card brings Sunken Hollow, no monster requires it yet).
- **Checked** (2026-11-11): tools/alloc.py 11 monsters OK; module builds (1113568 B); ci_compile 112 C files;
  translate check 0 missing / stale, 0 unseen glyphs; against a build of PR #35 as it is: every one of its 259 patch
  places is in ours (243 same bytes, 16 module addresses +524 / +552), plus our 3 hooks; icon atlases identical.
- Not played. Open: the tours' stars and the 45 quests (the maintainer); Berserk Tetsucabra requires the map (its own
  PR); **before a monster with quests on two maps ships** (Berserk Tetsucabra: Sunken Hollow and the Volcanic Hollow),
  route_c / stage_ceiling / stage_direct / stage_khezu_sound must also check the running quest's stage (they use
  port_running_stage(), which names the monster's map for every quest of it; PR #35's own alias hooks compare the stage).

## 23. On main c8d8f85 with Berserk Tetsucabra (2026-11-22, package 0.4.1)
- Rebased from 9b548b8 (PR #35) onto main c8d8f85 (v3.0.0 + 22 commits): 25 of 31 files applied clean, 6 merged by
  hand (both sides additions: allocations quests pool + comment, module/build.py MID_EXIT, module/port.c port_guest +
  route_c, porting-guide lessons, the zh_CN / zh_TW tour keys).
- Supply rockets (issue #47, stage4u2gu.py "Supply rocket"): 4U m02's whole-map records hold a per-area point (24-B
  records, s16 x / y / z at +0x12, as maps/heavens_mount wholemap_4u): areas 1..9 take it, areas 0 / 10 have (0, 0, 0)
  and take rocket_spot (build_sunken_hollow.py wholemap_points_4u; the build log lists the points).
- [[map]] append_after = desert_seltas_queen: the tours follow the last shipped entry's quests (Desert Seltas shipped
  in v3.0.0; after shrouded_nerscylla they would have moved its quests' list indexes, module/quest.c).
- The map's GU monster data only on its own stage: a monster with stage_alias gets the map for every quest
  (port_running_stage), and Berserk Tetsucabra's 11254 plays on GU's Volcanic Hollow (stage 12). module/port.c
  port_running_alias = port_running_stage while the quest's stage (byte [[0x188ca48]+0x48], C: 0x503758..0x503760, the
  stage the stage requests use) is the map's gu_stage; route_c, stage_ceiling, stage_direct and stage_khezu_sound use
  it (stage_path already compares the requested stage).
- Hub count: 814 GU + 42 ported hub quests = 856 of the loader's 864 (section 21, the maintainer looks for a way).
- Open for the PR: tools/routes4u.py and monsters/desert_seltas/tools/routes_seltas.py (now also Heaven's Mount's) read
  the same 4U data (emd words 14 / 15 / 17, EMC routing): one shared reader.
- CORRECTION of section 19 ("Khezu's ceiling in 4U"): 4U 0xc0b4c8 (stage, area) and the enemy+0xca8 bits 30 / 31 it sets
  are the MEF ground condition bits (b0 30 / 31 of motion effects, the component's ground code 0x3934b8; notes/
  porting-guide.md "MEF byte 0 gates the post", monsters/black_gravios/module/em005_01_fx.c ground_bits), not a ceiling
  table (C: the same values, stage 2 areas 4 / 5 / 6 -> bit 31). What decides Khezu's ceiling in 4U stays the height test
  0x7fce48 (S); our ceiling_areas come from his no-take-off list (emd word 16), unchanged.

## 24. With Black Diablos and Blue Yian Kut-Ku on v3.1.1 (2026-11-29, package 0.4.2, the map only)
- 0.4.2: the map files byte-equal to 0.4.1; requires_core 3.2.0 (its stage hooks ship first in 3.2.0: 0.4.1 said
  3.0.0, a core that never had them); its data file repacked with the version. The tours lead their star boards as
  GU's own tours do (module/quest.c tour_board_c: the user, 2026-11-29, "vorne bei den andern Touren").
- The tour list position follows Blue Yian Kut-Ku's 3 quests (737, 10450, 11255; [[map]] append_after): nothing of
  it is shipped yet, so no saved index moves.
- The user, 2026-11-29: Sunken Hollow with its Harvest Tours goes into the Black Diablos / Blue Yian Kut-Ku PR, no
  other monster, no Berserk Tetsucabra; everything else noted for later (below).
- Taken from the 0.4.1 work (Workspace/MH4U-sh-berserk, staged on c8d8f85): the 31 files of the map (the 0.4.0 set),
  25 applied clean on v3.1.1 (5276bae) + the Black Diablos work, 5 merged by hand without their Berserk parts
  (allocations.toml, lang/zh_CN + zh_TW, module/build.py, notes/porting-guide.md). Left out of shared files: the
  Berserk entry and its quest IDs 11141 / 11254, its hooks and MID_EXITs, its b0gate port, its hooks inside Desert
  Seltas' / Tidal Najarala's / Tigerstripe's shared hook functions, tools/gate4u.py's PORTS row, its Chinese texts.
- [[map]] append_after = blue_yian_kut_ku: the tours follow the last entry's quests (G-rank Crimson Fatalis shipped in
  v3.1.0 after the Desert Seltas Queen; after desert_seltas_queen they would now move its quests' list indexes).

### Left for later (to add in their own PRs)
- **Berserk Tetsucabra 0.2.0** (Workspace/MH4U-sh-berserk, monsters/berserk_tetsucabra, its notes/plan.md): needs new
  IDs, as G-rank Crimson Fatalis and Black Diablos took its old ones (registry 150, items 3063..3066, name_entry 223,
  ui_icon 210, notes_entry 134; check every one with tools/alloc.py), its quests 11141 (hub G1 on this map, a
  Tetsucabra intrudes) and 11254 (hub G2, GU's Volcanic Hollow), its core hooks (module/build.py berserk_*, b0gate
  em066_01_b0port, the shared hooks in seltas_shots.c / em068_01_fx.c / em067_01_moves.c), its Chinese texts (their
  keys now clash with Black Diablos': HN_MonsterListMsg.232, itemData.6126..: renumber with its new IDs), its own
  port-request issue (README roadmap). Not played since its user tests 1 + 2 (2026-11-22).
- **The other 45 quests of 0.3.1** (vanilla GU monsters on this map, their gates QGAT, the maintainer's D15): the 0.3.1
  work is Workspace/MH4U-sunkenhollow-seltas (sections 20, 21). The gate machinery is core now (tools/quest_gates.py,
  quest.c gate_open, per monster package: a stage package's QGAT would need the map's data file slot, port_data_names).
- **Roadmap monsters with 4U quests on this map**: Red Khezu, Purple Gypceros, Emerald Congalala, Pink Rathian (Great
  Jaggi: the other project).
- 4U's Low Rank tours m312 (Village 3*) / m10102 (Hub 1*): no GU tour on the host to template (section 22).
- tools/routes4u.py vs monsters/desert_seltas/tools/routes_seltas.py: one shared 4U route reader (section 23).
- The crystal translucency (section 18): not compared with 4U.
