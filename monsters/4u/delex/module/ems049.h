/* Delex: uEms049_00, the port of 4U uEm062 (DTI 0x10b7728, vtable 0xe69084, code 0x86fcfc..0x8790xx) as a GU small
 * class on uFestaEnemy (Dah'ren's em092.h is the pattern: notes/plan.md "Phase 4"). C = read in code, S = strong,
 * G = guess. 4U = MH4U v1.1 (EUR) code.bin, GU = MHGU 1.4 main (all through MAIN / FN).
 *
 * The contract (the same as em092.h):
 * - Each 4U action handler becomes `void dlx_h_<4U address>(void *self, uint32_t r1)` (r1 = the value 4U's dispatcher
 *   passes), translated literally in 4U call order, 4U frames / timers unchanged.
 * - The class-private 4U fields (4U W = [this+0x8d88] + off) live in our block F_W. 4U base fields (W + 0x100 and up)
 *   map to GU's record only through a mapping with evidence (game.h, em092.h).
 * - A handler that is not ported yet ends the action at once and logs it (dlx_not_ported): never a silent stand-in.
 *   Phase 4 (2026-12-11) ported only the dispatcher and the small inline handlers (3/2, 12/0); the class does NOT
 *   spawn (module/small_port.c, switch SMALL_PORT_SPAWN off). */
#pragma once
#include "game.h"
#include "alloc.h"          /* allocations.toml (tools/alloc.py): DELEX_* */

/* ---- our fields after the base object (0xcac0 = work pointer, set by the ctor) ---- */
#define F_BUSY        0xcac4   /* u16 action serial + 1 of the running handler (AI think blocked) */
#define F_NETLOG      0xcac6   /* u8 1 = the "who decides" log line of this object is written (ems049_slots.c) */
#define F_FRAMES      0xcac8   /* u32 frames run (slot 125) */
#define F_LASTACT     0xcacc   /* u16 last logged action (cat << 8 | num) | 0x8000 */
#define F_W           0xcad0   /* 0x100 bytes: 4U W + 0x00..0xff (the uEm062 fields, DLX_W) */
#define EMS049_SIZE   (SIZE_uFestaEnemy + 0x110u)   /* = 0xcbd0 */
#define DLX_W(T, self, off) FIELD(T, self, F_W + (off))

/* ---- 4U base work fields with their GU record offsets (em092.h, C) ---- */
#define REC(self)     FIELD(uint8_t *, self, EN_RECORD)
#define STEP(self)    FIELD(uint8_t, REC(self), REC_STEP0)   /* 4U W+0x144 */
#define VSPEED(self)  FIELD(float, REC(self), REC_VSPEED)    /* 4U W+384 */

/* 4U 0x93e7b4 -> s0 = [0x7135c(this)]+16 = GU 0xbf6e8 (game.h / Monoblos sleepHeight, C) */
typedef float (*dlx_self_f_t)(void *self);
#define dlxGroundHeight FN(dlx_self_f_t, 0xbf6e8)
/* vertSet(self, v): rec+0x5c = v, rec+0x1b9 = 1 [0x916140] (em092.h, C) */
#define dlxVertSet FN(void (*)(void *, float), 0xbf7bc)
/* 4U 0x911ad0 = setTargetMode(4) + setAction(0, 7, mode 2) unless category 11, think request = GU slot 250
 * (Dah'ren em092_move.c header, C) */
#define SLOT_ACTION_END_7 250

/* ---- phase 5 (2026-12-12): GU twins of uEm062's unpaired 4U calls (plan.md "Phase 5"). Not called yet: the
 * handlers that use them (slots 39 / 40, 6.x) come next. C = same body read in both games. ---- */
