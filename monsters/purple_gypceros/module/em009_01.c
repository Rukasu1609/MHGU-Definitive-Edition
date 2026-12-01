/* em009_01.c: Purple Gypceros (GU Gypceros variant 1, ID 0x109): what his 4U code does differently from GU's Gypceros
 * class uEm009_00, and his log (prefix "pgport:"). notes/plan.md "Phase 1"; C = confirmed in code, S = strong,
 * G = guess.
 *
 * 4U runs him in Gypceros' class uEm009 (no uEm010 DTI, C). GU's uEm009_00 (ctor d56030, slot 125 d6059c) reads the
 * variant byte 3 times: d57efc keeps his own 1/37 (motion 0x403) for variant 1, d5e4a8 skips his 7/23 shot for
 * variant 1, d61bd0 registers a property. Slot 86 d56094 preloads the shell families 118..123 for every variant (C).
 * His shots (the 7/23 skip, his own families, the clouds' slope limit) are em009_01_shots.c's (notes/shots.md).
 * 1. His eating cost (C): 1/18 (4U 0x6fc590) and 1/21 (0x6fc734), motions 104 / 105 / 106, call 0x93bac0(this, 1,
 *    cost) in step 2 with 30 for em 9 and 20 for him (0x6fc688 / 0x6fc830). GU's twins d5764c / d578b0 call
 *    0x9cf7c(this, 1) at d576c0 / d57928, the cost from the species record [this+0x75f0]+196: hooks before each call
 *    (d576b8 / d57920) and after it (d576c4 / d5792c) put 20.0 in for his call only (Blue Yian Kut-Ku's em008_01.c; the
 *    same two sites Blue's first hooks sat at by mistake until 2026-11-29).
 * 2. The log (no change to the game): the first Purple Gypceros of each quest run (the same quest played again
 *    included: port_quest_run), each new action with the AI script that started it, each new motion and each
 *    change of his posture rec+0x1ba (0 ground, 1 air, 5 wall, 6 ceiling, C for 0xbc8b0; on the Sunken Hollow the
 *    map's climb rule leaves him no wall or ceiling but the way down over a drop edge, 3/37 / 3/40 / 3/44 = d5beac:
 *    module/stage_alias.c "climb rule"), from slot 125 d6059c (hook em009_01_act at its entry, `movw r1, #0x73e0`:
 *    r0 = this). His actions come from GU's em009_00 AI table, whose variant-1 branches are 4U em009_cmd's em-10
 *    bodies (op 0x92 else, C).
 * 3. His crest's durability at G (C): 4U slot 39 (0x6fbd04, em 10 only) writes 400 when the quest rank 0x69ae70 is
 *    >= 5, else 220, into part 6's row of the species part table [[0x91df20() + 0xb4] + 4] + 60 (rows of 10 B, u16
 *    durability first), then re-inits part 6 through 0x93e74c(this, 6): the unit's part HP (W+1072 + 6 * part) = row x
 *    the quest multiplier [0x92c81c(this, 2) + 12]. GU's twin of 0x93e74c is 0x99db8(this, part, mode) (the same
 *    multiplier 0xbaaac(this, 2) + 12, the row [[this+0x75ec] + 104] + 10 * part (0x71078 = [this+0x75ec] + 100), HP
 *    stored at rec+0x3be + 12 * part), called for parts 0..7 by the spawn init 0x9d270 and with mode 1 by the damage
 *    code 0x97ddc (a broken part's next level). GU's slot 118 d5614c writes no row. His row 6 is 220 in his dttune
 *    (4U's etd value for both species, kept by dt_convert; dttune file +60 + 60), a resource of his own (manifest field
 *    33). A hook at 0x99db8's entry (r0 = this, r1 = the part) writes 4U's 400 / 220 by the rank into his row 6 before
 *    GU reads it, as 4U's slot 39 writes the shared table each spawn (so a later break re-arm reads it too, as in 4U).
 *    Part 6 is the crest: the part 1/2 and 1/37 test for the flash (S).
 * 4. His 4U Sunken Hollow stage cases (GU's 254 = 4U stage 2, which never matches: on the alias the stage byte is the
 *    host's 13, so his Primal Forest bodies ran there): the core's hook stage_ai_case (module/stage_alias.c) makes op
 *    0x2a read 254 for him while his map's alias runs (738, 11142; 10451 is on GU's Primal Forest itself), C
 *    (notes/plan.md "Sunken Hollow AI stage cases"). His AI condition 0 reads the stage itself: section 5 below.
 * 5. His AI condition 0 on his two 4U stages (C unless marked; notes/plan.md "Sunken Hollow walks", "Primal Forest
 *    walks"): the walk cases of g1 s63 (op 0x6f query 0; 4U stage 2: areas 1 / 6 / 7, stage 3: areas 5 / 7 / 9)
 *    switch on 4U 0x701aa8, which first runs the point pick 0x6ffa74 (the nearest of the area's pick points ->
 *    work+0x54) and then, by W+0x14b's stage, returns the nearest of the area's walk points as 4U's point number
 *    (stage 2 area 6: 2 + 6 x the pick; stage 3 area 7: 1 + 4 x the pick). GU's twins slot 133 d569b8 / d619b8 switch
 *    on vt slot 39 (d56a20 / d61a04), and their 254 / 13 branches return GU's 0-based point index (4U's number - 1 or
 *    - 2 by area) where the cases keep 4U's numbers, and on ground bit 3 pick among more points than 4U (254: 24..27
 *    for 4U's 28 / 29; 13: 4U's 18..20 for its 19 / 20). Hook em009_01_cond0 at d569e0 (after the frame setup, r0 =
 *    this) answers 4U's value itself, then MID_EXIT d56c50 (`uxtb r0, r0` and the function's return): 4U's pick and
 *    query with GU's point lookup 0xb3d5c, the pick stored in work+0x5c as GU's d61ba0 does. 4U stage 2 while
 *    port_ai_stage gives him 254 (738 / 11142 on his alias: the map's area_patrol copy, whose map-13 records are 4U's
 *    stage-2 points at GU's numbering, maps/sunken_hollow package.toml [patrol]); 4U stage 3 on GU's own Primal
 *    Forest (stage byte 13 with no alias running: 10451; GU's own em009_00 area_patrol, whose map-13 records are 4U's
 *    stage-3 points at GU's numbering). Elsewhere GU's code runs unchanged.
 * 6. His charged crest (notes/shots.md "His charged crest", C unless marked): his 1/37 sets the work's charged flag
 *    +0x55 [4U work+0x4d] and the crest light timer +0x40 = 2.0 [4U +0x38] at its end (d580e0 / d580ec). 4U holds the
 *    light while charged: slot 50 0x702bfc skips the countdown (0x702d18..0x702d24), slot 47's head sets the timer to
 *    2.0 again at each action start (0x7027bc..0x7027cc), and slot 48 posts his effect em010_201 on joint 3 each time
 *    its 12-frame accumulator +0x50 fills (0x7025a0..0x702724). GU's twins count down every frame (slot 132 d61624),
 *    set nothing at the start (slot 129 d565f8) and reset the accumulator +0x58 without a post (slot 130 d61468).
 *    Hooks for him: em009_01_light at d61614 skips GU's countdown while charged (MID_EXIT d61628: GU's parts states
 *    after it run on); em009_01_lightset at d565f8's entry sets the timer; em009_01_fxself at d613b4 (r4 = this) and
 *    em009_01_crestfx at d61468 (GU reached the reset: charged, the crest's breaks below the limit, 12 frames full;
 *    r0 = the work) post the effect. GU's material choice (Light_on / Angry / Light_off) stays GU's code. */
