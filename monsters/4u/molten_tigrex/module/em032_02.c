/* em032_02.c: Molten Tigrex (GU Tigrex variant 2, ID 0x220): the 4U class code GU's Tigrex class (uEm032_00) dropped
 * for him. C = read in code, S = strong, G = guess; 4U = MH4U v1.1 uEm011 running em 80, GU = uEm032_00 (vtable
 * 0x17bf818). Everything is gated on the full ID 0x220: Tigrex (0x20), Brute (0x120) and the Apex never enter.
 * Logs: "mtig:" ((7): rage level, Gekkou meter, multipliers, meat rows).
 *
 * Hooks: em032_02_frame (entry of GU slot 132 0xe25530, return 0: GU's function runs on) and em032_02_rock ((6)). Slot 132 runs every frame
 * on every machine (Monoblos' em007_01_mat.c, the same slot of his class); its tail 0xe23764 computes the look word
 * rec+0x5cfc for the next frame (so this frame reads the word of the last one: one frame late, S: invisible).
 *
 * (1) Mesh groups (C, every 4U row of em080's emd, evaluator 0x948378): GU draws through parts states and slot 132
 *     applies none for variant 2 (C: e25530 only branches for variants 0 and 4), so every group with a 4U row is set
 *     here every frame in EN_GROUP_VIS (k_vis; groups without a row stay drawn as they start). After slot 132 (its call
 *     at ae860 in ae42c) GU's ae418 -> 0x6f5a4 applies the base parts state every frame for every variant (0x72d34 with
 *     this+0xb614 = 2, set at spawn by e2373c 0x71454(this, 2, 4, 3); C); 0x72d34 writes only the groups the state
 *     lists, so his arc's states must not list the glow groups (build_em032_02_arc.py; until 2026-12-18 they hid them
 *     in every state, and no glow was ever drawn: the log word kept bits 16..27 clear). The evaluator walks the group's
 *     rows: mode 0 = hidden while the condition holds, mode 1 = hidden while it does not, no row = drawn (C).
 *     Conditions: 0 W+0x7a1a (GU rec+0x5d02, S), 1 the part flags W+0x42c (rec+0x3b4, C), 6 part rank >= threshold
 *     (0x94741c = GU 0x9d428, C), 7 the look word W+0x7814 (rec+0x5cfc, which GU's e23764 still computes for variant
 *     2, C: e237b8 `cmp variant, #2`; no other GU reader but e3777c's bit 0, C). His 14 glow meshes: 4U 16..24 / 4 /
 *     101 / 0 = GU 16..24 / 25 / 26 (row 101's rule) / 27 (no row: always). GU 4 (GU's own vein layer, which em080 has
 *     not) is always hidden.
 * (2) His glow material (C, 4U slot 50 0x7158e4 at 0x715908): the holder [this+0x8d88] keeps the state at +0x34. em 80:
 *     Gekkou (W+0x530 == 2 = GU 0x81774) and state != 2 -> state 2, plays "Gekkou"; else rage (0x8172c) and state != 1
 *     -> 1, "Angry"; else state != 0 -> 0, "Normal"; the play's frame = 0 (GU's play 0xb0cab0 clears it). The material
 *     is his 'XfBA_AW_0__m01_angry' (type 1): found per play as the type-1 material whose animation set has "Gekkou"
 *     (only his has: S), as Monoblos' play(). The state is kept here per monster (4U's holder is zeroed at spawn: S).
 * (3) His blast shots (uShell041, em032_02_shell.c): 18 post sites in 10 cat-7 handlers (C, each read in 4U; table
 *     k_sites). Every site sits in a step of its action, behind the Gekkou latch [this+0x8d88]+0x2e == 1 (4U slot 47
 *     0x714eb4 writes it at every action start; GU keeps it: e23b38 `bl 0x81774; [this+0xcac0]+0x2e = r0`, C) and an
 *     okAtFrame test (0x941dbc = GU 0xb0a30). The point is 4U 0x7163f4(this, offset, &angles, dyaw): offset x size
 *     (0x911cb4 = GU speedFactor), turned about z (W+0x1b0 = rec+0x58), x (W+0x1a8 = rec+0x50) and yaw (W+0x1ac =
 *     rec+0x54), + the position (W+408 = rec+0x40); angles (0, yaw + dyaw, 0). Group = W+0xc3c = the first attack
 *     slot's +0x34 (4U W+0xc08 = GU rec+0x998, S). GU kept all ten handlers as twins under the same numbers, steps and
 *     frames, without the posts (C: GU cat-7 dispatcher 0xe355fc; twins e35b20 (7/0), e2d0e0 (7/1), e2d274 (7/2, 3, 5),
 *     e2df98, e2ea9c, e30028, e31fdc, e32168, e323ec, e32fc8). Here they are posted from slot 132 in the same frame
 *     (okAtFrame reads the motion's frame window, not the caller: S). "single" handlers post once per frame (4U: one
 *     post call after all frame tests, the last matching frame's point wins; C).
 *     7/86 (0x709a48 r1 1), 7/87 (0x70ab08 r1 1), 7/88 (0x70913c r1 2) are Apex Tigrex's: 4U starts them only in op
 *     0x91 blocks, and their r1 branch (0x7160c0) runs only for em 121 (C); his table never starts them. For em 80
 *     they equal 7/6, 7/15, 7/0 frame for frame (C), so nothing is missing; a log-only guard below shows it if
 *     anything ever started them.
 * (4) The shiny drop (4U 0x7155a0, 10/167: 0x911f58(this, W+408, 100, 0)): GU keeps it for variants 2 and 4 (C:
 *     e2412c `cmp variant, #4; cmpne #2` -> 0xac0ec(this, rec+0x40, 100, 0)): nothing to port.
 * (5) b0 gates (module/b0gate.c, em032_02_b0port): his PEL u list-1 records 4U posts only under bit 1 / 2 of
 *     this+0xca8 (tools/effects_em032_02.py b0_table). 4U sets bit 1 in 7/7..12, 7/36..38, 7/58, 7/59 (0x709c58 /
 *     0x70d97c / 0x70dd3c: bit 1 when (s8) W+0x53a == 0 and 0x936418(this, 32) == 0, else bit 3; C) and bit 2 in slot 77
 *     0x7161a4 (every call for em 80, 0x7162b0; C). GU's twins store ONE bit number into this+0xb5f8 instead (C: 7/58
 *     twin e2d8f8, 7/59 e31980, 7/38 e31cd8, e349bc: = 1 always; slot 170 e37630 (4U slot 77's twin): = 2 for variant
 *     2), so the two bits could not both hold in one frame. Since 0.1.1 the gate takes 4U's sources: bit 2 always
 *     (b0_extra) and bit 1 by the action table k_b0act (7/7..12, 38, 58); 7/36 / 37 / 59 left out (their bit 1 hangs
 *     on the bit-3 tests above, not traced in GU, S). This+0xb5f8 is no longer read.
 * (6) His 7/58 rock (0.1.4, C unless marked): 4U 7/58 (0x709c18 r1 4) at frame 70 makes a new group, reads joint 50
 *     and posts uShell003 137 there (area W+0x14c, that group), then 0x7137c4(this, 50, group): one uShell001 rock of
 *     kind 19, aimed at the target rec+0x1d0 (y - 230 when the holder's +0x2b is 1) by the same clamp GU's rock helper
 *     e2dc44 uses. GU's twin e2d8e8 keeps the frame test, the group (0x16b920, result dropped at e2dab4) and the aim
 *     (e2dab8..e2db40) but posts nothing. Hook em032_02_rock at e2dab8 (r0 = the group, r4 = this): the burst
 *     (mt_burst_post, em032_02_shell.c) and the rock as e2dc44's request (rock_post) with his kind MT_ROCK_KIND of his
 *     family copy (shellswap_mark: module/shellswap.c swaps in MT_ROCK_FILE for this request only; GU Tigrex's rock
 *     family stays GU's). GU's class flies the rock (S: Capcom's port of 4U kind 3, which kind 19 equals but its
 *     effects and record; tools/shells_em032_02.py). Multiplayer: the twin runs on every machine (GU's handlers), each
 *     posts its own shells, as GU's own rock throws do. */
