/* em092_slots_48.c: uEm092_00's per-frame part slot (GU 130 = 4U uEm046 slot 48 0x833954), the six 4U records (the
 * back outcrops' mining points, 4U 0x82ada4) as GU gathering points, the emd visibility rows and the on-break bits
 * (4U slot 64 0x8335f4, polled). C = read in code, S = strong, G = guess. 4U = MH4U v1.1, GU = MHGU 1.4.
 *
 * Records (4U 0x82ada4, C; called by slot 39 outside the prologue): W+0x7a14 = 0; for r 0..3: the free outcrops
 * i + 1 (i 0..6) with state bit (1 << (i + 1)) clear are listed (bit base 0x1000 and point kinds 5 / 6 instead of
 * 2 / 4 when 0x6b3910(sQuest, quest id) is set = quest id > 62000: never on our quests, S); with more than one free
 * outcrop: idx = list[(u16)(((rnd - 0xfffea819) >> r) * 13) % n] (rnd = 0x2b568c(*0xfb6b7c, 1)); W[r] (s16 at
 * W + 2r) = 0x926044(this, kind 2, 0, 0); if the point exists: its +0x1a = 1, +0x54 (type) = 29, W+0xc+r = idx,
 * state |= 1 << idx. Then W[4] = 0x926044(this, 4, 0, 0) (+0x1a = 1, type 29, W+0x10 = 8) and W[5] =
 * 0x926044(this, 3, 0, 0) (+0x1a = 1, W+0x11 = 9). The state bits 2..128 are the cond-7 rows of groups 8..14 (the
 * back outcrop meshes), so an outcrop shows only where a point was made (C, rows below).
 * 4U 0x926044(this, kind, 0, 0) (C): the em's point record [0x100440c + 16 kind] {u16 table base, u16 gathers, f32
 * radius, .., u8 joint +0xb}: kinds 2..6 {base 0x42c / 0x430 / 0x434 / 0x438 / 0x43c, 2 gathers, 200, joint 255}; no
 * table for the rank -> -1; position = W+0x198 (joint 255), area W+0x14c, height 300 (600 while W+0x1c8 == 2),
 * radius = 0x911cb4 * 200 (x1.5 with W+0x5f8 bit 8), gathers = 2 + 0x68b3f8, type 1 (28 with W+0x1b4 bit 0x800).
 * GU (C, its own creator 0xaba9c with the same shape: speedFactor 0xbe5d4 * radius, x1.5 with this+0x1068 bit 8,
 * height 300, + 0x69bfc carve bonus): the point manager calls of Dalamadur's dala_gather.c (C there). The table:
 * the arc's hagi file of the rank, this+0x7634[0x499a0(1) & 0xff], header at +104: index byte +104 + 4 + 16
 * (= hagi byte 20, GU kind 4 set 1, where hagi_em092.py puts 4U point 2's table) -> list +104 + 26 + 4 * index, the
 * same {u8 chance, u8 count, u16 item} entries as the point lists (closed by 0xff; 0xaba9c -> 0x319358, C).
 * 4U kinds 3 / 4 (records 5 / 4) have their own 4U tables (bases 0x430 / 0x434, C): since 2026-12-10 the arc carries
 * them at hagi bytes 21 / 22 (GU kind 4 sets 2 / 3, hagi_em092.py), so all six records get a point (before: four).
 * Type 29 = GU 2 (mining; Dalamadur's meteor scale, S).
 * Usable flag (4U slot 48 0x8344c4, C): every frame 4U writes point +0x78 of record 4 = (part 6 rank < 2) and of
 * record 5 = !r8, r8 = 1 only in motion 822 and in motion 820 once 0x91ab1c(this, 2, 0, 240, 0) holds (jump table
 * 0x833aa0, cases 0x8341a4 / 0x8341ac). 4U's gather search 0x5b95f0 / test 0x5ab3e0 skip a point whose +0x78 is 1.
 * GU's twin: the gather test 0x319244 refuses a point with +0x70 bit 2 (0x31926c, C), the bit GU's own monsters set /
 * clear on their body points (0xd262c8 / 0xd264f0, 0xd7b5c8, 0xed3db0: find by handle, then orr / and 0xfb, C).
 * Multiplayer: 4U's pick uses its global random; here GU's 0x496f0 (setAction's RNG, dala_shah.c). Each machine
 * makes its own points (no net in either manager, dala_gather.c) and may pick other outcrops (OPEN: 4U the same RNG
 * on each machine, its sync not traced). */
#include "game.h"
#include "util.h"
#include "em092.h"

