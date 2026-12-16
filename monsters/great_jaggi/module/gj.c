/* gj.c: the action framework of uEm093_00 (Great Jaggi), the same as Dah'ren Mohran's dah.c (notes/port.md). */
#include "game.h"
#include "util.h"
#include "em093.h"

void gj_fields_init(void *self)
{
    for (uint32_t o = SIZE_uFestaEnemy + 4; o < GJ_SIZE; o++) FIELD(uint8_t, self, o) = 0;
    FIELD(uint8_t, self, GJ_F_CTL) = 0xff;
}

/* block the AI while this action runs: GU's AI re-picks an action about every 5 s even mid-action. Keyed by the
 * action serial (this+0x73e8, bumped by every setAction), so our own end or an engine reaction lifts it. */
void gj_busy(void *self)
{
    FIELD(uint16_t, self, GJ_F_BUSY) = (uint16_t)(FIELD(uint16_t, self, EN_ACT_SERIAL) + 1);
}

/* GU slot 253 (base 0x7ff90): only the AI think check 0x82538 (returning to 0x82554) sees the busy block (dah.c) */
int gj_think_blocked(void *self)
{
    if (__builtin_return_address(0) == (void *)MAIN(0x82554) &&
        FIELD(uint16_t, self, GJ_F_BUSY) == (uint16_t)(FIELD(uint16_t, self, EN_ACT_SERIAL) + 1)) return 1;
    return think_blocked_base(self);
}

void gj_begin(void *self)
{
    gj_busy(self);
    STEP(self) = 1;
}

void gj_chain(void *self, uint32_t cat, uint32_t num)
{
    setActionNext(self, cat, num);
    gj_busy(self);
}

/* 4U vcall vt+0x164 = slot 89; uEm015 keeps the base (0x911b80 = GU 0x75224, slot 247), C: his vtable */
void gj_end(void *self) { VCALL0(self, SLOT_ACTION_END); }

int gj_timer(void *self) { return timerDown(self, &TIMER(self), 1.0f); }

void gj_stub(void *self, const char *what, uint32_t a, uint32_t b)
{
    static uint32_t s_n;
    if (++s_n <= 120) logf("gjport: %x stub %s (%u, %u) action %u/%u", (uint32_t)self, what, a, b,
                           FIELD(uint8_t, self, EN_ACT_CAT), FIELD(uint8_t, self, EN_ACT_NUM));
}

void gj_log_action(void *self, const char *how)
{
    static uint32_t s_n;
    uint16_t a = (uint16_t)(0x8000 | FIELD(uint8_t, self, EN_ACT_CAT) << 8 | FIELD(uint8_t, self, EN_ACT_NUM));
    if (FIELD(uint16_t, self, GJ_F_LASTACT) == a) return;
    FIELD(uint16_t, self, GJ_F_LASTACT) = a;
    if (++s_n <= 600)
        logf("gjport: em093 %x action %u/%u (%s) mode %u motion %x pos %d %d %d ctl %u frame %u area %u",
             (uint32_t)self, FIELD(uint8_t, self, EN_ACT_CAT), FIELD(uint8_t, self, EN_ACT_NUM), how, MODE(self),
             curMotion(self), (int)POS(self)[0], (int)POS(self)[1], (int)POS(self)[2],
             FIELD(uint8_t, self, EN_CONTROLLED), FIELD(uint32_t, self, GJ_F_FRAMES), FIELD(uint8_t, self, 0x1054));
}

/* one line whenever this machine's control of the monster changes (MP tests; GU this+0x7424 = owner index) */
void gj_ctl_log(void *self)
{
    uint8_t ctl = FIELD(uint8_t, self, EN_CONTROLLED), owner = FIELD(uint8_t, self, 0x7424);
    if (ctl == FIELD(uint8_t, self, GJ_F_CTL) && owner == FIELD(uint8_t, self, GJ_F_OWNER)) return;
    FIELD(uint8_t, self, GJ_F_CTL) = ctl;
    FIELD(uint8_t, self, GJ_F_OWNER) = owner;
    logf("gjport: ctl %x controlled %u owner %u frame %u", (uint32_t)self, ctl, owner,
         FIELD(uint32_t, self, GJ_F_FRAMES));
}

/* 4U sin / cos tables 0x568bf0 / 0x568bb8 on a u16 angle = libm sinf / cosf of angle * 2pi / 65536 (em092_act7a.c) */
float gj_sin(uint32_t a) { return sinf_gu((float)(a & 0xffff) * 9.58738e-05f); }
float gj_cos(uint32_t a) { return cosf_gu((float)(a & 0xffff) * 9.58738e-05f); }

/* 4U 0x568c8c(y, x) -> u16 angle = atan2f(y, x) * 65536 / 2pi + 0.5 (stygian em057_01.h) */
uint32_t gj_atan(float y, float x) { return (uint32_t)(int32_t)(atan2f_gu(y, x) * 10430.378f + 0.5f) & 0xffff; }

/* the 4U pattern (0x716f20.., 0x717698.., 0x717498..): v = (x, y, z) * 0x911cb4, its xz turned by the yaw with the
 * table sin / cos (x' = c x + s z, z' = c z - s x), added to the position */
void gj_move_rel(void *self, float x, float y, float z)
{
    float f = speedFactor(self);
    x *= f; y *= f; z *= f;
    uint32_t yaw = YAW(self) & 0xffff;
    float s = gj_sin(yaw), c = gj_cos(yaw);
    POS(self)[0] += c * x + s * z;
    POS(self)[1] += y;
    POS(self)[2] += c * z - s * x;
}

/* 4U 0xaad5b0(v, a) (C, Dalamadur dala_shell001.c rot_y): x' = c x + s z, z' = c z - s x */
void gj_rot_y(float *v, uint32_t a)
{
    float s = gj_sin(a), c = gj_cos(a), x = v[0], z = v[2];
    v[0] = c * x + s * z;
    v[2] = c * z - s * x;
}

void gj_flags_ab(void *self)
{
    sleepFlagA(self);
    sleepFlagB(self);
}
