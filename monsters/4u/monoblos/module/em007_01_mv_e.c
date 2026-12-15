/* em007_01_mv_e.c: Monoblos, ported 4U uEm101 handlers, batch E: the 4U category-1 sub-dispatcher 0x8ddf24's inline
 * cases (idles and looks). Literal translations (MH4U v1.1), run by em007_01_moves_run. C = confirmed in code, S =
 * strong, G = guess.
 * - His idle is 0x40e (bank 4), as 4U: its sounds come from GU's em007 sound call (4U em099's bank-4 records) and
 *   its effects from his bank-4 PSL (0.4.1; em007_01_mv_c.c's roar note). */
#include "em007_01.h"
#include "alloc.h"

/* ---- 1/1: case 1 (0x8de00c): idle loop (motion 1, setMotionLoop), the end with the motion on the controlling
 * machine. 4U compares the local player index (*0xfb6b7c + 47) with the owner index W+0x1da; GU keeps that test as
 * the controlled flag this+0x7420 (game.h EN_CONTROLLED, set where the two match, S) */
void mbmv_1_1(void *self, const uint8_t *p)
{
    uint8_t *rec = REC(self);
    (void)p;
    if (rec[REC_STEP0] == 0) {
        rec[REC_STEP0] = 1;
        setTargetMode(self, 0);
        setMotionLoop(self, 1, 10.0f, 0.0f);
    } else if (rec[REC_STEP0] == 1) {
        if (FIELD(uint8_t, self, EN_CONTROLLED) && isMotionEnd(self)) end_action(self);
    }
}

/* ---- 1/20: case 20 (0x8de2b0 / 0x8de3a0): the tail sweep (motion 0x31e, camera event 5): W+0x78bc = 1 over frames
 * 164..260 (= GU this+0x7588, C: GU's version 0xd3b6e0 (its 1/16) stores 1 there in the same window), attack 59 at
 * frame 150, turns of 0x71c7 over 192..234 and -0x71c7 over 242..300, the end with the motion. GU's version attacks
 * with Diablos' record 64: ported */
void mbmv_1_20(void *self, const uint8_t *p)
{
    uint8_t *rec = REC(self);
    (void)p;
    if (rec[REC_STEP0] == 0) {
        rec[REC_STEP0] = 1;
        setTargetMode(self, 0);
        setMotion(self, 0x31e, 4.0f, 0.0f);
        camEvent(self, 5, 255, 0, 0.0f);
        return;
    }
    if (rec[REC_STEP0] != 1) return;
    if (motionCheck(self, 3, 0, 164.0f, 260.0f)) FIELD(uint8_t, self, 0x7588) = 1;
    if (atFrame(self, 150.0f)) attack(self, 0, MB_ATK(59));
    spinWindow(self, 0x71c7, 192.0f, 234.0f);
    spinWindow(self, 0xffff8e39u, 242.0f, 300.0f);
    if (isMotionEnd(self)) end_action(self);
}

/* ---- 1/7 (0x8de140 -> 0x8d9e8c) and 1/9 (0x8da034): his sleep and waking up (PR 89 Nachtrag 10, C: literal, MH4U
 * v1.1). His 4U g0 s1 starts 1/7 after the weakened route walk in area 5 (`06 01 00`, module/route4u.c) and `6b`.
 * GU callees as Great Jaggi's sleep (monsters/4u/great_jaggi/module/em093_cat1.c, with their evidence): 0x91b130 = GU
 * 0xbd5ac (S), 0x93baa8 = GU 0x9ce58 (S), 0x93bac0(this, 1, n, f) = GU 0x9ce9c (C: bodies compared again here: the
 * same timer field, the same subtract, the same HP regain rec+0x370 by f), 0x93c970(this, 0, area) = GU 0xbd614 (C);
 * 4U's em number W+0x1c0 == 101 (30, else 20 = White Monoblos em102) = his GU ID; 4U's "local player index *0xfb6b7c
 * + 47 == owner W+0x1da" = GU's controlled flag (mbmv_1_1 above, S).
 * 1/7: 0: step 1, setTargetMode(0), motion 0x12 blend 6, TIMER 5400; 1: motion end -> step 2, motion 0x13 blend 30,
 *      0x91b130, 0x93baa8; 2: 0x93bac0(1, 30 / 20, 0.4), the timer -> step 3, 0x93c970(0, area), setActionNext(1, 9);
 *      3: controlled -> setActionNext(1, 9).
 * 1/9: 0: step 1, setTargetMode(0), motion 0x14 blend 4; 1: motion end -> step 2, setActionNext(1, 10); 2: controlled
 *      -> setActionNext(1, 10) */
