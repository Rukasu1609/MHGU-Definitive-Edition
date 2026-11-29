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
 * GU sites (the module's own; C as read unless marked):
 *  - wystone_tick 0x2a49e8 (in 0x2a49c0, the hunter status update with GU's virus tick, r4 = the player, before its
 *    0x27bcd0 test): the local hunter's slots from the selection (wystone_sel, a level per slot: the maintainer's
 *    decision, 4U shared one) at its first update after the quest start, then the timers with GU's timerDown (the
 *    player's own time step, 4U 0xb0709c's pair); the end of a use (the action no longer 90) gives player+0x2520 back.
 *  - the use (wystone_use, called by the item bar): GU's Whetstone action is common action 90 (the player action
 *    switch 0x2cbfcc on player+0x250a, case 0x2cce08 -> 0x2d6634; C), started as GU starts common actions:
 *    0x2b6e94(player, 0, 90, 0, 0) (vt+0x68c; S: GU's own calls pass 0 for common actions, 1 for weapon ones).
 *    The mark is player+0x2520, the item in use, which GU's action variable message carries to the other machines
 *    (nFestaNetwork::netPlActionVariableProcedure 0x2092a8 stores the message's item there, S): WY_ITEM | slot, type,
 *    level (no GU item ID has 0xfe in its high byte), so every machine's copy of the action runs 4U's shortened swipe
 *    and knows the stone. In 0x2d6634 (4U 0xb580dc, W; 4U's stone action 0xb5acc4 plays the same motion):
 *    - wystone_whet_jump 0x2d6700 (step 1's head): -> 0x2d674c, the frame-96 -> 238 jump GU takes with Speed
 *      Sharpening (4U 0xb5acfc takes it always);
 *    - wystone_whet_use 0x2d67a8 (frame 260, past the 0x3a5ed0(mgr, 5, 1) test = 4U 0x6b4014(mgr, 5)): the stone
 *      activates (4U 0xb3cacc), no item use / sharpness / Protective Polish -> 0x2d68b8;
 *    - wystone_whet_se 0x2d68cc (frame 274): no weapon-class sound (4U has no frame 274) -> 0x2d69b4.
 *  - sounds (se4u.c; 4U's quest bank group 33): while a stone is active, 4U's player update re-requests SE 425
 *    anti_virus_effect_loop every 60 f at the player (0xb362ac: pw+0x1f8 & 0x300000, timer pw+0x2d8 run every frame,
 *    at <= 0 0xb37294 = the aura effect + 0x2fce0c(425) and the timer = 60; C): no looped request, nothing to stop.
 *    SE 426 anti_virus_item_effect (activation) and 424 anti_virus_togi (swipe) have no request in 4U's code (the
 *    stone action 0xb5acc4 tests frames 96 / 260 only, 0xb3cacc requests none; G: motion / effect data, not found):
 *    426 plays at the activation (frame 260), 424 replaces GU's frame-274 weapon sound (G: by their names). The
 *    player's area for the gate: unit +0x1054 as for monsters and shells (S).
 *  - damage dealt (4U 0xbe9c64's factors, which GU dropped): the hunter melee handler 0x176ad0 at 0x1774f8 (raw s16 +
 *    element s20, after the raw product attack+56 x .. and GU's skill / weapon factors; kind 29's fixed damage skips
 *    it) and the shot handler 0x173a24 at 0x173f9c (raw s18 + element s20); r6 = the attack record, r9 = the monster,
 *    the hunter = attack +0xc (+0x70 for a shell record, both handlers' own rule). Callee-saved VFP registers: the
 *    naked wystone_dmg_m_c / _s_c multiply them after wystone_factors. vs a frenzied / Apex monster (frenzy_active):
 *    Force raw x1.2 (4U's s25, all three hit branches); Element element x1.2 (0xbeb1f0); an Apex hit without Element:
 *    element 0 (0xbeb220) and no status build-up (wystone_status); Drive / Proto raw x1.16 vs a frenzied (not Apex)
 *    monster (0xbea348: 0x93731c's gate; 4U's attack +0x44 bit 0 condition has no GU field found: G, every hit), the
 *    other branch's +0.05 (0xbeab14) not ported (its factor's meaning: G).
 *  - wystone_status 0x9d8c0 (0x9d8b4 = uFestaEnemy vt+0x40c, the status build-up add that both handlers call per
 *    attack+0x40 status bit after the damage; C): skipped for the monster of the last hunter hit while that hit was
 *    Apex without Element (4U skips its status blocks 0xbeb52c / 0xbeba2c / 0xbec6d8); a hit from another source ends
 *    it (frenzy.c's site marks, S: the other handlers add statuses after their 0x9d6f8 call, as 0x176ad0).
 *  - wystone_brace 0x1793f8 (the hunter damage-taken calc 0x178b00 = 4U 0xbe8dfc, W, at its float -> int of the
 *    damage, where both its attack-kind paths meet; r4 = the attack kind, r9 = the hunter, sp+0x44 = its r0, the
 *    attacker S): 4U 0xbe9550 x0.75 (0xbe96dc) when the attacker is frenzied or Apex and the kind is not 29.
 *  - Drive / Proto Drive: frenzy.c's Apex bounce hooks ask wystone_active; the overcome term: frenzy_hit asks
 *    wystone_hit_take / wystone_overcome_bonus.
 * LDN (S): each machine computes the hits of its own hunter (the handlers run on the attacker's machine) and the
 * damage its own hunter takes, so those effects need only the local hunter's slots; a remote hunter's stone becomes
 * known on a machine when its copy of the action reaches frame 260 with the mark (the overcome bonus of its hits on a
 * machine that counts them). The recharge end plays 4U's SE 431 (se4u.c). Not ported: the HUD, the aura effect of
 * 0xb37294.
 *
 * The item bar (4U 0xb3bc00: types 1..4 become fixed bar entries {item, 99}, pouch copies removed; the bar refuses a
 * stone while a timer > 0, 0xb3e0d8). GU (C): the bar's selection is the local player's u16 +0x3298, an index into
 * the pouch manager's 50 slots {u16 item, s16 count} at mgr+26 (mgr = [0x183a828]): 0..23 the pouch, 32..49 more
 * stacks, 24..31 only while 0x27c7ec(player, 1); the slot getter 0x19b670(mgr, index, mode) returns 0 past 49. The
 * bar steps with 0x19bfcc(mgr, index, back) (forward order 0..23, 32..39, 40..49, 24..31 (gated), wrapping to 0; its
 * back table 0x1625bb0: 0 -> 31, 24 -> 49, 32 -> 23, 40 -> 39), skipping slots with count < 1 or an item 0x194250
 * refuses; callers: the player's left / right 0x2f7f38 (0x2880fc), cUIOCPanelItemSelector vt39 0x650d20 (its
 * neighbour chain), cUIOFormItemWindow 0x562f60, the pouch add 0x19b7fc / removal 0x19d354 (which leave an index
 * past 49 alone, 0x19ba2c). Drawing: icon cell = item record +0x18, colour +0x19 (0x54e96c, from vt38 each frame),
 * name 0x550744 (record +0x08 x 2 -> itemData text, cached per panel), count 0x55080c (none for the Whetstone's
 * record). Use: the player's request handler 0x2e9d54 (local players only, 0x27bcd0), command 238 / 255: the selected
 * slot 0x287fec(player, +0x3298, 2) (0x2eb414) or by item 0x28802c (0x2eb9cc), both meeting at 0x2eb9e0; the item
 * goes to vt+0x5b8 = 0x2f80f8 (items 56 / 252 / 362: kind 1, action 90), then +0x2520 = the item and the action.
 * Ours: virtual indices 50 / 51 (BAR_IDX + slot), never pouch slots (not stolen, not consumed, not saved):
 *  - wyb_slot 0x19b670 / wyb_find 0x19b6e4: a static slot {mark, 1} (the mark = the use mark below, so the item
 *    record, the name and the use know the stone); {0, 0} for a slot without a stone;
 *  - wyb_next 0x19bfcc: GU's order, then the stones at its end (where GU's step wraps), then GU's first again;
 *  - wyb_rec 0x192530 (the item record getter behind 0x194228): a mark -> a copy of the Whetstone's record (icon 42,
 *    count shown as the Whetstone's) in 4U's colour of the stone (4U item table: 7 / 6 / 1 / 5), grey (10) while the
 *    local slot is active or recharging;
 *  - wyb_icon 0x54ea34 (0x54e96c before it sets the icon sprite's rect): a stone's sprite draws our item atlas
 *    (icons.c icons_item_own, tools/ui_icons.py ITEM_ATLASES) at 4U's icon of its type, any other item's its own
 *    texture again; no atlas: the Whetstone's icon stays;
 *  - wyb_name 0x550744: 4U's item name of the stone (wystone_ui.c);
 *  - wyb_use 0x2eb9e0: our slot -> wystone_use; started: the handler returns at 0x2ecee0 (its "done" exit, r6 = 1),
 *    else the slot reads as none (GU's "nothing to use" path, the next command).
 * The bar is the local player's (0x276278, 0x27bcd0); other machines see the action 90 with the mark (above). */
#include <stdint.h>
#include "util.h"
#include "game.h"
#include "frenzy.h"
#include "wystone.h"
#include "se4u.h"
#include "wystone_ui.h"
#include "icons.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR };
#define STACK(regs) ((uint8_t *)&(regs)[8])   /* the hooked function's sp: the trampoline pushed 8 words */

#define BRACE_RATE 0.75f        /* 4U 0xbe96dc */
#define KIND_NO_BRACE 29        /* 4U 0xbe9480: this attack kind skips the multiplier */
#define FORCE_RATE 1.2f         /* 4U s25 / s27 (0xbea590) */
#define ELEMENT_RATE 1.2f       /* 4U 0xbeb1f8 */
#define DRIVE_RATE 1.16f        /* 4U 0xbea5ec */
#define PL_ACTION 0x250a        /* u16: the common action number (0x2cbfcc) */
#define PL_ITEM   0x2520        /* u16: the item in use (the Whetstone action's, 0x2d67b8) */
#define ACT_WHETSTONE 90
#define WY_ITEM 0xfe00u         /* the mark: | slot << 4 | type << 1 | level - 1 */
#define IS_MARK(v) (((v) & 0xffe0u) == WY_ITEM)
#define AURA_FRAMES 60.0f       /* 4U 0xb35fe0 */

typedef void (*plAction_t)(void *pl, uint32_t kind, uint32_t action, uint32_t a3, uint32_t a4);
#define plAction FN(plAction_t, 0x2b6e94)

/* frames, by type: active (0xb3cc50..0xb3cc60), recharge (0xb185b8..0xb185d0) */
static const struct { float active, recharge; } s_stone[6] = {
    { 0, 0 }, { 6600, 5400 }, { 4800, 5400 }, { 4200, 6600 }, { 3900, 7800 }, { 4800, 3600 },
};
static const float s_bonus[3] = { 0, 0.16f, 0.28f };   /* 4U 0xb46708 by level (Proto 0.36: never chosen) */

struct hunter {
    void *pl;
    uint8_t type[2], level[2];
    float active[2], recharge[2];
    float aura;                 /* 4U pw+0x2d8: frames to the next SE 425 */
    int8_t using;               /* the slot a local use marked player+0x2520 for, -1 = none */
    uint16_t item;              /* player+0x2520 before it */
};
#define HUNTERS 4
static struct hunter s_h[HUNTERS];

/* the last hunter hit the damage hooks saw (frenzy_hit's term) and the monster whose statuses it blocks */
static struct { void *monster, *hunter; int32_t mv; uint32_t kind; } s_hit;
static void *s_nostatus;

static struct hunter *find(void *pl)
{
    for (int i = 0; pl && i < HUNTERS; i++) if (s_h[i].pl == pl) return &s_h[i];
    return 0;
}

/* a free entry (find(0) finds none: its loop stops at a null pointer) */
static struct hunter *add(void *pl)
{
    for (int i = 0; i < HUNTERS; i++)
        if (!s_h[i].pl) {
            s_h[i] = (struct hunter){ .pl = pl, .using = -1 };
            return &s_h[i];
        }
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
    s_hit.monster = s_nostatus = 0;
}

/* the character's selection: types 1..4, levels 1 / 2, two different types (Proto Drive, type 5, is given no item-bar
 * slot at 4U's quest start 0xb3bcd0 and no Wyceum writer of it was found: not choosable, C) */
static void load(struct hunter *h)
{
    for (int k = 0; k < 2; k++) {
        int t = 0, l = 0;
#ifdef TEST_WYSTONE
        t = k ? WYSTONE_ELEMENT : WYSTONE_FORCE, l = k + 1;     /* test: Force Lv1, Element Lv2 */
#else
        if (!wystone_sel || !wystone_sel(k, &t, &l)) continue;
#endif
        if (t < WYSTONE_BRACE || t > WYSTONE_DRIVE || (l != 1 && l != 2) || (k && t == h->type[0])) continue;
        h->type[k] = (uint8_t)t;
        h->level[k] = (uint8_t)l;
    }
    logf("wystone: hunter %x: stones %u Lv%u / %u Lv%u", (uint32_t)(uintptr_t)h->pl, h->type[0], h->level[0],
         h->type[1], h->level[1]);
}

int wystone_tick_c(uint32_t *regs)
{
    void *pl = (void *)regs[R4];
    struct hunter *h = find(pl);
    if (!h) {
        if (!pl || pl != local_hunter() || !(h = add(pl))) return 0;
        load(h);
    }
    if (h->using >= 0 && FIELD(uint16_t, pl, PL_ACTION) != ACT_WHETSTONE) {    /* the use ended or was cut */
        if (IS_MARK(FIELD(uint16_t, pl, PL_ITEM))) FIELD(uint16_t, pl, PL_ITEM) = h->item;
        h->using = -1;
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
            if (pl == local_hunter()) se4u_play(0, 431);   /* 4U 0xb18560: 2D, the local hunter's own stones only */
        }
    }
    if (h->aura > 0) timerDown(pl, &h->aura, 1.0f);
    if (h->aura <= 0 && (h->active[0] > 0 || h->active[1] > 0)) {
        se4u_play(pl, 425);                            /* 4U 0xb37294 */
        h->aura = AURA_FRAMES;
    }
    return 0;
}

int wystone_active(void *hunter, uint32_t type)
{
    struct hunter *h = find(hunter);
    for (int k = 0; h && k < 2; k++) if (h->type[k] == type && h->active[k] > 0) return 1;
    return 0;
}

int wystone_slot(void *hunter, int slot, int *level, int *state)
{
    struct hunter *h = find(hunter);
    if (!h || slot < 0 || slot > 1 || !h->type[slot]) return 0;
    *level = h->level[slot];
    *state = h->active[slot] > 0 ? 1 : h->recharge[slot] > 0 ? 2 : 0;
    return h->type[slot];
}

int wystone_use(void *hunter, int slot)
{
    struct hunter *h = find(hunter);
    if (!h || slot < 0 || slot > 1 || !h->type[slot] || h->active[slot] > 0 || h->recharge[slot] > 0 || h->using >= 0)
        return 0;
    h->item = FIELD(uint16_t, hunter, PL_ITEM);
    FIELD(uint16_t, hunter, PL_ITEM) = (uint16_t)(WY_ITEM | slot << 4 | h->type[slot] << 1 | (h->level[slot] - 1));
    h->using = (int8_t)slot;
    plAction(hunter, 0, ACT_WHETSTONE, 0, 0);
    logf("wystone: stone %u (slot %u) use starts", h->type[slot], slot);
    return 1;
}

float wystone_overcome_bonus(void *hunter)
{
    struct hunter *h = find(hunter);
    float b = 0;
    for (int k = 0; h && k < 2; k++) if (h->active[k] > 0 && s_bonus[h->level[k]] > b) b = s_bonus[h->level[k]];
    return b;
}

int wystone_hit_take(void *monster, void **hunter, int32_t *mv, uint32_t *kind)
{
    if (!monster || s_hit.monster != monster) return 0;
    *hunter = s_hit.hunter, *mv = s_hit.mv, *kind = s_hit.kind;
    s_hit.monster = 0;
    return 1;
}

void wystone_hit_other(void)
{
    s_nostatus = 0;
}

/* the use action's three marks (header): the mark sits in player+0x2520 on every machine */
static int marked(void *pl)
{
    return IS_MARK(FIELD(uint16_t, pl, PL_ITEM));
}

int wystone_whet_jump_c(uint32_t *regs)
{
    return marked((void *)regs[R4]);                    /* MID_EXIT 0x2d674c: the frame-96 -> 238 jump */
}

int wystone_whet_use_c(uint32_t *regs)
{
    void *pl = (void *)regs[R4];
    uint32_t m = FIELD(uint16_t, pl, PL_ITEM), k = m >> 4 & 1, t = m >> 1 & 7, l = (m & 1) + 1;
    struct hunter *h;
    if (!IS_MARK(m)) return 0;
    if (!(h = find(pl))) h = add(pl);
    if (h && pl != local_hunter()) h->type[k] = (uint8_t)t;     /* a remote hunter's copy: its stone from the mark */
    if (h && h->type[k] == t && t <= WYSTONE_PROTO_DRIVE) {
        h->level[k] = (uint8_t)l;
        h->active[k] = s_stone[t].active;
        h->recharge[k] = 0;
        logf("wystone: hunter %x stone %u Lv%u (slot %u) active %u f", (uint32_t)(uintptr_t)pl, t, l, k,
             (uint32_t)s_stone[t].active);
        se4u_play(pl, 426);
    }
    return 1;                                           /* MID_EXIT 0x2d68b8: no item use, no sharpness */
}

int wystone_whet_se_c(uint32_t *regs)
{
    void *pl = (void *)regs[R4];
    if (!marked(pl)) return 0;
    se4u_play(pl, 424);
    return 1;                                           /* MID_EXIT 0x2d69b4: no weapon sound at frame 274 */
}

/* the hit's raw / element factors (out[0] / out[1]) for the attack record on the monster; remembers the hit */
void wystone_factors(const uint8_t *atk, void *monster, float *out) __attribute__((used));
void wystone_factors(const uint8_t *atk, void *monster, float *out)
{
    void *hunter = *(void **)(atk + (atk[0x10] && !atk[0x6e] ? 0x70 : 0xc));
    int f = frenzy_active(monster);
    out[0] = out[1] = 1.0f;
    s_hit.monster = monster, s_hit.hunter = hunter, s_hit.mv = FIELD(int16_t, atk, 56), s_hit.kind = atk[0x3a];
    s_nostatus = 0;
    if (!f || !hunter) return;
    if (wystone_active(hunter, WYSTONE_FORCE)) out[0] *= FORCE_RATE;
    if (f == 1 && (wystone_active(hunter, WYSTONE_DRIVE) || wystone_active(hunter, WYSTONE_PROTO_DRIVE)))
        out[0] *= DRIVE_RATE;
    if (wystone_active(hunter, WYSTONE_ELEMENT)) out[1] *= ELEMENT_RATE;
    else if (f == 2) out[1] = 0, s_nostatus = monster;
#ifdef TEST_FRENZY
    if (out[0] != 1.0f || out[1] != 1.0f)
        logf("wystone: hit kind %u: raw x%d%% element x%d%%%s", atk[0x3a], (int)(out[0] * 100), (int)(out[1] * 100),
             s_nostatus ? ", no status" : "");
#endif
}

/* melee 0x1774f8 (vadd s0, s20, s16): raw s16, element s20; shots 0x173f9c (vadd s0, s20, s18): raw s18 */
__attribute__((naked)) int wystone_dmg_m_c(uint32_t *r)
{
    __asm__ volatile("push {r4, lr}\n sub sp, sp, #8\n mov r0, r6\n mov r1, r9\n mov r2, sp\n bl wystone_factors\n"
                     "vldr s0, [sp]\n vldr s1, [sp, #4]\n vmul.f32 s16, s16, s0\n vmul.f32 s20, s20, s1\n"
                     "add sp, sp, #8\n mov r0, #0\n pop {r4, pc}");
}

__attribute__((naked)) int wystone_dmg_s_c(uint32_t *r)
{
    __asm__ volatile("push {r4, lr}\n sub sp, sp, #8\n mov r0, r6\n mov r1, r9\n mov r2, sp\n bl wystone_factors\n"
                     "vldr s0, [sp]\n vldr s1, [sp, #4]\n vmul.f32 s18, s18, s0\n vmul.f32 s20, s20, s1\n"
                     "add sp, sp, #8\n mov r0, #0\n pop {r4, pc}");
}

/* 0x9d8b4 (monster, hunter index, status, value, ..) at 0x9d8c0: r0 = the monster */
int wystone_status_c(uint32_t *regs)
{
    if (!s_nostatus || (void *)regs[R0] != s_nostatus) return 0;
#ifdef TEST_FRENZY
    logf("wystone: Apex without Element: status %u +%d skipped", regs[R2], (int32_t)regs[R3]);
#endif
    return 1;                                           /* MID_EXIT 0x9db10: its epilogue */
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

/* ---- the item bar (header: "The item bar") ---- */
#define BAR_IDX     50          /* our virtual indices 50 / 51: GU's slot indices end at 49 (0x19b670) */
#define GU_LAST_IDX 49
#define REC_SIZE    56          /* rItemData record (items.c) */
#define REC_COLOUR  0x19
#define WHETSTONE   56          /* GU item: its record is the stones' (0x2f80f8 case of items 56 / 252 / 362) */
#define GREY        10          /* GU's grey item colour (S: Ancient Shard, Dark Stone use it) */
#define GU_ORDER_END 31         /* 0x19bfcc forward from 31 = GU's first entry (its jump table: 31 -> 0) */

typedef uint32_t (*bar_next_t)(void *mgr, uint32_t index, uint32_t back);
typedef void (*ui_show_t)(void *panel, uint32_t a, uint32_t b, uint32_t on);
typedef void (*ui_text_t)(void *panel, uint32_t a, uint32_t b, const char *text);
#define bar_next FN(bar_next_t, 0x19bfcc)
#define ui_show  FN(ui_show_t, 0x56e530)
#define ui_text  FN(ui_text_t, 0x56e808)

static const uint8_t s_colour[6] = { 0, 7, 6, 1, 5, 5 };    /* 4U item table +5 of 1237..1240 / 1725 */
static struct { uint16_t item; int16_t count; } s_bar[2];
static uint8_t s_rec[2][REC_SIZE];
static uint8_t s_rec_ok[2];
static int s_nest;              /* wyb_next calling GU's own step */

/* the local hunter's stone of slot k as a bar item (its mark), 0 = none; *state as wystone_slot */
static uint32_t bar_mark(int k, int *state)
{
    int level, t = wystone_slot(local_hunter(), k, &level, state);
    return t ? WY_ITEM | (uint32_t)k << 4 | (uint32_t)t << 1 | (uint32_t)(level - 1) : 0;
}

static void *bar_slot(int k)
{
    int state;
    uint32_t m = bar_mark(k, &state);
    s_bar[k].item = (uint16_t)m;
    s_bar[k].count = m ? 1 : 0;
    return &s_bar[k];
}

/* 0x19b670 (mgr, index, mode): our indices -> our slot (never null: the bar reads it unchecked, vt39) */
int wyb_slot_c(uint32_t *regs)
{
    uint32_t k = regs[R1] - BAR_IDX;
    if (k > 1) return 0;
    regs[R0] = (uint32_t)(uintptr_t)bar_slot((int)k);
    return 1;
}

/* 0x19b6e4 (mgr, item, mode): the slot holding an item; a mark -> our slot while it holds that stone */
int wyb_find_c(uint32_t *regs)
{
    uint32_t m = regs[R1] & 0xffff;
    if (!IS_MARK(m)) return 0;
    int k = (int)(m >> 4 & 1);
    regs[R0] = ((uint16_t *)bar_slot(k))[0] == m ? (uint32_t)(uintptr_t)&s_bar[k] : 0;
    return 1;
}

static uint32_t gu_step(void *mgr, uint32_t index, uint32_t back)
{
    s_nest = 1;
    uint32_t r = bar_next(mgr, index, back) & 0xffff;
    s_nest = 0;
    return r;
}

static int gu_has(const uint8_t *mgr, uint32_t i)
{
    return i <= GU_LAST_IDX && FIELD(int16_t, mgr, 28 + 4 * i) >= 1 && FIELD(uint16_t, mgr, 26 + 4 * i);
}

/* GU's forward order (0x19bfcc): 0..23, 32..39, 40..49, 24..31 */
static uint32_t gu_pos(uint32_t i)
{
    return i < 24 ? i : i < 32 ? i + 18 : i - 8;
}

/* 0x19bfcc (mgr, index, back): GU's step, the stones after GU's last entry */
int wyb_next_c(uint32_t *regs)
{
    uint8_t *mgr = (uint8_t *)regs[R0];
    uint32_t idx = regs[R1] & 0xffff, back = regs[R2] != 0, v[2], n = 0, r;
    int state, j = -1;
    if (s_nest) return 0;
    for (int k = 0; k < 2; k++) if (bar_mark(k, &state)) v[n++] = BAR_IDX + k;
    if (!n) return 0;
    for (uint32_t i = 0; i < n; i++) if (v[i] == idx) j = (int)i;
    if (j >= 0 && !back && (uint32_t)j + 1 < n) r = v[j + 1];
    else if (j > 0 && back) r = v[j - 1];
    else if (j >= 0 || idx > GU_LAST_IDX) {                 /* past the stones: GU's first / last entry */
        uint32_t f = gu_step(mgr, GU_ORDER_END, 0);
        r = !gu_has(mgr, f) ? v[back ? n - 1 : 0] : back ? gu_step(mgr, f, 1) : f;
    } else {
        uint32_t g = gu_step(mgr, idx, back);
        int wrap = !gu_has(mgr, g) || (back ? gu_pos(g) >= gu_pos(idx) : gu_pos(g) <= gu_pos(idx));
        r = wrap ? v[back ? n - 1 : 0] : g;
    }
    regs[R0] = r;
    return 1;
}

/* 0x192530 (rItemData, id): a mark -> the Whetstone's record in the stone's colour, grey while it cannot be used */
int wyb_rec_c(uint32_t *regs)
{
    uint8_t *tbl = (uint8_t *)regs[R0];
    uint32_t m = regs[R1], k = m >> 4 & 1, t = m >> 1 & 7;
    int state = 0;
    if (!IS_MARK(m) || m > 0xffff || t > WYSTONE_PROTO_DRIVE || FIELD(uint32_t, tbl, 0x64) <= WHETSTONE) return 0;
    if (!s_rec_ok[k]) {
        const uint8_t *w = FIELD(uint8_t *, tbl, 0x6c) + REC_SIZE * WHETSTONE;
        for (int i = 0; i < REC_SIZE; i++) s_rec[k][i] = w[i];
        s_rec_ok[k] = 1;
    }
    s_rec[k][REC_COLOUR] = bar_mark((int)k, &state) == m && state ? GREY : s_colour[t];
    regs[R0] = (uint32_t)(uintptr_t)s_rec[k];
    return 1;
}

/* 4U's Wystone icons in our item atlas (tools/ui_icons.py ITEM_SPOTS, 256 x 512 units): Brace, Element, Force, Drive
 * (4U icons 104..107) at kind 0 (16 units) and kind 1 (24 units) of GU's rect 0x560918 */
static const uint16_t s_icon_at[2][4][2] = {
    { {96, 144}, {112, 144}, {128, 144}, {144, 144} },
    { {96, 448}, {120, 448}, {144, 448}, {168, 448} },
};

/* 0x54ea34 in 0x54e96c (r0 panel, r1 / r2 the icon sprite, r5 the bar entry: +4 item, +0xc rect kind; sp = the rect
 * GU set from the record's icon, the Whetstone's): a stone's sprite shows our atlas, its rect 4U's icon of the type
 * (rect = 2x units, as 0x560918 writes it); every other item's sprite its own texture again */
int wyb_icon_c(uint32_t *regs)
{
    const uint8_t *ent = (const uint8_t *)regs[R5];
    uint32_t m = FIELD(uint32_t, ent, 4) & 0xffff, kind = FIELD(uint32_t, ent, 0xc), t = m >> 1 & 7;
    uint8_t *spr = icons_sprite(regs[R0], regs[R1], regs[R2]);
    if (!spr) return 0;
    if (!IS_MARK(m) || kind > 1 || t < WYSTONE_BRACE || t > WYSTONE_PROTO_DRIVE || !icons_item_own(spr, 1)) {
        icons_item_own(spr, 0);
        return 0;
    }
    const uint16_t *a = s_icon_at[kind][t == WYSTONE_PROTO_DRIVE ? 3 : t - 1];
    float c = kind ? 24.0f : 16.0f, *r = (float *)STACK(regs);
    r[0] = 2.0f * a[0], r[1] = 2.0f * a[1], r[2] = 2.0f * (a[0] + c), r[3] = 2.0f * (a[1] + c);
    return 0;
}

/* 0x550744 (panel, item, a, b, cache): the name line of a bar entry, as GU's (show, text, cache) */
int wyb_name_c(uint32_t *regs)
{
    uint32_t m = regs[R1] & 0xffff;
    uint16_t *cache = *(uint16_t **)STACK(regs);
    const char *name = IS_MARK(m) ? wystone_name((int)(m >> 1 & 7), (int)(m & 1) + 1) : 0;
    if (!name) return 0;
    if (cache && *cache == m) {
        regs[R0] = 0;
        return 1;
    }
    ui_show((void *)regs[R0], regs[R2], regs[R3], 1);
    ui_text((void *)regs[R0], regs[R2], regs[R3], name);
    if (cache) *cache = (uint16_t)m;
    regs[R0] = 1;
    return 1;
}

/* 0x2eb9e0 (the request handler's item command, r0 = the slot, r4 = the player): our slot uses the stone (MID_EXIT
 * 0x2ecee0: the handler's "done" return); a stone that is not ready reads as no slot (GU's next command) */
int wyb_use_c(uint32_t *regs)
{
    for (int k = 0; k < 2; k++) {
        if (regs[R0] != (uint32_t)(uintptr_t)&s_bar[k]) continue;
        if (s_bar[k].item && wystone_use((void *)regs[R4], k)) return 1;
        regs[R0] = 0;
        return 0;
    }
    return 0;
}
