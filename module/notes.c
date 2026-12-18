/* Ported monsters in the Hunter's Notes large-monster list (data file section NOTE; the two texts per entry are a
 * TXTA append of HN_MonsterListMsg, gear.c). The three GU tables (list 0x162d9f0 16 B, unlock conditions 0x162d1f8
 * 8 B {u32 value, u8 kind}, display order 0x1631ef4 u32) are copied from GU's own at module_init with one more entry
 * per ported monster (allocations.toml notes_entry, consecutive from 123; companions have none): the list through
 * data word 0x183ec4c
 * (main.c), the other two through literal patches, the 123-entry loop bounds patched (build.py LIT_PATCHES /
 * WORD_PATCHES; two loops are unrolled by two and read one record past the end: a padding record follows).
 * Until its data file is read, a monster's entry is a padding record
 * (em 0xffff, type 0xff: no lookup matches it) listed last; notes_data_loaded fills it and moves it after its anchor
 * entry. The data applies whether the monster is installed or not (port.h): its quests unlock the entry.
 *
 * No ported entry has a save bit (end of this file): its state is computed from what the save already holds (a quest
 * of the monster cleared), so nothing is written for it and a save that loses the mod holds no trace of it. */
#include <stdint.h>
#include "util.h"
#include "game.h"
#include "port.h"

#define GU_LIST    0x162d9f0u
#define GU_UNLOCK  0x162d1f8u
#define GU_ORDER   0x1631ef4u
#define GU_COUNT   123
#define NOTES_COUNT (GU_COUNT + (int)PORT_NOTES_COUNT)
#define NOTES_WITH_ENTRY 4                 /* unlock kind (ours, GU's are 0..3): open while entry `value` is (a small
                                            * port has no quests of its own: Delex opens with Dah'ren Mohran, whose
                                            * quests all spawn it; tools/notes4u.py UNLOCK_WITH_ENTRY) */

uint8_t notes_list[(NOTES_COUNT + 1) * 16] __attribute__((aligned(4)));   /* + the padding record */
uint8_t notes_unlock[NOTES_COUNT * 8] __attribute__((aligned(4)));
uint32_t notes_order[NOTES_COUNT];

static void padding(uint8_t *r)            /* u32 0, u16 em 0xffff, u8 type 0xff, u8 0xff, 8 x 0 */
{
    for (int i = 0; i < 16; i++) r[i] = 0;
    FIELD(uint16_t, r, 4) = 0xffff;
    r[6] = r[7] = 0xff;
}

void notes_init(void)
{
    const uint8_t *list = (const uint8_t *)MAIN(GU_LIST), *unl = (const uint8_t *)MAIN(GU_UNLOCK);
    for (int i = 0; i < GU_COUNT * 16; i++) notes_list[i] = list[i];
    for (int i = 0; i < GU_COUNT * 8; i++) notes_unlock[i] = unl[i];
    for (int i = 0; i < GU_COUNT; i++) notes_order[i] = ((const uint32_t *)MAIN(GU_ORDER))[i];
    for (int m = 0; m < PORT_N; m++) {
        uint32_t e = port_monsters[m].notes_entry;
        if (!e) continue;
        padding(notes_list + 16 * e);
        /* never read: GU reads unlock records only in 0x554da4, whose two loops stop before entry 123 */
        FIELD(uint32_t, notes_unlock, 8 * e) = port_monsters[m].quests[0];
        notes_unlock[8 * e + 4] = 2;
        notes_order[e] = e;
    }
    padding(notes_list + 16 * NOTES_COUNT);
}

/* NOTE: u8 list record[16], u8 unlock record[8], u32 the entry it is listed after (port.c, once per monster) */
void notes_data_loaded(int m)
{
    uint32_t size, e = port_monsters[m].notes_entry, k, at = NOTES_COUNT;
    const uint8_t *s = port_section(m, "NOTE", 0, &size);
    if (!s || size < 28 || e < GU_COUNT || e >= NOTES_COUNT) return;
    for (int i = 0; i < 16; i++) notes_list[16 * e + i] = s[i];
    for (int i = 0; i < 8; i++) notes_unlock[8 * e + i] = s[16 + i];
    for (k = 0; k < NOTES_COUNT && notes_order[k] != e; k++) ;
    for (; k + 1 < NOTES_COUNT; k++) notes_order[k] = notes_order[k + 1];     /* take it out (it was last) */
    for (k = 0; k + 1 < NOTES_COUNT; k++)
        if (notes_order[k] == PORT_U32(s, 24)) at = k + 1;
    if (at > NOTES_COUNT - 1) at = NOTES_COUNT - 1;
    for (k = NOTES_COUNT - 1; k > at; k--) notes_order[k] = notes_order[k - 1];
    notes_order[at] = e;
    logf("mhgu-de: hunter's notes entry %u = %s (em %x), listed at %u after entry %u", e, port_monsters[m].name,
         FIELD(uint16_t, notes_list + 16 * e, 4), at, PORT_U32(s, 24));
}

