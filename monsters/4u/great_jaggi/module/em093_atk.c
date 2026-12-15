/* em093_atk.c: Great Jaggi's attacks (category 7), literal ports of 4U MH4U v1.1 uEm015 code, 4U call order, frames
 * and constants unchanged (C for every line: dump/4u/mh4u.asm with its literal pools and jump tables, read 2026-12-15;
 * C = read, S = strong, G = guess).
 *
 * 4U cat 7 0x71aedc (jump table 0x71aef4, 21 entries, C):
 *   0 -> 0x719284(0)   1 -> 0x7195a0      2 -> 0x7196ec(0)   3 -> 0x719990(0)   4 -> 0x719bac(0)
 *   5 -> 0x719990(1)   6 -> inline        7 -> 0x719284(1)   8 -> 0x7196ec(1)   11 -> 0x719990(2)
 *   12 -> 0x719bac(1)  20 -> 0x719d54     9, 10, 13..19, 21 and up: 4U returns (em093_act.c ends them, GU rule)
 * Attack slots / records: attackEx(slot, record, param) and setAttack(slot, record) exactly as 4U passes them.
 * GU counterparts (all C, from other ports' checked tables): spinWindow 0x9175a8 = GU 0x76e8c, ballistic 0x9110c8 =
 * GU 0x7d718, sizeFactor 0x923fc8 = GU 0xbecf0, rot_y 0xaad5b0 = sinf / cosf of the u16 angle (gj_rot_y), timerDown
 * 0xb0709c = GU 0x72128, atFrame 0x941dbc = GU 0xb0a30, 4U W+0xd38 = GU rec+0xb08 (Stygian em057_01_mv_d.c: both
 * set to 1 by the attackEx flag-8 path, 0x933444 / 0x7df30). */
#include "game.h"
#include "util.h"
#include "em093.h"

#define spinWindow   FN(void (*)(void *, uint32_t, float, float), 0x76e8c)   /* [0x9175a8] */
#define ballistic    FN(void (*)(void *), 0x7d718)                          /* [0x9110c8] */
#define sizeFactor   FN(float (*)(void *), 0xbecf0)                          /* [0x923fc8] */
#define atFrame      FN(int (*)(void *, float), 0xb0a30)                     /* [0x941dbc] */
#define REC_B08      0xb08    /* u8 [4U W+0xd38]: the slot-0 hit group kept (attackEx flag 8) */

static int32_t fi(float f) { union { float f; int32_t i; } x = {f}; return x.i; }
static uint32_t fu(float f) { union { float f; uint32_t u; } x = {f}; return x.u; }

/* 4U's turn step value: (u16)(s32)(0.5 + MOT_SPEED * k * o * 65536 * (1 / 360)) in 4U's operation order */
static uint32_t turn_deg(void *self, float k, float o)
{
    float s = FIELD(float, self, MOT_SPEED) * k;
    s = s * o;
    s = s * 65536.0f;
    return (uint16_t)(int32_t)(0.5f + s * 0.00277778f);
}

/* the seq record 0xfd6130 (C: turn 0..34, angle 0x4000, all three entries motion 0x205 blend 4) */
static const seq_rec k_seq_fd6130 = {0.0f, 34.0f, 0.0f, 0x4000,
                                     {{0x205, 4.0f, 0.0f, 0}, {0x205, 4.0f, 0.0f, 0}, {0x205, 4.0f, 0.0f, 0}}};

/* 7.0 (r1 0) / 7.7 (r1 1): 0x719284, the bite with a turn. Step 0: setTargetMode(0); r1 0 motion 0x205 (blend 4),
 * r1 1 the seq 0xfd6130 (mode 0, flags 1, offset 0); both attackEx(0, 5, 8) and attackEx(1, 6, 16).
 * Step 1, r1 0: window kind 9 0..46 -> turn by MOT_SPEED x 1.30435 degrees; motion end -> end.
 * Step 1, r1 1: window 3 0..32 (fraction o) -> y0 = yaw, seq poll, from frame 32 (kind 1) yaw = y0 + (s16)(yaw - y0)
 * x o; window 3 34..46 -> turn MOT_SPEED x 0.9 x o, else window 3 70..90 -> turn MOT_SPEED x 0.5 x o; frame 200
 * (kind 1) -> end. */
