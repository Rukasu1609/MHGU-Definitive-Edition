/* itembox.c: the Item Box's slots 2300..4599 (notes/item-box.md "Built"). sItemBox grows in place (build.py
 * ITEM_BOX_WORDS: 4600 slots over GU's box and old sorted copy, GU's own formula doubled); GU's save keeps slots
 * 0..2299 and the mod's file (savefile.c, modsave.c's extension record) the rest. Here: the loader lays them back,
 * the load logs the box, and the TEST_BOX_FILL build fills it. */
#include "port.h"
#include "game.h"
#include "util.h"
#include "modsave.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR };

#define BOX 0x1a                    /* sItemBox +0x1a: {u16 id, s16 count} per slot */
#define EXT (BOX + 4 * MS_EXT_N)    /* slot 2300: 2-byte aligned only */

typedef uint32_t (*box_slots_t)(void);                       /* 0x198f04: the character's slot count (doubled) */
typedef const uint8_t *(*item_record_t)(void *mgr, uint32_t id);   /* 0x194228: rItemData record, 0 past the table */

static uint8_t *box_global(void) { return *(uint8_t **)MAIN(0x1858438); }

const uint8_t *itembox_ext_live(void) { return box_global() + EXT; }

/* 0x19a4ec(box, stream) entry, inside a character's parse: GU's loader reads slots 0..2299 next and never touches
 * the rest, which still hold the last character's stacks: cleared, then the mod file's extension laid over */
int item_box_load_c(uint32_t *regs)
{
    uint8_t *x = (uint8_t *)regs[R0] + EXT;
    const uint8_t *m = save_parsed_ext();
    uint32_t n = 0, last = 0;
    for (uint32_t i = 0; i < 2 * MS_EXT_N; i++) {
        uint16_t v = m ? (uint16_t)(m[2 * i] | m[2 * i + 1] << 8) : 0;
        FIELD(uint16_t, x, 2 * i) = v;
        if (!(i & 1) && v) n++, last = MS_EXT_N + i / 2;
    }
    logf("mhgu-de: item box: slots %u..%u cleared, %u stack(s) laid from the mod's file%s (last slot %u)", MS_EXT_N,
         2 * MS_EXT_N - 1, n, m ? "" : " (none merged)", last);
    return 0;
}

/* 0x199048(box, id), the total count of id, replaced: GU's loop recomputes the slot count (a call of 0x525878) on every
 * slot. The Item Box's patched words put the method in MHGU Recomp's interpreter, where each of those calls crosses
 * back into native code: ~78000 instructions a call at 4600 slots, and the smithy asks it for every material it
 * shows (its frame drop, 2026-12-08). The same sum (s16 counts of the slots whose u16 ID equals r1) with the count
 * read once */
int item_box_total_c(uint32_t *regs)
{
    const uint8_t *s = (const uint8_t *)regs[R0] + BOX;
    uint32_t id = regs[R1], n = FN(box_slots_t, 0x198f04)();
    int32_t sum = 0;
#pragma clang loop vectorize(disable) interleave(disable)   /* no NEON widening adds: MHGU Recomp cannot run them */
    for (uint32_t k = 0; k < n; k++)
        if (FIELD(uint16_t, s, 4 * k) == id) sum += FIELD(int16_t, s, 4 * k + 2);
    regs[R0] = (uint32_t)sum;
    return 1;
}

/* 0x198da8(box, mode) entry, GU's new-character init (one caller, 0x5217d0): mode != 1 clears GU's 2300 slots, mode
 * 1 works on the box as it is (sells rarity 3+). Slots 2300.. still hold the last character's stacks: cleared, as
 * GU's box never had them, and the live box is the new character's (savefile.c) */
int item_box_new_c(uint32_t *regs)
{
    uint8_t *x = (uint8_t *)regs[R0] + EXT;
    for (uint32_t i = 0; i < 2 * MS_EXT_N; i++) FIELD(uint16_t, x, 2 * i) = 0;
    save_box_new();
    logf("mhgu-de: item box: new character (mode %u): slots %u..%u cleared", regs[R1], MS_EXT_N, 2 * MS_EXT_N - 1);
    return 0;
}

