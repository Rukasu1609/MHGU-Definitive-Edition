/* em011_01.c: Oroshi Kirin (GU Kirin variant 1, ID 0x10b): its own 4U ice effects, posted from code as 4U posts them
 * (log prefix "okport:"). notes/plan.md section 10 / 11. C = read in code / data, S = strong, G = guess.
 * 4U = MH4U v1.1 (uEm034 runs Kirin em 34 and Oroshi em 35), GU = MHGU 1.4 (uEm011_00, variant 1).
 *
 * 4U (C): every em035 EFL is posted from uEm034's code through the flat table 0xef895c group 46 (element -> file:
 * 2 em035_000, 5 em035_003, 6 em035_004, 7 em035_005, 8 em035_006); requests 0xc088d8 / 0xc08698 / 0xc08628 with the
 * ctor 0xc0ca90's defaults (masks -1, offset / rotation 0, scale 1). GU's class keeps the same handlers, frame tests and
 * steps with every post taken out (C, the frame constants read in both). The sites, each ported at its GU twin's
 * entry (the hook reads the step byte GU reads, rec+0x1a1 = 4U W+0x144, and the same frame tests 0xb0a30 = 4U
 * 0x941dbc, so it posts in the frame 4U posts):
 *   1/6 (4U 0x7e8b80, GU 0xd71e54, motion 0x407 in both): step 0 em035_003 on the monster (joint 255), step 1 frame
 *       60 em035_004 on joint 0 (4U em 35 only; Kirin's frames 53 / 60 posts stay GU's own).
 *   per frame (4U slot 48 0x7ed7f0, GU slot 130 0xd710dc): two timers (4U W+0x7940 / +0x7944, ours here):
 *       A while enraged (W+0x530 == 1 = GU 0x8172c) and not in 1/6: at 0 -> 26 frames, em035_004 on joint 0;
 *         calm or in 1/6: A = 0 (so the first post comes at once);
 *       B while calm and not in motion 0x304 / 0x305 / 0x307 / 0x308 / 0x401 / 0x402 / 0x406 / 0x409 / 0x41e /
 *         0x41f (in one of them B = 16): at 0 -> 16 frames, em035_000 on joint 0;
 *       both skipped (no countdown) in action category 11 / 14 or 12/255 (0x94d7a8). Countdown 0xb0709c: t -= this+20
 *       (EN_DT), fires when t <= 0 (then t = 0 before the reset).
 *   the ice actions 7/29, 7/41..44, 7/62 (4U 0x7e9404 r1 = 1, GU 0xd748d4; jump table 0x7ea3a8: 7/27 is r1 = 0 =
 *       Kirin's lightning path, kept GU's) and 7/63 (4U 0x7ea274, GU 0xd758ec); GU's cat-7 dispatcher 0xd75bb0 sends
 *       7/62 to 0xd748d4 with r1 = 1, r2 = 5 as 4U does, and 0xd74a14 starts 7/63 at frame 170 (C; his AI table picks
 *       7/62 since 0.7.1, at quest rank 6 as 4U's g1 s45):
 *       step 1 (r1 = 1): frame 143 the ice attack, frame 30 the live effect em035_005 (0x7ee2b0: on joint 2, kept
 *         at 4U rec+0x54); with r2 != 0 at frame 170: r2 == 5 -> 7/63 (GU's), else step 2 + a new live effect;
 *       step 2: frame 143 the ice attack, frame 150 the live effect finished (0xc470dc);
 *       7/63 step 0: the live effect (an old one finished first), step 1: frame 143 the attack, frame 150 finished.
 *   the ice attack (4U 0x7edf2c): point = position (W+408) + (0, 0, 200) turned by the yaw (W+0x1ac); there 4U posts
 *       the hit object uShell003 108 (0x663c58 -> 0x661c5c type 1: the attack; em011_01_shell.c since 0.5.0) and
 *       em035_006 at that point with the angles W+424 (u16 -> radians) (0xc08628).
 * Effects: PEL u list-2 records of its own PEL em011_01u (tools/build_em011_01_arc.py CODE_FX, ids OK_EFX_*).
 *
 * Its strikes (plan.md 11): 4U Oroshi never posts a group-45 (Kirin) file (C), but it writes the strike request
 * 0x7eaf58 in its own em-35 branches and 4U runs it as ice strikes (uShell039 with em035_001, C). GU writes the same
 * request for variant != 0 (W = this+0xcac0: +0x15 count, +0x16 done, +0x18 / +0x1c timers, +0x20 active; C) and runs
 * it at 0xd707ec, which computes 4U's point of every strike but posts NOTHING on the r1 != 0 path (C, read 2026-12-14:
 * the 0.3.0 note "GU's own shells" was wrong). Since 0.5.0 em011_01_shell.c posts 4U's uShell039 there.
 * Normal Kirin (variant 0) never reaches any of this: every hook tests the full ID.
 *
 * Multiplayer: GU runs these handlers and slot 130 on every machine from the synced action, step and motion (as its
 * own shells); the timers count the same frames from the same rage state on each machine. No random number, no net
 * send (as 4U: its effect requests are local). Hooks: module/build.py em011_01_*. */
