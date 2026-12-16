/* ems049_act6a.c: Delex's (uEms049_00 = 4U uEm062) swimming in the sand, the first half of category 6: the inline
 * cases of the dispatcher 0x870e84 (6/0 0x870f54, 6/6 0x8710a8, 6/7 0x871168, 6/8 0x8711dc, 6/17 0x871348, 6/38
 * 0x871574) and 0x873e70, 0x874148, 0x8745a4, 0x874748, 0x8748d4, 0x8749bc, 0x874c48, 0x8751dc, 0x875310. Literal
 * ports of 4U MH4U v1.1 code read 2026-12-13 (tools/dis4u.py, literal pools as raw words), 4U call order, frames and
 * constants unchanged. C = read in code, S = strong, G = guess. Everything below is C for "what 4U does" unless
 * marked; the mark on a GU counterpart says how sure the 4U -> GU pair is. The second half (0x87575c and later) is
 * not here.
 *
 * The dispatcher 0x870e84 (C): r1 = the action number W+0x1cb, jump table 0x870eac (42 entries), nothing before or
 * after the switch; every own handler is a tail call with r1 = 0 / 1 / .. as listed per handler (0x874748 and
 * 0x874c48 get no r1: they do not read it). Numbers of 42 and up return.
 *
 * Fields (ems049_move.c's header has the evidence of the ones it uses too): W+0x144 step = rec+0x1a1, W+0x146 =
 *   rec+0x1a3 (game.h REC_STEP2, C); W+336 reference position = rec+0x0, so W+340 = rec+0x4 (em092_move.c, C); W+352
 *   velocity = rec+0x10 (W+356 y = rec+0x14, W+360 z = rec+0x18), W+368 acceleration = rec+0x20 (W+372 y =
 *   rec+0x24) (game.h, C); W+384 = rec+0x5c, W+0x1c7 = rec+0x1b9 (game.h vertAccel, C); W+392 aim point = rec+0x30
 *   (ems049_slots.c REC_AIM, C there); W+408 position = rec+0x40 (W+412 y = rec+0x44); W+0x1ac yaw = rec+0x54;
 *   W+468 timer = rec+0x1bc (em092.h, C); W+536 target slot 0 = rec+464 (game.h, S); W+568 = rec+0x1f0 (Monoblos
 *   em007_01.h REC_TGT_DIST "distance to target slot 0", C there; Dah'ren em092_act6.c REC_LEFT, S; 4U's own setter
 *   was not read here: 0x874148 r1 3 / 5 write it after 0x92dc88); W+0x624 ground height = rec+0x5b4 (C); W+0x14c
 *   area = this+0x1054 (S); W+0x1d2 action serial = this+0x73e8 (S); this+20 dt = this+28; this+656 motion frame =
 *   motionFrame(); this+0xca8 |= 2 = GU's move class this+0xb5f8 = 1 (Stygian em057_01.h: 4U bit k -> class k, C
 *   for its sites, S here). The class block D = [this+0x8d88] (DLX_W): D+4 u16 (a yaw / an angle offset kept between
 *   steps), D+0x18 float and D+0x1c u8 (0x876c2c's "target outside the front cone" countdown and its state).
 *
 * GU counterparts (4U in brackets; game.h / ems049.h / ems049_move.c ones not repeated):
 *   setMotionLoop 0xaffac [0x94f440] (game.h), accelVel 0x7a8dc [0x9165cc] (game.h, C), ballistic 0x7d718 [0x9110c8]
 *   (S), timerDown 0x72128 with scale 1.0 [0xb0709c(this, &W+468)] (C: Stygian em057_01_mv_f.c site ef4d2c, Monoblos),
 *   turnStep 0xc0e78 [0x91ab28(this, target, yaw, max)] (game.h, C), turnToTarget 0x76cc4 [0x91db84] (C), seqStart1 /
 *   seqPoll1 0x7a314 / 0x7a338 [0x911c44 / 0x92f720] (game.h, C; the record's blend / start are s32 in 4U, float in
 *   GU), thinkAfter 0x82d8c(self, _, 0) [0x9399c0 = 0x945e60(this, 1), the post-action think list] (C: Stygian
 *   em057_01_mv_f.c site ef4704, Gogmazios em089_act.c; GU skips it while this+0xba44 bit 1 is set), setActionW /
 *   thinkRequest [0x935ac8 / 0x927730] (game.h, C), curMotion 0xb0a00 [0x90f994] (game.h).
 *   Class helpers (ems049_slots.c): dlx_8718a8_follow [0x8718a8], dlx_8719ec_turn [0x8719ec] (its ground probe
 *   0x924040 is a stub there: it returns 0, so the forced 3/0 + think list of 0x874148 / 0x8745a4 / 0x874c48 never
 *   runs yet).
 *   Literal math (C, no GU function): 0x922f28 (vertical step with jerk), 0x2fe210 (unsigned division: C `%`), the
 *   compiler's divisions by a constant (serial % 3 / 9 / 10 / 60 / 100).
 *
 * 0x936894(this, area << 8 | 0, out) in 0x875310 step 2: the species' point 0 of the area = ems049_move.c
 *   dlx_936894 (em062's own point table: (1469, 112.7, -413.7) on the Great Desert's area 1). 4U does not test the
 *   result: within 1300 (x / z) of the point 6/15 and 6/22 sink to the ground height (0x872194 mode 1, 3.0),
 *   elsewhere they rise to 0 (mode 0, 10.0); with "no point" the point is (0, 0, 0), as in 4U.
 *
 * The turn record 0xe0d6fc (0x8748d4, 64 bytes, data words read): turn 6.0..26.0, straight end 0.0, angle word
 * 0x20008000, three times {motion 7, blend 6, start 0, flags 0}.
 * Effects / sounds / shells posted here: none (C: the handlers' call list has no effect, sound or shell call). */