static void gj_h_719284(void *self, uint32_t r1)
{
    if (STEP(self) == 0) {
        gj_begin(self);
        setTargetMode(self, 0);
        if (r1 == 0) setMotion(self, 0x205, 4.0f, 0.0f);
        else if (r1 == 1) seqStart1(self, &k_seq_fd6130, 0, 1, 0);
        attackEx(self, 0, 5, 8);
        attackEx(self, 1, 6, 16);
        return;
    }
    if (STEP(self) != 1) return;
    if (r1 == 0) {
        if (motionCheck(self, 9, 0, 0.0f, 46.0f)) turnToTarget(self, turn_deg(self, 1.30435f, 1.0f), 0);
        if (isMotionEnd(self)) gj_end(self);
        return;
    }
    if (r1 != 1) return;
    float o = 0.0f;
    if (motionCheck(self, 3, &o, 0.0f, 32.0f)) {
        uint32_t y0 = YAW(self);
        seqPoll1(self, &k_seq_fd6130);
        if (motionCheck(self, 1, 0, 32.0f, 0.0f)) {
            float v = (float)y0 + (float)(int16_t)(YAW(self) - y0) * o;
            YAW(self) = (uint32_t)v;
        }
    }
    if (motionCheck(self, 3, &o, 34.0f, 46.0f)) turnToTarget(self, turn_deg(self, 0.9f, o), 0);
    else if (motionCheck(self, 3, &o, 70.0f, 90.0f)) turnToTarget(self, turn_deg(self, 0.5f, o), 0);
    if (motionCheck(self, 1, 0, 200.0f, 0.0f)) gj_end(self);
}

/* 7.1: 0x7195a0, the spinning tail lunge. Step 0: setTargetMode(0), motion 0x204 (blend 4), setAttack(0, 1),
 * stopMove, velocity z = MOT_SPEED x 8 x sizeFactor, acceleration z = 0, both turned by the yaw. Step 1: window 3
 * 26..68 -> ballistic move; spinWindow(-0x8000, 10, 60); motion end -> end. */
static void gj_h_7195a0(void *self)
{
    if (STEP(self) == 0) {
        gj_begin(self);
        setTargetMode(self, 0);
        setMotion(self, 0x204, 4.0f, 0.0f);
        setAttack(self, 0, 1);
        stopMove(self);
        float v = FIELD(float, self, MOT_SPEED) * 8.0f;
        VEL(self)[2] = v * sizeFactor(self);
        ACC(self)[2] = 0.0f;
        gj_rot_y(VEL(self), YAW(self));
        gj_rot_y(ACC(self), YAW(self));
        return;
    }
    if (STEP(self) != 1) return;
    if (motionCheck(self, 3, 0, 26.0f, 68.0f)) ballistic(self);
    spinWindow(self, 0xffff8000u, 10.0f, 60.0f);
    if (isMotionEnd(self)) gj_end(self);
}

/* 7.2 (r1 0) / 7.8 (r1 1): 0x7196ec, the hip check to one side. Step 0: setTargetMode(0); r1 0: motion 0x203,
 * setAttack(0, 2); r1 1: motion 0x206, setAttack(0, 7) (blend 4); TIMER = (float)(s16)(angle to target slot 0 - yaw),
 * then clamped (4U compares the float bits): r1 0: a negative value -> 21845, else at least 12743, at most 21845;
 * r1 1: a positive value -> -21845, else |value| at least 12743, at most 21845 (negative). Step 1:
 * spinWindow(r1 ? -0xe39 : 0xe39, 0, 28), spinWindow((s32)TIMER, 42, 58); motion end -> end. */