#include <stdint.h>
#include "game.h"
#include "util.h"
#include "alloc.h"
#include "port.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR };

static int ours(const void *self)
{
    return self && FIELD(uint16_t, self, EN_ID) == PURPLE_GYPCEROS_EM_ID;
}

/* ---- 1. the eating cost (hooks before / after the 0x9cf7c(this, 1) calls; r4 = this) */
#define EN_COSTREC  0x75f0      /* record pointer: the eating cost float at +196 (Black Gravios' em005_01_fx.c) */
#define COST_OFF    196
#define COST_4U     20.0f       /* 4U 0x6fc688 / 0x6fc830: em 10 (30 for em 9) */
static float *s_cost;
static float s_cost_gu;

static int eat_pre(uint32_t *regs, const char *what)
{
    static uint32_t s_lines;
    void *self = (void *)regs[R4];
    uint8_t *rec;
    if (!ours(self) || !(rec = FIELD(uint8_t *, self, EN_COSTREC))) return 0;
    s_cost = &FIELD(float, rec, COST_OFF);
    s_cost_gu = *s_cost;
    *s_cost = COST_4U;
    if (++s_lines <= 6) logf("pgport: eat %s cost %d -> %d", what, (int)s_cost_gu, (int)COST_4U);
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

int em009_01_eat_pre_c(uint32_t *regs)   { return eat_pre(regs, "1/18 (4U 0x6fc688)"); }   /* d576b8 */
int em009_01_eat_post_c(uint32_t *regs)  { (void)regs; return eat_post(); }                 /* d576c4 */
int em009_01_eat_pre2_c(uint32_t *regs)  { return eat_pre(regs, "1/21 (4U 0x6fc830)"); }   /* d57920 */
int em009_01_eat_post2_c(uint32_t *regs) { (void)regs; return eat_post(); }                 /* d5792c */

/* ---- 2. the log (hook em009_01_act at slot 125 d6059c: r0 = this) */
#define REC(self)    FIELD(uint8_t *, self, EN_RECORD)
#define EN_AREA      0x1054      /* u8 current area (Black Diablos' em007_02.c) */
#define EN_SCRIPT    0x72fc      /* u8 group, u8 script of the running AI script (Monoblos' em007_01_diag.c) */
#define MAX_LINES    3000u

int em009_01_act_c(uint32_t *regs)
{
    static void *s_self;
    static uint32_t s_act, s_mot, s_post, s_lines, s_quest, s_run;
    void *self = (void *)regs[R0];
    uint8_t *rec;
    uint32_t act, mot, post;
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
        s_lines++;
        logf("pgport: em009_01 %x first dispatch, quest %u, hp %d", (uint32_t)(uintptr_t)self, s_quest,
             FIELD(int32_t, rec, REC_HP + 4));
    }
    if (self != s_self) return 0;
    act = (uint32_t)FIELD(uint8_t, self, EN_ACT_CAT) << 8 | FIELD(uint8_t, self, EN_ACT_NUM);
    mot = curMotion(self);
    post = FIELD(uint8_t, rec, REC_STATE);
    if (post != s_post) {
        s_lines++;
        logf("pgport: em009_01 posture %u -> %u (%s) by action %u/%u script g%u s%u, area %u, pos (%d, %d, %d)",
             s_post, post, post == 0 ? "ground" : post == 1 ? "air" : post == 5 ? "wall" : post == 6 ? "ceiling"
             : "other", act >> 8, act & 0xff, FIELD(uint8_t, self, EN_SCRIPT), FIELD(uint8_t, self, EN_SCRIPT + 1),
             FIELD(uint8_t, self, EN_AREA), (int)FIELD(float, rec, REC_POS_X), (int)FIELD(float, rec, REC_POS_X + 4),
             (int)FIELD(float, rec, REC_POS_X + 8));
        s_post = post;
    }
    if (act != s_act) {
        int32_t hp = FIELD(int32_t, rec, REC_HP), mx = FIELD(int32_t, rec, REC_HP + 4);
        s_lines++;
        logf("pgport: em009_01 action %u/%u (motion %x) area %u hp %d%% script g%u s%u", act >> 8, act & 0xff, mot,
             FIELD(uint8_t, self, EN_AREA), mx > 0 ? hp * 100 / mx : 0, FIELD(uint8_t, self, EN_SCRIPT),
             FIELD(uint8_t, self, EN_SCRIPT + 1));
    } else if (mot != s_mot) {
        s_lines++;
        logf("pgport: em009_01 motion %x (action %u/%u)", mot, act >> 8, act & 0xff);
    }
    s_act = act;
    s_mot = mot;
    return 0;
}

