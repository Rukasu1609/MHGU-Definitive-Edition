/*
 * patrol4u.c: 4U's patrol, the idle walking rounds of emd word 7 (PR 89 Nachtrag 8, 2026-12-16; the user's "Baue
 * beides"; tools/patrol4u.py has 4U's side and the section PT4U; side-session notes nachtrag8-progress.md). C unless
 * marked.
 *
 * 4U (0x9399c8 op 0x36, 0x93d0d0 op 0x4d): the route of (stage, area, index) from word 7; each step targets an own point,
 * runs the far script until the 2D distance is under 800, then the arrive script once and goes on to the next step;
 * past the last the route is cleared and op 0x36 takes it again from step 0. No route: nothing.
 * GU (0x8a7fc op 0x96, 0x8b2b8 op 0x97): the route record of the monster's or the stage's area_patrol (0x69e6f0),
 * random points when there is none; arrival at 2D distance <= +0xba2c (300) and |dy| <= 300; the act kind repeats
 * while inside until something advances (vt+0x400 = 0x9798c in all 94 enemy vtables); a quest flag skips it.
 * A place of a PT4U section (u16 em ID, u8 where, area 0xff = the mark) runs 4U's instead:
 *   patrol4u_pick @0x8ab14 (op 0x96 past its walk-in / sleep states, before the lookups; r4 = the enemy, its op
 *     argument still unchanged at +0x73d0): 4U's route of (where, area, index) -> armed for the lookup; none on a
 *     marked place in an area where 4U's word 7 has a route -> 4U's "no route": +0x73d8 = 0 and op 0x96's epilogue
 *     0x8b290 (MID_EXIT), so op 0x97 does nothing (0x8c2fc) and the next think asks again, as 4U's 0x36 / `4e` loop
 *     does. Core 5.1.0 part 34 (PR 89 update, 2026-12-16): in an AREA where word 7 has no route at all, GU's patrol
 *     runs (its lookup, random points when it has none). 4U's own tables never ask 0x36 there (they run another script,
 *     e.g. Stygian Zinogre's g1 s61 random walk, C), but a think we keep in GU's language asks op 0x96 in every area:
 *     with 4U's "no route" there it ended with nothing and the monster stood until it saw a hunter (the user's reports:
 *     Tigerstripe Zamtrios, White Monoblos, Stygian Zinogre; the static audit found the same for every GU think on a
 *     PT4U place). GU's patrol there is a GU stand-in for the 4U script (S), as before Nachtrag 8.
 *   patrol4u_lookup @0x69e6f0 (entry; only for its two op-0x96 callers, lr = 0x8ab74 / 0x8ad6c, r4 = the enemy there):
 *     returns our route object: +4 map, +5 area, +6 index as GU's records, +0xc the step count, +0x18 the point
 *     pointers; a point = +0x10 4U's own point (x, y, z, 0), +0x20 its radius (4U's W+0x280), +0x24 move kind
 *     KIND_FAR, +0x25 act kind KIND_ARR, +0x26 flag 0 (no random offset). GU's own code then starts it as its own
 *     (0x8ad78: flags, start index 0, the first point targeted at once, as 4U's 0x36).
 *   patrol4u_dist @0x8c494 (op 0x97 before its distance compare; r5 = enemy+0x73d4): +0xba2c = 800.0 (4U's).
 *   patrol4u_arrived @0x8c4ec (the 2D test passed): GU's arrival path 0x8c898 (MID_EXIT) without the dy test and the
 *     quest flag (4U has neither).
 *   patrol4u_kind @0xb4e58 (entry: (enemy, kind, 1) -> the group-1 script): KIND_FAR = the step's far script,
 *     KIND_ARR = its arrive script, and then the next step through GU's own vt+0x400 (+0x73d2 = this step, idx + 1,
 *     wrap to 0, phase 0): the arrive script runs once per step as in 4U. As GU's own: +0xba44 bit 3 cleared.
 *     The same hook answers kind 1 on an area-move leg with 4U's step script (module/area4u.c area4u_kind1).
 * Our route objects only; every other monster, map and call runs GU's code unchanged.
 * Multiplayer: op 0x96 / 0x97 run in the AI interpreter, on the controlling machine only (+0x7420, 4U W+0x1d9; the
 * same path as the other 4U lookups, area4u.c); the walk and the scripts' actions travel as GU's own (the target and
 * the action in GU's messages), so the other machines see the same rounds. No address is fixed: MAIN() offsets only.
 */
#include <stdint.h>
#include "util.h"
#include "game.h"
#include "port.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR, SP0 };