#define sleepStart  FN(void (*)(void *), 0x9ce58)                               /* [0x93baa8] (S) */
#define sleepFlags  FN(void (*)(void *), 0xbd5ac)                               /* [0x91b130] (S) */
#define sleepTick   FN(void (*)(void *, uint32_t, uint32_t, float), 0x9ce9c)    /* [0x93bac0] (C) */
#define sleepEnd    FN(void (*)(void *, uint32_t, uint32_t), 0xbd614)           /* [0x93c970] (C) */

void mbmv_8d9e8c(void *self, const uint8_t *p)
{
    uint8_t *rec = REC(self);
    (void)p;
    switch (rec[REC_STEP0]) {
    case 0:
        rec[REC_STEP0] = 1;
        setTargetMode(self, 0);
        setMotion(self, 0x12, 6.0f, 0.0f);
        RF(rec, REC_TIMER) = 5400.0f;
        return;
    case 1:
        if (!isMotionEnd(self)) return;
        rec[REC_STEP0]++;
        setMotion(self, 0x13, 30.0f, 0.0f);
        sleepFlags(self);
        sleepStart(self);
        return;
    case 2:
        sleepTick(self, 1, FIELD(uint16_t, self, EN_ID) == MONOBLOS_EM_ID ? 30 : 20, 0.4f);
        if (!timerDown(self, &RF(rec, REC_TIMER), 1.0f)) return;
        rec[REC_STEP0]++;
        sleepEnd(self, 0, FIELD(uint8_t, self, EN_AREA));
        mb_chain(self, 1, 9);
        return;
    case 3:
        if (FIELD(uint8_t, self, EN_CONTROLLED)) mb_chain(self, 1, 9);
        return;
    }
}

void mbmv_8da034(void *self, const uint8_t *p)
{
    uint8_t *rec = REC(self);
    (void)p;
    switch (rec[REC_STEP0]) {
    case 0:
        rec[REC_STEP0] = 1;
        setTargetMode(self, 0);
        setMotion(self, 0x14, 4.0f, 0.0f);
        return;
    case 1:
        if (!isMotionEnd(self)) return;
        rec[REC_STEP0]++;
        mb_chain(self, 1, 10);
        return;
    case 2:
        if (FIELD(uint8_t, self, EN_CONTROLLED)) mb_chain(self, 1, 10);
        return;
    }
}

/* ---- 1/4 (case 4, 0x8de0cc / 0x8de180: motion 15), 1/6 (case 6, 0x8de110 / 0x8de250: motion 0x16, blend 6; GU's
 * version 0xd3ab78 attacks twice, his does not), 1/19 and 1/35 (cases 19 / 35, 0x8de280 / 0x8de7fc -> 0x8de83c: his
 * idle 0x40e, blend 6), 1/10 (4U 0x8da0f4: motion 0x310, blend 10) and 2/16 (sub 0x8dda24 case 16, 0x8ddc38: motion
 * 0x210, blend 4): one motion, the end with it. p[0] | p[2] << 8 = motion, p[1] = blend */
void mbmv_1_motion(void *self, const uint8_t *p)
{
    uint8_t *rec = REC(self);
    if (rec[REC_STEP0] == 0) {
        rec[REC_STEP0] = 1;
        setTargetMode(self, 0);
        setMotion(self, p[0] | (uint32_t)p[2] << 8, (float)p[1], 0.0f);
    } else if (rec[REC_STEP0] == 1) {
        if (isMotionEnd(self)) end_action(self);
    }
}
