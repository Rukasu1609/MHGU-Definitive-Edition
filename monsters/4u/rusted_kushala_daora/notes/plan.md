# Rusted Kushala Daora: port plan and state

4U Rusted Kushala Daora (em 82) as GU Kushala Daora variant 1 (ID 0x118, class uEm024_00, arc em024_01).
C = read in code / data, S = strong, G = guess. The 4U study: notes/study-4u.md (2026-12-09). Template package:
monsters/4u/plum_daimyo_hermitaur (its builders, renamed). Scratch scripts of this round (numbers only):
the session scratchpad (outside the repo, not kept): rustedbuild\.

2026-12-14 supply box as in 4U (0.1.7, user rule; not played): 11148 / 11149 take the 4U quest's box
(quest4u.box_4u) instead of GU's q11424 / q11413 box. Both 4U boxes are start boxes only (C), so questData +0x58..+0x63
is all zeros (the templates' group 1 / group 4 deliveries are gone). 11149's 4 Torches are left out (GU has none).

## Looks pass (2026-12-10, after test 1: "rust-brown wings, silver-grey body and head"; not played)
- Albedo NOT the cause: our em024_01_BM rendered on the 4U mesh against 4U's em082_01_BM (decode sampled at (u, 1-v)):
  both rust brown everywhere, ours only sharper (scratch looksai\rusted_4u_vs_ours.png).
- Cause 1 (S): body / tail on 'solid_nm' = GU Rathian's body: grey global-cube-map reflection 0.2 + grey specular 0.4
  (shininess 16) on a very dark rust albedo (mean 55 / 44 / 37); under the Polar Field's sky that reads as Kushala's
  silver. The wing ('tar', reflection 0.1) stayed brown, which fits. Fix: mrl_build 'teo_body' / 'teo_alpha' = GU
  em027_00 mats 1 / 2, Capcom's conversion of the same 4U preset on Teostra (4U em032 XfB_N__E / XfBAN__E0: reflection
  type 3 without extend map, mask type 2, spec colour type 1, ambient 0, diffuse 1 = Rusted's, C): reflection 0.12 /
  0.092 / 0.08, specular 0.3 / 0.1 / 0.18, shininess 5. Wing keeps 4U's alpha ref 0x80 + RSMeshBias10.
- Cause 2 (C by correlation): the 4U NM_MIRROR (512 x 256, twice the albedo's width) was written whole; GU samples it
  at the albedo's UVs, so the normals lay squeezed / shifted. Now its right half (tex.nm_mirror_4u_to_gu: Capcom's GU
  Teostra / Kushala normal maps follow the 4U right half, docstring there). Spec mask stays the left-half alpha.
- Eye stays 'unlit'. Ask the user: rust brown everywhere, no silver?
- User test 3 (2026-12-11): his colour is right (APPROVED, never touch) everywhere but the Polar Field (stage 20,
  quest 11148), where he looks half silver. NOT BUILT (the rule: a fix that also changes the other maps is reported,
  not built). Reading (S / G, not rendered): teo_body / teo_alpha are 'FReflectGlobalCubeMap' (Teostra's, reflection
  0.12 / 0.092 / 0.08, specular 0.3 / 0.1 / 0.18, shininess 5) on his dark rust albedo: whatever the map's sky /
  cube light holds is added on top. The Polar Field is his only snow map and the only one of his two maps whose area
  arc carries its own environment cube map (m20a00d-env00_CM in a00; Battlequarters m26d has none, C; 18 GU maps
  have one), so a bright white reflection there reads as grey-silver on the dark rust (G: not measured, not
  rendered). Not checked: the stage-20 light / fog set itself. Options for the user: (1)
  lower his reflection (and specular) in teo_body / teo_alpha: also slightly darker / less shiny on Battlequarters; (2)
  module code that turns his reflection down only while a stage-20 quest runs (no change elsewhere; needs GU's
  runtime material constants traced first: new work); (3) leave it. The user chose (2).

## Polar Field look (0.1.2, 2026-12-11; not played)
- Cause, corrected: NOT the stage-20 cube map. m20a00d-env00_CM is named only by the area-0 stage MRL (C). The
  global cube map (tGlobalEnvMap of FReflectGlobalCubeMap) comes from each area scheduler's AmbientLight:
  mpEnvCubeTexture = system\texture\DefaultCube_CM, mEnvMapAtten 0.75 on every area of stage 20 and of the
  Battlequarters alias (C, tools/sdl.py dump). What differs is the light (C): AmbientLight.mColor of his Polar Field
  area m20a01d 1.275 / 1.365 / 1.725 against 0.55 / 0.73 / 0.73 in his Battlequarters area (alias area 2 = m26a02d's
  scheduler), EM01 key light 1.8 against 1.0, EM03 hemisphere ground colour 0.075 / 0.145 / 0.425 against 0.09 / 0.1 /
  0.11. The shader package's CBAmbient carries fAmbientColor / fEnvMapMask next to the env map (C: record names); that
  his reflection scales with that ambient (about 2.3x there) and covers the dark rust is S (numbers, not rendered).
- Fix: module/em024_01.c (his first module code), hook em024_01_mat at GU Kushala's slot 132 entry 0xdffdd8 (every
  frame, every machine; one pass per monster and quest, then two compares). On EN_STAGE 20 only, every material of his
  model whose CBMaterial.fReflectiveColor is still teo's 0.12 / 0.092 / 0.08 (body, wing; the 'unlit' eye is not)
  gets it x Battlequarters / Polar ambient per channel (0.431 / 0.535 / 0.423 -> 0.052 / 0.049 / 0.034): the
  reflection adds the light it adds on Battlequarters (the approved look) while his albedo is lit brighter, so he should
  read at least as rust brown (S). Specular, albedo, normal map, other maps: unchanged.