/* ---- 3. the crest's durability at G (hook em009_01_crest at 0x99db8's entry: r0 = this, r1 = the part) */
typedef uint32_t (*quest_rank_t)(void *mgr);
#define questRank    FN(quest_rank_t, 0x3a8d68)     /* rank tier 1 / 3 / 5 (G) */
#define QUEST_MGR    (*(void **)MAIN(0x188ad90))    /* its manager, as GU's d5e48c / d62e80 load it */
#define EN_DTTUNE    0x75ec      /* the unit's dttune object: the part table pointer at +104 (0x99db8 via 0x71078) */
#define PART_TABLE   104
#define CREST_PART   6u
#define CREST_ROW    5u          /* u16 index: rows of 10 B */
#define CREST_G      400u        /* 4U 0x6fbd30 */
#define CREST_LOW    220u        /* 4U 0x6fbd60 */

int em009_01_crest_c(uint32_t *regs)
{
    static uint32_t s_lines;
    void *self = (void *)regs[R0];
    uint8_t *obj;
    uint16_t *tab;
    if (regs[R1] != CREST_PART || !ours(self) || !(obj = FIELD(uint8_t *, self, EN_DTTUNE))) return 0;
    if (!(tab = FIELD(uint16_t *, obj, PART_TABLE))) return 0;
    uint16_t *row = &tab[CREST_PART * CREST_ROW];
    uint16_t want = questRank(QUEST_MGR) >= 5 ? CREST_G : CREST_LOW;
    if (*row != CREST_G && *row != CREST_LOW) {         /* not his part table as built: leave it */
        if (++s_lines <= 6) logf("pgport: crest row %u holds %u, not 4U's: left alone", CREST_PART, (uint32_t)*row);
        return 0;
    }
    if (++s_lines <= 6) logf("pgport: crest (part %u) durability %u -> %u (mode %u)", CREST_PART, (uint32_t)*row,
                             (uint32_t)want, regs[R2]);
    *row = want;
    return 0;
}

