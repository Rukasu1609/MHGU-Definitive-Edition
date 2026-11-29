/* wystone.c: 4U's Wystones (AntiVirus stones) for GU hunters (notes/apex-wystones.md "Wystones in the module"). C =
 * read in code / data, S = strong, G = guess.
 *
 * 4U (C unless marked): the hunter work pw = [player + 0xa29c] keeps two slots: types u16 +0x2c0 / +0x2c2, levels
 * +0x2c4 / +0x2c6 (one level for both, from the save), active timers f32 +0x2c8 / +0x2cc, recharge timers +0x2d0 /
 * +0x2d4; the player update 0xb17260 sets pw+0x1f8 bit 0x100000 / 0x200000 while a slot's active timer is > 0
 * (0xb22d28) and runs the timers (0xb18490: active 0 -> recharge by type, recharge 0 -> SE 431). Use: the Whetstone's
 * motion 525 (0xb5acc4, the Whetstone action 0xb580dc plays the same motion) jumping from frame 96 to 238, at frame
 * 260 0xb3cacc: the used item -> type, the slot holding it, active timer = the type's duration. A stone is usable
 * when both its timers are 0 (0xb3e0d8). Durations / recharges in frames (0xb3cbf4 / 0xb184e8 jump tables): below.
 *
 * GU sites (the module's own):
 *  - wystone_tick 0x2a49e8 (in 0x2a49c0, the hunter status update with GU's virus tick, r4 = the player, before its
 *    0x27bcd0 test): the local hunter's slots from the selection at its first update after the quest start, then the
 *    timers with GU's timerDown (the player's own time step, 4U 0xb0709c's pair). Remote hunters get no slots (LDN:
 *    not synced).
 *  - wystone_brace 0x1793f8 (the hunter damage-taken calc 0x178b00 = 4U 0xbe8dfc, W, at its float -> int of the
 *    damage, where both its attack-kind paths meet; r4 = the attack kind, r9 = the hunter, sp+0x44 = its r0, the
 *    attacker S): 4U 0xbe9550 x0.75 (0xbe96dc) when the attacker is frenzied or Apex and the kind is not 29.
 *  - Drive / Proto Drive: frenzy.c's Apex bounce hooks ask wystone_active.
 * The selection: 3 bytes of the reserved block of sUserInfo, the loaded character (+0x3694: slot types; +0x3696:
 * the level, 4U's one level for both), saved with the character (the mod's save file takes them as a region
 * record, notes/mod-save-format.md). Not ported yet: the selection screen, the item-bar entries and the use action
 * (no way to use a stone without TEST_WYSTONE), Force / Element / Drive damage, the overcome bonus, the HUD,
 * SE 431, LDN. */
#include <stdint.h>
#include "util.h"
#include "game.h"
#include "frenzy.h"
#include "wystone.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR };
#define STACK(regs) ((uint8_t *)&(regs)[8])   /* the hooked function's sp: the trampoline pushed 8 words */

#define USERINFO   0x1897f78u   /* sUserInfo: the loaded character (save.c, items.c) */
#define SEL_OFF    0x3694u      /* the reserved block's free part +0x3694..+0x36fb (notes/save-store.md) */
#define BRACE_RATE 0.75f        /* 4U 0xbe96dc */
#define KIND_NO_BRACE 29        /* 4U 0xbe9480: this attack kind skips the multiplier */

/* frames, by type: active (0xb3cc50..0xb3cc60), recharge (0xb185b8..0xb185d0) */
static const struct { float active, recharge; } s_stone[6] = {
    { 0, 0 }, { 6600, 5400 }, { 4800, 5400 }, { 4200, 6600 }, { 3900, 7800 }, { 4800, 3600 },
};

struct hunter { void *pl; uint8_t type[2], level; float active[2], recharge[2]; };
#define HUNTERS 4
static struct hunter s_h[HUNTERS];

static struct hunter *find(void *pl)
{
    for (int i = 0; pl && i < HUNTERS; i++) if (s_h[i].pl == pl) return &s_h[i];
    return 0;
}

static void *local_hunter(void)
{
    uint8_t *root = *(uint8_t **)PLAYER_ROOT;
    return root ? *(void **)(root + 0x58) : 0;
}

void wystone_quest_start(void)
{
    for (int i = 0; i < HUNTERS; i++) s_h[i] = (struct hunter){ 0 };
}

/* the character's selection; anything else than types 1..4 and level 1 / 2 is no stone (Proto Drive, type 5, is
 * given no item-bar slot at 4U's quest start 0xb3bcd0, so nothing shows it can be chosen: G) */
static void load(struct hunter *h)
{
#ifdef TEST_WYSTONE
    static const uint8_t test[3] = { WYSTONE_BRACE, WYSTONE_DRIVE, 2 };
    const uint8_t *sel = test;
#else
    const uint8_t *save = *(const uint8_t **)MAIN(USERINFO), *sel = save ? save + SEL_OFF : 0;
    if (!sel) return;
#endif
    if (sel[2] != 1 && sel[2] != 2) return;
    h->level = sel[2];
    for (int k = 0; k < 2; k++)
        if (sel[k] >= WYSTONE_BRACE && sel[k] <= WYSTONE_DRIVE && (k == 0 || sel[1] != h->type[0])) h->type[k] = sel[k];
    logf("wystone: hunter %x: stones %u / %u, level %u", (uint32_t)(uintptr_t)h->pl, h->type[0], h->type[1], h->level);
}

int wystone_tick_c(uint32_t *regs)
{
    void *pl = (void *)regs[R4];
    struct hunter *h = find(pl);
    if (!h) {
        if (!pl || pl != local_hunter() || !(h = find(0))) return 0;
        h->pl = pl;
        load(h);
    }
    for (int k = 0; k < 2; k++) {
        uint8_t t = h->type[k];
        if (!t) continue;
        if (h->active[k] > 0) {
            if (timerDown(pl, &h->active[k], 1.0f)) {
                h->recharge[k] = s_stone[t].recharge;
                logf("wystone: stone %u (slot %u) ends, recharge %u f", t, k, (uint32_t)s_stone[t].recharge);
            }
        } else if (h->recharge[k] > 0 && timerDown(pl, &h->recharge[k], 1.0f)) {
            logf("wystone: stone %u (slot %u) ready", t, k);
        }
#ifdef TEST_WYSTONE
        if (h->active[k] <= 0 && h->recharge[k] <= 0) {     /* test: used as soon as it is ready */
            h->active[k] = s_stone[t].active;
            logf("wystone: test: stone %u (slot %u) used, active %u f", t, k, (uint32_t)s_stone[t].active);
        }
#endif
    }
    return 0;
}

int wystone_active(void *hunter, uint32_t type)
{
    struct hunter *h = find(hunter);
    for (int k = 0; h && k < 2; k++) if (h->type[k] == type && h->active[k] > 0) return 1;
    return 0;
}

HI_ENTRY(wystone_brace)
{
    float *fp = (float *)(void *)(regs - 16);           /* the trampoline's d0..d7: s0 = the damage */
    void *attacker = *(void **)(STACK(regs) + 0x44);
    if (regs[R4] == KIND_NO_BRACE || !wystone_active((void *)hi[3], WYSTONE_BRACE) || !frenzy_active(attacker))
        return 0;
#ifdef TEST_FRENZY
    logf("wystone: Brace: damage taken %d -> %d", (int32_t)fp[0], (int32_t)(fp[0] * BRACE_RATE));
#endif
    fp[0] *= BRACE_RATE;
    return 0;
}