static void gj_h_7196ec(void *self, uint32_t r1)
{
    if (STEP(self) == 0) {
        gj_begin(self);
        setTargetMode(self, 0);
        if (r1) { setMotion(self, 0x206, 4.0f, 0.0f); setAttack(self, 0, 7); }
        else { setMotion(self, 0x203, 4.0f, 0.0f); setAttack(self, 0, 2); }
        uint32_t a = gj_atan(TARGET(self)[0] - POS(self)[0], TARGET(self)[2] - POS(self)[2]);
        float t = (float)(int16_t)(a - YAW(self));
        TIMER(self) = t;
        if (r1 == 0) {
            if (!(t >= 0.0f) && !(t != t)) t = 21845.0f;            /* bhs not taken: t < 0 */
            else if (fi(t) < fi(12743.0f)) t = 12743.0f;
            else if (fi(t) > fi(21845.0f)) t = 21845.0f;
        } else {
            if (t > 0.0f) t = -21845.0f;
            else if (fu(t) < fu(-12743.0f)) t = -12743.0f;
            else if (fu(t) >= fu(-21845.0f)) t = -21845.0f;
        }
        TIMER(self) = t;
        return;
    }
    if (STEP(self) != 1) return;
    spinWindow(self, r1 ? 0xfffff1c7u : 0xe39u, 0.0f, 28.0f);
    spinWindow(self, (uint32_t)(int32_t)TIMER(self), 42.0f, 58.0f);
    if (isMotionEnd(self)) gj_end(self);
}

/* 7.3 (r1 0) / 7.5 (r1 1) / 7.11 (r1 2): 0x719990, the bite (motion 0x201, attackEx(0, 3, 8)). r1 0: motion end ->
 * end. r1 1 / 2: from frame 68 (kind 1) step 2, setTargetMode(0), motion 0x207 (blend 4); r1 2 also turns (window 3
 * 0..30, MOT_SPEED x 3 degrees). Step 2: frame 0 (kind 1) -> setMotionSpeed(1.0), chain to 7.12 (r1 2) or 7.4. */
static void gj_h_719990(void *self, uint32_t r1)
{
    switch (STEP(self)) {
    case 0:
        gj_begin(self);
        setTargetMode(self, 0);
        setMotion(self, 0x201, 4.0f, 0.0f);
        attackEx(self, 0, 3, 8);
        return;
    case 1:
        if (r1 == 0) { if (isMotionEnd(self)) gj_end(self); return; }
        if (r1 == 2 && motionCheck(self, 3, 0, 0.0f, 30.0f)) turnToTarget(self, turn_deg(self, 3.0f, 1.0f), 0);
        if (r1 != 1 && r1 != 2) return;
        if (!motionCheck(self, 1, 0, 68.0f, 0.0f)) return;
        STEP(self)++;
        setTargetMode(self, 0);
        setMotion(self, 0x207, 4.0f, 0.0f);
        return;
    case 2:
        if (!motionCheck(self, 1, 0, 0.0f, 0.0f)) return;
        setMotionSpeed(self, 1.0f);
        gj_chain(self, 7, r1 == 2 ? 12 : 4);
        return;
    }
}

/* 7.4 (r1 0) / 7.12 (r1 1): 0x719bac, the follow-up bite (motion 0x202, blend 6): 4U W+0xd38 == 1 (the hit group the
 * bite before kept) -> attackEx(0, 4, 16), else setAttack(0, 4). Step 1: window 3 0..22 -> turn MOT_SPEED x 4.09091
 * (r1 1) / 1.36364 (r1 0) degrees; motion end -> end. */
