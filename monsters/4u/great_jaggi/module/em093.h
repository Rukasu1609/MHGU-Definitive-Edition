/* Great Jaggi: uEm093_00, the port of 4U uEm015 (vtable 0xe66184, code 0x716ba0..0x71c7bc) as a new GU class derived
 * from uFestaEnemy (Dah'ren Mohran's uEm092_00 / Gogmazios' uEm089_00 are the pattern). notes: monsters/4u/great_jaggi/
 * notes/plan.md (Phase 3), study-4u.md, class.md. Marks in comments: C = read in code, S = strong, G = guess.
 *
 * The contract (Dah'ren's em092.h): each 4U action handler becomes `void gj_h_<4U address>(void *self, uint32_t r1,
 * ...)` with the values 4U's dispatcher passes, translated literally in 4U call order, 4U frames / timers unchanged.
 * The class-private 4U work fields [this+0x8d88] + off (4U uEm015 block, off < 0x20) live in our block GJ_F_W (GJ_W);
 * 4U base fields (4U W = [this+0xe28]) map to GU's record only through the mappings below (each with its evidence); a
 * 4U call or field without a checked GU counterpart goes through gj_stub() (logged), never guessed silently. */
#pragma once
#include "game.h"
#include "alloc.h"          /* allocations.toml (tools/alloc.py): GREAT_JAGGI_* */

#define EM093_ID      GREAT_JAGGI_EM_ID    /* 0x5d */

/* ---- our fields after the base object (0xcac0 = work pointer, set by the ctor) ---- */
#define GJ_F_BUSY     0xcac4   /* u16 action serial + 1 of the running handler (AI think blocked) */
#define GJ_F_FRAMES   0xcac8   /* u32 frames run (slot 125) */
#define GJ_F_LASTACT  0xcacc   /* u16 last logged action (cat << 8 | num) | 0x8000 */
#define GJ_F_CTL      0xcace   /* u8 controlled flag last logged (0xff = never) */
#define GJ_F_OWNER    0xcacf   /* u8 owner index last logged */
#define GJ_F_76E8     0xcad0   /* u8 port copy of 4U W+0x76e8 (no GU field found: written, read by nobody here) */
#define GJ_F_CALLED   0xcad1   /* u8 1 = the howl's call was made in this action (log only) */
#define GJ_F_MOVEON   0xcad2   /* u8 GU's area move ran last frame (em093_mode_frame) */
#define GJ_F_W        0xcb00   /* 0x40 bytes: 4U [this+0x8d88] + 0x00..0x3f, the uEm015 fields (GJ_W) */
#define GJ_SIZE       (SIZE_uFestaEnemy + 0x80)
#define GJ_W(T, self, off) FIELD(T, self, GJ_F_W + (off))

/* uEm015's own block (4U slot 39 0x718c0c writes all of it, C; meanings S from their readers):
 *   +0x00 float: a stay timer, counted down every frame by slot 40 and reset to 0 on an area change (slot 40); AI
 *         condition 4 is "> 0" (slot 51)
 *   +0x04 u8: the area slot 40 last saw
 *   +0x08 float: the jump's height (0x716c00: target ground - own y; on 3.1 the ledge's absolute y + 50)
 *   +0x0c u32: the jump's angle (0x716c00, 3.1 only)
 *   +0x10 u8, +0x14 float: cleared only (no reader in the class) */
#define GW_TIMER      0x00
#define GW_AREA       0x04
#define GW_HEIGHT     0x08
#define GW_ANGLE      0x0c
#define GW_10         0x10
#define GW_14         0x14

