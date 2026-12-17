/* em092_ship.c: the Dragonship side of uEm092_00 (Dah'ren Mohran = 4U uEm046): ship actions (deck tilt), the ship's
 * busy test, ship damage, and the gong flags 4U keeps in sQuest. Marks: C = read in code, S = strong, G = guess.
 *
 * Ship action, 4U helper 0x832d00(this, idx) (C):
 *   0x6c5e28(stage [0xfcf45c], mType 2, idx, 0): the FIRST KowareObj of the stage list (+0x3f4, count +0x454) whose
 *   mType (+0x4e) is 2 gets command idx through 0x1d23a0 (no area filter). 0x1d23a0's jump table: commands 6..17 ->
 *   only when 0x244754 (the session host test) -> 0x1d2a10(kobj, idx + 9, 0, 0, [sp] 0) = play action idx + 9. So the
 *   handlers' idx 8..15 play the ship's actions 17..24 (the m06a01d-s00 actions have IDs 15..28, C: map study).
 *   Then SE 206 via 0x312484(sound mgr [0xfccd6c], 206, this, &(0, 250, 0, 0), area W+0x14c, -2): Dah'ren's own
 *   request 206 at the fixed world point (0, 250, 0), in areas 1 and 2 alike (C).
 * GU (C unless marked):
 *   - KowareObjs: manager *[0x18977a0], list +0x21c (24 slots), count +0x27c (0x501ec0 / 0x504d80 loop over them);
 *     KowareObj +0x182 area, +0x188 mId, +0x189 mType (the mType special cases 12 / 17 / 18 at 0x504a4c / 0x504da0 /
 *     0x504f14 read +0x189), +0x184 status, +0x185 current action.
 *   - GU's command switch 0x514f9c has NO case for commands 1..19 (table at 0x514fc8: all -> return 0x515310; 20..23 ->
 *     action cmd + 9), so 4U's command path does not exist in GU. Its play function does: GU 0x515328(kobj, action,
 *     r2, r3, [sp]) = 4U 0x1d2a10 (same arguments: equal-action return, status 4 if r3 / 5 if [sp] / else 3 written to
 *     +0x184 (4U +0xb1), action to +0x185 (4U +0xb2), kod state through 0x5011c0 (4U 0x6c55d8)), and it sends GU's own
 *     net message when online (0x5153e8). So: 0x515328(kobj, idx + 9, 0, 0, 0).
 *   - 4U's host gate 0x244754: no GU twin found (the pairs.tsv W pair 0x227b3c is netMsg(net, kind), not a host test).
 *     Stand-in: this machine controls the monster (this+0x7420 = 4U W+0x1d9) (G, OPEN): one machine plays it.
 *   - The ship of the Great Desert alias is m26a01d-k01 (area 1, mType 2, mId 1; maps/4u/great_desert plan); area 2 has
 *     only the static ship (c00..c08 in the set scheduler, no mType-2 KowareObj, C: map study), so 4U's search finds
 *     the area-1 ship there too. Port-only: nothing is played off the desert alias (dah_on_desert), where a GU stage's
 *     own mType-2 KowareObj would be found.
 *   - SE 206: 4U 0x312484 = GU 0x4efb98 (module/shell.h shell_snd_pos; manager *0x1896f5c = 4U *0xfccd6c, C).
 * Ship busy, 4U 0x6c6618(stage, 2) (C): the same search, then 0x1cc320(kobj): status +0xb1 == 6 or the word +0x18c in
 *   4..6 or 10. GU 0x5159a8 is the same body on +0x184 / +0x168 (C). No mType-2 KowareObj -> 0.
 * Ship damage (study 9, FOUND 2026-12-10, C): 4U's only path is Dah'ren's own helper 0x831d48(this, kind), called by his
 *   attack handlers (0x82bf60 7.0, 0x82c17c 7.1, 0x82c428 7.2, 0x82c6a8 7.4, 0x82c85c 7.5, 0x82cc38 7.6, 0x82d08c 7.7,
 *   0x82d898 / 0x82d8e4 7.8 group, 0x82dbb8 7.9): kind < 4 -> damage u16 table 0xfe9614 {30, 60, 120, 20} ->
 *   0x9409b8(this, dmg) (uEnemy: only when W+0x1d9 (controlled) -> 0x6b2830(sQuest, my index, dmg, host) -> offline:
 *   0x6b36d0, online: a net message whose receiver 0x6a18fc calls 0x6b36d0) -> 0x6b36d0(sQuest, dmg): integrity = s16
 *   sQuest+0xad4c (nothing if <= 0 or if sQuest+0xad50 == 100); -= dmg; at <= 0: 0, stage+0x2e60 = 1, 0x6a63d8(sQuest,
 *   2, timer) (quest failed); HUD QDialog 17 "Dragonship Integrity is down to N%." when it crosses 500 / 300 / 100 (N =
 *   50 / 30 / 10: so 4U's full integrity is 1000, S). Then SE 62 (stage request type 4, 0x3127f4(mgr, 62, &pos, area):
 *   area 1 pos (0, 0, 0), area 2 (9960, 0, 0)).
 *   GU: em012's only call of 0x3aec00 (0xd79014): when this+0x7420 (controlled) -> 0x3aec00(*[0x188ad90] = sQuest,
 *   (u32)damage) (C, pc-relative slot read with tools/gu.py pcref). 0x3aec00 lowers u16 +0x1772 in siege phase (+0x1776)
 *   1 / 2, +0x1774 in phase 3, nothing in other phases (C), then 0x3aeab8 (HUD) and net message 102 when online.
 *   The rock volley's hits on the ship are credited by the handler (0x82d898 / 0x82d8e4), not by the shells (C: the
 *   only caller of 0x9409b8 is 0x831d48, the only caller of 0x6b2830 is 0x9409b8).
 * Gong (C): 4U 0x5aa0c0(sQuest): u32 +0xdc94 = 0, u8 +0xdd2a = 0, u8 +0xdd2b = 0, then HUD QDialog 13 "The Hunting Gong
 *   is ready for use." (0x5aa0f0(13, 0)); 0x6a633c(sQuest): +0xdd2b = 1. The strike 0x6bc954(sQuest, hunter): returns
 *   if +0xdd2a; +0xdd2a = 1; +0xdc94 = sQuest+0x803c (the remaining-time countdown, GU sQuest+0x1c); then 0x663474(shell
 *   manager [0xef3cf0], hunter, 1, byte [[hunter+0xe30]]+0x473) = shell case 22 (0x660e88) owned by the hunter. GU's
 *   sQuest has no such bytes: module-owned state here, per quest run (port_quest_run), readers / the strike below. */
#include "game.h"
#include "util.h"
#include "em092.h"
#include "port.h"
#include "shell.h"

/* exported here, not (yet) in em092.h: the coordinator may move them there */
void dah_ship_damage(void *self, float dmg);         /* 4U 0x9409b8(this, dmg) */

