/* em007_02.c: Black Diablos (GU Diablos variant 2, ID 0x207): what his 4U code does differently from GU's Diablos class
 * uEm007_00, and his log (prefix "bdport:"). notes/plan.md "Phase 1"; C = confirmed in code, S = strong, G = guess.
 *
 * 4U runs him on Diablos' class uEm099 (C): its species tests are `em == 99` (Diablos) at three sites, he takes the other
 * branch at each. GU's class tests the variant: 4 (Bloodbath) almost everywhere, 0 at four sites, other variants none.
 *
 * 1. Variant 0's branch where GU's code is 4U's shared code (variant aliases, the G-rank Crimson Fatalis way, its
 *    em013_06_alias.c: the load's offset pointed at a byte holding 0, so the variant register and the pointer the
 *    function re-reads it through hold 0; C: those registers are read nowhere else in the three functions):
 *      slot 132 0xd39fc8 at d39fd8 (`ldrb r0, [r8, r0]!`, r8 = r4 = this): the parts states. Variants other than 0 / 4
 *        leave at once, so his horn breaks, back and tail cut and closed eyes never showed (Monoblos' em007_01_mat.c
 *        has the same cause). His 4U visibility rows are 4U Diablos' (C, build_em007_02_arc.py parts_xfs), so GU's
 *        variant-0 states are his.
 *      slot 119 0xd359b0 at d359c0 (`ldrb r0, [r5, r0]!`, r5 = r4 = this): with both horns broken (0xd35d1c >= 2) GU
 *        sets record +0x3b4 bit 1 for variant 0 only; 4U has no species test there (C).
 *      slot 86 0xd483f8 at d48404 (`ldrb r0, [r4, r0]`): shell family preload 112 (variant 0; 4 loads 113 / 114, other
 *        variants none); 4U loads the family's resources with no species test (S).
 *    Slot 118's `em == 7 and variant == 0` block (0xd34e0c) stays: it is the twin of 4U's em 99 / 119 test 0x8cc7f0
 *    (size check -> setAttackId(1)), which 4U's em 100 skips too (C).
 * 2. His eating cost (C): 1/5 (4U 0x8ccd94, motions 0x12 / 0x13 / 0x14) calls 0x93bac0(this, 1, cost) with 30 for em 99
 *    and 20 for him (0x8cce90); GU's d3a994 calls 0x9cf7c(this, 1) at d3aa28, which takes the cost from the record
 *    [this+0x75f0]+196 (Black Gravios' em005_01_fx.c: the record is shared with the species). Hooks before the call
 *    (d3aa20) and after it (d3aa2c) put 20.0 in for his call only.
 * 3. 2/17, his charge that dives into the sand (4U 0x8cbbc4(0, 0, 0), dispatcher 0x8d1594 case 17), which GU's dispatcher
 *    ends at once (0xca10c): ported below, run from the slot-125 hook (Monoblos' em007_01_act_c calls em007_02_act for
 *    his ID: one hook per site). Its last step is 4U's 6/0 last step (0x8d04cc step 2), whose GU twin d3e74c gives
 *    every callee (C: the same calls in the same order). */
#include <stdint.h>
#include "game.h"
#include "util.h"
#include "alloc.h"
#include "port.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR };

#define REC(self)    FIELD(uint8_t *, self, EN_RECORD)
#define WORK(self)   FIELD(uint8_t *, self, EN_WORK)
#define EN_VARIANT   (EN_ID + 5)
#define EN_AREA      0x1054      /* u8 current area */
#define EN_SCRIPT    0x72fc      /* u8 group, u8 script of the running AI script (Monoblos' em007_01_diag.c) */
#define REC_TIMER    0x1bc       /* float action timer [4U W+468] (Monoblos' em007_01.h) */
#define MAX_LINES    3000u

static int ours(const void *self)
{
    return self && FIELD(uint16_t, self, EN_ID) == BLACK_DIABLOS_EM_ID;
}

