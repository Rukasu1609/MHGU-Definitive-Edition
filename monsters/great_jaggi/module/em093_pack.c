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
 * leader 0x35 or maps an ID to a kind is taught 0x5d, nothing else changes. A GU quest without him runs as before:
 * each hook acts only when his ID is in the register it reads (or, gj_pk_free, only in his own quests).
 *   gj_pk_kind    0x62e24  the kind of an ID (entry): 0x5d -> 3, as 4U's 0x6834b4 gives em 15 kind 6
 *   gj_pk_rec     0x6347c  inline copies of that switch: the record maker 0x63428 (4U 0x68748c; slots 7..16),
 *   gj_pk_member  0x63afc  the member test 0x63a88 (4U 0x684bcc), the spawn-table test 0x63d34 and the frame's
 *   gj_pk_spawn   0x63d84  leaderless member loop 0x61a0c: 0x5d is read as a Jaggi ID (0x1022, kind 3 in 0x62e24,
 *   gj_pk_frame   0x61a10  C) for that switch only (the register is reloaded after each switch, C)
 *   gj_pk_leader  0x64cdc  leader search: 0x5d counts as the kind-3 leader (4U 0x68fe54, em == leader em)
 *   gj_pk_create  0x60ff8  create: his record counts as led by the kind's leader (4U 0x686020's rank-5 test)
 *   gj_pk_large   0x655fc  the "foreign large monster in the area" test 0x65548 (4U 0x688944) excludes the leader
 *                          ID: 0x5d too, or every Jaggi pack near him would turn to state 2 (keep away)
 *   gj_pk_rank_a  0x64314  the two rank loops of 0x64248 (4U 0x68b640): the leader is rank 0
 *   gj_pk_rank_b  0x64680
 *   gj_pk_step5   0x61fd8  4U's step 5 (tired leader em 15, radius 500): GU dropped it, rebuilt here
 *   gj_pk_free    0x61bfc  leaderless packs in his quests: GU's extra test (the member must have a target, rec+0x234
 *                          != 255 and rec+0x230 1 / 2, 0x61bfc..0x61c18) is not in 4U's loop (0x6864b4, C): skipped
 *
 * Multiplayer (S, the bodies read; not tested online): GU runs the pack manager on every machine. A record with a
 * leader is filled from the leader's own fields on each machine (no owner test at 0x61cc0..0x6206c, 4U 0x686dd4 /
 * 0x68c4d8 the same): his position, target bytes, action category, tired state and unit state are GU's synced
 * monster state (he is a network monster like every boss), so every machine computes the same record. The record's
 * state changes are sent by GU's own pack message 0x66910 from its own owner, as for any GU pack. The hooks only
 * change how an ID is classified (the same answer on every machine) and gj_pk_free depends on the quest ID only.
 * The pack call 1/12 (em093.c action 12) spawns its Jaggi on the controlling machine through GU's spawner 0x6a4d8. */
#include <stdint.h>
#include "game.h"
#include "util.h"
#include "alloc.h"
#include "port.h"
#include "frenzy.h"      /* HI_ENTRY: the hooked function's r6..r11 */
#include "em093.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR };

#define PK_DESC_TAB   0x17334f8   /* GU pack descriptors by kind (C: 0x64c78, 0x65548, 0x64248 read it) */
#define PK_KIND       3u          /* GU kind 3 = 4U kind 6 (descriptor {9, 0x35, 1} = 4U 0xf3de90 {9, 15, 1}, C) */
#define PK_JAGGI_ID   0x1022u     /* an ID that GU's kind switch maps to 3 (0x62e24 case 0x21 -> 0x62f00 `mov r0, #3`, C) */
#define PK_REC_KIND   0x00        /* GU pack record (4U +0x00) */
#define PK_REC_RADIUS 0x40        /* f32 home radius (the leader branch 0x61cec stores 1200.0 here = 4U's 1200, C) */
#define PK_STEP_TIRED 5u

static int gj_quest(void) { return port_running_quest(0) == GREAT_JAGGI_PORT; }

static uint32_t id_of(uint32_t e) { return e ? FIELD(uint16_t, (void *)e, EN_ID) : 0xffffu; }

/* the kind-3 descriptor (relocated pointer) and its leader ID (GU 0x35) */
static const uint8_t *desc3(void) { return ((const uint8_t *const *)MAIN(PK_DESC_TAB))[PK_KIND]; }
static uint32_t leader3(void)
{
    const uint8_t *d = desc3();
    return d ? *(const uint16_t *)(d + 2) : 0xffffu;
}

static uint8_t s_n[12];
#define PKLOG(i, ...) do { if (s_n[i] < 3u) { s_n[i]++; logf(__VA_ARGS__); } } while (0)

