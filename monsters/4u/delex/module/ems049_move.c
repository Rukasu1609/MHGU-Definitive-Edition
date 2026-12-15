/* ems049_move.c: Delex's (uEms049_00 = 4U uEm062) idle, jumps out of the sand and bites: category 0 (0x873134),
 * category 3 (0x872810, 0x872b84, 0x872df4, 3/6 = uEnemy base 0x910cf8) and category 7 (the inline cases of 0x870384, 0x873630, 0x873890,
 * 0x8739e8). Literal ports of 4U MH4U v1.1 code read 2026-12-13 (tools/dis4u.py, literal pools as raw words), 4U call
 * order, frames and constants unchanged. C = read in code, S = strong, G = guess. Everything below is C for "what 4U
 * does" unless marked; the mark on a GU counterpart says how sure the 4U -> GU pair is.
 *
 * 4U has two pointers: the base work W = [this+0xe28] (GU REC(self) through documented mappings only) and the class
 * block D = [this+0x8d88] (DLX_W). Fields used here:
 *   W+0x144 step = rec+0x1a1 (game.h, C); W+336 (0x150, the reference position the pitch is taken from) = rec+0x0
 *   (em092_move.c REC_WARP, C); W+352 / +368 velocity / acceleration = rec+0x10 / +0x20 (game.h, C); W+384 = rec+0x5c
 *   (game.h, C); W+408 position = rec+0x40 (C); W+0x1a8 / +0x1ac x angle / yaw = rec+0x50 / +0x54 (game.h, C); W+468
 *   timer = rec+0x1bc (em092.h, C); W+536 target slot 0 = rec+464 (game.h, S); W+0x624 ground height = rec+0x5b4
 *   (em092_move.c, C); W+0x79b0 = rec+0x5cdd (plan.md "Phase 5", the 0x91b0c8 pair, S); W+0x14c area = this+0x1054
 *   (em092.h EN_AREA_B, S); W+0x1d2 action serial = this+0x73e8 (EN_ACT_SERIAL, S: Dalamadur / Gogmazios / Dah'ren);
 *   W+0x5f8 ground attribute word = this+0x1068 (Purple Gypceros em009_01.c EN_GROUND_ATTR, C there); this+20 dt =
 *   this+28; this+656 motion frame = motionFrame(); D+0x1d (u8, the entry point picked by 7/10) = DLX_W.
 *
 * GU counterparts (4U in brackets; game.h / ems049.h ones not repeated):
 *   ballistic 0x7d718 [0x9110c8] (S: notes/api-map.md, Tigerstripe em067_01_moves.c: pos += v dt + a dt^2 / 2,
 *     v += a dt), attack 0x7df94 [0x914dfc] (C: Stygian em057_01.h site f003b8), GU slot 248 [0x94dcbc] (C: Stygian
 *     em057_01, setTargetMode(1) + action (0, 3)), GU slot 250 [0x911ad0] (ems049.h), setDest 0xc46c8 [0x92d0d4(this,
 *     pos, 0)] (S: Stygian em057_01_mv_e.c site f02ffc), 0x91b3cc = vertAccel(self, velocity y) (plan.md "Phase 5",
 *     C literal), 0x920058 = setMotionEx unless the motion already plays (em092.h dah_motion_keep, C), atan / sin /
 *     cos on u16 angles 0x568c8c / 0x568bf0 / 0x568bb8 = libm atan2f / sinf / cosf (S: em092_act6.c, game.h).
 *   Literal math (C, no GU function used): 0x8702c4, 0x872194 (class helpers), 0xaad5b0 (rotate x / z by a yaw),
 *     0xaacdd8 (squared x / z distance), 0x942ca4 -> 0xaacee4 -> 0xaad008 (the leap point), 0x20d1a0 -> 0x1ddb18 ->
 *     0x1ddc78 (point inside a capsule), 0xaac930 / 0x922288 (curves, dlx_curve / dlx_curve_motion).
 *
 * NOT mapped (dlx_stub, logged with a per-site budget; all listed in the report of 2026-12-13):
 *   W+0x3c4 = 1 (byte, written every frame by 0x872810 / 0x872b84 / 0x872df4): no documented GU field.
 * 0x661bec(mgr [0xef3cf0], this, &data, 84, 0xffff) in 7/2 at frame 42: a uShell001 of kind 84 (data: u32 100, vec
 *   (0, -50, 120), byte +0x18 = 0, u16 +26 = pitch to the target slot, u16 +28 = 0) = dlx_shot_post (ems049_shot.c,
 *   2026-12-13: the shell, its effects and its impact sound are there).
 * 0x936894(this, area << 8 | n, out) in 7/10 (the species' points 6 / 7 of the area): dlx_936894 below, em062's own
 *   point table. Port-only: outside the Great Desert's area 1 (4U: "no point" = (0, 0, 0)) 7/10 ends at once.
 *
 * The capsule 0xff0988 (7/7): its static data holds only the radius 400.0; the two end points are written by the
 * static initializer at 0xd2936c..0xd293b0 (C): A = (15.6, 242.7, 427.5), B = (-1.4, 242.7, -165.5). These are 4U
 * map coordinates at the height 242.7 of em062's points 6 / 7 on the Great Desert (dlx_936894): the ship's deck (S).
 * Effects / sounds posted here: none (4U's handlers post none; the shell of 7/2 posts its own, ems049_shot.c). */
#include "game.h"
#include "util.h"
#include "ems049.h"
#include "port.h"

/* ---- 4U base fields (header) ---- */
#define POS(self)      ((float *)(REC(self) + REC_POS_X))               /* [W+408] */
#define REF(self)      ((float *)(REC(self) + 0x0))                     /* [W+336] */
#define VEL(self)      ((float *)(REC(self) + REC_VEL))                 /* [W+352] */
#define ACC(self)      ((float *)(REC(self) + REC_ACCEL))               /* [W+368] */
#define TGT(self)      ((float *)(REC(self) + REC_TARGET))              /* [W+536] */
#define XANG(self)     FIELD(uint32_t, REC(self), REC_ANGLES)           /* [W+0x1a8] */
#define YAW(self)      FIELD(uint32_t, REC(self), REC_YAW)              /* [W+0x1ac] */
#define ANGLES(self)   ((const void *)&FIELD(uint32_t, REC(self), REC_ANGLES))   /* [W+424] */
#define TIMER(self)    FIELD(float, REC(self), 0x1bc)                   /* [W+468] */
#define GROUND_Y(self) FIELD(float, REC(self), 0x5b4)                   /* [W+0x624] */
#define DT(self)       FIELD(float, self, EN_DT)                        /* [this+20] */
#define AREA(self)     FIELD(uint8_t, self, 0x1054)                     /* [W+0x14c] */
#define GROUND_ATTR(self) FIELD(uint32_t, self, 0x1068)                 /* [W+0x5f8] */
#define SUB_B(self)    FIELD(uint8_t, REC(self), 0x5cdd)                /* [W+0x79b0] */
#define DW_POINT       0x1d                                             /* [D+0x1d] u8 */

