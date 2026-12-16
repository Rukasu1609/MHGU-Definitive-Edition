/*
 * route4u.c: 4U's route walk inside an area, EMC op `06 a b` (PR 89 Nachtrag 10, 2026-12-16; the user's rule
 * "everything as in 4U, never leave out a 4U move"; tools/route4u.py has 4U's side and the section RT4U; side-session
 * notes nachtrag10-progress.md). C = read in code, S = strong, G = guess.
 *
 * 4U (MH4U v1.1, C unless marked):
 *   - op 06 a b (0x9411a8): W+0xb4d (passes) = 0, W+0xb58 = 0, W+0xb4c = a, W+0xb4e = b; the caller's script is saved
 *     (W+0xb50 group = W+0xb0c, W+0xb51 script = W+0xb0d, W+0xb54 = the bytes after the op); setTarget kind 8
 *     (0x916bcc(this, 8, a, 255, slot 0)) takes route a of the area from emd word 19 (W+0xb58, 0x9459c4) and its start
 *     step W+0x27c (0x92ef9c: the first step in list order whose byte +0xa is not 1 that the monster sees by the ray,
 *     else step 0); then 0x93d584(this, 2 (18 on stage 13), step byte +8, 0): the interpreter runs that group-2 script
 *     (the step script) instead, and 0x92d0d4 puts target slot 0 on the step. A head of 250 / 252..255 leaves W+0x1ee
 *     alone (jump table 0x9412bc: all but 251 -> 0x9412e4); no route -> 0x9412e8 (warp if W+0x201 != 255, then the
 *     caller goes on).
 *   - the end of each pass of a group-2 / 18 script (op 0xff, jump table 0x953fdc entries 2 / 18 -> 0x954058), while
 *     target kind W+0x278 == 8 and a route is set: passes + 1; 10 passes, or the ground-plane distance (y term 0.0)
 *     from the position W+0x198 to the target W+0x218 at most the step's radius (step +4; at step 0 of a head-250 route
 *     a class radius, 0x954174), = reached. Not reached: the same step's script again (0x954110..0x9542f8, the tag
 *     search from the step itself finds it). Reached, step > 0: passes 0, the next lower step whose tag (+0xb) is 0 or
 *     the reached step's (else the next lower one), 0x92d0d4, its script (0x954198..0x9542a4). Reached at step 0:
 *     0x930264, the route end: head 250 / 252 / 254 -> W+0x1ee = 0, setTarget(this, 6, 254, 0, slot 0), then 0x918454
 *     -> 0x918500 (groups 2 / 18): the saved caller again (group, script, bytes) = it goes on after the `06`; any other
 *     head is an area change (0x936894 + 0x918a30; area4u.c handles those moves, not this file).
 * GU (MHGU 1.4, C unless marked): op 0x06 is the no-op 0x8470c (op table 0x837ac); the interpreter 0x82f80 (r8 = the
 *   enemy, r4 = &enemy+0x72f8 the running script's bytes, r3 = the op's byte at the dispatch 0x83788) keeps the group in
 *   +0x72fc, the script in +0x72fd, the call depth in +0x734c, the table in +0x72f4 ([tbl + 4 g] -> [.. + 4 s], as
 *   0x825d0 reads it); a group-2 script's end (op 0xff, table 0x83bdc entry 2 -> 0x85c0c) runs GU's area-move driver
 *   0x8d418 (GU uses group 2 for its own area-move scripts; its saved caller fields +0x7340 / +0x7341 / +0x7344 =
 *   4U's W+0xb50 / b51 / b54, written by GU's move ops 0x8a6e8 / 0x8b3cc). The ops of the step scripts run as GU's
 *   (`5d` = +0x733f = 1, 4U's W+0xb4f = 1; `14 n` the call).
 * Hooks (section RT4U only: an entry, its map, area, route a AND the caller script that holds the `06`, tools/
 * route4u.py; every other `06`, monster and map runs GU's code unchanged):
 *   route4u_op @0x83788 (the dispatcher, every op; r3 = the op): `06 a b` of an RT4U place -> 4U's start (above), the
 *     step script as the running script, MID_EXIT 0x855b8 (GU's "next op" without advancing: the loop reads the new
 *     script), as GU's own op 0x14 sets a script (0x83f64..0x83f94). A walk whose script the interpreter left (another
 *     group, or group 1 not inside our step script's calls) is dropped there (logged): 4U keeps W+0xb58 but nothing
 *     reads it until the next `06`. An RT4U entry's `06` without its record is logged (no silent GU fallback).
 *   route4u_end @0x85c0c (op 0xff of a group-2 script, before GU's 0x8d418): our walk's step script -> 4U's pass check
 *     above; a new step script or the caller as the running script, MID_EXIT 0x855b8.
 * Target: 4U's kind 8 tracks the route step's point; here setTarget(5, 19) + the step's point as slot 0's position,
 *   GU's own fixed-point target (0x95c20 / 0x95c30, area4u.c's flight up) (S: the same point every frame).
 * The caller is also written to GU's twins of W+0xb50 / b51 / b54 (+0x7340 / +0x7341 / +0x7344, below), so GU's own
 *   group-2 restores take him back after the `06` as 4U's do. The walk counters W+0xb4c / b4d / b58 live in struct
 *   walk (GU's twins +0x733c / +0x733d / +0x7348 belong to GU's area-move driver 0x8d418, which never runs during the
 *   walk: route4u_end takes the group-2 end first). Not ported: W+0x1ee (stays 0 for these heads in 4U too, C) and
 *   W+0xb4e (b, 0 in every RT4U record).
 * Multiplayer: the interpreter runs only for the machine that controls the monster (GU's think gate on +0x7420, 4U's
 *   W+0x1d9), so the walk state lives there; the actions the step scripts start and the target travel in GU's own
 *   enemy messages, as every scripted walk (S). A control change in the middle of a walk: the new machine never saw
 *   the `06`, its step script ends in GU's own path (logged nowhere, G that GU's driver then picks a new script).
 * No address is fixed: MAIN() offsets only; Ryujinx, yuzu / Eden and the PC recomp alike.
 */
