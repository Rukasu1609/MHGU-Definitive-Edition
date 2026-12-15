/* ems049_fx.c: Delex's motion effects on the sand surface (2026-12-13, test 10: "the sand effects while swimming are
 * missing"). C = read in code, S = strong, G = guess; 4U = MH4U v1.1, GU = MHGU 1.4 (all through MAIN / FN).
 *
 * What 4U does (C): Delex's own code posts no effect (its handlers' calls, 0x8702c4..0x877dc4, hold no effect post
 * and no indirect call but vt+0x164; notes/plan.md 2026-12-13 "Effects"). Every Delex effect is a motion event of its
 * LMT event group 2 -> MEF em062_0, posted by 4U's motion-effect queue 0x391b50. Records 0..12 carry the ground flag
 * (MEF bit 1): 4U puts such an effect every frame at x, z = the record's joint (-1: the monster's place) + the record
 * offset turned with the monster, y = the monster's ground (0xc4838c, porting guide "Ground records on a joint have
 * no GU tail"; MEF -> effect flags 0x392130), and keeps the EFL elements whose ground word meets (2 << kind) | 1 of
 * the ground under it (0x391b50 -> 0xc09908, rule 0x800000 -> 5, 0x200 -> 3, 6 -> 1, 0x1040 -> 2, 8 -> 4, else 0).
 * Swim motions that post them (efl4u2gu.lmt_events on em062_0 / _2 / _3): 0x001 (6/32 spawn, 6/5) id 12, 0x007 (6/0)
 * id 8, 0x005 (6/6) id 6, 0x008 (6/7) id 2, 0x00c (6/5) id 1; the long swim 0x009 (6/9) posts nothing in 4U either.
 *
 * Why they were not seen (S): the arc's records kept GU's tail at their joint / the monster's place, and a swimming
 * Delex has its body and joints under the sand: the splash was posted under the surface. Not proven by a log of the
 * old build (it logged no effect post); the log lines below show where each post lands now.
 *
 * Built (Stygian Zinogre's way, monsters/4u/stygian_zinogre/module/em057_01_efx.c k_gjoint, tested there in issue #8):
 * the builder gives these 13 records GU's world tail with no joint, offset or rotation (build_delex_arc.py effects,
 * spec `world`, asserted against this table); the PSL post (GU 0x70028, Stygian's entry hook em057_01_psl calls
 * dlx_psl_c first) posts them itself through GU's point post 0x53b500 at 4U's point, turned as 4U, with the ground
 * set, and dlx_fx_frame (slot 119, every frame) moves them as 4U does. Every other Delex PSL post keeps GU's path
 * and only gets the ground set (as 4U's motion posts). The offset turns Ry(yaw) Rx(pitch) Rz(roll) and the rotation
 * is the monster's angles + the record's (Stygian's reading, S: the owner matrix's order is not read).
 * Not ported (logged nowhere, listed in plan.md): MEF flag 0x20 (4U scales by the monster's size; a set-list Delex has
 * GU's size 1.0, G), flag 0x200000 of record 6 (meaning not read), the local-space flag of record 5 and its repeat
 * interval (slot mode 2; record 5 is the charge 7/5's, not a swim).
 * Record 12 (delex 0.5.2, 2026-12-14, the user): its MEF byte 0 = 1 (C): 4U's queue 0x391a60 posts it only while bit
 * 1 of this+0xca8 is set that frame, i.e. in the actions whose handler sets it every frame (C, the 4U addresses of the
 * ported handlers, matching tools/gate4u.py's "always"): 0x874148 = 6/2 6/14 6/16 6/19 6/24 6/25 6/27, 0x875310 =
 * 6/15 6/22, 0x875be4 = 6/26, 0x876adc = 6/41. The spawn 6/32 (0x8751dc..0x8752f8) and 6/5 (0x8748d4) have no store to
 * +0xca8 (C): in 4U no sand splash comes from record 12 when a Delex appears. GU's PSL plays it in every motion 0x001;
 * dlx_psl_c now gates it by that action list (k_bit1; stateless, S: GU's EN_MOVECLASS for this class not read).
 * Multiplayer: each machine plays its own Delex's motions and posts their effects, as GU's PSL player: nothing to
 * ship. Logs: "delex: sand post", "delex: ground word", "delex: record 12 skipped" (bounded). */
#include <stdint.h>
#include "game.h"
#include "util.h"
#include "ems049.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR };

typedef void *(*unitEfxPost_t)(void *unit, void *pel, uint32_t mode, uint32_t id, void *req, void *tied);
#define unitEfxPost   FN(unitEfxPost_t, 0x53b500)   /* GU's point post (Stygian sz_efx_world, C there) */
typedef void (*efx_req_t)(void *req);
#define efx_req_ctor  FN(efx_req_t, 0x40b10)
#define efx_req_dtor  FN(efx_req_t, 0x40b50)
typedef void (*efx_set_pos_t)(void *eff, const float *pos, int32_t k);
#define efx_set_pos   FN(efx_set_pos_t, 0x32a45c)   /* writes the node's position (em057_01_efx.c) */
typedef void (*efx_set_rot_t)(void *xf, const float *rot);
#define efx_set_rot   FN(efx_set_rot_t, 0x8a7dc4)   /* node rotation (x, y, z) in radians (em057_01_efx.c) */
typedef float (*groundRay_t)(void *mgr, const float *from, const float *to, uint32_t area, uint8_t *hit, void *out,
                             uint32_t mask);
#define groundRay     FN(groundRay_t, 0x183ad0)     /* [0x2bad24] (seltas_fx.c, berserk_fx.c) */
#define COLL_MGR      (*(void **)MAIN(0x21270e0))

#define PEL_U_OBJ     0xb624   /* the monster's PEL u */
#define PEL_SE_OBJ    0xb628   /* its PEL-tied sounds */
#define REQ_SIZE      0x100u
#define REQ_FIELDS    0x14     /* body field-override bits: 1 rotation (degrees, +0x30), 19 ground set (+0x6c) */
#define REQ_ROT       0x30
#define REQ_GROUND    0x6c
#define REQ_FLAGS     0x1c     /* bit 0: world position (+0xc0) */
#define REQ_POS       0xc0
#define EFX_NODE      0x150    /* transform node */
#define PSL_KIND      0x44     /* PSL entry data: u16 id[32] at +4, u32 kind[32] at +0x44 (efl4u2gu build_psl) */
#define KIND_PEL_U    4
#define REC_GROUND_Y  0x5b4    /* the monster's ground height [4U W+0x624] */
#define EN_AREA       0x1054

/* MEF em062_0's records with the ground flag, in MEF order {id, MEF flags, joint (-1 = its place), offset x y z,
 * rotation x y z in degrees}; tools/build_delex_arc.py asserts this table against 4U's file every build */
static const struct dlx_ground {
    uint16_t id;
    uint32_t flags;
    int16_t joint, off[3], rot[3];
} k_ground[] = {
    {0, 0x226, -1, {0, 0, 280}, {10, 0, 0}},
    {1, 0x226, 1, {20, 0, -30}, {0, 0, 0}},
    {2, 0x226, -1, {0, 0, -80}, {0, 0, 0}},
    {3, 0x222, -1, {0, 0, 0}, {0, 0, 0}},
    {4, 0x226, 100, {0, 0, 0}, {0, 0, 0}},
    {5, 0x227, -1, {0, 0, 100}, {5, 0, 0}},
    {6, 0x200226, -1, {0, 0, 50}, {0, 0, 0}},
    {7, 0x226, 1, {0, 0, 100}, {10, 0, 0}},
    {8, 0x226, 1, {0, 0, -30}, {0, 0, 0}},
    {9, 0x226, 1, {0, 0, -120}, {0, 0, 0}},
    {10, 0x226, 1, {0, 0, -120}, {0, 0, 0}},
    {11, 0x226, 1, {0, 0, 100}, {20, 0, 0}},
    {12, 0x226, 1, {0, 0, 100}, {10, 0, 0}},
};
#define N_GROUND (sizeof k_ground / sizeof k_ground[0])

/* record 12's 4U gate (header): the actions whose 4U handler sets bit 1 of this+0xca8 every frame (C) */
#define REC_B0_1      12u
static const uint8_t k_bit1[][2] = { {6, 2}, {6, 14}, {6, 15}, {6, 16}, {6, 19}, {6, 22}, {6, 24}, {6, 25}, {6, 26},
                                     {6, 27}, {6, 41} };

static int dlx_bit1(const void *self)
{
    uint8_t c = FIELD(uint8_t, self, EN_ACT_CAT), n = FIELD(uint8_t, self, EN_ACT_NUM);
    for (uint32_t i = 0; i < sizeof k_bit1 / sizeof k_bit1[0]; i++)
        if (k_bit1[i][0] == c && k_bit1[i][1] == n) return 1;
    return 0;
}

static struct { void *self, *eff; uint32_t row; } s_live[16];   /* full: the effect stays where it was posted */