#define EN_AREA_NOW   0x1054
#define EN_ARG        0x73d0      /* u8 op 0x96's route index */
#define EN_IDX        0x73d1      /* u8 the step */
#define EN_PREV       0x73d2      /* u8 the step before (0x8c568) */
#define EN_PHASE      0x73d4      /* u8 0 target, 1 walk, 2 arrived */
#define EN_ROUTE      0x73d8      /* the route object */
#define EN_ARRIVE     0xba2c      /* f32 the arrival distance */
#define EN_OWN_FILE   0x760c      /* its own area_patrol resource (0x8ab18; none -> random points at once) */
#define EN_FLAGS44    0xba44
#define EN_MAP_FN     0x9c        /* vt slot: the map number (0x8ab4c) */
#define VT_ADVANCE    0x400       /* vt slot: the next step (0x9798c) */
#define LR_OWN        0x8ab74u    /* return of op 0x96's own-file lookup */
#define LR_STAGE      0x8ad6cu    /* return of its other lookup (the stage's, or the large path's own) */
#define KIND_FAR      0x7d        /* our kinds: no AAT kind (0..25) and not 127 (GU's "none") */
#define KIND_ARR      0x7e
#define ARRIVE_4U     800.0f
#define MARK          0xff
#define HEAD_SIZE     8           /* '<HBBBB2x' */
#define STEP_SIZE     20          /* '<4fBBBx' */
#define MAX_STEPS     16
#define SLOTS         8
#define PATROL4U_LOGS 32

typedef void (*fn_en_t)(uint32_t);

struct route {
    uint32_t head[8];             /* +4 map / area / index bytes, +0xc count, +0x18 the point pointers */
    uint32_t ptr[MAX_STEPS];
    uint32_t pt[MAX_STEPS][10];   /* 0x28 B each, GU's point layout */
    const uint8_t *steps;
    uint32_t en;
    uint32_t armed;
};

static struct route s_route[SLOTS] __attribute__((aligned(16)));
static uint32_t s_next, s_quest, s_run, s_logs;

static int log_ok(void)
{
    if (port_quest_id() != s_quest || port_quest_run() != s_run) {
        s_quest = port_quest_id();
        s_run = port_quest_run();
        s_logs = 0;
    }
    return ++s_logs <= PATROL4U_LOGS;
}

/* the PT4U place of (id, where): *route = the record of (area, index) or 0; *in_area = 1 if 4U's word 7 has any route
 * in this area; 0 = no mark (GU's patrol) */
static int place(uint32_t id, uint32_t where, uint32_t area, uint32_t index, const uint8_t **route, int *in_area)
{
    int marked = 0;
    *route = 0;
    *in_area = 0;
    for (int m = 0; m < PORT_DATA_N; m++)
        for (int nth = 0; ; nth++) {
            uint32_t size, cnt;
            const uint8_t *sec = port_section(m, "PT4U", nth, &size), *e, *end;
            if (!sec) break;
            cnt = size >= 4 ? PORT_U32(sec, 0) : 0;
            e = sec + 4;
            end = sec + size;
            for (uint32_t i = 0; i < cnt && e + HEAD_SIZE <= end; i++) {
                const uint8_t *nx = e + HEAD_SIZE + e[5] * STEP_SIZE;
                if (nx > end) break;
                if (FIELD(uint16_t, e, 0) == id && e[2] == where) {
                    if (e[3] == MARK) marked = 1;
                    else if (e[3] == area) {
                        *in_area = 1;
                        if (e[4] == index && e[5] && e[5] <= MAX_STEPS) *route = e;
                    }
                }
                e = nx;
            }
            if (marked) return 1;
        }
    return marked;
}

static struct route *ours(uint32_t en)
{
    uint32_t r = FIELD(uint32_t, en, EN_ROUTE);
    for (int i = 0; i < SLOTS; i++)
        if (r == (uint32_t)(uintptr_t)&s_route[i] && s_route[i].en == en) return &s_route[i];
    return 0;
}

static struct route *slot_for(uint32_t en)
{
    for (int i = 0; i < SLOTS; i++)
        if (s_route[i].en == en) return &s_route[i];
    for (int k = 0; k < SLOTS; k++) {          /* a slot no enemy walks now */
        struct route *r = &s_route[(s_next + k) % SLOTS];
        if (!r->en || FIELD(uint32_t, r->en, EN_ROUTE) != (uint32_t)(uintptr_t)r) {
            s_next = (s_next + k + 1) % SLOTS;
            return r;
        }
    }
    return &s_route[s_next++ % SLOTS];
}

static void fill(struct route *r, uint32_t en, const uint8_t *e)
{
    uint32_t n = e[5];
    uint8_t *h = (uint8_t *)r->head;
    for (int i = 0; i < 8; i++) r->head[i] = 0;
    h[4] = (uint8_t)((uint32_t (*)(uint32_t))FIELD(uint32_t, FIELD(uint32_t, en, 0), EN_MAP_FN))(en);
    h[5] = e[3];
    h[6] = e[4];
    r->head[3] = n;
    r->head[6] = (uint32_t)(uintptr_t)r->ptr;
    r->steps = e + HEAD_SIZE;
    for (uint32_t i = 0; i < n; i++) {
        const uint8_t *s = r->steps + i * STEP_SIZE;
        uint32_t *p = r->pt[i];
        for (int k = 0; k < 10; k++) p[k] = 0;
        p[4] = FIELD(uint32_t, s, 0);
        p[5] = FIELD(uint32_t, s, 4);
        p[6] = FIELD(uint32_t, s, 8);
        p[8] = FIELD(uint32_t, s, 12);
        ((uint8_t *)p)[0x24] = KIND_FAR;
        ((uint8_t *)p)[0x25] = KIND_ARR;
        r->ptr[i] = (uint32_t)(uintptr_t)p;
    }
    r->en = en;
}