#include <stdint.h>
#include "util.h"
#include "game.h"
#include "port.h"
#include "frenzy.h"           /* HI_ENTRY */

enum { R0, R1, R2, R3, R4, R5, R12, LR, SP0 };
#define STACK(regs) ((uint8_t *)&(regs)[8])   /* the hooked function's sp */

#define EN_SCRIPT     0x72f8      /* the running script's bytes (the loop's read pointer, r4) */
#define EN_TABLE      0x72f4      /* the cmd table: groups -> scripts */
#define EN_GROUP      0x72fc      /* u8 */
#define EN_SNUM       0x72fd      /* u8 */
#define EN_POS        0x7304      /* u8, 0 at a new script (op 0x14, 0x83f94) */
#define EN_DEPTH      0x734c      /* u8 the call depth (op 0x14, 0x83ef4) */
#define EN_AREA_NOW   0x1054
#define EN_KIND_SCRIPT 0xba34     /* GU's synthesized `14 n ff` of an area kind (group 2 script 0) */
#define EN_CALLER_G   0x7340      /* u8 the saved caller's group [4U W+0xb50] */
#define EN_CALLER_S   0x7341      /* u8 its script [4U W+0xb51] */
#define EN_CALLER_P   0x7344      /* its bytes after the op [4U W+0xb54] */
#define SP_DRY        0x17c       /* the interpreter's r1 (0x82fa0; 0 from its one caller 0x82f54) */
#define SP_YIELD      0x1ff       /* the op's "stop this frame" byte, 0 = go on */
#define FN_SET_TARGET 0xc6e14u    /* (enemy, kind, sub, n, slot) [4U 0x916bcc] */
#define FN_TARGET_POS 0xc46c8u    /* (enemy, xyz, slot): the target's position [4U 0x92d0d4] */
#define OP_ROUTE      0x06
#define G_STEP        2           /* 4U: 18 on stage 13 (0x941268); no RT4U place is on stage 13 (tools/route4u.py) */
#define PASSES_4U     10
#define MARK          0xff
#define HEAD_SIZE     12          /* '<HBBBBBBB3x': em, where, area, route, head, steps, caller group, caller script */
#define STEP_SIZE     20          /* '<4fBBBB': x, y, z, radius, start flag, tag, step script, own point */
#define MAX_STEPS     16
#define WALKS         8
#define ROUTE4U_LOGS  40