#include "game.h"
#include "util.h"
#include "ems049.h"

/* ---- 4U base fields (header) ---- */
#define POS(self)      ((float *)(REC(self) + REC_POS_X))               /* [W+408] */
#define REF(self)      ((float *)(REC(self) + 0x0))                     /* [W+336] */
#define AIM(self)      ((float *)(REC(self) + 0x30))                    /* [W+392] */
#define VEL(self)      ((float *)(REC(self) + REC_VEL))                 /* [W+352] */
#define ACC(self)      ((float *)(REC(self) + REC_ACCEL))               /* [W+368] */
#define TGT(self)      ((float *)(REC(self) + REC_TARGET))              /* [W+536] */
#define TGT_LEFT(self) FIELD(float, REC(self), 0x1f0)                   /* [W+568] */
#define YAW(self)      FIELD(uint32_t, REC(self), REC_YAW)              /* [W+0x1ac] */
#define ANGLES(self)   ((const void *)&FIELD(uint32_t, REC(self), REC_ANGLES))   /* [W+424] */
#define TIMER(self)    FIELD(float, REC(self), 0x1bc)                   /* [W+468] */
#define GROUND_Y(self) FIELD(float, REC(self), 0x5b4)                   /* [W+0x624] */
#define STEP2(self)    FIELD(uint8_t, REC(self), REC_STEP2)             /* [W+0x146] */
#define VERT_SET(self) FIELD(uint8_t, REC(self), 0x1b9)                 /* [W+0x1c7] */
#define DT(self)       FIELD(float, self, EN_DT)                        /* [this+20] */
#define AREA(self)     FIELD(uint8_t, self, 0x1054)                     /* [W+0x14c] */
#define SERIAL(self)   ((uint32_t)FIELD(uint16_t, self, EN_ACT_SERIAL)) /* [W+0x1d2] u16 */
#define EN_MOVECLASS   0xb5f8                                           /* u8 [this+0xca8: bit k -> k] */
#define DW_ANGLE       0x04                                             /* [D+4] u16 */
#define DW_OUT_T       0x18                                             /* [D+0x18] float */
#define DW_OUT_ST      0x1c                                             /* [D+0x1c] u8 */

/* ---- GU functions (header) ---- */
#define ballistic  FN(void (*)(void *), 0x7d718)                         /* [0x9110c8] */
#define thinkAfter FN(void (*)(void *, uint32_t, uint32_t), 0x82d8c)     /* [0x9399c0] */

/* 0x87122c, the shared end of 6/6, 6/7, 6/8: setTargetMode(4), setActionW(6, 7), thinkRequest(0) */
static void end_6_7(void *self)
{
    setTargetMode(self, 4);
    setActionW(self, 6, 7);                           /* 0x935ac8 */
    thinkRequest(self, 0);                            /* 0x927730 */
}

/* 4U 0x922f28(this) (C): W+384 += W+356 dt + W+372 (dt^2 * 0.5), W+0x1c7 = 1, then W+356 += W+372 dt */
static void h_922f28(void *self)
{
    float dt = DT(self);
    FIELD(float, REC(self), REC_VSPEED) += VEL(self)[1] * dt + ACC(self)[1] * (dt * dt * 0.5f);
    VERT_SET(self) = 1;
    VEL(self)[1] += ACC(self)[1] * DT(self);
}

/* the timer W+468 = (serial & mask) + base (0x874244 and its copies) */
static void timer_rnd(void *self, uint32_t mask, float base)
{
    TIMER(self) = (float)(SERIAL(self) & mask) + base;
}

/* 4U curves, {key, value} pairs, a negative key ends (C, data words read): 0xff0830 (6/0), 0xff0858 (0x873e70 step
 * 3), 0xff0880 (6/6), 0xff0900 (0x874748 step 2, 0x8749bc step 3 r1 = 0), 0xff0920 (0x8749bc step 3 r1 = 1),
 * 0xff0940 (0x874748 step 1); all through 0x922288 (motion frame, times the motion speed) */
static const float k_ff0830[] = {0.0f, 10.0f, 15.0f, 0.0f, 30.0f, -25.0f, 44.0f, 0.0f, -1.0f, 0.0f};
static const float k_ff0858[] = {0.0f, -50.0f, 6.0f, -23.0f, 13.0f, 3.0f, 16.0f, 20.0f, -1.0f, 20.0f};
static const float k_ff0880[] = {0.0f, 10.0f, 10.0f, 25.0f, 13.0f, 20.0f, 14.0f, 10.0f, 44.0f, 0.0f, -1.0f, 0.0f};
static const float k_ff0900[] = {0.0f, -50.0f, 5.0f, -20.0f, 10.0f, 0.0f, -1.0f, 0.0f};
static const float k_ff0920[] = {0.0f, -25.0f, 5.0f, -20.0f, 10.0f, 0.0f, -1.0f, 0.0f};
static const float k_ff0940[] = {0.0f, 90.0f, 5.0f, 50.0f, 12.0f, 20.0f, 19.0f, 0.0f, 26.0f, -20.0f, 35.0f, -50.0f,
                                 38.0f, -60.0f, 46.0f, -60.0f, -1.0f, 0.0f};

/* ================= category 6 inline cases of 0x870e84 (C) ================= */

/* 6/0 (0x870f54): step 0: setTargetMode(4), setMotion(5, blend 4.0), stopMove, velocity z = 2.5.
 * step 1: 0x915d7c(curve 0xff0830 at the motion frame * motion speed); with g = the ground height 0x93e7b4: W+384
 *   above 130.0 (compared as integer bits) -> vertSet(130.0), else W+384 < g -> vertSet(g); rotateVel(angles, 0);
 *   motion end -> 0x911ad0. */
