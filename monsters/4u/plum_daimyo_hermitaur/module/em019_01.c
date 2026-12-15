/* em019_01.c: Plum Daimyo Hermitaur (GU Daimyo Hermitaur variant 1, ID 0x113): what its 4U code does differently from
 * GU's Daimyo Hermitaur class uEm019_00 (prefix "pdport:"). C = confirmed in code, S = strong, G = guess. 4U = MH4U v1.1,
 * GU = MHGU 1.4. The 4U facts: notes/study-4u.md items 1 / 3 / 4; the plan: notes/plan.md "Module work".
 *
 * 4U runs Plum (em 108) in Daimyo Hermitaur's class uEm107 (C). GU's uEm019_00 kept four of 4U's em-108 branches as
 * variant-1 tests (speed, jump, homing step, turn pick: nothing to do, C). The four it lost, each gated on ID 0x113 so
 * GU's Daimyo Hermitaur (0x13) and Stonefist (0x413) run GU's code unchanged:
 * 1. The slam (C): 4U slot 48 0x9034c0 arms attack(0, 50, 16) at frame 30 of motion 0x21a for em 108 (0x903990;
 *    Daimyo 37). GU's slot 130 twin (0xdb83ec, its block 0xdb8898..0xdb88d8) arms 0x40d for variant 4, else 37 with
 *    the same frame test (0xb0a24 at 30.0) and param 16. The pick is a conditional pair (`movweq r2, #0x40d; movne r2,
 *    #37`, flags from `cmp r0, #4`), which a hook cannot displace, so the hook sits before it, at 0xdb88b8 (`ldrb r0,
 *    [r5]; mov r1, #0`, past the frame test; r4 = this): for Plum it arms attackEx(this, 0, 50, 16) itself and leaves
 *    by MID_EXIT 0xdb88d8 (the block's `pop`). Record 50 is in its own attackdata (manifest field 26: GU record 37 with
 *    4U's byte 25, notes/plan.md).
 * 2. The eating cost (C for 4U, S for the twin): 4U 0x8fce5c step 2 calls 0x93bac0(this, 1, cost) with 20 for em 108
 *    (0x8fcf4c; Daimyo 30). GU's twin step 0xdba428 calls 0x9cf7c(this, 1) at 0xdba494, which takes the cost from the
 *    species record [this+0x75f0]+196 (Black Diablos' lesson). Hooks before the call (0xdba48c, `mov r0, r4; mov r1,
 *    #1`) and after it (0xdba498, `ldr r0, [r6]; vmov.f32 s0, #1.0`) put 20.0 in for its call only (Purple Gypceros'
 *    em009_01.c pattern).
 * 3. The parts states (C): slot 132 0xdb997c reads the variant into r6 (0xdb99b8 `ldrb r6, [r4, r0]`, r0 = 0xb5f5) and
 *    at 0xdb99f8 sends every variant but 0 down 0xdb9a00 (states up to 11, Stonefist's record offsets); 4U em108 runs
 *    Daimyo's parts code (slots 39 / 40 test the family only) and its arc carries GU em019_00's 8 states. Hook at
 *    0xdb99b4 (`mov r10, r4; ldrb r6, [r4, r0]`): for Plum r0 points the load at a zero byte, so it takes variant 0's
 *    path 0xdb9b90 (G-rank Crimson Fatalis' em013_06_alias.c shot_c pattern).
 * 4. The G shell kind (C for the GU code, S for the 4U kind 22 / 23 <-> GU kind 0 / 1 pairing): 4U 0x900bf8 posts
 *    uShell016 kind 22, or 23 at quest rank >= 5, for both species. GU's twin 0xdbcc00 writes field +8 = 1 only for
 *    variant 0 at rank >= 5 (0xdbccd4..0xdbccf8), else 0. Hook at 0xdbccd8 (`ldrb r0, [r4, r0]; cmp r0, #0`): for
 *    Plum the variant load reads a zero byte, so GU's own rank test picks the kind.
 * Not here (C, notes/plan.md): its frenzy (module/frenzy.c rows, START_ROW(0x113, em107); its body animation
 * 'Normal_to_VirusLv1' / 'VirusLv1_to_Normal', the lilac flash, is the frenzy look's transition that frenzy.c plays by
 * name), shells / sounds / effects (em108.arc ships em107's), slot 118 (variant 4 only).
 * Multiplayer: every machine runs GU's class code, so every machine runs these hooks, as GU's own branches. */