#include <stdint.h>
#include "game.h"
#include "util.h"
#include "port.h"
#include "b0gate.h"
#include "shellswap.h"
#include "em032_02.h"

enum { R0, R1, R2, R3, R4, R5, R12, LR };

#define REC(self)      FIELD(uint8_t *, self, EN_RECORD)
#define REC_LOOK       0x5cfc    /* u32 look word [4U W+0x7814] (GU e23764 writes it, C) */
#define REC_PARTFLAGS  0x3b4     /* u16 part flags, bit 0 = tail severed [4U W+0x42c] (Monoblos REC_FLAGS) */
#define REC_ATK0_GROUP (0x998 + 0x34)   /* u16 first attack slot's group [4U W+0xc3c] (S) */
#define W_LATCH        0x2e      /* u8 [this+0xcac0]+0x2e = Gekkou at the action start [4U [this+0x8d88]+0x2e] (C) */
#define EN_B0          0xb5f8    /* u8 GU's motion-effect condition number of this frame (see (5)) */
#define MAT_TYPE       1         /* 'XfBA_AW_0__m01_angry': the 'mNN' of the name, MRL w6 bits 21-28 */

#define rageOn   FN(int (*)(void *), 0x8172c)    /* [4U 0x954e48: W+0x530 == 1] */
#define gekkouOn FN(int (*)(void *), 0x81774)    /* [4U 0x90f97c: W+0x530 == 2] */
typedef int (*mt_frame_t)(void *self, float f);
#define mtAtFrame FN(mt_frame_t, 0xb0a30)        /* [4U 0x941dbc] */
typedef void *(*matGet_t)(void *self, uint32_t i);
#define matGet   FN(matGet_t, 0x890adc)
typedef int (*animFind_t)(void *set, const char *name);
#define animFind FN(animFind_t, 0xb0bb0c)
typedef void (*animPlay_t)(void *mat, uint32_t slot, uint32_t index);
#define animPlay FN(animPlay_t, 0xb0cab0)

/* ---- per monster state (two Molten in one quest at most: four slots), reset with the quest ---- */
struct mt_state { void *self; uint8_t mat, mat_wait; uint32_t look; uint8_t lv1, pend, head; uint16_t serial; uint32_t t; };
static struct mt_state s_st[4];
static uint32_t s_st_next, s_st_quest = 0xffffffffu;

