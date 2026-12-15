/* Battlequarters alias: Fortress gimmick logic adjusted to 4U (notes/stage.md section 12, arena-2 agent).
 *
 * Dragonator. 4U m19 (aMap19 setup 0x6594b4) places TWO uStageGimmick type-2 spears (m19d-gekiryusou) at
 * (+-495, 800, 4105) facing -z; the switch (SIS point kind 5) fires them; reuse after 600 s (4U 0x6b0ce0: elapsed >=
 * fps * 10 * 60, r9 = 10 for every quest but 351). GU runs the same spear motion in uShellSt003 (shell 0x194) and
 * spawns 4 of them for stage 26 at 0x502648 (count r11 = 4, positions = st003 FUP vec 3..6, ours = 4U's in vec 3/4).
 * The GU Dragonator controller is the stage-gimmick manager [0x18977a0] (state +0x36c, timer +0x370, flags +0x1a2):
 * 0x503c7c per frame; for stage 26 state 2 waits for the SIEGE PHASE 3 (0x3a5ec4(quest) = byte quest+0x1776, called
 * at 0x503d54) before the start timer (questPlus mGekiryuStartTime * 60) runs -> never in a quest without siege.
 * Ready = 0x503b88 (flags & 2 && state 5), fire = 0x503bb0 (flags |= 4, spear +0x15e5 = 1 on the non-null slots
 * +0x35c..+0x368, so fewer spears are fine: stage 25 has 2, 27 has 1).
 * Hooks (alias only):
 *   stage_spear_count @0x502694 (`add r4, r4, #1; cmp r11, r4` of the spear loop): after spear index 1 the loop ends
 *       (r4 = 3 -> 4 == r11) -> 2 spears, as 4U.
 *   stage_siege_phase @0x3a5ec4 (quest siege-phase getter): answers 3 for the call from the Dragonator state 2
 *       (lr 0x503d58) -> the stage-26 path continues with the questPlus timers (build_gog_quest.py --bq ships a
 *       questPlus with mIsGekiryu 1, start 0, reuse 600 = 4U's 10 min).
 *   stage_dragonator_fire @0x503bb0 (log only).
 *   stage_dragonator_camera (called by stage_cannon.c's 0x503a5c hook when the press was not a floor cannon): the
 *       Dragonator firing camera with 4U's m19 area-3 record instead of GU's Fortress one (see below).
 *
 * Dragonator camera (C, traced 2026-10-19). GU: the switch action (0x2d9504 / 0x120f7f8) calls the fire 0x503bb0, then
 * for the local hunter (0x27bcd0 == 1) tail-calls 0x503a5c(mgr): flags +0x1a2 bit 0x40 (camera on) -> release
 * 0x1b794(cam, 0, 1.0); stage 10 / 25 / 26 / 27 -> record 0 / 1 / 2 / 3 of the 64-B table 0x1897640 (.bss, filled from
 * code literals by the static initializer 0x505538; record 4 = 0x50491c's siege camera) -> 0x1b08c(cam, record, 1,
 * 1.0) with cam = [0x184d750]; result 1 -> bit 0x40 and countdown +0x374 = 240.0 (0x50396c subtracts the frame step
 * [[0x2126764]+0x68], releases at <= 0). 0x1b08c -> 0x162a8 pushes the record on the camera override stack: +0x00 fov,
 * +0x10 eye, +0x20 target, +0x30 up; 0x15460 blends them into uCamera +0x3c fov, +0x40 mCameraPos (property
 * registration 0x898790), +0x60 mTargetPos (0x898804), +0x50 up = WORLD coordinates. Stage 26 = Fortress record 2:
 * fov 50, eye (-1300, 2000, -2000), target (1000, 100, -5500) (Fortress spears at z -5500) = in the alias it looks
 * from mid-arena into Battlequarters' south ledge: terrain only.
 * 4U: the fire 0x6bc9dc, for the local hunter (0xd04fbc), picks the gimmick camera by stage + area (6/1 -> 0, 6/2 -> 1,
 * 10/1 -> 2, 12/1 -> 3, 14|21/1 -> 4, 19/3 -> 5) and calls 0xc01d64(cam, k): table 0xf2d440, 32-B records {eye,
 * target, fov, duration} (vectors written by the static initializer 0xd48f90, fov / duration in .data), duration =
 * 0xc06f00's limit (timer += step until > duration). m19 area 3 = record 5: eye (-2300, 2030, 1730), target (470, 890,
 * 2990) (in front of the +x spear's thrust, tip at z 4105 - 1600), fov 50, duration 300. GU record 1 = 4U record 2
 * value for value (Capcom's port), so the field order (eye, target, fov) is the same in both games.
 * The alias runs 0x503a5c's body here with 4U record 5 (up = GU's own up vector of record 2) and 4U's duration 300;
 * GU's table is not touched (Fortress quests keep record 2). */