/* em092_slots.c */
uint32_t *dah_state_word(void *self);
void dah_records_spawn(void *self);
void dah_records_release(void *self);
void dah_vis_apply(void *self);
int em092_slot130(void *self);

#define SL_BRK     0x0a   /* u8 in F_SLOTS: on-break parts done (bit k = part 0 / 1 / 2 / 6 as 1 / 2 / 4 / 8) */
#define SL_ONCE48  0x0c   /* u8 once-logs */
#define SL_CARVE   0x18   /* s16[2] the 11.0 / 13.4 carve points (dah_carve_points), valid below SL_CARVE_N */
#define SL_CARVE_N 0x1c   /* u8 how many of them were made */
#define SLOTS(T, self, off) FIELD(T, self, F_SLOTS + (off))

#define partRank   FN(uint32_t (*)(void *, uint32_t), 0x9d428)   /* [0x94741c] (C) */
#define partSever  FN(uint32_t (*)(void *, uint32_t), 0x9d440)   /* [0x93ef94] (C) */
#define rand16     FN(uint32_t (*)(void), 0x496f0)                /* [0x2b568c(*0xfb6b7c, 1)] (G: any RNG) */
typedef void (*joint_mtx_t)(void *unit, uint32_t joint, float *out);
#define jointMtx   FN(joint_mtx_t, 0xc1660)                       /* [0x930894] (dala_gather.c, C) */
typedef uint32_t (*rank_idx_t)(uint32_t one);
#define hagiRank   FN(rank_idx_t, 0x499a0)                        /* 0xaba9c's rank index (C) */
#define HAGI_RES   0x7634                                         /* this + 4 * rank: the arc's hagi file (C) */

/* GU carve / gather point manager (dala_gather.c, C) */
#define CPT_MGR    (*(uint8_t **)MAIN(0x1889ec0))
#define PT_POS     0x04
#define PT_LIFE    0x40
#define PT_RADIUS  0x44
#define PT_HEIGHT  0x48
#define PT_HANDLE  0x4c
#define PT_MAX     0x4e
#define PT_SURE    0x50
#define PT_FLAGS2  0x56
#define PT_TYPE    0x64
#define PT_USED    0x70   /* u8: bit 2 = not gatherable (GU 0x319244, C) = 4U point +0x78 */
#define PT_BLOCK   4
typedef uint8_t *(*pt_alloc_t)(void *mgr, uint32_t kind);
#define ptAlloc    FN(pt_alloc_t, 0x31b6e0)
typedef void (*pt_set_t)(void *pt, uint32_t v);
#define ptArea     FN(pt_set_t, 0x3191a0)
#define ptIcon     FN(pt_set_t, 0x3191d8)
typedef void (*pt_items_t)(void *pt, const void *table, uint32_t roll_now);
#define ptItems    FN(pt_items_t, 0x319358)
typedef void (*pt_reg_t)(void *mgr, void *pt, uint32_t zero);
#define ptRegister FN(pt_reg_t, 0x31abac)
typedef uint8_t *(*pt_find_t)(void *mgr, int32_t h);
#define ptFind     FN(pt_find_t, 0x31b16c)                        /* the registered list, by handle (C) */
typedef void (*pt_free_t)(void *mgr, void *pt);
#define ptFree     FN(pt_free_t, 0x31aaf4)
typedef uint32_t (*carve_bonus_t)(void *obj);
#define carveBonus FN(carve_bonus_t, 0x69bfc)                     /* [0x68b3f8] (C) */
#define CARVE_OBJ  (*(void **)MAIN(0x1851fe0))

#define REC_IDS(self)  (&DAH_W(int16_t, self, DW_REC_IDS))
#define REC_B(self)    (&DAH_W(uint8_t, self, DW_REC_B))
#define REC_PARTFLAGS  0x3b4
#define LOG_MAX 60
static uint32_t s_log;

