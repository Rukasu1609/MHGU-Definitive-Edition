/* em093_move.c: Great Jaggi's (uEm093_00 = 4U uEm015) idle, walks / turns / hops (category 2) and jumps (category 3),
 * literal ports of 4U MH4U v1.1 code, 4U call order, frames and constants unchanged (C for every line: the code read
 * 2026-12-15 from dump/4u/mh4u.asm with its literal pools and jump tables; C = read, S = strong, G = guess).
 *
 * 4U handlers here: cat 0 0x717c28 (inline), cat 2 0x71a354 (jump table 0x71a36c, 50 numbers: 0x717d8c / 0x718020 /
 * 0x7180e0 / 0x7182f0 / 0x71860c / 0x71877c / 0x718998 with their r1..r3, and 2.23 inline; 27, 28, 32..39: return),
 * cat 3 0x718b08 (jump table 0x718b20: 0x716d7c / 0x7171ec / 0x717550 / 0x7177dc / 0x717a34, 3.4 inline), the jump
 * test 0x716c00 that the walks call.
 * GU counterparts: em093.h; seq records 0xfd60b0 / 0xfd60f0 with 4U's s32 blend / start as floats (game.h seq_rec).
 * Not mapped: 4U W+0x76e8 (= 1 every frame of the jumps): no GU field found; kept in our GJ_F_76E8 (nothing reads it,
 * logged once). */
#include "game.h"
#include "util.h"
#include "em093.h"

static uint32_t fb(float f) { union { float f; uint32_t u; } x = {f}; return x.u; }
static int32_t fi(float f) { union { float f; int32_t i; } x = {f}; return x.i; }

#define atFrame FN(int (*)(void *, float), 0xb0a30)     /* [0x941dbc] (em092.h) */

/* the jump-state bytes every jump writes each frame: W+0x7438 = 0, W+0x7739 = 0, W+0x76e8 = 1 */
void gj_jump_bytes(void *self)
{
    static uint32_t s_n;
    FIELD(uint8_t, self, EN_7438) = 0;
    FIELD(uint8_t, self, EN_7739) = 0;
    FIELD(uint8_t, self, GJ_F_76E8) = 1;
    if (++s_n == 1) gj_stub(self, "W+0x76e8 = 1 (no GU field, kept in the class)", 0, 0);
}

/* ================= the jump test 0x716c00 (C) =================
 * Only on the machine that controls him (W+0x1d9 = EN_CONTROLLED); nothing of find kind 0x08000000 near; a find of
 * kind 0x400: the ground 1.3 body lengths that way (0x924040) minus his y = h (float bits compared as signed ints):
 * h <= 300 -> W+8 = h, 3/6; h <= 800 -> W+8 = h, 3/0; h <= 1300 -> W+8 = ground + 50, W+0xc = the angle, 3/1;
 * else (and with no such find) a find of kind 0x10000 -> 3/2. setActionNext and 1, else 0. (Delex's 0x8719ec is the
 * same shape with 0x2000.) */
int gj_716c00(void *self)
{
    if (FIELD(uint8_t, self, EN_CONTROLLED) != 1) return 0;
    if (findTargetEx(self, 0, 0x08000000, 0x3000, 4) != -1) return 0;
    int32_t a = findTargetEx(self, 0, 0x400, 0x3000, 4);
    if (a != -1) {
        float g = groundAhead(self, (uint32_t)a, 1.3f), h = g - POS(self)[1];
        if (fi(h) <= fi(300.0f)) { GJ_W(float, self, GW_HEIGHT) = h; setActionNext(self, 3, 6); return 1; }
        if (fi(h) <= fi(800.0f)) { GJ_W(float, self, GW_HEIGHT) = h; setActionNext(self, 3, 0); return 1; }
        if (fi(h) <= fi(1300.0f)) {
            GJ_W(float, self, GW_HEIGHT) = g + 50.0f;
            GJ_W(int32_t, self, GW_ANGLE) = a;
            setActionNext(self, 3, 1);
            return 1;
        }
    }
    if (findTargetEx(self, 0, 0x10000, 0x3000, 4) == -1) return 0;
    setActionNext(self, 3, 2);
    return 1;
}

/* ================= cat 0: 0x717c28 (C) =================
 * 0.0 / 0.1 / 0.2: step 0: setTargetMode(0), loop motion 1 / 2 / 18 (blend 6 / 4 / 4); step 1: motion end -> end.
 * Other numbers: 4U returns. */
