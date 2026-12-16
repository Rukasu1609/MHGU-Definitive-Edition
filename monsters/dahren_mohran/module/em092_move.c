/* em092_move.c: Dah'ren Mohran's (uEm092_00 = 4U uEm046) idle, sand swimming, surfacing / diving and turns: categories
 * 0, 1, 2, 3 and the handlers 13.3 / 11.0 / 13.4. Literal ports of 4U MH4U v1.1 code, 4U call order, frames and
 * constants unchanged. C = read in code, S = strong, G = guess. 4U W = [this+0xe28] (GU REC(self), mappings in em092.h
 * and below); the class block [this+0x8d88] = DAH_W.
 *
 * 4U handlers (all C for the code read 2026-12-10, em046.asm + literal pools / jump tables):
 *   cat 0 0x82a224 (0.0-0.2 idle swim motion 50, 0.7 idle motion 1; others: 4U returns), cat 1 0x831e4c (1.0 52,
 *   1.1 / 1.2 0x82baf8 564, 1.3 / 1.7 0x82bc74 50, 1.4 54, 1.5 55, 1.6 568; others: 4U returns), cat 2 0x83144c (2.0 /
 *   2.2 0x82a3a4 / 0x82a88c motion 51, 2.1 / 2.3 0x82a60c / 0x82ab0c motion 53, 2.4 inline 54 -> 55; others: returns),
 *   cat 3 0x829884 (3.0..3.4: surface / dive, motions 4 / 8, curves 0xfe9624 / 0xfe9694 / 0xfe9704), 13.3 0x829e9c
 *   (motion 56 -> 1), 11.0 / 13.4 0x82a0e4 (motion 821).
 *
 * GU counterparts used here (4U in brackets; game.h / em092.h ones not repeated):
 *   camEvent7 0xaa810 [0x93d8f4] (S; C for the argument shape): both post camera event type 7 with the monster's
 *     camera list (4U W+0x7cb8 / GU this+0x75f8 = e046_cam, converted into the arc, field 11) only while the monster
 *     is in the local player's area; 4U 0xc037bc(mgr, this, 7, r3 0, [sp] 0, list, a, b, c) = GU 0x49dcc(this, 7,
 *     r2 0, r3 0, list, a, b, c): 4U (r3, [sp]) = GU (r2, r3) as in the em089 pair 0x93457c / 0xaa418 (C), and GU
 *     0xaa810(self, k, r2, r3, [sp] d) passes (7, r2, 0, list, k, r3, d), so 4U (a, b, c) = GU (a, 0, b, c).
 *   camEvent5 0xaa5b4 [0x93def0] (S: same area gate, local-target bookkeeping +0x7582 / 4U W+0x78e6, events 2 / 3 /
 *     17 / 18, then type 5 with the camera list; returns 1 = posted).
 *   camEventEnd 0xaa880 [0x93deb0] (C: (5, v) then (19, v) to the same poster).
 *   surfaceSnap 0xbcae0 [0x94283c] (S: state 0 / 3 / 4 -> pos y = joint r1's y, this+0x1384 [4U this+0xd14] = 0,
 *     vertical rec+0x5c = 0; the GU tail is setTargetMode(1) inlined, 4U calls 0x9167ec(this, 1)).
 *   onGround 0xbf5a0 [0x91adb4] (C, same body): pos y <= ground y (+ margin * speed factor while the probe is set);
 *     4U W+0x620 / W+0x624 (= W+1572) = GU rec+0x5b0 / rec+0x5b4.
 *   restReset 0xba874 [0x93a6b8] (C, same body: u16 / u8 / float cleared, and the second pair when r1 == 0).
 *   sleepHeight 0xbf6e8 [0x93e7b4] (C, Black Diablos em007_02.c), spinWindow 0x76e8c [0x9175a8] (S, Monoblos),
 *   GU slot 250 [0x911ad0] (C, Monoblos em007_01_mv_h.c), attackFlag 0x7e048 [0x90f934] (game.h), questRank
 *   0x3a8d68 [0x69ae70] (em092_slots.c).
 *   4U W+0x150 (the warp vector) = GU rec+0x0 (Dalamadur dala_warp, C); W+0x1a4 (position w) = rec+0x4c (same, C);
 *   W+0x146 = rec+0x1a3 STEP2 (game.h, C); W+424 / +428 / +0x1b0 = rec+0x50 / +0x54 / +0x58 (game.h, C).
 *
 * Not mapped (dah_stub, logged with a per-site budget): 4U 0xb0518c(this, 1) (this+0xd30 = 1.0, 1.1 every frame;
 * no GU pair found, 33 4U callers), 0xc0819c (radial blur at joint 7, 1.1 / 1.2 frame 360: not ported, as Dalamadur /
 * Gogmazios; GU has no runtime radial-blur creator: no screen blur at that frame).
 * 0x926044(this, k, 5, 0) for k 0 / 1 (11.0 / 13.4 end) = the two carcass carve points: GU 0xaba9c with em046's own
 * carve records (em092_slots_48.c dah_carve_points, C).
 * Effects / sounds posted: none (the camera events above play 4U's own camera list; no effect, no sound). */