/* 4U 0x926044(this, kind, 0, 0) for the em046 kinds 2..4: a GU gathering point, or -1 */
static int32_t point_new(void *self, uint32_t kind)
{
    uint8_t *rec = REC(self);
    uint8_t *mgr = CPT_MGR;
    const uint8_t *items = 0;
    uint32_t rank = hagiRank(1) & 0xff;
    const uint8_t *hagi = rank < 8 ? FIELD(const uint8_t *, self, HAGI_RES + 4 * rank) : 0;
    if (kind >= 2 && kind <= 4 && hagi) {   /* hagi bytes 20 / 21 / 22 (GU kind 4 sets 1..3, hagi_em092.py) */
        uint8_t ix = hagi[104 + 4 + 16 + (kind - 2)];
        if (ix != 0xff) items = hagi + 104 + 26 + 4 * ix;
    }
    uint8_t *p = items && mgr ? ptAlloc(mgr, 0) : 0;
    if (!p) {
        if (++s_log <= LOG_MAX)
            logf("dahport: %x record point kind %u: none (rank %u, hagi %x, list %s, manager %x%s)", (uint32_t)self,
                 kind, rank, (uint32_t)hagi, items ? "found" : "missing", (uint32_t)mgr, items && mgr ? ", full" : "");
        return -1;
    }
    const float *pos = &FIELD(float, rec, REC_POS_X);   /* joint 255: the object position (0x9261bc) */
    ptArea(p, FIELD(uint8_t, self, EN_AREA_B));
    for (int i = 0; i < 3; i++) FIELD(float, p, PT_POS + 4 * i) = pos[i];
    ptIcon(p, 0);
    FIELD(float, p, PT_HEIGHT) = STATE(self) == 2 ? 600.0f : 300.0f;
    float r = speedFactor(self) * 200.0f;
    if (FIELD(uint8_t, self, 0x1068) & 8) r *= 1.5f;
    FIELD(float, p, PT_RADIUS) = r;
    FIELD(uint32_t, p, PT_TYPE) = 2;                  /* 4U 29 (set by 0x82ada4) = GU mining */
    p[PT_FLAGS2] |= 1;
    void *o = CARVE_OBJ;
    uint32_t n = 2 + (o ? carveBonus(o) : 0);
    FIELD(uint16_t, p, PT_MAX) = (uint16_t)n;
    FIELD(uint16_t, p, PT_SURE) = (uint16_t)n;
    ptItems(p, items, 0);
    FIELD(float, p, PT_LIFE) = 0.0f;
    int32_t h = FIELD(int16_t, p, PT_HANDLE);
    ptRegister(mgr, p, 0);
    if (++s_log <= LOG_MAX)
        logf("dahport: %x record point kind %u = %d: radius %d height %d gathers %u area %u rank %u (first item %u)",
             (uint32_t)self, kind, h, (int)r, (int)FIELD(float, p, PT_HEIGHT), n, FIELD(uint8_t, self, EN_AREA_B),
             rank, FIELD(uint16_t, items, 2));
    return h;
}

/* 4U 0x82ada4 (C, header) */
void dah_records_spawn(void *self)
{
    int16_t *ids = REC_IDS(self);
    uint8_t *ix = REC_B(self);
    uint32_t *st = dah_state_word(self);
    for (uint32_t i = 0; i < 6; i++)
        if (ids[i] != -1) { dah_records_release(self); break; }   /* port-only: a second spawn */
    const uint32_t k_main = 2, k_side = 4, bit = 1;   /* quest id <= 62000 (0x6b3910 = 0 on our quests, S) */
    *st = 0;
    for (uint32_t r = 0; r < 4; r++) {
        uint8_t list[8];
        uint32_t n = 0;
        for (uint32_t i = 0; i < 7; i++)
            if (!(*st & (bit << (i + 1)))) list[n++] = (uint8_t)(i + 1);
        if (n <= 1) continue;   /* 0x82ae80: `cmp r4, #1; bls` */
        uint32_t v = (uint16_t)((((uint32_t)rand16() + 88039u) >> r) * 13u);
        uint32_t idx = list[v % n];
        if (idx == 255) continue;
        ids[r] = (int16_t)point_new(self, k_main);
        if (ids[r] == -1) continue;   /* 0x82aefc: no point -> no outcrop */
        ix[r] = (uint8_t)idx;
        *st |= bit << idx;
    }
    ids[4] = (int16_t)point_new(self, k_side);
    if (ids[4] != -1) ix[4] = 8;
    ids[5] = (int16_t)point_new(self, 3);
    if (ids[5] != -1) ix[5] = 9;
    if (++s_log <= LOG_MAX)
        logf("dahport: %x records: outcrops %u %u %u %u, state word %x", (uint32_t)self, ix[0], ix[1], ix[2], ix[3], *st);
}

/* 4U 0x926014 per record (cat 11 in slot 47, 0x82a144) + the object delete */
void dah_records_release(void *self)
{
    int16_t *ids = REC_IDS(self);
    uint8_t *ix = REC_B(self), *mgr = CPT_MGR;
    for (uint32_t i = 0; i < 6; i++) {
        if (ids[i] != -1) {
            uint8_t *p = mgr ? ptFind(mgr, ids[i]) : 0;
            if (p) ptFree(mgr, p);
            if (++s_log <= LOG_MAX) logf("dahport: %x record %u point %d %s", (uint32_t)self, i, ids[i], p ? "freed" : "gone");
        }
        ids[i] = -1;
        ix[i] = 0xff;
    }
}