typedef void (*fn5_t)(uint32_t, uint32_t, uint32_t, uint32_t, uint32_t);
typedef void (*target_pos_t)(uint32_t en, const float *xyz, uint32_t slot);

struct walk {
    uint32_t en;
    const uint8_t *rec;           /* the RT4U record */
    uint32_t ptr_saved;           /* the caller: its bytes after the `06`, group, script (4U W+0xb54 / b50 / b51) */
    uint8_t group_saved, script_saved, depth, idx, passes, script_now;
};

static struct walk s_walk[WALKS];
static uint32_t s_live, s_quest, s_run, s_logs;

/* a walk whose monster dies, is captured or leaves with the quest mid-walk is never dropped by an op of its own: the
 * slots start empty each quest run, else 8 such walks would leave none */
static void new_run(void)
{
    if (port_quest_id() != s_quest || port_quest_run() != s_run) {
        s_quest = port_quest_id();
        s_run = port_quest_run();
        s_logs = 0;
        for (int i = 0; i < WALKS; i++) s_walk[i].en = 0;
        s_live = 0;
    }
}

static int log_ok(void)
{
    return ++s_logs <= ROUTE4U_LOGS;
}

/* RT4U of (id, where): *rec = the record of (area, route, caller) or 0; 1 = the entry has the place's mark */
static int place(uint32_t id, uint32_t where, uint32_t area, uint32_t route, uint32_t grp, uint32_t scr,
                 const uint8_t **rec)
{
    int marked = 0;
    *rec = 0;
    for (int m = 0; m < PORT_DATA_N; m++)
        for (int nth = 0; ; nth++) {
            uint32_t size, cnt;
            const uint8_t *sec = port_section(m, "RT4U", nth, &size), *e, *end;
            if (!sec) break;
            cnt = size >= 4 ? PORT_U32(sec, 0) : 0;
            e = sec + 4;
            end = sec + size;
            for (uint32_t i = 0; i < cnt && e + HEAD_SIZE <= end; i++) {
                /* the record's size by its step count e[6] (e[5] is the head byte: 252 / 254 ran past the section's
                 * end, so no real record was ever found before Nachtrag 11) */
                const uint8_t *nx = e + HEAD_SIZE + e[6] * STEP_SIZE;
                if (nx > end) break;
                if (FIELD(uint16_t, e, 0) == id && e[2] == where) {
                    if (e[3] == MARK) marked = 1;
                    else if (e[3] == area && e[4] == route && e[7] == grp && e[8] == scr && e[6] &&
                             e[6] <= MAX_STEPS)
                        *rec = e;
                }
                e = nx;
            }
        }
    return marked;
}

static const uint8_t *step_at(const struct walk *w, uint32_t k)
{
    return w->rec + HEAD_SIZE + k * STEP_SIZE;
}

/* GU's area engine runs its kind scripts as group 2 script 0 too, a `14 n ff` it writes at +0xba34 (0x935a0..
 * 0x935c4, 0x9363c..; C): the running script is ours only while the read pointer is not inside that one */
static int gu_kind_script(uint32_t en)
{
    uint32_t p = FIELD(uint32_t, en, EN_SCRIPT);
    return p >= en + EN_KIND_SCRIPT && p < en + EN_KIND_SCRIPT + 8;
}

static struct walk *walk_of(uint32_t en)
{
    if (!s_live) return 0;
    for (int i = 0; i < WALKS; i++)
        if (s_walk[i].en == en) return &s_walk[i];
    return 0;
}

static void drop(struct walk *w, const char *why)
{
    if (log_ok())
        logf("route4u: em %x: 4U route %u walk ends: %s", FIELD(uint16_t, w->en, EN_ID), w->rec[4], why);
    w->en = 0;
    if (s_live) s_live--;
}

/* the step's point as target slot 0 (4U 0x92d0d4 after kind 8) */
static void aim(uint32_t en, const uint8_t *st)
{
    ((fn5_t)MAIN(FN_SET_TARGET))(en, 5, 19, 0, 0);
    ((target_pos_t)MAIN(FN_TARGET_POS))(en, (const float *)st, 0);
}

