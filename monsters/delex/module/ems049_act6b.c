/* ems049_act6b.c: Delex's (uEms049_00 = 4U uEm062) swimming in the sand, the second half of category 6: 0x87575c
 * (6/20, 6/21), 0x875be4 (6/26), 0x875d3c (6/29, 6/30), 0x876110 (6/31), 0x8763ec (6/33), 0x8765b4 (6/34), 0x876718
 * (6/35, 6/36), 0x8768a4 (6/37), 0x8769f4 (6/39, 6/40), 0x876adc (6/41). Literal ports of 4U MH4U v1.1 code read
 * 2026-12-13 (tools/dis4u.py, literal pools as raw words), 4U call order, frames and constants unchanged. C = read in
 * code, S = strong, G = guess. Everything below is C for "what 4U does" unless marked; the mark on a GU counterpart
 * says how sure the 4U -> GU pair is. The first half is ems049_act6a.c (its header has the dispatcher 0x870e84).
 *
 * r1 (C, the dispatcher's tail calls 0x871420..0x871604): 6/20 / 6/21 -> 0x87575c(0 / 1); 6/29 / 6/30 -> 0x875d3c(0 /
 * 1); 6/35 / 6/36 -> 0x876718(0 / 1); 6/39 / 6/40 -> 0x8769f4(0 / 1); 0x875be4, 0x876110, 0x8763ec, 0x8765b4,
 * 0x8768a4, 0x876adc get no r1 and do not read it.
 *
 * Fields beyond ems049_act6a.c's header: W+0x145 the second step byte = rec+0x1a2 (game.h REC_STEP1, C); W+376 = the
 *   acceleration's z = rec+0x28 (W+368 = rec+0x20, game.h, C); W+0x1d4 = the timer W+468 read as a word; W+568 =
 *   rec+0x1f0 (ems049_act6a.c: S; here 0x875d3c / 0x876110 count it down by the way made per frame after
 *   setStopDist, so it is "the way left to the target slot" (C for 4U)); W+0x978 (u8) = rec+0x918 (Dah'ren
 *   em092_act7b.c: reaction op 0xc writes it in both games, C there); W+0x55a (u8) = rec+0x528 (Dalamadur dala_body.c
 *   REC_NOPUSH "player push off": GU's push gate 0x17ca74 reads it where 4U's reads W+0x55a, S). The class block D:
 *   D+4 u16 (an angle), D+0x10 float (0x87575c's own seconds counter), D+0x18 / D+0x1c (0x876c2c's "target outside
 *   the front cone" countdown and state), D+0x20 float[3] (the position at construction, written by 4U's ctor
 *   0x876dec: 6/41 swims back to it).
 *
 * GU counterparts new here (4U in brackets; the others are in game.h / ems049.h / ems049_act6a.c's header):
 *   sleepFlagB 0xc0410 [0x93c6c8: W+0x41a = 2], sleepFlagA 0x7fcbc [0x922cd8: W+0x3e3 = 1] (game.h, C), dlxFlag5ec
 *   0xbd4a8 [0x915d54] (ems049.h, C), dlxHideSet2 0xbc874 [0x9150fc: W+0x7984 = 2] (ems049.h, C), setTarget 0xc6e14
 *   [0x916bcc(this, 6, 254, 0, [sp] 0)] (game.h, S), turnToward 0x76c28 [0x934ac8(this, max, offset, pos)] (C: both
 *   bodies read 2026-12-13: atan(pos - position) + offset, the turn step 0x91ab28 / 0xc0e78 on the yaw with max, 1
 *   when the yaw equals it; GU calls 0xc7314 first), setMotionSpeed 0xb0870 [0x922c78] (game.h, C), dlx_chain
 *   [0x94ef9c setActionNext].
 *   Literal math (C, no GU function): the position step by a turned velocity (0x875e84 / 0x875fe8 / 0x8762b4: sin
 *   0x568bf0 / cos 0x568bb8 of a u16 angle = libm sinf / cosf, game.h), the compiler's serial % 30 / % 100.
 *
 * NOT mapped: nothing (no dlx_stub in this file). OPEN outside this file: D+0x20 is not written by the port's ctor
 * yet (ems049.c; 4U 0x876e10..0x876e90 copies the position W+0x198 into it), so 6/41 would swim to (0, 0, 0) until it
 * is; 0x8719ec's ground probe is ems049_slots.c's stub (the forced 3/0 + think list of 0x87575c / 0x8768a4 / 0x876adc
 * never runs yet).
 *
 * The turn record 0xe0d73c (0x8769f4, 64 bytes, data words read): turn 6.0..26.0, straight end 0.0, angle word
 * 0x20008000, three times {motion 4, blend 6, start 0, flags 0} (0x8748d4's record 0xe0d6fc with motion 4 for 7).
 * Effects / sounds / shells / camera shakes posted here: none (C: the call list of the ten handlers is 0x872194,
 * 0x8719ec, 0x9399c0, 0x9167ec, 0x94e350, 0x94f440, 0xb05df4, 0x92dc88, 0x91b3f4, 0x91150c, 0x92dd04, 0xaacdd8,
 * 0x911ad0, 0x93e7b4, 0x916140, 0xb0709c, 0x568c8c, 0x91ab28, 0x568bf0, 0x568bb8, 0x93c6c8, 0x915d54, 0x922cd8,
 * 0x916bcc, 0x9165cc, 0x94ef9c, 0x9150fc, 0x92f720, 0x911c44, 0x922c78, 0x934ac8: no effect, sound, shell or camera
 * call among them). The pack functions 0x6834b4 / 0x683590 are not called by these handlers either. */
