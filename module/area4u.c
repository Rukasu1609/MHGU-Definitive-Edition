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
 *     runs no start selector there. The same hook first sets a weakened move's destination to the area 4U's start
 *     selector names (section AR4R, tools/leave4u.py dests; Nachtrag 5, 2026-12-16), where GU would take its sleep
 *     area (S: whether GU then sleeps on arrival there or starts the next weakened move: needs an in-game test).
 *   - two more class conditions (2026-12-07, Khezu / Red Khezu in the Sunken Hollow's area 8, 4U em036 / em037: the
 *     walk target is own point 1 on floor 4, else own point 2 within 4000 of it, else own point 3, C): 4U's op 0x51
 *     (the floor id it stands on, W+0x5f5; GU enemy+0x1065) as AR_COND_FLOOR, and op 0x18 `18 00 p` (ground-plane
 *     distance to own point p, case v = at most 100 * v, 0x92b744 / 0x92bd14) as AR_COND_NEAR against the entry's
 *     own exit point (= point p, asserted); their entries come in that order, and find() takes the first that holds.
 *   - 4U's way (2026-12-08, the night Dunes' proof, side-session notes dunes-night-way-*.md): a 4U route step runs
 *     its group-2 script (step byte +8, op 06 0x9411a8 -> 0x93d584(this, 2, n)) on the way TO that step, and the dig
 *     lives there for the diggers (tools/leave4u.py DIG_STEP_SCRIPTS: Diablos class, Cephadrome, Seltas Queen,
 *     Daimyo); entry byte 9 says where: WAY_DIG_START = at its start (GU type 2 / 3 / 4 -> 4: dig in place, then
 *     travel burrowed to the walk target = 4U's step 0; type 9 keeps its burrowed travel to the far point = step 0
 *     and digs at its walk target = where it stands), WAY_DIG_AT = at the step after which the dig script runs (the
 *     entry's exit point; type 2 / 3 / 4 -> 3: walk there, then GU's dig kind, whose first action is the same walk
 *     2/0 4U's script starts with for the Queen). GU's type 4 travels burrowed along the route follower's path to the
 *     walk target (0x8fd38: 0xb50f0 = the path point, path from 0x97624) (S).
 *   - area4u_follow @0x97130 (2026-12-08): a move whose entry walks a 4U route (exit kind 2) walks its steps in 4U's
 *     order from 4U's start step (section AR4W, comment at step_walks below), not straight to its exit.
 * G: whether a 4U point far from GU's own exit makes a weakened move hit GU's 210-frame time-out (0x8d7f4) more
 * often (then it takes off where it stands, as GU's own does); 4U has no frame time-out found for its walk (only 10
 * passes per route step, 0x954090). */
#include <stdint.h>
#include "util.h"
#include "game.h"
#include "port.h"
#include "frenzy.h"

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
#define AR_WAY        9           /* entry byte 9: 4U's way of leaving (tools/leave4u.py dig_way, 2026-12-08) */
#define WAY_DIG_START 1           /* digs where it stands (its route's start step digs), travels burrowed to step 0 */
#define WAY_DIG_AT    2           /* walks to the exit = the step its route's dig script starts at, digs there */
#define WAY_IN_PLACE  5           /* leaves where it stands, no walk (round 2: 4U has no walk target for the hop) */
#define WAY_WARP      6           /* 4U changes the area at once with no action (op 06 without a route, 0x941300):
                                   * GU has no such move, left to GU's way */
#define FLAG_WALKOVER 8           /* flags: the entry is a fly-in point, 4U crosses by its walk-over */
#define WAY_JUMP_AT   4           /* leaps from the exit = the step its route's jump script starts at (Zinogre class 3/7) */
#define WAY_FLY_IN    3           /* flies over the half-way plane between the area origins (4U walk-over 0x927748) toward
                                   * its fly-in own point (the entry point; flyers-arrival-recipe.md): area4u_fly_in */
#define WAY_FLY_UP    7           /* walks to the exit (or none), then 4U's own flight up and out by the class's scripts
                                   * (section AR4K; "4U's flight up" below) */
#define WAY_WALK      8           /* 4U walks its route out, no dig (the Everwood, stage 13: White Monoblos' route 1,
                                   * tools/leave4u.py records13): GU's dig types 3 / 4 / 9 turn into its walk type 2.
                                   * GU's walk-out 0x8f460 asks the area_act_tbl record for kinds 1 (move) and 10 only
                                   * (0xb4e58 calls at 0x8f68c / 0x8f8a0 / 0x8f9b4 / 0x8faac, C); the Diablos record
                                   * (index 114) has kind 1 = g1 s122 (2/2, then 2/25 low HP / 2/24 / 2/26 on the
                                   * surface) and no kind 10, as GU's Kirin (type 2, index 10) has none (C) */
#define AR_COND_HP    0xf5        /* cond byte: op 0x35 (tools/leave4u.py COND_HP), mask bit 1 = true, bit 0 = false */
#define AR_YAW        10          /* entry u16 at 10: 4U's facing on arrival, 65536 per turn as GU's rec+0x54 (the
                                   * route's u16 +10, tools/leave4u.py), YAW_NONE = none */
#define YAW_NONE      0xffffu
#define EN_LEFT       0x73f7      /* u8 the area it just left (GU's transfer writes it, 0xb5e04) */
#define EN_ANGLE_TO   0xba20      /* f32 radians: the exit record's angle the type-3 dig aims along (0x8fbf4) */
#define REC_YAW       0x54        /* u32 its facing, 65536 per turn (0x8f608) */
#define PICKS         8
#define AREA4U_LOGS   40
/* AR4V (Nachtrag 6, 2026-12-16; tools/leave4u.py pre_variants; C unless marked): own points before the route that 4U's
 * start selector picks by a condition. u32 n, n x {u16 em, u8 where, from, to, state, cond, way, u32 mask, f32 exit
 * xyz, u8 alternatives, 3 pad} (28 B; the key of its AR4W record) + per alternative {u8 literals, u8 points, u8 step
 * index[6] in walk order} (8 B) + literals x {u8 kind, u8 a, u8 b, pad, u32 mask, f32 xyz} (20 B). The first
 * alternative whose literals all hold gives the points (the tool asserts that alternatives with other points exclude
 * each other). Each literal is answered as 4U's op answers it when the move starts (step_walk_set, in the move setup on
 * the machine that controls the monster):
 *   AV_CLASS  op 0x6f a: GU 0x81ff8 (as AR4U's cond), mask bit = the value;
 *   AV_HP     op 0x35: GU 0x817a4, bit 1 = low, bit 0 = not;
 *   AV_FLOOR  op 0x51: enemy+0x1065, mask bit = the floor id;
 *   AV_NEAR   op `16 00 0` (4U 0x92b50c mode 5 = GU 0x8e144 mode 5): the 3D distance from rec+0x40 to the point the
 *             slot holds (xyz) at most 100 * a (0x92bbf8 / 0x92bd14) -> bit 1, else bit 0;
 *   AV_FACE   op `1d 00 0 a` (4U 0x950958 = GU 0x86ccc): |u16(atan2f(dx, dz) * 65536 / 2pi + 0.5 - rec+0x54)| folded
 *             to 0..32768 at most a << 8 -> bit 1 (the IF body runs), else bit 0. GU adds the parent's angle while
 *             rec+0x5c2f is 1..5 (0xc21c8; 4U 0x915038 the same): no area move starts so (S), such a start is logged
 *             and walks the route without the points.
 * Multiplayer (C): 4U decides these in its start selector inside the AI interpreter (0x94f488, behind 0x935900: W+0x1d9
 * == 1, the controlling machine), and GU's interpreter 0x82f80 runs only behind 0x82538 (enemy+0x7420 set: the
 * controlling machine), which is where the move setup and so step_walk_set run. The others never decide: they see the
 * walk through GU's own messages (the walk target +0xb9e0.. and the actions travel in 0xcb330 / 0xcc154). A new
 * controller after a takeover has no step walk and goes on with GU's walk to +0xb9e0, as for every AR4W walk. */
#define AV_HEAD       28
#define AV_ALT        8
#define AV_LIT        20
#define AV_PRE_MAX    6
#define PRE_LIST      16          /* own points before the route a step walk holds (AR4W byte 10 at most this) */
#define AV_CLASS      1
#define AV_HP         2
#define AV_FLOOR      3
#define AV_NEAR       4
#define AV_FACE       5
#define REC_ATTACHED  0x5c2f      /* u8 1..5: its yaw counts from a parent (GU 0xc21c8) */
#define ANGLE_SCALE   10430.378f  /* GU's literal 0x86e44: 65536 / 2pi */

typedef uint32_t (*fn5_t)(uint32_t, uint32_t, uint32_t, uint32_t, uint32_t);
typedef uint32_t (*cond_t)(uint32_t, uint32_t);
typedef uint32_t (*fn1_t)(uint32_t);

static struct pick {
    uint32_t en;
    uint16_t id;
    uint8_t from, to;
    const uint8_t *e;             /* its AR4U entry, 0 = none (GU's way) */
    const uint8_t *k;             /* a WAY_FLY_UP entry's AR4K record, 0 = none (then it is no flight up) */
    uint8_t type;                 /* the move type area4u_pick gave */
} s_pick[PICKS];
static struct move {
    uint32_t en;
    uint8_t origin, dest, reason, passing;   /* the area the move began in; passing: the next setup goes on with it */
} s_move[PICKS];
static uint32_t s_quest, s_run, s_logs, s_next, s_inside, s_move_next;
static struct fly_up {            /* a move in 4U's flight up (WAY_FLY_UP, below) */
    uint32_t en;
    uint16_t id;
    uint8_t from, to;
    uint8_t k9, stage;            /* its kind-9 script, the stage number the kind-7 script's case has in GU's table */
    uint8_t up;                   /* 1 = the kind-7 script runs (the move's phase 64), 0 = past it */
    uint8_t ends, set;            /* actions ended by the net, anchor read */
    float at[3], stall;           /* the net's anchor position, frames since it moved FLY_GAIN from it */
} s_up[PICKS];
static uint32_t s_up_n, s_up_next;
static struct step_walk {         /* a move that walks 4U's route steps (AR4W, area4u_follow) */
    uint32_t en;
    uint16_t id;
    uint8_t from, to;
    const uint8_t *w;             /* its AR4W record */
    uint8_t n, e, k, started;     /* route steps, the exit step, the step it walks to, start step picked */
    uint8_t pre, pre_done;        /* own points 4U walks before the route (AR4W byte 10, the last steps), walked */
    uint8_t pre_list[PRE_LIST], pre_i;   /* their step indices in walk order (AR4V: the alternative picked), the one
                                            * walked to now */
    uint8_t out;                  /* its exit step taken as reached (area4u_follow answers GU "arrived") */
    uint8_t held;                 /* log only: the exit was reached but GU's follower could not be told (said once) */
    float best, stall;            /* the least squared distance to step k so far (-1 = none), frames since */
    uint8_t straight, no_straight; /* STRAIGHT_LEGS: this leg walks straight / fell back to GU's path (see there) */
    float logt;                   /* STRAIGHT_LEGS: frames since the last position log line */
    uint8_t passes4u, passes;     /* PASSES_4U: the record counts 4U's passes (AR4W walk flag), passes of step k so far */
    float pass_need, pass_t;      /* PASSES_4U: frames the running pass lasts, frames of it so far (-1 = none running) */
    float vmax, last[2];          /* PASSES_4U: the fastest smoothed ground speed of this walk (units / frame), last
                                   * position */
    float vavg;                   /* PASSES_4U: the smoothed ground speed now (units / frame, PASS_EMA, PASS_VCAP) */
    uint8_t moved;                /* PASSES_4U: last[] holds a position */
    uint8_t k1_said;              /* log only: step + 1 of the last area4u_kind1 line */
} s_sw[PICKS];