void dlx_6_0(void *self)
{
    if (STEP(self) == 0) {                            /* 0x870fbc */
        dlx_begin(self);
        setTargetMode(self, 4);
        setMotion(self, 5, 4.0f, 0.0f);
        stopMove(self);
        VEL(self)[2] = 2.5f;
    } else if (STEP(self) == 1) {                     /* 0x870f68 */
        vertAccel(self, dlx_curve_motion(self, k_ff0830));
        float g = dlxGroundHeight(self);
        if (dlx_bits_gt(VSPEED(self), 130.0f)) dlxVertSet(self, 130.0f);
        else if (VSPEED(self) < g) dlxVertSet(self, g);
        rotateVel(self, ANGLES(self), 0);             /* 0x871014 */
        if (isMotionEnd(self)) VCALL0(self, SLOT_ACTION_END_7);
    }
}

/* 6/6 (0x8710a8): step 0: setTargetMode(4), setMotion(8, blend 2.0), vertSet(ground height 0x93e7b4).
 * step 1: 0x915d7c(curve 0xff0880 at the motion frame * motion speed), a value above 0 -> vertSet(0.0); motion end ->
 *   vertSet(0.0), then 0x87122c: setTargetMode(4), setActionW(6, 7), thinkRequest(0). */
void dlx_6_6(void *self)
{
    if (STEP(self) == 0) {                            /* 0x871124 */
        dlx_begin(self);
        setTargetMode(self, 4);
        setMotion(self, 8, 2.0f, 0.0f);
        dlxVertSet(self, dlxGroundHeight(self));
    } else if (STEP(self) == 1) {                     /* 0x8710bc */
        vertAccel(self, dlx_curve_motion(self, k_ff0880));
        if (VSPEED(self) > 0.0f) dlxVertSet(self, 0.0f);
        if (!isMotionEnd(self)) return;
        dlxVertSet(self, 0.0f);
        end_6_7(self);
    }
}

/* 6/7 (0x871168): every frame vertSet(0.0). step 0: setTargetMode(4), setMotion(9, blend 2.0); step 1: motion end ->
 * 0x87122c (setTargetMode(4), setActionW(6, 7), thinkRequest(0): it sets itself again and asks for a think). */
void dlx_6_7(void *self)
{
    dlxVertSet(self, 0.0f);
    if (STEP(self) == 0) {                            /* 0x8711ac */
        dlx_begin(self);
        setTargetMode(self, 4);
        setMotion(self, 9, 2.0f, 0.0f);
    } else if (STEP(self) == 1 && isMotionEnd(self)) {
        end_6_7(self);
    }
}

/* 6/8 (0x8711dc): every frame vertSet(0.0). step 0: setTargetMode(4), setMotion(10, blend 4.0); step 1:
 * turnToTarget(182, 0), motion end -> 0x87122c. */
void dlx_6_8(void *self)
{
    dlxVertSet(self, 0.0f);
    if (STEP(self) == 0) {                            /* 0x87125c */
        dlx_begin(self);
        setTargetMode(self, 4);
        setMotion(self, 10, 4.0f, 0.0f);
    } else if (STEP(self) == 1) {                     /* 0x871204 */
        turnToTarget(self, 182, 0);
        if (isMotionEnd(self)) end_6_7(self);
    }
}

/* 6/17 (0x871348): step 0: setTargetMode(4), setMotion(17, 0, 0); step 1: frames 0..18 (motionCheck kind 3)
 * 0x915d7c(17.0) and a value above 0 -> vertSet(0.0); motion end -> 0x911ad0. (12/0 without its first vertSet.) */
void dlx_6_17(void *self)
{
    if (STEP(self) == 0) {                            /* 0x8713c8 */
        dlx_begin(self);
        setTargetMode(self, 4);
        setMotion(self, 17, 0.0f, 0.0f);
    } else if (STEP(self) == 1) {                     /* 0x87135c */
        if (motionCheck(self, 3, 0, 0.0f, 18.0f)) {
            vertAccel(self, 17.0f);
            if (VSPEED(self) > 0.0f) dlxVertSet(self, 0.0f);
        }
        if (isMotionEnd(self)) VCALL0(self, SLOT_ACTION_END_7);
    }
}

/* 6/38 (0x871574): step 0: setTargetMode(4), setMotion(520, blend 6.0); step 1: motion end -> 0x911ad0 */
void dlx_6_38(void *self)
{
    if (STEP(self) == 0) {                            /* 0x8715ac */
        dlx_begin(self);
        setTargetMode(self, 4);
        setMotion(self, 520, 6.0f, 0.0f);
    } else if (STEP(self) == 1 && isMotionEnd(self)) {
        VCALL0(self, SLOT_ACTION_END_7);
    }
}

/* ================= 6/1, 6/28: 0x873e70 (r1 = 0 / 1) (C) =================
 * The jump out of the sand while swimming.
 * step 0: setTargetMode(4), setMotion(6, blend 5.0), vertSet(ground height 0x93e7b4), stopMove; r1 = 0: 0x8718a8 (the
 *   pack swim speed), else velocity z = 10.0; motion speed 0.85; W+0x146 = serial % 3; velocity y = 41.5 / 46.5 /
 *   49.0 for 0 / 1 / 2, acceleration y = -1.5.
 * step 1: 0x922f28, rotateVel(angles, 0); once W+384 >= 0: next step, 0x92e9d4(0.0), position y = ground y W+0x624 +
 *   W+384, vertSet(0.0).
 * step 2: 0x9165cc(angles, 0); a velocity y of -30.0 or below (bits >= 0xc1f00000, unsigned) -> -30.0; once position
 *   y <= reference y W+340 and 0x91adb4(50.0): next step, setTargetMode(4), setMotion(7, 0, 0).
 * step 3: 0x915d7c(curve 0xff0858 at the motion frame * motion speed); motion end -> vertSet(ground height),
 *   0x911ad0; else rotateVel(angles, 0). */
