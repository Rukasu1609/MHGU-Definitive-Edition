/* 4U's own exit and entry points of the area moves (2026-12-06, the area-move audit's group 4; the user's rule: every
 * area change as in 4U, read from 4U's data and code). C unless marked.
 *
 * 4U (tools/leave4u.py): before a move the class walks to one of its own points of the area (op `01 00 05 08 n`) or
 * along one of its routes (op `06 n 00`, emd word 19) and leaves there; a route that leads to the next area puts the
 * monster at its own entry point there (0x936894), and so does the route a burrowed monster takes under ground. GU's
 * interpreter runs op 0x06 as a no-op (op table 0x837ac: ops 3 and 6 -> 0x8470c, which only clears the result byte),
 * and GU's move code walks to the map's exit / leave point of the monster's point group instead (0xb3640) and enters
 * at the map's entry / landing / surface point (0xb3e4c). The packages' data files carry 4U's points per (em ID, map,
 * hop, state) in section AR4U (tools/leave4u.py, 40-B entries); while one matches:
 *   - area4u_pick (from stage_walk_c @0x8f40c, the move setup after vt slot 227, before 0xb3640 at 0x8f42c): the
 *     entry for the move is chosen once (normal = move reason 2 / 7, weakened = reason 1; hunger moves 3 / 4 only
 *     where 4U goes straight to the destination, area4u_direct, else GU's way), a class condition read through GU's
 *     own op-0x6f evaluator 0x81ff8(enemy, k) where 4U's targets depend on one (S: GU's classes answer it as 4U's do, GU's own AI tables test the same
 *     conditions), and the move type follows 4U's way: a walk before the leave turns GU's in-place types into their
 *     walking twins (0 -> 1, 6 -> 5, 4 -> 3: take-off / dig after the walk, 0x8d418's handlers), a dig where the
 *     monster stands GU's walk-then-dive into its dig in place (3 -> 4); GU's walk to a leave point before a take-off
 *     (1 / 5) stays even where 4U takes off where it stands: GU's ceiling step (0x8f3a4, mCeilingArea) gives 1 / 5
 *     for the areas a monster cannot take off in, and that step's input is gone here (G: 4U's own leave there);
 *     type 2 (GU's walkers) and the others stay;
 *   - area4u_exit @0xb3640 (entry; (enemy, out, from, to, [sp] variant)): GU's search runs, then out = 4U's point for
 *     variant 0 (the walk target, setup 0x8f42c and the per-type handlers) and 2 (the far point: type 2 walks to it
 *     after the edge, 0x8f824, and moves on when within +0xba2c of it; 4U moves on at the route's last step, so the
 *     far point is that same point);
 *   - area4u_entry @0xb3e4c (entry; (enemy, from, to, out, u16 *point)): GU's search runs (its point index stays),
 *     then out = 4U's entry point (the transfer 0x8f76c, the fly-in target 0x95b80 and the other handlers' calls).
 *   - a move over several areas (2026-12-06): GU's move setup writes the destination to +0x73f9 (0x8f14c, r11 =
 *     enemy+0x73f0) and its transfer keeps the move while +0x73f9 is not the area entered (0xb5e74: +0x73f3 /
 *     +0x73f5 / +0x73f6 stay; the next setup walks on toward it, S for "at the next think"), as 4U keeps W+0x202
 *     (0x918c60); there 4U runs only its run script (g0 s0 `61 IF`), so a move that passes an area picks the AR4U
 *     entries of state bits 2 / 3 (tools/leave4u.py run_traces transit);
 *   - area4u_keep @0xb5e74 (mid; MID_EXIT 0xb5e8c = GU's "arrived" path): a weakened / hunger move that 4U sets up
 *     by `03 02 Z` (0x93629c) ends at the first area of the way that is one of its stay areas (emd word 15,
 *     0x92b22c), where 4U decides anew; section AR4S (tools/leave4u.py stops) names them per (em ID, map, reason,
 *     start area, class condition). GU's own move goes on to the destination (`03 01` in 4U: no stop);
 *   - area4u_direct @0x8f15c (mid; MID_EXIT 0x8f170 = the setup's direct path): a move that 4U sets up by `03 06 Z`
 *     (0x93623c: W+0x201 = W+0x202 = Z, so the monster leaves for Z itself and no area lies on the way, 0x918c60)
 *     takes the destination as its next area, as GU does where its vt+0x470 (0xb8b04: move reasons 6 / 9) says so
 *     (0x8f168..0x8f174, else 0xb31a0's hop toward it); section AR4D (tools/leave4u.py directs) names these moves per
 *     (em ID, map, reason, start area, class condition), their 4U walk / entry points are AR4U entries of the hop to
 *     each destination (state bit 1 weakened, STATE_HUNGER for reasons 3 / 4). Not for a move passing the area: 4U
 *     runs no start selector there.
 *   - two more class conditions (2026-12-07, Khezu / Red Khezu in the Sunken Hollow's area 8, 4U em036 / em037: the
 *     walk target is own point 1 on floor 4, else own point 2 within 4000 of it, else own point 3, C): 4U's op 0x51
 *     (the floor id it stands on, W+0x5f5; GU enemy+0x1065) as AR_COND_FLOOR, and op 0x18 `18 00 p` (ground-plane
 *     distance to own point p, case v = at most 100 * v, 0x92b744 / 0x92bd14) as AR_COND_NEAR against the entry's
 *     own exit point (= point p, asserted); their entries come in that order, and find() takes the first that holds.
 * G: whether a 4U point far from GU's own exit makes a weakened move hit GU's 210-frame time-out (0x8d7f4) more
 * often (then it takes off where it stands, as GU's own does); 4U has no frame time-out found for its walk (only 10
 * passes per route step, 0x954090). */