#include "game.h"
#include "util.h"
#include "em092.h"

/* ---- GU functions (4U in brackets, header) ---- */
#define playerArea   FN(uint32_t (*)(void), 0x4971c)        /* [stage 0xfb6b7c]+0xc90 (em092.h, C) */
typedef void (*camEvent7_t)(void *self, uint32_t kind, uint32_t r2, uint32_t r3, uint32_t d, float s0);
#define camEvent7    FN(camEvent7_t, 0xaa810)                /* [0x93d8f4] */
typedef int (*camEvent5_t)(void *self, uint32_t kind, uint32_t b, float s0);
#define camEvent5    FN(camEvent5_t, 0xaa5b4)                /* [0x93def0] */
#define camEventEnd  FN(void (*)(void *, uint32_t), 0xaa880) /* [0x93deb0] */
#define surfaceSnap  FN(void (*)(void *, uint32_t), 0xbcae0) /* [0x94283c] */
#define onGround     FN(int (*)(void *, float), 0xbf5a0)     /* [0x91adb4] */
#define restReset    FN(void (*)(void *, uint32_t), 0xba874) /* [0x93a6b8] */
#define sleepHeight  FN(float (*)(void *), 0xbf6e8)          /* [0x93e7b4] */
#define spinWindow   FN(void (*)(void *, uint32_t, float, float), 0x76e8c)   /* [0x9175a8] */
#define questRank    FN(int32_t (*)(void *), 0x3a8d68)       /* [0x69ae70(sQuest)] */
#define QUEST        (*(uint8_t **)MAIN(0x188ad90))          /* GU's running quest (= 4U sQuest [0xfbeffc]) */
#define SLOT_ACTION_END_7 250                                 /* [0x911ad0]: setTargetMode(4) + action (0, 7) */
#define REC_GROUND_Y 0x5b4                                    /* float ground height [4U W+0x624 = W+1572] (C) */
#define REC_WARP     0x0                                      /* float[4] [4U W+0x150] (C) */
#define ANGLES(self) ((const void *)&FIELD(uint32_t, REC(self), REC_ANGLES))   /* [4U W+424] */

/* em092_slots.c / em092_slots_48.c (not in em092.h) */
uint32_t *dah_state_word(void *self);    /* 4U W+0x7a14 */
void dah_records_release(void *self);    /* 4U 0x82a144 loop: 0x926014 per record, ids -1, W+12.. 255 */

/* per-site stub budget: a per-frame site must not eat dah_stub's shared budget */
static void stub_n(uint32_t *n, void *self, const char *what, uint32_t a, uint32_t b)
{
    if (++*n <= 3) dah_stub(self, what, a, b);
}

