/* em092_rope.c: the Great Desert's pull-back from the sand (4U, notes/plan.md "Rope: seventh search" and "Rope:
 * built"). Marks: C = read in code (4U or GU), S = strong, G = guess.
 *
 * 4U (C): a grounded hunter whose ground flags hold 0x800 (the sand) gets action 6/48 in the ground snap 0xb214f4
 * (0xb216e8; not in the air, not on a monster, HP > 0 else the normal faint), then 6/48 sink (motion 0x106, yaw 0x8000,
 * timer 120 counted down by speed) -> 6/52 lie (motion 0x264, placed at the stern base point of the hunter slot +
 * rotY(yaw) (0, 0, -500), 0xb15e28) -> 6/51 pull (motion 0x266, offset z += 2 x speed per frame, at > 30 clamp and
 * motion 0x265) -> 6/50 climb (motion 0x267, position += rotY((0, 180, 60)), at its end back to neutral); about 2 s
 * into the climb the normal stern exit takes the hunter to area 0 (trace: nextArea 0 while 0x267 plays).
 *
 * GU (C unless marked):
 *  - Motions: the hunter's motion banks are model+0xf04 + 4 x slot (0x957400), slot k from file ID 990 + k (0x29a498:
 *    co_0 / co_1 / co_2 / co_6 in slots 0 / 1 / 2 / 6, the weapon in 5), motion ID = slot x 1000 + index (0x281998:
 *    co_1 IDs 1005..1085 all hit filled co_1 slots; the Whetstone 5255 = weapon bank 255). GU's co_2 slots 100..103
 *    are empty; tools/rope_em092.py ships 4U's four rope motions as mhgu_de\em092_rope.lmt, loaded here by path
 *    (sResource vt[0x30], rMotionList DTI 0x2125210 = GOT 0x1839624; its load 0xb49e78 relocates the file in place,
 *    data at +0x64), and rope_motions() points the hunter's loaded co_2 slots 100..103 at them (only empty slots, only
 *    on the Great Desert alias; our list is kept loaded for good). GU's player\quest\com.arc itself is not changed.
 *    The 4U sink motion 0x106 = GU 1006 (co_1 6: same frame count 123 and bone set, S: the same motion).
 *  - Action: kind 1 action ROPE_ACT (386, a case GU's kind-1 switch 0x2cbfcc sends to its default 0x2ccbfc = back to
 *    neutral: no GU action has it; above every other GU switch on +0x250a) started with GU's own change 0x2831e0(pl,
 *    1, id, 0) (vt+0x2f8 = 0x2ab670: GU's action message to the other players). Hook dah_rope_act at 0x2cbfcc runs
 *    it every frame instead of GU's switch while +0x2506 == 1 and +0x250a == ROPE_ACT; the phase is the hunter's own
 *    step byte +5 (0x283090 clears +5..+7 at every action change), so another machine's copy of the hunter runs the
 *    same steps from GU's action message.
 *  - Hunter: position +0x40, yaw u16 +0xfec and target yaw +0x14a0 (gogmazios stage_cart.c), current HP s16
 *    +0x13d6 (test 6, C: GU's HP change 0x2f4930 -> 0x2f0c9c reads it, Guts writes 1 there, <= 0 -> the faint path
 *    0x2f0e4c; red HP +0x13da, max +0x13d8. Before 0.2.12 the float +0x1464 was read: that is a damage-lock timer,
 *    0x27c9d8 skips HP changes while it is > 0, normally 0 -> every test-6 check said "HP 0"), local 0x27bcd0, slot k = players +0x1c[k] (0x276278), area byte +0x1054, ground y +0x10f0,
 *    motion end 0x950bcc(pl + 1200) (the Whetstone's end), back to neutral 0x2b6e94(pl, +0x2505, 4, 0, 0).
 *  - Trigger (test 5, 2026-12-12; C unless marked), 4U 0xb214f4 -> 0xb21658: grounded (W+0x370 != 2, y - ground y
 *    <= 30), not on a monster (P2+0x9a8), not already in 6/48..52, ground word W+0x478 & 0x800 -> 6/48; ANY action
 *    group (only group 8, the faint, goes elsewhere: 0xb21664). W+0x478 is the floor's group word 2 (trace: 0x1 on
 *    the deck = m06a01d-a-g00-s00 group 5 word 2, 0x800 on the sand = m06a01d-a-g00 word 2; no other m06 floor has
 *    0x800, area 2's sand has 0x2000). GU: the ground function 0x2e85a0 calls the ground query 0x18192c(.., hit
 *    hunter+0x1060, attr +0x10a0); 0x1819b8 copies the hit polygon's unpacked group (0x1815a4: +8 = word 2 through
 *    0xc1c2fc(., 1) = group +8, the static path 0xc1c26c: group base + 32 x index + 4 + 4 x k) into the hit block
 *    (0x181d20..0x181d34), so the floor's word 2 is hunter +0x1068. The map ships 4U's sand word unchanged (m33
 *    a01 -a-g00 and -shell: word 2 = 0x800, tools/sbc.py keeps it; no GU floor uses 0x800 in word 2, scan of every
 *    GU stage SBC). Before 0.2.11 the trigger also asked for GU action kind 1 and a ground below 40: a hunter who
 *    fell in a damage or weapon action never got the rope (test 5: "rope:" only the two load lines).
 *    Air: GU +0x2505 == 2 (dala_walk.c PL_AIR_STATE, the ground function's own test 0x2e85c8, C). On a monster:
 *    dala_walk_hunter_on (= 4U P2+0x9a8, Dalamadur package). Port-only: local hunter, area 1 (the only area whose
 *    floor has the bit, so the same as 4U), the 3-per-20-s guard below.
 *  - Speed: 4U counts by the hunter's speed W+0x14 (0xb4e17c), the game delta = 2 per frame at 30 fps (60 units a
 *    second, stage_demolisher.c "Time base"); GU's twin is the hunter's +0x1c (1 per frame at 60 fps, 2 at 30), so
 *    every 4U amount ports 1:1 per unit. Test 7 (0.2.12): the old fixed 2.33 per call ran at the user's 60 fps patch
 *    as 2.33 per 1/60 s: sink 0.86 s, pull 1.9 s, exit 1.0 s into the climb. The trace's 2.33 per frame at 30 fps
 *    = 70 units per wall second: Citra ran ~17 % fast (S: sink 120 / 2.33, pull 487 / 4.66 and lie 299 / 1.3 all give
 *    the same factor), so 4U on a 3DS takes sink 2.0 s, lie 3.83 s (motion 299 frames at 1.3), pull 4.06 s, climb ->
 *    exit ~2.3 s. Motion rates: 4U W+0x39c (lie 1.3, pull 1.0) -> GU layer speed +0x50c (S, written every frame).
 *  - Old position: GU's wall sweep runs from +0x1000 to the position (stage_cart.c); a placement must write both
 *    (4U writes W+0x6e8 = position in 6/52 and 6/50). Test 7's fifth rope (sand at z -1763, ahead of the ship): the
 *    sweep to the stern hit the hull, the hunter stayed at (550, 0, -450) for the whole lie and pull (camera too).
 *  - Exit: GU's own exit request (*0x188ca48 +0x4a next area 0, +0x51 variant 0, *0x18977a0 +0x1a4 bit 1), the way
 *    em092_area.c moves the hunters to area 2, ROPE_EXIT frames into the climb (local hunter only).
 *  - Camera (C, notes/plan.md "Rope: camera, effects, creak"): 4U 0xc049f4 (local hunter only) case 4 at 6/52's
 *    start sets the camera's target angles pitch 0, yaw = hunter yaw + 0x8000 (+0xf8 / +0xfc, flag +0x104), case 5
 *    every lie frame past 116 (0xb0a448 mode 2) also the look-at point joint 0 + rotY(yaw)(0, 150, 60) (+0xe8, flag
 *    +0x105); case 6 / 7 change nothing (7's +0x106 has no reader). 4U's camera update 0xc009ac smooths toward the
 *    target angles at speed 3 and uses the point instead of hunter + offsets; the flags stay until the camera reset
 *    of the next area. GU's camera 0x24e54 has the same target angles (+0x9e8 / +0x9ec, GU 0x228c4 writes them in
 *    4U's cases 0 / 1 / 3, smoothed at speed 3 by 0x1c3cc at 0x25308) and builds the look-at as s6 / s2 / s4 just
 *    before hook dah_rope_cam (0x25434, r4 = camera, +0x85c its hunter): there the target angles are set (GU smooths
 *    them from the next frame, S) and the look-at replaced, which the eye then follows. Off at an area change, or
 *    120 frames after the rope action ends.
 *  - Effects: tools/rope_em092.py ships em092_rope.psl (GU's dust 207 / 206 / 208 at 4U's frames, the twins of 4U's
 *    MEF 6 / 5 / 53); GU plays a hunter's motion effects from the co_k PSL (file ID 0x8d7 + k, DTI 0x188a074, 0x29af34)
 *    whose entries the sequencer 0x31d218 reads from the live table (0x324aa8); rope_effects() puts ours into GU's
 *    co_2 PSL slots 100..103 (empty slots only) at each rope start. Since 2026-12-14 night (user: "the dust at the pull
 *    is dark") the file has no entries, so nothing is put in: 4U's own MEF 6 / 5 / 53 (qe007_000 / cm007_002 /
 *    qe007_005, the ship area's sand colour) are posted at the same frames by em092_dust.c from Dah'ren's arc.
 *  - Creak: pl_rope_kisimi = GU's quest request 34 (se4u.c). 4U's request of it was NOT found (no sound call in the
 *    rope actions, empty sound groups in the motions, no caller of the request functions with 34); played here at
 *    the pull's start and the pull end (G: the moments the rope is under load).
 *  - Sink (test 9, 2026-12-13; C unless marked). 4U 6/48 step 1 (0xb4e0c0): h+0xd14 below -250 -> -250 and nothing
 *    else; otherwise W.y (W+0x14) -= 2 x speed, h+0xd14 -= 2 x speed, W.z += 5 x speed (speed = h+0x14). h+0xd10..
 *    +0xd18 is uMHchar's model offset: the drawn position h+0x40 = h+0xd00 + h+0xd10 (0xb05934, 0xb07a94 in
 *    uMHchar_vt9 0xb0762c), cleared at every action change without flag 0x2000 (0xb1cb18; 6/48 -> 6/52 passes
 *    0x2000 and 6/52 writes +0xd14 = 0 itself, 0xb4e468). 4U's ground snap 0xb21584 (grounded, y - ground <= 30 ->
 *    y = ground) lifts W.y back every frame, so the hunter is DRAWN at ground + h+0xd14: 240 units down after the
 *    120 units of the timer (a hunter is about 180 tall: gone). The camera does NOT go down with him (C, 2026-12-14:
 *    4U's camera update 0xc009ac reads the logic W+0x10, the cam-floor ray 0xc06574 too; the earlier S line "the
 *    follow camera goes down with him" from the footage is contradicted by that code).
 *    GU: the offset pair exists only in uEnemyCharacter (+0x1370 / +0x1380, 0x71850; a monster's +0x1384 = 4U
 *    +0xd14, em092_move.c); the hunter has none (S: 4U 0xb4a710 writes h+0xd14 = 70 beside motion 0x105, its GU
 *    twin 0x2bbc1c (motion 1005) has no such store; hunter code uses +0x1384 as a resource pointer). GU's hunter
 *    frame (slot 9 0x29b65c -> 0x29b8e8): actions 0x2cbb5c (0x29bd90) -> move 0x2e9720 -> 0x2e7aa0 -> vt+0x368 =
 *    the ground function 0x2e846c (its snap 0x2e8768 = 4U's) -> vt+0xc8 = 0x27c354, which builds the drawn matrix
 *    (0x53a850, vt+0x4c = 0x94e224) from the position +0x40. So a y written by the action is lifted before it is
 *    drawn (that is also why lie / pull at y -242 show at sand height, in 4U too: the trace's y alternates -242 /
 *    0). Port: hook dah_rope_sink at 0x27c354's entry (r0 = the hunter, every hunter on every machine) builds the
 *    drawn state at sand height + the sunk amount and restores GU's y at once (GU's own drawn-offset branch
 *    0x27c3a8..0x27c404, C: y +0x44 saved, offset added, 0x53a850 / vt+0x4c / vt+0x268 / vt+0x50, the saved y
 *    written back to +0x44 / +0xa4 / +0xe4), so the logic y stays the sand height (4U's W.y) and the camera never
 *    sees the sunk y (draw-only sink, 2026-12-14; before, the sunk y stayed in +0x44 and the look-at went 250 under
 *    the sand). The sand plane m06a01d-a-g00 is flat at y 0 (C,
 *    the map's notes), the only floor with the sand bit: SAND_Y, the same on every machine (a copy's own ground
 *    field need not be fresh). The amount counts by the hunter's own step in the action, which every machine runs
 *    from GU's action message.
 *  - Faint on the sand (2026-12-13; C unless marked). 4U's ground snap 0xb214f4, after the snap (grounded: W+0x370
 *    != 2, not on a monster, y - ground <= 30) and the sand bit (0xb2165c), sends action group 8 (the faint) to
 *    0xb2172c: h+0xd14 below -250 -> -250 and nothing else; otherwise h+0xd14 -= 2 x speed, W.y -= 2 x speed, W.z +=
 *    10 x speed (literals 0xb21814..0xb21820: -250, -250, 2.0, 10.0; speed = h+0x14). No local-hunter test and no
 *    stage test on that path: every hunter object in group 8 on a floor with the bit. Any action of group 8. The
 *    offset goes back to 0 at the next action change (0xb1cb18, as above). A local hunter with HP <= 0 on the sand
 *    who is not yet in group 8 gets the normal faint 0xb23098(h, 0, 0) there (0xb21690; while the quest is ending,
 *    0x6b4014(sQuest, 0): HP 1 and the rope instead).
 *    GU: the action kind is 1 << 4U's group (dispatcher 0x282dc8: kind 64 -> vt+0x32c = 0x2b99d4, whose
 *    "already down" test 0x2f59fc(pl, 4) lists 4U 0xd05da4(h, 4)'s action numbers 4..8 / 25 / 36 / 67 / 81; kind
 *    0x100 -> vt+0x330 = 0x2c312c). GU's faint start 0x2c22f0(pl, id, flags) = 4U 0xb23098 by its body (HP and red
 *    HP 0, the same flag clears, action (0x100, id, flags | 32) = 4U's (8, id, flags | 32)). So "group 8" = kind
 *    0x100, and its handler 0x2c312c runs every frame of a faint before GU's move, as 4U's rope action does for
 *    the rope: hook dah_faint at its entry runs 0xb2172c's body there (the conditions from the last frame's ground
 *    function), and dah_rope_sink_c, the one place that draws an offset, draws him at sand height + the amount
 *    after GU's snap, draw-only (draw_at; the logic y is never changed since 2026-12-14, so faint_unwrite has
 *    nothing to undo any more); the amount is 0 again at every new action, outside
 *    area 1 and when the faint kind is left (4U's clear at the action change), so GU's cart flow and the camp
 *    never see it. Every machine, every hunter object it runs, from that hunter's own action kind (GU's action
 *    message) and its own floor word: nothing is sent. S: a copy of another hunter has a fresh floor word (GU's
 *    ground function runs for it); when it has not, that machine logs it and does not sink the copy (nothing
 *    else differs). Not ported: W.y -= 2 x speed (the snap lifts it; at most 2 units under the drawn offset).
 *  Not ported (GU twins not traced, reported): vt+0xc8(p, 0) (ground / gravity off, S) and P2+0xec bit 0x20000.
 *  If GU's own ground function or a hit changes the action, the rope ends there (logged). Log: "rope: ...". */