/* ---- GU functions (header) ---- */
#define ballistic  FN(void (*)(void *), 0x7d718)                         /* [0x9110c8] */
#define attack     FN(void (*)(void *, uint32_t, uint32_t), 0x7df94)     /* [0x914dfc] */
#define setDest    FN(void (*)(void *, const float *, uint32_t), 0xc46c8)   /* [0x92d0d4] */

/* LOG ONLY (2026-12-15, study-delex-attack.md section 4: does a ship Delex's deck leap 7/7..7/10 run as in 4U?):
 * attack slot 0 = rec+0x998 (184 bytes per slot, Gogmazios em089_act.c ATK_SLOT0, C there): u16 +52 its serial
 * (0xffff = none), u8 +6 its hit byte (255 until it connects; C for shells in ems049_shot.c ATK_HIT, S for a monster
 * slot). Reads only, writes nothing; 120 lines for all Delex together. */
#define DLX_ATK0       0x998
static uint32_t s_deck_n;
static int deck_log_ok(void) { return ++s_deck_n <= 120; }

static void deck_log_start(void *self, uint32_t r1, const float *dest)
{
    const uint8_t *s = REC(self) + DLX_ATK0;
    if (deck_log_ok())
        logf("delex: %x deck leap 7/%u r1 %u start: at (%d, %d, %d), destination (%d, %d, %d), attack slot 0 serial %x, "
             "area %u", (uint32_t)self, FIELD(uint8_t, self, EN_ACT_NUM), r1, (int32_t)POS(self)[0],
             (int32_t)POS(self)[1], (int32_t)POS(self)[2], (int32_t)dest[0], (int32_t)dest[1], (int32_t)dest[2],
             FIELD(uint16_t, s, 52), AREA(self));
}

/* once per action (keyed by the unit and its action serial) when slot 0's hit byte leaves 255 */
static void deck_log_hit(void *self, uint32_t r1)
{
    static struct { void *self; uint16_t serial; } s_said[4];
    static uint32_t s_next;
    const uint8_t *s = REC(self) + DLX_ATK0;
    uint16_t serial = FIELD(uint16_t, self, EN_ACT_SERIAL);
    if (FIELD(uint8_t, s, 6) == 255) return;
    for (uint32_t i = 0; i < 4; i++) if (s_said[i].self == self && s_said[i].serial == serial) return;
    s_said[s_next & 3].self = self;
    s_said[s_next & 3].serial = serial;
    s_next++;
    if (deck_log_ok())
        logf("delex: %x deck leap 7/%u r1 %u: attack slot 0 CONNECTED (hit byte %u, serial %x) at (%d, %d, %d)",
             (uint32_t)self, FIELD(uint8_t, self, EN_ACT_NUM), r1, FIELD(uint8_t, s, 6), FIELD(uint16_t, s, 52),
             (int32_t)POS(self)[0], (int32_t)POS(self)[1], (int32_t)POS(self)[2]);
}

static void deck_log_flag(void *self, uint32_t r1)
{
    const uint8_t *s = REC(self) + DLX_ATK0;
    if (deck_log_ok())
        logf("delex: %x deck leap 7/%u r1 %u: attackFlag (in range), slot 0 serial %x hit byte %u, at (%d, %d, %d) "
             "floor %x", (uint32_t)self, FIELD(uint8_t, self, EN_ACT_NUM), r1, FIELD(uint16_t, s, 52),
             FIELD(uint8_t, s, 6), (int32_t)POS(self)[0], (int32_t)POS(self)[1], (int32_t)POS(self)[2],
             GROUND_ATTR(self));
}

/* the deck word when a leap ends (3/5 step 2 and 3/2): floor word, ground y and AI condition 3 (on sand, ems049_slots.c
 * case 3) */
void dlx_deck_floor_log(void *self, const char *where)
{
    if (deck_log_ok())
        logf("delex: %x %s: floor %x, ground y %d, AI condition 3 (sand) %u, at (%d, %d, %d)", (uint32_t)self, where,
             GROUND_ATTR(self), (int32_t)GROUND_Y(self), (GROUND_ATTR(self) & 0x800u) != 0, (int32_t)POS(self)[0],
             (int32_t)POS(self)[1], (int32_t)POS(self)[2]);
}

static void stub_n(uint32_t *n, void *self, const char *what, uint32_t a, uint32_t b)
{
    if (++*n <= 3) dlx_stub(self, what, a, b);
}

/* W+0x3c4 = 1 (0x872840 / 0x872bb0 / 0x872e20, every frame): no GU field known */
static void w3c4_set(void *self)
{
    static uint32_t s_n;
    stub_n(&s_n, self, "W+0x3c4 = 1 (no GU field)", 1, 0);
}

static float fsqrt(float x)
{
    float r;
    __asm__("vsqrt.f32 %0, %1" : "=t"(r) : "t"(x));    /* 4U vsqrt.f32 */
    return r;
}

uint32_t dlx_atan_u16(float y, float x)                       /* 4U 0x568c8c(s0, s1) (em092_act6.c, S) */
{
    return (uint32_t)(int32_t)(atan2f_gu(y, x) * 10430.378f + 0.5f) & 0xffff;
}

static float ang_rad(uint32_t a) { return (float)(a & 0xffff) * (6.28318531f / 65536.0f); }

/* 4U 0xaad5b0(v, a): rotate (x, z) by the u16 angle a (dala_shell001.c rot_y, C) */
static void rot_y(float *v, uint32_t a)
{
    float s = sinf_gu(ang_rad(a)), c = cosf_gu(ang_rad(a)), x = c * v[0] + s * v[2], z = c * v[2] - s * v[0];
    v[0] = x; v[2] = z;
}

/* 4U 0xaacdd8(a, b): squared x / z distance (C) */
float dlx_dist2_xz(const float *a, const float *b)
{
    float dx = b[0] - a[0], dz = b[2] - a[2];
    return dx * dx + dz * dz;
}

/* 4U compares some float results as signed integers (`vmov r0, s0; cmp r0, r1; bgt`): literal */
int dlx_bits_gt(float a, float b)
{
    union { float f; int32_t i; } x = {a}, y = {b};
    return x.i > y.i;
}

/* 4U 0x8702c4(this) (C): the x angle follows the movement since the reference position W+336: a = atan(-(dy),
 * horizontal distance); while the velocity y >= 0: a in 0xa001..0xdfff -> 0xe000; while it is < 0: a in
 * 0x2001..0x3fff -> 0x2000 (the dive / rise angle is limited to 45 degrees) */
static void h_8702c4(void *self)
{
    float vy = VEL(self)[1];
    float dx = POS(self)[0] - REF(self)[0], dy = POS(self)[1] - REF(self)[1], dz = POS(self)[2] - REF(self)[2];
    uint32_t a = dlx_atan_u16(-dy, fsqrt(dx * dx + dz * dz));
    XANG(self) = a;
    if (!(vy < 0.0f)) {
        if (a - 0xa001u < 0x3fffu) XANG(self) = 0xe000;
    } else {
        if (a - 0x2001u < 0x1fffu) XANG(self) = 0x2000;
    }
}