/* ---- the carcass carve points (4U 0x926044 kinds 0 / 1, C) ----
 * 4U em046's point records 0x100440c (C): kind 0 {table base 180, 4 carves, radius 1000, joint 5}, kind 1 {180, 4,
 * 1300, joint 2}: the body table both. Posted twice in 4U:
 *   - the reaction player's end 0x9197c0 step 0 (0x919c8c): 0x926044(this, 0, flags 1, 0) -> W+0x7a48 when it is -1
 *     and 0x930080 (the death kind) is 0 (C for the call; the gates before it, 0x919a70.., not all traced: S). GU's
 *     reaction player does the same through slot 264 (base 0xac6c4 = its first kind-0 dtbparts carve record ->
 *     0xaba9c(this, record, 1, 0) -> rec+0x5d38, dala_carve.c, C), so it gets em046's record 0 from carve_install;
 *   - the end of 11.0 / 13.4 (0x82a1b0): 0x926044(this, k, flags 5, 0) for k = 0 and 1, results not kept (C):
 *     dah_carve_points below, through GU 0xaba9c(this, k, 1, 0).
 * Flags: 4U bit 0 = y from the ground probe W+0x624 (GU's bit 0, rec+0x5b4, C), bit 2 = height window 600 (0x926230,
 * C); GU's 0xaba9c always takes 300 (0xabc34, C): dah_carve_points sets 600 after it (2026-12-18). Position x / z = the record
 * joint, radius x speedFactor, carves + the carving-skill bonus: the same in both (dala_carve.c / header, C).
 * Lifetime: 4U keeps no handle of the two 11.0 points; here they are freed with the monster object (port-only, so no
 * carvable point is left where the body was). */
typedef struct {
    uint8_t kind, carves;
    uint16_t pad;
    float radius;
    uint8_t b8, joint, b10, b11;
} carve_t;
_Static_assert(sizeof(carve_t) == 12, "carve_t");
#define EN_DTBPARTS 0x75f0
#define DTP_CARVES  0x6c      /* carve records (12 B), u8 count +0x8e (loader 0x5575c, dala_carve.c, C) */
#define DTP_NCARVE  0x8e
#define gu_new    FN(void *(*)(uint32_t), 0x7af3a0)
#define gu_delete FN(void (*)(void *), 0x7af3e4)
typedef int32_t (*carvePoint_t)(void *self, uint32_t record, uint32_t flags, uint32_t part);
#define carvePoint FN(carvePoint_t, 0xaba9c)
#define N_CARVES 2
static const carve_t k_carves[N_CARVES] = {
    {0, 4, 0, 1000.0f, 0, 5, 0, 0},       /* 4U kind 0 */
    {0, 4, 0, 1300.0f, 0, 2, 0, 0},       /* 4U kind 1 */
};

static int carve_same(const carve_t *a, const carve_t *b)
{
    return a->kind == b->kind && a->carves == b->carves && a->radius == b->radius && a->joint == b->joint;
}

/* every frame from slot 130: em046's records into the dtbparts object, once per loaded resource */
static void carve_install(void *self)
{
    static void *s_dtp;
    uint8_t *obj = FIELD(uint8_t *, self, EN_DTBPARTS);
    if (!obj || obj == s_dtp) return;
    s_dtp = obj;
    carve_t *old = FIELD(carve_t *, obj, DTP_CARVES);
    uint32_t n = obj[DTP_NCARVE], ok = n == N_CARVES && old;
    for (uint32_t i = 0; ok && i < N_CARVES; i++) ok = carve_same(&old[i], &k_carves[i]);
    if (ok) return;
    carve_t *mem = gu_new(sizeof k_carves);
    if (!mem) { logf("dahport: carve records: alloc failed"); return; }
    for (uint32_t i = 0; i < N_CARVES; i++) mem[i] = k_carves[i];
    FIELD(carve_t *, obj, DTP_CARVES) = mem;
    obj[DTP_NCARVE] = N_CARVES;
    logf("dahport: carve records: dtbparts %x had %u (first kind %u carves %u radius %d joint %u), now %u", (uint32_t)obj,
         n, n && old ? old[0].kind : 0, n && old ? old[0].carves : 0, n && old ? (int)old[0].radius : 0,
         n && old ? old[0].joint : 0, N_CARVES);
    if (old) gu_delete(old);
}

