# 4U quest batch: placement

213 4U quests (191 GU monsters only -> the new shared package `quests`; 22 with a ported monster -> that monster's
package). Generated 2026-12-18 from the 4U quest files and GU's boards; numbers and monster names only.

## Rule

- Place: 4U caravan (below 10000) -> GU village; guild and event -> GU hub.
- Rank kept: 4U caravan ★1-6 Low, ★7-10 High; guild / event ★1-3 Low, ★4-7 High, ★8-10 G1-G3. GU village ★1-6
  Low, ★7-10 High (GU's village quests sorted by their rank class: ★6 class 3 counts as High); hub ★1-3 Low,
  ★4-7 High, G1-G4.
- Star (placement v2, the maintainer, 2026-12-18, after a community report): a 4U quest goes where GU has the
  matching quest, 4U's star number kept (caravan N -> village N, guild / event N -> hub N, G★1 / G★2 / G★3 -> G1 /
  G3 / G4: a 4U ★10 solo sits with GU's ★10 solo). It moves only where GU has not opened the map or one of its
  monsters on that board by that star, or has no record of a boss at that star to take stat rows from: then to the
  nearest star where it has (the higher one on a tie). Village ★6 reads as Low Rank to players: no High Rank quest
  there. The quests with a ported monster keep their owner's variant rule. Before v2: where the quest's 4U star sat
  among that species' 4U stars, mapped onto GU's stars of the species (it put 4U ★10 solos on village ★6).
- ID: a free ID (no GU file, no quest_group entry, not in the event catalog, in no allocations / package.toml) of
  the star's block, else the nearest block of the same rank (`moved`: the core lists it at its questData star).
- Stat rows: the frenzy package's rule. Each boss scaled by the 4U ratio of this quest's rows to the species' plain
  (single-boss) 4U quest at the nearest star (`ref`; `self` = this quest, ratio 1.0, GU's own rows), on GU's record
  of the species at that star, never below it.
- Dropped: m62103 (4U stage 21, not ported); rank gaps m60135 (Oroshi Kirin, High Rank), m00406 m00514 (Zamtrios),
  m00510 (Seltas Queen), m02614 (Teostra), m02625 (Kushala Daora), m02627 (Rajang): village Low Rank, where GU has
  these species only in its ★6 High Rank class (the frenzy port left m00514 out for this reason).
- Star check (2026-12-18): the quest's GU star must hold a regular GU record (hunt / capture / multi-monster quest,
  no aura) of each boss in that place's rank class. Moved to the nearest such star: m00714 m00716 m00807 (village
  ★7 -> ★8), m00823 m00824 (★7 -> ★9), m00901 (★7 -> ★10), m01013 (★10 -> ★9), m01006 m01007 m01015 m01016 (★10
  -> ★6 class 3, where GU keeps its village High Rank Gold Rathian / Silver Rathalos / Chameleos), m10506 (hub ★6 ->
  ★5), m60229 (G3 -> G4); by the same rule m00820 (★7 -> ★9), m10831 (G1 -> G2), m10904 (G2 -> G3),
  m10918 (G3 -> G4). Rank gaps dropped: m00209 m00623 (no village Low Rank Seltas in GU), m01019 (Furious
  Rajang: GU's only village one is a ★10 class-5 quest). The maintainer, 2026-12-18.
- Left out 2026-12-18 (the maintainer): the 6 Everwood quests m01550 m01650 m00714 m00906 m01015 m01024. Each runs
  on its own 4U chain of pieces, so each would need its own chain map package (as everwood_kirin, ~128 MB each)
  and 4U's stage-13 area behaviour of Yian Garuga, Velocidrome, Chameleos and Diablos. Their rows and IDs stay.
- The 22 with a ported monster (2026-12-18): built into their owner's package (quests.toml `owner`,
  `build_quests4u.py --package`; m60011 by Dah'ren Mohran's own builder). m60228 (three Plum Daimyo Hermitaur, hunt
  all) moved G1 -> G2: GU has no G1 hunt-all quest to build it on; G2's q11241 is on the Arena too (the maintainer).
- m62212: 4U em 79 is White Fatalis (the maintainer, 2026-12-18; 4U names it Fatalis like em 77 / 78).
- Dropped 2026-12-18: m01022 (village High Rank, Chaotic Gore Magala: 4U names em97 like Gore Magala, its quests
  break the right and left wingarm apart; GU has Chaotic Gore Magala in no village quest).
- Dropped after release (6.1.0-pre.1; community report, the maintainer, 2026-12-18): the 26 Low Rank quests on
  Ancestral Steppe, Volcanic Hollow, Primal Forest and Frozen Seaway. GU opens these maps in High Rank only: its first
  quests there are village ★6 rank class 3 and hub ★4 (C, v1.4 RomFS). m00407 m00412 m00502 (village ★3), m00411
  m00414 m00417 (★4), m00410 m00515 (★5), m00501 m00604 m00618 m00626 m02602 (★6), m10116 m10210 (hub ★1), m10212
  m10213 m10215 m10219 (★2), m10301 m10302 m10306 m10308 m10313 m10316 m10317 (★3). Their package.toml [[quest]]
  tables stay with `dropped = true`, so every later quest keeps its list index (a player's cleared bit). The Sunken
  Hollow quests stay: a 4U map GU does not have, which only borrows the Primal Forest's stage number.
- Curated after release (placement v2, the maintainer, 2026-12-18): a quest stays when it adds something GU's own
  quests do not (a frenzied or Apex monster, a ported monster, a monster combination GU lacks, a species on a map or
  rank where GU never puts it, a ported 4U map, a size outside 80..150 %, another objective than hunt / capture). A
  solo that repeats another kept one (same monster, map and rank) keeps the most special one. Dropped (`dropped =
  true`), plain hunts GU already has: m00601 m00701 m00715 m00807 m00824 m01027 m01005 m01013 m60138 m10517 m10720
  m10725 m60123 m62104 m10508 m10518 m10523 m10524 m10531 m10702 m10703 m10507 m10605 m10701 m60201 m60227 m60229
  m11008 m11015 m11026 m11033 m11034 m60212 m60214. Repeats (the one kept): m00303 (m00612) m00509 (m00624) m10411
  (m60120) m60128 (m10711) m60129 (m10710) m10705 (m10716) m62205 (m10834) m11003 (m62211) m11029 (m11001).
- Moved by v2 (same IDs): village ★7 -> ★9 m00819; ★10 -> ★9 m00903; ★6 -> ★10 m01006 m01007 m01016 (rank class 5,
  next to GU's own ★10 solos q1012 / q1013 / q1045, whose rows they take: GU has no village class-3 record of these
  three); hub ★6 -> ★5 m60102 m60134 m10510, ★7 -> ★5 m10509; G1 -> G2 m10826 m60226 m60251 (GU's G-rank Frozen Seaway
  and Arena start at G2); G4 -> G3 m60240 m10911. m60003 (half-size Yian Kut-Ku, Arena) stays hub ★2 although GU's hub
  has no Low Rank Arena quest (the maintainer: the Arena was not one of the four maps); m60235 stays G3 (GU's G-rank
  Sanctuary starts at G4, with no Gore Magala there).
- Moved by the maintainer after the first test (2026-12-19, same IDs): village ★5 -> ★3 m00612; ★10 -> ★7 m01017
  m01023 (m01017's two Iodromes: GU has no Iodrome on village ★7, so quests.toml rows_from q735, GU's ★7 High two-boss
  hunt of that tier, 20/35/13). Board places (package.toml board_after): m00306 right after GU's key quest 339, before
  340; m62212 just before GU's White Fatalis quest 11457, after 11456: 11457 is the last regular quest of GU's list, and
  a quest anchored on it waits behind GU's Prowler quests (IDs from 100000; module/quest.c tour_board_c skips IDs from
  20000).