#include "game.h"
#include "util.h"
#include "se4u.h"
#include "wystone.h"
#include "em092.h"

#define plState       FN(void (*)(void *, uint32_t, uint32_t, uint32_t), 0x282fd8)   /* 4U 0xb22734 (S, em092_deck.c) */
#define plFlagB       FN(void (*)(void *, uint32_t), 0x2a25a8)                       /* 4U 0xb3a624 (C, em092_deck.c) */
#define ROPE_ACT      386u          /* kind-1 action ID free in GU (0x2cbfcc default) */
#define ROPE_PATH     "mhgu_de\\em092_rope"
#define DTI_RMOTION   0x2125210u    /* rMotionList (GOT 0x1839624, its DTI ctor 0xb4a190) */
#define RES_MGR       0x2126a64u    /* sResource (behind GOT 0x1839450) */
#define VT_RMOTION    0x1792f98u    /* rMotionList object vtable (ctor 0xb49d08) */
#define RES_DATA      0x64u         /* relocated LMT */
#define MDL_BANKS     0xf04u        /* hunter motion banks (0x957400) */
#define CO2_SLOT      2u
#define ROPE_SLOT0    100u          /* co_2 100..103 = 4U 0x264..0x267 */
#define MOT_SINK      1006u         /* co_1 6 (4U 0x106) */
#define MOT(k)        (CO2_SLOT * 1000u + ROPE_SLOT0 + (k))
#define H_POS         0x40u
#define H_STEP        0x5u          /* the action's step byte (0x2d6640) */
#define H_YAW         0xfecu
#define H_YAW_TGT     0x14a0u
#define H_GROUND      0x10f0u
#define H_HP          0x13d6u       /* s16 current HP (0x2f0c9c, C) */
#define H_AREA        0x1054u
#define H_KIND        0x2506u
#define H_ACT         0x250au
#define H_DRAWN       0x2505u
#define H_FLOOR_W2    0x1068u       /* u32 the floor's group word 2 (hit block +0x1060 + 8; 4U W+0x478) */
#define SAND_BIT      0x800u        /* 4U 0xb2165c */
#define H_AIR         0x2505u       /* u8 2 = airborne (0x2e85c8) */
#define SNAP_UP       30.0f         /* 4U: y - ground y <= 30 */
#define H_DT          0x1cu         /* f32 the hunter's step in 60-fps units (pos += vel x dt, 0x2e9a54; dala_walk.c) */
#define H_PREV        0x1000u       /* float[3] the pre-move position the wall sweep starts from (0x182374, stage_cart.c;
                                       GU's placement 0x28e2c8 writes it with +0x40) = 4U W+0x6e8 */