static struct mt_state *state_of(void *self)
{
    if (port_quest_id() != s_st_quest) {
        for (int i = 0; i < 4; i++) s_st[i] = (struct mt_state){0, 0};
        s_st_quest = port_quest_id();
    }
    for (int i = 0; i < 4; i++) if (s_st[i].self == self) return &s_st[i];
    struct mt_state *s = &s_st[s_st_next++ & 3];
    *s = (struct mt_state){self, 0};
    return s;
}

/* ================================================================ (1) mesh groups ============================= */
/* All 4U em080 visibility rows (emd +0x88, emdata4u.part_rows), under their GU group: GU 1..15 / 101 = the same ids
 * (GU Tigrex's own meshes, vertex-identical to 4U's), 4U glow 16..24 = GU 16..24, 4U glow 4 = GU 25, 4U glow 101 =
 * GU 26 (row 101's rule), 4U glow 0 = GU 27 (no row: always). GU 4 (GU's own vein layer XfBA_A0__m01_angry, which
 * em080 has not) is always hidden. Rows of one group in a row: 4U's order (the evaluator walks them in a run). */
typedef struct { uint8_t group, cond, mode, thr; uint16_t param; } vis_row;
static const vis_row k_vis[] = {
    {3, 0, 1, 0, 0}, {1, 7, 0, 0, 1}, {2, 7, 1, 0, 1},
    {16, 7, 1, 0, 2}, {17, 7, 1, 0, 4}, {18, 7, 1, 0, 8}, {19, 7, 1, 0, 16}, {20, 7, 1, 0, 64}, {21, 7, 1, 0, 128},
    {22, 7, 1, 0, 256}, {25, 7, 1, 0, 32}, {23, 7, 1, 0, 512}, {24, 7, 1, 0, 1024},
    {5, 6, 0, 3, 0}, {6, 6, 1, 3, 0}, {11, 6, 0, 1, 4}, {13, 6, 1, 1, 4}, {7, 6, 0, 1, 4}, {9, 6, 1, 1, 4},
    {12, 6, 0, 1, 6}, {14, 6, 1, 1, 6}, {8, 6, 0, 1, 6}, {10, 6, 1, 1, 6},
    {101, 1, 0, 0, 1}, {26, 1, 0, 0, 1}, {15, 1, 1, 0, 1},
};
#define partRank FN(uint32_t (*)(void *, uint32_t), 0x9d428)    /* [4U 0x94741c] (Monoblos, Dalamadur) */

/* 4U 0x948378 (C): cond 0 W+0x7a1a != 0 (GU rec+0x5d02, S: dala_parts.c); 1 W+0x42c & p (rec+0x3b4, C); 6 part
 * rank(p & 0xff) >= t (0x94741c = GU 0x9d428, C); 7 W+0x7814 & p (the look word rec+0x5cfc, C: GU e23764 writes it) */
static int vis_cond(void *self, const vis_row *r)
{
    const uint8_t *rec = REC(self);
    switch (r->cond) {
    case 0: return rec[0x5d02] != 0;
    case 1: return (FIELD(uint16_t, rec, REC_PARTFLAGS) & r->param) != 0;
    case 6: return partRank(self, r->param & 0xff) >= r->thr;
    case 7: return (FIELD(uint32_t, rec, REC_LOOK) & r->param) != 0;
    }
    return 0;
}

static void glow_vis(void *self, struct mt_state *st)
{
    uint32_t *bits = &FIELD(uint32_t, self, EN_GROUP_VIS);
    const uint32_t n = sizeof k_vis / sizeof *k_vis;
    static uint32_t s_drawn = 0xffffffffu, s_vn;   /* log only (2026-12-18, no red veins seen in rage): what the last
                                                    * frame drew, rage = 17 20 25 27 on, 16 off; calm 16 17 27 */
    if (bits[0] != s_drawn && s_vn < 20) {
        s_drawn = bits[0];
        s_vn++;
        logf("mtig: glow groups drawn %x (16 %u, 17 %u, 20 %u, 25 %u, 27 %u)", s_drawn, s_drawn >> 16 & 1,
             s_drawn >> 17 & 1, s_drawn >> 20 & 1, s_drawn >> 25 & 1, s_drawn >> 27 & 1);
    }
    for (uint32_t i = 0; i < n;) {                  /* mode 0: hidden while the cond holds; 1: while it does not */
        uint32_t g = k_vis[i].group, show = 1;
        for (; i < n && k_vis[i].group == g; i++)
            if (k_vis[i].mode == 0 ? vis_cond(self, &k_vis[i]) : !vis_cond(self, &k_vis[i])) show = 0;
        if (show) bits[g >> 5] |= 1u << (g & 31); else bits[g >> 5] &= ~(1u << (g & 31));
    }
    bits[0] = (bits[0] & ~(1u << 4)) | 1u << 27;   /* GU 4 hidden, GU 27 (4U glow 0) always */
    uint32_t head = partRank(self, 0);
    static uint32_t s_hn;
    if (head != st->head && ++s_hn <= 20)          /* the break itself is at dtbparts' count (build_em032_02_arc.py) */
        logf("mtig: head break count %u -> %u, wound %s", st->head, head, bits[0] >> 6 & 1 ? "shown" : "hidden");
    st->head = head;
}

