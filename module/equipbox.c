/* equipbox.c: the Equipment Box at 4000 entries (notes/equip-box.md "Built"). sEquipBox grows in place on every
 * platform (build.py EQUIP_BOX_PAIRS / EQUIP_BOX_BOUNDS: 0x3fbf4 -> 0x78e7c B from cSystem's heap, which GU points at
 * the "Resource" MtScalableAllocator, S: notes); its size calls (build.py EQUIP_SIZE_CALLS) give 2000 + 400 per
 * upgrade / flag where the save keeps entries 2000.. (savefile.c save_equip_big: the platform gate, the character's
 * pair readable), else GU's 1000 + 200. GU's save keeps entries 0..1999; the loader hook lays the pair's 2000.., and
 * My Sets 40..199 (200 in place, build.py MYSET_SHIFT; the set list shows them where the pair is kept). The
 * heap lines say what the heap holds at boot and at each character load; TEST_HEAP_LOG follows its low-water mark
 * through every allocation (the heap keeps no peak of its own, S). */
#include "port.h"
#include "game.h"
#include "util.h"
#include "modsave.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR };

#define DTI_sEquipBox ((MtDTI *)MAIN(0x1856fc8))
#define SIZE 0x78e7cu                  /* the object at 4000 entries and 200 sets (build.py EQUIP_BOX_SIZE) */
#define VT_SCALABLE 0x177e9d4u         /* MtScalableAllocator (ctor 0x152134) */
#define ENTRY(box, k) ((box) + 0x1c + 44u * (k))   /* A: the hunter box, 44 B per entry, +4..+0x27 GU's 36 file bytes */
#define PALICO 0x2af9cu                /* B: the Palico box (GU +0x157dc), 44 B per entry as A */
#define SORTED 0x45248u                /* C: the sort's copies (GU +0x203bc), 44 B per entry as A */
#define SET(box, k) ((box) + 0x3e04c + 136u * (k))   /* My Sets, 200 in place (GU's 40; build.py MYSET_SHIFT) */
#define SET_GU 40u                     /* sets 0..39: GU's file */

typedef void *(*heap_alloc_t)(uint32_t heap, uint32_t size, uint32_t align, uint32_t id);
typedef void (*entry_fn_t)(uint32_t entry);
typedef uint32_t (*box_size_t)(uint32_t box, uint32_t kind);
typedef void (*set_reset_t)(uint32_t box, uint32_t k);
#define entry_clear FN(entry_fn_t, 0xdac14)     /* GU's clear of an entry (the ctor's, the new character's) */
#define entry_loaded FN(entry_fn_t, 0xddd48)    /* GU's loader runs it on each entry once its fields are read */
#define box_size FN(box_size_t, 0x1418e0)       /* (box, kind): 0 = the hunter box's entries (the size calls) */
#define set_reset FN(set_reset_t, 0x147250)     /* GU's reset of set k: the default name (message 148), no piece */

static uint32_t s_heap;                /* sEquipBox's heap, from the boot line on */
#ifdef TEST_HEAP_LOG
static uint32_t s_low = 0xFFFFFFFFu, s_low_largest, s_low_logged = 0xFFFFFFFFu;
#endif

static uint32_t box_global(void) { return *(uint32_t *)MAIN(0x1856fe8); }

struct heap_room { uint32_t bytes, largest, blocks; };

/* a free block's size: header +0x20 = 16-byte units << 1 (setup 0x7bbce0) */
static uint32_t block_bytes(uint32_t blk) { return blk ? (FIELD(uint32_t, blk, 0x20) >> 1) * 16 : 0; }

/* MtScalableAllocator keeps every free block in a list sorted by size (insert 0x7bd288: the tail is the largest,
 * {head, tail, count, units}): one at +0x70, one per manager at +0x80 + 0x80k + 0x50 (+0x498 managers, at most 8) */
static void heap_room(uint32_t h, struct heap_room *r)
{
    r->bytes = FIELD(uint32_t, h, 0x7c) * 16;
    r->blocks = FIELD(uint32_t, h, 0x78);
    r->largest = block_bytes(FIELD(uint32_t, h, 0x74));
    for (uint32_t k = 0, n = FIELD(uint32_t, h, 0x498); k < n && k < 8; k++) {
        uint32_t m = h + 0x80 + 0x80 * k, big = block_bytes(FIELD(uint32_t, m, 0x54));
        r->bytes += FIELD(uint32_t, m, 0x5c) * 16;
        r->blocks += FIELD(uint32_t, m, 0x58);
        if (big > r->largest) r->largest = big;
    }
}