uint32_t dah_gong_state(void);                       /* bit 0 struck (4U sQuest+0xdd2a), bit 1 armed (+0xdd2b) */
uint32_t dah_gong_time(void);                        /* 4U sQuest+0xdc94 */
int dah_gong_strike(uint32_t countdown);             /* the state part of 4U 0x6bc954 */

#define STAGE_GIMMICK_MGR 0x18977a0u   /* data word -> GU KowareObj / gimmick manager (stage_doors.c) */
#define MGR_KOBJ          0x21cu       /* uKowareObj *[24] */
#define MGR_KOBJ_COUNT    0x27cu       /* u32 count (0x501ec0) */
#define MGR_KOBJ_MAX      24u
#define KOBJ_MTYPE        0x189u       /* u8 mType [4U +0x4e] */
#define KOBJ_STATUS       0x184u       /* u8 [4U +0xb1] */
#define KOBJ_ACT          0x185u       /* u8 [4U +0xb2] */
#define SHIP_MTYPE        2u
#define SQUEST_PTR        0x188ad90u   /* data word -> sQuest (em012 0xd78c6c, C) */
#define Q_FORT_HP         0x1772u      /* u16 phase 1 / 2, +2 phase 3, +4 u8 siege phase (0x3aec00, C) */

typedef void (*kobjPlay_t)(void *kobj, uint32_t action, uint32_t r2, uint32_t r3, uint32_t sp0);
#define kobjPlay  FN(kobjPlay_t, 0x515328)    /* 4U 0x1d2a10 (C) */
typedef int (*kobjBusy_t)(void *kobj);
#define kobjBusy  FN(kobjBusy_t, 0x5159a8)    /* 4U 0x1cc320 (C) */
typedef void (*fortDamage_t)(void *quest, uint32_t dmg);
#define fortDamage FN(fortDamage_t, 0x3aec00) /* 4U 0x6b36d0's role (C: em012's call) */

/* F_SHIP block (per monster) */
#define FS_LOGGED   (F_SHIP + 0)   /* u8: 1 = the ship search was logged once */
#define FS_DMGLOG   (F_SHIP + 1)   /* u8: damage lines logged */

/* 4U 0x6c5e28 / 0x6c6618 / 0x6c4064: the first KowareObj of the list with mType 2 (no area filter, as 4U) */
static uint8_t *ship_kobj(void)
{
    uint8_t *mgr = *(uint8_t **)MAIN(STAGE_GIMMICK_MGR);
    if (!mgr) return 0;
    uint32_t n = FIELD(uint32_t, mgr, MGR_KOBJ_COUNT);
    if (n > MGR_KOBJ_MAX) n = MGR_KOBJ_MAX;
    for (uint32_t i = 0; i < n; i++) {
        uint8_t *k = FIELD(uint8_t *, mgr, MGR_KOBJ + 4 * i);
        if (k && k[KOBJ_MTYPE] == SHIP_MTYPE) return k;
    }
    return 0;
}

/* 4U 0x832d00(this, idx) */
void dah_ship_act(void *self, uint32_t idx)
{
    static uint32_t s_log;
    static const float k_se_pos[4] = {0.0f, 250.0f, 0.0f, 0.0f};   /* 4U 0x832d70 / 0x832d74: (0, 250, 0, 0) */
    if (dah_on_desert()) {
        uint8_t *k = ship_kobj();
        int play = k && idx >= 6 && idx <= 17 && FIELD(uint8_t, self, EN_CONTROLLED);   /* 0x1d23a0 cases 6..17 */
        if (play) kobjPlay(k, (idx + 9) & 0xff, 0, 0, 0);
        if (++s_log <= 60)
            logf("dahport: ship action %u -> kobj %x action %u %s (status %u act %u) action %u/%u", idx, (uint32_t)k,
                 idx + 9, play ? "played" : "not played", k ? k[KOBJ_STATUS] : 0u, k ? k[KOBJ_ACT] : 0u,
                 FIELD(uint8_t, self, EN_ACT_CAT), FIELD(uint8_t, self, EN_ACT_NUM));
    }
    shell_snd_pos(self, 206, k_se_pos, FIELD(uint8_t, self, EN_AREA_B));   /* 4U SE 206, every machine (as 4U) */
}

/* 4U 0x6c6618(stage, 2): 1 = the ship KowareObj is busy (0x1cc320 = GU 0x5159a8), 0 = not / no ship. em092.h declares
 * it as a pointer: the value is that flag ((void *)1 / 0), not an object (contract correction in the report). */
/* Test 9 (2026-12-13, user: "the ship tips back too late"; log 13-36-45: 6/30 ran at 02:50 and 03:00 and never sent
 * ship action 14, the deck came back only by the 1200 timer at 03:04). 4U (C): the word +0x18c that 0x1cc320 tests is
 * the action record's reactType (u16 record +10, stored at the action's start 0x1cd410 / 0x1cdfac; the ship's actions
 * 19 / 20 carry 5, 17 / 18 carry 7). The action's end clears it (0x1ce718) and the end case of 19 / 20 (0x1cef5c /
 * 0x1cef88) writes 5 again, with status 8 and the 1200 timer: for the whole hold at +-10 deg the ship is "busy", and
 * that is what 6/30 (0x830954) asks before it sends the return 14 / 15 as he swims away past x +-1600. GU (C): the
 * same word +0x168 is set at the start (0x513e18) and cleared at the end (0x513950), but GU's update has no end case
 * for 19 / 20, so in the hold (GU status 2, action 19 / 20; ship_level below) it stayed 0 and 6/30 never sent the
 * return. Here: the hold counts as busy. The word itself is NOT written: GU's hunter reads it through 0x501e60
 * (0x2ae1cc / 0x2e95f4, the twin of 4U 0xb3b124) and a one-frame 5 -> 0 -> 5 between GU's clear and a write here
 * would start the hunter's deck reaction a second time (4U has no gap). Every machine: the KowareObj's action and
 * status are GU's own synced state (0x515328's net message), so the answer is the same on a guest. */
/* the ship in 4U's 19 / 20 hold (GU status 2 with action 19 / 20; 4U: status 8, +0x18c = 5 again, 0x1cef5c /
 * 0x1cef88, C): em092_deck.c reads reactType 5 there, as 4U's hunter does (the word itself is not written, above) */
int dah_ship_hold(void)
{
    uint8_t *k = dah_on_desert() ? ship_kobj() : 0;
    return k && k[KOBJ_STATUS] == 2 && (k[KOBJ_ACT] == 19 || k[KOBJ_ACT] == 20);
}

/* the ship KowareObj's action, status, id (GU +0x188 = 4U +0x4d: GU's reader 0x501e60 matches it with the hunter's
 * +0x1063, C) and area (+0x182 = 4U +0xa8) for em092_deck.c's side camera; 0 = no ship */
int dah_ship_info(uint32_t *act, uint32_t *status, uint32_t *id, uint32_t *area)
{
    uint8_t *k = dah_on_desert() ? ship_kobj() : 0;
    if (!k) return 0;
    *act = k[KOBJ_ACT];
    *status = k[KOBJ_STATUS];
    *id = k[0x188];
    *area = k[0x182];                  /* KOBJ_AREA (defined further down) */
    return 1;
}

