# Apex package (Phase 5d / 5b, 2026-11-29)

Design: notes/apex-wystones.md (the maintainer's decisions at its end). Marks: C = read in code or data, S = strong,
G = guess. State: IDs claimed, 8 arcs built (`python3 monsters/apex/build.py`), alias code written but not wired,
nothing tested in game.

## IDs (allocations.toml, the 8 apex_* entries, package "apex")
| entry | ID | index | donor (class) | name entry | file IDs | arc |
|---|---|---|---|---|---|---|
| apex_rajang | 0x317 | 151 | 21 (uEm023_00) | 21 | 0x10ac0.. | em023_03.arc |
| apex_deviljho | 0x32b | 152 | 34 (uEm043_00) | 34 | 0x10b00.. | em043_03.arc |
| apex_zinogre | 0x339 | 153 | 44 (uEm057_00) | 44 | 0x10b40.. | em057_03.arc |
| apex_gravios | 0x305 | 154 | 113 (uEm005_00) | 113 | 0x10b80.. | em005_03.arc |
| apex_diablos | 0x307 | 155 | 114 (uEm007_00) | 114 | 0x10bc0.. | em007_03.arc |
| apex_tidal_najarala | 0x344 | 156 | 57 (uEm068_00) | 227 (Tidal's) | 0x10c00.. | em068_03.arc |
| apex_tigrex | 0x320 | 157 | 27 (uEm032_00) | 27 | 0x10c40.. | em032_03.arc |
| apex_seregios | 0x34d | 158 | 62 (uEm077_00) | 62 | 0x10c80.. | em077_03.arc |

- Each has `variant_alias` = its parent's ID (tools/alloc.py: same em, another variant; its name entry is the parent's:
  GU's entry k = registry index k, module/main.c name_index_c, C; or the parent entry's). alloc.h gives
  `<ENTRY>_ALIAS_ID` / `_ALIAS_VARIANT`. save = "lease", notes = false, no quests yet.
- Arc path: GU's loader builds "enemy\\em%03d_%02d" from the ID (registry.md, C), so 0x3NN loads emNNN_03.arc, which is
  also the core's installed test (module/port.c port_installed).

## Arcs (tools/build_apex_arc.py)
Parent arc + frenzy layer + Apex look (frenzy_arc.build --lv2) + the Apex MEF records 1027 / 1028 / 1030 (group = the
4U Apex em, files 100..102 of the 4U Apex arc, C) as PEL u list-2 records 4027 / 4028 / 4030 + the AI graft + tuning.
Own files (own paths emNNN_03, own IDs): MOD + MRL + XFS, PEL u, dttune, cmdtbl; area files 40..43 where frenzy_arc
puts Heaven's Mount data in (Rajang, Zinogre, Seregios); Apex Tidal: PEL u, dtbase, dttune, cmdtbl only (the Tidal
port's model already has all six Virus entries and the aura, C). Everything else keeps the parent's paths and file IDs
(the Tidal port's IDs resolve through its data file, which always ships: module/port.c file_id_c, C). The parent's PEL
u stays in the arc too: the parent's shell def names it by path (C). 8 arcs, 14.5..17.4 MB, 123 MB in all.
- 4U's Apex arcs equal the base arcs in every shared file (C); they add renamed motion / sound copies and the group-120
  EFLs. 4U's MEF also has 1031 / 1032 (the base em's files 102 / 103) in every species: purpose not traced, not added.

## em_data (4U Apex vs base, C per field)
- HP (etd +0x10 = dttune +0x64): parent x 4U Apex / 4U base: Rajang 4500 -> 5000, Gravios 4400 -> 4800, Diablos
  4500 -> 4186 (4U 4300 -> 4000: the Apex has less), Tigrex 5000 -> 5200, Seregios 4200 -> 4700; Deviljho, Zinogre,
  Tidal unchanged (4U equal).
- etd word 10 (AI distance ranges, dttune +0x7c): Seregios, 20 bytes, applied (dt_convert's mapping).
- Tidal: 4 dttune bytes and 5 dtbase bytes (emd word 20 = dtbase +0x84) applied.
- etd word 24 (12 bytes): dttune +0xb4 by dt_convert.ABSENT's pairing (S only: GU's block matches 4U's in 3..10 of 12
  bytes over 11 species, so GU reshaped or retuned it). Bytes applied only where GU still holds the 4U base's value:
  Rajang 2, Deviljho 4, Zinogre 6, Tidal 2; the rest kept GU's.
- NOT converted: emd sections differing outside dt_convert's blocks: Rajang word 43 (82 bytes), Deviljho 45 (92),
  Zinogre 45 (14), Diablos 44 (20), Tigrex 45 (24), Seregios 45 (50); Gravios none (S: part / hitzone tables, incl. the
  flag-4 hardness records; GU's place for them not decoded: Phase 5a).
- Gravios / Diablos: dt_convert's output size differs from GU's file, so the HP went in through GU's loader / writer
  (no other converted byte differs Apex / base there).

## AI (tools/apex_ai.py, list: notes/ai-review.md)
- 4U Apex = the base's table (C) read for the Apex em: op 0x91 blocks `91 00 BODY 91 02 ELSE 91 ff` (no case, never
  nested, C) and op 0x46 cases of the Apex em itself (112, 114, 115, 119, 120, 121: C, counted).
- GU's op 0x91 is an em switch (C, black_gravios notes; module/frenzy.c frenzy_op91): a grafted 4U block is a switch
  without a case, so GU runs ELSE until the core's op 0x91 hook answers the Apex test.
- Result: same 41 scripts (GU = 4U base: the Apex view taken whole), grafted 7 (GU changed the script, the blocks
  placed by unique anchors), review 27 (GU's body kept), among them g21 s0 for 4 species (Zinogre, Gravios, Diablos, Tigrex) (4U's group 21, absent from GU's
  21-group tables: its natives are the frenzy / Apex start actions, S). Diablos' Apex blocks call g1 s50, which GU
  changed (15 scripts).

## For the engine (module/frenzy.c, module/build.py: not edited here)
1. Wire `apex_alias_setup` (monsters/apex/module/apex_alias.c: mid hook at 0x6FB48, returns 0; r5 = this, the ID
   already at +0xb5f0): rec+0xb5f5 = the parent's variant for the 8 IDs.
2. frenzy_op91 must tell a 4U Apex block from GU's own em switch: GU Gravios' table em005_00 holds GU 0x91 switches
   (case 4 = Basarios) in g0 s2, g1 s0 s6 s8 s65 s74 s75 s78 s79 (C, scanned; frenzy.c's comment says the 8 tables hold
   none). Rule that fits both: a `91 00` followed by a `91 01` case token is GU's switch, otherwise 4U's Apex test.
3. Apex rows (frenzy_apex) for 0x317 .. 0x34d; MEF 1028 = PEL u record 4028 in every Apex arc (1027 / 1030 too).
4. The rec+0xb5f0 users of the 8 classes (5a) still to check: an ID compare to the parent's ID fails for 0x3NN.

## 11453 (Tidal package) as Apex Tidal when the apex package is installed (design; the Tidal edit is a later step)
Today: 11453 names Najarala 0x44, swapped to Tidal 0x144 at spawn (main.c standin_swap, allocations standin_id).
Proposed:
- allocations.toml, apex_tidal_najarala: `upgrade_in = [11453]` = quests of another package whose boss of the
  variant_alias ID becomes this entry while it is installed (alloc.py: the quest belongs to the entry whose em_id is the
  alias ID); module/build.py puts it in port_monsters (as guest_in).
- main.c standin_swap: after the swap to 0x144, if the running quest is in an installed (port_installed) entry's
  upgrade_in and that entry's alias ID is the swapped ID, return its em_id (0x344); quest_prep requests em068_03.arc
  through the same swap.
- the frenzy row of 11453 (4U m11022's Apex state, from dump/frenzy_quests.csv) only while 0x344 runs.
- the Tidal package: its module's `IS_HER` tests (em068_01.c, em068_01_fx.c: EN_ID == 0x144) accept 0x344 too, so her
  4U code runs for the Apex; no quest file change (the stand-in stays 0x44); the package's 11453 text may stay.
- stat rows: 4U's Apex Tidal HP = Tidal's (4850 both, C), so 11453's rows stand.

## For the quests step
14 quests (apex-wystones.md A4), each boss's stand-in = the parent's GU ID (as standin_id / standin_alt) or a direct
0x3NN in the quest file; the Apex state per slot (frenzy rows by slot); requires heavens_mount (11017) and the
battlequarters map (11019 / 11028 / 11032); 10805 / 10923's Apex intruders as cross-package guests.

## Needs a playtest
The Lv2 look and the Apex effects 4027 / 4028 / 4030 (visual), the alias (each class runs its parent's code: Diablos,
Gravios, Tidal first), the grafted AI (an Apex picks its Apex attacks only while Apex), HP, and that GU's own monster of
the same species beside an Apex still looks and acts as GU's (own paths).