/* one-time check of the GU data the hooks rely on (an assert: a wrong descriptor would make every hook a no-op) */
static int pk_ok(void)
{
    static int s_ok = -1;
    if (s_ok < 0) {
        const uint8_t *d = desc3();
        s_ok = d && d[0] == 9u && leader3() == 0x35u && d[4] != 0u;
        logf("gjpack: GU kind-3 descriptor %s (flags %u, leader 0x%x)", s_ok ? "ok" : "NOT AS EXPECTED, pack hooks off",
             d ? d[0] : 0u, leader3());
    }
    return s_ok;
}

/* 0x62e24(mgr, id) entry: 4U 0x6834b4 gives em 15 the kind 6 = GU 3 */
int gj_pk_kind_c(uint32_t *regs)
{
    if (regs[R1] != EM093_ID || !pk_ok()) return 0;
    PKLOG(0, "gjpack: kind of 0x%x -> %u (4U kind 6)", regs[R1], PK_KIND);
    regs[R0] = PK_KIND;
    return 1;
}

/* the inline kind switches: the ID register is read by that switch only (reloaded after it, C) */
static void as_jaggi(uint32_t *r, int i, const char *where)
{
    if (*r != EM093_ID || !pk_ok()) return;
    PKLOG(i, "gjpack: %s counts 0x5d as kind %u", where, PK_KIND);
    *r = PK_JAGGI_ID;
}
int gj_pk_rec_c(uint32_t *regs)    { as_jaggi(&regs[R2], 1, "record maker 0x63428"); return 0; }
int gj_pk_member_c(uint32_t *regs) { as_jaggi(&regs[R2], 2, "member test 0x63a88"); return 0; }
int gj_pk_spawn_c(uint32_t *regs)  { as_jaggi(&regs[R4], 3, "spawn-table test 0x63d34"); return 0; }
int gj_pk_frame_c(uint32_t *regs)  { as_jaggi(&regs[R1], 4, "frame member loop 0x61a0c"); return 0; }

/* 0x64cdc (ldrh r1, [r8, #2]; cmp r0, r1): r0 = the enemy's ID, r4 = the record */
int gj_pk_leader_c(uint32_t *regs)
{
    if (regs[R0] != EM093_ID || FIELD(uint8_t, (void *)regs[R4], PK_REC_KIND) != PK_KIND || !pk_ok()) return 0;
    PKLOG(5, "gjpack: leader search: Great Jaggi leads the pack (group %u)", FIELD(uint8_t, (void *)regs[R4], 1));
    regs[R0] = leader3();
    return 0;
}

/* 0x60ff8 (ldrh r0, [r0, r2]; cmp r0, r1): r0 = the record's leader, r1 = the kind's leader ID, r4 = the record */
int gj_pk_create_c(uint32_t *regs)
{
    if (id_of(regs[R0]) != EM093_ID || regs[R1] != leader3() || FIELD(uint8_t, (void *)regs[R4], PK_REC_KIND) != PK_KIND)
        return 0;
    PKLOG(6, "gjpack: create: led by Great Jaggi");
    regs[R1] = EM093_ID;
    return 0;
}

/* 0x655fc (ldrh r1, [r8]; cmp r1, r0): r0 = the kind's leader ID, r6 = the enemy, r10 = the descriptor */
HI_ENTRY(gj_pk_large)
{
    if (id_of(hi[0]) != EM093_ID || (const uint8_t *)hi[4] != desc3() || !pk_ok()) return 0;
    PKLOG(7, "gjpack: large-monster test: Great Jaggi is the pack's own leader");
    regs[R0] = EM093_ID;
    return 0;
}

/* the rank loops (ldrh rX, [r0, #2] per enemy; r0 is not used otherwise in either loop and is reloaded after it, C):
 * for his turn r0 points at a copy whose +2 is his ID, the next turn gets the real descriptor back */
static const uint16_t s_fake_desc[2] __attribute__((aligned(4))) = { 0u, EM093_ID };
static void rank_desc(uint32_t *r0, uint32_t enemy, int i)
{
    if (*r0 == (uint32_t)s_fake_desc) *r0 = (uint32_t)desc3();
    if ((const uint8_t *)*r0 != desc3() || id_of(enemy) != EM093_ID || !pk_ok()) return;
    PKLOG(i, "gjpack: rank loop %c: Great Jaggi is rank 0", i == 8 ? 'a' : 'b');
    *r0 = (uint32_t)s_fake_desc;
}
HI_ENTRY(gj_pk_rank_a) { rank_desc(&regs[R0], hi[1], 8); return 0; }   /* 0x64314: enemy r7 (0x64310) */
HI_ENTRY(gj_pk_rank_b) { rank_desc(&regs[R0], hi[3], 9); return 0; }   /* 0x64680: enemy r9 (0x6467c) */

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
