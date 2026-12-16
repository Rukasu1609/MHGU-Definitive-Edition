/* em093_act.c: Great Jaggi's slot 125 (= 4U uEm015 slot 44 0x71b534, the action dispatch by W+0x1ca / W+0x1cb).
 * 4U's switch (C, jump table 0x71b550): cat 0 0x717c28, 1 0x71a750, 2 0x71a354, 3 0x718b08, 7 0x71aedc, 10 0x71b07c,
 * 11 0x71b5d0, 12 0x71b69c, 13 0x71b764; 4, 5, 6, 8, 9 and 14 and up return.
 * Port-only (as Dah'ren em092_act.c): a pair 4U leaves without a handler ends at once (logged): in GU an action that
 * never ends freezes the AI. Category 17 is GU's own (base 0xaf598, as every port).
 * Files: cat 0 / 2 / 3 em093_move.c, 1 / 12 / 13 em093_cat1.c, 7 em093_atk.c, 10 / 11 em093_react.c. */
#include "game.h"
#include "util.h"
#include "em093.h"

static void no_handler(void *self)
{
    gj_stub(self, "no 4U handler -> end", FIELD(uint8_t, self, EN_ACT_CAT), FIELD(uint8_t, self, EN_ACT_NUM));
    gj_end(self);
}

/* the numbers gj_cat0 / gj_cat2 / gj_cat3 handle (their switches in em093_move.c; the rest 4U returns) */
static int cat2_has(uint32_t num)
{
    return num <= 26 || (num >= 29 && num <= 31) || (num >= 40 && num <= 49);
}

void em093_act_run(void *self)
{
    FIELD(uint32_t, self, GJ_F_FRAMES)++;
    gj_ctl_log(self);
    uint32_t cat = FIELD(uint8_t, self, EN_ACT_CAT), num = FIELD(uint8_t, self, EN_ACT_NUM);
    switch (cat) {
    case 0:
        gj_log_action(self, "0x717c28");
        if (num <= 2) gj_cat0(self, num); else no_handler(self);
        return;
    case 1: gj_log_action(self, "0x71a750"); gj_cat1(self, num); return;
    case 2:
        gj_log_action(self, "0x71a354");
        if (cat2_has(num)) gj_cat2(self, num); else no_handler(self);
        return;
    case 3:
        gj_log_action(self, "0x718b08");
        if (num <= 7) gj_cat3(self, num); else no_handler(self);
        return;
    case 7:
        gj_log_action(self, "0x71aedc");
        if (!gj_cat7(self, num)) no_handler(self);
        return;
    case 10: gj_log_action(self, "0x71b07c"); gj_cat10(self, num); return;
    case 11: gj_log_action(self, "0x71b5d0"); gj_cat11(self, num); return;
    case 12: gj_log_action(self, "0x71b69c"); gj_cat12(self, num); return;
    case 13: gj_log_action(self, "0x71b764"); gj_cat13(self, num); return;
    case 17: action_base17(self); return;
    }
    no_handler(self);
}