/* ================================================================ (2) glow material =========================== */
static void mat_play(void *self, const char *name)
{
    uint32_t n = FIELD(uint32_t, self, 0xfc);
    int done = 0;
    for (uint32_t i = 0; i < n; i++) {
        void *m = matGet(self, i);
        if (!m || ((FIELD(uint32_t, m, 0x18) >> 22) & 0xff) != MAT_TYPE) continue;
        void *set = FIELD(void *, m, 0x74);
        if (!set || animFind(set, "Gekkou") < 0) continue;                 /* only his glow material has "Gekkou" */
        int k = animFind(set, name);
        if (k >= 0) { animPlay(m, 0, (uint32_t)k); done++; }
    }
    static uint32_t s_n;
    if (++s_n <= 40) logf("mtig: glow material %s on %d material(s)", name, done);
}

/* log only (2026-12-18, no red veins seen in rage): the glow material's animation slot 0 (index u16 +0x50, frame
 * f32 +0x54, G: the trace's reading) 30 frames after a play: the played index with its frame moving on */
static void mat_check(void *self)
{
    uint32_t n = FIELD(uint32_t, self, 0xfc);
    for (uint32_t i = 0; i < n; i++) {
        void *m = matGet(self, i);
        if (!m || ((FIELD(uint32_t, m, 0x18) >> 22) & 0xff) != MAT_TYPE) continue;
        void *set = FIELD(void *, m, 0x74);
        if (!set || animFind(set, "Gekkou") < 0) continue;
        logf("mtig: glow material %u after 30 frames: slot 0 anim %u (Normal %d, Gekkou %d, Angry %d) frame x100 %d", i,
             FIELD(uint16_t, m, 0x50), animFind(set, "Normal"), animFind(set, "Gekkou"), animFind(set, "Angry"),
             (int)(FIELD(float, m, 0x54) * 100.0f));
    }
}

static void glow_mat(void *self, struct mt_state *st)
{
    if (st->mat_wait && !--st->mat_wait) mat_check(self);
    if (gekkouOn(self)) {
        if (st->mat != 2) { st->mat = 2; mat_play(self, "Gekkou"); st->mat_wait = 30; }
    } else if (rageOn(self)) {
        if (st->mat != 1) { st->mat = 1; mat_play(self, "Angry"); st->mat_wait = 30; }
    } else if (st->mat != 0) {
        st->mat = 0;
        mat_play(self, "Normal");
        st->mat_wait = 30;
    }
}

/* ================================================================ (3) blast shots ============================= */
struct mt_post { uint8_t frame; uint8_t subb; uint8_t r1; int16_t x, z; uint16_t dyaw; };  /* y = 50 everywhere */
enum { ANY = 2 };
struct mt_handler {
    uint32_t at4u;                  /* the 4U handler */
    uint8_t step, single, n;
    const struct mt_post *post;
};

#define P(f, s, r, x, z, d) {f, s, r, x, z, d}
static const struct mt_post k_p0[] = {P(142, 0, ANY, 200, -400, 0x5000), P(180, 1, ANY, -500, -200, 0x7000)};
static const struct mt_post k_p1[] = {P(78, 1, ANY, -400, 300, 0x8000), P(88, 0, ANY, 400, 300, 0x8000)};
static const struct mt_post k_p2[] = {P(110, 0, ANY, 400, 400, 0x8000), P(130, 1, ANY, -400, 200, 0x8000)};
static const struct mt_post k_p3[] = {P(130, 0, ANY, 400, 400, 0x8000), P(130, 1, ANY, -400, 400, 0x8000)};
static const struct mt_post k_p4[] = {P(116, 0, ANY, 400, 0, 0x8000), P(116, 1, ANY, -400, 0, 0x8000)};
static const struct mt_post k_p5[] = {P(46, 0, ANY, 400, 600, 0x8000), P(80, 1, ANY, -400, 400, 0x8000)};
static const struct mt_post k_p6[] = {P(128, 0, 1, 300, 1000, 0x8000), P(128, 1, 0, -300, 1000, 0x8000),
                                      P(138, 1, 1, -400, 200, 0x8000), P(138, 0, 0, 400, 200, 0x8000)};
static const struct mt_post k_p7[] = {P(66, 0, 1, 300, 310, 0x4000), P(90, 1, 1, -260, 160, 0xc000),
                                      P(124, 0, 1, 190, 260, 0x4000), P(66, 1, 0, -300, 310, 0xc000),
                                      P(90, 0, 0, 260, 160, 0x4000), P(124, 1, 0, -190, 260, 0xc000)};
static const struct mt_post k_p8[] = {P(62, 0, ANY, 270, 360, 0x4000), P(92, 1, ANY, -270, 450, 0xc000),
                                      P(128, 0, ANY, 270, 450, 0x4000)};
#undef P

