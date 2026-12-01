/* em003_01.c: Red Khezu (GU Khezu variant 1, ID 0x103): what his 4U code does differently from GU's Khezu class
 * uEm003_00, and his log (prefix "rkport:"). notes/plan.md "Phase 1"; C = confirmed in code, S = strong, G = guess.
 *
 * 4U runs him in Khezu's class uEm036 (no uEm037 DTI, C). Its species tests (tools/xref.py 4u em 37 / em 36) and their
 * GU twins in uEm003_00 (ctor d12404, slot 125 d227d0):
 *   7/7 + 7/52 frame-180 cut, 9/1 / 9/4 attack 59, 7/54 / 7/75 motion 0x257, slot 132's material states: GU keeps them
 *   as variant tests (d1b25c, d20628, d184f8, d1d264, d216ac): nothing to do (C).
 * 1. Slot 86 d236bc preloads Khezu's five shell families (ids 101..105 into this+0xcac4..0xcad4, then 0x48c388 per
 *    family) only for em 3 variant 0 (d236d4..d236e4, conditional loads); variant 1 keeps the ctor's 0x19d and gets
 *    none, so every shot of his would be refused (the G-rank Crimson Fatalis lesson). Hook em003_01_preload at d23724,
 *    the else path's first instruction (`ldr r2, [r0]`, r0 = this+0xcac4, r4 = this), which the preload checks
 *    follow: the five ids written for him before it, as variant 0's branch writes them (C).
 * 2. His eating costs (C): 1/11 (4U 0x7f3d20, motions 30 / 31) calls 0x93bac0(this, 1, cost) with 30 for em 36 and 20
 *    for him (0x7f3d64 / 0x7f3e58); 3/82 (4U 0x7f0d20, motions 520 / 55 / 56) with 40 / 30 (0x7f0ef4 / 0x7f0e84). GU's
 *    twins d13b70 (1/11) and d181ac (3/82) call 0x9cf7c(this, 1) at d13c20 / d182d8, which takes the cost from the
 *    species record [this+0x75f0]+196 (one value for both, where 4U Khezu has two): hooks before each call (d13c18 /
 *    d182d0) and after it (d13c24 / d182dc) put his 4U value in for his call only (Blue Yian Kut-Ku's em008_01.c).
 * 3. The log (no change to the game): the first Red Khezu of each quest run (the same quest played again included:
 *    port_quest_run; his posture and ledge state start anew with it), each new action with the AI script that
 *    started it, and each new motion, from slot 125 d227d0 (hook em003_01_act at its entry, `push {r4, r5, r11, lr}`:
 *    r0 = this). His actions come from his own copy of GU's em003_00 AI table (em003_01_cmdtbl, only g1 s87 changed:
 *    point 7), whose variant-1 branches are 4U em036_cmd's em-37 bodies (op 0x92 else, C: notes/plan.md).
 * 4. His 4U Sunken Hollow stage cases (GU's 254 = 4U stage 2, which never matches: on the alias the stage byte is the
 *    host's 13): the core's hook stage_ai_case (module/stage_alias.c) makes op 0x2a read 254 for him while his map's
 *    alias runs (10549, 11256), C (notes/plan.md "Sunken Hollow AI stage cases"). The class's AI condition 3 (op 0x6f
 *    query 3 -> slot 133 d221ec, the twin of 4U 0x7fcda0) reads the stage itself: work+0x1c > 600 on 4U stage 2 area 2
 *    (and 4 area 5), else > 1200 (4U 0x7fcfa0 / 0x7fcf9c; GU d2242c / d22428 / d22424 hold the same, its cases 254 /
 *    14). work+0x1c is his time on the ceiling, not a height (C): the class's per-frame slot d13738 (4U slot 40
 *    0x7f3b20) adds the frame step to it while rec+0x1ba is 6 (to +0x18 while 5, the wall), and d12d50 (4U 0x7fbbc0)
 *    zeroes it when 3/61 or 3/86 starts; condition 3 is a "come down" test: g1 s1 then drops him (3/27, 7/69).
 *    Hook em003_01_cond3 at d22294 (the case's `ldr r0, [r4]; ldr r1, [r0, #0x9c]`, r4 = this, before the vt
 *    slot 39 call) jumps to the 254 branch d223c8 when the core's port_ai_stage gives him 254, so his alias's area 2
 *    takes 4U's 600. His g0 s9 / s21 / s29 open with it (C).
 * 5. His ceiling / wall log (in em003_01_act, no change to the game; notes/plan.md "Ceiling"): each change of his
 *    posture rec+0x1ba (0 ground, 1 in the air (S), 5 wall: 0xbc8b0 pitches him 0xC000, 6 ceiling: 0xbc8b0 makes the
 *    ceiling hit his ground, C) with the action and script that changed it, his area, the floor byte op 0x51 reads, his
 *    position, the ceiling query's answer and the wall / ceiling timers. The paths onto a wall or the ceiling are the
 *    class's own in both games (4U 0x7fb1d8 / 0x7fd034 / 0x7eff6c, GU d14e68 / d17368: 3/36, 3/66, 3/67, 7/48; 3/24,
 *    3/35, 3/91 -> 3/86, his 7/86 -> 7/88; at the area's height limit uEnemy's slot 251 0x75444 = 4U 0x955a10: 0/8),
 *    so the log tells which one a test saw.
 * 6. His entry (C unless marked; notes/plan.md "Stage reads of the class"): GU's spawn reset 0xb8c54 asks vt slot 137
 *    for the entry action in its entry case (b9158 -> b924c, then 0x75574 starts the action, S for the name), the
 *    twin of 4U's slot 54 (both write category 12 / number 0 and put y at the area's height limit + the same
 *    constant; Desert Seltas' notes/plan.md: 4U 0x7890a8 / GU 0xfc96dc). 4U's Khezu slot 54 0x7fda70
 *    reads no stage: the quest's spawn x / z stay. GU's d1360c switches on vt slot 39 and on stages 7 and 14 first
 *    puts a fixed x / z, angle and target vector of its own (14: x -1966, z 2456; GU's Khezu quests on stage 14 all
 *    spawn in area 6, scratch rk/final/gukz14.py), whatever the area. The entry case runs only for a spawn of kind 1
 *    or 5 (the switch at b9124 on the spawn kind rec+0x1a5, passed by 0x5ed44 on the unit's first frame; 0x5f3b0
 *    writes it from the spawn entry's +0x11 at 0x5f678, or 1 on other paths); a boss at the quest's start has kind 0
 *    (the quest setup 0x5fcb4 writes +0x11 = 0 at 0x5fe8c and 0x5f3b0 takes the 0x5f678 path, S), so b926c
 *    starts 0/0 without slot 137, its point and angle being the spawn entry's from the creation 0x5fa14 (C for the
 *    code; review 2026-11-30, S that every start boss takes this way: test 1's 11259, played twice, logged no entry
 *    line with this hook built in, and his first action was 2/1 in area 6). So on the Frozen Seaway (GU 14 = 4U 4)
 *    GU's point is taken only by a Khezu that enters later: 10550's second round, area 3 (350, -150), not 842 /
 *    11259's start in area 6. Hook em003_01_entry at d1361c (`ldr r0, [r4]; ldr r1, [r0, #0x9c]` before the slot-39
 *    call, r4 = this) jumps to the path of every other stage, d136d8, for him on stages 7 / 14, and since 2026-11-30
 *    also for GU's Khezu (ID 0x3) while one of his quests runs (as 4U's slot 54 for em 36; 10550's GU Khezu is the
 *    start target, so it acts only if that one ever enters anew; GU's Khezu in GU's own quests keeps GU's point).
 *    The yaw kept is the quest's (setEmMain +0x10, 4U's spawn angle since the same day:
 *    tools/build_em003_01_quest.py docstring "Spawns").
 * 7. The Sunken Hollow's ledges (log only, in em003_01_act; notes/plan.md "Ceiling", "The ledges of the Sunken
 *    Hollow"). His own AI table (manifest field 37, tools/ai_em003_01.py) is GU's with 4U's g1 s87 stage-2 case back
 *    as case 254: on every think without an area move set up, on area 2's floor 2 or area 3's floor 3 he walks to
 *    4U point 1 / 3, jumps onto the ceiling (g1 s68: 2/12, 2/14, 3/91 when AI condition 1 finds a ceiling, else 7/79
 *    / 7/78), and on the ceiling 3/92, then g1 s86's crawl toward point 0 / 2 (3/96 or 3/93: d185a8 / d16184 keep
 *    posture 6), C for the scripts; over the lower floor his ceiling AI drops him later (condition 3). The log
 *    names each start of 2/12, 2/14, 3/91 or 3/92 (in his table only g1 s68 / s52 start them, and only g1 s87 calls
 *    those, C) and each time he gets onto or off one of the two ledges while his alias runs, with the number of
 *    slot-125 calls in between (one per think frame, S). An area move set up while he stands on a ledge is GU's: a
 *    walk from there (the core's "area move of em 103 from area A floor F" line). */