/* 4U 0x82a1b0 (11.0 / 13.4 motion end): the two points */
void dah_carve_points(void *self)
{
    carve_install(self);
    uint8_t *obj = FIELD(uint8_t *, self, EN_DTBPARTS);
    const carve_t *c = obj ? FIELD(const carve_t *, obj, DTP_CARVES) : 0;
    uint8_t *n = &SLOTS(uint8_t, self, SL_CARVE_N);
    for (uint32_t k = 0; k < N_CARVES; k++) {
        int32_t h = -1;
        if (c && obj[DTP_NCARVE] > k && carve_same(&c[k], &k_carves[k]) && *n < N_CARVES) {
            h = carvePoint(self, k, 1, 0);
            if (h != -1) SLOTS(int16_t, self, SL_CARVE + 2 * (*n)++) = (int16_t)h;
        }
        /* 4U's flag 4: height window 600 (0x926230); GU's 0xaba9c stores 300 at point +0x48 (0xabc34, C): the points
         * lie on the sand under the ship, the deck ~250 above, out of GU's window (community report 2026-12-18: no
         * carving) */
        uint8_t *pt = h != -1 && CPT_MGR ? ptFind(CPT_MGR, h) : 0;
        if (pt) FIELD(float, pt, 0x48) = 600.0f;
        logf("dahport: %x carve point kind %u = %d (records %x count %u), ground y %d, window %d, action %u/%u",
             (uint32_t)self, k, h, (uint32_t)c, obj ? obj[DTP_NCARVE] : 0, (int)FIELD(float, REC(self), 0x5b4),
             pt ? (int)FIELD(float, pt, 0x48) : -1, FIELD(uint8_t, self, EN_ACT_CAT), FIELD(uint8_t, self, EN_ACT_NUM));
    }
}

/* the monster object's delete (em092_slots.c em092_delete_parts) */
void dah_carve_release(void *self)
{
    uint8_t *n = &SLOTS(uint8_t, self, SL_CARVE_N), *mgr = CPT_MGR;
    for (uint32_t i = 0; i < *n && i < N_CARVES; i++) {
        uint8_t *p = mgr ? ptFind(mgr, SLOTS(int16_t, self, SL_CARVE + 2 * i)) : 0;
        if (p) ptFree(mgr, p);
    }
    *n = 0;
}

/* ---- emd visibility rows (em046 emd +0x88, tools/emdata4u.py part_rows, 32 rows; 4U 0x948378 per group, C) ----
 * {group, cond, mode, param}: a group with rows is drawn only if every row passes (mode 0: cond false, 1: true).
 * cond 0 = W+0x7a1a -> rec+0x5d02 (S, dala_parts.c); 1 = W+0x42c & p -> rec+0x3b4 & p (C); 7 = W+0x7a14 & p. */
typedef struct { uint8_t group, cond, mode; uint32_t param; } vis_row;
static const vis_row k_vis[] = {
    {22, 0, 1, 0}, {1, 1, 0, 128}, {15, 1, 1, 128}, {3, 1, 0, 64}, {16, 1, 1, 64}, {102, 1, 0, 256}, {20, 1, 1, 256},
    {24, 1, 0, 256}, {4, 1, 0, 4096}, {18, 1, 1, 4096}, {5, 1, 0, 2048}, {19, 1, 1, 2048}, {2, 1, 0, 32768},
    {17, 1, 1, 32768}, {38, 1, 1, 16}, {37, 1, 1, 32}, {7, 7, 1, 1}, {8, 7, 1, 2}, {9, 7, 1, 4}, {10, 7, 1, 8},
    {11, 7, 1, 16}, {12, 7, 1, 32}, {13, 7, 1, 64}, {14, 7, 1, 128}, {30, 7, 1, 8192}, {31, 7, 1, 16384},
    {32, 7, 1, 32768}, {33, 7, 1, 65536}, {34, 7, 1, 131072}, {35, 7, 1, 262144}, {36, 7, 1, 524288},
    {21, 7, 1, 256},
};