/* 4U 0x872194(this, r1, s0) (C): the vertical value W+384 steps toward a goal by s0 * 0.5 * dt and stops on it.
 * r1 = 0: goal 0.0; r1 = 1: goal = the ground height 0x93e7b4; other r1: nothing */
void dlx_872194(void *self, uint32_t r1, float s0)
{
    float step = s0 * 0.5f, goal, v;
    if (r1 == 0) goal = 0.0f;
    else if (r1 == 1) goal = dlxGroundHeight(self);
    else return;
    v = VSPEED(self);
    if (r1 == 0) {
        if (v < goal) {                               /* 0x872220 */
            dlxVertSet(self, v + DT(self) * step);
            if (VSPEED(self) > goal) dlxVertSet(self, goal);
        } else if (v > goal) {                        /* 0x872258 */
            dlxVertSet(self, v - DT(self) * step);
            if (VSPEED(self) < goal) dlxVertSet(self, goal);
        }
    } else {
        if (v > goal) {                               /* 0x8721dc */
            dlxVertSet(self, v - DT(self) * step);
            if (VSPEED(self) < goal) dlxVertSet(self, goal);
        } else if (v < goal) {                        /* 0x872298 */
            dlxVertSet(self, v + DT(self) * step);
            if (VSPEED(self) > goal) dlxVertSet(self, goal);
        }
    }
}

/* the x angle rises by 182.04444 (one degree) * dt per frame up to 0x2000 (0x8729f8 / 0x872a3c / 0x872b4c, C: the
 * step is (int)(0.5 + dt * 1.0 * 182.04444), its low 16 bits added) */
static void pitch_up(void *self)
{
    uint32_t a = XANG(self) + ((uint32_t)(int32_t)(0.5f + DT(self) * 1.0f * 182.04444885253906f) & 0xffffu);
    XANG(self) = a > 0x2000 ? 0x2000 : a;
}

/* ================= category 0: 0x873134 (C) =================
 * 0.0 / 0.1 / 0.2 (0x873184 / 0x8731c0 / 0x8731fc, the same code three times): every frame vertSet(50.0); step 0:
 *   setTargetMode(0), motion 1 through 0x920058 (flags 3, blend 6.0, start 0.0); step 1: motion end -> vt+0x164.
 * 0.3 (0x873278): step 0: 0x92e9d4(0.0), setMotion(15, blend 2.0, start 0.0); step 1: motion end -> 0x94dcbc.
 * 0.7 (0x8732dc): step 0: setTargetMode(4), motion 1 (flags 3, blend 6.0), vertSet(0.0); step 1: every frame
 *   0x872194(this, 0, 5.0), motion end -> 0x911ad0.
 * 0.4 / 0.5 / 0.6 and 0.8 up: 4U returns; so does the port (Dah'ren's cat 0: the end slots that set these numbers
 *   also request a think, so the AI replaces them; S). */
void dlx_h_873134(void *self, uint32_t r1)
{
    (void)r1;                                         /* 4U's dispatcher leaves W in r1; the handler reloads it */
    switch (FIELD(uint8_t, self, EN_ACT_NUM)) {
    case 0: case 1: case 2:
        dlxVertSet(self, 50.0f);                      /* 0x873188, s0 = [0x873364] */
        if (STEP(self) == 0) {                        /* 0x873248 */
            dlx_begin(self);
            setTargetMode(self, 0);
            dlx_motion_keep(self, 1, 3, 6.0f, 0.0f);
        } else if (STEP(self) == 1 && isMotionEnd(self)) {
            dlx_end(self);
        }
        return;
    case 3:
        if (STEP(self) == 0) {                        /* 0x8732b0 */
            dlx_begin(self);
            restApply(self, 0.0f);
            setMotion(self, 15, 2.0f, 0.0f);
        } else if (STEP(self) == 1 && isMotionEnd(self)) {
            VCALL0(self, SLOT_ACTION_END_3);          /* 0x94dcbc */
        }
        return;
    case 7:
        if (STEP(self) == 0) {                        /* 0x873328 */
            dlx_begin(self);
            setTargetMode(self, 4);
            dlx_motion_keep(self, 1, 3, 6.0f, 0.0f);
            dlxVertSet(self, 0.0f);
        } else if (STEP(self) == 1) {
            dlx_872194(self, 0, 5.0f);
            if (isMotionEnd(self)) VCALL0(self, SLOT_ACTION_END_7);   /* 0x911ad0 */
        }
        return;
    }
}

/* ================= 3/0, 3/1, 3/7: 0x872810 (r1 = 0 / 1 / 2) (C) =================
 * The jump out of the sand, three sizes. Every frame W+0x3c4 = 1 (stub).
 * step 0: setTargetMode(0), setMotion(13, blend 2.0), stopMove, velocity (0, 26.5, 20) and acceleration (0, -0.75, 0);
 *   r1 = 0: velocity z * 0.7; r1 = 2: velocity z * 1.5 and acceleration y * 1.5; the velocity is turned by the yaw.
 * step 1: 0x9110c8 (flight); motion end -> 0x92e9d4(150.0), setMotion(14, 0, 0), motion speed 0.9.
 * step 2: flight; motion end -> setMotion(15, blend 2.0); the x angle + 1 degree * dt (limit 0x2000).
 * step 3: flight, x angle as above; 0x91adb4(0.0) (down at the ground) -> vertSet(pos y - ground y), setTargetMode(4).
 * step 4: while W+384 >= the ground height 0x93e7b4: flight, 0x91b3cc, x angle as above; below it: vertSet(that
 *   height), x angle 0, 0x911ad0. */
void dlx_h_872810(void *self, uint32_t r1)
{
    w3c4_set(self);
    switch (STEP(self)) {
    case 0:                                           /* 0x872880 */
        dlx_begin(self);
        setTargetMode(self, 0);
        setMotion(self, 13, 2.0f, 0.0f);
        stopMove(self);
        VEL(self)[0] = 0.0f; VEL(self)[1] = 26.5f; VEL(self)[2] = 20.0f; VEL(self)[3] = 0.0f;
        ACC(self)[0] = 0.0f; ACC(self)[1] = -0.75f; ACC(self)[2] = 0.0f; ACC(self)[3] = 0.0f;
        if (r1 == 0) {
            VEL(self)[2] *= 0.699999988079071f;
        } else if (r1 == 2) {
            VEL(self)[2] *= 1.5f;
            ACC(self)[1] *= 1.5f;
        }
        rot_y(VEL(self), YAW(self));                  /* 0xaad5b0(W+352, W+0x1ac) */
        return;
    case 1:                                           /* 0x872950 */
        ballistic(self);
        if (!isMotionEnd(self)) return;
        STEP(self)++;
        restApply(self, 150.0f);
        setMotion(self, 14, 0.0f, 0.0f);
        setMotionSpeed(self, 0.8999999761581421f);
        return;
    case 2:                                           /* 0x8729b4 */
        ballistic(self);
        if (!isMotionEnd(self)) return;
        STEP(self)++;
        setMotion(self, 15, 2.0f, 0.0f);
        pitch_up(self);
        return;
    case 3:                                           /* 0x872a34 */
        ballistic(self);
        pitch_up(self);
        if (!dlxTimerReached(self, 0.0f)) return;
        STEP(self)++;
        dlxVertSet(self, POS(self)[1] - GROUND_Y(self));
        setTargetMode(self, 4);
        return;
    case 4: {                                         /* 0x872ac8 */
        float g = dlxGroundHeight(self);
        if (g > VSPEED(self)) {
            dlxVertSet(self, g);
            XANG(self) = 0;
            VCALL0(self, SLOT_ACTION_END_7);          /* 0x911ad0 */
        } else {                                      /* 0x872b38 */
            ballistic(self);
            vertAccel(self, VEL(self)[1]);            /* 0x91b3cc */
            pitch_up(self);
        }
        return;
    }
    }
}