#define H_MOT_FRAME   0x500u        /* layer-0 frame (game.h motionFrame) */
#define H_MOT_SPEED   0x50cu        /* layer-0 speed: the frame steps by +0x50c x +0x1c (0x53a5bc, C) = 4U W+0x39c (S) */
#define LIE_RATE      1.3f          /* 4U 6/52 W+0x39c = 1.3 (0xb4e340) */
#define PULL_RATE     1.0f          /* 4U 6/51 W+0x39c = 1.0 (0xb4e13c) */
#define SINK_TIME     120.0f        /* 4U P2+0x38 = 120.0 (0xb4e084) */
#define SINK_DRIFT    5.0f          /* 4U z += 5 x speed (0xb4e0e4) */
#define SINK_RATE     2.0f          /* 4U h+0xd14 -= 2 x speed, W.y too (0xb4e0e4 / 0xb4e0f0 / 0xb4e100) */
#define SINK_MIN      -250.0f       /* 4U: below it -> -250 (0xb4e12c / 0xb4e130) */
#define SAND_Y        0.0f          /* the sand plane m06a01d-a-g00 (flat, the only floor with SAND_BIT) */
#define PULL_START    -500.0f       /* 4U P2+0x20 (0xb4e340) */
#define PULL_END      30.0f         /* 4U clamp (0xb4e1a4) */
#define PULL_LINK     -12.6f        /* trace: 6/50 placed at z 2000.6 = offset -12.6 + 60 (4U's link to 6/50 fires
                                       there, before the clamp; 0x265 never seen) */
#define LEDGE_Y       86.1f         /* trace: 6/50's y from 4U's ground query 0x2ba360 on the stern ledge */
#define ROPE_EXIT     140.0f        /* units into the climb: the trace's 2.0 s x 1.17 (see "Speed") */
#define BLEND         4.0f          /* GU's own player blend (the Whetstone, 0x2d669c) */
#define DTI_PSL       0x188a074u    /* rProofEffectMotSequenceList (GOT 0x1839638) */
#define FILE_MGR      0x18571e8u    /* *: the file-ID loader 0x152960's object (GOT 0x1838d78, 0x29af44) */
#define PSL_CO2       0x8d9u        /* GU's co_2 PSL: file ID 0x8d7 + bank (0x29af34) */
#define CAM_HUNTER    0x85cu
#define CAM_PITCH     0x9e8u        /* target angles (4U cam +0xe88) */
#define CAM_YAW       0x9ecu
#define CAM_FRAME     116u          /* 4U 0xb0a448(p, 2, 0, 116.0): lie frames past 116 */
#define CAM_KEEP      120u          /* port: frames after the action's end */
#define SE_CREAK      34u           /* pl_rope_kisimi */

#define G_PLAYERS     0x1885b58u
#define G_AREA        0x188ca48u
#define G_STAGE_PTS   0x18977a0u
#define G_QUEST       0x188ad90u
#define localHunter   FN(void *(*)(uint32_t), 0x276278)
#define questBusy     FN(uint32_t (*)(uint32_t, uint32_t, uint32_t), 0x3a5ed0)
#define hunterNoExit  FN(uint32_t (*)(void *), 0x2f722c)
#define plAction      FN(void (*)(void *, uint32_t, uint32_t, uint32_t), 0x2831e0)
#define plMotion      FN(void (*)(void *, uint32_t, float, float), 0x281998)
#define motEnd        FN(int (*)(void *), 0x950bcc)
#define plNeutral     FN(void (*)(void *, uint32_t, uint32_t, uint32_t, uint32_t), 0x2b6e94)
#define resByFile     FN(void *(*)(void *, uint32_t, void *), 0x152960)
#define resRelease    FN(void (*)(void *), 0x887660)

enum { PH_SINK = 1, PH_LIE, PH_PULL, PH_PULL_END, PH_CLIMB };
typedef void *(*res_get_t)(void *mgr, void *dti, const char *path, uint32_t mode);

/* 4U 0xb15e28 base points: slots 0 / 2 and 1 / 3; yaw per slot 0xf31d64 (C) */
static const float k_base[2][3] = {{-152.0f, -242.0f, 2048.0f}, {181.0f, -242.0f, 2051.0f}};
static const uint16_t k_yaw[4] = {0x8000, 0x8000, 0x7000, 0x9000};

struct rope {
    void *pl;
    float timer, off, t, total, lie_t, placed[3];   /* t / total / lie_t in 60-fps units */
    float sunk;                                     /* 4U h+0xd14 of 6/48: 0 .. -250, drawn by dah_rope_sink_c */
    uint32_t calls, moved;
    uint8_t exit_sent, phase;                       /* phase = the last step run (GU clears +5 at an action change) */
    uint8_t sink_logs;
};
static struct rope s_rope[4];     /* per hunter (every machine runs its copies of the others) */
#define isLocal       FN(uint32_t (*)(void *), 0x27bcd0)
int dala_walk_hunter_on(const void *pl) __attribute__((weak, visibility("hidden")));   /* 4U P2+0x9a8 (dala_walk.c) */
static void *s_list;              /* our rMotionList, kept for good */
static void *s_psl;               /* our PSL, kept for good */
static uint8_t s_tried, s_psl_tried, s_logs;
/* 4U's camera cases 4 / 5 for the local hunter (dah_rope_cam_c) */
static struct { void *pl; float at[3]; uint32_t yaw, left; uint8_t on, look; } s_cam;
static uint32_t s_tries, s_window;

static int log_ok(void) { return ++s_logs <= 120; }

static uint32_t *lmt_table(void *res, uint32_t *count)
{
    if (!res || FIELD(uint32_t, res, 0) != MAIN(VT_RMOTION)) return 0;
    uint8_t *d = FIELD(uint8_t *, res, RES_DATA);
    if (!d || FIELD(uint32_t, d, 0) != 0x00544d4cu || FIELD(uint16_t, d, 4) != 67) return 0;
    *count = FIELD(uint16_t, d, 6);
    return (uint32_t *)(d + 8);
}

