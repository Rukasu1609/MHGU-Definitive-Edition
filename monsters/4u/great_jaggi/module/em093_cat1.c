/* em093_cat1.c: Great Jaggi's category 1 (idle / sleep / eat / howl / roar / frenzy poses), 12 and 13: literal ports
 * of 4U MH4U v1.1 uEm015, 4U call order, frames and constants unchanged (C for every line: dump/4u/mh4u.asm with its
 * literal pools and jump tables, read 2026-12-15; C = read, S = strong, G = guess).
 *
 * 4U cat 1 0x71a750 (jump table 0x71a798 for 0..12, compare tree above, C):
 *   0, 9 return           1 motion 16 b2        2 motion 17 b6        3 -> 0x718ca8 (sleep)    4 -> 0x718e44(0)
 *   5 motion 23 b4        6 motion 22 b4        7 motion 2 b4, end at frame 138             8 loop 0x309 b4
 *   10 motion 22 b4, frame 110 -> 1/12          11 motion 22 b4       12 loop 22 b4, frame 170 -> 1/13
 *   13 loop 22 b4         14 motion 18 b4       15 -> 0x718e44(1)     16 / 17 -> 0x718f1c(0 / 1)   40 -> 0x718fec
 *   41 / 42 / 43 inline   44 / 45 -> 0x71917c(0 / 1)   18..39 and others: return (em093_act.c ends them, GU rule)
 *   Each inline start: step 1, setTargetMode(0), the motion; step 1: motion end (or the frame) -> end (vt+0x164).
 * 4U cat 12 0x71b69c: 0 -> 0x7182f0(2); 1 inline. Cat 13 0x71b764: 0 inline; others return.
 *
 * GU counterparts (each with its evidence): 0x93baa8 = GU 0x9ce58 (S: same body shape, GU also stores rec+0x5e60 and
 * a flag), 0x91b130 = GU 0xbd5ac (S: same field writes, rec+0x522 = 1 / +0x5cd4 = 0), 0x93bac0(this, 1, 45, 0.35) =
 * GU 0x9ce9c (C: bodies compared; its one GU caller passes the same shape), 0x93c970(this, 0, area) = GU 0xbd614
 * (C: rec+0x522 = 0, +0x5cd4 = area, +0x5cd0 = 3600.0 for r1 0), 0xb0518c(this, 15) = 4U this+0xd30 = 15.0 -> GU
 * this+0x13a0 (S: GU 0xc0644 writes 1.0 there where 4U 0xb05184 writes 1.0 to this+0xd30; Dah'ren em092_act7b.c),
 * 0x93457c(this, k, 255) = GU camEvent(self, k, 255, 0, 0.0) (C, Monoblos / Gogmazios), 0x92213c = cond0Set,
 * 0xb05934 = GU 0x53a984 (C, Gogmazios em089_act.c).
 * The frenzy parts (PR 89 Nachtrag 4): 4U 0x390f9c(this+0xc78, id, -1) MEF posts, 0x2fd110(mgr, this, 0) and
 * W+0x790d (the frenzy pose byte) go to the core's frenzy state (module/frenzy.c frenzy_class_post / _sting / _pose,
 * our arc's PEL u list 2 records via tools/frenzy_arc.py add_aura). No GU site (stub, logged once): 0x933e60 (W+0x78b8 =
 * 1200.0) and W+0x78b3 = 1 (cat 13, no GU field read). */
#include "game.h"
#include "util.h"
#include "frenzy.h"
#include "em093.h"