#include <stdint.h>
#include "util.h"
#include "game.h"
#include "port.h"                /* port_running_alias: the Great Desert's folder */

enum { R0, R1, R2, R3, R4, R5, R12, LR };

int stage_alias_active(void);   /* stage.c */

#define STAGE_GIMMICK_MGR  0x18977a0u   /* data word -> stage gimmick manager (0x2ed438, 0x503c7c's this) */
#define DRAGONATOR_STATE   0x36cu
#define DRAGONATOR_TIMER   0x370u
#define GIMMICK_FLAGS      0x1a2u
#define SPEAR_SLOTS        0x35cu       /* 4 x uShellSt003* */
#define SPEARS_4U          2u
#define LR_DRAGONATOR_PHASE 0x503d58u  /* return address of `bl 0x3a5ec4` in 0x503c7c (state 2) */

/* The Great Desert (maps/4u/great_desert, folder 33, 4U m06), the second alias of the Fortress (2026-12-10): GU's spawner
 * 0x50249c runs for every alias of stage 26 with the Fortress' flag word 0x3ec (C), so on m33 it would spawn 4 spears,
 * the st006 rail-cannon cart and the st007 gate. 4U m06 has one Dragonator spear in area 1 and one in area 2 (st003 FUP
 * vec 3 / 4 of the map's map_com: 4U's (0, 119, -1593) / (9686, 41, -913), C 0x656a88), no cart and no gate (C: the map's
 * study; its ballistas / cannons come from its own SIS points kinds 3 / 6). Same mechanism as Battlequarters': the
 * spear loop ends after 2 (stage_spear_count below), and the flag word the spawner reads at 0x502610 (`ldrh r1, [r1];
 * tst r1, #4`, r1 = 0x162bd60 + 2 * stage) is read from a copy without bits 0x20 (st006 cart, shell 0x197 at 0x502894)
 * and 0x40 (st007 gate, shell 408 at 0x50294c) (C): stage_gimmick_flags. Dragonator (2026-12-10, not played): the
 * controller's siege-phase check is answered 3 on m33 too (stage_siege_phase_c), so GU's questPlus timers run (start 0,
 * reuse 600 s = 4U's); the firing camera is 4U's record 0 (area 1) / 1 (area 2) of 0xf2d440 (dragonator_camera_gd).
 * Area-2 spear angle (2026-12-10, not played): uShellSt003 takes its (pitch, yaw) from st003_sh00<k>, k = the spawn
 * request's sub-type byte +8 (0x4a3164: shell def +0x1384, list +0x10 [request +8], C), 1 for every Fortress spear
 * ([sp+0x1c] at 0x502670). stage_spear_kind gives the second spear (index 1 = FUP vec 4 = 4U's area-2 Dragonator) on
 * m33 sub-type 2; the map's own map_com (maps/4u/great_desert, built only for the alias) holds st003_sh002 = its sh001 with
 * 4U's area-2 rot and ef002 / snd002 / hit002 = copies of its ef001 / snd001 / hit001, so the only difference is the
 * angle (C for the data, S that the def's other per-sub-type lists are those files). */
#define GD_FOLDER          33   /* maps/4u/great_desert/package.toml folder */
#define GD_GIMMICK_OFF     0x60u   /* flag bits 0x20 st006 cart, 0x40 st007 gate */
static int gd_alias_active(void)
{
    const struct port_stage *s = port_running_alias();
    return s && s->folder == GD_FOLDER;
}