void dah_vis_apply(void *self)
{
    const uint8_t *rec = REC(self);
    uint32_t *bits = &FIELD(uint32_t, self, EN_GROUP_VIS), st = *dah_state_word(self);
    uint32_t pf = FIELD(uint16_t, rec, REC_PARTFLAGS);
    const uint32_t n = sizeof k_vis / sizeof *k_vis;
    for (uint32_t i = 0; i < n;) {
        uint32_t g = k_vis[i].group, show = 1;
        for (; i < n && k_vis[i].group == g; i++) {
            const vis_row *r = &k_vis[i];
            int c = r->cond == 0 ? rec[0x5d02] != 0 : r->cond == 1 ? (pf & r->param) != 0 : (st & r->param) != 0;
            if (r->mode == 0 ? c : !c) show = 0;
        }
        if (show) bits[g >> 5] |= 1u << (g & 31); else bits[g >> 5] &= ~(1u << (g & 31));
    }
}

/* ---- 4U slot 64 0x8335f4 (on break, part): GU has no on-break slot, so the part ranks are polled here, each part
 * once (C for the bits): outside the prologue, part 0 -> W+0x42c |= 0x100 | 0x2000 (4U writes 0x2000 through
 * [this+0xc28], the same W as 0x926044 reads there, S); part 1 with rank -> |= 0x1000; part 2 with rank -> |= 0x800 and
 * each uShell020 [W+0x20] (one iteration) with +0xf2 == 0 gets +0x26c = 0 (em092_shell020.c dah_shell20_break); part 6 rank >= 2 -> |= 0x8000 and |= 0x10 (0x20 with quest id > 62000). Part 0 "broken"
 * here = rank != 0 (G: 4U is told by the break event itself). */
static void break_poll(void *self)
{
    if (dah_prologue()) return;
    uint8_t *done = &SLOTS(uint8_t, self, SL_BRK);
    uint16_t *pf = &FIELD(uint16_t, REC(self), REC_PARTFLAGS);
    uint32_t was = *done;
    if (!(*done & 1) && partRank(self, 0)) { *pf |= 0x100 | 0x2000; *done |= 1; }
    if (!(*done & 2) && partRank(self, 1)) { *pf |= 0x1000; *done |= 2; }
    if (!(*done & 4) && partRank(self, 2)) {
        *pf |= 0x800;
        *done |= 4;
        void *sh = DAH_W(void *, self, DW_SHELL20);   /* one iteration, as 4U's loop */
        if (sh) dah_shell20_break(sh);                /* +0xf2 == 0 -> +0x26c = 0 (em092_shell020.c) */
    }
    if (!(*done & 8) && partRank(self, 6) >= 2) { *pf |= 0x8000 | 0x10; *done |= 8; }
    if (*done != was && ++s_log <= LOG_MAX)
        logf("dahport: %x break bits: parts done %x, part flags %x", (uint32_t)self, *done, *pf);
}

/* ---- 4U 0x8332d8 (slot 48, C): the u32 bit word W+0x420 = GU rec+0x3a8, through the pairs 4U 0x922f9c / 0x92e87c
 * / 0x937150 = GU 0x9ce28 (|=) / 0x9ce40 (&= ~) / 0x9ce0c (= the value 0x71284 reads from the data) (C: the same
 * bodies on W+0x420 / rec+0x3a8). In 7.6 (0x94d788(this, 7, 6)): all bits cleared, then 0x40000 set while the motion
 * is 517 / 529..533 and inside motionCheckB(2, 558, 0); in every other action: reset from the data, and 0x40000
 * cleared in area 1. The prologue part after it (sQuest+0xad64 & 0x800: 0x80000 / 2 in 10.176) never runs here.
 * What GU does with bit 0x40000 is not traced (G); 4U's own monster code sets it the same way. */
#define REC_BITS420 0x3a8
#define bitsSet   FN(void (*)(void *, uint32_t), 0x9ce28)
#define bitsClr   FN(void (*)(void *, uint32_t), 0x9ce40)
#define bitsReset FN(void (*)(void *), 0x9ce0c)
static void body_bits(void *self)
{
    if (FIELD(uint8_t, self, EN_ACT_CAT) == 7 && FIELD(uint8_t, self, EN_ACT_NUM) == 6) {
        bitsClr(self, 0xffffffffu);
        uint32_t m = curMotion(self);
        if ((m == 517 || (m >= 529 && m <= 533)) && motionCheckB(self, 2, 0, 558.0f, 0.0f)) bitsSet(self, 0x40000);
    } else {
        bitsReset(self);
        if (FIELD(uint8_t, self, EN_AREA_B) == 1) bitsClr(self, 0x40000);
    }
}