/* ---- 5. AI condition 0 on his 4U stages 2 / 3 (hook em009_01_cond0 at d569e0, slot 133 d569b8 past its frame setup:
 * r0 = this, only id 0 gets there; nonzero -> MID_EXIT d56c50 with regs[R0] = the answer) */
#define STAGE_CASE_4U2 254u      /* GU's number for 4U stage 2 in d569b8 / d619b8 (`cmp r0, #254`) */
#define STAGE_GU_4U3   13u       /* GU's Primal Forest = 4U stage 3 (`cmp r0, #13`; the AI table's 4U 3 -> 13) */
#define PICK_KEEP      0x100u    /* 4U 0x6ffb68 / GU d61a9c: stage 3 outside area 7 returns before the pick's store */
#define EN_GROUND_ATTR 0x1068    /* u32 attribute word of the ground record this+0x1060 [4U W+0x5f8]: GU's 254 / 13
                                    branches test its bit 3 (d61a78, d61aa8) where 4U's do W+0x5f8's (0x6ffb3c,
                                    0x6ffb6c) */
#define GROUND_BIT3    8u
#define WK_PICK        0x5c      /* u8 work (EN_WORK): the pick's answer, d61ba0 [4U [this+0x8c88] + 0x54] */
#define PATROL_KEY     127u      /* the walk point records' key (mIndex), d56be0 / d61b0c */
#define FAR_SQ         1e10f     /* d56c68 / d61bb8 = 4U 0x6ffc14 / 0x701d64 */
typedef float (*patrolPoint_t)(void *self, uint32_t area_point, float *out, int32_t area, uint32_t key);
#define patrolPoint    FN(patrolPoint_t, 0xb3d5c)   /* the area_patrol point (stage byte, area, key, index; the
                                                        low byte of area_point = the index) -> out x, y, z, 0 and
                                                        its radius into this+0xba30; a missing one = his position */

/* GU's numbering of 4U's points: stage 2 (the map's copy, package.toml [patrol]) area 6 - 2, its other areas - 1;
 * stage 3 (GU's own em009_00 map-13 records: area 5 = 4U 2..5, area 7 = 4U 1..20, area 9 = 4U 1..4, positions and
 * the walked points' radius 300 equal to his em010 emd word 18, scratch rk/ceiling/gyp/pts4u.py / extras4u.py, rerun
 * 2026-11-30) area 5 - 2, 7 / 9 - 1 */