void gj_cat0(void *self, uint32_t num)
{
    static const uint16_t mot[3] = {1, 2, 18};
    static const float blend[3] = {6.0f, 4.0f, 4.0f};
    if (num > 2) return;
    if (STEP(self) == 0) {
        gj_begin(self);
        setTargetMode(self, 0);
        setMotionLoop(self, mot[num], blend[num], 0.0f);   /* [0x94f440] */
    } else if (STEP(self) == 1 && isMotionEnd(self)) gj_end(self);
}

/* ================= cat 3 =================
 * 3.0 (r1 0) / 3.6 (r1 1): 0x716d7c, the jump up / down a step: motion 30 / 41 (blend 4), then 31 / 42 with a hop
 * forward 15 / 22 (x speedFactor), velocity y 65 / 45, z 16 / 14, gravity so that the apex clears W+8 + 200 x
 * speedFactor, landing (0x942258 at 214 / 213) -> 32 / 43. */
void gj_h_716d7c(void *self, uint32_t r1)
{
    sleepFlagA(self);
    if (STEP(self) != 3) { REC(self)[REC_979] = 1; REC(self)[REC_55C] = 1; }
    switch (STEP(self)) {
    case 0:
        gj_begin(self);
        setTargetMode(self, 0);
        setMotion(self, r1 ? 41 : 30, 4.0f, 0.0f);
        gj_jump_bytes(self);
        return;
    case 1:
        gj_jump_bytes(self);
        if (!isMotionEnd(self)) return;
        STEP(self)++;
        stopMove(self);
        if (r1) {
            restApply_(self, 360.0f);
            setMotion(self, 42, 0.0f, 0.0f);
            gj_move_rel(self, 0.0f, 0.0f, 22.0f);
            VEL(self)[1] = 45.0f;
            VEL(self)[2] = 14.0f;
        } else {
            restApply_(self, 315.0f);
            setMotion(self, 31, 0.0f, 0.0f);
            gj_move_rel(self, 0.0f, 0.0f, 15.0f);
            VEL(self)[1] = 65.0f;
            VEL(self)[2] = 16.0f;
        }
        {
            float h = GJ_W(float, self, GW_HEIGHT) + 200.0f * speedFactor(self);
            float vy = VEL(self)[1], t = h * 2.0f / vy;
            ACC(self)[1] = -(vy / t);
        }
        return;
    case 2:
        gj_jump_bytes(self);
        REC(self)[REC_979] = 1;
        if (VEL(self)[1] > 0.0f) REC(self)[REC_629] = 1;
        accelVel_(self, ANGLES(self), 1);
        if (fb(VEL(self)[1]) > fb(-50.0f)) { VEL(self)[1] = -50.0f; ACC(self)[1] = 0.0f; }
        if (!(VEL(self)[1] < 0.0f)) return;
        if (!landCheck(self, r1 ? 213.0f : 214.0f)) return;
        STEP(self)++;
        setTargetMode(self, 0);
        setMotion(self, r1 ? 43 : 32, 0.0f, 0.0f);
        return;
    case 3:
        if (isMotionEnd(self)) gj_end(self);
        return;
    }
}

/* 3.1: 0x7171ec, the climb onto a ledge (W+8 = its y + 50, W+0xc = its angle): motion 33; then 34 with velocity y =
 * (W+8 - y) / end frame x layer speed; turn toward W+0xc + 0x8000 by 512 x dt per frame, move; at the motion end
 * once y >= W+8 -> y = W+8, 180 forward, motion 35; setTargetMode(0) at frame 140, the bytes from frame 140 on. */