#define H(a, st, s, p) {a, st, s, sizeof p / sizeof p[0], p}
static const struct mt_handler k_h[] = {
    H(0x70913c, 1, 1, k_p0),        /* 0: 7/0 (site 0x7092a8) */
    H(0x7093c0, 1, 0, k_p1),        /* 1: 7/1 (0x709528, 0x709594) */
    H(0x709600, 2, 0, k_p2),        /* 2: 7/2, 3, 5 (0x70990c, 0x70997c) */
    H(0x709fd0, 1, 0, k_p3),        /* 3: 7/13, 45, 46, 47, 66, 80..85 (0x70a3d0, 0x70a43c) */
    H(0x70ab08, 1, 0, k_p4),        /* 4: 7/15 (0x70aca4, 0x70acf8) */
    H(0x70c134, 3, 0, k_p5),        /* 5: 7/20, 40, 41, 60, 61 (0x70c6b4, 0x70c720) */
    H(0x70e0b0, 1, 0, k_p6),        /* 6: 7/43, 44 (0x70e268, 0x70e2e0, 0x70e364, 0x70e3c4) */
    H(0x70e43c, 1, 1, k_p7),        /* 7: 7/48, 49, 62..65 (0x70e838) */
    H(0x70ea4c, 1, 1, k_p8),        /* 8: 7/50..55, 57, 74, 75 (0x70f08c) */
    H(0x70f838, 2, 1, k_p7),        /* 9: 7/68..71 (0x70fc28): 0x70f9b4.. = 0x70e43c's points (C) */
};
#undef H

/* 4U cat-7 jump table 0x711e84 -> (handler, r1) for his post handlers (C, each thunk read) */
static int handler_of(uint32_t num, uint32_t *r1)
{
    *r1 = 0;
    switch (num) {
    case 0: return 0;
    case 1: return 1;
    case 2: case 3: case 5: return 2;
    case 13: case 45: case 46: case 47: case 66: case 80: case 81: case 82: case 83: case 84: case 85: return 3;
    case 15: return 4;
    case 20: case 40: case 41: case 60: case 61: return 5;
    case 43: return 6;
    case 44: *r1 = 1; return 6;
    case 48: case 62: case 64: return 7;
    case 49: case 63: case 65: *r1 = 1; return 7;
    case 50: case 51: case 52: case 53: case 54: case 55: case 57: case 74: case 75: return 8;
    case 68: case 70: return 9;
    case 69: case 71: *r1 = 1; return 9;
    }
    return -1;
}

/* 4U 0x7163f4(this, offset, &angles, dyaw) */
static void post_point(void *self, const struct mt_post *p, float *pos, uint32_t *ang)
{
    uint8_t *rec = REC(self);
    float sf = speedFactor(self);
    float v[3] = {(float)p->x * sf, 50.0f * sf, (float)p->z * sf};
    mt_rot_z(v, FIELD(uint32_t, rec, REC_ANGLES + 8));
    mt_rot_x(v, FIELD(uint32_t, rec, REC_ANGLES));
    mt_rot_y(v, FIELD(uint32_t, rec, REC_YAW));
    for (int i = 0; i < 3; i++) pos[i] = FIELD(float, rec, REC_POS_X + 4 * i) + v[i];
    ang[0] = 0;
    ang[1] = (FIELD(uint32_t, rec, REC_YAW) + p->dyaw) & 0xffff;
    ang[2] = 0;
}

static void post(void *self, const struct mt_post *p, uint32_t num)
{
    float pos[3];
    uint32_t ang[3];
    post_point(self, p, pos, ang);
    uint32_t group = FIELD(uint16_t, REC(self), REC_ATK0_GROUP);
    void *s = mt_blast_post(self, p->subb, pos, ang, group);
    static uint32_t s_n;
    if (++s_n <= 60)
        logf("mtig: 7/%u frame %u: blast subb %u at %d %d %d yaw %x group %x -> %x", num, p->frame, p->subb,
             (int32_t)pos[0], (int32_t)pos[1], (int32_t)pos[2], ang[1], group, (uint32_t)s);
}

static void blasts(void *self)
{
    if (FIELD(uint8_t, self, EN_ACT_CAT) != 7) return;
    uint32_t num = FIELD(uint8_t, self, EN_ACT_NUM), r1;
    int h = handler_of(num, &r1);
    if (h < 0) return;
    const struct mt_handler *hd = &k_h[h];
    uint8_t *w = FIELD(uint8_t *, self, EN_WORK);
    if (!w || FIELD(uint8_t, w, W_LATCH) != 1) return;                     /* the Gekkou latch */
    if (FIELD(uint8_t, REC(self), REC_STEP0) != hd->step) return;
    const struct mt_post *last = 0;
    for (uint32_t i = 0; i < hd->n; i++) {
        const struct mt_post *p = &hd->post[i];
        if (p->r1 != ANY && p->r1 != r1) continue;
        if (!mtAtFrame(self, (float)p->frame)) continue;
        if (hd->single) last = p;
        else post(self, p, num);
    }
    if (last) post(self, last, num);
}

/* ---- (6) his 7/58 rock (0.1.4, header (6)) */
static uint32_t mt_rock_fid(uint32_t id) { return id == MT_ROCK_ROW ? MT_ROCK_FILE : 0; }
const struct shellswap em032_02_shellswap = { MT_EM_ID, "mtig", mt_rock_fid, 0 };