/* MtAllocator's own fields: +4 used, +8 peak used, +0xc total, +0x30 name (its createProperty 0x7aa8dc) */
static void heap_log(const char *when)
{
    struct heap_room r;
    uint32_t h = s_heap, vt = FIELD(uint32_t, h, 0) - MAIN_BASE;
    if (vt != VT_SCALABLE) {
        logf("mhgu-de: heap: %s: \"%s\" (vtable %x) is no MtScalableAllocator: free bytes not read (total %u, used %u, "
             "peak %u)", when, FIELD(const char *, h, 0x30), vt, FIELD(uint32_t, h, 0xc), FIELD(uint32_t, h, 4),
             FIELD(uint32_t, h, 8));
        return;
    }
    heap_room(h, &r);
    logf("mhgu-de: heap: %s: \"%s\" total %u B, free %u B in %u blocks, largest %u B (its own counters: used %u, peak "
         "%u)", when, FIELD(const char *, h, 0x30), FIELD(uint32_t, h, 0xc), r.bytes, r.blocks, r.largest,
         FIELD(uint32_t, h, 4), FIELD(uint32_t, h, 8));
#ifdef TEST_HEAP_LOG
    logf("mhgu-de: heap: %s: TEST_HEAP_LOG low-water so far %u B free (largest then %u B)", when, s_low, s_low_largest);
#endif
}

/* 0x3d9280, the boot's creation of sEquipBox (0x3d8ad4), before its ctor: r0 = 0x140b38's block. 0x140b38 hands
 * the allocator's result on unchecked and the ctor 0x14133c writes through it: a 0 (no room) crashes right after */
int equip_box_boot_c(uint32_t *regs)
{
    MtDTI *dti = DTI_sEquipBox;
    uint32_t h = (uint32_t)get_allocator(dti), vt = FIELD(uint32_t, h, 0);
    s_heap = h;
    if (!regs[R0])
        logf("mhgu-de: heap: boot: sEquipBox's %u B (4000 entries) could NOT be allocated from allocator %u (%x): GU's "
             "constructor writes through a null pointer next (a crash at boot)", SIZE, dti->w[6] >> 23 & 63, h);
    else
        logf("mhgu-de: heap: boot: sEquipBox at %x (%u B, 4000 entries) from allocator %u (%x, vtable %x)", regs[R0],
             SIZE, dti->w[6] >> 23 & 63, h, vt - MAIN_BASE);
    heap_log("boot");
    return 0;
}

/* savefile.c's pair buffers, from sEquipBox's own heap (0 = no room): kept until the game closes */
void *equipbox_alloc(uint32_t size)
{
    MtDTI *dti = DTI_sEquipBox;
    uint32_t h = (uint32_t)get_allocator(dti);
    return FIELD(heap_alloc_t, FIELD(uint32_t, h, 0), 0x20)(h, size, 16, dti->w[7]);
}

/* every size call's trampoline (build.py equip_size_asm), right after GU's 0x525878(sUserInfo) = p: mult is the caller's
 * multiplier, 200 = the hunter box (100 = the Palico box at a shared call). The caller then makes 1000 + 200 x (r +
 * f); r = 5 + 2p + f gives 2000 + 400 x (p + f) */
uint32_t equip_size_c(uint32_t p, uint32_t info, uint32_t mult)
{
    if (mult != 200 || !save_equip_big()) return p;
    uint32_t f = FIELD(uint32_t, info, 0x958);
    return 5 + 2 * p + (f >> 21 & 1) + (f >> 22 & 1);
}

/* 0x14b0b0(box, stream) entry, inside a character's parse (0x3e77b0: after sUserInfo's loader, before sPlayer's,
 * which looks the worn gear up in the box): GU's loader reads entries 0..1999 next and never touches the rest, which
 * still hold the last character's. Each of 2000..3999 is cleared (GU's clear), gets the pair's 36 bytes in GU's
 * loader's fields (2, 2, 2, 6, 24 B at +4; the vtable and +0x28 stay) and GU's per-entry step, as its loader does */