/* ---- 4U base work fields with their GU record offsets ---- */
#define REC(self)     FIELD(uint8_t *, self, EN_RECORD)
#define STEP(self)    FIELD(uint8_t, REC(self), REC_STEP0)   /* 4U W+0x144 (game.h, C) */
#define MODE(self)    FIELD(uint8_t, REC(self), REC_MODE)    /* 4U W+0x1c9 (game.h, C) */
#define REC_TIMER     0x1bc                                  /* float [4U W+468] (em090.h, C) */
#define TIMER(self)   FIELD(float, REC(self), REC_TIMER)
#define POS(self)     ((float *)(REC(self) + REC_POS_X))     /* 4U W+408 */
#define VEL(self)     ((float *)(REC(self) + REC_VEL))       /* 4U W+352 */
#define ACC(self)     ((float *)(REC(self) + REC_ACCEL))     /* 4U W+368 */
#define YAW(self)     FIELD(uint32_t, REC(self), REC_YAW)    /* 4U W+0x1ac */
#define ANGLES(self)  ((const void *)(REC(self) + REC_ANGLES))   /* 4U W+424 */
#define TARGET(self)  ((float *)(REC(self) + REC_TARGET))    /* 4U W+536 target slot 0 (em092_slots.c, C) */
#define REC_SURF_Y    0x980   /* float [4U W+0xaf8]: 4U 0x9236fc = GU 0xbf2e0 read it at the same place (C, bodies) */
#define REC_WARP_Y    0x4     /* float [4U W+0x154] (W+0x150 = rec+0x0, Dah'ren em092_move.c, C) */
#define REC_NOPUSH    0x528   /* u8 [4U W+0x55a] (tigerstripe notes/missing-actions.md, C) */
#define REC_55C       0x52a   /* u8 [4U W+0x55c] (same table, C) */
#define REC_978       0x918   /* u8 [4U W+0x978] (Desert Seltas seltas.c, C) */
#define REC_979       0x919   /* u8 [4U W+0x979] (tigerstripe table, C) */
#define REC_629       0x5bd   /* u8 [4U W+0x629]: W+0x628 = rec+0x5bc (tigerstripe table, C), the next byte (S) */
#define EN_7438       0x7452  /* u8 [4U W+0x7438] (tigerstripe table: 12/0 4U 0x754fa8 = GU 0xf77ff8, C) */
#define EN_7739       0x7453  /* u8 [4U W+0x7739] (same) */
#define MOT_END       0x504   /* float [4U this+660] (em092_act6.c) */
#define MOT_FRAME     0x500   /* float [4U this+656] */
#define EN_SERIAL     EN_ACT_SERIAL   /* u16 [4U W+0x1d2] (em092_act7a.c, S) */

/* ---- GU functions (4U in brackets; game.h ones not repeated) ---- */
#define accelVel_     FN(void (*)(void *, const void *, uint32_t), 0x7a8dc)   /* [0x9165cc] (game.h, C) */
#define restApply_    FN(void (*)(void *, float), 0xbca40)       /* [0x92e9d4] (game.h; Delex, C) */
#define stopMove2     FN(void (*)(void *), 0x7a8a0)              /* [0x90e4d8] (C: the same body, pairs.tsv S) */
#define landCheck     FN(int (*)(void *, float), 0xbf178)        /* [0x942258] */
#define onGround2     FN(int (*)(void *, float), 0xbf5e8)        /* [0x93e4e8] */
#define groundAhead   FN(float (*)(void *, uint32_t, float), 0xa77b0)   /* [0x924040] (Delex, C) */
#define ceilSnap      FN(int (*)(void *, float), 0xbf2e0)        /* [0x9236fc] (C: bodies compared) */
#define surfaceSnap   FN(void (*)(void *, uint32_t), 0xbcae0)    /* [0x94283c] (Dah'ren, S) */
#define posStep       FN(void (*)(void *), 0x7b5f8)              /* [0x955478] (C) */
#define isBlending    FN(int (*)(void *), 0xb0a8c)               /* [0x91ad14] (C) */
#define thinkAfter    FN(void (*)(void *, uint32_t, uint32_t), 0x82d8c)   /* [0x9399c0] */
#define itemDrop      FN(void (*)(void *, const float *, uint32_t, uint32_t), 0xac0ec)   /* [0x911f58] */
#define camEvent      FN(void (*)(void *, uint32_t, uint32_t, uint32_t, float), 0xaa418)  /* [0x93457c(this, k, 255)] */
#define camShakeJoint FN(void (*)(void *, int32_t, uint32_t, uint32_t), 0xc24d8)   /* [0x910c6c] */
#define cond0Set      FN(void (*)(void *, uint32_t), 0xbd650)    /* [0x92213c] */
#define isAction      FN(int (*)(void *, uint32_t, uint32_t), 0x6ff44)   /* [0x94d788] */
#define reactPlay     FN(void (*)(void *, const void *, uint32_t), 0xa134c)   /* [0x9197c0] */
#define hitDir        FN(uint32_t (*)(void *), 0x9e994)          /* [0x938620] */
#define setAttack     FN(void (*)(void *, uint32_t, uint32_t), 0x7df94)   /* [0x914dfc] */
#define partRank      FN(uint32_t (*)(void *, uint32_t), 0x9d428)          /* [0x94741c] */
#define tiredOn       FN(int (*)(void *), 0x816d0)               /* [0x92e998] */