typedef void (*mt_jmtx_t)(void *self, uint32_t joint, float *m16);
#define mtJointMtx    FN(mt_jmtx_t, 0xc1660)       /* e2de3c: rows 0..2 at +0 / +16 / +32 */
typedef void *(*mt_param_alloc_t)(uint32_t size, uint32_t align);
#define mtParamAlloc  FN(mt_param_alloc_t, 0x3f94a8)
typedef void (*mt_request_t)(void *mgr, void *param, uint32_t a, uint32_t b);
#define mtShellRequest FN(mt_request_t, 0x48c4f0)
#define MT_SHELL_MGR  (*(void **)MAIN(0x1892550))  /* GOT 0x1838da0 (e2de6c) */
#define MT_VT_PARAM00 MAIN(0x17554e8)              /* GOT 0x183cd28 (e2deec) + 8: cSetupParamEmBase00 */
#define EN_SHELL00    0xcac8                       /* u32 GU's rock family id (189 for variants != 4, e234ac) */
#define W_HIGH        0x2b                         /* u8 holder flag: 1 = aim 230 lower (e2dd44, 4U the same) */
#define MT_ROCK_JOINT 50u
#define MT_ROCK_UP    40.0f                        /* point = joint + its matrix row 1 x 40 (e2de94, 4U 0x715ff4) */
#define MT_AIM_LOW    (-230.0f)                    /* 0xe2df7c */
#define MT_EN_AREA    0x1054                       /* u8 the owner's area [4U W+0x14c] (em032_02_shell.c) */

static float mt_sqrt(float x)
{
    float r;
    __asm__("vsqrt.f32 %0, %1" : "=t"(r) : "t"(x));
    return r;
}

/* GU's rock request as e2dc44 builds it (r3 0 / 1: joint 50 / 40, here the caller's; mode != 1: aimed in world space;
 * C), kind MT_ROCK_KIND of his family (shellswap): +4 [this+0xcac8], +8 kind, +0xc owner, +0x10 point, +0x1c 0, +0x20
 * pitch = rec+0x50 + (aim - rec+0x50, 0x8001..0xdfff -> 0xe000), +0x24 rec+0x54, +0x28 0, +0x2c 0, +0x2e group */
static void rock_post(void *self, const float *jp, uint32_t joint, uint32_t group)
{
    uint8_t *rec = REC(self), *w = FIELD(uint8_t *, self, EN_WORK);
    void *mgr = MT_SHELL_MGR;
    if (!mgr || !w) return;
    float ty = FIELD(float, rec, REC_TARGET + 4);
    if (FIELD(uint8_t, w, W_HIGH) == 1) ty += MT_AIM_LOW;
    float dx = FIELD(float, rec, REC_TARGET) - jp[0], dz = FIELD(float, rec, REC_TARGET + 8) - jp[2];
    float aim = atan2f_gu(-(ty - jp[1]), mt_sqrt(dx * dx + dz * dz));
    float m[16];
    mtJointMtx(self, joint, m);
    uint32_t x0 = FIELD(uint32_t, rec, REC_ANGLES);
    uint32_t d = (uint32_t)(int32_t)(aim * 10430.378f + 0.5f) - x0;
    if ((uint32_t)((d & 0xffff) - 0x8001u) < 0x5fffu) d = 0xe000;
    uint8_t *p = mtParamAlloc(48, 16);
    if (!p) return;
    FIELD(uint32_t, p, 0x0) = MT_VT_PARAM00;
    FIELD(uint32_t, p, 0x4) = FIELD(uint32_t, self, EN_SHELL00);
    FIELD(uint32_t, p, 0x8) = MT_ROCK_KIND;
    FIELD(void *, p, 0xc) = self;
    for (int i = 0; i < 3; i++) FIELD(float, p, 0x10 + 4 * i) = jp[i] + m[4 + i] * MT_ROCK_UP;
    FIELD(uint32_t, p, 0x1c) = 0;
    FIELD(uint32_t, p, 0x20) = (x0 + d) & 0xffff;
    FIELD(uint32_t, p, 0x24) = FIELD(uint32_t, rec, REC_YAW);
    FIELD(uint32_t, p, 0x28) = 0;
    FIELD(uint8_t, p, 0x2c) = 0;
    FIELD(uint16_t, p, 0x2e) = (uint16_t)group;
    shellswap_mark(self);
    mtShellRequest(mgr, p, 0, 0);
    static uint32_t s_n;
    if (++s_n <= 30)
        logf("mtig: 7/%u joint %u: rock kind %u (4U uShell001 19) family %u from %d %d %d pitch %x group %x",
             FIELD(uint8_t, self, EN_ACT_NUM), joint, MT_ROCK_KIND,
             FIELD(uint32_t, self, EN_SHELL00), (int32_t)FIELD(float, p, 0x10), (int32_t)FIELD(float, p, 0x14),
             (int32_t)FIELD(float, p, 0x18), (x0 + d) & 0xffff, group);
}

/* hook em032_02_rock: GU twin e2d8e8's 7/58 path (r5 4) right after its frame-70 test and its new group (0xe2dab8,
 * `movw r0, #0xcac0` replayed; r0 = the group, r4 = this; return 0): 4U 0x709ee0..0x709f8c, the burst, then the rock */
int em032_02_rock_c(uint32_t *regs)
{
    void *self = (void *)regs[R4];
    if (!mt_is_molten(self) || !REC(self)) return 0;
    if (FIELD(uint8_t, self, EN_ACT_CAT) != 7 || FIELD(uint8_t, self, EN_ACT_NUM) != 58) {
        static uint32_t s_o;
        if (++s_o <= 5) logf("mtig: e2d8e8 path 4 frame 70 in action %u/%u: no 4U post (7/58 only)",
                             FIELD(uint8_t, self, EN_ACT_CAT), FIELD(uint8_t, self, EN_ACT_NUM));
        return 0;
    }
    uint32_t group = regs[R0] & 0xffff;
    float jp[4];
    jointPos(self, MT_ROCK_JOINT, jp);                                  /* 4U 0x93093c(this, 50) */
    void *b = mt_burst_post(self, jp, FIELD(uint8_t, self, MT_EN_AREA), group);   /* 0x663c58 137 */
    static uint32_t s_n;
    if (++s_n <= 30) logf("mtig: 7/58 frame 70: burst (uShell003 137) at %d %d %d group %x -> %x", (int32_t)jp[0],
                          (int32_t)jp[1], (int32_t)jp[2], group, (uint32_t)b);
    rock_post(self, jp, MT_ROCK_JOINT, group);                          /* 0x7137c4(this, 50, group) */
    return 0;
}

