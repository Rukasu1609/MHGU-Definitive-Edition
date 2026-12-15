/* em092_act7a.c: uEm092_00 (Dah'ren Mohran = 4U uEm046) category 7, part A: the dispatcher 0x82ec18 and the handlers
 * 0x82bd90..0x82d1d8 with the 4U helpers only they use, literal translations in 4U call order (frames, timers and
 * constants are 4U's). C = read in code, S = strong, G = guess; 4U = MH4U v1.1, GU = MHGU 1.4. Framework: em092.h.
 *
 * 4U base work fields used here (4U W = [this+0xe28] -> GU record REC(self), evidence):
 *   W+0x144 / +0x145 step -> rec+0x1a1 / +0x1a2 (game.h, C); W+0x198 position -> rec+0x40 (C); W+0x1a8 / +0x1ac /
 *   +0x1b0 angle triple -> rec+0x50 / +0x54 / +0x58 (game.h REC_ANGLES, C); W+384 vertical value -> rec+0x5c (game.h,
 *   C); W+536 target slot 0 -> rec+0x1d0 (game.h REC_TARGET, C); W+0x14c area -> this+0x1054 (em092.h, S);
 *   W+0x1d2 u16 action serial -> this+0x73e8 (notes/api-map.md "aligned", S); W+0x1d9 controlled -> this+0x7420
 *   (game.h, C); W+0x978 -> rec+0x918 (Desert Seltas seltas.c: GU's 12/1 keeps 4U's first steps, C);
 *   this+20 time scale -> this+28 (game.h, C); this+0xd58 -> this+0x13b8 (Monoblos em007_01_mv_i.c, C);
 *   this+656 / +660 layer-0 frame / end -> this+0x500 / +0x504 (getters 0xb09e4 / 0xb09f0, adjacent: S).
 *   W+0xb15 (13.7: = 20) = GU this+0x7305 (em092.h EN_TL_STATE, C since test 5). Unmapped: this+0xd30 (7.12, via 0xb0518c: = 1.0): no GU field found, stubbed. W+0x7a3d (7.7, via 0x93010c: = 2, a
 *   countdown 4U's base 0x917180 decrements) = GU rec+0x5d2d (mapped in em092_act7b.c, C; 7.7 writes it since
 *   2026-12-10 final pass: the gong reaction during that window is 10/139 / 10/141 as in 4U).
 * The class fields W+0x00..0xff are DAH_W (em092.h): W+0x1c (DW_U1C, 7.24's hit group) and W+0x20 (DW_SHELL20). */
#include "game.h"
#include "util.h"
#include "shell.h"          /* SH_POS: 4U shell +0x100 = GU uShellEnemy +0x40 (C there) */
#include "em092.h"

/* ---- externs this file expects from other em092 files (not in em092.h) ---- */
/* none: dah_ship_act / dah_gong_* / dah_shell_4u / dah_h_82d908.. are declared in em092.h */

/* ---- shared helpers of this file (other em092_act7*.c files call them too; prototypes for them to copy) ---- */
void dah_831d48_ship_hit(void *self, uint32_t idx);
void dah_82b44c_aim(const float *from, const float *to, float *out, float g, float tmin, float speed);
void dah_83161c_rock(void *self, uint32_t idx, float radius);
void dah_bfded0_quake(void *self, uint32_t id);

/* ---- GU calls (4U pair in brackets) ---- */
/* 4U 0x911ad0 = setTargetMode(4) + setAction(0, 7) unless category 11 = GU slot 250 (base 0x753ec) (Monoblos
 * em007_01_mv_h.c, C: same body) */
#define SLOT_ACTION_END_7 250
static void end_to_7(void *self) { VCALL0(self, SLOT_ACTION_END_7); }
/* modelRefresh [0xb05934] = GU 0x53a984 (Gogmazios em089_act.c, C) */
#define modelRefresh  FN(void (*)(void *), 0x53a984)
/* layer-0 end frame [this+660 getter] = GU 0xb09f0 (this+0x504, the getter after motionFrame's this+0x500: S) */
#define motionLen     FN(float (*)(void *), 0xb09f0)
/* joint matrix [0xb05478(this, joint) = joint + 8] = GU 0x53aad8 (joint + 16), joint position [0xb054ac = matrix +
 * 48] = GU 0x53ab30 (joint + 64): same index table / stride code in both games (C); 0 for an unmapped joint */
#define jointMat      FN(const float *(*)(void *, uint32_t), 0x53aad8)
#define jointPosP     FN(const float *(*)(void *, uint32_t), 0x53ab30)
/* hit-group serial [0xbe9a0c(*0xfb6fb8)] = GU 0x16b920(*(main+0x1857830)) (Stygian em057_01_mv_f.c, C) */
#define hitSerial     FN(uint32_t (*)(void *), 0x16b920)
#define SERIAL_MGR    (*(void **)MAIN(0x1857830))
/* ship damage: 4U 0x9409b8(this, v) (C): when W+0x1d9 == 1 (controlled) -> 0x6b2830(sQuest, player, v, host)
 * -> 0x6b36d0(sQuest, v): the Dragonship integrity s16 sQuest+0xad4c -= v (messages 0x5aa0f0 at 300 / 100, at 0
 * the failure path 0x6a63d8(.., 2); its HUD reads it x 0.1 as percent (0x6ad0a8): 4U's integrity is 1000 (S)).
 * GU: Lao-Shan's fortress damage 0x3aec00(quest, v) (FortHp quest+0x1772 / +0x1774), called by em012 0xd79014 with
 * *(main+0x188ad90) when this+0x7420 is set (C). */
