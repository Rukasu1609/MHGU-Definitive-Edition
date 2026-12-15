/* em092_ropeline.c: the rope line of the Great Desert's pull-back (the band from a lying / pulled / climbing hunter to
 * the ship's stern; notes/plan.md "Ship fight" D, the user: "nach mh4u Vorlage", 2026-12-14). C = read in code, S =
 * strong, G = guess.
 *
 * 4U (C, 0x3281c8, called for every hunter from the effect controller 0x328100; read whole 2026-12-14):
 * - gate: stage 6 / 14 / 21 (6 = the Great Desert) and the hunter's motion 0x264..0x267 (lie, pull end, pull, climb;
 *   not the sink 0x106); in any other motion the model is killed (vt+0x40) and forgotten.
 * - made once: sMhEffect 0xc0a32c {area = the hunter's W+0x9, kind 1, index 0} = effect\base\qe\qe000\qe000_000,
 *   rotation order u16 +0x38 = 4, group words +0x108..+0x144 cleared and +0x10c |= 4 = mesh group 34 alone.
 * - every frame: +0x40 = the hunter's joint 0 world position (w 0); end point (slot W+0x33 1 / 3: +137, else -137,
 *   45, 1923); scale +0x60 = (1, 1, distance x 0.001); angles (atan2(-dy, horizontal length), atan2(dx, dz), 0)
 *   through 0x6d4708 (the euler setter).
 * GU (C unless marked): the model ships alone as romfs mhgu_de\em092_rope_line.mod (+ .mrl, textures; tools/
 *   ropeline_em092.py, mesh 34 only: no group mask needed) and is loaded by path through sResource vt[0x30] with
 *   rModel's DTI 0x21251c8 (its ctor 0xb49cd4 names "rModel", the rMotionList pattern of em092_rope.c). The unit is
 *   GU's code-made model as em092_gong.c / em089_tarhunter.c make it (uShellSt008 0x498c28's recipe: uBaseModel
 *   0x88e6dc(1136, 16) + ctor 0x88e71c, sUnit line 19 mask 0x200000, setModel vt+0x58; 4U's own line 20 / sMhEffect
 *   class has no GU twin traced: S). Scale +0x60 / +0x64 / +0x68 is read by GU's world matrix 0x8a8448 (C), written
 *   so by GU 0x2b47c; the euler setter 0x8a7dc4 (4U 0x6d4708's twin, its order from u16 +0x38, C) writes the angles;
 *   vt+0x4c / +0x50 rebuild the matrices (GU's code-made models are static). Drawn while the local player is in area 1
 *   (the draw bit +0xc bit 11, em092_gong.c bachi_draw's rule).
 * Port twin of 4U's motion test: the hunter in our rope action (kind 1, action 386, em092_rope.c) at step lie / pull /
 *   pull end / climb, the steps that play 4U's motions 0x264..0x267 (S: the same moment, not the motion word).
 * Sync: purely visual, from each hunter's own rope action, which GU's action message already carries to every machine
 *   (4U draws every hunter's rope the same way). No new net data. Log: "rope line: ...". */
#include "game.h"
#include "util.h"
#include "port.h"
#include "em092.h"

#define LINE_PATH     "mhgu_de\\em092_rope_line"
#define DTI_RMODEL    0x21251c8u    /* rModel (DTI ctor 0xb49cd4, C) */
#define RES_MGR       0x2126a64u
#define UNIT_MGR      (*(void **)MAIN(0x2126f48))
#define MODEL_LINE    19u           /* uShellSt008 0x498c48 (em092_gong.c) */
#define MODEL_MASK    0x200000ull
#define modelAlloc    FN(void *(*)(uint32_t, uint32_t), 0x88e6dc)
#define modelCtor     FN(void (*)(void *), 0x88e71c)
#define unitAdd       FN(void (*)(void *, uint32_t, void *, uint64_t), 0xc067ec)
#define eulerSet      FN(void (*)(void *, const float *), 0x8a7dc4)   /* 4U 0x6d4708 (C) */
#define playerArea    FN(uint32_t (*)(void), 0x4971c)
#define VT(o, off)    ((*(uint32_t **)(o))[(off) / 4])
#define M_FLAGS       0xcu
#define M_DRAWN       (1u << 11)
#define M_ORDER       0x38u         /* u16 rotation order (0x8a7dc4 reads it) */
#define M_POS         0x40u
#define M_SCALE       0x60u

#define G_PLAYERS     0x1885b58u
#define H_STEP        0x5u
#define H_KIND        0x2506u
#define H_ACT         0x250au
#define ROPE_ACT      386u          /* em092_rope.c */
enum { PH_SINK = 1, PH_LIE, PH_PULL, PH_PULL_END, PH_CLIMB };   /* em092_rope.c */

typedef void *(*res_get_t)(void *mgr, void *dti, const char *path, uint32_t mode);
static void *s_res;
static uint8_t s_tried;
static uint32_t s_run, s_logs, s_tick;
static void *s_unit[4], *s_pl[4];

static int log_ok(void) { return ++s_logs <= 80; }

static float vsqrt(float x)                                       /* 4U vsqrt.f32 (no libm sqrtf in the module) */
{
    float r;
    __asm__("vsqrt.f32 %0, %1" : "=t"(r) : "t"(x));
    return r;
}
static int alive(uint8_t *m) { return m && (FIELD(uint32_t, m, M_FLAGS) & 7) - 1 <= 1; }