/* the hunter's co_2 slots 100..103 -> our four animations (empty slots only) */
static void rope_motions(void *pl)
{
    if (!s_tried) {
        s_tried = 1;
        void *mgr = *(void **)MAIN(RES_MGR);
        res_get_t get = (*(res_get_t **)mgr)[0x30 / 4];
        s_list = get(mgr, (void *)MAIN(DTI_RMOTION), ROPE_PATH, 1);
        uint32_t n = 0;
        if (!lmt_table(s_list, &n) || n < 4) {
            logf("rope: motions %s NOT loaded (%x, %u slots): the rope stays off", ROPE_PATH,
                 (uint32_t)(uintptr_t)s_list, n);
            s_list = 0;
        } else {
            logf("rope: motions %s loaded (%x, %u slots)", ROPE_PATH, (uint32_t)(uintptr_t)s_list, n);
        }
    }
    uint32_t n = 0, m = 0, *src = lmt_table(s_list, &n), *dst = lmt_table(FIELD(void *, pl, MDL_BANKS + 4 * CO2_SLOT), &m);
    if (!src || !dst || m < ROPE_SLOT0 + 4) return;
    uint32_t put = 0;
    for (uint32_t k = 0; k < 4; k++) {
        if (dst[ROPE_SLOT0 + k] == src[k]) continue;
        if (dst[ROPE_SLOT0 + k]) {
            if (log_ok()) logf("rope: GU co_2 slot %u is not empty: left alone", ROPE_SLOT0 + k);
            continue;
        }
        dst[ROPE_SLOT0 + k] = src[k];
        put++;
    }
    if (put && log_ok()) logf("rope: %u motions put into the hunter's co_2 slots %u..%u (bank %x)", put, ROPE_SLOT0,
                              ROPE_SLOT0 + 3, (uint32_t)(uintptr_t)FIELD(void *, pl, MDL_BANKS + 4 * CO2_SLOT));
}

static int ready(void *pl)
{
    uint32_t n = 0, m = 0, *src = lmt_table(s_list, &n), *dst = lmt_table(FIELD(void *, pl, MDL_BANKS + 4 * CO2_SLOT), &m);
    if (!src || !dst || m < ROPE_SLOT0 + 4) return 0;
    for (uint32_t k = 0; k < 4; k++) if (dst[ROPE_SLOT0 + k] != src[k]) return 0;
    return 1;
}

/* a loaded PSL's entry table (data at +0x64, 'PSL' v2, relocated by its load 0x324b48) */
static void **psl_table(void *res, uint32_t *count)
{
    if (!res) return 0;
    uint8_t *d = FIELD(uint8_t *, res, RES_DATA);
    if (!d || FIELD(uint32_t, d, 0) != 0x004c5350u || FIELD(uint16_t, d, 4) != 2) return 0;
    *count = FIELD(uint16_t, d, 6);
    return (void **)(d + 8);
}

/* GU's co_2 PSL slots 100..103 -> our entries (the dust of the rope motions; empty slots only) */
static void rope_effects(void)
{
    if (!s_psl_tried) {
        s_psl_tried = 1;
        void *mgr = *(void **)MAIN(RES_MGR);
        res_get_t get = (*(res_get_t **)mgr)[0x30 / 4];
        s_psl = get(mgr, (void *)MAIN(DTI_PSL), ROPE_PATH, 1);
        uint32_t n = 0;
        if (!psl_table(s_psl, &n) || n < 4) {
            logf("rope: effects %s.psl NOT loaded (%x, %u entries): no dust", ROPE_PATH, (uint32_t)(uintptr_t)s_psl, n);
            s_psl = 0;
        }
    }
    uint32_t n = 0, m = 0, put = 0;
    void **src = psl_table(s_psl, &n);
    void *fm = *(void **)MAIN(FILE_MGR);
    if (!src || !fm) return;
    void *gu = resByFile(fm, PSL_CO2, (void *)MAIN(DTI_PSL));
    void **dst = psl_table(gu, &m);
    if (dst && m >= ROPE_SLOT0 + 4)
        for (uint32_t k = 0; k < 4; k++) {
            if (!src[k] || dst[ROPE_SLOT0 + k] == src[k]) continue;
            if (dst[ROPE_SLOT0 + k]) {
                if (log_ok()) logf("rope: GU co_2 PSL slot %u is not empty: left alone", ROPE_SLOT0 + k);
                continue;
            }
            dst[ROPE_SLOT0 + k] = src[k];
            put++;
        }
    if (log_ok()) logf("rope: effects: GU co_2 PSL %x (%u entries), %u of ours put in", (uint32_t)(uintptr_t)gu, m, put);
    if (gu) resRelease(gu);
}

/* 4U 0xc049f4 case 5's point: joint 0 + rotY(yaw)(0, 150, 60) */
static void cam_point(void *pl)
{
    float j[4], a = (float)FIELD(uint32_t, pl, H_YAW) * (6.2831853f / 65536.0f);
    jointPos(pl, 0, j);
    s_cam.at[0] = j[0] + 60.0f * sinf_gu(a);
    s_cam.at[1] = j[1] + 150.0f;
    s_cam.at[2] = j[2] + 60.0f * cosf_gu(a);
    if (!s_cam.look) logf("rope: camera: look-at (%d, %d, %d) (4U case 5)", (int)s_cam.at[0], (int)s_cam.at[1],
                          (int)s_cam.at[2]);
    s_cam.look = 1;
}

static void cam_off(const char *why)
{
    if (s_cam.on) logf("rope: camera back to GU's (%s)", why);
    s_cam.on = s_cam.look = 0;
    s_cam.pl = 0;
}

/* hook at 0x25434 in GU's camera update 0x24e54 (r4 = camera; s6 / s2 / s4 = the look-at): 4U's cases 4 / 5 */
int dah_rope_cam_c(uint32_t *regs)
{
    if (!s_cam.on) {
        dah_deck_cam(regs);                                       /* 4U's deck side camera (em092_deck.c) */
        return 0;
    }
    uint8_t *cam = (uint8_t *)(uintptr_t)regs[4];
    if (FIELD(void *, cam, CAM_HUNTER) != s_cam.pl) return 0;
    if (!dah_on_desert()) {
        cam_off("left the Great Desert");
        return 0;
    }
    FIELD(uint32_t, cam, CAM_PITCH) = 0;
    FIELD(uint32_t, cam, CAM_YAW) = s_cam.yaw;
    if (s_cam.look) {
        float *fp = (float *)(void *)(regs - 16);     /* the trampoline's d0..d7 */
        fp[6] = s_cam.at[0];
        fp[2] = s_cam.at[1];
        fp[4] = s_cam.at[2];
    }
    return 0;
}

static uint32_t slot_of(void *pl)
{
    uint32_t mgr = *(uint32_t *)MAIN(G_PLAYERS);
    for (uint32_t k = 0; mgr && k < 4; k++) if (FIELD(void *, mgr, 0x1c + 4 * k) == pl) return k;
    return 0;
}

static struct rope *state(void *pl)
{
    for (uint32_t k = 0; k < 4; k++) if (s_rope[k].pl == pl) return &s_rope[k];
    for (uint32_t k = 0; k < 4; k++) if (!s_rope[k].pl) { s_rope[k].pl = pl; return &s_rope[k]; }
    s_rope[0].pl = pl;
    return &s_rope[0];
}

static void set_yaw(void *pl, uint32_t yaw)
{
    FIELD(uint32_t, pl, H_YAW) = yaw & 0xffff;
    FIELD(uint32_t, pl, H_YAW_TGT) = yaw & 0xffff;
}

/* the hunter's step in 60-fps units (1 at 60 fps, 2 at 30) = 4U's speed W+0x14 */
static float pl_dt(void *pl)
{
    float d = FIELD(float, pl, H_DT);
    return d > 0.0f && d <= 16.0f ? d : 1.0f;
}

/* position and the wall sweep's start together (4U W+0x6e8 = position; GU 0x28e2c8 writes +0x40 and +0x1000) */
static void set_pos(void *pl, struct rope *r, float x, float y, float z)
{
    float *p = &FIELD(float, pl, H_POS), *o = &FIELD(float, pl, H_PREV);
    p[0] = o[0] = r->placed[0] = x;
    p[1] = o[1] = r->placed[1] = y;
    p[2] = o[2] = r->placed[2] = z;
}

/* a frame's start: did GU move the hunter away from our last placement? (log, at most 6 per rope) */
static void check_moved(void *pl, struct rope *r)
{
    float *p = &FIELD(float, pl, H_POS), dx = p[0] - r->placed[0], dz = p[2] - r->placed[2];
    if (dx * dx + dz * dz > 400.0f && ++r->moved <= 6)
        logf("rope: phase %u: hunter moved by GU from (%d, %d, %d) to (%d, %d, %d) since the last placement", r->phase,
             (int)r->placed[0], (int)r->placed[1], (int)r->placed[2], (int)p[0], (int)p[1], (int)p[2]);
}

/* 4U 0xb15e28: base point of the slot + rotY(yaw) (0, 0, off) */
static void place(void *pl, struct rope *r, uint32_t slot, float off)
{
    float a = (float)FIELD(uint32_t, pl, H_YAW) * (6.2831853f / 65536.0f);
    set_pos(pl, r, k_base[slot & 1][0] + off * sinf_gu(a), k_base[slot & 1][1], k_base[slot & 1][2] + off * cosf_gu(a));
}