#define fortDamage    FN(void (*)(void *, uint32_t), 0x3aec00)
#define QUEST         (*(uint8_t **)MAIN(0x188ad90))
#define SND_MGR_ST    (*(void **)MAIN(0x1896f5c))   /* sound manager (4U *0xfccd6c, module/shell.c, C) */
/* stage-request SE at a point: GU 0x4ef334(mgr, id, pos, area) = 4U 0x3127f4 (S, dah_831d48_ship_hit) */
#define stageSnd      FN(void (*)(void *, uint32_t, const float *, uint32_t), 0x4ef334)
#define questRank     FN(int32_t (*)(void *), 0x3a8d68)   /* [0x69ae70(sQuest)] rank tier, >= 5 = G (C) */
/* camera shake without position: 4U 0xbfded0(mgr *0x105729c, id) = 0xbfe9dc(mgr, mgr+0x1670, static 0x10e6378,
 * id | 0x80, 0, 0) (no area test, C). GU's camera request 0x19148(mgr *(main+0x184d750), id, flags, owner, pos)
 * -> 0x1ce9c: with no owner and no position (ids 0..11 / 22..24 / 29) it takes a static position and flags 0x800
 * (C); the GU twin of 4U's area-gated 0xbfd348 is 0x49e5c (owner set). So 0xbfded0 = 0x19148(mgr, id, 0, 0, 0)
 * (S: same "no position" form; shake ids 0..9 are the same in both games per Gogmazios em089_act.c, S). */
#define CAM_MGR       (*(void **)MAIN(0x184d750))
#define camRequest    FN(void (*)(void *, uint32_t, uint32_t, void *, const float *), 0x19148)

/* ---- small things ---- */
#define REC_W978    0x918   /* u8 [4U W+0x978] (seltas.c, C) */
#define EN_TURN_K   0x13b8  /* float [4U this+0xd58] */

static int32_t fbits(float f) { union { float f; int32_t i; } u = {f}; return u.i; }
static float bitsf(uint32_t i) { union { uint32_t i; float f; } u = {i}; return u.f; }

/* per-site logged stub (dah_stub's budget is shared: sites that run every frame log here a few times only) */
static void stub_n(void *self, uint32_t site, const char *what, uint32_t a, uint32_t b)
{
    static uint8_t s_n[16];
    if (site < 16 && s_n[site] < 3) { s_n[site]++; dah_stub(self, what, a, b); }
}

/* 4U 4U sin / cos tables 0x568bf0 / 0x568bb8 on a u16 angle = libm sinf / cosf of angle * 2pi / 65536 (game.h, S) */
static float sin16(uint32_t a) { return sinf_gu((float)(a & 0xffff) * 9.58738e-05f); }
static float cos16(uint32_t a) { return cosf_gu((float)(a & 0xffff) * 9.58738e-05f); }

/* ---- 0xbfded0(mgr, id): camera shake without position (see CAM_MGR) ---- */
void dah_bfded0_quake(void *self, uint32_t id)
{
    static uint32_t s_n;
    void *mgr = CAM_MGR;
    if (++s_n <= 12) logf("dahport: %x quake %u (0xbfded0) action %u/%u mgr %x", (uint32_t)self, id,
                          FIELD(uint8_t, self, EN_ACT_CAT), FIELD(uint8_t, self, EN_ACT_NUM), (uint32_t)mgr);
    /* Full 4U review 2026-12-13: a 4U shake id is type (id & 31, the index of the 32-entry table at 0xe047de) plus
     * flag bits (0xbfe9dc: id & 0xe0 -> record +0x2a, C). 4U's update 0xbfdd50 tests 0x80 = no distance falloff and
     * 0xbfde24 tests 0x40 = the second (sideways) wave; GU's update 0x1d1ac has the same two blocks behind record
     * byte +0xd bit 3 / bit 2 = request flags 0x800 / 0x400 (C, same code shape; 0x800 is set by GU itself for a
     * request without owner and position, 0x1cf54). GU's setter drops every id above 29 (0x1ceb8, C), so 4U's raw
     * 70 / 69 (motion 4) and 198 (motion 532) never played: they go in as type + flags. That GU's type numbers
     * mean 4U's is S (the plain ids of Capcom's shared monsters). */
    uint32_t type = id & 31, fl = (id & 0x40) ? 0x400u : 0u;
    if (id > 31) {
        static uint32_t s_m;
        if (++s_m <= 12) logf("dahport: %x quake 4U id %u -> GU type %u flags %x", (uint32_t)self, id, type, fl);
    }
    if (mgr) camRequest(mgr, type, fl, 0, 0);
}

/* ---- 0x831d48(this, idx < 4), C: the ship hit. Damage {30, 60, 120, 20}[idx] (u16 table 0xfe9614) through
 * 0x9409b8, then SE 62 of the sound manager's request +0xa4 at a point: area 1 (0, 0, 0), area 2 (9960, 0, 0), else
 * the static 0x10e6378 (= 0, em092_slots.c) via 0x3127f4(mgr *0xfccd6c, 62, &pos). ---- */
void dah_831d48_ship_hit(void *self, uint32_t idx)
{
    static const uint16_t k_dmg[4] = {30, 60, 120, 20};   /* 4U 0xfe9614 */
    static uint32_t s_n;
    if (idx >= 4) return;
    /* 0x9409b8: only the controlling machine (W+0x1d9 == 1) */
    if (FIELD(uint8_t, self, EN_CONTROLLED) == 1) {
        uint8_t *q = QUEST;
        if (++s_n <= 40) logf("dahport: %x ship hit %u: damage %u (0x9409b8 -> fort 0x3aec00) quest %x action %u/%u",
                              (uint32_t)self, idx, k_dmg[idx], (uint32_t)q, FIELD(uint8_t, self, EN_ACT_CAT),
                              FIELD(uint8_t, self, EN_ACT_NUM));
        if (q) fortDamage(q, k_dmg[idx]);
    }
    float pos[4] = {0.0f, 0.0f, 0.0f, 0.0f};
    if (FIELD(uint8_t, self, EN_AREA_B) == 2) pos[0] = 9960.0f;
    /* SE 62 = the area's own request (4U m06 area bank, shipped as is by maps/4u/great_desert): 4U 0x3127f4(mgr, id, pos,
     * area W+0x14c) = mgr+0xa4 (the stage request) != 0 and the area test 0x2fa04c -> queue entry kind 4 at pos.
     * GU 0x4ef334(mgr, id, pos, area) is the same body on GU's stage request mgr+0xdc (kind 5, area test 0x4df890), S:
     * both games' KowareObj SoundControl plays its stage SEs through it (4U 0x1cc58c / 0x1cd654 / 0x1d0810, GU
     * 0x51xxxx: 3 calls), and GU's siege shells (0x462b68..0x466f28) too; the W pair 0x4a3164 is not it (C). */
    if (SND_MGR_ST) stageSnd(SND_MGR_ST, 62, pos, FIELD(uint8_t, self, EN_AREA_B));
}