/* ---- 1. variant aliases (hooks: em007_02_parts 0xd39fd8, em007_02_horns 0xd359c0, em007_02_preload 0xd48404) */
static const uint8_t k_variant0 = 0;

static void alias_note(const char *site)
{
    static uint32_t s_n;
    if (++s_n <= 12) logf("bdport: variant 2 takes variant 0's branch at %s", site);
}

/* r0 = 0xb5f5 (the variant's offset), the base register = this (regs[base]); after the displaced load the variant
 * register holds 0 and (writeback) the base points at k_variant0 */
static int alias(uint32_t *regs, uint32_t base, const char *site)
{
    if (!ours((void *)regs[base]) || regs[R0] != 0xb5f5) return 0;
    regs[R0] = (uint32_t)(uintptr_t)&k_variant0 - regs[base];
    alias_note(site);
    return 0;
}

int em007_02_parts_c(uint32_t *regs)   { return alias(regs, R4, "slot 132 (parts states)"); }  /* r8 = r4 here */
int em007_02_horns_c(uint32_t *regs)   { return alias(regs, R5, "slot 119 (broken horns)"); }
int em007_02_preload_c(uint32_t *regs) { return alias(regs, R4, "slot 86 (shell preload 112)"); }

/* ---- 2. the eating cost (hooks: em007_02_eat_pre 0xd3aa20, em007_02_eat_post 0xd3aa2c; r4 = this) */
#define EN_COSTREC  0x75f0      /* record pointer: 1/5's cost float at +196 (Black Gravios' em005_01_fx.c) */
#define COST_OFF    196
#define COST_4U     20.0f       /* 4U 0x8cce98: em 100 (30 for em 99 at 0x8ccf04) */
static float *s_cost;
static float s_cost_gu;

int em007_02_eat_pre_c(uint32_t *regs)
{
    static uint32_t s_lines;
    void *self = (void *)regs[R4];
    uint8_t *rec;
    if (!ours(self) || !(rec = FIELD(uint8_t *, self, EN_COSTREC))) return 0;
    s_cost = &FIELD(float, rec, COST_OFF);
    s_cost_gu = *s_cost;
    *s_cost = COST_4U;
    if (++s_lines <= 4)
        logf("bdport: eat 1/5 cost %d -> %d (4U 0x8cce90)", (int)s_cost_gu, (int)COST_4U);
    return 0;
}

int em007_02_eat_post_c(uint32_t *regs)
{
    (void)regs;
    if (s_cost) {
        *s_cost = s_cost_gu;
        s_cost = 0;
    }
    return 0;
}

/* ---- 3. 2/17: 4U 0x8cbbc4 (r1 = 0: no sand bursts, 0x8d607c is not called), literal (4U literals 0x8cbe60..0x8cbe7c).
 * GU callees (game.h / Monoblos' em007_01.h): setTargetMode 0xbc8b0 [0x9167ec], setMotion 0xaff40 [0x94e350],
 * attackEx 0x7dc2c [0x933144], setStopDist 0x78b88 [0x92dc88], inRange 0x78c34 = the run steering [0x92dd04],
 * timerDown 0x72128 [0xb0709c], motionCheck 0xb0a24 [0x91ab1c], isMotionEnd 0xb0a84 [0xb05df4], sleepFlagA / B
 * 0x7fcbc / 0xc0410 [0x922cd8 / 0x93c6c8]; class work [this+0xcac0] = 4U [this+0x8d88] (C: GU d3e800 / 4U 0x8d0514).
 * The end, 4U 0x942d4c / 0x93e7b4 / 0x916140 / 0x911ad0 = GU 0xc0424 / 0xbf6e8 / 0xbf7bc / vt+0x3e8 (C: GU 6/0 d3e888..
 * d3e8b0 = 4U 6/0 0x8d0704..0x8d0734). */
