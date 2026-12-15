/* ems049_act.c: Delex's action dispatch = 4U uEm062 slot 44 0x871b0c (GU slot 125), read by hand 2026-12-11 (C; jump
 * tables 0x871b28 (category, 13 entries), 0x871b78 (category 3, 8), 0x870eac (category 6, 42), 0x8703a8 (category 7,
 * 11); category 10 = 0x87081c, a compare tree): monsters/4u/delex/notes/plan.md "Phase 4" has the full map.
 *
 * Ported here (C, literal): the dispatcher, 3/2 and 12/0 (both inline in 0x871b0c). Every other 4U handler is not
 * ported yet: it ends at once and logs its 4U address (dlx_not_ported). Categories / numbers 4U has no case for
 * return in 4U without ending; here they end (port-only, the same rule as em092_act.c: an action that never ends
 * freezes GU's AI). Category 17 is GU's own (base 0xaf598, as every port). */
#include "game.h"
#include "util.h"
#include "ems049.h"

void dlx_fields_init(void *self)
{
    for (uint32_t o = SIZE_uFestaEnemy + 4; o < EMS049_SIZE; o++) FIELD(uint8_t, self, o) = 0;
}

/* the AI re-picks about every 5 s even mid-action: blocked while our handler runs (dah.c's rule) */
static void dlx_busy(void *self)
{
    FIELD(uint16_t, self, F_BUSY) = (uint16_t)(FIELD(uint16_t, self, EN_ACT_SERIAL) + 1);
}

int dlx_think_blocked(void *self)
{
    if (__builtin_return_address(0) == (void *)MAIN(0x82554) &&
        FIELD(uint16_t, self, F_BUSY) == (uint16_t)(FIELD(uint16_t, self, EN_ACT_SERIAL) + 1)) return 1;
    return think_blocked_base(self);
}

void dlx_begin(void *self)
{
    dlx_busy(self);
    STEP(self) = 1;
}

void dlx_end(void *self) { VCALL0(self, SLOT_ACTION_END); }

static void dlx_log_action(void *self, const char *how)
{
    /* test 10 (2026-12-13): the one cap of 200 was used up by the swim loop after 3 minutes. Now two budgets: the
     * swims (category 6) 600 lines, every other category (jumps 3, attacks 7, reactions, death) 2000, so an attack is
     * never lost behind swims. Each line also says where it is, on what floor, and where target slot 0 is. */
    static uint32_t s_swim, s_other;
    uint32_t cat = FIELD(uint8_t, self, EN_ACT_CAT);
    uint16_t a = (uint16_t)(0x8000 | cat << 8 | FIELD(uint8_t, self, EN_ACT_NUM));
    if (FIELD(uint16_t, self, F_LASTACT) == a) return;
    FIELD(uint16_t, self, F_LASTACT) = a;
    if (cat == 6 ? ++s_swim > 600 : ++s_other > 2000) return;
    const uint8_t *rec = REC(self);
    const float *p = &FIELD(float, rec, REC_POS_X), *t = &FIELD(float, rec, REC_TARGET);
    float dx = t[0] - p[0], dz = t[2] - p[2];
    logf("delex: ems049 %x action %u/%u (%s) motion %x frame %u | at %d %d %d ground %d floor %x may-attack %u | "
         "target 0 at %d %d %d, flat distance^2 / 100 = %d", (uint32_t)self, cat, FIELD(uint8_t, self, EN_ACT_NUM), how,
         curMotion(self), FIELD(uint32_t, self, F_FRAMES), (int32_t)p[0], (int32_t)p[1], (int32_t)p[2],
         (int32_t)FIELD(float, rec, 0x5b4), FIELD(uint32_t, self, 0x1068), DLX_W(uint8_t, self, 0), (int32_t)t[0],
         (int32_t)t[1], (int32_t)t[2], (int32_t)((dx * dx + dz * dz) * 0.01f));
}

void dlx_not_ported(void *self, uint32_t addr4u)
{
    static uint32_t s_n;
    if (++s_n <= 60)
        logf("delex: action %u/%u: 4U handler %x not ported -> end", FIELD(uint8_t, self, EN_ACT_CAT),
             FIELD(uint8_t, self, EN_ACT_NUM), addr4u);
    dlx_end(self);
}

/* 3/2 (0x871bb8): step 0: setTargetMode(0), setMotion(16, blend 2.0, start 0.0); step 1: motion end -> vt+0x164 */
static void dlx_3_2(void *self)
{
    if (STEP(self) == 0) {
        dlx_deck_floor_log(self, "3/2 start (landed on the deck)");   /* log only */
        dlx_begin(self);
        setTargetMode(self, 0);
        setMotion(self, 16, 2.0f, 0.0f);
    } else if (STEP(self) == 1 && isMotionEnd(self)) {
        dlx_end(self);
    }
}