/* ---- 0x82b44c(this, from, to, out, s0 g, s1 tmin, s2 speed), C: the throw velocity. Horizontal distance d, time
 * t = d / speed (speed = d / tmin when t < tmin), out = (dx, 0, dz) * speed / d, out.y = (dy - g t^2 / 2) / t,
 * out[3] = 0. this is not read. ---- */
void dah_82b44c_aim(const float *from, const float *to, float *out, float g, float tmin, float speed)
{
    float dx = to[0] - from[0], dy = to[1] - from[1], dz = to[2] - from[2];
    float d, dd = dx * dx + 0.0f * 0.0f + dz * dz;
    __asm__("vsqrt.f32 %0, %1" : "=t"(d) : "t"(dd));   /* 4U vsqrt.f32 (no libm sqrtf in the module) */
    if (!(d / speed >= tmin)) speed = d / tmin;
    float t = d / speed, k = (1.0f / d) * speed;
    out[0] = dx * k;
    out[1] = 0.0f * k;
    out[2] = dz * k;
    out[3] = 0.0f;
    out[1] = (dy - t * t * g * 0.5f) / t;
}

/* ---- 0x2b02c0(stage, x), C: x' = (max(x, 1) * 176) mod 65363 (u16; the magic-number division of 4U kept) ---- */
static uint32_t rand_2b02c0(uint32_t x)
{
    uint32_t r0 = (x ? x : 1) * 176u;
    uint32_t q = (uint32_t)((((uint64_t)r0 * 0x2015aea7u) + 0x2015aea7u) >> 45);
    return (r0 + q * 173u) & 0xffff;
}

/* ---- 0x934f7c(this, out, center, mode 0, key, s0 radius), C: mode 0 = 0xaad008: out = center + (sin a, 0, cos a)
 * * radius * (key & 255) / 255 with a = key & 0xff00 (y kept); the mode 1 branch is not used here ---- */
static void point_934f7c(float *out, const float *center, uint32_t key, float radius)
{
    float r = radius * ((float)(key & 255) * bitsf(0x3b808081u));   /* 1 / 255 (0x934fd0) */
    uint32_t a = key & 0xff00;
    float s = sin16(a), c = cos16(a);
    float cx = center[0], cy = center[1], cz = center[2];
    out[0] = cx + (c * 0.0f + s * r);
    out[1] = cy;
    out[2] = cz + (c * r - s * 0.0f);
}

/* the start point of a thrown rock: joint 140's matrix * (0, 570, 500, 1) (0x8346c8 / 0x83161c, C) */
static void rock_start(void *self, float *p)
{
    const float *m = jointMat(self, 140);
    float x = 0.0f, y = 570.0f, z = 500.0f;
    if (!m) { stub_n(self, 1, "rock start: joint 140 unmapped", 140, 0); p[0] = p[1] = p[2] = p[3] = 0.0f; return; }
    p[0] = m[4] * y + m[8] * z + (m[12] + m[0] * x);
    p[1] = m[5] * y + m[9] * z + (m[13] + m[1] * x);
    p[2] = m[6] * y + m[10] * z + (m[14] + m[2] * x);
    p[3] = 0.0f;
}

/* 0x661f6c(mgr *0xef3cf0, owner, u8 kind 2, &offset, [sp] &vel, [sp+4] &accel, [sp+8] u16 hit group): the case-12
 * rock shell (factory 0x660e88 case 12, C: offset / vel / accel copied as vec3, kind at data +0x48, group at +74).
 * dah_call4u: r[0] = 0 (4U: the shell manager), r[1] = owner, r[2] = kind, r[3] = &offset, stk[0] = &vel,
 * stk[1] = &accel, stk[2] = group; ptr[0] = offset, ptr[1] = vel (the accel pointer only in stk[1]: ptr[] has 2). */
static void rock_post(void *self, const float *offset, const float *vel, const float *accel, uint32_t group)
{
    dah_call4u c = {{0, (uint32_t)self, 2, (uint32_t)offset}, {(uint32_t)vel, (uint32_t)accel, group & 0xffff},
                    {0.0f, 0.0f, 0.0f, 0.0f}, {offset, vel}};
    dah_shell_4u(self, 0x661f6c, &c);
}

/* the throw from `start` to `target` (g -2, tmin 80, speed 75), posted as a rock with its offset from W+0x198 */
static void rock_throw(void *self, const float *start, const float *target, uint32_t group)
{
    float vel[4], off[4];
    static const float accel[4] = {0.0f, -2.0f, 0.0f, 0.0f};
    const float *pos = POS(self);
    dah_82b44c_aim(start, target, vel, -2.0f, 80.0f, 75.0f);
    off[0] = start[0] - pos[0];
    off[1] = start[1] - pos[1];
    off[2] = start[2] - pos[2];
    off[3] = 0.0f;
    rock_post(self, off, vel, accel, group);
}

/* ---- 0x8346c8(this, s0 dist), C (7.3): a rock from joint 140 to the point dist ahead (yaw W+0x1ac); dist <= 0:
 * a point around (9642, 0, 0), radius 1000 by the action serial (0x934f7c); hit group 0xffff ---- */