typedef void (*self_t)(void *self);
typedef float (*self_f_t)(void *self);
typedef void (*self_set_f_t)(void *self, float v);
#define digEndA   FN(self_t, 0xc0424)    /* [0x942d4c] */
#define sleepHeight FN(self_f_t, 0xbf6e8)     /* [0x93e7b4] -> s0 = [0x7135c(this)]+16 (C: bf6f0; Monoblos' name) */
#define vertSet   FN(self_set_f_t, 0xbf7bc)   /* [0x916140] (this, v): rec+0x5c = v, rec+0x1b9 = 1 (C: bf7c4; GU's
                                               * d3e894..d3e89c and 4U 0x8d0714..0x8d0720 pass sleepHeight's s0 on) */
#define SLOT_DIG_END 250                 /* vt+0x3e8 [0x911ad0, tail call] */

static void cwork_flag(void *self)       /* 4U [this+0x8d88]+8 = 1 */
{
    WORK(self)[8] = 1;
}

static void bd_2_17(void *self)
{
    uint8_t *rec = REC(self);
    switch (rec[REC_STEP0]) {
    case 0:
        rec[REC_STEP0] = 1;
        setTargetMode(self, 0);
        setMotion(self, 0x20f, 6.0f, 0.0f);
        attackEx(self, 0, 4, 139);
        setStopDist(self, 0, 0, 0.0f);
        FIELD(float, rec, REC_TIMER) = 150.0f;
        return;
    case 1:
        inRange(self, 0, 64);
        if (!timerDown(self, &FIELD(float, rec, REC_TIMER), 1.0f)) return;
        if (!motionCheck(self, 0, 0, 118.0f, 0.0f)) return;
        rec[REC_STEP0]++;
        setMotion(self, 0x27, 4.0f, 0.0f);
        return;
    case 2:
        if (motionCheck(self, 1, 0, 20.0f, 0.0f)) {
            cwork_flag(self);
            sleepFlagA(self);
            sleepFlagB(self);
            setTargetMode(self, 4);
        }
        if (isMotionEnd(self)) {
            rec[REC_STEP0]++;
            setMotion(self, 0x18, 0.0f, 46.0f);
        }
        return;
    case 3:
        cwork_flag(self);
        sleepFlagA(self);
        sleepFlagB(self);
        if (!isMotionEnd(self)) return;
        digEndA(self);
        vertSet(self, sleepHeight(self));
        VCALL0(self, SLOT_DIG_END);
        return;
    default:
        return;
    }
}

/* GU slot 125's common tail 0xd35f9c (C; Monoblos' gu_tail, em007_01_moves.c), after the handler as in GU */
typedef int (*isAction_t)(void *self, uint32_t cat, uint32_t num);
#define isAction    FN(isAction_t, 0x6ff44)
typedef int (*selfInt_t)(void *self);
#define slowState   FN(selfInt_t, 0x816d0)
#define GU_DT       (*(float *)(**(uint8_t ***)MAIN(0x1838d84) + 104))
static void gu_tail(void *self)
{
    uint8_t *p = WORK(self);
    if (isAction(self, 7, 7) == 1) {
        if (p[9] == 0) p[9] = 1;
    } else if (FIELD(uint8_t, self, EN_ACT_CAT) != 0 && p[9] == 1) {
        p[9] = 0;
    }
    {   /* variant 2 is not 4: GU's cooldown limit by work+10 and the slow state */
        float a, b;
        if (p[10] >= 3) p[10] = 2;
        if (p[10] == 2) { a = 600.0f; b = 300.0f; }
        else if (p[10] == 1) { a = 900.0f; b = 600.0f; }
        else { a = 1200.0f; b = 900.0f; }
        FIELD(float, p, 16) = slowState(self) ? a : b;
    }
    if (p[8] == 1) {
        FIELD(float, p, 12) = 0.0f;
    } else {
        float t = FIELD(float, p, 12) + GU_DT;
        FIELD(float, p, 12) = t;
        if (t > FIELD(float, p, 16)) FIELD(float, p, 12) = FIELD(float, p, 16);
    }
}

