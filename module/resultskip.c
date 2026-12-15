/* resultskip.c: + (pad 0x8) on a quest result page sends every reward to the Item Box, sells what does not fit and
 * runs the remaining result pages through at once, back to the hub.
 *
 * uUIResult (vtable 0x175332c, 19 slots) is the result screen; its update, slot 9 (0x384848), runs page +0x3c
 * (2..5 the reward lists, 6 the second list of items and equipment, 7..0x11 the other pages, 0x12 the last one,
 * which sets the done flag +0x54; 0x13 the fade between two) in sub-state +0x44. Every page ends itself when its
 * timer +0x154 reaches 0: the reward lists sell what is left (0x38a408, 0x38a7cc: zenny through 0x523150), the
 * others move on, page 0x10 (0x38669c) applying the hunter's progress on its way. So the skip keeps that timer at 0
 * and lets GU's own code run every page, after giving each list to the box through GU's own "send to box" calls.
 * Each page still shows for a frame and its fade (0x3f856c / 0x3f8534). The constructor 0x3839bc gets a copy of the
 * vtable at its vptr store 0x3839e4 (r0 = GU's vptr), as itembox.c's net manager: the update itself is not patched,
 * so MHGU Recomp keeps it compiled; only the constructor (once per quest) runs in its interpreter. */
#include "game.h"
#include "util.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR };

#define RESULT_VT     0x175332cu
#define RESULT_SLOTS  19
#define RESULT_UPDATE 0x384848u
#define PAD           0x188c670u   /* +0x6bfc pressed this frame */
#define PAD_TRIG      0x6bfc
#define BTN_OK        0x2000
#define BTN_PLUS      0x0008       /* MT Framework's START bit in GU's pad word (strong: its layout fits every bit GU
                                    * reads, d-pad 0x10..0x80, confirm 0x2000, back 0x4000) */
#define ITEM_DATA     0x18583a8u   /* rItemData manager pointer (GOT 0x1838bd0) */
#define ITEM_BOX      0x1858438u   /* sItemBox pointer (GOT 0x183a81c) */
#define EQUIP_BOX     0x1856fe8u   /* the Equipment Box pointer (GOT 0x1839394) */

#define PAGE          0x3c
#define SUB           0x44
#define PAGE2_LIST    0x4c         /* the list page 2 shows (0, 4 or 5: all the list at +0x5c) */
#define TIMER         0x154        /* float, frames */
#define P6_LIST       0x7c         /* page 6: 0x34-byte entries, +0 kind (1 item, 2 equipment), +4 {id, count}, +8 gear */
#define P6_COUNT      0x80
#define PAGE_LAST     0x12

typedef void (*update_t)(void *ui);
typedef const uint8_t *(*item_record_t)(void *mgr, uint32_t id);   /* 0x194228 */
typedef int (*box_room_t)(void *box, uint32_t id);                 /* 0x199390: 0 = no room for id */
typedef uint32_t (*to_box_t)(void *ui, int16_t *entry);            /* 0x38a2dc: GU's "send to box", count left in */
typedef uint32_t (*equip_add_t)(void *box, uint32_t a, void *gear); /* 0x143160: 0xffff = box full */

static uint32_t s_vt[2 + RESULT_SLOTS];   /* offset-to-top, RTTI, the slots */
static int s_vt_ok;
static void *s_ui;                        /* the result screen being skipped, 0 = none */
static uint32_t s_page;                   /* the last page whose list went to the box */
static int s_p6;                          /* page 6: 0 list not received, 1 A given, 2 sent to the box */

static const uint8_t *item_record(uint32_t id) { return FN(item_record_t, 0x194228)(*(void **)MAIN(ITEM_DATA), id); }

/* reward lists by GU's own selector (0x388ee8): 0, 4, 5 -> +0x5c, 1 -> +0x64, 2 -> +0x6c, 3 -> +0x74 */
static void reward_list(uint8_t *ui, uint32_t page)
{
    uint32_t l = page == 2 ? FIELD(uint32_t, ui, PAGE2_LIST) : page - 2;
    uint32_t off = l == 1 ? 0x64 : l == 2 ? 0x6c : l == 3 ? 0x74 : 0x5c;
    int16_t *e = FIELD(int16_t *, ui, off);
    uint32_t n = FIELD(uint32_t, ui, off + 4), sent = 0, left = 0;
    void *box = *(void **)MAIN(ITEM_BOX);
    for (uint32_t i = 0; i < n; i++, e += 2) {
        if (!e[0]) continue;
        const uint8_t *rec = item_record((uint16_t)e[0]);
        if (!rec || rec[0x16]) continue;   /* not a box item: the list's own end passes it on (0x3c6c6c) */
        /* checked first: 0x38a2dc plays the error sound for every item the box refuses */
        if (FN(box_room_t, 0x199390)(box, (uint16_t)e[0])) FN(to_box_t, 0x38a2dc)(ui, e);
        if (e[0]) left++; else sent++;
    }
    logf("mhgu-de: result skip: page %u (list %u): %u to the box, %u left to sell", page, l, sent, left);
}