/* ---- framework (gj.c) ---- */
void gj_fields_init(void *self);
void gj_begin(void *self);                 /* 4U "strb 1, [W, #0x144]" + AI think blocked */
void gj_busy(void *self);
void gj_chain(void *self, uint32_t cat, uint32_t num);   /* 4U setActionNext 0x94ef9c */
void gj_end(void *self);                   /* 4U vcall vt+0x164 = GU slot 247 */
int gj_think_blocked(void *self);          /* GU slot 253 */
int gj_timer(void *self);                  /* 4U timerDown(&W+468) */
void gj_stub(void *self, const char *what, uint32_t a, uint32_t b);
void gj_log_action(void *self, const char *how);
void gj_ctl_log(void *self);
float gj_sin(uint32_t a);                  /* 4U 0x568bf0 on a u16 angle */
float gj_cos(uint32_t a);                  /* 4U 0x568bb8 */
uint32_t gj_atan(float y, float x);        /* 4U 0x568c8c */
void gj_move_rel(void *self, float x, float y, float z);   /* pos += (x, y, z) turned by the yaw x speedFactor */
void gj_flags_ab(void *self);              /* 4U 0x922cd8 + 0x93c6c8 = GU 0x7fcbc + 0xc0410 */
void gj_rot_y(float *v, uint32_t a);       /* 4U 0xaad5b0(v, a): (x, z) turned by the u16 angle a */
void gj_jump_bytes(void *self);            /* W+0x7438 = 0, W+0x7739 = 0, W+0x76e8 = 1 (em093_move.c) */

/* ---- action dispatch (4U slot 44 0x71b534 -> GU slot 125, em093_act.c) ---- */
void em093_act_run(void *self);
int gj_716c00(void *self);                 /* the jump test (em093_move.c) */
void gj_h_716d7c(void *self, uint32_t r1);
void gj_h_7171ec(void *self);
void gj_h_717550(void *self);
void gj_h_7177dc(void *self, uint32_t r1);
void gj_h_717a34(void *self);
void gj_cat0(void *self, uint32_t num);
void gj_cat1(void *self, uint32_t num);
void gj_cat2(void *self, uint32_t num);
void gj_cat3(void *self, uint32_t num);
void gj_h_717d8c(void *self, uint32_t r1, uint32_t r2, uint32_t r3);
void gj_h_718020(void *self, uint32_t r1);
void gj_h_7180e0(void *self, uint32_t r1);
void gj_h_7182f0(void *self, uint32_t r1);
void gj_h_71860c(void *self, uint32_t r1, uint32_t r2);
void gj_h_71877c(void *self);
void gj_h_718998(void *self);
void gj_h_718ca8(void *self);
void gj_h_718e44(void *self, uint32_t r1);
void gj_h_718f1c(void *self, uint32_t r1);
void gj_h_718fec(void *self);
void gj_h_71917c(void *self, uint32_t r1);
int gj_cat7(void *self, uint32_t num);     /* 1 = 4U has a handler (em093_atk.c) */
void gj_cat10(void *self, uint32_t num);   /* em093_react.c */
void gj_cat11(void *self, uint32_t num);
void gj_cat12(void *self, uint32_t num);   /* em093_cat1.c */
void gj_cat13(void *self, uint32_t num);

/* ---- class slots (em093.c; GU 130 / 137 / 144, the mode byte, condition 2 and the theme in em093_slots.c) ---- */
uint32_t gj_stage4u(void *self);                     /* his 4U stage number from GU's, 0 = none of his */
int gj_cond2(void *self);                            /* AI condition 2: a wall 400 ahead */
void em093_mode_frame(void *self);                   /* 4U slot 66's W+0x1c9 at GU's move start */
void em093_spawn_setup(void *self, uint32_t flag);   /* GU 118 = 4U 39 0x718c0c */
void em093_state_frame(void *self);                  /* GU 119 = 4U 40 0x718c5c */
void em093_action_start(void *self, uint32_t cat, uint32_t num);   /* GU 129 = 4U 47 0x71ba6c */
int em093_cond(void *self, uint32_t id);             /* GU 133 = 4U 51 0x71bdc4 */
int em093_break_flinch(void *self, uint32_t part);   /* GU 143 = 4U 60 0x71c028 */
void em093_net_get(void *self, uint8_t *out, uint32_t size);         /* GU 171 = 4U 78 0x71c074 */
void em093_net_set(void *self, const uint8_t *in, uint32_t size);    /* GU 172 = 4U 79 0x71c050 */
void em093_snore(void *self);                        /* 4U 77 0x71bf68, run from GU 119 */
void em093_slots_register(uint32_t *vt);
void em093_register_class(void);