#include <stdint.h>
#include "game.h"
#include "util.h"
#include "alloc.h"
#include "port.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR };

static int ours(const void *self)
{
    return self && FIELD(uint16_t, self, EN_ID) == RED_KHEZU_EM_ID;
}

/* ---- 1. the shell preload (hook em003_01_preload 0xd23724: r0 = this+0xcac4, r4 = this) */
#define SHELL_IDS    0xcac4u    /* five u32 shell family ids, ctor 0x19d = none (d12404) */
#define SHELL_NONE   0x19du
int em003_01_preload_c(uint32_t *regs)
{
    static uint32_t s_n;
    uint8_t *self = (uint8_t *)regs[R4];
    if (!ours(self) || FIELD(uint32_t, self, SHELL_IDS) != SHELL_NONE) return 0;
    for (uint32_t k = 0; k < 5; k++) FIELD(uint32_t, self, SHELL_IDS + 4 * k) = 101 + k;   /* d236e8..d2371c */
    if (++s_n <= 8) logf("rkport: shell families 101..105 preloaded (variant 0's branch of slot 86 d236bc)");
    return 0;
}

/* ---- 2. the eating costs (hooks before / after the 0x9cf7c(this, 1) calls; r4 = this) */
#define EN_COSTREC  0x75f0      /* record pointer: the eating cost float at +196 (Black Gravios' em005_01_fx.c) */
#define COST_OFF    196
static float *s_cost;
static float s_cost_gu;