static int fx_alive(void *eff)                  /* unit state 1 / 2 (dala_efx.c, em057_01_efx.c) */
{
    return eff && (FIELD(uint32_t, eff, 0xc) & 7) - 1 < 2;
}

/* 4U 0xc09908's bit rule on the ground word under the Delex (GU's word through the ray of seltas_fx.c / berserk_fx.c;
 * S that GU's word means what 4U's does) -> the element set (2 << kind) | 1 */
static uint32_t dlx_ground_set(void *self)
{
    static uint32_t s_word = ~0u, s_n;
    const uint8_t *rec = REC(self);
    uint32_t out[16] = { 0 }, w, kind;
    uint8_t hit = 0;
    float gy = FIELD(float, rec, REC_GROUND_Y);
    float from[4] = { FIELD(float, rec, REC_POS_X), gy + 100.0f, FIELD(float, rec, REC_POS_Z), 0.0f };
    float to[4] = { from[0], gy - 300.0f, from[2], 0.0f };
    void *mgr = COLL_MGR;
    if (mgr) groundRay(mgr, from, to, FIELD(uint8_t, self, EN_AREA), &hit, out, 64);
    w = hit ? out[2] : 0;
    if (w & 0x800000) kind = 5;
    else if (w & 0x200) kind = 3;
    else if (w & 6) kind = 1;
    else if (w & 0x1040) kind = 2;
    else kind = (w & 8) ? 4 : 0;
    if (w != s_word && s_n < 24) {
        s_word = w;
        s_n++;
        logf("delex: ground word %x (%s) -> kind %u at %d %d %d, area %u", w, hit ? "hit" : "no ground", kind,
             (int32_t)from[0], (int32_t)gy, (int32_t)from[2], FIELD(uint8_t, self, EN_AREA));
    }
    return (2u << kind) | 1u;
}

/* 4U's point and rotation of ground record `row` (Stygian's gjoint_place): the joint (or the monster's place) + the
 * offset turned Rz(roll) Rx(pitch) Ry(yaw), y = its ground; rotation = its angles + the record's, in radians */
static void dlx_place(void *self, uint32_t row, float *pos, float *rot)
{
    const uint8_t *rec = REC(self);
    const struct dlx_ground *g = &k_ground[row];
    float a[3], s[3], c[3];
    for (int i = 0; i < 3; i++) {
        a[i] = (float)(FIELD(uint32_t, rec, REC_ANGLES + 4 * i) & 0xffff) * 0x1.921fb6p-14f;
        s[i] = sinf_gu(a[i]);
        c[i] = cosf_gu(a[i]);
    }
    float ox = g->off[0], oy = g->off[1], oz = g->off[2];
    float x = ox * c[2] - oy * s[2];                  /* Rz(roll) */
    float y = ox * s[2] + oy * c[2];
    float z = y * s[0] + oz * c[0];                   /* Rx(pitch); its y is the ground's */
    float vx = c[1] * x + s[1] * z, vz = c[1] * z - s[1] * x;   /* Ry(yaw), 4U 0xaad5b0 */
    if (g->joint >= 0) jointPos(self, (uint32_t)g->joint, pos);
    else for (int i = 0; i < 3; i++) pos[i] = FIELD(float, rec, REC_POS_X + 4 * i);
    pos[0] += vx;
    pos[1] = FIELD(float, rec, REC_GROUND_Y);
    pos[2] += vz;
    pos[3] = 0.0f;
    for (int i = 0; i < 3; i++) rot[i] = a[i] + (float)g->rot[i] * 0.017453293f;
    rot[3] = 0.0f;
}

/* the entry of GU's PSL post 0x70028(this, list, PSL entry data, slot, [sp] req), from Stygian's hook
 * (em057_01_psl_c): 1 = a Delex ground record, posted here (regs[R0] = the effect, GU's own post skipped); 0 = GU
 * goes on (a Delex's other records get the ground set in GU's request) */