#include <stdint.h>
#include "game.h"
#include "util.h"
#include "alloc.h"
#include "port.h"
#include "efx.h"
#include "shell.h"
#include "em011_01.h"         /* OK_EFX_* (PEL u list 2), its shells (em011_01_shell.c) */

enum { R0, R1, R2, R3, R4, R5, R12, LR };

#define REC_STEP     0x1a1    /* u8 handler step [4U W+0x144] (C: GU 0xd71e74 / 0xd748f8 / 0xd75900) */
#define ICE_AHEAD    200.0f   /* 4U 0x7ee180 */
#define AURA_A       26.0f    /* 4U 0x7edc64 */
#define AURA_B       16.0f    /* 4U 0x7edc60 */

typedef int (*ok_frame_t)(void *self, float f);
#define okAtFrame FN(ok_frame_t, 0xb0a30)      /* [0x941dbc] the motion reached frame f this frame */
typedef int (*ok_self_t)(void *self);
#define okRage    FN(ok_self_t, 0x8172c)       /* rec+0x518 == 1 [0x954e48: W+0x530 == 1] (C, em013_06.h) */

#define REC(self)    FIELD(uint8_t *, self, EN_RECORD)

/* 4U 0xaad5b0(v, ang): the xz of v turned by the u16 angle (Stygian's rot_y; GU inlines sinf / cosf) */
static void rot_y_u16(float *v, uint32_t ang)
{
    float a = (float)(ang & 0xffff) * 0x1.921fb6p-14f, s = sinf_gu(a), c = cosf_gu(a), x = v[0], z = v[2];
    v[0] = c * x + s * z;
    v[2] = c * z - s * x;
}

static int is_oroshi(const void *self) { return self && FIELD(uint16_t, self, EN_ID) == OROSHI_KIRIN_EM_ID; }

/* per monster: the two aura timers and the live effect (4U W+0x7940 / +0x7944 / rec+0x54) */
typedef struct { void *self; float ta, tb; void *live; } ok_state;
static ok_state s_ok[4];
static uint32_t s_quest = 0xffffffffu, s_next;

static ok_state *state_of(void *self)
{
    if (port_quest_id() != s_quest) {          /* a new quest: nothing of the last one is kept */
        for (uint32_t i = 0; i < 4; i++) s_ok[i] = (ok_state){0, 0.0f, 0.0f, 0};
        s_quest = port_quest_id();
    }
    for (uint32_t i = 0; i < 4; i++)
        if (s_ok[i].self == self) return &s_ok[i];
    ok_state *s = &s_ok[s_next++ & 3];
    *s = (ok_state){self, 0.0f, 0.0f, 0};
    return s;
}

static int site_log(uint32_t *n, uint32_t max) { return ++*n <= max; }

static void post_self(void *self, uint32_t id, const char *what)
{
    static uint32_t s_n;
    void *e = efx_self(self, id);
    if (site_log(&s_n, 40))
        logf("okport: %s: efx %u -> %x (action %u/%u, area %u)", what, id, (uint32_t)e,
             FIELD(uint8_t, self, EN_ACT_CAT), FIELD(uint8_t, self, EN_ACT_NUM), FIELD(uint8_t, self, 0x1054));
}

/* 4U 0x7edf2c: the hit object uShell003 108 at the point 200 ahead (0x663c58, em011_01_shell.c), em035_006 there turned
 * by the monster's angles (0xc08628), then four sounds (0x312484, area W+0x14c, C): 256 and 261 at the point, 262 at
 * point + 2.5 x the offset, 263 at point + 5 x the offset (the offset = the turned (0, 0, 200): 500 / 1000 ahead) */