#define atFrame       FN(int (*)(void *, float), 0xb0a30)                         /* [0x941dbc] */
#define sleepStart    FN(void (*)(void *), 0x9ce58)                               /* [0x93baa8] (S) */
#define sleepFlags    FN(void (*)(void *), 0xbd5ac)                               /* [0x91b130] (S) */
#define sleepTick     FN(void (*)(void *, uint32_t, uint32_t, float), 0x9ce9c)    /* [0x93bac0] (C) */
#define sleepEnd      FN(void (*)(void *, uint32_t, uint32_t), 0xbd614)           /* [0x93c970] (C) */
#define modelRefresh  FN(void (*)(void *), 0x53a984)                              /* [0xb05934] (C) */
#define spinWindow    FN(void (*)(void *, uint32_t, float, float), 0x76e8c)       /* [0x9175a8] (C, em093_atk.c) */
#define EN_AREA_B     0x1054   /* 4U W+0x14c area = GU this+0x1054 (Dah'ren em092.h, C) */
#define EN_D30        0x13a0   /* float [4U this+0xd30] (S, above) */

/* 4U's "step 0: step 1, setTargetMode(0), motion" and "step 1: motion end -> end" */
static void plain(void *self, uint32_t motion, float blend, int loop)
{
    if (STEP(self) == 0) {
        gj_begin(self);
        setTargetMode(self, 0);
        if (loop) setMotionLoop(self, motion, blend, 0.0f);   /* [0x94f440] */
        else setMotion(self, motion, blend, 0.0f);
    } else if (STEP(self) == 1 && isMotionEnd(self)) gj_end(self);
}

/* the same with "frame f -> setActionNext(1, next)" (next 0: end) instead of the motion end */
static void plain_frame(void *self, uint32_t motion, float blend, int loop, float f, uint32_t next)
{
    if (STEP(self) == 0) { plain(self, motion, blend, loop); return; }
    if (STEP(self) != 1 || !motionCheck(self, 1, 0, f, 0.0f)) return;   /* [0x91ab1c(this, 1, 0, f, 0.0)] */
    if (next) gj_chain(self, 1, next);
    else gj_end(self);
}

/* 1/3 0x718ca8: the sleep. 0: motion 20 b6; 1: end -> motion 0x307 b4, TIMER 5400, 0x93baa8, 0x91b130; 2: 0x93bac0(1,
 * 45, 0.35), timer -> motion 0x309 b4, 0x93c970(0, area), flag A; 3: flag A, motion end -> end */
void gj_h_718ca8(void *self)
{
    switch (STEP(self)) {
    case 0:
        gj_begin(self);
        setTargetMode(self, 0);
        setMotion(self, 20, 6.0f, 0.0f);
        return;
    case 1:
        if (!isMotionEnd(self)) return;
        STEP(self)++;
        setMotion(self, 0x307, 4.0f, 0.0f);
        TIMER(self) = 5400.0f;
        sleepStart(self);
        sleepFlags(self);
        return;
    case 2:
        sleepTick(self, 1, 45, 0.35f);
        if (!gj_timer(self)) return;
        STEP(self)++;
        setMotion(self, 0x309, 4.0f, 0.0f);
        sleepEnd(self, 0, FIELD(uint8_t, self, EN_AREA_B));
        sleepFlagA(self);
        return;
    case 3:
        sleepFlagA(self);
        if (isMotionEnd(self)) gj_end(self);
        return;
    }
}

/* 1/4 (r1 0) / 1/15 (r1 1) 0x718e44: the eating. Flag A every frame. 0: motion 21 b4, STEP1 = r1 == 1 ? 1 : 3;
 * 1: motion end -> this+0xd30 = 15.0; frame 264 and --STEP1 == 0 -> setActionNext(1, 5) */
void gj_h_718e44(void *self, uint32_t r1)
{
    sleepFlagA(self);
    if (STEP(self) == 0) {
        gj_begin(self);
        setTargetMode(self, 0);
        setMotion(self, 21, 4.0f, 0.0f);
        FIELD(uint8_t, REC(self), REC_STEP1) = r1 == 1 ? 1 : 3;
    } else if (STEP(self) == 1) {
        if (isMotionEnd(self)) FIELD(float, self, EN_D30) = 15.0f;
        if (atFrame(self, 264.0f) && --FIELD(uint8_t, REC(self), REC_STEP1) == 0) gj_chain(self, 1, 5);
    }
}