void *dah_ship_obj(void *self)
{
    (void)self;
    uint8_t *k = dah_on_desert() ? ship_kobj() : 0;
    if (!k) return 0;
    int hold = k[KOBJ_STATUS] == 2 && (k[KOBJ_ACT] == 19 || k[KOBJ_ACT] == 20);   /* 4U: status 8, +0x18c = 5 */
    return (void *)(uintptr_t)(hold || kobjBusy(k) ? 1u : 0u);
}

/* 4U 0x6c6e0c(stage, mType 2) (C, test 4 2026-12-10): the same first-mType-2 search, then 0x1cf538(kobj) = status
 * +0xb1 in 3..8 or 10 (the ship is playing / waiting on an action: the deck is moving). GU status +0x184 = 4U +0xb1
 * (0x515328 = 4U 0x1d2a10 write it the same way, C). uShell020's landed state reads it: a back rock on a moving deck
 * gets HP 0 (it breaks). 0 off the desert alias / without the ship. */
int dah_ship_moving(void)
{
    uint8_t *k = dah_on_desert() ? ship_kobj() : 0;
    if (!k) return 0;
    uint32_t st = k[KOBJ_STATUS];
    return st - 3u <= 5u || st == 10u;
}

/* 4U 0x9409b8(this, dmg) -> 0x6b36d0 = GU em012's way: the controlling machine lowers GU's FortHp (0x3aec00) */
void dah_ship_damage(void *self, float dmg)
{
    if (FIELD(uint8_t, self, EN_CONTROLLED) != 1) return;   /* 0x9409b8: W+0x1d9 == 1 */
    uint8_t *q = *(uint8_t **)MAIN(SQUEST_PTR);
    if (!q) return;
    uint32_t d = (uint32_t)dmg;
    if (FIELD(uint8_t, self, FS_DMGLOG) < 12) {
        FIELD(uint8_t, self, FS_DMGLOG)++;
        logf("dahport: ship damage %u: fort hp %u / %u phase %u (GU lowers only in phase 1..3) action %u/%u", d,
             FIELD(uint16_t, q, Q_FORT_HP), FIELD(uint16_t, q, Q_FORT_HP + 2), FIELD(uint8_t, q, Q_FORT_HP + 4),
             FIELD(uint8_t, self, EN_ACT_CAT), FIELD(uint8_t, self, EN_ACT_NUM));
    }
    fortDamage(q, d);
}
/* 4U 0x831d48 (the ship hit: damage table 0xfe9614 {30, 60, 120, 20} + SE 62) is already ported in em092_act7a.c
 * (dah_831d48_ship_hit, same path, calls 0x3aec00 itself); dah_ship_damage is the shared entry if it moves here. */

/* ---- gong (4U sQuest+0xdd2a struck / +0xdd2b armed / +0xdc94 strike time), module-owned per quest run ---- */
static struct {
    uint32_t run;
    uint32_t time;        /* 4U +0xdc94: the countdown (4U +0x803c = GU sQuest+0x1c) at the strike */
    uint8_t struck;       /* 4U +0xdd2a */
    uint8_t armed;        /* 4U +0xdd2b */
} s_gong;

static void gong_sync(void)
{
    uint32_t r = port_quest_run();
    if (s_gong.run == r) return;
    s_gong.run = r;
    s_gong.time = 0;
    s_gong.struck = s_gong.armed = 0;
}

/* 4U 0x5aa0c0 (7.7 frame 340) */
void dah_gong_clear(void *self)
{
    gong_sync();
    s_gong.time = 0;
    s_gong.struck = 0;
    s_gong.armed = 0;
    /* 0x5aa0f0(13, 0): QDialog 13 "The Hunting Gong is ready for use."; GU's QuestDialog has no gong line (13 = "You
     * repelled the monster(s).", C): not posted */
    dah_stub(self, "HUD QDialog 13 (gong ready) 0x5aa0f0", 13, 0);
    logf("dahport: gong cleared (4U 0x5aa0c0)");
}

/* 4U 0x6a633c (7.7 frame 346) */
void dah_gong_set(void *self)
{
    (void)self;
    gong_sync();
    s_gong.armed = 1;
    logf("dahport: gong armed (4U 0x6a633c)");
}

/* for the gong gimmick (map side): bit 0 = struck (4U +0xdd2a), bit 1 = armed (4U +0xdd2b) */
uint32_t dah_gong_state(void)
{
    gong_sync();
    return (uint32_t)s_gong.struck | (uint32_t)s_gong.armed << 1;
}

uint32_t dah_gong_time(void)
{
    gong_sync();
    return s_gong.time;
}

/* the state part of 4U's strike 0x6bc954: 0 if already struck, else struck = 1, time = countdown (GU sQuest+0x1c),
 * 1. The caller (em092_gong.c) then runs what 4U's shell case 22 kind 1 (0x663474(mgr, hunter, 1, b)) does. */
int dah_gong_strike(uint32_t countdown)
{
    gong_sync();
    if (s_gong.struck) return 0;
    s_gong.struck = 1;
    s_gong.time = countdown;
    logf("dahport: gong struck at countdown %u", countdown);
    return 1;
}

/* 4U's re-arm in the stage-6 frame 0x6b0ce0 (at 0x6b0e0c, C): struck and (time - countdown) >= fps * 180 ->
 * +0xdc94 = 0, +0xdd2a = 0, +0xdcb1 += 1 (a use counter, no reader traced: not kept), QDialog 13 (GU has no gong line:
 * logged only). +0xdd2b (armed) stays. Called by em092_gong.c's tick with GU's countdown and target fps. */
void dah_gong_rearm(uint32_t countdown, uint32_t fps)
{
    gong_sync();
    if (!s_gong.struck || (int32_t)(s_gong.time - countdown) < (int32_t)(fps * 180u)) return;
    s_gong.time = 0;
    s_gong.struck = 0;
    logf("dahport: gong ready again (4U 0x6b0e0c, 180 s; HUD QDialog 13 not in GU)");
}

/* The ship's roll for the gong's bachi (4U 0x33b968: 0x6c4064(stage, 2) = the first mType-2 KowareObj, its +0x30
 * object's float +0xce0). GU: the same field of the KowareObj's object +0x154 at +0x1038 (S: the paired KowareObj
 * move 4U 0x1d1468 / GU 0x512eb0 builds the rotation from 4U obj+0xcd8 / +0xce0 = GU obj+0x1030 / +0x1038 and the pos
 * offset from 4U +0xcc8.. = GU +0x1020..). 0.0 without the ship. */