/* after the character's parse (savefile.c save_parsed_c, sUserInfo loaded): what the playtest log needs */
void itembox_loaded(void)
{
    uint8_t *box = box_global();
    uint32_t slots = FN(box_slots_t, 0x198f04)(), held = 0, past = 0, beyond = 0;
#ifdef TEST_BOX_FILL
    /* test: every empty slot up to the slot count gets 99 of a vanilla item (IDs below the mod's range, with a
     * record, no +0x17 flag: GU's 999-total items), cycling through them */
    void *mgr = *(void **)MAIN(0x18583a8);
    uint32_t id = 0, filled = 0, filled_past = 0;
    for (uint32_t k = 0; k < slots && k < 2 * MS_EXT_N; k++) {
        if (FIELD(uint16_t, box, BOX + 4 * k)) continue;
        const uint8_t *rec = 0;
        for (uint32_t tries = 0; !rec && tries < 2888; tries++) {
            id = id % 2888 + 1;
            rec = FN(item_record_t, 0x194228)(mgr, id);
            if (rec && (rec[0x17] || id == 93)) rec = 0;
        }
        if (!rec) break;
        FIELD(uint16_t, box, BOX + 4 * k) = (uint16_t)id;
        FIELD(int16_t, box, BOX + 4 * k + 2) = 99;
        filled++;
        filled_past += k >= MS_EXT_N;
    }
    logf("mhgu-de: item box: TEST_BOX_FILL: %u empty slot(s) filled with 99 each, %u of them past slot %u", filled,
         filled_past, MS_EXT_N - 1);
#endif
    for (uint32_t k = 0; k < 2 * MS_EXT_N; k++) {
        if (!FIELD(uint16_t, box, BOX + 4 * k)) continue;
        held++;
        past += k >= MS_EXT_N;
        beyond += k >= slots;
    }
    logf("mhgu-de: item box: %u slots (%u pages), %u stack(s) held, %u past slot %u, %u past the slot count", slots,
         (slots + 99) / 100, held, past, MS_EXT_N - 1, beyond);
}

/* A member's hunter in a lobby after a gear change (notes/item-box.md "The full box everywhere"): GU's handler for the
 * member's player-data packet (0x202894, a Prowler's 0x2036d0; r1 = the packet, its equipment at +8, r2 = the member)
 * stores it in the member's slot (0x274400, a raw copy) and recomputes the stats, but nothing tells the member's hunter
 * its pieces changed. Before the handler runs:
 * - same weapon type: the changed worn pieces' bits go in the hunter's change mask (+0x2480), as the equipment's
 *   set-entry functions do for the hunter that wears it (0x2861c4, called at 0x26ea6c / 0x26ec58). The base hunter
 *   update (uPlayerBase_vt9 0x27b9c8, reached from every class's) then swaps each piece (0x2861f0 -> 0x2899c4) through
 *   its part loaders (0x288954), which keep the old model on show until the new one is loaded: GU's own path for the
 *   local hunter's box changes. A part loader that is not idle refuses a new model (0x2899fc), so then:
 * - another weapon type, a part still loading, a Prowler: GU's in-place rebuild 0x27697c re-creates the hunter from
 *   the packet (kill, store, 0x275a68, the old hunter's state copied). GU rebuilds the same way when its own hunter
 *   changes weapon type (0x2861f0 -> vt+0x160 = 0x27c718). The new hunter shows once its parts are loaded. */
#define PLAYERS      0x1885b58u   /* sPlayer (GOT 0x1838d80): +0x1c + 4 x member = its hunter */
#define VILLAGE      0x18979f0u   /* (GOT 0x1838fc0) +0x3d1: set in a lobby, where 0x274710 creates members */
#define VIL_STATE    0x1e0        /* the village's state (0x50adfc requests one) */
#define PL_EQUIP     0x13c4       /* a hunter's equipment: for a member, its slot or 0 */
#define PL_KIND      0x13c8       /* 1 = a member's hunter (0x275a68) */
#define PL_PARTS     0x2384       /* its 9 part loaders (0 = none); a loader's state at +0x1378, idle <= 1 */
#define PL_CHANGED   0x2480       /* its change mask: bit k = worn entry k */
#define EQ_SIZE      0x560        /* the slot stride */
#define EQ_WEAPON    0x4d4        /* weapon type, 15 = Prowler */
#define WORN(k)      (0x18 + 0x2c * (k))   /* worn entry k (0xe0d90 on the struct's +4); its bytes 4..0x27 travel */

