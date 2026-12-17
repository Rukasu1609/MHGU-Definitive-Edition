/* em092_deck.c: the hunter's deck reactions when Dah'ren rams or tilts the ship (4U, notes/plan.md "Ship fight"; the
 * user: "nach mh4u Vorlage", 2026-12-14). Marks: C = read in code, S = strong, G = guess.
 *
 * 4U (C): the reader 0xb3b124 keeps per hunter the reactType of the KowareObj under him (P2+0x7f4) and a change mark
 * P2+0x7f1 (2 when the old value was 6 / 7, else 1 for a new value != 0, 0 for 0); the switch 0xb188d0 behind the gate
 * 0xb34ba4 (not quest-ending, not group 9, not 0/108, mark != 0, not airborne, local: HP > 0; closed: the mark stays
 * for 2 / 4 / 5 / 6 / 7) starts group-6 actions: 0 / 1 / 3 / 4 / 5 -> 6/11 (mark 1) or 6/23 (mark 2; 6/24 from 0/120 /
 * 0/121); 2 / 6 -> 6/9 or 6/83 (already down); 7 -> 6/79 or 6/84 (already down). 9 / 79 / 83 / 84 = 0xb49d3c(h, v 0 /
 * 3 / 6 / 7) and 11 / 23 / 24 = 0xb4a210(h, v 0 / 1 / 2), with 4U's co_0 100 / 101 / 102 / 105, co_2 51 and co_1 7.
 * GU (C): kind 64 = group 6 with 4U's numbers; its table 0x2b9ac0 sends 9, 10, 11, 23, 24, 79, 83, 84 (and others) to
 * the default 0x2ba46c (back to neutral, read 2026-12-14); GU co_0 100 / 101 / 102 / 105 are empty (deck_em092.py
 * ships 4U's; since 2026-12-14 night its PSL has no posts: 4U's own fall dust MEF 7 / 11 comes from em092_dust.c).
 * Port: hook dah_deck_act at 0x2ba46c (r5 = &hunter+0x250a, set at 0x2b9a58 and kept to the table jump 0x2b9aa4, C)
 * runs the two 4U handlers for those seven numbers on the Great Desert, then GU's common tail 0x2b9d14 (MID_EXIT) as
 * every GU case does. The trigger runs for the LOCAL hunter only (dah_deck_frame from dah_rope_frame) and starts the
 * action with GU's own change 0x2831e0, so GU's action message starts the same action on every other machine's copy,
 * whose step byte +5 (cleared by GU at each action change) runs the same steps there (the rope's way). Port-only: the
 * local trigger (4U runs the switch for every hunter object; in GU only the owner changes a hunter's action, S).
 * GU twins (prep notes, C / S as marked at each define).
 * Early leave of the hold (2026-12-14 night, the user: "früher aufstehen"), 4U 0xb49ffc (C): local, after the 46
 * units, stamina >= 150 (0xb1f528 reads W+0x354; its twin GU 0x2a5cbc reads hunter+0x13e0, the stamina: wystone.c,
 * C; read as a stick test before 0.2.22, the same call) and command 67 (set at 0xb1d0b4 when one of the ten low bits
 * of the held word W+0x3a0 is set, C) -> 0xb23c98(h, 0, v in {3, 7, 8} ? 121 : 120, 0). The ten bits (4U pad table 0xfb8260
 * via 0x694ccc, C): Y, X, R, B, A, L (+ ZR / ZL as R / L in key setting 0); not the D-pad, Start, Select. GU's held
 * word is the hunter's +0x13f4 (copied in 0x2a79cc, C), GU table 0x162aa24 (C): Y 0x10, X 0x20, R 0x40, B 0x80,
 * A 0x100, ZL 0x200, L 0x400, ZR 0x800 -> HELD_ANY. GU's own command 67 is another flag (0x27cd9c), so the buttons are
 * read from the held word. 4U 0/120 = 0xb59420(h, 3) = GU kind-1 119 (GU's table 0x2cbffc sends 116..119 to
 * 0x2d7c38(pl, 0..3), the same handler, variant 3 = motion 111, C): started through GU's 0x2831e0 (GU's action
 * message). 4U 0/121 (0xb596e8, from 6/79 / 6/84, v 3 / 7) has NO GU action (kind-1 120 / 121 -> default, C): ported
 * in 0.2.22 as kind-1 CRAWL_ACT (dah_deck_crawl, run from the rope's kind-1 hook; the Discord report: holding on the
 * tilted deck did not stop the slide, the hunter lay through the 1000-unit hold). Its 6/35 = 4U 0xb49d3c(h, 1) (case
 * 0xb11300, C) -> h_b49d3c v1. Mark 2 while in GU 1/119 (= 4U 0/120) or CRAWL_ACT (0/121) -> 6/24 (0xb188d0 /
 * 0xd06078, C).
 * Deck side camera (4U 0xc04714 + 0xc02b08, C): dah_deck_cam, see there.
 * NOT ported (logged once each, see plan.md): vt+0x98(h, 0) after the hold; h+0xd38 = 0.7;
 * 0xb3ca18(h, 0); P2+0x188 / +0x190 / +0x194; 0xb6d490(h, 0x100000) (its GU bit is a guess: not written). Log:
 * "deck: ...". */
#include "game.h"
#include "util.h"
#include "em092.h"
#include "se4u.h"