#define KOBJ_OBJ   0x154u
#define OBJ_ROLL   0x1038u
#define OBJ_WMAT   0xb0u           /* uCoord world matrix, rows x / y / z / position (dala_join.c CO_WMAT, C) */
/* Test 5 (2026-12-12, user's screenshot at a ram: the deck heavily rolled, the starboard ballista "flat", above /
 * through the planks): the roll is now read from what is DRAWN, the ship model's world matrix: with GU's euler
 * 0x8a7dc4 (order 0 = x, then y, then z in world space; row x = (cy cz, cy sz, -sy), C) the z angle is
 * atan2(row x .y, row x .x), the same number 4U reads at +0xce0 (the field its own rotation is built from). GU's
 * KowareObj move 0x512eb0 sets the model's angles from obj +0x1030 / +0x1038 only in some of its states (its state
 * byte +4: 0x512ef0..0x512f60), so the field may not be the angle on screen (S: the test-5 picture). The field is
 * kept as the fallback when the matrix row is not a unit vector (no ship model yet). */
float dah_ship_roll(void)
{
    uint8_t *k = ship_kobj();
    uint8_t *o = k ? FIELD(uint8_t *, k, KOBJ_OBJ) : 0;
    if (!o) return 0.0f;
    const float *m = &FIELD(float, o, OBJ_WMAT);
    float n = m[0] * m[0] + m[1] * m[1] + m[2] * m[2];
    if (n > 0.9f && n < 1.1f) return atan2f_gu(m[1], m[0]);
    return FIELD(float, o, OBJ_ROLL);
}

/* ---- the deck walls per tilt (2026-12-10 night, user: "jumped off the ship and walked on the sand") ----
 * 4U (C): the area-1 wall file m06a01d-a-w00 has parts id 0 (outer bound) and 10 / 11 / 12 / 21 / 22 (walls around
 * the ship, one set per tilt). The mType-2 KowareObj's update 0x1cc350 calls 0x1d0624(kobj) every frame (0x1ce19c,
 * skipped while status +0xb1 == 5) and at two of its state changes (0x1ccde0, 0x1cd9ec): ids {10, 11, 12, 21, 22}
 * (0xe0ea50 + 420), the one picked by the current action +0xb2 (jump table 0x1d066c: 15 / 16 / 23..28 / 255 / any
 * other -> 10, 17 / 22 -> 22, 18 / 21 -> 12, 19 -> 11, 20 -> 21) gets 1, the four others 0, each through
 * 0x6c675c(stage, area +0xa8, id, on), which walks the area's six collision objects (stage +0x458 / +0x554, three each)
 * and sets the run-time enable byte +0xc of every part with that id (0x177c5c: part record +0x44 = id).
 * GU (C): the same pair exists and GU's own KowareObjs use it: 0x4ffdc4(stage *0x18977a0, area, id, on) walks stage
 * +0x1c / +0xb8 (three each per area) and calls 0xc46cfc(collision manager, object, id, on) (part record +0x44 = id,
 * run-time state +0x58 stride 64, enable +0xc), e.g. GU's KowareObj init 0x51346c / 0x513484 and its mType 17 / 18 /
 * 4 cases (0x513c8c.., ids 50..52). GU's KowareObj update 0x513260 (= 4U 0x1cc350) has no mType-2 case, so nothing
 * switched the ship's walls. GU's collision setup gives every part enable 1 (0xc1b424) and its query skips enable 0
 * (0xc1d694): until now ALL five wall sets were on at once. Here 4U's per-frame call on every machine (each machine's
 * KowareObj carries the synced action, GU 0x515328's own net message), from the stage gimmick manager's frame
 * (em092_gong.c dah_gong_tick); 4U's two state-change calls set the same state one frame earlier (S). */
#define stageWallPart  FN(void (*)(void *, uint32_t, uint32_t, uint32_t), 0x4ffdc4)   /* 4U 0x6c675c (C) */
#define KOBJ_AREA      0x182u      /* u8 [4U +0xa8] (GU's init passes it to 0x4ffdc4, 0x513460) */
static const uint8_t k_wall_ids[5] = {10, 11, 12, 21, 22};

static uint32_t wall_pick(uint32_t act)   /* 4U 0x1d064c..0x1d06d8: index into k_wall_ids */
{
    switch (act) {
    case 17: case 22: return 4;
    case 18: case 21: return 2;
    case 19: return 1;
    case 20: return 3;
    default: return 0;
    }
}

static void deck_walls(uint8_t *k)
{
    static uint32_t s_n, s_last = 0xffu, s_run;
    void *stage = *(void **)MAIN(STAGE_GIMMICK_MGR);
    if (!stage || k[KOBJ_STATUS] == 5) return;                /* 0x1ce194: status 5 skips the call */
    uint32_t pick = wall_pick(k[KOBJ_ACT]), area = k[KOBJ_AREA];
    for (uint32_t i = 0; i < 5; i++) stageWallPart(stage, area, k_wall_ids[i], i == pick ? 1u : 0u);
    uint32_t r = port_quest_run();
    if ((pick != s_last || r != s_run) && ++s_n <= 40)
        logf("dahport: deck walls: kobj %x area %u action %u status %u -> wall part %u on, the other four off "
             "(4U 0x1d0624 -> 0x6c675c; GU 0x4ffdc4)", (uint32_t)k, area, k[KOBJ_ACT], k[KOBJ_STATUS], k_wall_ids[pick]);
    s_last = pick;
    s_run = r;
}

/* ---- the deck ballistas ride the roll (2026-12-10 night, user: "they clip into the tilted deck") ----
 * 4U (C): stage gimmick type 0 (update 0x33b044; S: type 0 = the ballistas, the m06 model list starts ballista ..
 * ballista3) on stage 6 while the local hunter's stage area (sGame +0xc90) is 1: roll r = the ship's (0x6c4064(stage,
 * 2) -> +0x30 -> +0xce0, dah_ship_roll); its position x = cos r * base x (+0xc80), y = base y (+0xc84) + sin r * base
 * x, z = base z (0x33b1c8..0x33b1fc; 0xd13278 = cos, 0xd145ac = sin, checked on the bachi's full rotation 0x33bbe4),
 * and its angles (x, yaw, r) through 0x6d4708; its second model (+0xca8, the turret) sits at the base plus an offset
 * turned by the yaw and by r and takes the same r (0x33b20c..0x33b2fc).
 * GU (C unless marked): the ballistas are GU's uShellSt004 (vtable 0x1764e10, shell 0x195, spawned per SIS kind 3 by
 * 0x50249c), stored in the stage gimmick manager +0x318 in spawn order (0x5027f0; their index = request +0x28 = shell
 * +0x15a8; read 0x5041a8, cleared 0x5041c4, 8 slots). Setup 0x493f00
 * puts the SIS point into +0x40 and its angle into the yaw +0xfec; nothing writes +0x40 / +0x44 or the z angle +0xff0
 * later. Its move 0x493968 builds its rotation every frame from the angle triple +0xfe8 / +0xfec / +0xff0 (u32, 65536
 * = 2 pi; vt+0xcc 0x53a9fc -> 0x8a7dc4, the same euler setter as 4U's 0x6d4708: S) and its matrices from +0x40 (vt+0xc8
 * 0x53a984). Its turret (+0x15ac) is a code-made model attached to the shell (vt+0x48(turret, shell, -1) at 0x4942dc,
 * local offset 0x4942f8: S that this is a parent link) and so follows it. So 4U's base step is written here: position
 * and z angle = the roll, the base kept from the first sight per quest run; GU's own move does the rest (a frame late
 * when this tick runs after it: S). Only shells of area 1 roll, only while the local hunter is in area 1 (4U's test);
 * elsewhere they keep their base. Not checked: the hunter's place while he works a ballista on a tilted deck. */
