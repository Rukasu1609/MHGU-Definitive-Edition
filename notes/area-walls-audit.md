# Area-walls audit: does a monster walk against a wall before an area change? (2026-12-13)

Scope: every ported monster and every monster on a ported map, on every map the mod routes it on by 4U's area
moves (tools/leave4u.py PORTS + MAP_ALIASES, built with `GOG_DEFINES=BQ_AREA3`). Method: the porting guide's "How a
monster leaves an area: read the ACTIONS after a point" (5 steps), now automatic in `tools/leavecheck.py`, plus a
floor test of every built exit point and route step against the map's own floor collision (scratch tool, results
below). Marks: C = read in 4U / GU code or data, S = strong, G = guess.

## 1. Matrix

29 data entries, 88 places (4U em x map), 966 hops, 3,864 hop-states (normal / weakened x own leave / passing).

| entry | places (GU id, map folder, 4U em, 4U stage) |
|---|---|
| apex_deviljho | 32b m13 em113 st3 |
| apex_diablos | 307 m05 em119 st17; 307 m32 em119 st18 |
| apex_gravios | 305 m13 em115 st3 |
| apex_rajang | 317 m11 em112 st1 |
| apex_seregios | 34d m05 em122 st17 |
| apex_tigrex | 320 m31 em121 st2 |
| apex_zinogre | 339 m30 em114 st5 |
| ash_kecha_wacha | 141 m11 em090 st1; m13 st3 |
| azure_rathalos | 102 m30 em004 st5; m12 st15 |
| battlequarters (area 3) | 17 em019, 317 em112, 18 em031, 118 em082, 20 em011, 320 em121, 4d em088, 34d em122 (m28, st19) |
| berserk_tetsucabra | 142 m31 em091 st2; m12 st15 |
| black_diablos | 207 m05 em100 st17; m32 st18 |
| black_gravios | 105 m12 em041 st15; m13 st3 |
| blue_yian_kut_ku | 108 m11 em008 st1 |
| desert_seltas | 14c m31 st2, m05 st17, m11 st1, m32 st18 (em094) |
| desert_seltas_queen | 145 m05 st17, m11 st1, m32 st18 (em095) |
| dunes_night | 1 em001, 7 em099, 11 em105, 13 em107, 17 em019, 45 em026, 46 em027, 4c em025, 4d em088 (m32, st18) |
| emerald_congalala | 115 m31 em018 st2; m11 st1 |
| heavens_mount | 1 em001, 2 em002, 15 em017, 17 em019, 20 em011, 2b em042, 52b em043, 39 em048, 45 em026, 47 em097, 4c em025, 4d em088 (m30, st5) |
| monoblos | 107 m05 em101 st17; m32 st18 |
| pink_rathian | 101 m31 st2, m30 st5, m05 st17, m32 st18 (em003) |
| plum_daimyo_hermitaur | 113 m05 em108 st17 |
| purple_gypceros | 109 m31 em010 st2; m13 st3 |
| red_khezu | 103 m31 em037 st2; m14 st4 |
| shrouded_nerscylla | 146 m05 em096 st17; m32 st18 |
| stygian_zinogre | 139 m30 st5, m12 st15, m14 st4 (em049) |
| sunken_hollow | 1 em001, 3 em036, 9 em009, f em013, 15 em017, 17 em019, 20 em011, 2b em042, 52b em043, 41 em020, 42 em021, 46 em027, 4c em025 (m31, st2) |
| tidal_najarala | 144 m14 em093 st4 |
| tigerstripe_zamtrios | 143 m05 em092 st17 |