/* ---- his 7/59 rock (2026-12-18, the maintainer: "the attack he did just before closing had no rock"; C unless
 * marked): 4U 7/36, 37, 59 = 0x70d944 r1 0 / 1 / 2; at step 0 it makes the action's group into the holder's +0x2c
 * (0x70da58, GU twin e3196c keeps it: e31a50..e31a5c). In step 1, r1 2 only (0x70dbf4..0x70dcac): motion 0x21a ->
 * frame 70, joint 50, else frame 68, joint 40 (0x70d9cc / 0x70da8c); at that frame the burst (0x663c58 137 at the
 * joint, area W+0x14c, that group), 4 frames later 0x7137c4(this, joint, group): the 7/58 rock (kind 19 for 7/58 and
 * 7/59 alike: 0x7152ec table, 0x715508). GU's twin keeps both frame tests and the aim (e31b2c..e31bd8) but posts
 * nothing. Posted from slot 132 as the blasts (okAtFrame reads the motion, not the caller: S). */
#define W_GROUP 0x2c                               /* u16 holder: the action's group */
#define MT_MOT_59A 0x21a                           /* the motion that throws from joint 50 (4U 0x70d9cc, GU e319fc) */

static void rock59(void *self)
{
    uint8_t *w = FIELD(uint8_t *, self, EN_WORK);
    if (FIELD(uint8_t, self, EN_ACT_CAT) != 7 || FIELD(uint8_t, self, EN_ACT_NUM) != 59 || !w) return;
    if (FIELD(uint8_t, REC(self), REC_STEP0) != 1) return;
    int a = curMotion(self) == MT_MOT_59A;
    uint32_t joint = a ? 50 : 40, group = FIELD(uint16_t, w, W_GROUP);
    float f = a ? 70.0f : 68.0f, jp[4];
    if (mtAtFrame(self, f)) {
        jointPos(self, joint, jp);
        void *b = mt_burst_post(self, jp, FIELD(uint8_t, self, MT_EN_AREA), group);
        static uint32_t s_n;
        if (++s_n <= 30) logf("mtig: 7/59 frame %u: burst (uShell003 137) at joint %u %d %d %d group %x -> %x",
                              (uint32_t)f, joint, (int32_t)jp[0], (int32_t)jp[1], (int32_t)jp[2], group, (uint32_t)b);
    }
    if (mtAtFrame(self, f + 4.0f)) {
        jointPos(self, joint, jp);
        rock_post(self, jp, joint, group);
    }
}

/* ---- (7) rage diagnostics (0.1.7, issue #93): a reporter says 4U's second enrage (Gekkou) opens with the charged
 * roar, is much faster and softer; a player saw only one rage. All C: rage level u8 rec+0x518 (0 calm, 1 rage, 2
 * Gekkou; setRage 0xbce6c), anger s16 +0x510 (cleared at level 0), timer f32 +0x514, Gekkou meter s16 +0x51a (0xbcfc0:
 * at the block's 400 while raging with timer > 0 it sets flag 16 in u16 +0x362 through 0x7fc40), HP s32 +0x370 / max
 * +0x374 (bd000). Multipliers 0xc0528 / 0xb0b84: +0x38c = the rage block's +4 (attack), +0x384 x its +8 (speed, S),
 * +0x388 x its +12 (damage rate, frenzy.c). Meat: part p's row pointer rec+0x418 + 4p into dttune obj+0x70 (N) / +0x74
 * (R) (0x71078 = [this+0x75ec] + 100, then +0xc / +0x10; 8 rows of 10 bytes); his Gekkou puts parts 0..2, 4..7 on R
 * (e24fbc). AI group / script u8 this+0x72fc / +0x72fd (0x82ddc, em005_01_diag.c). "mult" / "meat" wait 30 frames
 * after a level change: setRage and the multiplier / meat updates run in other functions of the frame. */
#define REC_RAGE_LV   0x518
#define REC_ANGER     0x510
#define REC_RAGE_T    0x514
#define REC_GMETER    0x51a
#define REC_RFLAGS    0x362
#define REC_MUL_ATK   0x38c
#define REC_MUL_SPD   0x384
#define REC_MUL_DEF   0x388
#define EN_AI_GROUP   0x72fc

static void meat_of(void *self, uint32_t part, char *tab, int *row)
{
    const uint8_t *d = FIELD(uint8_t *, self, EN_MEAT_DATA);
    const uint8_t *p = FIELD(uint8_t *, REC(self), REC_PART_MEAT + 4 * part);
    const uint8_t *n = d ? FIELD(uint8_t *, d, 0x70) : 0, *r = d ? FIELD(uint8_t *, d, 0x74) : 0;
    *tab = '?';
    *row = -1;
    if (n && p >= n && p < n + 80) { *tab = 'N'; *row = (p - n) / 10; }
    else if (r && p >= r && p < r + 80) { *tab = 'R'; *row = (p - r) / 10; }
}

