/* Dah'ren Mohran: uEm092_00, the port of 4U uEm046 (DTI 0x10b7198, vtable 0xe6815c, code 0x829840..0x835f00) as a
 * new GU class derived from uFestaEnemy (Dalamadur's uEm090_00 is the pattern). notes: monsters/4u/dahren_mohran/notes/
 * plan.md ("Module work"), study-4u.md. Marks in comments: C = read in code, S = strong, G = guess.
 *
 * The framework contract shared by every em092_*.c file (one file per part, see plan.md "Module files"):
 * - Each 4U action handler becomes `void dah_h_<4U address>(void *self, uint32_t r1, uint32_t r2)` (r1 / r2 = the
 *   values 4U's dispatcher passes), translated literally in 4U call order, 4U frames / timers unchanged.
 * - The class-private 4U work fields [this+0x8d88] + off (= 4U W + off, off < 0x100: the em046 ctor stores W there,
 *   C 0x835e30) live in our own block F_W: DAH_W(T, self, off) with the 4U offset. 4U base fields (W + 0x100 and
 *   up) map to GU's record (REC(self) + GU offset): only through a mapping with evidence (game.h, em090.h, below);
 *   an unmapped one is dah_stub()'d, never guessed silently.
 * - A 4U call without a checked GU counterpart: dah_stub(self, "what 0xADDR", a, b) (logged, budget) and go on.
 * - Shell posts go through dah_shell_4u() (em092_shell.c) with the 4U wrapper address and its arguments as 4U passes
 *   them; the ship (tilt actions, ship object) and the gong flags through dah_ship_*() / dah_gong_*() (em092_ship.c). */
#pragma once
#include "game.h"
#include "alloc.h"          /* allocations.toml (tools/alloc.py): DAHREN_MOHRAN_* */

#define EM092_ID      DAHREN_MOHRAN_EM_ID    /* 0x5c */

/* ---- our fields after the base object (0xcac0 = work pointer, set by the ctor) ---- */
#define F_BUSY        0xcac4   /* u16 action serial + 1 of the running handler (AI think blocked) */
#define F_FRAMES      0xcac8   /* u32 frames run (slot 125) */
#define F_LASTACT     0xcacc   /* u16 last logged action (cat << 8 | num) | 0x8000 */
#define F_CTL         0xcace   /* u8 controlled flag last logged (0xff = never) */
#define F_OWNER       0xcacf   /* u8 owner index last logged */
#define F_TIMER2      0xcad0   /* float spare per-action timer (port-only bookkeeping, never a 4U value) */
/* 0xcad4..0xcaff: framework reserve (dah.c) */
#define F_W           0xcb00   /* 0x100 bytes: 4U W + 0x00..0xff, the uEm046 fields (DAH_W) */
#define F_WALK        0xcc00   /* 0x80 bytes: walk-set state (em092_walk.c) */
#define F_SHIP        0xcc80   /* 0x80 bytes: ship / gong state (em092_ship.c) */
#define F_SLOTS       0xcd00   /* 0x80 bytes: per-frame / spawn / part state (em092_slots.c) */
#define F_ACT         0xcd80   /* 0x80 bytes: action scratch (em092_act*.c; each file names its own offsets here) */
#define F_SHELL       0xce00   /* 0x80 bytes: shell bookkeeping (em092_shell.c) */
#define DAH_SIZE      (SIZE_uFestaEnemy + 0x3c0)   /* = 0xce80 */
#define DAH_W(T, self, off) FIELD(T, self, F_W + (off))   /* 4U [this+0x8d88] + off = W + off, off < 0x100 */

/* uEm046's own work fields (4U ctor 0x835dfc / slot 39 0x82b4f0 / slot 40 0x82b85c, C for the writes; meanings S/G) */
#define DW_REC_IDS    0x00     /* u16[6] record IDs, -1 = none (ctor); slot 39 stores 0x926044's result in [0] */
#define DW_REC_B      0x0c     /* u8[6] 0xff (ctor) */
#define DW_FLAGS      0x12     /* u16 flags: bit 0 / 0x20 read by AI conditions 5 / 7, bit 0x10 cleared every frame,
                                  bits 2 / 8 by slot 40 */