/* 1/16 (r1 0) / 1/17 (r1 1) 0x718f1c: TIMER 40, motion 1 b6 / 18 b4; motion end or the timer -> end */
void gj_h_718f1c(void *self, uint32_t r1)
{
    if (STEP(self) == 0) {
        gj_begin(self);
        setTargetMode(self, 0);
        TIMER(self) = 40.0f;
        if (r1 == 1) setMotion(self, 18, 4.0f, 0.0f);
        else setMotion(self, 1, 6.0f, 0.0f);
    } else if (STEP(self) == 1) {
        if (isMotionEnd(self) || gj_timer(self)) gj_end(self);
    }
}

/* 1/40 0x718fec: the howl. Flag A. 0: motion 0x315 b4, attackEx(0, 10, 8), camera event 1; 1: turn windows
 * 36..46 and 136..156, frames 80 / 150 / 234 -> attackEx(0, 11 / 12 / 13, 16); motion end -> end */
void gj_h_718fec(void *self)
{
    sleepFlagA(self);
    if (STEP(self) == 0) {
        gj_begin(self);
        setTargetMode(self, 0);
        setMotion(self, 0x315, 4.0f, 0.0f);
        attackEx(self, 0, 10, 8);
        camEvent(self, 1, 255, 0, 0.0f);
    } else if (STEP(self) == 1) {
        spinWindow(self, 0xffffc000u, 36.0f, 46.0f);
        spinWindow(self, 0xffffc000u, 136.0f, 156.0f);
        if (atFrame(self, 80.0f)) attackEx(self, 0, 11, 16);
        if (atFrame(self, 150.0f)) attackEx(self, 0, 12, 16);
        if (atFrame(self, 234.0f)) attackEx(self, 0, 13, 16);
        if (isMotionEnd(self)) gj_end(self);
    }
}

/* 1/44 (r1 0) / 1/45 (r1 1) 0x71917c: flags A + B. 0: motion 2 / 17 b4; 1: r1 1 at frame 127 the sound event 0x402
 * and 0x2fd110(0) (stubs); motion end -> end, then 0x9399c0 */
void gj_h_71917c(void *self, uint32_t r1)
{
    gj_flags_ab(self);
    if (STEP(self) == 0) {
        gj_begin(self);
        setTargetMode(self, 0);
        setMotion(self, r1 ? 17 : 2, 4.0f, 0.0f);
    } else if (STEP(self) == 1) {
        if (r1 == 1 && atFrame(self, 127.0f)) {
            frenzy_class_post(self, 0x402);          /* MEF 1026 */
            frenzy_class_sting(self);
        }
        if (isMotionEnd(self)) { gj_end(self); thinkAfter(self, 0, 0); }
    }
}

