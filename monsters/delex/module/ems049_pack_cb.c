/* ems049_pack_cb.c: 4U's pack ("herd") callbacks of the kinds 3 / 4 / 5 (Delex, 4U uEm062), part B of
 * ems049_pack.c: literal ports in 4U call order (2026-12-13). NOT TESTED IN GAME.
 * C = read in code, S = strong, G = guess; 4U = MH4U v1.1 (EUR) code.bin, GU = MHGU 1.4 main (through MAIN / FN).
 *
 * 4U table 0xf3db2c[kind] -> descriptor +0x14 -> {create, frame, state} (C):
 *   kind 3 (variant 0): 0x68bba0, 0x68bbe4, 0x68e778
 *   kind 4 (variant 1): 0x68cc2c, 0x68cc7c (+ its tail 0x68ed2c), 0x68ed28 (`bx lr`)
 *   kind 5 (other):     0x68cc2c, 0x68d1d0, 0x68ed28
 * Arguments as ems049_pack.c passes them: create(record), frame(record), state(record, the state before, 0x68c4d8's
 * r3 = an enemy object or 0).
 *
 * The record fields the callbacks use (C; PK_xx in ems049.h):
 *   +0xc state: 0 = calm (the home is a zone, the pack's target pair is (4, zone)), 1 = roused (a member is in combat),
 *     5 = moving to another area (target pair (3, area)); only the kind 3 uses 1 / 5, the kind 4 forces 0, the kind 5
 *     never changes it. Nothing in these callbacks sets 5 (it comes from outside, 0x68c4d8's other callers).
 *   +0xe / +0xf steps (0 at every state set), +0x2c a step timer, +0x20 frames since the target pair was set,
 *   +0x48 the home zone id, +0x4c the claim priority of 0x683a00 (2 = a member died, Delex slot 47), +5 = 1 when the
 *     state 1 came from the spawn table (0x68e280).
 *   kind 3, state 0: +0xf = 1 = "scared" (it left the state 1 by a claim 2): no new state 1 by a member in combat
 *     until 7200 frames passed. State 1: +0xe = +0xf = 0 attack, 1 = a large monster is in the area (hold, 1800
 *     frames), 2 = attack again (Delex 0x876c2c lets a member attack while +0xf is 0 or 2).
 *   kind 4, state 0: +0xf = 0 swim along one of the six side lanes (zones 4..9), 1 = go on the deck (zones 0..3), 2 =
 *     change the deck zone and leave, 3 = one of the two far points (zones 10 / 11); +0xe = the step inside.
 *
 * 4U enemy fields -> GU (evidence):
 *   W+0x14c area -> this+0x1054 (em092.h, S); W+0x198 position -> rec+0x40 (game.h REC_POS_X, C);
 *   W+0x1c8 state class -> rec+0x1ba (game.h REC_STATE, C); W+0x1ca action category -> EN_ACT_CAT (game.h, C);
 *   W+0x79ba group -> rec+0x5ce4, W+0x797e variant -> rec+0x5cb6 (Gogmazios em089_act.c, C);
 *   W+0x79b0 sub-state b -> rec+0x5cdd (ems049.h phase 5 dlxSubState, S);
 *   W+0x34c (1 / 2 = in combat) -> rec+0x2c0 (module/frenzy.c REC_ALERT, in use there; S);
 *   W+0x797d == 1 ("set up") -> rec+0x5cb5 (C, ems049_pack.c file head);
 *   W+0x480 == 1 (0x68be48; its meaning was not traced): no GU field -> STUB, read as 0;
 *   the random number 0x2b568c([0xfb6b7c], 1) (a u16 generator) -> GU 0x496f0 (Dalamadur dala_shah.c / Dah'ren
 *     em092_slots_48.c: "any RNG", S);
 *   em 46 (Dah'ren Mohran) among the manager's enemies (0x68ed44) -> GU's 10 monster slots 0x5ceb4 with the low ID
 *     byte DAHREN_MOHRAN_EM_ID (Dah'ren em092_gong.c's test, S); 0x834914(enemy) = 100 when its position x <= 0.0,
 *     else 0 (C).
 *
 * Left out:
 *   SPAWN TABLE (ems049_pack.c file head): 0x68bd5c..0x68bde0 lists the waiting entries of the record's kind and
 *     group (table 0x10b04f0), used only at 0x68c018 (state 5: an entry waits in the target area). No GU twin: the
 *     list is empty here.
 *   NET: 0x68c4bc sends message 3 after an area change (state 5); pk_683a5c sends nothing.
 * Multiplayer (ems049_pack.c file head): every machine runs these callbacks for its own Delex. The kind 4 / 5
 * callbacks are per machine in 4U too (0x68cc7c / 0x68d1d0: no test of the record's +2, no message, the machine's
 * own generator; C). The kind 3's decisions are the owner's in 4U (0x68c4d8 / 0x686dd4 / 0x68c468 test +2 and send
 * 1 / 2 / 3); here every machine is its record's owner, so a guest's kind-3 pack does not follow the host's. */