static void mot_rate(void *pl, float rate) { FIELD(float, pl, H_MOT_SPEED) = rate; }

/* GU's exit request to the camp (em092_area.c hunter_move's gates); 1 = sent */
static int exit_to_camp(void *pl)
{
    uint32_t g = *(uint32_t *)MAIN(G_AREA), st = *(uint32_t *)MAIN(G_STAGE_PTS), q = *(uint32_t *)MAIN(G_QUEST);
    if (!g || !st || !q) return 0;
    if (FIELD(uint8_t, g, 0x49) == 0) return 1;
    if (FIELD(uint32_t, st, 0x1a4) & 2) return 1;                 /* a change is pending already */
    if (questBusy(q, 5, 1) || FIELD(uint8_t, q, 0x55) > 12 || (hunterNoExit(pl) & 2)) return 0;
    FIELD(uint8_t, g, 0x4a) = 0;
    FIELD(uint8_t, g, 0x51) = 0;
    FIELD(uint32_t, st, 0x1a4) |= 2;
    logf("rope: exit: area %u -> 0 requested (GU exit request, 4U's stern exit)", FIELD(uint8_t, g, 0x49));
    return 1;
}

/* hook at 0x2cbfcc (entry; r0 = hunter): our action instead of GU's kind-1 switch; 1 = handled */
int dah_rope_act_c(uint32_t *regs)
{
    void *pl = (void *)(uintptr_t)regs[0];
    if (FIELD(uint16_t, pl, H_KIND) == 1 && FIELD(uint16_t, pl, H_ACT) == DAH_CRAWL_ACT && dah_on_desert())
        return dah_deck_crawl(pl);                                /* 4U 0/121 (em092_deck.c) */
    if (FIELD(uint16_t, pl, H_ACT) != ROPE_ACT || FIELD(uint16_t, pl, H_KIND) != 1 || !dah_on_desert()) return 0;
    struct rope *r = state(pl);
    uint8_t *step = &FIELD(uint8_t, pl, H_STEP);
    uint32_t slot = slot_of(pl), local = isLocal(pl);
    float dt = pl_dt(pl);                                         /* 4U's speed W+0x14 (header: Speed) */
    r->calls++;
    r->t += dt;
    r->total += dt;
    if (!ready(pl)) rope_motions(pl);
    if (*step >= PH_LIE && *step <= PH_CLIMB) check_moved(pl, r);
    if (*step && *step <= PH_CLIMB) r->phase = *step;
    switch (*step) {
    case 0:                                                       /* 6/48 step 0 (0xb4e050) */
        *step = r->phase = PH_SINK;
        r->timer = SINK_TIME; r->t = r->total = 0.0f; r->calls = r->moved = 0; r->exit_sent = 0;
        r->sunk = 0.0f; r->sink_logs = 0;
        rope_effects();
        {
            /* 0xb4e068 0xb22734(p, 0, 0, 1): posture W+0x370 = 0, the weapon away (Discord report: a hunter thrown off
             * with the weapon drawn held it through the whole rope); 0xb4e0bc 0xb3a624(p, 1) */
            uint8_t was = FIELD(uint8_t, pl, H_DRAWN);
            plState(pl, 0, 0, 1);
            plFlagB(pl, 1);
            logf("rope: sink: posture %u -> %u (4U 0xb22734(p, 0, 0, 1): the weapon away)", was,
                 FIELD(uint8_t, pl, H_DRAWN));
        }
        plMotion(pl, MOT_SINK, BLEND, 0.0f);
        set_yaw(pl, 0x8000);
        logf("rope: sink: hunter %x slot %u at (%d, %d, %d), step %u/1000 per call (4U 6/48, motion 1006)",
             (uint32_t)(uintptr_t)pl, slot, (int)FIELD(float, pl, H_POS), (int)FIELD(float, pl, H_POS + 4),
             (int)FIELD(float, pl, H_POS + 8), (uint32_t)(dt * 1000.0f));
        break;
    case PH_SINK:                                                 /* 6/48 step 1: timer, drift toward the stern */
        if (r->sunk < 0.0f)                                       /* the drawn y of dah_rope_sink_c back to the sand */
            FIELD(float, pl, H_POS + 4) = FIELD(float, pl, H_PREV + 4) = SAND_Y;   /* before GU's move (4U W.y) */
        FIELD(float, pl, H_POS + 8) += SINK_DRIFT * dt;
        if (r->sunk < SINK_MIN) r->sunk = SINK_MIN;               /* 4U 0xb4e0cc */
        else {
            FIELD(float, pl, H_POS + 4) -= SINK_RATE * dt;        /* 4U W.y: GU's snap lifts it again (0x2e8768) */
            r->sunk -= SINK_RATE * dt;                            /* 4U h+0xd14 */
        }
        r->timer -= dt;
        if (r->timer > 0.0f) break;
        logf("rope: sink end: model sunk by %d of 4U's 250 (h+0xd14), %u units, drawn by the hook %u times", (int)-r->sunk,
             (uint32_t)r->t, r->sink_logs);
        r->sunk = 0.0f;                                           /* 4U 6/52: h+0xd14 = 0 (0xb4e468) */
        *step = PH_LIE;                                           /* 6/52 (0xb4e340) */
        set_yaw(pl, k_yaw[slot]);
        r->off = PULL_START;
        place(pl, r, slot, r->off);
        plMotion(pl, MOT(0), 0.0f, 0.0f);
        mot_rate(pl, LIE_RATE);
        r->lie_t = 0.0f;
        if (local) {                                              /* 4U 0xc049f4 case 4 */
            s_cam.pl = pl;
            s_cam.yaw = (FIELD(uint32_t, pl, H_YAW) + 0x8000u) & 0xffff;
            s_cam.look = 0;
            s_cam.left = 0;
            s_cam.on = 1;
        }
        logf("rope: lie: slot %u at (%d, %d, %d) yaw %x after %u units / %u calls (4U 6/52, motion %u)%s", slot,
             (int)FIELD(float, pl, H_POS), (int)FIELD(float, pl, H_POS + 4), (int)FIELD(float, pl, H_POS + 8),
             k_yaw[slot], (uint32_t)r->t, r->calls, MOT(0), local ? ", camera case 4" : "");
        r->t = 0.0f;
        break;
    case PH_LIE:
        place(pl, r, slot, r->off);
        mot_rate(pl, LIE_RATE);
        r->lie_t += dt * LIE_RATE;                                /* the motion's frame, as 4U's 0xb0a448 asks it */
        if (r->lie_t > (float)CAM_FRAME && local && s_cam.on && s_cam.pl == pl) cam_point(pl);   /* 4U case 5 */
        if (!motEnd((uint8_t *)pl + 1200)) break;
        *step = PH_PULL;                                          /* 6/51 (0xb4e13c) */
        plMotion(pl, MOT(2), 0.0f, 0.0f);
        mot_rate(pl, PULL_RATE);
        se4u_play(pl, SE_CREAK);
        logf("rope: pull: from z offset %d after %u units of lying (4U 6/51, motion %u)", (int)r->off, (uint32_t)r->t,
             MOT(2));
        r->t = 0.0f;
        break;
    case PH_PULL:
        mot_rate(pl, PULL_RATE);
        r->off += 2.0f * dt;                                      /* 4U 0xb4e17c */
        if (r->off < PULL_LINK) {
            place(pl, r, slot, r->off);
            break;
        }
        /* 6/50 (0xb4e550): position += rotY((0, 180, 60)); the trace's link point and ledge height (header) */
        r->off = PULL_LINK;
        place(pl, r, slot, r->off);
        *step = PH_CLIMB;
        {
            float a = (float)FIELD(uint32_t, pl, H_YAW) * (6.2831853f / 65536.0f), *p = &FIELD(float, pl, H_POS);
            set_pos(pl, r, p[0] + 60.0f * sinf_gu(a), LEDGE_Y, p[2] + 60.0f * cosf_gu(a));
        }
        plMotion(pl, MOT(3), 0.0f, 0.0f);
        se4u_play(pl, SE_CREAK);
        logf("rope: climb: at (%d, %d, %d) after %u units of pulling (4U 6/50, motion %u)", (int)FIELD(float, pl, H_POS),
             (int)FIELD(float, pl, H_POS + 4), (int)FIELD(float, pl, H_POS + 8), (uint32_t)r->t, MOT(3));
        r->t = 0.0f;
        break;
    case PH_PULL_END:                                             /* 4U's clamp + motion 0x265: never reached in the
                                                                     trace (the link to 6/50 comes first); kept as 4U's
                                                                     code has it, should a copy arrive in this step */
        place(pl, r, slot, r->off);
        if (!motEnd((uint8_t *)pl + 1200)) break;
        *step = PH_PULL;
        r->off = PULL_LINK;
        break;
    case PH_CLIMB:
        if (local && !r->exit_sent && r->t >= ROPE_EXIT) r->exit_sent = (uint8_t)exit_to_camp(pl);
        if (!motEnd((uint8_t *)pl + 1200)) break;
        logf("rope: climb end after %u units (%u in all, %u calls), back to neutral (exit %s)", (uint32_t)r->t,
             (uint32_t)r->total, r->calls, r->exit_sent ? "sent" : "not sent");
        *step = 0xff;
        plNeutral(pl, FIELD(uint8_t, pl, H_DRAWN), 4, 0, 0);
        break;
    default:
        plNeutral(pl, FIELD(uint8_t, pl, H_DRAWN), 4, 0, 0);
        break;
    }
    return 1;
}