void dlx_h_873e70(void *self, uint32_t r1)
{
    switch (STEP(self)) {
    case 0: {                                         /* 0x873ef8 */
        dlx_begin(self);
        setTargetMode(self, 4);
        setMotion(self, 6, 5.0f, 0.0f);
        dlxVertSet(self, dlxGroundHeight(self));
        stopMove(self);
        if (r1 != 0) VEL(self)[2] = 10.0f;
        else dlx_8718a8_follow(self);                 /* 0x873fbc */
        setMotionSpeed(self, 0.8500000238418579f);
        uint32_t k = (SERIAL(self) % 3u) & 255u;      /* umull 0xaaaaaaab, lsr 1 */
        STEP2(self) = (uint8_t)k;
        VEL(self)[1] = k == 0 ? 41.5f : k == 1 ? 46.5f : 49.0f;
        ACC(self)[1] = -1.5f;
        return;
    }
    case 1:                                           /* 0x873fe8 */
        h_922f28(self);
        rotateVel(self, ANGLES(self), 0);
        if (VSPEED(self) < 0.0f) return;
        STEP(self)++;
        restApply(self, 0.0f);                        /* 0x92e9d4 */
        POS(self)[1] = GROUND_Y(self) + VSPEED(self);
        dlxVertSet(self, 0.0f);
        return;
    case 2: {                                         /* 0x87405c */
        accelVel(self, ANGLES(self), 0);              /* 0x9165cc */
        if (FIELD(uint32_t, VEL(self), 4) >= 0xc1f00000u) VEL(self)[1] = -30.0f;   /* ldr [W+0x164], cmp, vldrhs */
        if (!(POS(self)[1] - REF(self)[1] <= 0.0f)) return;
        if (!dlxTimerReached(self, 50.0f)) return;
        STEP(self)++;
        setTargetMode(self, 4);
        setMotion(self, 7, 0.0f, 0.0f);
        return;
    }
    case 3:                                           /* 0x873eb4 */
        vertAccel(self, dlx_curve_motion(self, k_ff0858));
        if (!isMotionEnd(self)) {
            rotateVel(self, ANGLES(self), 0);         /* 0x8740f4 */
            return;
        }
        dlxVertSet(self, dlxGroundHeight(self));
        VCALL0(self, SLOT_ACTION_END_7);
        return;
    }
}

/* ================= 6/2, 6/14, 6/16, 6/19, 6/24, 6/25, 6/27: 0x874148 (r1 = 0..6) (C) =================
 * Swimming toward something, seven kinds. Every frame this+0xca8 |= 2 (move class 1).
 * step 0: setTargetMode(4), setMotionLoop 0x94f440(1, blend 6.0), stopMove, then by r1 (jump table 0x8741fc):
 *   0: setStopDist(0, 0.0), velocity z = 10.0
 *   1: setStopDist(0, 0.0), timer W+468 = (serial & 31) + 60.0, 0x8718a8
 *   2 (and 7 up): timer = (serial & 31) + 60.0, 0x8718a8
 *   3: setStopDist(0, 0.0), timer = (serial & 31) + 60.0, velocity z = 10.0, W+568 = 1500.0 - W+568
 *   4: setStopDist(0, -300.0), velocity z = 10.0
 *   5: setStopDist(0, 0.0), W+568 = 400.0, velocity z = 10.0
 *   6: timer = (serial & 15) + 30.0, velocity z = 7.5, D+4 = the angle atan(target x - x, target z - z)
 *   then rotateVel(angles, 0).
 * step 1: 0x8719ec true -> 0x9399c0 (the post-action think list) and nothing else. Else by r1 (jump table 0x874380):
 *   0 (and 7 up): 0x872194(0, 10.0); inRange(0, 128) -> 0x911ad0
 *   1: 0x872194(0, 10.0); motion end -> 0x8718a8; turnToTarget(128, 0); squared x / z distance position .. aim point
 *      W+392 <= 490000 (bits) -> 0x911ad0
 *   2: motion end -> 0x8718a8; timerDown(W+468); turnToTarget(256, 0); that distance <= 360000 (bits) or the timer
 *      <= 0 -> 0x911ad0
 *   3: 0x872194(0, 10.0); inRange(0, 0) -> 0x911ad0
 *   4, 5: 0x872194(0, 10.0); inRange(0, 384) -> 0x911ad0
 *   6: 0x872194(1, 10.0); yaw = 0x91ab28(this, D+4, yaw, 384); timerDown(W+468) -> 0x911ad0
 *   not ended: rotateVel(angles, 0). */
