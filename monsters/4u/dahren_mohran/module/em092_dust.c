/* em092_dust.c: 4U's sand dust at the hunter during the rope pull-back and the deck fall (2026-12-14 night, the user:
 * "the dust at the pull is dark; in 4U it is pale sand"). C = read in code / data, S = strong, G = guess.
 *
 * 4U (C): the hunter's motion effects are LMT event group 2 -> his MEF effect\mef\pl\pl_qe (0x391b50). On the rope
 *   motions co_2 100..103 (4U 0x264..0x267): record 6 (qe007_000) at frame 20 and 5 (cm007_002) at 54 of 100; 53
 *   (qe007_005, offset (0, 0, 40), rotation (0, 180, 0), scale 1.2, slot mode 2 = every 26 frames, 0x390bc4) over 70..297
 *   of 100, 0..245 of 101, 0..71 of 102 (rope_em092.py reads them). On the deck motions co_0 100 / 101 (deck_em092.py
 *   reads them): record 7 (qe007_000, scale 1.6) at 1 of 100 and 36 of 101, 11 (qe007_005) at 32 of 100. Every one is
 *   joint 0 with flags 0x206: on the ground under the joint (bit 1), body rotation (bit 4). The deck code 0xb49d3c /
 *   0xb4a210 itself posts no effect (every call classified, notes/plan.md "Ship fight"); its other motions co_2 51 and
 *   co_1 7 are GU's own and keep GU's own PSL. 4U's dust takes the stage's area colour: m06a01d-col soil (207, 185, 142)
 *   = pale sand.
 * Until now: em092_rope.psl / em092_deck.psl posted GU's common hunter dust 206 / 207 / 208 at those frames; GU tints
 *   them with its own table for the Fortress alias (dark stone). A hunter PSL slot cannot name Dah'ren's records: GU's
 *   hunter post 0x2ae6b0 (hunter vtable slot 75) resolves kind 1 -> hunter +0x1358, 2 -> +0x3304, 5 -> +0x330c, all the
 *   hunter's own PELs, other kinds post nothing (C). So the two PSLs now carry no posts (GU's slots stay as GU has them)
 *   and this file posts 4U's files from Dah'ren's arc (build_em092_arc.py HUNTER_DUST: converted with the ship area's
 *   soil and 4U's Intensity, world records), at the same motion frames, the way the gong ring is posted (owner = the
 *   live Dah'ren, dah_walk_owner).
 * Place (4U's ground flag, the Delex / Berserk way): x, z = the hunter's joint 0 (jointPos, as em092_ropeline.c) + the
 *   record offset turned by his yaw, y = the ground under it (GU ray 0x183ad0 mask 64, Stygian's em057_01_mv_d.c), the
 *   rotation = his yaw + the record's, the record's scale in the request (GU req+0x14 bit 30 / +0x40, berserk_shell.c),
 *   the ground set by 4U 0xc09908's bit rule on the ray's word (req bit 19 / +0x6c, ems049_fx.c; S that GU's word means
 *   4U's). Motion and frame: GU 0x53a058 (layer-0 id, bank x 1000 + index through the hunter's vt+0xc0 0x27c6d4, C) and
 *   the layer-0 frame +0x500 (em092_rope.c H_MOT_FRAME); a post fires when the frame passes it, as GU's PSL player.
 * Sync: purely visual. Every machine posts for each hunter copy from the motion GU's action message plays there, as
 *   GU's PSL player and 4U do. No address range, no new net data. Without a live Dah'ren nothing is posted (logged).
 * Log: "dust: ...". */
#include "game.h"
#include "util.h"
#include "port.h"
#include "em092.h"
#include "em092_shell.h"   /* DAH_EFX_DUST_* */

#define G_PLAYERS     0x1885b58u
#define H_POS         0x40u
#define H_YAW         0xfecu
#define H_AREA        0x1054u
#define H_MOT_FRAME   0x500u        /* layer-0 frame (em092_rope.c) */
#define plMotionId    FN(uint32_t (*)(void *), 0x53a058)   /* 0xffff = none */
typedef float (*groundRay_t)(void *mgr, const float *from, const float *to, uint32_t area, uint8_t *hit, void *out,
                             uint32_t mask);
