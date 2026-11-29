/* em008_01.c: Blue Yian Kut-Ku (GU Yian Kut-Ku variant 1, ID 0x108): what his 4U code does differently from GU's Yian
 * Kut-Ku class uEm008_00, and his log (prefix "bkport:"). notes/plan.md "Phase 1"; C = confirmed in code, S = strong,
 * G = guess.
 *
 * 4U runs him on Yian Kut-Ku's class uEm007 (C): its species tests are `em == 8` at 0x6f26dc and `em == 7` at 0x6f0190
 * / 0x6f0334 (the other hits of tools/xref.py are switch bounds or other classes: notes/plan.md).
 * 1. 0x6f26dc in 0x6f2660 (an attack, motion window 94..114): he turns at the target with an offset of 54614 (-60
 *    degrees), Yian Kut-Ku with 0 (0x934ac8). GU's twin d50800 keeps it: its one variant read (d50924) picks 0xd556 for
 *    variant 1 (C). Nothing to do.
 * 2. His eating cost (C): 0x6f0090 and 0x6f0234 (two eating actions, motions 104 / 105 / 106) call 0x93bac0(this, 1,
 *    cost) in step 2 with 45 for em 7 and 30 for him (0x6f0190 / 0x6f0334); they are 4U's actions 1/18 / 1/21
 *    (0x6f4108 / 0x6f4118). GU Yian Kut-Ku's twins are its own 1/18 d4aa9c / 1/21 d4abfc (slot 125 d52f50 -> d4b040,
 *    table d4b068; motions 0x68 / 0x6a / 0x69, the same step layout): they call 0x9cf7c(this, 1) at d4ab10 / d4ac70,
 *    which takes the cost from the record [this+0x75f0]+196 (Black Gravios' em005_01_fx.c, Black Diablos' em007_02.c:
 *    the record is shared with the species). Hooks before each call (d4ab08 / d4ac68) and after it (d4ab14 / d4ac74)
 *    put 30.0 in for his call only. Until 2026-11-29 the hooks sat at d576b8.. in Gypceros' class uEm009_00 (ctor
 *    d56030, right after Kut-Ku's d49ee0..), whose eating actions have the same shape: Blue never got his cost (the
 *    helpers g-branch + verify-g-branch, by the slot-125 dispatch chain; porting-guide lesson). */
#include <stdint.h>
#include "game.h"
#include "util.h"
#include "alloc.h"
#include "port.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR };

static int ours(const void *self)
{
    return self && FIELD(uint16_t, self, EN_ID) == BLUE_YIAN_KUT_KU_EM_ID;
}

/* ---- 2. the eating cost (hooks: em008_01_eat_pre 0xd4ab08 / 0xd4ac68, em008_01_eat_post 0xd4ab14 / 0xd4ac74; r4 =
 * this at all four) */
#define EN_COSTREC  0x75f0      /* record pointer: the eating cost float at +196 (Black Gravios' em005_01_fx.c) */
#define COST_OFF    196
#define COST_4U     30.0f       /* 4U 0x6f0198 / 0x6f033c: em 8 (45 for em 7 at 0x6f0204 / 0x6f03a8) */
static float *s_cost;
static float s_cost_gu;

int em008_01_eat_pre_c(uint32_t *regs)
{
    static uint32_t s_lines;
    void *self = (void *)regs[R4];
    uint8_t *rec;
    if (!ours(self) || !(rec = FIELD(uint8_t *, self, EN_COSTREC))) return 0;
    s_cost = &FIELD(float, rec, COST_OFF);
    s_cost_gu = *s_cost;
    *s_cost = COST_4U;
    if (++s_lines <= 4)
        logf("bkport: eat cost %d -> %d (4U 0x6f0190 / 0x6f0334)", (int)s_cost_gu, (int)COST_4U);
    return 0;
}

int em008_01_eat_post_c(uint32_t *regs)
{
    (void)regs;
    if (s_cost) {
        *s_cost = s_cost_gu;
        s_cost = 0;
    }
    return 0;
}

/* the second eating action (1/21 d4abfc): one hook name per site */
int em008_01_eat_pre2_c(uint32_t *regs)  { return em008_01_eat_pre_c(regs); }
int em008_01_eat_post2_c(uint32_t *regs) { return em008_01_eat_post_c(regs); }

/* ---- 3. the log (no change to the game): the first Blue Yian Kut-Ku of each quest, each new action with the AI script
 * that started it, and each new motion, from GU Yian Kut-Ku's slot-125 action dispatcher d52f50 (hook em008_01_act at
 * its entry, `push {r4, lr}` / `mov r4, r0`: r0 = this). His actions come from GU's em008_00 AI table, whose variant-1
 * branches are 4U em007_cmd's em-8 scripts byte for byte (notes/plan.md Phase 0 / "G rank"): the log shows which script
 * (g0 s21 High Rank, g0 s16 G rank, ...) chose each action, as Black Diablos' "bdport" lines do (the user's test
 * question 2026-11-29: "nutzen die Monster ihr Moveset aus MH4U?"). */
#define REC(self)    FIELD(uint8_t *, self, EN_RECORD)
#define EN_AREA      0x1054      /* u8 current area (Black Diablos' em007_02.c) */
#define EN_SCRIPT    0x72fc      /* u8 group, u8 script of the running AI script (Monoblos' em007_01_diag.c) */
#define MAX_LINES    3000u

int em008_01_act_c(uint32_t *regs)
{
    static void *s_self;
    static uint32_t s_act, s_mot, s_lines, s_quest;
    void *self = (void *)regs[R0];
    uint8_t *rec;
    uint32_t act, mot;
    if (!ours(self) || !(rec = REC(self))) return 0;
    if (port_quest_id() != s_quest) {
        s_quest = port_quest_id();
        s_self = 0;
        s_lines = 0;
    }
    if (s_lines >= MAX_LINES) return 0;
    if (!s_self) {
        s_self = self;
        s_act = s_mot = ~0u;
        s_lines++;
        logf("bkport: em008_01 %x first dispatch, quest %u, hp %d", (uint32_t)(uintptr_t)self, s_quest,
             FIELD(int32_t, rec, REC_HP + 4));
    }
    if (self != s_self) return 0;
    act = (uint32_t)FIELD(uint8_t, self, EN_ACT_CAT) << 8 | FIELD(uint8_t, self, EN_ACT_NUM);
    mot = curMotion(self);
    if (act != s_act) {
        int32_t hp = FIELD(int32_t, rec, REC_HP), mx = FIELD(int32_t, rec, REC_HP + 4);
        s_lines++;
        logf("bkport: em008_01 action %u/%u (motion %x) area %u hp %d%% script g%u s%u", act >> 8, act & 0xff, mot,
             FIELD(uint8_t, self, EN_AREA), mx > 0 ? hp * 100 / mx : 0, FIELD(uint8_t, self, EN_SCRIPT),
             FIELD(uint8_t, self, EN_SCRIPT + 1));
    } else if (mot != s_mot) {
        s_lines++;
        logf("bkport: em008_01 motion %x (action %u/%u)", mot, act >> 8, act & 0xff);
    }
    s_act = act;
    s_mot = mot;
    return 0;
}