/* 0x502610 inside the spawner 0x50249c: r1 = &the stage's flag word, before `ldrh r1, [r1]` */
int stage_gimmick_flags_c(uint32_t *regs)
{
    static uint16_t s_flags;
    static uint32_t s_n;
    if (!gd_alias_active() || !regs[R1]) return 0;
    uint16_t gu = *(volatile const uint16_t *)regs[R1];
    s_flags = (uint16_t)(gu & ~GD_GIMMICK_OFF);
    regs[R1] = (uint32_t)&s_flags;
    if (++s_n <= 4) logf("gdport: stage gimmicks on m33: flags %x -> %x (no st006 cart, no st007 gate: not in 4U m06)",
                         gu, s_flags);
    return 0;
}

/* 0x502674 inside the spawner 0x50249c: `str r2, [r1, #8]; str r0, [r1, #0xc]`, r1 = the spear's request, r2 = its
 * sub-type (1 on stage 26), r4 = the spear index */
#define GD_SPEAR_AREA2_KIND 2u
int stage_spear_kind_c(uint32_t *regs)
{
    static uint32_t s_n;
    if (!gd_alias_active() || regs[R4] != 1) return 0;
    if (++s_n <= 2) logf("gdport: stage dragonator: area-2 spear sub-type %u -> %u (st003_sh002, 4U area-2 angle)",
                         regs[R2], GD_SPEAR_AREA2_KIND);
    regs[R2] = GD_SPEAR_AREA2_KIND;
    return 0;
}

/* Spear area on m33 (test 2, 2026-12-10: the area-1 spear was not seen). GU's spawner gives every stage-26 spear the
 * area byte 2 (`mov r10, #2` in the stage-26 case 0x5025c4, stored at request +0x14 by 0x502688, C: the Fortress
 * spears stand in its area 2); the spawn 0x48c4f0 runs the shell's init (vt +0x13c = slot 79 0x492a6c) at once, which
 * sets the shell's area +0x1054 from request +0x14 through slot 41 (C). 4U m06 has spear 0 in area 1 and spear 1 in
 * area 2 (0x656a88, C: FUP vec 3 / 4 = area 1 (0, 119, -1593) / area 2 (9686, 41, -913)), so on m33 the spear just made
 * (r0, index r4) gets area r4 + 1 here, after its init. A spear tagged area 2 in area 1 is not drawn (S: GU's
 * per-area draw check, as the cut objects' 0x7507c). */
#define SH_AREA_B 0x1054u
static void gd_spear_area(uint32_t *regs)
{
    static uint32_t s_n;
    uint8_t *sh = (uint8_t *)(uintptr_t)regs[R0];
    if (!sh || regs[R4] >= SPEARS_4U) return;
    uint8_t was = FIELD(uint8_t, sh, SH_AREA_B);
    FIELD(uint8_t, sh, SH_AREA_B) = (uint8_t)(regs[R4] + 1);
    if (++s_n <= 4) logf("gdport: stage dragonator: spear %u area %u -> %u (4U m06)", regs[R4], was, regs[R4] + 1);
}

/* 0x502694 inside the spawner 0x50249c: r0 = the spear just spawned, r4 = its index, r11 = count (4 for stage 26) */
int stage_spear_count_c(uint32_t *regs)
{
    static uint32_t s_n;
    if (gd_alias_active()) gd_spear_area(regs);
    if ((!stage_alias_active() && !gd_alias_active()) || regs[R4] != SPEARS_4U - 1) return 0;
    regs[R4] = 3;                          /* the displaced add makes it 4 = r11: loop done after 2 spears */
    if (++s_n <= 4) logf("gogport: stage dragonator: 2 spears spawned (4U count), Fortress spears 3/4 skipped%s",
                         gd_alias_active() ? " (Great Desert m33)" : "");
    return 0;
}

/* 0x3a5ec4(quest) -> u8 siege phase: 3 for the Dragonator controller's stage-26 check while the alias runs.
 * Great Desert (2026-12-10): the same answer, so GU's controller runs state 2 -> the questPlus timers (start 0, reuse
 * 600 s, quest4u.battlequarters_plus) -> ready. 4U m06 has no siege phase either: its switch 0x6bc9dc tests only its
 * own time flag sQuest+0xdd29 bit 0 against fps * 600 (C, map study 4). Only the controller's call (lr) is answered:
 * GU's FortHp code keeps reading the real phase (1 on stage 26, 0x3acbb8), which is what lowers the ship gauge. */