int equip_box_load_c(uint32_t *regs)
{
    static const uint8_t field[5] = { 2, 2, 2, 6, 24 };
    const uint8_t *m = save_parsed_eq();
    uint32_t box = regs[R0], n = 0, last = 0;
    for (uint32_t k = 0; k < MS_EQ_N; k++) {
        uint32_t e = ENTRY(box, MS_EQ_N + k), o = 0, any = 0;
        entry_clear(e);
        for (uint32_t f = 0; f < 5; f++)
            for (uint32_t i = 0; i < field[f]; i++, o++) {
                uint8_t b = m ? m[36 * k + o] : 0;
                FIELD(uint8_t, e, 4 + o) = b;
                any |= b;
            }
        entry_loaded(e);
        if (any) n++, last = MS_EQ_N + k;
    }
    /* My Sets 40..199, which GU's loader never touches either: the pair's as stored (sEquipBox's layout), a set it
     * does not store GU's default */
    uint32_t sets = 0;
    for (uint32_t k = 0; k < MS_EQ_SET_N; k++) {
        const uint8_t *v = m ? m + MS_EQ_BYTES + MS_EQ_SET * k : 0;
        uint32_t any = 0;
        for (uint32_t i = 0; v && i < MS_EQ_SET; i++) any |= v[i];
        if (!any) {
            set_reset(box, SET_GU + k);
            continue;
        }
        for (uint32_t i = 0; i < MS_EQ_SET; i++) FIELD(uint8_t, SET(box, SET_GU + k), i) = v[i];
        sets++;
    }
    logf("mhgu-de: equip box: entries %u..%u cleared, %u laid from the pair%s (last %u); My Sets %u..%u: %u from the "
         "pair, the rest GU's default", MS_EQ_N, 2 * MS_EQ_N - 1, n, m ? "" : " (none merged)", last, SET_GU,
         SET_GU + MS_EQ_SET_N - 1, sets);
    return 0;
}

/* the hunter set list's setup 0x714be4 (from 0x713db8), after its `mov r1, #40` (0x714c38): the cursor's count of
 * sets, from which 0x553a74 computes the pages (8 rows each). 200 (25 pages) where the pair keeps sets 40..199, else
 * GU's 40: a Switch, a blocked pair (savefile.c save_equip_big) */
int myset_count_c(uint32_t *regs)
{
    regs[R1] = save_equip_big() ? SET_GU + MS_EQ_SET_N : SET_GU;
    return 0;
}

/* The hunter box (kind 0) or the Palico box (kind 1): an entry is empty when the low 5 bits of its +4 byte are 0.
 * GU's two scans below recompute the size on every entry (the hunter box's through equip_size_c's trampoline); once
 * the box's patched words put them in MHGU Recomp's interpreter, 0x142a38 cost ~250000 instructions a call at 4000
 * entries, many times a second in the smithy (2026-12-08). Both are replaced with the size read once. */
static uint32_t entry_first(uint32_t box, uint32_t kind) { return kind ? box + PALICO : ENTRY(box, 0); }

/* 0x142a38(box, kind): the empty entries, 0 for any other kind */
int equip_box_empty_c(uint32_t *regs)
{
    uint32_t box = regs[R0], kind = regs[R1], n = 0;
    if (kind <= 1)
        for (uint32_t k = 0, size = box_size(box, kind), e = entry_first(box, kind); k < size; k++, e += 44)
            n += !(FIELD(uint8_t, e, 4) & 31);
    regs[R0] = n & 0xffff;
    return 1;
}

/* 0x142938(box, kind): the first empty entry, 0xffff for none or any other kind */
int equip_box_first_empty_c(uint32_t *regs)
{
    uint32_t box = regs[R0], kind = regs[R1], k = 0xffff;
    if (kind <= 1) {
        uint32_t size = box_size(box, kind), e = entry_first(box, kind);
        for (k = 0; k < size && FIELD(uint8_t, e + 44 * k, 4) & 31; k++) {}
        if (k == size) k = 0xffff;
    }
    regs[R0] = k & 0xffff;
    return 1;
}

/* The Melding Pot's list builder 0x6e0c44 (uUIAlchemy vt10's): its loop 0x6e0fac..0x6e1324 walks every hunter-box
 * entry (r5, below the size r4), A's when its 4th argument (sp+0x1c, r10) is set (0x143894), else C's, sorted by the
 * 0x14935c call before it, and does nothing for an entry whose type (+4 & 31) is not 6: no store, no call, only the
 * fetch (0x143894 / 0x143994, both reads). The box's patched words put the builder in MHGU Recomp's interpreter, at
 * ~450000 instructions a call at 4000 entries, 24 calls a second while its list scrolls (2026-12-08). The hook at
 * the loop's head moves r5 on to the next type-6 entry; with none left, r5 = the size - 1 and the loop's increment
 * at 0x6e1324 ends it. The trampoline's frame: GU's sp is regs + 8 words. */