#include "game.h"
#include "util.h"
#include "ems049.h"

#define CB_AREA(e)   FIELD(uint8_t, e, 0x1054)                    /* [4U W+0x14c] (em092.h, S) */
#define CB_REC(e)    FIELD(uint8_t *, e, EN_RECORD)
#define CB_POS(e)    ((const float *)(CB_REC(e) + REC_POS_X))     /* [4U W+0x198] (C) */
#define CB_CLASS(e)  (CB_REC(e)[REC_STATE])                       /* [4U W+0x1c8] (C) */
#define CB_ALERT(e)  (CB_REC(e)[0x2c0])                           /* [4U W+0x34c] (frenzy.c REC_ALERT, S) */
#define CB_SUB_B(e)  (CB_REC(e)[0x5cdd])                          /* [4U W+0x79b0] (ems049.h, S) */
#define CB_GROUP(e)  (CB_REC(e)[0x5ce4])                          /* [4U W+0x79ba] (C) */
#define CB_VARIANT(e) (CB_REC(e)[0x5cb6])                         /* [4U W+0x797e] (C) */
#define CB_SET_UP(e) (CB_REC(e)[0x5cb5])                          /* [4U W+0x797d] (C, ems049_pack.c file head) */
#define cbRand16     FN(uint32_t (*)(void), 0x496f0)              /* [4U 0x2b568c([0xfb6b7c], 1)] (S: any RNG) */
#define cbEnemyAt    FN(uint8_t *(*)(void *, uint32_t), 0x5ceb4)  /* GU's 10 monster slots (nextact.c, C) */

#define T(rec, off)  FIELD(float, rec, off)

/* ---------------------------------------------------------------------------------------------------------------
 * kind 3
 * ------------------------------------------------------------------------------------------------------------- */

/* 4U 0x68bba0 (C): home = zone 0, target pair (4, the zone), one member may attack at a time */
static void cb3_create(uint8_t *rec)
{
    rec[PK_ZONE] = 0;
    pk_689010(rec, 0);
    pk_68d25c(rec, 4, rec[PK_ZONE]);
    rec[PK_4B] = 1;
}

/* 4U table 0xf3d754 (C; read by 0x68c104..0x68c2ac only): the next home zone of the kind 3 by {stage, area, the
 * zone now (the target id +0x14), the zone before (+0x16)}. 4U's form: {u8 stage, list} -> {u8 area, pointers per
 * zone now} -> {u8 zone before, choices} -> {u8 zone, u8 weight} ... 255. Every choice list in the file is ONE entry
 * with weight 100, so a row here is {zone before, next, zone before, next}: the zones form a ring and the pack keeps
 * its direction. Stage 6 (the Great Desert) is not in the table: there the next zone is the target id + 1, 0 from 6
 * on (0x68c2b0). */
static const uint8_t k_next_s17a2[6][4] = {      /* 0xf3e174 */
    {5, 1, 1, 5}, {0, 2, 2, 0}, {1, 3, 3, 1}, {2, 4, 4, 2}, {3, 5, 5, 3}, {4, 0, 0, 4},
};
static const uint8_t k_next_ring10[10][4] = {    /* 0xf3e2cc (stage 17 area 7) and 0xf3e45c (stage 18 area 7): equal */
    {9, 1, 1, 9}, {0, 2, 2, 0}, {1, 3, 3, 1}, {2, 4, 4, 2}, {3, 5, 5, 3},
    {4, 6, 6, 4}, {7, 7, 5, 5}, {6, 8, 8, 6}, {7, 9, 9, 7}, {8, 0, 0, 8},
};
static const struct { uint8_t stage, area, n; const uint8_t (*row)[4]; } k_next[3] = {
    {17, 2, 6, k_next_s17a2},     /* 0xf3d754 -> 0xf3e2f4 */
    {17, 7, 10, k_next_ring10},
    {18, 7, 10, k_next_ring10},   /* 0xf3d75c -> 0xf3e484 */
};