#define DECK_PATH     "mhgu_de\\em092_deck"
#define DTI_RMOTION   0x2125210u    /* rMotionList (em092_rope.c) */
#define DTI_PSL       0x188a074u    /* rProofEffectMotSequenceList (em092_rope.c) */
#define RES_MGR       0x2126a64u
#define FILE_MGR      0x18571e8u
#define VT_RMOTION    0x1792f98u
#define RES_DATA      0x64u
#define MDL_BANKS     0xf04u
#define CO0_SLOT      0u
#define PSL_CO0       0x8d7u        /* GU's co_0 PSL: file ID 0x8d7 + bank (0x29af34; the rope's co_2 is 0x8d9) */
static const uint16_t k_slots[4] = {100, 101, 102, 105};   /* 4U co_0 = GU co_0, same index */

#define H_STEP        0x5u
#define H_YAW         0xfecu
#define H_YAW_TGT     0x14a0u
#define H_HP          0x13d6u
#define H_AREA        0x1054u
#define H_AIR         0x2505u       /* u8 4U W+0x370 (2 = airborne, C) */
#define H_KIND        0x2506u
#define H_ACT         0x250au
#define H_DT          0x1cu
#define H_DECK_REACT  0x2ef8u       /* u8 4U P2+0x7f4 (GU reader 0x2e959c, C) */
#define H_DECK_YAW    0x2efau       /* u16 4U P2+0x7f2 (C) */
#define H_GROUND_KOBJ 0x1063u       /* u8 4U W+0x473 (C) */
#define H_HELD        0x13f4u       /* u16 held buttons = 4U W+0x3a0 (GU 0x2a79cc from [0x188c670]+0x6b9c, C) */
#define HELD_ANY      0x0ff0u       /* GU Y X R B A ZL L ZR = 4U's ten low bits' buttons (tables above, C) */
#define KIND_DECK     64u           /* GU kind of 4U group 6 (dispatcher 0x282dc8, C) */
#define KIND_G0       1u            /* GU kind of 4U group 0 */
#define ACT_DOWN3     119u          /* GU 1/119 = 4U 0/120 = 0x2d7c38(pl, 3) / 0xb59420(h, 3) (C) */
#define staminaAt     FN(int (*)(void *, int), 0x2a5cbc)   /* stamina >= n; 4U 0xb1f528 (C) */
#define plStamina     FN(void (*)(void *, float), 0x2a5ce4) /* local: a cost (< 0) after the skills -> 0x2a3e50; 4U
                                                             * 0xb46b9c (S: the same shape, GU checks more skills) */
#define H_STAMINA     0x13e0u       /* f32 = 4U W+0x354 (C) */
#define H_FLOOR_W2    0x1068u       /* u32 the floor's group word 2 = 4U W+0x478 (em092_rope.c, C) */
#define FLOOR_SAND    0x800u
#define H_POS         0x40u
#define H_ANG         0xfe8u        /* u32 angles x / y / z = 4U W+0x20 / +0x24 / +0x28 (yaw +0xfec, C; x / z S) */
#define CRAWL_ACT     DAH_CRAWL_ACT /* 4U 0/121: kind-1 387, free in GU (0x2cbfcc table entry 387 = default, C) */
#define MOT_CRAWL     2053u         /* 4U 0x235 = co_2 53: GU's own (32 frames and the same bones in both, S) */
#define SE_CRAWL      36u           /* pl_zusa_l: GU's quest request 36 = 4U's (se4u.c, C) */
#define KIND_FAINT    0x100u        /* group 8 */
#define KIND_G9       0x200u        /* group 9 */

#define G_PLAYERS     0x1885b58u
#define G_QUEST       0x188ad90u
#define isLocal       FN(uint32_t (*)(void *), 0x27bcd0)
#define plAction      FN(void (*)(void *, uint32_t, uint32_t, uint32_t), 0x2831e0)   /* 4U 0xb23c98 (S) */
#define plMotion      FN(void (*)(void *, uint32_t, float, float), 0x281998)         /* 4U 0xb0c700 (C) */
#define plMotion2     FN(void (*)(void *, uint32_t, float, float), 0x281c30)         /* 4U 0xb0c810 (C) */
#define motEnd        FN(int (*)(void *), 0x950bcc)                                  /* 4U 0xb08fdc, (pl + 1200) (C) */
#define plNeutral     FN(void (*)(void *, uint32_t, uint32_t, uint32_t, uint32_t), 0x2b6e94)   /* 4U 0xb1d7b4 (S) */
#define plState       FN(void (*)(void *, uint32_t, uint32_t, uint32_t), 0x282fd8)   /* 4U 0xb22734 (S) */
#define plFlagB       FN(void (*)(void *, uint32_t), 0x2a25a8)                       /* 4U 0xb3a624 (C) */
#define plF1b8        FN(void (*)(void *, uint32_t, float), 0x2a6760)                /* 4U 0xb6d468 (S) */
#define plDown        FN(uint32_t (*)(void *, uint32_t), 0x2f59fc)                   /* 4U 0xd05da4 (C) */
#define questBusy     FN(uint32_t (*)(uint32_t, uint32_t, uint32_t), 0x3a5ed0)       /* 4U 0x6b4014 role (S) */
#define resByFile     FN(void *(*)(void *, uint32_t, void *), 0x152960)
#define resRelease    FN(void (*)(void *), 0x887660)
#define VT_GROUND     (0x46c / 4)   /* 4U vt+0xc8(h, 0) (S) */
#define VT_END        (0x7d4 / 4)   /* 4U 0xb2a3e4 (C) */
#define MOT_FALL      2051u         /* 4U 0x233 = co_2 51 (GU's own, C) */
#define MOT_UP        1007u         /* 4U 0x107 = co_1 7 (GU's own, C) */