/* 4U 0x93d8f4(this, a, b, c, s0) (header: GU 0xaa810 with (a, 0, b, c)) */
static void cam7(void *self, uint32_t a, uint32_t b, uint32_t c, float s0)
{
    static uint32_t s_n;
    camEvent7(self, a, 0, b, c, s0);
    if (++s_n <= 20) logf("dahport: %x camera event 7 id %u (0x93d8f4) action %u/%u", (uint32_t)self, a,
                          FIELD(uint8_t, self, EN_ACT_CAT), FIELD(uint8_t, self, EN_ACT_NUM));
}

static uint32_t cam5(void *self, uint32_t kind)
{
    static uint32_t s_n;
    uint32_t r = (uint32_t)camEvent5(self, kind, 255, 0.0f);
    if (++s_n <= 20) logf("dahport: %x camera event 5 id %u (0x93def0) -> %u", (uint32_t)self, kind, r);
    return r;
}

/* ================= cat 0: 0x82a224 (C) ================= */
void dah_cat0(void *self, uint32_t num)
{
    switch (num) {
    case 0: case 1: case 2:                       /* 0x82a298 / 0x82a2c8 / 0x82a2f8 */
        if (STEP(self) == 0) {                    /* 0x82a338 */
            dah_begin(self);
            setTargetMode(self, 0);
            setMotionLoop(self, 50, 30.0f, 0.0f); /* [0x94f440], 4U 0x82a3a0 = 30.0 / 0x82a39c = 0.0 */
            vertSet(self, 0.0f);
        } else if (STEP(self) == 1 && isMotionEnd(self)) {
            dah_end(self);                        /* vcall vt+0x164 */
        }
        return;
    case 7:
        if (STEP(self) == 0) {                    /* 0x82a370 */
            dah_begin(self);
            setTargetMode(self, 4);
            setMotionLoop(self, 1, 30.0f, 0.0f);
        } else if (STEP(self) == 1 && isMotionEnd(self)) {
            VCALL0(self, SLOT_ACTION_END_7);      /* 0x911ad0 */
        }
        return;
    }
    /* 0.3..0.6, 0.8..: 4U returns (the end slots that set them also requested a think, so the AI replaces them) */
}

/* ================= cat 1: 0x831e4c (C) ================= */

/* 4U 0x8334bc (1.1 every frame, C): yaw toward 0x4000 by 4 * dt, z toward 49 by 0.3 * dt; the z tests compare the
 * float bits as signed integers (literal) */
static void turn_8334bc(void *self)
{
    float dt = FIELD(float, self, EN_DT);         /* 4U this+20 */
    uint32_t yaw = YAW(self) & 0xffff;
    YAW(self) = yaw;
    if (yaw >= 0x4004) YAW(self) = (uint32_t)((float)yaw - dt * 4.0f);
    else if (yaw > 0x3ffc) YAW(self) = 0x4000;
    else YAW(self) = (uint32_t)((float)yaw + dt * 4.0f);
    union { float f; int32_t i; } z = {POS(self)[2]}, hi = {49.3f}, lo = {48.7f};
    if (z.i >= hi.i) POS(self)[2] = z.f - dt * 0.3f;
    else if (lo.i >= z.i) POS(self)[2] = z.f + dt * 0.3f;
    else POS(self)[2] = 49.0f;
}