/* 12/0 (0x871d68): step 0: setTargetMode(4), setMotion(17, 0.0, 0.0), vertSet(ground height 0x93e7b4); step 1:
 * frames 0..18 (motionCheck kind 3) vertAccel(17.0) and a rising speed back to 0; motion end -> 0x911ad0 (slot 250) */
static void dlx_12_0(void *self)
{
    if (STEP(self) == 0) {
        dlx_begin(self);
        setTargetMode(self, 4);
        setMotion(self, 17, 0.0f, 0.0f);
        dlxVertSet(self, dlxGroundHeight(self));
    } else if (STEP(self) == 1) {
        if (motionCheck(self, 3, 0, 0.0f, 18.0f)) {
            vertAccel(self, 17.0f);
            if (VSPEED(self) > 0.0f) dlxVertSet(self, 0.0f);
        }
        if (isMotionEnd(self)) VCALL0(self, SLOT_ACTION_END_7);
    }
}

/* category 6 (0x870e84): 4U handler per number (jump table 0x870eac, C). The numbers of 0x870f54..0x875310 run in
 * ems049_act6a.c, those of 0x87575c..0x876adc in ems049_act6b.c (2026-12-13): all 42 numbers are routed below, so
 * the table is kept as a comment only (k_cat6, numbers 0..41):
 *   0x870f54, 0x873e70, 0x874148, 0x8745a4, 0x874748, 0x8748d4, 0x8710a8, 0x871168, 0x8711dc, 0x8749bc, 0x8745a4,
 *   0x8745a4, 0x874c48, 0x8751dc, 0x874148, 0x875310, 0x874148, 0x871348, 0x8748d4, 0x874148, 0x87575c, 0x87575c,
 *   0x875310, 0x8749bc, 0x874148, 0x874148, 0x875be4, 0x874148, 0x873e70, 0x875d3c, 0x875d3c, 0x876110, 0x8751dc,
 *   0x8763ec, 0x8765b4, 0x876718, 0x876718, 0x8768a4, 0x871574, 0x8769f4, 0x8769f4, 0x876adc */
/* category 7 (0x870384, jump table 0x8703a8, C): 0x8703d4, 0x870470, 0x873630, 0x870520, 0x870588, 0x870640,
 * 0x873890, 0x8739e8, 0x8739e8, 0x870798, 0x8739e8 = numbers 0..10, all in ems049_move.c */

/* ---- shared helpers for the handler files (the same bodies as Dah'ren's dah.c, documented there) ---- */
void dlx_chain(void *self, uint32_t cat, uint32_t num)
{
    setActionNext(self, cat, num);
    dlx_busy(self);
}

/* 4U 0x920058: setMotionEx unless the motion already plays (GU 0x72788 the same guard, em090.h, C) */
void dlx_motion_keep(void *self, uint32_t motion, uint32_t flags, float blend, float start)
{
    if (curMotion(self) != motion) setMotionEx(self, motion, flags, blend, start);
}

/* a 4U call / field without a GU mapping: logged no-op with a budget */
void dlx_stub(void *self, const char *what, uint32_t a, uint32_t b)
{
    static uint32_t s_n;
    if (++s_n <= 120) logf("delex: %x stub %s (%u, %u) action %u/%u", (uint32_t)self, what, a, b,
                           FIELD(uint8_t, self, EN_ACT_CAT), FIELD(uint8_t, self, EN_ACT_NUM));
}

/* 4U 0xaac930: {key, value} pairs, a negative key ends the curve with its value */
float dlx_curve(const float *p, float t)
{
    for (;;) {
        if (p[0] < 0.0f) return p[1];
        if (t >= p[0] && p[2] >= t) return p[1] + (p[3] - p[1]) * ((t - p[0]) / (p[2] - p[0]));
        p += 2;
    }
}

/* 4U 0x922288(this, curve): the curve at the motion frame [this+656] * the motion speed [this+668] */
float dlx_curve_motion(void *self, const float *keys)
{
    return dlx_curve(keys, motionFrame(self)) * FIELD(float, self, MOT_SPEED);
}

