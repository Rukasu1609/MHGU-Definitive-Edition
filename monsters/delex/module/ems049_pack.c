/* ems049_pack.c: 4U's pack ("herd") driver for Delex (4U uEm062, em 62; pack kinds 3 / 4 / 5), part A = the generic
 * driver and its helpers, literal ports in 4U call order (2026-12-13). Part B (the three callbacks per kind) is
 * ems049_pack_cb.c. Callers: ems049.c (members), ems049_slots.c (frame, record), ems049_ai13.c. NOT TESTED IN GAME.
 * C = read in code, S = strong, G = guess; 4U = MH4U v1.1 (EUR) code.bin, GU = MHGU 1.4 main (through MAIN / FN).
 *
 * What 4U has (C):
 *   - 10 pack records of 0x50 bytes (global 0x10b45f8; ctor loop 0xd417a4, reset 0x6899e0), found by (kind, group)
 *     [0x683590]. Kind of a monster: 0x6834b4(mgr, em, W+0x797e): em 62 -> 3 / 4 / 5 for variant 0 / 1 / other.
 *   - a descriptor per kind (table 0xf3db2c): {u8 flags, u8 leader em, u8 enemy-flag mask, u8; zone lists +4; +8;
 *     +0xc; +0x10; callbacks +0x14}. Kinds 3 / 4 / 5 (0xf3e4d0 / 0xf3e4f4 / 0xf3e518): flags 0, leader em 0, mask 1,
 *     zone list 0xf3e4a4, +8 / +0xc / +0x10 all 0. Every branch below that needs a flag bit (1 / 2 / 4 / 8), a leader
 *     of em 0 or the lists +0xc / +0x10 is therefore dropped, each marked "desc".
 *   - the manager (sEnemy, 4U [0xf32004]) calls 0x68748c (records for the living enemies) and 0x68fe54 (leader,
 *     member count, timers, frame callback, then 0x6860e0: ranks) from its per-frame function 0x68f4e0.
 *
 * The port: GU's own manager restructured all this (ems049.h, phase 5) and gives Delex's ID kind 1, so nothing of GU's
 * is used: own records s_pack (4U's layout, 4U's offsets: PK_xx in ems049.h), own manager s_mgr, and the Delex
 * objects register themselves (dlx_pack_member_add / _del) in place of 4U's 32 enemy slots mgr+0x18.
 * PER MACHINE: no pack message is sent or read. Every 4U send site is marked "NET" below.
 *
 * Multiplayer (read 2026-12-13, notes/plan.md "Multiplayer"; C = both bodies read):
 *   - A Delex of a quest set list is NOT a network monster, in 4U and in GU: the set record's byte a (4U +10, GU ESD
 *     +6) is the spawn byte 2 = 4U W+0x797f = GU rec+0x5cb7 (GU 0x5ff44 -> 0x5facc -> 0x6fc00, C; that 4U's byte a
 *     lands in W+0x797f is S: the same record order, its copy was not read). The spawn reset gives
 *     the "network" bit 3 of the flag word (4U W+0x1b4, GU rec+0x1a8) only for a == 0 / 5 / 7 (4U 0x91c468) or a == 0
 *     (GU 0xb9a68), or to a monster with flag bit 0 (4U) / bits 0x2001 (GU); em062's flag word is 0 (its emd), ours
 *     is Zamite's 0 (reg_flags), and both Delex points of Dah'ren's quests have a = 1. Without the bit every machine
 *     is its own owner (4U 0x91c560, GU 0xb167c: W+0x1d9 / this+0x7420 = 1 everywhere) and no action is shipped (GU
 *     setAction 0x765c4 sends only with the bit; 4U's hand-over 0x912504 returns at once). So every machine has its
 *     own Delex and decides for them; this driver runs per machine like the rest of their code.
 *   - 4U's pack RECORD does travel for the kinds 3 / 4 / 5 (0x6835e8 = 1: descriptor flag 2 clear): the machine that
 *     runs a record (+2 == 1, the first present player at creation 0x6857a4) sends its state (message 1, 0x68c4d8),
 *     target pair (2, 0x686dd4), area (3), owner (5), claim (6); the reader 0x683610 applies them on the others. The
 *     kind 4 (the ship pack, the only kind a ported quest spawns) never gets there: its frame callback 0x68cc7c
 *     tests no owner, calls only 0x68d25c (no message) and draws from the machine's own generator 0x2b568c (a
 *     16-bit LCG on [sMain+34]), so 4U runs it per machine as this port does. What both machines share is Dah'ren's
 *     side of the ship (0x68ed2c reads his position, which GU ships).
 *   - NOT in sync with 4U: the kind 3 (variant 0, no ported quest has it): in 4U the guests' record follows the
 *     owner's state / target / claim messages; here every machine keeps its own. GU has no carrier for it (a local
 *     monster sends nothing, GU's own pack messages 0x66910 carry GU's record layout and kinds): not built.
 *
 * The manager's own fields the ported code uses (4U mgr + offset -> s_mgr):
 *   +0x18 void *[32]   the enemy objects                         -> slot[] (only Delex objects)
 *   +0x98 u32          how many slots are used                   -> count
 *   +0x137a u8         frames the driver ran since the reset     -> frames (4U: 0x68aa90 once at 0; not ported)
 * Not kept: +0x137c (a stage resource 0x68aa90 / 0x68fb38 read), +0x1393..0x1395 (areas where the small monsters
 * hide), +0x53a / +0x53b / +0x324.. (session bookkeeping), +0x540.. (two blocks reset each frame).
 *
 * 4U enemy fields -> GU (evidence):
 *   W+0x1ca / +0x1cb action -> EN_ACT_CAT / NUM (game.h, C); W+0x14c area -> this+0x1054 (em092.h, S);
 *   W+0x79ba group -> rec+0x5ce4 and W+0x797e variant -> rec+0x5cb6 (Gogmazios em089_act.c, C);
 *   0x917620 "gone" (W+0x140 == 0 or W+0x143 >= 2) -> pk_gone(): GU has no traced pair for the two bytes; the
 *     stand-in of Dalamadur's dala_shell038.c / Berserk's berserk_throw.c (unit state this+0xc & 7 not 1 / 2, or the
 *     action is 11/x, 14/x, 12/255) (S);
 *   the time step [[0x1057194]+0x5c] -> [[0x2126764]+0x68] (Gogmazios stage_demolisher.c, C);
 *   [[0xfb6b7c]+0xc8c] (4U stage number) -> 6 while the Great Desert alias runs (em092.h dah_on_desert()'s test, S),
 *     any other stage: 0 and one log line (ems049_slots.c dlx_stage6() has the same limit);
 *   0x69dbf0(sQuest, area) = the area except on 4U stage 13 (C; Gogmazios em089_act.c) -> the area;
 *   W+0x79bb (index in the pack, 0x6861dc), W+0x79bc (rank, 0x68b6d8), W+0x79bd (read 0x68b6e8; written by the
 *     base's AI code 0x9504c4): NO GU field with evidence -> own bytes per member (dlx_pack_w), 0 at registration
 *     (G: the base's reset 0x91c370..0x91c394 stores one register into all three, its value was not traced);
 *   W+0x797d (== 1 to count as a member, 0x690048) -> rec+0x5cb5 (C: 4U's spawn reset tests it at 0x91c4fc right
 *     after the store to W+0x7e19, GU's 0xb8c54 tests rec+0x5cb5 at 0xb9ac4 right after the store to this+0x7429,
 *     both to pick the owner; GU's first-frame init 0xad888 / 0xad898 writes 0, then 1: "set up");
 *   large monsters (4U W+0x1b4 & 1, 0x6889b8) -> GU's 10 monster slots 0x5ceb4 without the small flag this+0xb5f7
 *     (Gogmazios stage_doors.c's stand-in, S).
 *
 * Read in 0x68f4e0 and NOT ported (nothing of it touches a pack record):
 *   - the spawn table (128 entries of 128 bytes at 0x10b04f0: monsters that are listed but not in the map yet;
 *     0x68a268 per entry). 0x68748c makes records for its entries too, 0x68fe54 / 0x6860e0 / 0x68e280 count them as
 *     members: no GU twin known -> a pack here only has the Delex that exist ("SPAWN TABLE" below).
 *   - the slot clean-up 0x68f5c8 (objects whose unit state is not 1 / 2 leave the slots): ported (pk_clean).
 *   - sQuest+0xad20 >= 19 (0x68f62c: the scripted prologue's step counter, em092.h dah_story()): removes every em 62
 *     (0x92203c, 0x938e28, 0x6914d0) and its spawn entries (0x688468). 0 on the ported quests (S) -> left out.
 *   - 0x68f6f8..0x68f9a8: the area of a large monster that passes 0x92b22c / 0x936418(32) -> mgr+0x1393..0x1395, and
 *     every other living enemy of that area gets 0x922090 (the hide state W+0x7984 = 1). This walks ALL species; GU's
 *     manager still runs for our objects, whether it does the same there was not compared -> left out.
 *   - 0x19fbf0([0xfb5edc]) != 0 skips 0x68fe54 (G: an event camera / cut scene, Dah'ren em092_slots.c): no GU pair,
 *     taken as 0.
 *   - 0x682764, 0x68aa90, 0x6895d4, 0x2b568c, mgr+0x324..: session / host / resource code, no record access.
 *   - 0x689740 (0x68fe90, per record): the owner hand-over between players; returns at once offline
 *     (0x2b5ac8 = [sMain+0x5d] != 0 is false) -> NET, left out. */