static void *line_res(void)
{
    if (!s_tried) {
        s_tried = 1;
        void *mgr = *(void **)MAIN(RES_MGR);
        res_get_t get = mgr ? (*(res_get_t **)mgr)[0x30 / 4] : 0;
        s_res = get ? get(mgr, (void *)MAIN(DTI_RMODEL), LINE_PATH, 1) : 0;
        logf("rope line: model %s %s (%x)", LINE_PATH, s_res ? "loaded" : "NOT loaded: no rope line",
             (uint32_t)(uintptr_t)s_res);
    }
    return s_res;
}

static void kill(uint32_t k, const char *why)
{
    uint8_t *m = s_unit[k];
    if (alive(m)) ((void (*)(void *))VT(m, 0x40))(m);
    if (m && log_ok()) logf("rope line: slot %u killed (%s)", k, why);
    s_unit[k] = 0;
    s_pl[k] = 0;
}

static uint8_t *make(uint32_t k)
{
    void *res = line_res();
    if (!res || !UNIT_MGR) return 0;
    uint8_t *m = modelAlloc(1136, 16);
    if (!m) return 0;
    modelCtor(m);
    unitAdd(UNIT_MGR, MODEL_LINE, m, MODEL_MASK);
    ((void (*)(void *, void *))VT(m, 0x58))(m, res);              /* setModel takes its own reference; ours stays */
    FIELD(uint32_t, m, M_FLAGS) &= ~(1u << 10);
    FIELD(uint16_t, m, M_ORDER) = 4;                              /* 4U 0x328418 */
    if (log_ok()) logf("rope line: slot %u made (unit %x)", k, (uint32_t)(uintptr_t)m);
    return m;
}

static int shows(void *pl)
{
    if (FIELD(uint16_t, pl, H_KIND) != 1 || FIELD(uint16_t, pl, H_ACT) != ROPE_ACT) return 0;
    uint8_t s = FIELD(uint8_t, pl, H_STEP);
    return s >= PH_LIE && s <= PH_CLIMB;
}

static void pose(uint8_t *m, void *pl, uint32_t k)
{
    float j[4];
    jointPos(pl, 0, j);                                           /* 4U: joint 0 world position */
    FIELD(float, m, M_POS) = j[0];
    FIELD(float, m, M_POS + 4) = j[1];
    FIELD(float, m, M_POS + 8) = j[2];
    FIELD(float, m, M_POS + 12) = 0.0f;
    float ex = (k == 1 || k == 3) ? 137.0f : -137.0f;             /* 4U 0x328318..0x328324 */
    float dx = ex - j[0], dy = 45.0f - j[1], dz = 1923.0f - j[2];
    float h2 = dx * dx + dz * dz, len = vsqrt(h2 + dy * dy);
    FIELD(float, m, M_SCALE) = 1.0f;
    FIELD(float, m, M_SCALE + 4) = 1.0f;
    FIELD(float, m, M_SCALE + 8) = len * 0.001f;
    FIELD(float, m, M_SCALE + 12) = 0.0f;
    float ang[4] = {atan2f_gu(-dy, vsqrt(h2)), atan2f_gu(dx, dz), 0.0f, 0.0f};
    eulerSet(m, ang);
    uint32_t f = FIELD(uint32_t, m, M_FLAGS), vis = playerArea() == 1u;
    FIELD(uint32_t, m, M_FLAGS) = vis ? (f | M_DRAWN) : (f & ~M_DRAWN);
    ((void (*)(void *))VT(m, 0x4c))(m);
    ((void (*)(void *))VT(m, 0x50))(m);
    if ((s_tick % 60u) == 0 && log_ok())
        logf("rope line: slot %u from (%d, %d, %d) to (%d, 45, 1923), length %d, %s", k, (int)j[0], (int)j[1], (int)j[2],
             (int)ex, (int)len, vis ? "shown" : "hidden (player not in area 1)");
}

/* the stage frame on the Great Desert (em092_gong.c dah_gong_tick: every machine, every hunter slot) */
void dah_ropeline_tick(void)
{
    s_tick++;
    uint32_t r = port_quest_run();
    if (r != s_run) {                                             /* a new run: GU's sUnit freed the old units */
        s_run = r;
        for (uint32_t k = 0; k < 4; k++) s_unit[k] = s_pl[k] = 0;
    }
    uint32_t mgr = *(uint32_t *)MAIN(G_PLAYERS);
    for (uint32_t k = 0; k < 4; k++) {
        void *pl = mgr ? FIELD(void *, mgr, 0x1c + 4 * k) : 0;
        if (s_unit[k] && !alive(s_unit[k])) { s_unit[k] = 0; s_pl[k] = 0; }
        if (s_unit[k] && s_pl[k] != pl) kill(k, "the hunter changed");
        if (!pl || !shows(pl)) {
            if (s_unit[k]) kill(k, "not in lie / pull / climb");
            continue;
        }
        if (!s_unit[k]) {
            s_unit[k] = make(k);
            s_pl[k] = pl;
            if (!s_unit[k]) continue;
        }
        pose(s_unit[k], pl, k);
    }
}