void ems049_act_run(void *self)
{
    uint32_t cat = FIELD(uint8_t, self, EN_ACT_CAT), num = FIELD(uint8_t, self, EN_ACT_NUM);
    dlx_log_action(self, "run");
    switch (cat) {
    case 0: dlx_h_873134(self, 0); return;             /* ems049_move.c (0.4 / 0.5 / 0.6 / 0.8 up: returns, as 4U) */
    case 3:
        switch (num) {
        case 0: dlx_h_872810(self, 0); return;
        case 1: dlx_h_872810(self, 1); return;
        case 7: dlx_h_872810(self, 2); return;
        case 2: dlx_3_2(self); return;
        case 3: dlx_h_872b84(self, 0); return;
        case 4: dlx_h_872b84(self, 1); return;
        case 5: dlx_h_872df4(self, 0); return;
        case 6: dlx_h_910cf8(self); return;              /* uEnemy base 0x910cf8 (ems049_move.c, 2026-12-14) */
        }
        break;
    case 6:                                            /* 0x870e84: r1 = what its tail calls pass */
        switch (num) {                                 /* the first half: ems049_act6a.c */
        case 0: dlx_6_0(self); return;
        case 1: dlx_h_873e70(self, 0); return;
        case 28: dlx_h_873e70(self, 1); return;
        case 2: dlx_h_874148(self, 0); return;
        case 14: dlx_h_874148(self, 1); return;
        case 16: dlx_h_874148(self, 2); return;
        case 19: dlx_h_874148(self, 3); return;
        case 24: dlx_h_874148(self, 4); return;
        case 25: dlx_h_874148(self, 5); return;
        case 27: dlx_h_874148(self, 6); return;
        case 3: dlx_h_8745a4(self, 0); return;
        case 10: dlx_h_8745a4(self, 1); return;
        case 11: dlx_h_8745a4(self, 2); return;
        case 4: dlx_h_874748(self, 0); return;
        case 5: dlx_h_8748d4(self, 0); return;
        case 18: dlx_h_8748d4(self, 1); return;
        case 6: dlx_6_6(self); return;
        case 7: dlx_6_7(self); return;
        case 8: dlx_6_8(self); return;
        case 9: dlx_h_8749bc(self, 0); return;
        case 23: dlx_h_8749bc(self, 1); return;
        case 12: dlx_h_874c48(self, 0); return;
        case 13: dlx_h_8751dc(self, 0); return;
        case 32: dlx_h_8751dc(self, 1); return;
        case 15: dlx_h_875310(self, 0); return;
        case 22: dlx_h_875310(self, 1); return;
        case 17: dlx_6_17(self); return;
        case 38: dlx_6_38(self); return;
        case 20: dlx_h_87575c(self, 0); return;        /* the second half: ems049_act6b.c */
        case 21: dlx_h_87575c(self, 1); return;
        case 26: dlx_h_875be4(self, 0); return;
        case 29: dlx_h_875d3c(self, 0); return;
        case 30: dlx_h_875d3c(self, 1); return;
        case 31: dlx_h_876110(self, 0); return;
        case 33: dlx_h_8763ec(self, 0); return;
        case 34: dlx_h_8765b4(self, 0); return;
        case 35: dlx_h_876718(self, 0); return;
        case 36: dlx_h_876718(self, 1); return;
        case 37: dlx_h_8768a4(self, 0); return;
        case 39: dlx_h_8769f4(self, 0); return;
        case 40: dlx_h_8769f4(self, 1); return;
        case 41: dlx_h_876adc(self, 0); return;
        }
        break;                                         /* 42 and up: 4U's table ends at 41 (it returns); ended below */
    case 7:                                            /* 0x870384 (ems049_move.c); k_cat7 = the 4U addresses */
        switch (num) {
        case 0: dlx_7_0(self); return;
        case 1: dlx_7_1(self); return;
        case 2: dlx_h_873630(self, 0); return;
        case 3: dlx_7_3(self); return;
        case 4: dlx_7_4(self); return;
        case 5: dlx_7_5(self); return;
        case 6: dlx_h_873890(self, 0); return;
        case 7: dlx_h_8739e8(self, 0); return;
        case 8: dlx_h_8739e8(self, 1); return;
        case 9: dlx_7_9(self); return;
        case 10: dlx_h_8739e8(self, 2); return;
        }
        break;
    case 10: dlx_cat10(self); return;                  /* 0x87081c: reaction tables (ems049_react.c) */
    case 11: dlx_cat11(self); return;                  /* 0x871c94: death tables (ems049_react.c) */
    case 12:
        if (num == 0) { dlx_12_0(self); return; }
        break;
    case 17: action_base17(self); return;
    }
    dlx_log_action(self, "no 4U handler -> end");
    dlx_end(self);
}