int dala_walk_hunter_on(const void *pl) __attribute__((weak, visibility("hidden")));

typedef void *(*res_get_t)(void *mgr, void *dti, const char *path, uint32_t mode);
static void *s_list, *s_psl;
static uint8_t s_tried, s_psl_tried;
static uint32_t s_logs;
static int log_ok(void) { return ++s_logs <= 150; }

/* 4U table 0x100c850: {fall timer, hold} per variant 0..8 (C) */
static const float k_tab[9][2] = {{60, 1000}, {0, 1000}, {30, 250}, {60, 1000}, {30, 140}, {30, 500}, {30, 1000},
                                  {20, 1000}, {0, 1000}};

struct deck {
    void *pl;
    float t38, t3c, t40, hold;      /* 4U P2+0x38 / +0x3c / +0x40 / +0x7f8 (each machine's own copy, from the steps) */
    uint8_t cur, prev, mark;        /* 4U P2+0x7f4 / +0x7f5 / +0x7f1 (local hunter only) */
    uint8_t said;
};
static struct deck s_deck[4];

static struct deck *deck_of(void *pl)
{
    uint32_t mgr = *(uint32_t *)MAIN(G_PLAYERS);
    for (uint32_t k = 0; mgr && k < 4; k++)
        if (FIELD(void *, mgr, 0x1c + 4 * k) == pl) {
            struct deck *d = &s_deck[k];
            if (d->pl != pl) { d->pl = pl; d->cur = d->prev = d->mark = d->said = 0; }
            return d;
        }
    return 0;
}

static uint32_t *lmt_table(void *res, uint32_t *count)
{
    if (!res || FIELD(uint32_t, res, 0) != MAIN(VT_RMOTION)) return 0;
    uint8_t *d = FIELD(uint8_t *, res, RES_DATA);
    if (!d || FIELD(uint32_t, d, 0) != 0x00544d4cu || FIELD(uint16_t, d, 4) != 67) return 0;
    *count = FIELD(uint16_t, d, 6);
    return (uint32_t *)(d + 8);
}

/* the hunter's co_0 slots 100 / 101 / 102 / 105 -> ours (empty slots only; the rope's rope_motions); 1 = all in place */
static int deck_motions(void *pl)
{
    if (!s_tried) {
        s_tried = 1;
        void *mgr = *(void **)MAIN(RES_MGR);
        res_get_t get = (*(res_get_t **)mgr)[0x30 / 4];
        s_list = get(mgr, (void *)MAIN(DTI_RMOTION), DECK_PATH, 1);
        uint32_t n = 0;
        if (!lmt_table(s_list, &n) || n < 4) {
            logf("deck: motions %s NOT loaded (%x, %u slots): deck reactions stay off", DECK_PATH,
                 (uint32_t)(uintptr_t)s_list, n);
            s_list = 0;
        } else logf("deck: motions %s loaded (%x, %u slots)", DECK_PATH, (uint32_t)(uintptr_t)s_list, n);
    }
    uint32_t n = 0, m = 0, *src = lmt_table(s_list, &n), *dst = lmt_table(FIELD(void *, pl, MDL_BANKS + 4 * CO0_SLOT), &m);
    if (!src || !dst || m <= 105) return 0;
    int ok = 1;
    for (uint32_t k = 0; k < 4; k++) {
        uint32_t s = k_slots[k];
        if (dst[s] == src[k]) continue;
        if (dst[s]) { if (log_ok()) logf("deck: GU co_0 slot %u is not empty: left alone", s); ok = 0; continue; }
        dst[s] = src[k];
        if (log_ok()) logf("deck: motion put into the hunter %x co_0 slot %u", (uint32_t)(uintptr_t)pl, s);
    }
    return ok;
}

/* a loaded PSL's entry table (em092_rope.c psl_table) */
static void **psl_table(void *res, uint32_t *count)
{
    if (!res) return 0;
    uint8_t *d = FIELD(uint8_t *, res, RES_DATA);
    if (!d || FIELD(uint32_t, d, 0) != 0x004c5350u || FIELD(uint16_t, d, 4) != 2) return 0;
    *count = FIELD(uint16_t, d, 6);
    return (void **)(d + 8);
}

/* GU's co_0 PSL entries 100 / 101 (GU's own, WITHOUT posts: deck_em092.py asserts it; GU never plays these motions,
 * their LMT slots are empty) -> ours. Every action start, as the rope (GU may have reloaded its PSL). Since 2026-12-14
 * night our file has no entries (deck_em092.py): nothing is put in, GU's entries stay; 4U's fall dust (MEF 7 / 11 =
 * qe007_000 x1.6 / qe007_005, pale sand) is posted by em092_dust.c, no longer GU's dark 207 / 208. */
