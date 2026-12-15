/* dah.c: the action framework of uEm092_00 (Dah'ren Mohran), the same as Dalamadur's dala.c (notes/port.md). */
#include "game.h"
#include "util.h"
#include "em092.h"

void dah_fields_init(void *self)
{
    for (uint32_t o = SIZE_uFestaEnemy + 4; o < DAH_SIZE; o++) FIELD(uint8_t, self, o) = 0;
    FIELD(uint8_t, self, F_CTL) = 0xff;
}

/* block the AI while this action runs: GU's AI re-picks an action about every 5 s even mid-action. Keyed by the
 * action serial (this+0x73e8, bumped by every setAction), so our own end or an engine reaction lifts it. */
void dah_busy(void *self)
{
    FIELD(uint16_t, self, F_BUSY) = (uint16_t)(FIELD(uint16_t, self, EN_ACT_SERIAL) + 1);
}

/* GU slot 253 (base 0x7ff90). Only the AI think check 0x82538 (returning to 0x82554) sees the busy block: the damage
 * update 0x97ddc also calls this slot and skips all damage on 1 (Gogmazios test, 2026-10-19). */
int dah_think_blocked(void *self)
{
    if (__builtin_return_address(0) == (void *)MAIN(0x82554) &&
        FIELD(uint16_t, self, F_BUSY) == (uint16_t)(FIELD(uint16_t, self, EN_ACT_SERIAL) + 1)) return 1;
    return think_blocked_base(self);
}

void dah_begin(void *self)
{
    dah_busy(self);
    STEP(self) = 1;
}

void dah_chain(void *self, uint32_t cat, uint32_t num)
{
    setActionNext(self, cat, num);
    dah_busy(self);
}

/* 4U vcall vt+0x164 = slot 89; uEm046 keeps the base (0x911b80 = GU 0x75224, slot 247) */
void dah_end(void *self) { VCALL0(self, SLOT_ACTION_END); }

int dah_timer(void *self) { return timerDown(self, &TIMER(self), 1.0f); }

int dah_at(void *self, float frame) { return motionCheck(self, 0, 0, frame, 0.0f); }

/* 4U 0x920058: setMotionEx unless the motion already plays (GU 0x72788 the same guard, em090.h, C) */
void dah_motion_keep(void *self, uint32_t motion, uint32_t flags, float blend, float start)
{
    if (curMotion(self) != motion) setMotionEx(self, motion, flags, blend, start);
}

void dah_attack(void *self, uint32_t slot, uint32_t index, uint32_t param)
{
    attackEx(self, slot, index, param);
}

void dah_stub(void *self, const char *what, uint32_t a, uint32_t b)
{
    static uint32_t s_n;
    if (++s_n <= 120) logf("dahport: %x stub %s (%u, %u) action %u/%u", (uint32_t)self, what, a, b,
                           FIELD(uint8_t, self, EN_ACT_CAT), FIELD(uint8_t, self, EN_ACT_NUM));
}

void dah_log_action(void *self, const char *how)
{
    static uint32_t s_n;
    uint16_t a = (uint16_t)(0x8000 | FIELD(uint8_t, self, EN_ACT_CAT) << 8 | FIELD(uint8_t, self, EN_ACT_NUM));
    if (FIELD(uint16_t, self, F_LASTACT) == a) return;
    FIELD(uint16_t, self, F_LASTACT) = a;
    if (++s_n <= 400)
        logf("dahport: em092 %x action %u/%u (%s) mode %u motion %x pos %d %d %d ctl %u frame %u area %u think state "
             "%u / %u", (uint32_t)self, FIELD(uint8_t, self, EN_ACT_CAT), FIELD(uint8_t, self, EN_ACT_NUM), how,
             MODE(self), curMotion(self), (int)POS(self)[0], (int)POS(self)[1], (int)POS(self)[2],
             FIELD(uint8_t, self, EN_CONTROLLED), FIELD(uint32_t, self, F_FRAMES), FIELD(uint8_t, self, EN_AREA_B),
             FIELD(uint8_t, self, EN_TL_STATE), FIELD(uint8_t, self, EN_TL_STATE + 1));
}

/* one line whenever this machine's control of the monster changes (MP tests; GU this+0x7424 = owner index) */
void dah_ctl_log(void *self)
{
    uint8_t ctl = FIELD(uint8_t, self, EN_CONTROLLED), owner = FIELD(uint8_t, self, 0x7424);
    if (ctl == FIELD(uint8_t, self, F_CTL) && owner == FIELD(uint8_t, self, F_OWNER)) return;
    FIELD(uint8_t, self, F_CTL) = ctl;
    FIELD(uint8_t, self, F_OWNER) = owner;
    logf("dahport: ctl %x controlled %u owner %u frame %u", (uint32_t)self, ctl, owner, FIELD(uint32_t, self, F_FRAMES));
}

float dah_curve(const float *p, float t)
{
    for (;;) {
        if (p[0] < 0.0f) return p[1];
        if (t >= p[0] && p[2] >= t) return p[1] + (p[3] - p[1]) * ((t - p[0]) / (p[2] - p[0]));
        p += 2;
    }
}

float dah_curve_motion(void *self, const float *keys)
{
    return dah_curve(keys, motionFrame(self)) * FIELD(float, self, MOT_SPEED);
}