static uint32_t gu_index(uint32_t st4u, uint32_t area, uint32_t point_4u)
{
    return point_4u - ((st4u == 2 ? area == 6 : area == 5) ? 2u : 1u);
}

/* the nearest of 4U points first + i, i0 <= i < n: 4U's loops (0x6ffb8c, 0x701ca0) keep the first nearer than the
 * last (vcmpe / vmovgt, unfused squares), the answer 0 when none is nearer than FAR_SQ */
#pragma clang fp contract(off)
static uint32_t nearest(void *self, uint32_t st4u, uint32_t area, uint32_t first, uint32_t i0, uint32_t n)
{
    const uint8_t *rec = REC(self);
    float best = FAR_SQ, p[4];
    uint32_t pick = 0;
    for (uint32_t i = i0; i < n; i++) {
        patrolPoint(self, area << 8 | (gu_index(st4u, area, first + i) & 0xff), p, (int32_t)(int8_t)area,
                    PATROL_KEY);
        float dx = p[0] - FIELD(float, rec, REC_POS_X), dy = p[1] - FIELD(float, rec, REC_POS_X + 4);
        float dz = p[2] - FIELD(float, rec, REC_POS_Z);
        float d = dx * dx;
        d += dy * dy;
        d += dz * dz;
        if (best > d) {
            best = d;
            pick = i;
        }
    }
    return pick;
}

/* 4U 0x6ffa74. Stage 2: area 1 points 7 / 8, area 8 8 / 9, area 6 26 / 27 or, on ground bit 3, 28 / 29 (answers
 * 2 / 3); its other areas 255 (0x6ffb28). Stage 3 (0x6ffb60): area 7 points 17 / 18 or, on ground bit 3, 19 / 20
 * (answers 2 / 3); its other areas store nothing (PICK_KEEP) */
static uint32_t pick_4u(void *self, uint32_t st4u, uint32_t area)
{
    uint32_t bit3 = FIELD(uint32_t, self, EN_GROUND_ATTR) & GROUND_BIT3;
    if (st4u == 3) {
        if (area != 7) return PICK_KEEP;
        return bit3 ? nearest(self, 3, area, 17, 2, 4) : nearest(self, 3, area, 17, 0, 2);
    }
    if (area == 1) return nearest(self, 2, area, 7, 0, 2);
    if (area == 8) return nearest(self, 2, area, 8, 0, 2);
    if (area == 6) return bit3 ? nearest(self, 2, area, 26, 2, 4) : nearest(self, 2, area, 26, 0, 2);
    return 255;
}

/* 4U 0x701aa8. Stage 2 (0x701ba8; the cases of g1 s63: area 1 1..6, area 6 2 / 8 / 14 / 20, area 7 1..3); stage 3
 * (0x701c60; the cases: area 5 2..5, area 7 1 / 5 / 9 / 13, area 9 1..4): area 5 the nearest of points 2..5, area 7
 * 1 / 5 / 9 / 13 for pick 0..3 (0x701d1c; another pick 0), area 9 the nearest of 1..4; other areas 255 */
static uint32_t query0_4u(void *self, uint32_t st4u, uint32_t area, uint32_t pick)
{
    if (st4u == 3) {
        switch (area) {
        case 5: return 2 + nearest(self, 3, area, 2, 0, 4);
        case 7: return pick < 4 ? 1 + 4 * pick : 0;
        case 9: return 1 + nearest(self, 3, area, 1, 0, 4);
        }
        return 255;
    }
    switch (area) {
    case 1:
        return pick == 0 ? 1 + nearest(self, 2, area, 1, 0, 3) : pick == 1 ? 4 + nearest(self, 2, area, 4, 0, 3) : 0;
    case 6:
        return pick < 4 ? 2 + 6 * pick : 0;
    case 7:
        return 1 + nearest(self, 2, area, 1, 0, 3);
    case 8:
        return pick == 0 ? 1 + nearest(self, 2, area, 1, 0, 4) : pick == 1 ? 5 + nearest(self, 2, area, 5, 0, 3) : 0;
    }
    return 255;
}