static void deck_effects(void)
{
    if (!s_psl_tried) {
        s_psl_tried = 1;
        void *mgr = *(void **)MAIN(RES_MGR);
        res_get_t get = (*(res_get_t **)mgr)[0x30 / 4];
        s_psl = get(mgr, (void *)MAIN(DTI_PSL), DECK_PATH, 1);
        uint32_t n = 0;
        if (!psl_table(s_psl, &n) || n < 4) {
            logf("deck: effects %s.psl NOT loaded (%x, %u entries): no fall dust", DECK_PATH, (uint32_t)(uintptr_t)s_psl, n);
            s_psl = 0;
        }
    }
    uint32_t n = 0, m = 0, put = 0;
    void **src = psl_table(s_psl, &n);
    void *fm = *(void **)MAIN(FILE_MGR);
    if (!src || !fm) return;
    void *gu = resByFile(fm, PSL_CO0, (void *)MAIN(DTI_PSL));
    void **dst = psl_table(gu, &m);
    if (dst && m > 105)
        for (uint32_t k = 0; k < 4; k++) {
            uint32_t s = k_slots[k];
            if (!src[k] || dst[s] == src[k]) continue;
            dst[s] = src[k];
            put++;
        }
    if (put && log_ok()) logf("deck: effects: GU co_0 PSL %x (%u entries), %u of ours put in", (uint32_t)(uintptr_t)gu, m, put);
    if (gu) resRelease(gu);
}

static float pl_dt(void *pl)
{
    float d = FIELD(float, pl, H_DT);
    return d > 0.0f && d <= 16.0f ? d : 1.0f;
}

/* 4U 0xb0709c: t -= speed, 1 once <= 0 (clamped) */
static int tdown(void *pl, float *t)
{
    if (*t <= 0.0f) { *t = 0.0f; return 1; }
    *t -= pl_dt(pl);
    if (*t > 0.0f) return 0;
    *t = 0.0f;
    return 1;
}

static void face_deck(void *pl)    /* 4U: P2+0xb0 = W+0x24 = P2+0x7f2 + 0x8000 */
{
    uint32_t y = (FIELD(uint16_t, pl, H_DECK_YAW) + 0x8000u) & 0xffff;
    FIELD(uint32_t, pl, H_YAW) = y;
    FIELD(uint32_t, pl, H_YAW_TGT) = y;
}

static void say_once(struct deck *d, uint8_t bit, const char *what)
{
    if (d && !(d->said & bit) && log_ok()) { d->said |= bit; logf("deck: NOT ported (OPEN): %s", what); }
}

static void vcall1(void *pl, uint32_t slot, uint32_t a)
{
    ((void (*)(void *, uint32_t))((*(uint32_t **)pl)[slot]))(pl, a);
}

/* 6/9, 6/79, 6/83, 6/84 = 4U 0xb49d3c(h, v) (C, read whole: jump tables 0xb49d90 / 0xb49dd4) */
static void h_b49d3c(void *pl, struct deck *d, uint32_t v)
{
    uint8_t *step = &FIELD(uint8_t, pl, H_STEP);
    plF1b8(pl, 1, 4.0f);                                          /* 0xb49d58 */
    switch (*step) {
    case 0:                                                       /* 0xb49da8 */
        *step = 1;
        deck_effects();
        plState(pl, 0, 0, 0);
        switch (v) {
        case 0: case 3:
            *step = 2; plMotion(pl, MOT_FALL, 0.0f, 0.0f); face_deck(pl); d->t38 = k_tab[v][0]; d->t3c = 46.0f; break;
        case 1: case 8:
            *step = 3; plMotion2(pl, 101, 10.0f, 68.0f); face_deck(pl); d->t3c = 0.0f; d->hold = k_tab[v][1]; break;
        case 2: case 4: case 5:
            *step = 2; plMotion(pl, MOT_FALL, 0.0f, 0.0f); d->t38 = k_tab[v][0]; d->t3c = 46.0f; break;
        case 6: case 7:
            plMotion(pl, 100, 0.0f, 0.0f); face_deck(pl); break;
        }
        say_once(d, 8, "0xb6d490(h, 0x100000): GU bit not proven, not written");
        vcall1(pl, VT_GROUND, 0);                                 /* 0xb49f20 vt+0xc8(h, 0) (S) */
        if (log_ok())
            logf("deck: %s hunter %x 6/%u (4U 0xb49d3c v%u) start, deck yaw %x", isLocal(pl) ? "local" : "other",
                 (uint32_t)(uintptr_t)pl, FIELD(uint16_t, pl, H_ACT), v, FIELD(uint16_t, pl, H_DECK_YAW));
        return;
    case 1:                                                       /* 0xb49f38 */
        if (!motEnd((uint8_t *)pl + 1200)) return;
        *step = 2;
        plMotion2(pl, MOT_FALL, 4.0f, 20.0f);
        d->t38 = k_tab[v][0]; d->t3c = 46.0f;
        return;
    case 2:                                                       /* 0xb49f90 */
        plF1b8(pl, 1, 2.0f);
        if (!tdown(pl, &d->t38)) return;
        *step = 3;
        plMotion(pl, 101, 2.0f, 0.0f);
        d->hold = k_tab[v][1];
        return;
    case 3:                                                       /* 0xb49ffc */
        if (isLocal(pl)) {
            tdown(pl, &d->t3c);
            /* 4U: 0xb1f528(h, 150) && 0xb248a4(h, 67) && P2+0x3c <= 0 -> 0xb23c98(h, 0, v in {3, 7, 8} ? 121 : 120, 0) */
            uint32_t held = FIELD(uint16_t, pl, H_HELD) & HELD_ANY;
            if (staminaAt(pl, 150) && held && d->t3c <= 0.0f) {
                if (v == 3 || v == 7 || v == 8) {
                    logf("deck: early leave: hunter %x 6/%u (v%u), stamina %d + buttons %x -> GU 1/%u (4U 0/121, "
                         "crawl back) via GU's action message", (uint32_t)(uintptr_t)pl, FIELD(uint16_t, pl, H_ACT), v,
                         (int)FIELD(float, pl, H_STAMINA), held, CRAWL_ACT);
                    plAction(pl, KIND_G0, CRAWL_ACT, 0);
                    return;
                } else {
                    logf("deck: early leave: hunter %x 6/%u (v%u), stamina + buttons %x -> GU 1/%u (4U 0/120) via "
                         "GU's action message", (uint32_t)(uintptr_t)pl, FIELD(uint16_t, pl, H_ACT), v, held, ACT_DOWN3);
                    plAction(pl, KIND_G0, ACT_DOWN3, 0);
                    return;
                }
            }
        }
        if (v == 3 || v == 7 || v == 8) say_once(d, 2, "h+0xd38 = 0.7 in the hold (no GU twin found)");
        if (!tdown(pl, &d->hold)) return;
        if (isLocal(pl)) say_once(d, 4, "vt+0x98(h, 0) after the hold (no GU twin found; taken as 0)");
        *step = 4;
        plMotion(pl, 102, 6.0f, 0.0f);
        return;
    case 4:                                                       /* 0xb4a180 */
        if (!motEnd((uint8_t *)pl + 1200)) return;
        *step = 5;
        plMotion(pl, MOT_UP, 2.0f, 52.0f);
        return;
    case 5:                                                       /* 0xb4a1c4 */
        if (!motEnd((uint8_t *)pl + 1200)) return;
        *step = 0xff;
        if (log_ok()) logf("deck: hunter %x 6/%u over -> neutral", (uint32_t)(uintptr_t)pl, FIELD(uint16_t, pl, H_ACT));
        plNeutral(pl, FIELD(uint8_t, pl, H_AIR), 4, 0, 0);
        return;
    }
}