void gj_cat1(void *self, uint32_t num)
{
    switch (num) {
    case 1: plain(self, 16, 2.0f, 0); return;
    case 2: plain(self, 17, 6.0f, 0); return;
    case 3: gj_h_718ca8(self); return;
    case 4: gj_h_718e44(self, 0); return;
    case 5: plain(self, 23, 4.0f, 0); return;
    case 6: plain(self, 22, 4.0f, 0); return;
    case 7: plain_frame(self, 2, 4.0f, 0, 138.0f, 0); return;
    case 8: plain(self, 0x309, 4.0f, 1); return;
    case 10: plain_frame(self, 22, 4.0f, 0, 110.0f, 12); return;
    case 11: plain(self, 22, 4.0f, 0); return;
    case 12: plain_frame(self, 22, 4.0f, 1, 170.0f, 13); return;
    case 13: plain(self, 22, 4.0f, 1); return;
    case 14: plain(self, 18, 4.0f, 0); return;
    case 15: gj_h_718e44(self, 1); return;
    case 16: gj_h_718f1c(self, 0); return;
    case 17: gj_h_718f1c(self, 1); return;
    case 40: gj_h_718fec(self); return;
    case 41:                                          /* 0x71ac7c: flag A; motion 0x316 b4 + camera event 2 */
        sleepFlagA(self);
        if (STEP(self) == 0) {
            gj_begin(self);
            setTargetMode(self, 0);
            setMotion(self, 0x316, 4.0f, 0.0f);
            camEvent(self, 2, 255, 0, 0.0f);
        } else if (STEP(self) == 1 && isMotionEnd(self)) gj_end(self);
        return;
    case 42:                                          /* 0x71ad08: flags A + B; 20 b6; end -> TIMER 300 + pose 2;
                                                       * 2: cond0Set(2), timer -> 1/43 */
        gj_flags_ab(self);
        if (STEP(self) == 0) {
            gj_begin(self);
            setTargetMode(self, 0);
            setMotion(self, 20, 6.0f, 0.0f);
        } else if (STEP(self) == 1) {
            if (!isMotionEnd(self)) return;
            STEP(self)++;
            TIMER(self) = 300.0f;
            frenzy_class_pose(self, 2);
        } else if (STEP(self) == 2) {
            cond0Set(self, 2);
            if (gj_timer(self)) gj_chain(self, 1, 43);
        }
        return;
    case 43:                                          /* 0x71ae00: flags A + B; 0x309 b4 + sound events; end -> 1/44 */
        gj_flags_ab(self);
        if (STEP(self) == 0) {
            gj_begin(self);
            setTargetMode(self, 0);
            setMotion(self, 0x309, 4.0f, 0.0f);
            frenzy_class_post(self, 1016);
            frenzy_class_post(self, 1019);
            frenzy_class_sting(self);
        } else if (STEP(self) == 1 && isMotionEnd(self)) gj_chain(self, 1, 44);
        return;
    case 44: gj_h_71917c(self, 0); return;
    case 45: gj_h_71917c(self, 1); return;
    }
    gj_stub(self, "no 4U handler -> end", 1, num);    /* 0, 9, 18..39, 46 and up: 4U returns (GU rule: end) */
    gj_end(self);
}

/* category 12 (0x71b69c): 0 -> 0x7182f0(2); 1: W+0x978 = 1, W+0x55a = 1, flags A + B; 0: motion 3 (blend 0),
 * setStopDist(0, 0, 0.0) [0x92dc88]; 1: inRange(0, 64) [0x92dd04] -> end */
void gj_cat12(void *self, uint32_t num)
{
    if (num == 0) { gj_h_7182f0(self, 2); return; }
    if (num != 1) { gj_stub(self, "no 4U handler -> end", 12, num); gj_end(self); return; }
    REC(self)[REC_978] = 1;
    REC(self)[REC_NOPUSH] = 1;
    gj_flags_ab(self);
    if (STEP(self) == 0) {
        gj_begin(self);
        setTargetMode(self, 0);
        setMotion(self, 3, 0.0f, 0.0f);
        setStopDist(self, 0, 0, 0.0f);
    } else if (STEP(self) == 1 && inRange(self, 0, 64)) gj_end(self);
}

/* category 13 (0x71b764): 0: every frame 0x933e60 + W+0x78b3 = 1 (stubs); 0: motion 0x316 (blend 0), 0xb05934,
 * camera event 2; 1: motion end -> end */
void gj_cat13(void *self, uint32_t num)
{
    if (num != 0) { gj_stub(self, "no 4U handler -> end", 13, num); gj_end(self); return; }
    if (STEP(self) == 0) {                            /* the stub logs at the start only (4U: every frame) */
        gj_stub(self, "0x933e60 (W+0x78b8 = 1200.0) + W+0x78b3 = 1", 0, 0);
        gj_begin(self);
        setMotion(self, 0x316, 0.0f, 0.0f);
        modelRefresh(self);
        camEvent(self, 2, 255, 0, 0.0f);
    } else if (STEP(self) == 1 && isMotionEnd(self)) gj_end(self);
}