static void rock_8346c8(void *self, float dist)
{
    float target[4], start[4];
    if (dist > 0.0f) {
        uint32_t yaw = YAW(self) & 0xffff;
        float s = sin16(yaw), c = cos16(yaw);
        const float *pos = POS(self);
        float x = c * 0.0f + s * dist, z = c * dist - s * 0.0f;
        target[0] = pos[0] + x;
        target[1] = pos[1] + 0.0f;
        target[2] = pos[2] + z;
        target[3] = 0.0f;
    } else {
        target[0] = 9642.0f; target[1] = 0.0f; target[2] = 0.0f; target[3] = 0.0f;
        point_934f7c(target, target, FIELD(uint16_t, self, EN_ACT_SERIAL), 1000.0f);
    }
    rock_start(self, start);
    rock_throw(self, start, target, 0xffff);
}

/* ---- 0x83161c(this, idx, s0 radius), C (7.24, 7b's handlers): a rock from joint 140 to the target slot W+536
 * (idx <= 1) or a point around it (radius, key = the action serial stepped idx - 1 times by 0x2b02c0); hit group
 * W+0x1c (DW_U1C) ---- */
void dah_83161c_rock(void *self, uint32_t idx, float radius)
{
    float target[4], start[4];
    const float *tgt = (const float *)(REC(self) + REC_TARGET);
    uint32_t key = FIELD(uint16_t, self, EN_ACT_SERIAL);
    if (idx <= 1) {
        target[0] = tgt[0]; target[1] = tgt[1]; target[2] = tgt[2];
    } else {
        uint32_t k = 1;
        do { key = rand_2b02c0(key); k++; } while (idx > k);
        point_934f7c(target, tgt, key, radius);
    }
    target[3] = 0.0f;
    rock_start(self, start);
    rock_throw(self, start, target, DAH_W(uint16_t, self, DW_U1C));
}

/* the uShell020 re-arm [0xc743a4(shell, &target, &vel, &accel, [sp] u8 slot, [sp+4] 0)], a method of the live
 * uShell020 (W+0x20) = em092_shell020.c dah_shell20_launch */
static void shell20_rearm(void *self, void *sh, const float *target, const float *vel, const float *accel, uint32_t b)
{
    (void)self;
    dah_shell20_launch(sh, target, vel, accel, b & 0xff, 0);
}

/* ================= the handlers ================= */

/* 7.0 (0, 0) / 7.15 (1, 0) / 13.7 (1, 1) [0x82bd90(r1 = r5, r2 = r7)], C. W+0x978 = 1 every frame.
 * Start: setTargetMode(4); r7 == 1: modelRefresh, W+0xb15 = 20, motion 526 from frame 186 (blend 0); else motion 519
 * (r5 == 0) / 526, blend 100; then vertSet(630).
 * r7 == 1, motion window 186..432 (kind 9): x -= this+0xd58 * frac * 2.54065, not below -2900.
 * Frame 414 quake 6; 450 ship action 8 (r5) / 9, ship hit 0 (and, prologue with story <= 5 only, story += 1 and
 * 0xbe28e8(sQuest+0xe220, 19, 1)); 10 attack slot 1 = 55; 320 slot 1 = 57 (r5) / 56; 370 slot 0 = 44 (r5) / 1;
 * motion end -> 0x911ad0. */
void dah_h_82bd90(void *self, uint32_t r1, uint32_t r2)
{
    uint8_t *rec = REC(self);
    FIELD(uint8_t, rec, REC_W978) = 1;
    switch (STEP(self)) {
    case 0:
        dah_begin(self);
        setTargetMode(self, 4);
        if (r2 == 1) {
            modelRefresh(self);
            FIELD(uint8_t, self, EN_TL_STATE) = 20;           /* 4U W+0xb15 = 20 (em092.h, C) */
            setMotionEx(self, 526, 1, 0.0f, 186.0f);
        } else if (r1 == 0) setMotionEx(self, 519, 1, 100.0f, 0.0f);
        else setMotionEx(self, 526, 1, 100.0f, 0.0f);
        vertSet(self, 630.0f);
        return;
    case 1:
        if (r2 == 1) {
            float frac;
            if (motionCheck(self, 9, &frac, 186.0f, 432.0f)) {
                float *x = &POS(self)[0];
                *x = *x - FIELD(float, self, EN_TURN_K) * (frac * 2.54065f);
                if ((uint32_t)fbits(*x) >= 0xc5354000u) *x = -2900.0f;   /* 4U: unsigned compare with -2900.0 */
            }
        }
        if (atFrame(self, 414.0f)) dah_bfded0_quake(self, 6);
        if (atFrame(self, 450.0f)) {
            dah_ship_act(self, r1 ? 8 : 9);
            dah_831d48_ship_hit(self, 0);
            if (dah_prologue() && dah_story() <= 5)
                stub_n(self, 2, "prologue: sQuest+0xad20 += 1, 0xbe28e8(sQuest+0xe220, 19, 1)", 19, 1);
        }
        if (atFrame(self, 10.0f)) dah_attack(self, 1, 55, 0);
        if (atFrame(self, 320.0f)) dah_attack(self, 1, r1 ? 57 : 56, 0);
        if (atFrame(self, 370.0f)) dah_attack(self, 0, r1 ? 44 : 1, 0);
        if (isMotionEnd(self)) end_to_7(self);
        return;
    }
}

/* 7.1 (0) / 7.16 (1) [0x82c0f8(r1 = r4)], C. W+0x978 = 1 every frame. Start: setTargetMode(4), motion 521 / 527
 * (blend 100), vertSet(630). Frame 180 quake 9; 210 ship hit 0; 180 attack slot 1 = 55; 160 slot 0 = 5 / 37
 * (param 8); 196 slot 1 = 6 / 38 (param 16); motion end -> 0x911ad0. */