enum { R0, R1, R2, R3, R4, R5, R12, LR };

/* The ported entries (123..), none with a save bit. Every use of an entry's bit, C (all 13 code sites loading 0x35b0,
 * 7 of 0x35c0):
 * - S+0x35b0 unlocked, S+0x35c0 NEW, 16 bytes each, then S+0x35d0 (another list's map): an entry >= 128 would read and
 *   write those. The two talk loops (condition 44 0x245848, action 6 0x247ae4, the only writers of S+0x35b0) stop at
 *   GU's 123 entries, so a ported entry is never "due" and never set. Entries 123..127 once had bits 123..127, set by
 *   action 6 only, from the unlock record: its kind 2 is an event quest cleared (0x554da4's jump table 0x554de0:
 *   kind 1 -> questCleared, kind 2 -> 0x3d7e90; C), never true for our quests, so those entries stayed hidden (test
 *   log: entry 125's quest 10790 cleared, the entry not listed).
 * - list screen 0x5b0b48: visible 0x5b0bbc (hook below), its NEW mark 0x5b0a38 (below), the mark cleared on selection
 *   0x5b0ad4 (below, the write is skipped).
 * - 0x524728(S, em ID), one caller 0x161e28: below. 0x524660 stops at em IDs above 56, ours are higher. The other
 *   readers (0x5565xx, 0x55686c) take fixed GU entries.
 * Unlocked = any quest of the monster cleared (the cleared map S+0x42c, written by GU for every quest), its guest_in
 * quests too (another monster's quests it is a boss of), as the entry would be after talking to the NPC; no NEW mark.
 * A guest_in quest of another package (port.h guest_other: an intruder slot, Tidal Najarala in Red Khezu's 11259,
 * Desert Seltas in Purple Gypceros' 11142) counts only once the guest has spawned in it: an intruder may never come,
 * and without its package the slot brings GU's stand-in. The spawn (main.c em_create_c, the factory call 0x4ebcc
 * after the stand-in swap: the guest's own ID; S: the factory runs when a monster enters the quest, an intruder's when
 * GU's scheduler spawns its slot, 0x3a17ac in state 6, not traced down to the factory) sets bit k
 * (its guest_in index) under GUEST_KEY in the mod's store (save.c save_bits_set, saved with the character); the
 * entry then opens with the quest cleared, in any run, and stays open as one of its own quests' would. The same
 * package's guests (Desert Seltas in his Queen's quests, always a target there) keep the plain rule of core 3.2.0.
 * GU itself opens no entry by a meeting: its unlock records (0x162d1f8, kinds of 0x554da4: 0 a story flag bit, 1 a
 * quest cleared, 2 an event quest cleared, 3 two quests / flags) name progress only, its intruders' too (Deviljho's
 * entry 70: quest 601 cleared; C), so this rule is ours (a guest has no progress quest of its
 * own in a quest of another package). Nothing else here writes.
 * In a quest GU's quest list [[0x188ad90]+0xb4] is not loaded (S: the Monster List showed no ported entry in a quest,
 * all of them in the village), and questCleared 0x523da4, which looks the quest's index up there (from index 1; not
 * found: index 0), then reads bit 0. The list's order is fixed (GU's quest_group file, then quest.c's appended block,
 * placeholders keeping every index; tools/modsave.py quest_bits relies on it too), so each quest's index is kept from
 * the first parse (notes_quest_list) and its bit read as 0x523e24 does: S+0x42c byte i / 8, bit i % 8. */
