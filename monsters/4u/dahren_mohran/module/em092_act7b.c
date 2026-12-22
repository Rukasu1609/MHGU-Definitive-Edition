/* em092_act7b.c: Dah'ren Mohran's category-7 handlers, part B: 4U uEm046 0x82d908..0x82f0f0 (the dispatcher 0x82ec18
 * is em092_act7a.c's). Literal translations in 4U call order, 4U frames / constants unchanged (framework em092.h /
 * dah.c). C = read in code, S = strong, G = guess.
 *
 * Which numbers reach these handlers (4U jump table 0x82ec2c, read 2026-12-10, C):
 *   7.9 -> 0x82d908(r1 0)   7.13 -> 0x82d908(r1 1)   7.10 -> 0x82dc74(0)   7.14 -> 0x82dc74(1)
 *   7.19 -> 0x82e060(0)     7.20 -> 0x82e060(1)      7.21 -> 0x82e2f4 (r1 = 21, unused)
 *   7.22 -> 0x82e5d0(0)     7.23 -> 0x82e5d0(1)      7.26 -> 0x82e6e8 (r1 = 26, unused)
 *   7.29 -> 0x82eda4(0)     7.31 -> 0x82eda4(1) (0x82ed9c: r1 = 1, falls into 0x82eda4)
 * r2 is never set by the dispatcher for these and none of them reads it.
 *
 * New GU mappings used here (evidence):
 *   4U 0x93010c: W+0x7a3d = 2 -> GU rec+0x5d2d = 2 (C: the reaction pick 4U 0x9491c4 / GU 0x9aeb0 reads it the same
 *     way (set -> 10/139 in state 0, 10/141 in state 4), per-frame decrement 4U 0x9171a0 / GU 0xc92a8, reset 4U
 *     0x91c8d8 / GU 0xb9d6c next to W+0x5ed / rec+0x5ad and W+0xaa9 / rec+0x91c)
 *   4U W+0x978 = 1 (7.19 / 7.22 every frame) -> GU rec+0x918 (C: reaction op 0xc writes it in both, 4U 0x931df0 /
 *     GU 0x9f6d0)
 *   4U 0xb0518c(this, 1) = 0xb05184: this+0xd30 = 1.0 -> GU 0xc0644 (this+0x13a0 = 1.0) (S: Stygian em057_01.h)
 *   4U 0x911ad0 (setTargetMode 4; unless category 11 setAction(0, 7, mode 2); think request W+0x1dc = 1) -> GU
 *     0x753ec (setTargetMode 4; unless category 11 setAction(0, 7, 2, 0); thinkRequest(0) = this+0x72f0 = 1) (S:
 *     same body, the GU think request being the 0x82510 call)
 *   4U 0xb05478(this, joint) = pointer to the joint matrix (joints +0x224, 168 B, +8) -> GU jointMtx 0xc1660, a copy
 *     of 0x53aad8's matrix (joints +0x494, 160 B, +0x10) (C: both bodies; translation row at 4U joint +56 / GU +64)
 *   4U W+0x624 (ground y) = GU rec+0x5b4 (Gogmazios em089_shell005.c, C); W+0x218 target slot 0 = rec+464
 *     (REC_TARGET); W+0x1d2 action serial = this+0x73e8 (EN_ACT_SERIAL, Dalamadur / Gogmazios, S)
 *   4U 0x9409b8(this, n): on the controlling machine (W+0x1d9) sQuest+0xad4c (s16, the ship's integrity) -= n through
 *     0x6b2830 -> 0x6b36d0 (<= 0: the fail path 0x6a63d8(.., 2)), in MP as net message 14 / 17 (C, read 2026-12-10):
 *     the 4U ship damage (plan.md "Ship damage" OPEN). Not ported here (the ship / gauge side owns GU's FortHp
 *     0x3aec00; unit scale unknown): logged stub with the amount. */
#include "game.h"
#include "util.h"
#include "shell.h"   /* SH_POS (4U shell +0x100), shell_snd_pos (4U 0x312484 = GU 0x4efb98) */
#include "em092.h"
#include "em092_shell.h"   /* DAH_EFX_* (PEL records of build_em092_arc.py CODE_FX); efx.h */