int patrol4u_pick_c(uint32_t *regs)
{
    uint32_t en = regs[R4], id, where, area, index;
    const uint8_t *e;
    struct route *r;
    int in_area;
    if (!en) return 0;
    /* a route armed by an earlier op 0x96 whose lookup GU skipped (0x8abec: straight to random points) must not reach
     * this op's lookup, nor a later monster at the same address */
    for (int i = 0; i < SLOTS; i++)
        if (s_route[i].en == en) s_route[i].armed = 0;
    id = FIELD(uint16_t, en, EN_ID);
    where = area4u_where(en);
    area = FIELD(uint8_t, en, EN_AREA_NOW);
    index = FIELD(uint8_t, en, EN_ARG);
    if (!place(id, where, area, index, &e, &in_area)) return 0;
    if (!in_area) {                            /* core part 34: no 4U route in this area -> GU's patrol (header) */
        if (log_ok())
            logf("patrol4u: em %x map %u area %u: 4U's word 7 has no route in this area: GU's patrol (its lookup / "
                 "random points), not a stop", id, where, area);
        return 0;
    }
    if (e) {
        r = slot_for(en);
        fill(r, en, e);
        r->armed = 1;
        if (log_ok())
            logf("patrol4u: em %x map %u area %u: 4U's route %u (%u steps)%s", id, where, area, index, e[5],
                 FIELD(uint32_t, en, EN_OWN_FILE) ? "" : " - NO own area_patrol file: GU goes to random points "
                 "before its lookup (0x8ab20), 4U's route not taken");
        return 0;
    }
    FIELD(uint32_t, en, EN_ROUTE) = 0;
    FIELD(uint8_t, en, EN_PHASE) = 0;
    if (log_ok())
        logf("patrol4u: em %x map %u area %u: 4U has no route %u here (word 7): no patrol, as 4U", id, where, area,
             index);
    return 1;
}

int patrol4u_lookup_c(uint32_t *regs)
{
    uint32_t lr = regs[LR], en = regs[R4];
    if (lr != MAIN(LR_OWN) && lr != MAIN(LR_STAGE)) return 0;
    for (int i = 0; i < SLOTS; i++)
        if (s_route[i].en == en && s_route[i].armed) {
            s_route[i].armed = 0;
            regs[R0] = (uint32_t)(uintptr_t)&s_route[i];
            return 1;
        }
    return 0;
}

int patrol4u_dist_c(uint32_t *regs)
{
    uint32_t en = regs[R5] - EN_PHASE;
    if (regs[R5] && ours(en)) FIELD(float, en, EN_ARRIVE) = ARRIVE_4U;
    return 0;
}

int patrol4u_arrived_c(uint32_t *regs)
{
    uint32_t en = regs[R5] - EN_PHASE;
    return regs[R5] && ours(en) ? 1 : 0;
}

int patrol4u_kind_c(uint32_t *regs)
{
    uint32_t en = regs[R0], kind = regs[R1] & 0xffu, idx;
    struct route *r;
    const uint8_t *s;
    if (en && kind == 1 && (idx = area4u_kind1(en)) != 0) {    /* 4U's step script on an area-move leg (area4u.c) */
        FIELD(uint32_t, en, EN_FLAGS44) &= ~8u;
        regs[R0] = idx;
        return 1;
    }
    if (!en || (kind != KIND_FAR && kind != KIND_ARR) || !(r = ours(en))) return 0;
    idx = FIELD(uint8_t, en, EN_IDX);
    if (idx >= r->head[3]) return 0;
    FIELD(uint32_t, en, EN_FLAGS44) &= ~8u;
    s = r->steps + idx * STEP_SIZE;
    regs[R0] = s[kind == KIND_FAR ? 16 : 17];
    if (kind == KIND_ARR) {
        FIELD(uint8_t, en, EN_PREV) = (uint8_t)idx;
        ((fn_en_t)FIELD(uint32_t, FIELD(uint32_t, en, 0), VT_ADVANCE))(en);
        if (log_ok())
            logf("patrol4u: em %x: step %u arrived (own point %u): arrive script %u, next step %u",
                 FIELD(uint16_t, en, EN_ID), idx, s[18], regs[R0], FIELD(uint8_t, en, EN_IDX));
    }
    return 1;
}