/* 1.1 (r1 = 1) / 1.2 (r1 = 0): 0x82baf8 (C), motion 564 */
static void h_82baf8(void *self, uint32_t r1)
{
    static uint32_t s_n1;
    /* 0xb0518c(this, 1) = 0xb05184: this+0xd30 = 1.0 -> GU 0xc0644 this+0x13a0 = 1.0 (S: Stygian em057_01.h,
     * Monoblos em007_01_mv_i.c use the same pair) */
    if (r1 == 1) FN(void (*)(void *), 0xc0644)(self);
    if (STEP(self) == 0) {                        /* 0x82bc28 */
        dah_begin(self);
        setTargetMode(self, 0);
        setMotion(self, 564, 30.0f, 0.0f);
        return;
    }
    if (STEP(self) != 1) return;
    if (atFrame(self, 350.0f)) {
        dah_attack(self, 0, 26, 5);               /* 0x933144(this, 0, 26, 5) */
        dah_attack(self, 1, 62, 0);               /* 0x914dfc(this, 1, 62) */
    }
    if (atFrame(self, 360.0f))                    /* 0x93093c(this, 7, &pos) + 0xc0819c(mgr, area, &pos) */
        stub_n(&s_n1, self, "0xc0819c radial blur at joint 7 (not ported)", 7, FIELD(uint8_t, self, EN_AREA_B));
    if (atFrame(self, 550.0f)) {
        dah_attack(self, 0, 29, 0);
        dah_attack(self, 1, 32, 0);
    }
    if (r1 == 1) turn_8334bc(self);
    if (isMotionEnd(self)) dah_end(self);
}

/* 1.3 (r1 = 0) / 1.7 (r1 = 1): 0x82bc74 (C), motion 50 on a timer */
static void h_82bc74(void *self, uint32_t r1)
{
    if (STEP(self) == 0) {                        /* 0x82bce0 */
        dah_begin(self);
        setTargetMode(self, 0);
        TIMER(self) = r1 == 1 ? 60.0f : 300.0f;
        setMotionLoop(self, 50, r1 == 1 ? 0.0f : 30.0f, 0.0f);
        if (r1 == 1 && questRank(QUEST) >= 5) {   /* G rank: placed at (4600, 2, 52) */
            POS(self)[0] = 4600.0f;
            POS(self)[3] = 0.0f;                  /* 4U W+0x1a4 */
            POS(self)[1] = 2.0f;
            POS(self)[2] = 52.0f;
        }
        return;
    }
    if (STEP(self) != 1) return;
    dah_timer(self);                              /* 0xb0709c(this, &W+468) */
    if (!(TIMER(self) > 0.0f)) dah_end(self);
}

/* 4U 0x835cf8(this, s0) (C): uShell020 through wrapper 0x6621a0(mgr, this, 0, 101, [sp] &a, [sp+4] &b, s0) into
 * W+0x20. The rank test 0x69ae70 >= 5 picks a loop that exits after its first pass (`ands r4, r2, #255; beq`), so
 * both branches post once into W+0x20 (the getter has no side effect and is not called here). The one copy: 6.36
 * (em092_act6.c) and 7.29 (em092_act7b.c) call it too (em092.h dah_835cf8_post). */
void dah_835cf8_post(void *self, float s0)
{
    static const float k_a[4] __attribute__((aligned(16))) = {0.0f, -183.0f, 141.0f, 0.0f};   /* 0x835de0.. */
    static const float k_b[4] __attribute__((aligned(16))) = {0.0f, 776.0f, -208.0f, 0.0f};   /* 0x835dec.. */
    dah_call4u c = {{0, (uint32_t)self, 0, 101}, {0, 0, 0, 0, 0, 0}, {s0, 0.0f, 0.0f, 0.0f}, {k_a, k_b}};
    DAH_W(void *, self, DW_SHELL20) = dah_shell_4u(self, 0x6621a0, &c);
}