#include "game.h"
#include "util.h"
#include "ems049.h"
#include "port.h"

#define PKR_GROUP     0x5ce4     /* u8 [4U W+0x79ba] (em089_act.c, C) */
#define PKR_VARIANT   0x5cb6     /* u8 [4U W+0x797e] (em089_act.c, C) */
#define PK_EN_AREA    0x1054     /* u8 [4U W+0x14c] (em092.h, S) */
#define PK_EN_SMALL   0xb5f7u    /* u8 small-monster flag (game.h EN_ID + 7; GU 0x6fb14) */
#define PK_GAME_PTR   0x2126764u /* +0x68 float time step [4U [0x1057194]+0x5c] (stage_demolisher.c, C) */
#define PK_EM4U       62u        /* a member's 4U em number W+0x1c0 (only Delex objects register) */
#define PKR_797D      0x5cb5     /* u8 [4U W+0x797d] 1 = set up (file head, C) */
/* 4U [sMain+47], this machine's player index = GU 0x49694() (C: GU's owner pick 0xb167c compares it with the owner
 * where 4U's 0x91c530 / 0x91c5ac compares [sMain+47]). The record is always this machine's here (file head) */
#define pkLocalIndex FN(int32_t (*)(void), 0x49694)
#define pkEnemyAt FN(uint8_t *(*)(void *, uint32_t), 0x5ceb4)   /* GU's 10 monster slots (nextact.c, C) */

/* the descriptor of the kinds 3 / 4 / 5 (0xf3e4d0 / 0xf3e4f4 / 0xf3e518, C): byte 0 flags, 1 leader em, 2 mask */
#define DESC_FLAGS   0u
#define DESC_LEAD_EM 0u
#define DESC_MASK    1u

static uint8_t s_pack[10][PK_SIZE];
static struct { void *slot[32]; uint32_t count; uint8_t frames; } s_mgr;
static uint8_t s_mw[32][3];      /* per slot: 4U W+0x79bb, W+0x79bc, W+0x79bd */
static uint8_t s_mw_none[3];

/* part B (ems049_pack_cb.c): 4U's callbacks are kind 3 {0x68bba0, 0x68bbe4, 0x68e778}, kind 4 {0x68cc2c, 0x68cc7c,
 * 0x68ed28}, kind 5 {0x68cc2c, 0x68d1d0, 0x68ed28} (0x68ed28 is `bx lr`) */
const dlx_pack_cb *const g_dlx_pack_cb[3] = {&g_dlx_pack_cb3, &g_dlx_pack_cb4, &g_dlx_pack_cb5};

static const dlx_pack_cb *pk_cb(const uint8_t *rec)
{
    uint32_t k = rec[PK_KIND];
    return k >= 3 && k <= 5 ? g_dlx_pack_cb[k - 3] : 0;       /* 4U: descriptor +0x14, may be 0 */
}

/* a logged 4U call without a GU twin: at most 3 lines per site. dlx_stub reads its object, so the first member
 * stands in for it; without one nothing is logged */
void pk_stub(uint32_t *n, const char *what, uint32_t a, uint32_t b)   /* part B: global (was static) */
{
    if (++*n > 3) return;
    for (uint32_t i = 0; i < 32; i++) if (s_mgr.slot[i]) { dlx_stub(s_mgr.slot[i], what, a, b); return; }
}

float pk_dt(void)                                             /* part B: global (was static) */
{
    uint8_t *g = *(uint8_t **)MAIN(PK_GAME_PTR);
    return g ? FIELD(float, g, 0x68) : 0.0f;
}

/* 4U [[0xfb6b7c]+0xc8c]: the stage number (file head) */
static uint32_t pk_stage4u(void)
{
    static uint8_t s_said;
    const struct port_stage *s = port_running_alias();
    if (s && s->folder == DAHREN_MOHRAN_STAGE_FOLDER) return 6;
    if (!s_said) { s_said = 1; logf("delex: pack: 4U stage number outside the Great Desert not known (0 used)"); }
    return 0;
}

/* 4U 0x917620(enemy) != 0: gone (file head: the stand-in, S) */
int pk_gone(void *e)                                          /* part B: global (was static) */
{
    if ((FIELD(uint32_t, e, 0xc) & 7) - 1 >= 2) return 1;
    uint32_t cat = FIELD(uint8_t, e, EN_ACT_CAT);
    return cat == 11 || cat == 14 || (cat == 12 && FIELD(uint8_t, e, EN_ACT_NUM) == 255);
}

static uint32_t pk_group(void *e) { return FIELD(uint8_t *, e, EN_RECORD)[PKR_GROUP]; }
static uint32_t pk_variant(void *e) { return FIELD(uint8_t *, e, EN_RECORD)[PKR_VARIANT]; }

/* the three member bytes 4U keeps in the enemy's work block (file head): off4u = 0x79bb / 0x79bc / 0x79bd. An
 * object that is not registered gets a scratch byte */
uint8_t *dlx_pack_w(void *self, uint32_t off4u)
{
    /* W+0x79bb / bc / bd = GU rec+0x5ce5 / 0x5ce6 / 0x5ce7 (C, found after part A: GU's AI command 0x13 0x86970 is
     * 4U's 0x950348 line for line and reads these three). GU's base resets them as 4U's 0x91c370 does (S). The
     * private bytes s_mw stay unused. */
    uint32_t k = off4u - 0x79bbu;
    if (k > 2) k = 0;
    (void)s_mw; (void)s_mw_none;
    return FIELD(uint8_t *, self, EN_RECORD) + 0x5ce5 + k;
}