int alchemy_skip_c(uint32_t *regs)
{
    uint32_t size = regs[R4], k = regs[R5], box = box_global();
    uint32_t base = FIELD(uint32_t, regs + 8, 0x1c) ? ENTRY(box, 0) : box + SORTED;
    while (k < size && (FIELD(uint16_t, base + 44 * k, 4) & 31) != 6) k++;
    if (k < size) {
        regs[R5] = k;
        return 0;
    }
    regs[R5] = size - 1;
    return 1;
}

/* a pack (savefile.c): the pair's payload of the live box, entries 2000..3999 in GU's file layout (36 B each), then
 * My Sets 40..199 as they are */
void equipbox_live(uint8_t *out)
{
    uint32_t box = box_global();
    for (uint32_t k = 0; k < MS_EQ_N; k++)
        for (uint32_t o = 0; o < 36; o++) out[36 * k + o] = FIELD(uint8_t, ENTRY(box, MS_EQ_N + k), 4 + o);
    for (uint32_t i = 0; i < MS_EQ_SET_BYTES; i++) out[MS_EQ_BYTES + i] = FIELD(uint8_t, SET(box, SET_GU), i);
}

/* after a character's parse (savefile.c save_parsed_c, sUserInfo loaded): the box and the heap */
uint32_t equipbox_loaded(void)
{
    uint32_t box = box_global(), size = box_size(box, 0), held = 0, past = 0, beyond = 0, trees = 0;
#ifdef TEST_EQUIP_FILL
    /* test: every empty entry below the size gets a copy of the first piece of the box (36 B, GU's per-entry step) */
    uint32_t src = 0, filled = 0, filled_past = 0;
    for (uint32_t k = 0; k < 2 * MS_EQ_N && !src; k++)
        if (FIELD(uint16_t, ENTRY(box, k), 4) & 0x1f) src = ENTRY(box, k);
    for (uint32_t k = 0; src && k < size && k < 2 * MS_EQ_N; k++) {
        uint32_t e = ENTRY(box, k);
        if (FIELD(uint16_t, e, 4) & 0x1f) continue;
        for (uint32_t o = 4; o < 40; o++) FIELD(uint8_t, e, o) = FIELD(uint8_t, src, o);
        entry_loaded(e);
        filled++;
        filled_past += k >= MS_EQ_N;
    }
    logf("mhgu-de: equip box: TEST_EQUIP_FILL: %u empty entries filled with a copy of entry %u, %u of them past %u",
         filled, src ? (src - ENTRY(box, 0)) / 44 : 0, filled_past, MS_EQ_N - 1);
#endif
    for (uint32_t k = 0; k < 2 * MS_EQ_N; k++) {
        if (!(FIELD(uint16_t, ENTRY(box, k), 4) & 0x1f)) continue;
        held++;
        past += k >= MS_EQ_N;
        beyond += k >= size;
        if (gear_tree_entry(ENTRY(box, k))) {
            entry_loaded(ENTRY(box, k));
            trees++;
        }
    }
    logf("mhgu-de: equip box: %u entries (%u pages), %u held, %u past %u, %u past the size", size, (size + 99) / 100,
         held, past, MS_EQ_N - 1, beyond);
    if (trees) logf("mhgu-de: equip box: %u weapon(s) from a save made before the trees now their tree's level", trees);
    if (s_heap) heap_log("character loaded");
    return trees;
}

#ifdef TEST_HEAP_LOG
/* 0x7bc00c, MtScalableAllocator's allocation (vtable +0x24, behind +0x1c / +0x20): the heap's state before each
 * allocation, a line per new 4 MiB of depth (the exact mark goes into the character-load line). The other entry,
 * +0x44 (0x7bc1ec, a given manager), is not sampled */
int heap_alloc_c(uint32_t *regs)
{
    struct heap_room r;
    if (!s_heap || regs[R0] != s_heap) return 0;
    heap_room(s_heap, &r);
    if (r.bytes >= s_low) return 0;
    s_low = r.bytes;
    s_low_largest = r.largest;
    if (s_low + (4u << 20) <= s_low_logged) {
        s_low_logged = s_low;
        logf("mhgu-de: heap: TEST_HEAP_LOG new low-water %u B free (largest %u B)", s_low, s_low_largest);
    }
    return 0;
}
#endif