void dah_cat1(void *self, uint32_t num)
{
    switch (num) {
    case 0:                                       /* 0x831e9c */
        if (STEP(self) == 0) {
            dah_begin(self);
            setTargetMode(self, 0);
            setMotionLoop(self, 52, 30.0f, 0.0f);
        } else if (STEP(self) == 1 && isMotionEnd(self)) {
            goto to_1_0;
        }
        return;
    case 1: h_82baf8(self, 1); return;
    case 2: h_82baf8(self, 0); return;
    case 3: h_82bc74(self, 0); return;
    case 4:                                       /* 0x831f34 */
        if (STEP(self) == 0) {
            dah_begin(self);
            setTargetMode(self, 0);
            setMotion(self, 54, 20.0f, 0.0f);
            dah_attack(self, 0, 20, 0);
            dah_attack(self, 1, 21, 0);
        } else if (STEP(self) == 1 && isMotionEnd(self)) {
            goto to_1_0;
        }
        return;
    case 5:                                       /* 0x831fd8 */
        if (STEP(self) == 0) {
            dah_begin(self);
            setTargetMode(self, 0);
            setMotion(self, 55, 20.0f, 0.0f);
        } else if (STEP(self) == 1 && isMotionEnd(self)) {
            dah_end(self);
        }
        return;
    case 6:                                       /* 0x832034 */
        if (STEP(self) == 0) {
            dah_begin(self);
            setTargetMode(self, 0);
            setMotion(self, 568, 30.0f, 0.0f);
        } else if (STEP(self) == 1) {
            if (atFrame(self, 270.0f)) dah_835cf8_post(self, 120.0f);
            if (isMotionEnd(self)) dah_end(self);
        }
        return;
    case 7: h_82bc74(self, 1); return;
    }
    return;                                       /* 1.8..: 4U returns */
to_1_0:                                           /* 0x831f5c */
    setTargetMode(self, 0);
    setActionW(self, 1, 0);
    thinkRequest(self, 0);
}

/* ================= cat 2: 0x83144c (C) ================= */
/* attack windows of the swim motions: attackEx(slot, index, 3) [0x933144] or attackFlag(slot) [0x90f934] at a frame,
 * in 4U order */
typedef struct { float frame; uint8_t slot, index, reset; } swim_ev;
static const swim_ev k_ev51[] = {   /* 0x82a3a4 / 0x82a88c (literals 0x82a5dc.. / 0x82aadc..) */
    {600.0f, 0, 14, 0}, {780.0f, 0, 0, 1}, {70.0f, 0, 15, 0}, {178.0f, 0, 0, 1}, {1210.0f, 0, 15, 0},
    {668.0f, 1, 12, 0}, {804.0f, 1, 0, 1}, {112.0f, 1, 13, 0}, {170.0f, 1, 0, 1}, {1316.0f, 1, 13, 0},
};
static const swim_ev k_ev53[] = {   /* 0x82a60c / 0x82ab0c (literals 0x82a860.. / 0x82ad78..) */
    {590.0f, 0, 18, 0}, {780.0f, 0, 0, 1}, {70.0f, 0, 19, 0}, {172.0f, 0, 0, 1}, {1200.0f, 0, 19, 0},
    {680.0f, 1, 16, 0}, {806.0f, 1, 0, 1}, {98.0f, 1, 17, 0}, {172.0f, 1, 0, 1}, {1310.0f, 1, 17, 0},
};

/* motion 51 / 53 toward the armed target: step 0 motion (100, 0) + setStopDist(0, 0.0) [0x92dc88]; step 1 the
 * windows, then the end on inRange(0, 1) [0x92dd04] (2.2 / 2.3 also on the motion end): 2.0 / 2.2 vcall vt+0x164,
 * 2.1 / 2.3 setTargetMode(0) + setActionW(1, 0) + thinkRequest(0) */
static void swim(void *self, uint32_t motion, const swim_ev *ev, uint32_t motion_end, uint32_t to_1_0)
{
    if (STEP(self) == 0) {
        dah_begin(self);
        setTargetMode(self, 0);
        setMotion(self, motion, 100.0f, 0.0f);
        setStopDist(self, 0, 0, 0.0f);
        return;
    }
    if (STEP(self) != 1) return;
    for (uint32_t i = 0; i < 10; i++)
        if (atFrame(self, ev[i].frame)) {
            if (ev[i].reset) attackFlag(self, ev[i].slot);
            else dah_attack(self, ev[i].slot, ev[i].index, 3);
        }
    if (!((motion_end && isMotionEnd(self)) || inRange(self, 0, 1))) return;
    if (!to_1_0) {
        dah_end(self);
        return;
    }
    setTargetMode(self, 0);
    setActionW(self, 1, 0);
    thinkRequest(self, 0);
}

