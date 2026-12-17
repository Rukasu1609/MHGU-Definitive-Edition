/* em093_pack.c: Great Jaggi as the leader of 4U's Jaggi pack (4U pack kind 6 = GU kind 3), 2026-12-16 (PR 89
 * Nachtrag 7). NOT TESTED IN GAME. C = read in code, S = strong, G = guess; 4U = MH4U v1.1 code.bin, GU = MHGU 1.4
 * main (through MAIN / FN). Proof base: notes/plan.md "Nachtrag 7", notes/study-jaggi-open.md.
 *
 * What 4U does (C): pack kind 6 (em 15 / 56 / 57: Great Jaggi, Jaggi, Jaggia) has the descriptor 0xf3de90 = {flags 9,
 * leader em 15, mask 1}; its three callbacks create 0x686020 / frame 0x6864b4 / state 0x68c5ec. The leader search
 * 0x68fe54 takes the enemy whose em is the descriptor's leader em; the frame then gives the members the leader's
 * position (radius 1200), his target (W+0x278 / 27a / 27c via 0x686dd4) and the step byte +0xf from his state
 * (target lost 3, his action category 9 / 16 -> 4, 0x92ce48 -> 1, 0x954e48 -> 2, tired 0x92e998 with leader em 15 ->
 * 5 with radius 500, else 0); the members' AI reads the step with op 0x3e (cases 1 / 2 / 3 / 5 in em056 / em057).
 *
 * What GU has (C): the same code as a 1:1 port. GU kind 3 = {9, leader 0x35, 1} (table 0x17334f8), create 0x60e20,
 * frame 0x618c8, state 0x60c10, leader search 0x64c78 with 4U's kind-6 path (0x64d9c). GU's Great Jaggi was dropped:
 * 0x35 never spawns, so GU's Jaggi packs never have a leader, and the frame's tired step 5 is gone (0x61ed8..0x61fd8
 * has no em test; steps 2..5 still recompute at 0x61eb4, and GU's ems034 / ems035 AI still has `3e 01 05`).
 *
 * The port: our Great Jaggi keeps his ID 0x5d (allocations.toml); every GU site that compares an ID with the kind-3
 * leader 0x35 or maps an ID to a kind is taught 0x5d, nothing else changes. A GU quest without him runs as before.
 * MHGU Recomp runs every GU function our IPS patches in its interpreter, in every quest: the pack functions are hot in
 * any quest with a small-monster pack, so the 0x5d sites are patched as little as possible:
 *   the leader ID   the kind-3 descriptor's leader (0x17334f8[3] +2, in main's .data, C) is written 0x5d once
 *                   (pk_ok). Its readers are only GU's three leader compares (C: the table's 12 code references,
 *                   the other 9 read the flags): the leader search 0x64c78 (4U 0x68fe54, em == leader em), the
 *                   two rank loops of 0x64248 (4U 0x68b640: the leader is rank 0) and the "foreign large monster in
 *                   the area" test 0x65548 (4U 0x688944: excludes the leader, or every Jaggi pack near him would turn
 *                   to state 2, keep away). Each compares an enemy's ID and reloads the register after it (C): with
 *                   0x35 never spawned and 0x5d his alone, every compare gives the answer the old hooks gave
 *   gj_pk_kind    0x62e24  the kind of an ID, replaced (pk_kind): 0x5d -> 3, as 4U's 0x6834b4 gives em 15 kind 6
 *   gj_pk_rec     0x63428  the record maker (4U 0x68748c), replaced: slots 7..16 through pk_kind, spawn table as GU
 *   gj_pk_member  0x63a88  the member test (4U 0x684bcc), replaced, through pk_kind
 *   gj_pk_spawn   0x63d34  the spawn-table test, replaced, through pk_kind
 *   gj_pk_frame   0x61a10  the frame's leaderless member loop 0x61a0c (the inline switch): 0x5d read as a Jaggi ID
 *                          (0x1022) for that switch only (the register is reloaded after it, C)
 *   gj_pk_step5   0x61fd8  4U's step 5 (tired leader em 15, radius 500): GU dropped it, rebuilt here
 *   gj_pk_free    0x61bfc  leaderless packs in his quests: GU's extra test (the member must have a target, rec+0x234
 *                          != 255 and rec+0x230 1 / 2, 0x61bfc..0x61c18) is not in 4U's loop (0x6864b4, C): skipped
 * The last three stay mid hooks: the frame 0x618c8 is its own Recomp function (interpreted with any pack of kind 3 /
 * 5 / 6 / 7 / 10) and moving them out would take a C copy of the whole frame. GU's create 0x60e20 needs no hook: its
 * leader test 0x60ff8 is never reached (its one caller 0x63020 zeroes the record's leader +0x18 at 0x63234 just
 * before, and the test exits on a null leader at 0x60e48, C).
 * Multiplayer (S, the bodies read; not tested online): GU runs the pack manager on every machine. A record with a
 * leader is filled from the leader's own fields on each machine (no owner test at 0x61cc0..0x6206c, 4U 0x686dd4 /
 * 0x68c4d8 the same): his position, target bytes, action category, tired state and unit state are GU's synced
 * monster state (he is a network monster like every boss), so every machine computes the same record. The record's
 * state changes are sent by GU's own pack message 0x66910 from its own owner, as for any GU pack. The hooks only
 * change how an ID is classified and the descriptor write is the same on every machine (the same answers everywhere);
 * gj_pk_free depends on the quest ID only.
 * The pack call 1/12 (em093.c action 12) spawns its Jaggi on the controlling machine through GU's spawner 0x6a4d8. */