void gj_h_7171ec(void *self)
{
    sleepFlagA(self);
    FIELD(uint8_t, self, EN_7438) = 0;
    FIELD(uint8_t, self, EN_7739) = 0;
    FIELD(uint8_t, self, GJ_F_76E8) = 1;
    sleepFlagB(self);
    if (STEP(self) != 3) { REC(self)[REC_979] = 1; REC(self)[REC_55C] = 1; REC(self)[REC_978] = 1; }
    switch (STEP(self)) {
    case 0:
        gj_begin(self);
        setTargetMode(self, 0);
        setMotion(self, 33, 4.0f, 0.0f);
        return;
    case 1:
        if (!isMotionEnd(self)) return;
        STEP(self)++;
        restApply_(self, 345.0f);
        setMotion(self, 34, 0.0f, 0.0f);
        stopMove(self);
        VEL(self)[1] = (GJ_W(float, self, GW_HEIGHT) - POS(self)[1]) / FIELD(float, self, MOT_END) *
                       FIELD(float, self, MOT_SPEED);
        return;
    case 2: {
        REC(self)[REC_629] = 1;
        uint32_t max = (uint32_t)(FIELD(float, self, EN_DT) * 512.0f);
        uint32_t yaw = YAW(self), to = (GJ_W(uint32_t, self, GW_ANGLE) + 0x8000) & 0xffff;
        uint32_t d = (to - yaw) & 0xffff, r = to;
        if (d < 0x8000) { if (d >= max) r = (yaw + max) & 0xffff; }
        else if (0x10000 - d >= max) r = (yaw - max) & 0xffff;
        YAW(self) = r;
        posStep(self);
        if (!isMotionEnd(self)) return;
        if (GJ_W(float, self, GW_HEIGHT) > POS(self)[1]) return;
        STEP(self)++;
        setMotion(self, 35, 0.0f, 0.0f);
        POS(self)[1] = GJ_W(float, self, GW_HEIGHT);
        gj_move_rel(self, 0.0f, 0.0f, 180.0f);
        return;
    }
    case 3:
        if (atFrame(self, 140.0f)) setTargetMode(self, 0);
        if (motionCheck(self, 2, 0, 140.0f, 0.0f)) { REC(self)[REC_979] = 1; REC(self)[REC_55C] = 1; REC(self)[REC_978] = 1; }
        if (isMotionEnd(self)) gj_end(self);
        return;
    }
}

/* 3.2: 0x717550, the jump attack: motion 36; then 37 with attack 14 (slot 0, param 2), 81 forward, velocity y 25 /
 * z 28, gravity 2.5; landing (261) -> 38. */
void gj_h_717550(void *self)
{
    sleepFlagA(self);
    gj_jump_bytes(self);
    if (STEP(self) != 3) { REC(self)[REC_979] = 1; REC(self)[REC_55C] = 1; }
    switch (STEP(self)) {
    case 0:
        gj_begin(self);
        setTargetMode(self, 0);
        setMotion(self, 36, 4.0f, 0.0f);
        return;
    case 1:
        if (!isMotionEnd(self)) return;
        STEP(self)++;
        restApply_(self, 289.0f);
        setMotion(self, 37, 0.0f, 0.0f);
        attackEx(self, 0, 14, 2);
        gj_move_rel(self, 0.0f, 0.0f, 81.0f);
        stopMove(self);
        VEL(self)[1] = 25.0f;
        ACC(self)[1] = -2.5f;
        VEL(self)[2] = 28.0f;
        return;
    case 2:
        REC(self)[REC_979] = 1;
        accelVel_(self, ANGLES(self), 1);
        if (!(VEL(self)[1] < 0.0f) || !landCheck(self, 261.0f)) return;
        STEP(self)++;
        setTargetMode(self, 0);
        setMotion(self, 38, 0.0f, 0.0f);
        return;
    case 3:
        if (isMotionEnd(self)) gj_end(self);
        return;
    }
}

/* 4U 0x90e490(this, s0) (C): acceleration y from the velocity y (GU 0x7d9e0, pairs S; inlined from 4U's body) */
static void accel_y_by(void *self, float s0)
{
    float vy = VEL(self)[1];
    if (fi(s0) <= fi(1.0f) || !(vy >= 0.0f)) ACC(self)[1] = -vy;
    else ACC(self)[1] = -vy / s0;
}

/* 3.3 (r1 0) / 3.7 (r1 1): 0x7177dc, the high jump: motion 0x20a; then 0x20b, velocity 0 but y 50, 0x90e490(26);
 * on the controlling machine while rising, the surface probe 0x9236fc(250) -> y = W+0xaf8, 3.4 (and for r1 0 the
 * think 0x9399c0); else landing (261) -> 38. */