void dlx_h_874148(void *self, uint32_t r1)
{
    int end = 0;
    FIELD(uint8_t, self, EN_MOVECLASS) = 1;           /* 4U this+0xca8 |= 2 */
    if (STEP(self) == 0) {                            /* 0x8741bc */
        dlx_begin(self);
        setTargetMode(self, 4);
        setMotionLoop(self, 1, 6.0f, 0.0f);
        stopMove(self);
        switch (r1) {
        case 0:                                       /* 0x874218 */
            setStopDist(self, 0, 0, 0.0f);
            VEL(self)[2] = 10.0f;
            break;
        case 1:                                       /* 0x874234 */
            setStopDist(self, 0, 0, 0.0f);
            timer_rnd(self, 31, 60.0f);
            dlx_8718a8_follow(self);
            break;
        default:                                      /* 0x874244 (2) */
            timer_rnd(self, 31, 60.0f);
            dlx_8718a8_follow(self);
            break;
        case 3:                                       /* 0x874278 */
            setStopDist(self, 0, 0, 0.0f);
            timer_rnd(self, 31, 60.0f);
            VEL(self)[2] = 10.0f;
            TGT_LEFT(self) = 1500.0f - TGT_LEFT(self);
            break;
        case 4:                                       /* 0x8742c8 */
            setStopDist(self, 0, 0, -300.0f);
            VEL(self)[2] = 10.0f;
            break;
        case 5:                                       /* 0x8742e4 */
            setStopDist(self, 0, 0, 0.0f);
            TGT_LEFT(self) = 400.0f;
            VEL(self)[2] = 10.0f;
            break;
        case 6:                                       /* 0x87430c */
            timer_rnd(self, 15, 30.0f);
            VEL(self)[2] = 7.5f;
            DLX_W(uint16_t, self, DW_ANGLE) =
                (uint16_t)dlx_atan_u16(TGT(self)[0] - POS(self)[0], TGT(self)[2] - POS(self)[2]);
            break;
        }
        rotateVel(self, ANGLES(self), 0);             /* 0x874490 */
        return;
    }
    if (STEP(self) != 1) return;
    if (dlx_8719ec_turn(self)) {                      /* 0x87419c */
        thinkAfter(self, 0, 0);                       /* 0x9399c0 */
        return;
    }
    switch (r1) {
    default:                                          /* 0x87439c (0) */
        dlx_872194(self, 0, 10.0f);
        end = inRange(self, 0, 128);
        break;
    case 1:                                           /* 0x8743cc */
        dlx_872194(self, 0, 10.0f);
        if (isMotionEnd(self)) dlx_8718a8_follow(self);
        turnToTarget(self, 128, 0);
        end = !dlx_bits_gt(dlx_dist2_xz(POS(self), AIM(self)), 490000.0f);
        break;
    case 2:                                           /* 0x874428 */
        if (isMotionEnd(self)) dlx_8718a8_follow(self);
        timerDown(self, &TIMER(self), 1.0f);
        turnToTarget(self, 256, 0);
        end = !dlx_bits_gt(dlx_dist2_xz(POS(self), AIM(self)), 360000.0f) || TIMER(self) <= 0.0f;
        break;
    case 3:                                           /* 0x8744d8 */
        dlx_872194(self, 0, 10.0f);
        end = inRange(self, 0, 0);
        break;
    case 4: case 5:                                   /* 0x874508 */
        dlx_872194(self, 0, 10.0f);
        end = inRange(self, 0, 384);
        break;
    case 6:                                           /* 0x874538 */
        dlx_872194(self, 1, 10.0f);
        YAW(self) = turnStep(self, DLX_W(uint16_t, self, DW_ANGLE), YAW(self) & 0xffffu, 384);
        end = timerDown(self, &TIMER(self), 1.0f);
        break;
    }
    if (end) VCALL0(self, SLOT_ACTION_END_7);         /* 0x87458c */
    else rotateVel(self, ANGLES(self), 0);            /* 0x874490 */
}

/* ================= 6/3, 6/10, 6/11: 0x8745a4 (r1 = 0 / 1 / 2) (C) =================
 * step 0: setTargetMode(4), setMotion(3, blend 6.0).
 * step 1: motion end -> next step, setMotion(2, blend 6.0), setStopDist(0, 0.0 / -300.0 / -1200.0 for r1 0 / 1 /
 *   other), stopMove, velocity z = 15.0.
 * step 2: 0x8719ec true -> 0x9399c0; inRange(0, 64) -> 0x911ad0; else 0x872194(0, 10.0), rotateVel(angles, 0). */
void dlx_h_8745a4(void *self, uint32_t r1)
{
    switch (STEP(self)) {
    case 0:                                           /* 0x8745fc */
        dlx_begin(self);
        setTargetMode(self, 4);
        setMotion(self, 3, 6.0f, 0.0f);
        return;
    case 1:                                           /* 0x87462c */
        if (!isMotionEnd(self)) return;
        STEP(self)++;
        setMotion(self, 2, 6.0f, 0.0f);
        setStopDist(self, 0, 0, r1 == 0 ? 0.0f : r1 == 1 ? -300.0f : -1200.0f);
        stopMove(self);                               /* 0x874688 */
        VEL(self)[2] = 15.0f;
        return;
    case 2:                                           /* 0x8745dc */
        if (dlx_8719ec_turn(self)) {
            thinkAfter(self, 0, 0);                   /* 0x9399c0 */
            return;
        }
        if (inRange(self, 0, 64)) {                   /* 0x8746d8 */
            VCALL0(self, SLOT_ACTION_END_7);
            return;
        }
        dlx_872194(self, 0, 10.0f);                   /* 0x874704 */
        rotateVel(self, ANGLES(self), 0);
        return;
    }
}

/* ================= 6/4: 0x874748 (C) =================
 * step 0: vertSet(0.0), 0x92e9d4(0.0), setMotion(516, 0, 0), motion speed 0.7 (no setTargetMode).
 * step 1: position y += curve 0xff0940 (motion frame * motion speed) * dt; once position y <= reference y W+340 and
 *   0x91adb4(50.0): next step, vertSet(position y - ground y W+0x624), setTargetMode(4), setMotion(12, blend 2.0).
 * step 2: 0x915d7c(curve 0xff0900 at the motion frame * motion speed); motion end -> vertSet(ground height 0x93e7b4),
 *   0x911ad0. */
void dlx_h_874748(void *self, uint32_t r1)
{
    (void)r1;
    switch (STEP(self)) {
    case 0:                                           /* 0x8747c8 */
        dlx_begin(self);
        dlxVertSet(self, 0.0f);
        restApply(self, 0.0f);
        setMotion(self, 516, 0.0f, 0.0f);
        setMotionSpeed(self, 0.699999988079071f);
        return;
    case 1:                                           /* 0x874810 */
        POS(self)[1] += dlx_curve_motion(self, k_ff0940) * DT(self);
        if (!(POS(self)[1] - REF(self)[1] <= 0.0f)) return;
        if (!dlxTimerReached(self, 50.0f)) return;
        STEP(self)++;
        dlxVertSet(self, POS(self)[1] - GROUND_Y(self));
        setTargetMode(self, 4);
        setMotion(self, 12, 2.0f, 0.0f);
        return;
    case 2:                                           /* 0x874784 */
        vertAccel(self, dlx_curve_motion(self, k_ff0900));
        if (!isMotionEnd(self)) return;
        dlxVertSet(self, dlxGroundHeight(self));
        VCALL0(self, SLOT_ACTION_END_7);
        return;
    }
}

