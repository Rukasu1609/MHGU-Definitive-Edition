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
 * machine that counts them). Not ported: the item bar entries (wystone_slot / wystone_use are its interface), the HUD,
 * SE 431 at the recharge end (no GU request found). */
#include <stdint.h>
#include "util.h"
#include "game.h"
#include "frenzy.h"
#include "wystone.h"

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
        }
#ifdef TEST_WYSTONE
        /* test: used as soon as it is ready and the hunter stands idle (common / weapon action 4, G) */
        if (h->active[k] <= 0 && h->recharge[k] <= 0 && pl == local_hunter() && FIELD(uint16_t, pl, PL_ACTION) == 4)
            wystone_use(pl, k);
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
    }
    return 1;                                           /* MID_EXIT 0x2d68b8: no item use, no sharpness */
}

int wystone_whet_se_c(uint32_t *regs)
{
    return marked((void *)regs[R4]);                    /* MID_EXIT 0x2d69b4: no frame-274 sound */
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