#include <stdint.h>
#include "game.h"
#include "util.h"
#include "alloc.h"
#include "port.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR };

static const uint8_t k_variant0 = 0;    /* the byte the variant loads of 3 / 4 read for Plum */

static int ours(const void *self)
{
    return self && FIELD(uint16_t, self, EN_ID) == PLUM_DAIMYO_HERMITAUR_EM_ID;
}

static void note(const char *what)
{
    static uint32_t s_n, s_quest;
    if (port_quest_id() != s_quest) { s_quest = port_quest_id(); s_n = 0; }
    if (s_n++ < 40) logf("pdport: %s", what);
}

/* ---- 1. the slam (hook em019_01_slam 0xdb88b8, MID_EXIT 0xdb88d8; r4 = this) */
#define SLAM_ATTACK_4U  50u     /* 4U 0x903990: attack(0, 50, 16) for em 108 */
#define SLAM_PARAM      16u

int em019_01_slam_c(uint32_t *regs)
{
    void *self = (void *)regs[R4];
    if (!ours(self)) return 0;
    attackEx(self, 0, SLAM_ATTACK_4U, SLAM_PARAM);
    note("slam 0x21a frame 30: attack 50 (4U 0x903990; GU's 37)");
    return 1;
}

/* ---- 2. the eating cost (hooks em019_01_eat_pre 0xdba48c / em019_01_eat_post 0xdba498; r4 = this) */
#define EN_COSTREC  0x75f0      /* the species record pointer: the eating cost float at +196 */
#define COST_OFF    196
#define COST_4U     20.0f       /* 4U 0x8fcf4c: em 108 (30 for em 107) */
static float *s_cost;
static float s_cost_gu;

int em019_01_eat_pre_c(uint32_t *regs)
{
    static uint32_t s_lines;
    void *self = (void *)regs[R4];
    uint8_t *rec;
    if (!ours(self) || !(rec = FIELD(uint8_t *, self, EN_COSTREC))) return 0;
    s_cost = &FIELD(float, rec, COST_OFF);
    s_cost_gu = *s_cost;
    *s_cost = COST_4U;
    if (++s_lines <= 6) logf("pdport: eat cost %d -> %d (4U 0x8fcf4c)", (int)s_cost_gu, (int)COST_4U);
    return 0;
}

int em019_01_eat_post_c(uint32_t *regs)
{
    (void)regs;
    if (s_cost) {
        *s_cost = s_cost_gu;
        s_cost = 0;
    }
    return 0;
}

/* ---- 3. the parts states (hook em019_01_parts 0xdb99b4: r4 = this, r0 = 0xb5f5 before `ldrb r6, [r4, r0]`) */
int em019_01_parts_c(uint32_t *regs)
{
    if (!ours((void *)regs[R4])) return 0;
    regs[R0] = (uint32_t)&k_variant0 - regs[R4];
    return 0;
}

/* ---- 4. the G shell kind (hook em019_01_gkind 0xdbccd8: r4 = this, r0 = 0xb5f5 before `ldrb r0, [r4, r0]`) */
int em019_01_gkind_c(uint32_t *regs)
{
    if (!ours((void *)regs[R4])) return 0;
    regs[R0] = (uint32_t)&k_variant0 - regs[R4];
    note("uShell016 post: variant 0's kind pick (rank >= 5 -> kind 1, 4U 23)");
    return 0;
}