/* pack manager: 4U [0x8718a4 literal] -> GU word MAIN(0x1851fe0) (GOT 0x1838bc0, read so at 0x10c881c / 0x65c2c, C) */
#define DLX_PACK_MGR (*(void **)MAIN(0x1851fe0))
/* pack kind of a monster: 4U 0x6834b4(mgr, em, W+0x797e) -> GU 0x62e24(mgr, u16 ID) (C role; GU dropped the variant
 * argument and renumbered the kinds; Delex 0x1031 is not in GU's table -> 1, 4U gives 3 / 4 / 5 by W+0x797e) */
#define dlxPackKind FN(uint8_t (*)(void *, uint32_t), 0x62e24)
/* pack record by (kind, group): 4U 0x683590 (global table, 10 x 0x50) -> GU 0x62ca4(mgr, kind, group) (table at
 * mgr+0x25c0, 10 x 0x50; C). Record +0x1c = leader (4U 0x8718fc) */
#define dlxPackFind FN(void *(*)(void *, uint32_t, uint32_t), 0x62ca4)
/* pack claim: 4U 0x683a00(x, rec, prio, owner) -> GU 0x656b4 (C: same body, record byte +0x18 -> +0x14, then the
 * send 0x683a5c(.., 6, 0) -> GU 0x66910(.., 6, 0)). NOT callable on the port's own records (4U layout; GU's sender
 * would ship their bytes online): the macro is gone since 2026-12-13, the class calls pk_683a00 (ems049_pack.c). */
/* timer reached: W+412 <= W+0x624 (+ s0 * speed factor when W+0x620 == 1) [0x91adb4] -> GU 0xbf5a0 (rec+0x44 /
 * +0x5b4 / +0x5b0 / 428 * 432; C, same body) */
#define dlxTimerReached FN(int (*)(void *, float), 0xbf5a0)
/* W+0x7984 state: set 1 + net flag [0x922090] -> GU 0xbc800; set 2 [0x9150fc] -> GU 0xbc874; get [0x932ed0] -> GU
 * 0xbc89c (rec+0x5cbb; 4U's em list 81 / 84..87 / 104 / 123 is GU's this+0x15e9 bit 4; C, same bodies) */
#define dlxHideSet1 FN(void (*)(void *), 0xbc800)
#define dlxHideSet2 FN(void (*)(void *), 0xbc874)
#define dlxHideGet FN(uint8_t (*)(void *), 0xbc89c)
/* sub-state pair: 4U 0x91b0c8(this, a, b): W+0x79af / +0x79b0 changed -> store, W+0x79b4 = 0.0 -> GU 0xba8e0(this,
 * a, b, 0) (rec+0x5cdc / +0x5cdd / +0x5ce0; S: same core, GU adds argument r3 and a 6 / 1 special case) */
#define dlxSubState FN(void (*)(void *, uint32_t, uint32_t, uint32_t), 0xba8e0)
/* W+0x5ec = 1 [0x915d54] -> GU 0xbd4a8 (rec+0x5ac = 1; C: uEm061 0x86e404 and its GU twin 0x10ed8e4 call it at the
 * same place after 0x922cd8 / 0x93c6c8 = GU 0x7fcbc / 0xc0410) */
#define dlxFlag5ec FN(void (*)(void *), 0xbd4a8)

/* ---- framework (ems049_act.c) ---- */
void dlx_fields_init(void *self);
void dlx_begin(void *self);
void dlx_end(void *self);                 /* 4U vcall vt+0x164 = GU slot 247 */
int dlx_think_blocked(void *self);        /* GU slot 253 */
void dlx_not_ported(void *self, uint32_t addr4u);
void ems049_act_run(void *self);          /* GU slot 125 = 4U slot 44 0x871b0c */