#define DW_COUNT14    0x14     /* u8: AI condition 1 (!= 0); slot 47 counts it up on 7.7 (C) */
#define DW_REPEL      0x15     /* u8: 1 while HP <= 30 % (slot 40, with sQuest+0xad2a) */
#define DW_F18        0x18     /* float (ctor 0.0) */
#define DW_U1C        0x1c     /* u16 (ctor -1) */
#define DW_RANK1E     0x1e     /* u8 0..2: index into the 4U s16 table 0xfe95c4 for 0x93cfd4 (slots 39 / 47) */
#define DW_SHELL20    0x20     /* void *[2] uShell020 objects (0x835cf8); AI condition 9 reads [0] +0xf2 */
#define DW_YAW50      0x50     /* u16: slot 47 copies the yaw W+0x1ac here on 6.31..6.34 (C) */
#define DW_EFF54      0x54     /* void *[3] effects of 0xc0a9d4 (slot 39), released by 0x835594 */
#define DW_MATCTL     0x60     /* material controller (slot 39), +0x64 / +0x68 anims, +0x6c u8 */

/* ---- 4U base work fields with their GU record offsets (C unless marked) ---- */
#define REC(self)     FIELD(uint8_t *, self, EN_RECORD)
#define STEP(self)    FIELD(uint8_t, REC(self), REC_STEP0)   /* 4U W+0x144 */
#define STEP1(self)   FIELD(uint8_t, REC(self), REC_STEP1)   /* 4U W+0x145 */
#define STEP2(self)   FIELD(uint8_t, REC(self), REC_STEP2)   /* 4U W+0x146 */
#define MODE(self)    FIELD(uint8_t, REC(self), REC_MODE)    /* 4U W+0x1c9 */
#define STATE(self)   FIELD(uint8_t, REC(self), REC_STATE)   /* 4U W+0x1c8 */
#define REC_TIMER     0x1bc    /* float per-action timer [4U W+468] (em090.h, C) */
#define TIMER(self)   FIELD(float, REC(self), REC_TIMER)
#define REC_HP_FLOOR  0x380    /* float HP floor ratio [4U W+0x3f8] (em090.h, C) */
#define POS(self)     ((float *)(REC(self) + REC_POS_X))      /* 4U W+408 (0x198) x, y, z */
#define YAW(self)     FIELD(uint32_t, REC(self), REC_YAW)    /* 4U W+0x1ac (u16 in u32) */
#define VEL(self)     ((float *)(REC(self) + REC_VEL))        /* 4U W+352 */
#define ACC(self)     ((float *)(REC(self) + REC_ACCEL))      /* 4U W+368 */
#define VSPEED(self)  FIELD(float, REC(self), REC_VSPEED)    /* 4U W+384 */
/* 4U W+0x1c0 em number, W+0x1ca / +0x1cb action = GU this+0x73e0 / +0x73e1 (EN_ACT_CAT / NUM) */
/* 4U W+0xb15 / +0xb16 = the think's state bytes of ops 5a / 5b (index 0 / 1) = GU this+0x7305 / +0x7306 (C, test 5
 * 2026-12-12: 4U op 5a 0x9527c0 / op 5b 0x9527fc read W+0xb15 + index, GU op 5a 0x84430 / op 5b 0x84450 this+0x7305 +
 * index; 4U's get / set pair 0x944dbc / 0x944d98 = GU 0xb17d8 / 0xb17f4, the same bodies). Before 0.2.11 it was
 * "unmapped" and kept in a private copy (SL_B15). */
#define EN_TL_STATE   0x7305

/* ---- 4U frame checks / timers (em090.h, C) ---- */
typedef int (*atFrame_t)(void *self, float frame);
#define atFrame  FN(atFrame_t, 0xb0a30)    /* [0x941dbc]: the motion reached frame s0 */
#define atFrameB FN(atFrame_t, 0xb0a6c)    /* [0x94a50c]: the same with the impl's r2 = 1 */
#define motionCheckB FN(motionCheck_t, 0xb0a60)   /* [0x93906c] */
#define timerUp FN(int (*)(void *, float *, float), 0x72708)   /* t += this+28 * s0 (s0 = 1.0: em090_act.c) */
/* setAction(cat, num, mode 1) + same-frame restart [0x92b178] (em090.h, C) */
#define setActionNow FN(setActionNext_t, 0x76a58)
/* vertSet(self, v): rec+0x5c = v, rec+0x1b9 = 1 [0x916140] (em007_01 port, C) */
#define vertSet FN(void (*)(void *, float), 0xbf7bc)
/* setBattleState(self, 1) [0x91b158] (em090.h, S) */
#define setBattleState FN(void (*)(void *, uint32_t), 0xbcb9c)
/* 4U 0x9197c0(this, table, flag) = GU reaction-sequence player 0xa134c (dala_react.c, C; tables in GU format) */
#define reactPlay FN(void (*)(void *, const void *, uint32_t), 0xa134c)