#include <stdint.h>
#include "game.h"
#include "util.h"
#include "alloc.h"
#include "port.h"
#include "frenzy.h"      /* HI_ENTRY: the hooked function's r6..r11 */
#include "em093.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR };

#define PK_DESC_TAB   0x17334f8   /* GU pack descriptors by kind, in .data (C: 12 code references, see the header) */
#define PK_KIND       3u          /* GU kind 3 = 4U kind 6 (descriptor {9, 0x35, 1} = 4U 0xf3de90 {9, 15, 1}, C) */
#define PK_JAGGI_ID   0x1022u     /* an ID that GU's kind switch maps to 3 (0x62e24 case 0x21 -> 0x62f00 `mov r0, #3`, C) */
#define PK_REC_KIND   0x00        /* GU pack record (4U +0x00) */
#define PK_REC_RADIUS 0x40        /* f32 home radius (the leader branch 0x61cec stores 1200.0 here = 4U's 1200, C) */
#define PK_STEP_TIRED 5u

static int gj_quest(void) { return port_running_quest(0) == GREAT_JAGGI_PORT; }

static uint32_t id_of(uint32_t e) { return e ? FIELD(uint16_t, (void *)e, EN_ID) : 0xffffu; }

typedef uint32_t (*pk_fn1_t)(void *);
typedef uint32_t (*pk_fn3_t)(void *, uint32_t, uint32_t);
typedef uint32_t (*pk_fn4_t)(void *, uint32_t, uint32_t, uint32_t);
#define PK_OUT(e)     FN(pk_fn1_t, 0x7ff44)(e)   /* nonzero: every pack loop skips the enemy (C) */
#define EN_MREC       0x1428      /* the enemy's monster record (pack code reads +0x5ce4 area, +0x5cb5, +0x230 / 234) */
#define MREC_AREA     0x5ce4
#define EN_STATE      0x73e0
#define EN_GROUP      0x1054

/* the kind-3 descriptor (relocated pointer) */
static uint8_t *desc3(void) { return ((uint8_t *const *)MAIN(PK_DESC_TAB))[PK_KIND]; }

static uint8_t s_n[12];
#define PKLOG(i, ...) do { if (s_n[i] < 3u) { s_n[i]++; logf(__VA_ARGS__); } } while (0)

/* once: check the GU data the port relies on (a wrong descriptor makes the port a no-op), then make 0x5d the kind-3
 * leader (header). The replaced record maker calls it first thing: GU's pack tick 0x5a3e4 runs it (0x5aaf0) before
 * the update 0x64b64 (0x5aaf8) that holds the leader search, the frames and the rank loops (C); the compare in 0x65548
 * only matters with him in a slot, which the record maker has seen by then (S) */