/* ================= 6/5, 6/18: 0x8748d4 (r1 = 0 / 1) (C) =================
 * The turn in place (engine move sequence, one record). The record 0xe0d6fc with 4U's s32 blend / start as floats
 * (game.h seq_rec). step 0: setTargetMode(4), 0x911c44(this, record, mode r1 != 0, flags 9, [sp] 0), motion speed
 * 0.7. step 1: 0x92f720(this, record) true -> 0x911ad0; then always 0x872194(0, 10.0). */
static const seq_rec k_seq_e0d6fc = {6.0f, 26.0f, 0.0f, 0x20008000,
                                     {{7, 6.0f, 0.0f, 0}, {7, 6.0f, 0.0f, 0}, {7, 6.0f, 0.0f, 0}}};

void dlx_h_8748d4(void *self, uint32_t r1)
{
    if (STEP(self) == 0) {                            /* 0x874938 */
        dlx_begin(self);
        setTargetMode(self, 4);
        seqStart1(self, &k_seq_e0d6fc, r1 != 0 ? 1 : 0, 9, 0);
        setMotionSpeed(self, 0.699999988079071f);
    } else if (STEP(self) == 1) {                     /* 0x874904 */
        if (seqPoll1(self, &k_seq_e0d6fc)) VCALL0(self, SLOT_ACTION_END_7);
        dlx_872194(self, 0, 10.0f);
    }
}

/* ================= 6/9, 6/23: 0x8749bc (r1 = 0 / 1) (C) =================
 * The jump back / up from the surface.
 * step 0: setTargetMode(4), setMotion(11, blend 2.0), motion speed 0.8, vertSet(0.0).
 * step 1: from motion frame 21.0 (this+656, compared as integer bits): next step, vertSet(0.0), 0x92e9d4(0.0),
 *   stopMove; r1 = 1: velocity y = 31.25, acceleration y = -1.25; else velocity y = 52.0, z = -12.5, acceleration
 *   y = -2.0.
 * step 2: r1 = 1: flight 0x9110c8; else 0x9165cc(angles, 0); once position y <= reference y W+340 and
 *   0x91adb4(50.0): next step, setTargetMode(4), setMotion(12, 0, 0).
 * step 3: r1 = 1: 0x915d7c(curve 0xff0920 at the motion frame * motion speed); else 0x915d7c(curve 0xff0900 ..),
 *   0x9165cc(angles, 0), a velocity z above 0 -> 0; motion end -> vertSet(ground height 0x93e7b4), 0x911ad0. */
void dlx_h_8749bc(void *self, uint32_t r1)
{
    switch (STEP(self)) {
    case 0:                                           /* 0x874a4c */
        dlx_begin(self);
        setTargetMode(self, 4);
        setMotion(self, 11, 2.0f, 0.0f);
        setMotionSpeed(self, 0.800000011920929f);
        dlxVertSet(self, 0.0f);
        return;
    case 1:                                           /* 0x874a94 */
        if (dlx_bits_gt(21.0f, motionFrame(self))) return;   /* vmov r0, [this+656]; cmp r0, 21.0's bits; blt */
        STEP(self)++;
        dlxVertSet(self, 0.0f);
        restApply(self, 0.0f);
        stopMove(self);
        if (r1 == 1) {                                /* 0x874b14 */
            VEL(self)[1] = 31.25f;
            ACC(self)[1] = -1.25f;
        } else {
            VEL(self)[1] = 52.0f;
            VEL(self)[2] = -12.5f;
            ACC(self)[1] = -2.0f;
        }
        return;
    case 2:                                           /* 0x874b30 */
        if (r1 == 1) ballistic(self);
        else accelVel(self, ANGLES(self), 0);
        if (!(POS(self)[1] - REF(self)[1] <= 0.0f)) return;
        if (!dlxTimerReached(self, 50.0f)) return;
        STEP(self)++;
        setTargetMode(self, 4);
        setMotion(self, 12, 0.0f, 0.0f);
        return;
    case 3:                                           /* 0x874a00 */
        if (r1 == 1) {                                /* 0x874bc8 */
            vertAccel(self, dlx_curve_motion(self, k_ff0920));
        } else {
            vertAccel(self, dlx_curve_motion(self, k_ff0900));
            accelVel(self, ANGLES(self), 0);
            if (!(VEL(self)[2] <= 0.0f)) VEL(self)[2] = 0.0f;
        }
        if (!isMotionEnd(self)) return;               /* 0x874be0 */
        dlxVertSet(self, dlxGroundHeight(self));
        VCALL0(self, SLOT_ACTION_END_7);
        return;
    }
}