/* 4U 0x6834b4(mgr, em, variant) for em 62 (C): the pack kind of a Delex by its spawn byte 3 (W+0x797e): 0 -> 3,
 * 1 -> 4, anything else -> 5. (Other em numbers: 52 -> 2, 53 -> 11, 15 / 56 / 57 -> 6, 73..76 -> 7, 16 / 58 -> 8,
 * 13 / 59 -> 9, 14 / 60 -> 10, the rest 1; not needed here.) */
uint32_t dlx_pack_kind(uint32_t variant)
{
    return variant == 0 ? 3 : variant == 1 ? 4 : 5;
}

/* 4U 0x683590(mgr, kind, group) (C): the record whose bytes +0 / +1 are (kind, group), or 0 */
uint8_t *dlx_pack_find(uint32_t kind, uint32_t group)
{
    for (uint32_t i = 0; i < 10; i++)
        if (s_pack[i][PK_KIND] == kind && s_pack[i][PK_GROUP] == group) return s_pack[i];
    return 0;
}

/* 4U 0x6899e0 (C): all ten records free (kind 0) and their area 255. 4U calls it from the manager's set-up
 * 0x68f408 (the same function zeroes mgr+0x137a). Here: when the first Delex registers (port-only trigger, S: no
 * object lives across that set-up) */
void pk_6899e0(void)
{
    for (uint32_t i = 0; i < 10; i++) { s_pack[i][PK_AREA] = 255; s_pack[i][PK_KIND] = 0; }
}

void dlx_pack_member_add(void *self)
{
    uint32_t at = 32;
    for (uint32_t i = 0; i < 32; i++) {
        if (s_mgr.slot[i] == self) return;
        if (!s_mgr.slot[i] && at == 32) at = i;
    }
    if (at == 32) { logf("delex: pack: no free member slot for %x", (uint32_t)self); return; }
    if (s_mgr.count == 0) { pk_6899e0(); s_mgr.frames = 0; }
    s_mgr.slot[at] = self;
    s_mgr.count++;
    s_mw[at][0] = s_mw[at][1] = s_mw[at][2] = 0;                /* file head: G */
}

void dlx_pack_member_del(void *self)
{
    for (uint32_t i = 0; i < 32; i++) {
        if (s_mgr.slot[i] != self) continue;
        s_mgr.slot[i] = 0;
        s_mgr.count--;
        /* port-only: 4U's records keep the leader's pointer only from one driver run to the next (0x68fe9c); the
         * object is freed now, so a record that names it forgets it */
        for (uint32_t k = 0; k < 10; k++)
            if (FIELD(void *, s_pack[k], PK_LEADER) == self) FIELD(void *, s_pack[k], PK_LEADER) = 0;
    }
}

/* 4U 0x68fbd0(mgr, i) (C): the enemy object of slot i, 0 for i >= 32 (here: the Delex of member slot i) */
void *pk_68fbd0(uint32_t i)
{
    return i < 32 ? s_mgr.slot[i] : 0;
}

/* 4U 0x68fd34(mgr, a, b) (C): a == b (the stage test of the zone lists) */
int pk_68fd34(uint32_t a, uint32_t b)
{
    return a == b;
}

/* 4U 0x6835e8(mgr, record) (C): 1 unless the kind's descriptor has flag 2 ("this kind sends messages"); kinds
 * 3 / 4 / 5: 1 */
int pk_6835e8(const uint8_t *rec)
{
    (void)rec;
    return (DESC_FLAGS & 2) ? 0 : 1;
}

/* 4U 0x683a5c(mgr, record, message 0..8, arg) (C): the message sender. Offline (0x2b5ac8 false) it returns before
 * anything else, so its local effect is nothing; online it bumps the serial +4, zeroes +8 (and +0x24 / +5 in some
 * messages) and sends 20 bytes (0x2466f8). NET: nothing is sent here. */
void pk_683a5c(uint8_t *rec, uint32_t msg, uint32_t arg)
{
    (void)rec; (void)msg; (void)arg;
}

/* 4U 0x68d25c(mgr, record, type, id) (C): sets the pack's target pair +0x13 / +0x14, keeps the pair before in
 * +0x15 / +0x16 and restarts the timer +0x20. No message. */
void pk_68d25c(uint8_t *rec, uint32_t type, uint32_t id)
{
    uint8_t t = rec[PK_TGT], i = rec[PK_TGT_ID];
    rec[PK_TGT] = (uint8_t)type;
    rec[PK_TGT_ID] = (uint8_t)id;
    FIELD(float, rec, PK_T_TGT) = 0.0f;
    rec[PK_TGT_OLD] = t;
    rec[PK_TGT_OLD + 1] = i;
}

/* 4U 0x686dd4(mgr, record, type, id) (C): the same as 0x68d25c, but only on the machine that runs the record
 * (+2 == 1) and only when the pair changes; then message 2. Dropped (desc): with flag 1 and a leader it sets the
 * pair without those tests; flag 4 keeps the message back. */
void pk_686dd4(uint8_t *rec, uint32_t type, uint32_t id)
{
    if (rec[PK_OWNED] != 1) return;
    if (rec[PK_TGT] == type && rec[PK_TGT_ID] == id) return;
    rec[PK_TGT_OLD] = rec[PK_TGT];
    rec[PK_TGT_OLD + 1] = rec[PK_TGT_ID];
    rec[PK_TGT] = (uint8_t)type;
    rec[PK_TGT_ID] = (uint8_t)id;
    FIELD(float, rec, PK_T_TGT) = 0.0f;
    pk_683a5c(rec, 2, 0);                                     /* NET: message 2 (0x686e78) */
}

/* 4U 0x683a00(mgr, record, priority, area) (C): a member claims the pack for its area (Delex slot 47 calls it with
 * priority 2 when one dies). In the pack's own area (+0x18 == area): a claim of another area is replaced; the same
 * area's claim only rises. From another area: only when the standing claim is not the pack's area and the priority
 * is higher. A change sends message 6. */
void pk_683a00(uint8_t *rec, uint32_t prio, uint32_t area)
{
    if (rec[PK_AREA] == area) {
        if (rec[PK_CLAIM_AREA] == area) {
            if (!(rec[PK_CLAIM] < prio)) return;
            rec[PK_CLAIM] = (uint8_t)prio;
            pk_683a5c(rec, 6, 0);                             /* NET: message 6 (0x683a58) */
            return;
        }
    } else {
        if (rec[PK_AREA] == rec[PK_CLAIM_AREA] || prio <= rec[PK_CLAIM]) return;
    }
    rec[PK_CLAIM] = (uint8_t)prio;
    rec[PK_CLAIM_AREA] = (uint8_t)area;
    pk_683a5c(rec, 6, 0);                                     /* NET: message 6 (0x683a58) */
}

/* the zones of 4U stage 6 (the Great Desert), area 1: 4U table 0xf3d76c, its 12 entries (the next table starts at
 * entry 12), filled by the static set-up 0xd41798 (0xd42afc..; values taken by running that function, C). Type 0 =
 * a ball at a, 1 = a capsule a..b. 0..3 lie at the deck's height 242.7, 4..11 on the sand at 32.7; 10 / 11 are the
 * emd points 4 / 5 (ems049_move.c k_points_s6a1). */