void dah_h_82c0f8(void *self, uint32_t r1, uint32_t r2)
{
    (void)r2;
    FIELD(uint8_t, REC(self), REC_W978) = 1;
    switch (STEP(self)) {
    case 0:
        dah_begin(self);
        setTargetMode(self, 4);
        setMotionEx(self, r1 ? 527 : 521, 1, 100.0f, 0.0f);
        vertSet(self, 630.0f);
        return;
    case 1:
        if (atFrame(self, 180.0f)) dah_bfded0_quake(self, 9);
        if (atFrame(self, 210.0f)) dah_831d48_ship_hit(self, 0);
        if (atFrame(self, 180.0f)) dah_attack(self, 1, 55, 0);
        if (atFrame(self, 160.0f)) dah_attack(self, 0, r1 ? 37 : 5, 8);
        if (atFrame(self, 196.0f)) dah_attack(self, 1, r1 ? 38 : 6, 16);
        if (isMotionEnd(self)) end_to_7(self);
        return;
    }
}

/* 7.2 (0) / 7.12 (1) [0x82c2f8(r1)], C. r1 == 1: 0xb0518c(this, 1) every frame (this+0xd30 = 1.0, no GU field:
 * stubbed). Start: setTargetMode(0), motion 563 (blend 30), vertSet(0), attack slot 0 = 33 (param 8). Frame 200
 * slot 0 = 2 and slot 1 = 30 (param 24); 266 slot 1 = 34 (param 16); 250 in area 2 with x > 5000 ship hit 0; motion
 * end: setTargetMode(0), setActionW(1, 0), thinkRequest(0). */
void dah_h_82c2f8(void *self, uint32_t r1, uint32_t r2)
{
    (void)r2;
    /* 0xb0518c(this, 1) = 0xb05184: this+0xd30 = 1.0 -> GU 0xc0644 this+0x13a0 = 1.0 (S: Stygian em057_01.h) */
    if (r1 == 1) FN(void (*)(void *), 0xc0644)(self);
    switch (STEP(self)) {
    case 0:
        dah_begin(self);
        setTargetMode(self, 0);
        setMotion(self, 563, 30.0f, 0.0f);
        vertSet(self, 0.0f);
        dah_attack(self, 0, 33, 8);
        return;
    case 1:
        if (atFrame(self, 200.0f)) {
            dah_attack(self, 0, 2, 24);
            dah_attack(self, 1, 30, 24);
        }
        if (atFrame(self, 266.0f)) dah_attack(self, 1, 34, 16);
        if (atFrame(self, 250.0f) && FIELD(uint8_t, self, EN_AREA_B) == 2 &&
            fbits(POS(self)[0]) > fbits(5000.0f))   /* 4U: signed compare of the float bits */
            dah_831d48_ship_hit(self, 0);
        if (isMotionEnd(self)) {
            setTargetMode(self, 0);
            setActionW(self, 1, 0);
            thinkRequest(self, 0);
        }
        return;
    }
}

/* 7.3 [0x82c494], C. Start: setTargetMode(0), motion 569 (blend 30), vertSet(0). Frame 305 attack slot 0 = 63; rocks
 * (0x8346c8) at 308 / 311 / 314 / 317 / 320, 4000 / 6000 / 8000 / 10000 ahead and the last around (9642, 0, 0);
 * motion end -> end (vt+0x164). */
void dah_h_82c494(void *self, uint32_t r1, uint32_t r2)
{
    (void)r1; (void)r2;
    switch (STEP(self)) {
    case 0:
        dah_begin(self);
        setTargetMode(self, 0);
        setMotion(self, 569, 30.0f, 0.0f);
        vertSet(self, 0.0f);
        return;
    case 1:
        if (atFrame(self, 305.0f)) dah_attack(self, 0, 63, 0);
        if (atFrame(self, 308.0f)) rock_8346c8(self, 4000.0f);
        if (atFrame(self, 311.0f)) rock_8346c8(self, 6000.0f);
        if (atFrame(self, 314.0f)) rock_8346c8(self, 8000.0f);
        if (atFrame(self, 317.0f)) rock_8346c8(self, 10000.0f);
        if (atFrame(self, 320.0f)) rock_8346c8(self, -1.0f);
        if (isMotionEnd(self)) dah_end(self);
        return;
    }
}

/* 7.4 [0x82c63c], C. Start: setTargetMode(4), motion 523 (blend 0), vertSet(630), attack slot 0 = 7 (param 9).
 * Motion 537: frame 148 quake 6 + ship hit 2; frame 100 ship action 8 (yaw < 0x8000) / 9. Motion ends: 537 ->
 * 0x911ad0; 536 -> 537; 523 -> 536 (flags 1, blend 4). */
void dah_h_82c63c(void *self, uint32_t r1, uint32_t r2)
{
    (void)r1; (void)r2;
    switch (STEP(self)) {
    case 0:
        dah_begin(self);
        setTargetMode(self, 4);
        setMotion(self, 523, 0.0f, 0.0f);
        vertSet(self, 630.0f);
        dah_attack(self, 0, 7, 9);
        return;
    case 1:
        if (curMotion(self) == 537) {
            if (atFrame(self, 148.0f)) {
                dah_bfded0_quake(self, 6);
                dah_831d48_ship_hit(self, 2);
            }
            if (atFrame(self, 100.0f)) dah_ship_act(self, (YAW(self) < 0x8000u) ? 8 : 9);
        }
        if (isMotionEnd(self) && curMotion(self) == 537) end_to_7(self);
        if (isMotionEnd(self) && curMotion(self) == 536) setMotionEx(self, 537, 1, 4.0f, 0.0f);
        if (isMotionEnd(self) && curMotion(self) == 523) setMotionEx(self, 536, 1, 4.0f, 0.0f);
        return;
    }
}

/* 7.5 (0) / 7.17 (1) [0x82c81c(r1 = r4)], C. Start: setTargetMode(4); r4 0: motion 514, attack slots 0 = 4, 1 = 54;
 * r4 1: motion 528, slots 0 = 40, 1 = 53 (blend 60); vertSet(630). Frame 320 ship hit 0; motion end -> 0x911ad0. */