#define MGR_BALLISTA   0x318u      /* uShellSt004 *[8] */
#define VT_ST004       0x1764e10u  /* its vtable address point (slot 1 0x4938a4, slot 9 = move 0x493968) */
#define SH_ANG_Z       (SH_ANGLES + 8)   /* u32 z angle (65536 = 2 pi); SH_POS / SH_AREA: shell.h (uShell common) */
#define SH_TURRET      0x15acu     /* uShellSt004: its turret model (0x4940a0), local pos (0, 105, 75) (0x4942f8) */
#define playerArea     FN(uint32_t (*)(void), 0x4971c)
/* Test 9b (2026-12-13, user: "neither the base nor the ballista on it turns with the ship, they stay rigid").
 * CAUSE (C in 4U, S in GU): the ROTATION ORDER. uCoord keeps it in the u16 +0x38 (both games; the euler setter 4U
 * 0x6d4708 / GU 0x8a7dc4 switches on it, six cases with the same matrices). The default of both games is 4 (4U
 * 0x6d4f64, GU 0x8a76f0 = 0x30004): rows (cy cz + sx sy sz, sz cx, ..) = the z angle FIRST, about the object's own
 * axis, then x, then the yaw. 4U's ballista setup writes order 0 into the base and into its turret (0x33c6c0 /
 * 0x33c6c8, strh 0 at +0x38): rows (cy cz, cy sz, -sy) = x, then the yaw, then z about the WORLD axis = the ship's
 * roll axis; its turret position formula (0x33b20c..0x33b28c) is the same "yaw first, then the roll". GU's st004
 * does not write the order (no store in its setup 0x493f00 / 0x49406c or its move 0x493968; its constructor was
 * not read, so the old value is logged), so the z angle written here turned each ballista about its OWN forward
 * axis: the two deck ballistas look out over the rails (SIS yaw 0x4000 / 0xc000, C), so the ship's roll became a
 * tilt about the world x axis (bow up / down) and nothing about the ship's roll axis: against the deck they did
 * not follow. Now: order 0, as 4U. With z = 0 (no roll, other areas) orders 0 and 4
 * give the same matrix for the angles GU uses (0, yaw, 0), so nothing else changes. The turret is the shell's child
 * (parent link +0x30, GU 0x8a8448 multiplies the shell's whole matrix in, C) with the angles (pitch, 0, 0): its
 * drawn rotation is pitch, then yaw, then roll = 4U's order 0 on (pitch, yaw, roll), and its local point (0, 105,
 * 75) lands where 4U's formula puts it; its own order does not matter for one angle and is left alone. */
#define CO_STATE       0xcu        /* u32 unit state (& 7: 1 / 2 = alive) */
#define CO_PARENT      0x30u       /* uCoord mpParent (GU property 0x8a7ac4: +0x30; 4U the same) */
#define CO_PARENT_NO   0x34u       /* s32 mParentNo: < 0 = the parent's whole matrix (0x8a8490) */
#define CO_ORDER       0x38u       /* u16 rotation order (0x8a7de0) */
#define CO_PMODE       0x3au       /* u16 what a parent hands down: 3 = its whole matrix (0x8a8684; default 3) */
#define CO_POS         0x40u       /* float x, y, z (local when parented) */

static struct {
    uint32_t run;
    uint8_t *sh[8];
    float base[8][2];              /* x, y at first sight (GU's setup = the SIS point) */
    uint32_t logs;
} s_bal;

static void deck_ballistas(void)
{
    uint8_t *mgr = *(uint8_t **)MAIN(STAGE_GIMMICK_MGR);
    if (!mgr) return;
    uint32_t r = port_quest_run();
    if (r != s_bal.run) {
        s_bal.run = r;
        for (int i = 0; i < 8; i++) s_bal.sh[i] = 0;
    }
    float roll = playerArea() == 1 ? dah_ship_roll() : 0.0f;
    if (roll != roll || roll > 1.0f || roll < -1.0f) {        /* not a deck angle (4U keys: -15..+14 deg): no roll */
        if (++s_bal.logs <= 40) logf("dahport: deck ballistas: ship roll %d mrad out of range, not applied",
                                     (int32_t)(roll * 1000.0f));
        roll = 0.0f;
    }
    float c = cosf_gu(roll), s = sinf_gu(roll);
    int32_t a = (int32_t)(roll * 10430.378f);                 /* 65536 / 2 pi */
    for (int i = 0; i < 8; i++) {
        uint8_t *sh = FIELD(uint8_t *, mgr, MGR_BALLISTA + 4 * i);
        if (!sh || (FIELD(uint32_t, sh, SH_STATE) & 7u) - 1u >= 2u) continue;    /* GU's own alive test (0x4ff6b4) */
        if (FIELD(uint32_t, sh, 0) != (uint32_t)MAIN(VT_ST004) || FIELD(uint8_t, sh, SH_AREA) != 1) continue;
        if (s_bal.sh[i] != sh) {
            s_bal.sh[i] = sh;
            s_bal.base[i][0] = FIELD(float, sh, SH_POS);
            s_bal.base[i][1] = FIELD(float, sh, SH_POS + 4);
            if (++s_bal.logs <= 40)
                logf("dahport: deck ballista %d: shell %x area 1 at (%d, %d, %d) rides the ship roll (4U 0x33b044); "
                     "yaw %x, rotation order was %u -> 0 (4U 0x33c6c0)", i,
                     (uint32_t)sh, (int32_t)s_bal.base[i][0], (int32_t)s_bal.base[i][1],
                     (int32_t)FIELD(float, sh, SH_POS + 8), FIELD(uint32_t, sh, SH_ANGLES + 4) & 0xffffu,
                     FIELD(uint16_t, sh, CO_ORDER));
        }
        FIELD(uint16_t, sh, CO_ORDER) = 0;                     /* 4U 0x33c6c0: x, yaw, then z about the world axis */
        float bx = s_bal.base[i][0];
        FIELD(float, sh, SH_POS) = c * bx;
        FIELD(float, sh, SH_POS + 4) = s_bal.base[i][1] + s * bx;
        FIELD(uint32_t, sh, SH_ANG_Z) = (uint32_t)a & 0xffffu;
    }
}