/* ---- the faint on the sand (header: Faint on the sand; 4U 0xb2172c) ---- */
#define FAINT_KIND    0x100u        /* GU's action kind of 4U's group 8 (0x2c22f0, dispatcher 0x282e9c) */
#define FAINT_DRIFT   10.0f         /* 4U W.z += 10 x speed (0xb21820) */
#define H_DECK_REACT  0x2ef8u       /* u8: reactType of the KowareObj under the hunter (GU 0x2e95f8 = 4U P2+0x7f4) */
#define H_GROUND_KOBJ 0x1063u       /* u8: that KowareObj's id, 0 = none (GU 0x2e95d0 = 4U W+0x473) */
#define H_DECK_YAW    0x2efau       /* u16 (GU 0x2e9610 = 4U P2+0x7f2) */

struct faint {
    void *pl;
    float sunk, wrote_y;            /* 4U h+0xd14 in group 8: 0 .. -250; the y the draw hook wrote */
    uint32_t seen;                  /* s_tick of the last handler call */
    uint16_t act;
    uint8_t in, live, wrote, logs, said;
};
static struct faint s_faint[4];   /* per hunter slot (players +0x1c[k]) */
static uint32_t s_tick;           /* dah_rope_stage calls (one per frame on the Great Desert) */

static struct faint *faint_of(void *pl)
{
    uint32_t mgr = *(uint32_t *)MAIN(G_PLAYERS);
    for (uint32_t k = 0; mgr && k < 4; k++)
        if (FIELD(void *, mgr, 0x1c + 4 * k) == pl) {
            struct faint *f = &s_faint[k];
            if (f->pl != pl) { f->pl = pl; f->sunk = 0.0f; f->in = f->live = f->wrote = f->logs = f->said = 0; }
            return f;
        }
    return 0;
}

/* the drawn y back to the sand, if it is still the value the draw hook wrote (nobody placed the hunter since) */
static void faint_unwrite(void *pl, struct faint *f)
{
    if (f->wrote && FIELD(float, pl, H_POS + 4) == f->wrote_y)
        FIELD(float, pl, H_POS + 4) = FIELD(float, pl, H_PREV + 4) = SAND_Y;      /* 4U W.y: the snapped ground */
    f->wrote = 0;
}

static void faint_end(void *pl, struct faint *f, const char *why)
{
    if (f->sunk < 0.0f && log_ok())
        logf("rope: faint sink end: hunter %x sunk by %d of 4U's 250, drawn %u times (%s)", (uint32_t)(uintptr_t)pl,
             (int)-f->sunk, f->logs, why);
    f->sunk = 0.0f;
    f->in = f->live = f->logs = f->said = 0;
}

/* hook at 0x2c312c (entry; r0 = a hunter): GU's handler of the faint kind 0x100, every frame of a faint, before
 * GU's move. 4U 0xb2172c's body for a hunter on the sand of the Great Desert; always 0 (GU's handler runs). */
int dah_faint_c(uint32_t *regs)
{
    if (!dah_on_desert()) return 0;
    void *pl = (void *)(uintptr_t)regs[0];
    struct faint *f = faint_of(pl);
    if (!f) return 0;
    faint_unwrite(pl, f);                                         /* before GU's move and ground function */
    uint16_t act = FIELD(uint16_t, pl, H_ACT);
    if (f->in && (f->act != act || s_tick - f->seen > 2)) faint_end(pl, f, "a new action: 4U clears the offset");
    f->in = 1;
    f->act = act;
    f->seen = s_tick;
    f->live = 0;
    if (FIELD(uint8_t, pl, H_AREA) != 1) {                        /* the sand bit is only on area 1's floor */
        if (f->sunk < 0.0f) faint_end(pl, f, "not in area 1");
        return 0;
    }
    uint32_t w2 = FIELD(uint32_t, pl, H_FLOOR_W2);
    float y = FIELD(float, pl, H_POS + 4), gy = FIELD(float, pl, H_GROUND);
    if (FIELD(uint8_t, pl, H_AIR) == 2 || y - gy > SNAP_UP) return 0;             /* 4U 0xb2154c / 0xb21580 */
    if (dala_walk_hunter_on && dala_walk_hunter_on(pl)) return 0;                  /* 4U P2+0x9a8 */
    if (!(w2 & SAND_BIT)) {                                       /* 4U 0xb2165c */
        if (!f->said && y <= SAND_Y + SNAP_UP && log_ok()) {
            f->said = 1;
            logf("rope: faint: %s hunter %x at (%d, %d, %d) in the faint kind, floor word 2 %x without the sand bit: "
                 "no sink", isLocal(pl) ? "local" : "other", (uint32_t)(uintptr_t)pl, (int)FIELD(float, pl, H_POS),
                 (int)y, (int)FIELD(float, pl, H_POS + 8), w2);
        }
        return 0;
    }
    f->live = 1;
    if (f->sunk < SINK_MIN) {                                     /* 4U 0xb2173c: below -250 -> -250, nothing else */
        f->sunk = SINK_MIN;
        return 0;
    }
    float dt = pl_dt(pl);
    if (f->sunk == 0.0f && log_ok())
        logf("rope: faint sink: %s hunter %x kind %x action %u on the sand at (%d, %d, %d), floor word 2 %x, HP %d, "
             "step %u/1000 per call (4U 0xb2172c)", isLocal(pl) ? "local" : "other", (uint32_t)(uintptr_t)pl, FAINT_KIND,
             act, (int)FIELD(float, pl, H_POS), (int)y, (int)FIELD(float, pl, H_POS + 8), w2,
             (int)FIELD(int16_t, pl, H_HP), (uint32_t)(dt * 1000.0f));
    f->sunk -= SINK_RATE * dt;                                    /* 4U h+0xd14 -= 2 x speed */
    FIELD(float, pl, H_POS + 8) += FAINT_DRIFT * dt;              /* 4U W.z += 10 x speed */
    return 0;
}

/* hook at 0x2c249c (entry; r0 = a hunter): GU's handler of kind 0x200, every hunter on every machine (#98). After a
 * faint GU's placement 0x2ad6fc starts its action 0, the cart ride (0x2c25a0: 5.0 forward a frame for 180 frames),
 * which carries the hunter from the camp's arrival (z 150, facing the exit) into the exit (z 930, r 300). 4U has the
 * same ride (0xb5ee10) but its placement leaves it out on stages 6, 14 and 21 (0xb6bc28) for the idle change
 * 0xb402f0(h, 0, 0, 0, 2, 1, 0); GU's twin is vt+0x68c. Before the ride's first step, so its camera request
 * (0x2a0698(h, 3)) is not made either. 1 = GU's handler skipped (C) */
int dah_cart_c(uint32_t *regs)
{
    void *pl = (void *)(uintptr_t)regs[0];
    if (!dah_on_desert() || FIELD(uint16_t, pl, H_ACT) != 0) return 0;
    typedef void (*idle_t)(void *, uint32_t, uint32_t, uint32_t, uint32_t, uint32_t, uint32_t);
    ((idle_t)(*(uint32_t **)pl)[0x68c / 4])(pl, 0, 0, 0, 2, 1, 0);
    static uint32_t s_n;
    if (++s_n <= 10)
        logf("rope: %s hunter %x back after a faint at (%d, %d, %d) in area %u: no cart ride (4U stage 6)",
             isLocal(pl) ? "local" : "other", (uint32_t)(uintptr_t)pl, (int)FIELD(float, pl, H_POS),
             (int)FIELD(float, pl, H_POS + 4), (int)FIELD(float, pl, H_POS + 8), FIELD(uint8_t, pl, H_AREA));
    return 1;
}