#include "game.h"
#include "util.h"
#include "ems049.h"

/* ---- 4U base fields (header) ---- */
#define POS(self)      ((float *)(REC(self) + REC_POS_X))               /* [W+408] */
#define REF(self)      ((float *)(REC(self) + 0x0))                     /* [W+336] */
#define VEL(self)      ((float *)(REC(self) + REC_VEL))                 /* [W+352] */
#define ACC(self)      ((float *)(REC(self) + REC_ACCEL))               /* [W+368] */
#define TGT(self)      ((float *)(REC(self) + REC_TARGET))              /* [W+536] */
#define TGT_LEFT(self) FIELD(float, REC(self), 0x1f0)                   /* [W+568] */
#define YAW(self)      FIELD(uint32_t, REC(self), REC_YAW)              /* [W+0x1ac] */
#define ANGLES(self)   ((const void *)&FIELD(uint32_t, REC(self), REC_ANGLES))   /* [W+424] */
#define TIMER(self)    FIELD(float, REC(self), 0x1bc)                   /* [W+468] */
#define STEP1(self)    FIELD(uint8_t, REC(self), REC_STEP1)             /* [W+0x145] */
#define STEP2(self)    FIELD(uint8_t, REC(self), REC_STEP2)             /* [W+0x146] */
#define DT(self)       FIELD(float, self, EN_DT)                        /* [this+20] */
#define SERIAL(self)   ((uint32_t)FIELD(uint16_t, self, EN_ACT_SERIAL)) /* [W+0x1d2] u16 */
#define EN_MOVECLASS   0xb5f8                                           /* u8 [this+0xca8: bit k -> k] */
#define REC_W978       0x918                                            /* u8 [W+0x978] (em092_act7b.c, C) */
#define REC_NOPUSH     0x528                                            /* u8 [W+0x55a] (dala_body.c, S) */
#define DW_ANGLE       0x04                                             /* [D+4] u16 */
#define DW_T10         0x10                                             /* [D+0x10] float */
#define DW_OUT_T       0x18                                             /* [D+0x18] float */
#define DW_OUT_ST      0x1c                                             /* [D+0x1c] u8 */
#define DW_HOME        0x20                                             /* [D+0x20] float[3] */

/* ---- GU functions (header) ---- */
#define thinkAfter FN(void (*)(void *, uint32_t, uint32_t), 0x82d8c)     /* [0x9399c0] */

static float fsqrt(float x)
{
    float r;
    __asm__("vsqrt.f32 %0, %1" : "=t"(r) : "t"(x));    /* 4U vsqrt.f32 */
    return r;
}

/* the angle atan(target x - x, target z - z) to target slot 0 (0x568c8c, six sites) */
static uint32_t tgt_angle(void *self)
{
    return dlx_atan_u16(TGT(self)[0] - POS(self)[0], TGT(self)[2] - POS(self)[2]);
}