- GU runtime (C): model materials this+0xf8[i] (i < +0xfc) are per-model clones (0x88f024 -> material vt 0x1c 0xb0cc8c,
  parameter block copied by 0xb0cf3c into its own allocation: S for "own copy"); constant set = material vt 0x5c 0xb12948
  (mat, cb state word, variable word, float *), the call GU's animation evaluator 0xb0ea4c makes per track; descriptors
  +0x34 (12 B), CB index table +0x84, count +0x94, data = descriptor +4 & ~0xF; no dirty flag.
- Log: "rkport: Polar Field (stage 20, quest 11148): reflection of N of M materials x 0.431 / 0.535 / 0.423 -> 0.052 /
  0.049 / 0.034 (Battlequarters' light)" (N = 2 or 3 expected: his model's teo materials).
- Open: the severed tail (its own model object) keeps the full reflection; specular (0.3 / 0.1 / 0.18 under a 1.8x key
  light) is the next knob if he still reads silver.
- How found: scratch polar\ (dis.py on 0xb0ea4c / 0xb12948 / 0xb0cc8c / 0x88f024, tools/gulib/vt.py holders of
  0xb0ffc4 for the material vtables, cmref.py for every *_CM name in stages 1 / 3 / 20 / 26, sdl.py + tools/sdl.py dump
  for the lights, mats.py for the teo constants).

## Polar Field look, second pass (0.1.3, 2026-12-12; not played)
- User test 4 (Bild 1 against Bild 2): still pink-violet with a sheen on the Polar Field. The log has "rkport: Polar
  Field (stage 20, quest 11148): reflection of 2 of 3 materials ...", so the 0.1.2 pass ran (C) and was not enough.
- Reading (S, numbers + the picture, not rendered): the pink is teo's specular colour 0.3 / 0.1 / 0.18 with
  shininess 5 (a lobe so wide it lies over the whole lit side) under the Polar Field's key light 1.8 (Battlequarters
  1.0). Ambient hue is not it: red / blue is 0.74 on the Polar Field and 0.75 on Battlequarters.
- Built: em024_01.c, same pass, same materials (those with teo's reflection): $Globals fSpecularColor (float 44,
  state word 0x7b2c216d) x 1 / 1.8. Log: "rkport: Polar Field: specular 0.300 / 0.100 / 0.180 x 1 / 1.8", or "no
  $Globals buffer found" if the descriptor walk does not find it (then nothing changed).
- If he is still off after this: the map's own light on his albedo is what is left (ambient 2.3x, blue hemisphere
  ground colour); changing that would be a look of our own for this map: ask the user first.

## Polar Field look, third pass (0.1.4, 2026-12-13; not played)
- User (2026-12-13): "nothing changed, whatever you did did not solve it"; he shall look as on Battlequarters.
- Two readings, both acted on: (1) the albedo under the map's light is what is left -> fDiffuseColor (CBMaterial
  float 0) x mean(ambient ratio, key ratio) = 0.494 / 0.545 / 0.490 (the mean is our choice, G); (2) two passes
  without ANY visible change although the log showed them: S that the one-time write does not last (or is not what
  is drawn). The pass now runs every frame: a material whose reflection is the template's again is written again
  (log "held the template's values again, written again", max 8 lines). If that line never appears and he still
  looks the same, the write itself is not what the draw reads: next step then = find the draw's buffer (GPU copy /
  dirty flag of the material, 0xb12948's callers), or ship the Polar values as a second MRL.

## AI audit 0.1.12 (2026-12-15, PR 89 Nachtrag 3; not played)
tools/ai_em024_01.py docstring (0.1.12) has every detail; C unless marked.
- g0 s2 (idle): 4U's em082 body on his two maps (Battlequarters: areas 2 / 3 -> 4U's route patrol = GU's engine patrol;
  other areas and the Polar Field -> g1 s88, points around him). Until 0.1.11 GU's engine patrol everywhere.
- g1 s54: 4U's (`6a CASE 4 -> 7/46, ELSE -> 7/44`); GU's extra `CASE 2 -> 7/44, ELSE -> 7/66` dropped.
  Proof (the user's rule: drop a GU-only action only if 4U can never reach it): action 7/66 (`00 07 42`) stands in no
  script of 4U's em082_cmd nor em031_cmd, in any group, any stage case, any area-move or flight script (asserted by
  the builder at every build). An action no 4U script names cannot be started by 4U's AI from any root. In game the
  change is nil on his quests: op 0x6a's case holds when its value <= the quest rank (GU 0x3a8d68), both quests are G,
  so GU's table took 7/46 too.