/* 0x68c104..0x68c234 / 0x68c2a4: the table's zone, 255 = none */
static uint32_t cb3_next_zone(const uint8_t *rec)
{
    static uint32_t s_n;
    uint32_t cur = rec[PK_TGT_ID], prev = rec[PK_TGT_OLD + 1];
    for (uint32_t i = 0; i < 3; i++) {
        if (!pk_68fd34(rec[PK_STAGE], k_next[i].stage) || k_next[i].area != rec[PK_AREA]) continue;
        if (cur >= k_next[i].n) {                             /* port-only bound (4U reads past the pointers) */
            pk_stub(&s_n, "0x68c1a4 zone id past the 0xf3d754 lists (4U reads on)", cur, prev);
            return 255;
        }
        const uint8_t *row = k_next[i].row[cur];
        for (uint32_t j = 0; j < 2; j++) {
            if (row[2 * j] != prev) continue;
            uint32_t rnd = (uint16_t)(cbRand16() % 100u), acc = 100;   /* 0x68c1e0: drawn, then the weights add up */
            return (uint16_t)acc > rnd ? row[2 * j + 1] : 255;
        }
        return 255;
    }
    return 255;
}

/* 4U 0x68bbe4 (C) */
static void cb3_frame(uint8_t *rec)
{
    static uint32_t s_n480;
    void *lead = 0, *list[32];
    uint32_t n = 0, arg5 = 0, force = 0;

    /* 0x68bc0c: the leader = the first member */
    FIELD(void *, rec, PK_LEADER) = 0;
    for (uint32_t i = 0; i < 32; i++) {
        void *e = pk_68fbd0(i);
        if (!e || pk_gone(e) || !pk_684bcc(rec, e)) continue;
        lead = e;
        FIELD(void *, rec, PK_LEADER) = e;
        break;
    }
    /* 0x68bc6c: the living members of this kind and group */
    for (uint32_t i = 0; i < 32; i++) list[i] = 0;
    for (uint32_t i = 0; i < 32; i++) {
        void *e = pk_68fbd0(i);
        if (!e || pk_gone(e)) continue;
        if (CB_SET_UP(e) != 1) continue;                      /* 0x68bcd8 */
        uint32_t cat = FIELD(uint8_t, e, EN_ACT_CAT);
        if (cat == 11 || cat == 14 || cat == 12) continue;
        if (dlx_pack_kind(CB_VARIANT(e)) != rec[PK_KIND]) continue;
        uint32_t group = CB_GROUP(e);
        if (group == 255 || group != rec[PK_GROUP]) continue;
        list[n] = e;
        n = (n + 1) & 255;
    }
    /* 0x68bd5c: SPAWN TABLE, the waiting entries: none here (file head) */

    /* 0x68bde4: the state the pack should have */
    uint32_t st = rec[PK_STATE];
    if (st == 0) {
        uint32_t k;
        for (k = 0; k < n; k++) {
            void *e = list[k];
            if (CB_AREA(e) != rec[PK_AREA]) continue;
            if (rec[PK_0F] == 0) {
                if (CB_ALERT(e) != 1) continue;
            } else if (rec[PK_0F] == 1) {
                pk_stub(&s_n480, "0x68be48 W+0x480 == 1 (no GU field: read as 0)", 0x480, 0);
                continue;                                     /* 4U: W+0x480 == 1 and +0x2c > 600.0 (bits) -> 1 */
            } else {
                continue;
            }
            lead = e;                                         /* 0x68be64 */
            st = 1;
            break;
        }
        if (k == n && rec[PK_0F] != 1 && pk_68e280(rec)) { st = 1; arg5 = 1; }
    } else if (st == 1) {
        int keep = 0;
        if (rec[PK_CLAIM] == 2) {                             /* 0x68bf10: a member died */
            if (cbRand16() & 2) rec[PK_CLAIM] = 0;
            else { st = 0; keep = 1; }
        }
        if (!keep) {
            int calm = 1;
            for (uint32_t k = 0; k < n; k++)
                if (CB_ALERT(list[k]) != 0 && rec[PK_AREA] == CB_AREA(list[k])) { calm = 0; break; }
            if (!(rec[PK_ARG5] == 1 && pk_68e280(rec)) && calm) st = 0;
        }
    } else if (st == 5 && rec[PK_TGT] == 3) {
        if (rec[PK_AREA] == rec[PK_TGT_ID]) { st = 0; lead = 0; force = 1; }   /* 0x68bf70: arrived */
    }
    if (force || rec[PK_STATE] != st) pk_68c4d8(rec, st, (uint32_t)lead, arg5);

    /* 0x68bfa8: the state's own work */
    st = rec[PK_STATE];
    if (st == 0) {
        if (rec[PK_0F] == 1) {                                /* 0x68c05c: scared, at most 7200 frames */
            if (dlx_bits_gt(T(rec, PK_T_2C), 7200.0f)) rec[PK_0F] = 0;
            else T(rec, PK_T_2C) = T(rec, PK_T_2C) + pk_dt();
        }
        if (rec[PK_TGT] == 4) pk_689010(rec, rec[PK_TGT_ID]);
        if (rec[PK_OWNED] == 0 || !dlx_bits_gt(T(rec, PK_T_TGT), 180.0f)) return;
        for (uint32_t k = 0; k < n; k++) {
            void *e = list[k];
            if (rec[PK_AREA] != CB_AREA(e)) continue;
            if (!pk_683030(rec, rec[PK_ZONE], CB_POS(e), 0.0f)) continue;
            /* 0x68c104: a member reached the home zone -> the next zone */
            uint32_t z = cb3_next_zone(rec);
            if (z != 255) {
                rec[PK_ZONE] = (uint8_t)z;
            } else {                                          /* 0x68c2b0 */
                z = (rec[PK_TGT_ID] + 1u) & 255;
                rec[PK_ZONE] = (uint8_t)z;
                if (z >= 6) rec[PK_ZONE] = 0;
            }
            pk_689010(rec, rec[PK_ZONE]);
            pk_686dd4(rec, 4, rec[PK_ZONE]);
            return;
        }
        return;
    }
    if (st == 1) {
        /* 0x68c2e4: every 180 frames the pack's target from a member in combat */
        if (dlx_bits_gt(T(rec, PK_T_TGT), 180.0f)) {
            for (uint32_t k = 0; k < n; k++) {
                void *e = list[k];
                if (pk_gone(e)) continue;
                uint32_t cat = FIELD(uint8_t, e, EN_ACT_CAT);
                if (cat == 11 || cat == 14) continue;
                if (dlx_pack_kind(CB_VARIANT(e)) != rec[PK_KIND]) continue;
                if (CB_AREA(e) != rec[PK_AREA] || CB_ALERT(e) != 1) continue;
                pk_68d9d0(rec, e, 0, 0, 0, rec[PK_ARG5] != 0 && rec[PK_OWNED] != 1);
                if (rec[PK_TGT_ID] != 255) break;
            }
        }
        /* 0x68c3e0: a large monster in the pack's area holds the attack back for 1800 frames */
        if (pk_688944(rec, rec[PK_AREA]) != 0) { rec[PK_0E] = 0; rec[PK_0F] = 0; return; }
        if (rec[PK_0E] == 0) {
            T(rec, PK_T_2C) = 0.0f;
            rec[PK_0E] = 1;
            rec[PK_0F] = 1;
        } else if (rec[PK_0E] == 1) {
            T(rec, PK_T_2C) = T(rec, PK_T_2C) + 1.0f;         /* + 1.0 per call, not the time step (C, 0x68c4cc) */
            if (dlx_bits_gt(T(rec, PK_T_2C), 1800.0f)) { rec[PK_0E] = 2; rec[PK_0F] = 2; }
        }
        return;
    }
    if (st != 5) return;
    /* 0x68bfcc: state 5, the target is an area: the record moves there with the first member that is there */
    uint32_t area = rec[PK_AREA], to = rec[PK_TGT_ID];
    if (area == to || rec[PK_TGT] != 3) return;
    uint32_t k;
    for (k = 0; k < n; k++) if (CB_AREA(list[k]) == to) break;
    if (k == n) return;                                       /* 0x68c018: SPAWN TABLE, a waiting entry there: none */
    if (rec[PK_OWNED] == 0) return;                           /* 0x68c468 */
    rec[PK_19] = (uint8_t)area;
    rec[PK_AREA] = (uint8_t)to;
    T(rec, PK_T_44) = 0.0f;
    pk_68ea10(rec);
    pk_683a5c(rec, 3, 0);                                     /* NET: message 3 (0x68c4bc; desc flag 4 not set) */
}