void dah_h_82c81c(void *self, uint32_t r1, uint32_t r2)
{
    (void)r2;
    switch (STEP(self)) {
    case 0:
        dah_begin(self);
        setTargetMode(self, 4);
        if (r1 == 0) {
            setMotion(self, 514, 60.0f, 0.0f);
            dah_attack(self, 0, 4, 0);
            dah_attack(self, 1, 54, 0);
        } else if (r1 == 1) {
            setMotion(self, 528, 60.0f, 0.0f);
            dah_attack(self, 0, 40, 0);
            dah_attack(self, 1, 53, 0);
        }
        vertSet(self, 630.0f);
        return;
    case 1:
        if (atFrame(self, 320.0f)) dah_831d48_ship_hit(self, 0);
        if (isMotionEnd(self)) end_to_7(self);
        return;
    }
}

/* 7.6 [0x82c93c], C. W+0x978 = 1 every frame. Start: steps 1 / W+0x145 = 1, setTargetMode(4), motion 516 from 284
 * (blend 0), vertSet(-2200), placed at (-10200, 0, -19200) yaw 0x8000.
 * Step 1: x moves toward 220 over the frames left (end - frame, + end while W+0x145 == 1; clamped at 220), the yaw
 * toward 0 the same way; motion end: W+0x145 > 0 -> 516 again from 0; else step 2, motion 517 (blend 30), yaw 0, at
 * (220, 0, -19200), attack slot 0 = 8 (param 9). Not ended: vertAccel(7.86111), the value clamped at 630.
 * Step 2: speeds 1.2 (530 at 2) / 1.5 (531 at 12); 532: frame 42 ship action 9, 90 ship hit 2; vertAccel + clamp;
 * motion ends 533 -> vertSet(-2200), setTargetMode(4), setActionW(6, 9), thinkRequest(0); 532 -> 533 (1.5);
 * 531 -> 532 (1.5); 530 -> 531 (1.2); 529 -> 530 (1.2); 517 -> 529 (blend 4). */
static void rise_clamp(void *self)
{
    vertAccel(self, 7.86111f);
    float *v = &FIELD(float, REC(self), REC_VSPEED);
    *v = (fbits(*v) <= fbits(630.0f)) ? *v : 630.0f;   /* 4U: signed compare of the float bits */
}

void dah_h_82c93c(void *self, uint32_t r1, uint32_t r2)
{
    (void)r1; (void)r2;
    uint8_t *rec = REC(self);
    FIELD(uint8_t, rec, REC_W978) = 1;
    switch (STEP(self)) {
    case 0: {
        dah_begin(self);
        STEP1(self) = 1;
        setTargetMode(self, 4);
        setMotion(self, 516, 0.0f, 284.0f);
        vertSet(self, -2200.0f);
        float *p = POS(self);
        p[0] = -10200.0f; p[1] = 0.0f; p[2] = -19200.0f;
        YAW(self) = 0x8000;
        return;
    }
    case 1: {
        float left = motionLen(self) - motionFrame(self);
        if (STEP1(self) == 1) left = motionLen(self) + left;
        float dt = FIELD(float, self, EN_DT);
        float *x = &POS(self)[0];
        *x = *x + ((220.0f - *x) / left) * dt;
        if (fbits(*x) > fbits(220.0f)) *x = 220.0f;
        uint32_t yaw = YAW(self);
        float st = ((float)yaw / left) * dt;
        uint32_t d = (st > 0.0f) ? (st < 4294967296.0f ? (uint32_t)st : 0xffffffffu) : 0;   /* vcvt.u32 saturates */
        YAW(self) = (yaw >= d) ? yaw - d : 0;
        if (isMotionEnd(self)) {
            if (STEP1(self) != 0) {
                STEP1(self)--;
                setMotion(self, 516, 0.0f, 0.0f);
                return;
            }
            STEP(self)++;
            setMotionEx(self, 517, 1, 30.0f, 0.0f);
            YAW(self) = 0;
            float *p = POS(self);
            p[0] = 220.0f; p[1] = 0.0f; p[2] = -19200.0f;
            dah_attack(self, 0, 8, 9);
            return;
        }
        rise_clamp(self);
        return;
    }
    case 2:
        if (atFrame(self, 2.0f) && curMotion(self) == 530) setMotionSpeed(self, 1.2f);
        if (atFrame(self, 12.0f) && curMotion(self) == 531) setMotionSpeed(self, 1.5f);
        if (atFrame(self, 42.0f) && curMotion(self) == 532) dah_ship_act(self, 9);
        if (atFrame(self, 90.0f) && curMotion(self) == 532) dah_831d48_ship_hit(self, 2);
        if (atFrame(self, 102.0f)) (void)curMotion(self);   /* 4U reads the motion here and drops it */
        rise_clamp(self);
        if (isMotionEnd(self) && curMotion(self) == 533) {
            vertSet(self, -2200.0f);
            setTargetMode(self, 4);
            setActionW(self, 6, 9);
            thinkRequest(self, 0);
        }
        if (isMotionEnd(self) && curMotion(self) == 532) {
            setMotionEx(self, 533, 1, 4.0f, 0.0f);
            setMotionSpeed(self, 1.5f);
        }
        if (isMotionEnd(self) && curMotion(self) == 531) {
            setMotionEx(self, 532, 1, 4.0f, 0.0f);
            setMotionSpeed(self, 1.5f);
        }
        if (isMotionEnd(self) && curMotion(self) == 530) {
            setMotionEx(self, 531, 1, 4.0f, 0.0f);
            setMotionSpeed(self, 1.2f);
        }
        if (isMotionEnd(self) && curMotion(self) == 529) {
            setMotionEx(self, 530, 1, 4.0f, 0.0f);
            setMotionSpeed(self, 1.2f);
        }
        if (isMotionEnd(self) && curMotion(self) == 517) setMotionEx(self, 529, 1, 4.0f, 0.0f);
        return;
    }
}