/* page 6 once received (sub-state 4), as its A on an entry (0x3850b0 case 5) */
static void page6_list(uint8_t *ui)
{
    uint8_t *e = FIELD(uint8_t *, ui, P6_LIST);
    uint32_t n = FIELD(uint32_t, ui, P6_COUNT), sent = 0, left = 0;
    void *box = *(void **)MAIN(ITEM_BOX), *eq = *(void **)MAIN(EQUIP_BOX);
    for (uint32_t i = 0; i < n; i++, e += 0x34) {
        uint32_t *kind = (uint32_t *)e;
        int16_t *it = (int16_t *)(e + 4);
        if (!*kind) continue;
        if (*kind == 2) {
            if ((FN(equip_add_t, 0x143160)(eq, 0, e + 8) & 0xffff) != 0xffff) *kind = 0;
        } else if (*kind == 1 && it[0]) {
            const uint8_t *rec = item_record((uint16_t)it[0]);
            if (rec && !rec[0x12] && FN(box_room_t, 0x199390)(box, (uint16_t)it[0])) {
                FN(to_box_t, 0x38a2dc)(ui, it);
                if (it[1] == 0) *kind = 0;
            }
        }
        if (*kind) left++; else sent++;
    }
    logf("mhgu-de: result skip: page 6: %u to the boxes, %u left to sell", sent, left);
}

static void result_update(void *p)
{
    uint8_t *ui = p, *pad = *(uint8_t **)MAIN(PAD);
    uint32_t page = FIELD(uint32_t, ui, PAGE), sub = FIELD(uint32_t, ui, SUB);
    uint32_t trig = FIELD(uint32_t, pad, PAD_TRIG);

    /* sub-state 2: every page's input state, so no dialog or item grid is left open */
    if (s_ui != ui && (trig & BTN_PLUS) && page >= 2 && page < PAGE_LAST && sub == 2) {
        s_ui = ui, s_page = 0, s_p6 = 0;
        logf("mhgu-de: result skip: + on page %u", page);
    }
    if (s_ui != ui) {
        FN(update_t, RESULT_UPDATE)(ui);
        return;
    }
    if (page >= 2 && page <= 5 && s_page != page) {
        s_page = page;
        reward_list(ui, page);
    }
    if (page == 6 && s_p6 < 2) {
        /* its list is built by the A that opens it (0x38a6a4, the tracked items' bits): given here; its timer stays
         * until the list is in the boxes, as at 0 GU would sell it all unopened */
        if (s_p6 == 0 && sub == 2) {
            FIELD(uint32_t, pad, PAD_TRIG) = trig | BTN_OK;
            FN(update_t, RESULT_UPDATE)(ui);
            FIELD(uint32_t, pad, PAD_TRIG) = trig;
            s_p6 = 1;
            return;
        }
        if (s_p6 == 1 && sub == 4) {
            page6_list(ui);
            s_p6 = 2;
        }
        if (s_p6 < 2) {
            FN(update_t, RESULT_UPDATE)(ui);
            return;
        }
    }
    FIELD(float, ui, TIMER) = 0.0f;
    FN(update_t, RESULT_UPDATE)(ui);
    if (FIELD(uint32_t, ui, PAGE) == PAGE_LAST) {
        s_ui = 0;
        logf("mhgu-de: result skip: done");
    }
}

/* constructor's vptr store */
int result_new_c(uint32_t *regs)
{
    if (s_vt_ok && regs[R0] == MAIN(RESULT_VT)) regs[R0] = (uint32_t)(uintptr_t)&s_vt[2];
    return 0;
}

/* module_init, before any result screen */
void resultskip_init(void)
{
    const uint32_t *gu = (const uint32_t *)MAIN(RESULT_VT - 8);
    for (int k = 0; k < 2 + RESULT_SLOTS; k++) s_vt[k] = gu[k];
    s_vt_ok = s_vt[2 + 9] == MAIN(RESULT_UPDATE);
    s_vt[2 + 9] = (uint32_t)(uintptr_t)result_update;
    logf("mhgu-de: result screen vtable copy at %x: %s", (uint32_t)(uintptr_t)&s_vt[2],
         s_vt_ok ? "ok" : "NOT used (GU's slot 9 is not its update: + skips nothing)");
}