#define pinD30       FN(void (*)(void *), 0xc0644)    /* [0xb05184 / 0xb0518c(this, 1)]: this+0xd30 = 1.0 (S) */
#define endTo07      FN(void (*)(void *), 0x753ec)    /* [0x911ad0] (S, above) */
#define jointMtx     FN(void (*)(void *, uint32_t, float *), 0xc1660)   /* [0x930894 / *0xb05478] (C) */
/* camera shake at a point: 4U 0xbfe98c(mgr *0x105729c, owner, id, pos) tests the owner's area against the local
 * player's (0x94deec) = GU 0x49eac(owner, id, pos, 0), whose first call is 0xb7080 = the same test (S, pair 0x94deec /
 * 0xb7080; Gogmazios em089_shell016.c) */
#define camShakePos  FN(void (*)(void *, uint32_t, const float *, uint32_t), 0x49eac)
typedef int32_t (*questRank_t)(void *quest);
#define questRank    FN(questRank_t, 0x3a8d68)        /* [0x69ae70(sQuest)] rank tier, >= 5 = G (em092_slots.c, C) */
#define QUEST        (*(uint8_t **)MAIN(0x188ad90))   /* GU's running quest (4U sQuest role, em092_slots.c) */
#define REC_GROUND_Y 0x5b4                            /* float [4U W+0x624] (C) */
#define REC_7A3D     0x5d2d                           /* u8 [4U W+0x7a3d] (C, above) */
#define REC_978      0x918                            /* u8 [4U W+0x978] (C, above) */

static uint32_t area_of(void *self) { return FIELD(uint8_t, self, EN_AREA_B); }   /* 4U W+0x14c */

static int site_log(uint8_t *n, uint32_t max) { return ++*n <= max; }

void dah_8334bc_hold(void *self);   /* below; non-static: 4U 0x8334bc is also called by 7.0 (em092_act7a.c) */

/* ---- externs from other em092 files: em092.h (dah_831d48_ship_hit, dah_83161c_rock, dah_82b44c_aim,
 * dah_shell20_launch, dah_835cf8_post) ---- */
#define dah_ship_hit dah_831d48_ship_hit   /* the one copy of 4U 0x831d48: em092_act7a.c */

/* ---- helpers ---- */

/* 4U 0x8315a0(this, joint, id): camera shake at the joint's position (0x93093c = GU jointPos 0xc1708; joint -1 = W+408)
 * with y replaced by the ground y W+0x624, w = 0, posted through 0xbfe98c(mgr, this, id, &pos) (C). Shared: slot 48's
 * motion quakes (em092_slots_48.c) call it too (em092.h) */
#define quake_8315a0 dah_8315a0_quake
void dah_8315a0_quake(void *self, int32_t joint, uint32_t id)
{
    float p[4];
    p[3] = 0.0f;
    if (joint != -1) jointPos(self, (uint32_t)joint, p);
    else { p[0] = POS(self)[0]; p[1] = POS(self)[1]; p[2] = POS(self)[2]; }
    p[1] = FIELD(float, REC(self), REC_GROUND_Y);
    p[3] = 0.0f;
    if (id > 31) {
        /* Full 4U review 2026-12-13: an id with 4U's flag bits (motion 532: 198 = type 6 + 0xc0). GU drops ids above
         * 29 (0x1ceb8, C). Flag 0x80 = no distance falloff (4U 0xbfdd5c, C): GU gives that only to a request without
         * owner and position (0x1cf54, C), so after the same area test GU's 0x49eac makes (0xb7080) it goes through
         * dah_bfded0_quake, which maps type and flags (em092_act7a.c). Without 0x80 (no such id in em046): at the
         * point, type and the 0x40 flag as GU's 0x400. */
        if (id & 0x80) { if (FN(int (*)(void *), 0xb7080)(self) == 1) dah_bfded0_quake(self, id); return; }
        camShakePos(self, id & 31, p, (id & 0x40) ? 0x400u : 0u);
        return;
    }
    camShakePos(self, id, p, 0);
    static uint8_t s_n;
    if (site_log(&s_n, 20))
        logf("dahport: camera shake %u at joint %d (%d %d %d) motion %x", id, joint, (int)p[0], (int)p[1], (int)p[2],
             curMotion(self));
}