static void ice_attack(void *self, uint32_t site)
{
    static uint32_t s_n;
    uint8_t *rec = REC(self);
    float ofs[3] = {0.0f, 0.0f, ICE_AHEAD}, pos[3], rot[3];
    if (!rec) return;
    rot_y_u16(ofs, FIELD(uint32_t, rec, REC_YAW));
    for (int i = 0; i < 3; i++) pos[i] = FIELD(float, rec, REC_POS_X + 4 * i) + ofs[i];
    for (int i = 0; i < 3; i++) rot[i] = (float)(FIELD(uint32_t, rec, REC_ANGLES + 4 * i) & 0xffff) * 0x1.921fb6p-14f;
    uint32_t area = FIELD(uint8_t, self, 0x1054);
    void *hit = ok_burst_post(self, pos, &FIELD(uint32_t, rec, REC_ANGLES), area);   /* 4U 0x7edfec, angles W+424 */
    void *e = efx_world(self, OK_EFX_ICE, pos, rot);
    float p[3] = {pos[0], pos[1], pos[2]};
    shell_snd_pos(self, 256, p, area);                                       /* 4U 0x7ee0b4 */
    shell_snd_pos(self, 261, p, area);                                       /* 0x7ee0e4 */
    for (int i = 0; i < 3; i++) p[i] += 2.5f * ofs[i];
    shell_snd_pos(self, 262, p, area);                                       /* 0x7ee128 */
    for (int i = 0; i < 3; i++) p[i] += 2.5f * ofs[i];
    shell_snd_pos(self, 263, p, area);                                       /* 0x7ee16c */
    if (site_log(&s_n, 40))
        logf("okport: ice attack (4U %x, action %u/%u) at %d %d %d: hit %x, efx %x, sounds 256 / 261 / 262 / 263",
             site, FIELD(uint8_t, self, EN_ACT_CAT), FIELD(uint8_t, self, EN_ACT_NUM), (int32_t)pos[0],
             (int32_t)pos[1], (int32_t)pos[2], (uint32_t)hit, (uint32_t)e);
}

static void live_on(void *self, ok_state *s, int finish_old, const char *what)
{
    if (finish_old && s->live && efx_alive(s->live)) efx_finish(s->live);   /* 4U 0x7ea34c (7/63 only) */
    s->live = efx_self(self, OK_EFX_LIVE);                                   /* 4U 0x7ee2b0(this, 46, 7) */
    static uint32_t s_n;
    if (site_log(&s_n, 40)) logf("okport: live effect on (%s): %x", what, (uint32_t)s->live);
}

static void live_off(ok_state *s)
{
    if (s->live && efx_alive(s->live)) efx_finish(s->live);                 /* 4U 0xc470dc */
    s->live = 0;
}

/* hook em011_01_rest: GU 1/6 handler 0xd71e54 entry (r0 = this) [4U 0x7e8b80] */
int em011_01_rest_c(uint32_t *regs)
{
    void *self = (void *)regs[R0];
    uint8_t *rec;
    if (!is_oroshi(self) || !(rec = REC(self))) return 0;
    if (FIELD(uint8_t, rec, REC_STEP) == 0) post_self(self, OK_EFX_START, "1/6 start");          /* 4U 7e8cd0 */
    else if (FIELD(uint8_t, rec, REC_STEP) == 1 && okAtFrame(self, 60.0f))
        post_self(self, OK_EFX_BODY, "1/6 frame 60");                                             /* 4U 7e8c40 */
    return 0;
}

/* 4U 0xb0709c: count t down by dt; 1 (and t = 0) once it is at or below 0 */
static int countdown(float *t, float dt)
{
    if (*t > 0.0f) {
        *t -= dt;
        if (*t > 0.0f) return 0;
    }
    *t = 0.0f;
    return 1;
}

static int calm_motion(uint32_t m)    /* 4U 0x7ed9a0..0x7eda08: timer B held at 16 in these motions */
{
    return m == 0x304 || m == 0x305 || m == 0x307 || m == 0x308 || m == 0x401 || m == 0x402 || m == 0x406 ||
           m == 0x409 || m == 0x41e || m == 0x41f;
}

/* hook em011_01_aura: GU slot 130 0xd710dc entry (r0 = this, every frame) [4U slot 48 0x7ed7f0] */
int em011_01_aura_c(uint32_t *regs)
{
    void *self = (void *)regs[R0];
    if (!is_oroshi(self)) return 0;
    ok_patch_hunter_tick(self);                 /* 0.8.0: the frost patch's Snowman, a hunter-side test in 4U */
    ok_state *s = state_of(self);
    /* 0.6.2: GU's EmBase rule (gogmazios port-checklist "Effect handle lifetime", C): a kept effect handle is polled
     * every frame and dropped once its unit is dead, so live_on / live_off never stop a freed (reused) unit. 0.6.1
     * crashed in 0x32a400 on such a handle (the patch shell's, same bug; study-kirin-crash.md) */
    if (s->live && !efx_alive(s->live)) s->live = 0;
    uint8_t cat = FIELD(uint8_t, self, EN_ACT_CAT), num = FIELD(uint8_t, self, EN_ACT_NUM);
    int rage = okRage(self) != 0, in_rest = cat == 1 && num == 6;
    int timer_a = rage && !in_rest, timer_b = 1;
    float dt = FIELD(float, self, EN_DT);
    if (!timer_a) s->ta = 0.0f;
    if (calm_motion(curMotion(self))) { s->tb = AURA_B; timer_b = 0; }
    if (cat == 11 || cat == 14 || (cat == 12 && num == 255)) return 0;      /* 0x94d7a8 */
    if (timer_a && countdown(&s->ta, dt)) {
        s->ta = AURA_A;
        post_self(self, OK_EFX_BODY, "aura (enraged)");
    }
    if (!rage && timer_b && countdown(&s->tb, dt)) {
        s->tb = AURA_B;
        post_self(self, OK_EFX_CALM, "aura (calm)");
    }
    return 0;
}