static const dlx_pack_zone k_zone_s6a1[12] = {
    {0, {736.0f, 242.7f, -82.5f}, {0.0f, 0.0f, 0.0f}, 250.0f},
    {0, {712.6f, 242.7f, 452.6f}, {0.0f, 0.0f, 0.0f}, 250.0f},
    {0, {-684.3f, 242.7f, -56.9f}, {0.0f, 0.0f, 0.0f}, 250.0f},
    {0, {-700.7f, 242.7f, 425.4f}, {0.0f, 0.0f, 0.0f}, 250.0f},
    {1, {1914.6f, 32.7f, -1847.4f}, {1877.8f, 32.7f, -2986.8f}, 550.0f},
    {1, {2002.6f, 32.7f, 854.5f}, {1942.3f, 32.7f, -443.1f}, 550.0f},
    {1, {1800.4f, 32.7f, 2810.8f}, {1813.6f, 32.7f, 1673.9f}, 550.0f},
    {1, {-1771.0f, 32.7f, -2027.1f}, {-1757.9f, 32.7f, -3164.0f}, 550.0f},
    {1, {-1909.3f, 32.7f, 809.5f}, {-1896.1f, 32.7f, -327.4f}, 550.0f},
    {1, {-1865.1f, 32.7f, 2992.0f}, {-1851.9f, 32.7f, 1855.0f}, 550.0f},
    {0, {1781.7f, 32.7f, 3764.0f}, {0.0f, 0.0f, 0.0f}, 600.0f},
    {0, {-1650.8f, 32.7f, 3492.2f}, {0.0f, 0.0f, 0.0f}, 600.0f},
};

/* 4U 0x68886c(mgr, record, zone id) (C): the zone entry of the record's kind for the record's stage (+0x17) and
 * area (+0x18, through 0x69dbf0): the descriptor's list +4 is {u8 stage, sub-list} (ends at 255), a sub-list is
 * {u8 area, zones} (ends at 255), the result zones + 32 * id; 0 for id 255 or no match. 4U has no bound on the id.
 * Kinds 3 / 4 / 5 share the list 0xf3e4a4: stage 6 {area 1: 0xf3d76c}, stage 17 {area 2: 0xf3d414, area 7:
 * 0xf3d4d4}, stage 18 {area 7: 0xf3d614}. Built here: stage 6 (the only map a Delex spawns on); the tables of the
 * stages 17 / 18 are not in the port (a record never has those stage numbers, pk_stage4u). An id past the 12 entries
 * (4U would read the next table) is logged and answered "no zone". */
const dlx_pack_zone *pk_68886c(const uint8_t *rec, uint32_t zone)
{
    static uint32_t s_n;
    if (zone == 255) return 0;
    if (!pk_68fd34(rec[PK_STAGE], 6)) return 0;
    if (rec[PK_AREA] != 1) return 0;                          /* 0x69dbf0(sQuest, area) = area off stage 13 */
    if (zone >= 12) { pk_stub(&s_n, "0x68886c zone id past the stage 6 table (4U reads on)", zone, 0); return 0; }
    return &k_zone_s6a1[zone];
}

/* 4U 0x68a938(mgr, zone, out) (C): a zone's centre: a ball's point, a capsule's middle (a + b) * 0.5, out[3] = 0.
 * Without a zone 4U copies the three words at 0x10e6378 (a run-time constant, not in the file: STUB, zeros). */
void pk_68a938(const dlx_pack_zone *zone, float *out)
{
    static uint32_t s_n;
    if (!zone) {
        pk_stub(&s_n, "0x68a938 without a zone (4U copies 0x10e6378)", 0, 0);
        out[0] = out[1] = out[2] = 0.0f;
    } else if (zone->type != 0) {
        out[0] = (zone->a[0] + zone->b[0]) * 0.5f;
        out[1] = (zone->a[1] + zone->b[1]) * 0.5f;
        out[2] = (zone->a[2] + zone->b[2]) * 0.5f;
    } else {
        out[0] = zone->a[0]; out[1] = zone->a[1]; out[2] = zone->a[2];
    }
    out[3] = 0.0f;
}

/* 4U 0x689010(mgr, record, zone id) (C): the pack's home from a zone: +0x30 = its centre, +0x40 = its radius,
 * +0x48 = the id; no such zone: home (0, 0, 0, 0), radius 1500, +0x48 = 255 */
void pk_689010(uint8_t *rec, uint32_t zone)
{
    const dlx_pack_zone *z = pk_68886c(rec, zone);
    float *home = &FIELD(float, rec, PK_HOME);
    if (z) {
        pk_68a938(z, home);
        FIELD(float, rec, PK_HOME_R) = z->r;
        rec[PK_ZONE] = (uint8_t)zone;
        return;
    }
    home[0] = home[1] = home[2] = home[3] = 0.0f;
    FIELD(float, rec, PK_HOME_R) = 1500.0f;
    rec[PK_ZONE] = 255;
}

/* 4U 0x68ea10(mgr, record) (C): picks the home zone from the descriptor's list +0x10 ({stage, {area, {+0x19 value,
 * zone}}}) and tail-calls 0x689010; without a list or a match the zone is 0. Kinds 3 / 4 / 5 have no list (desc):
 * always 0x689010(record, 0); a zone byte 255 in the list (no call at all) cannot happen. */
void pk_68ea10(uint8_t *rec)
{
    pk_689010(rec, 0);
}

/* 4U 0x20d1a0(capsule {a, b, r}, p) -> 1 inside: the body of ems049_move.c's h_20d1a0 (static there; C, literal) */
static float pk_sqrt(float x)
{
    float r;
    __asm__("vsqrt.f32 %0, %1" : "=t"(r) : "t"(x));
    return r;
}

static int pk_20d1a0(const float *a, const float *b, float r, const float *p)
{
    float d[3] = {b[0] - a[0], b[1] - a[1], b[2] - a[2]}, w[3] = {p[0] - a[0], p[1] - a[1], p[2] - a[2]};
    float dd = d[0] * d[0] + d[1] * d[1] + d[2] * d[2];
    if (dd < 1.1920928955078125e-07f) return w[0] * w[0] + w[1] * w[1] + w[2] * w[2] <= r * r;
    float inv = 1.0f / pk_sqrt(dd), u[3] = {d[0] * inv, d[1] * inv, d[2] * inv};
    float len = u[0] * d[0] + u[1] * d[1] + u[2] * d[2], t = u[0] * w[0] + u[1] * w[1] + u[2] * w[2];
    if (t >= len) t = len;
    if (0.0f > t) t = 0.0f;
    float c[3] = {w[0] - u[0] * t, w[1] - u[1] * t, w[2] - u[2] * t};
    return !(r * r < c[0] * c[0] + c[1] * c[1] + c[2] * c[2]);
}

/* 4U 0x683030(mgr, record, zone id, pos, s0 = margin) (C): 1 = pos lies in the zone widened by the margin (ball:
 * distance to a <= radius + margin; capsule a..b with radius + margin, 0x20d1a0). Zone id 255 or no such zone: in
 * the ball of the pack's home (+0x30, radius +0x40; the margin is not used there). */
int pk_683030(const uint8_t *rec, uint32_t zone, const float *pos, float margin)
{
    const dlx_pack_zone *z = zone != 255 ? pk_68886c(rec, zone) : 0;
    if (!z) {
        const float *h = &FIELD(float, rec, PK_HOME);
        float dx = pos[0] - h[0], dy = pos[1] - h[1], dz = pos[2] - h[2], r = FIELD(float, rec, PK_HOME_R);
        return dx * dx + dy * dy + dz * dz <= r * r;
    }
    if (z->type == 1) return pk_20d1a0(z->a, z->b, z->r + margin, pos) != 0;
    float dx = pos[0] - z->a[0], dy = pos[1] - z->a[1], dz = pos[2] - z->a[2], r = z->r + margin;
    return dx * dx + dy * dy + dz * dz <= r * r;
}