static int pk_ok(void)
{
    static int s_ok = -1;
    if (s_ok < 0) {
        uint8_t *d = desc3();
        uint32_t lead = d ? FIELD(uint16_t, d, 2) : 0xffffu;
        s_ok = d && d[0] == 9u && lead == 0x35u && d[4] != 0u;
        if (s_ok) FIELD(uint16_t, d, 2) = EM093_ID;
        logf("gjpack: GU kind-3 descriptor %s (flags %u, leader 0x%x)", s_ok ? "ok, leader now 0x5d" :
             "NOT AS EXPECTED, pack port off", d ? d[0] : 0u, lead);
    }
    return s_ok;
}

/* GU's ID -> pack kind switch: 0x62e24, the same cases in its inline copies (0x63428 x2, 0x63a88, 0x63d34, 0x61a0c,
 * C: jump tables compared) */
static uint32_t gu_kind(uint32_t id)
{
    switch (id) {
    case 0x1001u: return 2u;
    case 0x1022u: case 0x1023u: return 3u;
    case 0x102du: return 4u;
    case 0x1009u: case 0x0eu: return 5u;
    case 0x100au: case 0x0fu: return 6u;
    case 0x100bu: case 0x10u: return 7u;
    case 0x100eu: return 8u;
    case 0x102eu: case 0x55u: return 9u;
    case 0x100fu: case 0x22u: return 10u;
    default: return 1u;
    }
}

/* the kind with him: 4U 0x6834b4 gives em 15 the kind 6 = GU 3 */
static uint32_t pk_kind(uint32_t id, int i)
{
    if (!pk_ok() || id != EM093_ID) return gu_kind(id);
    PKLOG(i, "gjpack: kind of 0x5d -> %u (4U kind 6)", PK_KIND);
    return PK_KIND;
}

/* 0x62e24(mgr, id), replaced */
int gj_pk_kind_c(uint32_t *regs)
{
    regs[R0] = pk_kind(regs[R1], 0);
    return 1;
}

/* 0x63428(mgr), the record maker, replaced: a record (0x63020(mgr, area, kind, group)) for each live enemy of slots
 * 7..16 in an area, then for each spawn-table entry (mgr+0x1218, 64 x 76 B) that is used, +3 not 1 / 2 and in an
 * area. Only the enemies' kind knows 0x5d (the old hook's site 0x6347c; the table's switch 0x63670 had none) */
int gj_pk_rec_c(uint32_t *regs)
{
    uint8_t *mgr = (uint8_t *)regs[R0];
    pk_ok();
    for (int i = 7; i < 17; i++) {
        uint8_t *e = FIELD(uint8_t *, mgr, 4 * i);
        if (!e || PK_OUT(e)) continue;
        uint32_t area = FIELD(uint8_t, FIELD(uint8_t *, e, EN_MREC), MREC_AREA);
        if (area == 255u) continue;
        uint32_t kind = pk_kind(FIELD(uint16_t, e, EN_ID), 1);
        FN(pk_fn4_t, 0x63020)(mgr, area, kind, FIELD(uint8_t, e, EN_GROUP));
    }
    for (uint32_t o = 0; o < 64u * 76u; o += 76u) {
        uint8_t *p = mgr + 0x1218 + o;
        if (!p[0] || (uint8_t)(p[3] - 1u) < 2u || p[4] == 255u) continue;
        FN(pk_fn4_t, 0x63020)(mgr, p[4], gu_kind(FIELD(uint16_t, p, -4)), p[5]);
    }
    return 1;
}

/* the tail both membership tests share: the record's own kind and area, else a record of its kind in that area
 * (0x62ca4(mgr, kind, area)) that is the same pack (+0x17, else +0x14), for kinds whose descriptor flags have 1 or 8 */
static uint32_t pk_same(uint8_t *mgr, const uint8_t *rec, uint32_t kind, uint32_t area)
{
    if (kind == rec[0] && area == rec[1]) return 1u;
    if (!rec[0] || !(((const uint8_t *const *)MAIN(PK_DESC_TAB))[rec[0]][0] & 9u)) return 0u;
    const uint8_t *r = (const uint8_t *)FN(pk_fn3_t, 0x62ca4)(mgr, rec[0], area);
    if (!r) return 0u;
    if (rec[0x17] != 255u && rec[0x17] == r[0x17]) return 1u;
    return rec[0x14] == r[0x14];
}