/* 0x875e84 / 0x875fe8 / 0x8762b4 (C): the position moves by the velocity turned by the u16 angle a, times dt:
 * x += (cos vx + sin vz) dt, y += vy dt, z += (cos vz - sin vx) dt (sin 0x568bf0, cos 0x568bb8) */
static void move_turned(void *self, uint32_t a)
{
    float vx = VEL(self)[0], vy = VEL(self)[1], vz = VEL(self)[2];
    float r = (float)(a & 0xffff) * (6.28318531f / 65536.0f), s = sinf_gu(r), c = cosf_gu(r), dt = DT(self);
    POS(self)[0] += (c * vx + s * vz) * dt;
    POS(self)[1] += vy * dt;
    POS(self)[2] += (c * vz - s * vx) * dt;
}

/* 0x875ef8 / 0x876328 (C): W+568 -= the x / z way from the reference position W+336 to the position; the new value */
static float left_down(void *self)
{
    float dx = REF(self)[0] - POS(self)[0], dz = REF(self)[2] - POS(self)[2];
    TGT_LEFT(self) -= fsqrt(dx * dx + 0.0f * 0.0f + dz * dz);
    return TGT_LEFT(self);
}

/* D+4 = 0 when target z - z >= 0, else 0x8000 (0x875e18 / 0x8761f8) */
static void angle_by_z(void *self)
{
    DLX_W(uint16_t, self, DW_ANGLE) = TGT(self)[2] - POS(self)[2] >= 0.0f ? 0 : 0x8000;
}

/* every frame of 0x876110 / 0x8765b4 / 0x876718 (C): 0x93c6c8, W+0x55a = 1, 0x915d54, 0x922cd8 */
static void h_no_push(void *self)
{
    sleepFlagB(self);                                 /* 0x93c6c8 */
    REC(self)[REC_NOPUSH] = 1;
    dlxFlag5ec(self);                                 /* 0x915d54 */
    sleepFlagA(self);                                 /* 0x922cd8 */
}

/* ================= 6/20, 6/21: 0x87575c (r1 = 0 / 1) (C) =================
 * The long circling of the target (slot 47 sets D+12 = 1.0 for these two numbers), r1 = 1 the other way round. Every
 * frame 0x872194(0, 5.0).
 * step 0: setTargetMode(4), setMotion(3, blend 6.0).
 * step 1: motion end -> next step, setMotion(2, blend 6.0), setStopDist(0, 0.0), stopMove, velocity z = 17.5,
 *   rotateVel(angles, 0), timer W+468 = 0, D+0x10 = 0.
 * step 2: 0x8719ec true -> 0x9399c0, out. By the second step byte W+0x145 (other values skip to the end test):
 *   0: the angle A by the squared distance d2 (x, y, z) to the target slot, compared as integer bits: d2 <= 2250000:
 *      16384 (r1 = 1: 49152); else 0x3333 (r1 = 1: 0xccce = 2 | 0x3333 << 2). While D+0x18 > 0: serial % 100 >= 25
 *      and D+0x1c != 1 -> D+0x1c = 2, 0x9399c0, out; else D+0x1c = 1 and inRange((u16)-A, 455). While D+0x18 <= 0:
 *      inRange(A, 250). inRange true -> setStopDist(0, 0.0). rotateVel(angles, 0). D+0x10 += dt; from 120.0 (bits):
 *      W+0x145 + 1, D+0x10 = 0.
 *   1: the same with A = 0x38e4 (r1 = 1: 0xc71d) inside 2250000; D+0x10 from 180.0: W+0x145 = 0, D+0x10 = 0.
 *   the end test (0x875b64): the timer W+468 above 300.0 (bits) and the squared x / z distance to the target slot
 *   below 1440000 (bits) -> 0x911ad0; then always timer += dt, and from 900.0 (bits) -> 0x911ad0. */