/* hook em011_01_efx: GU uEm011_00 slot 116 0xd76f94 entry (r0 = this, r1 = id, r2 = request; returns the effect or 0).
 * 0.6.3 (study-kirin-behaviour.md 1, C): GU slot 130 0xd710dc (whose entry em011_01_aura hooks, returning 0, so GU's
 * body runs on) posts GU Kirin's lightning aura through this slot with no variant test: 1001 every 40 frames while
 * calm (d713e4), 1002 every 40 / 1003 every 45 frames while enraged and not in 1/6 (d71244 / d712d0); slot 116 maps
 * id >= 1000 through table 0x16a358c (1001 -> 0, 1002 -> 61, 1003 -> 60) to PEL u list-2 records em011_00_003 /
 * _005 / _004 = GU Kirin's lightning (blue arcs; _005 also a Polyline). 4U Oroshi posts no Kirin (group-45) effect at
 * all, only its ice (C, plan.md 10 / 11; its aura = em011_01_aura's 3501 / 3502). These are the only slot-116 calls in
 * the class (C). Answer 0 = GU's own "no record" result (its callers keep no handle of these posts). Every other id
 * (ours 3500.., ids < 1000) runs GU's function. Effects are local on every machine: nothing to sync. */
int em011_01_efx_c(uint32_t *regs)
{
    void *self = (void *)regs[R0];
    if (!is_oroshi(self)) return 0;
    uint32_t id = regs[R1];
    if (id != 1001u && id != 1002u && id != 1003u) return 0;
    static uint32_t s_n;
    if (site_log(&s_n, 3))
        logf("okport: GU Kirin lightning aura %u not posted (4U Oroshi has none)", id);
    regs[R0] = 0;
    return 1;
}

/* hook em011_01_ice: GU 0xd748d4 entry (r0 = this, r1 = 4U r1, r2 = 4U r2) [4U 0x7e9404] */
int em011_01_ice_c(uint32_t *regs)
{
    void *self = (void *)regs[R0];
    uint8_t *rec;
    if (!is_oroshi(self) || !(rec = REC(self))) return 0;
    ok_state *s = state_of(self);
    uint32_t step = FIELD(uint8_t, rec, REC_STEP), ice = regs[R1], sub = regs[R2];
    if (step == 1 && ice) {
        if (okAtFrame(self, 143.0f)) ice_attack(self, 0x7e95ac);
        if (okAtFrame(self, 30.0f)) live_on(self, s, 0, "step 1 frame 30");                    /* 4U 7e95d4 */
        if (sub && sub != 5 && okAtFrame(self, 170.0f)) live_on(self, s, 0, "step 2 start");     /* 4U 7e98f0 */
    } else if (step == 2) {
        if (okAtFrame(self, 143.0f)) ice_attack(self, 0x7e94c0);
        if (okAtFrame(self, 150.0f)) live_off(s);                                                /* 4U 7e94ec */
    }
    return 0;
}

/* hook em011_01_ice63: GU 0xd758ec entry (r0 = this) [4U 0x7ea274, 7/63] */
int em011_01_ice63_c(uint32_t *regs)
{
    void *self = (void *)regs[R0];
    uint8_t *rec;
    if (!is_oroshi(self) || !(rec = REC(self))) return 0;
    ok_state *s = state_of(self);
    uint32_t step = FIELD(uint8_t, rec, REC_STEP);
    if (step == 0) live_on(self, s, 1, "7/63 start");                                            /* 4U 7ea370 */
    else if (step == 1) {
        if (okAtFrame(self, 143.0f)) ice_attack(self, 0x7ea2c0);
        if (okAtFrame(self, 150.0f)) live_off(s);                                                /* 4U 7ea2e8 */
    }
    return 0;
}