int em009_01_cond0_c(uint32_t *regs)
{
    static uint32_t s_quest, s_run, s_lines;
    void *self = (void *)regs[R0];
    uint8_t *work;
    uint32_t area, pick, v, st4u, stage;
    if (!ours(self) || !REC(self) || !(work = FIELD(uint8_t *, self, EN_WORK))) return 0;
    stage = port_ai_stage(self, FIELD(uint8_t, self, EN_STAGE));
    if (stage == STAGE_CASE_4U2) st4u = 2;                                   /* his alias (738, 11142) */
    else if (stage == STAGE_GU_4U3 && !port_running_alias()) st4u = 3;       /* GU's own Primal Forest (10451) */
    else return 0;
    area = FIELD(uint8_t, self, EN_AREA);
    pick = pick_4u(self, st4u, area);
    if (pick == PICK_KEEP) pick = FIELD(uint8_t, work, WK_PICK);
    else FIELD(uint8_t, work, WK_PICK) = (uint8_t)pick;
    v = query0_4u(self, st4u, area, pick) & 0xff;
    if (port_quest_id() != s_quest || port_quest_run() != s_run) {
        s_quest = port_quest_id();
        s_run = port_quest_run();
        s_lines = 0;
    }
    if (++s_lines <= 40)
        logf("pgport: AI condition 0 (4U stage %u, the walk cases of g1 s63) area %u, ground bit 3 %u: pick %u -> %u",
             st4u, area, FIELD(uint32_t, self, EN_GROUND_ATTR) >> 3 & 1, pick, v);
    regs[R0] = v;
    return 1;
}

/* ---- 6. his charged crest (header 6.; the work [this+0xcac0] holds 4U's fields at their 4U offset + 8, C) */
#define WK_LIGHT     0x40        /* float: the crest light timer, Light_on while > 0 (d61528) [4U work+0x38] */
#define WK_CHARGED   0x55        /* u8: charged, 1 only from his 1/37's end (d580e0) [4U work+0x4d] */
#define LIGHT_HOLD   2.0f        /* 4U 0x7027c8: literal 0x702aa0 (and GU's 1/37 store d580e4) */
#define CREST_FX_ID  2315u       /* his PEL u list-2 record: 4U request (group 23, element 15) = em010_201 at joint 3,
                                    offset (0, 100, 75), mask -1 (tools/effects_em009_01.py CHARGE_FX, asserted) */
#define EN_FX_REQ    0xb640      /* the monster's own effect request; byte +0xc = his area before each post (uEnemy
                                    0xa4274's posts: strb to this+0xb64c, then slot 116 with this+0xb640) */
typedef void *(*efx_post_t)(void *self, uint32_t list, uint32_t id, void *req);
#define efxPost      FN(efx_post_t, 0x6ff74)    /* PEL u list `list` record `id` on the monster (the record's joint);
                                                   uEm009_00's slot 116 is uEnemy's 0xa3e98, which ends here */
typedef uint32_t (*player_area_t)(void);
#define playerArea   FN(player_area_t, 0x4971c) /* the local player's area (dala_efx.c, em089_efx.c) */
enum { CC_CHARGE, CC_HOLD, CC_START, CC_POST, CC_AWAY, CC_CLEAR, CC_KINDS };
static const uint8_t s_cc_max[CC_KINDS] = {6, 3, 6, 6, 3, 6};    /* log lines per quest and kind */
static uint32_t s_cc_quest, s_cc_run, s_cc_n[CC_KINDS];

static int cc_line(uint32_t kind)
{
    if (port_quest_id() != s_cc_quest || port_quest_run() != s_cc_run) {
        s_cc_quest = port_quest_id();
        s_cc_run = port_quest_run();
        for (uint32_t i = 0; i < CC_KINDS; i++) s_cc_n[i] = 0;
    }
    return s_cc_n[kind] < s_cc_max[kind] ? (int)++s_cc_n[kind] : 0;
}

static uint8_t *crest_work(void *self)
{
    return ours(self) ? FIELD(uint8_t *, self, EN_WORK) : 0;
}

/* slot 132 d61514 at d61614 (`ldr r0, [r5]; vmov.f32 s0, #1.0` before the countdown 0x72128 at d61624; r4 = this;
 * every path of slot 132 passes it, C; slot 132 runs every frame, S): while charged no countdown, as 4U's `ldrb r1,
 * [r0, #0x4d]; cmp r1, #0; bne` (0x702d1c); nonzero -> MID_EXIT d61628 */