/* ================= 6/12: 0x874c48 (C) =================
 * Circling the target. Every exit but the two think-list ones ends with 0x872194(0, 10.0) (0x8751c0).
 * step 0: setTargetMode(4); motion 3 already plays -> step 2 and setMotionLoop(2, blend 6.0); else setMotion(3,
 *   blend 6.0).
 * step 1: motion end -> step 2's code at once.
 * step 2: step 3, setMotionLoop(2, blend 6.0), setStopDist(0, 0.0), stopMove, velocity z = 17.5, timer W+468 =
 *   120.0; by the squared distance d2 (x, y, z) to the target slot, compared as integer bits:
 *     d2 >= 1440000: D+4 = 0x3333 when the serial is odd, else 0x36c1
 *     d2 <= 1000000: D+4 = 0x4ccd when the serial is odd, else 0x493f
 *     between: k = serial % 9: D+4 = 0x4222 / 0x4000 / 0x3dde for k / 3 = 0 / 1 / 2, velocity z = 17.5 / 16.5 /
 *       15.0 for k % 3 = 0 / 1 / 2 (jump table 0x874e70, nine cases)
 *   then rotateVel(angles, 0).
 * step 3: 0x8719ec true -> 0x9399c0, out. While D+0x18 > 0: serial % 100 >= 25 and D+0x1c != 1 -> D+0x1c = 2,
 *   0x9399c0, out; else D+0x1c = 1 and inRange((u16)-D+4, 455). While D+0x18 <= 0: inRange(D+4, 137). inRange true
 *   -> setStopDist(0, 0.0). Then rotateVel(angles, 0); timerDown(W+468) -> step 4, timer = 120.0, setStopDist(0,
 *   0.0).
 * step 4: the same with inRange(49152, 455) / inRange(16384, 182); timerDown(W+468) -> 0x911ad0. */
static const uint16_t k_874e70_angle[3] = {0x4222, 0x4000, 0x3dde};   /* r3, r0 = 16384, r2 = 0x8000 - r3 */
static const float k_874e70_speed[3] = {17.5f, 16.5f, 15.0f};         /* s3, s0, s1 */

/* 0x874fb8 / 0x8750e4: 0 = go on, 1 = the think list was called (the caller returns) */
static int h_874c48_circle(void *self, uint32_t ang_out, uint32_t ang_in, uint32_t rate_in)
{
    int r;
    if (DLX_W(float, self, DW_OUT_T) > 0.0f) {
        if (SERIAL(self) % 100u >= 25u && DLX_W(uint8_t, self, DW_OUT_ST) != 1) {
            DLX_W(uint8_t, self, DW_OUT_ST) = 2;      /* 0x87512c */
            thinkAfter(self, 0, 0);                   /* 0x9399c0 */
            return 1;
        }
        DLX_W(uint8_t, self, DW_OUT_ST) = 1;          /* 0x875000 / 0x875140 */
        r = inRange(self, ang_out, 455);
    } else {
        r = inRange(self, ang_in, rate_in);           /* 0x875030 / 0x875164 */
    }
    if (r) setStopDist(self, 0, 0, 0.0f);             /* 0x87504c / 0x875180 */
    rotateVel(self, ANGLES(self), 0);
    return 0;
}

void dlx_h_874c48(void *self, uint32_t r1)
{
    (void)r1;
    switch (STEP(self)) {
    case 0:                                           /* 0x874ca8 */
        dlx_begin(self);
        setTargetMode(self, 4);
        if (curMotion(self) == 3) {                   /* 0x874cf0 */
            STEP(self) = 2;
            setMotionLoop(self, 2, 6.0f, 0.0f);
        } else {
            setMotion(self, 3, 6.0f, 0.0f);
        }
        break;
    case 1:                                           /* 0x874d18 */
        if (!isMotionEnd(self)) break;
        STEP(self)++;
        /* fall through: 0x874d3c */
    case 2: {
        STEP(self)++;
        setMotionLoop(self, 2, 6.0f, 0.0f);
        setStopDist(self, 0, 0, 0.0f);
        stopMove(self);
        VEL(self)[2] = 17.5f;
        TIMER(self) = 120.0f;
        float dx = TGT(self)[0] - POS(self)[0], dy = TGT(self)[1] - POS(self)[1], dz = TGT(self)[2] - POS(self)[2];
        float d2 = dx * dx + dy * dy + dz * dz;
        uint32_t serial = SERIAL(self);
        if (!dlx_bits_gt(1440000.0f, d2)) {           /* cmp d2, 1440000; blt */
            DLX_W(uint16_t, self, DW_ANGLE) = (serial & 1) ? 0x3333 : 0x36c1;
        } else if (!dlx_bits_gt(d2, 1000000.0f)) {    /* cmp 1000000, d2; blt */
            DLX_W(uint16_t, self, DW_ANGLE) = (serial & 1) ? 0x4ccd : 0x493f;
        } else {                                      /* 0x874e2c */
            uint32_t k = (serial % 9u) & 0xffffu;
            DLX_W(uint16_t, self, DW_ANGLE) = k_874e70_angle[k / 3];
            VEL(self)[2] = k_874e70_speed[k % 3];
        }
        rotateVel(self, ANGLES(self), 0);             /* 0x874f84 */
        break;
    }
    case 3:                                           /* 0x874fa4 */
        if (dlx_8719ec_turn(self)) {
            thinkAfter(self, 0, 0);                   /* 0x8750d4 */
            return;
        }
        if (h_874c48_circle(self, (uint32_t)(0u - DLX_W(uint16_t, self, DW_ANGLE)) & 0xffffu,
                            DLX_W(uint16_t, self, DW_ANGLE), 137)) return;
        if (!timerDown(self, &TIMER(self), 1.0f)) break;
        STEP(self)++;
        TIMER(self) = 120.0f;
        setStopDist(self, 0, 0, 0.0f);
        break;
    case 4:                                           /* 0x8750c0 */
        if (dlx_8719ec_turn(self)) {
            thinkAfter(self, 0, 0);
            return;
        }
        if (h_874c48_circle(self, 49152, 16384, 182)) return;
        if (timerDown(self, &TIMER(self), 1.0f)) VCALL0(self, SLOT_ACTION_END_7);
        break;
    }
    dlx_872194(self, 0, 10.0f);                       /* 0x8751c0 */
}

/* ================= 6/13, 6/32: 0x8751dc (r1 = 0 / 1) (C) =================
 * Waiting: r1 = 0 on the surface for one motion, r1 = 1 under the sand for a time (6/32 is the spawn action, slot 39).
 * step 0: setTargetMode(4), setMotion(1, blend 6.0); r1 = 0: vertSet(0.0); else vertSet(ground height 0x93e7b4) and
 *   timer W+468 = (serial & 31) + 60.0.
 * step 1: r1 = 0: 0x872194(0, 10.0), motion end -> 0x911ad0; else 0x872194(1, 10.0), timerDown(W+468) -> 0x911ad0. */