/* 4U 0x68e778(record, the state before, enemy) (C): called by 0x68c4d8 after the new state is stored */
static void cb3_state(uint8_t *rec, uint32_t old_state, uint32_t arg)
{
    void *enemy = (void *)arg;
    uint32_t claim = rec[PK_CLAIM];
    rec[PK_CLAIM] = 0;
    rec[PK_0E] = 0;
    T(rec, PK_T_2C) = 0.0f;
    rec[PK_0F] = 0;
    switch (rec[PK_STATE]) {
    case 0:
        if (old_state == 1 && claim == 2) rec[PK_0F] = 1;     /* a member died: scared */
        if (!enemy) {                                         /* 0x68e970: the home it had */
            pk_689010(rec, rec[PK_ZONE]);
            pk_68d25c(rec, 4, rec[PK_ZONE]);
            return;
        }
        {   /* 0x68e808: the zone 0..5 whose centre is nearest to the enemy */
            const float *p = CB_POS(enemy);
            float best = 0.0f, c[4];
            uint32_t zone = 255;
            for (uint32_t i = 0; i < 6; i++) {
                pk_68a938(pk_68886c(rec, i), c);
                float dx = c[0] - p[0], dy = c[1] - p[1], dz = c[2] - p[2], d;
                float d2 = dx * dx + dy * dy + dz * dz;
                __asm__("vsqrt.f32 %0, %1" : "=t"(d) : "t"(d2));
                if (zone == 255 || best > d) { best = d; zone = i; }
            }
            pk_689010(rec, zone);
            rec[PK_ZONE] = (uint8_t)zone;
            pk_68d25c(rec, 4, zone);
        }
        return;
    case 1:
        if (enemy) pk_68d9d0(rec, enemy, 0, 0, 0, 0);         /* 0x68e9a8: that member's target */
        else if (rec[PK_ARG5] == 1) pk_68d25c(rec, 0, 255);   /* 0x68e9d4: roused by the spawn table */
        return;
    case 5:
        pk_68d25c(rec, 3, pk_689348(rec));                    /* 0x68e7d0: the area to move to */
        return;
    default:
        return;
    }
}