void dah_cat2(void *self, uint32_t num)
{
    switch (num) {
    case 0: swim(self, 51, k_ev51, 0, 0); return;   /* 0x82a3a4 */
    case 1: swim(self, 53, k_ev53, 0, 1); return;   /* 0x82a60c */
    case 2: swim(self, 51, k_ev51, 1, 0); return;   /* 0x82a88c */
    case 3: swim(self, 53, k_ev53, 1, 1); return;   /* 0x82ab0c */
    case 4:                                          /* 0x8314ac */
        if (STEP(self) == 0) {
            dah_begin(self);
            setTargetMode(self, 0);
            setMotion(self, 54, 20.0f, 0.0f);
            dah_attack(self, 0, 20, 0);
            dah_attack(self, 1, 21, 0);
        } else if (STEP(self) == 1) {
            if (isMotionEnd(self)) {
                STEP(self)++;
                setMotionEx(self, 55, 1, 20.0f, 0.0f);
            }
        } else if (STEP(self) == 2 && isMotionEnd(self)) {
            dah_end(self);
        }
        return;
    }
    /* 2.5..: 4U returns */
}

/* ================= cat 3: 0x829884 (r1 = 0..4) (C) ================= */
/* 4U curves {key, value} (0xaac930 format), read by 0x922288 at the motion frame * layer speed */
static const float k_c3_y[] = {   /* 0xfe9624: vertical (vertAccel steps 1 / 2 / 4, W+356 in step 3) */
    0.0f, 0.0f, 100.0f, -0.5f, 340.0f, 2.0f, 420.0f, -10.0f, 540.0f, -30.0f, 590.0f, 0.0f, 640.0f, 80.0f,
    720.0f, 30.0f, 815.0f, 0.0f, 900.0f, -26.0f, 960.0f, -48.0f, 1040.0f, -20.0f, 1100.0f, -20.0f, -1.0f, 0.0f};
static const float k_c3_x[] = {   /* 0xfe9694: W+352 (negated for r1 = 1 / 4) */
    0.0f, 0.0f, 100.0f, 0.0f, 340.0f, 0.0f, 420.0f, 0.0f, 540.0f, 0.0f, 590.0f, -8.7f, 640.0f, 7.0f,
    720.0f, 28.0f, 815.0f, 24.0f, 900.0f, 27.0f, 960.0f, 26.0f, 1040.0f, 8.0f, 1100.0f, 0.0f, -1.0f, 0.0f};
static const float k_c3_z[] = {   /* 0xfe9704: W+360 */
    0.0f, 0.0f, 100.0f, -5.0f, 340.0f, -13.0f, 420.0f, -18.0f, 540.0f, 0.0f, 590.0f, 73.0f, 640.0f, 32.0f,
    720.0f, 13.0f, 815.0f, 6.0f, 900.0f, 6.5f, 960.0f, 5.0f, 1040.0f, 1.0f, 1100.0f, 0.0f, -1.0f, 0.0f};

/* the r1 jump tables 0x829a9c / 0x829c0c / 0x829cd8 / 0x829dcc: 0 / 2 / 3 -> +, 1 / 4 -> - */
static void c3_vel_x(void *self, uint32_t r1)
{
    if (r1 >= 5) return;
    float v = dah_curve_motion(self, k_c3_x);
    VEL(self)[0] = (r1 == 1 || r1 == 4) ? -v : v;
}