/* ---- quest state that 4U reads from sQuest ([0xfbeffc]) ----
 * dah_prologue(): 4U sQuest+0xad64 & 0x800. Readers (C, every +0xad64 reader listed 2026-12-10): em046 (spawn, slots
 * 40 / 47 / 51 / 55, 7.7, 7.8, 7.19, 6.x), stage 6's setup 0x656974, three generic enemy sites. Its writer was not
 * found. The only other 4U quest on stage 6 is the hidden m00100 (all its texts "???"): the game's prologue on the
 * sandship (S). The six ported quests are not that quest: 0 (S).
 * dah_story(): 4U sQuest+0xad20 (s8) = the scripted step counter of a tutorial / prologue quest (C, 2026-12-10, how
 * found: every store traced from the `add #40960; add #3360` / literal-pool forms): zeroed by the sQuest ctor
 * 0x6bccec (0x6bcfec) and by the quest reset vt slot 10 0x6bad18 (0x6bb010; S that it runs per quest); every
 * non-zero writer is a step machine of a scripted quest: compare-and-set steps (0x3e35f8 9 -> 10, 0x831390, the gong
 * press 0xb5b55c 14 -> 15, 0xc75328 / 0xc74c54 15 -> 16 / 14 gated by quest number 1002 (0x6b9194), 0x7ba1xx 5 / 13
 * / 18, 0xb0fd40, 0x6b4658 for quests 101 / 102 with +0xad64 0x800); em046's own writers sit in prologue branches
 * (0x82bf8c, slot 56 0x8350xx). The +1 / set writers in player / NPC tutorial code (0x32d720, 0x32da3c, 0x7ab2ac,
 * 0x7ca61c, 0x1d54e8, 0x5f253c, 0xba104c, 0x6a6274, 0x6b0550) were not each gate-traced (S). Its readers 0x682be4 /
 * 0x1c45b4 are tutorial gates too. em046 reads it in AI conditions 10..13 (>= 5 / 9 / 11 / 14), slots 40 / 47 and
 * reaction 176, all prologue branches but the conditions. On the six ported (non-scripted) quests it is 0 in 4U, so
 * DAH_STORY = 0 (em092.c) is 4U's value (S), and conditions 10..13 are false as in 4U. */
int dah_prologue(void);
int dah_story(void);
/* 4U stage / area: W+0x14b (stage) / W+0x14c (area) = GU this+0x1053 EN_STAGE / this+0x1054 EN_AREA (game.h,
 * module/stage_alias.c, S: adjacent bytes in both games); 4U's [stage]+0xc8c (stage no) / +0xc90 (area of the stage,
 * the local player's) = GU dah_on_desert() / playerArea 0x4971c (module/shell.c). 4U "stage == 6" = dah_on_desert(). */
#define EN_AREA_B 0x1054
int dah_on_desert(void);
void dah_set_repel(void *self, uint32_t on);   /* 4U sQuest+0xad2a = on (the repel reward list), em092_slots.c */

/* ---- framework (dah.c) ---- */
void dah_fields_init(void *self);
void dah_begin(void *self);                          /* 4U "strb 1, [W, #0x144]" + AI think blocked */
void dah_busy(void *self);
void dah_chain(void *self, uint32_t cat, uint32_t num);   /* 4U setActionNext 0x94ef9c (GU 0x76984) */
void dah_end(void *self);                            /* 4U vcall vt+0x164 (slot 89, not overridden by em046) =
                                                        GU slot 247 (base 0x75224) */