/* 0x63a88(mgr, rec, enemy), the member test, replaced: a live enemy in an area, not in state 11 / 12 / 14, of the
 * record's pack */
int gj_pk_member_c(uint32_t *regs)
{
    uint8_t *mgr = (uint8_t *)regs[R0], *e = (uint8_t *)regs[R2];
    regs[R0] = 0;
    if (FIELD(uint8_t, FIELD(uint8_t *, e, EN_MREC), MREC_AREA) == 255u || PK_OUT(e)) return 1;
    uint32_t st = FIELD(uint8_t, e, EN_STATE);
    if (st <= 14u && (0x5800u >> st & 1u)) return 1;
    uint32_t kind = pk_kind(FIELD(uint16_t, e, EN_ID), 2);
    regs[R0] = pk_same(mgr, (const uint8_t *)regs[R1], kind, FIELD(uint8_t, FIELD(uint8_t *, e, EN_MREC), MREC_AREA));
    return 1;
}

/* 0x63d34(mgr, rec, entry), the spawn-table test, replaced: an entry in an area (+0xc), +8 set, +0x27 and +0xb clear,
 * of the record's pack by its ID (+4) */
int gj_pk_spawn_c(uint32_t *regs)
{
    const uint8_t *t = (const uint8_t *)regs[R2];
    uint8_t *mgr = (uint8_t *)regs[R0];
    regs[R0] = 0;
    if (t[0xc] == 255u || !t[8] || t[0x27] || t[0xb]) return 1;
    regs[R0] = pk_same(mgr, (const uint8_t *)regs[R1], pk_kind(FIELD(uint16_t, t, 4), 3), t[0xc]);
    return 1;
}

/* the frame's inline kind switch (0x61a10): the ID register is read by that switch only (reloaded after it, C) */
int gj_pk_frame_c(uint32_t *regs)
{
    if (regs[R1] != EM093_ID || !pk_ok()) return 0;
    PKLOG(4, "gjpack: frame member loop 0x61a0c counts 0x5d as kind %u", PK_KIND);
    regs[R1] = PK_JAGGI_ID;
    return 0;
}

/* 0x61fd8 (strb r0, [r10, #0xc]; vstr s16, [r10, #40]): the step recomputed with a leader (r7); r0 == 0 is 4U's last
 * branch, where 0x6864b4 tests tired 0x92e998 (GU tiredOn) with leader em 15: step 5, radius 500 (+0x40), timer 0
 * (s16 is 0.0 on this path: 0x61edc, literal 0x62090, C) */
HI_ENTRY(gj_pk_step5)
{
    uint8_t *rec = (uint8_t *)hi[4];
    void *leader = (void *)hi[1];
    if (regs[R0] != 0u || FIELD(uint8_t, rec, PK_REC_KIND) != PK_KIND || id_of(hi[1]) != EM093_ID || !pk_ok()) return 0;
    if (!tiredOn(leader)) return 0;
    PKLOG(10, "gjpack: leader tired -> step 5, radius 500 (4U 0x6864b4)");
    regs[R0] = PK_STEP_TIRED;
    FIELD(float, rec, PK_REC_RADIUS) = 500.0f;
    return 0;
}

/* 0x61bfc (ldrb r1, [r0, #0x234]; cmp r1, #255): r0 = a candidate's monster record, r10 = the pack record. In his quests
 * the candidate passes GU's extra target test (4U has none): r0 -> a record copy whose bytes make it pass; r0 is
 * replaced at 0x61c08 by the byte it reads, so nothing else sees the copy (C) */
static uint8_t s_free_rec[0x238] __attribute__((aligned(4)));
HI_ENTRY(gj_pk_free)
{
    if (FIELD(uint8_t, (void *)hi[4], PK_REC_KIND) != PK_KIND || !gj_quest() || !pk_ok()) return 0;
    s_free_rec[0x234] = 0u;
    s_free_rec[0x230] = 1u;
    PKLOG(11, "gjpack: leaderless pack: member taken without GU's target test (4U 0x6864b4)");
    regs[R0] = (uint32_t)s_free_rec;
    return 0;
}