#define groundRay     FN(groundRay_t, 0x183ad0)
#define COLL_MGR      (*(void **)MAIN(0x21270e0))
typedef void *(*unit_efx_post_t)(void *unit, void *pel, uint32_t mode, uint32_t id, void *req, void *tied);
#define unitEfxPost   FN(unit_efx_post_t, 0x53b500)
#define efxReqCtor    FN(void (*)(void *), 0x40b10)
#define efxReqDtor    FN(void (*)(void *), 0x40b50)
#define EN_PEL_U      0xb624u
#define EN_PEL_SE     0xb628u
#define REQ_FIELDS    0x14u
#define REQ_FLAGS     0x1cu         /* bit 0: world position */
#define REQ_ROT       0x30u         /* degrees, field bit 1 */
#define REQ_SCALE     0x40u         /* field bit 30 */
#define REQ_GROUND    0x6cu         /* field bit 19 */
#define REQ_POS       0xc0u
#define BIT_ROT       2u
#define BIT_GROUND    0x80000u
#define BIT_SCALE     0x40000000u

/* {4U MEF id, Dah'ren PEL id, GU motion (bank x 1000 + index), first frame, last frame (= first: one post), every,
 *  offset z, rotation y in degrees, scale} (build_em092_arc.py asserts the MEF / PEL pairs) */
static const struct dust {
    uint16_t mef;
    uint16_t id;
    uint16_t mot;
    uint16_t first, last, every;
    float z, rot, scale;
} k_dust[] = {
    {6, 4627u, 2100, 20, 20, 1, 0.0f, 0.0f, 1.0f},        /* rope lie (co_2 100) */
    {5, 4628u, 2100, 54, 54, 1, 0.0f, 0.0f, 1.0f},
    {53, 4629u, 2100, 70, 297, 26, 40.0f, 180.0f, 1.2f},
    {53, 4629u, 2101, 0, 245, 26, 40.0f, 180.0f, 1.2f},   /* pull end (co_2 101; our rope never plays it: 4U's link
                                                              to the climb comes first, em092_rope.c) */
    {53, 4629u, 2102, 0, 71, 26, 40.0f, 180.0f, 1.2f},    /* pull (co_2 102) */
    {7, 4630u, 100, 1, 1, 1, 0.0f, 0.0f, 1.6f},           /* deck fall (co_0 100) */
    {11, 4631u, 100, 32, 32, 1, 0.0f, 0.0f, 1.0f},
    {7, 4630u, 101, 36, 36, 1, 0.0f, 0.0f, 1.6f},         /* deck hold (co_0 101) */
};
#define N_DUST (sizeof k_dust / sizeof k_dust[0])

static struct { void *pl; uint32_t mot; float frame; } s_h[4];
static uint32_t s_run, s_logs, s_nolog;

/* 4U 0xc09908's bit rule on the ground word under the point (ems049_fx.c dlx_ground_set) -> (2 << kind) | 1; y out */
static uint32_t ground_at(float *p, uint32_t area)
{
    static uint32_t s_word = ~0u, s_n;
    uint32_t out[16] = {0}, w, kind;
    uint8_t hit = 0;
    float from[4] = {p[0], p[1] + 300.0f, p[2], 0.0f}, to[4] = {p[0], p[1] - 500.0f, p[2], 0.0f}, y = p[1];
    void *mgr = COLL_MGR;
    if (mgr) y = groundRay(mgr, from, to, area, &hit, out, 64);
    if (hit) p[1] = y;
    w = hit ? out[2] : 0;
    if (w & 0x800000) kind = 5;
    else if (w & 0x200) kind = 3;
    else if (w & 6) kind = 1;
    else if (w & 0x1040) kind = 2;
    else kind = (w & 8) ? 4 : 0;
    if (w != s_word && s_n < 16) {
        s_word = w;
        s_n++;
        logf("dust: ground word %x (%s) -> kind %u at %d %d %d, area %u", w, hit ? "hit" : "no ground", kind,
             (int32_t)p[0], (int32_t)p[1], (int32_t)p[2], area);
    }
    return (2u << kind) | 1u;
}