/* GU 0x27c354's own drawn-offset branch (0x27c3a8..0x27c404, C, read 2026-12-14) with our y: the drawn state is
 * built at y (0x53a850, vt+0x4c, vt+0x268, vt+0x50), then the saved y goes back into +0x44, +0xa4 and +0xe4, as GU's
 * branch does. The logic position stays the sand height (4U: W.y snapped, only h+0xd14 is drawn, C), so GU's camera,
 * its eye sweep, the cam ray and all hit / target code see the sand height (4U's camera reads the logic W, 0xc009ac,
 * C). Returns 1 = GU's body is done (entry hook: return to the caller). */
#define H_DRAW_FLAGS  0x13ccu       /* u8: bit 8 = GU's drawn-only y offset (0x27c360) */
#define drawMatrix    FN(void (*)(void *), 0x53a850)
#define drawOffsetGU  FN(float (*)(void *), 0x2842ac)     /* GU's per-motion drawn offset (0x27c3b0) */
#define VT_DRAW_A     (0x4c / 4)
#define VT_DRAW_B     (0x268 / 4)
#define VT_DRAW_C     (0x50 / 4)
static int draw_at(void *pl, float y)
{
    uint32_t saved = FIELD(uint32_t, pl, H_POS + 4);
    if (FIELD(uint8_t, pl, H_DRAW_FLAGS) & 8) y += drawOffsetGU(pl);   /* GU's own offset on top, as its branch */
    FIELD(float, pl, H_POS + 4) = y;
    drawMatrix(pl);
    VCALL0(pl, VT_DRAW_A);
    VCALL0(pl, VT_DRAW_B);
    VCALL0(pl, VT_DRAW_C);
    FIELD(uint32_t, pl, 0x44) = saved;
    FIELD(uint32_t, pl, 0xa4) = saved;
    FIELD(uint32_t, pl, 0xe4) = saved;
    return 1;
}

/* the faint's part of the draw hook: drawn at sand height + the amount (4U: ground + h+0xd14); 1 when it drew */
static int faint_draw(void *pl)
{
    for (uint32_t k = 0; k < 4; k++) {
        struct faint *f = &s_faint[k];
        if (f->pl != pl) continue;
        if (!f->live || f->sunk >= 0.0f || FIELD(uint8_t, pl, H_AREA) != 1) return 0;
        float y = FIELD(float, pl, H_POS + 4), dy = SAND_Y + f->sunk;
        f->live = 0;                                              /* drawn once per handler call */
        if (f->logs < 250) f->logs++;
        if ((f->logs == 1 || f->logs == 60) && log_ok())
            logf("rope: faint sink drawn: hunter %x drawn y %d, logic y %d stays (ground %d, sunk %d, %s hunter)",
                 (uint32_t)(uintptr_t)pl, (int)dy, (int)y, (int)FIELD(float, pl, H_GROUND), (int)-f->sunk,
                 isLocal(pl) ? "local" : "other");
        return draw_at(pl, dy);
    }
    return 0;
}

/* the stage gimmick manager's frame on the Great Desert (em092_gong.c dah_gong_tick; every machine, with or without
 * the monster): a hunter who left the faint kind gets the amount cleared (4U's clear at the action change) and, if
 * the draw hook's y is still in place, the sand height back before his next move. */
void dah_rope_stage(void)
{
    s_tick++;
    uint32_t mgr = *(uint32_t *)MAIN(G_PLAYERS);
    for (uint32_t k = 0; k < 4; k++) {
        struct faint *f = &s_faint[k];
        if (!f->pl) continue;
        void *pl = mgr ? FIELD(void *, mgr, 0x1c + 4 * k) : 0;
        if (pl != f->pl) { f->pl = 0; f->sunk = 0.0f; f->in = f->live = f->wrote = 0; continue; }   /* the hunter is gone */
        if (FIELD(uint16_t, pl, H_KIND) == FAINT_KIND) continue;
        if (!f->in && !f->wrote) continue;
        faint_unwrite(pl, f);
        faint_end(pl, f, "the faint kind was left");
    }
}

/* hook at 0x27c354 (entry; r0 = a hunter): the hunter's vt+0xc8, called after the ground function and before the
 * drawn matrix is built (header: Sink). The one place that draws an offset: in the rope's sink step and in a faint
 * on the sand the hunter is DRAWN at the sand height + the sunk amount (4U: ground + h+0xd14) through draw_at (GU's
 * own drawn-offset branch); his logic y stays the sand height, so the camera stays up (draw-only sink, 2026-12-14).
 * Every hunter on every machine; no state is made here. 1 = drawn here (GU's body skipped), 0 = GU's function runs. */
int dah_rope_sink_c(uint32_t *regs)
{
    void *pl = (void *)(uintptr_t)regs[0];
    uint16_t kind = FIELD(uint16_t, pl, H_KIND);
    if (kind == FAINT_KIND) return dah_on_desert() ? faint_draw(pl) : 0;
    if (kind != 1 || FIELD(uint16_t, pl, H_ACT) != ROPE_ACT || FIELD(uint8_t, pl, H_STEP) != PH_SINK) return 0;
    if (!dah_on_desert()) return 0;
    for (uint32_t k = 0; k < 4; k++) {
        struct rope *r = &s_rope[k];
        if (r->pl != pl || r->sunk >= 0.0f) continue;
        float y = FIELD(float, pl, H_POS + 4);
        if (r->sink_logs < 250) r->sink_logs++;
        if (r->sink_logs == 1 || r->sink_logs == 60)
            logf("rope: sink drawn: hunter %x drawn y %d, logic y %d stays (ground %d, sunk %d, %s hunter)",
                 (uint32_t)(uintptr_t)pl, (int)(SAND_Y + r->sunk), (int)y, (int)FIELD(float, pl, H_GROUND),
                 (int)-r->sunk, isLocal(pl) ? "local" : "other");
        return draw_at(pl, SAND_Y + r->sunk);
    }
    return 0;
}

/* a local Prowler on the Great Desert: none of the hunter's rope or deck reactions (its own kind-1 switch vt+0x318 =
 * 0x1207e6c has real actions at 386 / 387, the IDs the hunter's rope and crawl use, C). The maintainer (2026-12-17):
 * on the area-1 sand it burrows with GU's own burrow and pops back out on the deck where the rope lands the hunter.
 * GU (C unless marked): a Prowler whose fall ends over ground it cannot stand on (vt+0x624 = 0x11e51bc != 0) gets
 * 1/217 instead of the landing (0x12120e4 = 1/207); 1/217 = 0x12118ac(pl, 0, 0), the dig (motion 8, flags
 * 0x80200000), chains at its end to 1/221 = 0x1211c0c(pl, 2), the pop-out (motion 0x6a; S: it digs again while
 * vt+0x624 still holds, and Emergency Retreat's heal / Parting Gift's item hang on it). The support moves use the
 * same pair (0x12118ac(pl, 0, 1) for moves 23 / 24 / 50). Port: on the sand (the hunter's trigger: grounded, the
 * floor's sand bit, HP > 0, not fainted, <= 3 in 20 s) -> 1/217; when GU chains it to 1/221 the hunter's own exit
 * request to area 0 (exit_to_camp, the rope's end), then 1/221 again on the first grounded frame in area 0: the
 * pop-out on the deck. Started with GU's action message (0x2831e0), so the other players see it. Log: "rope:
 * Prowler ...", its (kind, action) changes in areas 0 / 1 (<= 200 lines). */
