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

#ifdef NET_GEAR_LOG
/* diagnostic, the full box online (notes/item-box.md): a gear change reaches a partner as a player-data packet,
 * sent by 0x227d68 (r1 = 1 asks the partner for theirs back, r2 = the member, -1 all) and applied by 0x202894
 * (0x2036d0 for a Prowler; r1 = the packet, its equipment at +8, r2 = the member) */
int net_gear_send_c(uint32_t *regs)
{
    logf("mhgu-de: net gear: player data sent (reply asked %u, to member %d)", regs[R1], (int)regs[R2]);
    return 0;
}

static int gear_applied(uint32_t *regs, const char *who)
{
    const uint8_t *eq = (const uint8_t *)regs[R1] + 8;
    logf("mhgu-de: net gear: %s data from member %d applied (weapon type %u)", who, (int)regs[R2], eq[0x4d4]);
    return 0;
}

int net_gear_recv_c(uint32_t *regs) { return gear_applied(regs, "hunter"); }
int net_gear_recv_ot_c(uint32_t *regs) { return gear_applied(regs, "Prowler"); }
#endif