/* 4U curve 0xff08d8 (0x872b84 step 1, through 0x922288) and 0xff08b0 (0x872df4 step 1 on the timer, 7/4 on the motion
 * frame, through 0xaac930): {key, value} pairs, a negative key ends (C, data words read) */
static const float k_ff08d8[] = {0.0f, 40.0f, 8.0f, 50.0f, 15.0f, 15.0f, 20.0f, 0.0f, -1.0f, 0.0f};
static const float k_ff08b0[] = {0.0f, -300.0f, 15.0f, -190.0f, 30.0f, 0.0f, 88.0f, 0.0f, -1.0f, 0.0f};

/* ================= 3/3, 3/4: 0x872b84 (r1 = 0 / 1) (C) =================
 * The jump that starts under the sand. Every frame W+0x3c4 = 1 (stub).
 * step 0: setTargetMode(4), setMotion(15, blend 2.0), vertSet(ground height 0x93e7b4), velocity (0, 46.5, 20),
 *   acceleration (0, -1.5, 0) (no stopMove here); r1 = 0: velocity z * 0.7; velocity turned by the yaw.
 * step 1: 0x915d7c(curve 0xff08d8 at the motion frame * motion speed), position x / z += velocity * dt, 0x8702c4;
 *   once W+384 >= 0: next step, 0x92e9d4(W+384).
 * step 2: flight 0x9110c8, 0x8702c4; 0x91adb4(0.0) -> vertSet(pos y - ground y), setTargetMode(4).
 * step 3: while W+384 >= the ground height: flight, 0x91b3cc, 0x8702c4; below: vertSet(it), x angle 0, 0x911ad0. */
void dlx_h_872b84(void *self, uint32_t r1)
{
    w3c4_set(self);
    switch (STEP(self)) {
    case 0:                                           /* 0x872c20 */
        dlx_begin(self);
        setTargetMode(self, 4);
        setMotion(self, 15, 2.0f, 0.0f);
        dlxVertSet(self, dlxGroundHeight(self));
        VEL(self)[0] = 0.0f; VEL(self)[1] = 46.5f; VEL(self)[2] = 20.0f; VEL(self)[3] = 0.0f;
        ACC(self)[0] = 0.0f; ACC(self)[1] = -1.5f; ACC(self)[2] = 0.0f; ACC(self)[3] = 0.0f;
        if (r1 == 0) VEL(self)[2] *= 0.699999988079071f;
        rot_y(VEL(self), YAW(self));
        return;
    case 1:                                           /* 0x872cc0 */
        vertAccel(self, dlx_curve_motion(self, k_ff08d8));   /* 0x922288 -> 0x915d7c */
        POS(self)[0] += VEL(self)[0] * DT(self);
        POS(self)[2] += VEL(self)[2] * DT(self);
        h_8702c4(self);
        if (VSPEED(self) < 0.0f) return;
        STEP(self)++;
        restApply(self, VSPEED(self));
        return;
    case 2:                                           /* 0x872d48 */
        ballistic(self);
        h_8702c4(self);
        if (!dlxTimerReached(self, 0.0f)) return;
        STEP(self)++;
        dlxVertSet(self, POS(self)[1] - GROUND_Y(self));
        setTargetMode(self, 4);
        return;
    case 3: {                                         /* 0x872be0 */
        float g = dlxGroundHeight(self);
        if (VSPEED(self) >= g) {                      /* 0x872db4 */
            ballistic(self);
            vertAccel(self, VEL(self)[1]);            /* 0x91b3cc */
            h_8702c4(self);
        } else {
            dlxVertSet(self, g);
            XANG(self) = 0;
            VCALL0(self, SLOT_ACTION_END_7);          /* 0x911ad0 */
        }
        return;
    }
    }
}

/* ================= 3/5: 0x872df4 (C) =================
 * A jump from under the sand toward the target slot. Every frame W+0x3c4 = 1 (stub). The yaw W+0x1ac is taken out on
 * entry (set to 0) and written back on every exit; step 0 and the end replace the value that is written back.
 * step 0: setTargetMode(4), setMotion(15, blend 2.0), vertSet(ground height), stopMove, velocity (0, 46.5, 15),
 *   acceleration (0, -1.5, 0), timer W+468 = 0; the yaw to write back = 0x8000 + (action serial & 0x1fff) when
 *   position x >= 0, else 0x8000 - that.
 * step 1: timer += dt; vertSet(curve 0xff08b0 at the timer); position x / z += velocity * dt; once W+384 >= 0: next
 *   step, 0x92e9d4(W+384), velocity turned by the angle atan(target x - x, target z - z).
 * step 2: flight, 0x8702c4; while velocity y <= 0 an x angle of 1..0x4000 becomes 0; 0x91adb4(50.0) reached: ground
 *   attribute word W+0x5f8 has a bit other than 0x800 -> setActionNext(3, 2); else 0x91adb4(0.0) reached ->
 *   vertSet(pos y - ground y), setTargetMode(4).
 * step 3: while W+384 >= the ground height: flight, 0x91b3cc; below: vertSet(it), yaw to write back 0x8000, x angle
 *   0, 0x911ad0. */