void dah_h_829884(void *self, uint32_t r1, uint32_t r2)
{
    (void)r2;
    sleepFlagA(self);                             /* 0x922cd8 */
    sleepFlagB(self);                             /* 0x93c6c8 */
    float y;
    switch (STEP(self)) {
    case 0:                                       /* 0x8298dc */
        if (r1 == 2 || r1 == 4) {                 /* 0x829964 */
            dah_begin(self);
            STEP(self) = 2;
            setTargetMode(self, 4);
            setMotion(self, r1 == 2 ? 4 : 8, 0.0f, 570.0f);
            POS(self)[0] = r1 == 2 ? 3295.0f : -3295.0f;
            POS(self)[2] = 5907.0f;
            vertSet(self, -2553.0f);
            stopMove(self);
            if (FIELD(uint8_t, self, EN_AREA_B) == playerArea()) cam7(self, r1 == 2 ? 8 : 10, 255, 0, 0.0f);
            return;
        }
        if (r1 == 3) {                            /* 0x829a28 */
            dah_begin(self);
            STEP(self) = 2;
            setTargetMode(self, 4);
            setMotion(self, 4, 0.0f, 570.0f);
            POS(self)[0] = 5000.0f;
            POS(self)[2] = -3000.0f;
            vertSet(self, -2553.0f);
            stopMove(self);
            return;
        }
        dah_begin(self);                          /* r1 0 / 1 (and others) */
        setTargetMode(self, 4);
        setMotionEx(self, r1 == 0 ? 4 : 8, 1, 100.0f, 0.0f);
        vertSet(self, 630.0f);
        stopMove(self);
        return;
    case 1:                                       /* 0x829a80: rising out of the sand */
        y = dah_curve_motion(self, k_c3_y);
        c3_vel_x(self, r1);
        VEL(self)[2] = dah_curve_motion(self, k_c3_z);
        vertAccel(self, y);
        rotateVel(self, ANGLES(self), 0);
        if (VSPEED(self) < 0.0f) STEP(self)++;
        return;
    case 2:                                       /* 0x829b3c */
        if (FIELD(uint8_t, self, EN_AREA_B) == playerArea() && atFrame(self, 570.0f)) {
            if (r1 == 0) cam7(self, 8, 255, 0, 0.0f);
            else if (r1 == 1) cam7(self, 10, 255, 0, 0.0f);
        }
        y = dah_curve_motion(self, k_c3_y);
        c3_vel_x(self, r1);
        VEL(self)[2] = dah_curve_motion(self, k_c3_z);
        vertAccel(self, y);
        rotateVel(self, ANGLES(self), 0);
        if (VSPEED(self) < 0.0f) return;
        STEP(self)++;
        surfaceSnap(self, 0);                     /* 0x94283c(this, 0) */
        vertSet(self, 0.0f);
        VEL(self)[1] = 0.0f;
        return;
    case 3:                                       /* 0x829ccc: on the surface until grounded */
        c3_vel_x(self, r1);
        VEL(self)[1] = dah_curve_motion(self, k_c3_y);
        VEL(self)[2] = dah_curve_motion(self, k_c3_z);
        rotateVel(self, ANGLES(self), 0);
        if (!onGround(self, 0.0f)) return;
        STEP(self)++;
        vertSet(self, POS(self)[1] - FIELD(float, REC(self), REC_GROUND_Y));   /* W+412 - W+1572 */
        setTargetMode(self, 4);
        return;
    case 4:                                       /* 0x829db0 */
        y = dah_curve_motion(self, k_c3_y);
        c3_vel_x(self, r1);
        VEL(self)[2] = dah_curve_motion(self, k_c3_z);
        vertAccel(self, y);
        rotateVel(self, ANGLES(self), 0);
        if (!isMotionEnd(self)) return;
        vertSet(self, -2200.0f);                  /* 0x829e98 (emd word 31 holds the same -2200) */
        setTargetMode(self, 4);
        setActionW(self, 6, 9);                   /* 0x935ac8 */
        thinkRequest(self, 0);                    /* 0x927730 */
        return;
    }
}