/* ---- the ship's own pieces c00..c08 ride the roll (test 9b: "the cannons stay rigid") ----
 * 4U (C, scheduler m06a01d-s00): nine uStageSets c00..c08 with mpParent = the ship model (entry 113); c01 / c02 at
 * the local points (+-355, 50, 400) are the two cannons on their carriages (S: models 313 x 157 x 197, beside the
 * cannon prompts, SIS kind 4 at (+-257, 250, 415)), the seven others sit at the local origin (cabin front, gong
 * frame, stern pieces: by their boxes). Nothing in 4U's code moves them: the parent link does (position and
 * rotation, the ship model's whole matrix; mParentNo -1, hand-down mode 3 = the engine's defaults, 0x6d4f64 /
 * 0x6d4f68). So 4U's mechanism for the cannons is the link, not the ballistas' formula.
 * GU (C): the same engine fields. Property mpParent = +0x30, mParentNo = +0x34 (0x8a7ac4 / 0x8a7a58); the world
 * matrix update every model shares (0x8a8448, from uStageSet's vt+0x50 0x51b954 -> 0x94e250 -> 0x890e20) multiplies
 * a live parent's whole matrix in (0x8a85e4: parent +0xb0) when +0x34 < 0, and then looks at the hand-down mode u16
 * +0x3a (0x8a8684): 3 = keep the product, 0 = the piece's axes are set back to the world axes with only the
 * POSITION kept (0x8a87ac), 1 / 2 = other mixes; a parent that is not alive (state not 1 / 2) is unlinked for good
 * (0x8a84a8). uStageSet's own move (0x51b21c) only hides a piece whose parent is not drawn. So a linked piece with
 * mode 3 turns with the ship in GU's own code. What could NOT be read: whether GU's scheduler fills +0x30 from our
 * converted mpParent track (no stock GU scheduler parents a uStageSet), and which mode the pieces carry in game.
 * A piece that follows in position but stays upright is exactly mode 0; an unlinked piece would sit 250 lower
 * (its mPos is local to the pivot (0, 250, 0)).
 * Here, every frame on every machine (nine units, three compares each): each uStageSet of the ship's scheduler
 * (KowareObj +0x158: units +0x4c / count +0x50, record +8, as GU's own loop 0x5133c4 reads them; class by GU's
 * uStageSet vtable 0x176aca8, whose DTI getter 0x51c2fc gives the DTI named "uStageSet", C) must have 4U's link
 * state: parent = the ship model (KowareObj +0x154), joint -1, mode 3. What is found is logged once per piece, and
 * anything else is set to that state (GU's setter 0x45884 writes the same two words). The roll then comes from the
 * ship model's drawn matrix through GU's own update: no formula, no second source, a guest's pieces follow that
 * machine's own ship (its KowareObj action is GU's synced state). Their collision is the ship's deck wall file
 * (ScrollCollisionSbc, Owner = the ship model: moved by GU's 0x9c3fac with the ship); the pieces themselves have
 * none in 4U or here. */
#define KOBJ_SCHED     0x158u      /* the KowareObj's scheduler unit (0x5133c4) */
#define SCHED_LIST     0x4cu       /* record *[] (0x967354) */
#define SCHED_COUNT    0x50u
#define SREC_UNIT      8u
#define VT_STAGESET    0x176aca8u  /* uStageSet vtable address point (slot 5 = DTI getter 0x51c2fc) */

static void deck_pieces(uint8_t *k)
{
    static uint32_t s_run, s_seen, s_logs;
    uint8_t *ship = FIELD(uint8_t *, k, KOBJ_OBJ), *sc = FIELD(uint8_t *, k, KOBJ_SCHED);
    if (!ship || !sc || (FIELD(uint32_t, ship, CO_STATE) & 7u) - 1u >= 2u) return;
    uint8_t **list = FIELD(uint8_t **, sc, SCHED_LIST);
    uint32_t n = FIELD(uint32_t, sc, SCHED_COUNT);
    if (!list) return;
    if (n > 32) n = 32;                                           /* the ship's scheduler has 14 objects */
    uint32_t r = port_quest_run();
    if (r != s_run) { s_run = r; s_seen = 0; }
    for (uint32_t i = 0; i < n; i++) {
        uint8_t *rec = list[i], *u = rec ? FIELD(uint8_t *, rec, SREC_UNIT) : 0;
        if (!u || FIELD(uint32_t, u, 0) != (uint32_t)MAIN(VT_STAGESET)) continue;
        if ((FIELD(uint32_t, u, CO_STATE) & 7u) - 1u >= 2u) continue;
        uint8_t *par = FIELD(uint8_t *, u, CO_PARENT);
        int32_t no = FIELD(int32_t, u, CO_PARENT_NO);
        uint32_t mode = FIELD(uint16_t, u, CO_PMODE);
        int ok = par == ship && no < 0 && mode == 3;
        if (!(s_seen >> i & 1u)) {                                /* once per piece and quest run */
            s_seen |= 1u << i;
            if (++s_logs <= 40)
                logf("dahport: ship piece %u: unit %x local (%d, %d, %d): parent %x (ship model %x), joint %d, mode %u, "
                     "order %u -> %s", i, (uint32_t)u, (int32_t)FIELD(float, u, CO_POS),
                     (int32_t)FIELD(float, u, CO_POS + 4), (int32_t)FIELD(float, u, CO_POS + 8), (uint32_t)par,
                     (uint32_t)ship, no, mode, FIELD(uint16_t, u, CO_ORDER),
                     ok ? "linked as in 4U, GU's own update turns it" : "NOT 4U's link state: set now");
        }
        if (!ok) {                                                /* 4U's link state (scheduler mpParent = 113) */
            FIELD(uint8_t *, u, CO_PARENT) = ship;
            FIELD(int32_t, u, CO_PARENT_NO) = -1;
            FIELD(uint16_t, u, CO_PMODE) = 3;
        }
    }
}

/* ---- quest end by time-out with the repel flag (2026-12-10 night: traced, nothing to change; one log line) ----
 * 4U (C): the quest state machine 0x6bb458, state 2 (running) every frame: sQuest+0xad2a (the repel flag, Dah'ren's
 * slot 40) == 2 -> 0x6aba40(sQuest, countdown, 0) at once; countdown +0x803c <= 0 (0x6bb728) -> if +0xad2a != 0 or
 * +0xdd30 != 0 -> 0x6aba40 (+0xad25 = 4, state +0xad24 = 3 -> 0x6b47e0, online a net message kind 3 through 0x6b8954):
 * the quest is complete; else 0x6a63d8(sQuest, 1, countdown) (state 5, end kind 1): failed by time.
 * GU (C): the quest update 0x3a0280: +0x52 == 2 -> 0x3a04f8 complete at once; countdown +0x1c (+0x20 while +0x55)
 * <= 0 (0x3a0578) -> siege phase +0x1776 == 3 is a Fortress case (1 on this alias: 0x3acbb8), else 0x3a06e8 / 0x3a0700:
 * +0x52 != 0, or questData record +0x10c bit 0x20, or +0x59 -> 0x3a072c: 0x3a5bbc, +0x51 = 4, state +0x50 = 3 ->
 * 0x3a24ac (online 0x3a91f0(quest, 0, countdown, 3)); else 0x3a0830 -> 0x3a038c(quest, countdown, 1). The same outcome
 * as 4U for the repel flag (+0x52 = 4U +0xad2a, written by em092_slots.c dah_set_repel; +0x51 = 4U +0xad25, +0x50 = 4U
 * +0xad24; the pairs 0x3a24ac / 0x6b47e0 and 0x3a038c / 0x6a63d8 by their shape: S). Differences (not changed):
 * 4U's other clear reason +0xdd30 (no reader traced) vs GU's record +0x10c bit 0x20 / +0x59 (whether the Kushala
 * templates set the bit: not checked; the log line shows it). */