void dlx_h_87575c(void *self, uint32_t r1)
{
    dlx_872194(self, 0, 5.0f);
    switch (STEP(self)) {
    case 0:                                           /* 0x8757d4 */
        dlx_begin(self);
        setTargetMode(self, 4);
        setMotion(self, 3, 6.0f, 0.0f);
        return;
    case 1:                                           /* 0x875800 */
        if (!isMotionEnd(self)) return;
        STEP(self)++;
        setMotion(self, 2, 6.0f, 0.0f);
        setStopDist(self, 0, 0, 0.0f);
        stopMove(self);
        VEL(self)[2] = 17.5f;
        rotateVel(self, ANGLES(self), 0);
        TIMER(self) = 0.0f;
        DLX_W(float, self, DW_T10) = 0.0f;
        return;
    case 2:
        break;
    default:
        return;
    }
    if (dlx_8719ec_turn(self)) {                      /* 0x8757b4 */
        thinkAfter(self, 0, 0);                       /* 0x9399c0 */
        return;
    }
    uint32_t sub = STEP1(self);                       /* 0x87588c */
    if (sub == 0 || sub == 1) {
        float dx = TGT(self)[0] - POS(self)[0], dy = TGT(self)[1] - POS(self)[1], dz = TGT(self)[2] - POS(self)[2];
        float d2 = dx * dx + dy * dy + dz * dz;
        uint32_t ang;
        int r;
        if (dlx_bits_gt(d2, 2250000.0f)) ang = r1 != 0 ? 0xccceu : 0x3333u;
        else if (sub == 0) ang = r1 != 0 ? 49152u : 16384u;   /* 0x87594c */
        else ang = r1 != 0 ? 0xc71du : 0x38e4u;       /* 0x875abc */
        if (DLX_W(float, self, DW_OUT_T) > 0.0f) {    /* 0x875900 / 0x875a3c */
            if (SERIAL(self) % 100u >= 25u && DLX_W(uint8_t, self, DW_OUT_ST) != 1) {
                DLX_W(uint8_t, self, DW_OUT_ST) = 2;  /* 0x875a84 */
                thinkAfter(self, 0, 0);
                return;
            }
            DLX_W(uint8_t, self, DW_OUT_ST) = 1;      /* 0x87595c / 0x875acc */
            r = inRange(self, (0u - ang) & 0xffffu, 455);
        } else {
            r = inRange(self, ang, 250);              /* 0x875980 / 0x875af0 */
        }
        if (r) setStopDist(self, 0, 0, 0.0f);
        rotateVel(self, ANGLES(self), 0);             /* 0x8759a8 / 0x875b18 */
        DLX_W(float, self, DW_T10) += DT(self);
        if (!dlx_bits_gt(sub == 0 ? 120.0f : 180.0f, DLX_W(float, self, DW_T10))) {
            if (sub == 0) STEP1(self)++;              /* 0x8759e0 */
            else STEP1(self) = 0;                     /* 0x875b50 */
            DLX_W(float, self, DW_T10) = 0.0f;
        }
    }
    if (dlx_bits_gt(TIMER(self), 300.0f) &&           /* 0x875b64 */
        dlx_bits_gt(1440000.0f, dlx_dist2_xz(POS(self), TGT(self)))) VCALL0(self, SLOT_ACTION_END_7);
    TIMER(self) += DT(self);                          /* 0x875b98 */
    if (!dlx_bits_gt(900.0f, TIMER(self))) VCALL0(self, SLOT_ACTION_END_7);
}

/* ================= 6/26: 0x875be4 (C) =================
 * Waiting under the sand, then facing the target at once. Every frame this+0xca8 |= 2 (move class 1) and
 * vertSet(ground height 0x93e7b4).
 * step 0: setTargetMode(4), setMotion(1, blend 6.0); with a = (u16)(angle to the target slot - yaw): a in
 *   0x2001..0x5fff -> timer W+468 = serial & 31, else (serial & 63) + 60.0.
 * step 1: timerDown(W+468) -> yaw = the angle to the target slot, 0x911ad0. */
void dlx_h_875be4(void *self, uint32_t r1)
{
    (void)r1;
    FIELD(uint8_t, self, EN_MOVECLASS) = 1;           /* 4U this+0xca8 |= 2 */
    dlxVertSet(self, dlxGroundHeight(self));
    if (STEP(self) == 0) {                            /* 0x875c80 */
        dlx_begin(self);
        setTargetMode(self, 4);
        setMotion(self, 1, 6.0f, 0.0f);
        uint32_t a = (tgt_angle(self) - YAW(self)) & 0xffffu;
        if (a - 0x2001u < 0x3fffu) TIMER(self) = (float)(SERIAL(self) & 31u);
        else TIMER(self) = (float)(SERIAL(self) & 63u) + 60.0f;
    } else if (STEP(self) == 1) {                     /* 0x875c2c */
        if (!timerDown(self, &TIMER(self), 1.0f)) return;
        YAW(self) = tgt_angle(self);
        VCALL0(self, SLOT_ACTION_END_7);
    }
}