static void new_run(void)
{
    if (port_quest_id() != s_quest || port_quest_run() != s_run) {
        s_quest = port_quest_id();
        s_run = port_quest_run();
        s_logs = 0;
        for (int i = 0; i < PICKS; i++) s_pick[i].en = s_move[i].en = s_sw[i].en = s_up[i].en = 0;
        s_up_n = 0;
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

/* a record's where byte w for en at `where`: bit 7 (tools/leave4u.py WHERE_FRENZY) = the frenzy package's moves of a
 * GU monster (the frenzied Tigrex on the Steppe, 2026-12-18), for one with a frenzy state only: GU's own quests of the
 * species on that map keep GU's moves */
#define WHERE_FRENZY  0x80u
static int where_ok(uint32_t en, uint32_t w, uint32_t where)
{
    return (w & ~WHERE_FRENZY) == where && (!(w & WHERE_FRENZY) || frenzy_rowed((void *)en));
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
                if (FIELD(uint16_t, e, 0) != id || !where_ok(en, e[2], where) || e[3] != from || e[4] != to ||
                    !(e[5] & st))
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

/* 4U's route steps (2026-12-08; side-session notes route-steps-build.md; C unless marked). 4U walks a route step by
 * step: it starts at the first step in list order (exit first) it can see (0x92ef9c), walks to it, and from each
 * reached step to the next lower one of its branch, step 0 last (tools/leave4u.py, TAG_WALK). GU's walk (the route
 * follower 0x97130, every walking move type: 1 / 5 before the take-off, 2, 3 before the dive, 9 before the dig, phase
 * +0xba50 0) walks to the move's exit point +0xb9e0: its path (0xb4b10, from the setup 0x8f0f4) is a search over the
 * area's way_point graph (0x9ff964 on enemy+0xb800, path points 0xb50f0, the next one taken by 0x97624) when the area
 * has one (0xb4a80: bit 30 of +0xba44), else the straight line; the alias maps ship GU's empty way_point form
 * (Heaven's Mount: all areas, maps/4u/heavens_mount/tools/build_heavens_mount.py), so there it walks straight. It ends
 * when the ground-plane distance to +0xb9e0 is at most +0xba2c (and the height within a limit): 0x97458..0x97544.
 * area4u_follow @0x97130 (entry): while such a move walks to a step before its exit, the follower walks to that step
 * instead (+0xb9e0 holds the step during the call; the path planned anew to it by 0xb4b10, as the setup does for the
 * exit), and the step counts as reached as 4U counts it (ground-plane distance at most the step's radius, 0x954098..
 * 0x95410c, y term 0.0) or when GU's own follower says it arrived there (S: GU's radius instead of 4U's); then the next
 * step as 4U takes it (branch tags, 0x954198..0x95424c). From the exit step on GU's walk runs; the exit step counts
 * as reached as 4U counts it (below).
 * Start step: 4U's visibility test is GU's twin ray (4U 0x2b9904 = GU 0x182f70, S: the Gogmazios port's mapping, the
 * same argument layout and null-checked out pointers, C for GU's side), called as 0x92ef9c calls it: from its position
 * to the step's own point, both 300 higher (0 in postures 1 / 2 / 5 / 6, GU rec+0x1ba = 4U W+0x1c8), area, kind 3 for
 * a step with byte +0xa 2, else 2, mask = the class's (4U 0x91dfc0 = GU vt+0xac, its last word 4U 0x911d34 = GU vt+0xa8,
 * S: their places in the twin wrappers 0x2b9cd4 / 0x1835b8) | 0x80000 | 0x8400. A start below the exit step (a WAY_DIG_AT
 * / WAY_JUMP_AT route whose dig / jump step it already sees) walks to the exit step itself (as before, S).
 * Give-up: 4U counts the passes of a step's script (W+0xb4d, 0x954078..0x954094) and takes the step as reached after
 * 10 (C); GU has no such passes, so a step it gets no STEP_GAIN closer to in STEP_STALL frames counts as reached (G:
 * the frame count is ours, not 4U's); a record with the walk flag AW_PASSES_4U counts 4U's passes instead (PASSES_4U).
 * The exit step too (Nachtrag 9, 2026-12-08, after Stygian Zinogre circled on Heaven's Mount 5 -> 1 for 40 s and 55 s
 * after "route step 1 reached, on to step 0", until hit; the same move from step 0 arrived in 7 s): 4U runs the same
 * test at step 0, within the radius or after the 10 passes, and there 0x954198 -> 0x954228 ends the route at once
 * (0x930264: the area change, C). GU's follower arrives only within +0xba2c AND with the height within 300
 * (0x974f0..0x97520, literal 0x97620 = 300.0, C) and has no time-out for type 2 (0x9549c: types 0 / 1 / 5 / 6 / 8
 * only, C), so a walk that never meets both went on for ever (why it missed them there: S, the log has no positions;
 * a straight walk, Heaven's Mount has no way points, from step 1, 759 higher than step 0). Now the exit step is
 * watched as the others: within its 4U radius on the ground plane, or STEP_STALL frames without STEP_GAIN progress,
 * and the follower answers GU "arrived" as its own arrival does (bit 5 of +0xba44 cleared, 0x97538; not while GU's
 * hold bit 8 is set, 0x97530), so GU goes on as at its own arrival (the area change at 4U's exit, spots4u_exit). Every
 * route walk is watched so, also one with no step before its exit. */
#define FOLLOW_HOLD   0x100u      /* bit 8 of +0xba44: GU's follower does not arrive while set (0x97530) */
#define EN_FOLLOW_ON  0xba51      /* u8 the follower's state: 1 = walking its path (0x97158; its arrival test is there) */
#define AW_HEAD       16          /* AR4W: u16 em, u8 where, from, to, state, cond, count, exit step, way, pre, walk flags,
                                   * u32 mask */
#define AW_FLAGS      11          /* AR4W head byte: walk flags (tools/leave4u.py WALK_PASSES_4U) */
#define AW_PASSES_4U  0x01u
#define AW_STEP       20          /*       + count x {f32 x, y, z, f32 radius, u8 start flag, u8 tag, u8 kind-1
                                   *         script (AW_KIND1), pad} */
#define AW_KIND1      18
#define FN_FOLLOW     0x97130u    /* GU's route follower (enemy) -> 1 arrived at +0xb9e0 */
#define FN_PLAN       0xb4b10u    /* (enemy, 1): the path to +0xb9e0 (the setup's call 0x8f0f4) */
#define FN_RAY        0x182f70u   /* (col, from, to, area, pos out, normal out, info out, kind, mask, x) -> 1 = a hit */
#define COL_MGR       0x21270e0u  /* the collision manager pointer (GU 0x1835b8's caller's, em089_act.c COL_MGR_GU) */
#define EN_MOVE_RUN   0x73f0      /* u8 1 = an area move runs */
#define EN_MOVE_TYPE  0xba4e      /* u16 the move type */
#define EN_MOVE_PHASE 0xba50      /* u8 0 = the walk to the exit */
#define EN_MOVE_EXIT  0xb9e0      /* f32 x, y, z: the exit point the follower walks to */
#define EN_MOVE_FLAGS 0xba44      /* u32: bit 5 set by the follower's start, cleared at its arrival (0x97174 / 0x97538) */
#define FOLLOW_WALKS  0x20u
#define STEP_LIFT     300.0f      /* 4U 0x92ef8c: the ray's height over both ends (0 in postures 1 / 2 / 5 / 6) */
#define STEP_STALL    300.0f      /* frames without STEP_GAIN progress to a step: taken as reached (G, 4U: 10 passes) */
#define STEP_GAIN     150.0f
/* 4U's passes (PASSES_4U, 2026-12-15, Oroshi Kirin 0.7.2 on the Everwood; side-session study-kirin-bush.md; C unless
 * marked). On a record with the AR4W walk flag AW_PASSES_4U (tools/leave4u.py records13 sets it for Oroshi Kirin only)
 * the give-up above is 4U's own: a step counts as reached after PASSES_4U passes of its step script, whatever the
 * progress (0x954058: W+0xb4d + 1, `cmp r0, #10`; cleared at the next step, 0x9541ac). A pass of the stage-13 step
 * scripts (group 18: 2/41 / 2/42, optional 2/43 first) ends at the run's passed-target test 0x92dd04: the distance to
 * its target at the pass start, less the frame steps W+0x3a0 (position - last position, 0x90eb4c) along its heading;
 * GU's follower has no passes, so a pass here lasts the frames the run needs for that distance at his speed: the
 * distance at the pass start over the fastest ground speed this walk has shown (S: W+0x3a0 is taken before the map-hit
 * push, so a body held by a wall ends its pass at the same time as a free one; G for that order, not read). Before he has
 * moved at all a pass lasts PASS_NO_SPEED frames (G). No progress reset: the radius test still ends a step at once.
 * Nachtrag 5 (2026-12-16, C from the 0.7.2 log): the speed was the fastest single frame, and one position jump (a snap
 * or a sync correction: "speed x10 76369" = 7637 units per frame where his runs make ~1000 per second) made every pass
 * about one frame long, so the 10 passes ended in ~10 frames. Now each frame's speed is capped at PASS_VCAP and
 * smoothed (PASS_EMA per frame, ~8 frames), and a pass is sized from the fastest smoothed speed (G: both constants are
 * ours; 4U's own pass end 0x92dd04 uses the run's motion step W+0x3a0, whose per-motion length is not read). */
#define PASSES_4U     10
#define PASS_NO_SPEED 30.0f
#define PASS_VCAP     60.0f       /* units / frame: above any gallop of the ported monsters (~1000 / s, G) */
#define PASS_EMA      0.125f      /* weight of one frame in the smoothed speed */
/* Straight legs (2026-12-14, Stygian Zinogre's janky exit 9 -> 3, issue #86 A2; prep-stygian-86-rest.md): GU plans each
 * leg through its way-point graph when the area has one (0xb4a80 sets bit 30 of +0xba44; FN_PLAN 0xb4b10: bit clear ->
 * the target +0xb9e0 straight, set -> graph search 0x9ff964, C) and its follower reads the bit EVERY frame (0xb50f0 /
 * 0x97624: ldrb +0xba47, tst #64, C). 4U walks straight from route step to route step (a step IS 4U's path point, its
 * start test the twin ray 0x92ef9c, S). So a leg whose step the monster sees by 4U's own ray (step_sees) is planned and
 * followed with bit 30 cleared (restored after each call; every other bit as GU left it); a straight leg that makes no
 * progress for STEP_STALL frames falls back to GU's graph once before the step is given up. Gated to Stygian Zinogre's
 * em id for now (straight_ok): the other ports' moves stay as they were until tested. Log: one line per leg and the
 * position every STRAIGHT_LOG frames on a Stygian leg (the test check: a zig-zag over GU points is gone or not).
 * Runs where GU's follower runs (the controlling machine); positions go out through GU's own enemy sync: no new
 * message (S). No address range: FN_* via MAIN as above. */
#define MOVE_GRAPH    0x40000000u /* bit 30 of +0xba44: GU's way-point graph for this area (0xb4a80) */
/* PLAN_MISS (Nachtrag 12, 2026-12-16, Oroshi Kirin on the Everwood 3 -> 2 and 2 -> 3; C from the user's log and GU's
 * code): after "route step 1 reached, on to step 0 (its exit)" the run target rec+464 stayed at step 1 for 50 s and he
 * circled there until the 10 passes gave up 1646 from the bush. GU's plan FN_PLAN 0xb4b10 with the graph bit set
 * writes the target (rec+0x1d0) and the path (+0xba48 index, +0xba4c count) ONLY when its graph search 0x9ff964 finds
 * a path (0xb4bb0: != 1 -> 0xb4c98, nothing written, C); with no path to the bush the target stayed the last leg's,
 * and the follower (0x97380: count <= index) never fetched another point. Now a graph plan that wrote no count (the
 * count is set to PATH_N_NONE before the call; a found path writes n + 1 or 1, 0xb4c44 / 0xb4c6c) takes GU's own
 * straight branch (0xb4b48..0xb4b78: rec+0x1d0 = +0xb9e0, w 0) with the path ended (index = count), so he runs to the
 * step he walks to (S: GU's own monsters' exits are on the graph, so GU never needed this; G: none). Runs where the
 * plan runs (the controlling machine); the target goes out through GU's own enemy sync, no new message (S). */
#define EN_PATH_I     0xba48      /* u16 the path point the follower walks to (0xb4bec) */
#define EN_PATH_N     0xba4c      /* u16 the path's point count (0xb4c44 / 0xb4c6c) */
/* PATH_POINT (Nachtrag 15, 2026-12-16, C from GU's code + the user's log 19-27-54): the follower 0x97130 in state 1
 * (+0xba51 == 1) with the path ended (count <= index, 0x97390) fetches no point and, while the exit +0xb9e0 is not
 * within +0xba2c, sets the run target from its stored path point: 0xc46c8(en, +0xb9f0, slot 0) -> 0xc4ba8 copies
 * +0xb9f0 into rec+0x1d0 EVERY call (0x97548..0x97574). GU fills +0xb9f0 only at the follower's start (state 0,
 * 0x971d0..0x971f4, from 0xb50f0) or on a fetch (0x9742c..0x97454). Our legs keep the follower in state 1, so after
 * PLAN_MISS wrote rec+0x1d0 = the bush, the follower put step 1 (the old +0xb9f0) back within the same frame: the
 * probe showed tgt = step 1 for the whole exit leg and he swung around step 1 (z -2470..-3166 round -2987), 1000 short
 * of the bush, until the 10 passes gave up. So PLAN_MISS also stores the point as GU's own fetch does (+0xb9f0 x y z,
 * +0xb9fc = 0). Every monster and map with a PLAN_MISS leg; runs where the follower runs (the controlling machine),
 * the target goes out through GU's own enemy sync: no new message (S). */
#define EN_PATH_PT    0xb9f0      /* f32 x, y, z, w: the follower's current path point (0x9742c, 0x97564) */
#define PATH_N_NONE   0xffffu
#define MOVE_TYPE_NOPLAN 129      /* 0xb4b30: the plan does nothing for this type */
#define STRAIGHT_LOG  60.0f

typedef uint32_t (*ray_t)(void *col, const float *from, const float *to, uint32_t area, float *pos, float *nrm,
                          uint8_t *info, uint32_t kind, uint32_t mask, uint32_t x);
typedef void (*plan_t)(uint32_t en, uint32_t r1);
static void put3(uint32_t out, const uint8_t *src);
static const uint8_t *kind_rec(const uint8_t *e);
static void fly_up_drop(uint32_t en);
static uint32_t s_follow, s_sw_next;

static int step_walks(uint32_t t)  /* the GU move types that walk to their exit first (0x8d418's handlers) */
{
    return t == 1 || t == 2 || t == 3 || t == 5 || t == 9;
}

static struct step_walk *step_walk_of(uint32_t en)
{
    for (int i = 0; i < PICKS; i++)
        if (s_sw[i].en == en) return &s_sw[i];
    return 0;
}

static void step_walk_drop(uint32_t en)
{
    struct step_walk *w = step_walk_of(en);
    if (w) w->en = 0;
}

static const uint8_t *step_at(const struct step_walk *w, uint32_t k)
{
    return w->w + AW_HEAD + k * AW_STEP;
}

/* the AR4W record of AR4U entry e (0 = none): the same em, map, hop, state, condition, way and exit point */
static const uint8_t *walk_rec(const uint8_t *e)
{
    uint32_t size;
    for (int m = 0; m < PORT_DATA_N; m++)
        for (int nth = 0; ; nth++) {
            const uint8_t *sec = port_section(m, "AR4W", nth, &size), *r, *end;
            uint32_t n;
            if (!sec) break;
            n = size >= 4 ? PORT_U32(sec, 0) : 0;
            r = sec + 4;
            end = sec + size;
            for (uint32_t i = 0; i < n && r + AW_HEAD <= end; i++) {
                uint32_t c = r[7], x = r[8];
                const uint8_t *s = r + AW_HEAD + x * AW_STEP;
                if (r + AW_HEAD + c * AW_STEP > end) break;
                if (FIELD(uint16_t, r, 0) == FIELD(uint16_t, e, 0) && r[2] == e[2] && r[3] == e[3] && r[4] == e[4] &&
                    r[5] == e[5] && r[6] == e[8] && r[9] == e[AR_WAY] && FIELD(uint32_t, r, 12) == FIELD(uint32_t, e, 12)
                    && x < c && FIELD(uint32_t, s, 0) == FIELD(uint32_t, e, 16) &&
                    FIELD(uint32_t, s, 4) == FIELD(uint32_t, e, 20) && FIELD(uint32_t, s, 8) == FIELD(uint32_t, e, 24))
                    return r;
                r += AW_HEAD + c * AW_STEP;
            }
        }
    return 0;
}

/* an AR4V literal's value (0 / 1, or the class condition / floor id) as 4U's op gives it now; -1 = not answerable */
static int lit_value(uint32_t en, const uint8_t *rec, const uint8_t *l)
{
    float dx, dy, dz, lim;
    uint32_t d;
    switch (l[0]) {
    case AV_CLASS:
        d = ((cond_t)MAIN(FN_COND))(en, l[1]);
        return d > 31 ? 31 : (int)d;                    /* as cond_ok: values past 31 test mask bit 31 */
    case AV_HP: return ((fn1_t)MAIN(FN_HP_LOW))(en) != 0;
    case AV_FLOOR: return FIELD(uint8_t, en, EN_FLOOR_ID);
    case AV_NEAR:
        dx = FIELD(float, l, 8) - FIELD(float, rec, REC_POS_X);
        dy = FIELD(float, l, 12) - FIELD(float, rec, REC_POS_X + 4);
        dz = FIELD(float, l, 16) - FIELD(float, rec, REC_POS_X + 8);
        lim = 100.0f * (float)l[1];
        return dx * dx + dy * dy + dz * dz <= lim * lim;
    case AV_FACE:
        if (FIELD(uint8_t, rec, REC_ATTACHED) >= 1 && FIELD(uint8_t, rec, REC_ATTACHED) <= 5) return -1;
        dx = FIELD(float, l, 8) - FIELD(float, rec, REC_POS_X);
        dz = FIELD(float, l, 16) - FIELD(float, rec, REC_POS_X + 8);
        d = ((uint32_t)(int32_t)(atan2f_gu(dx, dz) * ANGLE_SCALE + 0.5f) - FIELD(uint32_t, rec, REC_YAW)) & 0xffffu;
        if (d >> 15) d = 65536u - d;
        return d <= (uint32_t)l[1] << 8;
    }
    return -1;
}

/* the AR4V record of AR4W record r (0 = none): the same key */
static const uint8_t *variant_rec(const uint8_t *r)
{
    uint32_t size;
    const uint8_t *x = r + AW_HEAD + r[8] * AW_STEP;
    for (int m = 0; m < PORT_DATA_N; m++)
        for (int nth = 0; ; nth++) {
            const uint8_t *sec = port_section(m, "AR4V", nth, &size), *v, *end;
            uint32_t n;
            if (!sec) break;
            n = size >= 4 ? PORT_U32(sec, 0) : 0;
            v = sec + 4;
            end = sec + size;
            for (uint32_t i = 0; i < n && v + AV_HEAD <= end; i++) {
                const uint8_t *a = v + AV_HEAD;
                for (uint32_t j = 0; j < v[24] && a + AV_ALT <= end; j++) a += AV_ALT + a[0] * AV_LIT;
                if (a > end) break;
                if (FIELD(uint16_t, v, 0) == FIELD(uint16_t, r, 0) && v[2] == r[2] && v[3] == r[3] && v[4] == r[4] &&
                    v[5] == r[5] && v[6] == r[6] && v[7] == r[9] && FIELD(uint32_t, v, 8) == FIELD(uint32_t, r, 12) &&
                    FIELD(uint32_t, v, 12) == FIELD(uint32_t, x, 0) && FIELD(uint32_t, v, 16) == FIELD(uint32_t, x, 4) &&
                    FIELD(uint32_t, v, 20) == FIELD(uint32_t, x, 8))
                    return v;
                v = a;
            }
        }
    return 0;
}

/* AR4V: the own points 4U's start selector walks before the route, by the alternative whose literals hold now */
static void pre_pick(uint32_t en, struct step_walk *w, const uint8_t *r)
{
    const uint8_t *v = variant_rec(r), *a, *rec = FIELD(const uint8_t *, en, EN_RECORD);
    if (!v) return;
    a = v + AV_HEAD;
    for (uint32_t j = 0; j < v[24]; j++, a += AV_ALT + a[0] * AV_LIT) {
        int ok = 1, val;
        for (uint32_t i = 0; i < a[0] && ok; i++) {
            const uint8_t *l = a + AV_ALT + i * AV_LIT;
            val = rec ? lit_value(en, rec, l) : -1;
            if (val < 0) {
                if (log_ok())
                    logf("area4u: em %x area %u -> %u: 4U's condition %u for its own points cannot be read now "
                         "(no record, or its facing counts from a parent): walks the route without them", w->id,
                         w->from, w->to, l[0]);
                w->pre = 0;
                return;
            }
            ok = FIELD(uint32_t, l, 4) >> (val < 31 ? val : 31) & 1;
        }
        if (!ok) continue;
        w->pre = a[1] <= AV_PRE_MAX ? a[1] : 0;
        for (uint32_t i = 0; i < w->pre; i++) {
            if (a[2 + i] < w->n || a[2 + i] >= r[7]) { w->pre = 0; break; }   /* not a pre step: none (asserted) */
            w->pre_list[i] = a[2 + i];
        }
        if (log_ok())
            logf("area4u: em %x area %u -> %u: 4U's start selector picks alternative %u of %u: %u own point(s) "
                 "before the route (AR4V)", w->id, w->from, w->to, j, v[24], w->pre);
        return;
    }
    if (log_ok())                                       /* the tool covers every branch: should not happen */
        logf("area4u: em %x area %u -> %u: no AR4V alternative holds: walks the route without own points", w->id,
             w->from, w->to);
    w->pre = 0;
}

static void step_walk_set(uint32_t en, const uint8_t *e, uint32_t from, uint32_t to)
{
    const uint8_t *r = walk_rec(e);
    struct step_walk *w;
    if (!r || r[10] > r[7] || r[8] >= r[7] - r[10])
        return;                                    /* not a valid record: GU's walk as it is */
    w = &s_sw[s_sw_next++ % PICKS];
    w->en = en;
    w->id = FIELD(uint16_t, en, EN_ID);
    w->from = (uint8_t)from;
    w->to = (uint8_t)to;
    w->w = r;
    w->n = r[7] - r[10];
    w->pre = r[10];
    w->pre_done = 0;
    w->pre_i = 0;
    if (w->pre > PRE_LIST) w->pre = 0;                 /* tools/leave4u.py asserts PRE_LIST at most */
    for (uint32_t i = 0; i < PRE_LIST; i++)            /* AR4W's own order: the highest step first */
        w->pre_list[i] = (uint8_t)(i < w->pre ? w->n + w->pre - 1 - i : 0);
    pre_pick(en, w, r);
    w->e = r[8];
    w->k = r[8];
    w->started = 0;
    w->out = 0;
    w->held = 0;
    w->passes4u = (r[AW_FLAGS] & AW_PASSES_4U) != 0;
    w->passes = 0;
    w->pass_t = -1.0f;
    w->vmax = w->vavg = 0.0f;
    w->moved = 0;
    w->k1_said = 0;
}

static float vsqrt4u(float d)                       /* no libm in the module (frenzy.c) */
{
    float r;
    __asm__("vsqrt.f32 %0, %1" : "=t"(r) : "t"(d));
    return r;
}

/* PASSES_4U: one frame of step k's passes; 1 = its 10th pass ended (4U takes the step as reached) */
static int passes_tick(uint32_t en, struct step_walk *w, const uint8_t *rec, float d2)
{
    float dt = FIELD(float, en, EN_DT), x = FIELD(float, rec, REC_POS_X), z = FIELD(float, rec, REC_POS_X + 8);
    if (w->moved && dt > 0.0f) {
        float dx = x - w->last[0], dz = z - w->last[1], v = vsqrt4u(dx * dx + dz * dz) / dt;
        float a = PASS_EMA * dt < 1.0f ? PASS_EMA * dt : 1.0f;
        if (v > PASS_VCAP) v = PASS_VCAP;            /* a snap / sync jump is no ground speed (Nachtrag 5) */
        w->vavg += (v - w->vavg) * a;                /* smoothed over ~8 frames: one jumping frame moves it little */
        if (w->vavg > w->vmax) w->vmax = w->vavg;
    }
    w->last[0] = x;
    w->last[1] = z;
    w->moved = 1;
    if (w->pass_t < 0.0f) {                          /* a pass starts: its length from the distance now */
        w->pass_need = w->vmax > 0.0f ? vsqrt4u(d2) / w->vmax : PASS_NO_SPEED;
        w->pass_t = 0.0f;
    }
    if ((w->pass_t += dt) < w->pass_need) return 0;
    w->pass_t = -1.0f;
    return ++w->passes >= PASSES_4U;
}

/* 1 = en sees step k as 4U's start test does (0x92ef9c), 0 = not, -1 = no collision manager (cannot test) */
static int step_sees(uint32_t en, const uint8_t *rec, const uint8_t *st)
{
    void *col = *(void **)MAIN(COL_MGR);
    uint32_t vt = FIELD(uint32_t, en, 0), p = FIELD(uint8_t, rec, REC_STATE), mask, x;
    float lift = (p == 1 || p == 2 || p == 5 || p == 6) ? 0.0f : STEP_LIFT, pos[4] = {0};
    float from[4] = {FIELD(float, rec, REC_POS_X), FIELD(float, rec, REC_POS_X + 4) + lift,
                     FIELD(float, rec, REC_POS_X + 8), 0.0f};
    float to[4] = {FIELD(float, st, 0), FIELD(float, st, 4) + lift, FIELD(float, st, 8), 0.0f};
    float dx = to[0] - from[0], dy = to[1] - from[1], dz = to[2] - from[2];
    if (dx * dx + dy * dy + dz * dz < 1e-6f) return 1;
    if (!col || !vt) return -1;
    mask = ((fn1_t)FIELD(uint32_t, vt, 0xac))(en) | 0x80000u | 0x8400u;
    x = ((fn1_t)FIELD(uint32_t, vt, 0xa8))(en);
    return ((ray_t)MAIN(FN_RAY))(col, from, to, FIELD(uint8_t, en, EN_AREA_NOW), pos, 0, 0, st[16] == 2 ? 3 : 2, mask,
                                 x) == 0;
}

static float step_d2(const uint8_t *rec, const uint8_t *st)
{
    float dx = FIELD(float, rec, REC_POS_X) - FIELD(float, st, 0), dz = FIELD(float, rec, REC_POS_X + 8) - FIELD(float, st, 8);
    return dx * dx + dz * dz;
}

static int straight_ok(const struct step_walk *w)
{
    return w->id == STYGIAN_ZINOGRE_EM_ID;
}

/* a leg starts (step k chosen): straight when 4U's ray sees the step (STRAIGHT_LEGS above), else GU's path */
static void straight_set(uint32_t en, struct step_walk *w)
{
    const uint8_t *rec = FIELD(const uint8_t *, en, EN_RECORD);
    w->straight = 0;
    w->no_straight = 0;
    w->logt = 0.0f;
    if (!straight_ok(w) || !rec) return;
    if (w->k > w->e) w->straight = step_sees(en, rec, step_at(w, w->k)) == 1;
    else if (w->k == w->e)                           /* the exit leg: GU's exit point +0xb9e0 = 4U's exit step */
        w->straight = step_sees(en, rec, step_at(w, w->e)) == 1;
    if (log_ok())
        logf("area4u: em %x area %u -> %u: leg to step %u%s: %s", w->id, w->from, w->to, w->k,
             w->k == w->e ? " (its exit)" : "", w->straight ? "straight (4U's ray sees it)" : "GU path");
}

/* the path to step k (k > the exit step) or to the exit (+0xb9e0 as GU's setup left it); gu_only: the straight
 * leg's fallback, GU's graph for the same leg */
static void step_plan_as(uint32_t en, struct step_walk *w, int gu_only)
{
    uint32_t sv[3] = {FIELD(uint32_t, en, EN_MOVE_EXIT), FIELD(uint32_t, en, EN_MOVE_EXIT + 4),
                      FIELD(uint32_t, en, EN_MOVE_EXIT + 8)}, g = 0;
    uint16_t n;
    uint8_t *rec;
    /* Nachtrag 14 (task 4, S): the exit leg too plans to the exit step's own point (= the AR4U exit area4u_exit_c
     * gives GU, records13 / records: step 0), not to whatever +0xb9e0 holds at the call; the log below shows both */
    if (w->k >= w->e) put3(en + EN_MOVE_EXIT, step_at(w, w->k));
    if (gu_only) { w->straight = 0; w->no_straight = 1; }
    else straight_set(en, w);
    if (w->straight) {
        g = FIELD(uint32_t, en, EN_MOVE_FLAGS) & MOVE_GRAPH;
        FIELD(uint32_t, en, EN_MOVE_FLAGS) &= ~MOVE_GRAPH;
    }
    n = FIELD(uint16_t, en, EN_PATH_N);
    FIELD(uint16_t, en, EN_PATH_N) = PATH_N_NONE;    /* PLAN_MISS: a graph plan that found a path writes +0xba4c */
    ((plan_t)MAIN(FN_PLAN))(en, 1);
    if ((FIELD(uint32_t, en, EN_MOVE_FLAGS) & MOVE_GRAPH) && FIELD(uint16_t, en, EN_PATH_N) == PATH_N_NONE &&
        FIELD(uint16_t, en, EN_MOVE_TYPE) != MOVE_TYPE_NOPLAN && (rec = FIELD(uint8_t *, en, EN_RECORD))) {   /* no graph path: GU's straight branch (0xb4b48..0xb4b78) */
        FIELD(uint16_t, en, EN_PATH_N) = n;
        FIELD(uint16_t, en, EN_PATH_I) = n;          /* no old path point is fetched (0x97390: count <= index) */
        put3((uint32_t)(rec + REC_TARGET), (const uint8_t *)(en + EN_MOVE_EXIT));
        FIELD(uint32_t, rec, REC_TARGET + 12) = 0;
        put3(en + EN_PATH_PT, (const uint8_t *)(en + EN_MOVE_EXIT));   /* PATH_POINT: GU's follower re-reads it */
        FIELD(uint32_t, en, EN_PATH_PT + 12) = 0;
        if (log_ok())
            logf("area4u: em %x area %u -> %u: GU's way-point graph has no path to step %u: walks straight to it "
                 "(GU's own straight branch) tgt %d %d (GU exit %d %d)", w->id, w->from, w->to, w->k,
                 (int32_t)FIELD(float, rec, REC_TARGET), (int32_t)FIELD(float, rec, REC_TARGET + 8),
                 (int32_t)FIELD(float, (uint8_t *)sv, 0), (int32_t)FIELD(float, (uint8_t *)sv, 8));
    } else if (FIELD(uint16_t, en, EN_PATH_N) == PATH_N_NONE) {
        FIELD(uint16_t, en, EN_PATH_N) = n;          /* the straight branch does not touch the path */
    }
    if (w->straight) FIELD(uint32_t, en, EN_MOVE_FLAGS) |= g;
    FIELD(uint32_t, en, EN_MOVE_EXIT) = sv[0];
    FIELD(uint32_t, en, EN_MOVE_EXIT + 4) = sv[1];
    FIELD(uint32_t, en, EN_MOVE_EXIT + 8) = sv[2];
}

static void step_plan(uint32_t en, struct step_walk *w)
{
    step_plan_as(en, w, 0);
}

static void step_start(uint32_t en, struct step_walk *w, const uint8_t *rec);

/* step k reached: the next lower step of its branch (tag 0 or the reached step's), as 0x954198..0x95424c; an own
 * point before the route (k >= n): the next one, after the last the route's start step as 4U picks it */
static void step_next(uint32_t en, struct step_walk *w, const char *how)
{
    uint32_t tag = step_at(w, w->k)[17], was = w->k;
    int j;
    if (w->k >= w->n) {
        w->best = -1.0f;
        w->stall = 0.0f;
        w->passes = 0;
        w->pass_t = -1.0f;
        if (log_ok())
            logf("area4u: em %x area %u -> %u: own point before the route reached (%s)", w->id, w->from, w->to, how);
        if (w->pre_i + 1u < w->pre) {                /* the next own point in walk order */
            w->k = w->pre_list[++w->pre_i];
            step_plan(en, w);
        } else {
            w->pre_done = 1;
            w->started = 0;
            step_start(en, w, FIELD(const uint8_t *, en, EN_RECORD));
        }
        return;
    }
    for (j = (int)w->k - 1; j >= 0; j--) {
        uint32_t t = step_at(w, (uint32_t)j)[17];
        if (!t || t == tag) break;
    }
    if (j < 0) j = (int)w->k - 1;
    if (j < (int)w->e) j = w->e;
    w->k = (uint8_t)j;
    w->best = -1.0f;
    w->stall = 0.0f;
    w->passes = 0;
    w->pass_t = -1.0f;
    step_plan(en, w);
    if (log_ok())
        logf("area4u: em %x area %u -> %u: route step %u reached (%s), on to step %u%s", w->id, w->from, w->to, was,
             how, w->k, w->k == w->e ? " (its exit)" : "");
}

static void step_start(uint32_t en, struct step_walk *w, const uint8_t *rec)
{
    int k = -1, seen = 1;
    if (w->pre && !w->pre_done) {                    /* 4U's own points before the route first (AR4W pre-points) */
        w->pre_i = 0;
        w->k = w->pre_list[0];
        w->started = 1;
        w->best = -1.0f;
        w->stall = 0.0f;
        w->passes = 0;
        w->pass_t = -1.0f;
        step_plan(en, w);
        if (log_ok())
            logf("area4u: em %x area %u -> %u walks %u own point(s) of 4U before its route", w->id, w->from, w->to,
                 w->pre);
        return;
    }
    if (!rec) return;
    for (uint32_t i = 0; i < w->n && k < 0; i++) {
        const uint8_t *st = step_at(w, i);
        int s;
        if (st[16] == 1) continue;                   /* "never a start" (0x92efb0) */
        s = step_sees(en, rec, st);
        if (s < 0) { seen = 0; break; }
        if (s) k = (int)i;
    }
    if (!seen) {                                     /* no ray: the nearest step 4U could start at (S) */
        float best = -1.0f;
        for (uint32_t i = w->e; i < w->n; i++) {
            float d = step_d2(rec, step_at(w, i));
            if (step_at(w, i)[16] != 1 && (best < 0.0f || d < best)) { best = d; k = (int)i; }
        }
    }
    if (k < 0) k = 0;                                /* none seen: step 0 (0x92f0c4) */
    w->k = (uint8_t)(k < (int)w->e ? w->e : k);
    w->started = 1;
    w->best = -1.0f;
    w->stall = 0.0f;
    w->passes = 0;
    w->pass_t = -1.0f;
    if (w->k > w->e) step_plan(en, w);
    else straight_set(en, w);                        /* the exit leg on GU's own plan: straight or not (STRAIGHT_LEGS) */
    if (log_ok())
        logf("area4u: em %x area %u -> %u walks 4U's route: %u steps, starts at step %u (%s), exit step %u", w->id,
             w->from, w->to, w->n, w->k, !seen ? "no collision manager: the nearest" : k < (int)w->e ?
             "sees a step below its exit: walks to the exit" : "the first it sees", w->e);
}

/* the exit step reached as 4U counts it: the follower answers GU "arrived" as its own arrival does (0x97524..0x97544:
 * bit 5 of +0xba44 cleared, 1; only in the state its own test runs in, +0xba51 1 (0x97380..0x97544), and not while
 * GU's hold bit 8 is set: else GU's own follower, 0 = it runs) */
static int exit_reached(uint32_t en, struct step_walk *w, uint32_t *regs, const char *how)
{
    uint32_t f = FIELD(uint32_t, en, EN_MOVE_FLAGS);
    if ((f & FOLLOW_HOLD) || FIELD(uint8_t, en, EN_FOLLOW_ON) != 1) {
        if (!w->held && log_ok())                    /* a test log then shows why a walk at its exit does not end */
            logf("area4u: em %x area %u -> %u: route step %u reached (%s), its exit, but GU's follower is not "
                 "walking its path (hold bit %u, state %u): not ended here", w->id, w->from, w->to, w->k, how,
                 (f & FOLLOW_HOLD) != 0, FIELD(uint8_t, en, EN_FOLLOW_ON));
        w->held = 1;
        return 0;
    }
    FIELD(uint32_t, en, EN_MOVE_FLAGS) = f & ~FOLLOW_WALKS;
    if (!w->out && log_ok())
        logf("area4u: em %x area %u -> %u: route step %u reached (%s), its exit: leaves here as 4U (0x954228)", w->id,
             w->from, w->to, w->k, how);
    w->out = 1;
    regs[R0] = 1;
    return 1;
}

/* GU's route follower 0x97130 (entry, (enemy) -> 1 = arrived): 4U's steps before the exit (above) and the exit step */
int area4u_follow_c(uint32_t *regs)
{
    uint32_t en = regs[R0], r, flags, sv[3], gbit;
    const uint8_t *rec, *st;
    struct step_walk *w;
    float d, b, g;
    if (s_follow || !en || !(w = step_walk_of(en))) return 0;
    rec = FIELD(const uint8_t *, en, EN_RECORD);
    if (!rec || FIELD(uint16_t, en, EN_ID) != w->id || !FIELD(uint8_t, en, EN_MOVE_RUN) ||
        FIELD(uint8_t, en, EN_MOVE_PHASE) || FIELD(uint8_t, en, EN_AREA_NOW) != w->from ||
        FIELD(uint8_t, en, EN_NEXT) != w->to || !step_walks(FIELD(uint16_t, en, EN_MOVE_TYPE))) {
        w->en = 0;                                   /* past the walk, ended, or another move */
        return 0;
    }
    if (!w->started) step_start(en, w, rec);
    if (w->k < w->e) return 0;
    st = step_at(w, w->k);
    d = step_d2(rec, st);
    if (w->out || d <= FIELD(float, st, 12) * FIELD(float, st, 12)) {
        if (w->k == w->e) return exit_reached(en, w, regs, "4U's radius on the ground plane");
        step_next(en, w, "4U's radius");
    } else if (w->passes4u) {                        /* PASSES_4U: 4U's 10 passes, no progress reset */
        if (passes_tick(en, w, rec, d)) {
            if (log_ok())
                logf("area4u: em %x area %u -> %u: step %u not reached after 4U's %u passes at %d %d %d (%d from "
                     "it, speed x10 %d)", w->id, w->from, w->to, w->k, PASSES_4U, (int32_t)FIELD(float, rec, REC_POS_X),
                     (int32_t)FIELD(float, rec, REC_POS_X + 4), (int32_t)FIELD(float, rec, REC_POS_X + 8),
                     (int32_t)vsqrt4u(d), (int32_t)(w->vmax * 10.0f));    /* logf has no %f (util.c) */
            if (w->k == w->e) return exit_reached(en, w, regs, "given up as 4U after its 10 passes");
            step_next(en, w, "given up as 4U after its 10 passes");
        }
    } else {
        b = w->best;
        g = b - d - STEP_GAIN * STEP_GAIN;           /* sqrt(b) - sqrt(d) >= G, as stage_walk_watch */
        if (b < 0.0f || (g >= 0.0f && g * g >= 4.0f * STEP_GAIN * STEP_GAIN * d)) {
            w->best = d;
            w->stall = 0.0f;
        } else if ((w->stall += FIELD(float, en, EN_DT)) >= STEP_STALL && w->straight) {
            w->stall = 0.0f;                         /* STRAIGHT_LEGS: no progress straight: GU's graph once */
            w->best = -1.0f;
            step_plan_as(en, w, 1);
            if (log_ok())
                logf("area4u: em %x area %u -> %u: step %u straight made no progress at %.0f %.0f %.0f: GU path",
                     w->id, w->from, w->to, w->k, FIELD(float, rec, REC_POS_X), FIELD(float, rec, REC_POS_X + 4),
                     FIELD(float, rec, REC_POS_X + 8));
        } else if (w->stall >= STEP_STALL) {
            if (w->k == w->e) return exit_reached(en, w, regs, "no progress, given up as 4U after its passes");
            step_next(en, w, "no progress, given up as 4U after its passes");
        }
    }
    if (straight_ok(w) && w->k >= w->e && (w->logt += FIELD(float, en, EN_DT)) >= STRAIGHT_LOG) {
        w->logt = 0.0f;
        if (log_ok())
            logf("area4u: em %x area %u -> %u: step %u %s at %.0f %.0f %.0f", w->id, w->from, w->to, w->k,
                 w->straight ? "straight" : "GU path", FIELD(float, rec, REC_POS_X), FIELD(float, rec, REC_POS_X + 4),
                 FIELD(float, rec, REC_POS_X + 8));
    }
    if (w->k <= w->e && !(w->k == w->e && w->straight))
        return 0;                                    /* on to the exit: GU's walk (watched above from the next call) */
    if (w->k == w->e) {                              /* STRAIGHT_LEGS exit leg: GU's follower, graph bit cleared */
        gbit = FIELD(uint32_t, en, EN_MOVE_FLAGS) & MOVE_GRAPH;
        FIELD(uint32_t, en, EN_MOVE_FLAGS) &= ~MOVE_GRAPH;
        s_follow = 1;
        r = ((fn1_t)MAIN(FN_FOLLOW))(en);
        s_follow = 0;
        FIELD(uint32_t, en, EN_MOVE_FLAGS) |= gbit;
        regs[R0] = r;                                /* 1 = GU's own arrival (its bit-5 clear happened inside) */
        return 1;
    }
    st = step_at(w, w->k);
    sv[0] = FIELD(uint32_t, en, EN_MOVE_EXIT);
    sv[1] = FIELD(uint32_t, en, EN_MOVE_EXIT + 4);
    sv[2] = FIELD(uint32_t, en, EN_MOVE_EXIT + 8);
    put3(en + EN_MOVE_EXIT, st);
    flags = FIELD(uint32_t, en, EN_MOVE_FLAGS);
    gbit = flags & MOVE_GRAPH;
    if (w->straight) FIELD(uint32_t, en, EN_MOVE_FLAGS) &= ~MOVE_GRAPH;
    s_follow = 1;
    r = ((fn1_t)MAIN(FN_FOLLOW))(en);
    s_follow = 0;
    if (w->straight) FIELD(uint32_t, en, EN_MOVE_FLAGS) |= gbit;
    FIELD(uint32_t, en, EN_MOVE_EXIT) = sv[0];
    FIELD(uint32_t, en, EN_MOVE_EXIT + 4) = sv[1];
    FIELD(uint32_t, en, EN_MOVE_EXIT + 8) = sv[2];
    if (r == 1) {                                    /* GU's follower arrived at the step: walk on */
        FIELD(uint32_t, en, EN_MOVE_FLAGS) |= flags & FOLLOW_WALKS;
        step_next(en, w, "GU's radius");
        r = 0;
    }
    regs[R0] = r;
    return 1;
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
    p->k = 0;
    p->type = (uint8_t)t;
    step_walk_drop(en);                           /* a new move: its route steps are picked anew below */
    fly_up_drop(en);
    if (!e) return t;
    if (e[AR_WAY] == WAY_WARP) {                  /* no GU move changes the area at once: GU's way (W3) */
        p->e = 0;
        if (log_ok())
            logf("area4u: em %x area %u -> %u: 4U changes area at once (no action), GU has no such move: GU's way",
                 p->id, from, to);
        return t;
    }
    if (e[AR_WAY] == WAY_IN_PLACE) nt = t == 1 ? 0 : t == 5 ? 6 : t;   /* takes off / leaps where it stands */
    else if (e[AR_WAY] == WAY_DIG_START) nt = t == 2 || t == 3 || t == 4 ? 4 : t;
    else if (e[AR_WAY] == WAY_DIG_AT) nt = t == 2 || t == 3 || t == 4 ? 3 : t;
    else if (e[AR_WAY] == WAY_WALK) nt = t == 3 || t == 4 || t == 9 ? 2 : t;     /* walks out, no dig */
    /* walk there, then leap: type 5 (kind 15 "jump up") for the jumpers (Zinogre class: types 2 / 6 / 5); a flying
     * species (types 0 / 1: the Kecha Wacha class, area_act_tbl kind 7 "fly up" and no kind 15) keeps / gets type 1,
     * the same walk with its own take-off at the exit (stage_alias.c: 0x8d418's type-1 handler) */
    else if (e[AR_WAY] == WAY_JUMP_AT) nt = t == 2 || t == 6 ? 5 : t == 0 ? 1 : t;
    /* 4U's flight up: the species' take-off types only (0 / 1), after 4U's walk (1) or where it stands (0); without
     * its AR4K record, or for another type, the entry is an ordinary walk exit / entry (the line below) */
    else if (e[AR_WAY] == WAY_FLY_UP && t <= 1 && (p->k = kind_rec(e)) != 0) nt = e[6] & AR_EXIT ? 1 : 0;
    else if (e[6] & AR_EXIT) nt = t == 0 ? 1 : t == 6 ? 5 : t == 4 ? 3 : t;
    else if (t == 3) nt = 4;
    p->type = (uint8_t)nt;
    if ((e[6] & AR_EXIT) == 2 && e[AR_WAY] != WAY_DIG_START && step_walks(nt))
        step_walk_set(en, e, from, to);
    if (log_ok())
        logf("area4u: em %x area %u -> %u (reason %u%s): 4U %s%s%s%s, type %u -> %u", p->id, from, to,
             FIELD(uint8_t, en, EN_REASON), passing ? ", passing" : "", (e[6] & AR_EXIT) == 1 ? "walks to its own point" :
             (e[6] & AR_EXIT) == 2 ? "walks its route" : "leaves where it stands",
             e[6] & AR_ENTRY ? ", enters at its own point" : "", e[8] != AR_NO_COND ? " (class condition)" : "",
             e[AR_WAY] == WAY_DIG_START ? ", digs where it stands" : e[AR_WAY] == WAY_DIG_AT ? ", digs at its exit" :
             e[AR_WAY] == WAY_IN_PLACE ? (e[6] & FLAG_WALKOVER ? ", leaves where it stands over 4U's half-way plane" :
             ", leaves where it stands") :
             e[AR_WAY] == WAY_WALK ? ", walks out (no dig)" :
             e[AR_WAY] == WAY_FLY_IN ? ", flies in over 4U's half-way plane" : e[AR_WAY] == WAY_JUMP_AT ?
             ", leaps from its exit" : p->k ? ", then 4U's flight up and out (its own scripts)" :
             e[AR_WAY] == WAY_FLY_UP ? ", 4U's flight up not possible here (no AR4K record or no take-off type)" : "",
             t, nt);
    return nt;
}

/* 4U's flight up (WAY_FLY_UP; 2026-12-13, the user: "Fliegen wie in 4U"; first case: Gypceros / Purple Gypceros leaving
 * the Sunken Hollow's area 3 for 2 / 8; tools/leave4u.py FLY_TO / WAY_FLY_UP, maps/4u/sunken_hollow/notes section 14). C
 * unless marked.
 * 4U's class leaves by scripts of its own: after its walk (route 0) g1 s59 takes off (3/60), rises to its own point
 * 2's height (3/54), turns (3/4), flies to own point 1 (3/8) and rises to the area's height limit - 1000 (3/28); then
 * `05 00` aims at the next area's fly-in point and g1 s0 flies out (3/28 3/4 3/19 3/13). GU's engine starts the same
 * leave as kind scripts of the species' area_act_tbl record: 0x95abc (types 0 / 1: 0x8d68c / 0x8d828, after the
 * walk) asks 0xb4e58(this, 7, 1) for the script number and runs the mini script `14 n ff` at enemy+0xba34, then sets
 * its own target: slot 0 = the next area's entry point at that area's height limit (0x95b80..0x95c30: 0xb3e4c,
 * 0x49794, 0xc6e14(this, 5, 19, 0, 0), 0xc46c8(this, enemy+0xb9e0, 0)), slot 1 = where it stands (0xc46c8(this,
 * rec+0x40, 1)); the phase becomes 64 and the next engine pass (0x96374 case 64, 0x963d8) starts kind 9 the same way.
 * GU's table still holds g1 s59 with its stage-2 case (as stage 254) and g1 s0, byte for byte (asserted by
 * leave4u.kind_records), reached from no GU root. For a move whose picked entry is WAY_FLY_UP with an AR4K record
 * {u16 em, u8 where, from, to, kind-7 script, kind-9 script, stage}:
 *   - area4u_pick keeps the take-off type (1 after 4U's walk, 0 where it stands) and stage_walk_c leaves it flying
 *     on a walk_areas map (area4u_flies_up);
 *   - area4u_kind7 @0x95adc (after that bl; r0 = the script number, r4 = the enemy): r0 = the record's kind-7 script
 *     (g1 s59). While it runs (phase 64) op 0x2a reads the record's stage number for this monster
 *     (area4u_fly_stage, asked by stage_alias.c stage_ai_case_c; a port with its own ai_stage row has it anyway), so
 *     the script's 4U stage case runs; its `01 00 05 08 n` read the map's area_patrol copy (package.toml [patrol]);
 *   - area4u_kind9 @0x963fc (after phase 64's bl, the same registers): r0 = the record's kind-9 script (g1 s0), and
 *     GU's target setup of 0x95abc is run again as it stands there (slot 0 from enemy+0xb9e0, which the script did
 *     not touch; slot 1 = where it is now), because the script's `01 00 05 08 n` wrote target slot 0 (0x862cc: byte
 *     1 = the slot): 4U's `05 00` at the same place in its chain;
 *   - the walk-over then tests 4U's half-way plane (area4u_fly_in) and the arrival is GU's fly-in to 4U's fly-in
 *     point (the entry), as for WAY_FLY_IN.
 * On the ground 4U's g1 s45 before s59 does nothing, and g1 s69 after it runs op `39` in the air, a no-op in GU's
 * interpreter (0x8470c), so the actions are 4U's chain.
 * Multiplayer: 0x95abc / 0x96374 run inside the AI interpreter (0x82f80, from the engine op 0x9e 0x85524), which
 * GU runs for the machine that controls the monster (the think gate 0x82538 tests enemy+0x7420; S that no other
 * path enters the interpreter), so the script numbers are chosen there and the actions they start travel as every
 * action does.
 * The net (ours, not 4U's; G for the numbers): 4U's flight crosses a plain wall between own points 2 and 1 (C: the
 * map's collision on that line) and whether GU's flight action passes it is not known before a test. While the
 * kind-7 script runs, the controlling machine alone watches the position: FLY_STALL frames without moving FLY_GAIN
 * from where the count began end the running action as its own end does (vt slot 248, 0x75338), so the script goes on
 * with its next action; at most FLY_ENDS times a move, each logged. area4u_fly_watch, from stage_walk_watch_c
 * (0x9549c, per frame). */
#define AK_SIZE       8
#define EN_SLOT_END   0x3e0       /* vt slot 248: the running action ends (0x75338: the next action is 0 / 3) */
#define FN_SET_TARGET 0xc6e14u    /* (enemy, kind, sub, n, slot): the target's kind (0x95c20: 5, 19, 0, slot 0) */
#define FN_TARGET_POS 0xc46c8u    /* (enemy, const float *xyz, slot): the target's position (0x95c30 / 0x95c48) */
#define MOVE_FLY_UP   64          /* +0xba50 after 0x95abc: the kind-7 script runs (0x8d690 / 0x8d82c) */
#define FLY_STALL     450.0f
#define FLY_GAIN      150.0f
#define FLY_ENDS      6

typedef void (*target_pos_t)(uint32_t en, const float *xyz, uint32_t slot);

/* the AR4K record of AR4U entry e (0 = none): the same em, map and hop */
static const uint8_t *kind_rec(const uint8_t *e)
{
    uint32_t size;
    for (int m = 0; m < PORT_DATA_N; m++)
        for (int nth = 0; ; nth++) {
            const uint8_t *sec = port_section(m, "AR4K", nth, &size), *r;
            uint32_t n;
            if (!sec) break;
            n = size >= 4 ? PORT_U32(sec, 0) : 0;
            if (4 + n * AK_SIZE > size) continue;
            for (uint32_t i = 0; i < n; i++) {
                r = sec + 4 + i * AK_SIZE;
                if (FIELD(uint16_t, r, 0) == FIELD(uint16_t, e, 0) && r[2] == e[2] && r[3] == e[3] && r[4] == e[4])
                    return r;
            }
        }
    return 0;
}

static struct fly_up *fly_up_of(uint32_t en)
{
    if (!s_up_n) return 0;
    for (int i = 0; i < PICKS; i++)
        if (s_up[i].en == en) return &s_up[i];
    return 0;
}

static void fly_up_drop(uint32_t en)
{
    struct fly_up *u = fly_up_of(en);
    if (u) {
        u->en = 0;
        if (s_up_n) s_up_n--;
    }
}

/* 1 = the move just picked is 4U's flight up (a WAY_FLY_UP entry with its AR4K record, a take-off type) */
int area4u_flies_up(uint32_t en)
{
    struct pick *p = cached(en, FIELD(uint8_t, en, EN_AREA_NOW), FIELD(uint8_t, en, EN_NEXT));
    return p && p->e && p->k && p->e[AR_WAY] == WAY_FLY_UP && p->type <= 1;
}

/* 1 = the move just picked walks to its 4U exit (an AR_EXIT entry) and keeps the jumpers' type 5, GU's leap there (kind
 * 15): 4U's class leaps out there too (the head >= 250 routes end inside the area, then its own leap: Emerald
 * Congalala on the Sunken Hollow, C in tools/leave4u.py run_traces). The walk_areas rule asks it (stage_alias.c): the
 * maintainer's call (2026-12-17, a player's report of Congalala "teleporting" from the middle of area 8): such a hop
 * leaps as in 4U, the walk it was turned into changed the area on the spot at the route's end */
int area4u_leaps(uint32_t en)
{
    struct pick *p = cached(en, FIELD(uint8_t, en, EN_AREA_NOW), FIELD(uint8_t, en, EN_NEXT));
    return p && p->e && (p->e[6] & AR_EXIT) && p->type == 5;
}

int area4u_kind7_c(uint32_t *regs)
{
    uint32_t en = regs[R4];
    struct pick *p;
    struct fly_up *u;
    const uint8_t *rec;
    if (!en || FIELD(uint16_t, en, EN_MOVE_TYPE) > 1 || !FIELD(uint8_t, en, EN_MOVE_RUN)) return 0;
    p = cached(en, FIELD(uint8_t, en, EN_AREA_NOW), FIELD(uint8_t, en, EN_NEXT));
    if (!p || !p->e || !p->k || p->e[AR_WAY] != WAY_FLY_UP || p->type > 1) return 0;
    fly_up_drop(en);
    u = &s_up[s_up_next++ % PICKS];
    if (u->en && s_up_n) s_up_n--;
    u->en = en;
    u->id = p->id;
    u->from = p->from;
    u->to = p->to;
    u->k9 = p->k[6];
    u->stage = p->k[7];
    u->up = 1;
    u->ends = u->set = 0;
    u->stall = 0.0f;
    s_up_n++;
    rec = FIELD(const uint8_t *, en, EN_RECORD);
    if (log_ok())
        logf("area4u: em %x area %u -> %u: 4U's flight up starts at (%d %d %d) on floor %u: kind 7 script g1 s%u -> "
             "g1 s%u, stage case %u", u->id, u->from, u->to, rec ? (int)FIELD(float, rec, REC_POS_X) : 0,
             rec ? (int)FIELD(float, rec, REC_POS_X + 4) : 0, rec ? (int)FIELD(float, rec, REC_POS_X + 8) : 0,
             FIELD(uint8_t, en, EN_FLOOR_ID), regs[R0], p->k[5], u->stage);
    regs[R0] = p->k[5];
    return 0;
}

int area4u_kind9_c(uint32_t *regs)
{
    uint32_t en = regs[R4];
    struct fly_up *u;
    const uint8_t *rec;
    if (!en || !(u = fly_up_of(en))) return 0;
    if (!u->up || u->id != FIELD(uint16_t, en, EN_ID) || u->from != FIELD(uint8_t, en, EN_AREA_NOW) ||
        u->to != FIELD(uint8_t, en, EN_NEXT) || !(rec = FIELD(const uint8_t *, en, EN_RECORD))) {
        fly_up_drop(en);
        return 0;
    }
    u->up = 0;
    ((fn5_t)MAIN(FN_SET_TARGET))(en, 5, 19, 0, 0);
    ((target_pos_t)MAIN(FN_TARGET_POS))(en, (const float *)(uintptr_t)(en + EN_MOVE_EXIT), 0);
    ((target_pos_t)MAIN(FN_TARGET_POS))(en, (const float *)(rec + REC_POS_X), 1);
    if (log_ok())
        logf("area4u: em %x area %u -> %u: 4U's flight up ended at (%d %d %d), %u action(s) ended by the net: flies "
             "out, kind 9 script g1 s%u -> g1 s%u, target (%d %d %d)", u->id, u->from, u->to,
             (int)FIELD(float, rec, REC_POS_X), (int)FIELD(float, rec, REC_POS_X + 4),
             (int)FIELD(float, rec, REC_POS_X + 8), u->ends, regs[R0], u->k9, (int)FIELD(float, en, EN_MOVE_EXIT),
             (int)FIELD(float, en, EN_MOVE_EXIT + 4), (int)FIELD(float, en, EN_MOVE_EXIT + 8));
    regs[R0] = u->k9;
    return 0;
}

/* GU's stage number for en's AI stage switch (op 0x2a) while its kind-7 script of a flight up runs, 0 = none */
uint32_t area4u_fly_stage(uint32_t en)
{
    struct fly_up *u = fly_up_of(en);
    return u && u->up && u->id == FIELD(uint16_t, en, EN_ID) && FIELD(uint8_t, en, EN_MOVE_RUN) &&
           FIELD(uint8_t, en, EN_MOVE_PHASE) == MOVE_FLY_UP && FIELD(uint8_t, en, EN_AREA_NOW) == u->from ? u->stage : 0;
}

/* the net (above): per frame, from stage_walk_watch_c */
void area4u_fly_watch(uint32_t en)
{
    struct fly_up *u;
    const uint8_t *rec;
    float dx, dy, dz;
    if (!s_up_n || !(u = fly_up_of(en))) return;
    if (port_quest_id() != s_quest || port_quest_run() != s_run || u->id != FIELD(uint16_t, en, EN_ID) ||
        !FIELD(uint8_t, en, EN_MOVE_RUN) || FIELD(uint8_t, en, EN_AREA_NOW) != u->from) {
        fly_up_drop(en);                             /* another quest run, the move ended or it changed the area */
        return;
    }
    if (!u->up || FIELD(uint8_t, en, EN_MOVE_PHASE) != MOVE_FLY_UP || !FIELD(uint8_t, en, EN_CONTROLLED) ||
        !(rec = FIELD(const uint8_t *, en, EN_RECORD)))
        return;
    dx = FIELD(float, rec, REC_POS_X) - u->at[0];
    dy = FIELD(float, rec, REC_POS_X + 4) - u->at[1];
    dz = FIELD(float, rec, REC_POS_X + 8) - u->at[2];
    if (!u->set || dx * dx + dy * dy + dz * dz >= FLY_GAIN * FLY_GAIN) {
        u->set = 1;
        u->at[0] = FIELD(float, rec, REC_POS_X);
        u->at[1] = FIELD(float, rec, REC_POS_X + 4);
        u->at[2] = FIELD(float, rec, REC_POS_X + 8);
        u->stall = 0.0f;
        return;
    }
    if (FIELD(uint8_t, en, EN_ACT_CAT) != 3) {       /* only the class's flight actions (category 3) are ended */
        u->stall = 0.0f;
        return;
    }
    if ((u->stall += FIELD(float, en, EN_DT)) < FLY_STALL || u->ends >= FLY_ENDS) return;
    u->stall = 0.0f;
    u->ends++;
    if (log_ok())
        logf("area4u: em %x area %u -> %u: 4U's flight up: action %u/%u did not move it for %d frames at (%d %d %d): "
             "ended here (our net, not 4U's; %u of %u)", u->id, u->from, u->to, FIELD(uint8_t, en, EN_ACT_CAT),
             FIELD(uint8_t, en, EN_ACT_NUM), (int)FLY_STALL, (int)u->at[0], (int)u->at[1], (int)u->at[2], u->ends,
             FLY_ENDS);
    ((fn1_t)FIELD(uint32_t, FIELD(uint32_t, en, 0), EN_SLOT_END))(en);
}

/* 1 = the move just picked (area4u_pick) walks to a 4U point of its own before it leaves (an own point or its route's
 * step 0: AR_EXIT); stage_walk_c asks it where the map has no exit for the monster's point group */
int area4u_walks(uint32_t en)
{
    struct pick *p = cached(en, FIELD(uint8_t, en, EN_AREA_NOW), FIELD(uint8_t, en, EN_NEXT));
    return p && p->e && (p->e[6] & AR_EXIT);
}

/* 1 = en's move just picked is a 4U fly-in (WAY_FLY_IN) and GU flies it (type 0 / 1 / 5 / 6): GU's walk-over then tests
 * 4U's plane, half way between the two area origins (the walk-over hook asks) */
int area4u_fly_in(uint32_t en)
{
    struct pick *p = cached(en, FIELD(uint8_t, en, EN_AREA_NOW), FIELD(uint8_t, en, EN_NEXT));
    return p && p->e && (p->e[AR_WAY] == WAY_FLY_IN || (p->e[AR_WAY] == WAY_IN_PLACE && (p->e[6] & FLAG_WALKOVER)) ||
                         (p->e[AR_WAY] == WAY_FLY_UP && p->k)) &&
           (p->type == 0 || p->type == 1 || p->type == 5 || p->type == 6);
}

/* 1 = en's move runs on a picked AR4U entry with 4U's own exit point (route step 0): 4U changes the area on reaching it
 * (0x954058 -> 0x930264 -> 0x918a30, no action, C), so GU's type-2 walk-out after the edge (2/32 turn + walk to the far
 * point) is skipped (module/spots4u.c exit_now; side-session notes stygian-sleep-turn.md) */
int area4u_walk_exit(uint32_t en)
{
    struct pick *p = cached(en, FIELD(uint8_t, en, EN_AREA_NOW), FIELD(uint8_t, en, EN_NEXT));
    return p && p->e && (p->e[6] & AR_EXIT);
}

/* 1 = en is on the walk of a running area move to 4U's own exit point right now (the move's first phase, a GU type
 * that walks to its exit, its picked AR4U entry with AR_EXIT: 4U's own point or its route's step 0) AND that point
 * lies on a higher floor than it stands on (more than ROUTE_UP above it: 300, the height GU's own follower still
 * takes as arrived, 0x97620, C). stage_alias.c's climb rule asks it: on that walk a monster may take the ledge 4U's
 * way crosses (the user, 2026-12-12: "Ja, wie in 4U"), never in a fight.
 * 2026-12-13: the case it was built for was a misreading. Gypceros / Purple Gypceros' "own point 1" of the Sunken
 * Hollow's area 3, (-130, 1240, 7116), is no walk target: 4U walks route 0 on the lower floor and flies up from its
 * end (tools/leave4u.py FLY_TO), and the wall between is a plain one (attribute 1, no ledge bit), so no ledge search
 * could ever have carried him there. Their exit is now route 0's step 0 on the lower floor; without the height test
 * every walk to a 4U exit on a monster's own floor would open the 27 | 10 walls it passes (area 3's nearest stands
 * about 850 from that step), the climb the map's rule exists to stop. */
#define ROUTE_UP      300.0f
int area4u_route_walk(uint32_t en)
{
    struct pick *p;
    const uint8_t *rec;
    if (!en || !FIELD(uint8_t, en, EN_MOVE_RUN) || FIELD(uint8_t, en, EN_MOVE_PHASE) ||
        !step_walks(FIELD(uint16_t, en, EN_MOVE_TYPE)) || !(rec = FIELD(const uint8_t *, en, EN_RECORD)))
        return 0;
    p = cached(en, FIELD(uint8_t, en, EN_AREA_NOW), FIELD(uint8_t, en, EN_NEXT));
    return p && p->e && (p->e[6] & AR_EXIT) && FIELD(float, p->e, 20) - FIELD(float, rec, REC_POS_X + 4) > ROUTE_UP;
}

/* 4U's step script on the leg walked now (2026-12-18, Great Jaggi at the Steppe's hole; tools/leave4u.py STEP_KIND1):
 * 4U runs the step's group-2 script on the way to each step (0x9411a8 -> 0x93d584(this, 2, step +8)); GU's walk asks
 * kind 1 of the area_act_tbl record (0xb4e58(en, 1, 1)) for every pass. While en's move walks its AR4W steps (the walk
 * phase of the hop it was picked for, as area4u_follow tests) toward a step with a kind-1 script (byte AW_KIND1), that
 * script is the answer (patrol4u.c's 0xb4e58 hook asks); 0 = GU's own kind 1. A lookup before the follower's first
 * call picks the start step here, as the follower would. */
uint32_t area4u_kind1(uint32_t en)
{
    struct step_walk *w = step_walk_of(en);
    const uint8_t *rec = FIELD(const uint8_t *, en, EN_RECORD);
    uint32_t s;
    if (!w || !rec || FIELD(uint16_t, en, EN_ID) != w->id || !FIELD(uint8_t, en, EN_MOVE_RUN) ||
        FIELD(uint8_t, en, EN_MOVE_PHASE) || FIELD(uint8_t, en, EN_AREA_NOW) != w->from ||
        FIELD(uint8_t, en, EN_NEXT) != w->to || !step_walks(FIELD(uint16_t, en, EN_MOVE_TYPE)))
        return 0;
    if (!w->started) step_start(en, w, rec);
    if (w->k < w->e || !(s = step_at(w, w->k)[AW_KIND1])) return 0;
    if (w->k1_said != w->k + 1 && (w->k1_said = (uint8_t)(w->k + 1)) && log_ok())
        logf("area4u: em %x area %u -> %u: leg to step %u%s walks with 4U's step script (g1 s%u for GU's kind 1)",
             w->id, w->from, w->to, w->k, w->k == w->e ? " (its exit)" : "", s);
    return s;
}

/* the GU map en is on as AR4U / SP4U name it (an alias map's folder, else the stage) */
uint32_t area4u_where(uint32_t en)
{
    return where_now(en);
}

/* 4U's start-step ray (0x92ef9c, step_sees above) for route4u.c: st = {f32 x, y, z, radius, u8 start flag, ...};
 * 1 = en sees it, 0 = not, -1 = no record or collision manager (cannot test) */
int area4u_sees(uint32_t en, const uint8_t *st)
{
    const uint8_t *rec = FIELD(const uint8_t *, en, EN_RECORD);
    return rec ? step_sees(en, rec, st) : -1;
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
    if (var == 0 && p->type == 9 && p->e[AR_WAY] == WAY_DIG_START && FIELD(const uint8_t *, en, EN_RECORD))
        put3(out, FIELD(const uint8_t *, en, EN_RECORD) + REC_POS_X);    /* type 9 digs at its walk target: here, as 4U at its route's start (S: 4U's one
                                       * walk action before the dig, 2/24, is not walked) */
    else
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
    if (regs[SP0] && FIELD(uint16_t, p->e, AR_YAW) != YAW_NONE)  /* 4U's facing on arrival (route w10 -> W+0x1ac,
                                       * 0x930264, C; GU writes this u16 to rec+0x54 at 0x8f774 / 0x96278, C) */
        *(uint16_t *)(uintptr_t)regs[SP0] = FIELD(uint16_t, p->e, AR_YAW);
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
                if (FIELD(uint16_t, e, 0) != id || !where_ok(en, e[2], where) || e[3] != r ||
                    !(FIELD(uint16_t, e, 4) >> origin & 1)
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
    /* Nachtrag 5: a weakened move whose 4U start selector names its destination area itself (section AR4R,
     * tools/leave4u.py dests: Great Jaggi on the Steppe goes to 4, not to his sleep area 9) goes there: the
     * destination +0x73f6, the setup's copy +0x73f9 (written at 0x8f14c, before this point) and r5 (read at 0x8f144)
     * take it, so the hop toward it (0xb31a0) and the transfer's "goes on" test follow it. Not for a passing move
     * (above): 4U runs no start selector there. The record comes from data alone: every machine picks the same. */
    {
        const uint8_t *z = by_start("AR4R", en, area, 16);
        uint32_t nd = z ? FIELD(uint16_t, z, 6) : 0;
        if (nd && nd <= 15 && nd != dest && nd != area) {
            if (log_ok())
                logf("area4u: em %x (reason %u) from area %u goes to area %u, not %u (4U's destination, AR4R)",
                     FIELD(uint16_t, en, EN_ID), r, area, nd, dest);
            FIELD(uint8_t, en, EN_DEST) = (uint8_t)nd;
            FIELD(uint8_t, en, EN_KEEP) = (uint8_t)nd;
            regs[R5] = dest = nd;
        }
    }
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

/* Round 2 (2026-12-08; side-session notes gu-hooks-round2.md, C unless marked): GU's own steps after the exit that
 * 4U does not take. 4U's route end (0x930264) stands the monster on its entry own point facing w10, changes the area
 * (0x918a30) and plays no action in the new area (0x918454). */

/* the pick of the move that just changed area (the area left -> the area now), 0 = none with a 4U entry */
static const uint8_t *arrived(uint32_t en)
{
    struct pick *p = cached(en, FIELD(uint8_t, en, EN_LEFT), FIELD(uint8_t, en, EN_AREA_NOW));
    return p && p->e && (p->e[6] & AR_ENTRY) ? p->e : 0;
}

/* type 2 after the transfer (0x8f7c0, r4 = the enemy): GU walks in to its own walk-in record (0xb4808 + kind 1 = 2/32
 * turn + walk); on a 4U entry it stands at 4U's point: GU's own phase-2 finish 0x8f71c at once (MID_EXIT) */
int area4u_arrive_c(uint32_t *regs)
{
    uint32_t en = regs[R4];
    const uint8_t *e;
    if (!en || !(e = arrived(en))) return 0;
    if (log_ok())
        logf("area4u: em %x arrived in area %u at 4U's point, no walk-in (4U 0x930264)", FIELD(uint16_t, en, EN_ID),
             FIELD(uint8_t, en, EN_AREA_NOW));
    return 1;
}

/* type 4 at the dig (0x906c4, r4 = the enemy): GU's burrowed walk-out to its variant-2 far point; on a 4U exit (route
 * step 0) 4U changes the area there: GU's own "no far point" path 0x90854 (phase 64 -> 0x96208, MID_EXIT) */
int area4u_dig_far_c(uint32_t *regs)
{
    uint32_t en = regs[R4];
    if (!en || !area4u_walk_exit(en)) return 0;
    if (log_ok())
        logf("area4u: em %x area %u -> %u: no burrowed walk-out, changes area at 4U's exit", FIELD(uint16_t, en, EN_ID),
             FIELD(uint8_t, en, EN_AREA_NOW), FIELD(uint8_t, en, EN_NEXT));
    return 1;
}

/* type 9 after its dive (0x91d58, r4 = the enemy): GU places it from its own entry record and adds two burrowed legs;
 * on a 4U entry GU's own "no entry record" branch 0x91e80 (phase 64 -> 0x96208: 4U's entry, kind 5 emerge, MID_EXIT) */
int area4u_dig9_c(uint32_t *regs)
{
    uint32_t en = regs[R4];
    struct pick *p;
    if (!en) return 0;
    p = cached(en, FIELD(uint8_t, en, EN_AREA_NOW), FIELD(uint8_t, en, EN_NEXT));
    if (!p || !p->e || !(p->e[6] & AR_ENTRY) || p->type != 9) return 0;
    if (log_ok())
        logf("area4u: em %x area %u -> %u: emerges at 4U's entry point (no GU entry legs)", p->id, p->from, p->to);
    return 1;
}

/* type 3 at the dig (0x8fbf4, r4 = the enemy; always 0 = GU's code goes on): GU aims the dig along its exit record's
 * angle +0xba20 (vt+0x404); 4U digs on its route toward the next step below the dig step (branch rule as step_next) */
int area4u_dig_aim_c(uint32_t *regs)
{
    uint32_t en = regs[R4], x, tag;
    struct pick *p;
    const uint8_t *r, *rec, *st;
    int j;
    if (!en || !(rec = FIELD(const uint8_t *, en, EN_RECORD))) return 0;
    p = cached(en, FIELD(uint8_t, en, EN_AREA_NOW), FIELD(uint8_t, en, EN_NEXT));
    if (!p || !p->e || p->e[AR_WAY] != WAY_DIG_AT || !(r = walk_rec(p->e)) || !(x = r[8])) return 0;
    tag = (r + AW_HEAD + x * AW_STEP)[17];
    for (j = (int)x - 1; j > 0; j--) {
        uint32_t t = (r + AW_HEAD + (uint32_t)j * AW_STEP)[17];
        if (!t || t == tag) break;
    }
    st = r + AW_HEAD + (uint32_t)j * AW_STEP;
    FIELD(float, en, EN_ANGLE_TO) = spots4u_atan2_deg(FIELD(float, st, 0) - FIELD(float, rec, REC_POS_X),
                                                      FIELD(float, st, 8) - FIELD(float, rec, REC_POS_X + 8)) *
                                    0.017453292f;
    if (log_ok())
        logf("area4u: em %x area %u -> %u digs toward 4U's route step %d", p->id, p->from, p->to, j);
    return 0;
}

/* types 5 / 6 after the transfer, before the landing (0x95fb0, r4 = the enemy): GU lands it from above at 4U's point
 * (kind 16); it faces 4U's arrival direction (S: the landing does not turn; GU has no way to skip the landing) */
int area4u_leap_yaw_c(uint32_t *regs)
{
    uint32_t en = regs[R4];
    const uint8_t *e, *rec;
    if (!en || !(e = arrived(en)) || FIELD(uint16_t, e, AR_YAW) == YAW_NONE ||
        !(rec = FIELD(const uint8_t *, en, EN_RECORD)))
        return 0;
    FIELD(uint32_t, rec, REC_YAW) = FIELD(uint16_t, e, AR_YAW);
    return 0;
}

/* 4U's own points by number (Nachtrag 6, 2026-12-16; tools/leave4u.py own_point_section; C unless marked). 4U's
 * `01 00 05 08 n` targets the class's own point n of the area it is in (0x689f7c, emd word 18: position, and the
 * extras' radius); GU's same op (0x862cc -> 0xc6e14 kind 5 sub 8 -> 0xb3d5c(enemy, n, out, area, key 127)) looks n up
 * in the monster's area_patrol records (0x69e664 (records, map, area, n, key)), which hold GU's points, not 4U's (a
 * miss: its own position, radius 300, 0xb3e04). A 4U script a port's table carries in GU's language (its arrival
 * g20 s0, tools/ai4u.py arrival_g20) names such a point as n | 0x80 (GU's records hold no point past 127, S: GU's own
 * tables name points 0..0x3f); this hook @0xb3dc0 (0xb3d5c's bl 0x69e664: r4 = enemy, r2 = area, [sp] = n) answers
 * it from the port's section OP4U: u32 n, n x {u16 em_id, u8 where, u8 area, u8 count, 3 pad} + count x {f32 x, y,
 * z, radius} (8 B + 16 B each), as a record GU's "found" path 0xb3dcc reads (+0x10 xyz, +0x20 radius). Not found:
 * logged, GU's lookup runs (its miss path). Multiplayer: 0xb3d5c is reached from the AI interpreter's setTarget
 * (controlling machine only, 0x82538); the target travels as GU's own targets do. */
#define OWN4U_FLAG    0x80u
#define OP_ENTRY      8
#define OP_POINT      16
static uint32_t s_pointrec[4][10];                  /* the answered records (+0x10 xyz, +0x20 radius), a small ring */
static uint32_t s_pointrec_next;

int area4u_point_c(uint32_t *regs)
{
    uint32_t en = regs[R4], n = regs[SP0] & 0xffu, area = regs[R2] & 0xffu, size, id, where;
    if (!en || !(n & OWN4U_FLAG)) return 0;
    n &= ~OWN4U_FLAG;
    id = FIELD(uint16_t, en, EN_ID);
    where = where_now(en);
    for (int m = 0; m < PORT_DATA_N; m++)
        for (int nth = 0; ; nth++) {
            const uint8_t *sec = port_section(m, "OP4U", nth, &size), *e, *end;
            uint32_t cnt;
            if (!sec) break;
            cnt = size >= 4 ? PORT_U32(sec, 0) : 0;
            e = sec + 4;
            end = sec + size;
            for (uint32_t i = 0; i < cnt && e + OP_ENTRY <= end; i++) {
                const uint8_t *pts = e + OP_ENTRY;
                if (pts + e[4] * OP_POINT > end) break;
                if (FIELD(uint16_t, e, 0) == id && e[2] == where && e[3] == area && n < e[4]) {
                    uint32_t *r = s_pointrec[s_pointrec_next++ % 4];
                    const uint8_t *p = pts + n * OP_POINT;
                    r[4] = FIELD(uint32_t, p, 0);
                    r[5] = FIELD(uint32_t, p, 4);
                    r[6] = FIELD(uint32_t, p, 8);
                    r[8] = FIELD(uint32_t, p, 12);
                    regs[R0] = (uint32_t)(uintptr_t)r;
                    if (log_ok())
                        logf("area4u: em %x area %u: 4U's own point %u as the target (OP4U)", id, area, n);
                    return 1;
                }
                e = pts + e[4] * OP_POINT;
            }
        }
    if (log_ok())
        logf("area4u: em %x area %u: 4U's own point %u is in no OP4U record: GU's lookup (it misses: its own "
             "position)", id, area, n);
    return 0;
}