int dah_think_blocked(void *self);                   /* GU slot 253 */
int dah_timer(void *self);                           /* 4U timerDown(&W+468) 0xb0709c */
int dah_at(void *self, float frame);                 /* 4U motionCheck(0, 0, frame, 0) 0x91ab1c */
void dah_motion_keep(void *self, uint32_t motion, uint32_t flags, float blend, float start);   /* 4U 0x920058 */
void dah_attack(void *self, uint32_t slot, uint32_t index, uint32_t param);   /* 4U 0x933144 / 0x914dfc (param 0) */
void dah_stub(void *self, const char *what, uint32_t a, uint32_t b);   /* logged 4U call without a GU mapping */
void dah_log_action(void *self, const char *how);
void dah_ctl_log(void *self);
/* 4U 0xaac930: piecewise-linear curve {key, value} pairs, a negative key ends it with its value (em089_efx.c, C) */
float dah_curve(const float *keys, float t);
/* 4U 0x922288(this, curve) = curve at the current motion frame [this+656] * layer speed [this+576+92] (C, 0x922288)
 * = GU motionFrame 0xb09e4 / this+MOT_SPEED */
float dah_curve_motion(void *self, const float *keys);

/* ---- action dispatch (4U slot 44 0x833164 -> GU slot 125, em092_act.c); each category's entry is in its file ---- */
void em092_act_run(void *self);
void dah_cat0(void *self, uint32_t num);    /* 0x82a224 (em092_move.c) */
void dah_cat1(void *self, uint32_t num);    /* 0x831e4c (em092_move.c) */
void dah_cat2(void *self, uint32_t num);    /* 0x83144c (em092_move.c) */
void dah_h_829884(void *self, uint32_t r1, uint32_t r2);   /* cat 3.0..3.4 (em092_move.c) */
void dah_h_829e9c(void *self, uint32_t r1, uint32_t r2);   /* 13.3 (em092_move.c) */
void dah_h_82a0e4(void *self, uint32_t r1, uint32_t r2);   /* 11.0, 13.4 (em092_move.c) */
void dah_cat6(void *self, uint32_t num);    /* 0x832358 (em092_act6.c) */
void dah_cat7(void *self, uint32_t num);    /* 0x82ec18 (em092_act7a.c) */
void dah_h_82bd90(void *self, uint32_t r1, uint32_t r2);   /* 7.0 / 7.15 / 13.7 (em092_act7a.c) */
/* cat 7 handlers (dispatcher 0x82ec18 in em092_act7a.c): 0x82bd90..0x82d1d8 in em092_act7a.c, 0x82d908..0x82eda4 in
 * em092_act7b.c (r1 / r2 as 4U's dispatcher passes them) */
void dah_h_82c0f8(void *self, uint32_t r1, uint32_t r2);
void dah_h_82c2f8(void *self, uint32_t r1, uint32_t r2);
void dah_h_82c494(void *self, uint32_t r1, uint32_t r2);
void dah_h_82c63c(void *self, uint32_t r1, uint32_t r2);
void dah_h_82c81c(void *self, uint32_t r1, uint32_t r2);
void dah_h_82c93c(void *self, uint32_t r1, uint32_t r2);
void dah_h_82cea4(void *self, uint32_t r1, uint32_t r2);
void dah_h_82d1d8(void *self, uint32_t r1, uint32_t r2);
void dah_h_82d908(void *self, uint32_t r1, uint32_t r2);
void dah_h_82dc74(void *self, uint32_t r1, uint32_t r2);
void dah_h_82e060(void *self, uint32_t r1, uint32_t r2);
void dah_h_82e2f4(void *self, uint32_t r1, uint32_t r2);
void dah_h_82e5d0(void *self, uint32_t r1, uint32_t r2);
void dah_h_82e6e8(void *self, uint32_t r1, uint32_t r2);
void dah_h_82eda4(void *self, uint32_t r1, uint32_t r2);
void dah_cat10(void *self, uint32_t num);   /* 0x8320ec (em092_react.c) */
void dah_cat11(void *self, uint32_t num);   /* 11.n != 0: 0x9197c0(this, 0xfe99a4, 0) (em092_react.c) */

