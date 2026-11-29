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
 * At quest start 0xb3bc00 the chosen stones become fixed item-bar entries {item, 99} (the pouch copies removed).
 *
 * The stones are the appended items STONE_FIRST + (level - 1) * 4 + type - 1, right after the Pure Frenzy Crystal in
 * the frenzy package's items (allocations.toml [[shared]] frenzy, shared/frenzy/tools/items_frenzy.py: 4U's
 * 1237..1240 / 1813..1816 with their own records
 * and text), never in the pouch or box. GU sites (C as read unless marked):
 *  - the use goes through GU's own item use: the item bar's request handler 0x2e9d54 takes the selected slot
 *    (0x287fec, 0x2eb424), asks vt+0x5b8 = 0x2f80f8(pl, u16 *kind, u16 *action, flags, _, item, ..) (items 56 / 252 /
 *    362: kind 1, action 90 = the Whetstone, gunners only with skill 89), gates the use by the hunter's state like a
 *    Whetstone, writes player+0x2520 = the item and starts action 90 (0x2ab670, with GU's network action message,
 *    S). wyb_classify (0x2f80f8's entry): a stone -> kind 1 / action 90 while its slot is ready, else 255 (GU's
 *    "cannot use"); the pouch count, vt+0x5bc and the skill-89 test are skipped (every weapon class uses stones).
 *  - in the Whetstone action 0x2d6634 (common action 90; 4U 0xb580dc, W), when player+0x2520 is a stone (on every
 *    machine: GU's action message carries +0x2520, nFestaNetwork::netPlActionVariableProcedure 0x2092a8, S):
 *    - wystone_whet_jump 0x2d6700 (step 1's head): -> 0x2d674c, the frame-96 -> 238 jump GU takes with Speed
 *      Sharpening (4U 0xb5acfc takes it always);
 *    - wystone_whet_use 0x2d67a8 (frame 260, past the 0x3a5ed0(mgr, 5, 1) test = 4U 0x6b4014(mgr, 5)): the stone
 *      activates (4U 0xb3cacc), no item use / sharpness / Protective Polish -> 0x2d68b8; a remote hunter's stone
 *      becomes known here;
 *    - wystone_whet_se 0x2d68cc (frame 274): no weapon-class sound (4U has no frame 274) -> 0x2d69b4.
 *  - timers: no per-frame hook. Activation stores the quest time; the state is computed when asked (quest time = the
 *    quest manager [0x188ad90]: limit +0xcc minutes, remaining +0x1c in units of 1 / [[0x2126764]+56] s, as the
 *    intruder scheduler 0x3a0f64 reads them; it stands still while the quest clock does, S).
 *  - sounds (se4u.c; 4U's quest bank group 33): while a stone is active, 4U's player update re-requests SE 425
 *    anti_virus_effect_loop every 60 f at the player (0xb362ac / 0xb37294, C); SE 426 anti_virus_item_effect at the
 *    activation, 424 anti_virus_togi in place of GU's frame-274 weapon sound (G: by their names, no 4U request
 *    found); 431 at a recharge end, the local hunter's only (4U 0xb18560). 425 and 431 come from the item bar's draw
 *    (wyb_icon, every frame of a quest), the hunter's area for the gate: unit +0x1054 as for monsters (S).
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
 * known on a machine when its copy of action 90 reaches frame 260 with the stone in +0x2520 (the overcome bonus of
 * its hits on a machine that counts them); nothing is consumed there either. Not ported: the HUD, the aura effect of
 * 0xb37294.
 *
 * The item bar. GU (C): the bar's selection is the local player's u16 +0x3298, an index into the pouch manager's 50
 * slots {u16 item, s16 count} at mgr+26 (mgr = [0x183a828]): 0..23 the pouch, 32..49 more stacks, 24..31 only while
 * 0x27c7ec(player, 1); the slot getter 0x19b670(mgr, index, mode) returns 0 past 49. The bar steps with 0x19bfcc(mgr,
 * index, back) (forward order 0..23, 32..39, 40..49, 24..31 (gated), wrapping to 0; the quest starts on 40, the
 * fixed quest items 40..49), skipping slots with count < 1 or an item 0x194250 refuses. Ours: virtual indices 50 / 51
 * (BAR_IDX + slot), never pouch slots (not stolen, not consumed, not saved), answered at the bar's own readers, not
 * in GU's generic slot getter (notes "Load times"):
 *  - wyb_slot 0x287fec (the local player's slot by index, 0x19b670 behind 0x27bcd0: the request handler 0x2eb424, the
 *    bar's 0x2d9818 / 0x120fb14), wyb_sel 0x650f04 (cUIOCPanelItemSelector vt39 0x650d20, the neighbour chain),
 *    wyb_hud 0x60f34c (the HUD 0x60ebc0), wyb_form 0x563290 (cUIOFormItemWindow 0x562f60): our index -> a static
 *    slot {stone, 1} ({0, 0} for a slot without a stone);
 *  - wyb_next 0x19bfcc: the stones between GU's entries before 40 and 40 (the end of the bar the player scrolls to);
 *  - wyb_icon 0x650d04 (the selector's vt38 loop right after its 0x54e96c call of an entry, r4 the panel, r6 the
 *    entry's offset in [r4+0x98]): a stone's sprite draws 4U's icon of its type from our item atlas (icons.c
 *    icons_item_own, tools/ui_icons.py ITEM_ATLASES; no atlas: the record's Whetstone icon stays), grey (10, S)
 *    while active or recharging; any other item's sprite its own texture again. */
#include <stdint.h>
#include "util.h"
#include "game.h"
#include "port.h"        /* alloc.h: SHARED_FRENZY_ITEM_FIRST */
#include "frenzy.h"
#include "wystone.h"
#include "se4u.h"
#include "icons.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR };
#define STACK(regs) ((uint8_t *)&(regs)[8])   /* the hooked function's sp: the trampoline pushed 8 words */

#define BRACE_RATE 0.75f        /* 4U 0xbe96dc */
#define KIND_NO_BRACE 29        /* 4U 0xbe9480: this attack kind skips the multiplier */
#define FORCE_RATE 1.2f         /* 4U s25 / s27 (0xbea590) */
#define ELEMENT_RATE 1.2f       /* 4U 0xbeb1f8 */
#define DRIVE_RATE 1.16f        /* 4U 0xbea5ec */
#define PL_ITEM   0x2520        /* u16: the item in use (the Whetstone action's, 0x2d67b8) */
#define ACT_WHETSTONE 90
#define KIND_COMMON 1           /* 0x2f8a58: the Whetstone's kind */
#define KIND_NONE 255           /* 0x2f810c: nothing to use */
#define STONE_FIRST (SHARED_FRENZY_ITEM_FIRST + 1)   /* the frenzy package's items: the crystal, then the stones */
#define FPS_4U 30.0f            /* 4U's timers count 30 f per second */
#define AURA_SEC 2.0f           /* 4U 0xb35fe0: 60 f */
#define QUEST_MGR  0x188ad90u   /* the quest manager (quest.c, frenzy.c) */
#define QM_LIMIT   0xcc         /* int: the quest's minutes */
#define QM_LEFT    0x1c         /* the quest time left (0x3a0f80) */
#define TIME_UNIT  0x2126764u   /* [x]+56: f32 units of QM_LEFT per second (0x3a0f78) */

/* seconds, by type: active (frames 0xb3cc50..0xb3cc60), recharge (0xb185b8..0xb185d0) */
static const struct { float active, recharge; } s_stone[6] = {
    { 0, 0 }, { 6600 / FPS_4U, 5400 / FPS_4U }, { 4800 / FPS_4U, 5400 / FPS_4U }, { 4200 / FPS_4U, 6600 / FPS_4U },
    { 3900 / FPS_4U, 7800 / FPS_4U }, { 4800 / FPS_4U, 3600 / FPS_4U },
};
static const float s_bonus[3] = { 0, 0.16f, 0.28f };   /* 4U 0xb46708 by level (Proto 0.36: never chosen) */

struct hunter {
    void *pl;
    uint8_t type[2], level[2];
    float on[2];                /* quest time of the slot's activation, < 0 = never */
    uint8_t state[2];           /* the state wyb_icon saw last (SE 431 at 2 -> 0) */
    float aura;                 /* quest time of the next SE 425 */
};
#define HUNTERS 4
static struct hunter s_h[HUNTERS];

/* the last hunter hit the damage hooks saw (frenzy_hit's term) and the monster whose statuses it blocks */
static struct { void *monster, *hunter; int32_t mv; uint32_t kind; } s_hit;
static void *s_nostatus;

int wystone_item(int type, int level)
{
    return STONE_FIRST + (level - 1) * 4 + type - 1;
}

int wystone_of(uint32_t item, int *level)
{
    uint32_t k = item - STONE_FIRST;
    if (k >= 8) return 0;
    if (level) *level = (int)(k / 4) + 1;
    return (int)(k % 4) + WYSTONE_BRACE;
}

/* the quest time in seconds (header), < 0 without a quest clock */
static float quest_time(void)
{
    uint8_t *qm = *(uint8_t **)MAIN(QUEST_MGR), *u = *(uint8_t **)MAIN(TIME_UNIT);
    if (!qm || !u) return -1;
    int32_t limit = FIELD(int32_t, qm, QM_LIMIT), full = limit * (int32_t)FIELD(float, u, 56) * 60;
    if (full <= 0) return -1;
    return (float)(full - (int32_t)FIELD(uint32_t, qm, QM_LEFT)) * (float)(limit * 60) / (float)full;
}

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
            s_h[i] = (struct hunter){ .pl = pl, .on = { -1, -1 } };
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

/* the local hunter's entry, its slots from the character's selection at its first use in a quest: types 1..4,
 * levels 1 / 2, two different types (Proto Drive, type 5, is given no item-bar slot at 4U's quest start 0xb3bcd0
 * and no Wyceum writer of it was found: not choosable, C) */
static struct hunter *local(void)
{
    void *pl = local_hunter();
    struct hunter *h = find(pl);
    if (h || !pl || !(h = add(pl))) return h;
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
    logf("wystone: hunter %x: stones %u Lv%u / %u Lv%u", (uint32_t)(uintptr_t)pl, h->type[0], h->level[0],
         h->type[1], h->level[1]);
    return h;
}

/* 0 ready, 1 active, 2 recharging */
static int state(const struct hunter *h, int k, float now)
{
    float d = now - h->on[k];
    if (!h->type[k] || h->on[k] < 0 || now < 0) return 0;
    return d < s_stone[h->type[k]].active ? 1 : d < s_stone[h->type[k]].active + s_stone[h->type[k]].recharge ? 2 : 0;
}

int wystone_active(void *hunter, uint32_t type)
{
    struct hunter *h = find(hunter);
    float now = quest_time();
    for (int k = 0; h && k < 2; k++) if (h->type[k] == type && state(h, k, now) == 1) return 1;
    return 0;
}

float wystone_overcome_bonus(void *hunter)
{
    struct hunter *h = find(hunter);
    float b = 0, now = quest_time();
    for (int k = 0; h && k < 2; k++) if (state(h, k, now) == 1 && s_bonus[h->level[k]] > b) b = s_bonus[h->level[k]];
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

/* 0x2f80f8 (pl, u16 *kind, u16 *action, flags; stack: _, item, ..) at its entry: a stone of the local hunter's
 * slots -> the Whetstone's action while that slot is ready, else nothing to use (header) */
int wyb_classify_c(uint32_t *regs)
{
    int level, t = wystone_of(regs[8 + 1] & 0xffff, &level), ok = 0;
    struct hunter *h;
    if (!t) return 0;
    if ((void *)regs[R0] == local_hunter() && (h = local()) != 0)
        for (int k = 0; k < 2; k++)
            if (h->type[k] == t && h->level[k] == level) ok = state(h, k, quest_time()) == 0;
    *(uint16_t *)regs[R1] = ok ? KIND_COMMON : KIND_NONE;
    *(uint16_t *)regs[R2] = ok ? ACT_WHETSTONE : KIND_NONE;
    regs[R0] = (uint32_t)ok;
    return 1;
}

static int stone_in_use(void *pl)
{
    return wystone_of(FIELD(uint16_t, pl, PL_ITEM), 0);
}

int wystone_whet_jump_c(uint32_t *regs)
{
    return stone_in_use((void *)regs[R4]);              /* MID_EXIT 0x2d674c: the frame-96 -> 238 jump */
}

int wystone_whet_use_c(uint32_t *regs)
{
    void *pl = (void *)regs[R4];
    int l, t = wystone_of(FIELD(uint16_t, pl, PL_ITEM), &l), k;
    struct hunter *h;
    if (!t) return 0;
    h = pl == local_hunter() ? local() : find(pl) ? find(pl) : add(pl);
    if (!h) return 1;
    k = h->type[0] == t ? 0 : h->type[1] == t ? 1 : -1;
    if (k < 0 && pl != local_hunter()) {                /* a remote hunter's stone: its slot from the use */
        k = !h->type[0] ? 0 : 1;
        h->type[k] = (uint8_t)t;
    }
    if (k >= 0) {
        h->level[k] = (uint8_t)l;
        h->on[k] = quest_time();
        logf("wystone: hunter %x stone %u Lv%u (slot %u) active %u s at %d s", (uint32_t)(uintptr_t)pl, t, l, k,
             (uint32_t)s_stone[t].active, (int)h->on[k]);
        se4u_play(pl, 426);
    }
    return 1;                                           /* MID_EXIT 0x2d68b8: no item use, no sharpness */
}

int wystone_whet_se_c(uint32_t *regs)
{
    void *pl = (void *)regs[R4];
    if (!stone_in_use(pl)) return 0;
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
#define GU_BEFORE   39          /* the stones sit after this index's place in GU's order ... */
#define GU_AFTER    40          /* ... and before this one's (the quest's start entry, 0x29aac8) */
#define GREY        10          /* GU's grey item colour (S: Ancient Shard, Dark Stone use it) */
#define COLOURS     0x1899458u  /* the item colour table object (0x54ea1c's GOT 0x1838bd8) */

typedef uint32_t (*bar_next_t)(void *mgr, uint32_t index, uint32_t back);
typedef uint32_t (*colour_t)(void *table, uint32_t colour, uint32_t a);
typedef void (*ui_colour_t)(void *panel, uint32_t a, uint32_t b, uint32_t colour);
typedef void (*ui_rect_t)(void *panel, uint32_t a, uint32_t b, const float *rect);
#define bar_next  FN(bar_next_t, 0x19bfcc)
#define colour_of FN(colour_t, 0x560d3c)       /* 0x54ea5c */
#define ui_colour FN(ui_colour_t, 0x56e6fc)    /* 0x54ea70 */
#define ui_rect   FN(ui_rect_t, 0x56eec8)      /* 0x54ea38 */

static struct { uint16_t item; int16_t count; } s_bar[2];
static int s_nest;              /* wyb_next calling GU's own step */

/* the local hunter's stone of slot k as a bar slot ({0, 0}: none) */
static void *bar_slot(int k)
{
    struct hunter *h = local();
    int t = h ? h->type[k] : 0;
    s_bar[k].item = (uint16_t)(t ? wystone_item(t, h->level[k]) : 0);
    s_bar[k].count = t ? 1 : 0;
    return &s_bar[k];
}

/* 0x287fec (pl, index, mode) at its entry: our indices -> our slot for the local hunter (GU's: 0 for another) */
int wyb_slot_c(uint32_t *regs)
{
    uint32_t k = regs[R1] - BAR_IDX;
    if (k > 1) return 0;
    regs[R0] = (void *)regs[R0] == local_hunter() ? (uint32_t)(uintptr_t)bar_slot((int)k) : 0;
    return 1;
}

/* the bar readers' 0x19b670(mgr, index, mode) calls: our indices -> our slot (never null: vt39 reads it unchecked);
 * nonzero = MID_EXIT past the call with r0 = the slot */
static int bar_call(uint32_t *regs)
{
    uint32_t k = regs[R1] - BAR_IDX;
    if (k > 1) return 0;
    regs[R0] = (uint32_t)(uintptr_t)bar_slot((int)k);
    return 1;
}
int wyb_sel_c(uint32_t *regs) { return bar_call(regs); }    /* 0x650f04 -> 0x650f08 */
int wyb_hud_c(uint32_t *regs) { return bar_call(regs); }    /* 0x60f34c -> 0x60f350 */
int wyb_form_c(uint32_t *regs) { return bar_call(regs); }   /* 0x563290 -> 0x563294 */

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

/* place in GU's forward order (0x19bfcc): 0..23, 32..39, 40..49, 24..31 -> 0..49 */
static uint32_t gu_pos(uint32_t i)
{
    return i < 24 ? i : i < 32 ? i + 18 : i - 8;
}

/* forward distance in GU's cycle from place p to place q (a full cycle for q == p) */
static uint32_t dist(uint32_t p, uint32_t q)
{
    return q > p ? q - p : q + 50 - p;
}

/* 0x19bfcc (mgr, index, back): GU's step with the stones between GU's entries before 40 and 40 (header) */
int wyb_next_c(uint32_t *regs)
{
    uint8_t *mgr = (uint8_t *)regs[R0];
    uint32_t idx = regs[R1] & 0xffff, back = regs[R2] != 0, v[2], n = 0, r, g, p, ps = gu_pos(GU_BEFORE);
    int j = -1;
    struct hunter *h;
    if (s_nest || !(h = local())) return 0;
    for (int k = 0; k < 2; k++) if (h->type[k]) v[n++] = BAR_IDX + k;
    if (!n) return 0;
    for (uint32_t i = 0; i < n; i++) if (v[i] == idx) j = (int)i;
    if (j >= 0) {                                       /* on a stone: the next stone, else GU's entry beyond */
        if (!back && (uint32_t)j + 1 < n) r = v[j + 1];
        else if (back && j > 0) r = v[j - 1];
        else {
            g = gu_step(mgr, back ? GU_AFTER : GU_BEFORE, back);
            r = gu_has(mgr, g) ? g : v[back ? n - 1 : 0];
        }
    } else if (idx > GU_LAST_IDX) {
        r = v[0];
    } else {                                            /* on GU's entry: the stones when they come first */
        g = gu_step(mgr, idx, back), p = gu_pos(idx);
        if (!gu_has(mgr, g)) r = v[back ? n - 1 : 0];
        else if (!back) r = dist(p, ps) < dist(p, gu_pos(g)) || (ps == p) ? v[0] : g;
        else r = dist(ps, p) <= dist(gu_pos(g), p) && ps != p ? v[n - 1] : g;
    }
    regs[R0] = r;
    return 1;
}

/* 4U's Wystone icons in our item atlas (tools/ui_icons.py ITEM_SPOTS, 256 x 512 units): Brace, Element, Force, Drive
 * (4U icons 104..107) at kind 0 (16 units) and kind 1 (24 units) of GU's rect 0x560918 */
static const uint16_t s_icon_at[2][4][2] = {
    { {96, 144}, {112, 144}, {128, 144}, {144, 144} },
    { {96, 448}, {120, 448}, {144, 448}, {168, 448} },
};

/* the bar's sounds once per drawn frame: 431 when a local stone gets ready (4U 0xb18560: 2D), 425 every 2 s at each
 * hunter with an active stone (4U 0xb37294) */
static void bar_sounds(void)
{
    float now = quest_time();
    struct hunter *me = local();
    for (int i = 0; i < HUNTERS; i++) {
        struct hunter *h = &s_h[i];
        int act = 0;
        if (!h->pl) continue;
        for (int k = 0; k < 2; k++) {
            int st = state(h, k, now);
            act |= st == 1;
            if (h == me && h->state[k] == 2 && st == 0) {
                logf("wystone: stone %u (slot %u) ready", h->type[k], k);
                se4u_play(0, 431);
            }
            h->state[k] = (uint8_t)st;
        }
        if (act && now >= h->aura) {
            se4u_play(h->pl, 425);
            h->aura = now + AURA_SEC;
        }
    }
}

/* 0x650d04 (cUIOCPanelItemSelector vt38, after 0x54e96c drew entry [r4+0x98] + r6: +4 item, +8 / +0x10 the sprite,
 * +0xc the rect kind): a stone's sprite shows 4U's icon of its type (rect = 2x units, as 0x560918 writes it), grey
 * unless ready; every other item's sprite its own texture again */
HI_ENTRY(wyb_icon)
{
    uint8_t *panel = (uint8_t *)regs[R4];
    const uint8_t *ent = FIELD(uint8_t *, panel, 0x98) + hi[0];
    uint32_t a = FIELD(uint32_t, ent, 8), b = FIELD(uint32_t, ent, 0x10), kind = FIELD(uint32_t, ent, 0xc);
    int level, t = wystone_of(FIELD(uint32_t, ent, 4) & 0xffff, &level), st = 0;
    uint8_t *spr = icons_sprite((uint32_t)(uintptr_t)panel, a, b);
    struct hunter *h;
    if (hi[0] == 0) bar_sounds();                       /* the loop's first entry: once a frame */
    if (!t) {
        if (spr) icons_item_own(spr, 0);
        return 0;
    }
    if (spr && kind <= 1 && icons_item_own(spr, 1)) {
        const uint16_t *at = s_icon_at[kind][t - 1];
        float c = kind ? 24.0f : 16.0f, r[4] = { 2.0f * at[0], 2.0f * at[1], 2.0f * (at[0] + c), 2.0f * (at[1] + c) };
        ui_rect(panel, a, b, r);
    }
    if ((h = local()) != 0)
        for (int k = 0; k < 2; k++) if (h->type[k] == t) st = state(h, k, quest_time());
    if (st) ui_colour(panel, a, b, colour_of(*(void **)MAIN(COLOURS), GREY, 1));
    return 0;
}