#include <stdint.h>
#include "util.h"
#include "game.h"
#include "port.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR, SP0 };

#define AR_SIZE       40
#define AS_SIZE       16          /* AR4S: u16 em, u8 where, u8 reason, u16 starts, u16 stay, u8 cond, 3 pad, u32 mask;
                                     AR4D the same, stay 0 */
#define STATE_HUNGER  0x10        /* AR4U state bit of a hunger move (reasons 3 / 4): the direct moves' entries */
#define AR_EXIT       3           /* flags: 1 = an own point, 2 = a route's last step */
#define AR_ENTRY      4           /* flags: an entry point in the next area */
#define AR_NO_COND    0xff
#define EN_AREA_NOW   0x1054      /* u8 the area it is in */
#define EN_NEXT       0x73f8      /* u8 the move's next area */
#define EN_REASON     0x73f5      /* u8 why the move runs (stage_alias.c move_log) */
#define EN_DEST       0x73f6      /* u8 the move's destination */
#define EN_KEEP       0x73f9      /* u8 the setup's copy of the destination: the transfer keeps the move while it is
                                     not the area entered (0xb5e74) */
#define FN_EXIT       0xb3640u
#define FN_ENTRY      0xb3e4cu
#define FN_COND       0x81ff8u    /* GU op 0x6f's evaluator (0x84504): (enemy, k) -> the class condition's value */
#define FN_HP_LOW     0x817a4u    /* GU op 0x35's test (0x84a70 -> 0x87898): (enemy) -> 1 when its HP ratio is at or
                                     below the weakened threshold 0xbeecc() (4U op 0x35 0x9517ec, C) */
#define AR_COND_FLOOR 0xf3        /* cond byte: 4U op 0x51, the floor id it stands on (GU enemy+0x1065), mask bit v = id v */
#define AR_COND_NEAR  0xf4        /* cond byte: 4U op 0x18 kind 7, its ground-plane distance to the entry's own exit point
                                     at most 100 * mask (0x92b744 / 0x92bd14, tools/leave4u.py COND_NEAR) */
#define EN_FLOOR_ID   0x1065      /* u8 the floor id of its ground record (GU op 0x51, 0x833a4; stage_alias.c EN_FLOOR) */
#define AR_COND_HP    0xf5        /* cond byte: op 0x35 (tools/leave4u.py COND_HP), mask bit 1 = true, bit 0 = false */
#define PICKS         8
#define AREA4U_LOGS   40