/* ================= 6/29, 6/30: 0x875d3c (r1 = 0 / 1) (C) =================
 * Swimming to the target slot on a set heading (the Great Desert's moves: the yaw is 0 while the handler runs and
 * 0x8000 on every exit), r1 = 1 with the faster turn.
 * step 0: setTargetMode(4), setMotion(2, blend 6.0), setStopDist(0, 0.0), stopMove; velocity z by the squared x / z
 *   distance to the target slot (bits): <= 360000: 4.0, <= 4000000: 7.0, else 10.0; D+4 = 0 when target z - z >= 0,
 *   else 0x8000.
 * step 1: h = 0x91ab28(this, the angle to the target slot, D+4, 640 (r1 = 1: 2048)) (D+4 itself is not written);
 *   the position moves by the velocity turned by h; W+568 -= the way made since the reference position; still above
 *   0 -> 0x872194(0, 10.0); else next step, acceleration z W+376 = -0.125.
 * step 2: the same turn and move; velocity z above 0 -> velocity += acceleration * dt; else 0x911ad0. */
void dlx_h_875d3c(void *self, uint32_t r1)
{
    YAW(self) = 0;                                    /* 0x875d70 */
    switch (STEP(self)) {
    case 0: {                                         /* 0x875d98 */
        dlx_begin(self);
        setTargetMode(self, 4);
        setMotion(self, 2, 6.0f, 0.0f);
        setStopDist(self, 0, 0, 0.0f);
        stopMove(self);
        float d2 = dlx_dist2_xz(POS(self), TGT(self)), v = 10.0f;
        if (!dlx_bits_gt(d2, 360000.0f)) v = 4.0f;
        else if (!dlx_bits_gt(d2, 4000000.0f)) v = 7.0f;
        VEL(self)[2] = v;
        angle_by_z(self);
        break;
    }
    case 1:                                           /* 0x875e40 */
        move_turned(self, turnStep(self, tgt_angle(self), DLX_W(uint16_t, self, DW_ANGLE), r1 != 0 ? 2048 : 640));
        if (left_down(self) > 0.0f) {                 /* 0x875f88 */
            dlx_872194(self, 0, 10.0f);
        } else {
            STEP(self)++;
            ACC(self)[2] = -0.125f;
        }
        break;
    case 2:                                           /* 0x875fa4 */
        move_turned(self, turnStep(self, tgt_angle(self), DLX_W(uint16_t, self, DW_ANGLE), r1 != 0 ? 2048 : 640));
        if (VEL(self)[2] > 0.0f) {                    /* 0x8760b8 */
            float dt = DT(self);
            VEL(self)[0] += ACC(self)[0] * dt;
            VEL(self)[1] += ACC(self)[1] * dt;
            VEL(self)[2] += ACC(self)[2] * dt;
        } else {
            VCALL0(self, SLOT_ACTION_END_7);          /* 0x876068 */
        }
        break;
    }
    YAW(self) = 0x8000;                               /* 0x876100 */
}

/* ================= 6/31: 0x876110 (C) =================
 * The move to the target point 6 / 254 deep under the sand. Every frame W+0x978 = 1, 0x93c6c8, W+0x55a = 1,
 * 0x915d54, 0x922cd8; the yaw is 0 while the handler runs and 0x8000 on every exit.
 * step 0: setTargetMode(4), setMotion(2, blend 6.0), setStopDist(0, 0.0), stopMove; velocity z = 2.5 when the squared
 *   x / z distance to the target slot <= 360000 (bits), else 10.0; D+4 = 0 when target z - z >= 0, else 0x8000;
 *   vertSet(ground height 0x93e7b4 * 5.0); setTarget(6, 254, 0, slot 0).
 * step 1: setTarget(6, 254, 0, 0); h = 0x91ab28(this, the angle to the target slot, D+4, 8192); the position moves
 *   by the velocity turned by h; W+568 -= the way made; once it is 0 or less: position = the target slot (w 0.0),
 *   vertSet(ground height), 0x911ad0. */