static int eat_pre(uint32_t *regs, float cost, const char *what)
{
    static uint32_t s_lines;
    void *self = (void *)regs[R4];
    uint8_t *rec;
    if (!ours(self) || !(rec = FIELD(uint8_t *, self, EN_COSTREC))) return 0;
    s_cost = &FIELD(float, rec, COST_OFF);
    s_cost_gu = *s_cost;
    *s_cost = cost;
    if (++s_lines <= 6) logf("rkport: eat %s cost %d -> %d", what, (int)s_cost_gu, (int)cost);
    return 0;
}

static int eat_post(void)
{
    if (s_cost) {
        *s_cost = s_cost_gu;
        s_cost = 0;
    }
    return 0;
}

int em003_01_eat_pre_c(uint32_t *regs)   { return eat_pre(regs, 20.0f, "1/11 (4U 0x7f3e58)"); }   /* d13c18 */
int em003_01_eat_post_c(uint32_t *regs)  { (void)regs; return eat_post(); }                         /* d13c24 */
int em003_01_eat_pre2_c(uint32_t *regs)  { return eat_pre(regs, 30.0f, "3/82 (4U 0x7f0e84)"); }   /* d182d0 */
int em003_01_eat_post2_c(uint32_t *regs) { (void)regs; return eat_post(); }                         /* d182dc */

/* ---- 3. the log (hook em003_01_act at slot 125 d227d0: r0 = this) */
#define REC(self)    FIELD(uint8_t *, self, EN_RECORD)
#define EN_AREA      0x1054      /* u8 current area (Black Diablos' em007_02.c) */
#define EN_SCRIPT    0x72fc      /* u8 group, u8 script of the running AI script (Monoblos' em007_01_diag.c) */
#define MAX_LINES    3000u

/* 5. the ceiling / wall fields (C unless marked) */
#define EN_FLOOR      0x1065     /* u8 floor id: byte 5 of the ground record this+0x1060, which the ground probe
                                    0x49ba8 fills each frame (bdf58..bdfa0, S) and the cling copies from the ceiling
                                    record (bc9e4); EMC op 0x51 reads it (0x833a4); dala_ai.c "byte 5" */
#define REC_CEIL_HIT  0x944      /* u8 1 = the ceiling query rec+0x950 hit a surface above (AI condition 1, d22258) */
#define REC_CEIL_ATTR 0x958      /* u32 that hit's attribute word: bit 29 set = no cling there (d2226c) */
#define REC_CEIL_Y    0x980      /* float the ceiling's y: his y when he clings (d15aec, 3/86) */
#define WK_WALL_T     0x18       /* float work (EN_WORK) frames in posture 5 (d13738); AI condition 2: > 2400 */
#define WK_CEIL_T     0x1c       /* float frames in posture 6 (d13738); AI condition 3: > 1200 / 600 */

static const char *posture_name(uint32_t p)
{
    return p == 0 ? "ground" : p == 1 ? "air" : p == 5 ? "wall" : p == 6 ? "ceiling" : "other";
}