/* 4U 0x831d48(this, k): ship damage {30, 60, 120, 20}[k] (0xfe9614) through 0x9409b8, then the stage SE 62 at a
 * point by area (0x3127f4) = em092_act7a.c dah_831d48_ship_hit (the one copy). */
static void ship_hit_831d48(void *self, uint32_t k)
{
    static uint8_t s_n;
    if (site_log(&s_n, 30))
        logf("dahport: 7b ship hit %u area %u x %d action %u/%u", k, area_of(self), (int)POS(self)[0],
             FIELD(uint8_t, self, EN_ACT_CAT), FIELD(uint8_t, self, EN_ACT_NUM));
    dah_ship_hit(self, k);
}

/* 4U 0x83161c(this, n, s0 radius): one case-12 rock from joint 140 (0, 570, 500) to target slot 0 W+0x218 (n <= 1)
 * or around it (W+0x1d2 stepped n - 1 times by 0x2b02c0, then 0x934f7c), velocity 0x82b44c(-2, 80, 75), posted
 * 0x661f6c(mgr, this, 2, &offset, &vel, &(0, -2, 0), group class W+0x1c) (C, read 2026-12-10) = em092_act7a.c's
 * dah_83161c_rock (same reading, shared: 5 calls there for 7.8, 5 here for 7.10) */
static void rock_83161c(void *self, uint32_t n, float radius)
{
    static uint8_t s_n;
    if (site_log(&s_n, 15)) logf("dahport: 7b rock %u radius %d motion %x", n, (int)radius, curMotion(self));
    dah_83161c_rock(self, n, radius);
}

/* the tremor of 7.9 / 7.10 (inline in both 4U handlers, 0x82da48 / 0x82ddac, C): the point (0, ly, lz, 1) times the
 * joint-4 matrix with the w divide (w == 0 -> 0), w = 0, posted as uShell005: 0x661d18(mgr *0xef3cf0, this, &pos,
 * subtype 9, [sp] 0xffff, s0 scale) */
static void tremor_post(void *self, float ly, float lz, float scale, uint32_t site)
{
    float m[16], pos[4];
    jointMtx(self, 4, m);
    float w = m[7] * ly + m[11] * lz + (m[15] + m[3] * 0.0f);
    float inv = w == 0.0f ? 0.0f : 1.0f / w;
    pos[0] = (m[4] * ly + m[8] * lz + (m[12] + m[0] * 0.0f)) * inv;
    pos[1] = (m[5] * ly + m[9] * lz + (m[13] + m[1] * 0.0f)) * inv;
    pos[2] = (m[6] * ly + m[10] * lz + (m[14] + m[2] * 0.0f)) * inv;
    pos[3] = 0.0f;
    dah_call4u c = {{0}, {0}, {0}, {0}};
    c.r[0] = 0;                        /* 4U r0 = the shell manager *0xef3cf0 (global, not passed) */
    c.r[1] = (uint32_t)self;
    c.r[2] = (uint32_t)pos;            /* &position (= ptr[0]) */
    c.r[3] = 9;                        /* subtype */
    c.stk[0] = 0xffff;
    c.s[0] = scale;
    c.ptr[0] = pos;
    dah_shell_4u(self, 0x661d18, &c);
    static uint8_t s_n;
    if (site_log(&s_n, 20))
        logf("dahport: tremor uShell005 9 scale x10 %d at (%d %d %d) (4U %x)", (int)(scale * 10.0f), (int)pos[0],
             (int)pos[1], (int)pos[2], site);
}

/* 4U 0x8334bc (C; called by 7.0 / 7.13 / 7.14, two of three from here): yaw W+0x1ac (u16) eased to 0x4000 by
 * 4 * this+20 per frame (window 0x3ffd..0x4003 snaps), position z W+416 eased to 49.0 by 0.3 * this+20 (window
 * 48.7..49.3 snaps). this+20 = GU this+28 (em092.h). 4U compares the float bits as signed ints: the same order. */