#define Q_STATE      0x50u
#define Q_REPEL      0x52u
#define Q_COUNT      0x1cu
static void timeout_log(void)
{
    static uint32_t s_run;
    uint8_t *q = *(uint8_t **)MAIN(SQUEST_PTR);
    uint32_t r = port_quest_run();
    if (!q || r == s_run || q[Q_STATE] < 2) return;          /* +0x50 == 2 = running (0x39f910, C); 3.. = its end */
    int32_t t = FIELD(int32_t, q, q[0x55] ? Q_COUNT + 4 : Q_COUNT);
    if (t > 0) return;
    s_run = r;
    uint8_t *info = FIELD(uint8_t *, q, 0xa4);
    uint32_t f = info ? info[0x10c] : 0;
    int clear = q[Q_REPEL] || (f & 0x20) || q[0x59];
    logf("dahport: quest time-out: repel flag quest+0x52 %u (4U sQuest+0xad2a), record+0x10c bit 0x20 %u, +0x59 %u, "
         "siege phase %u, state %u -> GU 0x3a0700 takes the %s path (4U: %s)", q[Q_REPEL], (f >> 5) & 1u, q[0x59],
         FIELD(uint8_t, q, Q_FORT_HP + 4), q[Q_STATE], clear ? "complete (0x3a24ac)" : "failed-by-time (0x3a038c)",
         q[Q_REPEL] ? "complete, 0x6aba40" : "failed by time unless +0xdd30, 0x6a63d8");
}

/* ---- the sails' flip-book (2026-12-14 night, user: "the sails do not move as in 4U") ----
 * 4U (C): the ship model m06a01d-s00 has no bones and no sail material animation; it has 17 mesh groups: group 0 =
 * the hull, groups 1..16 = 16 copies of the sails and rigging, each a slightly different shape (a 16-frame
 * flip-book). The mType-2 branch of the uKowareObj update (vt9 0x1d1468, at 0x1d1584): timer kobj+0xc0 ("mAnimTimer",
 * 0x1d00b4) += the game delta [[0x1057194]+0x5c]; n = (int)timer / 2; for g = 0..16 bit g + 1 of the top model's
 * (kobj+0x30) group word +0x108 = (g == n mod 16); then bits 17..20 = (n mod 4 == 0..3) (this model has no groups
 * 17..20: no effect, kept as 4U writes them). Bit 0 (the hull) is not touched. The chain's other models are not.
 * GU (C): the KowareObj update 0x512eb0 has no mType branch, so all 16 sail frames were drawn on top of each other
 * (a still sail). The top model = kobj+0x154 (ship_kobj chain, dah_ship_roll); its group display words are uModel
 * +0x110.. (u32[16], bit g = group g drawn: GU's getter 0x89079c / setter 0x8907c0 / all-on 0x890770 = memset 0xff of
 * +0x110, the word Gogmazios' cut object writes as CUT_GROUPS = 4U uModel+0x108). The delta: GU [[0x2126764]+0x68]
 * = 4U [[0x1057194]+0x5c] (seconds x 60, stage_demolisher.c, C). The timer is wrapped by 32 (= 2 x 16, a multiple
 * of both periods: the same frames as 4U's unwrapped float) and starts at 0 per quest run (4U: per KowareObj, from
 * 0). Purely visual and a local timer in 4U too: no net message; every machine runs it. Area 2's static ship
 * (c00..c08, one group each) has no flip-book in 4U either: not touched (it is not an mType-2 KowareObj). */
#define GAME_PTR       0x2126764u
#define GAME_DELTA     0x68u
#define MODEL_GROUPS   0x110u      /* uModel u32[16] group display bits (GU 0x89079c) = 4U +0x108 */

static float ship_delta(void)
{
    uint8_t *g = *(uint8_t **)MAIN(GAME_PTR);
    float d = g ? FIELD(float, g, GAME_DELTA) : 1.0f;
    return d > 0.0f && d <= 16.0f ? d : 1.0f;
}

static void ship_sails(uint8_t *k)
{
    static uint32_t s_run, s_logs;
    static float s_t;
    static uint8_t *s_m;
    uint8_t *m = FIELD(uint8_t *, k, KOBJ_OBJ);
    if (!m || (FIELD(uint32_t, m, CO_STATE) & 7u) - 1u >= 2u) return;
    uint32_t r = port_quest_run();
    if (r != s_run || m != s_m) { s_run = r; s_m = m; s_t = 0.0f; }
    s_t += ship_delta();
    if (s_t >= 32.0f) s_t -= 32.0f;
    int32_t n = (int32_t)s_t / 2;
    uint32_t f = (uint32_t)n % 16u, q = (uint32_t)n % 4u;
    uint32_t *w = &FIELD(uint32_t, m, MODEL_GROUPS), was = *w, v = was;
    for (uint32_t g = 0; g <= 16; g++) v = (v & ~(1u << (g + 1))) | (g == f ? 1u << (g + 1) : 0u);
    for (uint32_t j = 0; j < 4; j++) v = (v & ~(1u << (17 + j))) | (j == q ? 1u << (17 + j) : 0u);
    *w = v;
    if (s_logs < 3 && f == 0) {
        s_logs++;
        logf("dahport: ship sails: model %x group word was %x now %x, frame %u (4U 0x1d1584 mType-2 flip-book)",
             (uint32_t)m, was, v, f);
    }
}

/* the stage gimmick manager's frame (em092_gong.c dah_gong_tick, every machine, desert alias only) */
void dah_ship_stage(void)
{
    uint8_t *k = ship_kobj();
    if (k) ship_sails(k);
    if (k) deck_walls(k);
    if (k) deck_pieces(k);
    deck_ballistas();
    timeout_log();
}