## Boards

| Board | Quests |
|---|---|
| Village ★2 | 1 |
| Village ★3 | 2 |
| Village ★4 | 0 |
| Village ★5 | 1 |
| Village ★6 | 2 |
| Village ★7 | 5 |
| Village ★8 | 6 |
| Village ★9 | 5 |
| Village ★10 | 6 |
| Hub ★1 | 2 |
| Hub ★2 | 2 |
| Hub ★3 | 3 |
| Hub ★4 | 7 |
| Hub ★5 | 7 |
| Hub ★6 | 7 |
| Hub ★7 | 17 |
| Hub G1 | 6 |
| Hub G2 | 8 |
| Hub G3 | 6 |
| Hub G4 | 23 |

## Quests

| 4U | Group | 4U ★ | GU board | GU ID | Map | Package | Bosses: 4U stars -> GU stars | Ref |
|---|---|---|---|---|---|---|---|---|
| m00309 | caravan | 3 | Village ★2 | 238 | alias sunken_hollow | quests | Gendrome: [3, 4, 6] -> GU [2, 3, 4, 5, 6] | self |
| m00303 | caravan | 3 | Village ★3 (dropped) | 344 | alias sunken_hollow | quests | Tetsucabra: [3, 6] -> GU [3, 4, 5] | self |
| m00306 | caravan | 3 | Village ★3 | 345 | alias sunken_hollow | quests | Gypceros: [3, 4, 6] -> GU [3, 5, 6] | self |
| m00407 | caravan | 4 | Village ★3 (dropped) | 346 | GU 14 F.Seaway | quests | Lagombi: [4, 5] -> GU [3, 4, 6] | self |
| m00412 | caravan | 4 | Village ★3 (dropped) | 347 | GU 14 F.Seaway | quests | Khezu: [4, 5, 6] -> GU [3, 4, 5] | self |
| m00502 | caravan | 5 | Village ★3 (dropped) | 350 | GU 12 V.Hollow | quests | Iodrome: [5, 6] -> GU [3, 4, 5, 6] | self |
| m00411 | caravan | 4 | Village ★4 (dropped) | 444 | GU 13 P.Forest | quests | Najarala: [4, 6] -> GU [4, 5, 6] | self |
| m00414 | caravan | 4 | Village ★4 (dropped) | 445 | GU 11 Steppe | quests | Rathian: [4, 6] -> GU [4, 5, 6] | self |
| m00417 | caravan | 4 | Village ★4 (dropped) | 450 | GU 13 P.Forest | quests | Rathian: [4, 6] -> GU [4, 5, 6] | m00414 |
| m00410 | caravan | 4 | Village ★5 (dropped) | 524 | GU 13 P.Forest | quests | Gypceros: [3, 4, 6] -> GU [3, 5, 6] | self |
| m00511 | caravan | 5 | Village ★5 | 526 | alias heavens_mount | quests | Rathalos: [5, 6] -> GU [5, 6] | self |
| m00515 | caravan | 5 | Village ★5 (dropped) | 527 | GU 12 V.Hollow | quests | Rathalos: [5, 6] -> GU [5, 6] | m00511 |
| m00612 | caravan | 6 | Village ★3 | 528 | alias sunken_hollow | quests | Tetsucabra: [3, 6] -> GU [3, 4, 5] | self |
| m01550 | caravan | 5 | Village ★5 | 529 | Everwood (chain per quest) | quests | Yian Garuga: [5] -> GU [5] | self |
| m00501 | caravan | 5 | Village ★6 (dropped) | 650 | GU 11 Steppe | quests | Gore Magala: [3, 4, 5, 6] -> GU [6] | self |
| m00508 | caravan | 5 | Village ★6 | 652 | alias heavens_mount | quests | Rathalos: [5, 6] -> GU [5, 6]; Zinogre: [5, 6] -> GU [6] | m00511, m00509 |
| m00509 | caravan | 5 | Village ★6 (dropped) | 653 | alias heavens_mount | quests | Zinogre: [5, 6] -> GU [6] | self |
| m00601 | caravan | 6 | Village ★6 (dropped) | 654 | GU 16 Sanctuary | quests | Shagaru Magala: [6] -> GU [6] | self |
| m00604 | caravan | 6 | Village ★6 (dropped) | 655 | GU 11 Steppe | quests | Rathian: [4, 6] -> GU [4, 5, 6]; Rathalos: [5, 6] -> GU [5, 6] | m00414, m00620 |
| m00618 | caravan | 6 | Village ★6 (dropped) | 656 | GU 13 P.Forest | quests | Najarala: [4, 6] -> GU [4, 5, 6] | self |
| m00624 | caravan | 6 | Village ★6 | 657 | alias heavens_mount | quests | Zinogre: [5, 6] -> GU [6] | m00622 |
| m00626 | caravan | 6 | Village ★6 (dropped) | 658 | GU 13 P.Forest | quests | Gore Magala: [3, 4, 5, 6] -> GU [6] | self |
| m01650 | caravan | 6 | Village ★6 | 659 | Everwood (chain per quest) | quests | Kirin: [6] -> GU [6] | self |
| m02602 | caravan | 6 | Village ★6 (dropped) | 660 | GU 12 V.Hollow | quests | Brachydios: [6] -> GU [6] | m00603 |
| m00701 | caravan | 7 | Village ★7 (dropped) | 731 | GU 5 Dunes | quests | Daimyo Hermitaur: [7] -> GU [6, 7, 8, 9] | self |
| m00709 | caravan | 7 | Village ★7 | 739 | GU 13 P.Forest | quests | Gypceros: [7, 10] -> GU [6, 7, 8, 9, 10]; Congalala: [7] -> GU [7, 8, 10] | m01023, - |
| m00710 | caravan | 7 | Village ★7 | 741 | GU 13 P.Forest | quests | Kecha Wacha: [7] -> GU [7, 8, 9, 10] | self |
| m00711 | caravan | 7 | Village ★7 | 742 | alias sunken_hollow | quests | Tetsucabra: [7] -> GU [7, 8, 9, 10] | self |
| m00714 | caravan | 7 | Village ★8 | 743 | Everwood (chain per quest) | quests | Velocidrome: [7] -> GU [6, 8, 9, 10] | self |
| m00715 | caravan | 7 | Village ★7 (dropped) | 746 | GU 5 Dunes | quests | Cephadrome: [7] -> GU [7, 8, 9] | self |
| m00716 | caravan | 7 | Village ★8 | 747 | GU 13 P.Forest | quests | Nerscylla: [7] -> GU [7, 8, 9, 10] | self |
| m00807 | caravan | 8 | Village ★8 (dropped) | 748 | GU 14 F.Seaway | quests | Zamtrios: [8, 10] -> GU [6, 8, 9] | self |
| m00819 | caravan | 8 | Village ★9 | 749 | GU 11 Steppe | quests | Seltas Queen: [8, 9] -> GU [6, 9, 10]; Seltas: [8, 9] -> GU [6, 7, 9, 10] | -, - |
| m00820 | caravan | 8 | Village ★9 | 750 | alias dunes_night | quests | Tigrex: [8, 10] -> GU [6, 9, 10] | self |
| m00823 | caravan | 8 | Village ★9 | 751 | alias heavens_mount | quests | Zinogre: [8, 9] -> GU [6, 9, 10] | self |
| m00824 | caravan | 8 | Village ★9 (dropped) | 752 | GU 12 V.Hollow | quests | Rathalos: [8, 9] -> GU [6, 9, 10] | self |
| m00901 | caravan | 9 | Village ★10 | 753 | alias dunes_night | quests | Seregios: [9, 10] -> GU [6, 10] | self |
| m00802 | caravan | 8 | Village ★8 | 846 | GU 14 F.Seaway | quests | Khezu: [8, 10] -> GU [8, 9, 10] | self |
| m00808 | caravan | 8 | Village ★8 | 847 | GU 13 P.Forest | quests | Iodrome: [8, 10] -> GU [8, 9, 10]; Seltas: [8, 9] -> GU [6, 7, 9, 10] | m01017, - |
| m00811 | caravan | 8 | Village ★8 | 848 | alias heavens_mount | quests | Rathian: [8] -> GU [6, 8, 9, 10] | self |
| m00814 | caravan | 8 | Village ★8 | 849 | GU 13 P.Forest | quests | Najarala: [8] -> GU [8, 10] | self |
| m00821 | caravan | 8 | Village ★8 | 850 | alias dunes_night | quests | Rathian: [8] -> GU [6, 8, 9, 10] | m00811 |
| m00822 | caravan | 8 | Village ★9 | 912 | GU 13 P.Forest | quests | Gravios: [8, 9] -> GU [9, 10] | self |
| m00906 | caravan | 9 | Village ★9 | 942 | Everwood (chain per quest) | quests | Yian Garuga: [9] -> GU [6, 8, 9, 10] | self |
| m01027 | caravan | 10 | Village ★9 (dropped) | 944 | GU 14 F.Seaway | quests | Zamtrios: [8, 10] -> GU [6, 8, 9] | self |
| m00903 | caravan | 9 | Village ★9 | 1066 | GU 13 P.Forest | quests | Zinogre: [8, 9] -> GU [6, 9, 10]; Gravios: [8, 9] -> GU [9, 10] | m00823, m00822 |
| m01005 | caravan | 10 | Village ★10 (dropped) | 1067 | GU 9 Arena | quests | Brachydios: [9, 10] -> GU [6, 10] | self |
| m01006 | caravan | 10 | Village ★10 | 1075 | alias tower_summit | quests | Gold Rathian: [10] -> GU [6, 10] | self |
| m01007 | caravan | 10 | Village ★10 | 1081 | alias tower_summit | quests | Silver Rathalos: [10] -> GU [6, 10] | self |
| m01011 | caravan | 10 | Village ★10 | 1082 | GU 5 Dunes | quests | Seregios: [9, 10] -> GU [6, 10] | self |
| m01013 | caravan | 10 | Village ★9 (dropped) | 1083 | GU 14 F.Seaway | quests | Khezu: [8, 10] -> GU [8, 9, 10] | self |
| m01015 | caravan | 10 | Village ★6 | 1084 | Everwood (chain per quest) | quests | Chameleos: [10] -> GU [6, 10] | self |
| m01016 | caravan | 10 | Village ★10 | 1085 | GU 11 Steppe | quests | Chameleos: [10] -> GU [6, 10] | m01015 |
| m01017 | caravan | 10 | Village ★7 | 1086 | GU 13 P.Forest | quests | Iodrome: [8, 10] -> GU [8, 9, 10] | self |
| m01023 | caravan | 10 | Village ★7 | 1088 | alias sunken_hollow | quests | Gypceros: [7, 10] -> GU [6, 7, 8, 9, 10] | self |
| m01024 | caravan | 10 | Village ★10 | 1089 | Everwood (chain per quest) | quests | Diablos: [10] -> GU [10] | self |
| m01025 | caravan | 10 | Village ★10 | 1090 | alias dunes_night | quests | Diablos: [10] -> GU [10] | m01024 |
| m10113 | guild | 1 | Hub ★1 | 10129 | alias sunken_hollow | quests | Tetsucabra: [1, 3] -> GU [1, 2] | self |
| m10114 | guild | 1 | Hub ★1 | 10130 | alias sunken_hollow | quests | Gypceros: [1, 2] -> GU [1, 2] | self |
| m10116 | guild | 1 | Hub ★1 (dropped) | 10131 | GU 11 Steppe | quests | Gypceros: [1, 2] -> GU [1, 2] | m10114 |
| m10210 | guild | 2 | Hub ★1 (dropped) | 10132 | GU 14 F.Seaway | quests | Lagombi: [2] -> GU [1] | self |
| m10212 | guild | 2 | Hub ★2 (dropped) | 10233 | GU 11 Steppe | quests | Rathian: [2, 3] -> GU [2, 3] | self |
| m10213 | guild | 2 | Hub ★2 (dropped) | 10234 | GU 13 P.Forest | quests | Najarala: [2] -> GU [2] | self |
| m10215 | guild | 2 | Hub ★2 (dropped) | 10236 | GU 14 F.Seaway | quests | Khezu: [2] -> GU [2] | self |
| m10217 | guild | 2 | Hub ★2 | 10237 | alias sunken_hollow | quests | Khezu: [2] -> GU [2] | m10215 |
| m10219 | guild | 2 | Hub ★2 (dropped) | 10238 | GU 13 P.Forest | quests | Najarala: [2] -> GU [2]; Rathian: [2, 3] -> GU [2, 3] | m10213, m10212 |
| m60003 | event | 3 | Hub ★2 | 10239 | GU 9 Arena | quests | Yian Kut-Ku: [3] -> GU [1, 2] | self |
| m10301 | guild | 3 | Hub ★3 (dropped) | 10336 | GU 11 Steppe | quests | Gore Magala: [3] -> GU [3] | self |
| m10302 | guild | 3 | Hub ★3 (dropped) | 10337 | GU 12 V.Hollow | quests | Iodrome: [3] -> GU [2, 3] | self |
| m10306 | guild | 3 | Hub ★3 (dropped) | 10338 | GU 12 V.Hollow | quests | Iodrome: [3] -> GU [2, 3] | m10302 |
| m10308 | guild | 3 | Hub ★3 (dropped) | 10339 | GU 11 Steppe | quests | Tigrex: [3] -> GU [3] | self |
| m10309 | guild | 3 | Hub ★3 | 10340 | alias heavens_mount | quests | Rathalos: [3] -> GU [3] | self |
| m10310 | guild | 3 | Hub ★3 | 10341 | alias heavens_mount | quests | Zinogre: [3] -> GU [3] | self |
| m10313 | guild | 3 | Hub ★3 (dropped) | 10346 | GU 12 V.Hollow | quests | Brachydios: [3] -> GU [3] | self |
| m10316 | guild | 3 | Hub ★3 (dropped) | 10347 | GU 11 Steppe | quests | Rathalos: [3] -> GU [3] | m10309 |
| m10317 | guild | 3 | Hub ★3 (dropped) | 10348 | GU 11 Steppe | quests | Rathian: [2, 3] -> GU [2, 3]; Rathalos: [3] -> GU [3] | m10212, m10309 |
| m10318 | guild | 3 | Hub ★3 | 10349 | alias heavens_mount | quests | Tigrex: [3] -> GU [3]; Zinogre: [3] -> GU [3] | m10308, m10310 |
| m60011 | event | 3 | Hub ★3 | 10350 | alias great_desert | Dah'ren Mohran | Dah'ren Mohran: [3] -> GU [3] | m10325 |
| m10410 | guild | 4 | Hub ★4 | 10435 | alias sunken_hollow | quests | Gendrome: [4] -> GU [4, 5, 7]; Tetsucabra: [4, 5] -> GU [4, 5, 6] | -, m10411 |
| m10411 | guild | 4 | Hub ★4 (dropped) | 10436 | alias sunken_hollow | quests | Tetsucabra: [4, 5] -> GU [4, 5, 6] | self |
| m10412 | guild | 4 | Hub ★4 | 10437 | alias sunken_hollow | quests | Kecha Wacha: [4] -> GU [4, 5, 6, 7] | m10407 |
| m10414 | guild | 4 | Hub ★4 | 10438 | alias sunken_hollow | quests | Seltas: [4, 5, 6] -> GU [4, 6, 7] | self |
| m10420 | guild | 4 | Hub ★4 | 10439 | alias sunken_hollow | quests | Tetsucabra: [4, 5] -> GU [4, 5, 6] | m10411 |
| m10421 | guild | 4 | Hub ★4 | 10440 | alias sunken_hollow | quests | Gypceros: [4] -> GU [4, 5, 6, 7] | self |
| m60120 | event | 4 | Hub ★4 | 10441 | alias sunken_hollow | quests | Tetsucabra: [4, 5] -> GU [4, 5, 6] | m10411 |
| m60136 | event | 4 | Hub ★4 | 10442 | GU 5 Dunes | quests | Daimyo Hermitaur: [4] -> GU [4, 5, 6]; Cephadrome: [4] -> GU [4, 5] | -, - |
| m60138 | event | 4 | Hub ★4 (dropped) | 10443 | GU 11 Steppe | quests | Yian Kut-Ku: [4] -> GU [4, 6, 7] | self |
| m10413 | guild | 4 | Hub ★5 | 10551 | GU 13 P.Forest | quests | Nerscylla: [4] -> GU [5] | self |
| m10419 | guild | 4 | Hub ★5 | 10556 | GU 13 P.Forest | quests | Seltas: [4, 5, 6] -> GU [4, 6, 7]; Congalala: [4] -> GU [5]; Gypceros: [4] -> GU [4, 5, 6, 7] | m10414, m10422, m10421 |
| m10517 | guild | 5 | Hub ★5 (dropped) | 10557 | GU 13 P.Forest | quests | Rathian: [5, 7] -> GU [5, 6, 7] | self |
| m60124 | event | 4 | Hub ★5 | 10575 | GU 9 Arena | Emerald Congalala | Congalala: [4] -> GU [5]; Emerald Congalala: [4] -> GU [5] | m10422, m10409 |
| m10506 | guild | 5 | Hub ★5 | 10675 | GU 12 V.Hollow | quests | Iodrome: [5] -> GU [5, 6, 7] | self |
| m10508 | guild | 5 | Hub ★6 (dropped) | 10684 | GU 14 F.Seaway | quests | Zamtrios: [5] -> GU [5, 6, 7] | self |
| m10510 | guild | 5 | Hub ★5 | 10685 | GU 13 P.Forest | quests | Najarala: [5] -> GU [5, 6, 7]; Rathian: [5, 7] -> GU [5, 6, 7] | m10518, m10517 |
| m10518 | guild | 5 | Hub ★6 (dropped) | 10686 | GU 13 P.Forest | quests | Najarala: [5] -> GU [5, 6, 7] | self |
| m10520 | guild | 5 | Hub ★6 | 10687 | alias heavens_mount | quests | Zinogre: [5, 6, 7] -> GU [6, 7] | self |
| m10521 | guild | 5 | Hub ★6 | 10688 | alias heavens_mount | quests | Seltas Queen: [5, 6] -> GU [6, 7]; Seltas: [4, 5, 6] -> GU [4, 6, 7] | -, m10414 |
| m10523 | guild | 5 | Hub ★6 (dropped) | 10689 | GU 11 Steppe | quests | Rathian: [5, 7] -> GU [5, 6, 7]; Rathalos: [5, 6, 7] -> GU [6, 7] | m10517, m10529 |
| m10524 | guild | 5 | Hub ★6 (dropped) | 10690 | GU 12 V.Hollow | quests | Gravios: [5, 6] -> GU [6, 7] | self |
| m10525 | guild | 5 | Hub ★6 | 10691 | GU 13 P.Forest | quests | Gravios: [5, 6] -> GU [6, 7]; Tigrex: [5, 6] -> GU [6, 7] | m10524, m10522 |
| m10526 | guild | 5 | Hub ★6 | 10692 | GU 11 Steppe | quests | Rathian: [5, 7] -> GU [5, 6, 7]; Rathalos: [5, 6, 7] -> GU [6, 7]; Tigrex: [5, 6] -> GU [6, 7] | m10517, m10529, m10522 |
| m10527 | guild | 5 | Hub ★6 | 10693 | GU 13 P.Forest | quests | Najarala: [5] -> GU [5, 6, 7]; Gravios: [5, 6] -> GU [6, 7]; Gore Magala: [5, 7] -> GU [6, 7] | m10518, m10524, m10519 |
| m10531 | guild | 5 | Hub ★6 (dropped) | 10694 | GU 14 F.Seaway | quests | Tigrex: [5, 6] -> GU [6, 7] | m10522 |
| m60102 | event | 5 | Hub ★5 | 10569 (moved) | GU 14 F.Seaway | quests | Zamtrios: [5] -> GU [5, 6, 7] | m10508 |
| m60104 | event | 5 | Hub ★6 | 10570 (moved) | GU 12 V.Hollow | quests | Gravios: [5, 6] -> GU [6, 7] | m10524 |
| m60134 | event | 5 | Hub ★5 | 10582 (moved) | GU 9 Arena | quests | Tetsucabra: [4, 5] -> GU [4, 5, 6]; Najarala: [5] -> GU [5, 6, 7] | m10411, m10518 |
| m62102 | event | 6 | Hub ★6 | 10583 (moved) | GU 13 P.Forest | quests | Zinogre: [5, 6, 7] -> GU [6, 7] | self |
| m62104 | event | 6 | Hub ★6 (dropped) | 10584 (moved) | GU 9 Arena | quests | Yian Garuga: [6] -> GU [5, 6, 7] | self |
| m10507 | guild | 5 | Hub ★7 (dropped) | 10786 | GU 14 F.Seaway | quests | Lagombi: [4, 5] -> GU [4, 5, 7] | self |
| m10509 | guild | 5 | Hub ★5 | 10787 | GU 14 F.Seaway | quests | Zamtrios: [5] -> GU [5, 6, 7]; Lagombi: [4, 5] -> GU [4, 5, 7] | m10508, m10507 |
| m10605 | guild | 6 | Hub ★7 (dropped) | 10788 | GU 12 V.Hollow | quests | Brachydios: [6] -> GU [7] | self |
| m10701 | guild | 7 | Hub ★7 (dropped) | 10789 | GU 16 Sanctuary | quests | Shagaru Magala: [7] -> GU [7] | self |
| m10702 | guild | 7 | Hub ★7 (dropped) | 10695 (moved) | GU 14 F.Seaway | quests | Deviljho: [7] -> GU [4, 5, 6, 7] | self |
| m10703 | guild | 7 | Hub ★7 (dropped) | 10696 (moved) | GU 19 Ingle Isle | quests | Akantor: [7] -> GU [7] | self |
| m10704 | guild | 7 | Hub ★7 | 10697 (moved) | GU 12 V.Hollow | quests | Teostra: [7] -> GU [7] | self |
| m10705 | guild | 7 | Hub ★7 (dropped) | 10698 (moved) | GU 14 F.Seaway | quests | Kushala Daora: [7] -> GU [7] | self |
| m10706 | guild | 7 | Hub ★7 | 10699 (moved) | GU 13 P.Forest | quests | Rajang: [7] -> GU [6, 7] | self |
| m10708 | guild | 7 | Hub ★7 | 10558 (moved) | GU 11 Steppe | quests | Deviljho: [7] -> GU [4, 5, 6, 7]; Rajang: [7] -> GU [6, 7] | m10702, m10706 |
| m10710 | guild | 7 | Hub ★7 | 10559 (moved) | alias tower_summit | quests | Silver Rathalos: [7] -> GU [7] | self |
| m10711 | guild | 7 | Hub ★7 | 10560 (moved) | alias tower_summit | quests | Gold Rathian: [7] -> GU [7] | self |
| m10712 | guild | 7 | Hub ★7 | 10561 (moved) | alias tower_summit | quests | Silver Rathalos: [7] -> GU [7]; Gold Rathian: [7] -> GU [7] | m10710, m10711 |
| m10713 | guild | 7 | Hub ★7 | 10562 (moved) | GU 11 Steppe | quests | Furious Rajang: [7] -> GU [7] | self |
| m10716 | guild | 7 | Hub ★7 | 10563 (moved) | GU 14 F.Seaway | quests | Kushala Daora: [7] -> GU [7] | m10705 |
| m10718 | guild | 7 | Hub ★7 | 10564 (moved) | GU 13 P.Forest | quests | Furious Rajang: [7] -> GU [7] | m10713 |
| m10719 | guild | 7 | Hub ★7 | 10565 (moved) | GU 9 Arena | quests | Deviljho: [7] -> GU [4, 5, 6, 7] | m10702 |
| m10720 | guild | 7 | Hub ★7 (dropped) | 10566 (moved) | GU 19 Ingle Isle | quests | Akantor: [7] -> GU [7] | m10703 |
| m10725 | guild | 7 | Hub ★7 (dropped) | 10567 (moved) | GU 20 Polar Field | quests | Ukanlos: [7] -> GU [7] | self |
| m60101 | event | 7 | Hub ★7 | 10568 (moved) | GU 9 Arena | Azure Rathalos | Azure Rathalos: [6, 7] -> GU [7]; Gold Rathian: [7] -> GU [7] | m10602, m10711 |
| m60109 | event | 7 | Hub ★7 | 10571 (moved) | alias tower_summit | quests | Kushala Daora: [7] -> GU [7] | m10705 |
| m60113 | event | 6 | Hub ★7 | 10572 (moved) | GU 9 Arena | Brute Tigrex | Tigrex: [5, 6] -> GU [6, 7]; Brute Tigrex: [6] -> GU [7] | m10522, m10604 |
| m60122 | event | 7 | Hub ★7 | 10573 (moved) | GU 9 Arena | quests | Zinogre: [5, 6, 7] -> GU [6, 7]; Kirin: [6, 7] -> GU [6]; Rajang: [7] -> GU [6, 7] | m62102, -, m10706 |
| m60123 | event | 7 | Hub ★7 (dropped) | 10574 (moved) | GU 19 Ingle Isle | quests | Akantor: [7] -> GU [7] | m10703 |
| m60125 | event | 7 | Hub ★7 | 10576 (moved) | GU 14 F.Seaway | quests | Savage Deviljho: [7] -> GU [4, 5, 6, 7] | self |
| m60128 | event | 7 | Hub ★7 (dropped) | 10577 (moved) | alias tower_summit | quests | Gold Rathian: [7] -> GU [7] | m10711 |
| m60129 | event | 7 | Hub ★7 (dropped) | 10578 (moved) | alias tower_summit | quests | Silver Rathalos: [7] -> GU [7] | m10710 |
| m60130 | event | 7 | Hub ★7 | 10579 (moved) | alias tower_summit | Molten Tigrex | Molten Tigrex: [7] -> GU [7] | m10714 |
| m60132 | event | 7 | Hub ★7 | 10580 (moved) | GU 19 Ingle Isle | quests | Furious Rajang: [7] -> GU [7] | m10713 |
| m60133 | event | 7 | Hub ★7 | 10581 (moved) | GU 16 Sanctuary | quests | Gore Magala: [5, 7] -> GU [6, 7]; Shagaru Magala: [7] -> GU [7] | m10519, m10701 |
| m62105 | event | 7 | Hub ★7 | 10585 (moved) | GU 19 Ingle Isle | quests | Akantor: [7] -> GU [7] | m10703 |
| m62106 | event | 7 | Hub ★7 | 10586 (moved) | GU 20 Polar Field | quests | Ukanlos: [7] -> GU [7] | m10725 |
| m10801 | guild | 8 | Hub G1 | 11131 | GU 13 P.Forest | quests | Daimyo Hermitaur: [8] -> GU [11, 12, 13, 14] | self |
| m10813 | guild | 8 | Hub G1 | 11132 | alias sunken_hollow | quests | Tetsucabra: [8] -> GU [11, 12, 13] | self |
| m10814 | guild | 8 | Hub G1 | 11133 | GU 13 P.Forest | quests | Kecha Wacha: [8, 10] -> GU [11, 12, 13] | self |
| m10826 | guild | 8 | Hub G2 | 11134 | GU 14 F.Seaway | quests | Lagombi: [8, 9] -> GU [11, 12, 13] | self |
| m10831 | guild | 8 | Hub G2 | 11135 | GU 13 P.Forest | quests | Najarala: [8] -> GU [11, 12, 13, 14] | self |
| m60201 | event | 8 | Hub G1 (dropped) | 11136 | GU 13 P.Forest | quests | Seltas: [8, 9] -> GU [11, 12, 13, 14] | self |
| m60221 | event | 8 | Hub G1 | 11157 | GU 11 Steppe | quests | Yian Kut-Ku: [8] -> GU [11, 12] | self |
| m60226 | event | 8 | Hub G2 | 11160 | GU 9 Arena | quests | Velocidrome: [8] -> GU [11, 12]; Deviljho: [8, 10] -> GU [11, 12, 13, 14] | -, m62203 |
| m60228 | event | 8 | Hub G2 | 11162 (moved) | GU 9 Arena | Plum Daimyo Hermitaur | Plum Daimyo Hermitaur: [8] -> GU [11] | m10820 |
| m60237 | event | 8 | Hub G1 | 11166 | GU 5 Dunes | quests | Cephadrome: [8, 9] -> GU [11, 12, 13] | m10802 |
| m60238 | event | 8 | Hub G1 | 11167 | GU 9 Arena | Ash Kecha Wacha | Ash Kecha Wacha: [8] -> GU [11] | m10804 |
| m60239 | event | 8 | Hub G1 | 11168 | GU 9 Arena | Berserk Tetsucabra | Tetsucabra: [8] -> GU [11, 12, 13]; Berserk Tetsucabra: [8, 9] -> GU [11, 12] | m10813, m10803 |
| m60251 | event | 8 | Hub G2 | 11173 | GU 9 Arena | quests | Lagombi: [8, 9] -> GU [11, 12, 13] | m10826 |
| m62202 | event | 8 | Hub G1 | 11174 | GU 13 P.Forest | Ash Kecha Wacha | Kecha Wacha: [8, 10] -> GU [11, 12, 13]; Ash Kecha Wacha: [8] -> GU [11] | m10814, m10804 |
| m62207 | event | 8 | Hub G1 | 11177 | alias dunes_night | quests | Daimyo Hermitaur: [8] -> GU [11, 12, 13, 14] | m10801 |
| m10819 | guild | 8 | Hub G2 | 11251 | GU 13 P.Forest | quests | Congalala: [8] -> GU [12, 13, 14] | self |
| m10825 | guild | 8 | Hub G2 | 11252 | GU 13 P.Forest | quests | Nerscylla: [8] -> GU [12, 13, 14] | self |
| m10834 | guild | 8 | Hub G2 | 11253 | GU 11 Steppe | quests | Rathian: [8, 9] -> GU [12, 13, 14] | self |
| m10835 | guild | 8 | Hub G2 | 11263 | alias sunken_hollow | quests | Khezu: [8, 9] -> GU [12, 13, 14] | self |
| m10904 | guild | 9 | Hub G3 | 11265 | GU 12 V.Hollow | quests | Gravios: [9, 10] -> GU [12, 13, 14] | self |
| m60202 | event | 8 | Hub G2 | 11288 | alias dunes_night | Pink Rathian | Pink Rathian: [8, 9] -> GU [12, 13] | m10833 |
| m60219 | event | 8 | Hub G2 | 11299 | ? | Purple Gypceros | Iodrome: [8] -> GU [11, 12, 14]; Purple Gypceros: [8] -> GU [11]; Nerscylla: [8] -> GU [12, 13, 14] | -, m10812, m10825 |
| m60223 | event | 8 | Hub G2 | 11159 (moved) | GU 9 Arena | Berserk Tetsucabra, Blue Yian Kut-Ku | Berserk Tetsucabra: [8, 9] -> GU [11, 12]; Blue Yian Kut-Ku: [8] -> GU [12] | m10803, - |
| m60248 | event | 8 | Hub G2 | 11172 (moved) | GU 9 Arena | Red Khezu | Khezu: [8, 9] -> GU [12, 13, 14]; Red Khezu: [8] -> GU [12] | m10835, m10836 |
| m62205 | event | 8 | Hub G2 (dropped) | 11176 (moved) | GU 11 Steppe | quests | Rathian: [8, 9] -> GU [12, 13, 14] | m10834 |
| m10903 | guild | 9 | Hub G3 | 11264 (moved) | GU 13 P.Forest | quests | Zinogre: [9, 10] -> GU [13, 14] | self |
| m10910 | guild | 9 | Hub G3 | 11266 (moved) | alias heavens_mount | quests | Rathalos: [9] -> GU [12, 13, 14] | self |
| m10918 | guild | 9 | Hub G4 | 11270 (moved) | alias sunken_hollow | quests | Tigrex: [9, 10] -> GU [13, 14] | self |
| m60217 | event | 10 | Hub G3 | 11297 (moved) | alias tower_summit | Oroshi Kirin | Oroshi Kirin: [10] -> GU [13] | self |
| m60218 | event | 9 | Hub G3 | 11298 (moved) | GU 9 Arena | Desert Seltas, Desert Seltas Queen, Tidal Najarala | Tidal Najarala: [8, 9, 10] -> GU [13, 14]; Lagombi: [8, 9] -> GU [11, 12, 13]; Desert Seltas Queen: [8, 9] -> GU [13]; Desert Seltas: [8, 9] -> GU [11] | m10822, m10826, -, m10805 |
| m60220 | event | 8 | Hub G3 | 11156 (moved) | GU 9 Arena | Tigerstripe Zamtrios | Zamtrios: [8] -> GU [12, 13, 14]; Tigerstripe Zamtrios: [8] -> GU [13] | m10827, m10821 |
| m60229 | event | 9 | Hub G4 (dropped) | 11163 (moved) | GU 9 Arena | quests | Tigrex: [9, 10] -> GU [13, 14] | m10918 |
| m60235 | event | 9 | Hub G3 | 11165 (moved) | GU 16 Sanctuary | quests | Gore Magala: [9, 10] -> GU [13, 14] | self |
| m60243 | event | 9 | Hub G3 | 11170 (moved) | GU 9 Arena | Shrouded Nerscylla | Shrouded Nerscylla: [9] -> GU [13] | m10902 |
| m60245 | event | 8 | Hub G3 | 11171 (moved) | GU 9 Arena | Tigerstripe Zamtrios | Tigerstripe Zamtrios: [8] -> GU [13]; Congalala: [8] -> GU [12, 13, 14] | m10821, m10819 |
| m62204 | event | 8 | Hub G3 | 11175 (moved) | GU 5 Dunes | Desert Seltas, Desert Seltas Queen | Desert Seltas: [8, 9] -> GU [11]; Desert Seltas Queen: [8, 9] -> GU [13] | m10805, - |
| m10901 | guild | 9 | Hub G4 | 11369 (moved) | GU 11 Steppe | quests | Seregios: [9, 10] -> GU [14] | self |
| m10911 | guild | 9 | Hub G3 | 11267 (moved) | alias heavens_mount | quests | Seltas Queen: [9] -> GU [13, 14]; Seltas: [8, 9] -> GU [11, 12, 13, 14] | -, m60201 |
| m10912 | guild | 9 | Hub G4 | 11268 (moved) | alias dunes_night | quests | Seregios: [9, 10] -> GU [14] | m10901 |
| m10913 | guild | 9 | Hub G4 | 11269 (moved) | alias heavens_mount | quests | Seregios: [9, 10] -> GU [14]; Rathalos: [9] -> GU [12, 13, 14] | m10901, m10910 |
| m10920 | guild | 9 | Hub G4 | 11271 (moved) | GU 5 Dunes | quests | Diablos: [9] -> GU [14] | self |
| m10929 | guild | 9 | Hub G4 | 11272 (moved) | GU 14 F.Seaway | quests | Brachydios: [9, 10] -> GU [14] | self |
| m11001 | guild | 10 | Hub G4 | 11273 (moved) | alias heavens_mount | quests | Chaotic Gore Magala: [10] -> GU [14] | self |
| m11002 | guild | 10 | Hub G4 | 11274 (moved) | GU 13 P.Forest | quests | Chameleos: [10] -> GU [14] | self |
| m11003 | guild | 10 | Hub G4 (dropped) | 11275 (moved) | alias battlequarters | quests | Chameleos: [10] -> GU [14] | m11002 |
| m11004 | guild | 10 | Hub G4 | 11276 (moved) | GU 5 Dunes | quests | Teostra: [10] -> GU [14] | self |
| m11005 | guild | 10 | Hub G4 | 11277 (moved) | alias battlequarters | quests | Teostra: [10] -> GU [14] | m11004 |
| m11006 | guild | 10 | Hub G4 | 11278 (moved) | alias dunes_night | quests | Kushala Daora: [10] -> GU [14] | self |
| m11007 | guild | 10 | Hub G4 | 11279 (moved) | alias battlequarters | quests | Kushala Daora: [10] -> GU [14] | m11006 |
| m11008 | guild | 10 | Hub G4 (dropped) | 11280 (moved) | GU 20 Polar Field | quests | Ukanlos: [10] -> GU [14] | self |
| m11009 | guild | 10 | Hub G4 | 11281 (moved) | GU 11 Steppe | quests | Furious Rajang: [10] -> GU [13, 14] | self |
| m11013 | guild | 10 | Hub G4 | 11282 (moved) | GU 11 Steppe | quests | Chameleos: [10] -> GU [14] | m11002 |
| m11015 | guild | 10 | Hub G4 (dropped) | 11283 (moved) | GU 16 Sanctuary | quests | Shagaru Magala: [10] -> GU [14] | self |
| m11026 | guild | 10 | Hub G4 (dropped) | 11284 (moved) | GU 19 Ingle Isle | quests | Akantor: [10] -> GU [14] | self |
| m11029 | guild | 10 | Hub G4 (dropped) | 11285 (moved) | alias heavens_mount | quests | Chaotic Gore Magala: [10] -> GU [14] | m11001 |
| m11033 | guild | 10 | Hub G4 (dropped) | 11286 (moved) | GU 19 Ingle Isle | quests | Raging Brachydios: [10] -> GU [14] | self |
| m11034 | guild | 10 | Hub G4 (dropped) | 11287 (moved) | GU 20 Polar Field | quests | Ukanlos: [10] -> GU [14] | m11008 |
| m60203 | event | 9 | Hub G4 | 11289 (moved) | GU 9 Arena | Shrouded Nerscylla | Khezu: [8, 9] -> GU [12, 13, 14]; Shrouded Nerscylla: [9] -> GU [13] | m10835, m10902 |
| m60204 | event | 10 | Hub G4 | 11290 (moved) | GU 5 Dunes | quests | Rajang: [10] -> GU [11, 12, 13, 14] | self |
| m60207 | event | 10 | Hub G4 | 11291 (moved) | alias tower_summit | quests | Silver Rathalos: [10] -> GU [14] | self |
| m60210 | event | 10 | Hub G4 | 11292 (moved) | alias heavens_mount | quests | Savage Deviljho: [10] -> GU [12, 13, 14] | self |
| m60211 | event | 10 | Hub G4 | 11293 (moved) | ? | quests | Fatalis: [10] -> GU [14] | self |
| m60212 | event | 10 | Hub G4 (dropped) | 11294 (moved) | GU 19 Ingle Isle | quests | Akantor: [10] -> GU [14] | m11026 |
| m60214 | event | 10 | Hub G4 (dropped) | 11295 (moved) | GU 19 Ingle Isle | quests | Raging Brachydios: [10] -> GU [14] | m11033 |
| m60216 | event | 10 | Hub G4 | 11296 (moved) | alias battlequarters | Gogmazios | Gogmazios: [10] -> GU [14] | m11014 |
| m60222 | event | 10 | Hub G4 | 11158 (moved) | GU 11 Steppe | Emerald Congalala | Emerald Congalala: [8, 9, 10] -> GU [12, 13]; Kecha Wacha: [8, 10] -> GU [11, 12, 13]; Furious Rajang: [10] -> GU [13, 14] | m10811, m10814, m11009 |
| m60227 | event | 9 | Hub G4 (dropped) | 11161 (moved) | GU 9 Arena | quests | Diablos: [9] -> GU [14] | m10920 |
| m60230 | event | 9 | Hub G4 | 11164 (moved) | GU 9 Arena | quests | Zinogre: [9, 10] -> GU [13, 14]; Seregios: [9, 10] -> GU [14] | m10903, m10901 |
| m60240 | event | 9 | Hub G3 | 11169 (moved) | alias heavens_mount | quests | Rathalos: [9] -> GU [12, 13, 14]; Rathian: [8, 9] -> GU [12, 13, 14] | m10910, m10834 |
| m62208 | event | 9 | Hub G4 | 11178 (moved) | GU 12 V.Hollow | quests | Brachydios: [9, 10] -> GU [14] | m10929 |
| m62209 | event | 10 | Hub G4 | 11179 (moved) | alias tower_summit | quests | Gold Rathian: [10] -> GU [14] | self |
| m62211 | event | 10 | Hub G4 | 11180 (moved) | alias battlequarters | quests | Chameleos: [10] -> GU [14] | m11002 |
| m62212 | event | 10 | Hub G4 | 11181 (moved) | ? | quests | White Fatalis: [10] -> GU [14] | self |