/* the running script := group g script s (as GU's op 0x14 sets one, 0x83f64..0x83f94); 0 = the table has none */
static int run_script(uint32_t en, uint32_t g, uint32_t s)
{
    const uint32_t *tbl = FIELD(const uint32_t *, en, EN_TABLE), *grp;
    if (!tbl || !(grp = (const uint32_t *)(uintptr_t)tbl[g]) || !grp[s]) return 0;
    FIELD(uint8_t, en, EN_GROUP) = (uint8_t)g;
    FIELD(uint8_t, en, EN_SNUM) = (uint8_t)s;
    FIELD(uint32_t, en, EN_SCRIPT) = grp[s];
    FIELD(uint8_t, en, EN_POS) = 0;
    return 1;
}

static int step_script(uint32_t en, struct walk *w)
{
    w->script_now = step_at(w, w->idx)[18];
    return run_script(en, G_STEP, w->script_now);
}

/* 4U 0x92ef9c: the first step in list order whose start flag is not 1 that the monster sees, else step 0 */
static uint32_t start_step(uint32_t en, const struct walk *w)
{
    for (uint32_t i = 0; i < w->rec[6]; i++) {
        const uint8_t *st = step_at(w, i);
        int s;
        if (st[16] == 1) continue;
        s = area4u_sees(en, st);
        if (s < 0) {
            if (log_ok())
                logf("route4u: em %x: no collision manager for 4U's start ray: step 0 (4U's none-seen answer)",
                     FIELD(uint16_t, en, EN_ID));
            return 0;
        }
        if (s) return i;
    }
    return 0;
}

HI_ENTRY(route4u_op)
{
    const uint8_t *op = (const uint8_t *)regs[R3], *rec;
    uint32_t en = hi[2], id, where, area, i;
    struct walk *w;
    new_run();
    w = walk_of(en);
    if (w) {                                            /* the interpreter left our step script: 4U goes on */
        uint32_t g = FIELD(uint8_t, en, EN_GROUP), d = FIELD(uint8_t, en, EN_DEPTH);
        if (gu_kind_script(en) ||
            (!(g == G_STEP && FIELD(uint8_t, en, EN_SNUM) == w->script_now && d == w->depth) &&
             !(g == 1 && d > w->depth)))
            drop(w, "the interpreter left the step script (another group or script started)");
    }
    if (!op || op[0] != OP_ROUTE || !en || regs[R4] != en + EN_SCRIPT || FIELD(uint32_t, STACK(regs), SP_DRY))
        return 0;
    id = FIELD(uint16_t, en, EN_ID);
    where = area4u_where(en);
    area = FIELD(uint8_t, en, EN_AREA_NOW);
    if (!place(id, where, area, op[1], FIELD(uint8_t, en, EN_GROUP), FIELD(uint8_t, en, EN_SNUM), &rec)) return 0;
    if (!rec) {
        if (log_ok())
            logf("route4u: em %x map %u area %u: `06 %u %u` in g%u s%u has no RT4U record: GU's no-op (not one of "
                 "the walks tools/route4u.py builds)", id, where, area, op[1], op[2], FIELD(uint8_t, en, EN_GROUP),
                 FIELD(uint8_t, en, EN_SNUM));
        return 0;
    }
    if ((w = walk_of(en))) drop(w, "a new `06`");
    for (i = 0; i < WALKS && s_walk[i].en; i++) {}
    if (i == WALKS) {
        if (log_ok()) logf("route4u: em %x: no free walk slot: GU's no-op", id);
        return 0;
    }
    w = &s_walk[i];
    w->rec = rec;
    w->group_saved = FIELD(uint8_t, en, EN_GROUP);
    w->script_saved = FIELD(uint8_t, en, EN_SNUM);
    w->ptr_saved = (uint32_t)(uintptr_t)(op + 3);
    w->depth = FIELD(uint8_t, en, EN_DEPTH);
    w->passes = 0;
    /* 4U op 06 writes the caller to W+0xb50 / b51 / b54; GU's twins (+0x67f0) are read back by GU's own group-2
     * restores (0x85e50 / 0x8617c in the interpreter's event switches, 0x8dde8 / 0x95da4 after its area driver), as
     * 4U's 0x918500 reads b50 / b51 / b54: an event during the walk returns to after the `06`, as in 4U (C) */
    FIELD(uint8_t, en, EN_CALLER_G) = w->group_saved;
    FIELD(uint8_t, en, EN_CALLER_S) = w->script_saved;
    FIELD(uint32_t, en, EN_CALLER_P) = w->ptr_saved;
    w->en = en;
    s_live++;
    w->idx = (uint8_t)start_step(en, w);
    aim(en, step_at(w, w->idx));
    if (!step_script(en, w)) {
        drop(w, "its step script is not in the table: the caller goes on (GU's no-op)");
        return 0;
    }
    if (log_ok())
        logf("route4u: em %x map %u area %u: 4U's route %u (%u steps, head %u) from g%u s%u: starts at step %u, "
             "step script g2 s%u", id, where, area, rec[4], rec[6], rec[5], w->group_saved, w->script_saved, w->idx,
             w->script_now);
    STACK(regs)[SP_YIELD] = 0;
    return 1;                                           /* MID_EXIT 0x855b8: the loop reads the step script */
}