static void gj_h_719bac(void *self, uint32_t r1)
{
    if (STEP(self) == 0) {
        gj_begin(self);
        setTargetMode(self, 0);
        setMotion(self, 0x202, 6.0f, 0.0f);
        if (REC(self)[REC_B08] == 1) attackEx(self, 0, 4, 16);
        else setAttack(self, 0, 4);
        return;
    }
    if (STEP(self) != 1) return;
    if (motionCheck(self, 3, 0, 0.0f, 22.0f))
        turnToTarget(self, turn_deg(self, r1 ? 4.09091f : 1.36364f, 1.0f), 0);
    if (isMotionEnd(self)) gj_end(self);
}

/* 7.20: 0x719d54, the leap onto a wall and down again (9 steps, jump table 0x719d90, C):
 *  0: setTargetMode(0), motion 0x20d (blend 2), the jump bytes.
 *  1: the jump bytes; motion end -> restApply(224), motion 0x20e, attackEx(0, 8, 2); d = target slot 0 - position;
 *     h = clamp(d.y - 224, 500, 1200), r = min(|d.xz|, 300); stopMove; acceleration y = 2h / -(20 x 20), velocity
 *     y = -(that x 20), velocity z = r / 20; W+0x145 = 0; TIMER = 10.
 *  2: a find of kind 0x400 (range 0x2000, 4): W+0x145 = 1, W+0xc = its angle + 0x8000, yaw turned toward it by at
 *     most 1024 x dt; accelVel; TIMER down; TIMER <= 0 and W+0x145 == 1 -> step 5: yaw = W+0xc, motion 0x20f,
 *     stopMove, velocity y 2, acceleration y -0.05; else falling with W+0x145 == 0 -> step 3, motion 37 (blend 12).
 *  3: accelVel; landing (261) -> setTargetMode(0), motion 38.     4: motion end -> end.
 *  5: frame 34 -> velocity y -3; accelVel; motion end -> motion 0x212, stopMove, velocity y -12, z -1, acc y -0.8.
 *  6: accelVel; landing (40) -> setTargetMode(0), motion 0x213.  7: motion end -> motion 0x309 (blend 4).
 *  8: motion end -> end. */