/* ================= 13.3: 0x829e9c (C) ================= */
void dah_h_829e9c(void *self, uint32_t r1, uint32_t r2)
{
    (void)r1; (void)r2;
    static uint32_t s_n;
    sleepFlagA(self);
    sleepFlagB(self);
    if (STEP(self) == 0) {                        /* 0x829ee8 */
        restReset(self, 0);                       /* 0x93a6b8(this, 0) */
        STEP2(self) = (uint8_t)cam5(self, 4);     /* W+0x146 = 0x93def0(this, 4, 255, 0.0) */
        dah_begin(self);
        setTargetMode(self, 0);
        setMotion(self, 56, 0.0f, 0.0f);
        setMotionSpeed(self, 1.0f);               /* 0x922c78 */
        float *p = POS(self), *w = &FIELD(float, REC(self), REC_WARP);
        p[0] = 1854.0f; p[1] = 0.0f; p[2] = 0.0f;
        uint32_t *a = &FIELD(uint32_t, REC(self), REC_ANGLES);
        a[0] = 0; a[1] = 0x3dde;                  /* W+424 / W+428 (yaw) */
        a[2] = 0;                                 /* W+0x1b0 */
        w[0] = p[0]; w[1] = p[1]; w[2] = p[2]; w[3] = 0.0f;   /* W+0x150 = the position, W+0x15c = 0.0 */
        vertSet(self, 0.0f);
        return;
    }
    if (STEP(self) != 1) {
        if (++s_n <= 2) logf("dahport: %x 13.3 step %u: 4U does nothing here (no end; OPEN)", (uint32_t)self, STEP(self));
        return;
    }
    if (STEP2(self) == 1) {                       /* 0x829fb4 */
        if (atFrame(self, 240.0f)) STEP2(self) = (uint8_t)cam5(self, 5);
        if (atFrame(self, 680.0f)) STEP2(self) = (uint8_t)cam5(self, 6);
        if (atFrame(self, 1000.0f)) STEP2(self) = (uint8_t)cam5(self, 7);
    }
    if (!isMotionEnd(self)) return;               /* 0x82a050 */
    STEP(self)++;
    setTargetMode(self, 4);
    setMotion(self, 1, 0.0f, 0.0f);
    vertSet(self, sleepHeight(self));             /* 0x93e7b4's s0 into 0x916140 (as Black Diablos' 6/0) */
    camEventEnd(self, 1);                         /* 0x93deb0(this, 1) */
}

/* ================= 11.0 / 13.4: 0x82a0e4 (C) ================= */
void dah_h_82a0e4(void *self, uint32_t r1, uint32_t r2)
{
    (void)r1; (void)r2;
    static uint32_t s_n;
    if (STEP(self) == 0) {                        /* 0x82a1d4 */
        dah_begin(self);
        setTargetMode(self, 0);
        setMotion(self, 821, 30.0f, 0.0f);
        YAW(self) = 0x4000;
        return;
    }
    if (STEP(self) != 1) return;                  /* step 2: 4U does nothing (no end) */
    spinWindow(self, 0xffffd000u, 110.0f, 250.0f);   /* yaw -0x3000 over frames 110..250 */
    if (!isMotionEnd(self)) return;
    dah_records_release(self);                    /* 0x82a144: 0x926014 per record, W[i] = -1, W[12 + i] = 255 */
    *dah_state_word(self) = 0;                    /* W+0x7a14 = 0 */
    dah_carve_points(self);                       /* 0x926044(this, k, 5, 0) for k 0 / 1, result not kept */
    if (++s_n <= 4) logf("dahport: %x 11.0 / 13.4 end (%u/%u)", (uint32_t)self, FIELD(uint8_t, self, EN_ACT_CAT),
                         FIELD(uint8_t, self, EN_ACT_NUM));
    STEP(self)++;
}