/* 6/11, 6/23, 6/24 = 4U 0xb4a210(h, v) (C, read whole) */
static void h_b4a210(void *pl, uint32_t v)
{
    uint8_t *step = &FIELD(uint8_t, pl, H_STEP);
    plF1b8(pl, 1, 4.0f);                                          /* 0xb4a224 */
    switch (*step) {
    case 0:                                                       /* 0xb4a280 */
        *step = 1;
        deck_effects();
        plState(pl, 0, 0, 0);
        plFlagB(pl, 1);
        if (v == 0) { *step = 2; plMotion2(pl, 105, 4.0f, 0.0f); }
        else if (v == 1) plMotion2(pl, 102, 6.0f, 0.0f);
        else if (v == 2) { *step = 2; plMotion2(pl, MOT_UP, 6.0f, 52.0f); }
        if (log_ok())
            logf("deck: %s hunter %x 6/%u (4U 0xb4a210 v%u) start", isLocal(pl) ? "local" : "other",
                 (uint32_t)(uintptr_t)pl, FIELD(uint16_t, pl, H_ACT), v);
        return;
    case 1:                                                       /* 0xb4a324 */
        if (!motEnd((uint8_t *)pl + 1200)) return;
        *step = 2;
        plMotion2(pl, MOT_UP, 6.0f, 52.0f);
        return;
    case 2:                                                       /* 0xb4a254 */
        if (!motEnd((uint8_t *)pl + 1200)) return;
        *step = 0xff;
        if (log_ok()) logf("deck: hunter %x 6/%u over (4U 0xb2a3e4)", (uint32_t)(uintptr_t)pl, FIELD(uint16_t, pl, H_ACT));
        /* 4U 0xb4a27c: 0xb2a3e4(h, 0, 10, 0) (C); GU vt+0x7d4 = its twin (C, the case-12 pair) */
        ((void (*)(void *, uint32_t, uint32_t, uint32_t))((*(uint32_t **)pl)[VT_END]))(pl, 0, 10, 0);
        return;
    }
}

/* 4U 0xb2a9b8(h, f) (C): (0, 0, f) turned by the angles x, y, z, its height dropped, times the step, added to the
 * position (4U's sin / cos tables = sinf / cosf of the angle, game.h, C) */
static void crawl_move(void *pl, float f)
{
    float a[3];
    for (int i = 0; i < 3; i++) a[i] = (float)(FIELD(uint32_t, pl, H_ANG + 4 * i) & 0xffffu) * (6.2831853f / 65536.0f);
    float y = -sinf_gu(a[0]) * f, z = cosf_gu(a[0]) * f;          /* about x, from (0, 0, f) */
    float sy = sinf_gu(a[1]), cy = cosf_gu(a[1]);
    float x1 = sy * z, z1 = cy * z;                               /* 0xaad5b0: about y */
    float x2 = cosf_gu(a[2]) * x1 - sinf_gu(a[2]) * y;           /* about z; y = 0 */
    float dt = pl_dt(pl);
    FIELD(float, pl, H_POS) += x2 * dt;
    FIELD(float, pl, H_POS + 8) += z1 * dt;
}