void dlx_h_876110(void *self, uint32_t r1)
{
    (void)r1;
    REC(self)[REC_W978] = 1;                          /* 0x876134 */
    h_no_push(self);
    YAW(self) = 0;
    if (STEP(self) == 0) {                            /* 0x87618c */
        dlx_begin(self);
        setTargetMode(self, 4);
        setMotion(self, 2, 6.0f, 0.0f);
        setStopDist(self, 0, 0, 0.0f);
        stopMove(self);
        VEL(self)[2] = dlx_bits_gt(dlx_dist2_xz(POS(self), TGT(self)), 360000.0f) ? 10.0f : 2.5f;
        angle_by_z(self);
        dlxVertSet(self, dlxGroundHeight(self) * 5.0f);
        setTarget(self, 6, 254, 0, 0);
    } else if (STEP(self) == 1) {                     /* 0x876258 */
        setTarget(self, 6, 254, 0, 0);
        move_turned(self, turnStep(self, tgt_angle(self), DLX_W(uint16_t, self, DW_ANGLE), 8192));
        if (!(left_down(self) > 0.0f)) {              /* 0x876380 */
            POS(self)[0] = TGT(self)[0]; POS(self)[1] = TGT(self)[1]; POS(self)[2] = TGT(self)[2];
            POS(self)[3] = 0.0f;
            dlxVertSet(self, dlxGroundHeight(self));
            VCALL0(self, SLOT_ACTION_END_7);
        }
    }
    YAW(self) = 0x8000;                               /* 0x8763c0 */
}

/* the forward speed base + (serial % 30) * 0.05 (0x87646c / 0x876654: umull 0x88888889, lsr 4) */
static void speed_rnd30(void *self, float base)
{
    VEL(self)[2] = base + (float)(int32_t)(SERIAL(self) % 30u) * 0.05000000074505806f;
}

/* ================= 6/33: 0x8763ec (C) =================
 * A slow straight swim along z that fades out; the yaw is 0 on entry and 0x8000 on every exit.
 * step 0: setTargetMode(4), setMotion(2, blend 6.0), stopMove, velocity z = 2.5 + (serial % 30) * 0.05, timer W+468 =
 *   (serial & 31) + 60.0; an odd serial -> W+0x146 = 1 (the 0x8000 heading).
 * step 1: timerDown(W+468) -> next step, acceleration z W+376 = -0.15; else W+0x146 == 1 -> yaw = 0x8000, and
 *   rotateVel(angles, 0).
 * step 2: velocity z above 0 -> (W+0x146 == 1 -> yaw = 0x8000) 0x9165cc(angles, 0); else 0x911ad0. */
void dlx_h_8763ec(void *self, uint32_t r1)
{
    (void)r1;
    YAW(self) = 0;                                    /* 0x876410 */
    switch (STEP(self)) {
    case 0:                                           /* 0x876438 */
        dlx_begin(self);
        setTargetMode(self, 4);
        setMotion(self, 2, 6.0f, 0.0f);
        stopMove(self);
        speed_rnd30(self, 2.5f);
        TIMER(self) = (float)(SERIAL(self) & 31u) + 60.0f;
        if (SERIAL(self) & 1u) STEP2(self) = 1;
        break;
    case 1:                                           /* 0x8764e0 */
        if (timerDown(self, &TIMER(self), 1.0f)) {
            STEP(self)++;
            ACC(self)[2] = -0.15000000596046448f;
        } else {                                      /* 0x876514 */
            if (STEP2(self) == 1) YAW(self) = 0x8000;
            rotateVel(self, ANGLES(self), 0);
        }
        break;
    case 2:                                           /* 0x876540 */
        if (VEL(self)[2] > 0.0f) {                    /* 0x876564 */
            if (STEP2(self) == 1) YAW(self) = 0x8000;
            accelVel(self, ANGLES(self), 0);          /* 0x9165cc */
        } else {
            VCALL0(self, SLOT_ACTION_END_7);
        }
        break;
    }
    YAW(self) = 0x8000;                               /* 0x876584 */
}