#ifndef GEAR_REFRESH_OFF
typedef void (*rebuild_t)(void *players, void *hunter, const void *equip);

static int entry_differs(const uint8_t *a, const uint8_t *b, int k)
{
    for (int i = 4; i < 0x28; i++)
        if (a[WORN(k) + i] != b[WORN(k) + i]) return 1;
    return 0;
}

static int parts_idle(const uint8_t *h)
{
    for (int i = 0; i < 9; i++) {
        const uint8_t *loader = FIELD(const uint8_t *, h, PL_PARTS + 4 * i);
        if (loader && FIELD(uint32_t, loader, 0x1378) > 1) return 0;
    }
    return 1;
}

static void gear_refresh(int m, const uint8_t *p, int prowler)
{
    uint8_t *players = *(uint8_t **)MAIN(PLAYERS), eq[EQ_SIZE];
    uint8_t *h = m >= 0 && m < 4 ? FIELD(uint8_t *, players, 0x1c + 4 * m) : 0;
    if (!h || FIELD(uint32_t, h, PL_KIND) != 1 || !FIELD(uint8_t, *(uint8_t **)MAIN(VILLAGE), 0x3d1)) return;
    for (int i = 0; i < EQ_SIZE; i++) eq[i] = p[8 + i];
    /* what the handler does to the packet before storing it: the two names' terminators, a Prowler's weapon type */
    eq[0x533] = eq[0x553] = 0;
    if (prowler) eq[EQ_WEAPON] = 15;
    const uint8_t *cur = FIELD(uint8_t *, h, PL_EQUIP);   /* 0 when the slot held no valid data (0x26fddc) */
    if (!cur) return;
    uint32_t changed = 0;
    for (int k = 0; k < 6; k++)   /* entry 6, the talisman, has no model */
        if (entry_differs(eq, cur, k)) changed |= 1u << k;
    if (!changed) return;
    if (!prowler && eq[EQ_WEAPON] == cur[EQ_WEAPON] && parts_idle(h)) {
        FIELD(uint32_t, h, PL_CHANGED) |= changed;
        logf("mhgu-de: net gear: member %d's pieces %x change in place", m, changed);
        return;
    }
    FN(rebuild_t, 0x27697c)(players, h, eq);
    logf("mhgu-de: net gear: member %d's hunter rebuilt with the gear just received (pieces %x)", m, changed);
}

/* The sender, its Item Box open: GU's network update (0x225fa0, the net manager's vtable slot 7) sends the player
 * data a gear change asked for (net+0x1625a, set by the equipment screens through 0x22e474) only in village states 1,
 * 7 and 8 (0x227434, mask 0x182). The box holds state 0xc (its constructor 0x712584, at 0x7126a8), so the partner got
 * the change when the box closed. A word patch in that update would keep it, ~7 KB run every frame, in MHGU Recomp's
 * interpreter; the net manager gets a copy of its vtable instead (as items.c's rGUIMessage) whose slot 7 runs GU's
 * update, then GU's own send statement (0x227470..0x227480; 0x227d68 ignores r0) in state 0xc. Mid hook at the
 * constructor 0x2259ac's vptr store 0x2259c4 (r0 = GU's vptr); the destructor 0x225e58 stores GU's again. */
#define NET_VT       0x1745274u
#define NET_VT_SLOTS 24
#define NET_UPDATE   0x225fa0u
#define NET_RESEND   0x1625a
#define VIL_ITEM_BOX 0xc

typedef void (*net_update_t)(void *net, uint32_t a1, uint32_t a2, uint32_t a3);
typedef void (*net_send_t)(void *net, uint32_t reply, int member);

static void net_update(void *net, uint32_t a1, uint32_t a2, uint32_t a3)
{
    FN(net_update_t, NET_UPDATE)(net, a1, a2, a3);
    if (FIELD(uint8_t, net, NET_RESEND) && FIELD(uint32_t, *(uint8_t **)MAIN(VILLAGE), VIL_STATE) == VIL_ITEM_BOX) {
        FIELD(uint8_t, net, NET_RESEND) = 0;
        FN(net_send_t, 0x227d68)(net, 0, -1);
    }
}