void gj_h_7177dc(void *self, uint32_t r1)
{
    FIELD(uint8_t, self, EN_7438) = 0;
    FIELD(uint8_t, self, EN_7739) = 0;
    FIELD(uint8_t, self, GJ_F_76E8) = 1;
    switch (STEP(self)) {
    case 0:
        gj_begin(self);
        setTargetMode(self, 0);
        setMotion(self, 0x20a, 4.0f, 0.0f);
        return;
    case 1:
        if (!isMotionEnd(self)) return;
        STEP(self)++;
        restApply_(self, 300.0f);
        setMotion(self, 0x20b, 0.0f, 0.0f);
        stopMove2(self);
        VEL(self)[1] = 50.0f;
        accel_y_by(self, 26.0f);
        return;
    case 2:
        if (FIELD(uint8_t, self, EN_CONTROLLED) == 1 && VEL(self)[1] > 0.0f && ceilSnap(self, 250.0f)) {
            float y = FIELD(float, REC(self), REC_SURF_Y);
            FIELD(float, REC(self), REC_WARP_Y) = y;
            POS(self)[1] = y;
            gj_chain(self, 3, 4);
            if (r1 == 0) thinkAfter(self, 0, 0);
            return;
        }
        accelVel_(self, ANGLES(self), 1);
        if (!(VEL(self)[1] < 0.0f) || !landCheck(self, 261.0f)) return;
        STEP(self)++;
        setTargetMode(self, 0);
        setMotion(self, 38, 0.0f, 0.0f);
        return;
    case 3:
        if (isMotionEnd(self)) gj_end(self);
        return;
    }
}

/* 3.5: 0x717a34, the drop down: motion 40; then 6 from frame 52, velocity y -15, gravity 5; landing (270) -> 7 */
void gj_h_717a34(void *self)
{
    FIELD(uint8_t, self, EN_7438) = 0;
    FIELD(uint8_t, self, EN_7739) = 0;
    FIELD(uint8_t, self, GJ_F_76E8) = 1;
    switch (STEP(self)) {
    case 0:
        gj_begin(self);
        setTargetMode(self, 0);
        setMotion(self, 40, 4.0f, 0.0f);
        return;
    case 1:
        if (!isMotionEnd(self)) return;
        STEP(self)++;
        restApply_(self, -350.0f);
        setMotion(self, 6, 0.0f, 52.0f);
        REC(self)[REC_629] = 1;
        stopMove(self);
        VEL(self)[1] = -15.0f;
        ACC(self)[1] = -5.0f;
        accelVel_(self, ANGLES(self), 1);
        return;
    case 2:
        REC(self)[REC_629] = 1;
        accelVel_(self, ANGLES(self), 1);
        if (!(VEL(self)[1] < 0.0f) || !landCheck(self, 270.0f)) return;
        STEP(self)++;
        setTargetMode(self, 0);
        setMotion(self, 7, 0.0f, 0.0f);
        return;
    case 3:
        if (isMotionEnd(self)) gj_end(self);
        return;
    }
}

void gj_cat3(void *self, uint32_t num)
{
    switch (num) {
    case 0: gj_h_716d7c(self, 0); return;
    case 1: gj_h_7171ec(self); return;
    case 2: gj_h_717550(self); return;
    case 3: gj_h_7177dc(self, 0); return;
    case 4:                                          /* 0x718b68: the hang after 3.3's surface catch, motion 524 */
        sleepFlagA(self);
        if (STEP(self) == 0) {
            gj_begin(self);
            setTargetMode(self, 6);
            setTargetMode(self, 0);
            setMotion(self, 524, 0.0f, 0.0f);
        } else if (STEP(self) == 1 && isMotionEnd(self)) gj_end(self);
        return;
    case 5: gj_h_717a34(self); return;
    case 6: gj_h_716d7c(self, 1); return;
    case 7: gj_h_7177dc(self, 1); return;
    }
    /* 3.8 and up: 4U returns */
}

/* ================= cat 2 ================= */

/* 0x717d8c(r1 variant, r2 0 = walk on into motion 4 at the target / 1 = end there, r3 1 = no think after a jump):
 * walk motion 3 toward target slot 0 with the stop distance of the variant; the jump test 0x716c00 each frame. */