/* 4U 0x684bcc(mgr, record, enemy) (C): 1 = the enemy belongs to this record: not gone (0x917620), not in the
 * actions 11 / 12 / 14, its kind is the record's, and its group is the record's (and not 255). An enemy of another
 * group of the same kind also counts when both records name the same leader group (+0x1b, not 255). Dropped (desc):
 * flag 8 (records of one area count as one pack). */
int pk_684bcc(const uint8_t *rec, void *e)
{
    if (pk_gone(e)) return 0;
    uint32_t cat = FIELD(uint8_t, e, EN_ACT_CAT);
    if (cat == 11 || cat == 14 || cat == 12) return 0;
    uint32_t kind = rec[PK_KIND], group = pk_group(e);
    if (dlx_pack_kind(pk_variant(e)) == kind && group == rec[PK_GROUP] && group != 255) return 1;
    const uint8_t *o = dlx_pack_find(kind, group);
    if (!o) return 0;
    if (rec[PK_LEAD_GROUP] == o[PK_LEAD_GROUP] && rec[PK_LEAD_GROUP] != 255) return 1;
    return 0;                                                 /* (desc: flag 8 -> same area) */
}

/* 4U 0x68e280(mgr, record) (C): 1 = the pack is empty on the map but a member waits in the spawn table for the
 * player's area ([sMain+0xc90]): 0 when the record is not this machine's, 0 as soon as one living enemy passes
 * 0x684bcc; then the spawn table decides. SPAWN TABLE (file head): no GU twin, so here the answer after the member
 * test is 0 = "nobody waits" (logged). */
int pk_68e280(const uint8_t *rec)
{
    static uint32_t s_n;
    if (!rec[PK_OWNED]) return 0;
    for (uint32_t i = 0; i < 32; i++) {
        void *e = s_mgr.slot[i];
        if (e && !pk_gone(e) && pk_684bcc(rec, e)) return 0;
    }
    pk_stub(&s_n, "0x68e280 spawn table (no GU twin: nobody waits)", rec[PK_KIND], rec[PK_GROUP]);
    return 0;
}

/* 4U 0x688944(mgr, record, area) (C): where the large monsters are, seen from an area: 0 = one is in that area,
 * 1 = one is in an area linked to it (0x6c1a9c(sStage, area, its area)), 2 = neither. Counted: every living enemy
 * (0x917620) that is not dying (0x923688), has all bits of the descriptor's mask (1 = large, W+0x1b4) and is not
 * the kind's leader em. This looks at OTHER species: GU's 10 monster slots stand in for 4U's 32 (file head, S).
 * STUBS: 0x6c1a9c (the stage's area links: no GU twin -> never 1); 0x923688's clause "em 9 / 10 with W+0x1c9
 * bit 0" (which GU IDs those are was not looked up). */
uint32_t pk_688944(const uint8_t *rec, uint32_t area)
{
    static uint32_t s_n;
    void *mgr = DLX_PACK_MGR;
    (void)rec;
    for (uint32_t k = 0; mgr && k < 10; k++) {
        uint8_t *e = pkEnemyAt(mgr, k);
        if (!e || pk_gone(e)) continue;                       /* 0x917620, and 0x923688's 11 / 14 / 12-255 */
        if (e[PK_EN_SMALL]) continue;                         /* mask 1 & ~W+0x1b4 */
        /* em == the leader em 0: no such enemy (desc) */
        if (e[PK_EN_AREA] == area) return 0;
        pk_stub(&s_n, "0x6c1a9c area link test (no GU twin: not linked)", area, e[PK_EN_AREA]);
    }
    return 2;
}

/* 4U 0x689348(mgr, record) (C): the area the pack should move to, from the descriptor's list +0xc ({stage, {area,
 * list of areas}}): the first listed area 0x688944 does not answer 0 for, else the first of the list; 255 without a
 * list or a match. Kinds 3 / 4 / 5 have no list (desc): always 255. */
uint32_t pk_689348(const uint8_t *rec)
{
    (void)rec;
    return 255;
}

/* 4U 0x68d9d0(mgr, record, enemy, type, a1, a2, force) (C; the last three on the stack): turns what 0x91e594 says
 * about the enemy into the pack's target pair: type 1 with a1 == 2 -> (0, a2); type 2 -> (1, a2); type 3 with
 * a1 == 2 -> (2, a2); anything else -> (255, 0); a type above 4 at the call -> (0, 255) without asking. force: set
 * with 0x68d25c, else with 0x686dd4.
 * STUB: 0x91e594(enemy, &type, &a1, &a2, 0), the base's range resolver (it rewrites the three bytes from the enemy's
 * mode byte W+0x78e7): no GU twin compared -> the three values stay as passed (logged). */
void pk_68d9d0(uint8_t *rec, void *enemy, uint32_t type, uint32_t a1, uint32_t a2, uint32_t force)
{
    static uint32_t s_n;
    uint32_t t = 255, id = 0;
    type &= 0xff; a1 &= 0xff; a2 &= 0xff;
    if (type > 4) {
        t = 0; id = 255;
    } else {
        (void)enemy;
        pk_stub(&s_n, "0x91e594 range resolver (no GU twin: values as passed)", type, a1 << 8 | a2);
        if (type == 1) { if (a1 == 2) { t = 0; id = a2; } }
        else if (type == 2) { t = 1; id = a2; }
        else if (type == 3 && a1 == 2) { t = 2; id = a2; }
    }
    if (force) pk_68d25c(rec, t, id);
    else pk_686dd4(rec, t, id);
}

/* 4U 0x68c4d8(mgr, record, state, arg, arg5) (C): sets the pack's state. A record this machine does not run only
 * notes the wish in +0xd. Else: the target pair is cleared (255, 0) unless the state is 4 / 5 / 6; +0xc = +0xd =
 * state; the steps +0xe / +0xf and the timers +0x28 / +0x2c = 0; +5 = arg5; the kind's state callback (record, the
 * state before, arg); the claim +0x4c / +0x4d = 0 / 255; message 1. Dropped (desc): flag 1 (a pack with a leader is
 * set on every machine and sends nothing with flag 4), flag 4 (no wish byte). */
void pk_68c4d8(uint8_t *rec, uint32_t state, uint32_t arg, uint32_t arg5)
{
    if (!rec[PK_OWNED]) { rec[PK_WANT] = (uint8_t)state; return; }
    if (state != 4 && state != 5 && state != 6) pk_68d25c(rec, 255, 0);
    uint32_t old = rec[PK_STATE];
    rec[PK_STATE] = (uint8_t)state;
    rec[PK_WANT] = (uint8_t)state;
    rec[PK_0E] = 0;
    rec[PK_0F] = 0;
    FIELD(float, rec, PK_T_2C) = 0.0f;
    FIELD(float, rec, PK_T_28) = 0.0f;
    rec[PK_ARG5] = (uint8_t)arg5;
    const dlx_pack_cb *cb = pk_cb(rec);
    if (cb && cb->state) cb->state(rec, old, arg);            /* 0x68c598 */
    rec[PK_CLAIM] = 0;
    rec[PK_CLAIM_AREA] = 255;
    pk_683a5c(rec, 1, 0);                                     /* NET: message 1 (0x68c5dc) */
}

/* 4U 0x6857a4(mgr, group, kind, area) (C): the record of (kind, group); when there is none, a free one (kind byte
 * 0) is set up: group, state 0, stage, area, target pair (0, 0) through 0x68d25c, timers 0 (+0x24 = -1), home
 * (0, 0, 0) with radius 0, zone 255, +0x4b = 255, leader none, then the kind's create callback, +0x49 = +0x4b - 1,
 * and who runs it: with flag 2 always this machine; else the first present player (0x6832c8), this machine when
 * that is its own index or nobody. 0 when all ten are used.
 * Here (PER MACHINE, file head): the record is always this machine's, +3 = +0x10 = the own index (offline 4U's
 * 0x6832c8 is "index != my own", the same result; online 4U gives a guest +2 = 0 and the owner's messages). */