/* 4U 0/121 = 0xb596e8(h, 0) (C, read whole; the group-0 case 0xb1421c is its only caller, so variant 0): get up,
 * then crawl back while a button is held and stamina lasts, at its cost; then back down (6/35) while the deck still
 * throws (reactType 2 / 6 / 7), else neutral. From the rope's kind-1 hook (em092_rope.c dah_rope_act_c); 1 = ran. */
int dah_deck_crawl(void *pl)
{
    struct deck *d = deck_of(pl);
    if (!d || !deck_motions(pl)) {
        if (log_ok()) logf("deck: hunter %x 1/%u (4U 0/121) but the motions are not in place: GU's neutral",
                           (uint32_t)(uintptr_t)pl, CRAWL_ACT);
        return 0;
    }
    uint8_t *step = &FIELD(uint8_t, pl, H_STEP);
    plF1b8(pl, 0, 4.0f);                                          /* 0xb59704 */
    switch (*step) {
    case 0:                                                       /* 0xb5984c */
        *step = 1;
        plState(pl, 0, 0, 0);
        plMotion2(pl, 102, 4.0f, 0.0f);
        say_once(d, 8, "0xb6d490(h, 0x100000): GU bit not proven, not written");
        plFlagB(pl, 1);
        d->t3c = 50.0f;
        d->t40 = 40.0f;
        if (log_ok())
            logf("deck: %s hunter %x 1/%u (4U 0/121) start: get up, stamina %d", isLocal(pl) ? "local" : "other",
                 (uint32_t)(uintptr_t)pl, CRAWL_ACT, (int)FIELD(float, pl, H_STAMINA));
        return 1;
    case 1:                                                       /* 0xb598b4 */
        tdown(pl, &d->t3c);
        tdown(pl, &d->t40);
        if (!motEnd((uint8_t *)pl + 1200)) return 1;
        *step = 2;
        plMotion2(pl, MOT_CRAWL, 6.0f, 20.0f);
        return 1;
    case 2:                                                       /* 0xb59734 */
        if (tdown(pl, &d->t40)) {                                 /* 0x2fce0c(sound, 0, 36, h, ..): attached, 40 */
            static uint32_t s_n;
            d->t40 = 40.0f;
            se4u_play_at(pl, SE_CRAWL, &FIELD(float, pl, H_POS), FIELD(uint8_t, pl, H_AREA), ++s_n > 5);
        }
        if (isLocal(pl)) {
            plStamina(pl, -3.0f);                                 /* 0xb597a0 */
            if (tdown(pl, &d->t3c) &&
                !((FIELD(uint16_t, pl, H_HELD) & HELD_ANY) && FIELD(float, pl, H_STAMINA) > 0.0f)) {
                uint8_t c = FIELD(uint8_t, pl, H_DECK_REACT);
                logf("deck: hunter %x 1/%u (4U 0/121) over: buttons %x, stamina %d, reactType %u -> %s",
                     (uint32_t)(uintptr_t)pl, CRAWL_ACT, FIELD(uint16_t, pl, H_HELD) & HELD_ANY,
                     (int)FIELD(float, pl, H_STAMINA), c, c == 2 || c == 6 || c == 7 ? "6/35" : "neutral");
                if (c == 2 || c == 6 || c == 7) plAction(pl, KIND_DECK, 35, 0);   /* 0xb5991c: 0xb23c98(h, 6, 35, 12) */
                else plNeutral(pl, 0, 6, 0, 0);                   /* 0xb59818: 0xb1d7b4(h, 0, 6, 0, 0) */
            }
        }
        if (FIELD(uint32_t, pl, H_FLOOR_W2) & FLOOR_SAND) return 1;   /* 0xb5981c: not on the sand */
        crawl_move(pl, -1.0f);                                    /* 0xb59974: 0xb2a9b8(h, -1) */
        return 1;
    }
    return 1;
}

/* hook at 0x2ba46c (GU kind-64 default case; r5 = &hunter+0x250a): 1 = ours ran (-> GU's common tail 0x2b9d14) */
int dah_deck_act_c(uint32_t *regs)
{
    uint8_t *p5 = (uint8_t *)(uintptr_t)regs[5];
    void *pl = p5 - H_ACT;
    if (FIELD(uint16_t, pl, H_KIND) != KIND_DECK || !dah_on_desert()) return 0;
    uint32_t act = FIELD(uint16_t, pl, H_ACT), v;
    int big;
    switch (act) {
    case 9: big = 1; v = 0; break;
    case 35: big = 1; v = 1; break;                               /* 0/121's way back down (0xb11300, C) */
    case 79: big = 1; v = 3; break;
    case 83: big = 1; v = 6; break;
    case 84: big = 1; v = 7; break;
    case 11: big = 0; v = 0; break;
    case 23: big = 0; v = 1; break;
    case 24: big = 0; v = 2; break;
    default: return 0;
    }
    if (!deck_motions(pl)) {                                      /* never play an empty slot */
        if (log_ok()) logf("deck: hunter %x 6/%u but the motions are not in place: GU's neutral", (uint32_t)(uintptr_t)pl, act);
        return 0;
    }
    struct deck *d = deck_of(pl);
    if (!d) return 0;
    if (big) h_b49d3c(pl, d, v); else h_b4a210(pl, v);
    return 1;
}