void gj_h_717d8c(void *self, uint32_t r1, uint32_t r2, uint32_t r3)
{
    static const float stop[12] = {-500.0f, -600.0f, -600.0f, -520.0f, -550.0f, -1000.0f, -1150.0f, 0.0f, 0.0f,
                                   -700.0f, 0.0f, -520.0f};
    if (r1 == 7) gj_flags_ab(self);
    else if (r1 == 10) { REC(self)[REC_978] = 1; REC(self)[REC_NOPUSH] = 1; gj_flags_ab(self); }
    else if (r1 == 11) sleepFlagA(self);
    switch (STEP(self)) {
    case 0:
        gj_begin(self);
        setTargetMode(self, 0);
        setMotion(self, 3, 4.0f, 0.0f);
        if (r1 < 12) setStopDist(self, 0, 0, stop[r1]);
        return;
    case 1:
        if (gj_716c00(self) && r3 == 0) { thinkAfter(self, 0, 0); return; }
        if (!inRange(self, 0, 64)) return;
        if (r2 == 0) { STEP(self)++; setMotion(self, 4, 4.0f, 0.0f); }
        else if (r2 == 1) gj_end(self);
        return;
    case 2:
        if (isMotionEnd(self)) gj_end(self);
        return;
    }
}

static const seq_rec k_seq_fd60b0 = {0.0f, 20.0f, 0.0f, 0x20004000,
                                     {{15, 4.0f, 0.0f, 0}, {10, 4.0f, 0.0f, 0}, {11, 4.0f, 0.0f, 0}}};
static const seq_rec k_seq_fd60f0 = {0.0f, 12.0f, 0.0f, 0x471c,
                                     {{0, 0.0f, 0.0f, 0}, {8, 6.0f, 0.0f, 0}, {9, 6.0f, 0.0f, 0}}};

/* 0x718020(r1): the turn in place (seq record 0xfd60b0); r1 1: both flags, 2: flag A */
void gj_h_718020(void *self, uint32_t r1)
{
    if (r1 == 1) gj_flags_ab(self);
    else if (r1 == 2) sleepFlagA(self);
    if (STEP(self) == 0) {
        gj_begin(self);
        setTargetMode(self, 0);
        seqStart1(self, &k_seq_fd60b0, 0, 1, 0);
    } else if (STEP(self) == 1 && seqPoll1(self, &k_seq_fd60b0)) {
        setMotionSpeed(self, 1.0f);
        gj_end(self);
    }
}

/* 0x7180e0(r1): the hop back: motion 12, velocity y 21.425 / z -22.75, acceleration y -1.425 / z 0.25; then 13 with
 * the surface snap; velocity y held >= -50, z <= -10; on the ground (200) -> 14. r1 1: flag A. */
void gj_h_7180e0(void *self, uint32_t r1)
{
    if (r1 == 1) sleepFlagA(self);
    switch (STEP(self)) {
    case 0:
        gj_begin(self);
        setTargetMode(self, 0);
        setMotion(self, 12, 4.0f, 0.0f);
        stopMove(self);
        VEL(self)[1] = 21.425f;
        VEL(self)[2] = -22.75f;
        ACC(self)[1] = -1.425f;
        ACC(self)[2] = 0.25f;
        return;
    case 1:
        if (!isMotionEnd(self)) return;
        STEP(self)++;
        surfaceSnap(self, 0);
        setMotion(self, 13, 0.0f, 0.0f);
        accelVel_(self, ANGLES(self), 1);
        return;
    case 2:
        accelVel_(self, ANGLES(self), 1);
        if (fb(VEL(self)[1]) > fb(-50.0f)) { VEL(self)[1] = -50.0f; ACC(self)[1] = 0.0f; }
        if (fb(VEL(self)[2]) < fb(-10.0f)) { VEL(self)[2] = -10.0f; ACC(self)[2] = 0.0f; }
        if (!onGround2(self, 200.0f)) return;
        STEP(self)++;
        setTargetMode(self, 0);
        setMotion(self, 14, 0.0f, 0.0f);
        return;
    case 3:
        if (isMotionEnd(self)) gj_end(self);
        return;
    }
}