int dlx_psl_c(uint32_t *regs)
{
    static uint32_t s_n;
    void *self = (void *)regs[R0], *req = (void *)regs[8];
    const uint8_t *data = (const uint8_t *)regs[R2];
    uint32_t slot = regs[R3];
    if (!ems049_is(self)) return 0;
    if (!data || slot >= 32 || FIELD(uint32_t, data, PSL_KIND + 4 * slot) != KIND_PEL_U) return 0;
    uint32_t id = FIELD(uint16_t, data, 4 + 2 * slot), set = dlx_ground_set(self), row;
    for (row = 0; row < N_GROUND && k_ground[row].id != id; row++) {}
    if (row == N_GROUND) {
        if (req) {
            FIELD(uint32_t, req, REQ_FIELDS) |= 0x80000u;
            FIELD(uint32_t, req, REQ_GROUND) = set;
        }
        return 0;
    }
    if (id == REC_B0_1 && !dlx_bit1(self)) {
        static uint32_t s_gated;
        if (++s_gated <= 8)
            logf("delex: record 12 skipped in action %u/%u (4U posts it only in its bit-1 actions)",
                 FIELD(uint8_t, self, EN_ACT_CAT), FIELD(uint8_t, self, EN_ACT_NUM));
        regs[R0] = 0;                               /* GU's own "no effect" result, as Stygian's b0 gate */
        return 1;
    }
    void *eff = 0;
    /* GU's post skips a monster in its death action 12 / 255 (0x70078); the same here */
    if (!(FIELD(uint8_t, self, EN_ACT_CAT) == 12 && FIELD(uint8_t, self, EN_ACT_NUM) == 255)) {
        float p[4] __attribute__((aligned(16))), r[4] __attribute__((aligned(16)));
        uint32_t buf[REQ_SIZE / 4 + 4];
        void *q = (void *)(((uint32_t)buf + 15u) & ~15u);
        dlx_place(self, row, p, r);
        efx_req_ctor(q);
        FIELD(uint32_t, q, REQ_FLAGS) |= 1u;
        for (int i = 0; i < 4; i++) FIELD(float, q, REQ_POS + 4 * i) = p[i];
        FIELD(uint32_t, q, REQ_FIELDS) |= 2u | 0x80000u;
        for (int i = 0; i < 3; i++) FIELD(float, q, REQ_ROT + 4 * i) = r[i] * 57.2957795f;
        FIELD(float, q, REQ_ROT + 12) = 0.0f;
        FIELD(uint32_t, q, REQ_GROUND) = set;
        eff = unitEfxPost(self, FIELD(void *, self, PEL_U_OBJ), regs[R1], id, q, FIELD(void *, self, PEL_SE_OBJ));
        efx_req_dtor(q);
        for (uint32_t i = 0; eff && i < sizeof s_live / sizeof s_live[0]; i++) {
            if (s_live[i].self && fx_alive(s_live[i].eff)) continue;
            s_live[i].self = self;
            s_live[i].eff = eff;
            s_live[i].row = row;
            break;
        }
        if (++s_n <= 80) {
            float jp[4];
            if (k_ground[row].joint >= 0) jointPos(self, (uint32_t)k_ground[row].joint, jp);
            else for (int i = 0; i < 3; i++) jp[i] = FIELD(float, REC(self), REC_POS_X + 4 * i);
            logf("delex: sand post %u (joint %d) action %u/%u motion %x frame %d at %d %d %d (joint y %d, "
                 "the monster at y %d) set %x -> %x", id, k_ground[row].joint, FIELD(uint8_t, self, EN_ACT_CAT),
                 FIELD(uint8_t, self, EN_ACT_NUM), curMotion(self), (int32_t)motionFrame(self), (int32_t)p[0],
                 (int32_t)p[1], (int32_t)p[2], (int32_t)jp[1], (int32_t)FIELD(float, REC(self), REC_POS_X + 4), set,
                 (uint32_t)eff);
        }
    }
    regs[R0] = (uint32_t)eff;
    return 1;
}

/* every frame (slot 119): 4U re-places a ground record's effect each frame (0xc4838c); GU's live setters as
 * Stygian's em057_01_ground_fx_frame */
void dlx_fx_frame(void *self)
{
    for (uint32_t i = 0; i < sizeof s_live / sizeof s_live[0]; i++) {
        float p[4] __attribute__((aligned(16))), r[4] __attribute__((aligned(16)));
        void *eff = s_live[i].eff, *xf;
        if (s_live[i].self != self) continue;
        if (!fx_alive(eff)) {
            s_live[i].self = s_live[i].eff = 0;
            continue;
        }
        dlx_place(self, s_live[i].row, p, r);
        efx_set_pos(eff, p, 0);
        xf = FIELD(void *, eff, EFX_NODE);
        if (xf) efx_set_rot(xf, r);
    }
}

/* the deleting destructor: this Delex's effects are no longer moved (they play out where they are) */
void dlx_fx_forget(void *self)
{
    for (uint32_t i = 0; i < sizeof s_live / sizeof s_live[0]; i++)
        if (s_live[i].self == self) s_live[i].self = s_live[i].eff = 0;
}