void dah_8334bc_hold(void *self)
{
    float dt = FIELD(float, self, 28);
    uint32_t yaw = YAW(self) & 0xffff;
    YAW(self) = yaw;
    if (yaw >= 0x4004) {
        float v = (float)yaw - dt * 4.0f;
        YAW(self) = v > 0.0f ? (uint32_t)v : 0;
    } else if (yaw > 0x3ffc) {
        YAW(self) = 0x4000;
    } else {
        float v = (float)yaw + dt * 4.0f;
        YAW(self) = v > 0.0f ? (uint32_t)v : 0;
    }
    float z = POS(self)[2];
    if (z >= 49.3f) z = z - dt * 0.3f;
    else if (48.7f >= z) z = z + dt * 0.3f;
    else z = 49.0f;
    POS(self)[2] = z;
}

/* ---- 7.9 / 7.13 [0x82d908] motion 562: tremor ---- */
void dah_h_82d908(void *self, uint32_t r1, uint32_t r2)
{
    (void)r2;
    if (r1 == 1) pinD30(self);   /* 0xb0518c(this, 1), every frame, before the step switch */
    switch (STEP(self)) {
    case 0:
        dah_begin(self);
        setTargetMode(self, 0);
        setMotion(self, 562, 30.0f, 0.0f);
        dah_attack(self, 0, 60, 0);
        dah_attack(self, 1, 61, 0);
        return;
    case 1:
        break;
    default:
        return;
    }
    if (r1 == 1) dah_8334bc_hold(self);
    if (motionCheck(self, 3, 0, 400.0f, 630.0f)) REC(self)[REC_7A3D] = 2;   /* 0x93010c */
    if (atFrame(self, 560.0f)) dah_attack(self, 1, 22, 8);
    if (atFrame(self, 620.0f)) dah_attack(self, 0, 10, 24);
    if (atFrame(self, 650.0f)) dah_attack(self, 0, 11, 16);
    if (atFrame(self, 660.0f)) quake_8315a0(self, 5, 6);
    if (atFrame(self, 680.0f)) {
        quake_8315a0(self, 5, 6);
        tremor_post(self, -840.0f, -480.0f, 6.8f, 0x82db34);
        if (area_of(self) == 2 && POS(self)[0] > 5200.0f) {
            ship_hit_831d48(self, 1);
            float p[4] = {9960.0f, 0.0f, 0.0f, 0.0f};
            shell_snd_pos(self, 206, p, area_of(self));   /* 0x312484(mgr, 206, this, &p, area, -2) */
        }
    }
    if (isMotionEnd(self)) dah_end(self);
}

/* ---- 7.10 / 7.14 [0x82dc74] motion 566: tremor + 5 rocks ---- */
void dah_h_82dc74(void *self, uint32_t r1, uint32_t r2)
{
    (void)r2;
    switch (STEP(self)) {
    case 0:
        dah_begin(self);
        setTargetMode(self, 0);
        setMotion(self, 566, 30.0f, 0.0f);
        vertSet(self, 0.0f);
        dah_attack(self, 1, 35, 8);
        return;
    case 1:
        break;
    default:
        return;
    }
    if (r1 == 1) dah_8334bc_hold(self);
    if (atFrame(self, 72.0f)) {
        /* 0x82dcc4: W+0xcdb = 40; no 4U reader found by immediate (only this write) and no GU field: OPEN */
        dah_stub(self, "7.10 W+0xcdb = 40 (no GU mapping)", 40, 0);
    }
    if (atFrame(self, 290.0f)) dah_attack(self, 1, 28, 24);
    if (atFrame(self, 310.0f)) dah_attack(self, 0, 27, 24);
    if (atFrame(self, 324.0f)) dah_attack(self, 0, 63, 24);
    if (atFrame(self, 334.0f)) dah_attack(self, 0, 27, 16);
    if (atFrame(self, 326.0f)) {
        quake_8315a0(self, 5, 5);
        tremor_post(self, -800.0f, 400.0f, 4.0f, 0x82de98);
        if (POS(self)[0] > 5380.0f) ship_hit_831d48(self, 0);
    }
    if (atFrame(self, 330.0f)) rock_83161c(self, 1, 2000.0f);
    if (atFrame(self, 334.0f)) rock_83161c(self, 2, 2000.0f);
    if (atFrame(self, 338.0f)) rock_83161c(self, 3, 2000.0f);
    if (atFrame(self, 342.0f)) rock_83161c(self, 4, 2000.0f);
    if (atFrame(self, 346.0f)) rock_83161c(self, 5, 2000.0f);
    if (isMotionEnd(self)) dah_end(self);
}