#define PRW_DIG       217u          /* 0x12118ac(pl, 0, 0) */
#define PRW_POP       221u          /* 0x1211c0c(pl, 2) */
#define PRW_WAIT      600u          /* frames from the exit request to the pop-out in area 0 */
static void prowler_frame(void *pl)
{
    static uint32_t s_ka = 0xffffffffu, s_n, s_step, s_wait, s_tries, s_win;
    uint32_t ka = (uint32_t)FIELD(uint16_t, pl, H_KIND) << 16 | FIELD(uint16_t, pl, H_ACT);
    uint32_t area = FIELD(uint8_t, pl, H_AREA), w2 = FIELD(uint32_t, pl, H_FLOOR_W2), air = FIELD(uint8_t, pl, H_AIR);
    float y = FIELD(float, pl, H_POS + 4), gy = FIELD(float, pl, H_GROUND);
    if (area <= 1 && ka != s_ka && ++s_n <= 200)
        logf("rope: Prowler %x kind %u action %u in area %u at (%d, %d, %d), ground %d, floor word 2 %x, air %u, "
             "burrow step %u", (uint32_t)(uintptr_t)pl, ka >> 16, ka & 0xffff, area, (int)FIELD(float, pl, H_POS),
             (int)y, (int)FIELD(float, pl, H_POS + 8), (int)gy, w2, air, s_step);
    s_ka = ka;
    if (s_win && ++s_win > 1200) s_win = s_tries = 0;
    if (s_step == 1) {                                            /* digging: wait for GU's chain to the pop-out */
        if (ka == (1u << 16 | PRW_POP) && area == 1 && exit_to_camp(pl)) {
            s_step = 2;
            s_wait = 0;
            logf("rope: Prowler %x dug in (GU 1/217 -> 1/221): exit to area 0 sent", (uint32_t)(uintptr_t)pl);
        } else if (ka != (1u << 16 | PRW_DIG) && ka != (1u << 16 | PRW_POP)) {
            s_step = 0;
            logf("rope: Prowler %x burrow cut by kind %u action %u in area %u: no exit", (uint32_t)(uintptr_t)pl,
                 ka >> 16, ka & 0xffff, area);
        }
        return;
    }
    if (s_step == 2) {                                            /* the area change, then the pop-out on the deck */
        if (++s_wait > PRW_WAIT) {
            s_step = 0;
            logf("rope: Prowler %x not in area 0 after %u frames (area %u): no pop-out", (uint32_t)(uintptr_t)pl,
                 PRW_WAIT, area);
        } else if (area == 0 && air != 2 && y - gy <= SNAP_UP && ka != (1u << 16 | PRW_POP)) {
            s_step = 0;
            logf("rope: Prowler %x in area 0 at (%d, %d, %d) after %u frames (was kind %u action %u): GU 1/221 pop-out",
                 (uint32_t)(uintptr_t)pl, (int)FIELD(float, pl, H_POS), (int)y, (int)FIELD(float, pl, H_POS + 8),
                 s_wait, ka >> 16, ka & 0xffff);
            plAction(pl, 1, PRW_POP, 0);
        }
        return;
    }
    if (area != 1 || !(w2 & SAND_BIT) || air == 2 || y - gy > SNAP_UP) return;
    if ((ka >> 16) == FAINT_KIND || FIELD(int16_t, pl, H_HP) <= 0) return;
    if (ka == (1u << 16 | PRW_DIG) || ka == (1u << 16 | PRW_POP)) return;
    if (s_tries >= 3) return;
    if (!s_tries++) s_win = 1;
    s_step = 1;
    logf("rope: Prowler %x on the sand at (%d, %d, %d), floor word 2 %x, kind %u action %u: GU 1/217 dig",
         (uint32_t)(uintptr_t)pl, (int)FIELD(float, pl, H_POS), (int)y, (int)FIELD(float, pl, H_POS + 8), w2,
         ka >> 16, ka & 0xffff);
    plAction(pl, 1, PRW_DIG, 0);
}

/* per frame on the Great Desert (Dah'ren's slot 119, every machine): the local hunter's trigger (4U 0xb216e8) */
void dah_rope_frame(void)
{
    if (!dah_on_desert()) {
        if (s_cam.on) cam_off("left the Great Desert");
        return;
    }
    void *pl = localHunter(*(uint32_t *)MAIN(G_PLAYERS));
    if (!pl) return;
    if (wystone_is_prowler(pl)) { prowler_frame(pl); return; }
    rope_motions(pl);
    if (s_window && ++s_window > 600) { s_window = 0; s_tries = 0; }
    static uint16_t s_act = 0xffff;
    uint16_t act = FIELD(uint16_t, pl, H_ACT), kind = FIELD(uint16_t, pl, H_KIND);
    if (s_act == ROPE_ACT && act != ROPE_ACT && log_ok())
        logf("rope: action left in phase %u (1 sink, 2 lie, 3 pull, 5 climb): now kind %u action %u at (%d, %d, %d)",
             state(pl)->phase, kind, act, (int)FIELD(float, pl, H_POS), (int)FIELD(float, pl, H_POS + 4),
             (int)FIELD(float, pl, H_POS + 8));
    s_act = act;
    if (s_cam.on) {                                               /* 4U: until the next area's camera reset */
        if (s_cam.pl != pl || FIELD(uint8_t, pl, H_AREA) != 1) cam_off("area change");
        else if (act != ROPE_ACT && ++s_cam.left > CAM_KEEP) cam_off("rope over");
    }
    if (FIELD(uint8_t, pl, H_AREA) != 1) return;
    uint32_t w2 = FIELD(uint32_t, pl, H_FLOOR_W2), air = FIELD(uint8_t, pl, H_AIR);
    float y = FIELD(float, pl, H_POS + 4), gy = FIELD(float, pl, H_GROUND);
    {   /* the floor word under the local hunter in area 1, each change (next test: deck vs sand, <= 40 lines) */
        static uint32_t s_w2 = 0xffffffffu, s_wn;
        if (w2 != s_w2 && ++s_wn <= 40)
            logf("rope: floor word 2 under the hunter %x -> %x at (%d, %d, %d), ground %d, air %u, kind %u action %u",
                 s_w2, w2, (int)FIELD(float, pl, H_POS), (int)y, (int)FIELD(float, pl, H_POS + 8), (int)gy, air, kind,
                 act);
        s_w2 = w2;
    }
    {   /* what GU's own reader 0x2e959c hands the local hunter (the value 4U's switch runs on), each change, <= 40
         * lines; 4U's reactions themselves run in em092_deck.c (2026-12-14) */
        static uint32_t s_rt = 0xffffffffu, s_rn;
        uint32_t rt = FIELD(uint8_t, pl, H_DECK_REACT);
        if (rt != s_rt && ++s_rn <= 40)
            logf("rope: deck react: reactType under the local hunter %x -> %u (ground KowareObj id %u, its yaw %x), "
                 "kind %u action %u; 4U: 5 -> 6/11, 7 -> 6/79, 2 / 6 -> 6/9 (em092_deck.c)", s_rt, rt,
                 FIELD(uint8_t, pl, H_GROUND_KOBJ), FIELD(uint16_t, pl, H_DECK_YAW), kind, act);
        s_rt = rt;
    }
    dah_deck_frame(pl, dah_ship_hold());                          /* 4U 0xb3b124 + 0xb188d0 (em092_deck.c) */
    if (act == ROPE_ACT && kind == 1) return;                     /* 4U: not already in 6/48..52 */
    if (kind == FAINT_KIND) return;                               /* 4U 0xb21664: group 8 sinks (dah_faint_c), no rope */
    if (!(w2 & SAND_BIT)) return;                                 /* 4U 0xb21658: the sand's ground flag */
    if (air == 2 || y - gy > SNAP_UP) return;                     /* 4U: grounded, y - ground <= 30 */
    static uint32_t s_block;
    int hp = FIELD(int16_t, pl, H_HP);
    const char *why = hp <= 0 ? "HP <= 0 (4U: the normal faint)"
                    : (dala_walk_hunter_on && dala_walk_hunter_on(pl)) ? "on the monster (4U P2+0x9a8)"
                    : !ready(pl) ? "the rope motions are not in place"
                    : s_tries >= 3 ? "port guard: 3 starts in 20 s" : 0;
    if (why) {
        if (++s_block % 300 == 1 && log_ok())
            logf("rope: hunter on the sand at (%d, %d, %d) but no rope: %s (HP %d, ground %d, kind %u action %u)",
                 (int)FIELD(float, pl, H_POS), (int)y, (int)FIELD(float, pl, H_POS + 8), why, hp, (int)gy, kind, act);
        return;
    }
    if (!s_tries++) s_window = 1;
    logf("rope: trigger: hunter on the sand at (%d, %d, %d), ground %d, floor word 2 %x, HP %d, kind %u action %u "
         "(4U 0xb216e8 -> 6/48)", (int)FIELD(float, pl, H_POS), (int)y, (int)FIELD(float, pl, H_POS + 8), (int)gy, w2,
         hp, kind, act);
    plAction(pl, 1, ROPE_ACT, 0);
}