/* ==== ems049_move.c (2026-12-13): categories 0 / 3 / 7; r1 = what 4U's dispatcher passes ==== */
/* shared helpers, defined in ems049_act.c (Dah'ren's dah.c bodies) */
void dlx_stub(void *self, const char *what, uint32_t a, uint32_t b);   /* logged 4U call / field without a GU mapping */
void dlx_chain(void *self, uint32_t cat, uint32_t num);                /* 4U setActionNext 0x94ef9c (GU 0x76984) */
void dlx_deck_floor_log(void *self, const char *where);   /* log only: floor word, ground y, AI condition 3 (move.c) */
void dlx_motion_keep(void *self, uint32_t motion, uint32_t flags, float blend, float start);   /* 4U 0x920058 */
float dlx_curve(const float *keys, float t);                           /* 4U 0xaac930 */
float dlx_curve_motion(void *self, const float *keys);                 /* 4U 0x922288 */
/* GU slot 248 = 4U 0x94dcbc: setTargetMode(1) + action (0, 3) (game.h SLOT_ACTION_END_3; Stygian em057_01, C) */
void dlx_h_873134(void *self, uint32_t r1);   /* cat 0, all numbers (r1 unused) */
void dlx_h_872810(void *self, uint32_t r1);   /* 3/0, 3/1, 3/7 (r1 = 0 / 1 / 2) */
void dlx_h_872b84(void *self, uint32_t r1);   /* 3/3, 3/4 (r1 = 0 / 1) */
void dlx_h_872df4(void *self, uint32_t r1);   /* 3/5 */
void dlx_h_910cf8(void *self);                /* 3/6 (uEnemy base 0x910cf8) */
void dlx_7_0(void *self);                     /* 7/0 0x8703d4 (inline in 0x870384) */
void dlx_7_1(void *self);                     /* 7/1 0x870470 */
void dlx_7_3(void *self);                     /* 7/3 0x870520 */
void dlx_7_4(void *self);                     /* 7/4 0x870588 */
void dlx_7_5(void *self);                     /* 7/5 0x870640 */
void dlx_7_9(void *self);                     /* 7/9 0x870798 */
void dlx_h_873630(void *self, uint32_t r1);   /* 7/2 */
void dlx_h_873890(void *self, uint32_t r1);   /* 7/6 */
void dlx_h_8739e8(void *self, uint32_t r1);   /* 7/7, 7/8, 7/10 (r1 = 0 / 1 / 2) */
/* ==== end of the ems049_move.c section ==== */

/* ==== ems049_act6a.c (2026-12-13): the first half of category 6 (4U 0x870e84, numbers of 0x870f54..0x875310);
 * r1 = what 4U's dispatcher passes ==== */
/* class helpers of ems049_slots.c that the handlers call where 4U calls these addresses */
void dlx_876c2c(void *self, void *pack);
void dlx_8718a8_follow(void *self);           /* 4U 0x8718a8: the pack swim speed into the velocity's z */
int dlx_8719ec_turn(void *self);              /* 4U 0x8719ec: 1 = it set 3/0 */
/* helpers of ems049_move.c, made global for the handler files (bodies unchanged) */
uint32_t dlx_atan_u16(float y, float x);                  /* 4U 0x568c8c */
float dlx_dist2_xz(const float *a, const float *b);       /* 4U 0xaacdd8 */
int dlx_bits_gt(float a, float b);                        /* 4U `vmov r0, s0; cmp r0, r1; bgt` */
void dlx_872194(void *self, uint32_t r1, float s0);       /* 4U 0x872194 */
int dlx_936894(void *self, uint32_t key, float *out);     /* 4U 0x936894 (STUB: no point, out = 0) */
void dlx_6_0(void *self);                     /* 6/0 0x870f54 (inline in 0x870e84) */
void dlx_6_6(void *self);                     /* 6/6 0x8710a8 */
void dlx_6_7(void *self);                     /* 6/7 0x871168 */
void dlx_6_8(void *self);                     /* 6/8 0x8711dc */
void dlx_6_17(void *self);                    /* 6/17 0x871348 */
void dlx_6_38(void *self);                    /* 6/38 0x871574 */
void dlx_h_873e70(void *self, uint32_t r1);   /* 6/1, 6/28 (r1 = 0 / 1) */
void dlx_h_874148(void *self, uint32_t r1);   /* 6/2, 14, 16, 19, 24, 25, 27 (r1 = 0..6) */
void dlx_h_8745a4(void *self, uint32_t r1);   /* 6/3, 6/10, 6/11 (r1 = 0 / 1 / 2) */
void dlx_h_874748(void *self, uint32_t r1);   /* 6/4 (r1 unused) */
void dlx_h_8748d4(void *self, uint32_t r1);   /* 6/5, 6/18 (r1 = 0 / 1) */
void dlx_h_8749bc(void *self, uint32_t r1);   /* 6/9, 6/23 (r1 = 0 / 1) */
void dlx_h_874c48(void *self, uint32_t r1);   /* 6/12 (r1 unused) */
void dlx_h_8751dc(void *self, uint32_t r1);   /* 6/13, 6/32 (r1 = 0 / 1) */
void dlx_h_875310(void *self, uint32_t r1);   /* 6/15, 6/22 (r1 = 0 / 1) */
/* ==== end of the ems049_act6a.c section ==== */