typedef uint32_t (*fn5_t)(uint32_t, uint32_t, uint32_t, uint32_t, uint32_t);
typedef uint32_t (*cond_t)(uint32_t, uint32_t);
typedef uint32_t (*fn1_t)(uint32_t);

static struct pick {
    uint32_t en;
    uint16_t id;
    uint8_t from, to;
    const uint8_t *e;             /* its AR4U entry, 0 = none (GU's way) */
} s_pick[PICKS];
static struct move {
    uint32_t en;
    uint8_t origin, dest, reason, passing;   /* the area the move began in; passing: the next setup goes on with it */
} s_move[PICKS];
static uint32_t s_quest, s_run, s_logs, s_next, s_inside, s_move_next;

static void new_run(void)
{
    if (port_quest_id() != s_quest || port_quest_run() != s_run) {
        s_quest = port_quest_id();
        s_run = port_quest_run();
        s_logs = 0;
        for (int i = 0; i < PICKS; i++) s_pick[i].en = s_move[i].en = 0;
    }
}

static int log_ok(void)
{
    return ++s_logs <= AREA4U_LOGS;
}

static uint32_t where_now(uint32_t en)
{
    const struct port_stage *s = port_running_alias();
    return s ? s->folder : FIELD(uint8_t, en, EN_STAGE);
}

static int cond_ok(uint32_t en, const uint8_t *e, uint32_t k_at, uint32_t mask_at)
{
    uint32_t v;
    if (e[k_at] == AR_NO_COND) return 1;
    if (e[k_at] == AR_COND_NEAR) {               /* 4U: the case holds unless 100 * v < the distance */
        const uint8_t *rec = FIELD(const uint8_t *, en, EN_RECORD);
        float dx, dz, lim = 100.0f * (float)FIELD(uint32_t, e, mask_at);
        if (!rec) return 0;
        dx = FIELD(float, rec, REC_POS_X) - FIELD(float, e, 16);
        dz = FIELD(float, rec, REC_POS_X + 8) - FIELD(float, e, 24);
        return dx * dx + dz * dz <= lim * lim;
    }
    v = e[k_at] == AR_COND_FLOOR ? FIELD(uint8_t, en, EN_FLOOR_ID) : e[k_at] == AR_COND_HP ? (((fn1_t)MAIN(FN_HP_LOW))(en) != 0) : ((cond_t)MAIN(FN_COND))(en, e[k_at]);
    return FIELD(uint32_t, e, mask_at) >> (v < 31 ? v : 31) & 1;
}

static struct move *move_of(uint32_t en, int add)
{
    new_run();
    for (int i = 0; i < PICKS; i++)
        if (s_move[i].en == en) return &s_move[i];
    if (!add) return 0;
    struct move *m = &s_move[s_move_next++ % PICKS];
    m->en = en;
    m->passing = 0;
    return m;
}

/* the AR4U entry for this move of en (0 = none); passing: the move began in another area */
static const uint8_t *find(uint32_t en, uint32_t from, uint32_t to, int passing)
{
    uint32_t id = FIELD(uint16_t, en, EN_ID), where = where_now(en), r = FIELD(uint8_t, en, EN_REASON), st, size;
    st = r == 1 ? 2 : (r == 2 || r == 7) ? 1 : (r == 3 || r == 4) ? STATE_HUNGER : 0;
    if (!st) return 0;
    if (passing) st <<= 2;
    for (int m = 0; m < PORT_DATA_N; m++)
        for (int nth = 0; ; nth++) {
            const uint8_t *sec = port_section(m, "AR4U", nth, &size), *e;
            uint32_t n;
            if (!sec) break;
            n = size >= 4 ? PORT_U32(sec, 0) : 0;
            if (4 + n * AR_SIZE > size) continue;
            for (uint32_t i = 0; i < n; i++) {
                e = sec + 4 + i * AR_SIZE;
                if (FIELD(uint16_t, e, 0) != id || e[2] != where || e[3] != from || e[4] != to || !(e[5] & st))
                    continue;
                if (!cond_ok(en, e, 8, 12)) continue;
                return e;
            }
        }
    return 0;
}