/* ---- 4U 0x833984..0x834424 (slot 48, C): camera quakes and attack activations per motion, on atFrameB frames
 * (0x94a50c = GU 0xb0a6c) and motionCheckB windows (0x93906c = GU 0xb0a60). Q(j, id) = 0x8315a0(this, joint, id)
 * (dah_8315a0_quake: GU camShakePos 0x49eac at the joint, ground y), QS(id) = 0xbfded0(mgr, id) (dah_bfded0_quake),
 * ATK(s, i) = 0x914dfc(this, s, i, 0) (dah_attack). The rumble windows count W+0x18 up by the frame step (4U this+20 =
 * GU this+28 EN_DT, game.h) and fire when it passes 4.0 (7.0 in 820), then restart it at 0. Motions without an entry
 * do nothing. The motion numbers are 4U's (the arc keeps 4U's motion banks). */
#define AF(f)       atFrameB(self, (float)(f))
#define MCB(a, b)   motionCheckB(self, 3, 0, (float)(a), (float)(b))
#define Q(j, id)    dah_8315a0_quake(self, (j), (id))
#define QS(id)      dah_bfded0_quake(self, (id))
#define ATK(s, i)   dah_attack(self, (s), (i), 0)
static int rumble(void *self, float limit)
{
    float *acc = &DAH_W(float, self, DW_F18);
    *acc += FIELD(float, self, EN_DT);
    if (!(*acc > limit)) return 0;
    *acc = 0.0f;
    return 1;
}

static void quakes(void *self)
{
    switch (curMotion(self)) {
    case 4:
        if (AF(610)) QS(70);
        if (AF(940)) QS(69);
        if (AF(970)) QS(70);
        if (AF(1000)) QS(70);
        break;
    case 51: case 53:
        if (rumble(self, 4.0f)) {
            if (MCB(10, 100)) Q(100, 7);
            if (MCB(530, 630)) Q(100, 7);
            if (MCB(1140, 1240)) Q(100, 7);
        }
        if (AF(10)) Q(100, 4);
        if (AF(530)) Q(100, 4);
        if (AF(1140)) Q(100, 4);
        if (AF(174)) Q(20, 7);
        if (AF(802)) Q(16, 7);
        break;
    case 54:
        if (rumble(self, 4.0f)) {
            if (MCB(2, 42)) Q(16, 7);
            if (MCB(100, 160)) Q(20, 7);
        }
        if (AF(2)) Q(16, 4);
        if (AF(100)) Q(20, 4);
        if (AF(48)) Q(16, 7);
        if (AF(180)) Q(20, 7);
        break;
    case 514: if (AF(300)) QS(9); break;
    case 517: if (AF(52)) QS(2); break;
    case 530:
        if (AF(16)) QS(4);
        if (AF(116)) QS(9);
        break;
    case 531: if (AF(24)) QS(9); break;
    case 532: if (AF(90)) Q(-1, 198); break;
    case 534: if (AF(334)) QS(6); break;
    case 563:
        if (AF(556)) Q(16, 7);
        if (AF(590)) Q(16, 7);
        break;
    case 564:
        if (AF(616)) Q(16, 7);
        if (AF(620)) Q(20, 7);
        if (AF(640)) Q(4, 5);
        break;
    case 565: if (AF(520)) Q(100, 9); break;
    case 770: {
        uint32_t cat = FIELD(uint8_t, self, EN_ACT_CAT), num = FIELD(uint8_t, self, EN_ACT_NUM);
        if (!(cat == 13 && num == 2) && MCB(300, 400)) QS(5);
        break;
    }
    case 773: if (AF(4)) Q(16, 4); break;
    case 818:
        if (AF(202)) Q(16, 7);
        if (AF(468)) Q(20, 7);
        break;
    case 819:
        if (AF(10)) ATK(0, 58);
        if (AF(160)) Q(20, 1);
        if (AF(252)) Q(20, 1);
        break;
    case 820:
        if (AF(230)) { ATK(0, 36); ATK(1, 59); }
        if (MCB(2, 240) && rumble(self, 7.0f)) Q(5, 2);
        if (AF(282)) Q(100, 9);
        break;
    case 821: if (AF(252)) Q(4, 5); break;
    case 823:
        if (AF(10)) ATK(0, 58);
        if (AF(60)) Q(20, 7);
        if (AF(96)) Q(16, 7);
        if (AF(288)) Q(5, 5);
        break;
    case 825:
        if (AF(232)) Q(16, 7);
        if (AF(254)) Q(20, 7);
        break;
    }
}
#undef AF
#undef MCB
#undef Q
#undef QS
#undef ATK