/* ---- the log: the first Black Diablos of each quest, each new action (with its AI script) and motion */
static void diag(void *self)
{
    static void *s_self, *s_dead;
    static uint32_t s_act, s_mot, s_lines, s_quest;
    uint8_t *rec = REC(self);
    uint32_t act, mot;
    if (port_quest_id() != s_quest) {
        s_quest = port_quest_id();
        s_self = s_dead = 0;
        s_lines = 0;
    }
#ifdef BD_TEST_HP_PCT
    {   /* test builds (GOG_DEFINES=BD_TEST_HP_PCT=n): each Black Diablos starts at n % of his max HP once */
        static void *s_hp_set;
        int32_t hp = FIELD(int32_t, rec, REC_HP), mx = FIELD(int32_t, rec, REC_HP + 4);
        if (s_hp_set != self && mx > 0 && hp == mx) {
            s_hp_set = self;
            FIELD(int32_t, rec, REC_HP) = mx * BD_TEST_HP_PCT / 100;
            logf("bdport: em007_02 test HP %d / %d", mx * BD_TEST_HP_PCT / 100, mx);
        }
    }
#endif
    if (s_lines >= MAX_LINES) return;
    if (!s_self) {
        s_self = self;
        s_act = s_mot = ~0u;
        s_lines++;
        logf("bdport: em007_02 %x first dispatch, variant %u, index %u, quest %u, hp %d", (uint32_t)(uintptr_t)self,
             FIELD(uint8_t, self, EN_VARIANT), FIELD(uint8_t, self, EN_ID + 6), s_quest, FIELD(int32_t, rec, REC_HP + 4));
    }
    if (self != s_self) return;
    act = (uint32_t)FIELD(uint8_t, self, EN_ACT_CAT) << 8 | FIELD(uint8_t, self, EN_ACT_NUM);
    mot = curMotion(self);
    if (s_dead != self && FIELD(int32_t, rec, REC_HP) <= 0) {
        s_dead = self;
        s_lines++;
        logf("bdport: em007_02 HP 0 in action %u/%u (motion %x) area %u", act >> 8, act & 0xff, mot,
             FIELD(uint8_t, self, EN_AREA));
    }
    if (act != s_act) {
        int32_t hp = FIELD(int32_t, rec, REC_HP), mx = FIELD(int32_t, rec, REC_HP + 4);
        s_lines++;
        logf("bdport: em007_02 action %u/%u (motion %x) area %u tm %u rage %u hp %d%% script g%u s%u", act >> 8,
             act & 0xff, mot, FIELD(uint8_t, self, EN_AREA), rec[0x1ba], rec[0x518], mx > 0 ? hp * 100 / mx : 0,
             FIELD(uint8_t, self, EN_SCRIPT), FIELD(uint8_t, self, EN_SCRIPT + 1));
    } else if (mot != s_mot) {
        s_lines++;
        logf("bdport: em007_02 motion %x (action %u/%u)", mot, act >> 8, act & 0xff);
    }
    s_act = act;
    s_mot = mot;
}

/* 2/17 in GU slot 125's frame, for him and for Apex Diablos (her 4U 2/18 = 0x8cbbc4(1) = this + the Apex sand bursts
 * 0x8d607c; monsters/4u/apex/module/apex_acts.c makes her pick 2/17, Monoblos' em007_01_act_c sends it here) */
int em007_02_dive(void *self)
{
    WORK(self)[8] = 0;                                       /* GU 0xd35e70 */
    bd_2_17(self);
    gu_tail(self);
    return 1;
}

/* GU slot 125 0xd35e58 (from Monoblos' em007_01_act_c, the site's one hook): 1 = his port ran, GU's dispatch skipped */
int em007_02_act(void *self)
{
    static uint32_t s_ported;
    diag(self);
    if (FIELD(uint8_t, self, EN_ACT_CAT) != 2 || FIELD(uint8_t, self, EN_ACT_NUM) != 17) return 0;
    if (!s_ported) {
        s_ported = 1;
        logf("bdport: em007_02 4U action 2/17 (charge dive) runs its port of 4U 0x8cbbc4");
    }
    return em007_02_dive(self);
}