/* ================= 6/34: 0x8765b4 (C) =================
 * The fast swim along z under the sand, then 6/17 (the rise). Every frame 0x93c6c8, W+0x55a = 1, 0x915d54, 0x922cd8,
 * 0x872194(1, 10.0); the yaw is 0 while the handler runs and 0x8000 on every exit.
 * step 0: setTargetMode(4), setMotion(2, blend 6.0), stopMove, velocity z = 25.0 + (serial % 30) * 0.05, timer W+468
 *   = 120.0.
 * step 1: timerDown(W+468) -> setActionNext(6, 17); else rotateVel(angles, 0). */
void dlx_h_8765b4(void *self, uint32_t r1)
{
    (void)r1;
    h_no_push(self);                                  /* 0x8765c4 */
    dlx_872194(self, 1, 10.0f);
    YAW(self) = 0;
    if (STEP(self) == 0) {                            /* 0x876624 */
        dlx_begin(self);
        setTargetMode(self, 4);
        setMotion(self, 2, 6.0f, 0.0f);
        stopMove(self);
        speed_rnd30(self, 25.0f);
        TIMER(self) = 120.0f;
    } else if (STEP(self) == 1) {                     /* 0x87669c */
        if (timerDown(self, &TIMER(self), 1.0f)) dlx_chain(self, 6, 17);   /* 0x94ef9c */
        else rotateVel(self, ANGLES(self), 0);
    }
    YAW(self) = 0x8000;                               /* 0x8766e4 */
}

/* ================= 6/35, 6/36: 0x876718 (r1 = 0 / 1) (C) =================
 * Leaving: swimming on (r1 = 1: backwards) while sinking, then the hide state. Every frame W+0x978 = 1, 0x93c6c8,
 * W+0x55a = 1, 0x915d54, 0x922cd8.
 * step 0: setTargetMode(4), setMotionLoop 0x94f440(2, blend 6.0), stopMove, velocity z = 10.0 (r1 = 1: -10.0),
 *   rotateVel(angles, 0), timer W+468 = 600.0.
 * step 1: timerDown(W+468) (result not used); W+384 down at the ground height 0x93e7b4 (not ground < W+384) ->
 *   0x9150fc (W+0x7984 = 2) and nothing else, every frame; else timer above 0 -> rotateVel(angles, 0), 0x872194(1,
 *   5.0 (r1 = 1: 3.0)); timer 0 -> 0x911ad0. */
void dlx_h_876718(void *self, uint32_t r1)
{
    REC(self)[REC_W978] = 1;                          /* 0x876738 */
    h_no_push(self);
    if (STEP(self) == 0) {                            /* 0x8767b0 */
        dlx_begin(self);
        setTargetMode(self, 4);
        setMotionLoop(self, 2, 6.0f, 0.0f);
        stopMove(self);
        VEL(self)[2] = r1 != 0 ? -10.0f : 10.0f;
        rotateVel(self, ANGLES(self), 0);
        TIMER(self) = 600.0f;
    } else if (STEP(self) == 1) {                     /* 0x876778 */
        timerDown(self, &TIMER(self), 1.0f);
        if (!(dlxGroundHeight(self) < VSPEED(self))) {
            dlxHideSet2(self);                        /* 0x9150fc */
            return;
        }
        if (!(TIMER(self) > 0.0f)) {                  /* 0x87681c */
            VCALL0(self, SLOT_ACTION_END_7);
            return;
        }
        rotateVel(self, ANGLES(self), 0);             /* 0x87683c */
        dlx_872194(self, 1, r1 != 0 ? 3.0f : 5.0f);
    }
}

/* ================= 6/37: 0x8768a4 (C) =================
 * A two-second arc past the target on the surface. Every frame 0x872194(0, 10.0).
 * step 0: setMotion(2, blend 6.0) (no setTargetMode), setStopDist(0, 0.0), stopMove, velocity z = 15.0, timer W+468 =
 *   120.0, D+4 = 0x3555, rotateVel(angles, 0).
 * step 1: 0x8719ec true -> 0x9399c0, out; inRange(D+4, 364) (result not used), rotateVel(angles, 0),
 *   timerDown(W+468) -> 0x911ad0. */