/* the local hunter, every frame in area 1 of the Great Desert (dah_rope_frame): 4U's reader 0xb3b124 + switch
 * 0xb188d0. hold = the ship in 4U's 19 / 20 hold (em092_ship.c dah_ship_hold: 4U keeps reactType 5 there). */
static void deck_cam_trigger(void *pl);

void dah_deck_frame(void *pl, int hold)
{
    deck_cam_trigger(pl);
    struct deck *d = deck_of(pl);
    if (!d) return;
    deck_motions(pl);
    uint32_t kind = FIELD(uint16_t, pl, H_KIND), act = FIELD(uint16_t, pl, H_ACT);
    int air = FIELD(uint8_t, pl, H_AIR) == 2;
    int on_mon = dala_walk_hunter_on && dala_walk_hunter_on(pl);
    /* reader (0xb3b124) */
    if (air && d->cur == 7) {
        /* 4U: nothing while airborne on a 7 */
    } else if (on_mon || !FIELD(uint8_t, pl, H_GROUND_KOBJ)) {
        d->prev = d->cur = 0;                                     /* 4U: the mark is not touched */
    } else {
        uint8_t c = FIELD(uint8_t, pl, H_DECK_REACT);             /* GU's reader 0x2e959c this frame */
        if (hold) c = 5;                                          /* 4U 0x1cef5c / 0x1cef88 keep 5 in the hold */
        d->cur = c;
        if (d->prev != c) {
            d->mark = d->prev == 6 || d->prev == 7 ? 2 : c ? 1 : 0;
            if (log_ok())
                logf("deck: reactType %u -> %u, mark %u (kobj %u, kind %x action %u)", d->prev, c, d->mark,
                     FIELD(uint8_t, pl, H_GROUND_KOBJ), kind, act);
        }
        d->prev = c;                                              /* 0x6c5090 taken as true (G) */
    }
    if (!d->mark) return;
    /* 0xb18618 before the gate: group 8 -> out; on a monster -> out */
    if (kind == KIND_FAINT || on_mon) return;
    uint32_t q = *(uint32_t *)MAIN(G_QUEST);
    int closed = (q && questBusy(q, 0, 1) == 1) || kind == KIND_G9 || (kind == 1 && act == 108) || air ||
                 FIELD(int16_t, pl, H_HP) <= 0;                   /* gate 0xb34ba4; 0/108 = GU kind 1 108 (G) */
    uint8_t c = d->cur, m = d->mark;
    if (closed) {
        if (!(c == 2 || c == 4 || c == 5 || c == 6 || c == 7)) d->mark = 0;   /* 0xb18ab4 */
        return;
    }
    d->mark = 0;                                                  /* 0xb188c8 */
    uint32_t id;
    if (c == 0 || c == 1 || c == 3 || c == 4 || c == 5)                          /* 0xd06078: in 0/120 / 0/121 */
        id = m == 2 ? (kind == KIND_G0 && (act == ACT_DOWN3 || act == CRAWL_ACT) ? 24 : 23) : 11;
    else if (c == 2 || c == 6) id = plDown(pl, 4) ? 83 : 9;
    else if (c == 7) id = plDown(pl, 4) ? 84 : 79;
    else return;
    if (!deck_motions(pl)) {
        if (log_ok()) logf("deck: would start 6/%u, but the motions are not in place: nothing started", id);
        return;
    }
    logf("deck: start 6/%u for the local hunter (reactType %u, mark %u, kind %x action %u) via GU's action message",
         id, c, m, kind, act);
    plAction(pl, KIND_DECK, id, 0);                               /* 4U 0xb23c98(h, 6, id, 12 / 13): flags G */
}

/* ---- the deck side camera (the user: "die seitenkamera wie in mh4u", 2026-12-14 night) ----
 * 4U (C): the ship KowareObj's update (mType 2, 0x1cd1c0, in its states 3 / 4; state 3 is set by the play function
 * 0x1d2a10 = GU 0x515328, so once per action start, S) calls 0xc04714(camera, points, 1, kobj area, 50, 120, 30) when
 * the LOCAL player (0xaf79a4) stands on it (W+0x473 == kobj +0x4d; in state 0xd05d2c W+0x4a3: not ported) and the
 * area is the current one: actions 17 / 21 -> point list 0x10b92ac (1400, 600, 0), 18 / 22 -> 0x10b92b8 (-1400, 600,
 * 0), world coordinates (no ship matrix). 0xc04714 copies the camera's eye (+0x40) and field of view (+0x3c,
 * 0xc46540) and starts the timer; 0xc02b08 then each frame: k = t / 30 (1 after 30), eye = lerp(eye at the start,
 * point, k), fov = lerp(fov at the start, 50, k), look-at = the hunter's logic position + the camera's height offset,
 * until t >= 150 (120 + 30): the flag clears, no blend-out code (the normal camera takes over).
 * GU (C): the camera's eye +0x40..+0x48 and look-at +0x60..+0x68 are written at 0x25450..0x25464 of its update
 * 0x24e54, the eye = look-at + (s0, s12, s14) at 0x25434 (the hook dah_rope_cam, em092_rope.c); +0x3c = the field
 * of view in degrees (0x1c358: x pi / 180 -> the perspective 0x7c617c; GU's update writes it at 0x250a4 / 0x25304,
 * before the hook). So here, in that hook, for the local hunter's camera: the eye offsets are set so that the eye is
 * 4U's blended eye, and +0x3c the blended fov. The look-at stays GU's (its hunter + height offsets = 4U's role, S).
 * Display only, on each machine for its own local hunter (4U: the local player only); nothing is sent. The timer
 * counts the hunter's frame step (4U: the camera's own step, the same game clock, S). */