/* ---------------------------------------------------------------------------------------------------------------
 * kinds 4 / 5
 * ------------------------------------------------------------------------------------------------------------- */

/* 4U 0x68cc2c (C): home = zone 11, target pair (4, the zone), step 0. +0x4b is not written: it stays 255 */
static void cb45_create(uint8_t *rec)
{
    rec[PK_ZONE] = 11;
    T(rec, PK_T_2C) = 0.0f;
    pk_689010(rec, 11);
    pk_68d25c(rec, 4, rec[PK_ZONE]);
    rec[PK_0F] = 0;
}

/* 4U 0x68ed28: `bx lr` (C) */
static void cb45_state(uint8_t *rec, uint32_t old_state, uint32_t arg)
{
    (void)rec; (void)old_state; (void)arg;
}

/* log only (test 10): every decision of the ship pack, at most 200 lines. why: what decided */
static void cb4_log(const uint8_t *rec, const char *why, uint32_t a, uint32_t b)
{
    static uint32_t s_n;
    if (++s_n > 200) return;
    logf("delex: ship pack %s (%u, %u): step %u/%u zone %u home %d %d %d, timer %d, members here %u", why, a, b,
         rec[PK_0F], rec[PK_0E], rec[PK_ZONE], (int32_t)T(rec, PK_HOME), (int32_t)T(rec, PK_HOME + 4),
         (int32_t)T(rec, PK_HOME + 8), (int32_t)T(rec, PK_T_TGT), rec[PK_ALIVE_N]);
}

/* 0x68cea4: a new home zone */
static void cb4_zone(uint8_t *rec, uint32_t zone)
{
    rec[PK_ZONE] = (uint8_t)zone;
    pk_689010(rec, zone);
    pk_68d25c(rec, 4, rec[PK_ZONE]);
    cb4_log(rec, "new home zone: 0..3 deck, 4..9 lanes, 10 / 11 far points", zone, 0);
}