uint8_t *pk_6857a4(uint32_t group, uint32_t kind, uint32_t area)
{
    uint8_t *rec = dlx_pack_find(kind, group);
    if (rec) return rec;
    for (uint32_t i = 0; i < 10 && !rec; i++) if (s_pack[i][PK_KIND] == 0) rec = s_pack[i];
    if (!rec) return 0;
    rec[PK_GROUP] = (uint8_t)group;
    rec[PK_STATE] = 0;
    rec[PK_0E] = 0;
    rec[PK_0F] = 0;
    rec[PK_STAGE] = (uint8_t)pk_stage4u();                    /* [[0xfb6b7c]+0xc8c] */
    rec[PK_AREA] = (uint8_t)area;
    rec[PK_TGT_OLD] = 255;
    rec[PK_TGT_OLD + 1] = 255;
    pk_68d25c(rec, 0, 0);
    FIELD(float, rec, PK_T_TGT) = 0.0f;
    FIELD(float, rec, PK_T_24) = -1.0f;
    FIELD(float, rec, PK_T_28) = 0.0f;
    FIELD(float, rec, PK_T_2C) = 0.0f;
    FIELD(float, rec, PK_T_44) = 0.0f;
    rec[PK_ALIVE_N] = 0;
    rec[PK_MEMBER_N] = 0;
    rec[PK_4A] = 0;
    rec[PK_4B] = 255;
    rec[PK_LEAD_GROUP] = 255;
    FIELD(void *, rec, PK_LEADER) = 0;
    FIELD(float, rec, PK_HOME) = 0.0f;
    FIELD(float, rec, PK_HOME + 4) = 0.0f;
    FIELD(float, rec, PK_HOME + 8) = 0.0f;                    /* +0x3c is not written (C) */
    FIELD(float, rec, PK_HOME_R) = 0.0f;
    rec[PK_ZONE] = 255;
    rec[PK_19] = 255;
    rec[PK_CLAIM] = 0;
    rec[PK_CLAIM_AREA] = 255;
    rec[PK_PAUSE] = 0;
    rec[PK_KIND] = (uint8_t)kind;
    const dlx_pack_cb *cb = pk_cb(rec);
    if (cb && cb->create) cb->create(rec);                    /* 0x6858f4 */
    rec[PK_49] = (uint8_t)(rec[PK_4B] - 1);
    FIELD(float, rec, PK_LOST_T) = 0.0f;
    rec[PK_OWNED] = 0;
    /* 0x685928 (desc: flag 2 not set) .. 0x68598c, PER MACHINE */
    rec[PK_OWNER] = (uint8_t)pkLocalIndex();
    rec[PK_OWNED] = 1;
    rec[PK_OWNER0] = rec[PK_OWNER];
    rec[PK_SERIAL] = 0;
    rec[PK_ARG5] = 0;
    logf("delex: pack record %u made: kind %u group %u area %u stage %u zone %u, run by this machine (player %d)",
         (uint32_t)(rec - s_pack[0]) / PK_SIZE, kind, group, area, rec[PK_STAGE], rec[PK_ZONE],
         (int32_t)(int8_t)rec[PK_OWNER]);
    return rec;
}

/* 4U 0x68748c(mgr) (C): a record for every living enemy (0x917620) whose group W+0x79ba is not 255:
 * 0x6857a4(group, 0x6834b4(em, W+0x797e), area W+0x14c). Then the same for the spawn table's entries (active, +8
 * not 1 / 2, group +9 not 255: kind from em +2 / variant +3, area +0xa). SPAWN TABLE (file head): that second loop
 * is not ported, so a pack's record appears with its first Delex in the map, not before. */
void pk_68748c(void)
{
    for (uint32_t i = 0; i < 32; i++) {
        void *e = s_mgr.slot[i];
        if (!e || pk_gone(e)) continue;
        uint32_t group = pk_group(e);
        if (group == 255) continue;
        pk_6857a4(group, dlx_pack_kind(pk_variant(e)), FIELD(uint8_t, e, PK_EN_AREA));
    }
}

/* 4U 0x68b640(mgr, record, member list, n) (C; the path of the kinds that are not 6 / 8 / 9 / 10): each member gets
 * its rank W+0x79bc = its place in the list; +0x4a = how many have W+0x79bd != 255; when the pack is larger than
 * +0x4b and +0x4b - +0x4a > 0: +0x49 = that difference - 1, then, walking the list from the front while the place
 * is <= +0x49, +0x49 grows by one for each member with W+0x79bd != 255 (so +0x49 is the highest rank that may
 * attack). 4U keeps a flag byte per member on its stack (all 0 on this path) and does not bound the walk; here it
 * stops at the list's end. */
void pk_68b640(uint8_t *rec, void **list, int32_t n)
{
    rec[PK_4A] = 0;
    for (int32_t k = 0; k < n; k++) {
        *dlx_pack_w(list[k], 0x79bc) = (uint8_t)k;
        if (*dlx_pack_w(list[k], 0x79bd) != 255) rec[PK_4A]++;
    }
    int32_t room = rec[PK_4B];
    if (n <= room) return;
    room -= rec[PK_4A];
    if (room <= 0) return;
    rec[PK_49] = (uint8_t)(room - 1);
    for (int32_t k = 0; ; ) {
        if (k < n && *dlx_pack_w(list[k], 0x79bd) != 255) rec[PK_49]++;
        k++;
        if (!((int32_t)rec[PK_49] >= k)) break;
        if (k >= n) break;                                    /* port-only bound (4U reads past the list) */
    }
}

/* 4U 0x6860e0(mgr) (C; the tail of 0x68fe54): the members of every record. Per record that is in use and not
 * paused (+0x1a != 1): +0x12 = 0; every enemy that passes 0x684bcc gets its index W+0x79bb = +0x12, goes into the
 * list, +0x12 grows; an enemy of another group marks the later record of its own (kind, group) as done; then
 * 0x68b640 on the record that carries the leader group (+0x1b; the record itself without one). A record marked done
 * copies +0x12 from the earlier record of the same kind and leader group.
 * 4U quirk kept (C, 0x686210): the search for "the later record" starts at the ENEMY's slot index + 1, not at the
 * record's index, and walks the records after the current one; here the slot index is the member slot's, and a walk
 * past the tenth record stops (4U reads on).
 * Dropped (desc: only the kinds 6 / 8 / 9 / 10, 0x686268): +0x4b / +0x49 by the quest rank 0x69ae70.
 * SPAWN TABLE (file head): the loop 0x686340 (waiting members count into +0x12 too) is not ported. */