void dlx_h_872df4(void *self, uint32_t r1)
{
    (void)r1;
    w3c4_set(self);
    uint32_t yaw = YAW(self);                         /* r6 */
    YAW(self) = 0;
    switch (STEP(self)) {
    case 0: {                                         /* 0x872e60 */
        dlx_begin(self);
        setTargetMode(self, 4);
        setMotion(self, 15, 2.0f, 0.0f);
        dlxVertSet(self, dlxGroundHeight(self));
        stopMove(self);
        VEL(self)[0] = 0.0f; VEL(self)[1] = 46.5f; VEL(self)[2] = 15.0f; VEL(self)[3] = 0.0f;
        ACC(self)[0] = 0.0f; ACC(self)[1] = -1.5f; ACC(self)[2] = 0.0f; ACC(self)[3] = 0.0f;
        uint32_t rnd = FIELD(uint16_t, self, EN_ACT_SERIAL) & ~0xe000u;   /* ldrh [W+0x1d2], bic #0xe000 */
        TIMER(self) = 0.0f;
        yaw = POS(self)[0] >= 0.0f ? rnd + 0x8000u : 0x8000u - rnd;
        break;
    }
    case 1:                                           /* 0x872f04 */
        TIMER(self) += DT(self);
        dlxVertSet(self, dlx_curve(k_ff08b0, TIMER(self)));
        POS(self)[0] += VEL(self)[0] * DT(self);
        POS(self)[2] += VEL(self)[2] * DT(self);
        if (VSPEED(self) < 0.0f) break;
        STEP(self)++;
        restApply(self, VSPEED(self));
        rot_y(VEL(self), dlx_atan_u16(TGT(self)[0] - POS(self)[0], TGT(self)[2] - POS(self)[2]));
        break;
    case 2:                                           /* 0x872fd0 */
        ballistic(self);
        h_8702c4(self);
        if (!(VEL(self)[1] > 0.0f) && XANG(self) - 1u < 0x4000u) XANG(self) = 0;
        if (!dlxTimerReached(self, 50.0f)) break;
        if (GROUND_ATTR(self) & ~0x800u) {            /* bics r0, [W+0x5f8], #2048 */
            dlx_deck_floor_log(self, "3/5 step 2: not sand at 50 -> 3/2");   /* log only */
            dlx_chain(self, 3, 2);
            break;
        }
        if (!dlxTimerReached(self, 0.0f)) break;
        dlx_deck_floor_log(self, "3/5 step 2: sand at 0 -> step 3");          /* log only */
        STEP(self)++;
        dlxVertSet(self, POS(self)[1] - GROUND_Y(self));
        setTargetMode(self, 4);
        break;
    case 3: {                                         /* 0x8730a8 */
        float g = dlxGroundHeight(self);
        if (VSPEED(self) >= g) {                      /* 0x87310c */
            ballistic(self);
            vertAccel(self, VEL(self)[1]);            /* 0x91b3cc */
        } else {
            dlxVertSet(self, g);
            yaw = 0x8000;
            XANG(self) = 0;
            VCALL0(self, SLOT_ACTION_END_7);          /* 0x911ad0 */
        }
        break;
    }
    }
    YAW(self) = yaw;                                  /* 0x873120 */
}

/* port-only log of 3/6 (budget 120, shared by all Delex) */
static void dlx_36_log(void *self, const char *what)
{
    static uint32_t s_n;
    if (++s_n <= 120)
        logf("delex: %x 3/6 step %u: %s at (%d, %d, %d) ground %d floor %x sub %u", (uint32_t)self, STEP(self), what,
             (int32_t)POS(self)[0], (int32_t)POS(self)[1], (int32_t)POS(self)[2], (int32_t)GROUND_Y(self),
             GROUND_ATTR(self), SUB_B(self));
}

/* ================= 3/6: uEnemy base 0x910cf8 (C, read 2026-12-14, tools/dis4u.py 910cf8) =================
 * The leap off the deck into the sand beside the hull (7/8 and 7/10 chain here: 0x873ad4). Constants 0x911010..
 * 0x911040: 0, 25.75, 20, -0.75, 2.0, 182.04 (1 degree), 0.5, 1.0, 150, 0.9, 50, 120, 5. Every frame W+0x3c4 = 1 (stub).
 * step 0: setTargetMode(0), setMotion(13, blend 2.0), stopMove, velocity (0, 25.75, 20), acceleration (0, -0.75, 0),
 *   velocity turned by the yaw (no r1 variants, unlike 3/0's 26.5).
 * step 1: flight; motion end -> 0x92e9d4(150.0), setMotion(14, 0, 0), motion speed 0.9.
 * step 2: flight; motion end -> setMotion(15, blend 2.0), x angle + 1 degree * dt (limit 0x2000).
 * step 3: flight, x angle as above; 0x91adb4(50.0) reached: ground word W+0x5f8 has a bit other than 0x800 ->
 *   setActionNext(3, 2); else 0x91adb4(0.0) reached -> vertSet(pos y - ground y), setTargetMode(4) (into the sand).
 * step 4: while W+384 >= the ground height: flight, 0x91b3cc, x angle as above; below it: vertSet(that height), yaw
 *   0x8000, x angle 0, timer W+468 = 120, stopMove, velocity z (W+360) = 5.0.
 * step 5: yaw 0x8000 every frame; timerDown(W+468) -> 0x911ad0. */
void dlx_h_910cf8(void *self)
{
    w3c4_set(self);
    switch (STEP(self)) {
    case 0:                                           /* 0x910d6c */
        dlx_begin(self);
        setTargetMode(self, 0);
        setMotion(self, 13, 2.0f, 0.0f);
        stopMove(self);
        VEL(self)[0] = 0.0f; VEL(self)[1] = 25.75f; VEL(self)[2] = 20.0f; VEL(self)[3] = 0.0f;
        ACC(self)[0] = 0.0f; ACC(self)[1] = -0.75f; ACC(self)[2] = 0.0f; ACC(self)[3] = 0.0f;
        rot_y(VEL(self), YAW(self));                  /* 0xaad5b0(W+352, W+0x1ac) */
        dlx_36_log(self, "jump off the deck (motion 13)");
        return;
    case 1:                                           /* 0x910dec */
        ballistic(self);
        if (!isMotionEnd(self)) return;
        STEP(self)++;
        restApply(self, 150.0f);
        setMotion(self, 14, 0.0f, 0.0f);
        setMotionSpeed(self, 0.8999999761581421f);
        return;
    case 2:                                           /* 0x910e50 */
        ballistic(self);
        if (!isMotionEnd(self)) return;
        STEP(self)++;
        setMotion(self, 15, 2.0f, 0.0f);
        pitch_up(self);
        return;
    case 3:                                           /* 0x910ed0 */
        ballistic(self);
        pitch_up(self);
        if (!dlxTimerReached(self, 50.0f)) return;
        if (GROUND_ATTR(self) & ~0x800u) {            /* bics r0, [W+0x5f8], #2048 (0x910f2c) */
            dlx_36_log(self, "50 above a floor without the sand bit -> 3/2");
            dlx_chain(self, 3, 2);
            return;
        }
        if (!dlxTimerReached(self, 0.0f)) return;
        STEP(self)++;
        dlxVertSet(self, POS(self)[1] - GROUND_Y(self));
        setTargetMode(self, 4);
        dlx_36_log(self, "into the sand (class 4)");
        return;
    case 4: {                                         /* 0x910fa4 */
        float g = dlxGroundHeight(self);
        if (VSPEED(self) >= g) {                      /* bhs 0x911044 */
            ballistic(self);
            vertAccel(self, VEL(self)[1]);            /* 0x91b3cc */
            pitch_up(self);
            return;
        }
        STEP(self)++;
        dlxVertSet(self, g);
        YAW(self) = 0x8000;
        XANG(self) = 0;
        TIMER(self) = 120.0f;
        stopMove(self);
        VEL(self)[2] = 5.0f;                          /* W+360 */
        return;
    }
    case 5:                                           /* 0x911090 */
        YAW(self) = 0x8000;
        if (timerDown(self, &TIMER(self), 1.0f)) {    /* 0xb0709c(this, &W+468) */
            dlx_36_log(self, "wait 120 over -> 0x911ad0");
            VCALL0(self, SLOT_ACTION_END_7);          /* 0x911ad0 */
        }
        return;
    }
}