/* 4U 0x68ed2c(mgr, record) (C; the tail of 0x68cc7c): the pack keeps to the side Dah'ren Mohran (em 46) is not on.
 * right = 0x834914 < 100 = his position x > 0.0. Zones (ems049_pack.c k_zone_s6a1): deck 0 / 1 at x > 0, 2 / 3 at
 * x < 0; lanes 4..6 at x > 0, 7..9 at x < 0; far points 10 at x > 0, 11 at x < 0. Without him nothing happens. */
void pk_68ed2c(uint8_t *rec)
{
    void *mgr = DLX_PACK_MGR;
    const uint8_t *dah = 0;
    for (uint32_t k = 0; mgr && k < 10 && !dah; k++) {
        const uint8_t *e = cbEnemyAt(mgr, k);
        if (e && (FIELD(uint16_t, e, EN_ID) & 0xff) == (DAHREN_MOHRAN_EM_ID & 0xff)) dah = e;
    }
    if (!dah) return;
    int right = !(CB_POS(dah)[0] <= 0.0f);                    /* 0x834914 */
    uint32_t zone = rec[PK_ZONE];
    {   /* log only: his side, when it changes */
        static uint8_t s_side = 255;
        if (s_side != (uint8_t)right) {
            s_side = (uint8_t)right;
            cb4_log(rec, "Dah'ren Mohran's side (1 = x > 0; the pack keeps to the other)", (uint32_t)right,
                    (uint32_t)(int32_t)CB_POS(dah)[0]);
        }
    }
    switch (rec[PK_0F]) {
    case 0:                                                   /* on a lane (or still at the start zone 11) */
        if (zone < 7 ? !right : right) return;
        rec[PK_0F] = 3;
        rec[PK_0E] = 1;
        cb4_zone(rec, zone < 7 ? 11 : 10);
        T(rec, PK_T_TGT) = 480.0f;
        return;
    case 2:                                                   /* on the deck: the two zones of the other side */
        if (zone < 2 ? !right : right) return;
        cb4_zone(rec, ((cbRand16() & 1) + (zone < 2 ? 2u : 0u)) & 255);
        return;
    case 3:                                                   /* at a far point */
        if (zone > 10 ? right : !right) return;
        rec[PK_0E] = 1;
        cb4_zone(rec, zone > 10 ? 10 : 11);
        T(rec, PK_T_TGT) = 480.0f;
        return;
    default:
        return;
    }
}