- Flight (the user's check): his only map with area moves is the Battlequarters (4U areas 2 <-> 3). 4U's leave there =
  g1 s3 (3/31, 3/15) + g1 s1 (3/15 3/40 3/18 3/8); GU's fly type runs his area kinds 7 (g1 s133: 3/31, 3/15) and 9
  (g1 s134: 3/40 3/18 3/8): the same actions in the same order (S: one take-off for 4U's two 3/15). 3/38 is 4U's
  stage-18 case only. So his flight is 4U's already: nothing built, nothing removed. Landing stays GU's kind 8 (3/12,
  3/30; 4U plays 3/30 only): 3/12 kept so his flight stays intact (S: GU's descent from its fly-in height). Polar Field:
  one arena, 4U has no stage-20 move.
- Assert: on 4U stages 19 / 20 every action 4U's em082 table starts is started by a script reachable here (roots g0 s0,
  groups 2.., his area kinds). GU-only actions reached there: his area kinds' only (0/2, 1/9, 1/13, 2/3, 2/13, 3/12).

## Polar Field fog off, 0.1.11: body drawn with his wing material (2026-12-14 night; not played) - REPLACES 0.1.10
- Study: side-session study-rusted-polar-fog-2.md. No log of the 0.1.10 run exists (C), so set_pass was never proven;
  it is removed. Body / tail vs wing differ only in material-level state (raster RSMesh / RSMeshBias10, shader variant
  FTransparency / FTransparencyAlpha, type, pass + alpha-test bits, fSpecularColor); textures identical (C, built arc).
- module/em024_01.c, stage 20 only, after the stage test: his model's mat 0 and (CUT_TYPE == 1) the severed tail's mat 0
  are set to his wing material (his mat 1, recognised as wing kind by its spec) with GU's own setMaterial 0x890ae8
  (release old, AddRef 0xb04a90 new, draw cache +0x260 cleared; C). GU does the same at run time from a monster's
  slot 132 (Teostra 0xe0402c: 0xe04684 / 0xe04698, C); our hook is Kushala's slot 132. The severed tail is a uModel
  (ctor chain 0x73398 -> 0x717b8 -> 0x53985c -> 0x9396a8 -> 0x88e71c, C).
- The replaced material is AddRef'd before the swap and released 8 frames later through its vt +0x18 (0xb04c0c, atomic
  decrement, destroy at 0; C), tied to the same monster + port_quest_run (a stale hold is dropped, never released).
  Mat 0 is swapped again if GU ever puts the body material back (logged "AGAIN").
- Log: one line per model "material 0 (body) -> his wing material". Test: a far shot on the Polar Field + the log.
- No arc / MRL / MOD change; Battlequarters untouched. Visual and local only (each machine swaps its own copy).

## Polar Field fog off, 0.1.10 (2026-12-14 night; not played) - replaced by 0.1.11 (set_pass removed)
- The pale "ghost" body at a distance (user images 25 / 26) = stage 20's linear ColorFog on the body / tail only
  (study-rusted-polar-fog.md). Mechanism C: material +0x14 bits 26-30 = the render pass (loader 0xb45e8c..0xb45fe8 from
  MRL w7 bits 24-28; draw 0xb102f0 reads it every draw and picks that pass's targets); body / tail = 12, wing = 13.
  Fog lands on 12, not 13: S (pixels; the fog filter itself not traced).
- module/em024_01.c set_pass: on stage 20 only, his mat 0 and the severed tail's mat 0 (body kind) 12 -> 13, written
  only while 12; one log line per model ("render pass 12 -> 13"). Battlequarters / every other stage: untouched (stage
  test first). The eye keeps the fog (tiny).
- POLAR_ALBEDO_B stays 0.55 for now: 0.1.9's numbers were fitted on a fogged body; if he now looks too orange / dark,
  that one number is tuned (study: 0.83 from the wing), after the user's next shot.

## Polar Field look, 0.1.9 (2026-12-14 night; not played): spec cut + measured albedo - REPLACES 0.1.8's albedo
- User test with 0.1.8 (image 13, Polar Field) against Battlequarters (image 14, approved): body and wing arms with a
  pink / magenta sheen; target: body and wing the same even warm rust brown as on Battlequarters.
- Cause (side-session study-rusted-polar-3.md, C from the pixel fit): the sheen is the Teostra template's SPECULAR
  colour (teo_body $Globals fSpecularColor 0.3 / 0.1 / 0.18, R > B > G). The light his body adds in image 13 fits it
  best (1 : 0.35 : 0.54 against 1 : 0.33 : 0.60; albedo, wing spec, reflection fit worse); the stage lights are white.
  0.1.8 scaled only the albedo, so the sheen kept its full strength over a darker body. On Battlequarters the same split
  has no magenta part (<= 0.009) on body or wing. The "pink wings" are the wing arms (body material 0).
- Built (module/em024_01.c, same hook, stage 20 only), on body mat 0, wing mat 1 and the severed tail's mat 0:
  $Globals fAlbedoColor 0.93 / 0.66 / 0.55 (replaces 0.1.8's 0.431 / 0.535 / 0.423); $Globals fSpecularColor x 0.05
  (body + tail 0.015 / 0.005 / 0.009, wing 0.015 / 0.008 / 0.005); CBMaterial fReflectiveColor (state word 0x6c801214,
  float 4, as 0.1.2) 0.12 / 0.092 / 0.08 x BQ / Polar ambient = 0.052 / 0.049 / 0.034.
- Numbers: S, measured from the user's two screenshots (one motion-blurred shot per map), +-20 %; R / G of body and wing
  agree within 5 %, blue (0.55) is the midpoint of body 0.27 / wing 0.83 and the least certain: the one knob for "too
  blue / too orange" is POLAR_ALBEDO_B at the top of em024_01.c (higher = less orange, lower = less blue).
- Material test: recognised by fSpecularColor = template or ours (body kind / wing kind); anything else (eye 0 / 0 / 0,
  or a GU spec tint running) skipped. Each field on its own: template -> write ours; ours -> nothing; else (GU tint) left
  alone and written again once it returns to the template.
- Log, once per material per monster: "rkport: Polar Field (stage 20, quest 11148): his material 0 (body kind): albedo
  930 / 660 / 550, specular 15 / 5 / 9, reflection 52 / 49 / 34 (per mille; written now: ...)"; expected lines: his
  material 0 (body), his material 1 (wing), severed-tail material 0 (body) once the tail is cut. (This per-material
  line was removed on 2026-12-15 before the PR; the values written and the wing-swap line are unchanged.)
- Battlequarters, every other stage, the eye: unchanged (the stage test returns at once, C). Visual and per machine only.

## Polar Field look, 0.1.8 (2026-12-14 night; not played): stage ambient ratio - REPLACES the gain of 0.1.5 - 0.1.7
- Cause (side-session study-rusted-polar-2.md, C): he is NOT see-through (body / tail mat 0 BSSolid, FTransparency 1,
  body albedo alpha 255). His body colour = his albedo x the stage light, and the ambient part dominates: AmbientLight
  mColor m20a01d-f 1.275 / 1.365 / 1.725 against Battlequarters m26a02d-f 0.55 / 0.73 / 0.73 (C, read again for 0.1.8
  with tools/sdl.py). On the Polar Field he came out lavender grey, as bright as the background; the gain made it worse.
- Built: K_POLAR_ALBEDO = BQ ambient / Polar ambient per channel = 0.431 / 0.535 / 0.423 (stage data, not a guess),
  same materials, same hook, same done-marker. Log "albedo x 431 / 535 / 423 (per mille, K_POLAR_ALBEDO = ...)".
- Rest (G): key and fill lights scale by the same factors, his lit side may end a little darker than on
  Battlequarters; the next knob is CBMaterial fDiffuseColor (direct light only), not the albedo.
- Decisive test if "see-through" is still doubted: fAlbedoColor 0 / 0 / 0 on the body: black = opaque.

## Polar Field look, 0.1.6 (2026-12-14; not played): equal gain
- User test 2026-12-14 (quest 11148): with 0.1.5 the body was PINK on the Polar Field, the wings fine. The log shows the
  write ran once ("rkport: ... albedo x 1900 / 1700 / 1600 ... on 1 body and 1 severed-tail material(s)", C), so the
  pink came from the unequal gain: red lifted more than green and blue.
- 0.1.6: K_POLAR_ALBEDO_GAIN = 1.7 / 1.7 / 1.7. fAlbedoColor multiplies his albedo per channel, so an equal gain keeps
  the hue of his own 4U rust (the approved Battlequarters look) and only raises brightness. The level is still G; tune it
  from the user's "too dark / right / too bright", keeping the three numbers equal. Log now "albedo x 1700 / 1700 / 1700".
- The rest of the fourth pass below is unchanged.

## Polar Field look, fourth pass (0.1.5, 2026-12-14; not played) - REPLACES 0.1.2 - 0.1.4
- PLAINLY: this is a look of our own for this one map. Rusted Kushala Daora never fights on the Polar Field in 4U, so
  nothing of it can be proven from 4U. The user asked for it ("as on Battlequarters").
- Cause (study 2026-12-14, side-session study-rusted-polar.md): his body is not lit or shaded differently from the wing.
  Its 4U albedo is about 2.4 x darker (vertex means ours 33 / 28 / 21, 4U em082_01_BM 32 / 25 / 21; wing 78 / 66 / 59,
  C), its spec mask near zero (12.6 / 255, C). The Polar Field's stage-wide veil (linear ColorFog 0.90 / 0.89 / 1.0,
  MhFilter top alpha 0.71 / bottom 0.39 against BQ 0.55 / 0.16) and its blue-white light swamp a near-black surface
  (S for the mechanism, not rendered). The 0.1.2 - 0.1.4 passes very likely did reach the draw (S: 0xb10b3c -> 0xb124c4
  copies the constants on every apply) but all of them DARKENED the body (reflection, specular, diffuse): removed.
- Built (module/em024_01.c): on EN_STAGE 20 only, every material whose $Globals fSpecularColor is teo_body's
  0.3 / 0.1 / 0.18 (body mat 0 and the severed tail's mat 0, C in the built MRL; wing 0.3 / 0.16 / 0.1 and eye 0 / 0 / 0
  excluded) gets $Globals fAlbedoColor (float 1) = K_POLAR_ALBEDO_GAIN 1.9 / 1.7 / 1.6 through vt slot 0x5c, where
  GU's 1 / 1 / 1 stands (our gain is the done-marker; a GU tint in the same field is left alone and written over again
  once it returns to 1 / 1 / 1, S). Severed tail: embedded cut object 0 at this+0x7720 (type byte +0x1474 = 1), its
  materials at +0xf8 / +0xfc (S: the uModel layout, not read for this class).
- The gain is G (estimate +-40 %): one constant, K_POLAR_ALBEDO_GAIN at the top of em024_01.c. Tune it from the user's
  answer (too silver / right / too bright) and screenshot.
- Log: "rkport: Polar Field (stage 20, quest 11148): albedo x 1900 / 1700 / 1600 (per mille, K_POLAR_ALBEDO_GAIN) on N
  body and M severed-tail material(s)" (up to 12 lines; expected N = 1 at the start, M = 1 once the tail is cut or its
  model is set up). No tail line ever = the +0x7720 path is wrong (then open).