/* 7. the ledges of 4U's g1 s87 stage-2 case (C, 4U em036_cmd): area 2 floor 2, area 3 floor 3 */
#define STAGE_CASE_4U2 254u     /* GU's number for 4U stage 2 in his table and in d222a4 (port_ai_stage's answer) */
static uint32_t ledge_floor(uint32_t area)
{
    return area == 2 ? 2 : area == 3 ? 3 : 0;
}

static int s87_act(uint32_t act)        /* started only by g1 s68 (2/12, 2/14, 3/91) / s52 (3/92) in his table (C) */
{
    return act == 0x20c || act == 0x20e || act == 0x35b || act == 0x35c;
}

static void posture_log(void *self, uint8_t *rec, uint32_t from, uint32_t to, uint32_t act)
{
    uint8_t *wk = FIELD(uint8_t *, self, EN_WORK);
    logf("rkport: em003_01 posture %u -> %u (%s) by action %u/%u script g%u s%u, area %u floor %u, pos (%d, %d, %d), "
         "ceiling above %u attr %x y %d, frames on wall %d ceiling %d", from, to, posture_name(to), act >> 8,
         act & 0xff, FIELD(uint8_t, self, EN_SCRIPT), FIELD(uint8_t, self, EN_SCRIPT + 1),
         FIELD(uint8_t, self, EN_AREA), FIELD(uint8_t, self, EN_FLOOR), (int)FIELD(float, rec, REC_POS_X),
         (int)FIELD(float, rec, REC_POS_X + 4), (int)FIELD(float, rec, REC_POS_Z), FIELD(uint8_t, rec, REC_CEIL_HIT),
         FIELD(uint32_t, rec, REC_CEIL_ATTR), (int)FIELD(float, rec, REC_CEIL_Y),
         wk ? (int)FIELD(float, wk, WK_WALL_T) : -1, wk ? (int)FIELD(float, wk, WK_CEIL_T) : -1);
}

int em003_01_act_c(uint32_t *regs)
{
    static void *s_self;
    static uint32_t s_act, s_mot, s_post, s_lines, s_quest, s_run, s_calls, s_ledge, s_since;
    void *self = (void *)regs[R0];
    uint8_t *rec;
    uint32_t act, mot, post, area, floor, ledge;
    if (!ours(self) || !(rec = REC(self))) return 0;
    if (port_quest_id() != s_quest || port_quest_run() != s_run) {   /* a new quest, or the same one again */
        s_quest = port_quest_id();
        s_run = port_quest_run();
        s_self = 0;
        s_lines = 0;
    }
    if (s_lines >= MAX_LINES) return 0;
    if (!s_self) {
        s_self = self;
        s_act = s_mot = ~0u;
        s_post = FIELD(uint8_t, rec, REC_STATE);
        s_calls = s_ledge = s_since = 0;
        s_lines++;
        logf("rkport: em003_01 %x first dispatch, quest %u, hp %d", (uint32_t)(uintptr_t)self, s_quest,
             FIELD(int32_t, rec, REC_HP + 4));
    }
    if (self != s_self) return 0;
    act = (uint32_t)FIELD(uint8_t, self, EN_ACT_CAT) << 8 | FIELD(uint8_t, self, EN_ACT_NUM);
    mot = curMotion(self);
    post = FIELD(uint8_t, rec, REC_STATE);
    area = FIELD(uint8_t, self, EN_AREA);
    floor = FIELD(uint8_t, self, EN_FLOOR);
    s_calls++;
    if (post != s_post) {
        s_lines++;
        posture_log(self, rec, s_post, post, act);
        s_post = post;
    }
    ledge = port_ai_stage(self, FIELD(uint8_t, self, EN_STAGE)) == STAGE_CASE_4U2 && ledge_floor(area) &&
            floor == ledge_floor(area) ? area : 0;
    if (ledge != s_ledge) {
        s_lines++;
        logf("rkport: em003_01 ledge: %s area %u's floor %u (now area %u floor %u, posture %u, action %u/%u script "
             "g%u s%u, pos (%d, %d, %d)) after %u calls", ledge ? "onto" : "off", ledge ? ledge : s_ledge,
             ledge_floor(ledge ? ledge : s_ledge), area, floor, post, act >> 8, act & 0xff,
             FIELD(uint8_t, self, EN_SCRIPT), FIELD(uint8_t, self, EN_SCRIPT + 1), (int)FIELD(float, rec, REC_POS_X),
             (int)FIELD(float, rec, REC_POS_X + 4), (int)FIELD(float, rec, REC_POS_Z), s_calls - s_since);
        s_ledge = ledge;
        s_since = s_calls;
    }
    if (act != s_act && s87_act(act)) {
        s_lines++;
        logf("rkport: g1 s87 way down, AI stage %u (254: 4U's stage-2 case, 14: GU's): action %u/%u script g%u s%u, "
             "area %u floor %u, posture %u, pos (%d, %d, %d)", port_ai_stage(self, FIELD(uint8_t, self, EN_STAGE)),
             act >> 8, act & 0xff, FIELD(uint8_t, self, EN_SCRIPT), FIELD(uint8_t, self, EN_SCRIPT + 1), area, floor,
             post, (int)FIELD(float, rec, REC_POS_X), (int)FIELD(float, rec, REC_POS_X + 4),
             (int)FIELD(float, rec, REC_POS_Z));
    }
    if (act != s_act) {
        int32_t hp = FIELD(int32_t, rec, REC_HP), mx = FIELD(int32_t, rec, REC_HP + 4);
        s_lines++;
        logf("rkport: em003_01 action %u/%u (motion %x) area %u hp %d%% script g%u s%u", act >> 8, act & 0xff, mot,
             FIELD(uint8_t, self, EN_AREA), mx > 0 ? hp * 100 / mx : 0, FIELD(uint8_t, self, EN_SCRIPT),
             FIELD(uint8_t, self, EN_SCRIPT + 1));
    } else if (mot != s_mot) {
        s_lines++;
        logf("rkport: em003_01 motion %x (action %u/%u)", mot, act >> 8, act & 0xff);
    }
    s_act = act;
    s_mot = mot;
    return 0;
}