/* ---- 7.19 / 7.20 [0x82e060] motions 538 / 539: ship 9 / 8 at frame 414 ---- */
void dah_h_82e060(void *self, uint32_t r1, uint32_t r2)
{
    (void)r2;
    REC(self)[REC_978] = 1;   /* W+0x978 = 1, every frame */
    switch (STEP(self)) {
    case 0:
        dah_begin(self);
        setTargetMode(self, 4);
        if (dah_prologue())
            /* 0x82e0f0: W+0xb15 in 70..79 -> 0xc1c278(*0xfcf7ec, 1333) ? BGM 0xbe28e8(sQuest+0xe220, 42, 0) :
             * (.., 36, 1): prologue only (C) */
            dah_stub(self, "7.19 prologue BGM 42 / 36 (0xbe28e8)", 0, 0);
        if (r1) {
            setMotionEx(self, 539, 1, 60.0f, 0.0f);
            dah_attack(self, 0, 46, 0);
        } else {
            setMotionEx(self, 538, 1, 60.0f, 0.0f);
            dah_attack(self, 0, 45, 0);
        }
        vertSet(self, 630.0f);
        STEP1(self) = 0;
        return;
    case 1:
        break;
    default:
        return;
    }
    if (dah_prologue() && STEP1(self) == 0)
        /* 0x82e1cc: the local hunter (0xaf79a4) below y -600 -> W+0x145 = 1, BGM 43 / 41: prologue only (C) */
        dah_stub(self, "7.19 prologue hunter check + BGM 43 / 41", 0, 0);
    if (atFrame(self, 414.0f)) {
        dah_ship_act(self, r1 ? 8 : 9);
        ship_hit_831d48(self, 0);
    }
    if (isMotionEnd(self)) endTo07(self);
}

/* uShell016 request as 4U builds it on the stack (C, 0x82e47c; Dalamadur's 0x7711a0 the same): +0 joint, +4 unused,
 * +8 offset (x, y, z, w), +0x18 byte, +0x1a x angle, +0x1c y angle */
typedef struct {
    uint32_t joint, unused;
    float off[4];
    uint8_t b18, pad19;
    uint16_t xang, yang, pad1e;
} s016_req;
_Static_assert(sizeof(s016_req) == 0x20, "s016_req");

static void spray_post(void *self, const s016_req *q, uint32_t sub, float len)
{
    dah_call4u c = {{0}, {0}, {0}, {0}};
    c.r[0] = 0;                        /* 4U r0 = the shell manager *0xef3cf0 (global, not passed) */
    c.r[1] = (uint32_t)self;
    c.r[2] = (uint32_t)q;              /* &request (4U layout s016_req, = ptr[0]) */
    c.r[3] = sub;
    c.stk[0] = 0xffff;
    c.stk[1] = 0;
    c.stk[2] = 0;
    c.s[0] = len;
    c.ptr[0] = q;
    dah_shell_4u(self, 0x6620c4, &c);
}

/* ---- 7.21 [0x82e2f4] motion 567: sand spray (2 x uShell016 at frame 1630) ---- */
void dah_h_82e2f4(void *self, uint32_t r1, uint32_t r2)
{
    (void)r1; (void)r2;
    switch (STEP(self)) {
    case 0:
        dah_begin(self);
        setTargetMode(self, 0);
        setMotion(self, 567, 30.0f, 0.0f);
        return;
    case 1:
        break;
    default:
        return;
    }
    if (atFrame(self, 200.0f))
        /* 0x82e390: 0xc07b6c(efx mgr *0x10572a4, id 27, area W+0x14c, this, joint 255, &zero offset, 0, scale 1.0, 0):
         * id 27 -> 4U table 0xfd0b94 = {group 55, element 1} = effect\efl\em\em046\em046_001 (C: table + flat list
         * 0xef895c). Posted as GU's own code posts on the monster (efx_self: the record DAH_EFX_SPRAY_A, joint -1;
         * build_em092_arc.py CODE_FX) and finished at frame 1500 or 7.21's end (em092_slots.c inhale_fx) */
        dah_inhale_post(self);
    if (atFrame(self, 1480.0f))
        /* 0x82e460: 0xc088d8 request {vtable 0xe7f918, area 255, group 55, element 17 = em046_021, +0xc 44, masks -1,
         * offset / rotation zero, scale (1, 1, 1), +0x58 1, +0x59 1, +0x5a 0, owner this, joint 4} (C): record
         * DAH_EFX_SPRAY_B on joint 4, plays once (+0x58 / +0x59 / +0x5a meanings not traced: G) */
        efx_self(self, DAH_EFX_SPRAY_B);
    if (atFrame(self, 1630.0f)) {
        s016_req q = {101, 0, {0.0f, -300.0f, 350.0f, 0.0f}, 0, 0, 0, 0, 0};
        spray_post(self, &q, 5, 15000.0f);
        q.off[0] = 0.0f; q.off[1] = 0.0f; q.off[2] = 600.0f; q.off[3] = 0.0f;
        spray_post(self, &q, 6, 0.0f);
        static uint8_t s_n;
        if (site_log(&s_n, 10)) logf("dahport: 7.21 two uShell016 (5 / 6) from joint 101, area %u", area_of(self));
        if (area_of(self) == 2) ship_hit_831d48(self, 2);
    }
    if (isMotionEnd(self)) dah_end(self);
}