static void rage_log(void *self, struct mt_state *st)
{
    uint8_t *rec = REC(self);
    uint32_t lv = rec[REC_RAGE_LV];
    static uint32_t s_l1, s_l2, s_l3;
    st->t++;
    if (lv + 1 != st->lv1 || (lv == 1 && st->t % 300 == 0)) {
        if (++s_l1 <= 200)
            logf("mtig: lv %d anger %d meter %d/400 t %d flags %x hp %d/%d", lv, FIELD(int16_t, rec, REC_ANGER),
                 FIELD(int16_t, rec, REC_GMETER), (int32_t)FIELD(float, rec, REC_RAGE_T),
                 FIELD(uint16_t, rec, REC_RFLAGS), FIELD(int32_t, rec, REC_HP), FIELD(int32_t, rec, REC_HP + 4));
        if (lv + 1 != st->lv1) st->pend = 30;
        st->lv1 = lv + 1;
    }
    uint16_t serial = FIELD(uint16_t, self, EN_ACT_SERIAL);
    if (serial != st->serial && lv == 2 && ++s_l2 <= 300)
        logf("mtig: lv2 act %d/%d grp %d s %d", FIELD(uint8_t, self, EN_ACT_CAT), FIELD(uint8_t, self, EN_ACT_NUM),
             FIELD(uint8_t, self, EN_AI_GROUP), FIELD(uint8_t, self, EN_AI_GROUP + 1));
    st->serial = serial;
    if (st->pend && --st->pend == 0 && ++s_l3 <= 30) {
        char t0, t3, t7;
        int r0, r3, r7;
        meat_of(self, 0, &t0, &r0);
        meat_of(self, 3, &t3, &r3);
        meat_of(self, 7, &t7, &r7);
        logf("mtig: mult x100 atk %d spd %d def %d (lv %d)", (int32_t)(FIELD(float, rec, REC_MUL_ATK) * 100.0f + 0.5f),
             (int32_t)(FIELD(float, rec, REC_MUL_SPD) * 100.0f + 0.5f),
             (int32_t)(FIELD(float, rec, REC_MUL_DEF) * 100.0f + 0.5f), lv);
        logf("mtig: meat p0 %c%d p3 %c%d p7 %c%d", t0, r0, t3, r3, t7, r7);
    }
}

/* hook em032_02_frame: GU slot 132 0xe25530 (entry, returns 0) */
int em032_02_frame_c(uint32_t *regs)
{
    void *self = (void *)regs[R0];
    if (!mt_is_molten(self) || !REC(self)) return 0;
    struct mt_state *st = state_of(self);
    /* a player saw only calm and one rage (2026-12-17): the look word's stage bits (calm 2 / 4, Angry 64, Gekkou 8)
     * tell in one test whether Gekkou is ever reached or only its glow is too faint to see */
    uint32_t look = FIELD(uint32_t, REC(self), REC_LOOK);
    static uint32_t s_look_n;
    if (look != st->look && ++s_look_n <= 60)
        logf("mtig: look word %x -> %x (rage %d, Gekkou %d)", st->look, look, rageOn(self), gekkouOn(self));
    st->look = look;
    rage_log(self, st);
    glow_vis(self, st);
    glow_mat(self, st);
    blasts(self);
    rock59(self);
    return 0;
}

/* ================================================================ (5) b0 gates ================================ */
static const struct b0rec k_b0[] = {
    {4002, 1}, {4003, 1}, {4010, 1}, {4012, 1}, {4014, 1}, {4015, 1}, {4017, 1}, {4018, 1}, {4027, 1}, {4028, 1},
    {3010, 2}, {3011, 2}, {3021, 2}, {3022, 2}, {3023, 2}, {3024, 2}, {3030, 2}, {3031, 2}, {3040, 2}, {3041, 2},
    {3042, 2},
};

/* 4U's own sources of the bits (C, study-molten-effects.md 2): bit 2 every frame (slot 77 0x7161a4, 0x71628c..0x7162b8:
 * unconditional for em 80), bit 1 in the cat-7 actions 7..12, 38 and 58 (their handlers set it every frame). 7/36 / 37
 * / 59 are left out: there 4U gives bit 1 only when (s8) W+0x53a == 0 and 0x936418(this, 32) == 0, else bit 3 (Molten
 * has no bit-3 record), and those two tests are not traced in GU (S: no bit there shows no trail too many). GU's
 * EN_B0 byte holds one number per frame (2 for variant 2 from slot 170, 1 from the claw twins), so it could not give
 * both bits at once (0.1.1). */
static const struct b0act k_b0act[] = {
    {7, 7, 1}, {7, 8, 1}, {7, 9, 1}, {7, 10, 1}, {7, 11, 1}, {7, 12, 1}, {7, 38, 1}, {7, 58, 1},
};

static uint32_t b0_extra(const void *self)
{
    (void)self;
    return 1u << 2;
}

const struct b0port em032_02_b0port = {
    MT_EM_ID, "mtig", k_b0, sizeof k_b0 / sizeof k_b0[0], k_b0act, sizeof k_b0act / sizeof k_b0act[0], b0_extra,
};