static struct pick *cached(uint32_t en, uint32_t from, uint32_t to)
{
    new_run();
    for (int i = 0; i < PICKS; i++)
        if (s_pick[i].en == en && s_pick[i].id == FIELD(uint16_t, en, EN_ID) && s_pick[i].from == from &&
            s_pick[i].to == to)
            return &s_pick[i];
    return 0;
}

/* stage_walk_c's first step: the move's entry is chosen and its type follows 4U's way; returns the type */
uint32_t area4u_pick(uint32_t en, uint32_t t)
{
    uint32_t from = FIELD(uint8_t, en, EN_AREA_NOW), to = FIELD(uint8_t, en, EN_NEXT), nt = t;
    struct pick *p = cached(en, from, to);
    struct move *m = move_of(en, 1);
    int passing = m->passing && m->dest == FIELD(uint8_t, en, EN_DEST) && m->reason == FIELD(uint8_t, en, EN_REASON);
    const uint8_t *e;
    if (!passing) {
        m->origin = (uint8_t)from;
        m->dest = FIELD(uint8_t, en, EN_DEST);
        m->reason = FIELD(uint8_t, en, EN_REASON);
    }
    m->passing = 0;
    e = find(en, from, to, passing);
    if (!p) {
        p = &s_pick[s_next++ % PICKS];
        p->en = en;
        p->id = FIELD(uint16_t, en, EN_ID);
        p->from = (uint8_t)from;
        p->to = (uint8_t)to;
    }
    p->e = e;
    if (!e) return t;
    if (e[6] & AR_EXIT) nt = t == 0 ? 1 : t == 6 ? 5 : t == 4 ? 3 : t;
    else if (t == 3) nt = 4;
    if (log_ok())
        logf("area4u: em %x area %u -> %u (reason %u%s): 4U %s%s%s, type %u -> %u", p->id, from, to,
             FIELD(uint8_t, en, EN_REASON), passing ? ", passing" : "", (e[6] & AR_EXIT) == 1 ? "walks to its own point" :
             (e[6] & AR_EXIT) == 2 ? "walks its route" : "leaves where it stands",
             e[6] & AR_ENTRY ? ", enters at its own point" : "", e[8] != AR_NO_COND ? " (class condition)" : "", t,
             nt);
    return nt;
}

/* 1 = the move just picked (area4u_pick) walks to a 4U point of its own before it leaves (an own point or its route's
 * step 0: AR_EXIT); stage_walk_c asks it where the map has no exit for the monster's point group */
int area4u_walks(uint32_t en)
{
    struct pick *p = cached(en, FIELD(uint8_t, en, EN_AREA_NOW), FIELD(uint8_t, en, EN_NEXT));
    return p && p->e && (p->e[6] & AR_EXIT);
}

static void put3(uint32_t out, const uint8_t *src)
{
    FIELD(float, out, 0) = FIELD(float, src, 0);
    FIELD(float, out, 4) = FIELD(float, src, 4);
    FIELD(float, out, 8) = FIELD(float, src, 8);
}

int area4u_exit_c(uint32_t *regs)
{
    uint32_t en = regs[R0], out = regs[R1], var = regs[SP0];
    struct pick *p;
    if (s_inside || !en || !out || (var != 0 && var != 2)) return 0;
    p = cached(en, regs[R2], regs[R3]);
    if (!p || !p->e || !(p->e[6] & AR_EXIT)) return 0;
    s_inside = 1;
    regs[R0] = ((fn5_t)MAIN(FN_EXIT))(en, out, regs[R2], regs[R3], var);
    s_inside = 0;
    put3(out, p->e + 16);
    return 1;
}

int area4u_entry_c(uint32_t *regs)
{
    uint32_t en = regs[R0], out = regs[R3];
    struct pick *p;
    if (s_inside || !en || !out) return 0;
    p = cached(en, regs[R1], regs[R2]);
    if (!p || !p->e || !(p->e[6] & AR_ENTRY)) return 0;
    s_inside = 1;
    regs[R0] = ((fn5_t)MAIN(FN_ENTRY))(en, regs[R1], regs[R2], out, regs[SP0]);
    s_inside = 0;
    put3(out, p->e + 28);
    return 1;
}