void pk_6860e0(void)
{
    uint8_t done[10] = {0};
    void *list[32];
    for (uint32_t i = 0; i < 10; i++) {
        uint8_t *rec = s_pack[i];
        if (done[i]) {
            for (uint32_t j = 0; j < i; j++) {
                const uint8_t *o = s_pack[j];
                if (rec[PK_KIND] == o[PK_KIND] && rec[PK_LEAD_GROUP] != 255 && rec[PK_LEAD_GROUP] == o[PK_LEAD_GROUP])
                    rec[PK_MEMBER_N] = o[PK_MEMBER_N];
            }
            continue;
        }
        done[i] = 1;
        if (rec[PK_KIND] == 0 || rec[PK_PAUSE] == 1) continue;
        rec[PK_MEMBER_N] = 0;
        for (uint32_t s = 0; s < 32; s++) {
            void *e = s_mgr.slot[s];
            if (!e || !pk_684bcc(rec, e)) continue;
            *dlx_pack_w(e, 0x79bb) = rec[PK_MEMBER_N];
            list[rec[PK_MEMBER_N]] = e;
            rec[PK_MEMBER_N]++;
            uint32_t group = pk_group(e);
            if (group == rec[PK_GROUP]) continue;
            for (uint32_t r = s + 1, p = i + 1; r < 10 && p < 10; r++, p++) {
                if (s_pack[p][PK_KIND] == rec[PK_KIND] && s_pack[p][PK_GROUP] == group) { done[r] = 1; break; }
            }
        }
        if (rec[PK_MEMBER_N] != 0) {
            uint8_t *lead = rec;
            if (rec[PK_LEAD_GROUP] != 255) {
                uint8_t *o = dlx_pack_find(rec[PK_KIND], rec[PK_LEAD_GROUP]);
                if (o) lead = o;
            }
            pk_68b640(lead, list, rec[PK_MEMBER_N]);
        }
    }
}

/* 4U 0x68fe54(mgr) (C): the per-frame record loop. Per record in use with a state other than 255:
 *   - 0x689740 (NET: owner hand-over, nothing offline);
 *   - the leader: +0x1b = 255, +0x1c = 0, then the living enemy whose em is the descriptor's leader em. Dropped
 *     (desc): the leader em of the kinds 3 / 4 / 5 is 0 and no enemy has em 0, so the whole search (0x68feb8..
 *     0x68ffec) never matches: the two fields stay 255 / 0 for the frame callback, which sets the leader itself;
 *   - +0x11 = the living members: not gone, W+0x797d == 1 (rec+0x5cb5, file head), action not 11 / 12 / 14, the record's
 *     kind and group (not 255). SPAWN TABLE: the waiting entries (0x6900cc) are not counted.
 * Then per record in use, state not 255, not paused: the timers +0x44 and +0x20 += dt, +0x24 += dt while it is
 * >= 0, and the kind's frame callback (record). Then 0x6860e0. */
void pk_68fe54(void)
{
    for (uint32_t i = 0; i < 10; i++) {
        uint8_t *rec = s_pack[i];
        if (rec[PK_KIND] == 0 || rec[PK_STATE] == 255) continue;
        /* 0x689740(mgr, record): NET */
        rec[PK_LEAD_GROUP] = 255;
        FIELD(void *, rec, PK_LEADER) = 0;
        /* (desc: PK_EM4U never is DESC_LEAD_EM) */
        rec[PK_ALIVE_N] = 0;
        for (uint32_t s = 0; s < 32; s++) {
            void *e = s_mgr.slot[s];
            if (!e || pk_gone(e)) continue;
            if (FIELD(uint8_t *, e, EN_RECORD)[PKR_797D] != 1) continue;   /* 0x690048 */
            uint32_t cat = FIELD(uint8_t, e, EN_ACT_CAT);
            if (cat == 11 || cat == 14 || cat == 12) continue;
            if (dlx_pack_kind(pk_variant(e)) != rec[PK_KIND]) continue;
            uint32_t group = pk_group(e);
            if (group == 255 || group != rec[PK_GROUP]) continue;
            rec[PK_ALIVE_N]++;
        }
    }
    float dt = pk_dt();
    for (uint32_t i = 0; i < 10; i++) {
        uint8_t *rec = s_pack[i];
        if (rec[PK_KIND] == 0 || rec[PK_STATE] == 255 || rec[PK_PAUSE] == 1) continue;
        FIELD(float, rec, PK_T_44) += dt;
        FIELD(float, rec, PK_T_TGT) += dt;
        if (FIELD(float, rec, PK_T_24) >= 0.0f) FIELD(float, rec, PK_T_24) += dt;
        const dlx_pack_cb *cb = pk_cb(rec);
        if (cb && cb->frame) cb->frame(rec);                  /* 0x6901e0 */
    }
    pk_6860e0();
}

/* ---------------------------------------------------------------------------------------------------------------
 * GU's pack lookups answered from the port's pack (test 10, 2026-12-13: "they never attack")
 * ---------------------------------------------------------------------------------------------------------------
 * What went wrong (log of test 10; C for the script, S for the reason): the only actions two Delex ran in over three
 * minutes were 6/5, 6/0, 6/6, 6/7, 6/9 in a loop. That is em062's AI script g0 s10, line for line (`6/5`, s13 = 6/0,
 * `6/6`, `6/7`, `6/9`; 6/5 is in no other script). 4U reaches s10 from the entry script g0 s0 only through the else
 * branch of its first command, 0x0e = "this monster has a pack record" (4U 0x94fffc: 0x6834b4 + 0x683590, no record
 * -> the else body `20 0a`): s10 is 4U's behaviour of a Delex WITHOUT a pack. With a record s0 goes on to the
 * variant switch (op 0x29 = W+0x797e) and a variant-1 Delex runs s11, the ship pack's script (below).
 * GU's twin of every such command asks GU's manager: kind = 0x492d0(ID, variant) -> 0x62e24, record = 0x492a8(kind,
 * group) -> 0x62ca4. GU's manager knows no Delex kind (1 for 0x1031) and the port keeps its records itself, so the
 * AI saw "no pack" while the port's driver ran beside it, unasked. Only command 0x13 had a hook (ems049_ai13.c).
 * The callers of 0x492d0 in GU (13; every one hands the kind straight to 0x492a8, C) and what they read of the
 * record, 4U offset -> GU offset (each read in both bodies, C):
 *   op 0x0e 0x86668 [4U 0x94fffc]: record or none
 *   op 0x13 0x86970 [0x950348]: +0x49 / +0x4b, the same in GU (own hook, runs before these)
 *   op 0x19 0x86b78 [0x9506f0]: the target pair +0x13 / +0x14 -> GU +0xf / +0x10
 *   op 0x26 0x871d4 [0x950f04]: the state +0xc -> GU +0x9
 *   op 0x3e 0x87b44 [0x951b24]: the step +0xf -> GU +0xc
 *   the base's target code 0xc56d4 (area +0x18 -> GU +0x14 must be the monster's, then radius +0x40 and home +0x30,
 *     the same offsets), 0xc5ca0 / 0xc5d20 (home +0x30, radius +0x40; 4U 0x91e594's modes 3 / 8)
 *   ops 0x12 / 0x15 / 0x25 / 0x27 / 0x32 / 0x45 (0x868d8, 0x86aec, 0x87140, 0x872cc, 0x87644, 0x87ed4): NOT in
 *     em062's table (scratch dump of its EMC), so never run for a Delex; their record reads were not compared.
 * The fix: two entry hooks on GU's wrappers. dlx_pack_kind @0x492d0 answers a private kind 0xd0 | 4U kind for
 * Delex's ID only; dlx_pack_find @0x492a8 answers that kind (and no other) with a VIEW of the port's record in GU's
 * layout: the fields above, nothing else (GU's other offsets are not known and no reader of the view needs them).
 * GU's own manager calls 0x62e24 / 0x62ca4 directly, not the wrappers: it never sees the private kind.
 * Deviation left (S): 4U's target search 0x91e594 tests a capsule zone (the six side lanes) as a capsule; GU's twin
 * has the ball home + radius only (0xc5da0). The lanes lie 1100 and more off the ship's deck: no hunter stands in
 * either shape.
 * What the ship pack's script s11 does in 4U (C, the EMC and the handlers): target slot 0 = the pack's home (`1b 00
 * 05 07`), then by the pack's step (op 0x3e): 0 lane / 3 far point: swim there (6/31, or 6/29 on the home's side);
 * 1: on sand (AI condition 3) swim to its own map point 0..3 beside the deck zone (`1b 00 05 08 n`, 6/30) and jump
 * out of the sand (3/5); on the deck the leap 7/7; 2: on sand 6/33, on the deck 7/8. No spit (7/2 is the kind 3's).
 * So a ship-pack Delex attacks only while the pack's step is 1 / 2 (20 % of the rolls, every 480 frames).
 * Multiplayer: the hooks read this machine's own record for this machine's own Delex (file head); nothing is sent.
 * Cost: two compares per call for every other monster; the wrappers are called from AI pack commands and the
 * target search only. */