/* ---- 4. AI condition 3's stage (hook em003_01_cond3 0xd22294, case 3 of slot 133 d221ec: r4 = this; nonzero ->
 * MID_EXIT 0xd223c8, the branch GU's `cmp r0, #254` at d222a4 takes; STAGE_CASE_4U2 above) */
int em003_01_cond3_c(uint32_t *regs)
{
    static uint32_t s_n;
    void *self = (void *)regs[R4];
    uint32_t stage;
    if (!ours(self) || port_ai_stage(self, stage = FIELD(uint8_t, self, EN_STAGE)) != STAGE_CASE_4U2) return 0;
    if (++s_n <= 4) logf("rkport: AI condition 3 takes its stage-254 (4U 2) case for stage %u, area %u (600 in area 2)",
                         stage, FIELD(uint8_t, self, EN_AREA));
    return 1;
}

/* ---- 6. his entry (hook em003_01_entry 0xd1361c, slot 137 d1360c before its slot-39 call: r4 = this; nonzero ->
 * MID_EXIT 0xd136d8, the path GU takes for every stage but 7 / 14) */
#define STAGE_GU_7     7u       /* d13630 */
#define STAGE_GU_14    14u      /* d1363c: GU's Frozen Seaway, 4U stage 4 */
int em003_01_entry_c(uint32_t *regs)
{
    static uint32_t s_n, s_quest, s_run;
    void *self = (void *)regs[R4];
    uint8_t *rec;
    uint32_t stage;
    int gu_khezu;
    if (!self || !(rec = REC(self))) return 0;
    /* him, or GU's Khezu in one of his quests (10550's first target, 4U m10516 area 6 at (-60, -1000), C, scratch
     * rk/final/spawn14.py: a start boss, which takes no entry (point 6), so only should it ever enter anew; GU's
     * Khezu in GU's quests keeps GU's point) */
    gu_khezu = FIELD(uint16_t, self, EN_ID) == RED_KHEZU_STANDIN_ID && port_running_quest(0) == RED_KHEZU_PORT;
    if (!ours(self) && !gu_khezu) return 0;
    stage = FIELD(uint8_t, self, EN_STAGE);     /* what vt slot 39 0x6bbdc returns (the class keeps uEnemy's) */
    if (stage != STAGE_GU_7 && stage != STAGE_GU_14) return 0;
    if (port_quest_id() != s_quest || port_quest_run() != s_run) {
        s_quest = port_quest_id();
        s_run = port_quest_run();
        s_n = 0;
    }
    if (++s_n <= 8)
        logf("rkport: entry (slot 137) of %s on stage %u, area %u: GU's fixed stage-%u position left out, the spawn's "
             "x / z (%d, %d) and yaw %d kept (4U slot 54 0x7fda70)", gu_khezu ? "GU's Khezu" : "him", stage,
             FIELD(uint8_t, self, EN_AREA), stage, (int)FIELD(float, rec, REC_POS_X), (int)FIELD(float, rec, REC_POS_Z),
             (int)FIELD(uint16_t, rec, REC_YAW));
    return 1;
}