void dlx_h_8751dc(void *self, uint32_t r1)
{
    if (STEP(self) == 0) {                            /* 0x875244 */
        dlx_begin(self);
        setTargetMode(self, 4);
        setMotion(self, 1, 6.0f, 0.0f);
        if (r1 == 0) {
            dlxVertSet(self, 0.0f);                   /* 0x8752bc */
        } else {
            dlxVertSet(self, dlxGroundHeight(self));
            timer_rnd(self, 31, 60.0f);
        }
    } else if (STEP(self) == 1) {                     /* 0x875204 */
        if (r1 == 0) {                                /* 0x8752d0 */
            dlx_872194(self, 0, 10.0f);
            if (isMotionEnd(self)) VCALL0(self, SLOT_ACTION_END_7);
        } else {
            dlx_872194(self, 1, 10.0f);
            if (timerDown(self, &TIMER(self), 1.0f)) VCALL0(self, SLOT_ACTION_END_7);
        }
    }
}

/* ================= 6/15, 6/22: 0x875310 (r1 = 0 / 1) (C) =================
 * Every frame this+0xca8 |= 2 (move class 1).
 * r1 = 1 (6/22, the spawn action for flag 3):
 *   step 0: setTargetMode(4), stopMove, setMotionLoop(1, blend 6.0), velocity z = 10.0, vertSet(ground height
 *     0x93e7b4), yaw += (u16)(int)(0.5 + (serial % 60 - 30) * 65536 / 360) (-30 .. +29 degrees), rotateVel(angles, 0).
 *   step 1: motion end -> 0x911ad0, else rotateVel(angles, 0); then 0x872194(0, 8.0).
 * r1 = 0 (6/15):
 *   step 0: setTargetMode(4), stopMove; motion 3 already plays -> step 2, setMotionLoop(2, blend 6.0), velocity z =
 *     serial % 10 + 15.0 - 5.0, timer W+468 = (serial & 31) + 60.0; else setMotion(3, blend 6.0); then
 *     setStopDist(0, 0.0), rotateVel(angles, 0).
 *   step 1: motion end -> step 2, velocity z and timer as above, setMotion(2, blend 6.0).
 *   step 2: inRange(0, 128) -> 0x911ad0; else timerDown(W+468) -> new velocity z and timer as above, and
 *     rotateVel(angles, 0). Then in both cases: the area's point 0 (0x936894(this, area << 8, out), STUB): squared
 *     x / z distance to it below 1690000 (bits) -> 0x872194(1, 3.0), else 0x872194(0, 10.0). */
static void h_875310_speed(void *self)
{
    VEL(self)[2] = (float)(int32_t)(SERIAL(self) % 10u) + 15.0f - 5.0f;
    timer_rnd(self, 31, 60.0f);
}

void dlx_h_875310(void *self, uint32_t r1)
{
    float out[4] = {0.0f, 0.0f, 0.0f, 0.0f};          /* [sp], [sp+12] = 0.0 */
    FIELD(uint8_t, self, EN_MOVECLASS) = 1;           /* 4U this+0xca8 |= 2 */
    switch (STEP(self)) {
    case 0:                                           /* 0x8753ac */
        dlx_begin(self);
        setTargetMode(self, 4);
        stopMove(self);
        if (r1 == 1) {                                /* 0x8754a0 */
            setMotionLoop(self, 1, 6.0f, 0.0f);
            VEL(self)[2] = 10.0f;
            dlxVertSet(self, dlxGroundHeight(self));
            int32_t k = (int32_t)(SERIAL(self) % 60u) - 30;
            float a = 0.5f + (float)k * 65536.0f * 0.0027777778450399637f;
            YAW(self) = YAW(self) + ((uint32_t)(int32_t)a & 0xffffu);   /* uxtah */
            rotateVel(self, ANGLES(self), 0);
            return;
        }
        if (curMotion(self) == 3) {                   /* 0x87542c */
            STEP(self) = 2;
            setMotionLoop(self, 2, 6.0f, 0.0f);
            h_875310_speed(self);
        } else {
            setMotion(self, 3, 6.0f, 0.0f);
        }
        setStopDist(self, 0, 0, 0.0f);                /* 0x8753fc */
        rotateVel(self, ANGLES(self), 0);
        return;
    case 1:                                           /* 0x875540 */
        if (r1 == 1) {                                /* 0x8755d4 */
            if (isMotionEnd(self)) VCALL0(self, SLOT_ACTION_END_7);
            else rotateVel(self, ANGLES(self), 0);    /* 0x87562c */
            dlx_872194(self, 0, 8.0f);                /* 0x875640 */
            return;
        }
        if (!isMotionEnd(self)) return;
        STEP(self)++;
        h_875310_speed(self);                         /* 0x2fe210(serial, 10): the remainder */
        setMotion(self, 2, 6.0f, 0.0f);
        return;
    case 2:                                           /* 0x875388 */
        if (inRange(self, 0, 128)) {
            VCALL0(self, SLOT_ACTION_END_7);
        } else {                                      /* 0x87565c */
            if (timerDown(self, &TIMER(self), 1.0f)) h_875310_speed(self);
            rotateVel(self, ANGLES(self), 0);         /* 0x8756cc */
        }
        dlx_936894(self, (uint32_t)AREA(self) << 8, out);   /* 0x8756e0 */
        if (dlx_bits_gt(1690000.0f, dlx_dist2_xz(POS(self), out))) dlx_872194(self, 1, 3.0f);
        else dlx_872194(self, 0, 10.0f);              /* 0x875734 */
        return;
    }
}