/* ================= category 7 inline cases of 0x870384 (C) ================= */

/* 7/0 (0x8703d4): step 0: setTargetMode(4), setMotion(0x201, blend 6.0), attack(0, 2); step 1: frames 0..60
 * (motionCheck kind 3) turnToTarget(91, 0); motion end -> 0x911ad0.
 * 7/1 (0x870470): the same with motion 0x202, attack(0, 3), frames 0..50, turn 73. */
static void dlx_7_bite(void *self, uint32_t motion, uint32_t atk, float until, uint32_t turn)
{
    if (STEP(self) == 0) {
        dlx_begin(self);
        setTargetMode(self, 4);
        setMotion(self, motion, 6.0f, 0.0f);
        attack(self, 0, atk);
    } else if (STEP(self) == 1) {
        if (motionCheck(self, 3, 0, 0.0f, until)) turnToTarget(self, turn, 0);
        if (isMotionEnd(self)) VCALL0(self, SLOT_ACTION_END_7);
    }
}

void dlx_7_0(void *self) { dlx_7_bite(self, 0x201, 2, 60.0f, 91); }
void dlx_7_1(void *self) { dlx_7_bite(self, 0x202, 3, 50.0f, 73); }

/* 7/3 (0x870520): step 0: setTargetMode(0), setMotion(0x205, blend 6.0), attack(0, 1); step 1: motion end ->
 * vt+0x164 */
void dlx_7_3(void *self)
{
    if (STEP(self) == 0) {
        dlx_begin(self);
        setTargetMode(self, 0);
        setMotion(self, 0x205, 6.0f, 0.0f);
        attack(self, 0, 1);
    } else if (STEP(self) == 1 && isMotionEnd(self)) {
        dlx_end(self);
    }
}

/* 7/4 (0x870588): step 0: setTargetMode(0), setMotion(0x206, blend 6.0), attack(0, 1); step 1: vertSet(curve
 * 0xff08b0 at the motion frame this+656, no speed factor: 0xaac930 direct), a value above 0 -> vertSet(0.0); motion
 * end -> vt+0x164 */
void dlx_7_4(void *self)
{
    if (STEP(self) == 0) {
        dlx_begin(self);
        setTargetMode(self, 0);
        setMotion(self, 0x206, 6.0f, 0.0f);
        attack(self, 0, 1);
    } else if (STEP(self) == 1) {
        dlxVertSet(self, dlx_curve(k_ff08b0, motionFrame(self)));
        if (VSPEED(self) > 0.0f) dlxVertSet(self, 0.0f);
        if (isMotionEnd(self)) dlx_end(self);
    }
}

/* 7/5 (0x870640): step 0: setTargetMode(4), setMotion(0x209, blend 4.0), setStopDist(0, 700.0), attackEx(0, 4, 3),
 * stopMove, velocity z = 15.0, rotateVel(angles, 0). step 1: inRange(0, 0) -> attackFlag(0) + 0x911ad0, else
 * rotateVel(angles, 0); then in both cases 0x872194(this, 0, 10.0) */
void dlx_7_5(void *self)
{
    if (STEP(self) == 0) {                            /* 0x870694 */
        dlx_begin(self);
        setTargetMode(self, 4);
        setMotion(self, 0x209, 4.0f, 0.0f);
        setStopDist(self, 0, 0, 700.0f);
        attackEx(self, 0, 4, 3);
        stopMove(self);
        VEL(self)[2] = 15.0f;
        rotateVel(self, ANGLES(self), 0);
    } else if (STEP(self) == 1) {
        if (inRange(self, 0, 0)) {
            attackFlag(self, 0);
            VCALL0(self, SLOT_ACTION_END_7);
        } else {
            rotateVel(self, ANGLES(self), 0);         /* 0x870744 */
        }
        dlx_872194(self, 0, 10.0f);                     /* 0x870758 */
    }
}

/* 7/9 (0x870798): step 0: setTargetMode(0), setMotion(0x207, 0, 0); step 1: motion end -> attackFlag(0), vt+0x164 */
void dlx_7_9(void *self)
{
    if (STEP(self) == 0) {
        dlx_begin(self);
        setTargetMode(self, 0);
        setMotion(self, 0x207, 0.0f, 0.0f);
    } else if (STEP(self) == 1 && isMotionEnd(self)) {
        attackFlag(self, 0);
        dlx_end(self);
    }
}

/* ================= 7/2: 0x873630 (C) =================
 * The spit. step 0: setTargetMode(4), setMotion(0x203, blend 4.0), stopMove, velocity z = -10.0.
 * step 1: frame 42: the shell 0x661bec kind 84 (ems049_shot.c); frame 12: motion speed 0.5; frame 20: motion speed
 *   1.0; frames 12..20 (kind 3): rotateVel(angles, 0) + turnToTarget(182, 0); motion end: setTargetMode(4),
 *   setActionW(6, 7), thinkRequest(0). */
void dlx_h_873630(void *self, uint32_t r1)
{
    (void)r1;
    if (STEP(self) == 0) {                            /* 0x873810 */
        dlx_begin(self);
        setTargetMode(self, 4);
        setMotion(self, 0x203, 4.0f, 0.0f);
        stopMove(self);
        VEL(self)[2] = -10.0f;
        return;
    }
    if (STEP(self) != 1) return;
    if (motionCheck(self, 0, 0, 42.0f, 0.0f)) {       /* 0x873688: data {u32 100, (0, -50, 120), u8 0, u16 pitch, u16 0} */
        float dx = TGT(self)[0] - POS(self)[0], dy = TGT(self)[1] - POS(self)[1], dz = TGT(self)[2] - POS(self)[2];
        uint32_t pitch = dlx_atan_u16(-dy, fsqrt(dx * dx + dz * dz));
        dlx_shot_post(self, pitch);                   /* 0x873714: 0x661bec(.., 84, 0xffff) = ems049_shot.c */
    }
    if (motionCheck(self, 0, 0, 12.0f, 0.0f)) setMotionSpeed(self, 0.5f);
    if (motionCheck(self, 0, 0, 20.0f, 0.0f)) setMotionSpeed(self, 1.0f);
    if (motionCheck(self, 3, 0, 12.0f, 20.0f)) {
        rotateVel(self, ANGLES(self), 0);
        turnToTarget(self, 182, 0);
    }
    if (isMotionEnd(self)) {
        setTargetMode(self, 4);
        setActionW(self, 6, 7);                       /* 0x935ac8 */
        thinkRequest(self, 0);                        /* 0x927730 */
    }
}

/* ================= 7/6: 0x873890 (C) =================
 * step 0: setTargetMode(0), setMotion(0x207, 0, 0), setStopDist(0, 0.0), stopMove, velocity z = 7.5, attackEx(0, 5,
 *   3). step 1: inRange(0, 64) -> attackFlag(0), next step, setTargetMode(4), setMotion(520, blend 6.0); else
 *   rotateVel(angles, 0). step 2: motion end -> 0x911ad0. */