int em009_01_light_c(uint32_t *regs)
{
    static void *s_self;
    static uint8_t s_was;
    void *self = (void *)regs[R4];
    uint8_t *work = crest_work(self);
    uint8_t on;
    if (!work) return 0;
    on = FIELD(uint8_t, work, WK_CHARGED);
    if (self == s_self && on != s_was && cc_line(on ? CC_CHARGE : CC_CLEAR))
        logf(on ? "pgport: crest charged (his 1/37 ended): light timer %d/100, held while charged (4U slot 50)"
                : "pgport: crest charged flag cleared: the light counts down from %d/100 (GU slot 132)",
             (int)(FIELD(float, work, WK_LIGHT) * 100.0f));
    s_self = self;
    s_was = on;
    if (!on) return 0;
    if (cc_line(CC_HOLD))
        logf("pgport: crest charged: light timer %d/100 held, GU's countdown skipped (action %u/%u)",
             (int)(FIELD(float, work, WK_LIGHT) * 100.0f), FIELD(uint8_t, self, EN_ACT_CAT),
             FIELD(uint8_t, self, EN_ACT_NUM));
    return 1;
}

/* slot 129 d565f8's entry (r0 = this, r1 / r2 = the action): 4U slot 47's head sets the timer to 2.0 when the flag is
 * 1 (`cmp r1, #1; vldreq; vstreq`), before its action cases, as here before GU's */
int em009_01_lightset_c(uint32_t *regs)
{
    void *self = (void *)regs[R0];
    uint8_t *work = crest_work(self);
    float old;
    if (!work || FIELD(uint8_t, work, WK_CHARGED) != 1) return 0;
    old = FIELD(float, work, WK_LIGHT);
    FIELD(float, work, WK_LIGHT) = LIGHT_HOLD;
    if (cc_line(CC_START))
        logf("pgport: crest charged: action %u/%u starts, light timer %d/100 -> 200 (4U 0x7027bc)", regs[R1] & 0xff,
             regs[R2] & 0xff, (int)(old * 100.0f));
    return 0;
}

/* slot 130 d60680 at d613b4 (`movw r1, #0xcac0; mov r6, r4`, r4 = this): the unit for the post below, whose site has
 * only the work (r4 is reused from d61404 on); every call of the charged tail passes here first (the branches into
 * d613b8..d61470 in the class's code d56000..d64fff are the tail's own two, scratch rk/crest/gyp.asm) */
static void *s_fx_self;

int em009_01_fxself_c(uint32_t *regs)
{
    s_fx_self = ours((void *)regs[R4]) ? (void *)regs[R4] : 0;
    return 0;
}

/* slot 130 at d61468 (`mov r1, #0; str r1, [r0, #0x58]`, r0 = the work): GU resets the accumulator, 4U resets it and
 * posts (0x7025c0, 0x702724). 4U's 0xc08698 posts only in the local player's area (request +0xc bit 8 clear: area
 * +4 = the owner's, 0xc09cd8, S, against [mgr+0xc90], 0xc08790..0xc087b0, C); 4U keeps no handle, so GU's record is
 * a one-shot (effects_em009_01.py) */
int em009_01_crestfx_c(uint32_t *regs)
{
    void *self = s_fx_self, *eff;
    uint32_t area;
    s_fx_self = 0;
    if (!self || FIELD(uint32_t, self, EN_WORK) != regs[R0]) return 0;
    area = FIELD(uint8_t, self, EN_AREA);
    if (area != playerArea()) {
        if (cc_line(CC_AWAY))
            logf("pgport: crest charged: 12 frames, no effect (his area %u, the player's %u: 4U posts none)", area,
                 playerArea());
        return 0;
    }
    FIELD(uint8_t, self, EN_FX_REQ + 0xc) = (uint8_t)area;
    eff = efxPost(self, 2, CREST_FX_ID, (uint8_t *)self + EN_FX_REQ);
    if (cc_line(CC_POST))
        logf("pgport: crest charged: effect em010_201 (PEL u list 2 id %u) on joint 3, area %u -> %x", CREST_FX_ID,
             area, (uint32_t)(uintptr_t)eff);
    return 0;
}