Not in scope: great_desert (Dah'ren's ship arena) and speartip_crag (Dalamadur's arena) carry no area moves.

## 2. What leavecheck now checks (new, C for the rule's parts)

For every own point the port walks to (leave4u's walk target, and the AR4W pre-points), every 4U trace of the
hop-state is read from that point to the next target op. Each action's code is found through its class's action
dispatcher (vtable slot 44, the category's jump table) and asked whether it reaches 4U's passed-target test 0x92dd04
within two calls (it GOES to the target). Validated on Gypceros 2/27, 2/32, 3/8 (go) and 2/7, 3/54, 3/60 (do not).
The first going action must be a category-2 one (a walk), or a `16 00` CASE (ground distance within range, 0x9505e8
-> 0x92b50c kind 22: already there) must come first. Anything else prints OPEN. Classes the tool cannot name (no DTI
name: Tetsucabra em021 / em091, Zamtrios / Najarala em092 / em093, Gravios em041 / em115, Gendrome em013) take
category 2 = walk (S) and are printed as notes.

Walks read per class (C): Rath class 2/7, 2/23 (3/9 flies), Seregios 2/23 (3/9 flies), Rajang 2/26 (3/57, 3/58
leap), Khezu 2/11, Gore Magala 2/47, Tigrex 2/44, Congalala 2/59 (3/3, 3/58 leap), Seltas 2/9; Tetsucabra / Zamtrios
2/32 (S, class unnamed).

## 3. Findings

| # | map, hop | monster | what was wrong | 4U evidence | fix | mark |
|---|---|---|---|---|---|---|
| 1 | Dunes (night, m32) and Dunes (day, m05), area 5 -> 4, normal and weakened | Seregios (dunes_night, em088) and Apex Seregios (apex_seregios, em122) | walked toward own point 8 = (8090, 20000, 2400): no floor under it at all, so it walked to the edge of area 5 and waited there until GU's fallback | g1 s74: own point 0 (y 20000), `73 00` CASE 12 -> own point 8 + flight 3/9; ELSE -> route 0 (own points 3 -> 2 on the ground), 3/1, own point 0, 3/33 3/20, own point 8, 3/9. 3/9 = 0x8a37d4 reaches 0x92dd04 (flies TO the point). Op 0x73 = switch kind 19 (op table 0x94fac0 -> 0x9530f8, 0x92b8e4): |target y - own y| <= 100 * case: with own point 0 (y 20000) as the target CASE 12 cannot hold while it stands on any floor (highest floor of every map the mod routes on: 8565) | tools/leave4u.py SKY_Y: an own point at y >= 15000 is never a walk target (walk_pos); op 0x73 decided as ELSE when its target is such a point. Not FLY_TO for 3/9: on Heaven's Mount Seregios walks (2/23) to its points before 3/9, FLY_TO would have dropped those 12 walks (tried, compared, undone). Now: it walks 4U's route 0 on the ground (own points 3 -> 2, both on the floor, checked; AR4U exit = route step 0 (-1111, -455, 3751), way fly-in, new AR4W record), takes off and flies to area 4. Section compare before / after over all 29 entries: only these two records (dunes_night, apex_seregios) changed | C (S that it stands on a floor when the leave starts) |

No other hop of the 3,864 walks to a point 4U reaches otherwise (leavecheck: see section 5).

## 4. Floor test of every built exit and route step (scratch tool, 305 points)

48 points not within 300 of a floor below them. All read; none other than finding 1 is a walk into a wall:

- Route steps count as reached on the ground plane as in 4U (module/area4u.c, 0x954098..0x95410c, y term 0), so a
  step high above or below the floor is reached all the same: Desert Seltas (m11) 4 -> 2 / 4 -> 7 / 4 -> 8 / 7 -> 4 /
  9 -> 4, Seltas (Heaven's Mount) 3 -> 1 / 3 -> 5 (y 6000), Daimyo / Plum Daimyo 4 -> 1 / 4 -> 3, Ash Kecha Wacha
  4 -> 2 / 4 -> 9: 4U's own steps, walked the same way in 4U (C for the data, S for the same ground).
- Step 0 of a dig or jump route is not walked (the exit is the dig / jump step): Daimyo / Plum 1 -> 2, 2 -> 1,
  Stygian Zinogre (m12) 2 -> 8, 6 -> 8, 7 -> 1, Ash Kecha Wacha (Sunken Hollow) 7 -> 1, 7 -> 4 (C, records way 2 / 4).
- Heaven's Mount area 8 (the nest), Rathian / Rathalos / Pink / Azure / Seregios 8 -> 3: no floor in area 8's floor
  collision at all (only the area's props hold the nest floor, not in g00). 4U walks there (2/7, C). Not testable
  with the floor files; OPEN for a test (no sign of a wall).
- Congalala, Heaven's Mount 3 -> 1: its exit lies 463 above the floor; GU's arrival test allows 300 height (GU
  0x97620). OPEN (S): it may stand there until the 900-frame fallback. Not changed: 4U's point, no 4U way to change it.
- Plum Daimyo Hermitaur, Dunes (day) 3 -> 1 and 3 -> 4: route step 3 (-2742, -940, 2820) lies just past the floor
  edge of GU's area 3 (floor 300 east). 4U starts at the first step it can see (exit first), so step 3 is taken only
  when steps 0..2 are hidden; then it walks to the floor edge and goes on after 300 frames (STEP_STALL). OPEN (S), not
  changed: 4U's own step; GU's m05 floor may be cut a little shorter than 4U's m17 there (not checked: no 4U floor
  reader).
- Desert Seltas m11 7 -> 8 and 4 -> 8 exits (way 0 = GU's own move: the point is not used).

## 5. Check runs

`GOG_DEFINES=BQ_AREA3 python tools/leavecheck.py` (2026-12-13, after the fix): 0 step scripts open, 0 own points
open (before the fix: Seregios / Apex Seregios 5 -> 4, normal and weakened, the only real finding; the first run's
pre-point lines for Khezu / Red Khezu / Desert Seltas were points the port does not walk to: the check now reads only
leave4u.pre_points). Packages changed: dunes_night 0.2.3, apex 0.0.8 (apex_seregios). hookcheck, ci_compile,
fncheck, check_repo --all, alloc: ok; release.py check: only "module built with -DBQ_AREA3" (the test build).
Not played.