int stage_siege_phase_c(uint32_t *regs)
{
    static uint32_t s_n;
    if (regs[LR] - MAIN_BASE != LR_DRAGONATOR_PHASE || (!stage_alias_active() && !gd_alias_active())) return 0;
    if (++s_n <= 2) logf("gogport: stage dragonator: siege phase check answered 3 (alias%s, no siege)",
                         gd_alias_active() ? " Great Desert m33" : "");
    regs[R0] = 3;
    return 1;
}

int stage_cannon_fire(uint32_t *regs);   /* stage_cannon.c (arena-4): 1 = the switch press was a floor cannon */

/* 0x503bb0(mgr): Dragonator fired by the switch (log: state, spear slots) */
int stage_dragonator_fire_c(uint32_t *regs)
{
    static uint32_t s_n;
    uint8_t *m = (uint8_t *)(uintptr_t)regs[R0];
    if (stage_cannon_fire(regs)) return 1;  /* 4U floor cannon fired instead (kind-11 records at the cannons) */
    if ((!stage_alias_active() && !gd_alias_active()) || ++s_n > 20) return 0;
    logf("gogport: stage dragonator: fire (state %u, flags %x, spears %x %x %x %x)", FIELD(uint32_t, m, DRAGONATOR_STATE),
         FIELD(uint16_t, m, GIMMICK_FLAGS), FIELD(uint32_t, m, SPEAR_SLOTS), FIELD(uint32_t, m, SPEAR_SLOTS + 4),
         FIELD(uint32_t, m, SPEAR_SLOTS + 8), FIELD(uint32_t, m, SPEAR_SLOTS + 12));
    return 0;
}

#define CAMERA_MGR         0x184d750u   /* data word -> camera manager (0x503a84 / 0x503b48) */
#define GU_CAM_RECORDS     0x1897640u   /* 64-B camera records (static initializer 0x505538) */
#define GU_CAM_FORTRESS    2u           /* stage 26 */
#define CAM_ON             0x40u        /* flags +0x1a2 */
#define CAM_TIMER          0x374u       /* f32 countdown (0x50396c) */
#define CAM4U_DURATION     300.0f       /* 4U table 0xf2d440 record 5 +0x1c (GU uses 240 for every stage) */
typedef int (*cam_push_t)(void *cam, const void *rec, uint32_t mode, float speed);
#define cam_push FN(cam_push_t, 0x1b08c)
typedef void (*cam_pop_t)(void *cam, uint32_t all, float speed);
#define cam_pop FN(cam_pop_t, 0x1b794)

/* GU record layout (0x162a8): fov, pad x3, eye xyz 0, target xyz 0, up xyz 0. Values = 4U 0xf2d440 record 5 (m19 a03) */
static float s_cam4u[16] __attribute__((aligned(16))) = {
    50.0f, 0.0f, 0.0f, 0.0f,
    -2300.0f, 2030.0f, 1730.0f, 0.0f,
    470.0f, 890.0f, 2990.0f, 0.0f,
    0.0f, 1.0f, 0.0f, 0.0f,
};

/* 0x503a5c's camera part with a 4U 0xf2d440 record in GU layout (rec, 16 floats): the previous gimmick camera popped,
 * rec pushed (0x1b08c) with the Dragonator camera's flag and countdown, which GU's 0x50396c releases at <= 0. Up =
 * GU's own up vector of record 2. Also used by stage_demolisher.c (4U record 6). Returns 0x1b08c's result. */
int stage_gimmick_camera(void *mgr, float *rec, float frames)
{
    uint8_t *m = mgr;
    void *cam = *(void **)MAIN(CAMERA_MGR);
    if (!m || !cam) return 0;
    const float *gu = (const float *)MAIN(GU_CAM_RECORDS + 64u * GU_CAM_FORTRESS);
    if (gu[12] != 0.0f || gu[13] != 0.0f || gu[14] != 0.0f)
        for (int i = 12; i < 15; i++) rec[i] = gu[i];   /* GU's up vector ([0x191e890], copied by 0x505538) */
    if (FIELD(uint16_t, m, GIMMICK_FLAGS) & CAM_ON) {      /* 0x503a6c: previous Dragonator camera still on */
        cam_pop(cam, 0, 1.0f);
        FIELD(uint16_t, m, GIMMICK_FLAGS) &= (uint16_t)~CAM_ON;
        FIELD(float, m, CAM_TIMER) = 0.0f;
    }
    int r = cam_push(cam, rec, 1, 1.0f);
    if (r == 1) {
        FIELD(uint16_t, m, GIMMICK_FLAGS) |= CAM_ON;
        FIELD(float, m, CAM_TIMER) = frames;
    }
    return r;
}