/* ---- slot 48 0x833954 = GU 130 (per frame; base returns 0, result unused: game.h / em089_act.c) ---- */
int em092_slot130(void *self)
{
    /* 0x833970: 0x832d7c = the walk-set choice, ported as em092_walk.c walk_kind() (C there).
     * 0x833978: 0x8332d8 (body_bits below). 0x833980: 0x82affc sets bits 8..13 of [W+0x2ad8]+0x120 from the action /
     * part state; W+0x2ad8 is a uMhDynamicSbc (DTI 0x10b94f0) that 0x9311f0 makes only when the em resource set
     * (0x6850f8) has an SBC entry (+0x4c); em046.arc carries no SBC file, so W+0x2ad8 stays 0 and 0x82affc does
     * nothing in 4U (S): not ported. */
    body_bits(self);
    quakes(self);
    /* 0x834428: the records follow their joints (not in death): row = emd word 11 (species row 0x91df20 + 0x24,
     * {u32 joint, f32 x, y, z}, index W+0xc+i), pos = M * (x, y, z, 1) / w, 0x938ecc = point position + area */
    static const struct { uint8_t joint; float x, y, z; } k_row[11] = {
        {100, 0, 0, 0}, {100, 250, 350, -90}, {2, -585, 390, -100}, {4, 97, 508, 630}, {140, -178, 400, 30},
        {141, 200, 330, -10}, {143, -150, 330, -90}, {144, 230, 300, -10}, {4, -162, 388, 129}, {4, 0, -50, 650},
        {100, 330, 350, -120},
    };
    int16_t *ids = REC_IDS(self);
    uint8_t *ix = REC_B(self), *mgr = CPT_MGR;
    if (FIELD(uint8_t, self, EN_ACT_CAT) != 11 && mgr) {
        for (uint32_t i = 0; i < 6; i++) {
            if (ids[i] == -1 || ix[i] == 0xff) continue;
            uint8_t *p = ptFind(mgr, ids[i]);
            if (!p) {   /* 4U: gone or used up (0x5ab3bc) -> forget the record */
                if (++s_log <= LOG_MAX) logf("dahport: %x record %u point %d used up", (uint32_t)self, i, ids[i]);
                ids[i] = -1;
                ix[i] = 0xff;
                continue;
            }
            if (ix[i] > 10) continue;
            float m[16];
            jointMtx(self, k_row[ix[i]].joint, m);
            float x = k_row[ix[i]].x, y = k_row[ix[i]].y, z = k_row[ix[i]].z;
            float w = m[3] * x + m[7] * y + m[11] * z + m[15];
            w = w != 0.0f ? 1.0f / w : 0.0f;
            for (int k = 0; k < 3; k++) FIELD(float, p, PT_POS + 4 * k) = (m[k] * x + m[4 + k] * y + m[8 + k] * z + m[12 + k]) * w;
            ptArea(p, FIELD(uint8_t, self, EN_AREA_B));
        }
    }
    /* 0x8344c4 (C, header): record 4 blocked while part 6 rank < 2; record 5 blocked unless motion 822, or motion
     * 820 from frame 240 (r8 of 0x833954); 4U point +0x78 = GU point +0x70 bit 2. Runs in cat 11 too (4U jumps
     * there from 0x834438). */
    if (mgr) {
        uint32_t m = curMotion(self);
        uint32_t r8 = m == 822 || (m == 820 && motionCheck(self, 2, 0, 240.0f, 0.0f));
        uint32_t block[2] = { partRank(self, 6) < 2, !r8 };
        for (uint32_t k = 0; k < 2; k++) {
            uint8_t *p = ids[4 + k] != -1 ? ptFind(mgr, ids[4 + k]) : 0;
            if (!p) continue;
            uint8_t was = p[PT_USED] & PT_BLOCK;
            if (block[k]) p[PT_USED] |= PT_BLOCK; else p[PT_USED] &= (uint8_t)~PT_BLOCK;
            if (was != (p[PT_USED] & PT_BLOCK) && ++s_log <= LOG_MAX)
                logf("dahport: %x record %u point %d %s (motion %u)", (uint32_t)self, 4 + k, ids[4 + k],
                     block[k] ? "blocked" : "gatherable", m);
        }
    }
    /* 0x834518: hitzones: part 5 severed -> row 2 alternate 2, part 4 severed -> row 6 alternate 6 */
    if (partSever(self, 5)) partMeatAlt(self, 2, 2); else partMeatBase(self, 2);
    if (partSever(self, 4)) partMeatAlt(self, 6, 6); else partMeatBase(self, 6);
    /* port-only: the on-break bits (4U slot 64), the carve records and the visibility rows (4U base 0x942924) */
    break_poll(self);
    carve_install(self);
    dah_vis_apply(self);
    return 0;
}