#define CAM_HUNTER    0x85cu        /* the camera's hunter (em092_rope.c) */
#define CAM_FOV       0x3cu
#define CAM_EYE       0x40u
#define CAM_FOV_TO    50.0f         /* 4U 0x1cc69c (C) */
#define CAM_BLEND     30.0f         /* 4U 0x1cd444 (C) */
#define CAM_LEN       150.0f        /* 4U 120 (0x1cd468) + 30 (C) */
static const float k_side[2][3] = {{1400.0f, 600.0f, 0.0f}, {-1400.0f, 600.0f, 0.0f}};   /* 0x10b92ac / 0x10b92b8 */

static struct {
    void *pl;
    float pt[3], eye0[3], fov0, t;
    uint8_t on, started, seen, last_act, last_st;
} s_dcam;

/* every frame for the local hunter in area 1 (dah_deck_frame): the start of ship action 17 / 21 / 18 / 22 */
static void deck_cam_trigger(void *pl)
{
    uint32_t act, st, id, area;
    if (!dah_ship_info(&act, &st, &id, &area)) { s_dcam.seen = 0; return; }
    int first = !s_dcam.seen, side = act == 17 || act == 21 ? 0 : act == 18 || act == 22 ? 1 : -1;
    int start = !first && (act != s_dcam.last_act || ((st == 3 || st == 4) && s_dcam.last_st != 3 && s_dcam.last_st != 4));
    s_dcam.seen = 1;
    s_dcam.last_act = (uint8_t)act;
    s_dcam.last_st = (uint8_t)st;
    if (!start || side < 0) return;
    if (s_dcam.on && s_dcam.pl == pl && s_dcam.t < 5.0f && s_dcam.pt[0] == k_side[side][0]) return;   /* same start */
    if (FIELD(uint8_t, pl, H_GROUND_KOBJ) != id || FIELD(uint8_t, pl, H_AREA) != area) {
        if (log_ok()) logf("deck: camera: ship action %u, but the local hunter is not on the ship (kobj %u / %u, area %u / %u)",
                           act, FIELD(uint8_t, pl, H_GROUND_KOBJ), id, FIELD(uint8_t, pl, H_AREA), area);
        return;
    }
    s_dcam.pl = pl;
    for (int i = 0; i < 3; i++) s_dcam.pt[i] = k_side[side][i];
    s_dcam.t = 0.0f;
    s_dcam.started = 0;
    s_dcam.on = 1;
    logf("deck: camera: ship action %u (status %u) -> 4U side camera at (%d, 600, 0) for %u frames", act, st,
         (int)k_side[side][0], (uint32_t)CAM_LEN);
}

/* from dah_rope_cam_c (hook 0x25434 in GU's camera update; r4 = the camera, s6 / s2 / s4 = look-at x / y / z, the eye
 * = look-at + (s0, s12, s14)) when the rope's own camera is off */
void dah_deck_cam(uint32_t *regs)
{
    if (!s_dcam.on) return;
    uint8_t *cam = (uint8_t *)(uintptr_t)regs[4];
    void *pl = FIELD(void *, cam, CAM_HUNTER);
    if (pl != s_dcam.pl) return;
    if (!dah_on_desert() || FIELD(uint8_t, pl, H_AREA) != 1) {
        s_dcam.on = 0;
        logf("deck: camera: off (area left)");
        return;
    }
    if (!s_dcam.started) {                                        /* 0xc04714: the camera as it is now */
        s_dcam.started = 1;
        for (int i = 0; i < 3; i++) s_dcam.eye0[i] = FIELD(float, cam, CAM_EYE + 4 * i);
        s_dcam.fov0 = FIELD(float, cam, CAM_FOV);
        if (log_ok()) logf("deck: camera: start eye (%d, %d, %d), fov %d", (int)s_dcam.eye0[0], (int)s_dcam.eye0[1],
                           (int)s_dcam.eye0[2], (int)s_dcam.fov0);
    }
    if (s_dcam.t >= CAM_LEN) {                                    /* 0xc02b38: the flag clears */
        s_dcam.on = 0;
        logf("deck: camera: %u frames over -> GU's camera", (uint32_t)CAM_LEN);
        return;
    }
    float k = s_dcam.t < CAM_BLEND ? s_dcam.t / CAM_BLEND : 1.0f, j = 1.0f - k, e[3];
    for (int i = 0; i < 3; i++) e[i] = s_dcam.eye0[i] * j + s_dcam.pt[i] * k;
    float *fp = (float *)(void *)(regs - 16);                     /* the trampoline's d0..d7 (em092_rope.c) */
    fp[0] = e[0] - fp[6];                                         /* x: eye = s6 + s0 */
    fp[12] = e[1] - fp[2];                                        /* y: eye = s2 + s12 */
    fp[14] = e[2] - fp[4];                                        /* z: eye = s4 + s14 */
    FIELD(float, cam, CAM_FOV) = s_dcam.fov0 * j + CAM_FOV_TO * k;
    s_dcam.t += pl_dt(pl);                                        /* 0xc02c48: + the frame step */
}