/* 4U 0x68cc7c (C) */
static void cb4_frame(uint8_t *rec)
{
    void *first = 0, *list[32];
    uint32_t n = 0;

    /* 0x68cca8: the members in the pack's area; the first is the leader */
    for (uint32_t i = 0; i < 32; i++) {
        void *e = pk_68fbd0(i);
        if (!e || pk_gone(e) || !pk_684bcc(rec, e)) continue;
        if (CB_AREA(e) != rec[PK_AREA]) continue;
        if (CB_SET_UP(e) != 1) continue;                      /* 0x68cd08 */
        if (!first) { FIELD(void *, rec, PK_LEADER) = e; first = e; }
        list[n] = e;
        n = (n + 1) & 255;
    }
    {   /* log only: how many members the callback sees in the pack's area, when it changes */
        static uint8_t s_seen = 255;
        if (s_seen != (uint8_t)n) {
            s_seen = (uint8_t)n;
            cb4_log(rec, "members in the pack's area (0 = the callback does nothing)", n, rec[PK_AREA]);
        }
    }
    if (n == 0 || !first) return;                             /* 0x68d1a4: not even 0x68ed2c */
    if (rec[PK_STATE] != 0) {
        pk_68c4d8(rec, 0, (uint32_t)first, 0);
        if (rec[PK_STATE] != 0) { pk_68ed2c(rec); return; }
    }

    /* 0x68cd78: is the step over -> a new one: 60 % lane, 20 % deck, 20 % far point (lane after a far point) */
    uint32_t step = rec[PK_0F], roll = 0;
    if (step == 0) roll = dlx_bits_gt(T(rec, PK_T_TGT), 480.0f);
    else if (step == 2) roll = rec[PK_0E] == 2;
    else if (step == 3) roll = dlx_bits_gt(T(rec, PK_T_TGT), 1200.0f);
    if (roll) {
        rec[PK_0E] = 0;
        uint32_t r = (uint16_t)(cbRand16() % 100u);
        if (r < 60) rec[PK_0F] = 0;
        else if (r < 80) rec[PK_0F] = 1;
        else rec[PK_0F] = step == 3 ? 0 : 3;
        cb4_log(rec, "roll (0..59 lane, 60..79 deck, 80..99 far point) after step", r, step);
    }

    switch (rec[PK_0F]) {
    case 0:                                                   /* 0x68ce58: a lane of the home's side */
        if (rec[PK_0E] != 0) break;
        rec[PK_0E] = 1;
        {
            uint32_t zone = (cbRand16() % 3u + 4u) & 255;
            if (T(rec, PK_HOME) < 0.0f) zone = (zone + 3) & 255;
            cb4_zone(rec, zone);
        }
        break;
    case 1:
        if (rec[PK_0E] == 0) {                                /* 0x68cef4: the deck zone 0..3 nearest to the home */
            float best = 0.0f, c[4];
            uint32_t zone = 255;
            rec[PK_0E] = 1;
            for (uint32_t i = 0; i < 4; i++) {
                pk_68a938(pk_68886c(rec, i), c);
                float dx = c[0] - T(rec, PK_HOME), dy = c[1] - T(rec, PK_HOME + 4), dz = c[2] - T(rec, PK_HOME + 8);
                float d2 = dx * dx + dy * dy + dz * dz;
                if (zone == 255 || best > d2) { best = d2; zone = i; }
            }
            cb4_zone(rec, zone);
        } else if (rec[PK_0E] == 1) {                         /* 0x68d054: until one member has landed */
            for (uint32_t k = 0; k < n; k++) {
                if (CB_CLASS(list[k]) != 0 || CB_SUB_B(list[k]) != 1) continue;
                T(rec, PK_T_2C) = 0.0f;
                rec[PK_0E] = 2;
                cb4_log(rec, "deck: the first member has landed", k, n);
                break;
            }
        } else if (rec[PK_0E] == 2) {                         /* 0x68d0a4: until all have, or 1200 frames */
            int all = 1;
            for (uint32_t k = 0; k < n; k++)
                if (CB_CLASS(list[k]) != 0 || CB_SUB_B(list[k]) != 1) { all = 0; break; }
            T(rec, PK_T_2C) = T(rec, PK_T_2C) + pk_dt();
            if (!dlx_bits_gt(1200.0f, T(rec, PK_T_2C)) || all) {
                rec[PK_0F] = 2;
                rec[PK_0E] = 0;
                cb4_log(rec, "deck: all landed (1) or 1200 frames passed -> step 2", (uint32_t)all, n);
            }
        }
        break;
    case 2:
        if (rec[PK_0E] == 0) {                                /* 0x68d148: any deck zone */
            rec[PK_0E] = 1;
            cb4_zone(rec, cbRand16() & 3);
        } else if (rec[PK_0E] == 1) {                         /* 0x68d164: until every member has the class 4 */
            uint32_t k;
            for (k = 0; k < n; k++) if (CB_CLASS(list[k]) != 4) break;
            if (k == n) { rec[PK_0E] = 2; cb4_log(rec, "deck left: every member is back in the sand", n, 0); }
        }
        break;
    case 3:                                                   /* 0x68d1b0: a far point */
        if (rec[PK_0E] != 0) break;
        rec[PK_0E] = 1;
        cb4_zone(rec, 10 + (cbRand16() & 1));
        break;
    default:
        break;
    }
    pk_68ed2c(rec);                                           /* 0x68d198 */
}

/* 4U 0x68d1d0 (C): the leader = the first member in the pack's area; nothing else */
static void cb5_frame(uint8_t *rec)
{
    void *first = 0;
    for (uint32_t i = 0; i < 32; i++) {
        void *e = pk_68fbd0(i);
        if (!e || pk_gone(e) || !pk_684bcc(rec, e)) continue;
        if (CB_AREA(e) != rec[PK_AREA]) continue;
        if (!first) { first = e; FIELD(void *, rec, PK_LEADER) = e; }
    }
}

const dlx_pack_cb g_dlx_pack_cb3 = {cb3_create, cb3_frame, cb3_state};
const dlx_pack_cb g_dlx_pack_cb4 = {cb45_create, cb4_frame, cb45_state};
const dlx_pack_cb g_dlx_pack_cb5 = {cb45_create, cb5_frame, cb45_state};