#define DLX_GU_KIND   0xd0u            /* | 4U kind 3 / 4 / 5; GU's own kinds are 1..10 (0x62e24) */
#define GU_ST         0x09             /* GU record offsets (above, C) */
#define GU_STEP       0x0c
#define GU_TGT        0x0f
#define GU_TGT_ID     0x10
#define GU_AREA       0x14
enum { R0, R1, R2, R3, R4, R5, R12, LR };   /* the trampoline's register block (module/build.py trampoline()) */

static uint8_t s_view[10][PK_SIZE];

static uint8_t *pk_gu_view(const uint8_t *rec)
{
    uint8_t *v = s_view[(uint32_t)(rec - s_pack[0]) / PK_SIZE];
    for (uint32_t i = 0; i < PK_SIZE; i++) v[i] = 0;
    v[0] = (uint8_t)(DLX_GU_KIND | rec[PK_KIND]);
    v[1] = rec[PK_GROUP];
    v[GU_ST] = rec[PK_STATE];
    v[GU_STEP] = rec[PK_0F];
    v[GU_TGT] = rec[PK_TGT];
    v[GU_TGT_ID] = rec[PK_TGT_ID];
    v[GU_AREA] = rec[PK_AREA];
    FIELD(void *, v, PK_LEADER) = FIELD(void *, rec, PK_LEADER);
    for (uint32_t i = PK_HOME; i < PK_HOME_R + 4; i++) v[i] = rec[i];
    v[PK_ZONE] = rec[PK_ZONE];
    v[PK_49] = rec[PK_49];
    v[PK_4A] = rec[PK_4A];
    v[PK_4B] = rec[PK_4B];
    return v;
}

static uint32_t s_gu_kind = 255;       /* log only: what GU's own 0x62e24 says for the ID (dlx_pack_kind_c) */

/* entry hook @0x492d0(r0 = monster ID, r1 = spawn byte 3): Delex -> the private kind */
int dlx_pack_kind_c(uint32_t *regs)
{
    if ((regs[R0] & 0xffff) != DELEX_EM_ID) return 0;
    if (s_gu_kind == 255) s_gu_kind = DLX_PACK_MGR ? dlxPackKind(DLX_PACK_MGR, DELEX_EM_ID) : 254;
    regs[R0] = DLX_GU_KIND | dlx_pack_kind(regs[R1] & 0xff);
    return 1;
}

/* entry hook @0x492a8(r0 = kind, r1 = group): the private kind -> the view of the port's record, or 0. The log
 * (bounded) names the asking site by its return address: the first three answers of each, and for the AI's step
 * command 0x3e every change of the step. The first line also says what GU's own manager would have answered. */
int dlx_pack_find_c(uint32_t *regs)
{
    static const struct { uint32_t ret; const char *what; } k_site[7] = {
        {0x866bc, "AI 0x0e has a pack"}, {0x86bb4, "AI 0x19 pack target"}, {0x87214, "AI 0x26 pack state"},
        {0x87b84, "AI 0x3e pack step"}, {0xc56e8, "target point: pack home"}, {0xc5cb4, "target search mode 3"},
        {0xc5d34, "target search mode 8"},
    };
    static uint8_t s_n[8], s_step = 255, s_said;
    static uint32_t s_lines;
    uint32_t kind = regs[R0] & 0xff, group = regs[R1] & 0xff, site = 7, ret = regs[LR] - MAIN_BASE;
    if ((kind & 0xf8) != DLX_GU_KIND) return 0;
    uint8_t *rec = dlx_pack_find(kind & 7, group);
    for (uint32_t i = 0; i < 7; i++) if (k_site[i].ret == ret) site = i;
    if (!s_said) {
        s_said = 1;
        void *gu = DLX_PACK_MGR && s_gu_kind < 254 ? dlxPackFind(DLX_PACK_MGR, s_gu_kind, group) : 0;
        logf("delex: pack lookups now answered by the port's pack; GU's own manager: kind %u for a Delex, its record "
             "of group %u: %s", s_gu_kind, group, gu ? "exists (it is not the Delex pack)" : "none");
    }
    int say = s_n[site] < 3;
    if (site == 3 && rec && rec[PK_0F] != s_step) { s_step = rec[PK_0F]; say = 1; }
    if (say && s_lines < 120) {
        s_lines++;
        if (s_n[site] < 255) s_n[site]++;
        if (rec)
            logf("delex: pack asked by %s (%x): kind %u group %u -> state %u step %u/%u zone %u target %u/%u area %u "
                 "home %d %d %d r %d", site < 7 ? k_site[site].what : "another site", ret, kind & 7, group,
                 rec[PK_STATE], rec[PK_0F], rec[PK_0E], rec[PK_ZONE], rec[PK_TGT], rec[PK_TGT_ID], rec[PK_AREA],
                 (int32_t)FIELD(float, rec, PK_HOME), (int32_t)FIELD(float, rec, PK_HOME + 4),
                 (int32_t)FIELD(float, rec, PK_HOME + 8), (int32_t)FIELD(float, rec, PK_HOME_R));
        else
            logf("delex: pack asked by %s (%x): kind %u group %u -> NO record", site < 7 ? k_site[site].what :
                 "another site", ret, kind & 7, group);
    }
    regs[R0] = rec ? (uint32_t)pk_gu_view(rec) : 0;
    return 1;
}

/* 4U 0x68f5c8 (C, in 0x68f4e0): an object whose unit state ([object+4] & 7, GU this+0xc & 7: the pair
 * dala_shell038.c uses, S) is not 1 / 2 leaves its slot */
static void pk_clean(void)
{
    for (uint32_t i = 0; i < 32; i++) {
        void *e = s_mgr.slot[i];
        if (e && (FIELD(uint32_t, e, 0xc) & 7) - 1 >= 2) dlx_pack_member_del(e);
    }
}

/* the pack part of 4U's manager frame 0x68f4e0, in its order (file head lists what is left out): the slot clean-up,
 * 0x68748c, the frame counter mgr+0x137a, 0x68fe54 (with 0x6860e0). Every Delex calls this once per frame; the
 * first member of the list runs it, so it runs once per frame (4U's manager runs before the enemies; here it runs
 * inside the first Delex's frame: port-only order). */
void dlx_pack_frame(void *self)
{
    static uint8_t s_said;
    uint32_t i = 0;
    while (i < 32 && !s_mgr.slot[i]) i++;
    if (i == 32 || s_mgr.slot[i] != self) return;
    if (!s_said) {
        s_said = 1;
        logf("delex: pack driver runs on this machine (player %d) for its own Delex, as 4U's kind 4; no pack message "
             "is sent or read, 4U's spawn table is not ported", pkLocalIndex());
    }
    pk_clean();
    pk_68748c();
    if (s_mgr.frames == 0) s_mgr.frames++;                    /* 0x68f9cc (0x68aa90 on the first frame: not ported) */
    pk_68fe54();
}