/* 7.7 (0) / 7.27 (1) [0x82cea4(r1 = r6)], C. Start: setTargetMode(4), vertSet(630), motion 522 (blend 0), placed at
 * (-8000, 0, 100) yaw 0x4000 (r6 0) / (8000, 0, 100) yaw 0xc000 (r6 1), angles x / z 0, attack slot 0 = 9 (param 9).
 * Motion 534: window 100..340 (kind 3) -> 0x93010c (W+0x7a3d = 2, stubbed); prologue only (sQuest+0xad64 & 0x800):
 * frame 100 gong clear 0x5aa0c0 + 0xbe28e8(sQuest+0xe220, 28), frame 340 gong set 0x6a633c + 0xbe28e8(.., 34).
 * Frame 346 ship hit 1; motion 534 frame 350 ship action 12 (r6 0) / 13. Motion ends: 522 -> 534, 534 -> 535 (blend
 * 4); 535 -> vertSet(-2200), setTargetMode(4), setActionW(6, 9), thinkRequest(0). */
void dah_h_82cea4(void *self, uint32_t r1, uint32_t r2)
{
    (void)r2;
    switch (STEP(self)) {
    case 0: {
        dah_begin(self);
        setTargetMode(self, 4);
        vertSet(self, 630.0f);
        setMotion(self, 522, 0.0f, 0.0f);
        float *p = POS(self);
        uint32_t *ang = (uint32_t *)(REC(self) + REC_ANGLES);
        p[0] = r1 ? 8000.0f : -8000.0f; p[1] = 0.0f; p[2] = 100.0f;
        ang[0] = 0;
        ang[1] = r1 ? 0xc000 : 0x4000;
        ang[2] = 0;
        dah_attack(self, 0, 9, 9);
        return;
    }
    case 1:
        if (curMotion(self) == 534) {
            if (motionCheck(self, 3, 0, 100.0f, 340.0f))
                REC(self)[0x5d2d] = 2;   /* 0x93010c: W+0x7a3d = 2 -> GU rec+0x5d2d (em092_act7b.c REC_7A3D, C) */
            if (dah_prologue()) {
                if (atFrame(self, 100.0f)) {
                    dah_gong_clear(self);
                    stub_n(self, 5, "prologue: 0xbe28e8(sQuest+0xe220, 28, 0)", 28, 0);
                }
                if (atFrame(self, 340.0f)) {
                    dah_gong_set(self);
                    stub_n(self, 5, "prologue: 0xbe28e8(sQuest+0xe220, 34, 0)", 34, 0);
                }
            }
        }
        if (atFrame(self, 346.0f)) dah_831d48_ship_hit(self, 1);
        if (curMotion(self) == 534 && atFrame(self, 350.0f)) dah_ship_act(self, r1 ? 13 : 12);
        if (isMotionEnd(self)) {
            uint32_t m = curMotion(self);
            if (m == 522) setMotionEx(self, 534, 1, 4.0f, 0.0f);
            else if (m == 534) setMotionEx(self, 535, 1, 4.0f, 0.0f);
            else if (m == 535) {
                vertSet(self, -2200.0f);
                setTargetMode(self, 4);
                setActionW(self, 6, 9);
                thinkRequest(self, 0);
            }
        }
        return;
    }
}

/* 7.8 (0) / 7.11 (1) / 7.24 (2) / 7.25 (3) / 7.30 (4) [0x82d1d8(r1 = r6)], C.
 * Start: setTargetMode(4); r6 2: motion 545, attack slot 0 = 48, W+0x1c = hit serial; r6 3 / 4: motion 544, slot 0 =
 * 49; else motion 545, slot 0 = 25 (blend 60).
 * r6 2: rocks 0x83161c(idx 1..5, radius 1000) at frames 140 / 144 / 148 / 152 / 156.
 * r6 3 / 4: with a live uShell020 (W+0x20), frame 324: slot r5 = prologue 4, else serial & 1 (+ 2 when x < 0), r6 4
 * -> 5; the shell is re-armed toward the table 0xe0cbf8[r5] (g -2, tmin 40, speed 40) with byte {1,2,3,4,ff,6}[r5]
 * (0xc743a4). r6 3, frame 470: ship hit 3 (G rank) / 0.
 * r6 0 / 1: rocks from joint 100 (g -2, tmin 80, speed 75, group 0xffff): 140 at the target slot (r6 0) / around
 * the origin (r6 1, radius 1000); 144 around (0, 0, 2000); 148 around (0, 0, -3000).
 * Motion end -> 0x911ad0. */
static void rock_joint100(void *self, const float *target)
{
    float start[4];
    const float *j = jointPosP(self, 100);
    if (!j) { stub_n(self, 6, "rock: joint 100 unmapped", 100, 0); return; }
    start[0] = j[0]; start[1] = j[1]; start[2] = j[2]; start[3] = 0.0f;
    rock_throw(self, start, target, 0xffff);
}