/* the AR4S / AR4D record of this move of en (0 = none): its reason, start area `origin`, for AR4S the stay area
 * `area` it ends in (AR4D: area 16 = not tested), the class condition */
static const uint8_t *by_start(const char *tag, uint32_t en, uint32_t origin, uint32_t area)
{
    uint32_t id = FIELD(uint16_t, en, EN_ID), where = where_now(en), r = FIELD(uint8_t, en, EN_REASON), size;
    if (area > 16 || origin > 15) return 0;
    for (int k = 0; k < PORT_DATA_N; k++)
        for (int nth = 0; ; nth++) {
            const uint8_t *sec = port_section(k, tag, nth, &size), *e;
            uint32_t n;
            if (!sec) break;
            n = size >= 4 ? PORT_U32(sec, 0) : 0;
            if (4 + n * AS_SIZE > size) continue;
            for (uint32_t i = 0; i < n; i++) {
                e = sec + 4 + i * AS_SIZE;
                if (FIELD(uint16_t, e, 0) != id || e[2] != where || e[3] != r || !(FIELD(uint16_t, e, 4) >> origin & 1)
                    || (area < 16 && !(FIELD(uint16_t, e, 6) >> area & 1)))
                    continue;
                if (cond_ok(en, e, 8, 12)) return e;
            }
        }
    return 0;
}

static const uint8_t *stop_at(uint32_t en, const struct move *m, uint32_t area)
{
    return area > 15 ? 0 : by_start("AR4S", en, m->origin, area);
}

/* GU's move setup at 0x8f15c (r4 = the enemy, r5 = the destination +0x73f6, r0 = its vptr), before it asks vt+0x470
 * whether the destination is the next area: 1 = yes (the direct path 0x8f170, MID_EXIT), 0 = GU's own question */
int area4u_direct_c(uint32_t *regs)
{
    uint32_t en = regs[R4], dest = regs[R5], area, r;
    struct move *m;
    if (!en || dest > 15) return 0;
    area = FIELD(uint8_t, en, EN_AREA_NOW);
    r = FIELD(uint8_t, en, EN_REASON);
    if (area > 15 || area == dest) return 0;
    m = move_of(en, 0);
    if (m && m->passing && m->dest == dest && m->reason == r) return 0;     /* a move passing this area */
    if (!by_start("AR4D", en, area, 16)) return 0;
    if (log_ok())
        logf("area4u: em %x (reason %u) goes from area %u straight to area %u (4U op 03 kind 6)",
             FIELD(uint16_t, en, EN_ID), r, area, dest);
    return 1;
}

/* GU's transfer at 0xb5e74 (r4 = the enemy, r5 = its area byte, already the area entered): 1 = the move ends here
 * (GU's "arrived" path, MID_EXIT), 0 = GU's own test (the move goes on while +0x73f9 is not this area) */
int area4u_keep_c(uint32_t *regs)
{
    uint32_t en = regs[R4], area, keep;
    struct move *m;
    if (!en || !regs[R5]) return 0;
    area = *(const uint8_t *)(uintptr_t)regs[R5];
    keep = FIELD(uint8_t, en, EN_KEEP);
    if (keep == 255 || keep == area) return 0;                  /* GU ends the move here anyway */
    m = move_of(en, 0);
    if (m && m->reason == FIELD(uint8_t, en, EN_REASON) && m->dest == FIELD(uint8_t, en, EN_DEST) &&
        stop_at(en, m, area)) {
        m->passing = 0;
        if (log_ok())
            logf("area4u: em %x (reason %u, from %u to %u) stops in area %u, a stay area on the way (4U op 03 kind 2)",
                 FIELD(uint16_t, en, EN_ID), m->reason, m->origin, m->dest, area);
        return 1;
    }
    if (m) m->passing = 1;                                       /* the next setup goes on with this move */
    return 0;
}