static uint32_t s_net_vt[2 + NET_VT_SLOTS];   /* offset-to-top, RTTI, the slots */
static int s_net_vt_ok;

int net_new_c(uint32_t *regs)
{
    if (s_net_vt_ok && regs[R0] == MAIN(NET_VT)) regs[R0] = (uint32_t)(uintptr_t)&s_net_vt[2];
    return 0;
}
#endif

/* module_init, before the net manager exists (0x3d8f84, game start) */
void itembox_init(void)
{
#ifndef GEAR_REFRESH_OFF
    const uint32_t *gu = (const uint32_t *)MAIN(NET_VT - 8);
    for (int k = 0; k < 2 + NET_VT_SLOTS; k++) s_net_vt[k] = gu[k];
    s_net_vt_ok = s_net_vt[2 + 7] == MAIN(NET_UPDATE);
    s_net_vt[2 + 7] = (uint32_t)(uintptr_t)net_update;
    logf("mhgu-de: net manager vtable copy at %x: %s", (uint32_t)(uintptr_t)&s_net_vt[2],
         s_net_vt_ok ? "ok" : "NOT used (GU's slot 7 is not its update: gear sent when the Item Box closes)");
#endif
}

static int gear_received(uint32_t *regs, int prowler)
{
    int m = (int)regs[R2];
    const uint8_t *p = (const uint8_t *)regs[R1];
#ifdef NET_GEAR_LOG
    logf("mhgu-de: net gear: %s data from member %d received (weapon type %u)", prowler ? "Prowler" : "hunter", m,
         prowler ? 15 : p[8 + EQ_WEAPON]);
#endif
#ifndef GEAR_REFRESH_OFF
    gear_refresh(m, p, prowler);
#endif
    (void)m, (void)p, (void)prowler;
    return 0;
}

int net_gear_recv_c(uint32_t *regs) { return gear_received(regs, 0); }
int net_gear_recv_ot_c(uint32_t *regs) { return gear_received(regs, 1); }

#ifdef NET_GEAR_LOG
/* the send: r1 = 1 asks the partner for theirs back, r2 = the member, -1 all (0x227d68) */
int net_gear_send_c(uint32_t *regs)
{
    logf("mhgu-de: net gear: player data sent (reply asked %u, to member %d, village state %u)", regs[R1],
         (int)regs[R2], FIELD(uint32_t, *(uint8_t **)MAIN(VILLAGE), VIL_STATE));
    return 0;
}
#endif

/* The Palico Board from an Item Box point (#91): A (the bottom button) opens it where B opens the box, in the villages
 * and the Gathering Hub, and the top-left prompt gets a second row for it.
 * - The prompt: uUILobbyHud_vt9 0x737120 draws its rows through 0x73768c, only with hud+0x44 bit 0x1000 (0x737704),
 *   the facility's with bit 0x100 and the near point (0x510584: village+0x2c0's record, +0x10 its type). Types 8 and
 *   15 (the box points) take its default case: row 0, button 1, LobbyMsg table[type] = 24 "Item Box". GU's own
 *   two-row prompt (0x737f4c: rows 0 and 1, buttons 1 and 3) moves Target (message 44, button 10, drawn when
 *   0x51030c >= 2) from row 1 to row 4; the second row here does the same, with button 2 (the bottom one: GU's
 *   "Cancel" at the bench) and message 32 "Palico Board", already in every language. Mid hook after 0x73768c
 *   (0x73723c, r4 = the HUD).
 * - The press: the village's input mapper 0x28d1f0 sets the player's action bit 2 for A (pad 0x80), which nothing
 *   reads in the walk states but their roll (0x291ae8, 0x295dd8). The interact dispatcher 0x28dc90 runs before them
 *   each frame (0x28d84c); its entry hook takes the press first, under GU's own conditions for B (village state 1 or
 *   7, the three UI tests), clears the bit and does what GU's Palico Board point does (0x29835c..0x298390). A works
 *   only while the row shows. CHEST_BOARD_OFF turns both off. */