/* ==== ems049_act6b.c (2026-12-13) ==== the second half of category 6 (4U 0x870e84, numbers of 0x87575c..0x876adc);
 * r1 = what 4U's dispatcher passes */
void dlx_h_87575c(void *self, uint32_t r1);   /* 6/20, 6/21 (r1 = 0 / 1) */
void dlx_h_875be4(void *self, uint32_t r1);   /* 6/26 (r1 unused) */
void dlx_h_875d3c(void *self, uint32_t r1);   /* 6/29, 6/30 (r1 = 0 / 1) */
void dlx_h_876110(void *self, uint32_t r1);   /* 6/31 (r1 unused) */
void dlx_h_8763ec(void *self, uint32_t r1);   /* 6/33 (r1 unused) */
void dlx_h_8765b4(void *self, uint32_t r1);   /* 6/34 (r1 unused) */
void dlx_h_876718(void *self, uint32_t r1);   /* 6/35, 6/36 (r1 = 0 / 1) */
void dlx_h_8768a4(void *self, uint32_t r1);   /* 6/37 (r1 unused) */
void dlx_h_8769f4(void *self, uint32_t r1);   /* 6/39, 6/40 (r1 = 0 / 1) */
void dlx_h_876adc(void *self, uint32_t r1);   /* 6/41 (r1 unused) */
/* ==== end of the ems049_act6b.c section ==== */

/* ==== ems049_react.c (2026-12-13): categories 10 / 11 through GU's reaction player ==== */
void dlx_cat10(void *self);
void dlx_cat11(void *self);
void ems049_home_set(void *self);             /* ems049_slots.c: 4U ctor's copy of the spawn position */
int ems049_is(void *self);                    /* ems049.c: the object is of this class */
/* ems049_fx.c (2026-12-13): its ground-flag motion effects on the sand, at 4U's point (file head) */
int dlx_psl_c(uint32_t *regs);                /* from Stygian's PSL-post entry hook em057_01_psl_c (GU 0x70028) */
void dlx_fx_frame(void *self);                /* every frame (slot 119): moves them as 4U */
void dlx_fx_forget(void *self);               /* the deleting destructor */
uint8_t *dlx_pack_rec(void *self);            /* ems049_slots.c: this Delex's record in the port's own pack, or 0 */

/* ==== ems049_pack.c (2026-12-13) ==== 4U's pack ("herd") driver for the kinds 3 / 4 / 5 (em 62), self-contained:
 * own records in 4U's layout, own member list instead of 4U's manager slots mgr+0x18. PER MACHINE (no messages; a
 * set-list Delex is every machine's own monster in 4U and GU: ems049_pack.c file head, "Multiplayer").
 * The file head has the evidence per field; C = read in 4U code. */