void dlx_h_873890(void *self, uint32_t r1)
{
    (void)r1;
    switch (STEP(self)) {
    case 0:                                           /* 0x8738e8 */
        dlx_begin(self);
        setTargetMode(self, 0);
        setMotion(self, 0x207, 0.0f, 0.0f);
        setStopDist(self, 0, 0, 0.0f);
        stopMove(self);
        VEL(self)[2] = 7.5f;
        attackEx(self, 0, 5, 3);
        return;
    case 1:                                           /* 0x873954 */
        if (inRange(self, 0, 64)) {
            attackFlag(self, 0);
            STEP(self)++;
            setTargetMode(self, 4);
            setMotion(self, 520, 6.0f, 0.0f);
        } else {
            rotateVel(self, ANGLES(self), 0);
        }
        return;
    case 2:                                           /* 0x8738c8 */
        if (isMotionEnd(self)) VCALL0(self, SLOT_ACTION_END_7);
        return;
    }
}

/* ================= 7/7, 7/8, 7/10: 0x8739e8 (r1 = 0 / 1 / 2) (C) ================= */

/* the capsule 0xff0988: +8 A, +24 B (static initializer 0xd2936c.., header), +40 radius */
static const float k_cap_a[3] = {15.600000381469727f, 242.6999969482422f, 427.5f};
static const float k_cap_b[3] = {-1.399999976158142f, 242.6999969482422f, -165.5f};
#define K_CAP_R 400.0f

/* 4U 0x942ca4(this, out, a, b, [sp] mode 0, [sp+4] packed, s0) (C (literal), mode 0 only: 0x8739e8 passes 0; mode 1
 * = 0xaacf70 with a second angle is not used by Delex). packed = the u16 action serial W+0x1d2: distance = s0 *
 * (packed & 0xff) / 255, t = ((packed >> 4) & 0xff) / 255, angle = packed & 0xff00.
 * 0xaacee4(out, a, b, angle, distance, t): t limited to 0..1 (the upper test compares the float's bits with 1.0's),
 * p = b + (a - b) * t. 0xaad008(out, p, angle, distance): out = p + (sin(angle) * distance, 0, cos(angle) *
 * distance); out's w is not written. */
static void h_942ca4(float *out, const float *a, const float *b, uint32_t packed, float s0)
{
    float dist = s0 * ((float)(packed & 0xff) * 0.003921568859368563f);
    float t = (float)((packed >> 4) & 0xff) * 0.003921568859368563f;
    uint32_t angle = packed & 0xff00;
    if (dlx_bits_gt(t, 1.0f)) t = 1.0f;                   /* 0xaacf18 */
    if (t < 0.0f) t = 0.0f;
    float p[3] = {b[0] + (a[0] - b[0]) * t, b[1] + (a[1] - b[1]) * t, b[2] + (a[2] - b[2]) * t};
    float sn = sinf_gu(ang_rad(angle)), cs = cosf_gu(ang_rad(angle));   /* 0x568bf0 / 0x568bb8 */
    out[0] = p[0] + (cs * 0.0f + sn * dist);
    out[1] = p[1];
    out[2] = p[2] + (cs * dist - sn * 0.0f);
}

/* 4U 0x20d1a0(capsule {a, b, r}, p) -> 1 inside (C (literal)): |b - a|^2 < 2^-23: |p - a|^2 <= r^2; else 0x1ddb18 ->
 * 0x1ddc78: u = (b - a) / |b - a|, t = u . (p - a) limited to 0..|b - a| (as u . (b - a)), d2 = |(p - a) - u t|^2;
 * inside unless r^2 < d2 */
static int h_20d1a0(const float *a, const float *b, float r, const float *p)
{
    float d[3] = {b[0] - a[0], b[1] - a[1], b[2] - a[2]}, w[3] = {p[0] - a[0], p[1] - a[1], p[2] - a[2]};
    float dd = d[0] * d[0] + d[1] * d[1] + d[2] * d[2];
    if (dd < 1.1920928955078125e-07f) return w[0] * w[0] + w[1] * w[1] + w[2] * w[2] <= r * r;
    float inv = 1.0f / fsqrt(dd), u[3] = {d[0] * inv, d[1] * inv, d[2] * inv};
    float len = u[0] * d[0] + u[1] * d[1] + u[2] * d[2], t = u[0] * w[0] + u[1] * w[1] + u[2] * w[2];
    if (t >= len) t = len;
    if (0.0f > t) t = 0.0f;
    float c[3] = {w[0] - u[0] * t, w[1] - u[1] * t, w[2] - u[2] * t};
    return !(r * r < c[0] * c[0] + c[1] * c[1] + c[2] * c[2]);
}

/* 4U 0x936894(this, area << 8 | n, out) -> 0x689f7c: the species' point n of the area, from the emd's point table
 * (emd word 18: {u8 stage, list} -> 16-byte {u8 area, u8 count, points} -> 12-byte points; Gogmazios em089_act.c has
 * the format, C); no stage / area match -> (0, 0, 0, 0). em062's table (em_data.arc, read 2026-12-13, C): one stage,
 * 6 (the Great Desert), one area, 1, eight points, below. Points 6 / 7 lie at the height 242.7 of 7/7's capsule
 * (0xff0988): the ship's deck (S). Here: the Great Desert is the running stage alias with our folder 33 (the test
 * Dah'ren's dah_on_desert() makes), the area byte keeps 4U's number (em092.h, S). 4U has no bound on n (it reads
 * past the table): n >= 8 is answered as "no point" and logged. Returns 1 with a point, 0 without. */
static const float k_points_s6a1[8][3] = {
    {1469.0f, 112.7f, -413.7f}, {1411.8f, 112.7f, 496.8f}, {-1401.1f, 112.7f, -366.7f}, {-1404.6f, 112.7f, 413.3f},
    {1781.7f, 32.7f, 3764.0f}, {-1650.8f, 32.7f, 3492.2f}, {720.0f, 242.7f, 180.0f}, {-720.1f, 242.7f, 180.0f},
};

int dlx_936894(void *self, uint32_t key, float *out)
{
    static uint32_t s_n;
    const struct port_stage *s = port_running_alias();
    uint32_t area = key >> 8 & 0xff, n = key & 0xff;
    out[0] = out[1] = out[2] = out[3] = 0.0f;
    if (!(s && s->folder == DAHREN_MOHRAN_STAGE_FOLDER) || area != 1) return 0;
    if (n >= 8) {
        stub_n(&s_n, self, "0x936894 point past em062's table (4U reads on)", area, n);
        return 0;
    }
    out[0] = k_points_s6a1[n][0]; out[1] = k_points_s6a1[n][1]; out[2] = k_points_s6a1[n][2];
    return 1;
}