void dlx_h_8768a4(void *self, uint32_t r1)
{
    (void)r1;
    dlx_872194(self, 0, 10.0f);
    if (STEP(self) == 0) {                            /* 0x876904 */
        dlx_begin(self);
        setMotion(self, 2, 6.0f, 0.0f);
        setStopDist(self, 0, 0, 0.0f);
        stopMove(self);
        VEL(self)[2] = 15.0f;
        TIMER(self) = 120.0f;
        DLX_W(uint16_t, self, DW_ANGLE) = 0x3555;
        rotateVel(self, ANGLES(self), 0);
    } else if (STEP(self) == 1) {                     /* 0x8768e4 */
        if (dlx_8719ec_turn(self)) {
            thinkAfter(self, 0, 0);                   /* 0x9399c0 */
            return;
        }
        inRange(self, DLX_W(uint16_t, self, DW_ANGLE), 364);   /* 0x876980 */
        rotateVel(self, ANGLES(self), 0);
        if (timerDown(self, &TIMER(self), 1.0f)) VCALL0(self, SLOT_ACTION_END_7);
    }
}

/* ================= 6/39, 6/40: 0x8769f4 (r1 = 0 / 1) (C) =================
 * The turn in place with motion 4 (engine move sequence, one record; 0x8748d4's twin). The record 0xe0d73c with 4U's
 * s32 blend / start as floats (game.h seq_rec). step 0: setTargetMode(4), 0x911c44(this, record, mode r1 != 0, flags
 * 9, [sp] 0), motion speed 0.7. step 1: 0x92f720(this, record) true -> 0x911ad0; then always 0x872194(0, 10.0). */
static const seq_rec k_seq_e0d73c = {6.0f, 26.0f, 0.0f, 0x20008000,
                                     {{4, 6.0f, 0.0f, 0}, {4, 6.0f, 0.0f, 0}, {4, 6.0f, 0.0f, 0}}};

void dlx_h_8769f4(void *self, uint32_t r1)
{
    if (STEP(self) == 0) {                            /* 0x876a58 */
        dlx_begin(self);
        setTargetMode(self, 4);
        seqStart1(self, &k_seq_e0d73c, r1 != 0 ? 1 : 0, 9, 0);
        setMotionSpeed(self, 0.699999988079071f);     /* 0x922c78 */
    } else if (STEP(self) == 1) {                     /* 0x876a24 */
        if (seqPoll1(self, &k_seq_e0d73c)) VCALL0(self, SLOT_ACTION_END_7);
        dlx_872194(self, 0, 10.0f);
    }
}

/* ================= 6/41: 0x876adc (C) =================
 * Swimming back to the place it was created at (D+0x20). Every frame this+0xca8 |= 2 (move class 1).
 * step 0: setTargetMode(4), setMotionLoop 0x94f440(1, blend 6.0), stopMove, setStopDist(0, 0.0), velocity z = 10.0,
 *   rotateVel(angles, 0).
 * step 1: 0x8719ec true -> 0x9399c0, out; 0x934ac8(this, 256, 0, D+0x20) (the yaw turns to that point); squared x / z
 *   distance to it above 360000 (bits) -> rotateVel(angles, 0), else 0x911ad0. */
void dlx_h_876adc(void *self, uint32_t r1)
{
    (void)r1;
    FIELD(uint8_t, self, EN_MOVECLASS) = 1;           /* 4U this+0xca8 |= 2 */
    if (STEP(self) == 0) {                            /* 0x876b38 */
        dlx_begin(self);
        setTargetMode(self, 4);
        setMotionLoop(self, 1, 6.0f, 0.0f);
        stopMove(self);
        setStopDist(self, 0, 0, 0.0f);
        VEL(self)[2] = 10.0f;
        rotateVel(self, ANGLES(self), 0);
    } else if (STEP(self) == 1) {                     /* 0x876b18 */
        if (dlx_8719ec_turn(self)) {
            thinkAfter(self, 0, 0);                   /* 0x9399c0 */
            return;
        }
        const float *home = &DLX_W(float, self, DW_HOME);   /* 0x876ba4 */
        turnToward(self, 256, 0, home);               /* 0x934ac8 */
        if (dlx_bits_gt(dlx_dist2_xz(POS(self), home), 360000.0f)) rotateVel(self, ANGLES(self), 0);
        else VCALL0(self, SLOT_ACTION_END_7);
    }
}