/* the 4U pack record, 0x50 bytes (the names ems049_slots.c already uses keep their values) */
#ifndef PK_STATE
#define PK_STATE   0x0c   /* u8 state (255 = record off for the driver) */
#endif
#ifndef PK_0F
#define PK_0F      0x0f   /* u8 step, 0 at every state set */
#endif
#ifndef PK_AREA
#define PK_AREA    0x18   /* u8 the pack's area */
#endif
#ifndef PK_LEADER
#define PK_LEADER  0x1c   /* the leader's object (0 each frame before the frame callback) */
#endif
#ifndef PK_HOME
#define PK_HOME    0x30   /* float[4] home point */
#endif
#ifndef PK_4B
#define PK_4B      0x4b   /* u8 how many members may attack at once (255 at creation) */
#endif
#define PK_KIND    0x00   /* u8 kind, 0 = free record */
#define PK_GROUP   0x01   /* u8 group (the members' W+0x79ba) */
#define PK_OWNED   0x02   /* u8 1 = this machine runs the record */
#define PK_OWNER   0x03   /* s8 index of the player whose machine runs it */
#define PK_SERIAL  0x04   /* u8 message serial (network only) */
#define PK_ARG5    0x05   /* u8 0x68c4d8's fifth argument */
#define PK_LOST_T  0x08   /* float (network only: time without the owner) */
#define PK_WANT    0x0d   /* u8 the state last asked for */
#define PK_0E      0x0e   /* u8 step, 0 at every state set */
#define PK_OWNER0  0x10   /* u8 PK_OWNER at creation */
#define PK_ALIVE_N 0x11   /* u8 members alive (0x68fe54) */
#define PK_MEMBER_N 0x12  /* u8 members counted by 0x6860e0 (0x684bcc) */
#define PK_TGT     0x13   /* u8 target type (255 = none), +0x14 its id; +0x15 / +0x16 the pair before */
#define PK_TGT_ID  0x14
#define PK_TGT_OLD 0x15
#define PK_STAGE   0x17   /* u8 the 4U stage number at creation */
#define PK_19      0x19   /* u8, 255 at creation */
#define PK_PAUSE   0x1a   /* u8 1 = no timers / frame callback / member count */
#define PK_LEAD_GROUP 0x1b /* u8 the leader's group, 255 = none (reset each frame) */
#define PK_T_TGT   0x20   /* float, += dt; 0 when the target pair is set */
#define PK_T_24    0x24   /* float, += dt while >= 0; -1 at creation */
#define PK_T_28    0x28   /* float, 0 at every state set (with +0x2c) */
#define PK_T_2C    0x2c
#define PK_HOME_R  0x40   /* float home radius (1500 without a zone) */
#define PK_T_44    0x44   /* float, += dt */
#define PK_ZONE    0x48   /* u8 zone id of the home, 255 = none */
#define PK_49      0x49   /* u8 highest rank that may attack (0x68b640) */
#define PK_4A      0x4a   /* u8 members whose W+0x79bd is not 255 (0x68b640) */
#define PK_CLAIM   0x4c   /* u8 claim priority (0x683a00), +0x4d the claiming area */
#define PK_CLAIM_AREA 0x4d
#define PK_SIZE    0x50
/* a pack zone: 4U's 32-byte entry {u8 type, a[3] (+4), b[3] (+16), radius (+28)}; type 0 = ball at a, 1 = capsule */
typedef struct { uint32_t type; float a[3], b[3], r; } dlx_pack_zone;
/* the three callbacks of a kind, as 4U passes the arguments (0x6858f4: r0 = record; 0x6901e0: r0 = record;
 * 0x68c598 / 0x686db8: r0 = record, r1 = the state before, r2 = 0x68c4d8's r3). Part B replaces the table's
 * entries (ems049_pack.c keeps empty ones until then). */