/* ---- class slots (em092_slots.c): GU slot = 4U slot (notes/enemy-class.md, tools/slotmap.py) ---- */
void em092_spawn_setup(void *self, uint32_t flag);   /* GU 118 = 4U 39 0x82b4f0 */
void em092_state_frame(void *self);                  /* GU 119 = 4U 40 0x82b85c */
void em092_action_start(void *self, uint32_t cat, uint32_t num);   /* GU 129 = 4U 47 0x834ae8 */
int em092_cond(void *self, uint32_t id);             /* GU 133 = 4U 51 0x8352b0 */
void em092_slots_register(uint32_t *vt);             /* the other overridden slots (vt = our vtable address point) */
void em092_delete_parts(void *self);                 /* object delete: whatever em092_slots.c holds */

/* ---- walk sets (em092_walk.c, Dalamadur's dala_walk.c pattern) ---- */
void dah_walk_spawn(void *self);
void dah_walk_release(void *self);
void dah_walk_frame(void *self);

/* ---- ship and gong (em092_ship.c; map side: maps/4u/great_desert/notes/plan.md) ---- */
void dah_ship_act(void *self, uint32_t idx);         /* 4U 0x832d00(this, idx): ship KowareObj action + SE 206 */
void *dah_ship_obj(void *self);                      /* 4U 0x6c6618(stage, 2): the ship object (0 = none) */
void dah_gong_clear(void *self);                     /* 4U 0x5aa0c0 (7.7 frame 100, prologue only, C) */
void dah_gong_set(void *self);                       /* 4U 0x6a633c (7.7 frame 340, prologue only, C) */
void dah_ship_frame(void *self);                     /* per frame (slot 119), whatever the ship side needs */
int dah_ship_moving(void);                           /* 4U 0x6c6e0c(stage, 2): the ship's deck is moving (C) */
void dah_ship_release(void *self);
void dah_ship_stage(void);                            /* stage gimmick frame: deck walls per tilt + ballistas' roll */

/* ---- shells (em092_shell.c): one entry for every 4U shell wrapper, arguments as 4U passes them ---- */
typedef struct {
    uint32_t r[4];      /* r0..r3 (r[0] = this unless 4U passes something else) */
    uint32_t stk[6];    /* the caller's stack arguments [sp], [sp+4], ... */
    float s[4];         /* s0..s3 */
    const void *ptr[2]; /* pointer arguments the caller built on its stack (positions, ...), already translated */
} dah_call4u;
void *dah_shell_4u(void *self, uint32_t wrapper4u, const dah_call4u *c);   /* 0x661d18 / 0x661f6c / 0x6620c4 /
                                                                              0x6621a0 */
void dah_shell_frame(void *self);
void dah_shell_release(void *self);
/* uShell020 methods (em092_shell020.c) and the class helper 0x835cf8 (em092_move.c, the one copy) */
uint32_t dah_shell20_state(void *sh);   /* 4U +0xf2: 0 on the back, 1 flying, 2 landed; 0 for an unknown pointer */
void dah_shell20_break(void *sh);       /* 4U part-2 break (slot 64): +0x26c = 0 when +0xf2 == 0 */
void dah_shell20_launch(void *sh, const float *target, const float *vel, const float *acc, uint32_t station,
                        uint32_t flag);   /* 4U 0xc743a4 */
void dah_835cf8_post(void *self, float s0);   /* 4U 0x835cf8: uShell020 into W+0x20 */
void dah_station_set(uint32_t station, uint32_t flag);   /* 4U 0x6c3000: a rock blocks (0) / frees (1) a station */
void dah_label_tick(int desert);   /* the integrity gauge's label (em092_ship.c) */
void dah_station_tick(void);   /* the blocked stations' prompts off (em092_shell020.c) */

/* ---- shared helpers between the files (C unless marked; each file's header says more) ---- */
uint32_t *dah_state_word(void *self);   /* 4U W+0x7a14 parts state word, kept in F_SLOTS+0 (em092_slots.c) */
void dah_records_spawn(void *self);     /* the back mining records (em092_slots_48.c) */
void em092_slots_spawn_reset(void);     /* the Great Desert camp exit flag (em092_slots.c slot 261) */
int dah_camp_exit_c(uint32_t *regs);    /* hook dah_camp_exit (module/build.py) */
/* area move 1 -> 2 (em092_area.c): 4U ops 03 / 06 / 5d as port-only AI conditions (the AI table's op-0x6f blocks,
 * tools/build_em092_arc.py area_moves checks these ids), the route end per frame, the hunters' move (slot 261) */