#define NOTES_ZERO_WORD 79u                /* (S+0x36fc - S+0x35c0) / 4: a word of the reserved block's free part
                                            * (+0x3694..+0x36ff: past the save link record, modsave.h MS_LINK_N, and
                                            * before items.c's bits at +0x3700), never written (notes/save-store.md);
                                            * read as "no NEW mark" */

/* the store key of a guest's spawn bits: no em ID (GU's reach 0x106a, the ports' 0x0fff, module/build.py asserts) and
 * none of gear.c's 0xf001.. */
#define GUEST_KEY(m) (0xe000u | port_monsters[m].em_id)
int save_bits_get(uint32_t key, uint32_t bit);
void save_bits_set(uint32_t key, uint32_t bit);

static int guest_counts(int m, int k)      /* guest_in[k], cleared, opens m's entry */
{
    if (port_monsters[m].guest_other >> k & 1) return save_bits_get(GUEST_KEY(m), (uint32_t)k);   /* it spawned */
    return 1;                              /* the same package's: a target there (core 3.2.0's rule, unchanged) */
}

/* main.c em_create_c: monster m spawned; in a quest of another package that it is a guest of, its bit is kept */
void notes_guest_spawned(int m)
{
    uint32_t q = port_quest_id();
    int k = port_guest_index(m, q);
    if (k < 0 || !(port_monsters[m].guest_other >> k & 1) || save_bits_get(GUEST_KEY(m), (uint32_t)k)) return;
    save_bits_set(GUEST_KEY(m), (uint32_t)k);
    logf("mhgu-de: hunter's notes: %s spawned as a guest of quest %u (store key %x bit %d): the quest opens its entry",
         port_monsters[m].name, q, GUEST_KEY(m), k);
}

/* list index of quests[k] (k < PORT_QUESTS) / guest_in[k - PORT_QUESTS] of port monster m; 0 = not in the list
 * (a quest_slots monster not installed: its quests stay DUMMY), as GU's lookup takes index 0 for none */
static uint16_t s_qidx[PORT_N][2 * PORT_QUESTS];
static int s_indexed;

static uint32_t notes_quest(int m, int k)
{
    return k < PORT_QUESTS ? port_monsters[m].quests[k] : port_monsters[m].guest_in[k - PORT_QUESTS];
}

/* quest.c quest_group_append_c: list grp parsed, appended and renamed. Once: every parse gives the same order. */
void notes_quest_list(uint32_t grp)
{
    uint32_t n = FIELD(uint32_t, grp, 0x64), e = FIELD(uint32_t, grp, 0x6c), found = 0;
    if (s_indexed || !n || !e) return;
    s_indexed = 1;
    for (int m = 0; m < PORT_N; m++)
        for (int k = 0; port_monsters[m].notes_entry && k < 2 * PORT_QUESTS; k++) {
            uint32_t q = notes_quest(m, k), i;
            if (!q) continue;
            for (i = 1; i < n && *(volatile uint32_t *)(uintptr_t)(e + 12 * i + 4) != q; i++) ;
            if (i < n) s_qidx[m][k] = (uint16_t)i, found++;
        }
    logf("mhgu-de: hunter's notes: %u ported quests found in the quest list (%u entries)", found, n);
}

static int notes_cleared(uint8_t *save, int m, int k, uint32_t *idx)
{
    uint32_t i = *idx = s_qidx[m][k];
    if (!i) return questCleared(save + 0x42c, notes_quest(m, k));
    return save[0x42c + i / 8] >> (i % 8) & 1;
}

static int notes_live(uint32_t e)
{
    /* 0 not seen, else 1 + open + 2 * list loaded: logged when it changes (a test shows each entry in the village
     * and in a quest) */
    static uint8_t s_state[PORT_NOTES_COUNT + 1];
    static uint32_t s_logged;
    uint8_t *save = *(uint8_t **)MAIN(0x1897f78);
    uint32_t q = 0, idx = 0, mgr = *(volatile uint32_t *)MAIN(0x188ad90u);
    int open = 0, list = mgr && FIELD(uint32_t, mgr, 0xb4);
    if (!save) return 0;
    if (notes_unlock[8 * e + 4] == NOTES_WITH_ENTRY) open = notes_live(FIELD(uint32_t, notes_unlock, 8 * e));
    for (int m = 0; m < PORT_N && !open; m++) {
        if (port_monsters[m].notes_entry != e) continue;
        for (int k = 0; k < 2 * PORT_QUESTS && !open; k++)
            if ((q = notes_quest(m, k)))
                open = notes_cleared(save, m, k, &idx) && (k < PORT_QUESTS || guest_counts(m, k - PORT_QUESTS));
    }
    if (s_state[e - GU_COUNT] != 1 + open + 2 * list && s_logged++ < 64)
        logf("mhgu-de: hunter's notes: entry %u open %d (last quest read %u, list index %u; in quest %u, quest list %s)",
             e, open, q, idx, port_quest_id(), list ? "loaded" : "absent");
    s_state[e - GU_COUNT] = (uint8_t)(1 + open + 2 * list);
    return open;
}

int notes_list_visible_c(uint32_t *regs)   /* 0x5b0bd4: r0 = the map word, r5 = position in the display order */
{
    uint32_t e = notes_order[regs[R5]];
    if (e >= GU_COUNT) regs[R0] = notes_live(e) ? ~0u : 0u;
    return 0;
}

int notes_list_new_c(uint32_t *regs)       /* 0x5b0a44: r0 = entry, r1 = its word index in S+0x35c0 */
{
    if (regs[R0] >= GU_COUNT) regs[R1] = NOTES_ZERO_WORD;
    return 0;
}

int notes_new_clear_c(uint32_t *regs)      /* 0x5b0ad4: r0 = entry; nonzero: past the write (MID_EXIT 0x5b0af4) */
{
    return regs[R0] >= GU_COUNT;
}

int notes_em_unlocked_c(uint32_t *regs)    /* 0x524770: r12 = entry; nonzero: returns regs[R0] (MID_EXIT bx lr) */
{
    if (regs[R12] < GU_COUNT) return 0;
    regs[R0] = (uint32_t)notes_live(regs[R12]);
    return 1;
}