/* ---- the deck back to level (test 4, 2026-12-10: "ship action 9 -> kobj action 18 played", then never level) ----
 * 4U (C): the ship's actions (m06a01d-s00, the converted keys): 17 / 18 / 21 / 22 tilt the deck (-14 / +14 / +13 /
 * -14 deg) and HOLD it at their end; 19 / 20 tilt +-10 deg and hold; 23..28 bring it back to level (23 / 24 from
 * 19 / 20's +-10, 25 / 26 from 21 / 22, 27 / 28 from 17 / 18). No caller of the command path 0x1d23a0 passes the
 * returns 25..28 (Dah'ren's 0x832d00 uses idx 8..15 = actions 17..24 only; 6.30 / 6.39's 14 / 15 = 23 / 24): the
 * KowareObj's own per-frame update plays them. 4U 0x1cc350 (vt9 0x1d1468 -> 0x1d1538) at an action's end switches on
 * the finished action (jump table 0x1ce9d0, 63 cases): 17 -> 0x1cf55c(kobj, 27), 18 -> 28, 21 -> 25, 22 -> 26
 * (0x1cefb4..0x1cf004); 0x1cf55c: session host (0x244754) -> 0x1d2a10(kobj, act, 0, 1, 0) (r3 1 = status 4), else
 * status 8 with timer 0 (it plays when the host's net message arrives). 19 / 20 (0x1cef5c / 0x1cef88): +0x18c = 5
 * (the busy word 0x1cc320 reads), +0x190 = 0xc000 / 0x4000, status 8, next action +0xb3 = 23 / 24, timer +0xb4 =
 * 1200.0 (literal 0x1cf0f0); status 8 counts the timer down by the kobj's frame time (+0x14) and at <= 0 plays +0xb3
 * through 0x1cf55c (0x1cf084..0x1cf0d0). GU's KowareObj update has no such cases for these actions (the test-4 log:
 * status 2 act 18 a minute later), so the module runs them for the ship (G for the host gate: EN_CONTROLLED, as
 * dah_ship_act). The timer counts Dah'ren's frame time (4U: the kobj's own, the same game clock, S). Not ported (no
 * GU reader of them found): +0x18c / +0x190 of 19 / 20 and the stage bit 0x6c3000(stage, 255, 0) at the end of
 * 15 / 16 / 23..28 (sStage+0x1c bit 0x40 -> the deck's SIS id mask, see em092_shell020.c's station stubs). */
#define FS_WAIT_ACT  (F_SHIP + 2)   /* u8: the held action 19 / 20 whose return waits, 0 = none */
#define FS_WAIT_T    (F_SHIP + 4)   /* float: 4U +0xb4, the 1200-frame hold */

static void ship_level(void *self, uint8_t *k)
{
    static uint32_t s_n;
    uint8_t act = k[KOBJ_ACT], st = k[KOBJ_STATUS];
    uint8_t *wait = &FIELD(uint8_t, self, FS_WAIT_ACT);
    float *t = &FIELD(float, self, FS_WAIT_T);
    if (st != 2 || act < 17 || act > 22) { *wait = 0; return; }   /* playing, or not a held tilt */
    uint32_t ret = 0;
    if (act == 17) ret = 27;
    else if (act == 18) ret = 28;
    else if (act == 21) ret = 25;
    else if (act == 22) ret = 26;
    else {                                                         /* 19 / 20: 1200 frames held, then 23 / 24 */
        if (*wait != act) { *wait = act; *t = 1200.0f; }
        *t -= FIELD(float, self, EN_DT);
        if (*t > 0.0f) return;
        ret = act == 19 ? 23u : 24u;
    }
    *wait = 0;
    if (FIELD(uint8_t, self, EN_CONTROLLED) != 1) return;         /* 0x1cf55c: only the host plays */
    kobjPlay(k, ret, 0, 1, 0);
    if (++s_n <= 40)
        logf("dahport: ship back to level: kobj %x action %u ended -> action %u (4U 0x1ce9d0 / 0x1cf55c) status %u",
             (uint32_t)k, act, ret, k[KOBJ_STATUS]);
}

/* per frame (slot 119): one log line of the ship search per monster on the alias, then the ship's return to level */
void dah_ship_frame(void *self)
{
    if (!dah_on_desert()) return;
    uint8_t *k = ship_kobj();
    if (k) ship_level(self, k);
    if (FIELD(uint8_t, self, FS_LOGGED)) return;
    FIELD(uint8_t, self, FS_LOGGED) = 1;
    uint8_t *q = *(uint8_t **)MAIN(SQUEST_PTR);
    logf("dahport: ship kobj %x (mType 2) status %u act %u; fort hp %u / %u phase %u", (uint32_t)k,
         k ? k[KOBJ_STATUS] : 0u, k ? k[KOBJ_ACT] : 0u, q ? FIELD(uint16_t, q, Q_FORT_HP) : 0u,
         q ? FIELD(uint16_t, q, Q_FORT_HP + 2) : 0u, q ? FIELD(uint8_t, q, Q_FORT_HP + 4) : 0u);
}

void dah_ship_release(void *self)
{
    FIELD(uint8_t, self, FS_LOGGED) = 0;
    FIELD(uint8_t, self, FS_DMGLOG) = 0;
    FIELD(uint8_t, self, FS_WAIT_ACT) = 0;
}

/* ---- the integrity gauge's label ----
 * GU's Fortress gauge reads QuestMsg 10 / 12 ("Front / Main Barricade Integrity", every language; the Discord report:
 * the Dragonship's integrity shows the fortress). 4U shows no gauge label (maps/4u/great_desert notes/study-4u.md,
 * HUD); its own words for the value are the subject of QDialog 17 ("Dragonship Integrity is down to N%.", every 4U
 * language), appended to QuestMsg as entry 14 (tools/label_em092.py, TXTA; GU's QuestMsg holds 14 strings in every
 * language; Chinese from lang/zh_*.toml, the words of the quests' fail text). Both entries point at it while the
 * Great Desert runs, GU's own again after. */
#define QM_FRONT 10u
#define QM_MAIN  12u
#define QM_OURS  14u
static struct { uint8_t *msg; const char *gu[2]; uint32_t logs; } s_lbl;

void dah_label_tick(int desert)
{
    uint8_t *m = port_gmd_live("QuestMsg");
    if (m != s_lbl.msg) { s_lbl.msg = m; s_lbl.gu[0] = s_lbl.gu[1] = 0; }   /* another load: GU's strings in it */
    const char **str = m ? FIELD(const char **, m, 0x98) : 0;
    if (!str || FIELD(uint32_t, m, 0x88) <= QM_OURS) {   /* the test of 2026-12-17 logged no swap at all */
        if (desert && ++s_lbl.logs <= 3)
            logf("dahport: integrity gauge label: QuestMsg %x %s", (uint32_t)m,
                 !m ? "not found live" : !str ? "has no strings" : "has no entry 14");
        return;
    }
    const char *ours = str[QM_OURS];
    if (desert) {
        if (str[QM_FRONT] == ours) return;
        s_lbl.gu[0] = str[QM_FRONT];
        s_lbl.gu[1] = str[QM_MAIN];
        str[QM_FRONT] = str[QM_MAIN] = ours;
        if (++s_lbl.logs <= 20) logf("dahport: integrity gauge label: QuestMsg %x 10 / 12 -> \"%s\" (4U)", (uint32_t)m, ours);
    } else if (s_lbl.gu[0] && str[QM_FRONT] == ours) {
        str[QM_FRONT] = s_lbl.gu[0];
        str[QM_MAIN] = s_lbl.gu[1];
        s_lbl.gu[0] = s_lbl.gu[1] = 0;
        if (++s_lbl.logs <= 20) logf("dahport: integrity gauge label: QuestMsg %x back to GU's", (uint32_t)m);
    }
}