#define DAH_COND_OP03 80
#define DAH_COND_OP06 81
#define DAH_COND_OP5D 82
int dah_area_cond(void *self, uint32_t id);
void dah_area_spawn(void *self);
void dah_area_frame(void *self);
void dah_rope_frame(void);           /* em092_rope.c: the pull-back from the sand (4U 6/48..52), local trigger */
void dah_ropeline_tick(void);        /* em092_ropeline.c: 4U's rope line (0x3281c8), every hunter, every machine */
void dah_dust_tick(void);            /* em092_dust.c: 4U's rope / deck-fall dust at the hunter, every hunter, every machine */
void dah_deck_frame(void *pl, int hold); /* em092_deck.c: 4U's deck reactions (local trigger, area 1) */
#define DAH_CRAWL_ACT 387u                  /* GU kind-1 action of 4U 0/121 (em092_deck.c CRAWL_ACT) */
int dah_deck_crawl(void *pl);               /* em092_deck.c: 4U 0/121, from dah_rope_act_c; 1 = ran */
int dah_ship_hold(void);             /* em092_ship.c: the ship in 4U's 19 / 20 hold (reactType 5 kept) */
int dah_ship_info(uint32_t *act, uint32_t *status, uint32_t *id, uint32_t *area);   /* em092_ship.c: the ship kobj */
void dah_deck_cam(uint32_t *regs);   /* em092_deck.c: 4U's deck side camera, from dah_rope_cam_c (hook 0x25434) */
void dah_rope_stage(void);           /* em092_rope.c: the faint's sink on the sand (4U 0xb2172c), its per-frame reset */
void dah_area_hunters(void *self);
void dah_records_release(void *self);
void dah_carve_points(void *self);      /* 4U 0x926044 kinds 0 / 1 at the 11.0 / 13.4 end (em092_slots_48.c) */
void dah_carve_release(void *self);     /* their GU points freed with the monster object */
void dah_walk_enable_all(uint32_t on);  /* walk pieces on / off for a hunter / camera ray (em092_walk.c) */
int dah_walk_strip_query(const float *p, float up, float down, float *y_out, uint32_t *joint);   /* WALK section */
int dah_walk_live(void);                /* 1 = pieces registered here (dala_walk.c's hooks then include Dah'ren) */
void *dah_walk_owner(void);             /* the live Dah'ren holding the walk pieces, or 0 (gong ring's effect owner) */
void dah_arrows_release(void *self);    /* climb-arrow effects killed (deleting destructor, em092_slots.c) */
void dah_inhale_post(void *self);       /* 7.21's em046_001, stopped where 4U stops it (em092_slots.c) */
void dah_831d48_ship_hit(void *self, uint32_t idx);   /* 4U 0x831d48: ship damage {30,60,120,20}[idx] (em092_act7a.c) */
void dah_82b44c_aim(const float *from, const float *to, float *out, float g, float tmin, float speed);
void dah_83161c_rock(void *self, uint32_t idx, float radius);
void dah_bfded0_quake(void *self, uint32_t id);   /* 4U 0xbfded0: camera shake without position (S) */
void dah_8315a0_quake(void *self, int32_t joint, uint32_t id);   /* 4U 0x8315a0: shake at a joint, ground y
                                                                     (em092_act7b.c) */
void dah_8334bc_hold(void *self);                 /* 4U 0x8334bc (em092_act7b.c) */
void dah_ship_damage(void *self, float dmg);      /* 4U 0x9409b8 -> GU 0x3aec00 (em092_ship.c) */
uint32_t dah_gong_state(void);                    /* map side: bit 0 struck, bit 1 armed (em092_ship.c) */
uint32_t dah_gong_time(void);
int dah_gong_strike(uint32_t countdown);

/* ---- music (dah_bgm.c) ---- */
void dah_bgm_register(void);
void dah_bgm_eiyu(uint32_t on);   /* 4U [sQuest-side]+0x1779 = on: slot 47 on 10/136 (1), Dah'ren spawn (0) */
