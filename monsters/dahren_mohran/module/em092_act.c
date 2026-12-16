/* em092_act.c: GU slot 125 = 4U uEm046 slot 44 0x833164 (C, jump tables 0x833178 / 0x8331d8 read 2026-12-10):
 *   cat 0 -> 0x82a224, 1 -> 0x831e4c, 2 -> 0x83144c, 3 -> 0x829884(this, num) for num 0..4, 6 -> 0x832358,
 *   7 -> 0x82ec18, 10 -> 0x8320ec, 11 -> num 0: 0x82a0e4, else 0x9197c0(this, 0xfe99a4, 0),
 *   13 -> 3: 0x829e9c, 4: 0x82a0e4, 6: step 0 -> step 1 + setTargetMode(0), step 1 -> setActionNext(13, 3),
 *         7: 0x82bd90(this, 1, 1); categories 4, 5, 8, 9, 12, 14.. and other numbers: nothing (4U returns).
 * Port-only: a pair 4U leaves without a handler ends at once (logged): in GU an action that never ends freezes the
 * AI (notes/port.md). Category 17 is GU's own (base 0xaf598, as every port). */
#include "game.h"
#include "util.h"
#include "em092.h"

static void no_handler(void *self)
{
    dah_log_action(self, "no 4U handler -> end");
    dah_end(self);
}

void em092_act_run(void *self)
{
    uint32_t cat = FIELD(uint8_t, self, EN_ACT_CAT), num = FIELD(uint8_t, self, EN_ACT_NUM);
    dah_log_action(self, "run");
    switch (cat) {
    case 0: dah_cat0(self, num); return;
    case 1: dah_cat1(self, num); return;
    case 2: dah_cat2(self, num); return;
    case 3:
        if (num <= 4) dah_h_829884(self, num, 0);
        else no_handler(self);
        return;
    case 6: dah_cat6(self, num); return;
    case 7: dah_cat7(self, num); return;
    case 10: dah_cat10(self, num); return;
    case 11:
        if (num == 0) dah_h_82a0e4(self, 0, 0);
        else dah_cat11(self, num);
        return;
    case 13:
        switch (num) {
        case 3: dah_h_829e9c(self, 0, 0); return;
        case 4: dah_h_82a0e4(self, 0, 0); return;
        case 6:
            if (STEP(self) == 0) { dah_begin(self); setTargetMode(self, 0); }
            else if (STEP(self) == 1) dah_chain(self, 13, 3);
            return;
        case 7: dah_h_82bd90(self, 1, 1); return;
        }
        no_handler(self);
        return;
    case 17: action_base17(self); return;
    }
    no_handler(self);
}