void dah_h_82d1d8(void *self, uint32_t r1, uint32_t r2)
{
    static const float k_tbl[6][3] = {   /* 4U 0xe0cbf8 */
        {280.0f, 250.0f, -124.0f}, {90.0f, 250.0f, 512.0f}, {-280.0f, 250.0f, -137.0f},
        {-90.0f, 250.0f, 512.0f}, {180.0f, 250.0f, 800.0f}, {-10.0f, 550.0f, -1430.0f},
    };
    static const uint8_t k_slot[6] = {1, 2, 3, 4, 0xff, 6};   /* 4U 0x82d8c4 */
    static const float accel[4] = {0.0f, -2.0f, 0.0f, 0.0f};
    (void)r2;
    switch (STEP(self)) {
    case 0:
        dah_begin(self);
        setTargetMode(self, 4);
        if (r1 == 2) {
            setMotionEx(self, 545, 1, 60.0f, 0.0f);
            dah_attack(self, 0, 48, 0);
            void *m = SERIAL_MGR;
            if (m) DAH_W(uint16_t, self, DW_U1C) = (uint16_t)hitSerial(m);
        } else if (r1 == 3 || r1 == 4) {
            setMotionEx(self, 544, 1, 60.0f, 0.0f);
            dah_attack(self, 0, 49, 0);
        } else {
            setMotionEx(self, 545, 1, 60.0f, 0.0f);
            dah_attack(self, 0, 25, 0);
        }
        return;
    case 1:
        if (r1 == 2) {
            if (atFrame(self, 140.0f)) dah_83161c_rock(self, 1, 1000.0f);
            if (atFrame(self, 144.0f)) dah_83161c_rock(self, 2, 1000.0f);
            if (atFrame(self, 148.0f)) dah_83161c_rock(self, 3, 1000.0f);
            if (atFrame(self, 152.0f)) dah_83161c_rock(self, 4, 1000.0f);
            if (atFrame(self, 156.0f)) dah_83161c_rock(self, 5, 1000.0f);
        } else if (r1 == 3 || r1 == 4) {
            void *sh = DAH_W(void *, self, DW_SHELL20);
            if (sh && atFrame(self, 324.0f)) {
                uint32_t k;
                if (dah_prologue()) k = 4;
                else {
                    k = FIELD(uint16_t, self, EN_ACT_SERIAL) & 1;
                    if (POS(self)[0] < 0.0f) k = (k + 2) & 255;
                    if (r1 == 4) k = 5;
                }
                float target[4] = {k_tbl[k][0], k_tbl[k][1], k_tbl[k][2], 0.0f}, from[4], vel[4];
                from[0] = FIELD(float, sh, SH_POS);       /* 4U shell +0x100 */
                from[1] = FIELD(float, sh, SH_POS + 4);
                from[2] = FIELD(float, sh, SH_POS + 8);
                from[3] = 0.0f;
                dah_82b44c_aim(from, target, vel, -2.0f, 40.0f, 40.0f);
                shell20_rearm(self, sh, target, vel, accel, k_slot[k]);
            }
            if (r1 == 3 && atFrame(self, 470.0f)) {
                uint8_t *q = QUEST;
                dah_831d48_ship_hit(self, (q && questRank(q) >= 5) ? 3 : 0);
            }
        } else {
            float t[4];
            if (atFrame(self, 140.0f)) {
                if (r1 == 1) {
                    t[0] = t[1] = t[2] = 0.0f;
                    point_934f7c(t, t, FIELD(uint16_t, self, EN_ACT_SERIAL), 1000.0f);
                } else {
                    const float *g = (const float *)(REC(self) + REC_TARGET);
                    t[0] = g[0]; t[1] = g[1]; t[2] = g[2];
                }
                t[3] = 0.0f;
                rock_joint100(self, t);
            }
            if (atFrame(self, 144.0f)) {
                t[0] = 0.0f; t[1] = 0.0f; t[2] = 2000.0f; t[3] = 0.0f;
                point_934f7c(t, t, FIELD(uint16_t, self, EN_ACT_SERIAL), 1000.0f);
                rock_joint100(self, t);
            }
            if (atFrame(self, 148.0f)) {
                t[0] = 0.0f; t[1] = 0.0f; t[2] = -3000.0f; t[3] = 0.0f;
                point_934f7c(t, t, FIELD(uint16_t, self, EN_ACT_SERIAL), 1000.0f);
                rock_joint100(self, t);
            }
        }
        if (isMotionEnd(self)) end_to_7(self);
        return;
    }
}

/* ================= the dispatcher ================= */

/* category 7 [0x82ec18], C: jump table 0x82ec2c (32 entries). r2 = 7 (the category slot 44 loaded) unless the entry
 * sets it; "nop" entries keep r1 = the number. 7.18 / 7.28 / >= 32: 4U returns (no handler). */
void dah_cat7(void *self, uint32_t num)
{
    switch (num) {
    case 0: dah_h_82bd90(self, 0, 0); return;
    case 1: dah_h_82c0f8(self, 0, 7); return;
    case 2: dah_h_82c2f8(self, 0, 7); return;
    case 3: dah_h_82c494(self, 3, 7); return;
    case 4: dah_h_82c63c(self, 4, 7); return;
    case 5: dah_h_82c81c(self, 0, 7); return;
    case 6: dah_h_82c93c(self, 6, 7); return;
    case 7: dah_h_82cea4(self, 0, 7); return;
    case 8: dah_h_82d1d8(self, 0, 7); return;
    case 9: dah_h_82d908(self, 0, 7); return;
    case 10: dah_h_82dc74(self, 0, 7); return;
    case 11: dah_h_82d1d8(self, 1, 7); return;
    case 12: dah_h_82c2f8(self, 1, 7); return;
    case 13: dah_h_82d908(self, 1, 7); return;
    case 14: dah_h_82dc74(self, 1, 7); return;
    case 15: dah_h_82bd90(self, 1, 0); return;
    case 16: dah_h_82c0f8(self, 1, 7); return;
    case 17: dah_h_82c81c(self, 1, 7); return;
    case 19: dah_h_82e060(self, 0, 7); return;
    case 20: dah_h_82e060(self, 1, 7); return;
    case 21: dah_h_82e2f4(self, 21, 7); return;
    case 22: dah_h_82e5d0(self, 0, 7); return;
    case 23: dah_h_82e5d0(self, 1, 7); return;
    case 24: dah_h_82d1d8(self, 2, 7); return;
    case 25: dah_h_82d1d8(self, 3, 7); return;
    case 26: dah_h_82e6e8(self, 26, 7); return;
    case 27: dah_h_82cea4(self, 1, 7); return;
    case 29: dah_h_82eda4(self, 0, 7); return;
    case 30: dah_h_82d1d8(self, 4, 7); return;
    case 31: dah_h_82eda4(self, 1, 7); return;
    }
    /* port-only: 4U returns without ending; in GU an action that never ends freezes the AI (notes/port.md) */
    dah_log_action(self, "no 4U handler (cat 7) -> end");
    dah_end(self);
}