static void post(void *owner, void *pl, const struct dust *d, uint32_t mot, float frame)
{
    uint32_t buf[0x100 / 4 + 4];
    void *req = (void *)(((uint32_t)buf + 15u) & ~15u);
    if (FIELD(uint8_t, owner, EN_ACT_CAT) == 12 && FIELD(uint8_t, owner, EN_ACT_NUM) == 255) return;   /* efx_world */
    float j[4], a = (float)(FIELD(uint32_t, pl, H_YAW) & 0xffffu) * (6.2831853f / 65536.0f);
    jointPos(pl, 0, j);                                           /* 4U: joint 0 */
    float pos[3] = {j[0] + d->z * sinf_gu(a), j[1], j[2] + d->z * cosf_gu(a)};
    uint32_t set = ground_at(pos, FIELD(uint8_t, pl, H_AREA));
    efxReqCtor(req);
    FIELD(uint32_t, req, REQ_FLAGS) |= 1u;
    for (int i = 0; i < 3; i++) FIELD(float, req, REQ_POS + 4 * i) = pos[i];
    FIELD(float, req, REQ_POS + 12) = 0.0f;
    FIELD(uint32_t, req, REQ_FIELDS) |= BIT_ROT | BIT_SCALE | BIT_GROUND;
    FIELD(float, req, REQ_ROT) = 0.0f;
    FIELD(float, req, REQ_ROT + 4) = a * 57.2957795f + d->rot;
    FIELD(float, req, REQ_ROT + 8) = 0.0f;
    FIELD(float, req, REQ_ROT + 12) = 0.0f;
    for (int i = 0; i < 3; i++) FIELD(float, req, REQ_SCALE + 4 * i) = d->scale;
    FIELD(float, req, REQ_SCALE + 12) = 0.0f;
    FIELD(uint32_t, req, REQ_GROUND) = set;
    void *eff = unitEfxPost(owner, FIELD(void *, owner, EN_PEL_U), 2u, d->id, req, FIELD(void *, owner, EN_PEL_SE));
    efxReqDtor(req);
    if (++s_logs <= 40)
        logf("dust: hunter %x motion %u frame %d: 4U MEF %u -> PEL %u at %d %d %d, yaw %d deg + %d, scale %d/100, set %x "
             "-> %x", (uint32_t)(uintptr_t)pl, mot, (int32_t)frame, d->mef, d->id, (int32_t)pos[0], (int32_t)pos[1],
             (int32_t)pos[2], (int32_t)(a * 57.2957795f), (int32_t)d->rot, (int32_t)(d->scale * 100.0f), set,
             (uint32_t)(uintptr_t)eff);
}

/* per frame on the Great Desert (em092_gong.c dah_gong_tick, every machine): every hunter copy's rope / deck motion */
void dah_dust_tick(void)
{
    uint32_t mgr = *(uint32_t *)MAIN(G_PLAYERS), r = port_quest_run();
    if (r != s_run) {
        s_run = r;
        for (int k = 0; k < 4; k++) s_h[k].pl = 0;
    }
    if (!mgr) return;
    for (uint32_t k = 0; k < 4; k++) {
        void *pl = FIELD(void *, mgr, 0x1c + 4 * k);
        if (!pl) { s_h[k].pl = 0; continue; }
        uint32_t mot = plMotionId(pl);
        float f = FIELD(float, pl, H_MOT_FRAME), prev = s_h[k].frame;
        if (s_h[k].pl != pl || s_h[k].mot != mot || f < prev) prev = -1.0f;   /* new motion (or restart): from its start */
        s_h[k].pl = pl;
        s_h[k].mot = mot;
        s_h[k].frame = f;
        for (uint32_t i = 0; i < N_DUST; i++) {
            const struct dust *d = &k_dust[i];
            if (d->mot != mot) continue;
            for (uint32_t t = d->first; t <= d->last; t += d->every) {
                if (!((float)t > prev && (float)t <= f)) continue;
                void *owner = dah_walk_owner();
                if (!owner) {
                    if (++s_nolog <= 8) logf("dust: hunter %x motion %u frame %u: no live Dah'ren, 4U MEF %u not posted",
                                             (uint32_t)(uintptr_t)pl, mot, t, d->mef);
                    continue;
                }
                post(owner, pl, d, mot, f);
            }
        }
    }
}