/* step 0: setTargetMode(0), setMotion(0x207, 0, 0);
 *   r1 = 0: the leap point 0x942ca4 on the capsule's axis (random along it, random direction, up to 400 away) ->
 *     0x92d0d4(this, point, 0), setTarget(6, 254, 0, slot 0);
 *   r1 = 2: the nearer (x / z) of the area's points 6 / 7 (7 on a tie) -> D+0x1d, that point -> 0x92d0d4,
 *     setTarget(6, 254, 0, 0) (STUB: port-only end, header);
 *   then for all: setStopDist(0, 0.0), stopMove, velocity z = 7.5, attackEx(0, 5, 3).
 * step 1: setTarget(6, 254, 0, 0) every frame; inRange(0, 384) reached -> attackFlag(0) and
 *   r1 = 0: vt+0x164; r1 = 1: x / z distance^2 to the target slot > 90000 (bits) or target x * (x - reference x) < 0
 *     -> vt+0x164, else setActionNext(3, 6); r1 = 2: distance^2 to the point D+0x1d > 62500 -> vt+0x164, else
 *     setActionNext(3, 6);
 *   not reached -> rotateVel(angles, 0).
 *   r1 = 0, after both branches: unless W+0x79b0 == 1, a position inside the capsule -> 0x91b0c8(this, 0, 1). */
void dlx_h_8739e8(void *self, uint32_t r1)
{
    float out[4] = {0.0f, 0.0f, 0.0f, 0.0f}, tmp[4] = {0.0f, 0.0f, 0.0f, 0.0f};
    if (STEP(self) == 0) {                            /* 0x873af0 */
        dlx_begin(self);
        setTargetMode(self, 0);
        setMotion(self, 0x207, 0.0f, 0.0f);
        if (r1 == 0) {                                /* 0x873b30 */
            h_942ca4(out, k_cap_a, k_cap_b, FIELD(uint16_t, self, EN_ACT_SERIAL), K_CAP_R);
            setDest(self, out, 0);
            setTarget(self, 6, 254, 0, 0);
        } else if (r1 == 2) {                         /* 0x873b90 */
            int ok = dlx_936894(self, 6u | (uint32_t)AREA(self) << 8, tmp);
            float d6 = dlx_dist2_xz(POS(self), tmp);
            ok &= dlx_936894(self, 7u | (uint32_t)AREA(self) << 8, tmp);
            float d7 = dlx_dist2_xz(POS(self), tmp);
            DLX_W(uint8_t, self, DW_POINT) = 6;
            if (d6 >= d7) DLX_W(uint8_t, self, DW_POINT) = 7;
            ok &= dlx_936894(self, DLX_W(uint8_t, self, DW_POINT) | (uint32_t)AREA(self) << 8, out);
            if (!ok) {                                /* port-only: no point (not the Great Desert's area 1) -> end */
                dlx_end(self);
                return;
            }
            setDest(self, out, 0);
            setTarget(self, 6, 254, 0, 0);
        }
        setStopDist(self, 0, 0, 0.0f);                /* 0x873c50 */
        stopMove(self);
        VEL(self)[2] = 7.5f;
        attackEx(self, 0, 5, 3);
        deck_log_start(self, r1, out);                /* log only */
        return;
    }
    if (STEP(self) != 1) return;
    setTarget(self, 6, 254, 0, 0);                    /* 0x873a40 */
    deck_log_hit(self, r1);                           /* log only */
    if (r1 == 0) {                                    /* 0x873c98 */
        if (inRange(self, 0, 384)) {
            deck_log_flag(self, r1);                  /* log only */
            attackFlag(self, 0);
            dlx_end(self);
        } else {
            rotateVel(self, ANGLES(self), 0);
        }
        if (SUB_B(self) == 1) return;                 /* 0x873cfc */
        if (h_20d1a0(k_cap_a, k_cap_b, K_CAP_R, POS(self))) dlxSubState(self, 0, 1, 0);   /* 0x91b0c8(this, 0, 1) */
    } else if (r1 == 1) {                             /* 0x873d8c */
        if (!inRange(self, 0, 384)) {
            rotateVel(self, ANGLES(self), 0);         /* 0x873e4c */
            return;
        }
        deck_log_flag(self, r1);                      /* log only */
        attackFlag(self, 0);
        float dx = POS(self)[0] - REF(self)[0];       /* [sp+48] */
        if (dlx_bits_gt(dlx_dist2_xz(POS(self), TGT(self)), 90000.0f) || !(0.0f <= TGT(self)[0] * dx)) dlx_end(self);
        else dlx_chain(self, 3, 6);                   /* 0x873ad4 */
    } else if (r1 == 2) {                             /* 0x873a70 */
        if (!inRange(self, 0, 384)) {
            rotateVel(self, ANGLES(self), 0);
            return;
        }
        deck_log_flag(self, r1);                      /* log only */
        attackFlag(self, 0);
        dlx_936894(self, DLX_W(uint8_t, self, DW_POINT) | (uint32_t)AREA(self) << 8, tmp);
        if (dlx_bits_gt(dlx_dist2_xz(POS(self), tmp), 62500.0f)) dlx_end(self);
        else dlx_chain(self, 3, 6);
    }
}

/* setTarget(this, kind 5, sub 8, n, slot) of a Delex (test 10, 2026-12-13). Called at the top of the core's
 * set_target hook (0xC6E14, monsters/4u/gogmazios/module/em089_act.c set_target_c); 1 = it was a Delex.
 * 4U (C): the resolver 0x93aab4 answers kind 5 sub 8 at 0x93b2a0 with 0x688854 + 0x689f7c(key = n | area << 8): the
 * species' own map point n, the same lookup as 0x936894 (dlx_936894). em062's ship script uses it for the points
 * 0..3 beside the deck (`1b 00 05 08 n`, then 6/30 swims there and 3/5 jumps out). GU resolves sub 8 from the
 * arc's map_info (0xc5724 -> 0xb3d5c; Delex ships Zamite's placeholder) and falls back to the monster's own place
 * (Gogmazios' notes, C there): the Delex would "arrive" at once, where it is. Here, as for Gogmazios' arena points:
 * the point goes into the target slot and the call becomes kind 6 sub 254 ("the slot as it is", what 4U's own
 * handlers use after 0x92d0d4). No point (another map) -> GU's call unchanged. Log: the first 40. */
int dlx_set_target_c(uint32_t *regs)
{
    static uint32_t s_n;
    void *self = (void *)regs[0];
    if (!ems049_is(self)) return 0;
    if ((regs[1] & 0xff) != 5 || (regs[2] & 0xff) != 8) return 1;
    uint32_t n = regs[3] & 0xff, slot = regs[8] & 1;
    float p[4];
    int ok = dlx_936894(self, n | (uint32_t)AREA(self) << 8, p);
    if (++s_n <= 40)
        logf("delex: %x target = its map point %u (slot %u) -> %s %d %d %d, it is at %d %d %d", (uint32_t)self, n, slot,
             ok ? "point" : "NO point on this map, GU's own answer", (int32_t)p[0], (int32_t)p[1], (int32_t)p[2],
             (int32_t)POS(self)[0], (int32_t)POS(self)[1], (int32_t)POS(self)[2]);
    if (!ok) return 1;
    float *t = TGT(self) + 4 * slot;
    t[0] = p[0]; t[1] = p[1]; t[2] = p[2];
    regs[1] = 6;
    regs[2] = 254;
    regs[3] = 0;
    return 1;
}