/* ---- 7.22 / 7.23 [0x82e5d0] motions 540 / 541: ship 9 / 8 at frame 380 ---- */
void dah_h_82e5d0(void *self, uint32_t r1, uint32_t r2)
{
    (void)r2;
    REC(self)[REC_978] = 1;   /* W+0x978 = 1, every frame */
    switch (STEP(self)) {
    case 0:
        dah_begin(self);
        setTargetMode(self, 4);
        setMotionEx(self, r1 ? 541 : 540, 1, 30.0f, 0.0f);
        dah_attack(self, 0, 47, 0);
        vertSet(self, 630.0f);
        return;
    case 1:
        break;
    default:
        return;
    }
    if (atFrame(self, 380.0f)) {
        dah_ship_act(self, r1 ? 8 : 9);
        ship_hit_831d48(self, 1);
    }
    if (isMotionEnd(self)) endTo07(self);
}

/* the uShell020 re-arm 0xc743a4(shell, &target, &velocity, &gravity, [sp] kind byte, [sp+4] flag) (C: shell +0xf2 =
 * 1, target +640, velocity +0x140, gravity +0x150, kind +0x292, flag +0x29c): a uShell020 method, not a wrapper =
 * em092_shell.h dah_shell20_launch (em092_shell020.c). The velocity: 0x82b44c(shell +0x100, target, g -2, min time
 * 40, speed 40) (C) */
static void s020_launch(void *self, uint8_t *sh, const float *to, uint32_t kind, uint32_t flag, uint32_t site)
{
    (void)self;
    static const float grav[4] = {0.0f, -2.0f, 0.0f, 0.0f};
    float from[4], vel[4];
    from[0] = FIELD(float, sh, SH_POS);       /* 4U shell +0x100 = GU +0x40 (module/shell.h) */
    from[1] = FIELD(float, sh, SH_POS + 4);
    from[2] = FIELD(float, sh, SH_POS + 8);
    from[3] = 0.0f;
    dah_82b44c_aim(from, to, vel, -2.0f, 40.0f, 40.0f);
    dah_shell20_launch(sh, to, vel, grav, kind, flag);
    static uint8_t s_n;
    if (site_log(&s_n, 20))
        logf("dahport: uShell020 re-arm kind %u flag %u to (%d %d %d) (4U %x)", kind, flag, (int)to[0], (int)to[1],
             (int)to[2], site);
}

/* 4U 0xe0cc74 / 0xe0cd34 (the same four points), 0xe0ccc4 (the first two): uShell020 landing points; kinds 0xe0cb60
 * {3, 4} / 0x82e7bc / 0x82f0e8 {3, 4, 1, 6} (C) */
static const float k_pts[4][3] = {
    {9675.0f, 243.0f, -124.0f}, {9890.0f, 243.0f, 512.0f}, {10275.0f, 243.0f, -124.0f}, {9950.0f, 499.0f, -1413.0f},
};
static const uint8_t k_kind4[4] = {3, 4, 1, 6};