/* 0x7182f0(r1 0..6): the hops (motion 5 -> 6 -> 7), the velocity by the variant; r1 1 drops an item (33 %) */
void gj_h_7182f0(void *self, uint32_t r1)
{
    if (r1 >= 1 && r1 <= 5) gj_flags_ab(self);
    else if (r1 == 6) { REC(self)[REC_978] = 1; REC(self)[REC_NOPUSH] = 1; }
    switch (STEP(self)) {
    case 0:
        gj_begin(self);
        setTargetMode(self, 0);
        setMotion(self, 5, 4.0f, 0.0f);
        stopMove(self);
        switch (r1) {
        case 0: case 4: case 6: VEL(self)[1] = 31.25f; VEL(self)[2] = 20.25f; break;
        case 1:
            itemDrop(self, POS(self), 33, 0);
            VEL(self)[1] = 48.75f; VEL(self)[2] = 25.25f;
            break;
        case 2: VEL(self)[1] = 31.25f; VEL(self)[2] = 30.25f; break;
        case 3: VEL(self)[1] = 26.25f; VEL(self)[2] = 30.25f; break;
        case 5: VEL(self)[1] = 37.5f; VEL(self)[2] = 30.25f; break;
        }
        ACC(self)[1] = -1.25f;
        ACC(self)[2] = -0.25f;
        return;
    case 1:
        if (!isMotionEnd(self)) return;
        STEP(self)++;
        restApply_(self, 240.0f);
        setMotion(self, 6, 0.0f, 0.0f);
        accelVel_(self, ANGLES(self), 1);
        return;
    case 2:
        accelVel_(self, ANGLES(self), 1);
        if (fb(VEL(self)[1]) > fb(-50.0f)) { VEL(self)[1] = -50.0f; ACC(self)[1] = 0.0f; }
        if (fi(VEL(self)[2]) < fi(10.0f)) { VEL(self)[2] = 10.0f; ACC(self)[2] = 0.0f; }
        if (!onGround2(self, 160.0f)) return;
        STEP(self)++;
        setTargetMode(self, 0);
        setMotion(self, 7, 0.0f, 0.0f);
        return;
    case 3:
        if (isMotionEnd(self)) gj_end(self);
        return;
    }
}

/* 0x71860c(r1, r2): run (motion 19) to target slot 0 with no stop distance; r1 2 drops an item (40 %) */
void gj_h_71860c(void *self, uint32_t r1, uint32_t r2)
{
    if (r1 == 0) sleepFlagA(self);
    else if (r1 == 1 || r1 == 2) {
        if (r1 == 2) REC(self)[REC_NOPUSH] = 1;
        gj_flags_ab(self);
        REC(self)[REC_978] = 1;
    } else if (r1 == 4) gj_flags_ab(self);
    if (STEP(self) == 0) {
        gj_begin(self);
        setTargetMode(self, 0);
        setMotion(self, 19, 0.0f, 0.0f);
        setStopDist(self, 0, 0, 0.0f);
        if (r1 == 2) itemDrop(self, POS(self), 40, 0);
    } else if (STEP(self) == 1) {
        if (gj_716c00(self) && r2 == 0) { thinkAfter(self, 0, 0); return; }
        if (inRange(self, 0, 64)) gj_end(self);
    }
}

static float dist_xz(void *self)
{
    float dx = TARGET(self)[0] - POS(self)[0], dz = TARGET(self)[2] - POS(self)[2];
    float d = dx * dx + 0.0f * 0.0f + dz * dz, r;
    __asm__("vsqrt.f32 %0, %1" : "=t"(r) : "t"(d));   /* no libm in the module (vsqrt as other ports) */
    return r;
}

/* 2.20: 0x71877c, walk (motion 3) to half the distance (at least 370), then motion 4 and 30 frames, end at the motion
 * end or within 370 */
void gj_h_71877c(void *self)
{
    switch (STEP(self)) {
    case 0: {
        gj_begin(self);
        setTargetMode(self, 0);
        setMotion(self, 3, 4.0f, 0.0f);
        float v = dist_xz(self) * -0.5f;
        setStopDist(self, 0, 0, fb(v) < fb(-370.0f) ? -370.0f : v);
        return;
    }
    case 1:
        if (gj_716c00(self)) { thinkAfter(self, 0, 0); return; }
        if (!inRange(self, 0, 64) || isBlending(self)) return;
        STEP(self)++;
        setMotion(self, 4, 4.0f, 0.0f);
        setStopDist(self, 0, 0, 0.0f);
        TIMER(self) = 30.0f;
        return;
    case 2: {
        inRange(self, 0, 64);
        if (!gj_timer(self)) return;
        float d = dist_xz(self);
        if (isMotionEnd(self) || fi(d) < fi(370.0f)) gj_end(self);
        return;
    }
    }
}