/* Great Desert (4U m06): 4U's fire 0x6bc9dc picks record 0 for 6/1 and 1 for 6/2 by the local hunter's area (C, the
 * header). Values of 4U table 0xf2d440 records 0 / 1 (C: its static initializer 0xd49000 run under unicorn on the 4U
 * v1.1 ELF, 2026-12-10; records 5 / 6 of the same run equal the values above / stage_demolisher.c): {eye, target, fov,
 * duration}. GU layout as s_cam4u; up = GU's (stage_gimmick_camera). */
static float s_cam_gd[2][16] __attribute__((aligned(16))) = {
    {78.383f, 0.0f, 0.0f, 0.0f, -1033.7631f, 1430.8853f, -824.6252f, 0.0f, -306.1210f, 920.5060f, -2148.2014f, 0.0f,
     0.0f, 1.0f, 0.0f, 0.0f},
    {65.0f, 0.0f, 0.0f, 0.0f, 6319.4302f, 1631.4237f, -3130.7832f, 0.0f, 8304.7568f, 736.9594f, 754.9172f, 0.0f,
     0.0f, 1.0f, 0.0f, 0.0f},
};
#define CAM_GD_DURATION 300.0f   /* 4U records 0 / 1 +0x1c */
typedef uint32_t (*player_area_t)(void);
#define playerArea FN(player_area_t, 0x4971c)   /* the local hunter's area (module/shell.c) */

static int dragonator_camera_gd(uint8_t *m)
{
    static uint32_t s_n;
    uint32_t a = playerArea();
    if (a != 1 && a != 2) {                     /* no 4U record for another area of stage 6: no camera */
        if (++s_n <= 10) logf("gdport: dragonator camera: area %u has no 4U record, none", a);
        return 1;
    }
    float *rec = s_cam_gd[a - 1];
    int r = stage_gimmick_camera(m, rec, CAM_GD_DURATION);
    if (++s_n <= 10)
        logf("gdport: dragonator camera 4U record %u (area %u): eye (%d, %d, %d) target (%d, %d, %d) fov %d for %d frames"
             " -> push %d", a - 1, a, (int32_t)rec[4], (int32_t)rec[5], (int32_t)rec[6], (int32_t)rec[8], (int32_t)rec[9],
             (int32_t)rec[10], (int32_t)rec[0], (int32_t)CAM_GD_DURATION, r);
    return 1;
}

/* 0x503a5c(mgr) body for the alias: 1 = done (GU's Fortress record not used) */
int stage_dragonator_camera(uint32_t *regs)
{
    static uint32_t s_n;
    uint8_t *m = (uint8_t *)(uintptr_t)regs[R0];
    if (gd_alias_active() && m && *(void **)MAIN(CAMERA_MGR)) return dragonator_camera_gd(m);
    if (!stage_alias_active() || !m || !*(void **)MAIN(CAMERA_MGR)) return 0;
    const float *gu = (const float *)MAIN(GU_CAM_RECORDS + 64u * GU_CAM_FORTRESS);
    int r = stage_gimmick_camera(m, s_cam4u, CAM4U_DURATION);
    if (++s_n <= 10)
        logf("gogport: stage dragonator: camera 4U m19a03 eye (%d, %d, %d) target (%d, %d, %d) fov %d up (%d, %d, %d)/1000"
             " for %d frames -> push %d (GU Fortress record: eye (%d, %d, %d) target (%d, %d, %d))",
             (int32_t)s_cam4u[4], (int32_t)s_cam4u[5], (int32_t)s_cam4u[6], (int32_t)s_cam4u[8], (int32_t)s_cam4u[9],
             (int32_t)s_cam4u[10], (int32_t)s_cam4u[0], (int32_t)(s_cam4u[12] * 1000.0f), (int32_t)(s_cam4u[13] * 1000.0f),
             (int32_t)(s_cam4u[14] * 1000.0f), (int32_t)CAM4U_DURATION, r, (int32_t)gu[4], (int32_t)gu[5], (int32_t)gu[6],
             (int32_t)gu[8], (int32_t)gu[9], (int32_t)gu[10]);
    return 1;
}