#ifndef CHEST_BOARD_OFF
#define UI           0x1899458u   /* (GOT 0x1838bd8) +0x16c: the open Palico Board */
#define PT_TYPE      0x10         /* a point record's facility type: 8, 15 = an Item Box */
#define PT_KIND      0x11         /* its action kind in 0x297f24: 3, 4 = the box */
#define HUD_FLAGS    0x44         /* 0x737290's: 0x1000 rows drawn, 0x100 a near point */
#define ACT_A        2            /* the player's action bit for A */

typedef uint8_t *(*point_t)(void *village);
typedef int (*ui_test_t)(void *obj);
typedef int (*act_test_t)(void *pl, uint32_t n);
typedef void (*act_clear_t)(void *pl, uint32_t n);
typedef void (*pl_action_t)(void *pl, uint32_t kind, uint32_t id, uint32_t a3);
typedef void (*board_open_t)(void *ui, uint32_t a1, uint32_t a2, uint32_t a3);
typedef uint32_t (*targets_t)(void *village);
typedef void (*hud_row_t)(uint32_t row, uint32_t button, uint32_t a2, uint32_t a3, uint32_t msg);
typedef void *(*layout_t)(void *ui, uint32_t k);

static int s_board_row;      /* the row showed in the HUD's last update */
static int s_board_watch;    /* frames since a board was opened here, until its layouts are logged */

static uint8_t *village(void) { return *(uint8_t **)MAIN(VILLAGE); }

static const uint8_t *box_point(void)
{
    const uint8_t *p = FN(point_t, 0x510584)(village());
    return p && (p[PT_TYPE] == 8 || p[PT_TYPE] == 15) && (p[PT_KIND] == 3 || p[PT_KIND] == 4) ? p : 0;
}

/* test log: whether the board's 25 GUI layouts (0x7456ec, each null-checked) load where it was opened, the Gathering
 * Hub above all */
static void board_watch(void)
{
    uint8_t *b = s_board_watch ? FIELD(uint8_t *, *(uint8_t **)MAIN(UI), 0x16c) : 0;
    if (!b || !FIELD(void *, b, 0x34) || ++s_board_watch < 30) return;
    uint32_t n = 0;
    for (uint32_t k = 0; k < 25; k++) n += FN(layout_t, 0x65cb3c)(b, k) != 0;
    logf("mhgu-de: chest board: %u of the board's 25 layouts loaded", n);
    s_board_watch = 0;
}

int chest_board_row_c(uint32_t *regs)
{
    const uint8_t *hud = (const uint8_t *)regs[R4];
    board_watch();
    s_board_row = (FIELD(uint32_t, hud, HUD_FLAGS) & 0x1100) == 0x1100 && box_point();
    if (!s_board_row) return 0;
    FN(hud_row_t, 0x738da8)(1, 2, 1, 2, 32);
    if (FN(targets_t, 0x51030c)(village()) >= 2) FN(hud_row_t, 0x738da8)(4, 10, 1, 2, 44);
    return 0;
}

int chest_board_press_c(uint32_t *regs)
{
    uint8_t *pl = (uint8_t *)regs[R0], *v = village();
    void *ui = *(void **)MAIN(UI);
    uint32_t st = FIELD(uint32_t, v, VIL_STATE);
    board_watch();
    if (!s_board_row || (st != 1 && st != 7) || !FN(act_test_t, 0x285e2c)(pl, ACT_A)) return 0;
    if (FN(ui_test_t, 0x55efe8)(ui) || FN(ui_test_t, 0x5584a0)(*(void **)MAIN(0x18991a0)) ||
        FN(ui_test_t, 0x1a7f0)(*(void **)MAIN(0x184d750)) || !box_point())
        return 0;
    FN(act_clear_t, 0x285e08)(pl, ACT_A);
    FIELD(uint32_t, pl, 0x14a0) = FIELD(uint32_t, pl, 0xfec);
    FN(pl_action_t, 0x2831e0)(pl, 2, 0x3ef, 0);
    FN(board_open_t, 0x55ea1c)(ui, 0, 0, 0);
    s_board_watch = 1;
    logf("mhgu-de: chest board: opened from an Item Box (village state %u, %s, board %s)", st,
         FIELD(uint8_t, v, 0x3d1) ? "lobby" : "no lobby", FIELD(void *, ui, 0x16c) ? "made" : "REFUSED");
    return 1;
}
#endif
