/* equipbox.c: the Equipment Box at 4000 entries (notes/equip-box.md). Phase 1a measures the heap sEquipBox comes
 * from: growing the object in place (0x3fbf4 -> 0x73814) takes 212,000 B more from it at boot. sEquipBox has no
 * allocator of its own and takes cSystem's (14, which GU points at 13: the "Resource" MtScalableAllocator, S: notes).
 * The boot line names the heap and tries a block of the grown size next to everything GU holds then; the
 * character-load line shows what is left later. The heap keeps no peak of its own (S), so TEST_HEAP_LOG follows its
 * low-water mark through every allocation. */
#include "port.h"
#include "game.h"
#include "util.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR };

#define DTI_sEquipBox ((MtDTI *)MAIN(0x1856fc8))
#define GU_SIZE 0x3fbf4u
#define GROWN 0x73814u                 /* the object at 4000 entries */
#define VT_SCALABLE 0x177e9d4u         /* MtScalableAllocator (ctor 0x152134) */

typedef void *(*heap_alloc_t)(uint32_t heap, uint32_t size, uint32_t align, uint32_t id);
typedef void (*heap_free_t)(uint32_t heap, void *p);

static uint32_t s_heap;                /* sEquipBox's heap, from the boot line on */
#ifdef TEST_HEAP_LOG
static uint32_t s_low = 0xFFFFFFFFu, s_low_largest, s_low_logged = 0xFFFFFFFFu;
#endif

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

/* 0x3d9284, the boot's creation of sEquipBox (0x3d8ad4, r0 = the object): its heap, and whether a block of the grown
 * size is there now. The allocator returns 0 when nothing fits (0x7bc00c tries every manager) */
int equip_box_boot_c(uint32_t *regs)
{
    MtDTI *dti = DTI_sEquipBox;
    uint32_t h = (uint32_t)get_allocator(dti), vt = FIELD(uint32_t, h, 0);
    void *p = FIELD(heap_alloc_t, vt, 0x20)(h, GROWN, 16, dti->w[7]);
    if (p) FIELD(heap_free_t, vt, 0x34)(h, p);
    s_heap = h;
    logf("mhgu-de: heap: boot: sEquipBox at %x (%u B) from allocator %u (%x, vtable %x); a %u-B block (the object at "
         "4000 entries) %s", regs[R0], GU_SIZE, dti->w[6] >> 23 & 63, h, vt - MAIN_BASE, GROWN,
         p ? "fits next to it" : "does NOT fit");
    heap_log("boot");
    return 0;
}

/* after a character's parse (savefile.c save_parsed_c) */
void equipbox_loaded(void)
{
    if (s_heap) heap_log("character loaded");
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