/* 2.21: 0x718998, the side turn (seq record 0xfd60f0) offset by 15 / 10 degrees by the action serial & 3 */
void gj_h_718998(void *self)
{
    if (STEP(self) == 0) {
        gj_begin(self);
        setTargetMode(self, 0);
        uint32_t a = gj_atan(TARGET(self)[0] - POS(self)[0], TARGET(self)[2] - POS(self)[2]);
        int16_t d = (int16_t)(a - YAW(self));
        float s0, s1 = 10.0f;
        if (d < 0) { s0 = 10.0f; s1 = 15.0f; } else s0 = 15.0f;
        uint32_t off = 0;
        switch (FIELD(uint16_t, self, EN_SERIAL) & 3) {
        case 0: off = (uint32_t)(int32_t)(s0 * 65536.0f * 0.00277778f + 0.5f) & 0xffff; break;
        case 1: off = (uint32_t)(-(int32_t)(s1 * 65536.0f * 0.00277778f + 0.5f)) & 0xffff; break;
        }
        seqStart1(self, &k_seq_fd60f0, 0, 1, (int32_t)off);
    } else if (STEP(self) == 1) {
        seqPoll1(self, &k_seq_fd60f0);
        if (motionCheck(self, 1, 0, 52.0f, 0.0f)) gj_end(self);
    }
}

/* cat 2 dispatch 0x71a354 (C, jump table 0x71a36c: every entry's r1..r3 read) */
void gj_cat2(void *self, uint32_t num)
{
    switch (num) {
    case 0: gj_h_717d8c(self, 0, 0, 0); return;
    case 1: case 41: gj_h_718020(self, 0); return;
    case 2: gj_h_7180e0(self, 0); return;
    case 3: gj_h_717d8c(self, 1, 1, 0); return;
    case 4: gj_h_717d8c(self, 8, 1, 0); return;
    case 5: gj_h_7182f0(self, 6); return;
    case 6: gj_h_717d8c(self, 2, 1, 0); return;
    case 7: gj_h_7182f0(self, 0); return;
    case 8: gj_h_71860c(self, 0, 0); return;
    case 9: gj_h_7182f0(self, 1); return;
    case 10: gj_h_71860c(self, 1, 0); return;
    case 11: gj_h_718020(self, 1); return;
    case 12: case 40: gj_h_717d8c(self, 7, 1, 0); return;
    case 13: gj_h_717d8c(self, 3, 1, 0); return;
    case 14: gj_h_717d8c(self, 9, 1, 0); return;
    case 15: gj_h_717d8c(self, 10, 1, 0); return;
    case 16: gj_h_7182f0(self, 2); return;
    case 17: gj_h_717d8c(self, 6, 1, 0); return;
    case 18: gj_h_717d8c(self, 4, 1, 0); return;
    case 19: gj_h_717d8c(self, 5, 1, 0); return;
    case 20: gj_h_71877c(self); return;
    case 21: gj_h_718998(self); return;
    case 22: gj_h_71860c(self, 2, 0); return;
    case 23:                                         /* 0x71a584: turn motion 0x209, turning until frame 44 */
        if (STEP(self) == 0) {
            gj_begin(self);
            setTargetMode(self, 0);
            setMotion(self, 0x209, 4.0f, 0.0f);
        } else if (STEP(self) == 1) {
            if (motionCheck(self, 2, 0, 44.0f, 0.0f))
                turnToTarget(self, (uint16_t)(uint32_t)(FIELD(float, self, MOT_SPEED) * 207.0f), 0);
            if (isMotionEnd(self)) gj_end(self);
        }
        return;
    case 24: gj_h_7182f0(self, 3); return;
    case 25: gj_h_7182f0(self, 4); return;
    case 26: gj_h_7182f0(self, 5); return;
    case 29: gj_h_718020(self, 2); return;
    case 30: gj_h_717d8c(self, 11, 1, 0); return;
    case 31: gj_h_7180e0(self, 1); return;
    case 42: gj_h_717d8c(self, 3, 1, 1); return;
    case 43: gj_h_717d8c(self, 8, 1, 1); return;
    case 44: gj_h_717d8c(self, 9, 1, 1); return;
    case 45: gj_h_71860c(self, 0, 1); return;
    case 46: gj_h_717d8c(self, 7, 1, 1); return;
    case 47: gj_h_717d8c(self, 11, 1, 1); return;
    case 48: gj_h_71860c(self, 3, 1); return;
    case 49: gj_h_71860c(self, 4, 1); return;
    }
    /* 27, 28, 32..39, 50 and up: 4U returns */
}