HI_ENTRY(route4u_end)
{
    uint32_t en = hi[2], tag, was;
    struct walk *w;
    new_run();
    w = walk_of(en);
    const uint8_t *st, *rec;
    float dx, dz, r;
    int j;
    if (!w || regs[R4] != en + EN_SCRIPT || gu_kind_script(en) || FIELD(uint8_t, en, EN_GROUP) != G_STEP ||
        FIELD(uint8_t, en, EN_SNUM) != w->script_now || FIELD(uint8_t, en, EN_DEPTH) != w->depth)
        return 0;
    rec = FIELD(const uint8_t *, en, EN_RECORD);
    st = step_at(w, w->idx);
    w->passes++;
    r = FIELD(float, st, 12);
    dx = rec ? FIELD(float, rec, REC_POS_X) - FIELD(float, st, 0) : 0.0f;
    dz = rec ? FIELD(float, rec, REC_POS_X + 8) - FIELD(float, st, 8) : 0.0f;
    STACK(regs)[SP_YIELD] = 0;
    if (w->passes < PASSES_4U && dx * dx + dz * dz > r * r) {
        run_script(en, G_STEP, w->script_now);          /* not reached: the same step's script again */
        return 1;
    }
    was = w->idx;
    if (w->idx == 0) {                                  /* the route end (0x930264, in-area head): the caller */
        ((fn5_t)MAIN(FN_SET_TARGET))(en, 6, 254, 0, 0);
        FIELD(uint8_t, en, EN_GROUP) = w->group_saved;
        FIELD(uint8_t, en, EN_SNUM) = w->script_saved;
        FIELD(uint32_t, en, EN_SCRIPT) = w->ptr_saved;
        if (log_ok())
            logf("route4u: em %x: route %u step 0 reached (%s, %u passes): route end, back to g%u s%u after the `06`",
                 FIELD(uint16_t, en, EN_ID), w->rec[4], w->passes >= PASSES_4U ? "10 passes" : "radius", w->passes,
                 w->group_saved, w->script_saved);
        drop(w, "route end (4U 0x930264)");
        return 1;
    }
    tag = st[17];
    for (j = (int)w->idx - 1; j >= 0; j--) {
        uint32_t t = step_at(w, (uint32_t)j)[17];
        if (!t || t == tag) break;
    }
    if (j < 0) j = (int)w->idx - 1;
    w->idx = (uint8_t)j;
    w->passes = 0;
    aim(en, step_at(w, w->idx));
    if (!step_script(en, w)) {
        FIELD(uint8_t, en, EN_GROUP) = w->group_saved;
        FIELD(uint8_t, en, EN_SNUM) = w->script_saved;
        FIELD(uint32_t, en, EN_SCRIPT) = w->ptr_saved;
        drop(w, "the next step's script is not in the table: back to the caller");
        return 1;
    }
    if (log_ok())
        logf("route4u: em %x: route %u step %u reached, on to step %u (g2 s%u)", FIELD(uint16_t, en, EN_ID),
             w->rec[4], was, w->idx, w->script_now);
    return 1;
}