static void gj_h_719d54(void *self)
{
    switch (STEP(self)) {
    case 0:
        gj_begin(self);
        setTargetMode(self, 0);
        setMotion(self, 0x20d, 2.0f, 0.0f);
        gj_jump_bytes(self);
        return;
    case 1: {
        gj_jump_bytes(self);
        if (!isMotionEnd(self)) return;
        STEP(self)++;
        restApply_(self, 224.0f);
        setMotion(self, 0x20e, 0.0f, 0.0f);
        attackEx(self, 0, 8, 2);
        float dx = TARGET(self)[0] - POS(self)[0], dy = TARGET(self)[1] - POS(self)[1];
        float dz = TARGET(self)[2] - POS(self)[2];
        float h = dy - 224.0f;
        if (h < 500.0f) h = 500.0f;
        if (h > 1200.0f) h = 1200.0f;
        float q = dx * dx + 0.0f * 0.0f + dz * dz, r;
        __asm__("vsqrt.f32 %0, %1" : "=t"(r) : "t"(q));
        if (r > 300.0f) r = 300.0f;
        stopMove(self);
        float ay = (h * 2.0f) / -(20.0f * 20.0f);
        ACC(self)[1] = ay;
        VEL(self)[1] = -(ay * 20.0f);
        VEL(self)[2] = r / 20.0f;
        FIELD(uint8_t, REC(self), REC_STEP1) = 0;
        TIMER(self) = 10.0f;
        return;
    }
    case 2: {
        int32_t a = findTargetEx(self, 0, 1024, 8192, 4);
        if (a != -1) {
            uint32_t to = ((uint32_t)a + 0x8000) & 0xffff;
            FIELD(uint8_t, REC(self), REC_STEP1) = 1;
            GJ_W(uint32_t, self, GW_ANGLE) = to;
            uint32_t max = (uint32_t)(FIELD(float, self, EN_DT) * 1024.0f);
            uint32_t yaw = YAW(self), d = (to - yaw) & 0xffff, nv = to;
            if (d < 0x8000) { if (d >= max) nv = (yaw + max) & 0xffff; }
            else if (0x10000 - d >= max) nv = (yaw - max) & 0xffff;
            YAW(self) = nv;
        }
        accelVel_(self, ANGLES(self), 1);
        gj_timer(self);
        if (TIMER(self) <= 0.0f && FIELD(uint8_t, REC(self), REC_STEP1) == 1) {
            STEP(self) = 5;
            YAW(self) = GJ_W(uint32_t, self, GW_ANGLE);
            setMotion(self, 0x20f, 0.0f, 0.0f);
            stopMove(self);
            VEL(self)[1] = 2.0f;
            ACC(self)[1] = -0.05f;
            return;
        }
        if (!(VEL(self)[1] < 0.0f) || FIELD(uint8_t, REC(self), REC_STEP1) != 0) return;
        STEP(self)++;
        setMotion(self, 37, 12.0f, 0.0f);
        return;
    }
    case 3:
        accelVel_(self, ANGLES(self), 1);
        if (!landCheck(self, 261.0f)) return;
        STEP(self)++;
        setTargetMode(self, 0);
        setMotion(self, 38, 0.0f, 0.0f);
        return;
    case 4:
        if (isMotionEnd(self)) gj_end(self);
        return;
    case 5:
        if (atFrame(self, 34.0f)) VEL(self)[1] = -3.0f;
        accelVel_(self, ANGLES(self), 1);
        if (!isMotionEnd(self)) return;
        STEP(self)++;
        setMotion(self, 0x212, 0.0f, 0.0f);
        stopMove(self);
        VEL(self)[1] = -12.0f;
        ACC(self)[1] = -0.8f;
        VEL(self)[2] = -1.0f;
        return;
    case 6:
        accelVel_(self, ANGLES(self), 1);
        if (!landCheck(self, 40.0f)) return;
        STEP(self)++;
        setTargetMode(self, 0);
        setMotion(self, 0x213, 0.0f, 0.0f);
        return;
    case 7:
        if (!isMotionEnd(self)) return;
        STEP(self)++;
        setMotion(self, 0x309, 4.0f, 0.0f);
        return;
    case 8:
        if (isMotionEnd(self)) gj_end(self);
        return;
    }
}

/* cat 7 dispatch 0x71aedc; returns 1 when 4U has a handler for the number (em093_act.c ends the others) */
int gj_cat7(void *self, uint32_t num)
{
    switch (num) {
    case 0: gj_h_719284(self, 0); return 1;
    case 1: gj_h_7195a0(self); return 1;
    case 2: gj_h_7196ec(self, 0); return 1;
    case 3: gj_h_719990(self, 0); return 1;
    case 4: gj_h_719bac(self, 0); return 1;
    case 5: gj_h_719990(self, 1); return 1;
    case 6:                                          /* 0x71af8c: motion 18 (blend 4), then 0x309 (blend 4) */
        if (STEP(self) == 0) {
            gj_begin(self);
            setTargetMode(self, 0);
            setMotion(self, 18, 4.0f, 0.0f);
        } else if (STEP(self) == 1) {
            if (!isMotionEnd(self)) return 1;
            STEP(self)++;
            setMotion(self, 0x309, 4.0f, 0.0f);
        } else if (STEP(self) == 2 && isMotionEnd(self)) gj_end(self);
        return 1;
    case 7: gj_h_719284(self, 1); return 1;
    case 8: gj_h_7196ec(self, 1); return 1;
    case 11: gj_h_719990(self, 2); return 1;
    case 12: gj_h_719bac(self, 1); return 1;
    case 20: gj_h_719d54(self); return 1;
    }
    return 0;
}