- Battlequarters, every other stage, wing, eye: unchanged (the stage test returns at once, C). No arc change.
- Not done: the study's proof test (body fEmissionColor red / wing darkened); available if the gain does not work.

## State (2026-12-10)
- Data side built: `python monsters/4u/rusted_kushala_daora/build.py` (dt, arc, name, items, gear, armor, weapons, gearw,
  notes, quest, pack); tools/alloc.py, check_repo.py --all, actions.py check, translate.py check and module/build.py:
  see the report of this round (zh strings by hand).
- NOT built: module hooks (section "Module work"). Without them Rusted fights with Kushala Daora's GU code for variant 1
  (wind, breath, tornado, shells: variant-blind in both games, C); only the G-quest horn restore and the rust-brown burst
  at the horn break are missing.
- Not played, no render: the look is checked by numbers and one atlas preview (scratch recolour.png) only.

## IDs (allocations.toml, C: tools/alloc.py OK)
registry_index 169, em_id 0x118, donor_index 23 (GU em024_00), standin_id 0x18, file_ids 0x10f80..0x10fbf (10 used:
0x10f80..0x10f89), name_entry 276, notes_entry 144, ui_icon 220, icon_4u 33 (C: rendered tools/ui_icons.icon_4u, 33 =
the rust-brown Kushala, 32 = the grey one; m11023 / m11024 +0xE8 = 33), items 3129..3133 (after Plum's 3128; 3118..3122 before the 2026-12-12 rebase), armor_models
448 / 449, weapon_models (14 classes, tools/gear_weapons_em024_01.py), quests 11148 / 11149, stage_alias [26, 28] with
stage_alias_quests [11149]. [size] = 4U table 0xf32008 row em 82 (1802.0, 0.9, 1.15, 1.23) (C; em 31's base 1801.3).

## Choices
### Look (the user's rule 2026-12-10: 4U shape, skeleton, colours, horn break; GU detail only where it still looks 4U)
- Model: 4U em082 MOD + tail MOD converted (tools/mod4u2gu.py): its own shape (23 meshes, groups 0..10 + 100 / 101;
  Kushala 21 meshes, 0..8). Skeleton = GU em024_00's 49 bones, same IDs, parents and bind positions (asserted). C.
- Materials on GU templates by its 4U materials: body / tail 'teo_body', wing 'teo_alpha' (alpha-tested,
  normal-mapped; Capcom's GU Teostra materials, looks pass above; before: 'solid_nm' / 'tar') with 4U's alpha
  reference 0x80 and depth bias 10, eye 'unlit'. Not GU Kushala's own materials: those
  light body and wings with a sphere map (4U em031's extend map em031_02 = GU em024_00_02_BM); 4U em082's body, wing and
  tail have no extend map (C), so GU's sphere would add a metal sheen 4U Rusted does not have. S for the look.
- Albedo 1024 x 1024 = its 4U colours (em082_01_BM 256 x 256) x GU Kushala's painted detail, its own 4U picture where it
  paints what em031 does not (tools/recolour_em024_01.py; 302 of 1024 8-texel windows). Why it fits: GU em024_00_BM is 4U
  em031_01's layout (luminance r 0.950, C); em082_01 is em031_01's atlas repainted (r 0.74: same islands, C). Alpha =
  its own 4U alpha (the torn wings' cutout, mean 244), not GU's (Kushala's specular mask + cutout in one).
- Specular = its 4U mask (type 2: the normal map's left-half alpha, mean 26) as a '+A' map in R, G, B (Monoblos'
  textures()). Normal map = its own 4U em082_01_NM_MIRROR (512 x 256): GU's em024_00_NM_MIRROR is GU's own painting for
  Kushala (4U em031 has none) and does not match Rusted's (r 0.12..0.3, C), so no GU detail there (4U sharpness).
- Horn break: 4U's two extra visibility rows put groups 9 / 10 on bit 2 of condition 7, as 2 / 3 on bit 1, both set by
  the horn break (C for the rows, S for "horn"). GU's slot 132 0xdffdd8 applies XFS state 7 when +0x24 is set, else 2
  (C): groups 9 / 10 go into states 2 (9 on, 10 off) and 7 (9 off, 10 on). Works without code (S).
- No new effects: GU Kushala's effects, wind and shells as they are (4U posts the same for both species, C). 4U's
  em082_200 / 201 EFLs are not carried (no code posts them, C; G: story cutscenes).
- Armor Kujula (448 / 449) with --opaque-tint, helm XFS from GU Kushala X 362 / 363 (series 996 / 997).

### Data (manifest fields; own files 0, 1, 3, 33, 37, 46..50)
- 0 / 1 / 3: model, tail model, parts states (GU's 12 + groups 9 / 10, above).
- 33 dttune: GU's file + the 88 bytes where the em031 / em082 conversions differ (base HP 4200 -> 4000 at 0x38, the
  hitzone rows 0x8f..0x12b); GU retuned 8 other bytes (0x56 / 0x57 / 0xd6 / 0x3b5 / 0x3bd / 0x3c1 / 0x5a4 / 0x5a5),
  none of them a Rusted difference (asserted), kept. etd word 24 at 0x3a9 (trap times; the only such run in GU's file,
  S for the place): GU 16 / 12 / 12 / 8 / 8, 4U em031 12 / 12 / 8 / 8 / 6, em082 12 / 12 / 8 / 6 / 4 -> 16 / 12 / 12 / 6 /
  5 (Plum's rule: em082's value where GU kept em031's, GU x em082 / em031 where GU retuned; G: GU's row may be shifted
  by one pair instead). dtbase = GU's (conversions equal, asserted). Elder dragons ignore traps anyway (S).
- 37 AI table (tools/ai_em024_01.py, every step asserted): 4U em082_cmd's group 0 + GU em024_00's groups 1..20 (4U's
  are em031's byte for byte; GU's are those with GU's area language). g0 s0 = GU's variant-1 `20 01`; g0 s1 = Rusted's
  root with GU's two edits of Kushala's root (`14 01` -> engine `9e 00 00`, `14 00` out of the 0x54 block); g0 s2 (idle)
  / s19 (area routing) = GU's engine patrol / engine area move (4U's are Kushala's 4U scripts with cases cut out, which
  GU replaced the same way). Reached without the story flag: g0 0..6, 17, 19..27; the story scripts g0 7..16 / 18 stay
  4U's and unreached (cond 6 = the story flag, which GU never sets, C).
- 46..50 carves: 4U G tables in s4 (GU's s4 layout: body, tail at byte 8, shiny at byte 14), GU's filler s0..s3 (C).
- Own sound request + bank (field 13, file ID 0x10f8a, Deviation 2).
- Shared GU em024_00 (file IDs kept): motions 0..3 and camera (4U em082 ships em031's, asserted), effects, sound call,
  shells, attackdata, hitsize, bodydata, cambodydata (4U equal, asserted), dtbase, dtbparts, action tune, area files.
- No AR4U / SP4U / AR4W: it makes no area move on either map (Deviations), so tools/leave4u.py / spots4u.py need no entry.

### Items and gear (tools/items_em024_01.py, gear_em024_01.py, gear_weapons_em024_01.py docstrings)
- Materials 3129 Steelrust Drakeshell, 3130 Silverpeak Corona, 3131 Steelrust Claw, 3132 Maelstriker Wing, 3133
  Steelrust Scale (4U 1434..1438; no GU item of these names, C). Break rewards G (BUI4): 4U group 0 (horn) -> GU Kushala's
  cond 20, group 1 (wings) -> cond 30 (S for the part pairing); 4U groups 2 / 3 are Dalamadur's next rows (not read).
- Armor Kujula (4U, rarity 10): template GU Kushala Glare X / Snarl X (996 / 997), defense by the 4U Kushala X -> GU X
  ratio (116 -> 140, 69 -> 87), GU X's 5 level rows (no Kushala-only material to swap). 4U Tempest / Welkin Crown also
  use Silverpeak Corona but are Amatsu's armor: left out.
- Weapons: 14 lines, 16 weapons ("Eldaora's ..."), stand-ins = GU Kushala's "Daora's" weapon per class; raw / element on
  GU's balance (DEVIATION, the ports' rule); 13 keep their 4U sharpness row (KIRX).

### Quests (hub G4, star 14; tools/build_em024_01_quest.py docstring)
- 11148 = 4U m11023 "Advanced: Winds of Discord", GU's Polar Field (stage 20 = 4U stage 20; GU's area-map records equal
  4U m20's, so 4U's spawn point stands, C), start area 0, spawn area 1. 11149 = 4U m11024 "Operation Rust Remover",
  Battlequarters alias (stage 26), 4U area 3 -> alias area 2, start area 0, questPlus_1149 (Dragonator, fortress HP).
- Both: template q11413 (GU's hub G4 Kushala slay; q11412 is the same on stage 103), objective slay or repel (4U 0x101;
  GU's elder type 1 ends by repel too, 4U's repel list as a condition-4 group of row A), 30 min, fee 3100 / reward 30300
  (4U's), no subquest (4U's sub reward 10100 has nothing to pay: dropped), no intruders / small monsters / frenzy in 4U
  (asserted). Stats: G Crimson Fatalis' ratio rule against 4U m11007 (G3 Kushala, Battlequarters; S): rows 136 / 114 /
  93 (q11413: 91 / 108 / 93). Supply box: 11148 = GU's G4 Polar Field box (q11424), 11149 = q11413's (no GU G4 quest on
  stage 26; S). Strong Armor Sphere -> King Armor Sphere (the ports' substitute).
- Why G4: 4U Kushala's lowest G quests (m11006 / m11007) are G3, 4U's top rank; GU's G Kushala hub quests q11412 / q11413
  are G4, star 14 (C). Plum's / Ash's rule (the board of GU's lowest G hub quests of the parent species): G4.
- m11023 / m11038: the same quest (spawns, stat blocks, intruders and chance, objectives, rows A / B / sub, supply box,
  money, minutes, icons, angles equal, C); they differ only in +0x8c (2 / 0), +0xA2 (0 / 0x10), the quest number and two
  German strings (m11038's description reworded in 12 characters, its 'other monsters' '-'). +0x8c = 2 sits on probable
  urgent quests (m00001, m00100, m01009, m10717, m10720..22, m11014, m11023, m11036), +0xA2 0x10 only on m11024 / m11038
  (S: an unlock flag). Ported once (m11023, its full German texts); m11038 = 4U's second board copy.
- m01002 "Kushala Kushowdown" (caravan story quest): left out with its story flag, phase script and HP floor (the user's
  rule 2026-12-10).
- 11148 / 11149: the next free 111NN after Plum's 11147: no q%07d.arc, no loose questData / questLink, no quest_group
  entry, not in the catalog 0x1595e98, in no ../*/allocations.toml (C, 2026-12-10). A Dah'ren builder working at the same
  time could pick the same IDs: compare before merging.

### Names
- 4U's name table says "Kushala Daora" for em 82 in all five languages (emName[82] == emName[31], C), but 4U's own texts
  name it apart: m11024's description and the weapon descriptions (C): 'Rusted Kushala Daora', 'Kushala Daora de
  cuivre', 'Rostiger Kushala Daora', 'Kushala Daora ruggine', 'Kushala Daora oxidado'. Those are its names here (tools/
  name_em024_01.py asserts each in m11024's text).
- Notes description: 4U's emExp[82] is 'DUMMY' in every language, so 4U Kushala's emExp[31] (G, to review). Threat 8, one
  step above GU Kushala's 7 (G, the ports' rule); template GU Kushala's Notes entry 97.
- Chinese: zh_TW 鏽鋼龍 / zh_CN 锈钢龙 (community: the 4G fan name; GU Kushala = 鋼龍 / 钢龙 with 鏽 / 锈 'rust'; no Chinese
  release found that names it; G). Every other zh string (141 per file: gear, items, Notes, quests) is this project's
  translation from the English, written by hand into lang/*.toml; gear names follow GU Kushala's (鋼龍X強力 -> 鏽鋼龍強力,
  items 鋼龍的... like GU's 鋼龍的剛角); weapon names 古鋼龍... ('Eldaora') are ours (G). translate.py check: 0 missing,
  0 unseen glyphs (C).

## Deviations
1. Battlequarters: 4U moves it between its areas 2 and 3 (stays 60 / 60 / 180 s and 120 / 120 / 300 s, routing g0 s19,
   C). Until 2026-12-13 the alias had 4U areas 0, 1 and 3 only, so he stayed in one area. Since then the alias builds
   4U area 2 as its area 3 (maps/4u/battlequarters) and his 4U moves 2 <-> 3 fly (AR4U way 5 + walk-over): no longer a
   deviation (checked again 2026-12-15, section "AI audit 0.1.12").
2. Sounds (2026-12-10, tools/build_em024_01_arc.py sound(); not heard in game): 4U em082's bank = em031's entry for
   entry with 5 own waves (fs_rear, fs_front, mvmt, wing, whoosh) and its request = em031's but louder on 59 entries
   (C, asserted). GU's call (kept: 4U em082 ships em031's call too) is GU's own (10 of 4U's 155 records equal) and posts
   GU's request numbers (1000..1029 for 4U's 1100..1199), so the whole 4U request under it would leave 28 GU requests
   silent. Ours: field 13 = GU Kushala's request + bank under sound\se\em\em024_01\snd_em024_01, the 5 waves its 4U ones
   (lossless), GU's level + 4U's em082 - em031 dB difference on those 59 entries, and byte 5 of 2 bank entries (GU
   raised it for its new 18 kHz recordings: fs_front 98 -> 123, wing 71 -> 89; G: a level byte) back to 4U's. Note: GU
   re-recorded Kushala (its 5 waves are not 4U em031's samples), so Rusted's footsteps / wings are 4U recordings
   (12..16 kHz) next to GU's: the tester should listen. Not carried (G): 4U request 154 (nothing we ship posts it) and
   entry 200's w14 / w15 (GU keeps 200 at -96 dB).
   User test 2 (2026-12-10 night, quest 11149 at 00:01:16): "sometimes the roar is missing, sometimes the music".
   Cause NOT FOUND. Checked (C, scratch sndids.py): every request id of GU's em024 call (167 records, 73 ids) is in
   its request em024_01 (220 entries, no duplicates), every own-bank group it names is in its bank, and the request
   (file 0x10f8a) loaded at quest start (log 00:01:16.067). The arc also carries GU's em024_00 request + bank (kept
   from the donor, not referenced by field 13). New: the bgm play line now also logs its quests (core bgm.c).
   User test 3 (2026-12-11, final1): "no roar" (Ash Kecha Wacha the same; Plum and Dah'ren roar). CAUSE (S, 0.1.1):
   the arc order. Its bank sat at arc index 20, before 69 of the 82 waves it names (GU's em024_00\wav\*, indexes
   22..84; only its 5 own 4U waves came before it). Every GU enemy arc (137 of 137) and every other port puts a bank
   after all its waves (GU em024_00: waves 14..70, bank 71, common waves, common bank 220, request 221); Ash and
   Rusted were the only two arcs that broke it (scratch roar\ordkind.py). GU's bank ready check (rSoundBank vt slot
   0x1789780 = 0x876774, C: a wave whose +0x50 bit 0 is clear is released and its pointer cleared, S that the bit is
   'loaded') then keeps no wave for those entries: the roar (requests 121..123 = bank group 10 'em024_vo_bind', posted
   by GU's shared call in bank-3 motions 3001 / 3002 / 3003 / 3005 / 3009 / 3010 / 3011 / 3015 / 3018 / 3054, C) and
   every other GU-recorded sound of it; its 4U footsteps / wings came first and played. NOT the cause (C): the request
   data (= GU em024_00's byte for byte but the path and w9 / w10 of 59 entries in groups 0 / 20 / 60..80; group 10
   untouched), the memory (its own waves 1.0 MB against Dah'ren's 2.4 MB and Dalamadur's 2.5 MB, which roar; GU
   em084_00 2.35 MB). Fix: tools/snd4u2gu.py sound_order (GU's order: bank after its waves, request after its banks;
   GU's 137 arcs unchanged by it), files byte-equal, only the order changed. Log: "sound: rusted_kushala_daora request
   .. bank ..: N of 82 bank entries without a wave" (0 expected) and "sound: rusted_kushala_daora roar request 121 ->
   found, bank .., wave .. (loaded)" (core se4u.c, hook snd_req_entry 0xb68280; that test log was removed again on
   2026-12-15 before the PR). Not played.
   How found: scratch roar\allarcs.py / emwav.py (banks, sizes), reqdiff.py (request = GU's), roarid.py (request ->
   bank group / index: w7 >> 16, w0 byte 2), mss.py (call records posting them), order.py / ordkind.py (arc order),
   GU 0x87654c (bank loader) / 0x876774 (ready check) / 0xb67a0c (request loader) / 0xb68280 (entry lookup) by hand.
3. m01002 and its story mode, m11038 (above).
4. Weapon raw / element on GU's balance (the ports' rule).

## Module work (not built; addresses C unless marked; module pass 2026-12-10: 1 and 2 stay OPEN, reasons below)
1. G-quest horn restore: 4U slot 40 0x7cdd28, only in quests 11023 / 11024 / 11038 (0x6a32ec): if event bit 0
   (W+0x7987, set by 0x91dc0c at reaction 10/114) is set, +0x24 = 1 (the horn stays broken). GU slot 119 0xdf4710 has no
   quest test: a hook on variant 1 in 11148 / 11149 (the event bit's GU twin is not traced).
   Module pass 2026-12-10, NOT BUILT (OPEN): traced further (C): m11023 / m11024 / m11038 are exactly this port's
   quests (11148 = m11023, 11149 = m11024). Slot 40 runs every frame (it adds the frame step to its timer at 0x7cdcc0)
   and only re-sets +0x24 when something cleared it; 0x91dc0c sets the bit in W+0x7987 and posts it to the quest
   manager 0x6a8920 (em byte W+0x1c0, bit, 0, arg), which has no GU partner (tools/match4u.py: none); GU's 10/114 calls
   0x9d4f4(this, 0) (a parts-table walk by rank 0x3a8d68), not an event store. GU sets +0x24 only at 10/114 and clears it
   only at setup, so the restore would do nothing in play unless the monster is set up again inside the quest; building
   it needs a store GU does not have (an invented one): left out.
2. Rust-brown burst at the horn break: 4U slot 47 0x7d3654 (10/114) calls 0xc07b6c(id 25, stage byte, colour) with
   Kushala's RGB 184 / 180 / 160 or Rusted's 90 / 55 / 38. GU slot 129 10/114 (0xdf2ac8 / 0xdf2d3c) has no colour call
   for either species; the role of 0xc07b6c (global [0x10572a4]) is OPEN (G: a tinted dust / screen burst). A NEW effect
   for GU if built: tell the user.
   Module pass 2026-12-10, research only (not built, as asked): 0xc07b6c(mgr *0x10572a4, id, byte, owner, s0 scale 1.0,
   s1, stack: kind 5, &vec, &colour RGBA (A 255)) packs a request and calls 0xc0a614 -> 0xc0765c(mgr, kind 2, record),
   the effect manager's 19-kind request switch (C). The same call with id 25 comes from other monster classes too
   (0x75b744, 0x7b9ddc: the latter once per monster, flag 0x2000 at W+0x42c), other ids from 0x1b44b8 (42), 0x340c24
   (46), 0x738018 (37), 0x82e390 (27), 0xc358ac (47) (C): id 25 is a shared manager effect, not a Kushala one; with
   the area byte and a colour it reads as a tinted area / screen effect (G, not seen). No GU partner of 0xc07b6c,
   0xc0a614 or 0xc0765c (tools/match4u.py), and GU's Kushala (variant 0 too) lost the call (C): Capcom dropped it for
   both. Building it means finding GU's kind-2 request on its own effect manager first: still OPEN; a NEW visible
   effect for GU if built.
3. Its 11 own actions (1/31, 1/32, 3/7, 3/14, 3/32, 3/34, 3/36, 3/37, 7/18, 7/20, 7/60): only in the m01002 story
   scripts, never reached here (C, ai_em024_01.reach): nothing to do. GU's dispatcher 0xdff868 has a case for each anyway
   (cat 1 0xdf4da4: 31 -> 0xdf52cc, 32 -> 0xdf5308; cat 3 0xdf9904: 0xdf9a30..0xdf9c70; cat 7 0xdfdeb4: 18 -> 0xdfe22c,
   20 -> 0xdfe244, 60 -> 0xdfe2d8; 4U 0x7d0d08 / 0x7c78e0 / 0x7d1454).
4. Class slots, nothing to do: slot 118 0xdf2180 (4U slot 39's story spawn block for quest 1002: not wanted), slot 175
   0xdffda4 (`variant == 1` -> !flag +0x51 = 1, the flag never set), slot 130 0xdf366c (`variant == 1` -> W+0x5cfc |= 2:
   dead, the horn goes through XFS), slot 133 0xdf440c (keeps conditions 6 / 7 / 8, C).
5. Wind (W+0x1c9 / GU +0x1bb), breath, tornado, shells: the same code for both species in both games (C): nothing.

## Open
- Its own 5 waves: built (Deviation 2), not heard in game.
- Names: the 4U-text names and the borrowed Kushala Notes description need the user's OK; Chinese names (G).
- 0xc07b6c's role; the event bit's GU twin (Module work 1, 2).
- etd word 24 row reading (shifted or not, above); hitzone column roles (S in the study).
- 11148 / 11149 HP row 136 (ratio rule against m11007): check in play. 11149's box is q11413's.
- 4U header bytes +0x8c / +0xA2 of the quests: not ported (meaning not read).
- In-game test: look (body detail, wing cutout, horn break groups 9 / 10), quests, carves, gear models (built, not seen).

## How it was found
- IDs: tools/alloc.py free lists; quest IDs by a scan of the GU catalog 0x1595e98, the q arcs, loose questData,
  quest_group and every ../*/allocations.toml (scratch freeq.py); icon by rendering both candidates (scratch icons.py).
- Quests: byte compares of m11023 / m11038 and the other 4U quests' +0x8c / +0xA2 (scratch cmp23.py, q8c.py); GU
  Kushala quest survey (scratch gukq.py, k4u.py); quest builder asserts.
- Look: GU / 4U texture correlations and an atlas preview (scratch tex1.py, atlas.png, recolour.png), material lists and
  constants (mats.py, mats2.py, consts.py), GU '+A' map channels (plusa.py), manifest (man.py).
- Data: byte diffs of the dt conversions against GU's dttune, word 24 search (scratch dt.py, w24.py); parts states and
  rows (parts.py).
- AI: emc parse of em031_cmd / em082_cmd / GU em024_00_cmdtbl, script-by-script tags, token compares of the roots and
  the cut scripts, action sites (scratch ai.py, ai2.py).
- Loot / gear: hagi4u / items4u.breaks_em / gear4u readers (scratch loot.py, loot2.py and the builders' asserts).
- Names: 4U msg tables and m11024's text searched for the rusted name per language (scratch qtext.py).