/* ---- 7.26 [0x82e6e8] motion 565: rank check, uShell020 re-armed at frame 516 ---- */
void dah_h_82e6e8(void *self, uint32_t r1, uint32_t r2)
{
    (void)r1; (void)r2;
    switch (STEP(self)) {
    case 0:
        dah_begin(self);
        setTargetMode(self, 0);
        setMotion(self, 565, 30.0f, 0.0f);
        vertSet(self, 0.0f);
        dah_attack(self, 0, 23, 0);
        dah_attack(self, 1, 31, 0);
        return;
    case 1:
        break;
    default:
        return;
    }
    if (atFrame(self, 700.0f)) dah_attack(self, 0, 24, 0);
    void *q = QUEST;
    if (q && questRank(q) >= 5) {
        /* 0x82e7ac..0x82ea7c (rank >= 5): at 506 class W+0x24 + perm[serial % 6][0] = pick[serial & 3][0] (loops end
         * after i = 0, `ands; beq`), at 516 / 546 / 576 re-arm [W+0x20] / [W+0x24] / [W+0x28] to point W+0x24 /
         * +0x25 / +0x26. Those bytes overlap the pointer W+0x24, and 0x835cf8 fills only W+0x20 (its loop also ends
         * after one): in 4U slot 47 turns 7.26 into 7.29 at rank >= 5 (em092_slots.c), so this branch is not reached.
         * Not ported (logged once per action start, not every frame). */
        if (atFrame(self, 506.0f))
            dah_stub(self, "7.26 rank >= 5 branch (unreached in 4U: slot 47 maps 7.26 -> 7.29)", 0, 0);
    } else if (atFrame(self, 516.0f)) {
        /* 0x82eb10: (address check W+0x20 != 0, always true) at 516: point P[serial & 1] of 0xe0ccc4, kind {3, 4} */
        uint8_t *sh = DAH_W(uint8_t *, self, DW_SHELL20);
        uint32_t i = FIELD(uint16_t, self, EN_ACT_SERIAL) & 1;
        float to[4] = {k_pts[i][0], k_pts[i][1], k_pts[i][2], 0.0f};
        if (sh) s020_launch(self, sh, to, k_kind4[i], 0, 0x82ebdc);
        else dah_stub(self, "7.26 no uShell020 at W+0x20 (4U would read a null shell)", i, 0);
    }
    if (isMotionEnd(self)) dah_end(self);
}

/* ---- 7.29 / 7.31 [0x82eda4] motions 565 -> 571: uShell020 re-armed at 516, re-posted at 206 of 571 ---- */
void dah_h_82eda4(void *self, uint32_t r1, uint32_t r2)
{
    (void)r2;
    switch (STEP(self)) {
    case 0:
        dah_begin(self);
        setTargetMode(self, 0);
        setMotion(self, 565, 30.0f, 0.0f);
        vertSet(self, 0.0f);
        dah_attack(self, 0, 23, 0);
        dah_attack(self, 1, 31, 0);
        return;
    case 2:
        if (atFrame(self, 206.0f))
            dah_835cf8_post(self, 82.0f);       /* 0x835cf8(this, s0 82): uShell020 post into class W+0x20 */
        if (isMotionEnd(self)) dah_end(self);
        return;
    case 1:
        break;
    default:
        return;
    }
    if (atFrame(self, 558.0f)) {
        STEP(self)++;
        setTargetMode(self, 0);
        setMotion(self, 571, 0.0f, 0.0f);
        vertSet(self, 0.0f);
    }
    uint8_t *sh = DAH_W(uint8_t *, self, DW_SHELL20);
    if (!sh || !atFrame(self, 516.0f)) return;
    if (r1) {   /* 7.31: to target slot 0 W+0x218, kind 255, flag 1 */
        const float *t = (const float *)(REC(self) + REC_TARGET);
        float to[4] = {t[0], t[1], t[2], 0.0f};
        s020_launch(self, sh, to, 255, 1, 0x82eff8);
        return;
    }
    void *q = QUEST;
    uint32_t s = FIELD(uint16_t, self, EN_ACT_SERIAL);
    uint32_t i = (q && questRank(q) >= 5) ? (s & 3) : (s & 1);
    float to[4] = {k_pts[i][0], k_pts[i][1], k_pts[i][2], 0.0f};
    s020_launch(self, sh, to, k_kind4[i], 0, 0x82f0b4);
}