typedef struct {
    void (*create)(uint8_t *rec);
    void (*frame)(uint8_t *rec);
    void (*state)(uint8_t *rec, uint32_t old_state, uint32_t arg);
} dlx_pack_cb;
extern const dlx_pack_cb *const g_dlx_pack_cb[3];     /* index = kind - 3 */
/* the port's interface */
void dlx_pack_member_add(void *self);                 /* the class ctor */
void dlx_pack_member_del(void *self);                 /* the class dtor */
void dlx_pack_frame(void *self);                      /* every Delex once per frame; the first member runs the driver */
uint8_t *dlx_pack_find(uint32_t kind, uint32_t group);   /* 4U 0x683590 */
uint32_t dlx_pack_kind(uint32_t variant);             /* 4U 0x6834b4 for em 62: 3 / 4 / 5 */
uint8_t *dlx_pack_w(void *self, uint32_t off4u);      /* the member bytes 4U keeps at W+0x79bb / 0x79bc / 0x79bd */
/* 4U's functions (the manager argument r0 is dropped: the manager is the file's own static) */
uint8_t *pk_6857a4(uint32_t group, uint32_t kind, uint32_t area);
void pk_6899e0(void);
void pk_68748c(void);
void pk_68fe54(void);
void pk_6860e0(void);
void pk_68b640(uint8_t *rec, void **list, int32_t n);
void pk_68c4d8(uint8_t *rec, uint32_t state, uint32_t arg, uint32_t arg5);
void pk_68d25c(uint8_t *rec, uint32_t type, uint32_t id);
void pk_683a5c(uint8_t *rec, uint32_t msg, uint32_t arg);
void pk_683a00(uint8_t *rec, uint32_t prio, uint32_t area);
int pk_6835e8(const uint8_t *rec);
const dlx_pack_zone *pk_68886c(const uint8_t *rec, uint32_t zone);
void pk_689010(uint8_t *rec, uint32_t zone);
void *pk_68fbd0(uint32_t i);
int pk_684bcc(const uint8_t *rec, void *enemy);
int pk_68e280(const uint8_t *rec);
int pk_683030(const uint8_t *rec, uint32_t zone, const float *pos, float margin);
int pk_68fd34(uint32_t a, uint32_t b);
void pk_686dd4(uint8_t *rec, uint32_t type, uint32_t id);
void pk_68d9d0(uint8_t *rec, void *enemy, uint32_t type, uint32_t a1, uint32_t a2, uint32_t force);
uint32_t pk_688944(const uint8_t *rec, uint32_t area);
void pk_68ea10(uint8_t *rec);
uint32_t pk_689348(const uint8_t *rec);
void pk_68a938(const dlx_pack_zone *zone, float *out);
/* ==== end of the ems049_pack.c section ==== */

/* ==== ems049_pack_cb.c (2026-12-13) ==== part B: the callbacks of the pack kinds 3 / 4 / 5 (4U 0x68bba0 / 0x68bbe4 /
 * 0x68e778; 0x68cc2c / 0x68cc7c / 0x68ed28; 0x68cc2c / 0x68d1d0 / 0x68ed28) and 0x68ed2c (kind 4 and Dah'ren) */
extern const dlx_pack_cb g_dlx_pack_cb3, g_dlx_pack_cb4, g_dlx_pack_cb5;
void pk_68ed2c(uint8_t *rec);
/* helpers of ems049_pack.c that part B made global (bodies unchanged) */
void pk_stub(uint32_t *n, const char *what, uint32_t a, uint32_t b);
float pk_dt(void);
int pk_gone(void *e);                                 /* 4U 0x917620 != 0 */
/* ==== end of the ems049_pack_cb.c section ==== */

/* ==== ems049_shot.c (2026-12-13) ==== the sand spit of 7/2: 4U 0x661bec(mgr, this, &{100, (0, -50, 120), 0, pitch,
 * 0}, 84, 0xffff) = a uShell001 of kind 84 as our class uShellDlx001 (core shell framework); 0 = not posted */
void *dlx_shot_post(void *owner, uint32_t pitch);
/* ==== end of the ems049_shot.c section ==== */
