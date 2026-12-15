# Great Jaggi armor: GU's Jaggi set and 4U's

**BUILT 2026-12-15 (package 0.4.0, not played; user: "Ja bau es mit ein mit dem Zusatz 4U"):** 4U Jaggi + Jaggi S
(Blademaster + Gunner) and the Jaggi Mask ADDED next to GU's own sets (untouched), every name "(4U)"; tools/
gear_em093.py (choices in its docstring), allocations.toml armor_series 5 / armor_create 2 / armor_create_head 1 /
armor_process 31; the Mask through tools/gear4u.py's opt-in single spec (other ports byte-same, checked). Series IDs
(GU 1.4 table) 1375..1379. 4U's skills, resists, slots, rarity, recipes (his items 3177..3182, no substitute needed);
defense by the gear4u ratio (S): Jaggi 6 / 3, Jaggi S 28 / 14 (= GU Jaggi's, anchor = GU Jaggi itself), Mask 10
(anchor Gargwa Mask); max level / growth from the templates GU Jaggi / Jaggi S / Gargwa Mask (S). Models: GU's own 3 /
4 / 67 = 4U's numbers (no conversion). zh texts: lang/zh_*.toml armorSeriesData.13750..13799 (own wording).
The comparison below is the study before the build.

User default (2026-12-14): no 4U Jaggi armor set is added; GU's Jaggi set stays as it is (additions only). This note
says what differs, for the user's decision. C = read in data (study-great-jaggi.md 9, tools gear.py over 4U CREATE_4U
and GU blacksmith.arc), S = strong, G = guess.

| | GU (C) | 4U (C) |
|---|---|---|
| Pieces | Jaggi Helm / Mail / Vambraces / Faulds / Greaves (blade), Cap / Vest / Guards / Coat / Leggings (gunner); Jaggi S; Jaggi X; Jaggi Mask, Jaggi Mask X | Jaggi (blade + gunner), Jaggi S, Jaggi Mask (4U 369) |
| Recipe materials | Jaggi Scale / Hide, Bird Wyvern Fang (armorCreateA00..04, series 23 / 24, 736 / 737): no Great Jaggi part | G.Jaggi Hide / Hide+, G.Jaggi Claw / Claw+, King's Frill, Great Jaggi Head (his new items 3177..3182) |
| Rank | Low (Jaggi), High (S), G (X) | Low (Jaggi), High (S); no G Jaggi set in 4U |

Differences: 4U's set needs Great Jaggi's own parts, GU's needs only Jaggi parts; GU has a G-rank X set 4U lacks.
Skills / defense of the two: not compared yet (OPEN, S that GU rebalanced them with Generations' skill system).
Other monsters' 4U armor with a Great Jaggi part (Tigrex, Nargacuga, Lagombi sets) exist in GU with GU recipes:
nothing to do (S). Palico: GU has F Jaggi Helm / Mail / Knife (+ S / X) from Great Jaggi Scrap: nothing new (S).
If the user wants the 4U recipes: a second series is not needed; the 4U pieces could be added under a "(4U)" label as
Monoblos' GS was (G: user decision).
